# Stuck Sparge Detector

An alarm for the [Spike Brewing Solo](https://spikebrewing.com) that warns you when the mash gets stuck, before wort overflows or the heating element burns out.

**The problem:** During the mash, the Solo's pump draws wort from the bottom of the kettle and returns it to the top of the grain basket. The wort then drains down through the grain and out through the screen at the bottom of the basket. If grain clogs that screen, you have a stuck mash (also called a stuck sparge). Wort can't drain out, but the pump keeps adding more on top, so two things go wrong at once:

* **The basket fills up**, and hot wort can spill over the rim.
* **The kettle below runs low**, which can expose the heating element and burn it out.

If you've stepped away, you may not notice until it's too late.

**The solution:** The Stuck Sparge Detector watches the wort level inside the grain basket and sounds a loud alarm when it rises too high. It's a standalone, do-it-yourself project that works independently of your brewing controller.

![Float sensor clamped to the rim of a Spike Solo grain basket, about 1 inch above the normal wort level](HW/mechanical-layout.png)

**How it works:** A stainless float sensor hangs inside the grain basket from a clamp on the basket rim. Once the pump is running and the wort level is steady, slide the tube until the sensor sits about 1" above the wort. If the mash sticks, the rising wort lifts the float and sets off the alarm. Leave the kettle lid off during the mash, because the sensor tube stands above the rim.

**The control box:** The float's cable plugs into a short cable from a small control box, designed to hang under the Spike Solo controller. Its front panel has only what you need while brewing:
* a red **power light**, lit while the box is on.
* a **FLOAT ALARM switch** that lights red while the alarm is on and the probe is plugged in and dry.
* the **alarm**.

The power switch is at the left rear corner, so that nobody turns the box off by mistake when the alarm sounds. The float cable and the 12 VDC cable leave from the back. Each ends in a waterproof connector, with a different number of pins so they can't be mixed up.

![The control box under a stand-in for the Solo controller: power light, FLOAT ALARM switch and alarm](HW/enclosure/primary/primary-front.png)

An [alternate design](#alternate-design) adds a temperature display with its own alarm, in a taller box.

**When the alarm sounds:** Turn the FLOAT ALARM switch off to silence it. Turn off the heating element and the pump, then stir the mash for about a minute to clear the screen. Restart the pump, and check that the wort is draining and the kettle has refilled enough to cover the element before turning it back on. Then turn the switch back on. The wort, steam and metal parts are hot enough to burn, so wear heat-resistant gloves and don't reach in to touch the float.

## Safety Disclaimer

**WARNING — POWER, HEAT & LIQUIDS:** The control box runs on 12 VDC from a UL-listed plug-in adapter, so there is no 120 VAC wiring inside it. Use an adapter rated 12 VDC and at least 1 A, and check the [polarity of its connector](HW/HARDWARE.md#power-connector) before first use. Keep the adapter and its outlet away from wort and water, and plug it into a GFCI-protected outlet. Unplug the adapter before opening the enclosure. Mash wort at 145–160°F and its steam can burn you within seconds. This alarm is an aid, not a safety cutoff: it never turns off the pump or the heating element, so don't rely on it as your only check. This is a DIY hobby project provided **AS IS** with no warranty of any kind—you are responsible for safe assembly and compliance with local electrical codes.

## Features

* **No PCB, no microcontroller, no firmware:** The control box is a 12 V relay, two switches, a light, an alarm and a few small parts, wired point to point on screw terminals and lever connectors.
* **Food-Safe, Steam-Immune Sensing:** Uses an **Omega LVN-40** (316 SS, 300°F rated) vertical float switch configured as Normally Closed (NC) when dry.
* **Fail-Safe Float Loop:** Current through the float holds the relay in. Wort lifting the float, an unplugged probe or a broken wire all release the relay and sound the siren. The box does **not** detect a shorted cable, a stuck float, a siren fault or lost power, so test the float before each brew day (see [what it can't detect](HW/HARDWARE.md#what-the-box-cant-detect)).
* **Splash Delay:** A capacitor holds the relay in for about a second (calculated, not yet tested), so a brief splash doesn't sound the siren.
* **Lighted Alarm Switch:** FLOAT ALARM is lit red only while the alarm is on and the probe is plugged in and dry, so a glance shows that you're protected.
* **Low Profile:** The 3D-printed box is only 43 mm (1.7") tall and follows the slope of the Solo's underside.
* **Alarm:** 12 V panel alarm. It can normally stay on while you stir the mash. The suggested alarm is rated 85 dB at 10 cm; for a noisy brewery, or to hear it from another room, fit a 95–105 dB siren.
* **Tool-Free Rim Mounting:** Rim clamp with rod mount + horizontal stainless rod + right-angle laboratory bosshead clamp + 3/8" OD hollow 316L stainless tube.

### Alternate Design

The [alternate design](HW/ALTERNATE.md) uses the same float probe and relay circuit, and adds a panel meter that shows the temperature from a PT100 probe, in °F or °C. The meter can also sound the alarm when the wort cools to, or heats to, a temperature you set. A second switch, **TEMP ALARM**, turns that alarm on and off. It has no power light, because the display is lit while the power is on. The parts for a complete build cost about $60–80 more.

## Enclosures

There is a 3D-printed enclosure for each design. Both have the same shape from below and hang under the Spike Solo controller on two aluminum brackets, so the Solo isn't drilled. The body is 200 mm wide and 90 mm deep, and follows the slope of the Solo's underside. Two legs reach back to the brackets, and the opening between them leaves room to reach the Solo's own on/off switch.

| Primary box | Alternate box |
| :---: | :---: |
| ![Primary box under a stand-in for the Solo controller](HW/enclosure/primary/primary-front.png) | ![Alternate box under a stand-in for the Solo controller](HW/enclosure/alternate/alternate-front.png) |
| **43 mm tall.** Power light, FLOAT ALARM switch and alarm | **72 mm tall.** FLOAT ALARM and TEMP ALARM switches, alarm and temperature meter |

The dark block is a stand-in for the Solo controller, and the gray plates behind it are the brackets.

**These are drafts.** Nothing has been printed yet. [ENCLOSURE.md](HW/ENCLOSURE.md) has labelled pictures of the insides, the files, the hardware you need, and the bracket, printing, assembly and mounting steps.

## Repository Structure

**Guides**

* [`HW/HARDWARE.md`](HW/HARDWARE.md) — Primary design: the control box, float probe, parts list and checklist.
* [`HW/ALTERNATE.md`](HW/ALTERNATE.md) — Alternate design: what changes to add the temperature display and alarm.
* [`HW/ENCLOSURE.md`](HW/ENCLOSURE.md) — Draft 3D-printed enclosures for both boxes.
* [`HW/parts-list.xlsx`](HW/parts-list.xlsx) — Parts list with buying links, checks and a cost summary, for review.
* [`tools/README.md`](tools/README.md) — How to regenerate the diagrams and enclosures.
* [`TODO.md`](TODO.md) — Open work: what to measure, decide and test, and when.

**Diagrams** (each has an editable `.drawio` file beside it)

* [`HW/mechanical-layout.png`](HW/mechanical-layout.png) — Sensor mounting.
* [`HW/primary-wiring.png`](HW/primary-wiring.png) and [`HW/primary-harness.png`](HW/primary-harness.png) — Primary box circuit and panel wiring.
* [`HW/alternate-wiring.png`](HW/alternate-wiring.png) and [`HW/alternate-harness.png`](HW/alternate-harness.png) — Alternate box circuit and panel wiring.

**Folders**

* [`HW/enclosure/`](HW/enclosure/) — Enclosure STL and STEP files and pictures, in `primary/` and `alternate/`, and the drawing of the Solo, the enclosure and the brackets.
* [`tools/`](tools/) — Scripts that generate the diagrams and enclosures.

An earlier version had an optional Arduino controller with its own circuit board and firmware. It is kept under the git tag `final-pcb-design`.

## Quick Start

1. Assemble the rim-clamp bosshead fixture and route the Omega LVN-40 leads up through the hollow 3/8" 316L tube (see [HARDWARE.md](HW/HARDWARE.md)).
2. Optional: solder a **10 kΩ, 1/4 W resistor** across the two pins *inside the probe-side plug* (in parallel with the NC float switch). It makes the probe easier to test with a multimeter.
3. Build the control box in a project box or the draft [3D-printed enclosure](HW/ENCLOSURE.md), powered by a **12 VDC plug-in adapter** through a waterproof cable connector, reverse-polarity diode and power switch.
4. Run the **Assembly & Verification Checklist** in [HARDWARE.md](HW/HARDWARE.md#6-assembly--verification-checklist), starting with the box open, before your first brew. Remove the probe before lifting out the grain basket, and keep it out for the boil; its wires have PVC insulation.

## License

This project is released under the [MIT License](LICENSE).
