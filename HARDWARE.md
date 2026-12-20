# Hardware Design, Schematic & Bill of Materials (v2)

| Parameter | Specification |
| :--- | :--- |
| **Sensor** | Omega LVN-40 (316 SS, 1/8" NPT male, 300°F, SPST) |
| **Mount Type** | Rim-Clamp Bosshead Fixture (Option A — All-Metal) |
| **Controller** | Arduino Nano (5 V / ATmega328P) |
| **Power Input** | 120 VAC → 12 VDC (Mean Well IRM-10-12) |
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

* **No buck converter needed:** 12 VDC from the Mean Well IRM-10-12 feeds directly into `VIN` (7–12 V recommended).
* **Native 5 V logic:** Drives standard logic-level N-channel MOSFET gates cleanly with better noise immunity near 120 VAC wiring.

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

* **AC input:** Hot (black) runs through the 1 A slow-blow fuse, then the power switch, to the IRM-10-12 `AC/L` terminal. Neutral (white) runs directly to `AC/N`. Match the terminal names to the datasheet's **bottom-view** drawing; it does not number the pins.
* **Earth:** The green wire bonds to the metal body of the power switch and any other exposed mains-side metal. The IRM-10-12 has no earth terminal.
* **DC output:** `+V` (12 VDC, 0.85 A max, 10.2 W) feeds the Nano `VIN`, alarm (+), and status light (+). `-V` is DC GND, shared by the Nano, the Q1 and Q2 sources, the mute button, the sensor input filter, and sensor connector Pin 2.
* **Sensor input circuit:** Inside the control box, a 10 kΩ pull-up connects `5V` to `A0`, a 100 nF capacitor connects `A0` to DC GND, and `A0` connects to sensor connector Pin 1.
* **Probe side:** Inside the probe plug, the 10 kΩ EOL resistor sits across Pin 1 and Pin 2, in parallel with the LVN-40 float switch (closed when dry).

### Pin-by-Pin Wiring Table (Arduino Nano)

| Subsystem | Arduino Nano Pin | Destination / Connection | Passives & Notes |
| :--- | :--- | :--- | :--- |
| **Power Input** | `VIN` & `GND` | IRM-10-12 `+V` (12 VDC) & `-V` | 100 µF + 100 nF across `5V`–`GND` |
| **EOL Pull-Up** | `5V` | 10 kΩ resistor → `A0` | Matches probe-side 10 kΩ EOL resistor |
| **Probe Signal** | `A0` (ADC) | Probe Connector Pin 1 | 100 nF ceramic cap `A0`-to-`GND` (60 Hz filter) |
| **Probe Ground** | `GND` | Probe Connector Pin 2 | 10 kΩ EOL across Pin 1–Pin 2 inside plug |
| **Mute Button** | `D2` | Momentary NO button → `GND` | `INPUT_PULLUP` + optional 100 nF cap |
| **Buzzer Driver (Q1)** | `D3` | 220 Ω → Q1 Gate (`IRLZ44N` / `FQP30N06L`) | 10 kΩ gate-to-GND pull-down; drives 12V piezo |
| **Status Light Driver (Q2)** | `D5` (PWM) | 220 Ω → Q2 Gate (`2N7000` / `AO3400A`) | 10 kΩ gate-to-GND; 2 Hz blink or solid ON |

### 3-State EOL ADC Thresholds & Functional Logic

| State | `A0` Voltage | `analogRead(A0)` | Status Light | High-dB Alarm & Mute |
| :--- | :---: | :---: | :--- | :--- |
| **Power OFF** | N/A | N/A | OFF | OFF (mains cut) |
| **ON — Disconnected** | \~5.0 V | `> 850` | **BLINKING (2 Hz)** | OFF (won't false-alarm); mute ignored |
| **ON — Connected & Dry** | \~0.0 V | `< 200` | **SOLID ON** | OFF; resets active mute timer |
| **ON — High Water** | \~2.5 V | `300 – 720` | **SOLID ON** | **ON** (after 1–2 s debounce) |
| **ON — Muted (High)** | \~2.5 V | `300 – 720` | **SOLID ON** | OFF until mute timer (2–5 min) expires |

**Cable fault behavior:** "Disconnected" means the plug is out or the wiring is open on the control-box side of the EOL resistor. A break between the plug and the float leaves only the 10 kΩ resistor in circuit, so it reads as **High Water** and sounds the alarm. A **shorted** cable reads as **Connected & Dry**, so the alarm will not sound; check the float before each brew day (see the checklist below).

### Component Sizing Summary

* **12 V Power Budget:** 105 dB piezo siren (150–300 mA typ., 400–600 mA peak) + status light (15–20 mA) + Arduino Nano (\~20–50 mA) = \~185–370 mA typical (\~675 mA worst-case). Well within the IRM-10-12's 850 mA (10.2 W) rating.
* **AC Mains Fuse:** **1 A, 250 VAC Slow-Blow (Time-Delay / T)** 5×20 mm fuse on the AC Hot leg.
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
| Control Box | Mean Well IRM-10-12 (120 VAC → 12 VDC, 0.85 A, 10.2 W) | DigiKey / Mouser | 1 | \~\$10–\$14 |
| Control Box | 1 A, 250 VAC Slow-Blow Fuse (5×20 mm) + panel holder | DigiKey / Mouser | 1 | \~\$3–\$5 |
| Control Box | Power Cord: 3-prong (NEMA 5-15P) to bare leads, 18 AWG 3-conductor, \~6 ft, UL-listed; outer diameter must fit the cable gland | Mouser / DigiKey / Hardware | 1 | \~\$6–\$12 |
| Control Box | Power Switch: SPST toggle, UL-listed, ≥ 125 VAC / 3 A, with rubber sealing boot (not a 12 V automotive type) | Mouser / DigiKey | 1 | \~\$5–\$10 |
| Control Box | Status Light: 12 VDC panel-mount LED indicator, built-in resistor, IP65 or better | Mouser / DigiKey / Amazon | 1 | \~\$3–\$6 |
| Control Box | 12 VDC Piezo Alarm / Siren (95–105 dB, panel mount) | DigiKey / Mouser | 1 | \~\$8–\$15 |
| Control Box | Momentary Waterproof Push Button (Mute) | Mouser / DigiKey | 1 | \~\$3–\$6 |
| Control Box | IP65 Polycarbonate/ABS Project Box (\~150×100×70 mm) | DigiKey / Amazon | 1 | \~\$12–\$20 |
| Control Box | 2-Pin Waterproof Connector (GX12 or M12) + cable glands | Amazon / DigiKey | 1 | \~\$6–\$10 |
| Passives | MOSFETs: 1× `IRLZ44N` (Q1), 1× `2N7000` (Q2) | DigiKey / Mouser | 2 | \~\$2–\$4 |
| Passives | Resistors (2× 10 kΩ incl. EOL, 2× 10 kΩ PD, 2× 220 Ω) + Caps (3× 100 nF, 1× 100 µF) | DigiKey / Kit | 1 set | \~\$2–\$5 |

**Estimated Totals (excl. shipping/taxes):** Sensor + Rim Fixture \~\$195–\$264 | Control Box \~\$75–\$132 | **Complete Build: \~\$270–\$396**.

---

## 5. Assembly & Verification Checklist

1. **EOL Multimeter Check:** Before plugging into the control box, verify resistance across the probe plug: `~0 Ω` (float down/dry), `~10.0 kΩ` (float lifted/high), `OL` (disconnected).
2. **AC Isolation & Fuse:** Verify 1 A slow-blow fuse is installed on AC Hot, earth ground is bonded to the metal switch body and isolated from DC GND, and 12 VDC is present at IRM-10-12 `+V` before connecting the Nano.
3. **Status Light States:** Mains OFF → light OFF. Mains ON + probe unplugged → light blinks at 2 Hz. Probe plugged in → light is SOLID ON.
4. **High-Water Alarm & Reset (repeat the float test before each brew day):** Dip float in 145–160°F water to confirm alarm triggers after 1–2 s debounce. Press Mute to verify silence and timed auto-rearm. Lower water level to confirm clean reset within a few seconds.
