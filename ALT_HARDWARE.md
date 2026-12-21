# Alternate Hardware Architecture (Exploration)

**Status:** Exploring. Nothing here replaces [HARDWARE.md](HARDWARE.md), which remains the current v2 design. The rev A schematic is drawn. It passes KiCad's electrical rules check, and a simplified simulation of its logic matches the CONOPS below. The board is not laid out, and nothing has been built or tested.

## 1. Goals

* Replace the Arduino Nano with a custom PCB that uses standard logic chips: no microcontroller and no firmware. Most homebrewers have no experience compiling or loading firmware, and a finished board is easier to understand and build.
* Simplify the concept of operations (CONOPS) so the hardware stays simple.
* Keep the v2 sensor, probe plug (including its 10 kΩ EOL resistor), fixture and mute button.
* Power everything from a plug-in 12 VDC adapter, so there is no 120 VAC inside the box.

## 2. CONOPS

| State | Status light | Small buzzer (on PCB) | Siren |
| :--- | :--- | :--- | :--- |
| Power off | OFF | OFF | OFF |
| On, probe **unplugged** | **OFF** (v2: blinks at 2 Hz) | **ON** (new) | OFF |
| On, probe connected, dry | ON | OFF | OFF |
| On, high water | ON | OFF | ON after about 1–2 s |
| On, high water, muted | ON | OFF | OFF for about 3 min, then ON again |

* Light on means "powered, and the probe is plugged in".
* The mute button affects only the siren, not the buzzer. To stop the buzzer, plug the probe in or turn the power off.
* If the water level drops, the mute is canceled after about 1–2 s, so the next high-water event sounds immediately after its normal delay.
* Pressing the button again during a mute does not extend it, and a stuck button cannot silence the siren for more than one mute period.
* Cable faults behave as in v2: a break between the plug and the float sounds the siren, but a **shorted cable reads as dry and is not detected**. Test the float before each brew day.

## 3. Proposed Architecture

![Control board schematic](alt-control-board-schematic.png)

The editable schematic is in the KiCad 9 project at [Kicad/stuck_sparge_cntl](Kicad/stuck_sparge_cntl/), with a [PDF copy](Kicad/stuck_sparge_cntl/stuck_sparge_cntl.pdf). The three CD4000-series symbols are in the project's own `stuck_sparge.kicad_sym` library. After changing the schematic, re-export the PDF and `alt-control-board-schematic.png`.

A plug-in adapter supplies 12 VDC through a panel jack and the power switch, so there is no 120 VAC in the box. Everything on the board runs directly from 12 VDC, so no 5 V regulator is needed.

```
probe -> filter -> U1 LM339 --+-- plugged in -----------> Q2 -> status light
                  comparators +-- unplugged ------------> Q3 -> PCB buzzer
                              +-- high water -> delay -> U2 -> Q1 -> siren
                                                         ^
                  mute button -> U2 -> U3 mute latch ----+
                                        ^  |
                                        |  v
                                    U4 3 min timer
```

### Sensor input (U1, LM339 quad comparator)

A 10 kΩ pull-up to 12 V and the 10 kΩ EOL resistor in the plug give three voltages. A 10 kΩ / 20 kΩ / 10 kΩ divider from the same 12 V sets the thresholds at 3 V and 9 V, so supply variation cancels out.

| Probe | Sensor voltage | Range |
| :--- | :---: | :---: |
| Dry (float switch closed) | ~0 V | below 3 V |
| High water (EOL resistor only) | ~6 V | 3–9 V |
| Unplugged | ~12 V | above 9 V |

The four comparators are used as follows:

* Two with their outputs tied together, high only between 3 V and 9 V: **high water**
* One, high below 9 V: **status light**
* One, high above 9 V: **buzzer**

Each open-collector output node needs a pull-up resistor to 12 V.

### Logic

| Ref | Part | Job |
| :--- | :--- | :--- |
| U2 | CD4093 quad Schmitt NAND | Squares up the delay and the button signal; combines "high water" with "not muted" |
| U3 | CD4013 flip-flop (one half used) | Remembers that mute was pressed; cleared by the timer or when the water drops |
| U4 | CD4060 oscillator and counter | Times the mute |

