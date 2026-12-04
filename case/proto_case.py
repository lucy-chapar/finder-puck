"""
Prototype case for the finder puck: four FDM prints and four screws, for a pair built at home.

This is the quick-to-build sibling of build_case.py (the sealed production case).  It drops every seal,
the crystal, the bezel, the USB-C door and the switch plug, and opens every fit to what a tuned FDM
printer holds (0.25 to 0.3 mm per side), so a pair can be printed in PLA or PETG on a Bambu-class printer
and put together in a few minutes once the boards have passed their self-test.

  BASE  (print floor down)   wall, floor, battery bay, motor pocket, four bosses with pilot holes for the screws,
                             USB-C opening, power-switch slot with a finger scallop.  The lid drops into a
                             rebate at the top of the wall, so the seam is hidden and the lid centres itself.
  LID   (print face down)    the face: display window, four countersunk screw holes, bosses down to the
                             board, button bore, beacon holes over the four LEDs, charge-LED pinhole, a thin
                             (0.9 mm) cover over the GPS patch, a window lip that holds the panel down, and a
                             skirt that keeps the ring centred.
  RING  (print top down)     stands on the board and carries the panel on a ledge 4.0 mm up (over the ESP32
                             can).  Open over the GPS module and where the panel's chin and FPC pass.
  CAP   (print top down)     the button: rests on the PTS645 stem, captive under the lid by its flange.
  PIPE  (x4, clear SLA resin) beacon light pipes: pressed into the lid from the face, head flush in a counterbore,
                             stem down to just over each WS2812.

Screws: four #4 x 1/2" thread-forming screws for plastic (82 degree flat head, 6-lobe, 48-2 Plastite type: the
Deepthroat Trainer's 0408LTFB) through lid and board, cutting their own thread in pilot holes in the base bosses
(the board is the datum: lid bosses press on its top, base bosses carry its underside).  The heads sit in
recessed countersinks so the 12.7 mm screw reaches 6 mm into the base.

Run with FreeCAD's console after the board has been generated (it reads mech/):

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd case/proto_case.py

Writes case/proto/: one print-ready STL per part (already turned the right way up for the bed), the
FreeCAD assembly and a STEP.  It reports interferences against the populated board and the same proxies
build_case.py uses (battery plug, cables in the notch, FPC fold, USB-C overmold, GPS module at its
data-sheet limits); the result must be 0 interferences and closed meshes.

Coordinates as in build_case.py: X = board x, Y = -board y, Z = 0 at the PCB top.
"""

import math
import os
import sys

import FreeCAD
import Import
import MeshPart
import Part

try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:   # freecadcmd may not set __file__
    _HERE = os.path.join(os.getcwd(), "case")
sys.path.insert(0, _HERE)
import build_case as bc  # noqa: E402  (parameters, helpers and proxies; does not build when imported)

V = FreeCAD.Vector
F, CX, CY, pt, at = bc.F, bc.CX, bc.CY, bc.pt, bc.at
cyl, annulus, sector, radial_box, revolved, board_rect = (bc.cyl, bc.annulus, bc.sector, bc.radial_box,
                                                          bc.revolved, bc.board_rect)
OUT = os.path.join(_HERE, "proto")
NAME = "finder_puck_proto"

