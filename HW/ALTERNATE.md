# Alternate Design: Temperature Display and Alarm

**Status:** Alternate design. Nothing has been built or tested yet.

This box does everything the [primary design](HARDWARE.md) does, and adds:

* **A temperature display.** A ready-made panel meter reads a PT100 probe, which can go wherever you like.
* **A temperature alarm.** The same siren can sound at a temperature you set, for example when the wort has cooled after the boil. It has its own **TEMP ALARM** switch, below FLOAT ALARM, so it's clear which alarm is on.

In return, it is taller, costs more and has more wiring. It has no power light, because the display is lit while the power is on.

| | Primary design | Alternate design |
| :--- | :--- | :--- |
| Front panel | Power light, FLOAT ALARM switch, alarm | FLOAT ALARM and TEMP ALARM switches, alarm, temperature display |
| Height of the box | 43 mm | 72 mm |
| Wires | 20 | 28 |
| Estimated cost, complete | \~\$289–\$437 | \~\$346–\$515 |

**This guide covers only what's different.** Everything else is in [HARDWARE.md](HARDWARE.md): the float probe and its fixture, the relay, the splash delay, the project box and the open questions.

![Alternate box under a stand-in for the Solo controller](enclosure/alternate/alternate-front.png)

## Wiring

![Alternate control box wiring diagram](alternate-wiring.png)

