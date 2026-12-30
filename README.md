# Stuck Sparge Detector

An alarm for the [Spike Brewing Solo](https://spikebrewing.com) that warns you when the mash gets stuck, before wort overflows or the heating element burns out.

**The problem:** During the mash, the Solo's pump draws wort from the bottom of the kettle and returns it to the top of the grain basket. The wort then drains down through the grain and out through the screen at the bottom of the basket. If grain clogs that screen, you have a stuck mash (also called a stuck sparge). Wort can't drain out, but the pump keeps adding more on top, so two things go wrong at once:

* **The basket fills up**, and hot wort can spill over the rim.
* **The kettle below runs low**, which can expose the heating element and burn it out.

If you've stepped away, you may not notice until it's too late.

**The solution:** The Stuck Sparge Detector watches the wort level inside the grain basket and sounds a loud alarm when it rises too high. It's a standalone, do-it-yourself project that works independently of your brewing controller.

![Float sensor clamped to the rim of a Spike Solo grain basket, about 1 inch above the normal wort level](HW/mechanical-layout.png)

**How it works:** A stainless float sensor hangs inside the grain basket from a clamp on the basket rim. Once the pump is running and the wort level is steady, slide the tube until the sensor sits about 1" above the wort. If the mash sticks, the rising wort lifts the float and sets off the alarm. Leave the kettle lid off during the mash, because the sensor tube stands above the rim.

**The control box:** The float's cable plugs into a short cable from a small control box, designed to hang under the Spike Solo controller. Its front panel has only what you watch and use while brewing:
* a **FLOAT ALARM switch** that lights red while the float alarm is on and its probe is plugged in and dry.
* a **TEMP ALARM switch**, below it, that lights red while the temperature alarm is on. It can tell you, for example, when the wort has cooled after the boil.
* the **alarm**, which both switches share.
* a **temperature display** for a PT100 probe that can go wherever you like. It is lit while the box is on.

The power switch is at the left rear corner, and the 12 VDC jack and the float and temperature cables are at the back. The power switch is there so that nobody turns the box off by mistake when the alarm sounds.

![Front panel concept: the lighted ARM switch, the alarm and the temperature display](HW/front-panel.png)

This drawing is a concept, not to scale. It shows the [optional Arduino upgrade](#optional-arduino-upgrade). The relay box has two alarm switches, one above the other, and a different display; see [Enclosures](#enclosures) for both boxes.

**When the float alarm sounds:** Turn the FLOAT ALARM switch (ARM on the Arduino box) off to silence it. Turn off the heating element and the pump, then stir the mash for about a minute to clear the screen. Restart the pump, and check that the wort is draining and the kettle has refilled enough to cover the element before turning it back on. Then turn the switch back on. The wort, steam and metal parts are hot enough to burn, so wear heat-resistant gloves and don't reach in to touch the float.

## Safety Disclaimer

**WARNING — POWER, HEAT & LIQUIDS:** The control box runs on 12 VDC from a UL-listed plug-in adapter, so there is no 120 VAC wiring inside it. Use a center-positive adapter rated 12 VDC and at least 1 A, keep the adapter and its outlet away from wort and water, and plug it into a GFCI-protected outlet. Unplug the adapter before opening the enclosure. Mash wort at 145–160°F and its steam can burn you within seconds. This alarm is an aid, not a safety cutoff: it never turns off the pump or the heating element, so don't rely on it as your only check. This is a DIY hobby project provided **AS IS** with no warranty of any kind—you are responsible for safe assembly and compliance with local electrical codes.

## Features

* **No PCB, no microcontroller, no firmware:** The control box is a 12 V relay, three switches, a ready-made temperature meter and a few small parts, wired point to point on screw terminals and lever connectors.
* **Food-Safe, Steam-Immune Sensing:** Uses an **Omega LVN-40** (316 SS, 300°F rated) vertical float switch configured as Normally Closed (NC) when dry.
* **Fail-Safe Float Loop:** Current through the float holds the relay in. Wort lifting the float, an unplugged probe or a broken wire all release the relay and sound the siren. The box does **not** detect a shorted cable, a stuck float, a siren fault or lost power, so test the float before each brew day (see [what it can't detect](HW/HARDWARE.md#what-the-box-cant-detect)).
* **Splash Delay:** A capacitor holds the relay in for about a second (calculated, not yet tested), so a brief splash doesn't sound the siren.
* **Temperature Display:** An off-the-shelf panel meter shows the reading from a PT100 probe, in °F or °C.
* **A Lighted Switch for Each Alarm:** FLOAT ALARM is lit red while that alarm is on and its probe is plugged in and dry. TEMP ALARM is lit while the temperature alarm is on. Either works without the other.
* **Temperature Alarm:** Sounds when the wort cools to, or heats to, a temperature you set on the meter.
* **Alarm:** 12 V panel alarm, shared by both. The float alarm can normally stay on while you stir the mash. The suggested alarm is rated 85 dB at 10 cm; for a noisy brewery, or to hear it from another room, fit a 95–105 dB siren.
* **Tool-Free Rim Mounting:** Rim clamp with rod mount + horizontal stainless rod + right-angle laboratory bosshead clamp + 3/8" OD hollow 316L stainless tube.

### Optional Arduino Upgrade

For builders comfortable loading firmware, an [Arduino Nano control box](HW/ARDUINO_UPGRADE.md) can replace the relay. It sets the 1–2 s splash delay in its firmware, and, for an unplugged probe, adds a blinking ARM lamp and rapid beeps from a small buzzer on the circuit board instead of sounding the siren. Its temperature readout is optional: the same kind of PT100 probe and a 4-digit display, with a jumper on the circuit board to choose °F or °C and a rocker switch to adjust a temperature offset. Firmware is loaded through a covered USB Mini-B port on the outside of the box, so it never needs opening. It uses the same float probe and fixture, and has its own [enclosure](#enclosures). An optional [controller PCB](HW/ARDUINO_UPGRADE.md#controller-pcb) replaces the point-to-point wiring: the Nano, temperature amplifier and regulator plug into sockets, and every panel part connects to a screw terminal or plug.

## Enclosures

There is a 3D-printed enclosure for each version of the control box. Both have the same shape from below and hang under the Spike Solo controller on two aluminum brackets, so the Solo isn't drilled. The body is 200 mm wide, 90 mm deep and 72 mm tall for the relay box or 52 mm for the Arduino box, and follows the slope of the Solo's underside. Two legs reach back to the brackets, and the opening between them leaves room to reach the Solo's own on/off switch.

| Relay box (main design) | Arduino box (optional upgrade) |
| :---: | :---: |
| ![Relay box under a stand-in for the Solo controller](HW/enclosure/relay/relay-front.png) | ![Arduino box under a stand-in for the Solo controller](HW/enclosure/arduino/arduino-front.png) |
| FLOAT ALARM and TEMP ALARM switches, alarm and temperature meter in front; power switch at the left rear corner; float and temperature cables at the back | 20 mm shorter, with one ARM switch and a different display. Adds an offset rocker and a USB port |

The dark block is a stand-in for the Solo controller, and the gray plates behind it are the brackets.

**These are drafts.** Nothing has been printed yet. [ENCLOSURE.md](HW/ENCLOSURE.md) has labelled pictures of the insides, the files, the hardware you need, and the bracket, printing, assembly and mounting steps.

## Repository Structure

**Guides**

* [`HW/HARDWARE.md`](HW/HARDWARE.md) — Main design: the relay control box, float probe, parts list and checklist.
* [`HW/ARDUINO_UPGRADE.md`](HW/ARDUINO_UPGRADE.md) — Optional Arduino control box: wiring, controller PCB, firmware and parts.
* [`HW/ENCLOSURE.md`](HW/ENCLOSURE.md) — Draft 3D-printed enclosures for both boxes.
* [`HW/parts-list.xlsx`](HW/parts-list.xlsx) — Arduino build parts list with buying links, checks and a cost summary, for review.
* [`tools/README.md`](tools/README.md) — How to regenerate the PCB, diagrams and enclosures.
* [`TODO.md`](TODO.md) — Open work: what to measure, decide and test, and when.

**Diagrams** (each has an editable `.drawio` file beside it)

* [`HW/mechanical-layout.png`](HW/mechanical-layout.png) — Sensor mounting.
* [`HW/front-panel.png`](HW/front-panel.png) — Front panel concept.
* [`HW/relay-wiring.png`](HW/relay-wiring.png) and [`HW/relay-harness.png`](HW/relay-harness.png) — Relay box circuit and panel wiring.
* [`HW/arduino-wiring.png`](HW/arduino-wiring.png) and [`HW/arduino-harness.png`](HW/arduino-harness.png) — Arduino box overview and panel wiring.

**Folders**

* [`HW/pcb/`](HW/pcb/) — KiCad project for the optional controller PCB, with board pictures and fabrication files.
* [`HW/enclosure/`](HW/enclosure/) — Enclosure STL and STEP files and pictures, in `relay/` and `arduino/`, and the drawing of the Solo, the enclosure and the brackets.
* [`src/`](src/) — Arduino firmware, built with PlatformIO.
* [`tools/`](tools/) — Scripts that generate the PCB, diagrams and enclosures.

## Quick Start

1. Assemble the rim-clamp bosshead fixture and route the Omega LVN-40 leads up through the hollow 3/8" 316L tube (see [HARDWARE.md](HW/HARDWARE.md)).
2. Solder a **10 kΩ, 1/4 W EOL resistor** across the two pins *inside the probe-side plug* (in parallel with the NC float switch). The relay box doesn't need it, but it makes the probe ready for the Arduino upgrade.
3. Build the relay control box in a project box or the draft [3D-printed enclosure](HW/ENCLOSURE.md), powered by a **12 VDC plug-in adapter** through a panel jack, reverse-polarity diode and power switch.
4. Run the **Assembly & Verification Checklist** in [HARDWARE.md](HW/HARDWARE.md#6-assembly--verification-checklist), starting with the box open, before your first brew. Remove the probe before lifting out the grain basket, and keep it out for the boil; its wires have PVC insulation.

## License

This project is released under the [MIT License](LICENSE).
