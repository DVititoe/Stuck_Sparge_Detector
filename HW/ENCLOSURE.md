# 3D-Printed Enclosures (Draft)

**Status:** draft. The Solo controller's underside has been measured, but nothing has been printed. Work through [the checks in HARDWARE.md](HARDWARE.md#2-fit-under-the-spike-solo-controller) before printing a hood or cutting the brackets.

There are two boxes: a low one for the [primary design](HARDWARE.md), and a taller one for the [alternate design](ALTERNATE.md), which adds a temperature display and alarm. They have the same shape seen from below. Either one hangs under the Spike Solo controller on two aluminum brackets, with adhesive between the box and the controller. **Nothing is drilled in the Solo.**

The **body** of the box follows the Solo's sloped underside, so it looks like part of the Solo. Behind it, two level **legs** run back under the Solo's plastic mount to the brackets. The space between the legs is open, so that your hand can reach the Solo's own on/off switch. Each leg ends in a **flange** that covers its bracket.

| Size | Primary box | Alternate box |
| :--- | :--- | :--- |
| Body, sloped 15.1° | 200 mm wide, 90 mm deep, **43 mm tall** | 200 mm wide, 90 mm deep, **72 mm tall** |
| Whole box, with legs and flanges | 216 mm wide, 132 mm deep | The same |
| Opening between the legs | 100 mm wide at the body, 114 mm at the brackets, and 40 mm deep | The same |
| Lowest edge, below the Solo's lower front edge | About 68 mm | About 97 mm |
| Brackets | 9-3/4" long | 10-7/8" long |

![The enclosure under the Solo, from below and from the side](enclosure/solo-enclosure.png)

