# To Do

Open work on the Stuck Sparge Detector, grouped by what it holds up. The linked guides have the details. When an item is done, tick it here and update the guide it links to.

## Before Printing a Box or Cutting the Brackets

- [x] **Measure the Solo controller's underside.** Done: see the [drawing](HW/enclosure/solo-mounting.drawio).
- [ ] **Build the paper model and try it under the Solo, before printing a box.** Print [`primary-paper-model.pdf`](HW/enclosure/primary/primary-paper-model.pdf) at 100%, cut it out and glue it together. Throw away any older copy: the box is now 43 mm tall, and the back and front have changed. The back now has two cable glands and no jack. Its first page lists what else to try. Hold it with its back upright and check that:
  - [ ] the top touches the sloped underside all the way from front to back. The first model, at 12°, left a gap of about 3/16" at the front
  - [ ] the edges line up with the Solo's all round
  - [ ] your hand reaches the Solo's own on/off switch between the legs
  - [ ] the float and 12 VDC cables leave room for your hand
- [ ] **Check the Solo's shape on paper first.** Print [`gauges-full-size.pdf`](HW/enclosure/gauges-full-size.pdf), cut out the outline gauge and hold it against the sloped underside. The short sides are 3/8" and sit 3/16" nearer the front than the middle, so look closely there and at the corners.
- [ ] **Print the three gauges and hold them against the Solo:** [`outline-gauge`](HW/enclosure/outline-gauge.stl), [`mount-gauge`](HW/enclosure/mount-gauge.stl) and [`angle-gauge`](HW/enclosure/angle-gauge.stl). The outline gauge's edges should line up with the Solo's sloped underside all round, and the mount gauge's with the plastic mount behind it. The angle gauge should touch the Solo's front face and underside with no gap.
- [ ] **Print the three gauges for your box** ([`primary-side-gauge`](HW/enclosure/primary/primary-side-gauge.stl), [`primary-front-gauge`](HW/enclosure/primary/primary-front-gauge.stl) and [`primary-rear-gauge`](HW/enclosure/primary/primary-rear-gauge.stl), or the same three in [`alternate/`](HW/enclosure/alternate/)) before its hood. Check the space under the Solo, and try the real parts in the openings. See [the steps](HW/ENCLOSURE.md#gauges-for-your-box).
- [ ] **Check the rest of the fit on the Solo.** Work through the checklist in [HARDWARE.md, open question 2](HW/HARDWARE.md#2-fit-under-the-spike-solo-controller).
- [ ] **Check the new bracket holes on paper** with [`brackets-full-size.pdf`](HW/enclosure/brackets-full-size.pdf). The plate holes were checked and haven't moved. The brackets are now flat bars with rounded corners (compare them with the Solo's feet), and the enclosure holes are in line with the plate holes, 7.5" apart. The lower pair has moved up 1/4", so don't use an older template.
- [ ] **Buy an M4 × 0.7 tap, a 3.3 mm drill bit and a 2.5 mm hex key,** if you don't have them. Practice tapping on a scrap of the aluminum bar first.
- [ ] **Cut the brackets to suit the box:** 9-3/4" for the primary box, or 10-7/8" for the alternate box.
- [ ] **Buy longer plate bolts.** The brackets add 1/8" between the Solo and its mounting plate.
- [ ] **Buy and measure the alarm** (Auber FLBuz-12) before printing the primary hood: its depth with its terminals, the width and thickness of its nut, and how its wires leave. It decides how low the box can be, and there is less than 0.5 mm to spare. See [the limits](HW/ENCLOSURE.md#limits).
- [ ] **Buy and measure the FLOAT ALARM switch** (Daier ASW-07D-2, a pack of two) before printing a hood. The hood assumes a 12.2 mm hole, a 14 mm nut, and a body 28.3 × 16 mm and 27 mm deep. If yours differs, change the `SWITCH` settings in `make_enclosure.py`, then regenerate.
- [ ] **Primary box: buy and measure the power light** (APEM Q8 or similar) before printing its hood. The hood assumes an 8.2 mm hole, a 14 mm nut and 28 mm of depth. If yours differs, change the `LED` settings.
- [ ] **Buy and measure the power switch** (E-Switch RCA1913 rocker) before printing a hood. See [ENCLOSURE.md](HW/ENCLOSURE.md#limits).
- [ ] **Buy and measure the cable glands** before printing a hood: two for the primary box, three for the alternate box. The hood assumes PG7 glands in 12.7 mm holes, no more than 17.4 mm across the corners. If yours differ, change `PRIMARY_HOLES` or `ALTERNATE_HOLES`, and the `GLAND` settings, in `make_enclosure.py`, then regenerate.
- [ ] **Alternate box: buy and measure the temperature meter** (Auber SYL-1612B, **12 V model**) before printing its hood. Check its depth behind the panel, its clip, and the room its wires need. If they differ from the `METER` settings in `make_enclosure.py`, change those, then regenerate.
- [ ] **Buy and measure the splash delay capacitor** (4700 µF, 25 V) before printing a tray. The primary box's cradle and the alternate box's cup fit one 18 mm across and about 36 mm long.

## Before Ordering Parts

- [ ] **Decide between 5 V and 12 V.** It depends on how loud the alarm must be over the pump. See [HARDWARE.md, open question 1](HW/HARDWARE.md#1-run-the-box-from-5-v-instead-of-12-v).
- [ ] **Buy push-on terminals,** insulated: 0.187" (4.8 mm), two for the power switch; and 1/4" (6.3 mm), three for each alarm switch.
- [ ] **Check the alarm switches' price, pack size and [terminals](HW/HARDWARE.md#switch-terminals).**
- [ ] **Choose the cable connectors and glands.** All the connectors are at the ends of cables, so both halves must be the kind that fits a cable: 2-pin for the float, 3-pin for 12 VDC, and 4-pin for the alternate box's temperature probe. The glands are PG7, for cable 3 to 6.5 mm thick. See the [hardware list](HW/ENCLOSURE.md#hardware).
- [ ] **Measure the adapter's cord** before ordering the [power connector](HW/HARDWARE.md#power-connector). Its plug is cut off, and the connector's cable seal must fit the cord.
- [ ] **Breadboard the splash delay** with the real relay and float. Time how long the siren takes to sound after the float lifts (about 0.8 to 1.7 s is expected), and check that a brief lift doesn't sound it. Change the capacitor if needed. See [HARDWARE.md](HW/HARDWARE.md#splash-delay).
- [ ] **Alternate box: set up the temperature meter** for a PT100, and set its [temperature alarm](HW/ALTERNATE.md#temperature-alarm). Find out whether that alarm sounds when the PT100 is unplugged. See [the settings](HW/ALTERNATE.md#temperature-meter).
- [ ] **Relay: check the coil polarity** if you buy the MY2N-D2-GS-R DC12 replacement instead of the MY2N-D2 DC12. Wired backwards, the diode inside the relay is a short circuit. See the [parts list](HW/HARDWARE.md#5-complete-bill-of-materials-bom).

## Before Brewing

- [ ] **Run the full checklist** in [HARDWARE.md](HW/HARDWARE.md#6-assembly--verification-checklist). For the alternate box, also do its [extra steps](HW/ALTERNATE.md#extra-checklist-steps).
