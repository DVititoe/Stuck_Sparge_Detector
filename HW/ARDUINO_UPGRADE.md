# Optional Upgrade: Arduino Nano Control Box

**Status:** Optional. The primary design is the relay control box in [HARDWARE.md](HARDWARE.md). This upgrade replaces the relay with an Arduino Nano for builders who are comfortable loading firmware, and can include a temperature readout. The float sensor, probe plug, fixture and mechanical layout are the same as in [HARDWARE.md](HARDWARE.md). The firmware is a PlatformIO project in [`src/`](../src/) (see [Firmware](#firmware)); it builds, but hasn't been tested on hardware yet. A circuit board for the control box is in [`pcb/`](pcb/) (see [Controller PCB](#controller-pcb)); it passes KiCad's checks but hasn't been made or tested yet.

| Parameter | Specification |
| :--- | :--- |
| **Controller** | Arduino Nano (5 V / ATmega328P) |
| **Power Input** | 12 VDC plug-in adapter (UL-listed, ≥ 1 A, 2.1 mm center-positive plug), with a 5 V step-down regulator for the Nano |
| **Programming Port** | Panel-mount USB Mini-B socket with a dust plug or cover, cabled to the Nano's USB port, so firmware can be loaded without opening the box |
| **Panel Lights** | The ARM switch's red lamp is lit while the probe is plugged in and blinks while it's unplugged. There is no separate power light: the temperature display shows that the box is on |
| **Board Buzzer** | Small 5 V buzzer on the circuit board: rapid beeps while the probe is unplugged |
| **Float Probe** | Same as the primary design, **with** the 10 kΩ EOL resistor in the plug (required here) |
| **Temperature Probe** (optional) | PT100 RTD, 3-wire, read by an Adafruit MAX31865 amplifier |
| **Display** (optional) | 0.56" 4-digit 7-segment LED with HT16K33 I2C backpack; °F or °C, set with a jumper on the circuit board. A momentary rocker adjusts a temperature offset |
| **Circuit Board** | 2-layer PCB, 98 × 64 mm. The Nano, MAX31865 and regulator plug into female headers; every panel part connects to a screw terminal or JST connector |

---

## 1. What the Upgrade Changes

| Feature | Relay box (primary) | Arduino box (upgrade) |
| :--- | :--- | :--- |
| Alarms | High wort, and a temperature you set, each with its own switch | High wort only |
| Alarm delay | About 1 s, from a capacitor. Varies with the relay | 1–2 s, set in the firmware |
| Stirring the mash | Usually no action needed | Usually no action needed |
| Silencing the float alarm | FLOAT ALARM switch, turned back on by hand | ARM switch, turned back on by hand |
| Probe unplugged | Siren sounds after about 1 s, and the FLOAT ALARM lamp goes out (when on) | ARM lamp blinks at 2 Hz and the board buzzer beeps rapidly; siren stays quiet |
| Shorted cable | Not detected | Not detected |
| Temperature readout | PT100 probe and an off-the-shelf meter, °F or °C | Optional: PT100 probe and 4-digit display, °F or °C, for any brewing temperature (see [section 2](#temperature-readout-optional)) |
| Firmware | None | Loaded onto the Nano from [`src/`](../src/) with PlatformIO |

The upgrade tells an unplugged probe from high water, sets the delay in firmware, and fits a box 20 mm shorter. In exchange, it needs firmware, it has no temperature alarm, and an unplugged probe is shown by the blinking ARM lamp and the quieter board buzzer rather than the siren. Silencing the float alarm works the same way in both: the brewer turns its switch off, and turns it back on when ready.

**Reused from the relay box:** adapter, DC jack, power switch, 1N5819 diode, siren, float connector and the float probe itself, and the PT100 probe and its connector. **No longer needed:** the relay, its socket, the flyback diode, the splash delay parts, the two alarm switches and the temperature meter. The 3D-printed enclosure is not reused: the Arduino box has [its own](#enclosure), with more openings. The brackets have the same holes, but the relay box's are 7/8" longer.

---

## 2. Key Design Decisions & Rationale

### Microcontroller: Arduino Nano (5 V)

The control box uses 13 of the Nano's pins (see the pin table), leaving several spare. The Arduino Nano (45 × 18 mm) was selected over the Seeed Studio XIAO SAMD21 Plus because:

* **Native 5 V logic:** Drives standard logic-level N-channel MOSFET gates cleanly with better noise immunity, and matches the 5 V RTD amplifier and display boards.
* **Plenty of pins:** hardware SPI for the optional RTD amplifier and I2C for the optional display, with pins to spare.

### 3-State Detection: 10 kΩ End-of-Line (EOL) Resistor

With the float **normally closed (NC)** when dry and the **10 kΩ, 1/4 W resistor** across the two pins *inside the probe-side plug*, a single 10 kΩ pull-up inside the control box resolves all three states on `A0`: **Dry**, **High Water**, and **Disconnected**.

### Temperature Readout (Optional)

The temperature readout is an **optional, separate feature that only shares the control box**. It has nothing to do with the stuck-mash alarm, and temperature never sounds the siren. Builders who don't want it leave out the RTD amplifier, RTD connector, PT100 probe, display, units jumper and offset rocker; the rest of the box is wired exactly the same, and the same firmware runs either way.

The optional parts are drawn with dashed borders in the overview, the schematic and the panel wiring diagram.

**Where the probe goes is up to the brewer.** The author's use is a probe on the wort chiller, to watch the temperature of the wort as it is chilled. Others may put it in the kettle, a fermenter or elsewhere. The control box only needs a PT100 on its connector.

#### Sensor: PT100 RTD + Adafruit MAX31865

| Option | Accuracy | Interface | Est. Cost | Decision |
| :--- | :--- | :--- | :---: | :--- |
| **PT100 RTD + Adafruit MAX31865 amplifier** | About ±0.5–1 °C (Class B probe plus amplifier) | SPI, 4 pins | \~\$30–\$55 | **Selected** |
| DS18B20 digital probe | ±0.5 °C | 1-Wire, 1 pin + 4.7 kΩ pull-up | \~\$5–\$15 | Not selected: mostly PVC cables, 125 °C limit, fewer food-grade probes |
| Thermocouple + MAX31856 | About ±1–2 °C | SPI | \~\$25–\$40 | Rejected: less accurate |

**Why the PT100:** It is the standard sensor in brewing equipment, so food-grade probes with 316 stainless sheaths, sanitary or compression fittings and high-temperature PTFE leads are easy to find. A brewer can pick whatever probe style suits their spot, such as an inline tee for a chiller or a thermowell for a kettle, and any PT100 will work. The Adafruit MAX31865 breakout (product 3328, the PT100 version with a 430 Ω reference resistor) has its own 3.3 V regulator and level shifting, so it connects directly to the Nano's 5 V pins. It also reports probe faults such as an open or shorted RTD, so the display can show an error instead of a wrong reading.

**Probe details:**

* Use a **3-wire PT100** and set the MAX31865 board's solder jumpers for 3-wire. The third wire cancels the resistance of the cable, which would otherwise add about 2.6 °C of error per ohm of cable. A 2-wire or 4-wire probe also works, with the jumpers set to match.
* Choose a probe with a 316 stainless sheath and leads rated for boiling wort (PTFE or silicone), since a chiller probe starts out at about 212°F.
* The probe gets its own **4-pin waterproof connector**, at the end of a short cable from the box. The float connector has 2 pins, so the two can't be swapped.

#### Display: 0.56" 7-Segment LED

| Option | Readability | Interface | Est. Cost | Decision |
| :--- | :--- | :--- | :---: | :--- |
| **White 4-digit 7-segment LED, 0.56", Adafruit I2C backpack (HT16K33)** | Excellent: bright, readable across the brewery | I2C, 2 pins | \~\$10–\$15 | **Selected** |
| 16×2 character LCD with I2C backpack | Good up close, backlit | I2C, 2 pins | \~\$8–\$12 | Not selected: small text is hard to read from a distance |
| 0.96" OLED (SSD1306) | Small; hard to read from a distance | I2C, 2 pins | \~\$6–\$10 | Rejected: its 1 KB screen buffer uses half the Nano's memory |

The reading needs to be visible at a glance from across the brewery, often through steam. Mount the display behind a clear window or a gasketed cutout to keep the enclosure's IP65 rating.

**What it shows:** four characters, with the unit in the last one.

| Reading | °F | °C |
| :--- | :---: | :---: |
| Normal | `152F` (whole degrees) | `66.7C` (one decimal place) |
| 100 °C and above | `212F` | `100C` (whole degrees, to fit) |
| Probe unplugged or faulty | `----` | `----` |

#### Units Jumper

The **units jumper**, JP1, is a 2-pin header on the circuit board that sets the units:

| JP1 | Units |
| :--- | :--- |
| Open (no jumper cap) | °F |
| Fitted (cap on both pins) | °C |

It is inside the box, because most brewers set it once. To change it, turn the power off and unplug the adapter, unscrew the floor, then fit or remove the cap. The firmware reads it only at power-up. To avoid losing the cap while using °F, park it on one pin.

#### Offset Rocker

A **three-position momentary rocker** at the right rear corner of the box corrects the displayed temperature. It springs back to its center position, which is off.

* **First press, up or down:** the display switches to setup mode and shows the present offset. The offset doesn't change.
* **Each press after that:** up raises the offset, and down lowers it, by one step of the last digit shown: 1 °F or 0.1 °C. Holding the rocker counts as one press.
* **5 seconds after the last press:** the display goes back to the temperature. Every press restarts the 5 seconds.

| Offset | °F | °C |
| :--- | :---: | :---: |
| None | `  0F` | ` 0.0C` |
| Positive | `  2F` | ` 1.5C` |
| Negative | ` -2F` | `-1.5C` |

The offset is added to every reading before it is shown. It can be up to 10 °C (18 °F) either way, and is saved in EEPROM after each change, so it survives turning the power off. Moving the units jumper doesn't change the offset, only the units it is shown in. The steps are finer in °C. It has no effect on the alarm.

**To set it:** put the probe in a well-stirred ice bath, wait for the reading to settle, and adjust the offset until the display shows `32F` or `0.0C`.

### Programming Port: Panel-Mount USB Mini-B

Firmware can be loaded or updated without opening the enclosure. A **panel-mount USB Mini-B socket** on the outside of the box connects through a short cable to the Nano's own USB port inside. Plugging a computer into the panel socket is the same as plugging it straight into the Nano.

* **Part:** [Adafruit 3318](https://www.adafruit.com/product/3318), a 30 cm panel-mount extension cable with a **Mini-B socket** on the panel end and a **straight Mini-B plug** on the other, to match the official Arduino Nano (A000005). It carries data, and its mounting screws are included. The USB cable that fits the Nano then also fits the panel socket. If a Nano-compatible board with a USB-C port is used instead, use a USB-C socket to USB-C plug cable.
* **Right-angle plug at the Nano:** the 3D-printed box has only about 23 mm behind the Nano, too little for the Adafruit cable's straight plug. A one-piece cable may do it: [Sojeck](https://www.sojeck.com/products/up-down-right-left-angled-90-degree-angle-mini-usb-male-to-mini-usb-female-extension-panel-mount-type-cable-with-screws-30cm) lists a panel cable with an angled plug, but its screw spacing isn't confirmed. The box needs 17 mm, and some similar cables are 28 mm. Otherwise, add a short Mini-B extension with a right-angle plug, such as this [up/down angled pair](https://www.amazon.co.uk/chenyang-Speed-Female-Extension-Adapter/dp/B0DDF9MNDB), between the Adafruit cable and the Nano. Use the one whose cable points up, away from the board, and check that it is no more than about 18 mm deep and carries data. It hasn't been tried.
* **Hole:** the [3D-printed enclosure](ENCLOSURE.md) is cut for the Adafruit 3318: a 9.6 × 6.9 mm opening with two 3.5 mm screw holes, 17 mm apart. The socket is at the left rear corner of the box, flush with the outside. For any other cable, measure its socket first and change the `USB` settings in `make_enclosure.py`. For the plug at the Nano, see [Controller PCB](#controller-pcb).
* **Data lines:** the cable must carry USB data, not just power. Cables sold as charging-only won't work for loading firmware.
* **Sealing:** these cables aren't normally sealed. Fit a **rubber dust plug or cover** and keep it in place while brewing. A dust plug isn't a rated seal, so a box that must stay IP65 needs a sealed, capped socket instead. Those are deeper, so check the space first.
* **Length:** keep the inside cable short (about 15–30 cm) and tie it down so it can't strain the Nano's USB port.
* **Power while programming:** unplug the 12 V adapter before connecting a computer. The computer's USB power then runs the Nano (and the temperature parts, if fitted) through the Nano's own USB input; the siren stays silent because it runs from 12 V. The back-feed diode (below) keeps USB power from flowing backwards into the unpowered regulator.

### Power: 5 V Step-Down Regulator

The Nano's small onboard regulator turns 12 V into 5 V by burning off the difference as heat. With the optional temperature parts, the 5 V load is about 65–205 mA, depending mostly on the display's brightness. At 11.6 V in, the onboard regulator would dissipate about 0.4–1.4 W, which is too much for it inside a warm, sealed box.

Instead, a small **5 V step-down regulator module** (Pololu D24V5F5, 5 V / 500 mA) runs from +12 V and feeds the Nano's `5V` pin; the Nano's `VIN` pin is not used. The module runs cool, because it converts rather than burns off the extra voltage.

**Fit the regulator in every build,** with or without the temperature parts. Without them the Nano could run from its own regulator, but one wiring scheme keeps the build simple and lets the temperature parts be added later without rewiring the power.

**Back-feed diode:** a **1N5819** Schottky diode sits between the regulator's output and the Nano's `5V` pin, with its stripe toward the Nano. While firmware is loaded with the adapter unplugged, USB power reaches the +5 V net through the Nano's own USB input. Without the diode, it would also push backwards into the regulator's output while its input is unpowered. The Pololu board doesn't allow for that:

* Per the [D24V5Fx schematic](https://www.pololu.com/file/0J792/d24v5x-schematic.pdf), the output connects through the board's inductor straight to the switching (PHASE) pin of its ISL85415 regulator chip, and the chip's internal high-side transistor sits between PHASE and VIN.
* With VIN unpowered, USB power would flow from PHASE to VIN through that transistor's built-in body diode. The [ISL85415 datasheet](https://www.pololu.com/file/0J795/isl85415-datasheet.pdf) limits PHASE to no more than 0.3 V above VIN (DC), and a conducting body diode holds it about 0.7 V above, which exceeds that absolute maximum rating.
* The same path would carry the computer's USB power onto the box's 12 V wiring, at about 4 V, where it could dimly light the ARM lamp. The reverse-polarity diode stops it from going any further back toward the jack.
* Pololu's product page says nothing about voltage applied to the output, and notes only that the board has no reverse-voltage protection on its input (which the 1N5819 at the jack already provides). The diode costs about 0.3–0.45 V, so the +5 V net runs at about 4.6 V. That is fine for everything on it:

* The ATmega328P needs only about 3.8 V to run reliably at 16 MHz.
* The float sensor's pull-up and the ADC reference both come from the same +5 V net, so the reading is ratiometric and its thresholds don't shift.
* The MAX31865 board makes its own 3.3 V, and the logic-level MOSFETs switch fully at 4.6 V.
* The display may be slightly dimmer.

---

## 3. Control Box Architecture & Wiring

### Drawings

The Arduino version is described by four drawings, each for a different job:

| Drawing | Use it for |
| :--- | :--- |
| [Front panel concept](front-panel.png) (below) | What the brewer sees on the box, and where each control goes |
| [Overview](arduino-wiring.png) (below) | How the parts fit together and what each one does |
| [Schematic (PDF)](pcb/stuck_sparge_controller-schematic.pdf) | Every component value and pin. Use it to build on [perfboard](#building-on-perfboard) or to troubleshoot with a meter |
| [Panel wiring](arduino-harness.png) (under [Controller PCB](#controller-pcb)) | Wiring the panel parts to the controller PCB, with a numbered wire list |

### Front Panel Concept

A concept for the front panel, not to scale. The real dimensions are in the draft [3D-printed enclosure](ENCLOSURE.md), which hangs under the Spike Solo control panel. From left to right are the lighted ARM switch, the alarm and the temperature display. The offset rocker is on the right, the power switch and USB port are at the left rear corner, and the 12 VDC jack and probe cables are at the back, so the front panel has only what the brewer watches and uses while brewing.

![Front panel concept for the Arduino control box](front-panel.png)

To edit the drawing, change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it, or open [front-panel.drawio](front-panel.drawio) in draw.io and re-export it as `front-panel.png`.

### Enclosure

The draft [3D-printed Arduino box](ENCLOSURE.md#arduino-box) holds the [controller PCB](#controller-pcb) and hangs under the Spike Solo controller on two aluminum brackets, following the shape of its underside. It has the same shape from below as the relay box, but is 20 mm shorter: a sloped body 200 mm wide, 90 mm deep and 52 mm tall, with two legs behind it. The opening between the legs lets your hand reach the Solo's own on/off switch.

![Inside of the Arduino box, with the hood lifted and each part labelled](enclosure/arduino/arduino-inside.png)

[ENCLOSURE.md](ENCLOSURE.md) covers the files, hardware, brackets, printing, assembly and mounting. It isn't rated IP65; see [its limits](ENCLOSURE.md#limits).

### Overview

![Arduino control box overview](arduino-wiring.png)

To edit the diagram, open [arduino-wiring.drawio](arduino-wiring.drawio) in draw.io, then re-export it as `arduino-wiring.png`, or change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it.

### Schematic

![Arduino controller schematic](pcb/stuck_sparge_controller-schematic.png)

Each circuit is drawn with its wires. Net labels mark only the connections to the Nano and to the optional temperature readout, which has a dashed border. The schematic is also the source of the controller PCB. Open `pcb/stuck_sparge_controller.kicad_pro` in KiCad 10 to edit it.

**Supporting details**

* **DC input:** The 12 VDC adapter plugs into a panel-mount 2.1 mm DC jack. The jack's center (+) contact goes to the anode of a **1N5819** Schottky diode, and the diode's cathode (striped end) goes to the power switch's supply terminal. The switch's load terminal is the box's **+12 V**. The jack's sleeve (−) contact is DC GND. There is no 120 VAC inside the box.
* **Power switch:** a sealed rocker with no lamp, at the left rear corner as in the relay box, so it can't be turned off by mistake while reaching for the ARM switch. J2-3, the board's lamp ground, isn't used. Without the temperature display, and with ARM off, nothing on the front shows that the box is on. If you want a light, connect a red 12 V panel LED with a built-in resistor between J2-2 (+) and J2-3 (−).
* **Reverse-polarity protection:** The 1N5819 blocks current if someone uses a center-negative adapter, which would otherwise damage the electronics. It drops about 0.4 V, so the box runs at about 11.6 V.
* **+12 V:** feeds the 5 V regulator, and the alarm (+) and ARM lamp through the ARM switch.
* **Input capacitor:** a **47 µF 25 V** electrolytic from +12 V to DC GND (+ lead to +12 V), next to the regulator. Pololu recommends 33 µF or more at the regulator's input when the supply leads are long, to absorb the voltage spike when the adapter is plugged in.
* **+5 V:** the regulator's output feeds the Nano's `5V` pin through the 1N5819 back-feed diode (stripe toward the Nano). The +5 V net, at about 4.6 V, also feeds the float sensor pull-up and the board buzzer, and, if fitted, the MAX31865 board's `Vin` and the display backpack's power pins. Nothing connects to the Nano's `VIN`.
* **DC GND:** shared by the regulator, the Nano, the Q1, Q2 and Q3 sources, the sensor input filter, float connector Pin 2, and, if fitted, the units jumper, the offset rocker, the MAX31865 board and the display.
* **ARM switch:** a panel toggle in series with the siren's + lead. OFF silences the siren without involving the Nano, so it works even if the firmware misbehaves. The Nano doesn't know whether ARM is on.
* **ARM lamp:** the ARM switch is a lighted toggle, used with its red lamp only. The relay box uses a different one, with a smaller hole. **Cap its green and blue leads separately. Don't ground them:** each color lights when its lead is grounded. Its red lead goes to Q2, a 2N7000 MOSFET driven from `D5`, instead of to ground. The lamp gets its supply from the switch's own load side (its LED + shares J3-2), so it can light only while ARM is on. Then it is steady while the probe is plugged in and blinks at 2 Hz while it's unplugged. [Identify the leads](#switch-leads) before wiring. The lamp must be a 12 V type that draws no more than about 100 mA, which a 2N7000 switches easily; lighted toggles typically draw 10–30 mA.
* **Board buzzer:** a small 5 V internally driven (active) buzzer on the circuit board, switched on its − side by Q3, a 2N7000 MOSFET driven from `D6`. A 1N5819 across it, stripe to its + lead, clamps the spike from a magnetic buzzer. It beeps rapidly (100 ms on, 100 ms off) while the float probe is unplugged, whether ARM is on or off, since the siren stays quiet then.
* **Siren clamp diode:** a **1N5819** across the siren's terminals, stripe toward the siren's + lead (after the ARM switch). It clamps the voltage spike when Q1 switches off, which protects Q1 if the siren is the electromagnetic kind. With a piezo siren it does nothing, so fit it either way.
* **Float sensor input:** Inside the control box, a 10 kΩ pull-up connects +5 V to `A0`, a 100 nF capacitor connects `A0` to DC GND, and `A0` connects to float connector Pin 1. Inside the probe plug, the 10 kΩ EOL resistor sits across Pin 1 and Pin 2, in parallel with the LVN-40 float switch (closed when dry).
* **Units jumper:** JP1 connects `D4` to DC GND when its cap is fitted. It needs no resistor: it is on the board, close to the Nano, so the Nano's internal pull-up is enough.
* **Offset rocker pull-ups:** two 10 kΩ resistors, from +5 V to `A2` and `A3`. The firmware also turns on the Nano's internal pull-ups (about 20–50 kΩ), but the stronger external ones keep the rocker's long wires from picking up noise, for example from the siren wiring.
* **RTD (optional):** the PT100's three wires run through the 4-pin RTD connector to the MAX31865 board's RTD terminals. Set the board's solder jumpers for 3-wire, as in Adafruit's guide.
  * Two of the probe's wires join at the same end of the sensing element. Find this pair with a multimeter: about 2 Ω between them, and about 110 Ω from either one to the third wire at room temperature. They are usually the same colour, but measure rather than trust the colours.
  * The pair goes to connector pins 1 and 2, then on to the MAX31865's **F+** and **RTD+** terminals (either way round). The single wire goes to pin 3, then to **RTD−**. Pin 4 is spare.
* **Wire:** about 22 AWG for the 12 V, siren and switch wiring, and 24–26 AWG for the signal wires. Put ferrules on stranded wire that goes into the PCB's screw terminals.
* **Programming port:** the panel-mount USB socket's cable plugs into the Nano's USB port. Unplug the 12 V adapter before connecting a computer to it.
* **No reset button.** To restart the Nano, turn the power switch off, wait a few seconds and turn it on again. The firmware also restarts the Nano by itself, through its watchdog timer, if it ever locks up for about 2 seconds. The temperature offset is kept.

### Pin-by-Pin Wiring Table (Arduino Nano)

| Subsystem | Arduino Nano Pin | Destination / Connection | Passives & Notes |
| :--- | :--- | :--- | :--- |
| **Programming** | USB port | Panel-mount USB Mini-B socket, via its extension cable | Mini-B plug for the official Nano |
| **Power Input** | `5V` & `GND` | 5 V regulator output, through the 1N5819 back-feed diode, & DC GND | 100 µF + 100 nF across `5V`–`GND`. `VIN` not connected. |
| **EOL Pull-Up** | `5V` | 10 kΩ resistor → `A0` | Matches probe-side 10 kΩ EOL resistor |
| **Float Signal** | `A0` (ADC) | Float Connector Pin 1 | 100 nF ceramic cap `A0`-to-`GND` (60 Hz filter) |
| **Float Ground** | `GND` | Float Connector Pin 2 | 10 kΩ EOL across Pin 1–Pin 2 inside plug |
| **Siren Driver (Q1)** | `D3` | 220 Ω → Q1 Gate (`IRLZ44N` / `FQP30N06L`) | 10 kΩ gate-to-GND pull-down; drives 12V piezo |
| **ARM Lamp Driver (Q2)** | `D5` | 220 Ω → Q2 Gate (`2N7000`) | 10 kΩ gate-to-GND; switches the ARM lamp's ground: 2 Hz blink or solid ON |
| **Board Buzzer Driver (Q3)** | `D6` | 220 Ω → Q3 Gate (`2N7000`) | 10 kΩ gate-to-GND; 5 V active buzzer from +5 V, 1N5819 across it |
| **Units Jumper** (optional) | `D4` | JP1 → `GND` | Open = °F, fitted = °C. `INPUT_PULLUP`; read at power-up |
| **Offset Rocker** (optional) | `A2` (up), `A3` (down) | Momentary (ON)-OFF-(ON) rocker, common → `GND` | 10 kΩ pull-ups to +5 V (R9, R10), backed by `INPUT_PULLUP`; debounced in firmware |
| **RTD Amplifier** (optional) | `D10` (CS), `D11` (MOSI → SDI), `D12` (MISO ← SDO), `D13` (SCK → CLK) | Adafruit MAX31865 breakout | Hardware SPI. Board `Vin` from +5 V. |
| **Display** (optional) | `A4` (SDA), `A5` (SCL) | HT16K33 7-segment backpack | I2C. The backpack has its own pull-ups. |

Spare pins: `D2`, `D7`–`D9`, `A1`, `A6`, `A7`. Without the temperature readout, `D4`, `D10`–`D13` and `A2`–`A5` are left unconnected.

### Controller PCB

The control box can be built on a circuit board instead of being wired point to point. The board carries the drivers, diodes, resistors and capacitors. The three modules plug into female headers, so each one can be swapped out without soldering:

* the Arduino Nano
* the MAX31865 RTD amplifier
* the Pololu 5 V regulator

Every part on the enclosure connects to the board through a screw terminal, or a JST connector for the DC jack and the display.

![Controller PCB, 3D view](pcb/controller-board-3d.png)

The KiCad 10 project is in [`pcb/`](pcb/): open `stuck_sparge_controller.kicad_pro`. See the [schematic (PDF)](pcb/stuck_sparge_controller-schematic.pdf), a [top view](pcb/controller-board-top.png), and the fabrication files in [`pcb/fabrication/`](pcb/fabrication/).

**Board:** 2 layers, 98 × 64 mm, 1.6 mm thick, with four M3 mounting holes. Revision 4 replaces revision 3's reset button terminal with one for the offset rocker (J9), adds its two pull-ups (R9, R10), and replaces the units button's terminal and pull-up with a jumper (JP1). It fits the [3D-printed enclosure](ENCLOSURE.md). All parts are through-hole.
* **Traces:** power traces (12 V, 5 V, siren and ARM lamp) are 1.0 mm wide; signals are 0.4 mm.
* **Ground:** fills both copper layers.
* **USB:** the Nano's USB end faces the bottom edge. Its plug passes over the board through the gap between the OFFSET and SIREN terminals, clear of JP1. The 3D-printed box has only about 23 mm behind the Nano, so use a [right-angle Mini-B plug](#programming-port-panel-mount-usb-mini-b).
* **Terminals:** the screw terminals line the bottom edge, with their wire entries facing out.
* **Buzzer:** BZ1 sits beside the Nano, above JP1.
* **Low parts:** the ARM switch and alarm sit above the top right corner in the enclosure, so that area holds only flat parts.

**Connectors:** each panel part has its own connector. The name and pin labels are printed on the board.

| Ref | Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Connects to |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| J1 | JST-XH, 2-pin | + (jack centre) | − (jack sleeve) | | | DC jack |
| J2 | Screw terminal, 3-pin | IN (from D1) | +12V | GND | | Power switch: supply, load. Terminal 3 is not used |
| J3 | Screw terminal, 3-pin | +12V | SIREN+ | LAMP− (Q2) | | ARM switch: supply, load, lamp ground |
| J4 | Screw terminal | + | − | | | Siren |
| J6 | Screw terminal | PIN1 | PIN2 | | | Float connector Pin 1 and Pin 2 |
| J8 | JST-XH, 4-pin | + (5 V) | − (GND) | D (SDA) | C (SCL) | Display backpack (optional) |
| J9 | Screw terminal, 3-pin | UP (A2) | DN (A3) | GND | | Offset rocker (optional) |
| JP1 | 2-pin header | D4 | GND | | | Units jumper: a jumper cap, not a wire. Open = °F, fitted = °C (optional) |

There is no J5, J7 or R8: they were for parts that have since been removed.

#### Panel Wiring

The panel wiring diagram shows every wire from a panel part to its connector on the board. Each wire has a number (W1–W25) that matches the wire list below.

![Arduino controller panel wiring](arduino-harness.png)

To edit the diagram, open [arduino-harness.drawio](arduino-harness.drawio) in draw.io, then re-export it as `arduino-harness.png`, or change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it.

<a id="switch-leads"></a>**ARM switch leads.** The suggested switch, a [Daier 16 mm RGB toggle](https://www.daierswitches.com/products/16mm-spst-on-off-12v-rgb-6-pin-pre-wired-led-toggle-switch), has six leads: two for the switch contacts, one LED + shared by all three colors, and one − for each color. Identify them with a meter and the 12 V adapter before wiring, because makers' diagrams can be wrong:

1. The two contact leads read about 0 Ω together with the lever ON, and open with it OFF. Either one can be the supply.
2. Put +12 V on the LED + lead, then touch the red lead to ground through a 1 kΩ resistor. It should light red, perhaps dimly. The LED is listed for 12–24 V, so it shouldn't need a resistor in the finished box.
3. Check that the LED + lead isn't joined to either contact inside the switch. If it is joined to one, use that contact as the load and leave out W25.
4. Cap the green and blue leads separately.

**Wire list.** The colours are a suggestion. Any colours work if both ends of each wire are labelled with its number.
* **22 AWG** for the 12 V, siren and switch wiring.
* **24 AWG** for signals.
* Put ferrules on stranded wire going into the screw terminals.
* J1 and J8 take JST-XH plugs: crimp the contacts, or buy pre-crimped leads.

| Wire | From (board) | To (panel part) | Colour | Gauge | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| W1 | J1-1 | DC jack, centre (+) | Red | 22 AWG | JST-XH plug |
| W2 | J1-2 | DC jack, sleeve (−) | Black | 22 AWG | JST-XH plug |
| W3 | J2-1 (IN) | Power switch, supply contact | Red | 22 AWG | From D1. Either terminal, with a push-on terminal |
| W4 | J2-2 (+12V) | Power switch, load contact | Orange | 22 AWG | |
| W5 | | | | | Not used: the power switch has no lamp |
| W6 | J3-1 (+12V) | ARM switch, supply contact | Red | 22 AWG | Either contact lead |
| W7 | J3-2 (SIREN+) | ARM switch, load contact | Orange | 22 AWG | Shares the terminal with W25 |
| W8 | J3-3 (LAMP−) | ARM switch, red LED lead (−) | Brown | 22 AWG | Goes to Q2, not to ground |
| W9 | J4-1 (+) | Siren, red lead | Red | 22 AWG | Or the siren's own lead |
| W10 | J4-2 (−) | Siren, black lead | Black | 22 AWG | Goes to Q1, not to ground |
| W11 | J6-1 (PIN1) | Float connector, Pin 1 | Blue | 24 AWG | Signal. W11 and W12 are the two wires of the float cable |
| W12 | J6-2 (PIN2) | Float connector, Pin 2 | Black | 24 AWG | Ground |
| W13, W14 | | | | | Not used: a jumper on the board sets the units |
| W15 | J9-1 (UP) | Offset rocker, up contact | Green | 24 AWG | Optional; push-on terminal. See below |
| W16 | J9-2 (DN) | Offset rocker, down contact | Yellow | 24 AWG | Optional; push-on terminal |
| W17 | J8-1 (+) | Display backpack `+` | Red | 24 AWG | Optional; JST-XH plug |
| W18 | J8-2 (−) | Display backpack `−` | Black | 24 AWG | Optional |
| W19 | J8-3 (D) | Display backpack `D` (SDA) | Blue | 24 AWG | Optional |
| W20 | J8-4 (C) | Display backpack `C` (SCL) | Yellow | 24 AWG | Optional |
| W21 | MAX31865 `F+` | RTD connector, pin 1 | Red | 24 AWG | Optional; one of the PT100's joined pair |
| W22 | MAX31865 `RTD+` | RTD connector, pin 2 | Red | 24 AWG | Optional; the other wire of the pair |
| W23 | MAX31865 `RTD−` | RTD connector, pin 3 | White | 24 AWG | Optional; the PT100's single wire. Pin 4 is spare |
| W24 | J9-3 (GND) | Offset rocker, common contact | Black | 24 AWG | Optional; push-on terminal. Usually the middle one |
| W25 | J3-2 (SIREN+) | ARM switch, LED + | Orange | 22 AWG | Shares the terminal with W7: use a twin ferrule |
| USB | Nano USB port | Panel USB Mini-B socket | — | — | The socket's own cable, Mini-B plug for the official Nano |

**Cables:** W11 and W12 run in one 2-conductor cable, and W21 to W23 in one 3- or 4-conductor cable. Each leaves the box through its gland, and has its connector at the far end. The cable's own wire colours will do.

**Offset rocker contacts:** use a meter to find them. The common contact reads about 0 Ω to one end terminal with the rocker pressed one way, and to the other end terminal when pressed the other way. The up contact is the one that closes when the **+** end is pressed; it is often the terminal at the opposite end. If the offset moves the wrong way, swap W15 and W16.

**Modules:**

* **Arduino Nano (A1):** two 1×15 female headers, with the USB end toward the bottom edge. The Nano's male pins plug straight in.
* **Pololu regulator (U1):** a 1×4 female header. The pins are labelled `SHDN VIN GND VOUT` on the board, matching the names printed on the underside of the module.
  * Plug the module in with its components facing up and its labels matching the board.
  * Turned around, it would put 12 V on its output and damage the Nano.
* **MAX31865 (A2, optional):** a 1×8 female header at one end. Two M2.5 standoffs support the other end, under the breakout's mounting holes.
  * The standoffs should match the height of the socket and pins, about 11 mm for a standard 8.5 mm female header.
  * The PT100's wires go into the breakout's own screw terminals, not into the board. Set its solder jumpers for 3-wire.

**Same circuit as the schematic.** Everything in the box except the panel parts is on the board:

* the reverse-polarity diode (D1) and the back-feed diode (D2)
* the 12 V input capacitor (C1), the siren clamp diode (D3) and the buzzer clamp diode (D4)
* all three MOSFET drivers (siren, ARM lamp, buzzer)
* the 5 V board buzzer (BZ1)
* the float input's pull-up and filter, the offset rocker's 10 kΩ pull-ups (R9, R10), and the units jumper (JP1)

**Checks:**
* The schematic passes KiCad's electrical rules check.
* The board passes the design rules check with no violations or unconnected pads, and it matches the schematic.
* The board hasn't been made or tested yet.

**Assembly:** solder the lowest parts first, and check each value against the names printed on the board and the [parts list](pcb/fabrication/stuck_sparge_controller-bom.csv).

1. **Resistors and diodes.** Match each diode's stripe to the stripe printed on the board. Resistors fit either way round.
2. **Capacitors and transistors.** C1 and C2 have polarity: the longer lead is +. Match the flat side of Q2 and Q3 to the outline.
3. **Female headers, the JP1 header, terminals, JST connectors, the buzzer and Q1.** Put the modules in the headers while soldering to keep them straight, with no power connected. The buzzer's + lead goes to the pad marked +.
4. **Module pins.** The Pololu regulator and the MAX31865 come with loose header pins. Solder them so the pins point down when the components face up. Set the MAX31865's jumpers for 3-wire.
5. Take the modules out again. Check with a meter that +12 V and +5 V aren't shorted to GND, then do step 3 of the [checklist](#5-assembly--verification-checklist) before plugging in the Nano.

**Mounting hardware:** no copper lies within 3.5 mm of the centre of the four M3 holes. Use standoffs and washers no more than 7 mm across.

**Ordering: don't order the board yet.** It fits the 3D-printed box as it is, but [running from 5 V](HARDWARE.md#1-run-both-boxes-from-5-v-instead-of-12-v) would change its circuit, so decide that first. Then upload [`stuck_sparge_controller-gerbers.zip`](pcb/fabrication/stuck_sparge_controller-gerbers.zip) to a PCB maker such as JLCPCB, PCBWay or OSH Park. Choose 2 layers, 1.6 mm thick and HASL finish; the defaults are fine for everything else. The low-cost makers charge a few dollars for five boards, plus shipping. The parts list is in [`stuck_sparge_controller-bom.csv`](pcb/fabrication/stuck_sparge_controller-bom.csv).

**After editing the design in KiCad,** run the design rules check, then plot the Gerbers and drill files to `pcb/fabrication/gerbers/` and rebuild the zip.

**The board was generated by scripts** in [`tools/pcb/`](../tools/README.md#controller-pcb-toolspcb). They rebuild it from scratch, route it with Freerouting, check it and regenerate every output. A script run overwrites hand edits made in KiCad, so use one method or the other.

### Building on Perfboard

Until the PCB can be ordered, the same circuit can be built on perfboard. Follow the [schematic](pcb/stuck_sparge_controller-schematic.pdf), and use the wire list above for the panel wiring: each `J` number is a connector on the schematic.

* Use a board of about 100 × 70 mm, with the same female headers, screw terminals and other parts as the PCB.
* Use at least 22 AWG wire for the 12 V, siren, 5 V and ground connections.
* Keep C1 next to the regulator, and C3 and C4 next to the Nano.
* Do the same meter checks as for the PCB before plugging in the modules.

### 3-State EOL ADC Thresholds & Functional Logic

| State | `A0` Voltage | `analogRead(A0)` | ARM Lamp (ARM on) | Board Buzzer | High-dB Alarm (ARM on) |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **Power OFF** | N/A | N/A | OFF | OFF | OFF (power switch off) |
| **ON — Disconnected** | \~5.0 V | `≥ 850` | **BLINKING (2 Hz)** | **RAPID BEEPS** | OFF (won't false-alarm) |
| **ON — Connected & Dry** | \~0.0 V | `≤ 50` | **SOLID ON** | OFF | OFF |
| **ON — High Water** | \~2.5 V | `51 – 849` | **SOLID ON** | OFF | **ON** (after 1–2 s debounce) |

There is no power light: the temperature display, if fitted, is lit whenever the box is on. With ARM off, the ARM lamp is dark whatever the probe state, but the buzzer still beeps for an unplugged probe.

**Why the high-water range is so wide:** only a closed float switch reads near 0. If wort or condensation gets into the plug, it leaks across the pins and pulls the reading of a lifted float down, for example to about 256 with 5 kΩ of leakage. Counting every in-between reading as high water means the siren still sounds. Leakage below about 500 Ω still reads as dry.

**Cable fault behavior:** "Disconnected" means the plug is out or the wiring is open on the control-box side of the EOL resistor. A break between the plug and the float leaves only the 10 kΩ resistor in circuit, so it reads as **High Water** and sounds the alarm. A **shorted** cable reads as **Connected & Dry**, so the alarm will not sound; check the float before each brew day (see the checklist below).

### Firmware Requirements

The firmware must implement:

* `A0` 3-state reading with the thresholds above.
* A 1–2 s debounce before the siren sounds (the firmware uses 1.5 s on and 1 s off). Time without high water must count back down rather than restart the delay, so a flickering float or loose connector can't hold off the alarm.
* A watchdog that restarts the Nano if the alarm task stops running.
* A 2 Hz ARM lamp blink while the probe is disconnected, and solid on while it's connected.
* Rapid buzzer beeps (100 ms on, 100 ms off) while the probe is disconnected, and silence otherwise.
* Running with or without the optional temperature parts: at power-up, check for the display on the I2C bus (address `0x70`), and skip all temperature code if it isn't found. If the display is fitted but the RTD amplifier isn't, the amplifier reports a fault and the display shows `----`.
* Reading the RTD about once a second with the Adafruit MAX31865 library, and showing the result in the selected unit, as in the display table in section 2.
* Showing `----` if the amplifier reports a fault (probe unplugged, open or shorted).
* Reading the units jumper at power-up: open is °F, fitted is °C.
* On a press of the offset rocker, showing the offset instead of the temperature. While it is shown, each further press changes it by 1 °F or 0.1 °C and saves it in EEPROM. The temperature returns 5 seconds after the last press.
* Keeping the temperature code independent of the alarm logic, so a probe fault or a slow display update can never delay or block the alarm.

### Firmware

The firmware is a C++ PlatformIO project: [`platformio.ini`](../platformio.ini) at the top of the repository and the sources in [`src/`](../src/). It targets the Arduino Nano (`nanoatmega328new`, the current bootloader; use `nanoatmega328` for an older Nano or a clone with the old bootloader). The platform and all libraries are pinned to exact versions in `platformio.ini`. The main libraries are:

* [TaskManagerIO](https://github.com/TcMenu/TaskManagerIO) schedules every job as a task. `loop()` only runs the task manager.
* Adafruit MAX31865 for the RTD amplifier, and Adafruit LED Backpack for the display.

**To build and load it:** open the repository folder in VS Code with the PlatformIO extension, connect a computer to the panel USB port (with the 12 V adapter unplugged), and click **Upload**. From a terminal, run `pio run -t upload`. If the upload fails with a sync error, try `board = nanoatmega328` in `platformio.ini`.

**The displayed temperatures are made up until you turn simulation off.** `SIMULATE_TEMPERATURE` in `src/main.cpp` is currently `true`. Set it to `false` and upload again before relying on the temperature display. The alarm works the same either way.

**Watchdog on an older Nano:** some old bootloaders (`nanoatmega328`) may restart over and over after a watchdog reset. The ARM lamp then stays dark until the power is turned off and on. This hasn't been tested on hardware.

**Source files:** each module is a C++ class in its own `.h`/`.cpp` pair. `main.cpp` contains only the temperature simulation switch, `setup()` and `loop()`. The files in `src/tasks/` each provide a TaskManagerIO task, and their names end in `_task`.

| File | Purpose |
| :--- | :--- |
| `main.cpp` | Turns temperature simulation on or off, calls `app::begin()` in `setup()` and runs the task manager in `loop()` |
| `pins.h` | All pin assignments, matching the pin table above |
| `config.h` | ADC thresholds, alarm delays, task periods and other constants |
| `app.h/.cpp` | Creates the modules and schedules their tasks |
| `watchdog.h/.cpp` | Restarts the Nano if the alarm task stops running for about 2 s |
| `tasks/float_sensor_task.h/.cpp` | Reads `A0` and classifies it as dry, high water or disconnected |
| `tasks/siren_alarm_task.h/.cpp` | Sounds the siren once high water adds up to 1.5 s, less any time without it; silences it after 1 s without. Feeds the watchdog |
| `tasks/arm_lamp_task.h/.cpp` | ARM lamp: solid while the probe is connected, 2 Hz blink while it's unplugged |
| `tasks/probe_buzzer_task.h/.cpp` | Board buzzer: rapid beeps while the probe is unplugged |
| `tasks/button_task.h/.cpp` | Debounced push button that calls a handler on each press |
| `unit_jumper.h/.cpp` | Reads the °F/°C jumper at power-up |
| `temperature_offset.h/.cpp` | Offset added to the displayed temperature, saved in EEPROM |
| `temperature_probe.h/.cpp` | Reads the MAX31865 without blocking, or simulates temperatures (see below) |
| `temperature_display.h/.cpp` | Formats `152F`, `66.7C` and `----` on the 7-segment display |
| `tasks/temperature_readout_task.h/.cpp` | Ties the probe, display, units jumper and offset together, and runs the offset setup mode |

**Tasks:**

| Task | Period | Runs when |
| :--- | :---: | :--- |
| Float sensor sampling | 50 ms | Always |
| Siren alarm | 50 ms | Always |
| ARM lamp | 250 ms | Always |
| Board buzzer | 100 ms | Always |
| Offset rocker, up and down | 10 ms each | Only if a display is found at power-up |
| Offset setup timeout | 50 ms | Only if a display is found at power-up |
| Temperature readout | 1 s | Only if a display is found at power-up |

**Non-blocking RTD reads:** the Adafruit library's `readRTD()` waits about 75 ms with `delay()` on every reading, which would stall the alarm tasks. Instead, the firmware runs the MAX31865 in continuous (auto-convert) mode with its bias current always on, and reads the latest result over SPI without waiting. The library still handles setup, fault clearing and the resistance-to-temperature conversion. The constant bias current warms the PT100 very slightly, which is negligible for a sheathed probe in liquid.

**Temperature simulation:** to test the software without the RTD connected, set `SIMULATE_TEMPERATURE` to `true` at the top of `main.cpp`. The display then shows made-up temperatures that ramp between 20 and 105 °C, by 0.5 °C a second, and the MAX31865 is never accessed. The display must still be fitted, and the alarm is unaffected. The range and step are in `config.h`. Simulation is **currently on**: set it to `false` and upload again before using a real probe.

**Memory use:** about 475 bytes of RAM (23%) and 13 KB of flash (42%).

### Component Sizing Summary

* **5 V Load:** Arduino Nano (\~20–50 mA) and the board buzzer (up to \~30 mA while beeping), plus, if fitted, MAX31865 board (\~3–5 mA) and display (\~40–150 mA, dimmed to full brightness) = \~20–80 mA without the temperature parts, \~65–235 mA with them. Well within the regulator's 500 mA.
* **12 V Power Budget:** 105 dB piezo siren (150–300 mA typ., 400–600 mA peak) + ARM lamp (\~10–30 mA) + 5 V regulator input (\~10–120 mA) = \~170–450 mA typical (\~750 mA worst case, with the temperature parts). Within a 1 A adapter's rating and the 1N5819's 1 A rating.
* **Input protection:** A UL-listed adapter has its own overload and short-circuit protection, so the box needs no fuse. The 1N5819 diode protects against a reverse-polarity adapter.
* **MOSFETs:** **Q1 (Siren):** `IRLZ44N` or `FQP30N06L`, protected by the 1N5819 clamp diode across the siren. **Q2 (ARM lamp)** and **Q3 (board buzzer):** `2N7000` (TO-92); Q3 is protected by the 1N5819 across the buzzer.

---

## 4. Upgrade Parts

These parts are needed in addition to the reused parts listed in section 1. The float sensor, fixture and the rest of the control box are in the [primary BOM](HARDWARE.md#5-complete-bill-of-materials-bom).

### Required

| Subsystem | Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :--- | :---: | :---: |
| Controller | ARM switch: SPST lighted toggle, on-off, 12 V LED with a separate + lead, lamp ≤ 100 mA, ≥ 12 VDC / 2 A (e.g., [Daier 16 mm RGB toggle](https://www.daierswitches.com/products/16mm-spst-on-off-12v-rgb-6-pin-pre-wired-led-toggle-switch), 6 leads, pre-wired, listed as 20 A and IP67). Only its red LED is used. Price not checked; it may be sold in packs | Daier / Motorobit | 1 | \~\$5–\$10 |
| Controller | Arduino Nano (5 V / ATmega328P, A000005 or equiv.) | DigiKey / Mouser / Rokland | 1 | \~\$24–\$28 |
| Controller | 5 V step-down regulator module (Pololu D24V5F5, 5 V / 500 mA) | Pololu / DigiKey | 1 | \~\$5–\$7 |
| Controller | 1N5819 Schottky diodes: back-feed protection on the regulator output, siren clamp and buzzer clamp | DigiKey / Mouser | 3 | \~\$0.75 |
| Controller | Board buzzer: 5 V internally driven (active) magnetic buzzer, 12 mm, 7.6 mm pin spacing, 30 mA or less (e.g., PUI Audio AI-1223-TWT-5V-R or Same Sky CMI-1275C-050; check the pin spacing in the data sheet) | DigiKey / Mouser | 1 | \~\$1–\$3 |
| Controller | Panel-mount USB Mini-B socket to straight Mini-B plug extension cable, data-capable, 30 cm: [Adafruit 3318](https://www.adafruit.com/product/3318), plus a rubber dust plug or cover. For the 3D-printed box, also a [right-angle adapter](#programming-port-panel-mount-usb-mini-b), price not checked | Adafruit | 1 | \~\$5–\$8 |
| Controller | MOSFETs: 1× `IRLZ44N` (Q1), 2× `2N7000` (Q2, Q3) | DigiKey / Mouser | 3 | \~\$2–\$5 |
| Controller | Resistors (3× 10 kΩ pull-up: float input and 2 for the offset rocker, 3× 10 kΩ gate pull-down, 3× 220 Ω) + Caps (2× 100 nF, 1× 100 µF, 1× 47 µF 25 V) | DigiKey / Kit | 1 set | \~\$2–\$5 |

**Required parts:** \~\$45–\$67.

### Optional: Temperature Readout

| Subsystem | Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :--- | :---: | :---: |
| Temperature | Adafruit PT100 RTD amplifier, MAX31865 (product 3328) | Adafruit / DigiKey | 1 | \~\$15 |
| Temperature | PT100 RTD probe, 3-wire, Class B or better, 316 SS sheath, PTFE leads, fitting to suit where it's used | Auber / Amazon / DigiKey | 1 | \~\$15–\$40 |
| Temperature | 4-pin waterproof connector pair for the RTD, both halves for cables (e.g., [RS PRO](https://uk.rs-online.com/web/p/industrial-circular-connectors/1440629)). Also one PG7 cable gland and about 1 ft of 3- or 4-conductor cable, 3 to 6.5 mm thick. Prices not checked | Amazon / DigiKey | 1 | \~\$5–\$8 |
| Display | White 0.56" 4-digit 7-segment display with I2C backpack (HT16K33; e.g., Adafruit 5604, assembled) | Adafruit / DigiKey | 1 | \~\$10–\$15 |
| Display | Units jumper: 2-pin male header and jumper cap, 2.54 mm. Price not checked | DigiKey / Kit | 1 | \~\$1 |
| Display | Offset rocker: momentary SPDT (ON)-OFF-(ON), snap-in, 19.2 × 13 mm cutout, 4.8 mm tabs (e.g., [Switch Electronics](https://www.switchelectronics.co.uk/products/on-off-on-momentary-rectangle-rocker-switch-spdt)), plus 3 insulated push-on terminals. It must be the momentary kind. It isn't sealed. Price not checked | Switch Electronics / DigiKey | 1 | \~\$1–\$4 |
| Display | Clear window or gasket for the display cutout | Hardware / Amazon | 1 | \~\$3–\$5 |

**Optional parts:** \~\$50–\$88.

### Optional: Controller PCB

Needed only if the box is built on the [controller PCB](#controller-pcb) instead of wired point to point. The other parts on the board are those in the required list above, plus D1 from the reused parts.

| Subsystem | Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :--- | :---: | :---: |
| PCB | Controller PCB, 2 layers, 98 × 64 mm, from the Gerber zip | JLCPCB / PCBWay / OSH Park | 1 (sold in batches) | \~\$5–\$30 per batch |
| PCB | Female headers, 2.54 mm: 2× 1×15 (Nano), 1× 1×8 (MAX31865), 1× 1×4 (regulator) | DigiKey / Mouser / Amazon | 4 | \~\$2–\$4 |
| PCB | 2-pole PCB screw terminals, 5.08 mm pitch (Phoenix MKDS 1,5/2-5,08 or equivalent), for the siren and the float | DigiKey / Mouser | 2 | \~\$2–\$3 |
| PCB | 3-pole PCB screw terminals, 5.08 mm pitch (Phoenix MKDS 1,5/3-5,08 or equivalent), for the power and ARM switches and the offset rocker | DigiKey / Mouser | 3 | \~\$2–\$3 |
| PCB | JST-XH headers: 1× 2-pin (B2B-XH-A) and 1× 4-pin (B4B-XH-A), with mating housings and crimped leads | DigiKey / Mouser / Amazon | 1 set | \~\$3–\$6 |
| PCB | Standoffs and screws: 4× M3 for the board, 2× M2.5 about 11 mm for the MAX31865 | Hardware / Amazon | 1 set | \~\$2–\$4 |

**Controller PCB parts:** \~\$16–\$50.

A [perfboard](#building-on-perfboard) build needs a perfboard of about 100 × 70 mm instead of the PCB, plus the same headers, terminals, JST parts and standoffs.

**Estimated upgrade cost:** \~\$45–\$67 without the temperature readout, or \~\$95–\$155 with it, plus \~\$16–\$50 for the controller PCB, less the relay, socket and alarm switches (\~\$28–\$47) if the box is built as an Arduino box from the start.

---

## 5. Assembly & Verification Checklist

1. **Probe Multimeter Check:** Before plugging into the control box, verify resistance across the float probe plug: `~0 Ω` with the float down and `~10.0 kΩ` with it lifted. `~10.0 kΩ` with the float **down** means a broken wire, a bad splice or a float fitted upside down. `OL` with the float **lifted** means the EOL resistor is missing or badly soldered. If fitted, expect about 108 Ω across the PT100's leads at room temperature.
2. **DC Power Input:** Confirm the adapter is labeled center-positive. With the switch on, verify about 11.6 V between +12 V (the power switch's load terminal) and DC GND.
3. **5 V Regulator:** Before connecting the Nano, verify 4.9–5.1 V at the regulator's output. After the back-feed diode, expect slightly less: about 4.7–5.0 V while nothing is drawing current, falling to about 4.5–4.7 V once the Nano is running. On the controller PCB, plug in only the regulator for this step, after checking that its pin names match the `SHDN VIN GND VOUT` labels on the board. Measure about 4.7–5.0 V at the Nano socket's `5V` pin, then turn the power off before plugging in the Nano and MAX31865.
4. **Programming Port:** With the 12 V adapter unplugged, connect a computer to the panel USB socket and upload the firmware. The display shows made-up temperatures until `SIMULATE_TEMPERATURE` in `src/main.cpp` is set to `false`. Refit the dust plug or cover afterwards.
5. **ARM Lamp and Buzzer:** With ARM on and the probe unplugged, the red ARM lamp blinks at 2 Hz and the board buzzer beeps rapidly; the siren stays quiet. Plug the probe in: the lamp is SOLID ON and the buzzer stops. Turn ARM off: the lamp goes dark. Unplug the probe with ARM off: the buzzer beeps again.
6. **High-Water Alarm & Reset (repeat the float test before each brew day):** With ARM on, dip float in 145–160°F water to confirm alarm triggers after 1–2 s debounce. The ARM lamp stays on. Turn ARM off to verify silence, then back on. Lower water level to confirm clean reset within a few seconds.
7. **Temperature Reading (optional):** Check that `SIMULATE_TEMPERATURE` is `false` in `main.cpp`, so the display shows real readings. With the PT100 plugged in, the display shows room temperature. Put the probe in a stirred ice-water bath: it should read close to `32F` / `0.0C`, within about 1 °C. Check it against a trusted thermometer in hot water as well.
8. **Temperature Probe Fault (optional):** Unplug the PT100. The display shows `----`, and the alarm, ARM lamp and buzzer are unaffected.
9. **Units Jumper (optional):** Check that the display's last character is the unit you want. If not, turn the power off, unplug the adapter and move the cap on JP1: open is °F, fitted is °C.
10. **Offset Rocker (optional):** Press the rocker once: the display shows the offset, unchanged. Press **+**: it goes up by one. Press **−**: it goes down by one. Leave it alone: the temperature returns after 5 seconds, with the offset added. Turn the power off and on: the offset is kept.

---

## 6. Open Questions

1. **Run from 5 V instead of 12 V?** This would remove the 5 V regulator, its back-feed diode and the reverse-polarity diode, with a USB-C charger and a separate USB-C power socket replacing the 12 V adapter. It depends on whether a 5 V siren is loud enough over the pump and other brewery noise. See [open question 1 in HARDWARE.md](HARDWARE.md#1-run-both-boxes-from-5-v-instead-of-12-v), which applies to both boxes.
2. **Fit under the Spike Solo controller.** The controller PCB fits the enclosure, but the enclosure itself still needs to be checked against the Solo. See [open question 2 in HARDWARE.md](HARDWARE.md#2-fit-under-the-spike-solo-controller).