**Check first that you can reach the Solo's switch.** Its position wasn't measured. The [paper model](#primary-box) shows whether your hand fits.

## Layout

| Place | Primary box | Alternate box |
| :--- | :--- | :--- |
| Front, left to right | Power light, FLOAT ALARM switch, alarm | FLOAT ALARM switch above TEMP ALARM switch, alarm, temperature meter |
| Left rear corner | Power switch | Power switch |
| Back of the body, beside the left leg | Float cable, 12 VDC cable | Float cable and temperature probe cable, with the 12 VDC cable below them |
| Floor | Drain hole | Drain hole |

* **Power switch:** a sealed snap-in rocker with no lamp. It is well away from the front switches, so nobody turns the box off by mistake while reaching to silence the alarm.
* **Height:** each box is as low as the longest part on its front panel allows, because the box's top slopes down behind it.
  * **Primary box:** the alarm is 45 mm deep and sits level. At 43 mm tall, it just clears the sloped top, and its wires just clear the relay's socket behind it. At 42 mm they would touch.
  * **Alternate box:** the meter is 75 mm deep, so the front must be 72 mm tall for the meter to sit level and halfway up. The relay fits under it.
* **Cables:** they leave through cable glands at the back and hang down below the box. Their connectors are at the ends of the cables. Each connector has a different number of pins, so none fits the wrong cable: 2 for the float, 3 for 12 VDC and 4 for the temperature probe. On the alternate box, cut the cables to different lengths so that the connectors don't crowd each other. Everything is close to the left leg, which leaves the rest of the opening clear.
* **Drips:** let each cable hang in a loop below its gland. The drain hole is at the back, where the floor is lowest, and each hollow leg has a small one too.
* **Alarm:** an Auber FLBuz-12 flashing buzzer: 16 mm hole, 19.2 mm front, 45 mm deep behind the panel. It is rated 85 dB at 10 cm, quieter than a siren, but the author has used it before and found it loud enough.
* **Hood:** front, sides, back, top and legs, in one piece. It holds every switch, light and cable. Its flanges screw to the brackets from the front.
* **Labels:** every switch, light and cable is named in lettering cut 0.6 mm into the hood. To make the lettering stand out on a black box, fill it with thinned white paint and wipe the surface clean. Try this on a scrap print first: layer lines can carry thin paint past the edges of the letters.
* **Tray:** the floor of the body, carrying the electronics. Nothing is mounted through it. Six M3 screws from below release it, so the box opens while it stays on the Solo.

In the pictures of the insides, the blocks and cylinders show the space each part needs, not its real shape.

### Primary Box

**Try it on paper first.** [`primary-paper-model.pdf`](enclosure/primary/primary-paper-model.pdf) is a full-size model of the outside of this box to cut out, fold and glue. Print it at 100% on US Letter paper. Its first page lists what to try, starting with reaching the Solo's switch. The alternate box has the same shape from below, but reaches 29 mm lower. To see both fronts at full size, print [`front-panels.pdf`](enclosure/front-panels.pdf) at 100%.

![Primary box under a stand-in for the Solo controller](enclosure/primary/primary-front.png)

![Inside of the primary box, with the hood lifted and each part labelled](enclosure/primary/primary-inside.png)

![The primary box from below and behind](enclosure/primary/primary-below.png)

* **Relay:** the socket lies on its side against an upright at the back, with the relay pointing forward, between the switch and the alarm. Screw it to the upright through the two diagonal holes, which match Omron's PYF08A and PYFZ-08, using M3 screws and nuts long enough for your socket. Or use cable ties: pass each one through a slot in the upright, around the socket, and back through the gap under it.
* **Front panel:** the power light, switch and alarm are 53 mm apart, center to center. Their names are above them.
* **Alarm wires:** the two wires pass over the relay's socket, so keep them flat. If your alarm has push-on terminals, use right-angle ones or solder the wires.
* **Splash delay:** the capacitor lies front to back in a printed cradle at the right. Pass a cable tie through the tunnel under the cradle and around the capacitor. R1 and D3 lie at the back left.
* **Lever connectors:** they lie on the floor. The ground junction is toward the back left, with connector A to its right. The +12 V junction and D1's two 2-way connectors are in front of them. Connector B is on the other side of the relay, under the alarm. Hold them with double-sided foam tape.

### Alternate Box

![Alternate box under a stand-in for the Solo controller](enclosure/alternate/alternate-front.png)

![Inside of the alternate box, with the hood lifted and each part labelled](enclosure/alternate/alternate-inside.png)

![The alternate box from below and behind](enclosure/alternate/alternate-below.png)

* **Relay:** mounted the same way as in the primary box. It is under the meter.
* **Switches:** one above the other, 28 mm apart, each with its name and OFF and ON above it. FLOAT ALARM is the upper one. The alarm is about 27 mm to the right of their centers.
* **Meter:** it slides in from the front, and its own clip holds it from behind. The gaps between the alarm and the meter, and from the meter to the end of the front, are about 16 mm.
* **Splash delay:** the capacitor stands in a printed cup at the right, leads up, with a drop of silicone to hold it. R1 and D3 lie beside the relay.
* **Lever connectors:** they lie on the floor at the left. The ground junction is toward the back, with connector A to its right and connector B to its left. The +12 V junction and D1's two 2-way connectors are in front of them, under the switches and alarm. Hold them with double-sided foam tape.

## How the Halves Join

The tray lifts straight up into the hood from below. Then six M3 × 10 screws go up through its floor, square to its slope, into heat-set inserts in the hood's bosses. There are no clips or glue between the halves, and the hood stays on the Solo. Ledges along the front and back of the hood stop the floor being pushed in.

![Primary box: the tray straight below the hood, with its six screws](enclosure/primary/primary-assembly.png)

![Alternate box: the tray straight below the hood, with its six screws](enclosure/alternate/alternate-assembly.png)

The first slice below runs through a flange, its bracket and two bracket screws, and the second through a tray screw. They are drawn for the primary box; the alternate box is joined the same way. The 0.3 mm gap under each boss closes as its screw is tightened, so stop when the floor touches the boss.

![Slices through the bracket screws and through a tray screw](enclosure/joint.png)

## Strength

The printed parts alone:

![Primary box hood and tray, empty, seen from inside](enclosure/primary/primary-structure.png)

![Alternate box hood and tray, empty, seen from inside](enclosure/alternate/alternate-structure.png)

**Both boxes should be strong enough for normal use.** This comes from a computer stress analysis (finite element), not a test of a printed box. It assumes solid PETG at room temperature. Printed PETG typically breaks at about 40 MPa, or roughly half that where the pull separates its layers. [`stress_enclosure.py`](../tools/enclosure/stress_enclosure.py) reproduces the table.

| Load | Part | Peak tension | Peak across layers | Movement |
| :--- | :--- | :---: | :---: | :---: |
| 10 kg pulling down on the front edge | Primary hood | 17 MPa | 10 MPa | 4.1 mm |
| | Alternate hood | 15 MPa | 11 MPa | 3.0 mm |
| 10 kg hanging from the tray screws | Primary hood | 9 MPa | 5 MPa | 1.5 mm |
| | Alternate hood | 9 MPa | 6 MPa | 1.1 mm |
| 5 kg pushing on the FLOAT ALARM switch | Primary hood | 6 MPa | 5 MPa | 1.3 mm |
| | Alternate hood | 6 MPa | 5 MPa | 0.5 mm |
| 10 kg pushing on one side | Primary hood | 2 MPa | 1 MPa | 0.4 mm |
| | Alternate hood | 2 MPa | 1 MPa | 0.5 mm |
| 5 kg pulling down on the float cable | Primary hood | 3 MPa | 2 MPa | 0.3 mm |
| | Alternate hood | 3 MPa | 2 MPa | 0.3 mm |
| 5 kg pushing up under one leg | Primary hood | 2 MPa | 1 MPa | 0.2 mm |
| | Alternate hood | 1 MPa | 1 MPa | 0.1 mm |
| 5 kg pushing on the power switch | Primary hood | 5 MPa | 2 MPa | 0.6 mm |
| | Alternate hood | 5 MPa | 3 MPa | 0.7 mm |
| 5 kg pushing on the TEMP ALARM switch | Alternate hood | 11 MPa | 6 MPa | 2.5 mm |
| 10 kg pushing up on the middle of the floor | Primary tray | 13 MPa | 8 MPa | 1.8 mm |
| | Alternate tray | 13 MPa | 8 MPa | 1.8 mm |
| 5 kg pushing up on the front edge of the floor | Primary tray | 10 MPa | 4 MPa | 1.3 mm |
| | Alternate tray | 10 MPa | 3 MPa | 1.5 mm |
| 5 kg pushing up on the back edge of the floor | Primary tray | 9 MPa | 6 MPa | 1.2 mm |
| | Alternate tray | 9 MPa | 6 MPa | 1.2 mm |
| 5 kg pushing the relay socket's upright backward | Primary tray | 8 MPa | 7 MPa | 0.8 mm |
| | Alternate tray | 8 MPa | 7 MPa | 0.8 mm |

* **The hood is worked out without help from the adhesive or the Solo.** It hangs only from its four bracket screws, so it should hold even if the adhesive lets go.
* **Brackets:** by hand calculation, 10 kg on the front edge takes 1/8" 6061-T6 aluminum to about a third of the stress that would bend it for good. Don't use thinner bar or a softer alloy.
* **Heat:** plastic weakens as it warms, so the margins are smaller near a hot kettle.
* **Not checked:** the Solo's own mount, the plate and the arm, which also carry the box's weight.

## Files

Each box has its own folder with everything needed to print it, as STL and STEP, and its pictures:

| Folder | File | Use |
| :--- | :--- | :--- |
| [`enclosure/primary/`](enclosure/primary/) | `primary-hood`, `primary-tray` | Primary box |
| | `primary-side-gauge` | A thin frame the shape of the box seen from the side, to check the space under the Solo |
| | `primary-front-gauge` | Its front panel alone, to try the power light, switch and alarm |
| | `primary-rear-gauge` | The walls around the cable glands and the power switch, to try those parts |
| [`enclosure/alternate/`](enclosure/alternate/) | `alternate-hood`, `alternate-tray`, and the same three gauges | Alternate box |
| [`enclosure/`](enclosure/) | `outline-gauge` | For both boxes. A thin frame the shape of the Solo's sloped underside: its edges should line up with the Solo's all round. Its shorter angled edges go at the front |
| | `mount-gauge` | For both boxes. The same for the plastic mount behind the controller, with its wider edge at the back |
| | `angle-gauge` | For both boxes. Checks the angle between the Solo's front face and underside: it should touch both with no gap |
| | [`solo-mounting.drawio`](enclosure/solo-mounting.drawio) | Drawing of the Solo's underside, the enclosure and the brackets, with dimensions |

**Try the gauges on paper first:** [`gauges-full-size.pdf`](enclosure/gauges-full-size.pdf) has all three at full size to cut out. It also has a side gauge, which rests against the mounting plate and checks the 15.1° slope.

The Solo's front face leans forward about 3.4° at the top, so it and the sloped underside open 18.5° past square. The box's own front is upright, so it doesn't follow this lean.

**Print the three gauges first.** They are quick to print, and they show whether the box will fit your Solo.

![The three gauges, alone and held against the Solo](enclosure/gauges.png)

### Gauges for Your Box

The three gauges above fit both boxes. Each box has three more of its own, for its height and its panel parts. They are cut from the hood's model, so their openings match it.

![The primary box's three gauges, and where each is used](enclosure/primary/primary-gauges.png)

![The alternate box's three gauges, and where each is used](enclosure/alternate/alternate-gauges.png)

Print all three lying flat as they come, without supports, in the material and with the settings you'll use for the hood. Hole sizes depend on both. For the primary box they use about 36 cm³ of plastic, against 175 cm³ for the hood. For the alternate box, it's about 50 cm³ against 240 cm³.

1. **Side gauge:** leave the Solo on its mount. Stand the gauge on edge under it, with its sloped part under the Solo's sloped face, and push it up until it touches. Its back edge should line up with the rear face of the plastic mount.
   * It should touch the sloped face and the mount with no gap.
   * Its lower edge is the bottom of the box. Check that there is room for it, and for the cables, which hang lower still.
   * Try it on both sides of the Solo's on/off switch, and check that your hand can still reach the switch.
2. **Front gauge:** fit the front panel's parts.
   * Each should go in without force, and its nut or clip should hold on the 3 mm panel.
   * The nuts shouldn't cover the lettering. On the alternate box, the two switches shouldn't touch each other behind the panel.
   * **On the primary box, measure the alarm's nut.** There is room for one up to 22 mm across.
   * Flip each lever. Your fingers should clear the alarm.
   * Hold it under the Solo's front edge to see how the box will look.
3. **Rear gauge:** the plain side is the inside. Fit the cable glands and the power switch from the outside.
   * The rocker's clips should catch on the thinner wall around its opening.
   * Tighten the gland nuts. There should be room to turn each one beside its neighbor: about 3 to 4 mm is left between them. Then try a real cable in each.

If a part doesn't fit, change its setting at the top of `make_enclosure.py`, run the script again and reprint that gauge. **The gauges don't check depth.** Measure that too: the alarm and its wires on the primary box, and the meter, its clip and its wires on the alternate box. See [Limits](#limits).

The dimensions are settings at the top of [`make_enclosure.py`](../tools/enclosure/make_enclosure.py). Each time it runs, it checks for collisions and that the tray can go straight up into the hood.

## Hardware

The electrical parts are in the [primary parts list](HARDWARE.md#5-complete-bill-of-materials-bom) and the [alternate design's changes to it](ALTERNATE.md#parts-to-change). The box itself also needs:

| Part | Primary box | Alternate box | Use |
| :--- | :---: | :---: | :--- |
| M3 heat-set inserts, for 4.0 mm holes, up to 6 mm long | 6 | 6 | Hood |
| M3 × 10 screws | 6 | 6 | Tray to hood |
| M3 screws and nuts, length to suit the socket | 2 | 2 | Relay socket, unless you use cable ties |
| Silicone sealant | None | A little | Capacitor |
| Aluminum brackets, 1/8" 6061-T6: 9-3/4" long for the primary box, 10-7/8" for the alternate box. One 1/8 × 2 × 24" bar makes both of a pair | 2 | 2 | See [Brackets](#brackets) |
| M4 × 8 flanged button-head screws (ISO 7380-2, head about 9.4 mm wide), and medium threadlocker | 4 | 4 | Hood to the threaded brackets |
| Cable glands, PG7 nylon with nuts, for 3 to 6.5 mm cable, 12.7 mm hole. An example is [Pro Power PP001694](https://uk.farnell.com/pro-power/pp001694/cable-gland-nylon-3mm-6-5mm-grey/dp/2843061) | 2 | 3 | Float cable; 12 VDC cable; temperature probe cable |
| Foam mounting tape, about 1 mm thick, rated for at least 90°C (194°F), such as 3M VHB 5952 | A strip or two | A strip or two | Between the hood and the Solo |
| Double-sided foam tape; cable ties | A few | A few | Lever connectors; the primary box's capacitor; relay socket, if not screwed on |

**Don't use longer M4 screws.** Longer ones would press against the mounting plate. You also need an M4 × 0.7 tap, a 3.3 mm drill bit and a 2.5 mm hex key. There are about 65 mm clear in front of each screw.

## Printing

* **Material:** PETG or ASA. PLA can soften near hot kettles and steam.
* **Size:** the hood needs a print area of at least 216 × 151 mm, and a height of at least 52 mm for the primary box or 80 mm for the alternate box. Check with whoever prints it.
* **Orientation:** the STL files are already turned for printing. The hood prints upside down, with its sloped top on the bed. Use at least 4 walls.
* **Supports:** the hood needs them under the legs, whose level tops sit up to 8 mm above the bed. On the alternate hood, also support the edge of the meter opening.

## Brackets

![The two brackets, with dimensions](enclosure/solo-brackets.png)

Each bracket is a flat bar, 2" wide and 1/8" thick: **9-3/4" long for the primary box, or 10-7/8" for the alternate box.** The length matches the bottom of the box's flanges to within about 1 mm, and the holes are the same. The bars have their corners rounded to match the feet of the Solo's own bracket. Each fits between the Solo's own bracket and the mounting plate on the arm. It has the same holes as the Solo's bracket, and extends 1-3/4" (primary box) or 2-7/8" (alternate box) below it to hold the box. The mounting plate reaches about 0.8" below the Solo's plastic mount, so it covers the back of the upper box holes. That's why the holes are threaded: the screws go in from the front, through the flanges, and **the plate isn't drilled**.

The picture above is not full size. To check the holes on paper first, print [`brackets-full-size.pdf`](enclosure/brackets-full-size.pdf) at 100%: page 1 shows both brackets in position, and page 2 has a copy of each to cut out. The alternate box's brackets are too long for the paper, so page 2 also has an end piece to glue to each.

1. Cut the bar into two lengths: 9-3/4" for the primary box, or 10-7/8" for the alternate box. Drill the brackets as mirror images: mark the keyholes and plate holes directly from the Solo's bracket.
2. Print the hood, then mark the four box holes at the middle of the slots in its flanges. Its top should sit 1 mm below the mount, to leave room for the adhesive.
3. Drill the box holes 3.3 mm and tap them M4 × 0.7, square to the bracket.
4. Round all four corners with a file, to about a 3/8" radius. That was estimated from a photo, so it's best to trace a corner of the Solo's own foot. The outer lower corner of each printed flange is rounded to match. Deburr every edge and hole.
5. Screw the empty hood to the brackets on the bench. No screw should stick out of the back of a bracket. If one does, file its end flush.

The plate bolts must be longer by the thickness of the bracket.

## Assembly

1. Press the heat-set inserts into the hood with a soldering iron.
2. Fit the switches, the alarm, and the power light or meter to the hood. The power switch snaps in from outside.
3. Pass each cable through its gland, leaving about 6" (15 cm) outside or whatever length suits you, and tighten the gland on the cable. Fit the connector to the outside end. For the 12 VDC cable, see [Power connector](HARDWARE.md#power-connector).
4. Fit the electronics to the tray. Screw or tie the socket to the upright, plug in the relay after the coil check in step 6, fix the capacitor in its cradle or cup, and tape down the lever connectors.
5. Connect the wires, following the wire list for the [primary box](HARDWARE.md#panel-wiring) or the [alternate box](ALTERNATE.md#panel-wiring). Every part except the electronics is on the hood, so leave enough slack to lower the tray. Extra wire can go in the hollow legs.
6. **Test before closing.** Do steps 1–6 of the [checklist](HARDWARE.md#6-assembly--verification-checklist), which need the box open. For the alternate box, also see its [extra steps](ALTERNATE.md#extra-checklist-steps).
7. Tuck the wires clear of the switches, the relay and the alarm, raise the tray straight up into the hood and fit the six screws from below. They go in square to the sloped floor. Now mount the box.

## Mounting It on the Solo

**Unplug the Solo first.** You don't need to open it.

1. Take the controller off the mounting plate. Put the brackets between the Solo's bracket and the plate, hang the controller again and tighten the plate bolts.
2. **Try the fit without adhesive,** with the empty hood if you can, before you build the box into it. Hold it under the Solo and start the two lower M4 screws from the front, then the two upper ones. Push it up: it should follow the Solo's outline with an even gap of about 1 mm. The slots in its flanges let it move about 1 mm up or down. Take it off again.
3. Clean both surfaces and put the foam tape on the hood's sloped top. Leave the tape's liner on for now.
4. Put threadlocker on the four screws. Peel off the liner, and hold the box **about 1 mm low** so the tape doesn't touch the Solo. Start all four screws, but leave them loose.
5. Push the box up firmly onto the Solo, then tighten the screws gently. The hood is plastic, so stop when they are snug.
6. Check that you can reach the Solo's on/off switch, and that no cable is in the way.

To take the box off later, undo the four screws at the front of the flanges and cut the tape. The controller can stay on the plate. To open it, just remove the tray.

The two boxes use the same holes, so either fits either pair of brackets. On the longer pair, the brackets show about 29 mm below the primary box. On the shorter pair, the alternate box's flanges reach about 29 mm below them. No wires pass between the box and the Solo, and the detector keeps its own 12 VDC adapter.

## Limits

* **Not IP65.** The hood overhangs the tray and the floor has a drain hole, but a printed box isn't sealed against spray.
* **Warmth:** the box covers the Solo's sloped underside, which has no openings. Check that the underside stays below about 50°C (122°F) after an hour of heating.
* **Space below:** the cables and their connectors hang under the box, so leave room for them.
* **Measure the front switch before printing a hood.** Both boxes use Daier ASW-07D-2 toggles in 12.2 mm holes, with bodies 28.3 × 16 mm and 27 mm deep, plus 10 mm for wires. A 14 mm nut is assumed. A nut or rubber boot wider than about 17 mm would cover the lettering. For another switch, change the `SWITCH` settings in `make_enclosure.py`.
* **The front switches aren't sealed.** They are rated only IP40, so keep splashes off them, or fit clear rubber boots that let the lamps show.
* **Primary box: measure the alarm and the power light before printing its hood.** This box is as low as it is because the alarm fits with little to spare: about 0.4 mm over its rear end, and 0.3 mm between its wires and the relay's socket. The hood assumes that the alarm is 45 mm deep, with a nut up to 22 mm across and 4 mm thick, and wires that lie flat, no more than 4 mm high. The light is assumed to have a 14 mm nut and to be 28 mm deep with its leads. If your alarm is deeper, raise the first number in `HEIGHTS` and the last in `PRIMARY_FRONT` in `make_enclosure.py`, by the same amount; for a much taller box, lengthen its brackets too. Change the `ALARM` and `LED` settings to match your parts, then run it again to check for collisions.
* **Measure the power switch before printing a hood.** Its opening is 13.2 × 19.4 mm, for a rocker with a 13 × 19.2 mm cutout, in wall thinned to 2 mm so the clips can catch. The suggested [E-Switch RCA1913F1ABLKBLKWHT3](https://www.e-switch.com/product/rca1913-series-sealed-power-rocker-switch/) is sealed (IP68); the joint around it may need a little silicone. Its depth, 32 mm with wires, is assumed. For another switch, change the `ROCKER` settings in `make_enclosure.py`.
* **Alternate box: measure the meter before printing its hood.** Its opening is 45.2 × 22.4 mm, for an [Auber SYL-1612B](https://www.auberins.com/index.php?main_page=product_info&products_id=83) with a 45 × 22 mm cutout. Only about 0.6 mm is left between its top rear edge and the sloped top, if all of its 75 mm is behind the panel. The size of its clip and the 10 mm for its wires are assumed. If yours differ, change the `METER` settings in `make_enclosure.py`.
* **Measure the capacitor before printing a tray.** The primary box's cradle and the alternate box's cup both fit one 18 mm across and 36 mm long. If yours differs, change `CAP_D` and `CAP_L`.
* **Part sizes are typical values.** Check the parts you buy: a relay socket up to 72 mm long, 23 mm wide and 31.5 mm deep, standing no more than 64 mm from the upright with its relay fitted; and PG7 cable glands in 12.7 mm holes, up to 17.4 mm across the corners.