# --- Parameters (mm) --------------------------------------------------------
FIT = 0.3                        # radial clearance between printed parts that slide together
R_BOARD, T_BOARD = bc.R_BOARD, bc.T_BOARD
R_IN = R_BOARD + 0.5             # 36.5: board edge to wall
WALL = 2.0
R_OUT = R_IN + WALL              # 38.5 -> 77 mm across
FLOOR = 1.6
Z_FLOOR = bc.Z_FLOOR             # -7.9: same battery bay as the sealed case (5.3 mm cell on 0.5 mm foam tape)
Z_BOTTOM = Z_FLOOR - FLOOR       # -9.5
Z_FACE = 8.0
LID_T = 1.6
Z_LID = Z_FACE - LID_T           # 6.4: lid underside (GPS module top 6.35 typ, 6.8 max: pocketed over it)
R_REBATE = R_IN + 1.0            # 37.5: the lid sits in a rebate in the wall top ...
LID_R = R_REBATE - FIT           # ... with 0.3 mm all round
Z_REBATE = Z_LID - FIT           # 6.1: and 0.3 mm above its floor, so the bosses, not the rim, take the screws
BOSS_R = 3.9                     # 7.8 mm bosses inside the board's 8 mm keep-out round each bolt pad
# #4 x 1/2" flat-head thread-forming screw (0408LTFB): 2.84 mm major, 82 degree head of about 5.7 mm, 12.7 mm overall.
SCREW_D, SCREW_L, SCREW_HEAD_D = 2.84, 12.7, 5.7
SCREW_HALF_ANGLE = 41.0
BOLT_HOLE = 3.2                  # clearance in the lid (the board's holes are 3.2 too)
Z_HEAD = 5.0                     # screw-head top: recessed 3 mm below the face ...
CBORE_D = 6.4                    # ... in a counterbore, on an 82 degree seat starting at ...
SEAT_D = 6.0                     # ... this diameter
PILOT_D = 2.5                    # pilot for a #4 thread-forming screw in a printed boss (2.3-2.5 in PETG/PLA)
Z_PILOT = -8.4                   # 0.5 mm past the screw tip; leaves 1.1 mm of floor under it
# Display stack: panel on the ring's ledge, held down by the lid's window lip.
LEDGE_Z = bc.LEDGE_Z             # 4.0
Z_PANEL_TOP = bc.Z_PANEL_TOP     # 5.6
R_PANEL = bc.PANEL["outline_dia"] / 2   # 17.8
R_WINDOW = 17.4                  # window lip overlaps the 35.2 mm glass by 0.2 and hides its edge
R_WINDOW_FACE = 18.6             # the window flares to this at the face (prints face down: 37 degree overhang)
LIP_Z = Z_PANEL_TOP + 0.1        # lip underside: 0.1 mm over the glass
LIP_R1 = 18.0
R_BORE = R_PANEL + FIT           # 18.1: ring bore round the panel
R_RING1 = 19.0                   # ring outer radius (board keep-out ends at 19.0)
LEDGE_R0, LEDGE_T = 17.3, 0.6    # panel ledge: 0.5 mm under the panel's edge, 0.6 thick
RING_TOP = Z_PANEL_TOP
ESP32_ARC = (149, 211)           # the ESP32 can (3.1 tall) reaches under the ring here: no ledge, wall starts at ...
Z_ESP32_CLEAR = 3.6              # ... this height
GPS_ARC = (62, 118)              # the GPS module (edge r 19.2) is close: only a low wall inside R_GPS_WALL ...
R_GPS_WALL = 18.65               # ... (0.55 mm from the module at its data-sheet maximum)
FPC_ARC = (243, 297)             # the panel's chin and the folded FPC
J3_CLEAR = 0.1                   # pocket round the panel connector's courtyard (itself 0.25 mm round the part)
SKIRT = (R_RING1 + 0.25, R_RING1 + 1.0, 4.5)   # lid skirt round the ring top: r0, r1, bottom Z
SKIRT_GAPS = ((55, 125), (235, 305))           # clear of the GPS module and the panel chin
GPS_POCKET_RECT = (27.7, 0.4, 44.3, 17.3)    # board coords: the module at its 15.6 mm maximum plus 0.5 mm
GPS_POCKET = 0.7                 # lid underside pocket over the GPS patch: leaves a 0.9 mm skin (radio-transparent)
LED_HOLE = 3.2                   # beacon holes over the WS2812s, for the clear light pipes
PIPE_D, PIPE_HEAD_D, PIPE_HEAD_T = 3.1, 4.2, 0.5   # SLA pipe: a light press in the printed hole, head in a recess
PIPE_FIT = 0.1                   # head recess clearance (SLA is accurate; the recess is a printed hole)
Z_PIPE = 1.2                     # pipe end 0.36 mm over the 0.84 mm WS2812B-2020
CHG_HOLE = 1.6                   # charge-LED pinhole
# Button cap.
CAP_R, CAP_BORE_R = 4.0, 4.0 + FIT
CAP_FLANGE_R, CAP_FLANGE_T = 5.2, 0.8
CAP_PROUD = 1.5
CAP_SOCKET, CAP_SOCKET_DEPTH = 3.7, 1.0
# Wall openings.
USB_W, USB_Z0, USB_Z1 = 14.0, -2.0, 5.4       # round a 12.35 x 6.5 USB-C plug overmold, centred at Z 1.75
SWITCH_W, SWITCH_Z0, SWITCH_Z1 = 7.5, -0.8, 2.1
SCALLOP_W, SCALLOP_D, SCALLOP_Z0, SCALLOP_Z1 = 10.0, 1.0, -4.0, 2.6
MOTOR_POCKET = bc.MOTOR_POCKET
FLEX_ARC, FLEX_Z, FLEX_T = bc.FLEX_ARC, bc.FLEX_Z, bc.FLEX_T
REPORT_GAP = 0.3


