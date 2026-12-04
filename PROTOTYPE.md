# Finder Puck prototype pair

The quickest way to two working pucks: order the board assembled, print four parts on an FDM printer and four
small light pipes in clear resin, and put each puck together with four screws. No seals, no crystal, no bezel, no machined shell. It is not waterproof.
The sealed design in [README.md](README.md) stays the production route; the board is the same for both.

![Prototype, closed](docs/proto-closed.png)

77 mm across, 17.5 mm thick. The display looks out through a window in the lid, the four beacon LEDs shine
through four holes, and the orange button sits at 6 o'clock.

## What changed on the board (rev 0.2)

These come from the batch manufacturing review, where they were planned for the next board revision. They are
in this one, because the prototype is the next board.

- **Display connector:** the panel is BuyDisplay's **ER-TFT1.28-3** (no touch), whose 15-pin 0.5 mm tail plugs
  into J3, an SMT FPC connector (HDGC 0.5K-DX-15PWB, LCSC C2911841) that JLCPCB places with everything else.
  Nothing on the board is soldered by hand. J3 sits near 12 o'clock, where the tail ends after folding back
  under the glass; the LoRa module moved 2 mm towards 6 o'clock so the tail has room to drop into it, and the
  backlight resistor R13 is 33 Ω for this panel's LEDs.
- **LoRa module:** Ai-Thinker **Ra-01H** (SX1276, 803–930 MHz, LCSC C503593) instead of the HopeRF RFM95W.
  JLCPCB stocks it, so it is placed with everything else and nothing has to be consigned or hand-soldered.
  Same chip, so the firmware's radio code is unchanged. It is 17 × 16 × 3.2 mm (1 mm taller than the RFM95W),
  still under the panel's 3.5 mm limit.
- **Motor lead slot:** H5 is a 6.0 × 4.0 mm slot instead of a 2.5 mm hole, so a coin motor with a JST SH plug
  already crimped on passes up through the board and plugs straight into J5. No splicing under the board.
- **Pogo pads:** six Ø1.5 mm pads on the back at 2.54 mm pitch (TP3–TP8) for a flashing and test fixture:

  | Seen from the front | left | middle | right |
  |---|---|---|---|
  | top row (TP3–TP5) | 3V3 | GND | USB D+ |
  | bottom row (TP6–TP8) | USB D− | EN | IO0 |

  From the back the columns are mirrored. They sit between the board centre and the button, behind the panel's chin.
- **Bolt holes:** H1–H4 are 3.2 mm (were 2.7) so the #4 thread-forming screws pass; the pads stay 5.4 mm.
  The sealed case's M2.5 bolts still fit, with 0.35 mm of play.
