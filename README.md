# Finder Puck

> **Building a first pair?** Start with [PROTOTYPE.md](PROTOTYPE.md): the same board, ordered assembled, in a
> four-part FDM case with no seals that goes together in minutes. The sealed, aluminium-ready design below is the
> production route.

A pocket puck so two people can find each other in a loud, crowded place without phones. Each puck has GPS, a
compass and a LoRa radio (915 MHz, no cell service needed); the two swap positions and each shows a **radar-style
arrow and the distance** to the other on a round screen. A vibration motor pulses faster as you get closer, four
LEDs on the face strobe a "beacon me" pattern for the last few metres, and there is exactly one button.

![Case, closed](docs/case-closed.png)

76.4 mm across, 18.3 mm thick. Matte black body, orange anodised socket-cap bolts on the face that pass through
the PCB, a 10 mm orange button at 6 o'clock, a clear bezel around the crystal that the four beacon LEDs light from
below, and an orange index dot at 12 o'clock over the GPS patch, which looks through a 0.9 mm skin. The back
carries a debossed radar dial, the name and a 1 / 2 field. The case is designed to IP55 (dust protected, water
jets from any direction) with the USB-C door slid shut and the switch plug pushed home; see [Sealing (IP55)](#sealing-ip55).
[Build guide (PDF)](docs/finder_puck_build_guide.pdf).

![Board, component side](docs/pcb-front.png)

## Files

| Path | Contents |
|---|---|
| `finder_puck.kicad_pro` | KiCad 7 project (open this) |
| `finder_puck.kicad_sch` | Schematic ([PDF](docs/schematic.pdf)) |
| `finder_puck.kicad_pcb` | Routed 72 mm round 4-layer board (one edge notch for the battery lead) |
| `lib/finder_puck.kicad_sym`, `lib/finder_puck.pretty` | Project symbols, the panel connector's footprint and the motor-lead slot |
| `lib/3dmodels/` | 3D models (see "3D models" below) |
| `fab/finder_puck_gerbers.zip` | Gerbers and drill files |
| `fab/finder_puck_bom.csv`, `fab/finder_puck_cpl.csv` | Assembly BOM and placement (JLCPCB column names) |
| `mech/finder_puck.step`, `mech/finder_puck_features.json` | Populated board in 3D, and everything the case needs from it |
| `case/finder_puck_case.FCStd` | FreeCAD assembly: board, panel, crystal, battery, motor, antenna, bolts, inserts, shell, plate, ring, bezel, cap |
| `case/finder_puck_{shell,plate,ring,bezel,cap}.stl` | Print files; `case/finder_puck_case.step` for other CAD |
| `case/finder_puck_gaskets.svg` | 1:1 cutting template for the lid, crystal and door gaskets |
| `case/finder_puck_{door,switchplug}.stl` | The sliding USB-C door and the TPU switch plug |
| `docs/finder_puck_build_guide.pdf` | Step-by-step assembly guide (IKEA style) |
| `manual/` | The guide's content, renderer and layout scripts |
| `docs/finder_puck_render{,_pair,_back}.png` | Blender studio renders: the puck searching, the pair that found each other (beacons lit), the back |
| `case/export_meshes.py`, `case/render_blender.py` | Mesh export from the FreeCAD assembly, and the Blender scene behind the renders (see "Renders" below) |
| `tools/`, `case/build_case.py`, `case/render_case.py`, `regen.sh` | Generators for all of the above |
| `firmware/` | ESP32-S3 firmware (PlatformIO); see [firmware/README.md](firmware/README.md) |

## Parts

| Ref | Part | Job |
|---|---|---|
| U1 | ESP32-S3-WROOM-1-N8 | Brain; flashed over USB-C (native USB) |
| U2 | Ai-Thinker Ra-01H (SX1276, 803–930 MHz, LCSC C503593, placed by JLCPCB) + U.FL (J4) | LoRa link between the two pucks; the feed is a single pre-routed top-layer track |
| U3 | u-blox SAM-M10Q | GPS with built-in patch antenna, under the sky window |
| U4, U5 | LIS3DH + LIS2MDL | Tilt-compensated compass |
| J3 | HDGC 0.5K-DX-15PWB 15-pin 0.5 mm bottom-contact FPC connector (LCSC C2911841, placed by JLCPCB) | Takes the tail of the radar screen, a 1.28″ 240×240 GC9A01A round IPS panel (BuyDisplay ER-TFT1.28-3, no touch), folded under the glass |
| Q2, R13–R15 | Backlight driver | Two parallel white LEDs from the battery rail, PWM dimmed |
| LED1–LED4 | WS2812B-2020 | Beacon, up four light pipes into the translucent bezel |
| J5, Q1, D1 | Coin vibration motor and driver | Haptic pulse |
| U6, U7 | MCP73831 charger, AP2112K 3.3 V regulator | 1S LiPo on J2, charged from USB-C |
| SW1 | C&K PTS645 (5 mm stem), under the orange cap | Beacon / pair button |
| SW2, Q3, R22 | C&K PCM12 slide switch, AO3401A | On/off: the switch grounds the P-FET's gate, the FET carries the current |
| H1–H4 | 3.2 mm plated holes, 5.4 mm pads | The four case screws pass through them (M2.5 bolts in the sealed case, #4 thread-forming screws in the prototype) |
| H5 | 6.0 × 4.0 mm slot | Motor lead comes up through the board; a crimped JST SH housing passes it, so the motor can come pre-terminated |
| R21, R25, R26 | Dividers | Charger state and USB-present sensing, scaled to 3 V |
| TP1, TP2 | Test pads | UART0 TX/RX, reachable with the plate off |
| TP3–TP8 | Ø1.5 mm pogo pads on the back, 2.54 mm grid | 3V3, GND, USB D+ (top row, left to right from the front), USB D−, EN, IO0 (bottom row): flash and test a bare board on a fixture |

ESP32 pins: LoRa SPI on IO10–IO14 (NSS, MOSI, SCK, MISO, RST), DIO0/DIO1 on IO4/IO5. GPS UART on IO17 (to GPS)
and IO18 (from GPS). I2C on IO8 (SDA) / IO9 (SCL) for LIS3DH (0x18) and LIS2MDL (0x1E). **Display on its own SPI
bus: SCK IO40, MOSI IO41, CS IO42, D/C IO21, RST IO47, backlight PWM IO48.** LEDs IO38 (through 220 Ω), motor
IO7 (IO39 has a pull-up at reset and would run the motor during boot), button IO0, battery sense IO1 (half of
VSYS), LIS3DH INT1 IO2, charger state IO6 (high only when the cell is full), USB present IO15.

The panel's FPC pinout (1–15): GND, LEDK, LEDA, VDD, RS (D/C), CS, SCL, SDA, RESET, CTP_VDD, GND, then the touch
panel's RST, INT, SDA and SCL (unused, open on the board, like CTP_VDD). Folded under the glass the panel's pin 1
meets J3's pin 15, so J3 carries the same signals numbered the other way round. Run the display at 40–80 MHz
(never 26.67 or 13.33 MHz: a harmonic lands on GPS L1).

## How it goes together

Z = 0 is the top of the PCB.

- **Shell** (black): 1.8 mm floor with the radar dial, "FINDER PUCK" and a 1 / 2 field debossed into it, a bay
  for a 503450-class LiPo (34.5 × 52 × 5.3 mm, on 0.5 mm foam), a pocket for the 10 mm coin motor at 2 o'clock,
  four Ø8 mm bosses with M2.5 heat-set inserts, a rim ledge the board rests on (cut away between 12 and
  3 o'clock, where a 48 × 7 mm adhesive 915 MHz flex antenna is stuck to the inside of the wall, standing on
  edge just outside the board rather than lying under its ground plane), and a lanyard tunnel (Ø2.8 mm chord)
  through a thickening of the wall at 6 o'clock, and a finger scallop outside the switch slot (slot and scallop
  both stay below the rim, so the seam seal passes over them unbroken). The wall's top carries a 0.65 mm lap lip
  at its inner edge (r 35.8–36.45, overhanging the inside on a 45° underside, left out over the GPS module's
  corners and over the board notch) and, outside it, the 1.5 mm seat for the seam seal. A Ø1.6 blind hole in
  the scallop takes the switch plug's tether pin. Round the USB-C opening the wall is pocketed 1.1 mm deep
  (r 37.1) over 50° for the sliding door, with a groove at the pocket's bottom edge (the plate carries the top
  one) and a 1.2 mm sealing land round the opening, raised to r 37.35 with a lead-in step at both ends. The chord leaves
  the round wall at a grazing 16°, so both bore mouths are filleted (0.45 mm) rather than left as knife edges
  for the cord to saw on.
