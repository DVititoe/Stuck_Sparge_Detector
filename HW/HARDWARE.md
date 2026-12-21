# Hardware Design, Schematic & Bill of Materials (v2)

| Parameter | Specification |
| :--- | :--- |
| **Sensor** | Omega LVN-40 (316 SS, 1/8" NPT male, 300°F, SPST) |
| **Mount Type** | Rim-Clamp Bosshead Fixture (Option A — All-Metal) |
| **Controller** | Arduino Nano (5 V / ATmega328P) |
| **Power Input** | 12 VDC plug-in adapter (UL-listed, ≥ 1 A, 2.1 mm center-positive plug) |
| **Operating Temp** | 145°F – 160°F (63–71°C) |

---

## 1. Key Design Decisions & Rationale

### Sensor Selection: Omega LVN-40

| Sensor Type | Example / Est. Cost | Steam Immunity | Residual Reset Risk | Decision |
| :--- | :--- | :--- | :--- | :--- |
| **316 SS Float Switch** | Omega LVN-40 (\~\$114–\$122) | Immune | Low (sugar rinse) | **SELECTED** |
| Conductive Probe | Lumenite (\~\$272) / DIY (\~\$15–\$40) | Moderate (condensate) | Moderate–High | Not selected |
| PTFE Capacitive | Balluff BCS0070 (\~\$323+) | Moderate–High | High (clinging drops) | Rejected |

### Mechanical Fixture: All-Metal Rim-Clamp Bosshead (Option A)

The Spike Solo grain basket's 1.5" Tri-Clamp port is already used to return recirculated wort, so the sensor clamps to the basket rim instead. The design uses a rim clamp with a rod mount, lined with food-grade silicone, a short horizontal stainless rod, a right-angle laboratory bosshead clamp, and a 3/8" OD hollow 316L stainless tube. It requires zero fabrication, handles 160°F vapor without warping, sanitizes easily, and adjusts tool-free with a thumbscrew.

### Microcontroller: Arduino Nano (5 V)

The control box needs only **4 GPIO pins**. The Arduino Nano (45 × 18 mm) was selected over the Seeed Studio XIAO SAMD21 Plus because:

* **No buck converter needed:** 12 VDC from the plug-in adapter feeds directly into `VIN` (7–12 V recommended).
* **Native 5 V logic:** Drives standard logic-level N-channel MOSFET gates cleanly with better noise immunity.

### 3-State Detection: 10 kΩ End-of-Line (EOL) Resistor

Flipping the LVN-40 float to **Normally Closed (NC)** when dry and soldering a **10 kΩ, 1/4 W resistor** across the two pins *inside the probe-side plug* lets a single 10 kΩ pull-up inside the control box resolve all three states on `A0`: **Dry**, **High Water**, and **Disconnected**.

---

## 2. Mechanical Layout & Key Dimensions

![Mounting the float sensor on a Spike Solo grain basket](mechanical-layout.png)

To edit the diagram, open [mechanical-layout.drawio](mechanical-layout.drawio) in draw.io, then re-export it as `mechanical-layout.png`.

**Supporting details**

* **Setting the height:** Loosen the bosshead thumbscrew and slide the tube until the bottom of the sensor is about 1" above the normal wort level **inside the grain basket**, measured with the pump running and the level steady. If grain clogs the basket screen, the pump keeps adding wort on top, and the rising wort lifts the float and sets off the alarm.
* **Lid:** Leave the lid off during the mash, because the tube, rod and clamp stand above the basket rim.
* **Distance from the basket wall:** Keep the center of the tube 1.5"–2.5" from the inside of the basket, measured at the height of the float because the basket narrows toward the bottom. Keep it clear of the recirculation hose. This leaves at least a 1" gap beside the float so it can move freely.
* **Rim clamp and rod:** Use a clamp with a mount for a 3/8" rod, often sold as a lab "table clamp". Check that its jaws close far enough to grip the thin basket rim with the silicone pads in place. The rod runs horizontally over the rim, and the bosshead joins it to the tube.
* **Tube:** 3/8" outside diameter, 24" long, seamless 316L stainless (0.035"–0.049" wall).
* **Sensor:** The Omega LVN-40 is 2-1/8" long including its threads, with a float 1" in diameter and 1" tall. Install the float so the switch is closed (about 0 Ω) when the float hangs down.
* **Splice:** The sensor's 24" wires end near the top of the tube, so splice them to the extension cable inside it. Stagger the two joints and seal each with adhesive-lined heat-shrink so the splice stays slim and dry.
* **Drip loop:** Let the cable hang lower than the control box connector so condensation drips off before it reaches the box.
* **Basket size:** Per Spike, the Solo basket is 12.0" deep (10 gal), 14.4" (15 gal) or 16.4" (20 gal) below its collar, so a 24" tube reaches the wort in all three.
* **Remove the probe before lifting the basket, and for the boil:** The sensor is rated to 300°F, but its wires have PVC insulation that may not be. Use it for the mash and sparge only.

---

## 3. Control Box Architecture & Wiring

### Wiring Diagram

![Control box wiring diagram](control-box-wiring.png)

To edit the diagram, open [control-box-wiring.drawio](control-box-wiring.drawio) in draw.io, then re-export it as `control-box-wiring.png`.

**Supporting details**

* **DC input:** The 12 VDC adapter plugs into a panel-mount 2.1 mm DC jack. The jack's center (+) contact runs through the power switch to the anode of a **1N5819** Schottky diode. The diode's cathode (striped end) is the box's **+12 V**. The jack's sleeve (−) contact is DC GND. There is no 120 VAC inside the box.
* **Reverse-polarity protection:** The 1N5819 blocks current if someone uses a center-negative adapter, which would otherwise damage the Nano. It drops about 0.4 V, so the box runs at about 11.6 V.
* **+12 V and DC GND:** +12 V feeds the Nano `VIN`, alarm (+), and status light (+). DC GND is shared by the Nano, the Q1 and Q2 sources, the mute button, the sensor input filter, and sensor connector Pin 2.
* **Sensor input circuit:** Inside the control box, a 10 kΩ pull-up connects `5V` to `A0`, a 100 nF capacitor connects `A0` to DC GND, and `A0` connects to sensor connector Pin 1.
* **Probe side:** Inside the probe plug, the 10 kΩ EOL resistor sits across Pin 1 and Pin 2, in parallel with the LVN-40 float switch (closed when dry).

### Pin-by-Pin Wiring Table (Arduino Nano)

| Subsystem | Arduino Nano Pin | Destination / Connection | Passives & Notes |
| :--- | :--- | :--- | :--- |
| **Power Input** | `VIN` & `GND` | +12 V (after the 1N5819) & DC GND | 100 µF + 100 nF across `5V`–`GND` |
| **EOL Pull-Up** | `5V` | 10 kΩ resistor → `A0` | Matches probe-side 10 kΩ EOL resistor |
| **Probe Signal** | `A0` (ADC) | Probe Connector Pin 1 | 100 nF ceramic cap `A0`-to-`GND` (60 Hz filter) |
| **Probe Ground** | `GND` | Probe Connector Pin 2 | 10 kΩ EOL across Pin 1–Pin 2 inside plug |
| **Mute Button** | `D2` | Momentary NO button → `GND` | `INPUT_PULLUP` + optional 100 nF cap |
| **Buzzer Driver (Q1)** | `D3` | 220 Ω → Q1 Gate (`IRLZ44N` / `FQP30N06L`) | 10 kΩ gate-to-GND pull-down; drives 12V piezo |
| **Status Light Driver (Q2)** | `D5` (PWM) | 220 Ω → Q2 Gate (`2N7000` / `AO3400A`) | 10 kΩ gate-to-GND; 2 Hz blink or solid ON |

### 3-State EOL ADC Thresholds & Functional Logic

| State | `A0` Voltage | `analogRead(A0)` | Status Light | High-dB Alarm & Mute |
| :--- | :---: | :---: | :--- | :--- |
| **Power OFF** | N/A | N/A | OFF | OFF (power switch off) |
| **ON — Disconnected** | \~5.0 V | `> 850` | **BLINKING (2 Hz)** | OFF (won't false-alarm); mute ignored |
| **ON — Connected & Dry** | \~0.0 V | `< 200` | **SOLID ON** | OFF; resets active mute timer |
| **ON — High Water** | \~2.5 V | `300 – 720` | **SOLID ON** | **ON** (after 1–2 s debounce) |
| **ON — Muted (High)** | \~2.5 V | `300 – 720` | **SOLID ON** | OFF until mute timer (2–5 min) expires |

**Cable fault behavior:** "Disconnected" means the plug is out or the wiring is open on the control-box side of the EOL resistor. A break between the plug and the float leaves only the 10 kΩ resistor in circuit, so it reads as **High Water** and sounds the alarm. A **shorted** cable reads as **Connected & Dry**, so the alarm will not sound; check the float before each brew day (see the checklist below).

### Component Sizing Summary

* **12 V Power Budget:** 105 dB piezo siren (150–300 mA typ., 400–600 mA peak) + status light (15–20 mA) + Arduino Nano (\~20–50 mA) = \~185–370 mA typical (\~675 mA worst-case). Within a 1 A adapter's rating and the 1N5819's 1 A rating.
* **Input protection:** A UL-listed adapter has its own overload and short-circuit protection, so the box needs no fuse. The 1N5819 diode protects against a reverse-polarity adapter.
* **MOSFETs:** **Q1 (Buzzer):** `IRLZ44N` or `FQP30N06L` (add `1N4007`/`1N5819` flyback diode if using an inductive siren). **Q2 (Status Light):** `2N7000` (TO-92) or `AO3400A`.

---

## 4. Complete Bill of Materials (BOM)

| Subsystem | Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :--- | :---: | :---: |
| Sensor | Omega LVN-40 (316 SS, 1/8" NPT male, 24" leads, 300°F) | ZOT Supply / DigiKey / Newark | 1 | \~\$114–\$122 |
| Fixture | Right-Angle Bosshead Clamp (fits 3/8"–1/2" rods) | hBARSCI / sciencekitstore | 1 | \~\$10–\$18 |
| Fixture | 316 SS Compression Fitting: 3/8" OD × 1/8" FNPT (SS-7) | Duva Sanitary / ESP Supply | 1 | \~\$14–\$32 |
| Fixture | Rim clamp with 3/8" rod mount (lab table clamp, stainless preferred) + food-grade silicone jaw pads | Lab supply / Zoro / Fisher Scientific | 1 | \~\$30–\$45 |
| Fixture | Horizontal rod: 3/8" OD × 6" 316 SS, solid | McMaster-Carr / Online Metals | 1 | \~\$5–\$10 |
| Fixture | 3/8" OD × 24" 316L SS seamless hollow tube | McMaster-Carr / Online Metals | 1 | \~\$12–\$20 |
| Fixture | 3/8" silicone hole plug/grommet + P-clamp strain relief | McMaster-Carr / Hardware | 1 | \~\$5–\$7 |
| Sensor | Extension cable: 2-conductor, 22 AWG, \~6 ft, rated 105°C (221°F) or higher + adhesive-lined heat-shrink | DigiKey / Amazon | 1 | \~\$5–\$10 |
| Control Box | Arduino Nano (5 V / ATmega328P, A000005 or equiv.) | DigiKey / Mouser / Rokland | 1 | \~\$15–\$25 |
| Control Box | 12 VDC plug-in adapter: UL-listed, ≥ 1 A, 2.1 × 5.5 mm center-positive plug (e.g., Mean Well GST18A12-P1J, 12 V / 1.5 A; check whether it needs a separate AC cord) | DigiKey / Mouser | 1 | \~\$12–\$20 |
| Control Box | Panel-mount 2.1 mm DC power jack (e.g., Switchcraft 721A; must match the adapter's 2.1 mm plug) | DigiKey / Mouser | 1 | \~\$3–\$5 |
| Control Box | Power Switch: SPST toggle, ≥ 12 VDC / 2 A, with rubber sealing boot | Mouser / DigiKey | 1 | \~\$5–\$10 |
| Control Box | 1N5819 Schottky diode (reverse-polarity protection) | DigiKey / Mouser | 1 | \~\$0.25 |
| Control Box | Status Light: 12 VDC panel-mount LED indicator, built-in resistor, IP65 or better | Mouser / DigiKey / Amazon | 1 | \~\$3–\$6 |
| Control Box | 12 VDC Piezo Alarm / Siren (95–105 dB, panel mount) | DigiKey / Mouser | 1 | \~\$8–\$15 |
| Control Box | Momentary Waterproof Push Button (Mute) | Mouser / DigiKey | 1 | \~\$3–\$6 |
| Control Box | IP65 Polycarbonate/ABS Project Box (\~150×100×70 mm) | DigiKey / Amazon | 1 | \~\$12–\$20 |
| Control Box | 2-Pin Waterproof Connector (GX12 or M12) + cable glands | Amazon / DigiKey | 1 | \~\$6–\$10 |
| Passives | MOSFETs: 1× `IRLZ44N` (Q1), 1× `2N7000` (Q2) | DigiKey / Mouser | 2 | \~\$2–\$4 |
| Passives | Resistors (2× 10 kΩ incl. EOL, 2× 10 kΩ PD, 2× 220 Ω) + Caps (3× 100 nF, 1× 100 µF) | DigiKey / Kit | 1 set | \~\$2–\$5 |

**Estimated Totals (excl. shipping/taxes):** Sensor + Rim Fixture \~\$195–\$264 | Control Box \~\$71–\$126 | **Complete Build: \~\$266–\$390**.

---

## 5. Assembly & Verification Checklist

1. **EOL Multimeter Check:** Before plugging into the control box, verify resistance across the probe plug: `~0 Ω` (float down/dry), `~10.0 kΩ` (float lifted/high), `OL` (disconnected).
2. **DC Power Input:** Confirm the adapter is labeled center-positive. With the switch on, verify about 11.6 V between +12 V (the 1N5819's striped end) and DC GND before connecting the Nano.
3. **Status Light States:** Power OFF → light OFF. Power ON + probe unplugged → light blinks at 2 Hz. Probe plugged in → light is SOLID ON.
4. **High-Water Alarm & Reset (repeat the float test before each brew day):** Dip float in 145–160°F water to confirm alarm triggers after 1–2 s debounce. Press Mute to verify silence and timed auto-rearm. Lower water level to confirm clean reset within a few seconds.
