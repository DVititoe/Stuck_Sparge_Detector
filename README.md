# Stuck Sparge Detector

An alarm for the [Spike Brewing Solo](https://spikebrewing.com) that warns you when the mash gets stuck, before wort overflows or the heating element burns out.

**The problem:** During the mash, the Solo's pump draws wort from the bottom of the kettle and returns it to the top of the grain basket. The wort then drains down through the grain and out through the screen at the bottom of the basket. If grain clogs that screen, you have a stuck mash (also called a stuck sparge). Wort can't drain out, but the pump keeps adding more on top, so two things go wrong at once:

* **The basket fills up**, and hot wort can spill over the rim.
* **The kettle below runs low**, which can expose the heating element and burn it out.

If you've stepped away, you may not notice until it's too late.

**The solution:** The Stuck Sparge Detector watches the wort level inside the grain basket and sounds a loud alarm when it rises too high. It's a standalone, do-it-yourself project that works independently of your brewing controller.

![Float sensor clamped to the rim of a Spike Solo grain basket, about 1 inch above the normal wort level](mechanical-layout.png)

**How it works:** A stainless float sensor hangs inside the grain basket from a clamp on the basket rim. Once the pump is running and the wort level is steady, slide the tube until the sensor sits about 1" above the wort. If the mash sticks, the rising wort lifts the float and sets off the alarm. Leave the kettle lid off during the mash, because the sensor tube stands above the rim.

**When the alarm sounds:** Turn off the heating element and the pump, then stir the mash for about a minute to clear the screen. Restart the pump, and check that the wort is draining and the kettle has refilled enough to cover the element before turning it back on.

## Safety Disclaimer

**WARNING — 120 VAC MAINS & ISOLATION:** This project combines 120 VAC mains wiring inside the control box with isolated low-voltage DC (12 V / 5 V) logic. Always unplug the power cord before opening the enclosure or servicing wiring, fuse the AC hot leg (1 A slow-blow), shroud all AC terminals with heat-shrink or barrier walls, bond earth ground to the metal switch body and any other exposed mains-side metal, and keep earth ground isolated from DC GND and the kettle wall. Plug the unit into a GFCI-protected outlet. This is a DIY hobby project provided **AS IS** with no warranty of any kind—you are responsible for safe assembly and compliance with local electrical codes.

## Features

* **Food-Safe, Steam-Immune Sensing:** Uses an **Omega LVN-40** (316 SS, 300°F rated) vertical float switch configured as Normally Closed (NC) when dry.
* **3-State Probe Detection (10 kΩ EOL):** Distinguishes between **Connected & Dry**, **High Water**, and **Disconnected** (probe unplugged) over a single analog pin (`A0`) using a 10 kΩ End-of-Line resistor inside the probe connector. A broken wire between the plug and the float reads as High Water and sounds the alarm. A shorted cable reads as Dry and is **not** detected, so test the float before each brew day.
* **Status Light Feedback** (12 V LED indicator, separate from the mains power switch):
  * **OFF:** Power off.
  * **BLINKING (2 Hz):** Powered on, probe disconnected.
  * **SOLID ON:** Powered on, probe connected.
* **High-dB Alarm & Timed Mute:** 12 V piezo siren (95–105+ dB) with a momentary mute button that silences the alarm for a configurable window (e.g., 2–5 minutes) before automatically re-arming.
* **Tool-Free Rim Mounting:** Rim clamp with rod mount + horizontal stainless rod + right-angle laboratory bosshead clamp + 3/8" OD hollow 316L stainless tube.

## Repository Structure

* `README.md` — Project overview, safety disclaimer, and quick start.
* `HARDWARE.md` — Full mechanical layout, Arduino Nano pin-by-pin schematic, 10 kΩ EOL thresholds, component sizing, and complete Bill of Materials (BOM).
* `control-box-wiring.drawio` — Block-style control box wiring diagram (editable draw.io source).
* `control-box-wiring.png` — Exported image of the wiring diagram, shown in `HARDWARE.md`.
* `mechanical-layout.drawio` — Sensor mounting diagram (editable draw.io source).
* `mechanical-layout.png` — Exported image of the mounting diagram, shown here and in `HARDWARE.md`.
* `LICENSE` — MIT License.

## Quick Start

1. Assemble the rim-clamp bosshead fixture and route the Omega LVN-40 leads up through the hollow 3/8" 316L tube (see [HARDWARE.md](HARDWARE.md)).
2. Solder a **10 kΩ, 1/4 W EOL resistor** across the two pins *inside the probe-side plug* (in parallel with the NC float switch).
3. Build the Arduino Nano control box using the **Mean Well IRM-10-12** power supply (no buck converter required—12 VDC feeds `VIN` directly).
4. Flash your Arduino Nano sketch (implementing `A0` 3-state reading, 1–2 s debounce, 2 Hz LED blink on disconnect, and timed mute on `D2`).
5. Run the **Assembly & Verification Checklist** in [HARDWARE.md](HARDWARE.md) before your first brew. Remove the probe before lifting out the grain basket, and keep it out for the boil; its wires have PVC insulation.

## License

This project is released under the [MIT License](LICENSE).