# --- Parts ------------------------------------------------------------------

def chamfer_rim(shape, size, z, r):
    """Chamfer the circular edge of radius r at height z (the edge that lies on the bed)."""
    edges = [e for e in shape.Edges if abs(e.BoundBox.ZMin - z) < 1e-3 and abs(e.BoundBox.ZMax - z) < 1e-3
             and abs(e.BoundBox.XLength - 2 * r) < 0.05]
    return shape.makeChamfer(size, edges) if edges else shape


def make_base():
    body = cyl(R_OUT, Z_BOTTOM, Z_FACE)
    body = chamfer_rim(body, 0.8, Z_BOTTOM, R_OUT)
    body = body.cut(cyl(R_IN, Z_FLOOR, Z_FACE + 1))
    body = body.cut(annulus(R_IN - 0.01, R_REBATE, Z_REBATE, Z_FACE + 1))
    for x, y in bc.BOLTS["points"]:
        px, py = pt(x, y)
        body = body.fuse(cyl(BOSS_R, Z_FLOOR - 0.01, -T_BOARD, px, py))
    for x, y in bc.BOLTS["points"]:
        px, py = pt(x, y)
        body = body.cut(cyl(PILOT_D / 2, Z_PILOT, -T_BOARD + 1, px, py))
        # 0.3 mm lead-in chamfer so the screw starts straight
        body = body.cut(Part.makeCone(PILOT_D / 2, PILOT_D / 2 + 0.31, 0.31, V(px, py, -T_BOARD - 0.3)))
    body = body.cut(radial_box(F["usb"]["angle"], R_BOARD - 1.0, R_OUT + 2, USB_W, USB_Z0, USB_Z1))
    a = F["power_switch"]["angle"]
    body = body.cut(radial_box(a, R_BOARD - 2.0, R_OUT + 2, SWITCH_W, SWITCH_Z0, SWITCH_Z1))
    body = body.cut(radial_box(a, R_OUT - SCALLOP_D, R_OUT + 2, SCALLOP_W, SCALLOP_Z0, SCALLOP_Z1))
    mx, my = pt(*MOTOR_POCKET)
    body = body.cut(cyl(F["motor"]["dia"] / 2 + FIT, Z_FLOOR - 0.6, Z_FLOOR + 0.01, mx, my))
    return bc.largest_solid(body.removeSplitter())