- **Board** sits on the ledge (a 2 mm rim with a 45° underside); the motor lead comes up through the H5 slot next to J5,
  and the battery lead and the antenna pigtail come up through a 4.5 mm notch in the board edge at 304°. J2 sits
  5.6 mm from the wall so the PH plug fits in front of it.
- **Ring** (black): a short cup standing on the board on a 0.5 mm foam ring. Its 0.85 mm wall (Ø36.3 bore,
  0.35 mm around the panel) is open at 6 o'clock where the panel's chin and the folded FPC pass, and starts
  3.6 mm up over the ESP32 can. The panel drops in from above onto the ledge 4.0 mm above the board. The ring
  is modelled 0.25 mm into the foam, so the bolted stack always preloads it. Over the GPS module (64–116°) the
  wall is a single 0.45 mm perimeter (outer face at r 18.6), 0.6 mm from the module at its widest: the SAM-M10Q
  data sheet (UBX-22013293, table 19) gives 15.4–15.6 mm over the whole height, 5.8–6.8 mm tall, with
  de-paneling tabs of up to 0.3 mm at the PCB corners. u-blox's own STEP draws the patch 0.5 mm narrower than
  the drawing does, so the drawing is what the case is built to.
- **Bezel** (clear resin): a 0.3 mm foam gasket sits on the panel's glass, the Ø37.5 × 1.0 mm flat mineral
  crystal rests on the ring's top, and the bezel sits over both: a skirt around the ring top locates it (0.25 mm
  radial), its seat holds the crystal (0.25 mm radial), its lip (Ø34.8 window, flared to Ø43.4) overlaps the
  glass by 0.2 mm and is the visible dial ring, pressing a 0.3 mm die-cut foam ring (Ø35.2–37.2) onto the
  crystal's edge, and its 0.5 mm flange under the plate skin, which runs all the way round, is what the bolts
  clamp, through a die-cut lid gasket. The flange has a lobe at 6 o'clock that carries the button bore's sleeve
  (down to Z 5.2, with a 0.4 mm lead-in, for the cap's O-ring) and a tab out to the charge LED with a Ø1.2 mm
  light pipe up through the skin to the face (Ø1.6 below the flange, 0.3 mm above the LED). Four Ø3 mm light
  pipes hang from the flange to 0.3 mm above the WS2812s, so the whole lip glows when the beacon runs. Over the
  GPS module (12 o'clock, 64–116°) the ring wall is thinned and nothing of the bezel beyond r 18.7 comes below
  the flange (Z 7.0, 0.2 mm over the tallest module). The ring used to be one part; a panel cannot be fitted past a ledge below it and a lip above it, hence the split. `LIP_PROUD`
  raises the lip's top above the face (default 0, see "Seeing the beacon from the side").
- **Plate** (black): skin 1.6 mm, face at Z 8.6, Ø8 bosses down to the board (they, not the rim, are the datum:
  the 1.5 mm skirt stops 0.6 mm above the shell's rim, the gap the 1.0 mm foam seal is squeezed into), Ø5.2
  counterbores so the orange M2.5 × 12 socket-cap heads sit 0.2 mm proud on a 0.5 mm nylon washer (Ø3.0 bores,
  Ø2.8 holes in the board), the Ø44 bezel opening (0.3 mm reveal) with a pocket 0.7 mm deep under
  the skin for the bezel's flange and the lid gasket, the skin thinned to 0.9 mm over the GPS module out to the
  wall (`GPS_WINDOW = "open"` in `build_case.py` cuts it open instead), a blind Ø1.8 × 0.6 mm hole in that cover
  at 12 o'clock for a glued orange 1.75 mm filament stub, the Ø10.6 button bore (the bezel's sleeve continues
  it), a Ø1.4 bore for the charge-LED pipe, a 1.2 mm dimple beside the switch slot marking its ON end (towards 9 o'clock, away from the
  button: the PCM12 closes terminals 1–2 with the knob at the terminal-1 end, and terminal 1 is the grounded
  one), and the 13.5 × 7.5 mm USB-C opening shared with the shell at the parting line.
- **Cap** (orange): Ø10, 1.5 mm proud, 1.0 mm edge radius, a Ø11.8 flange captive 0.1 mm under the bezel's
  sleeve (so the cap goes on before the bezel; the flange's underside is a 45° cone that keeps 0.35 mm off the
  panel's FPC where it folds back under the panel beside the button), a
  groove for a 9 × 1 mm silicone O-ring that seals against the sleeve's bore (0.8 mm gland, 20 % squeeze;
  the groove's upper wall is 45° so it prints pocket down), and a square pocket that sits on the PTS645 stem
  (a dot of glue keeps it there).
- **USB-C door** (black): a 0.6 mm curved door, 16.7 mm wide, that slides 24.5° round the wall in its pocket,
  flush with the wall (0.05 mm proud, three grip ribs), held by tongues in the two grooves, so it is captive
  once the plate is on. A die-cut 0.5 mm closed-cell foam frame on its inside rides 0.05 mm clear of the pocket
  floor while it slides and is squeezed to 0.3 mm (40 %) on the land when it is shut: a sliding seal that only
  compresses at the end of its travel, so it doesn't drag or wear. Shut is towards 3 o'clock (the pocket's end
  stops it over the land); open uncovers the whole USB-C plug overmold.
- **Switch plug** (TPU 85A–95A): its body fills the switch slot 0.1 mm oversize, 0.14 mm clear of the knob, its
  flange lies on the scallop floor, with a grip ridge and a strap to a pin glued into the shell. Lift it to
  switch on or off.
- **Bolt path:** head → nylon washer → plate boss → PCB (plated, grounded 5.4 mm pad on both sides) → shell boss → insert.
  Hand-tighten only; aluminium hex sockets strip. The bolts, inserts and index stub are in the FreeCAD model.

`build_case.py` places every opening from the board's feature file and checks the seven printed parts against the
populated board, panel, crystal, battery, motor, antenna, bolts, washers, inserts, the seam seal, the O-ring, the
door, crystal and lid gaskets and each other, and against proxies
for what the board model lacks: the mated battery plug (a 6.85 × 5.8 × 4.5 mm PHR-2 housing standing 2 mm out
of J2's mouth, 2.3 mm from the wall), the two battery wires and the pigtail standing side by side in the
notch, the FPC's loop outside the panel chin (a half-round from the board up to where the tail leaves the glass,
5.25 mm, the most the loop can take: the real one folds back under the panel from about 3.6 mm up), a USB-C plug's 12.35 × 6.5 mm overmold and the GPS
module at its data-sheet limits (15.6 mm square, 6.8 mm tall, 0.3 mm de-paneling tabs at the PCB corners). The
result must be 0 interferences. The switch plug's 0.1 mm squeeze into its slot is designed, so it is listed as a
`squeeze` line rather than counted. The closed door is not checked against the cable-overmold proxy, since the
two are never there at once; instead the door is also built slid open and checked against the shell, plate, seal
and the overmold (the `door open` lines: no overlap, and more than 1 mm from the overmold). It also lists every printed-vs-other pair closer than
0.3 mm with the nearest point (the `gap` lines); today that list is exactly the designed seats and fits and
nothing else:

| Gap | Pairs |
|---|---|
| contact | board on the shell ledge, motor in its pocket, antenna on the wall, plate bosses on the board, washers under the bolt heads in the counterbores, the seal between the shell rim and the plate skirt, the O-ring in the cap's groove and the bezel's sleeve, the door's gasket between the door and the land, the lid gasket between the bezel flange and the plate, the crystal gasket between the crystal and the lip, panel and crystal on the ring, bezel on the ring top, index stub on the bottom of its hole |
| 0.025 mm | index stub in its hole (glued) |
| 0.05 mm | the door in its pocket and its tongues in the grooves, the door over the seal's end |
| 0.1 mm | cap flange under the sleeve, cap pocket over the button body, charge-LED pipe in its bore |
| 0.14 mm | switch plug over the switch knob |
| 0.2 mm | shell lap lip under the plate, bezel over the panel (the compressed gasket), bezel over the crystal (its gasket), bezel flange over the GPS module at its tallest, USB-C plug overmold under the plate |
| 0.25 mm | bolt shanks in the plate bores, ring foot over the board (the compressed foam ring) |
| 0.3 mm | cap in the plate's bore |

Print the shell upright, the ring upside down (top face on the bed; slow the perimeters under its
0.85 mm ledge, and let the slicer print the single-perimeter 0.45 mm wall over the GPS arc as a thin wall), the
plate face down and the cap pocket down, the door standing on its edge, and the switch plug in TPU (85A–95A)
standing on its strap end. The
outer edges on the bed are 45° chamfers. The bezel's flange is a horizontal shelf whichever way up it goes and its fits are 0.25 mm, so
print it in clear resin (SLA); FDM needs supports under the flange and will not make clean light pipes.

### Seeing the beacon from the side

The four WS2812s light the bezel lip from below and the lip is flush with the face, so the beacon only shows
from above ([side view](docs/case-side.png)). Three ways to show it from the side were weighed:

- **Lip standing proud** (`LIP_PROUD` in `build_case.py`, default 0): the lip's top rises 1.5–2 mm above the
  plate, a glowing clear ring visible from every direction, level with the orange cap (also 1.5 mm proud). No
  new part, no change to the board, the plate or the bolt sandwich, and the puck is no taller than it already
  is at the cap. Costs: the glass then sits 3.4 mm instead of 1.9 mm below the lip's top, so the lip's inner
  edge hides the outer 1.2 mm of the active area beyond about 19° off-axis (32° today) unless that edge gets
  a 45° chamfer, which would also catch more light; and the resin lip shares the first hit in a face-down
  drop with the cap. 1.5 mm is enough; 2 mm looks like a crown.
- **Smoke-PETG plate:** a 1.6 mm dark translucent skin would show four faint spots over the LEDs and a halo
  round the opening from above, but the plate's outer wall is 14 mm from the LEDs with the ring, the flange
  and the board in between, so nothing useful reaches the side; and the plate stops being matte black and
  ghosts the inside. Rejected.
- **Translucent band at the parting line** (a clear lap lip, or a sixth part): the same light-path problem
  plus a multi-material print or another part. Rejected.

Recommendation: `LIP_PROUD = 1.5` with the inner edge chamfered, if the beacon should be seen from the side;
the default build keeps the flush lip, so the look the owner chose is unchanged until that one constant is set.

## Sealing (IP55)

IP55 is dust protected (no harmful deposit) and water jets from any direction (IEC 60529: a 6.3 mm nozzle,
12.5 l/min from 2.5–3 m, at least 3 minutes). Every way in from outside ends at one of these:

| Path | Seal |
|---|---|
| Shell-to-plate seam | 1.0 mm closed-cell foam (EPDM, neoprene or PORON), 1.4 mm wide, on the shell's rim under the plate's 1.5 mm skirt, squeezed to 0.6 mm (40 %) by the bolted stack. The plate's bosses stay the datum, so the squeeze does not depend on how hard the bolts are done up. At the door it runs out to the pocket floor and the land, and it is open only across the USB-C opening itself, inside the door's gasket |
| USB-C opening | Sliding door: a die-cut 0.5 mm closed-cell foam frame on its inside, squeezed 40 % on a raised land round the opening when shut (and clear of the pocket while sliding) |
| Switch slot | TPU plug in the scallop; the slot no longer reaches the seam |
| Button | 9 × 1 mm silicone O-ring on the cap, in the bezel's sleeve (grease it) |
| Bolt bores | DIN 433 M2.5 nylon washer under each head; the insert holes in the shell are blind |
| Crystal | die-cut 0.3 mm closed-cell foam ring on its edge, squeezed to 0.2 mm under the bezel's lip |
| Bezel to plate | die-cut 0.3 mm closed-cell foam lid gasket on the bezel's flange, squeezed to 0.2 mm under the plate's pocket ceiling. It rings the opening and runs round the button bore (1.5 mm web) and the charge-LED pipe (1.1 mm web), so water down either bore stops at it |
| Charge LED | a light pipe on the bezel, up through the skin: sealed by the lid gasket round it, not by a hole in the plate |
| Index stub | glued into a blind hole, 0.3 mm of skin under it |
| GPS window | the 0.9 mm skin (`GPS_WINDOW = "open"` cuts a hole and is not sealed; the build prints a CHECK) |
| Lanyard tunnel | a bore through solid wall, not into the case |

Nothing is glued or potted: the lid (plate, bezel, crystal, cap) comes off as one piece with the four bolts, so
the panel stays reachable, and the gaskets are cut again from the 1:1 template `case/finder_puck_gaskets.svg`
(lid and crystal gaskets, and the door's frame flat) when they take a set. The crystal gasket, the lid gasket and
the 0.5 mm foam ring under the ring are squeezed in series by the bolted stack (the plate's bosses fix the total),
so the two gaskets want a soft, low-set foam (PORON or a soft PE/EPDM) at least as soft as the foam ring; a
black crystal gasket shows as a thin dark line through the clear lip, a white or clear one does not. Nothing has been tested yet: the rating is what the design aims at. To check a built puck, put a
dry tissue inside, close it, and spray it from 2.5–3 m with a hose and a 6.3 mm nozzle (a 12.5 l/min flow)
for 3 minutes, turning it to reach every face, then open it; for dust, shake it in a bag of talc. The design
has no pressure vent: a sealed puck that goes from a hot car into cold water pulls a little vacuum, so if
water gets in only after big temperature swings, an adhesive ePTFE vent over a small hole in the floor is the
next step.

## Renders

![Finder puck, rendered](docs/finder_puck_render.png)

![Two pucks that have found each other](docs/finder_puck_render_pair.png)

Made in Blender 3.5 (Cycles, Metal GPU) from the FreeCAD assembly. `regen.sh` does not run this, because it takes
5 to 13 minutes a view on the M4 (the back view is the slowest):

    MESH_DIR=case/blender_mesh /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd case/export_meshes.py
    blender -b --python case/render_blender.py -- hero,pair,back 512 2400

The screen graphics, the cord and the cord lock exist only in the Blender scene. Each view is also saved as
`case/blender_mesh/finder_puck_<view>.blend` for hand tweaking. The hero's rim light is placed from the camera's
mirror angle off the crystal; move that camera and the light's reflection slides onto the screen.

## 3D models

Real models now cover the parts that used to be boxes:

| Part | Model | Source and licence |
|---|---|---|
| ESP32-S3-WROOM-1 | `ESP32-S3-WROOM-1.step` | KiCad library (gitlab.com/kicad/libraries/kicad-packages3D), CC-BY-SA 4.0 with the KiCad design exception |
| SAM-M8Q/M10Q | `ublox_SAM-M8Q.step` | SparkFun KiCad libraries, CC BY 4.0 (offset to KiCad's footprint); `ref/ublox_SAM_official.step` is u-blox's own geometry for cross-checking |
| USB-C HRO TYPE-C-31-M-12 | `USB_C_Receptacle_HRO_TYPE-C-31-M-12.step` | SparkFun, CC BY 4.0 |
| WS2812B-2020 | `LED_WS2812B-2020_PLCC4_2.0x2.0mm.step` | SparkFun, CC BY 4.0 |
| PTS645 button, U.FL, passives | KiCad 7's own library | shipped with KiCad |
| Ra-01H, JST PH, JST SH, J3 (FPC connector) | generated by `tools/make_models.py` | correct outline and height, plain shapes |

Each model's position was checked by exporting a test board and measuring where the solid lands relative to its
footprint. `make_models.py` refuses to overwrite a real model.

## Checks

- Generator: the schematic netlist is checked pin by pin against the parts list; the board layout is checked for
  parts taller than 3.5 mm under the panel, parts in the panel tail's way (none where it drops into J3, none
  taller than the LoRa can under its run, none over 3 mm under its loop outside the chin), and parts under the
  case bosses.
- Board: DRC must report no violations and 0 unconnected (the generator prints it). The design rules are verified
  after loading; if they are not the project's, the build stops.
- Schematic: run ERC in KiCad (Inspect → Electrical Rules Checker); KiCad 7 has no command-line ERC.
- Case: 0 mm³ interference, printed in `build_case.py`'s output, followed by the `gap` list (every printed-vs-other
  pair closer than 0.3 mm, which should be the designed seats and fits only) and a `mesh` line per STL (closed,
  no self-intersections).

## Before ordering

- **Nothing has been built yet.** The firmware in [`firmware/`](firmware) drives the GC9A01 and
  builds, but hasn't run on hardware. Its README lists what still needs checking on a real board.
- **Panel and its connector:** the panel is BuyDisplay's ER-TFT1.28-3 without touch
  ([datasheet](https://www.buydisplay.com/download/manual/ER-TFT1.28-3_Datasheet.pdf): drawing p. 6, pinout p. 8).
  Its 15-pin 0.5 mm tail plugs into J3, an HDGC 0.5K-DX-15PWB bottom-contact connector with a flip lid that
  JLCPCB stocks and places (C2911841, [drawing](https://www.lcsc.com/datasheet/C2911841.pdf)), so nothing on the
  board is soldered by hand. Checked against both drawings on 2026-12-04, so no sample panel is needed before the
  boards are ordered:
  - *Contact face and pin 1:* the tail's contacts are on the display side, and pin 1 is on the 3 o'clock side with
    the chin at 6 o'clock. Folded flat under the glass the contacts face the board (hence a bottom-contact
    connector) and pin 1 stays at 3 o'clock, where it meets J3's pin 15 (`FPC_PIN1_ON`). BuyDisplay's photo of
    the same tail, unfolded, in a top-contact connector on its own carrier board agrees.
  - *Tail:* 40.0 ± 0.5 mm from the chin to the end; 8.0 mm wide and 0.3 mm thick at the end, which is what J3
    takes, with 3.6 mm of exposed contacts on a 5 mm stiffener (J3's drawing asks for 4.0 on 6.0: its contacts
    touch well inside that). The narrow part is centred 0.75 mm off the panel's axis towards pin 15, and so is J3.
  - *Path:* the tail folds back under the glass outside the chin, runs just under the panel over the LoRa module
    and drops into J3's mouth near 12 o'clock. The LoRa module moved 2 mm towards 6 o'clock to give that drop
    3.4 mm with nothing in it, so the tail bends at about 2 mm radius. From chin to plug the path takes 38.1 mm;
    the 1.4–2.4 mm left over stays in the loop outside the chin, which the case's fold proxy covers.
  - *Over the LoRa module:* the tail's underside carries a capacitor and six bare touch pads, which land over the
    Ra-01H's can with about 0.6 mm to spare. A layer of Kapton tape on the can keeps them off the metal.
  - *Beside the GPS:* J3's contact row is 1.7 mm from the GPS module and the display's SPI lines pass it. Keep the
    display clock as above, and on the first boards compare the GPS's C/N0 with the screen updating and blank.
  - *Backlight:* two LEDs, 2.9–3.1 V, 30 mA (40 mA at most) together, so R13 is 33 Ω: at most 39 mA from a full cell.
- **GPS footprint:** the SAM-M10Q sits on KiCad's SAM-M8Q footprint, which u-blox lists as pin-compatible.
  The panel's metal frame is closer to the module than u-blox likes (a few dB of margin); the open window compensates.
- **Battery polarity:** J2 pin 1 is `+`. Many LiPo leads are wired the other way round; check with a meter.
- **Antenna:** an adhesive flex antenna for 915 MHz no larger than 48 × 7 mm with a U.FL pigtail of at least
  100 mm (2J 2JF0515P, 39.9 × 7 mm, fits); its cable end goes at 3 o'clock and the pigtail runs along the floor to
  the notch at 304° and up to J4. Always connect it to J4 before the radio transmits.
- **Factory parts:** the LoRa module is the Ai-Thinker Ra-01H (C503593, an extended part JLCPCB stocks), so
  nothing is consigned. The SAM-M10Q (C5443880) was out of stock at JLCPCB on 2026-12-04, and so was the
  SAM-M8Q. For the first order it is pre-ordered through JLCPCB's parts pre-order and the assembly waits for it;
  otherwise set U3 to "Do not place" and solder a distributor's module by hand with hot air (LGA, pads under the
  body). The BOM's
  LCSC column is filled for everything else: the named parts, and the passives by value and package (Samsung
  MLCCs and UNI-ROYAL 1 % resistors, checked on jlcpcb.com on 2026-10-20; R13's 33 Ω 0805 is C17634, checked on
  2026-12-04). All are JLCPCB basic parts except the 150 kΩ 0402 (C25755), which has no basic equivalent, and the
  connectors, LEDs and ICs, which are extended. The ESP32-S3 module, the two LGA sensors and the WS2812B-2020s are Standard PCBA
  only, so JLCPCB does not offer its Economic service for this board.
- **Placement file:** JLCPCB places each part by its own (EasyEDA) footprint for the LCSC number, whose zero
  rotation and origin differ from KiCad's for some parts. `CPL_FIX` in `tools/puck_board.py` corrects them per
  footprint: SOT-23 180°, SOT-23-5 −90°, the Ra-01H −90°, the LIS2MDL −90°, the USB-C origin 1.57 mm back
  towards its pins and the ESP32-S3 origin 3.65 mm towards its pad field. These were derived on 2026-12-04 by
  matching the pads of JLCPCB's footprint for every LCSC part in the BOM against this board's pads by pin number;
  with them every assembled part lands within 0.25 mm of its pads with pin 1 where the board has it (D2, J4 and
  SW1 number their pins differently there and were checked by pin name and shape). The older JLCKicadTools
  table (SOT-23 −90°, USB-C 180°, WS2812B-2020 90°, JST PH 180°) puts the transistors, USB-C, LEDs and both JST
  connectors wrong for these parts. The corrections belong to the LCSC parts, not the packages: re-derive a
  line when a part number changes. Gerbers, drills and the CPL share the drill/place origin. Order with
  JLCPCB's standard 0.3 mm minimum via hole (the vias are 0.3/0.5 mm) and edge rails that JLCPCB adds and
  removes before delivery; tell them the switch knob (2 mm at 245°) and the USB-C shell protrude past the round
  outline and that the notch at 304° is intended.
- **Bolts:** M2.5 × 12 socket cap, aluminium (non-magnetic, matters for the compass 7 mm from one of them),
  into Ruthex RX-M2.5x5.7 inserts (Ø4.6 knurl, 4.0 mm hole; the shell has 4.2). Print a hole coupon
  (4.1/4.2/4.3 mm) before trusting the insert holes.
- **Factory assembly:** with `CPL_FIX` the preview should need no turns. Still check pin 1 of U1–U7, the
  LEDs' marked corner, Q1–Q3 and the connectors before paying; if one is wrong, fix its line in `CPL_FIX` and
  regenerate rather than turning it in the preview, so the next order gets it too. J3, the panel connector, is
  placed with the rest: its footprint is LCSC's own, so it needs no `CPL_FIX` line, and its pin 1 is at the 9 o'clock
  end. TP1–TP8 and H1–H5 are not parts. Match parts by the manufacturer numbers in the BOM.
- **Crystal:** Ø37.5 × 1.0 mm flat mineral watch crystal (sold in 0.1 mm steps); it bears on a 0.6 mm land.
- **Battery:** a 503450 cell with 28 AWG leads (the notch and the bay above the cell are sized for that); put a
  0.2 mm PET or Kapton sheet between the cell and the board.

## Shopping list

Everything the puck needs that is not on the JLCPCB-assembled board, for two pucks plus spares. Prices are rough
US dollars per unit or pack as listed on 2026-10-22, before shipping, tax and duty. Stock moves, so check it at
order time. AliExpress and Amazon listings go stale; the first column is the spec to buy against.

Everything can be ordered with the boards, the panels included: their pinout, pin 1 side and tail were checked
against the maker's drawing (see "Before ordering"). The AliExpress lines take longest.

| Part (buy to this spec) | Source | Qty | ~Unit | Lead time | Check when it arrives |
|---|---|---|---|---|---|
| 1.28″ GC9A01A round IPS panel, 240×240, no touch panel, 15-pin 0.5 mm plug-in FPC | [BuyDisplay ER-TFT1.28-3](https://www.buydisplay.com/1-28-inch-tft-lcd-display-240x240-round-circle-screen-for-smart-watch): pick the version without a touch panel. Its tail plugs into J3. Panels with a solder tail (DisplayModule DM-TFTR128-446), an 18-pin tail 70 mm long (DM-TFTR128-466/467, Midas MDT0128AIS-SPI, Winstar WF0128B) or a carrier board do not fit | 3 | $4.67 | 1–2 weeks | The tail ends 8.0 mm wide, with 15 contacts on the display side |
| Ø37.5 × 1.0 mm flat mineral watch crystal | [Esslinger 201100](https://www.esslinger.com/watch-crystal-flat-round-standard-mineral-glass-crystal-1mm-thick/), size 37.5 mm (sold in 0.1 mm steps), or [AliExpress 1005003243322308](https://www.aliexpress.com/item/1005003243322308.html), 37.5 mm | 3 | $1.65 | About a week (ships from the US) | Calipers: 37.2–37.8 mm across (the bezel seat is Ø38.0, the land starts at Ø36.3) and 1.0 mm thick |
| 1S LiPo, 503450 class, at most 34.5 × 52 × 5.3 mm with its protection board, 28 AWG leads about 50 mm long, JST PH 2.0 plug | Amazon [AKZYTUE 503450 1000 mAh](https://www.amazon.com/dp/B0GHR5J34D) (5 × 34 × 52 mm, protection board, PH 2.0, 50 mm leads). Mouser has no 503450 cell, and SparkFun's 1 Ah cell (PRT-13813, at DigiKey) is 5.9 mm thick and obsolete | 3 | $8 | 3–7 days | Meter the plug: `+` must land on J2 pin 1 (marked `+` on the board). If it is reversed, lift each latch with a needle and swap the two crimps |
| Ø10 mm coin vibration motor, at most 3.4 mm thick, wire leads | [Mouser 485-1201](https://www.mouser.com/ProductDetail/485-1201) (Adafruit 1201, Ø10 × 2.7 mm; also DigiKey 1528-1177-ND) | 3 | $1.95 | In stock, 2–5 days | No more than 3.4 mm thick including its adhesive pad |
| JST SH 1.0 mm 2-pin plug for the motor | [Mouser 306-ASSHSSH28K152](https://www.mouser.com/ProductDetail/306-ASSHSSH28K152) (pre-crimped SH lead, 28 AWG, 152 mm, a contact at each end: cut it in half for one motor) and [306-SHR-02V-S-B](https://www.mouser.com/ProductDetail/306-SHR-02V-S-B) housings, plus 1 mm heat-shrink. Crimped and housed before assembly: the plug passes the 6 × 4 mm slot H5 | 4 leads, 5 housings | $0.49, $0.10 | In stock, 2–5 days | Tug each contact once it clicks into the housing |
| 915 MHz adhesive flex antenna, no larger than 48 × 7 mm, U.FL pigtail of at least 100 mm | 2J 2JF0515P ([datasheet](https://www.2j-antennas.com/media/original/datasheets/2jf0515p.pdf), 39.9 × 7 mm) as [BIPOM 2JF0515P-010MC137-UFL](https://www.bipom.com/products/us/4388674.html) (100 mm of 1.37 mm cable). DigiKey and Mouser don't list it; the flex DigiKey offers first, Molex 211140, is 38 × 10 mm, too tall for the 7 mm strip of wall | 3 | $9 | 1–2 weeks | The plug is U.FL (MHF1) and clicks onto J4; the flex is no larger than 48 × 7 mm |
| M2.5 × 12 socket-head cap screw (DIN 912), orange anodised aluminium | [AliExpress 1005006166415294](https://www.aliexpress.com/item/1005006166415294.html): pick m2.5x12 and orange, 10 a lot | 20 (8 used; aluminium sockets strip) | $2.30 for 10 | 2–3 weeks | A magnet does not pick them up (the compass is 7 mm from one) |
| Heat-set insert, Ruthex RX-M2.5x5.7 | [3DJake, 70 pieces](https://www.3djake.com/ruthex/threaded-insert-m25-70-pieces) | 1 pack (8 used) | $8.50 | 1–2 weeks (ships from Austria) | Set one in each hole of the 4.1/4.2/4.3 mm coupon first |
| Foam, 0.5 mm, one adhesive side, at least 40 mm wide (battery pad, foam ring) | [AliExpress 1005006215361137](https://www.aliexpress.com/item/1005006215361137.html): black EVA, pick 0.5 mm × 50 mm (5 m) | 1 roll | $4 | 2–3 weeks | Calipers under light pressure: 0.4–0.6 mm |
| Foam, 0.3 mm (gasket) | [AliExpress 1005006827632734](https://www.aliexpress.com/item/1005006827632734.html): Amaoe 0.3 mm PE foam tape, 10 mm wide. No wider 0.3 mm foam with one adhesive side turned up; this one is double-sided, so leave the top liner on, and cut the ring as four quarter-arcs, which fit the 10 mm width | 1 roll | $3 | 2–3 weeks | Calipers: 0.25–0.35 mm |
| 0.2 mm PET or Kapton sheet (insulation, 36 × 52 mm) | [AliExpress 1005006263159926](https://www.aliexpress.com/item/1005006263159926.html): clear PET, pick "A4 Thick 0.2mm 10PCS" | 1 pack | $7 | 2–3 weeks | 0.15–0.25 mm thick (the bay leaves 0.5 mm above the cell) |
| Ø2.5 mm cord, orange, 300 mm a puck | [AliExpress 32991846600](https://www.aliexpress.com/item/32991846600.html): 2.5 mm paracord in orange (it has a reflective tracer), 20 m | 1 | $1.30 | 2–3 weeks | No more than 2.6 mm across, so it threads the Ø2.8 mm tunnel (melt the ends to a point) |
| 1.75 mm filament: orange (cap, index stub) and matte black (shell, plate, ring) | [Bambu Lab PLA Matte](https://us.store.bambulab.com/products/pla-matte) in Mandarin Orange and Charcoal, or any matte PLA; PETG if the puck may sit in a hot car. Two pucks take about 50 g of black and 2 g of orange | 1 spool each | $20 | A few days | A 1.75 mm offcut of the orange slides into the Ø1.8 mm index hole |
| Closed-cell foam sheet, 1.0 mm and 0.5 mm, one adhesive side (seam seal: a 1.4 mm wide ring, Ø73.5–76.3 mm, cut with a compass cutter; door gasket: a 15.9 × 9.4 mm frame with a 13.7 × 7.2 mm hole) | EPDM, neoprene or PORON foam; not yet sourced, buy to the spec | 1 sheet | | | 1.0 mm under light pressure, closed cell (it does not soak up water) |
| O-ring 9 × 1 mm (ID × section), silicone (button) | Any metric O-ring kit or seller; not yet sourced | 4 | | | 1.0 mm section; it sits in the cap's groove without stretching |
| Nylon washer DIN 433 M2.5 (2.7 × 5 × 0.5 mm) | Any; not yet sourced | 10 | | | At most 5.0 mm across (the counterbore is Ø5.2) and 0.5 mm thick |
| TPU filament 85A–95A, black (the switch plug) | Any; under 1 g a puck | 1 spool or offcut | | | |
| Closed-cell foam sheet, 0.3 mm, soft and low-set, one adhesive side, at least 75 × 60 mm (crystal and lid gaskets, cut along `case/finder_puck_gaskets.svg`) | PORON or a soft PE/EPDM foam; not yet sourced, buy to the spec (the 10 mm wide PE tape for the panel gasket is too narrow for the lid gasket) | 1 sheet | | | 0.25–0.35 mm under light pressure, softer than the 0.5 mm foam ring |
| Silicone grease (O-ring) | Any | 1 | | | |
| Bezel in clear SLA resin | [JLC3DP](https://jlc3dp.com/3d-printing-quote): upload `case/finder_puck_bezel.stl` (1.5 cm³, 52 × 49 × 7 mm) in [8001 resin](https://jlc3dp.com/help/article/photosensitive-8001-resin), Transparent (sanded and oiled by default). Order it with the boards to share the shipping; any SLA bureau with a clear resin will do | 3 | $3–6 (get a quote) | About 3 days to print, then shipping | Dry-fit it over a printed ring with the crystal: the skirt locates and the crystal drops into its seat (JLC3DP quotes ±0.2 mm, the fits are 0.25 mm) |

Rough total: about $215 of parts for two pucks with these spares, or $255 with both filament spools, plus
roughly $40–60 of shipping across the separate orders. The three radio modules are a third of it. The Mouser lines
(radio, motors, SH parts) make one order and the AliExpress lines another. The tools are listed in the build
guide; the pre-crimped SH leads mean no crimper is needed. The sealing parts (foam, O-rings, nylon washers, TPU)
are not priced yet and are not in that total.

## Build guide

`docs/finder_puck_build_guide.pdf` is the assembly manual: cover, parts, tools, sixteen picture steps and a back
page, in the style of the R+D build guides. It is generated:

- `manual/manual_steps.py` holds the content: parts with quantities, tools, and each step's scene, arrows,
  magnifier call-outs and one-line note.
- `manual/render_manual.py` runs in the FreeCAD GUI, opens the case assembly, adds the foam, gasket, flex and cord
  as temporary solids, renders every card, step and zoom (grey parts, new parts in teal, flat shading with edges)
  and writes `manual/img/scenes.json` with the pixel position of each named anchor point.
- `manual/build_manual.py` lays the pages out as A4 HTML (absolute millimetre positions, DejaVu Sans, the arrows and
  round call-outs drawn as SVG on top of the pictures) and prints the PDF with headless Google Chrome.

`BRAND` in `manual_steps.py` sets the logo, support address and documentation link; a `docs_url` also adds a QR
code (`manual/qr.swift`, macOS's own generator).

## Review follow-up (2026-10-20)

What the second review pass left open, and what was done:

- **Interference model:** proxies for the mated battery plug, the cables in the notch, the FPC fold, the USB
  plug's overmold and the GPS module at its limits, plus the `gap` report of every printed-vs-other pair
  closer than 0.3 mm (17 pairs, all designed seats and fits, listed above; no proxy comes within 0.3 mm).
- **Ring over the GPS module:** the wall's outer face over the GPS arc moved from r 18.8 to 18.6 (0.45 mm wall,
  0.6 mm to a module at the data sheet's 15.6 mm maximum), and the bezel's GPS cut now starts at r 18.7 instead
  of 19.0 (0.5 mm to that module edge at the lip). Sized to the SAM-M10Q data sheet's table 19, not to the STEP
  models, which draw the patch narrower.
- **Lanyard mouths:** filleted 0.45 mm (the generator validates OCC's fillet and prints the radius it took; the
  STLs are now meshed at 0.01 mm and checked for self-intersections, which the coarser mesh produced there).
- **Beacon from the side:** evaluated above; `LIP_PROUD` added, default 0.
- **BOM:** LCSC numbers for all passives, D2, J2 and J5; rotation corrections re-checked (JST SH not in the
  table, assumed).
- **Firmware README:** the switch's ON direction and the IO7 motor pin are documented; `pio run` builds.
- **Previews:** `docs/case-side.png` (side view) added; the proxies stay hidden in every render.

## Regenerating

```bash
FREEROUTING_JAR=/path/to/freerouting-1.9.0.jar ./regen.sh       # board, 3D export, case, previews, build guide
./regen.sh --case-only                                           # just the case, previews and guide
```

The generator needs KiCad 7, the [Freerouting 1.9.0](https://github.com/freerouting/freerouting/releases/tag/v1.9.0)
jar (Java 17+, opens a window while it routes) and FreeCAD 1.1. Do not run other KiCad scripts in this folder
while it works: a concurrent run can overwrite the project file's design rules mid-build (the build now detects
that and stops). Routes differ between runs. Once you edit the design in KiCad or FreeCAD by hand, stop using the
generator, because it overwrites the files.

For interactive work, FreeCAD has the **KiCad StepUp** workbench (linked into FreeCAD 1.1, pointed at KiCad 7's
model library): *Load KiCad PCB* brings the board in, *Push PCB Sketch* / *Push Moved Footprints* send an outline
or moved parts back. Copy anything you push into the constants in `tools/puck_board.py` before regenerating.
