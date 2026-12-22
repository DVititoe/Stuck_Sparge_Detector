# Simple Design (Exploration)

**Status:** Concept stage. Nothing here replaces [HARDWARE.md](HARDWARE.md) (the current v2 Arduino design) or [ALT_HARDWARE.md](ALT_HARDWARE.md) (the logic-chip board). Nothing has been built or tested.

## 1. Goals

* **No PCB and no microcontroller.** Everything is wired point to point on screw terminals and switch lugs. A few loose parts (a resistor, a diode, a capacitor) are acceptable, but keep them to a minimum.
* **Sound an alarm when the float sensor is lifted by the wort.** This is the one requirement that cannot be traded away.
* **Let the user enable and disable the alarm.** A plain on/off switch is enough: automatic re-arming is **not required**.
* **Show that the probe is properly connected.**
* **No alarm delay.** Little splashing is expected in the kettle, so the siren sounds as soon as the float lifts.
* The CONOPS may change from v2 as long as these goals are met. Keep the v2 float sensor, fixture, 12 VDC plug-in adapter and siren.

## 2. Concept: Relay Held In by the Float Loop

The float (an Omega LVN-40, wired normally closed when dry, as in v2) is placed in series with the coil of a 12 V relay, K1. While the probe is plugged in and dry, current flows through the float loop and holds the relay in. The siren is wired through K1's **normally closed** contact, so it stays quiet only while the relay is held in.

Anything that breaks the loop releases the relay and sounds the siren: wort lifting the float, the probe being unplugged, or a broken wire. This makes the design **fail-safe**. A loose connection gives a false alarm, never a silent failure.

K1 is a double-pole relay. The second pole drives the status light, so the light's current does not pass through the float switch.

```
 12 VDC      D1              S1
 adapter -->|>|----------- POWER ----+-------------------+-----------------+
 (jack)   rev. polarity              |                   |                 |
                                  probe plug          K1 COM 2          S2 ARM
                                  (float switch,         |                 |
                                   NC when dry)       K1 NO 2           K1 COM 1
                                     |                   |                 |
                              +------+------+         LED1 status       K1 NC 1
                              |             |         (12 V panel)         |
                          K1 coil       D2 flyback       |              siren
                              |        (cathode up)      |                 |
                              +------+------+            |                 |
                                     |                   |                 |
 GND --------------------------------+-------------------+-----------------+
```

* **K1 relay:** a 12 VDC double-pole relay in a socket with screw terminals, so no soldering to a board is needed.
* **LED1 status light:** a 12 V panel-mount LED with a built-in resistor, lit through K1's second pole while the relay is held in.
* **S2 ARM switch:** in series with the siren. OFF disables the alarm without affecting the status light.
* **D2 flyback diode:** across the relay coil. When the float opens, the coil's stored energy would otherwise arc across the float's reed contacts and wear them out.
* **D1 reverse-polarity diode:** in series with the input. Without it, a center-negative adapter would push current forward through D2 and the float switch with nothing but the adapter to limit it, which could weld the float's reed contacts.
* **10 kΩ EOL resistor:** not needed, but harmless. With high water it passes only about 1 mA, far too little to hold the relay in. Probes built for v2 can be used without changes.

## 3. CONOPS

| State | Status light | Siren, ARM on | Siren, ARM off |
| :--- | :--- | :--- | :--- |
| Power off | OFF | OFF | OFF |
| Probe connected, dry | **ON** | OFF | OFF |
| High water (float lifted) | OFF | **ON** | OFF |
| Probe unplugged, or cable broken | OFF | **ON** | OFF |
| Cable shorted | ON | OFF (**not detected**) | OFF |

**Brew-day sequence:**

1. With ARM off, turn the power on and plug in the probe. The status light comes on.
2. Lift the float by hand. The status light goes out. Lower it again and the light comes back on.
3. Turn ARM on. The siren stays quiet.
4. Set the probe height as described in [HARDWARE.md](HARDWARE.md).
5. Lift the float by hand again to check that the siren sounds, then let it drop.
6. **Before stirring the mash, turn ARM off.** Stirring is the one time wort is likely to splash onto the float. Turn ARM back on when you finish.
7. When the alarm sounds, turn ARM off to silence it, deal with the stuck mash, then turn ARM back on.

**Differences from v2:**

* **Unplugged now sounds the siren** (when armed) instead of blinking the light. Status light OFF with no siren means ARM is off.
* **No alarm delay.** The siren sounds as soon as the float lifts, instead of after 1–2 s. As a result, the brewer must turn ARM off before stirring and back on afterwards. With v2 and the logic-chip board, the delay rides through splashes from stirring, so no action is needed.
* **No timed mute.** ARM is a plain on/off switch, and automatic re-arming is not required. Because ARM is now turned off for every stir as well as every alarm, forgetting to turn it back on is the main risk of this design. A lighted ARM switch, or a label such as "ALARM OFF = NO PROTECTION", makes the off state hard to miss.

## 4. Parts

| Ref | Part | Notes |
| :--- | :--- | :--- |
| K1 | 12 VDC double-pole relay with screw-terminal socket | For example, an Omron MY2N-D2-DC12 (about 75 mA coil, with a built-in diode and LED) in a PYF08A DIN socket. If the relay has a built-in diode, D2 is not needed. Check the part number against the datasheet before buying. |
| D1 | 1N5819 or 1N4001 | Reverse-polarity protection. A 1N5819 drops less voltage. |
| D2 | 1N4001 | Flyback diode across the coil. Not needed if K1 has one built in. |
| LED1 | 12 V panel-mount LED with built-in resistor | Status light. |
| S1 | SPST toggle | Power. Can be dropped if unplugging the adapter is acceptable. |
| S2 | SPST toggle, lighted if possible | ARM. |
| — | Siren, float sensor, fixture, panel jack, 12 VDC adapter, enclosure | Same as v2 ([HARDWARE.md](HARDWARE.md)). |

## 5. Float Switch Rating (Checked)

The float carries K1's coil current, about 75 mA at 12 VDC (0.9 VA), the whole time it is dry. That is well within the LVN-40's rating:

| Source | LVN-40 switch rating | Coil load as a share of it |
| :--- | :--- | :---: |
| LVN-40 Series data sheet (ordering table) | 50 VA | about 2% |
| Omega product page | 1 A at 60 or 120 Vac/Vdc | about 8% |

Neither document gives a separate maximum current for 12 VDC. Using the lower figure, 1 A, the coil still draws less than a tenth of the rating, so no smaller relay is needed.

* **Keep the flyback diode.** The ratings are for the switch itself and say nothing about inductive loads. A relay coil is inductive, and without a diode, the voltage spike each time the float opens would arc across the reed contacts and shorten their life. The user's guide also warns that contact life "varies with applications". Either fit D2 or choose a relay with a built-in diode, such as the MY2N-D2.
* **Don't confuse it with the older LV-40,** which is rated only 10 VA. Older documents may give that figure.

## 6. False Alarms

The pump's return flow is not expected to splash the float. The only foreseeable source of splashing is the brewer stirring the mash. Rather than add a delay, this design accepts one extra step: turn ARM off before stirring, and back on afterwards.

## 7. Open Questions

None at present.
