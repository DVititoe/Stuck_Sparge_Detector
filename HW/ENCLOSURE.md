# 3D-Printed Enclosure (Draft)

**Status:** fourth draft. Nothing has been printed, and the Solo controller's dimensions are estimates. **Don't print the box, drill the Solo or order the controller PCB until they are measured:** see [open question 2 in HARDWARE.md](HARDWARE.md#2-exact-dimensions-of-the-spike-solo-controller).

The control box bolts to the underside of the Spike Solo controller. The Solo's underside gets lower toward the back: laid on its back, its bottom end touches an upright book at the table first. The box's top slopes down toward the back by the same angle, so the two front faces line up. The Arduino box is 51 mm tall at the front and about 24 mm at the back; the relay box is 4 mm taller.

![Enclosure under a stand-in for the Solo controller](enclosure/enclosure-front.png)

## Layout

| Face | Parts |
| :--- | :--- |
| Front | Power switch, ARM switch, alarm, temperature display |
| Left side | 12 VDC jack, float connector, temperature probe connector |
| Right side | Units select button |
| Floor | USB-C port and reset button, facing down |

* **Height:** the Arduino Nano, plugged into its socket, sets the front height, because the top slopes down over it.
* **Alarm:** an Auber FLBuz-12 flashing buzzer: 16 mm hole, 19.2 mm front, 45 mm deep behind the panel. It is rated 85 dB at 10 cm, quieter than a siren, but the author has used it before and found it loud enough.
* **Hood:** front, sides and sloped top. It bolts to the Solo.
* **Tray:** floor and back, carrying the electronics. Four M3 screws from below release it, so the box opens without being unbolted.

The blocks and cylinders below show the space each part needs, not its real shape.

![Inside of the Arduino box, with the hood lifted and each part labelled](enclosure/enclosure-inside.png)

![The box from below and behind](enclosure/enclosure-below.png)

## Files

In [`enclosure/`](enclosure/), as STL and STEP:

| File | Use |
| :--- | :--- |
| `arduino-hood`, `arduino-tray`, `display-clamp` | Arduino box, for the 98 × 64 mm controller PCB (revision 3) |
| `relay-hood`, `relay-tray` | Relay box: no display, and an upright to hold the relay socket on its side |
| `angle-gauge` | Checks the angle: it should touch the Solo's front face and underside with no gap |
| `drill-template` | Marks the two bolt holes: hook its lip over the Solo's lower front edge and centre it left to right |

The dimensions are settings at the top of [`make_enclosure.py`](../tools/enclosure/make_enclosure.py), which checks for collisions each time it runs.

## Printing

* **Material:** PETG or ASA. PLA can soften near hot kettles and steam.
* **Orientation:** the STL files are already turned for printing. Use at least 4 walls, since the top carries the bolts.
* **Inserts:** M3 heat-set inserts (4.0 mm holes): 4 in the hood, 4 in the PCB standoffs and, for the display clamp, 2 M2.5 inserts (3.5 mm holes).
* **Display window:** a 1 mm clear sheet, about 54 × 23 mm, sealed into the pocket behind the opening with silicone.

## Bolting It to the Solo

**The Solo has mains wiring inside (120 or 240 V).** Unplug it before opening it, and keep it unplugged until it is closed again. Opening and drilling it may void its warranty.

1. Open the Solo and choose two spots on the bottom panel that are clear of wiring and components. If they differ from the draft, change `BOLTS` and regenerate the hood and the template.
2. Mark the holes from outside with the template.
3. Cover or move aside everything near the holes, and use a drill stop so the bit can't reach the wiring. Drill 4.5 mm holes.
4. Deburr the holes and remove every metal chip. A loose chip can short the mains wiring.
5. Fit two M4 bolts with wide washers and lock nuts. Put the bolt heads inside the Solo and the nuts in the box, so the box can come off without opening the Solo. Keep the bolt heads well clear of live parts.
6. Seal around the holes, so steam and drips can't get into the Solo.
7. Before closing the Solo, check with a meter that the bolts aren't connected to any live or neutral terminal. If the case is metal, check that it still has continuity to the plug's ground pin.

The two boxes share only the bolts. No wires pass between them, and the detector keeps its own 12 VDC adapter.

## Limits

* **Not IP65.** The hood overhangs the tray and the floor has a drain hole, but a printed box isn't sealed against spray. Keep the USB-C port's cap on, since it faces down toward rising steam.
* **The ARM lever is close to the alarm.** There are about 15 mm from the switch's centre to the alarm's edge, so choose a lever that swings less than that.
* **The Nano's USB cable needs a right-angle plug,** because the box is low behind it.
* **Part sizes are typical values.** Check the parts you buy: switches with bodies up to 30 mm wide, 16 mm tall and 35 mm deep; buttons and round connectors in 12.2 mm holes; the USB-C socket in a 22.2 mm hole.
