# 3D-Printed Enclosures (Draft)

**Status:** draft. The Solo controller's underside has been measured, but nothing has been printed. Work through [the checks in HARDWARE.md](HARDWARE.md#2-fit-under-the-spike-solo-controller) before printing a hood or cutting the brackets.

There are two boxes with the same outside shape: one for the main [relay design](HARDWARE.md) and one for the optional [Arduino upgrade](ARDUINO_UPGRADE.md). Either one hangs under the Spike Solo controller on two aluminum brackets, with adhesive between the box and the controller. **Nothing is drilled in the Solo.**

The box follows the outline of the Solo's underside and the plastic mount behind it, so it looks like part of the Solo. It is 200 mm wide, 131 mm deep and 52 mm tall at the front. Its floor slopes down 12° toward the back, like the Solo's underside, and its lowest edge is about 81 mm below the Solo's lower front edge.

![The Solo controller's underside, with dimensions](enclosure/solo-controller.png)

## Layout

| Face | Relay box | Arduino box |
| :--- | :--- | :--- |
| Front | Power light, ARM switch, alarm | ARM switch, alarm, temperature display |
| Right side | None | Units select button |
| Floor | 12 VDC jack, float connector, power switch, drain hole | The same, plus the temperature probe connector, USB port and reset button |

* **Power switch:** a sealed snap-in rocker with no lamp, near the back of the floor. It is well away from the ARM switch, so nobody turns the box off by mistake while reaching to silence an alarm.
* **Height:** the temperature display and its clamp set the height. The relay box uses the same height.
* **Bottom connectors:** they are on the left, facing down and slightly forward, so drips run off the cables. The drain hole is at the back, where the floor is lowest.
* **Alarm:** an Auber FLBuz-12 flashing buzzer: 16 mm hole, 19.2 mm front, 45 mm deep behind the panel. It is rated 85 dB at 10 cm, quieter than a siren, but the author has used it before and found it loud enough.
* **Hood:** front, sides, back and top. Its back screws to the brackets.
* **Tray:** the floor, carrying the electronics and the bottom connectors. Six M3 screws from below release it, so the box opens while it stays on the Solo.

In the pictures of the insides, the blocks and cylinders show the space each part needs, not its real shape.

### Relay Box

![Relay box under a stand-in for the Solo controller](enclosure/relay/relay-front.png)

![Inside of the relay box, with the hood lifted and each part labelled](enclosure/relay/relay-inside.png)

![The relay box from below and behind](enclosure/relay/relay-below.png)

* **Relay:** the socket lies on its side against an upright near the back, with the relay pointing forward between the ARM switch and the alarm. Screw it to the upright through the two diagonal holes, which match Omron's PYF08A and PYFZ-08, using M3 screws and nuts long enough for your socket. Or use cable ties: pass each one through a slot in the upright, around the socket, and back through the gap under it.
* **Lever connectors:** the two 5-way junctions lie on the floor behind the power light, and D1's two 2-way connectors under it. Hold them with double-sided foam tape.

### Arduino Box

**Try it on paper first.** [`arduino-paper-model.pdf`](enclosure/arduino/arduino-paper-model.pdf) is a full-size model of this box to cut out, fold and glue, with stand-ins for the parts inside and lines showing where the brackets go. Print it at 100% on US Letter paper. Its last page has larger lettering and a wider connector spacing to compare.

![Arduino box under a stand-in for the Solo controller](enclosure/arduino/arduino-front.png)

![Inside of the Arduino box, with the hood lifted and each part labelled](enclosure/arduino/arduino-inside.png)

![The Arduino box from below and behind](enclosure/arduino/arduino-below.png)

* **Controller PCB:** it sits on four standoffs, with its screw terminals and the Nano's USB end facing the back.
* **Display:** it sits behind a clear window, held by two `display-clamp` bars. They press on the top and bottom edges of its board, near the corners, and leave its chip and connectors clear. **Measure your display first:** from the front of the LED module to the back of the board. The draft assumes 9.6 mm; if yours differs, change `DISPLAY_STACK` in `make_enclosure.py`.
* **Front panel:** the gaps between the ARM switch, the alarm and the display, and to the ends of the front, are all 15.4 mm.
* **Connectors, USB port, reset button and power switch:** they are in the floor, so they stay with the tray, not the hood.
* **Room behind the PCB:** there are about 45 mm between the board and the back of the box, for the terminal wires and the Nano's USB plug.

## How the Halves Join

The tray lifts straight up into the hood from below. Then six M3 × 10 screws go up through its floor, square to its slope, into heat-set inserts in the hood's bosses. There are no clips or glue between the halves, and the hood stays on the Solo. Ledges along the front and back of the hood stop the floor being pushed in.

![Relay box: the tray straight below the hood, with its six screws](enclosure/relay/relay-assembly.png)

![Arduino box: the tray straight below the hood, with its six screws](enclosure/arduino/arduino-assembly.png)

The first slice below runs through the right bracket screws, and the second through a tray screw. Both are the same on the two boxes. The 0.3 mm gap under each boss closes as its screw is tightened, so stop when the floor touches the boss.

![Slices through the bracket screws and through a tray screw](enclosure/joint.png)

## Strength

The printed parts alone:

![Relay box hood and tray, empty, seen from inside](enclosure/relay/relay-structure.png)

![Arduino box hood and tray, empty, seen from inside](enclosure/arduino/arduino-structure.png)

**Both boxes should be strong enough for normal use.** This comes from a computer stress analysis (finite element), not a test of a printed box. It assumes solid PETG at room temperature. Printed PETG typically breaks at about 40 MPa, or roughly half that where the pull separates its layers. [`stress_enclosure.py`](../tools/enclosure/stress_enclosure.py) reproduces the table. On a finer mesh, the highest stress moved by less than 3 MPa.

| Load | Part | Peak tension | Peak across layers | Movement |
| :--- | :--- | :---: | :---: | :---: |
| 10 kg pulling down on the front edge | Relay hood | 9 MPa | 5 MPa | 3.4 mm |
| | Arduino hood | 9 MPa | 5 MPa | 3.6 mm |
| 10 kg hanging from the tray screws | Both hoods | 3 MPa | 2 MPa | 0.8 mm |
| 5 kg pushing on the ARM switch | Relay hood | 6 MPa | 5 MPa | 1.3 mm |
| | Arduino hood | 6 MPa | 4 MPa | 1.2 mm |
| 10 kg pushing on one side | Both hoods | 6 MPa | 4 MPa | 2.0 mm |
| 10 kg pushing up on the middle of the floor | Relay tray | 12 MPa | 7 MPa | 1.4 mm |
| | Arduino tray | 10 MPa | 6 MPa | 2.2 mm |
| 5 kg pushing up on the front edge of the floor | Relay tray | 11 MPa | 4 MPa | 1.5 mm |
| | Arduino tray | 12 MPa | 6 MPa | 3.2 mm |
| 5 kg pulling down on the float connector | Both trays | 7 MPa | 2 MPa | 0.3 mm |
| 5 kg pushing up on the power switch | Relay tray | 8 MPa | 5 MPa | 0.8 mm |
| | Arduino tray | 9 MPa | 4 MPa | 0.8 mm |
| 5 kg pulling down on the USB port | Arduino tray | 10 MPa | 2 MPa | 0.9 mm |
| 5 kg pushing the relay socket's upright backward | Relay tray | 6 MPa | 5 MPa | 0.6 mm |

* **The hood is worked out without help from the adhesive or the Solo.** It hangs only from its four bracket screws, so it should hold even if the adhesive lets go.
* **Brackets:** by hand calculation, 10 kg on the front edge takes 1/8" 6061-T6 aluminum to a bit over half the stress that would bend it for good. Don't use thinner bar or a softer alloy.
* **Heat:** plastic weakens as it warms, so the margins are smaller near a hot kettle.
* **Not checked:** the Solo's own mount, the plate and the arm, which also carry the box's weight.

## Files

Each box has its own folder with everything needed to print it, as STL and STEP, and its pictures:

| Folder | File | Use |
| :--- | :--- | :--- |
| [`enclosure/relay/`](enclosure/relay/) | `relay-hood`, `relay-tray` | Relay box |
| [`enclosure/arduino/`](enclosure/arduino/) | `arduino-hood`, `arduino-tray`, `display-clamp` | Arduino box, for the 98 × 64 mm controller PCB (revision 3) |
| [`enclosure/`](enclosure/) | `outline-gauge` | For both boxes. A thin frame the shape of the Solo's sloped underside: its edges should line up with the Solo's all round |
| | `mount-gauge` | For both boxes. The same for the plastic mount behind the controller, with its wider edge at the back |
| | `angle-gauge` | For both boxes. Checks the angle: it should touch the Solo's front face and underside with no gap |
| | [`solo-mounting.drawio`](enclosure/solo-mounting.drawio) | Drawing of the Solo's underside and the brackets, with dimensions |

**Print the three gauges first.** They are quick to print, and they show whether the box will fit your Solo.

![The three gauges, alone and held against the Solo](enclosure/gauges.png)

The dimensions are settings at the top of [`make_enclosure.py`](../tools/enclosure/make_enclosure.py). Each time it runs, it checks for collisions and that the tray can go straight up into the hood.

## Hardware

The electrical parts are in the [main parts list](HARDWARE.md#5-complete-bill-of-materials-bom) and the [upgrade parts list](ARDUINO_UPGRADE.md#4-upgrade-parts). The box itself also needs:

| Part | Relay box | Arduino box | Use |
| :--- | :---: | :---: | :--- |
| M3 heat-set inserts, for 4.0 mm holes, up to 6 mm long (up to 5 mm for the PCB) | 6 | 10 | Hood; PCB standoffs |
| M3 × 10 screws | 6 | 6 | Tray to hood |
| M3 × 6 screws | 0 | 4 | PCB to standoffs |
| M2.5 heat-set inserts, for 3.5 mm holes, and M2.5 × 8 screws | 0 | 4 | Two display clamps |
| M3 screws and nuts, length to suit the socket | 2 | 0 | Relay socket, unless you use cable ties |
| Silicone sealant | 0 | A little | Display window |
| Aluminum brackets, 1/8" 6061-T6, 10" long. One 1/8 × 2 × 24" bar makes both | 2 | 2 | See [Brackets](#brackets) |
| M4 × 8 flanged button-head screws (ISO 7380-2, head about 9.4 mm wide), and medium threadlocker | 4 | 4 | Hood to the threaded brackets |
| Foam mounting tape, about 1 mm thick, rated for at least 90°C (194°F), such as 3M VHB 5952 | A strip or two | A strip or two | Between the hood and the Solo |
| Clear sheet, 1 mm thick, about 52 × 23 mm | 0 | 1 | Display window |
| Double-sided foam tape; cable ties | A few | 0 | Lever connectors; relay socket, if not screwed on |

**Don't use longer M4 screws.** Longer ones would press against the mounting plate. You also need an M4 × 0.7 tap, a 3.3 mm drill bit and a 2.5 mm ball-end hex key with a long arm (about 55 mm or more).

## Printing

* **Material:** PETG or ASA. PLA can soften near hot kettles and steam.
* **Size:** the hood needs a print area of at least 200 × 145 mm and 60 mm of height. Check with whoever prints it.
* **Orientation:** the STL files are already turned for printing. The hood prints upside down, with its sloped top on the bed. Use at least 4 walls.
* **Supports:** the hood needs them under the level part of its top, at the back, which sits up to 8 mm above the bed. On the Arduino hood, also support the display clamp posts and the top of the display opening.

## Brackets

![The two brackets, with dimensions](enclosure/solo-brackets.png)

Each bracket fits between the Solo's own bracket and the mounting plate on the arm. It has the same holes as the Solo's bracket, and extends 2" below it to hold the box. The mounting plate reaches about 0.8" below the Solo's plastic mount, so it covers the back of the upper box holes. That's why the holes are threaded: the screws go in from inside the box, and **the plate isn't drilled**.

The picture above is not full size. To check the holes on paper first, print [`brackets-full-size.pdf`](enclosure/brackets-full-size.pdf) at 100%: page 1 shows both brackets in position, and page 2 has a copy of each to cut out.

1. Cut the two brackets as mirror images. Mark the keyholes and plate holes directly from the Solo's bracket.
2. Print the hood, then mark the four box holes at the middle of the slots in its back. Its top should sit 1 mm below the mount, to leave room for the adhesive.
3. Drill the box holes 3.3 mm and tap them M4 × 0.7, square to the bracket.
4. Deburr every edge and hole.
5. Screw the empty hood to the brackets on the bench. No screw should stick out of the back of a bracket. If one does, file its end flush.

The plate bolts must be longer by the thickness of the bracket.

## Assembly

1. Press the heat-set inserts into the hood with a soldering iron and, for the Arduino box, into the PCB standoffs.
2. **Arduino box:** print two display clamps. Seal the clear sheet into the pocket behind the display opening with silicone. When it has cured, fit the display and both clamps. Tighten the screws gently.
3. Fix the empty hood to the brackets and the Solo, following the steps in the next section. The screws are easiest to reach while it is empty.
4. Fit the ARM switch and the alarm to the hood, then the power light (relay box) or the units select button (Arduino box).
5. Fit the 12 VDC jack, the probe connectors and the power switch to the tray's floor, then the electronics. **Relay box:** screw or tie the socket to the upright, plug in the relay after the coil check in step 7, and tape down the lever connectors. **Arduino box:** screw down the PCB, then fit the USB port and reset button.
6. Connect the wires, following the wire list for the [relay box](HARDWARE.md#panel-wiring) or the [Arduino box](ARDUINO_UPGRADE.md#panel-wiring). Leave enough slack to lower the tray while the hood stays on the Solo.
7. **Test before closing.** Do the electrical checks that need the box open: steps 1–5 of the [relay checklist](HARDWARE.md#6-assembly--verification-checklist), or steps 1–6 of the [Arduino checklist](ARDUINO_UPGRADE.md#5-assembly--verification-checklist). On the Arduino box, the regulator check must come before the Nano is plugged in, or a fault could destroy it.
8. Tuck the wires clear of the switches and the relay or PCB, raise the tray straight up into the hood and fit the six screws from below. They go in square to the sloped floor.

## Mounting It on the Solo

**Unplug the Solo first.** You don't need to open it.

1. Take the controller off the mounting plate. Put the brackets between the Solo's bracket and the plate, hang the controller again and tighten the plate bolts.
2. **Try the fit without adhesive.** Hold the empty hood under the Solo and start the two lower M4 screws from inside, then the two upper ones. Push the hood up: it should follow the Solo's outline with an even gap of about 1 mm. The slots in its back let it move about 1 mm up or down. Take it off again.
3. Clean both surfaces and put the foam tape on the hood's sloped top. Leave the tape's liner on for now.
4. Put threadlocker on the four screws. Peel off the liner, and hold the hood **about 1 mm low** so the tape doesn't touch the Solo. Start all four screws, but leave them loose.
5. Push the hood up firmly onto the Solo, then tighten the screws gently. The hood is plastic, so stop when they are snug.

To take the box off later, remove the tray, undo the four screws from inside and cut the tape. The controller can stay on the plate. To open it, just remove the tray.

The two boxes use the same brackets and holes. No wires pass between the box and the Solo, and the detector keeps its own 12 VDC adapter.

## Limits

* **Not IP65.** The hood overhangs the tray and the floor has a drain hole, but a printed box isn't sealed against spray. On the Arduino box, keep the USB port's dust plug or cover on, since it faces down toward rising steam.
* **On the Arduino box, the ARM lever is close to the alarm.** There are about 26 mm from the switch's centre to the alarm's edge, so check that the lever swings less than that.
* **Warmth:** the box covers the Solo's whole underside. There are no openings there, but check that the underside stays below about 50°C (122°F) after an hour of heating.
* **Space below:** the plugs hang under the box, so leave room for them and their cables. Nothing below should catch the box's back edge.
* **The USB opening fits one cable:** the [Adafruit 3318](https://www.adafruit.com/product/3318). For another, change the `USB` settings in `make_enclosure.py` before printing the Arduino tray.
* **Measure the switch nuts before printing a hood.** The front panels are cut for the Daier 16 mm RGB toggle: 16.2 mm holes, a round 16 mm body, and 29.7 mm of depth plus 10 mm for its leads. Its nut size isn't published, so 22 mm across is assumed. A wider nut or bezel would cover the engraved labels; change `SWITCH_NUT` in `make_enclosure.py` to suit.
* **Measure the power switch before printing a tray.** Its opening is 13.2 × 19.4 mm, for a rocker with a 13 × 19.2 mm cutout, in floor thinned to 2 mm so the clips can catch. The suggested [E-Switch RCA1913F1ABLKBLKWHT3](https://www.e-switch.com/product/rca1913-series-sealed-power-rocker-switch/) is sealed (IP68), which matters because it faces rising steam; the joint around it may need a little silicone. Its depth, 32 mm with wires, is assumed. For another switch, change the `ROCKER` settings in `make_enclosure.py`.
* **Measure the power light before printing the relay hood.** Its hole is 8.2 mm, for a sealed 8 mm panel LED such as the [APEM Q8P1CXXR12E](https://uk.rs-online.com/web/p/panel-mount-indicators/2873763). The depth behind the panel, 28 mm with its leads, is assumed.
* **Part sizes are typical values.** Check the parts you buy: a relay socket up to 72 mm long, 23 mm wide and 31.5 mm deep, standing no more than 64 mm from the upright with its relay fitted; buttons and round connectors in 12.2 mm holes; and a Switchcraft 721A jack in an 8.2 mm hole, with a pocket inside for its flange.