This diagram shows how the circuit works. To wire the box, use the [panel wiring diagram](#panel-wiring) below.

To edit either diagram, open its `.drawio` file ([wiring](alternate-wiring.drawio), [panel wiring](alternate-harness.drawio)) in draw.io, then re-export it as a PNG, or change its script in [`tools/diagrams/`](../tools/README.md#wiring-diagrams-toolsdiagrams) and regenerate it.

* **S2 FLOAT ALARM switch:** the same as on the primary design.
* **S3 TEMP ALARM switch:** the same kind of switch, in series with the meter's alarm contact. OFF disables the temperature alarm. Its lamp terminal is grounded, so it is lit whenever S3 is on.
* **D4 blocking diode:** a 1N5819 between the meter's contact and the siren, stripe toward the siren. Without it, a float alarm could light S3's lamp while S3 is off.
* **Splash delay:** it doesn't affect the temperature alarm.
* **12 V power budget:** the meter adds up to \~170 mA and S3's lamp \~10–30 mA. Siren, meter, relay coil and both lamps come to \~905 mA at worst, within a 1 A adapter's rating and D1's 1 A rating. The splash delay adds up to \~120 mA for a second or two after the float probe is plugged in, or about 1 A in all if the temperature alarm's siren is at its peak just then.

### Temperature Meter

The meter is an [Auber SYL-1612B](https://www.auberins.com/index.php?main_page=product_info&products_id=83), **12 V model**. It is sold as a temperature controller. Here it shows the temperature, and its J1 relay contact works the [temperature alarm](#temperature-alarm). It never affects the float alarm. Details are from [its manual](https://www.auberins.com/images/Manual/SYL-1612B%20instruction%201.0.pdf), version 2.9.

| Meter terminal | Connects to |
| :--- | :--- |
| 1 | +12 V (the 12 V model takes 9 to 15 V) |
| 2 | Ground |
| 6 and 7 | The PT100's two matching wires, usually red, either way round |
| 8 | The PT100's single wire, usually white |
| 4 and 5 | Its alarm contact, J1, rated 3 A: 4 to S3's load terminal, 5 to D4 |
| 3, 9 and 10 | Not used. Leave them empty |

**Which wires match:** measure the probe with a meter. The matching pair read close to 0 Ω together. Either of them to the single wire reads about 108 Ω at room temperature.

**Set it up once, before first use.** It leaves the factory set for a thermocouple, so it shows an error (`EEEE`) or a wrong temperature with a PT100 until you change it. Press SET, enter the code, and press SET again:

| Code | Setting | Set to | Why |
| :--- | :--- | :--- | :--- |
| 0089 | `inty` | `P10.0` | PT100, in tenths of a degree, up to 999.9°F |
| 0089 | `outy` | 0 | Turns off the control output, and makes J1 the alarm contact |
| 0089 | `CorF` | 1 for °F, 0 for °C | Units |
| 0089 | `PSb` | 0 | Offset, to correct your probe. See the [checklist](#extra-checklist-steps) |
| 0001 | `AH1` and `AL1` | See [Temperature alarm](#temperature-alarm) | Where the alarm turns on and off |
| 0001 | `AH2` and `AL2` | The same number | Turns off its alarm 2 |

If the display blinks and shows another number, someone pressed an arrow key: that is the controller's target temperature, which does nothing here. The real temperature comes back after a few seconds.

### Temperature Alarm

Turn on TEMP ALARM to hear the siren at a temperature you choose, for example when the wort has cooled enough after the boil. Set it with code 0001:

| Alarm | Set | Example |
| :--- | :--- | :--- |
| **Cooling:** sounds at or below a temperature | `AH1` to that temperature, and `AL1` slightly higher | `AH1` 70, `AL1` 71: sounds when the wort has cooled to 70°F, and stops above 71°F |
| **Heating:** sounds at or above a temperature | `AH1` to that temperature, and `AL1` slightly lower | `AH1` 170, `AL1` 169: sounds at 170°F, and stops below 169°F |

* **Set it before first use.** The meter comes set to sound below 283, so at room temperature the siren would sound as soon as you turned TEMP ALARM on.
* **Turn it on only when you need it.** With a cooling alarm, wait until the wort is hotter than the alarm temperature. The meter's `AL` light shows when its contact is closed, even with TEMP ALARM off.
* **Which alarm is it?** With both switches on, look at the lamps. If FLOAT ALARM's lamp is dark, the float alarm is sounding. If `AL` is lit, the temperature alarm is.
* **An unplugged or broken PT100:** the manual doesn't say whether the alarm sounds. Find out in the [checklist](#extra-checklist-steps), and don't rely on this alarm for safety.

### Panel Wiring

![Alternate control box panel wiring](alternate-harness.png)

**Wire list.** Follow the [primary wire list](HARDWARE.md#panel-wiring), W1 to W20, with the changes and additions below. The notes there on ferrules, relay socket terminals, coil polarity, junctions and switch terminals all apply here too. Where two wires share a socket terminal, use a twin ferrule.

| Wire | From | To | Colour | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Changed** | | | | |
| W5 | Temperature meter, terminal 2 (−) | Ground junction | Black | |
| W9 | K1 socket 1 (NC 1) | Siren + (red lead) | Orange | Or the siren's own lead. Shares the socket terminal with W27 |
| W13 | Ground junction | K1 socket 12 (COM 2) | Black | Shares the socket terminal with W28 |
| W15 | Temperature meter, terminal 1 (+) | +12 V junction | Red | On the load side of S1, so the display goes out with the power |
| **Added** | | | | |
| W21 | +12 V junction | S3 TEMP ALARM switch, supply | Red | |
| W22 | Temperature connector, Pin 1 | Meter, terminal 6 | Red | One of the PT100's matching pair |
| W23 | Temperature connector, Pin 2 | Meter, terminal 7 | Red | The other wire of the pair |
| W24 | Temperature connector, Pin 3 | Meter, terminal 8 | White | The PT100's single wire |
| W25 | S3 TEMP ALARM switch, load | Meter, terminal 4 | Orange | |
| W26 | Meter, terminal 5 | D4 anode (plain end) | Orange | Soldered in line |
| W27 | D4 cathode (stripe) | K1 socket 1 (NC 1) | Orange | To the siren. Shares the terminal with W9 |
| W28 | S3 TEMP ALARM switch, lamp | K1 socket 12 (COM 2) | Black | Lamp ground. Shares the terminal with W13 |

W21 fills the last place in the +12 V junction. **D4** is soldered in line: W26 to its plain end and W27 to its striped end. Cover it with heat-shrink, and mark the stripe's end.

### Enclosure

The draft [3D-printed box](ENCLOSURE.md#alternate-box) is the same shape as the primary one but 29 mm taller, because the meter is 75 mm deep and the box's top slopes down behind it. Its brackets are longer too.

![Inside of the alternate box, with the hood lifted and each part labelled](enclosure/alternate/alternate-inside.png)

**In a project box:** the meter needs a 45 × 22 mm rectangular hole and a box at least 90 mm deep behind the front panel. Put S2 above S3. The temperature cable needs a third PG7 gland, in a 12.7 mm hole. The other holes are in [HARDWARE.md](HARDWARE.md#building-in-a-project-box).

## Using It

The [float alarm](HARDWARE.md#4-conops) and [brew day steps](HARDWARE.md#brew-day) are the same as on the primary design. Where they mention the power light, look for the temperature display instead.

**Temperature alarm:**

| State | TEMP ALARM lamp (red) | Siren |
| :--- | :--- | :--- |
| TEMP ALARM off | OFF | OFF, unless the float alarm sounds |
| TEMP ALARM on, alarm temperature not reached | **ON** | OFF, unless the float alarm sounds |
| TEMP ALARM on, alarm temperature reached | **ON** | **ON** |

The two alarms are independent, so either switch can be on without the other. TEMP ALARM's lamp shows only that its switch is on. It says nothing about the probe.

| Stage | FLOAT ALARM | TEMP ALARM |
| :--- | :--- | :--- |
| Mash and sparge | **ON** | OFF |
| Cooling the wort after the boil | OFF, with the float probe removed | **ON** |

**Cooling, if you want the alarm:** after the mash, turn FLOAT ALARM off and leave the power on. With the PT100 where it reads the wort, [set a cooling alarm](#temperature-alarm). Once the wort is hotter than that temperature, turn TEMP ALARM on. When the siren sounds, turn it off.

**What this alarm can't detect:** a wrong alarm setting, or a loose wire (W21, W25 to W27), makes no sound. The rest of [what the box can't detect](HARDWARE.md#what-the-box-cant-detect) applies too. **A lit TEMP ALARM lamp is no protection against a stuck mash:** for that, FLOAT ALARM must be lit.

## Parts to Change

Start from the [primary parts list](HARDWARE.md#5-complete-bill-of-materials-bom), and:

* **Leave out** LED1, the power light.
* **Use both** of the switches in the pack of two: the second is S3. It needs three more 1/4" push-on terminals.
* **In a project box,** choose one about 200 × 120 × 90 mm.
* **Add:**

| Part / Specification | Suggested Supplier | Qty | Est. Cost |
| :--- | :--- | :---: | :---: |
| Panel meter: [Auber SYL-1612B](https://www.auberins.com/index.php?main_page=product_info&products_id=83), **12 V model**. A 1/32 DIN controller used as a display and temperature alarm; see [Temperature meter](#temperature-meter) for its settings | Auber Instruments | 1 | \~\$42 |
| PT100 RTD probe, 3-wire, Class B or better, 316 SS sheath, PTFE leads, fitting to suit where it's used | Auber / Amazon / DigiKey | 1 | \~\$15–\$40 |
| 4-pin waterproof connector pair, both halves for cables (e.g., [RS PRO](https://uk.rs-online.com/web/p/industrial-circular-connectors/1440629)); pin 4 is spare. Also one PG7 cable gland and about 1 ft of 3- or 4-conductor cable, 3 to 6.5 mm thick. Prices not checked | Amazon / DigiKey | 1 | \~\$5–\$8 |
| D4: 1N5819 Schottky diode, the same as D1 (keeps the float alarm from lighting the TEMP ALARM lamp) | DigiKey / Mouser | 1 | \~\$0.25 |

**Estimated Totals (excl. shipping/taxes):** Sensor + Rim Fixture \~\$195–\$264 | Control Box \~\$89–\$161 | Temperature \~\$62–\$90 | **Complete Build: \~\$346–\$515**.

## Extra Checklist Steps

Work through the [primary checklist](HARDWARE.md#6-assembly--verification-checklist) with TEMP ALARM off. In step 2, look for the temperature display instead of the power light; if it never lights, check that W15 is on the meter's terminal 1 and W5 on terminal 2. In step 3, also check that D4's stripe end goes to socket terminal 1. Then:

1. **Temperature:** [Set the meter up](#temperature-meter) and plug in the PT100. It shows room temperature. Put the probe in a stirred ice-water bath: it should read close to 32.0°F. If it's off, enter the difference as the offset `PSb`; for example, −1.5 if it reads 33.5. Then check it against a trusted thermometer in hot water. Unplug the PT100: the display shows an error, and the float alarm isn't affected.
2. **Temperature Alarm:** With FLOAT ALARM off, set a [cooling alarm](#temperature-alarm) a few degrees below room temperature and turn TEMP ALARM on: its lamp lights and the siren stays quiet. Put the PT100 in ice water: the meter's `AL` light comes on and the siren sounds. If only the siren is silent, check D4's direction. Turn TEMP ALARM off: the siren stops, and its lamp goes dark. Leave `AL` lit, turn FLOAT ALARM on and lift the float: the siren sounds, and TEMP ALARM's lamp must stay dark. If it lights, D4 is missing or shorted. Finally, warm the PT100 up, turn TEMP ALARM on and unplug the PT100. Note whether the siren sounds.