* **Alarm delay:** 1.5 MΩ and 1 µF give about 1.3 s typical (roughly 0.9–1.9 s, because the CD4093's switching voltage varies from chip to chip). It works in both directions, so splashing doesn't make the siren chatter.
* **Mute time:** 100 kΩ and 100 nF give a period of about 22 ms; 8,192 periods is about **180 s**. Use 68 kΩ for about 2 min or 150 kΩ for about 4.5 min.
* **Why not a 555 timer:** Several minutes would need a large electrolytic capacitor. Its leakage can exceed the tiny charging current, so the timer might never finish and the siren would stay muted.
* **Power-up:** The delay capacitor starts empty, which holds the mute latch cleared, so the unit always starts unmuted.

### Outputs

| Ref | Part | Load |
| :--- | :--- | :--- |
| Q1 | 2N7000 | Siren, 6–22 mA |
| Q2 | 2N7000 | Status light, about 28 mA |
| Q3 | 2N7000 | PCB buzzer, 30 mA |

The v2 design used an IRLZ44N for the siren because it budgeted 150–300 mA. The selected siren draws far less, so all three drivers are the same part.

Also on the board: reverse-polarity diode on the 12 V input, 100 µF bulk capacitor, 100 nF capacitor at each chip, flyback diodes for the siren and buzzer, four M3 mounting holes, and screw terminals.

### Selected off-board parts

| Part | Selection | Key specs (from the manufacturer's datasheet) |
| :--- | :--- | :--- |
| Siren | Mallory Sonalert **SC616N**, plus **ACC03** gasket | 6–16 VDC; continuous tone, 2,900 Hz; 91–103 dB(A) typical at 2 ft (80 at 6 V, 95 at 16 V); 6–22 mA; 30 mm panel hole; NEMA 3R, 4X and 12 with the ACC03 gasket |
| Status light | Dialight **659-2606-103F** (green) | 6–60 VDC, constant brightness; 28 mA typical; 1/2" (12.7 mm) panel hole; IP67 and NEMA 4X; 6" 18 AWG leads |
| PCB buzzer (BZ1) | PUI Audio **AI-1223-TWT-12V-R** | 8–16 VDC; 30 mA; 85 dBA minimum at 10 cm; continuous tone, 2,300 Hz; 12 mm diameter, 7.6 mm pin spacing (matches the footprint); washable after soldering |
| 12 VDC adapter | UL-listed, 12 VDC, 1 A or more, 2.1 × 5.5 mm center-positive plug, for example Mean Well **GST18A12-P1J** (12 V, 1.5 A) | Check whether the adapter you choose needs a separate AC cord |
| Power jack | Panel-mount 2.1 mm DC jack, for example Switchcraft **721A** | Must match the adapter's 2.1 mm plug; a 2.5 mm jack such as the 712A will not fit |
| Power switch | SPST toggle rated at least 12 VDC, 2 A, with a sealing boot | Switches the 12 V from the jack to J1 |

* **Why these parts:** Mallory Sonalert and Dialight panel indicators are common choices for industrial control panels. Both come in sealed versions for washdown and wet areas.
* **Loudness:** The siren is quieter than v2's 105 dB target. It is specified at 2 ft, not 10 cm, and gives roughly 90 dB(A) at 12 V. If that is too quiet, consider a louder alarm of 12 VDC or less; Q1 can switch up to about 200 mA.
* **Current:** Everything together draws under 100 mA (siren up to 22 mA, light 28 mA, buzzer 30 mA, chips a few mA), so a 1 A adapter has ample margin.

### Screw terminals

| Ref | Connects to | Pin 1 | Pin 2 |
| :--- | :--- | :--- | :--- |
| J1 | 12 VDC supply | +12 V | Ground |
| J2 | Probe connector | Probe signal | Ground |
| J3 | Siren | +12 V | Switched (-) |
| J4 | Status light | +12 V | Switched (-) |
| J5 | Mute button | Button signal | Ground |

### Board parts list

All parts are through-hole.

| Ref | Value | Qty |
| :--- | :--- | :---: |
| U1 | LM339N, DIP-14 | 1 |
| U2 | CD4093BE, DIP-14 | 1 |
| U3 | CD4013BE, DIP-14 | 1 |
| U4 | CD4060BE, DIP-16 | 1 |
| | IC sockets: 3× DIP-14, 1× DIP-16 | 4 |
| Q1–Q3 | 2N7000, TO-92 | 3 |
| D1 | 1N5819 | 1 |
| D2–D5 | 1N4148 | 4 |
| R15 | 220 Ω | 1 |
| R10 | 1 kΩ | 1 |
| R1, R3, R5, R6, R8, R9 | 10 kΩ | 6 |
| R4 | 20 kΩ | 1 |
| R2, R11, R13, R14, R16 | 100 kΩ (R13 sets the mute time) | 5 |
| R12 | 1 MΩ | 1 |
| R7 | 1.5 MΩ (sets the alarm delay) | 1 |
| C2–C6, C8 | 100 nF ceramic | 6 |
| C9 | 100 nF film (mute timing) | 1 |
| C7 | 1 µF X7R ceramic, 25 V or higher | 1 |
| C1 | 100 µF, 25 V electrolytic | 1 |
| BZ1 | PUI Audio AI-1223-TWT-12V-R | 1 |
| J1–J5 | 2-pin screw terminal, 5.08 mm pitch | 5 |

## 4. Comparison with v2

| | v2 (Arduino Nano) | Alternate (logic chips) |
| :--- | :--- | :--- |
| Firmware | Required | None |
| Behavior changes | Edit code | Change parts or the board |
| Timing accuracy | Precise | Roughly ±20% |
| Control parts | One module | Four inexpensive ICs plus more passives |
| Assembly | Hand wiring | Custom PCB, mostly soldering |
| Power | 12 VDC plug-in adapter (assumed for both designs) | 12 VDC plug-in adapter |

## 5. Decisions

| Date | Decision | Rationale |
| :--- | :--- | :--- |
| 2026-12-20 | Explore replacing the Arduino Nano with a custom PCB | Requested change |
| 2026-12-20 | Probe unplugged: light stays off and a small PCB buzzer sounds | Simplifies the design; no blink circuit needed |
| 2026-12-20 | Use the KiCad project in `Kicad/stuck_sparge_cntl/` | Created for this work |
| 2026-12-20 | No microcontroller, including no ATtiny85 | Homebrewers should not need to compile or load firmware |
| 2026-12-20 | Keep 120 VAC off the board | Keeps mains voltage away from the PCB |
| 2026-12-20 | Through-hole parts only | Easy to hand solder |
| 2026-12-20 | Use KiCad 9 | Already installed; files no longer open in KiCad 7 |
| 2026-12-20 | Power from a plug-in 12 VDC adapter, for this design and the baseline | No 120 VAC wiring in the box |
| 2026-12-20 | Siren: Mallory SC616N. Light: Dialight 659-2606-103F. Buzzer: PUI AI-1223-TWT-12V-R | Standard sealed industrial parts rated for 12 VDC |
| 2026-12-20 | HARDWARE.md and README.md updated to the 12 VDC adapter, with a 1N5819 reverse-polarity diode before the Nano | Adapter replaces the IRM-10-12; a barrel jack can be fed a center-negative adapter |
| 2026-12-20 | v2 wiring diagram updated to the 12 VDC adapter, jack, switch and diode | Matches HARDWARE.md |
| 2026-12-20 | Q1 changed from IRLZ44N to 2N7000; D4 from 1N5819 to 1N4148 | The siren draws only 6–22 mA; fewer part types |

## 6. Open Questions

* **Enclosure:** Not selected yet. It sets the board size and mounting hole positions. The panel needs holes for the siren (30 mm), light (1/2"), mute button, power switch, power jack and probe connector.
* **Siren loudness:** Is about 90 dB(A) at 2 ft loud enough to hear across the brewing area?
* **Remaining parts:** Choose the mute button and probe connector models. v2 calls for a waterproof momentary button and a GX12 or M12 2-pin connector.
* **Breadboard test:** Build the circuit on a breadboard before ordering boards, to confirm the thresholds, delay and mute time with real parts.
