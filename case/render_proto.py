"""
Preview images of the prototype case (case/proto/).  Needs the FreeCAD GUI (it opens a window briefly):

    open -n -a /Applications/FreeCAD.app --args /abs/path/to/case/render_proto.py

Writes docs/proto-*.png: closed, exploded (assembly order), the board stack, and the four parts as they lie
on the print bed.
"""

import os
import time

import FreeCAD
import FreeCADGui

try:
    from pivy import coin  # noqa: F401  (some FreeCAD builds need it loaded before the camera is used)
except ImportError:
    pass

try:
    CASE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    CASE = os.path.join(os.getcwd(), "case")
DOCS = os.path.join(os.path.dirname(CASE), "docs")
V = FreeCAD.Vector

doc = FreeCAD.openDocument(os.path.join(CASE, "proto", "finder_puck_proto.FCStd"))
FreeCADGui.activateWorkbench("PartWorkbench")
view = FreeCADGui.ActiveDocument.ActiveView

GREY, ORANGE = ((0.22, 0.23, 0.25), 0), ((0.95, 0.38, 0.05), 0)
COLORS = {
    "Base": GREY, "Lid": GREY, "Ring": ((0.35, 0.36, 0.38), 0), "Cap": ORANGE,
    "Board": ((0.10, 0.30, 0.15), 0), "Panel": ((0.03, 0.05, 0.08), 0),
    "Battery": ((0.75, 0.72, 0.62), 0), "Motor": ((0.6, 0.6, 0.62), 0), "Antenna": ((0.8, 0.65, 0.2), 0),
}
for _i in range(1, 5):
    COLORS["Screw%d" % _i] = ((0.12, 0.12, 0.13), 0)
    COLORS["Pipe%d" % _i] = ((0.80, 0.90, 0.95), 35)
for name, (col, transp) in COLORS.items():
    vo = FreeCADGui.ActiveDocument.getObject(name)
    if vo:
        vo.ShapeColor = col
        vo.Transparency = transp
BOLTS = ["Screw%d" % i for i in range(1, 5)]
PIPES = ["Pipe%d" % i for i in range(1, 5)]
HOME = {o.Name: o.Placement.copy() for o in doc.Objects}


def settle():
    for _ in range(6):
        FreeCADGui.updateGui()
        time.sleep(0.1)


def shot(fname, visible, view_name="viewIsometric", moves=None, size=(1400, 1050)):
    for obj in doc.Objects:
        obj.Placement = HOME[obj.Name]
        vo = FreeCADGui.ActiveDocument.getObject(obj.Name)
        if vo:
            vo.Visibility = obj.Name in visible
    for name, dz in (moves or {}).items():
        o = doc.getObject(name)
        o.Placement = FreeCAD.Placement(V(0, 0, dz), FreeCAD.Rotation()).multiply(HOME[name])
    doc.recompute()
    getattr(view, view_name)()
    settle()
    view.fitAll()
    settle()
    view.saveImage(os.path.join(DOCS, fname), size[0], size[1], "White")


os.makedirs(DOCS, exist_ok=True)
for _ in range(4):
    settle()
CLOSED = ["Base", "Lid", "Cap", "Panel"] + BOLTS + PIPES
shot("proto-closed.png", CLOSED)
STACK = ["Base", "Battery", "Motor", "Antenna", "Board", "Ring", "Panel", "Lid", "Cap"] + BOLTS + PIPES
lift = {"Board": 14, "Ring": 26, "Panel": 30, "Cap": 44, "Lid": 44}
lift.update({b: 62 for b in BOLTS})
lift.update({p: 54 for p in PIPES})
shot("proto-exploded.png", STACK, moves=lift, size=(1200, 1600))
shot("proto-inside.png", ["Base", "Battery", "Motor", "Antenna", "Board", "Ring", "Panel"])

# The four parts the way they lie on the bed (as in the STLs), side by side.
for o in doc.Objects:
    o.Placement = HOME[o.Name]
bed = doc.addObject("Part::Feature", "BedLayout")
import Part  # noqa: E402
shapes = []
x = 0.0
for name in ("Base", "Lid", "Ring", "Cap"):
    s = doc.getObject(name).Shape.copy()
    if name != "Base":                      # face / top down on the bed, as in the STLs
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    bb = s.BoundBox
    s.translate(V(x - bb.XMin, -(bb.YMin + bb.YMax) / 2, -bb.ZMin))
    x += bb.XLength + 8
    shapes.append(s)
bed.Shape = Part.makeCompound(shapes)
HOME["BedLayout"] = bed.Placement.copy()
FreeCADGui.ActiveDocument.getObject("BedLayout").ShapeColor = GREY[0]
shot("proto-print-bed.png", ["BedLayout"], size=(1600, 700))
doc.removeObject("BedLayout")
FreeCAD.closeDocument(doc.Name)
done = os.path.join(DOCS, "proto-render.done")
open(done, "w").write("ok\n")
FreeCADGui.getMainWindow().close()