def make_lid():
    body = cyl(LID_R, Z_LID, Z_FACE)
    body = chamfer_rim(body, 0.6, Z_FACE, LID_R)
    # Window lip down onto the glass, skirt round the ring top, bosses down to the board.
    body = body.fuse(annulus(R_WINDOW, LIP_R1, LIP_Z, Z_LID + 0.01))
    skirt = annulus(SKIRT[0], SKIRT[1], SKIRT[2], Z_LID + 0.01)
    for a0, a1 in SKIRT_GAPS:
        skirt = skirt.cut(sector(SKIRT[0] - 0.5, SKIRT[1] + 0.5, a0, a1, SKIRT[2] - 1, Z_LID + 1))
    body = body.fuse(skirt)
    for x, y in bc.BOLTS["points"]:
        px, py = pt(x, y)
        body = body.fuse(cyl(BOSS_R, 0.0, Z_LID + 0.01, px, py))
    # Window, flared toward the face.
    body = body.cut(Part.makeCone(R_WINDOW, R_WINDOW_FACE, Z_FACE - Z_LID + 0.02, V(CX, CY, Z_LID - 0.01)))
    body = body.cut(cyl(R_WINDOW, LIP_Z - 1, Z_LID + 0.01))
    # Screw holes: clearance, an 82 degree seat for the flat head, and a counterbore above it.
    seat_h = (SEAT_D - BOLT_HOLE) / 2 / math.tan(math.radians(SCREW_HALF_ANGLE))
    for x, y in bc.BOLTS["points"]:
        px, py = pt(x, y)
        body = body.cut(cyl(BOLT_HOLE / 2, -1, Z_FACE + 1, px, py))
        body = body.cut(Part.makeCone(BOLT_HOLE / 2, SEAT_D / 2, seat_h + 0.001, V(px, py, Z_HEAD - seat_h)))
        body = body.cut(cyl(CBORE_D / 2, Z_HEAD, Z_FACE + 1, px, py))
    # GPS: pocket the underside over the module, out to the wall (0.9 mm skin left).
    body = body.cut(board_rect(*GPS_POCKET_RECT, Z_LID - 1, Z_LID + GPS_POCKET, 1.0))
    # Button bore, beacon holes, charge-LED pinhole, and a dimple marking the ON end of the switch.
    bx, by = pt(*bc.BUTTON["center"])
    body = body.cut(cyl(CAP_BORE_R, Z_LID - 1, Z_FACE + 1, bx, by))
    for x, y in bc.LEDS["points"]:
        px, py = pt(x, y)
        body = body.cut(cyl(LED_HOLE / 2, Z_LID - 1, Z_FACE + 1, px, py))
        body = body.cut(cyl(PIPE_HEAD_D / 2 + PIPE_FIT, Z_FACE - PIPE_HEAD_T, Z_FACE + 1, px, py))
    dx, dy = pt(*F["charge_led"]["center"])
    body = body.cut(cyl(CHG_HOLE / 2, Z_LID - 1, Z_FACE + 1, dx, dy))
    ox, oy = at(F["power_switch"]["angle"] - 6, LID_R - 2.0)
    body = body.cut(cyl(0.6, Z_FACE - 0.3, Z_FACE + 1, ox, oy))
    return bc.largest_solid(body.removeSplitter())


def make_ring():
    """Panel carrier standing on the board.  Prints upside down (top on the bed), so the ledge's flat top is a
    0.8 mm overhang and nothing has to bridge over the ESP32 gap."""
    ring = annulus(R_BORE, R_RING1, 0.0, RING_TOP)
    ring = ring.fuse(annulus(LEDGE_R0, R_BORE + 0.01, LEDGE_Z - LEDGE_T, LEDGE_Z))
    ring = ring.cut(sector(LEDGE_R0 - 0.5, R_RING1 + 0.5, ESP32_ARC[0], ESP32_ARC[1], -1, Z_ESP32_CLEAR))
    ring = ring.cut(sector(LEDGE_R0 - 0.5, R_BORE, ESP32_ARC[0], ESP32_ARC[1], -1, LEDGE_Z + 0.01))
    ring = ring.cut(sector(LEDGE_R0 - 0.5, R_RING1 + 0.5, FPC_ARC[0], FPC_ARC[1], -1, RING_TOP + 1))
    # Over the GPS module: a solid low wall from the board up to the ledge, under the panel's edge, which keeps the
    # ring in one piece (it is open only at 6 o'clock, where the FPC comes down).
    ring = ring.cut(sector(LEDGE_R0 - 0.5, R_RING1 + 0.5, GPS_ARC[0], GPS_ARC[1], -1, RING_TOP + 1))
    ring = ring.fuse(sector(LEDGE_R0, R_GPS_WALL, GPS_ARC[0] - 1, GPS_ARC[1] + 1, 0.0, LEDGE_Z))
    # The panel connector J3 sits under that wall (its contact row reaches r 17.6): the wall bridges over it.
    x0, y0, x1, y1 = F["parts"]["J3"]["courtyard"]
    ring = ring.cut(board_rect(x0 - J3_CLEAR, y0 - J3_CLEAR, x1 + J3_CLEAR, y1 + J3_CLEAR,
                               -1, F["fpc"]["height"] + 0.4))
    # ... and a single-perimeter wall round the panel's edge above it, so the arc stands on the bed when printed.
    ring = ring.fuse(sector(R_BORE, R_GPS_WALL, GPS_ARC[0] - 1, GPS_ARC[1] + 1, LEDGE_Z - 0.01, RING_TOP))
    return bc.largest_solid(ring.removeSplitter())


