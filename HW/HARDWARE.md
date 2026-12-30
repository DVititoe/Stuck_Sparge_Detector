# Hardware Design, Wiring & Bill of Materials

**Design version:** 3.0

**Status:** Primary design. Nothing has been built or tested yet. The [alternate design](ALTERNATE.md) uses the same circuit and adds a temperature display with its own alarm, in a taller box.

| Parameter | Specification |
| :--- | :--- |
| **Sensor** | Omega LVN-40 (316 SS, 1/8" NPT male, 300°F, SPST) |
| **Mount Type** | Rim-Clamp Bosshead Fixture (all-metal) |
| **Controller** | 12 VDC relay, held in by the float loop. No PCB, no microcontroller, no firmware. |
| **Power Input** | 12 VDC plug-in adapter (UL-listed, ≥ 1 A), through a 3-pin waterproof connector on a cable |
| **Operating Temp** | 145°F – 160°F (63–71°C) |

---

## 1. Goals & Key Design Decisions

### Goals

* **No PCB and no microcontroller.** Most homebrewers have no experience building circuit boards or loading firmware. Everything in the control box is wired point to point on screw terminals and switch lugs, with only a few loose parts.
* **Sound an alarm when the float sensor is lifted by the wort.**
* **Let the user enable and disable the alarm.** A plain on/off switch on the front panel is enough: automatic re-arming is not required.
* **Show that the probe is properly connected.** The lighted FLOAT ALARM switch does this: it is lit only while the alarm is on and the probe is plugged in and dry.
* **Ride through a splash.** A capacitor holds the relay in for about a second after the float lifts, so a brief splash doesn't sound the siren (see [Splash delay](#splash-delay)).
* **Stay out of the way.** The box hangs under the Spike Solo controller and is as low as its parts allow.

### Sensor Selection: Omega LVN-40

| Sensor Type | Example / Est. Cost | Steam Immunity | Residual Reset Risk | Decision |
| :--- | :--- | :--- | :--- | :--- |
| **316 SS Float Switch** | Omega LVN-40 (\~\$114–\$122) | Immune | Low (sugar rinse) | **SELECTED** |
| Conductive Probe | Lumenite (\~\$272) / DIY (\~\$15–\$40) | Moderate (condensate) | Moderate–High | Not selected |
| PTFE Capacitive | Balluff BCS0070 (\~\$323+) | Moderate–High | High (clinging drops) | Rejected |

The float is installed so the switch is **normally closed (NC) when dry**: closed while the float hangs down, open when the wort lifts it.

### Mechanical Fixture: All-Metal Rim-Clamp Bosshead

The Spike Solo grain basket's 1.5" Tri-Clamp port is already used to return recirculated wort, so the sensor clamps to the basket rim instead. The design uses a rim clamp with a rod mount, lined with food-grade silicone, a short horizontal stainless rod, a right-angle laboratory bosshead clamp, and a 3/8" OD hollow 316L stainless tube. It requires zero fabrication, handles 160°F vapor without warping, sanitizes easily, and adjusts tool-free with a thumbscrew.

### Control Box: Relay Held In by the Float Loop

The float is wired in series with the coil of a 12 V relay, K1. While the probe is plugged in and dry, current flows through the float loop and holds the relay in. The siren is wired through K1's **normally closed** contact, so it stays quiet only while the relay is held in.

Anything that breaks the loop releases the relay and sounds the siren: wort lifting the float, the probe being unplugged, or a broken wire. This makes the **float loop fail-safe**: a loose connection in it gives a false alarm, not a silent failure. The splash delay keeps this: its capacitor can hold the relay in for only about a second. The rest of the box is not fail-safe; see [What the box can't detect](#what-the-box-cant-detect).

### 10 kΩ End-of-Line (EOL) Resistor: Optional

A 10 kΩ resistor inside the probe plug, across its two pins, is optional. The circuit doesn't need it, but it makes the probe easier to test with a multimeter: with the float lifted, a sound cable reads 10 kΩ, and a broken one reads open. It is harmless: with high water it passes only about 1 mA, far too little to hold the relay in.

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
* **Probe plug:** If you fit the optional 10 kΩ resistor, solder it inside the probe plug across Pin 1 and Pin 2, in parallel with the float switch.
* **Drip loop:** Let the cable hang lower than the bottom of the control box so condensation drips off before it reaches the box.
* **Basket size:** Per Spike, the Solo basket is 12.0" deep (10 gal), 14.4" (15 gal) or 16.4" (20 gal) below its collar, so a 24" tube reaches the wort in all three.
* **Remove the probe before lifting the basket, and for the boil:** The sensor is rated to 300°F, but its wires have PVC insulation that may not be. Use it for the mash and sparge only.

---

## 3. Control Box Wiring

One switch on the front, **FLOAT ALARM** (S2), turns the alarm on and off. The power light beside it shows that the box has power.

K1 is a double-pole relay. The first pole switches the siren; the second grounds S2's lamp, so the lamp's current does not pass through the float switch.

### Wiring Diagram

![Control box wiring diagram](primary-wiring.png)

This diagram shows how the circuit works. To wire the box, use the [panel wiring diagram](#panel-wiring) below, which gives the relay socket's terminal numbers and a numbered wire list.

To edit the diagram, open [primary-wiring.drawio](primary-wiring.drawio) in draw.io, then re-export it as `primary-wiring.png`, or change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it.

**Supporting details**

* **DC input:** The 12 VDC adapter plugs into the [power connector](#power-connector), at the end of a short cable from the box. Its Pin 1 (+) goes to the anode of D1, a **1N5819** Schottky diode. D1's cathode (striped end) goes to the supply terminal of S1, the power switch, and S1's load terminal is the box's **+12 V**. Pin 2 (−) is DC GND. There is no 120 VAC inside the box.
* **D1 reverse-polarity diode:** Without it, an adapter wired backwards would push current forward through D2 and the float switch with nothing but the adapter to limit it, which could weld the float's reed contacts. It drops about 0.4 V, so the box runs at about 11.6 V. It comes before S1 so that a reversed adapter can't put reverse voltage on the power light, the capacitor or the switch lamp.
* **S1 power switch:** a sealed rocker with no lamp, at the left rear corner of the box, away from the FLOAT ALARM switch. That way nobody turns the box off by mistake while reaching to silence the alarm.
* **LED1 power light:** a red 12 V panel LED on the front, lit whenever the power is on. Its + goes to the +12 V junction, on the load side of S1, and its − to DC GND. Choose one with a built-in resistor, rated for 12 V: a bare LED would burn out.
* **K1 relay:** a 12 VDC double-pole relay in a socket with screw terminals, so no soldering to a board is needed. The diagram shows it held in, as it is while the probe is dry.
* **Float loop:** +12 V runs to sensor connector Pin 1, through the float, and back on Pin 2 to the + end of K1's coil. The coil's − end goes to DC GND.
* **C1, R1 and D3:** the [splash delay](#splash-delay), across the relay coil.
* **D2 flyback diode:** across the relay coil, cathode to the + side. When the float opens, the coil's stored energy would otherwise arc across the float's reed contacts and wear them out. Not needed if K1 has a diode built in.
* **S2 FLOAT ALARM switch:** in series with the siren, through K1. OFF disables the alarm. It is a lighted toggle with a red lamp and three terminals: supply, load and lamp ground. The lamp gets its supply from the switch's own load terminal, and its lamp terminal goes to K1's NO 2 contact, whose COM 2 is grounded. So the lamp is lit only while S2 is on **and** the relay is held in: switched on, probe plugged in and dry. When the float lifts or the probe is unplugged, the lamp goes out and the siren sounds, about a second later.
* **Suggested switch for S2:** Daier ASW-07D-2, red, sold in packs of two, which leaves you a spare. Terminal names vary between makers (often power or `+` for the supply, `ACC` or load for the switched side, and a ground symbol or `−` for the lamp), so [check yours](#switch-terminals) before wiring.

### Splash Delay

A 4700 µF capacitor, C1, sits across K1's coil. When the float opens, C1 feeds the coil for about a second, so K1 stays in through a brief splash. If the float stays up, K1 then releases and the siren sounds.

* **R1 (100 Ω, 3 W)** limits the current that charges C1 through the float switch to about 0.12 A. With the coil, the float carries about 0.2 A at first, falling to 75 mA within a couple of seconds.
* **D3 (1N5819)** sits side by side with R1, its stripe toward K1's terminal 14. It lets C1 feed the coil at full strength.
* **How long:** by calculation, about 0.8 to 1.7 s, depending on the voltage at which your relay lets go. **This hasn't been tested.** Try it on a breadboard with your own relay, and time it in the [checklist](#6-assembly--verification-checklist). A bigger capacitor gives a longer delay, in proportion.
* **C1 has a polarity.** Its − side has a stripe down the can. **Fitted backwards it can burst,** so check it before turning the power on.
* **If a part of the delay fails,** the alarm still works, usually with no delay. R1 is rated 3 W so that it can take a shorted C1, which would make it run hot at about 1.3 W.

The delay applies to every alarm, including one from an unplugged probe.

### Panel Wiring

The panel wiring diagram shows every wire in the box, with the relay socket's real terminal numbers. Each wire has a number (W1–W20) that matches the wire list below.

![Control box panel wiring](primary-harness.png)

To edit the diagram, open [primary-harness.drawio](primary-harness.drawio) in draw.io, then re-export it as `primary-harness.png`, or change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it.

**Relay socket terminals.** The screw socket's terminals carry the same numbers as the relay's pins. Omron's MY data sheet shows them, from the top of the socket, as 4 1 / 8 5 / 12 9 / 14 13:

| Terminal | Pole 1 | Terminal | Pole 2 |
| :--- | :--- | :--- | :--- |
| 9 | COM 1: from the FLOAT ALARM switch | 12 | COM 2: ground |
| 1 | NC 1: to the siren | 4 | NC 2: not used |
| 5 | NO 1: not used | 8 | NO 2: to the FLOAT ALARM switch's lamp |
| 14 | **Coil +**: from the float loop, through connector A | 13 | **Coil −**: to ground, through connector B |

* **Coil polarity matters.** The MY2N-D2 has a diode and an LED across its coil, so terminal 14 must be + and 13 must be −. **Wired the other way round, that diode is a short circuit** from +12 V to ground through the float switch. It could weld the float's contacts closed, which ruins the sensor and leaves it always reading dry. A separate D2 fitted backwards does the same. Do [checklist step 3](#6-assembly--verification-checklist) before plugging in the probe for the first time.
* **Don't buy the similar MY2N1-D2:** its coil polarity is the opposite way round.
* **D2** is needed only with a relay that has no built-in diode. Fit it across 14 and 13, stripe to 14.

**Junctions.** The box has no circuit board, so the +12 V and ground wires meet in two 5-way lever connectors, for example Wago 221-415. D1 sits between the power connector's cable and S1: one 2-way lever connector (Wago 221-412) joins its anode lead to W1, and another joins its striped cathode lead to W2. Two 3-way lever connectors (Wago 221-413) join the splash delay to the relay coil: **A** for the coil's + side and **B** for its − side. Many cable connectors have solder terminals, and so do some sirens. Use insulated push-on terminals for the switches: 1/4" (6.3 mm) for the suggested S2, and 0.187" (4.8 mm) for the suggested S1.

**R1 and D3.** Lay them side by side, twist their leads together at each end, and solder a wire to each end. The end with D3's stripe gets W17, and the other end gets W18. Cover the bare metal with heat-shrink. Solder W18 and W19 to C1's leads and cover those too.

<a id="switch-terminals"></a>**FLOAT ALARM switch terminals.** Check them with a meter and the 12 V adapter before wiring:

1. The supply and load terminals read about 0 Ω together with the lever ON, and open with it OFF.
2. Put +12 V on the supply terminal and ground the lamp terminal. The lamp should light with the lever ON and go dark with it OFF. If it stays lit with it OFF, swap the supply and load.

<a id="power-connector"></a>**Power connector.** It is a waterproof pair like the float probe's, but with 3 pins: Pin 1 is +12 V, Pin 2 is ground and Pin 3 is spare. The float connector has 2 pins and the alternate box's temperature connector has 4, so no plug fits the wrong connector.

1. Unplug the adapter from the outlet and cut the plug off its cord.
2. Fit the half with **socket (female) contacts** to the adapter's cord, so that its live contacts are recessed and can't easily short against metal. The half with pins goes on the box's cable.
3. Don't trust the wire colours. Before joining the halves, plug the adapter in and check its connector with a meter: it should read about **+12 V on Pin 1**, with the black lead on Pin 2.

The adapter's cord must fit the connector's cable seal, so measure it before ordering. If you'd rather not cut the cord, end the box's cable in an in-line 2.1 mm DC socket instead. Most of those aren't waterproof.

**Wire list.** All wires are 22 AWG stranded. The colours are a suggestion: any colours work if both ends of each wire are labelled with its number. Put ferrules on wire ends that go into the screw terminals, then tug each one: a loose wire at socket terminal 1 or 9 silences the siren without any warning.

| Wire | From | To | Colour | Notes |
| :--- | :--- | :--- | :--- | :--- |
| W1 | Power connector, Pin 1 (+) | D1 anode | Red | Joined with a 2-way lever connector |
| W2 | D1 cathode (stripe) | S1 power switch, supply contact | Red | Joined with a 2-way lever connector. Either terminal |
| W3 | Power connector, Pin 2 (−) | Ground junction | Black | Or the cable's own wire, as for W1, W7 and W10 |
| W4 | S1 power switch, load contact | +12 V junction | Red | |
| W5 | LED1 power light, − | Ground junction | Black | |
| W6 | +12 V junction | S2 FLOAT ALARM switch, supply | Red | |
| W7 | +12 V junction | Sensor connector, Pin 1 | Red | |
| W8 | S2 FLOAT ALARM switch, load | K1 socket 9 (COM 1) | Orange | |
| W9 | K1 socket 1 (NC 1) | Siren + (red lead) | Orange | Or the siren's own lead |
| W10 | Sensor connector, Pin 2 | Connector A | Blue | Float loop |
| W11 | K1 socket 13 (coil −) | Connector B | Black | |
| W12 | Siren − (black lead) | Ground junction | Black | |
| W13 | Ground junction | K1 socket 12 (COM 2) | Black | |
| W14 | K1 socket 8 (NO 2) | S2 FLOAT ALARM switch, lamp | Orange | Lamp ground, switched by K1. Not to the ground junction |
| W15 | LED1 power light, + | +12 V junction | Red | On the load side of S1, so the light goes out with the power |
| W16 | Connector A | K1 socket 14 (coil +) | Blue | Float loop |
| W17 | Connector A | R1 and D3, the end with D3's stripe | Blue | Splash delay |
| W18 | R1 and D3, the other end | C1 + | Blue | Splash delay |
| W19 | C1 − (striped side of the can) | Connector B | Black | Splash delay |
| W20 | Connector B | Ground junction | Black | |

### Enclosure

The draft [3D-printed box](ENCLOSURE.md#primary-box) hangs under the Spike Solo controller on two aluminum brackets, and follows the shape of its underside. Its body is 200 mm wide, 90 mm deep and only 43 mm tall, and slopes 15.1° like the Solo. Two legs behind it reach back to the brackets, and leave an opening for your hand to reach the Solo's own on/off switch.

![Inside of the primary box, with the hood lifted and each part labelled](enclosure/primary/primary-inside.png)

* **Front, left to right:** LED1 power light, S2 FLOAT ALARM switch and the alarm, evenly spaced.
* **Left rear corner:** S1 power switch.
* **Back, beside the left leg:** the float cable and the 12 VDC cable. Each leaves through a cable gland and has its connector at the end.
* **Inside:** K1 and its socket lie on their side at the back right, between S2 and the alarm. C1 lies in a printed cradle at the right end. The junctions, D1's connectors, connector A, and R1 and D3 are on the left, and connector B is under the alarm.

[ENCLOSURE.md](ENCLOSURE.md) covers the files, hardware, brackets, printing, assembly and mounting. If you would rather not make the brackets, use an ordinary project box.

### Building in a Project Box

**Tools:** drill, step bit, soldering iron, multimeter, wire stripper, and crimpers for ferrules and push-on terminals.

**Holes.** Measure your own parts before drilling; sizes vary by maker.

| Part | Hole | Room needed inside |
| :--- | :---: | :--- |
| S1 (E-Switch RCA1913 rocker) | 19.2 × 13 mm, rectangular | Allow about 32 mm deep, with its terminals and wires (assumed) |
| LED1 (8 mm panel LED) | 8 mm | Allow about 28 mm deep, with its leads (assumed) |
| S2 (Daier ASW-07D-2) | 12.2 mm | Body 28.3 × 16 mm, about 27 mm deep with terminals, plus about 10 mm for the wires |
| Alarm (Auber FLBuz-12) | 16 mm | 45 mm deep, plus about 10 mm for the wires (assumed) |
| Two cable glands, for the float and 12 VDC cables (PG7) | 12.7 mm (1/2") each | About 10 mm for the nut, plus the cable |
| C1 (inside, no hole) | None | About 18 mm across and 36 mm long. Fix it down with a cable tie or tape |

**Layout:** put LED1, S2 and the alarm on the front, and S1 and the two cable glands on the bottom, so drips fall away from them. The connectors go at the ends of the cables. Keep S1 away from S2. The relay and socket together stand about 64 mm tall, so in a box about 70 mm deep, lay them on their side or keep them clear of the front panel parts.

1. Set every part in place, with the box closed as far as it will go, and check that nothing touches. Then mark and drill the holes. Remove the electronics before drilling.
2. Fix the socket to the box with screws through its mounting holes, or on a short piece of DIN rail, so the relay can't work loose.
3. Fit the panel parts, then wire the box from the [wire list](#panel-wiring). Leave enough slack to open it.
4. Label S1, S2, LED1 and the connectors.
5. Do checklist steps 1–6 with the box still open, then close it and do the rest.

### Float Switch Rating (Checked)

The float carries K1's coil current, about 75 mA at 12 VDC (0.9 VA), the whole time it is dry. For a second or two after it closes, it also carries up to about 0.12 A to charge the splash delay's capacitor: about 0.2 A (2.3 VA) in all. Both are well within the LVN-40's rating:

| Source | LVN-40 switch rating | Coil load as a share of it |
| :--- | :--- | :---: |
| LVN-40 Series data sheet (ordering table) | 50 VA | about 2%, or 5% while charging |
| Omega product page | 1 A at 60 or 120 Vac/Vdc | about 8%, or 20% while charging |

Neither document gives a separate maximum current for 12 VDC. Using the lower figure, 1 A, the coil alone draws less than a tenth of the rating, and the coil and capacitor together about a fifth.

* **Keep the flyback diode.** The ratings are for the switch itself and say nothing about inductive loads. A relay coil is inductive, and without a diode, the voltage spike each time the float opens would arc across the reed contacts and shorten their life. The user's guide also warns that contact life "varies with applications". Either fit D2 or choose a relay with a built-in diode, such as the MY2N-D2.
* **Don't confuse it with the older LV-40,** which is rated only 10 VA. Older documents may give that figure.

### Component Sizing Summary

* **12 V Power Budget:** 105 dB piezo siren (150–300 mA typ., 400–600 mA peak) + relay coil (\~75 mA) + splash delay while charging (\~120 mA at most) + power light and switch lamp (\~10–30 mA each) = \~855 mA if everything peaked together. Within a 1 A adapter's rating and the 1N5819's 1 A rating.
* **Input protection:** A UL-listed adapter has its own overload and short-circuit protection, so the box needs no fuse.

---

## 4. CONOPS

| State | FLOAT ALARM lamp (red), switch on | Siren, switch on | FLOAT ALARM off |
| :--- | :--- | :--- | :--- |
| Power off | OFF | OFF | Lamp and siren OFF |
| Probe connected, dry | **ON** | OFF | Lamp and siren OFF |
| High water (float lifted) | OFF | **ON** | Lamp and siren OFF |
| Probe unplugged, or cable broken | OFF | **ON** | Lamp and siren OFF |
| Cable shorted | ON | OFF (**not detected**) | Lamp and siren OFF |

The siren sounds, and the lamp goes out, about a second after the float lifts or the loop breaks. The red power light is lit whenever the power is on. A dark FLOAT ALARM lamp with no siren means the alarm is off. With it off the box shows nothing about the probe, so check it with FLOAT ALARM on. A shorted cable reads as dry, so the alarm will not sound; test the float before each brew day.

### What the Box Can't Detect

These faults make no sound:

* **Siren faults:** a dead siren, or a loose wire between the FLOAT ALARM switch, K1 and the siren (W8, W9, W12). The lamp still lights.
* **K1 stuck in,** or not fully seated in its socket.
* **The float stuck down,** for example by grain or dried sugar, or its contacts welded closed.
* **A shorted cable.**
* **Lost power:** a tripped GFCI, a failed adapter or a pulled plug. The power light and the FLOAT ALARM lamp both go dark, with no sound.
* **FLOAT ALARM left off.**

A lit FLOAT ALARM lamp shows only that the float loop is closed. **It doesn't show that the siren works; only lifting the float does.** If the power light and the lamp are both dark, you have no protection. The box also never switches off the pump or the heating element: it only sounds an alarm.

### Brew Day

**WARNING — BURNS:** mash wort at 145–160°F, its steam, and the metal tube and clamp can burn you within seconds. Wear heat-resistant gloves, and don't reach into the basket to touch the float.

1. With FLOAT ALARM off, plug in the probe and turn the power on, with the switch at the left rear corner. The power light comes on.
2. Turn FLOAT ALARM on. The switch lights red and the siren stays quiet. (If the siren sounds and the lamp stays dark, the probe isn't connected.)
3. Before the probe goes in the kettle, rinse and wipe the float and lift it by hand. It should move freely. Hold it up for a couple of seconds: the lamp goes out and the siren sounds. Lower it again: the siren stops and the lamp comes back on.
4. Wearing gloves, set the probe height as described in [Mechanical Layout](#2-mechanical-layout--key-dimensions).
5. Slide the tube down until the wort lifts the float, wait a couple of seconds, and check that the siren sounds. Then slide it back up to the height you set: the siren stops and the FLOAT ALARM lamp lights.
6. **Stirring the mash:** you can leave FLOAT ALARM on, since the splash delay ignores brief splashes. If stirring holds the float up for longer than the delay, the siren sounds until it drops. If you turn it off to stop that, turn it back on when you finish.
7. When the alarm sounds, turn FLOAT ALARM off to silence it. Turn off the heating element and the pump, then stir the mash for about a minute. Restart the pump, and check that the wort is draining and the element is covered before turning it back on. Then turn FLOAT ALARM back on.
8. When the mash is finished, turn FLOAT ALARM off, then unplug and remove the float probe before lifting the basket. Rinse and wipe the float so sugar can't dry on it. Then turn the power off.

**Forgetting to turn FLOAT ALARM back on,** after an alarm or for the next mash, is the main risk of this design. The power light stays lit either way, so look at the switch: a dark FLOAT ALARM lamp means no protection.

### False Alarms

The pump's return flow is not expected to splash the float. The only foreseeable source of splashing is the brewer stirring the mash. The [splash delay](#splash-delay) rides through brief splashes, so FLOAT ALARM can normally stay on. A float held up for longer than about a second still sounds the siren.

---

## 5. Complete Bill of Materials (BOM)

| Subsystem | Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :--- | :---: | :---: |
| Sensor | Omega LVN-40 (316 SS, 1/8" NPT male, 24" leads, 300°F) | ZOT Supply / DigiKey / Newark | 1 | \~\$114–\$122 |
| Sensor | Extension cable: 2-conductor, 22 AWG, \~6 ft, rated 105°C (221°F) or higher + adhesive-lined heat-shrink | DigiKey / Amazon | 1 | \~\$5–\$10 |
| Sensor | Optional: 10 kΩ, 1/4 W EOL resistor (inside the probe plug) | DigiKey / Mouser | 1 | \~\$0.10 |
| Fixture | Right-Angle Bosshead Clamp, stainless steel (fits 3/8"–1/2" rods). It hangs over the wort, and many cheap ones are painted zinc | hBARSCI / sciencekitstore | 1 | \~\$10–\$18 |
| Fixture | 316 SS Compression Fitting: 3/8" OD × 1/8" FNPT (SS-7) | Duva Sanitary / ESP Supply | 1 | \~\$14–\$32 |
| Fixture | Rim clamp with 3/8" rod mount (lab table clamp, stainless preferred) + food-grade silicone jaw pads | Lab supply / Zoro / Fisher Scientific | 1 | \~\$30–\$45 |
| Fixture | Horizontal rod: 3/8" OD × 6" 316 SS, solid | McMaster-Carr / Online Metals | 1 | \~\$5–\$10 |
| Fixture | 3/8" OD × 24" 316L SS seamless hollow tube | McMaster-Carr / Online Metals | 1 | \~\$12–\$20 |
| Fixture | 3/8" silicone hole plug/grommet + P-clamp strain relief | McMaster-Carr / Hardware | 1 | \~\$5–\$7 |
| Control Box | K1: 12 VDC double-pole relay, about 75 mA coil (e.g., Omron MY2N-D2-DC12, with built-in diode and LED). Omron has ended this model in Europe and names MY2N-D2-GS-R DC12 as its replacement. If you buy that one, check its coil polarity and current on the datasheet first | DigiKey / Mouser | 1 | \~\$15–\$25 |
| Control Box | Relay socket with screw terminals (e.g., Omron PYFZ-08 or PYF08A, terminals numbered like the relay pins; DIN-rail or screw mount) | DigiKey / Mouser | 1 | \~\$8–\$12 |
| Control Box | Lever connectors: 2× 5-way (e.g., Wago 221-415) for the +12 V and ground junctions, 2× 3-way (221-413) for the splash delay, 2× 2-way (221-412) for D1's leads | DigiKey / Amazon / Hardware | 6 | \~\$4–\$8 |
| Control Box | Hook-up wire, 22 AWG stranded, several colours + ferrules | DigiKey / Amazon | 1 lot | \~\$5–\$10 |
| Control Box | 12 VDC plug-in adapter: UL-listed, ≥ 1 A (e.g., Mean Well GST18U12-P1J, 12 V / 1.5 A, which plugs straight into a US outlet). Its own plug is cut off and replaced by the power connector | DigiKey / Mouser | 1 | \~\$12–\$20 |
| Control Box | [Power connector](#power-connector): 3-pin waterproof connector pair, both halves for cables, 2 A or more (e.g., [RS PRO](https://uk.rs-online.com/web/p/industrial-circular-connectors/1440628)). One half must fit the adapter's cord. Also one PG7 cable gland and about 1 ft of 2-conductor cable, 22 AWG or thicker, 3 to 6.5 mm across. Prices not checked | RS / Amazon / DigiKey | 1 | \~\$6–\$10 |
| Control Box | S1 Power Switch: sealed SPST rocker, on-off, no lamp, ≥ 12 VDC / 2 A, snap-in, 19.2 × 13 mm cutout (e.g., [E-Switch RCA1913F1ABLKBLKWHT3](https://www.e-switch.com/product/rca1913-series-sealed-power-rocker-switch/), listed as IP68 and 16 A at 30 VDC). Price not checked | DigiKey / Mouser | 1 | \~\$3–\$8 |
| Control Box | Push-on terminals for S1: insulated female, 0.187" (4.8 mm), for 22 AWG | DigiKey / Hardware | 2 | \~\$2–\$4 |
| Control Box | C1: 4700 µF, 25 V aluminum electrolytic capacitor, radial leads, rated 105°C. For the 3D-printed enclosure, no more than 18 mm across and about 36 mm long. Price not checked | DigiKey / Mouser | 1 | \~\$1–\$3 |
| Control Box | R1: 100 Ω, 3 W resistor, axial leads. Price not checked | DigiKey / Mouser | 1 | \~\$0.50–\$1 |
| Control Box | D3: 1N5819 Schottky diode, the same as D1 | DigiKey / Mouser | 1 | \~\$0.25 |
| Control Box | LED1 Power Light: red panel LED, 12 VDC with a built-in resistor, 8 mm hole, sealed (e.g., [APEM Q8P1CXXR12E](https://uk.rs-online.com/web/p/panel-mount-indicators/2873763), listed as IP67 and 20 mA). Price not checked | RS / DigiKey / Mouser | 1 | \~\$5–\$12 |
| Control Box | S2 FLOAT ALARM switch: SPST lighted toggle, on-off, red 12 V lamp (3 terminals: supply, load, lamp ground), ≥ 12 VDC / 2 A (e.g., Daier ASW-07D-2, red, sold in packs of two, so you will have a spare). It is rated only IP40 and comes without a sealing boot. If you add one, choose a clear one that lets the lamp show. Price not checked | Daier / Tayda | 1 pack of 2 | \~\$5–\$10 |
| Control Box | Push-on terminals for S2: insulated female, 1/4" (6.3 × 0.8 mm), for 22 AWG | DigiKey / Hardware | 3 | \~\$2–\$4 |
| Control Box | D1: 1N5819 Schottky diode (reverse-polarity protection) | DigiKey / Mouser | 1 | \~\$0.25 |
| Control Box | D2: 1N4001 diode (flyback; not needed if K1 has one built in) | DigiKey / Mouser | 1 | \~\$0.10 |
| Control Box | 12 VDC alarm, panel mount. For the [3D-printed enclosure](ENCLOSURE.md): Auber FLBuz-12 flashing buzzer (16 mm hole, 85 dB at 10 cm), which the author has used before and found loud enough. For a noisier brewery, a 95–105 dB piezo siren | Auber Instruments / DigiKey / Mouser | 1 | \~\$7–\$15 |
| Control Box | IP65 Polycarbonate/ABS Project Box (\~200×120×75 mm), or the draft [3D-printed enclosure](ENCLOSURE.md) that hangs under the Spike Solo controller (its [brackets, inserts and screws](ENCLOSURE.md#hardware) are listed separately) | DigiKey / Amazon | 1 | \~\$12–\$20 |
| Control Box | Float connector: 2-pin waterproof connector pair, both halves for cables (e.g., an [RS PRO in-line pair](https://uk.rs-online.com/web/p/industrial-circular-connectors/1440629), which is the 4-pin version; choose 2-pin). Also one PG7 cable gland and about 1 ft of 2-conductor cable, 3 to 6.5 mm thick. Prices not checked | Amazon / DigiKey | 1 | \~\$6–\$10 |

**Estimated Totals (excl. shipping/taxes):** Sensor + Rim Fixture \~\$195–\$264 | Control Box \~\$94–\$173 | **Complete Build: \~\$289–\$437**. The [alternate design](ALTERNATE.md#parts-to-change) costs more, for its temperature parts.

---

## 6. Assembly & Verification Checklist

Do steps 1–6 with the box open. Unplug the adapter before changing any wiring.

1. **Probe Multimeter Check:** Before plugging into the control box, measure across the probe plug: `~0 Ω` with the float down, and `OL` (open) with it lifted, or `~10.0 kΩ` if you fitted the optional resistor. Anything but `~0 Ω` with the float **down** means a broken wire, a bad splice or a float fitted upside down. If you fitted the resistor, `OL` with the float **lifted** means a broken wire or a badly soldered resistor.
2. **DC Power Input:** Before joining the [power connector](#power-connector), check that the adapter's half reads about +12 V on Pin 1, measured from Pin 2. Join it. With S1 on and the probe unplugged, verify about 11.6 V between +12 V and DC GND. The power light is on. Turn S1 off: it goes dark. If it stays lit, W15 is on the supply side of S1. If it never lights, its leads may be swapped, or the adapter's wires may be.
3. **Coil Polarity (before the probe is ever plugged in):** With the adapter unplugged and the relay out of its socket, use the meter's continuity beep to check that float connector Pin 2 connects to socket terminal 14, and that terminal 13 connects to DC GND. If you fitted D2 yourself, check that its stripe is at 14. Check that D3's stripe end goes to connector A, and that C1's striped (−) lead goes to connector B. Then plug the relay in.
4. **Relay & Lamp:** With FLOAT ALARM off, plug in the float probe: the relay clicks in, and the switch's lamp stays dark. Turn FLOAT ALARM on: its lamp lights red and the siren stays quiet. Turn it off again.
5. **High-Water Alarm (repeat before each brew day):** With FLOAT ALARM on, dip the float in 145–160°F water. The siren sounds about a second after the float lifts, and the lamp goes out. Lower the water and the siren stops.
6. **Splash Delay:** Leave the float down for at least 5 seconds, then lift the float and time how long the siren takes to sound: expect about 1 to 2 seconds. Then lift it for just an instant: the siren should stay quiet. If there is no delay, check W17 to W19 and D3's direction. If it's too short, fit a bigger capacitor. If the siren hasn't sounded within 3 seconds, turn the box off and find the fault.
7. **FLOAT ALARM Switch:** Lift the float, wait for the siren, then turn FLOAT ALARM off. The siren stops and the lamp stays dark. Turn it back on and lower the float: the siren stays quiet and the lamp lights.
8. **Unplugged Alarm:** With FLOAT ALARM on, unplug the float probe. After about a second, the siren sounds and the FLOAT ALARM lamp goes out.
9. **Loudness:** With the pump running, and the fan if you use one, sound the alarm and listen from everywhere you might be during the mash, with doors closed as usual. If you can't hear it easily, fit a louder siren.

---

## 7. Open Questions

### 1. Run the Box from 5 V Instead of 12 V?

**Idea:** power the box from 5 V instead of 12 V. **Not decided.** Everything else in this document still assumes 12 V.

**What 5 V would change:**

* **Power input:** a UL-listed USB-C phone charger and a USB-C power socket, at the end of the cable or on the box, would replace the 12 V adapter and its connector. A USB-C plug can't go in backwards, so the reverse-polarity diode goes too. That matters at 5 V, where its 0.4 V drop would be 8% of the supply. The socket must have 5.1 kΩ resistors on its CC pins, or a USB-C charger won't supply any power. Use a wall charger, not a power bank, since many power banks switch off at light loads.
* **Relay:** K1 becomes a 5 VDC relay. Its coil draws roughly twice the current for the same power, about 150–180 mA through the float switch, which is still well within the LVN-40's 1 A rating. The power light and the switch lamp become 5 V types, and the splash delay's parts would change. The alternate design's temperature meter needs at least 9 V, so it would have to be replaced or fed by a step-up converter.
* **Siren:** a 5 V siren is needed, and most are quieter than the 12 V siren. This is the deciding factor.

**Siren loudness:** the best 5 V candidate found so far is the Kingstate KPSM5501-5V (panel mount, IP67, about 85 mA). Distributors list it at 100 dB, but at an unknown distance. Ratings are measured at 10 cm, 30 cm or 1 m, so they don't compare directly. Estimated sound levels, assuming about 6 dB less for each doubling of distance:

| Siren | Rated | At 1 m | At 4 m | At 8 m |
| :--- | :---: | :---: | :---: | :---: |
| Typical 12 V siren | 105 dB at 30 cm | \~95 dB | \~83 dB | \~77 dB |
| Auber FLBuz-12 (the suggested 12 V alarm) | 85 dB at 10 cm | \~65 dB | \~53 dB | \~47 dB |
| Kingstate KPSM5501-5V, if rated at 30 cm | 100 dB at 30 cm | \~90 dB | \~78 dB | \~72 dB |
| Kingstate KPSM5501-5V, if rated at 10 cm | 100 dB at 10 cm | \~80 dB | \~68 dB | \~62 dB |

**How loud is loud enough:** a warning alarm should be about **15 dB louder than the background noise where the brewer will be**, not next to the kettle. Walls and closed doors cut another 20–40 dB. No published noise figure was found for Spike Brewing's pump or for March pumps. Small magnetic-drive brewing pumps are estimated at roughly 50–65 dBA at 1 m, and a vent hood or exhaust fan (about 60–70 dBA) is often louder.

**To decide:**

1. With the pump running, and the fan on if one is used, measure the sound level with a phone sound-meter app (for example, NIOSH SLM). Take one reading about 1 m from the pump, and one wherever the brewer usually is during the mash.
2. Add 15 dB to the second reading. That is the level the siren must reach there.
3. Confirm the KPSM5501-5V's measurement distance from the manufacturer's datasheet, and compare it with the table above.
4. If a 5 V siren clears the margin, switch to 5 V. Otherwise, stay at 12 V.

### 2. Fit Under the Spike Solo Controller

The Solo's underside has been measured, and the draft [3D-printed enclosure](ENCLOSURE.md) now follows it. The [drawing](enclosure/solo-mounting.drawio) has the dimensions. They were taken by hand on one controller, so check yours.

**Still to check:**

* **Shape:** print `outline-gauge`, `mount-gauge` and `angle-gauge` and hold them against the Solo. Then print [the gauges for your box](ENCLOSURE.md#gauges-for-your-box).
* **Space below the controller as mounted.** The primary box reaches about 68 mm, and the alternate box about 97 mm, below the Solo's lower front edge, and the cables hang under it.
* **Reach to the Solo's own on/off switch,** through the opening between the legs. Try it with the [paper model](enclosure/primary/primary-paper-model.pdf) of the primary box. The alternate box reaches 29 mm lower.
* **Space behind the box.** Its flanges line up with the rear face of the Solo's plastic mount. The brackets and the mounting plate sit behind it. No screw heads stick out there.
* **Temperature of the underside** after an hour of heating. Under about 50°C (122°F) is fine. If it is hotter, use a thicker gap instead of adhesive.
* **Mounting bolts:** the plate bolts must be longer by the bracket's thickness, 1/8".

If anything differs, change the settings at the top of `tools/enclosure/make_enclosure.py` and `tools/diagrams/make_solo_drawing.py`, then regenerate both.
