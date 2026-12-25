# To Do

Open work on the Stuck Sparge Detector, grouped by what it holds up. The linked guides have the details. When an item is done, tick it here and update the guide it links to.

## Before Printing a Box or Drilling the Solo

- [ ] **Measure the Solo controller.** The box's size, angle and bolt positions are estimates. Use the checklist in [HARDWARE.md, open question 2](HW/HARDWARE.md#2-exact-dimensions-of-the-spike-solo-controller), then update the settings at the top of `tools/enclosure/make_enclosure.py` and regenerate the enclosure.
- [ ] **Arduino box: measure the display,** from the front of the LED module to the back of its board. If it isn't 9.6 mm, change `DISPLAY_STACK` in `make_enclosure.py`. See [ENCLOSURE.md](HW/ENCLOSURE.md#arduino-box).
- [ ] **Arduino box: buy and measure the USB panel cable,** then change its hole in `FLOOR_HOLES` in `make_enclosure.py`. See [ENCLOSURE.md](HW/ENCLOSURE.md#limits).

## Before Ordering Parts or the PCB

- [ ] **Decide between 5 V and 12 V.** It depends on how loud the alarm must be over the pump. See [HARDWARE.md, open question 1](HW/HARDWARE.md#1-run-both-boxes-from-5-v-instead-of-12-v).
- [ ] **Controller PCB: check that it still fits** the box once the Solo has been measured. Don't order it before then.
- [ ] **Decide on the push-on crimp terminals** for the switches. They are marked "Needs a decision" in [parts-list.xlsx](HW/parts-list.xlsx).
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
- [ ] **Redo the enclosure strength figures.** They predate small changes to both boxes, and no script in this repository reproduces them. See [ENCLOSURE.md](HW/ENCLOSURE.md#strength).
