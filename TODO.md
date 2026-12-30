# To Do

Open work on the Stuck Sparge Detector, grouped by what it holds up. The linked guides have the details. When an item is done, tick it here and update the guide it links to.

## Before Printing a Box or Cutting the Brackets

- [x] **Measure the Solo controller's underside.** Done: see the [drawing](HW/enclosure/solo-mounting.drawio).
- [ ] **Build the paper model and try it under the Solo, before printing a box.** Print [`arduino-paper-model.pdf`](HW/enclosure/arduino/arduino-paper-model.pdf) at 100%, cut it out and glue it together. Throw away any older copy: the slope is now 15.1° and the 12 VDC jack has moved. Its first page lists what else to try. Hold it with its back upright and check that:
  - [ ] the top touches the sloped underside all the way from front to back. The first model, at 12°, left a gap of about 3/16" at the front
  - [ ] the edges line up with the Solo's all round
  - [ ] your hand reaches the Solo's own on/off switch between the legs
  - [ ] a real 12 V plug fits between the float and temperature cables
  - [ ] there is room for the relay box, which reaches 20 mm lower than this model. Print [`front-panels.pdf`](HW/enclosure/front-panels.pdf) at 100% to see its taller front
- [ ] **Check the Solo's shape on paper first.** Print [`gauges-full-size.pdf`](HW/enclosure/gauges-full-size.pdf), cut out the outline gauge and hold it against the sloped underside. The short sides are 3/8" and sit 3/16" nearer the front than the middle, so look closely there and at the corners.
- [ ] **Print the three gauges and hold them against the Solo:** [`outline-gauge`](HW/enclosure/outline-gauge.stl), [`mount-gauge`](HW/enclosure/mount-gauge.stl) and [`angle-gauge`](HW/enclosure/angle-gauge.stl). The outline gauge's edges should line up with the Solo's sloped underside all round, and the mount gauge's with the plastic mount behind it. The angle gauge should touch the Solo's front face and underside with no gap.
- [ ] **Relay box: print its three gauges** ([`relay-side-gauge`](HW/enclosure/relay/relay-side-gauge.stl), [`relay-front-gauge`](HW/enclosure/relay/relay-front-gauge.stl) and [`relay-rear-gauge`](HW/enclosure/relay/relay-rear-gauge.stl)) before its hood. Check the space under the Solo, and try the real parts in the openings. See [the steps](HW/ENCLOSURE.md#relay-box-gauges).
- [ ] **Check the rest of the fit on the Solo.** Work through the checklist in [HARDWARE.md, open question 2](HW/HARDWARE.md#2-fit-under-the-spike-solo-controller).
- [ ] **Check the new bracket holes on paper** with [`brackets-full-size.pdf`](HW/enclosure/brackets-full-size.pdf). The plate holes were checked and haven't moved. The brackets are now flat bars with rounded corners (compare them with the Solo's feet), and the enclosure holes are in line with the plate holes, 7.5" apart.
- [ ] **Buy an M4 × 0.7 tap, a 3.3 mm drill bit and a 2.5 mm hex key,** if you don't have them. Practice tapping on a scrap of the aluminum bar first.
- [ ] **Cut the brackets to suit the box:** 10-7/8" for the relay box, or 10" for the Arduino box.
- [ ] **Buy longer plate bolts.** The brackets add 1/8" between the Solo and its mounting plate.
- [ ] **Relay box: buy and measure the two alarm switches** (Daier ASW-07D-2, a pack of two) before printing its hood. The hood assumes 12.2 mm holes, 14 mm nuts, and bodies 28.3 × 16 mm and 27 mm deep. If yours differ, change the `TOGGLE` settings in `make_enclosure.py`, then regenerate.
- [ ] **Arduino box: measure the ARM switch's nut** (Daier 16 mm RGB toggle), and the front bezel if it's wider. The front panel assumes 22 mm across, and leaves only about 1 mm to the engraved labels. If yours differ, change `SWITCH_NUT` in `make_enclosure.py`, then regenerate.
- [ ] **Arduino box: measure the display,** from the front of the LED module to the back of its board. If it isn't 9.6 mm, change `DISPLAY_STACK` in `make_enclosure.py`. See [ENCLOSURE.md](HW/ENCLOSURE.md#arduino-box).
- [ ] **Arduino box: buy the USB panel cable** (Adafruit 3318) and a right-angle Mini-B adapter for the Nano's end, before printing the hood. Check that the adapter is no more than about 18 mm deep and carries data. See [ARDUINO_UPGRADE.md](HW/ARDUINO_UPGRADE.md#programming-port-panel-mount-usb-mini-b).
- [ ] **Both boxes: buy and measure the power switch** (E-Switch RCA1913 rocker) before printing a hood. On the Arduino box, also the offset rocker. See [ENCLOSURE.md](HW/ENCLOSURE.md#limits).
- [ ] **Both boxes: buy and measure the 12 VDC jack and the adapter's plug** before printing a hood. The hood assumes a Switchcraft 721A jack in an 8.2 mm hole, and a plug no more than 12 mm wide, so that it fits between the cables. If yours differ, change the 12 VDC entry in `REAR_HOLES`, and `JACK_PANEL` and `JACK_FLANGE`, in `make_enclosure.py`, then regenerate.
- [ ] **Relay box: buy and measure the temperature meter** (Auber SYL-1612B, **12 V model**) before printing its hood. Check its depth behind the panel, its clip, and the room its wires need. If they differ from the `METER` settings in `make_enclosure.py`, change those, then regenerate.
- [ ] **Relay box: buy and measure the splash delay capacitor** (4700 µF, 25 V) before printing its tray. The cup fits one 18 mm across and about 36 mm long.

## Before Ordering Parts or the PCB

- [ ] **Decide between 5 V and 12 V.** It depends on how loud the alarm must be over the pump. See [HARDWARE.md, open question 1](HW/HARDWARE.md#1-run-both-boxes-from-5-v-instead-of-12-v).
- [x] **Controller PCB: check that it still fits** the box. It does. It is now revision 4, with a terminal for the offset rocker instead of the reset button, and a units jumper instead of the units button. Decide between 5 V and 12 V before ordering it.
- [ ] **Breadboard the controller PCB's circuit before ordering the board,** using the final components, including the switches and the display. Wire it from the [schematic](HW/ARDUINO_UPGRADE.md#schematic), upload the firmware, and work through the [verification checklist](HW/ARDUINO_UPGRADE.md#5-assembly--verification-checklist).
- [ ] **Buy push-on terminals,** insulated: 0.187" (4.8 mm), two for the power switch and, on the Arduino box, three for the offset rocker; and 1/4" (6.3 mm), six for the relay box's two alarm switches. The Arduino box's ARM switch comes with leads.
- [ ] **Relay box: check the alarm switches' price, pack size and [terminals](HW/HARDWARE.md#switch-terminals).**
- [ ] **Arduino box: check the ARM switch's leads and price.** Confirm the pack size and price, and [identify the leads](HW/ARDUINO_UPGRADE.md#switch-leads) when it arrives. Check that the red LED draws 100 mA or less.
- [ ] **Choose the cable connectors and glands.** The float and temperature probe connectors are now at the ends of cables, so both halves must be the kind that fits a cable. The glands are PG7, for cable 3 to 6.5 mm thick. See the [hardware list](HW/ENCLOSURE.md#hardware).
- [ ] **Relay box: breadboard the splash delay** with the real relay and float. Time how long the siren takes to sound after the float lifts (about 0.8 to 1.7 s is expected), and check that a brief lift doesn't sound it. Change the capacitor if needed. See [HARDWARE.md](HW/HARDWARE.md#splash-delay).
- [ ] **Relay box: set up the temperature meter** for a PT100, and set its [temperature alarm](HW/HARDWARE.md#temperature-alarm). Find out whether that alarm sounds when the PT100 is unplugged. See [the settings](HW/HARDWARE.md#temperature-meter).
- [ ] **Relay: check the coil polarity** if you buy the MY2N-D2-GS-R DC12 replacement instead of the MY2N-D2 DC12. Wired backwards, the diode inside the relay is a short circuit. See the [relay box BOM](HW/HARDWARE.md#5-complete-bill-of-materials-bom).

## Before Brewing with the Arduino Box

The firmware has been compiled and its alarm logic simulated, but it hasn't been tested on a real Nano.

- [ ] **Test a chattering float.** Move the float up and down quickly for several seconds: the siren should sound. A single short splash shouldn't set it off.
- [ ] **Test the watchdog.** Upload a temporary version that locks up on purpose, and check that the Nano restarts within a few seconds and the alarm works again. Some older Nanos may restart over and over instead. See [ARDUINO_UPGRADE.md](HW/ARDUINO_UPGRADE.md#firmware).
- [ ] **Turn off simulated temperatures.** Set `SIMULATE_TEMPERATURE` to `false` in `src/main.cpp` and upload again.
- [ ] **Run the full checklist** in [ARDUINO_UPGRADE.md](HW/ARDUINO_UPGRADE.md#5-assembly--verification-checklist).

## Someday

- [ ] **Find a display connected late.** The firmware looks for the display only at power-up. If it's loose then, it stays blank until the Nano is restarted. The alarm isn't affected.
- [ ] **Consider static protection** for the Arduino box's float input, which runs to a plug people touch. Its only protection now is a 100 nF filter capacitor and what's built into the Nano's chip.