def make_cap():
    bx, by = pt(*bc.BUTTON["center"])
    z0 = bc.BUTTON["stem_height"] - CAP_SOCKET_DEPTH          # 4.0: the stem sits in a pocket
    z_top = Z_FACE + CAP_PROUD
    zf = z0 + CAP_FLANGE_T
    # Flange with a 45 degree top (it prints last, upside down), then the body up through the lid.
    profile = [(0, z0), (CAP_FLANGE_R, z0), (CAP_FLANGE_R, zf), (CAP_R, zf + (CAP_FLANGE_R - CAP_R)),
               (CAP_R, z_top - 0.6), (CAP_R - 0.6, z_top), (0, z_top)]
    pts = [V(bx + r, by, z) for r, z in profile] + [V(bx, by, z0)]
    cap = Part.Face(Part.makePolygon(pts)).revolve(V(bx, by, 0), V(0, 0, 1), 360)
    s = CAP_SOCKET / 2
    cap = cap.cut(Part.makeBox(CAP_SOCKET, CAP_SOCKET, CAP_SOCKET_DEPTH + 0.01, V(bx - s, by - s, z0 - 0.01)))
    return cap


# --- Hardware ---------------------------------------------------------------

def make_screw(px, py):
    head_h = (SCREW_HEAD_D - SCREW_D) / 2 / math.tan(math.radians(SCREW_HALF_ANGLE))
    # seated on the lid's seat (which starts 0.15 mm wider than the head), modelled 0.02 mm proud of it
    z_top = Z_HEAD - 0.13 / math.tan(math.radians(SCREW_HALF_ANGLE))
    head = Part.makeCone(SCREW_D / 2, SCREW_HEAD_D / 2, head_h, V(px, py, z_top - head_h))
    return head.fuse(cyl(SCREW_D / 2, z_top - SCREW_L, z_top - head_h + 0.01, px, py))


def make_pipe(px, py):
    return cyl(PIPE_D / 2, Z_PIPE, Z_FACE, px, py).fuse(cyl(PIPE_HEAD_D / 2, Z_FACE - PIPE_HEAD_T, Z_FACE, px, py))


def make_antenna():
    return sector(R_IN - FLEX_T, R_IN, FLEX_ARC[0], FLEX_ARC[1], FLEX_Z[0], FLEX_Z[1], steps=90)


def print_pose(name, shape):
    """The part turned the way it goes on the bed, sitting on Z = 0, centred on the origin."""
    s = shape.copy()
    if name in ("Lid", "Ring", "Cap", "Pipe1"):
        s.rotate(V(CX, CY, 0), V(1, 0, 0), 180)
    bb = s.BoundBox
    s.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, -bb.ZMin))
    return s


# --- Build and check ----------------------------------------------------------

