# 3D-Printed Enclosures (Draft)

**Status:** draft. Nothing has been printed, and the Solo controller's dimensions are estimates. **Don't print the box, drill the Solo or order the controller PCB until they are measured:** see [open question 2 in HARDWARE.md](HARDWARE.md#2-exact-dimensions-of-the-spike-solo-controller).

There are two boxes with the same outside size: one for the main [relay design](HARDWARE.md) and one for the optional [Arduino upgrade](ARDUINO_UPGRADE.md). Either one bolts to the underside of the Spike Solo controller. The Solo's underside gets lower toward the back: laid on its back, its bottom end touches an upright book at the table first. The box's top and floor both slope down toward the back by the same angle, so the two front faces line up and the box looks like part of the Solo. Each box is 152 mm wide, 100 mm deep and 51 mm tall. Its lowest edge, at the back, is about 78 mm below the Solo's lower front edge.

## Layout

| Face | Relay box | Arduino box |
| :--- | :--- | :--- |
| Front | Power switch, ARM switch, alarm | The same, plus the temperature display |
| Right side | None | Units select button |
| Floor | 12 VDC jack, float connector, drain hole | The same, plus the temperature probe connector, USB port and reset button |

* **Height:** the temperature display and its clamp set the height. The relay box uses the same height.
* **Bottom connectors:** they are near the left side, facing down and slightly forward, so drips run off the cables. The drain hole is at the back, where the floor is lowest.
* **Alarm:** an Auber FLBuz-12 flashing buzzer: 16 mm hole, 19.2 mm front, 45 mm deep behind the panel. It is rated 85 dB at 10 cm, quieter than a siren, but the author has used it before and found it loud enough.
* **Hood:** front, sides and sloped top. It bolts to the Solo.
* **Tray:** floor and back, carrying the electronics and the bottom connectors. Four M3 screws from below release it, so the box opens without being unbolted.

In the pictures of the insides, the blocks and cylinders show the space each part needs, not its real shape.

### Relay Box

![Relay box under a stand-in for the Solo controller](enclosure/relay/relay-front.png)

![Inside of the relay box, with the hood lifted and each part labelled](enclosure/relay/relay-inside.png)

![The relay box from below and behind](enclosure/relay/relay-below.png)

* **Relay:** the socket lies on its side against an upright near the back, with the relay pointing forward between the ARM switch and the alarm. Hold it with cable ties through the middle three slots in the upright (webs behind it block the outer ones), or screw it on.
* **Lever connectors:** they lie on the floor at the back left. Hold them with double-sided foam tape.

### Arduino Box

![Arduino box under a stand-in for the Solo controller](enclosure/arduino/arduino-front.png)

![Inside of the Arduino box, with the hood lifted and each part labelled](enclosure/arduino/arduino-inside.png)

![The Arduino box from below and behind](enclosure/arduino/arduino-below.png)

* **Controller PCB:** it sits on four standoffs, with its screw terminals and the Nano's USB end facing the back.
* **Display:** it sits behind a clear window, held by the `display-clamp` bar across its back.
* **Connectors, USB port and reset button:** they are in the floor, so they stay with the tray, not the hood.

## How the Halves Join

The tray lifts into the hood from below. Four M3 × 8 screws go up through its floor, square to its slope, into heat-set inserts in the hood's corner bosses. There are no clips or glue, and the hood stays bolted to the Solo. A lip under the hood's top sits just in front of the tray's back, so a push can't bend the back inward.

![Relay box: the tray below the hood, with the four screws in line with their inserts](enclosure/relay/relay-assembly.png)

![Arduino box: the tray below the hood, with the four screws in line with their inserts](enclosure/arduino/arduino-assembly.png)

This slice through the two left screws is the same on both boxes. The 0.3 mm gap under each boss closes as its screw is tightened, so stop when the floor touches the boss.

![Slice through the box at the left screws, with a close-up of the front one](enclosure/joint.png)

## Strength

The printed parts alone:

![Relay box hood and tray, empty, seen from inside](enclosure/relay/relay-structure.png)

![Arduino box hood and tray, empty, seen from inside](enclosure/arduino/arduino-structure.png)

**Both boxes should be strong enough for normal use. The tray floors have the least margin.** This comes from a computer stress analysis (finite element) of the draft, not a test of a printed box. It assumes solid PETG at room temperature and a rigid Solo panel. Printed PETG typically breaks at about 40 MPa, or roughly half that where the pull separates its layers.

| Load | Part | Peak tension | Peak across layers | Movement |
| :--- | :--- | :---: | :---: | :---: |
| 10 kg pulling down on the front edge | Relay hood | 11 MPa | 10 MPa | 1.3 mm |
| | Arduino hood | 14 MPa | 11 MPa | 1.9 mm |
| 10 kg hanging from the tray screws | Relay hood | 8 MPa | 6 MPa | 1.9 mm |
| | Arduino hood | 8 MPa | 6 MPa | 0.9 mm |
| 5 kg pushing on the ARM switch | Both hoods | 7 MPa | 2 MPa | 1.4 mm |
| 5 kg pushing up or pulling down on the USB port | Arduino tray | 15 MPa | 3 MPa | 1.8 mm |
| 10 kg pushing up on the middle of the floor | Arduino tray | **23 MPa** | 9 MPa | **4.1 mm** |
| | Relay tray | 19 MPa | **15 MPa** | 2.2 mm |
| 10 kg pushing up under the relay | Relay tray | 19 MPa | 12 MPa | 1.7 mm |
| 5 kg pushing the relay socket's upright forward or backward | Relay tray | 12 MPa | 9 MPa | 0.6 mm |

![Stress maps of both hoods and both trays under a 10 kg load](enclosure/strength.png)

The colours are averaged over small areas, so the sharpest peaks in the table don't show in full.

* **Relay tray:** ribs on the floor and webs behind the upright stiffen it.
* **Don't lift either box by its floor,** which is screwed down only at the corners.
* **Heat:** plastic weakens as it warms, so the margins are smaller near a hot kettle.
* **The Solo's bottom panel hasn't been checked.** With 10 kg on the front edge, each bolt pulls on it with about 9 to 12 kg.

## Files

Each box has its own folder with everything needed to print it, as STL and STEP, and its pictures:

| Folder | File | Use |
| :--- | :--- | :--- |
| [`enclosure/relay/`](enclosure/relay/) | `relay-hood`, `relay-tray` | Relay box |
| | `relay-drill-template` | Marks its two bolt holes |
| [`enclosure/arduino/`](enclosure/arduino/) | `arduino-hood`, `arduino-tray`, `display-clamp` | Arduino box, for the 98 × 64 mm controller PCB (revision 3) |
| | `arduino-drill-template` | Marks its two bolt holes |
| [`enclosure/`](enclosure/) | `angle-gauge` | For both boxes. Checks the angle: it should touch the Solo's front face and underside with no gap |

The bolt holes differ between the boxes, so use the template from your box's folder. Hook its lip over the Solo's lower front edge and centre it left to right.

The dimensions are settings at the top of [`make_enclosure.py`](../tools/enclosure/make_enclosure.py), which checks for collisions each time it runs.

## Hardware

The electrical parts are in the [main parts list](HARDWARE.md#5-complete-bill-of-materials-bom) and the [upgrade parts list](ARDUINO_UPGRADE.md#4-upgrade-parts). The box itself also needs:

| Part | Relay box | Arduino box | Use |
| :--- | :---: | :---: | :--- |
| M3 heat-set inserts, for 4.0 mm holes, up to 6 mm long (up to 5 mm for the PCB) | 4 | 8 | Hood; PCB standoffs |
| M3 × 8 screws | 4 | 4 | Tray to hood |
| M3 × 6 screws | 0 | 4 | PCB to standoffs |
| M2.5 heat-set inserts, for 3.5 mm holes, and M2.5 × 8 screws | 0 | 2 | Display clamp |
| M4 bolts with wide washers and lock nuts | 2 | 2 | Box to Solo |
| Clear sheet, 1 mm thick, about 54 × 23 mm | 0 | 1 | Display window |
| Cable ties; double-sided foam tape | A few | 0 | Relay socket; lever connectors |

**M4 bolt length:** the nut and the end of the bolt must not reach more than 7 mm below the inside of the hood's top. That is about 14 mm long for a 2 mm thick Solo panel, so measure the panel before buying.

## Printing

* **Material:** PETG or ASA. PLA can soften near hot kettles and steam.
* **Orientation:** the STL files are already turned for printing. Use at least 4 walls, since the top carries the bolts.

## Assembly

1. Press the heat-set inserts into the hood with a soldering iron and, for the Arduino box, into the PCB standoffs.
2. **Arduino box:** seal the clear sheet into the pocket behind the display opening with silicone. When it has cured, fit the display and its clamp.
3. Bolt the empty hood to the Solo, following the steps in the next section. The nuts are hard to reach once the switches are in.
4. Fit the switches and alarm to the hood and, for the Arduino box, the units select button.
5. Fit the 12 VDC jack and the probe connectors to the tray's floor, then the electronics. **Relay box:** plug the relay into its socket first, then tie the socket to the upright, and tape down the lever connectors. **Arduino box:** screw down the PCB, then fit the USB port and reset button.
6. Connect the wires, following the wire list for the [relay box](HARDWARE.md#panel-wiring) or the [Arduino box](ARDUINO_UPGRADE.md#panel-wiring). Leave enough slack to lower the tray while the hood stays on the Solo.
7. Tuck the wires clear of the switches and the relay or PCB, raise the tray straight up into the hood and fit the four screws from below. They go in square to the sloped floor.

## Bolting It to the Solo

**The Solo has mains wiring inside (120 or 240 V).** Unplug it before opening it, and keep it unplugged until it is closed again. Opening and drilling it may void its warranty.

1. Open the Solo and choose two spots on the bottom panel that are clear of wiring and components. If they differ from the draft, change `RELAY_BOLTS` or `ARDUINO_BOLTS` and regenerate the hood and the template.
2. Mark the holes from outside with your box's template. Both holes are in different places on the two boxes, so switching boxes later means drilling two more.
3. Cover or move aside everything near the holes, and use a drill stop so the bit can't reach the wiring. Drill 4.5 mm holes.
4. Deburr the holes and remove every metal chip. A loose chip can short the mains wiring.
5. Fit two M4 bolts with wide washers and lock nuts. Put the bolt heads inside the Solo and the nuts in the box, so the box can come off without opening the Solo. Keep the bolt heads well clear of live parts.
6. Seal around the holes, so steam and drips can't get into the Solo.
7. Before closing the Solo, check with a meter that the bolts aren't connected to any live or neutral terminal. If the case is metal, check that it still has continuity to the plug's ground pin.

The two boxes share only the bolts. No wires pass between them, and the detector keeps its own 12 VDC adapter.

## Limits

* **Not IP65.** The hood overhangs the tray and the floor has a drain hole, but a printed box isn't sealed against spray. On the Arduino box, keep the USB port's dust plug or cover on, since it faces down toward rising steam.
* **On the Arduino box, the ARM lever is close to the alarm.** There are about 15 mm from the switch's centre to the alarm's edge, so choose a lever that swings less than that.
* **The Nano's USB cable needs a right-angle plug,** because there is little room behind it.
* **Space below:** the plugs hang under the box, so leave room for them and their cables. Nothing below should catch the box's back edge.
* **The USB port hole isn't final.** It's a 22.2 mm round hole, but the Mini-B panel cables now recommended usually need a small opening and two screw holes. Buy the cable, measure it, then change `FLOOR_HOLES` in `make_enclosure.py` before printing the Arduino tray. There is about 40 mm of height above the floor there, for the back of the socket and the bend in its cable.
* **Part sizes are typical values.** Check the parts you buy: switches with bodies up to 30 mm wide, 16 mm tall and 35 mm deep; a relay socket up to 72 mm long, 23 mm wide and 31.5 mm deep, standing no more than 64 mm from the upright with its relay fitted; buttons and round connectors in 12.2 mm holes.
