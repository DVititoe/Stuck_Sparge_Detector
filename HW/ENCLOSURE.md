# 3D-Printed Enclosure (Draft)

**Status:** first draft. Nothing has been printed, and the Solo panel's dimensions below are estimates. **Don't print the full box until the three measurements are in.**

The control box attaches to the underside of the Spike Solo control panel. Its top slopes 15° so that its front face lines up with the panel's.

![Enclosure under a stand-in for the Solo panel](enclosure/enclosure-front.png)

## Measure First

Set these at the top of [`make_enclosure.py`](../tools/enclosure/make_enclosure.py), then regenerate.

| Setting | What to measure | Draft value |
| :--- | :--- | :--- |
| `WIDTH` | Width of the panel body at its lower edge, without the mounting flanges | 152 mm, estimated from photos |
| `SOLO_DEPTH` | Depth of the flat underside, front to back | Not known. The box is 118 mm deep |
| `ANGLE` | Angle between the front face and the underside. Positive if the underside gets lower toward the back | +15° |

Print `angle-gauge.stl` first (a few grams) and hold it against the panel's front face and underside. It should touch both with no gap.

Also check the hole sizes against the parts you buy. They are typical values: switches, buttons and round connectors 12.2 mm, siren 28.5 mm (43 mm body), USB-C socket 22.2 mm.

## Parts

| Files in [`enclosure/`](enclosure/) | Use |
| :--- | :--- |
| `arduino-hood`, `arduino-tray`, `display-clamp` | Arduino box, for the controller PCB |
| `relay-hood`, `relay-tray` | Relay box: no display, and an upright to hold the relay socket on its side |
| `angle-gauge` | Checks the angle |

* **Hood:** front, sides and sloped top. It stays attached to the Solo panel.
* **Tray:** floor and back, carrying the electronics. Four M3 screws from below release it, so the box opens without being taken off the panel.
* **Connectors:** 12 VDC, float and temperature probe on the right; USB-C, reset and units on the left.

![Inside of the Arduino box, with the hood lifted](enclosure/enclosure-inside.png)

## Printing and Assembly

* **Material:** PETG or ASA. PLA can soften near hot kettles and steam.
* **Orientation:** the STL files are already turned for printing: the hood on its front face, the tray on its floor. Use at least 4 walls.
* **Inserts:** M3 heat-set inserts (4.0 mm holes): 4 in the hood, 4 in the PCB standoffs and 2 for the display clamp.
* **Display window:** a 1 mm clear sheet, about 54 × 24 mm, sealed into the pocket behind the opening with silicone.

## Attaching It to the Solo Panel

**Don't drill the Solo panel.** It has mains wiring inside. Use strong double-sided foam tape (such as 3M VHB) or reclosable fasteners (such as 3M Dual Lock) over most of the sloped top, on clean, degreased surfaces. Test it with extra weight before trusting it, and fit a safety tether, because the box may hang near hot wort. Keep it clear of the panel's vents and cables.

## Limits

* **Not IP65.** The hood overhangs the tray and the floor has a drain hole, but a printed box isn't sealed against spray.
* **The ARM switch lever is close to the siren.** With the draft width there are about 10 mm between the switch's centre and the siren's edge. Choose a short lever, mount the switches to move up and down, or use a smaller siren.