def main():
    os.makedirs(OUT, exist_ok=True)
    doc = FreeCAD.newDocument(NAME)
    board = Part.read(os.path.join(bc.MECH, bc.NAME + ".step"))
    board.translate(V(0, 0, -T_BOARD))     # KiCad exports the PCB with its underside at Z 0
    shapes = {
        "Board": board, "Panel": bc.make_panel(), "Battery": bc.make_battery(), "Motor": bc.make_motor(),
        "Antenna": make_antenna(),
        "Base": make_base(), "Lid": make_lid(), "Ring": make_ring(), "Cap": make_cap(),
        "ProxyPlug": bc.make_ph_plug(), "ProxyCables": bc.make_notch_cables(), "ProxyFold": bc.make_fpc_fold(),
        "ProxyUSB": bc.make_usb_overmold(), "ProxyGPS": bc.make_gps_envelope(),
    }
    for i, (x, y) in enumerate(bc.BOLTS["points"]):
        px, py = pt(x, y)
        shapes["Screw%d" % (i + 1)] = make_screw(px, py)
    for i, (x, y) in enumerate(bc.LEDS["points"]):
        shapes["Pipe%d" % (i + 1)] = make_pipe(*pt(x, y))
    objs = {}
    for name, shape in shapes.items():
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        objs[name] = o

    printed = ("Base", "Lid", "Ring", "Cap") + tuple(n for n in shapes if n.startswith("Pipe"))
    hardware = tuple(n for n in shapes if n.startswith("Screw"))
    proxies = tuple(n for n in shapes if n.startswith("Proxy"))
    bad, close = 0, {}
    for i, part in enumerate(printed):
        for other in ("Board", "Panel", "Battery", "Motor", "Antenna") + hardware + proxies + printed[i + 1:]:
            common = objs[part].Shape.common(objs[other].Shape)
            vol = common.Volume if not common.isNull() else 0.0
            # The inserts are modelled as plain sleeves in a hole they melt into: only report them if they hit
            # anything but the base.
            # The screws form their own thread in the base's pilot holes: only report them if they hit anything else.
            if vol >= 0.001 and not (part == "Base" and other.startswith("Screw")):
                bad += 1
                print("overlap %-5s vs %-11s %8.3f mm^3  <-- CHECK" % (part, other, vol))
            near = bc.min_distance(objs[part].Shape, objs[other].Shape, REPORT_GAP)
            if near:
                key = (part, other.rstrip("0123456789"), round(near[0], 3))
                close.setdefault(key, [near[1], 0])[1] += 1
    for (part, kind, d), (p, n) in sorted(close.items(), key=lambda kv: kv[0][2]):
        print("gap %-5s vs %-11s %6.3f mm at (%6.1f, %6.1f, %5.1f)%s" % (
            part, kind + ("x%d" % n if n > 1 else ""), d, p.x, p.y, p.z, "  contact" if d < 1e-3 else ""))
    print("proto case: %.1f mm across, %.1f mm tall (face at Z %.1f, bottom at Z %.1f); %d interference(s)" % (
        2 * R_OUT, Z_FACE - Z_BOTTOM, Z_FACE, Z_BOTTOM, bad))

    out = os.path.join(OUT, NAME + ".FCStd")
    if os.path.exists(out):
        os.remove(out)
    doc.saveAs(out)
    for name in ("Base", "Lid", "Ring", "Cap", "Pipe1"):
        posed = print_pose(name, objs[name].Shape)
        mesh = MeshPart.meshFromShape(Shape=posed, LinearDeflection=0.01, AngularDeflection=math.radians(8),
                                      Relative=False)
        mesh.write(os.path.join(OUT, "%s_%s.stl" % (NAME, name.lower().rstrip("1"))))
        crossings = len(mesh.getSelfIntersections())
        bb = posed.BoundBox
        flag = "" if mesh.isSolid() and not crossings else "  <-- CHECK"
        print("mesh %-5s %6d facets, %s, %d self-intersection(s), %.1f x %.1f x %.1f mm on the bed, %.1f cm3%s" % (
            name, mesh.CountFacets, "closed" if mesh.isSolid() else "NOT closed", crossings,
            bb.XLength, bb.YLength, bb.ZLength, posed.Volume / 1000, flag))
    Import.export([objs[n] for n in printed], os.path.join(OUT, NAME + ".step"))
    print("wrote", out)


if os.path.basename(sys.argv[-1] if sys.argv else "") == "proto_case.py":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
