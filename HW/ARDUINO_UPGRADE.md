# Optional Upgrade: Arduino Nano Control Box

**Status:** Optional. The primary design is the relay control box in [HARDWARE.md](HARDWARE.md). This upgrade replaces the relay with an Arduino Nano for builders who are comfortable loading firmware. The sensor, probe plug, fixture and mechanical layout are the same as in [HARDWARE.md](HARDWARE.md). The firmware has not been written yet.

| Parameter | Specification |
| :--- | :--- |
| **Controller** | Arduino Nano (5 V / ATmega328P) |
| **Power Input** | 12 VDC plug-in adapter (UL-listed, ≥ 1 A, 2.1 mm center-positive plug) |
| **Probe** | Same as the primary design, **with** the 10 kΩ EOL resistor in the plug (required here) |

---

## 1. What the Upgrade Changes

| Feature | Relay box (primary) | Arduino box (upgrade) |
| :--- | :--- | :--- |
| Alarm delay | None: the siren sounds as soon as the float lifts | 1–2 s debounce rides through splashes |
| Stirring the mash | Turn ARM off first, then back on | No action needed |
| Silencing an alarm | ARM switch, turned back on by hand | Mute button; re-arms by itself after 2–5 min |
| Probe unplugged | Siren sounds (when armed), light off | Light blinks at 2 Hz; siren stays quiet |
| Shorted cable | Not detected | Not detected |
| Firmware | None | Must be written and loaded onto the Nano |

The upgrade removes the two manual steps of the relay box: turning ARM off to stir, and remembering to turn it back on. In exchange, it needs firmware, and an unplugged probe is shown only by the blinking light rather than the siren.

**Reused from the relay box:** enclosure, adapter, DC jack, power switch, 1N5819 diode, status light, siren, probe connector and the probe itself. **No longer needed:** the relay, its socket and the flyback diode. The ARM switch can be left out, or kept in series with the siren as a master disable.

---

## 2. Key Design Decisions & Rationale

### Microcontroller: Arduino Nano (5 V)

The control box needs only **4 GPIO pins**. The Arduino Nano (45 × 18 mm) was selected over the Seeed Studio XIAO SAMD21 Plus because:

* **No buck converter needed:** 12 VDC from the plug-in adapter feeds directly into `VIN` (7–12 V recommended).
* **Native 5 V logic:** Drives standard logic-level N-channel MOSFET gates cleanly with better noise immunity.

### 3-State Detection: 10 kΩ End-of-Line (EOL) Resistor

With the float **normally closed (NC)** when dry and the **10 kΩ, 1/4 W resistor** across the two pins *inside the probe-side plug*, a single 10 kΩ pull-up inside the control box resolves all three states on `A0`: **Dry**, **High Water**, and **Disconnected**.

---

## 3. Control Box Architecture & Wiring

### Wiring Diagram

![Arduino control box wiring diagram](arduino-wiring.png)

To edit the diagram, open [arduino-wiring.drawio](arduino-wiring.drawio) in draw.io, then re-export it as `arduino-wiring.png`.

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

### Firmware Requirements

The sketch must implement:

* `A0` 3-state reading with the thresholds above.
* A 1–2 s debounce before the siren sounds.
* A 2 Hz status light blink while the probe is disconnected.
* A timed mute on `D2` (2–5 min) that re-arms by itself and is cleared when the probe reads dry.

### Component Sizing Summary

* **12 V Power Budget:** 105 dB piezo siren (150–300 mA typ., 400–600 mA peak) + status light (15–20 mA) + Arduino Nano (\~20–50 mA) = \~185–370 mA typical (\~675 mA worst-case). Within a 1 A adapter's rating and the 1N5819's 1 A rating.
* **Input protection:** A UL-listed adapter has its own overload and short-circuit protection, so the box needs no fuse. The 1N5819 diode protects against a reverse-polarity adapter.
* **MOSFETs:** **Q1 (Buzzer):** `IRLZ44N` or `FQP30N06L` (add `1N4007`/`1N5819` flyback diode if using an inductive siren). **Q2 (Status Light):** `2N7000` (TO-92) or `AO3400A`.

---

## 4. Upgrade Parts

These parts are needed in addition to the reused parts listed in section 1. The sensor, fixture and the rest of the control box are in the [primary BOM](HARDWARE.md#5-complete-bill-of-materials-bom).

| Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :---: | :---: |
| Arduino Nano (5 V / ATmega328P, A000005 or equiv.) | DigiKey / Mouser / Rokland | 1 | \~\$15–\$25 |
| Momentary Waterproof Push Button (Mute) | Mouser / DigiKey | 1 | \~\$3–\$6 |
| MOSFETs: 1× `IRLZ44N` (Q1), 1× `2N7000` (Q2) | DigiKey / Mouser | 2 | \~\$2–\$4 |
| Resistors (1× 10 kΩ pull-up, 2× 10 kΩ gate pull-down, 2× 220 Ω) + Caps (3× 100 nF, 1× 100 µF) | DigiKey / Kit | 1 set | \~\$2–\$5 |

**Estimated upgrade cost:** \~\$22–\$40, less the relay and socket (\~\$23–\$37) if the box is built as an Arduino box from the start.

---

## 5. Assembly & Verification Checklist

1. **Probe Multimeter Check:** Before plugging into the control box, verify resistance across the probe plug: `~0 Ω` (float down/dry), `~10.0 kΩ` (float lifted/high), `OL` (disconnected).
2. **DC Power Input:** Confirm the adapter is labeled center-positive. With the switch on, verify about 11.6 V between +12 V (the 1N5819's striped end) and DC GND before connecting the Nano.
3. **Status Light States:** Power OFF → light OFF. Power ON + probe unplugged → light blinks at 2 Hz. Probe plugged in → light is SOLID ON.
4. **High-Water Alarm & Reset (repeat the float test before each brew day):** Dip float in 145–160°F water to confirm alarm triggers after 1–2 s debounce. Press Mute to verify silence and timed auto-rearm. Lower water level to confirm clean reset within a few seconds.
