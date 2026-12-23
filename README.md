# Stuck Sparge Detector

An alarm for the [Spike Brewing Solo](https://spikebrewing.com) that warns you when the mash gets stuck, before wort overflows or the heating element burns out.

**The problem:** During the mash, the Solo's pump draws wort from the bottom of the kettle and returns it to the top of the grain basket. The wort then drains down through the grain and out through the screen at the bottom of the basket. If grain clogs that screen, you have a stuck mash (also called a stuck sparge). Wort can't drain out, but the pump keeps adding more on top, so two things go wrong at once:

* **The basket fills up**, and hot wort can spill over the rim.
* **The kettle below runs low**, which can expose the heating element and burn it out.

If you've stepped away, you may not notice until it's too late.

**The solution:** The Stuck Sparge Detector watches the wort level inside the grain basket and sounds a loud alarm when it rises too high. It's a standalone, do-it-yourself project that works independently of your brewing controller.

![Float sensor clamped to the rim of a Spike Solo grain basket, about 1 inch above the normal wort level](HW/mechanical-layout.png)

**How it works:** A stainless float sensor hangs inside the grain basket from a clamp on the basket rim. Once the pump is running and the wort level is steady, slide the tube until the sensor sits about 1" above the wort. If the mash sticks, the rising wort lifts the float and sets off the alarm. Leave the kettle lid off during the mash, because the sensor tube stands above the rim.

**The control box:** The float's cable plugs into a small control box, designed to bolt under the Spike Solo controller. Its front panel has only what you watch and use while brewing:
* a **power switch** that lights green while the box is on.
* an **ARM switch** that lights yellow while the alarm is armed and the probe is plugged in.
* the **alarm**.

The float connector and the 12 VDC jack are on the left side.

![Front panel concept: lighted power and ARM switches, the alarm and an optional temperature display](HW/front-panel.png)

This drawing is a concept, not to scale. It shows the [optional Arduino upgrade](#optional-arduino-upgrade), which adds the temperature display; see [Enclosures](#enclosures) for both boxes.

**When the alarm sounds:** Turn the ARM switch off to silence it. Turn off the heating element and the pump, then stir the mash for about a minute to clear the screen. Restart the pump, and check that the wort is draining and the kettle has refilled enough to cover the element before turning it back on. Then turn ARM back on.

## Safety Disclaimer

**WARNING — POWER, HEAT & LIQUIDS:** The control box runs on 12 VDC from a UL-listed plug-in adapter, so there is no 120 VAC wiring inside it. Use a center-positive adapter rated 12 VDC and at least 1 A, keep the adapter and its outlet away from wort and water, and plug it into a GFCI-protected outlet. Unplug the adapter before opening the enclosure. This is a DIY hobby project provided **AS IS** with no warranty of any kind—you are responsible for safe assembly and compliance with local electrical codes.

## Features

* **No PCB, no microcontroller, no firmware:** The control box is a 12 V relay and two lighted switches, wired point to point on screw terminals.
* **Food-Safe, Steam-Immune Sensing:** Uses an **Omega LVN-40** (316 SS, 300°F rated) vertical float switch configured as Normally Closed (NC) when dry.
* **Fail-Safe Float Loop:** Current through the float holds the relay in. Wort lifting the float, an unplugged probe or a broken wire all release the relay and sound the siren. A shorted cable reads as dry and is **not** detected, so test the float before each brew day.
* **Lighted Switches:** The power switch lights green while the box is on. The ARM switch lights yellow while the alarm is armed and the probe is plugged in and dry.
* **High-dB Alarm & ARM Switch:** 12 V piezo siren (95–105+ dB), enabled and disabled by an ARM toggle switch. Turn ARM off before stirring the mash, and back on afterwards.
* **Tool-Free Rim Mounting:** Rim clamp with rod mount + horizontal stainless rod + right-angle laboratory bosshead clamp + 3/8" OD hollow 316L stainless tube.

### Optional Arduino Upgrade

For builders comfortable loading firmware, an [Arduino Nano control box](HW/ARDUINO_UPGRADE.md) can replace the relay. It adds a 1–2 s alarm delay that rides through splashes from stirring, so ARM can stay on while you stir, and, for an unplugged probe, a blinking ARM lamp and rapid beeps from a small buzzer on the circuit board. It can also add an optional temperature readout, separate from the alarm: a PT100 probe that can go wherever the brewer likes (on a wort chiller, for example) and a 4-digit display, with a push button to switch between °F and °C. Firmware is loaded through a sealed USB-C port on the outside of the box, so it never needs opening, and a panel reset button restarts the Nano. It uses the same float probe and fixture, and has its own [enclosure](#enclosures). An optional [controller PCB](HW/ARDUINO_UPGRADE.md#controller-pcb) replaces the point-to-point wiring: the Nano, temperature amplifier and regulator plug into sockets, and every panel part connects to a screw terminal or plug.

## Enclosures

There is a 3D-printed enclosure for each version of the control box. Both are the same size (152 mm wide, 100 mm deep and 51 mm tall at the front) and bolt to the underside of the Spike Solo controller with two M4 bolts. The top slopes to match the Solo's underside, so the front faces line up.

| Relay box (main design) | Arduino box (optional upgrade) |
| :---: | :---: |
| ![Relay box under a stand-in for the Solo controller](HW/enclosure/relay/relay-front.png) | ![Arduino box under a stand-in for the Solo controller](HW/enclosure/arduino/arduino-front.png) |
| Power switch, ARM switch and alarm | Adds a temperature display and probe connector, units and reset buttons, and a USB-C port |

The dark block is a stand-in for the Solo controller.

**These are drafts.** Nothing has been printed, and the Solo's exact dimensions are still needed. Don't print a box or drill the Solo yet. [ENCLOSURE.md](HW/ENCLOSURE.md) has labelled pictures of the insides, the files, the hardware you need, and the printing, assembly and bolting steps.

## Repository Structure

* `README.md` — Project overview, safety disclaimer, and quick start.
* `HW/` — Hardware design files:
  * `HARDWARE.md` — Primary design: mechanical layout, relay control box wiring, float switch rating, CONOPS, complete Bill of Materials (BOM) and checklist.
  * `ARDUINO_UPGRADE.md` — Optional upgrade: Arduino Nano control box with an optional PT100 temperature display, pin-by-pin wiring, 10 kΩ EOL thresholds, controller PCB, firmware requirements and upgrade parts.
  * `relay-wiring.drawio` — Relay control box wiring diagram (editable draw.io source).
  * `relay-wiring.png` — Exported image of the relay wiring diagram, shown in `HARDWARE.md`.
  * `relay-harness.drawio` — Relay control box panel wiring diagram, with socket terminal numbers and numbered wires (editable draw.io source).
  * `relay-harness.png` — Exported image of the relay panel wiring diagram, shown in `HARDWARE.md`.
  * `arduino-wiring.drawio` — Arduino control box overview diagram (editable draw.io source).
  * `arduino-wiring.png` — Exported image of the Arduino overview diagram, shown in `ARDUINO_UPGRADE.md`.
  * `arduino-harness.drawio` — Panel wiring diagram for the controller PCB, numbered to match the wire list (editable draw.io source).
  * `arduino-harness.png` — Exported image of the panel wiring diagram, shown in `ARDUINO_UPGRADE.md`.
  * `front-panel.drawio` — Front panel concept for the control box (editable draw.io source).
  * `front-panel.png` — Exported image of the front panel concept, shown here and in `ARDUINO_UPGRADE.md`.
  * `mechanical-layout.drawio` — Sensor mounting diagram (editable draw.io source).
  * `mechanical-layout.png` — Exported image of the mounting diagram, shown here and in `HARDWARE.md`.
  * `pcb/` — Optional controller PCB for the Arduino upgrade (KiCad 10 project):
    * `stuck_sparge_controller.kicad_pro` / `.kicad_sch` / `.kicad_pcb` — Project, schematic and board.
    * `Stuck_Sparge.kicad_sym` / `Stuck_Sparge.pretty/` — Project symbols and footprints for the MAX31865 breakout and the Pololu regulator.
    * `stuck_sparge_controller-schematic.pdf` / `.png` — Exported schematic.
    * `controller-board-3d.png` / `controller-board-top.png` — Board renders.
    * `fabrication/` — Gerbers and drill files (and a zip to upload to a PCB maker), plus the board's parts list.
  * `ENCLOSURE.md` — Draft 3D-printed enclosures, for the relay and Arduino boxes, that bolt under the Spike Solo control panel.
  * `enclosure/` — Their STL and STEP files and pictures, in `relay/` and `arduino/`.
* `tools/` — Scripts that generate the controller PCB (`pcb/`), the four wiring diagrams and the front panel concept (`diagrams/`), and the enclosures (`enclosure/`). See `tools/README.md`.
* `platformio.ini` — PlatformIO project for the Arduino upgrade's firmware.
* `src/` — Firmware source (C++, TaskManagerIO). See the Firmware section of `ARDUINO_UPGRADE.md`.
* `LICENSE` — MIT License.

## Quick Start

1. Assemble the rim-clamp bosshead fixture and route the Omega LVN-40 leads up through the hollow 3/8" 316L tube (see [HARDWARE.md](HW/HARDWARE.md)).
2. Solder a **10 kΩ, 1/4 W EOL resistor** across the two pins *inside the probe-side plug* (in parallel with the NC float switch). The relay box doesn't need it, but it makes the probe ready for the Arduino upgrade.
3. Build the relay control box in a project box or the draft [3D-printed enclosure](HW/ENCLOSURE.md), powered by a **12 VDC plug-in adapter** through a panel jack, reverse-polarity diode and power switch.
4. Run the **Assembly & Verification Checklist** in [HARDWARE.md](HW/HARDWARE.md) before your first brew. Remove the probe before lifting out the grain basket, and keep it out for the boil; its wires have PVC insulation.

## License

This project is released under the [MIT License](LICENSE).
