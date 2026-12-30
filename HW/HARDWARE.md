# Hardware Design, Wiring & Bill of Materials

**Design version:** 3.0

**Status:** Primary design. Nothing has been built or tested yet. An optional microcontroller version of the control box is described in [ARDUINO_UPGRADE.md](ARDUINO_UPGRADE.md).

| Parameter | Specification |
| :--- | :--- |
| **Sensor** | Omega LVN-40 (316 SS, 1/8" NPT male, 300°F, SPST) |
| **Mount Type** | Rim-Clamp Bosshead Fixture (all-metal) |
| **Controller** | 12 VDC relay, held in by the float loop. No PCB, no microcontroller, no firmware. |
| **Temperature Readout** | PT100 probe and an off-the-shelf panel meter, °F or °C. Separate from the alarm |
| **Power Input** | 12 VDC plug-in adapter (UL-listed, ≥ 1 A, 2.1 mm center-positive plug) |
| **Operating Temp** | 145°F – 160°F (63–71°C) |

---

## 1. Goals & Key Design Decisions

### Goals

* **No PCB and no microcontroller.** Most homebrewers have no experience building circuit boards or loading firmware. Everything in the control box is wired point to point on screw terminals and switch lugs, with only a few loose parts.
* **Sound an alarm when the float sensor is lifted by the wort.**
* **Let the user enable and disable the alarm.** A plain on/off switch is enough: automatic re-arming is not required.
* **Show that the probe is properly connected.** The lighted ARM switch does this: it is lit only while the alarm is armed and the probe is plugged in and dry.
* **Ride through a splash.** A capacitor holds the relay in for about a second after the float lifts, so a brief splash doesn't sound the siren (see [Splash delay](#splash-delay)).
* **Show a temperature.** A ready-made panel meter reads a PT100 probe, which can go wherever the brewer likes. It has nothing to do with the alarm.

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

### 10 kΩ End-of-Line (EOL) Resistor: Fit It Anyway

The relay design doesn't need the 10 kΩ EOL resistor inside the probe plug, but it is harmless: with high water it passes only about 1 mA, far too little to hold the relay in. Fit it anyway. The [Arduino upgrade](ARDUINO_UPGRADE.md) needs it to tell an unplugged probe from high water, so a probe built with it works with either control box.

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
* **Probe plug:** Inside the probe plug, solder the 10 kΩ EOL resistor across Pin 1 and Pin 2, in parallel with the float switch.
* **Drip loop:** Let the cable hang lower than the bottom of the control box so condensation drips off before it reaches the box.
* **Basket size:** Per Spike, the Solo basket is 12.0" deep (10 gal), 14.4" (15 gal) or 16.4" (20 gal) below its collar, so a 24" tube reaches the wort in all three.
* **Remove the probe before lifting the basket, and for the boil:** The sensor is rated to 300°F, but its wires have PVC insulation that may not be. Use it for the mash and sparge only.

---

## 3. Control Box Wiring

K1 is a double-pole relay. The first pole switches the siren; the second grounds the ARM switch's lamp, so the lamp's current does not pass through the float switch.

### Wiring Diagram

![Relay control box wiring diagram](relay-wiring.png)

This diagram shows how the circuit works. To wire the box, use the [panel wiring diagram](#panel-wiring) below, which gives the relay socket's terminal numbers and a numbered wire list.

To edit the diagram, open [relay-wiring.drawio](relay-wiring.drawio) in draw.io, then re-export it as `relay-wiring.png`, or change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it.

**Supporting details**

* **DC input:** The 12 VDC adapter plugs into a panel-mount 2.1 mm DC jack. The jack's center (+) contact goes to the anode of D1, a **1N5819** Schottky diode. D1's cathode (striped end) goes to the supply terminal of S1, the power switch, and S1's load terminal is the box's **+12 V**. The jack's sleeve (−) contact is DC GND. There is no 120 VAC inside the box.
* **D1 reverse-polarity diode:** Without it, a center-negative adapter would push current forward through D2 and the float switch with nothing but the adapter to limit it, which could weld the float's reed contacts. It drops about 0.4 V, so the box runs at about 11.6 V. It comes before S1 so that a reversed adapter can't put reverse voltage on the meter, the capacitor or the ARM lamp.
* **S1 power switch:** a sealed rocker with no lamp, at the left rear corner of the box, away from the ARM switch. That way nobody turns the box off by mistake while reaching to silence an alarm.
* **Temperature meter:** an Auber SYL-1612B on the front, lit whenever the power is on, so there is no separate power light. See [Temperature meter](#temperature-meter).
* **K1 relay:** a 12 VDC double-pole relay in a socket with screw terminals, so no soldering to a board is needed. The diagram shows it held in, as it is while the probe is dry.
* **Float loop:** +12 V runs to sensor connector Pin 1, through the float, and back on Pin 2 to the + end of K1's coil. The coil's − end goes to DC GND.
* **C1, R1 and D3:** the [splash delay](#splash-delay), across the relay coil.
* **D2 flyback diode:** across the relay coil, cathode to the + side. When the float opens, the coil's stored energy would otherwise arc across the float's reed contacts and wear them out. Not needed if K1 has a diode built in.
* **S2 ARM switch:** in series with the siren. OFF disables the alarm. It is a lighted toggle, used with its red lamp only. The suggested switch, a [Daier 16 mm RGB toggle](https://www.daierswitches.com/products/16mm-spst-on-off-12v-rgb-6-pin-pre-wired-led-toggle-switch), has six leads: two for the switch contacts, one LED + shared by all three colors, and one − for each color. **Cap the green and blue leads separately. Don't ground them:** each color lights when its lead is grounded. The lamp gets its supply from the switch's own load side: its LED + shares socket terminal 9 with the load wire. Its red lead goes to K1's NO 2 contact, whose COM 2 is grounded. So the lamp is lit only while ARM is on **and** the relay is held in: armed, probe plugged in and dry. When the float lifts or the probe is unplugged, the lamp goes out and the siren sounds, about a second later. Lead colors vary, so [identify the leads](#switch-leads) before wiring.

### Splash Delay

A 4700 µF capacitor, C1, sits across K1's coil. When the float opens, C1 feeds the coil for about a second, so K1 stays in through a brief splash. If the float stays up, K1 then releases and the siren sounds.

* **R1 (100 Ω, 3 W)** limits the current that charges C1 through the float switch to about 0.12 A. With the coil, the float carries about 0.2 A at first, falling to 75 mA within a couple of seconds.
* **D3 (1N5819)** sits side by side with R1, its stripe toward K1's terminal 14. It lets C1 feed the coil at full strength.
* **How long:** by calculation, about 0.8 to 1.7 s, depending on the voltage at which your relay lets go. **This hasn't been tested.** Try it on a breadboard with your own relay, and time it in the [checklist](#6-assembly--verification-checklist). A bigger capacitor gives a longer delay, in proportion.
* **C1 has a polarity.** Its − side has a stripe down the can. **Fitted backwards it can burst,** so check it before turning the power on.
* **If a part of the delay fails,** the alarm still works, usually with no delay. R1 is rated 3 W so that it can take a shorted C1, which would make it run hot at about 1.3 W.

The delay applies to every alarm, including an unplugged probe.

### Temperature Meter

The meter is an [Auber SYL-1612B](https://www.auberins.com/index.php?main_page=product_info&products_id=83), **12 V model**. It is sold as a temperature controller, but nothing is wired to its outputs, so here it only shows the temperature. It never affects the alarm. Details are from [its manual](https://www.auberins.com/images/Manual/SYL-1612B%20instruction%201.0.pdf), version 2.9.

| Meter terminal | Connects to |
| :--- | :--- |
| 1 | +12 V (the 12 V model takes 9 to 15 V) |
| 2 | Ground |
| 6 and 7 | The PT100's two matching wires, usually red, either way round |
| 8 | The PT100's single wire, usually white |
| 3, 4, 5, 9 and 10 | Not used. Leave them empty |

**Which wires match:** measure the probe with a meter. The matching pair read close to 0 Ω together. Either of them to the single wire reads about 108 Ω at room temperature.

**Set it up once, before first use.** It leaves the factory set for a thermocouple, so it shows an error (`EEEE`) or a wrong temperature with a PT100 until you change it. Press SET, enter the code, and press SET again:

| Code | Setting | Set to | Why |
| :--- | :--- | :--- | :--- |
| 0089 | `inty` | `P10.0` | PT100, in tenths of a degree, up to 999.9°F |
| 0089 | `outy` | 0 | Turns off the control output |
| 0089 | `CorF` | 1 for °F, 0 for °C | Units |
| 0089 | `PSb` | 0 | Offset, to correct your probe. See the [checklist](#6-assembly--verification-checklist) |
| 0001 | `AH1` and `AL1` | The same number | Turns off its alarm 1 |
| 0001 | `AH2` and `AL2` | The same number | Turns off its alarm 2 |

If the display blinks and shows another number, someone pressed an arrow key: that is the controller's target temperature, which does nothing here. The real temperature comes back after a few seconds.

### Panel Wiring

The panel wiring diagram shows every wire in the box, with the relay socket's real terminal numbers. Each wire has a number (W1–W24) that matches the wire list below.

![Relay control box panel wiring](relay-harness.png)

To edit the diagram, open [relay-harness.drawio](relay-harness.drawio) in draw.io, then re-export it as `relay-harness.png`, or change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it.

**Relay socket terminals.** The screw socket's terminals carry the same numbers as the relay's pins. Omron's MY data sheet shows them, from the top of the socket, as 4 1 / 8 5 / 12 9 / 14 13:

| Terminal | Pole 1 | Terminal | Pole 2 |
| :--- | :--- | :--- | :--- |
| 9 | COM 1: from the ARM switch | 12 | COM 2: ground |
| 1 | NC 1: to the siren | 4 | NC 2: not used |
| 5 | NO 1: not used | 8 | NO 2: to the ARM switch's red LED lead |
| 14 | **Coil +**: from the float loop, through connector A | 13 | **Coil −**: to ground, through connector B |

* **Coil polarity matters.** The MY2N-D2 has a diode and an LED across its coil, so terminal 14 must be + and 13 must be −. **Wired the other way round, that diode is a short circuit** from +12 V to ground through the float switch. It could weld the float's contacts closed, which ruins the sensor and leaves it always reading dry. A separate D2 fitted backwards does the same. Do [checklist step 3](#6-assembly--verification-checklist) before plugging in the probe for the first time.
* **Don't buy the similar MY2N1-D2:** its coil polarity is the opposite way round.
* **D2** is needed only with a relay that has no built-in diode. Fit it across 14 and 13, stripe to 14.

**Junctions.** The box has no circuit board, so the +12 V and ground wires meet in two 5-way lever connectors, for example Wago 221-415. D1 sits between the jack and S1: one 2-way lever connector (Wago 221-412) joins its anode lead to W1, and another joins its striped cathode lead to W2. Two 3-way lever connectors (Wago 221-413) join the splash delay to the relay coil: **A** for the coil's + side and **B** for its − side. The DC jack has solder lugs, and so do many float connectors and some sirens. The suggested ARM switch comes with leads about 158 mm long. Extend any that don't reach, with solder and heat-shrink. The suggested power switch has 0.187" (4.8 mm) tabs: use insulated push-on terminals.

**R1 and D3.** Lay them side by side, twist their leads together at each end, and solder a wire to each end. The end with D3's stripe gets W18, and the other end gets W19. Cover the bare metal with heat-shrink. Solder W19 and W20 to C1's leads and cover those too.

<a id="switch-leads"></a>**ARM switch leads.** Identify them with a meter and the 12 V adapter before wiring, because makers' diagrams can be wrong:

1. The two contact leads read about 0 Ω together with the lever ON, and open with it OFF. Either one can be the supply.
2. Put +12 V on the LED + lead, then touch the red lead to ground through a 1 kΩ resistor. It should light red, perhaps dimly. The LED is listed for 12–24 V, so it shouldn't need a resistor in the finished box.
3. Check that the LED + lead isn't joined to either contact inside the switch. If it is joined to one, use that contact as the load and leave out W16.
4. Cap the green and blue leads separately.

**DC jack lugs.** The Switchcraft 721A has three: center pin (+, W1), sleeve (−, W3) and sleeve shunt (not used). The shunt disconnects when a plug goes in, so W3 on that lug leaves the box dead. Check with a meter and the plug inserted: the sleeve lug connects to the outside of the plug.

**Wire list.** All wires are 22 AWG stranded. The colours are a suggestion: any colours work if both ends of each wire are labelled with its number. Put ferrules on wire ends that go into the screw terminals, then tug each one: a loose wire at socket terminal 1 or 9 silences the siren without any warning.

| Wire | From | To | Colour | Notes |
| :--- | :--- | :--- | :--- | :--- |
| W1 | DC jack, centre (+) | D1 anode | Red | Joined with a 2-way lever connector |
| W2 | D1 cathode (stripe) | S1 power switch, supply contact | Red | Joined with a 2-way lever connector. Either terminal |
| W3 | DC jack, sleeve (−) | Ground junction | Black | |
| W4 | S1 power switch, load contact | +12 V junction | Red | |
| W5 | Temperature meter, terminal 2 (−) | Ground junction | Black | |
| W6 | +12 V junction | S2 ARM switch, supply contact | Red | Either contact lead |
| W7 | +12 V junction | Sensor connector, Pin 1 | Red | |
| W8 | S2 ARM switch, load contact | K1 socket 9 (COM 1) | Orange | Shares the terminal with W16 |
| W9 | K1 socket 1 (NC 1) | Siren + (red lead) | Orange | Or the siren's own lead |
| W10 | Sensor connector, Pin 2 | Connector A | Blue | Float loop |
| W11 | K1 socket 13 (coil −) | Connector B | Black | |
| W12 | Siren − (black lead) | Ground junction | Black | |
| W13 | Ground junction | K1 socket 12 (COM 2) | Black | |
| W14 | K1 socket 8 (NO 2) | S2 ARM switch, red LED lead (−) | Orange | Lamp ground, switched by K1. Not to the ground junction |
| W15 | Temperature meter, terminal 1 (+) | +12 V junction | Red | On the load side of S1, so the display goes out with the power |
| W16 | S2 ARM switch, LED + | K1 socket 9 (COM 1) | Orange | Shares the terminal with W8: use a twin ferrule |
| W17 | Connector A | K1 socket 14 (coil +) | Blue | Float loop |
| W18 | Connector A | R1 and D3, the end with D3's stripe | Blue | Splash delay |
| W19 | R1 and D3, the other end | C1 + | Blue | Splash delay |
| W20 | C1 − (striped side of the can) | Connector B | Black | Splash delay |
| W21 | Connector B | Ground junction | Black | |
| W22 | Temperature connector, Pin 1 | Meter, terminal 6 | Red | One of the PT100's matching pair |
| W23 | Temperature connector, Pin 2 | Meter, terminal 7 | Red | The other wire of the pair |
| W24 | Temperature connector, Pin 3 | Meter, terminal 8 | White | The PT100's single wire |

### Enclosure

The draft [3D-printed relay box](ENCLOSURE.md#relay-box) hangs under the Spike Solo controller on two aluminum brackets, and follows the shape of its underside. Its body is 200 mm wide, 90 mm deep and 72 mm tall, and slopes 15.1° like the Solo. Two legs behind it reach back to the brackets, and leave an opening for your hand to reach the Solo's own on/off switch.

![Inside of the relay box, with the hood lifted and each part labelled](enclosure/relay/relay-inside.png)

* **Front, left to right:** S2 ARM switch, the alarm and the temperature meter, evenly spaced and halfway up.
* **Left rear corner:** S1 power switch.
* **Back, beside the left leg:** the float and temperature cables, which leave through cable glands, with the 12 VDC jack between them and lower. Their connectors are at the ends of the cables.
* **Inside:** K1 and its socket lie on their side at the back right, under the meter. C1 stands in a printed cup at the right, with R1 and D3 beside the relay. The junctions, D1's connectors and connectors A and B are on the left.

[ENCLOSURE.md](ENCLOSURE.md) covers the files, hardware, brackets, printing, assembly and mounting. If you would rather not make the brackets, use an ordinary project box.

### Building in a Project Box

**Tools:** drill, step bit, soldering iron, multimeter, wire stripper, and a crimper for ferrules.

**Holes.** Measure your own parts before drilling; sizes vary by maker.

| Part | Hole | Room needed inside |
| :--- | :---: | :--- |
| S1 (E-Switch RCA1913 rocker) | 19.2 × 13 mm, rectangular | Allow about 32 mm deep, with its terminals and wires (assumed) |
| Temperature meter (Auber SYL-1612B) | 45 × 22 mm, rectangular | 75 mm deep, plus about 10 mm for the wires (assumed) |
| S2 (Daier 16 mm RGB toggle) | 16 mm | Body 16 mm across, 29.7 mm (1.17") deep including the nut, plus about 10 mm for the leads |
| Alarm (Auber FLBuz-12) | 16 mm | 45 mm deep |
| DC jack (Switchcraft 721A) | 8 mm | About 16 mm deep, plus the wires |
| Two cable glands, for the float and temperature cables (PG7) | 12.7 mm (1/2") each | About 10 mm for the nut, plus the cable |
| C1 (inside, no hole) | None | About 18 mm across and 36 mm long. Fix it down with a cable tie or tape |

**Layout:** put S2, the alarm and the meter on the front, and S1, the jack and the two cable glands on the bottom, so drips fall away from them. The connectors go at the ends of their cables. Keep S1 away from S2. The relay and socket together stand about 64 mm tall, so lay them on their side or keep them clear of the front panel parts. The meter needs a box at least 90 mm deep behind the front panel.

1. Set every part in place, with the box closed as far as it will go, and check that nothing touches. Then mark and drill the holes. Remove the electronics before drilling.
2. Fix the socket to the box with screws through its mounting holes, or on a short piece of DIN rail, so the relay can't work loose.
3. Fit the panel parts, then wire the box from the [wire list](#panel-wiring). Leave enough slack to open it.
4. Label S1, S2, the meter and the connectors.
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

* **12 V Power Budget:** 105 dB piezo siren (150–300 mA typ., 400–600 mA peak) + temperature meter (under 2 W, \~170 mA at most) + relay coil (\~75 mA) + splash delay while charging (\~120 mA at most) + ARM lamp (\~10–30 mA) = \~1 A if everything peaked together. That can't happen, because the siren sounds only while the relay is out, when the coil, the charging current and the ARM lamp are off. The real worst case is the siren and the meter, \~770 mA. Within a 1 A adapter's rating and the 1N5819's 1 A rating.
* **Input protection:** A UL-listed adapter has its own overload and short-circuit protection, so the box needs no fuse.

---

## 4. CONOPS

| State | ARM lamp (red), ARM on | Siren, ARM on | ARM off |
| :--- | :--- | :--- | :--- |
| Power off | OFF | OFF | Lamp and siren OFF |
| Probe connected, dry | **ON** | OFF | Lamp and siren OFF |
| High water (float lifted) | OFF | **ON** | Lamp and siren OFF |
| Probe unplugged, or cable broken | OFF | **ON** | Lamp and siren OFF |
| Cable shorted | ON | OFF (**not detected**) | Lamp and siren OFF |

The siren sounds, and the lamp goes out, about a second after the float lifts or the loop breaks. The temperature display is lit whenever the power is on. A dark ARM lamp with no siren means ARM is off. With ARM off the box shows nothing about the probe, so check it with ARM on. A shorted cable reads as dry, so the alarm will not sound; test the float before each brew day.

### What the Box Can't Detect

These faults make no sound:

* **Siren faults:** a dead siren, or a loose wire between the ARM switch, K1 and the siren (W8, W9, W12). The ARM lamp still lights.
* **K1 stuck in,** or not fully seated in its socket.
* **The float stuck down,** for example by grain or dried sugar, or its contacts welded closed.
* **A shorted cable.**
* **Lost power:** a tripped GFCI, a failed adapter or a pulled plug. The temperature display and ARM lamp both go dark, with no sound.
* **ARM left off.**

A lit ARM lamp shows only that the float loop is closed. **It doesn't show that the siren works; only lifting the float does.** If the display and the lamp are both dark, you have no protection. The box also never switches off the pump or the heating element: it only sounds an alarm.

### Brew Day

**WARNING — BURNS:** mash wort at 145–160°F, its steam, and the metal tube and clamp can burn you within seconds. Wear heat-resistant gloves, and don't reach into the basket to touch the float.

1. With ARM off, plug in the probe and turn the power on, with the switch at the left rear corner. The temperature display comes on.
2. Turn ARM on. The ARM switch lights red and the siren stays quiet. (If the siren sounds and the lamp stays dark, the probe isn't connected.)
3. Before the probe goes in the kettle, rinse and wipe the float and lift it by hand. It should move freely. Hold it up for a couple of seconds: the lamp goes out and the siren sounds. Lower it again: the siren stops and the lamp comes back on.
4. Wearing gloves, set the probe height as described in [Mechanical Layout](#2-mechanical-layout--key-dimensions).
5. Slide the tube down until the wort lifts the float, wait a couple of seconds, and check that the siren sounds. Then slide it back up to the height you set: the siren stops and the ARM lamp lights.
6. **Stirring the mash:** you can leave ARM on, since the splash delay ignores brief splashes. If stirring holds the float up for longer than the delay, the siren sounds until it drops. If you turn ARM off to stop that, turn it back on when you finish.
7. When the alarm sounds, turn ARM off to silence it. Turn off the heating element and the pump, then stir the mash for about a minute. Restart the pump, and check that the wort is draining and the element is covered before turning it back on. Then turn ARM back on.
8. When the mash is finished, turn ARM off, then the power, and unplug and remove the probe before lifting the basket. Rinse and wipe the float so sugar can't dry on it.

**Forgetting to re-arm** after an alarm is the main risk of this design. The red ARM lamp, and a label such as "ALARM OFF = NO PROTECTION", make the off state hard to miss: a dark lamp means no protection.

### False Alarms

The pump's return flow is not expected to splash the float. The only foreseeable source of splashing is the brewer stirring the mash. The [splash delay](#splash-delay) rides through brief splashes, so ARM can normally stay on. A float held up for longer than about a second still sounds the siren. The [Arduino upgrade](ARDUINO_UPGRADE.md) has a similar 1–2 s delay, set in its firmware.

---

## 5. Complete Bill of Materials (BOM)

| Subsystem | Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :--- | :---: | :---: |
| Sensor | Omega LVN-40 (316 SS, 1/8" NPT male, 24" leads, 300°F) | ZOT Supply / DigiKey / Newark | 1 | \~\$114–\$122 |
| Sensor | Extension cable: 2-conductor, 22 AWG, \~6 ft, rated 105°C (221°F) or higher + adhesive-lined heat-shrink | DigiKey / Amazon | 1 | \~\$5–\$10 |
| Sensor | 10 kΩ, 1/4 W EOL resistor (inside the probe plug) | DigiKey / Mouser | 1 | \~\$0.10 |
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
| Control Box | 12 VDC plug-in adapter: UL-listed, ≥ 1 A, 2.1 × 5.5 mm center-positive plug (e.g., Mean Well GST18U12-P1J, 12 V / 1.5 A, which plugs straight into a US outlet) | DigiKey / Mouser | 1 | \~\$12–\$20 |
| Control Box | Panel-mount 2.1 mm DC power jack (e.g., Switchcraft 721A, solder lugs, 8 mm hole; must match the adapter's 2.1 mm plug) | DigiKey / Mouser | 1 | \~\$3–\$5 |
| Control Box | S1 Power Switch: sealed SPST rocker, on-off, no lamp, ≥ 12 VDC / 2 A, snap-in, 19.2 × 13 mm cutout (e.g., [E-Switch RCA1913F1ABLKBLKWHT3](https://www.e-switch.com/product/rca1913-series-sealed-power-rocker-switch/), listed as IP68 and 16 A at 30 VDC). Price not checked | DigiKey / Mouser | 1 | \~\$3–\$8 |
| Control Box | Push-on terminals for S1: insulated female, 0.187" (4.8 mm), for 22 AWG | DigiKey / Hardware | 2 | \~\$2–\$4 |
| Control Box | C1: 4700 µF, 25 V aluminum electrolytic capacitor, radial leads, rated 105°C. For the 3D-printed enclosure, no more than 18 mm across and about 36 mm long. Price not checked | DigiKey / Mouser | 1 | \~\$1–\$3 |
| Control Box | R1: 100 Ω, 3 W resistor, axial leads. Price not checked | DigiKey / Mouser | 1 | \~\$0.50–\$1 |
| Control Box | D3: 1N5819 Schottky diode, the same as D1 | DigiKey / Mouser | 1 | \~\$0.25 |
| Temperature | Panel meter: [Auber SYL-1612B](https://www.auberins.com/index.php?main_page=product_info&products_id=83), **12 V model**. A 1/32 DIN controller used only as a display; see [Temperature meter](#temperature-meter) for its settings | Auber Instruments | 1 | \~\$42 |
| Temperature | PT100 RTD probe, 3-wire, Class B or better, 316 SS sheath, PTFE leads, fitting to suit where it's used | Auber / Amazon / DigiKey | 1 | \~\$15–\$40 |
| Temperature | 4-pin waterproof connector pair, both halves for cables (e.g., [RS PRO](https://uk.rs-online.com/web/p/industrial-circular-connectors/1440629)); pin 4 is spare. Wired the same as the Arduino box's, so the probe fits either. Also one PG7 cable gland and about 1 ft of 3- or 4-conductor cable, 3 to 6.5 mm thick. Prices not checked | Amazon / DigiKey | 1 | \~\$5–\$8 |
| Control Box | S2 ARM Switch: SPST lighted toggle, on-off, 12 V LED with a separate + lead, ≥ 12 VDC / 2 A (e.g., [Daier 16 mm RGB toggle](https://www.daierswitches.com/products/16mm-spst-on-off-12v-rgb-6-pin-pre-wired-led-toggle-switch), 6 leads, pre-wired, listed as 20 A and IP67). Only its red LED is used. For the Arduino box, its lamp must draw ≤ 100 mA. Price not checked; it may be sold in packs | Daier / Motorobit | 1 | \~\$5–\$10 |
| Control Box | D1: 1N5819 Schottky diode (reverse-polarity protection) | DigiKey / Mouser | 1 | \~\$0.25 |
| Control Box | D2: 1N4001 diode (flyback; not needed if K1 has one built in) | DigiKey / Mouser | 1 | \~\$0.10 |
| Control Box | 12 VDC alarm, panel mount. For the [3D-printed enclosure](ENCLOSURE.md): Auber FLBuz-12 flashing buzzer (16 mm hole, 85 dB at 10 cm), which the author has used before and found loud enough. For a noisier brewery, a 95–105 dB piezo siren | Auber Instruments / DigiKey / Mouser | 1 | \~\$7–\$15 |
| Control Box | IP65 Polycarbonate/ABS Project Box (\~200×120×90 mm; the meter needs about 85 mm behind the front panel), or the draft [3D-printed enclosure](ENCLOSURE.md) that hangs under the Spike Solo controller (its [brackets, inserts and screws](ENCLOSURE.md#hardware) are listed separately) | DigiKey / Amazon | 1 | \~\$12–\$20 |
| Control Box | 2-pin waterproof connector pair, both halves for cables (e.g., an [RS PRO in-line pair](https://uk.rs-online.com/web/p/industrial-circular-connectors/1440629), which is the 4-pin version; choose 2-pin). Also one PG7 cable gland and about 1 ft of 2-conductor cable, 3 to 6.5 mm thick. Prices not checked | Amazon / DigiKey | 1 | \~\$6–\$10 |

**Estimated Totals (excl. shipping/taxes):** Sensor + Rim Fixture \~\$195–\$264 | Control Box \~\$85–\$151 | Temperature \~\$62–\$90 | **Complete Build: \~\$342–\$505**.

---

## 6. Assembly & Verification Checklist

Do steps 1–6 with the box open. Unplug the adapter before changing any wiring.

1. **Probe Multimeter Check:** Before plugging into the control box, measure across the probe plug: `~0 Ω` with the float down and `~10.0 kΩ` with it lifted. `~10.0 kΩ` with the float **down** means a broken wire, a bad splice or a float fitted upside down. `OL` with the float **lifted** means the EOL resistor is missing or badly soldered.
2. **DC Power Input:** Confirm the adapter is labeled center-positive. With S1 on and the probe unplugged, verify about 11.6 V between +12 V and DC GND. The temperature display is on. Turn S1 off: it goes dark. If it stays lit, W15 is on the supply side of S1. If it never lights, check that W15 is on the meter's terminal 1 and W5 on terminal 2.
3. **Coil Polarity (before the probe is ever plugged in):** With the adapter unplugged and the relay out of its socket, use the meter's continuity beep to check that float connector Pin 2 connects to socket terminal 14, and that terminal 13 connects to DC GND. If you fitted D2 yourself, check that its stripe is at 14. Check that D3's stripe end goes to connector A, and that C1's striped (−) lead goes to connector B. Then plug the relay in.
4. **Relay & ARM Lamp:** With ARM off, plug in the probe: the relay clicks in, and the ARM lamp stays dark. Turn ARM on: the lamp lights red and the siren stays quiet. If it lights any color but red, the wrong LED lead is connected to W14. Turn ARM off again.
5. **High-Water Alarm (repeat before each brew day):** With ARM on, dip the float in 145–160°F water. The siren sounds about a second after the float lifts, and the lamp goes out. Lower the water and the siren stops.
6. **Splash Delay:** Leave the float down for at least 5 seconds, then lift the float and time how long the siren takes to sound: expect about 1 to 2 seconds. Then lift it for just an instant: the siren should stay quiet. If there is no delay, check W18 to W20 and D3's direction. If it's too short, fit a bigger capacitor. If the siren hasn't sounded within 3 seconds, turn the box off and find the fault.
7. **ARM Switch:** Lift the float, wait for the siren, then turn ARM off. The siren stops and the lamp stays dark. Turn ARM back on and lower the float: the siren stays quiet and the lamp lights.
8. **Unplugged Alarm:** With ARM on, unplug the probe. After about a second, the siren sounds and the ARM lamp goes out.
9. **Temperature:** [Set the meter up](#temperature-meter) and plug in the PT100. It shows room temperature. Put the probe in a stirred ice-water bath: it should read close to 32.0°F. If it's off, enter the difference as the offset `PSb`; for example, −1.5 if it reads 33.5. Then check it against a trusted thermometer in hot water. Unplug the PT100: the display shows an error, and the alarm isn't affected.
10. **Loudness:** With the pump running, and the fan if you use one, sound the alarm and listen from everywhere you might be during the mash, with doors closed as usual. If you can't hear it easily, fit a louder siren.

---

## 7. Open Questions

### 1. Run Both Boxes from 5 V Instead of 12 V?

**Idea:** power the relay box and the [Arduino upgrade](ARDUINO_UPGRADE.md) from 5 V instead of 12 V. **Not decided.** Everything else in this document still assumes 12 V.

**What 5 V would change:**

* **Power input:** a UL-listed USB-C phone charger and a panel-mount USB-C power socket would replace the 12 V adapter and barrel jack. A USB-C plug can't go in backwards, so the reverse-polarity diode goes too. That matters at 5 V, where its 0.4 V drop would be 8% of the supply. The socket must have 5.1 kΩ resistors on its CC pins, or a USB-C charger won't supply any power. Use a wall charger, not a power bank, since many power banks switch off at light loads.
* **Relay box:** K1 becomes a 5 VDC relay. Its coil draws roughly twice the current for the same power, about 150–180 mA through the float switch, which is still well within the LVN-40's 1 A rating. The ARM lamp becomes a 5 V type. The temperature meter needs at least 9 V, so it would have to be replaced or fed by a step-up converter, and the splash delay's parts would change.
* **Arduino upgrade:** the 5 V regulator, its back-feed diode and the reverse-polarity diode would all go. The power socket would be a USB-C socket, separate from the Mini-B programming port and labeled "POWER". Feeding the whole box through the programming port isn't recommended, because that power would pass through the Nano's small USB diode, rated only about 0.5 A.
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
4. If a 5 V siren clears the margin, switch both boxes to 5 V. Otherwise, stay at 12 V.

### 2. Fit Under the Spike Solo Controller

The Solo's underside has been measured, and the draft [3D-printed enclosure](ENCLOSURE.md) now follows it. The [drawing](enclosure/solo-mounting.drawio) has the dimensions. They were taken by hand on one controller, so check yours.

**Still to check:**

* **Shape:** print `outline-gauge`, `mount-gauge` and `angle-gauge` and hold them against the Solo.
* **Space below the controller as mounted.** The relay box reaches about 97 mm, and the Arduino box about 77 mm, below the Solo's lower front edge, and the cables hang under it.
* **Reach to the Solo's own on/off switch,** through the opening between the legs. Try it with the [paper model](enclosure/arduino/arduino-paper-model.pdf). It's the Arduino box; the relay box reaches 20 mm lower.
* **Space behind the box.** Its flanges line up with the rear face of the Solo's plastic mount. The brackets and the mounting plate sit behind it. No screw heads stick out there.
* **Temperature of the underside** after an hour of heating. Under about 50°C (122°F) is fine. If it is hotter, use a thicker gap instead of adhesive.
* **Mounting bolts:** the plate bolts must be longer by the bracket's thickness, 1/8".

If anything differs, change the settings at the top of `tools/enclosure/make_enclosure.py` and `tools/diagrams/make_solo_drawing.py`, then regenerate both.