- **Firmware self-test:** a bench test screen that checks every part of a board before it goes into a case
  (see [Bench test](#2-bench-test-each-board)).

Everything else (pins, outline, bolt positions) is as before, so `firmware/` and the sealed case still fit.

## What to order

### Board (JLCPCB, PCB + assembly)

Upload from `fab/`: `finder_puck_gerbers.zip`, `finder_puck_bom.csv`, `finder_puck_cpl.csv`.

- 4 layers, 1.6 mm, 72 mm round with one edge notch (at about 5 o'clock) and the slot at 2 o'clock. Tell them the
  power switch's knob overhangs the edge at about 7 o'clock on purpose. Vias are 0.3 mm holes, JLCPCB's standard
  minimum (no surcharge).
- PCBA: top side only, **Standard** PCBA (the ESP32-S3 module, the LGA sensors and the 2020 LEDs rule out
  Economic). Order 5 boards and assemble 2 for one pair, or 4 for two pairs (5 is the most a 5-board order
  assembles).
- Every part on the BOM has an LCSC number. Check stock on the day; extended parts carry JLCPCB's small
  per-part fee. On 2026-12-04 the SAM-M10Q GPS (U3, C5443880) was out of stock, so it is pre-ordered through
  JLCPCB's parts pre-order and the assembly order waits until it is in your parts stock there. (The fallback is
  to set U3 to "Do not place" and fit a distributor's module by hand with hot air.)
- The CPL already carries JLCPCB's own rotations and origins for these LCSC parts (`CPL_FIX`, see README
  "Before ordering"), so the placement preview should need no turns. Still look at pin 1 of U1–U7 (the Ra-01H's
  pin 1 is ANT, the corner nearest the U.FL J4), the LEDs' marked corner, Q1–Q3 and the connectors before paying.
- TP1–TP8 and H1–H5 are not assembled parts. J3, the panel connector, is: in the preview its row of contacts
  faces the GPS module and its pin 1 is at the 9 o'clock end.

### Parts to buy for each pair

The sources in README's [Shopping list](README.md#shopping-list) still apply; this is the short version.
Quantities are for one pair (two pucks): double them for two pairs.

| Part | Qty | Notes |
|---|---|---|
| 1.28″ GC9A01A round IPS panel, BuyDisplay [ER-TFT1.28-3](https://www.buydisplay.com/1-28-inch-tft-lcd-display-240x240-round-circle-screen-for-smart-watch), the version without a touch panel (15-pin 0.5 mm plug-in tail) | 3 | Plugs into J3. Pin 1, the pinout and the tail were checked against the maker's drawing (README, "Before ordering") |
| u-blox SAM-M10Q-00B GPS module | 0 | Only if U3 was left unplaced at JLCPCB (DigiKey 16672678). Solder it onto U3's pads by hand with flux and hot air or a hot plate |
| 1S LiPo 503450, at most 34.5 × 52 × 5.3 mm, protection board, JST PH 2.0 plug | 2–3 | Meter the plug: `+` must be on J2 pin 1 (marked `+`). Swap the crimps if not |
| Ø10 mm coin vibration motor, at most 3.4 mm thick | 2–3 | Buy one with a JST SH 1.0 mm 2-pin plug if you can find it; otherwise solder its leads to half a pre-crimped SH lead and click the contacts into an SHR-02V-S housing on the bench. Polarity does not matter |
| 915 MHz adhesive flex antenna with a U.FL pigtail of at least 100 mm | 2–3 | Up to about 50 × 12 mm fits on the inside wall (the sealed case needed 7 mm tall) |
| #4 × ½″ flat-head thread-forming screws for plastic, 6-lobe, 48-2 Plastite type: **0408LTFB**, the Deepthroat Trainer's screw | 8 + spares | They cut their own thread in the base's 2.5 mm pilot holes: no inserts. Black-oxide steel sits 7 mm from the compass; the compass calibration takes out a fixed offset, but if headings stay off, use the 18-8 stainless version of the same screw |
| Double-sided foam tape, about 0.5–1 mm | 1 roll | Battery to the floor, and the motor if it has no pad |
| Kapton tape or a 0.2 mm PET sheet, 36 × 52 mm | 2 pieces | Between the battery and the back of the board |
| Kapton tape, about 16 mm wide | 2 pieces 16 mm long | On top of the LoRa module's metal can: the panel's tail lies over it with a capacitor and bare pads on its underside |
| Filament: PETG or PLA, black (and orange for the cap) | about 50 g for two | PETG survives a hot car, PLA does not |
| Clear SLA resin (for the light pipes) | a few ml | Four pipes per puck, `finder_puck_proto_pipe.stl` |

Tools: T8 driver bit (the trainer's), multimeter, tweezers, USB-C cable, and a soldering iron only if the motor
has bare leads.

## 1. Print the parts

Files: `case/proto/finder_puck_proto_{base,lid,ring,cap}.stl`, already turned the right way up for the bed.
Two of each for a pair. Plus `finder_puck_proto_pipe.stl` in clear resin, eight for a pair.

![The four parts on the bed](docs/proto-print-bed.png)

| Part | On the bed | Settings | Size, volume |
|---|---|---|---|
| Base | floor down | 0.2 mm layers, 3 walls, 15–20 % infill, no supports (the USB-C and switch openings bridge 14 mm and 7.5 mm) | 77 × 77 × 17.5 mm, 15 cm³ |
| Lid | face down | 0.12–0.16 mm layers for a clean face, 3 walls, no supports. The textured plate gives the face its finish | 74 × 74 × 8 mm, 6 cm³ |
| Ring | top down | 0.12 mm layers, no supports. The ledge is a 0.8 mm overhang and the arc over the GPS is a single 0.55 mm wall, notched where it bridges the panel connector; let the slicer print thin walls | 38 × 35.6 × 5.6 mm |
| Cap | top down, orange | 0.12 mm layers, no supports | Ø10.4 × 5.5 mm |
| Light pipe (SLA, clear) | head down, straight on the plate | no supports needed; wash and cure fully, then polish the head or give it a dip of resin for a clear finish | Ø4.2 × 6.8 mm |

The fits are 0.3 mm a side (lid in the base's rebate, cap in its bore, panel in the ring), which a tuned Bambu
printer holds with its default flow and XY compensation. If the lid is tight in the rebate, set the slicer's XY
hole/contour compensation rather than editing the model. The light pipes are 3.1 mm in the lid's 3.2 mm holes:
FDM holes print a little small, so they should press in snugly; a drop of clear CA holds a loose one. The
screws' pilot holes are 2.5 mm; if the first screw is very stiff in PETG, open them with a 2.5 mm drill.

## 2. Bench-test each board

Do this outside the case, so a bad joint is found while everything is still reachable.

1. **Panel:** stick a piece of Kapton tape on the LoRa module's can (the square metal can under the middle of
   the board). Hold the panel face down over the 6 o'clock edge, its chin towards the board, and lay its tail
   across the board to J3 near 12 o'clock, contacts down. Lift J3's dark lid, slide the tail's stiff
   end straight into the slot until it stops (about 3.5 mm in, square to the connector), and press the lid back
   down. Put the ring on the board, its open side at 6 o'clock over the tail, then fold the panel over onto the
   ring's ledge, glass up: the tail folds back on itself in an easy loop outside the chin and lies under the
   panel. Do not crease it.
2. **Plug in** the motor (J5, 2 o'clock), the antenna (J4, next to the LoRa module; always before the radio
   transmits) and the battery (J2, 5 o'clock, after metering its polarity).
3. **Flash** over USB-C: `cd firmware && pio run -e puck_a -t upload` (and `puck_b` for the other). If the
   board does not show up as a serial port, hold the button while plugging in.
4. The **self-test** runs by itself on that first boot. Every line should read PASS or LOOK; check the LOOK lines
   by eye (the LEDs run red, green, blue, white in order) and feel (three buzzes), then press the button when
   asked. It runs again any time you hold the button through the start-up screen, or send `t` over the serial
   port. A FAIL names the part to look at.

![Self-test screen](firmware/docs/ui-preview.png)

## 3. Put each puck together

![Exploded view](docs/proto-exploded.png)

1. **Light pipes:** press the four pipes into the lid's beacon holes from the face, heads into their recesses.
2. **Motor:** stick it into the round pocket in the floor at 2 o'clock.
3. **Antenna:** stick the flex to the inside of the wall between 12 and 3 o'clock, below the board's level, cable
   end at 3 o'clock.
4. **Battery:** foam tape on the floor, Kapton on the top of the cell, cell in the middle of the floor with its
   long side running 12 to 6 o'clock and its wires towards 5 o'clock.
5. **Board:** lower the tested board-and-panel onto the four bosses, USB-C at 3 o'clock, the switch knob into the
   slot at 7 o'clock. The motor plug comes up through the slot at 2 o'clock, the battery wires and the antenna
   pigtail through the notch at 5 o'clock. Plug them in (J5, J2, J4).
6. **Lid:** drop the cap into its bore from the inside of the lid, then lay the lid into the rebate at the top of
   the wall, button over the button. Its window lip holds the panel down and its skirt keeps the ring centred.
7. **Screws:** four 0408LTFB through the lid and the board into the base's pilot holes, with the T8 bit. Drive
   them slowly the first time (they cut the thread) and stop when the head seats: the board is clamped between
   the lid's bosses and the base's, and over-tightening strips a printed thread. Taking it apart and back
   together reuses the thread; start each screw by turning it backwards until it clicks into the old thread.

Switch on (slide the knob away from the button, towards 9 o'clock; the dimple on the lid marks the ON end).
Charging: the red LED shows through the pinhole at about 4 o'clock.

## 4. Test as a pair

Pair them (hold the button 2 s on both, release), calibrate each compass (hold 5 s, release, then wave the puck
in a figure-eight), and take them outside: one stays, one walks away. The firmware README lists what still
needs checking on the first real boards.

## What the check says

`case/proto_case.py` builds the parts from the board's own export and checks them against the populated
board, the panel, battery, motor, antenna, screws and light pipes, and proxies for the battery plug, the cables in
the notch, the FPC's loop outside the chin, a USB-C plug and the GPS module at its data-sheet maximum:

    proto case: 77.0 mm across, 17.5 mm tall (face at Z 8.0, bottom at Z -9.5); 0 interference(s)

The closest designed gaps: lid lip 0.1 mm over the glass, lid skirt 0.13 mm over the ring, lid 0.29 mm over the
GPS module at its tallest, lid 0.3 mm in the base's rebate and round the cap. Contacts: the bosses on the board,
the panel on the ring's ledge, the motor in its pocket, the antenna on the wall, the screw heads on their seats
(the screws' threads in the base are not counted: they form their own), the light-pipe heads in their recesses.
All five meshes are closed with no self-intersections.

## Regenerating

    FREEROUTING_JAR=/path/to/freerouting-1.9.0.jar ./regen.sh     # board, both cases, previews, build guide
    <freecadcmd> case/proto_case.py                              # just the prototype case
    open -n -a FreeCAD --args "$PWD/case/render_proto.py"        # its preview images

The board generator also runs on Linux with KiCad 7 from the distribution's packages (it falls back to
`/usr/share/kicad` and `/usr/bin/kicad-cli`).

## Not done yet

- Nothing has been built. The board, the case and the self-test are checked in software only.
- The panel's tail and J3 are checked against both makers' drawings, not a real panel: plug the first panel in
  before folding it, and check that the picture is the right way up (`LCD_ROTATION` in `firmware/`).
- J3 is 1.7 mm from the GPS module and the display's SPI lines pass it: compare the GPS signal (C/N0) with the
  screen updating and blank on the first boards.
- The Ra-01H footprint is KiCad's stock Ra-01 land pattern (same package); check it against the Ra-01H drawing
  when the first module arrives.
- The firmware changes (self-test) were not compiled in this round: the PlatformIO registry was not reachable
  from the build machine. Run `pio run` before flashing; the self-test screen's layout was checked in the UI
  preview.
- No range or RF test of the new module, and no GPS test through the 0.9 mm printed skin.
