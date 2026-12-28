# To Do

Open work on the Stuck Sparge Detector, grouped by what it holds up. The linked guides have the details. When an item is done, tick it here and update the guide it links to.

## Before Printing a Box or Cutting the Brackets

- [x] **Measure the Solo controller's underside.** Done: see the [drawing](HW/enclosure/solo-mounting.drawio).
- [ ] **Print the three gauges and hold them against the Solo:** [`outline-gauge`](HW/enclosure/outline-gauge.stl), [`mount-gauge`](HW/enclosure/mount-gauge.stl) and [`angle-gauge`](HW/enclosure/angle-gauge.stl). The outline gauge's edges should line up with the Solo's sloped underside all round, and the mount gauge's with the plastic mount behind it. The angle gauge should touch the Solo's front face and underside with no gap.
- [ ] **Check the rest of the fit on the Solo.** Work through the checklist in [HARDWARE.md, open question 2](HW/HARDWARE.md#2-fit-under-the-spike-solo-controller).
- [x] **Check the bracket holes on paper.** Done with [`brackets-full-size.pdf`](HW/enclosure/brackets-full-size.pdf): the plate holes line up. The mounting plate covers the upper enclosure holes, so all four are now threaded and the screws go in from inside.
- [ ] **Buy an M4 × 0.7 tap, a 3.3 mm drill bit and a long 2.5 mm ball-end hex key,** if you don't have them. Practice tapping on a scrap of the aluminum bar first.
- [ ] **Buy longer plate bolts.** The brackets add 1/8" between the Solo and its mounting plate.
- [ ] **Both boxes: measure the ARM switch's nut** (Daier 16 mm RGB toggle), and the front bezel if it's wider. The front panels assume 22 mm across, and leave only about 1 mm to the engraved labels. If yours differ, change `SWITCH_NUT` in `make_enclosure.py`, then regenerate.
- [ ] **Arduino box: measure the display,** from the front of the LED module to the back of its board. If it isn't 9.6 mm, change `DISPLAY_STACK` in `make_enclosure.py`. See [ENCLOSURE.md](HW/ENCLOSURE.md#arduino-box).
- [ ] **Arduino box: buy the USB panel cable** (Adafruit 3318) and try it in the tray. The opening is cut from its maker's drawing. See [ENCLOSURE.md](HW/ENCLOSURE.md#limits).
- [ ] **Both boxes: buy and measure the power switch** (E-Switch RCA1913 rocker) before printing a tray. See [ENCLOSURE.md](HW/ENCLOSURE.md#limits).
- [ ] **Relay box: buy and measure the power light** (8 mm red 12 V panel LED) before printing its hood. Check that it has a built-in resistor.

## Before Ordering Parts or the PCB

- [ ] **Decide between 5 V and 12 V.** It depends on how loud the alarm must be over the pump. See [HARDWARE.md, open question 1](HW/HARDWARE.md#1-run-both-boxes-from-5-v-instead-of-12-v).
- [x] **Controller PCB: check that it still fits** the box. It does, unchanged. Decide between 5 V and 12 V before ordering it.
- [ ] **Buy push-on terminals** for the power switch: two, 0.187" (4.8 mm), insulated. The Daier ARM switch comes with leads.
- [ ] **Check the ARM switch's leads and price.** Confirm the pack size and price, and [identify the leads](HW/HARDWARE.md#switch-leads) when they arrive. For the Arduino box, check that the red LED draws 100 mA or less.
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
