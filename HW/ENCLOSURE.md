# 3D-Printed Enclosures (Draft)

**Status:** draft. The Solo controller's underside has been measured, but nothing has been printed. Work through [the checks in HARDWARE.md](HARDWARE.md#2-fit-under-the-spike-solo-controller) before printing a hood or cutting the brackets.

There are two boxes: one for the main [relay design](HARDWARE.md) and one for the optional [Arduino upgrade](ARDUINO_UPGRADE.md). They have the same shape seen from below, but the relay box is 20 mm taller, to make room for its temperature meter. Either one hangs under the Spike Solo controller on two aluminum brackets, with adhesive between the box and the controller. **Nothing is drilled in the Solo.**

The **body** of the box follows the Solo's sloped underside, so it looks like part of the Solo. Behind it, two level **legs** run back under the Solo's plastic mount to the brackets. The space between the legs is open, so that your hand can reach the Solo's own on/off switch. Each leg ends in a **flange** that covers its bracket.

| Size | Relay box | Arduino box |
| :--- | :--- | :--- |
| Body, sloped 15.1° | 200 mm wide, 90 mm deep, **72 mm tall** | 200 mm wide, 90 mm deep, **52 mm tall** |
| Whole box, with legs and flanges | 216 mm wide, 132 mm deep | The same |
| Opening between the legs | 100 mm wide at the body, 114 mm at the brackets, and 40 mm deep | The same |
| Lowest edge, below the Solo's lower front edge | About 97 mm | About 77 mm |
| Brackets | 10-7/8" long | 10" long |

![The enclosure under the Solo, from below and from the side](enclosure/solo-enclosure.png)

**Check first that you can reach the Solo's switch.** Its position wasn't measured. The [paper model](#arduino-box) shows whether your hand fits.

## Layout

| Place | Relay box | Arduino box |
| :--- | :--- | :--- |
| Front, left to right | FLOAT ALARM switch above TEMP ALARM switch, alarm, temperature meter | ARM switch, alarm, temperature display |
| Left rear corner | Power switch | Power switch, USB port |
| Right rear corner | None | Temperature offset rocker |
| Back of the body, beside the left leg | 12 VDC jack, float cable, temperature probe cable | The same |
| Floor | Drain hole | Drain hole |

* **Power switch:** a sealed snap-in rocker with no lamp. It is well away from the front switches, so nobody turns the box off by mistake while reaching to silence an alarm.
* **Height:** the temperature display sets it on both boxes. The relay box's meter is 75 mm deep, and the box's top slopes down behind it, so the front must be 72 mm tall for the meter to sit level and halfway up. The relay fits under it.
* **Cables:** the float and temperature probe cables leave through cable glands at the back and hang down below the box. Their connectors are at the ends of the cables. The 12 VDC jack is centered between the two glands, and lower, so that its plug passes between the cables. All three are close to the left leg, which leaves the rest of the opening clear.
* **Drips:** let each cable hang in a loop below its gland. The drain hole is at the back, where the floor is lowest, and each hollow leg has a small one too.
* **Alarm:** an Auber FLBuz-12 flashing buzzer: 16 mm hole, 19.2 mm front, 45 mm deep behind the panel. It is rated 85 dB at 10 cm, quieter than a siren, but the author has used it before and found it loud enough.
* **Hood:** front, sides, back, top and legs, in one piece. It holds every switch, light and cable. Its flanges screw to the brackets from the front.
* **Labels:** every switch, light, port and cable is named in lettering cut 0.6 mm into the hood. To make the lettering stand out on a black box, fill it with thinned white paint and wipe the surface clean. Try this on a scrap print first: layer lines can carry thin paint past the edges of the letters.
* **Tray:** the floor of the body, carrying the electronics. Nothing is mounted through it. Six M3 screws from below release it, so the box opens while it stays on the Solo.

In the pictures of the insides, the blocks and cylinders show the space each part needs, not its real shape.

### Relay Box

![Relay box under a stand-in for the Solo controller](enclosure/relay/relay-front.png)

![Inside of the relay box, with the hood lifted and each part labelled](enclosure/relay/relay-inside.png)

![The relay box from below and behind](enclosure/relay/relay-below.png)

* **Relay:** the socket lies on its side against an upright at the back, with the relay pointing forward, under the meter. Screw it to the upright through the two diagonal holes, which match Omron's PYF08A and PYFZ-08, using M3 screws and nuts long enough for your socket. Or use cable ties: pass each one through a slot in the upright, around the socket, and back through the gap under it.
* **Switches:** one above the other, 28 mm apart, each with its name and OFF and ON above it. FLOAT ALARM is the upper one. The alarm is about 27 mm to the right of their centers.
* **Meter:** it slides in from the front, and its own clip holds it from behind. The gaps between the alarm and the meter, and from the meter to the end of the front, are about 16 mm.
* **Splash delay:** the capacitor stands in a printed cup at the right, leads up, with a drop of silicone to hold it. R1 and D3 lie beside the relay.
* **Lever connectors:** they lie on the floor at the left. The ground junction is toward the back, with connector A to its right and connector B to its left. The +12 V junction and D1's two 2-way connectors are in front of them, under the switches and alarm. Hold them with double-sided foam tape.

### Arduino Box

**Try it on paper first.** [`arduino-paper-model.pdf`](enclosure/arduino/arduino-paper-model.pdf) is a full-size model of the outside of this box to cut out, fold and glue. Print it at 100% on US Letter paper. Its first page lists what to try, starting with reaching the Solo's switch. The relay box has the same shape from below, but reaches 20 mm lower. To see how its taller front looks, print [`front-panels.pdf`](enclosure/front-panels.pdf) at 100%.

![Arduino box under a stand-in for the Solo controller](enclosure/arduino/arduino-front.png)

![Inside of the Arduino box, with the hood lifted and each part labelled](enclosure/arduino/arduino-inside.png)

![The Arduino box from below and behind](enclosure/arduino/arduino-below.png)

![The right side of the Arduino box, with the offset rocker at the rear corner](enclosure/arduino/arduino-right.png)

* **Controller PCB:** it sits on four standoffs, with its screw terminals and the Nano's USB end facing the back. The jumper that sets °F or °C is on the board, so set it before you fit the floor.
* **Display:** it sits behind a clear window, held by two `display-clamp` bars. They press on the top and bottom edges of its board, near the corners, and leave its chip and connectors clear. **Measure your display first:** from the front of the LED module to the back of the board. The draft assumes 9.6 mm; if yours differs, change `DISPLAY_STACK` in `make_enclosure.py`.
* **Front panel:** the gaps between the ARM switch, the alarm and the display, and to the ends of the front, are all 15.4 mm.
* **Room behind the PCB:** there are only about 10 mm behind the screw terminals and 23 mm behind the Nano. A straight USB plug doesn't fit there: **the plug at the Nano must be a right-angle one**. See [the USB cable](ARDUINO_UPGRADE.md#programming-port-panel-mount-usb-mini-b). Spare cable can be tucked into the hollow left leg.

## How the Halves Join

The tray lifts straight up into the hood from below. Then six M3 × 10 screws go up through its floor, square to its slope, into heat-set inserts in the hood's bosses. There are no clips or glue between the halves, and the hood stays on the Solo. Ledges along the front and back of the hood stop the floor being pushed in.

![Relay box: the tray straight below the hood, with its six screws](enclosure/relay/relay-assembly.png)

![Arduino box: the tray straight below the hood, with its six screws](enclosure/arduino/arduino-assembly.png)

The first slice below runs through a flange, its bracket and two bracket screws, and the second through a tray screw. Both are the same on the two boxes. The 0.3 mm gap under each boss closes as its screw is tightened, so stop when the floor touches the boss.

![Slices through the bracket screws and through a tray screw](enclosure/joint.png)

## Strength

The printed parts alone:

![Relay box hood and tray, empty, seen from inside](enclosure/relay/relay-structure.png)

![Arduino box hood and tray, empty, seen from inside](enclosure/arduino/arduino-structure.png)

**Both boxes should be strong enough for normal use.** This comes from a computer stress analysis (finite element), not a test of a printed box. It assumes solid PETG at room temperature. Printed PETG typically breaks at about 40 MPa, or roughly half that where the pull separates its layers. [`stress_enclosure.py`](../tools/enclosure/stress_enclosure.py) reproduces the table. On a finer mesh, the highest stress moved by less than 3 MPa.

| Load | Part | Peak tension | Peak across layers | Movement |
| :--- | :--- | :---: | :---: | :---: |
| 10 kg pulling down on the front edge | Relay hood | 12 MPa | 8 MPa | 2.6 mm |
| | Arduino hood | 13 MPa | 6 MPa | 3.2 mm |
| 10 kg hanging from the tray screws | Relay hood | 7 MPa | 5 MPa | 0.8 mm |
| | Arduino hood | 7 MPa | 3 MPa | 1.0 mm |
| 5 kg pushing on the FLOAT ALARM switch | Relay hood | 6 MPa | 5 MPa | 0.6 mm |
| 5 kg pushing on the TEMP ALARM switch | Relay hood | 11 MPa | 6 MPa | 2.5 mm |
| 5 kg pushing on the ARM switch | Arduino hood | 6 MPa | 4 MPa | 1.1 mm |
| 10 kg pushing on one side | Relay hood | 2 MPa | 1 MPa | 0.5 mm |
| | Arduino hood | 2 MPa | 1 MPa | 0.4 mm |
| 5 kg pushing on the power switch | Relay hood | 5 MPa | 3 MPa | 0.7 mm |
| | Arduino hood | 4 MPa | 3 MPa | 0.4 mm |
| 5 kg pulling down on the float cable | Both hoods | 3 MPa | 2 MPa | 0.2 mm |
| 5 kg pushing up under one leg | Both hoods | 1 MPa | 1 MPa | 0.1 mm |
| 10 kg pushing up on the middle of the floor | Relay tray | 13 MPa | 8 MPa | 1.8 mm |
| | Arduino tray | 14 MPa | 7 MPa | 1.8 mm |
| 5 kg pushing up on the front edge of the floor | Relay tray | 10 MPa | 3 MPa | 1.5 mm |
| | Arduino tray | 12 MPa | 6 MPa | 3.1 mm |
| 5 kg pushing up on the back edge of the floor | Relay tray | 9 MPa | 6 MPa | 1.2 mm |
| | Arduino tray | 10 MPa | 4 MPa | 1.2 mm |
| 5 kg pushing the relay socket's upright backward | Relay tray | 8 MPa | 7 MPa | 0.8 mm |

* **The hood is worked out without help from the adhesive or the Solo.** It hangs only from its four bracket screws, so it should hold even if the adhesive lets go.
* **Brackets:** by hand calculation, 10 kg on the front edge takes 1/8" 6061-T6 aluminum to about a third of the stress that would bend it for good. Don't use thinner bar or a softer alloy.
* **Heat:** plastic weakens as it warms, so the margins are smaller near a hot kettle.
* **Not checked:** the Solo's own mount, the plate and the arm, which also carry the box's weight.

## Files

Each box has its own folder with everything needed to print it, as STL and STEP, and its pictures:

| Folder | File | Use |
| :--- | :--- | :--- |
| [`enclosure/relay/`](enclosure/relay/) | `relay-hood`, `relay-tray` | Relay box |
| | `relay-side-gauge` | Relay box. A thin frame the shape of the box seen from the side, to check the space under the Solo |
| | `relay-front-gauge` | Relay box. Its front panel alone, to try the switches, alarm and meter |
| | `relay-rear-gauge` | Relay box. The walls around the cable glands, 12 VDC jack and power switch, to try those parts |
| [`enclosure/arduino/`](enclosure/arduino/) | `arduino-hood`, `arduino-tray`, `display-clamp` | Arduino box, for the 98 × 64 mm controller PCB (revision 4) |
| [`enclosure/`](enclosure/) | `outline-gauge` | For both boxes. A thin frame the shape of the Solo's sloped underside: its edges should line up with the Solo's all round. Its shorter angled edges go at the front |
| | `mount-gauge` | For both boxes. The same for the plastic mount behind the controller, with its wider edge at the back |
| | `angle-gauge` | For both boxes. Checks the angle between the Solo's front face and underside: it should touch both with no gap |
| | [`solo-mounting.drawio`](enclosure/solo-mounting.drawio) | Drawing of the Solo's underside, the enclosure and the brackets, with dimensions |

**Try the gauges on paper first:** [`gauges-full-size.pdf`](enclosure/gauges-full-size.pdf) has all three at full size to cut out. It also has a side gauge, which rests against the mounting plate and checks the 15.1° slope.

The Solo's front face leans forward about 3.4° at the top, so it and the sloped underside open 18.5° past square. The box's own front is upright, so it doesn't follow this lean.

**Print the three gauges first.** They are quick to print, and they show whether the box will fit your Solo.

![The three gauges, alone and held against the Solo](enclosure/gauges.png)

### Relay Box Gauges

The three gauges above fit both boxes. The relay box has three more of its own, for its taller body and its panel parts. They are cut from the hood's model, so their openings match it.

![The relay box's three gauges, and where each is used](enclosure/relay/relay-gauges.png)

Print all three lying flat as they come, without supports, in the material and with the settings you'll use for the hood. Hole sizes depend on both. They use about 50 cm³ of plastic, against 240 cm³ for the hood.

1. **Side gauge:** leave the Solo on its mount. Stand the gauge on edge under it, with its sloped part under the Solo's sloped face, and push it up until it touches. Its back edge should line up with the rear face of the plastic mount.
   * It should touch the sloped face and the mount with no gap.
   * Its lower edge is the bottom of the box. Check that there is room for it, and for the cables, which hang lower still.
   * Try it on both sides of the Solo's on/off switch, and check that your hand can still reach the switch.
2. **Front gauge:** fit the two switches, the alarm and the meter.
   * Each should go in without force, and its nut or clip should hold on the 3 mm panel.
   * The switch nuts shouldn't cover the lettering, and the two switches shouldn't touch each other behind the panel.
   * Flip both levers. Your fingers should clear the alarm.
   * Hold it under the Solo's front edge to see how the box will look.
3. **Rear gauge:** the plain side is the inside. Fit the two cable glands, the jack from the inside and the power switch from the outside.
   * The rocker's clips should catch on the thinner wall around its opening, and the jack's flange should sit in its pocket.
   * Tighten both gland nuts, then plug in the adapter. The plug should pass between the cables.

If a part doesn't fit, change its setting at the top of `make_enclosure.py`, run the script again and reprint that gauge. **The gauges don't check depth.** Measure the meter, its clip and its wires too: only about 0.6 mm is left between the meter's top rear edge and the sloped top. See [Limits](#limits).

The dimensions are settings at the top of [`make_enclosure.py`](../tools/enclosure/make_enclosure.py). Each time it runs, it checks for collisions and that the tray can go straight up into the hood.

## Hardware

The electrical parts are in the [main parts list](HARDWARE.md#5-complete-bill-of-materials-bom) and the [upgrade parts list](ARDUINO_UPGRADE.md#4-upgrade-parts). The box itself also needs:

| Part | Relay box | Arduino box | Use |
| :--- | :---: | :---: | :--- |
| M3 heat-set inserts, for 4.0 mm holes, up to 6 mm long (up to 5 mm for the PCB) | 6 | 10 | Hood; PCB standoffs |
| M3 × 10 screws | 6 | 6 | Tray to hood |
| M3 × 6 screws | 0 | 4 | PCB to standoffs |
| M2.5 heat-set inserts, for 3.5 mm holes, and M2.5 × 8 screws | 0 | 4 | Two display clamps |
| M3 screws and nuts, length to suit the socket | 2 | 0 | Relay socket, unless you use cable ties |
| Silicone sealant | A little | A little | Capacitor; display window |
| Aluminum brackets, 1/8" 6061-T6: 10-7/8" long for the relay box, 10" for the Arduino box. One 1/8 × 2 × 24" bar makes both of a pair | 2 | 2 | See [Brackets](#brackets) |
| M4 × 8 flanged button-head screws (ISO 7380-2, head about 9.4 mm wide), and medium threadlocker | 4 | 4 | Hood to the threaded brackets |
| Cable glands, PG7 nylon with nuts, for 3 to 6.5 mm cable, 12.7 mm hole. An example is [Pro Power PP001694](https://uk.farnell.com/pro-power/pp001694/cable-gland-nylon-3mm-6-5mm-grey/dp/2843061) | 2 | 2 | Float cable; temperature probe cable |
| Foam mounting tape, about 1 mm thick, rated for at least 90°C (194°F), such as 3M VHB 5952 | A strip or two | A strip or two | Between the hood and the Solo |
| Clear sheet, 1 mm thick, about 52 × 23 mm | 0 | 1 | Display window |
| Double-sided foam tape; cable ties | A few | 0 | Lever connectors; relay socket, if not screwed on |

**Don't use longer M4 screws.** Longer ones would press against the mounting plate. You also need an M4 × 0.7 tap, a 3.3 mm drill bit and a 2.5 mm hex key. There are about 65 mm clear in front of each screw.

## Printing

* **Material:** PETG or ASA. PLA can soften near hot kettles and steam.
* **Size:** the hood needs a print area of at least 216 × 151 mm, and a height of at least 80 mm for the relay box or 61 mm for the Arduino box. Check with whoever prints it.
* **Orientation:** the STL files are already turned for printing. The hood prints upside down, with its sloped top on the bed. Use at least 4 walls.
* **Supports:** the hood needs them under the legs, whose level tops sit up to 8 mm above the bed. On the relay hood, also support the edge of the meter opening. On the Arduino hood, also support the display clamp posts and the top of the display opening.

## Brackets

![The two brackets, with dimensions](enclosure/solo-brackets.png)

Each bracket is a flat bar, 2" wide and 1/8" thick: **10-7/8" long for the relay box, or 10" for the Arduino box.** The length matches the bottom of the box's flanges, and the holes are the same. The bars have their corners rounded to match the feet of the Solo's own bracket. Each fits between the Solo's own bracket and the mounting plate on the arm. It has the same holes as the Solo's bracket, and extends 2-7/8" (relay box) or 2" (Arduino box) below it to hold the box. The mounting plate reaches about 0.8" below the Solo's plastic mount, so it covers the back of the upper box holes. That's why the holes are threaded: the screws go in from the front, through the flanges, and **the plate isn't drilled**.

The picture above is not full size. To check the holes on paper first, print [`brackets-full-size.pdf`](enclosure/brackets-full-size.pdf) at 100%: page 1 shows both brackets in position, and page 2 has a copy of each to cut out. The relay box's brackets are too long for the paper, so page 2 also has an end piece to glue to each.

1. Cut the bar into two lengths: 10-7/8" for the relay box, or 10" for the Arduino box. Drill the brackets as mirror images: mark the keyholes and plate holes directly from the Solo's bracket.
2. Print the hood, then mark the four box holes at the middle of the slots in its flanges. Its top should sit 1 mm below the mount, to leave room for the adhesive.
3. Drill the box holes 3.3 mm and tap them M4 × 0.7, square to the bracket.
4. Round all four corners with a file, to about a 3/8" radius. That was estimated from a photo, so it's best to trace a corner of the Solo's own foot. The outer lower corner of each printed flange is rounded to match. Deburr every edge and hole.
5. Screw the empty hood to the brackets on the bench. No screw should stick out of the back of a bracket. If one does, file its end flush.

The plate bolts must be longer by the thickness of the bracket.

## Assembly

1. Press the heat-set inserts into the hood with a soldering iron and, for the Arduino box, into the PCB standoffs.
2. **Arduino box:** print two display clamps. Seal the clear sheet into the pocket behind the display opening with silicone. When it has cured, fit the display and both clamps. Tighten the screws gently.
3. Fit the switches, the alarm and the meter (relay box only) to the hood. The rockers snap in from outside. On the offset rocker, up is **+**.
4. Fit the 12 VDC jack. Pass each probe cable through its gland, leaving about 6" (15 cm) outside or whatever length suits you, and tighten the gland on the cable. Fit the connector to the outside end.
5. Fit the electronics to the tray. **Relay box:** screw or tie the socket to the upright, plug in the relay after the coil check in step 7, stand the capacitor in its cup, and tape down the lever connectors. **Arduino box:** screw down the PCB, and fit the USB port to the hood.
6. Connect the wires, following the wire list for the [relay box](HARDWARE.md#panel-wiring) or the [Arduino box](ARDUINO_UPGRADE.md#panel-wiring). Every part except the electronics is on the hood, so leave enough slack to lower the tray. Extra wire can go in the hollow legs.
7. **Test before closing.** Do the electrical checks that need the box open: steps 1–6 of the [relay checklist](HARDWARE.md#6-assembly--verification-checklist), or steps 1–6 of the [Arduino checklist](ARDUINO_UPGRADE.md#5-assembly--verification-checklist). On the Arduino box, the regulator check must come before the Nano is plugged in, or a fault could destroy it.
8. Tuck the wires clear of the switches and the relay or PCB, raise the tray straight up into the hood and fit the six screws from below. They go in square to the sloped floor. Now mount the box.

## Mounting It on the Solo

**Unplug the Solo first.** You don't need to open it.

1. Take the controller off the mounting plate. Put the brackets between the Solo's bracket and the plate, hang the controller again and tighten the plate bolts.
2. **Try the fit without adhesive,** with the empty hood if you can, before you build the box into it. Hold it under the Solo and start the two lower M4 screws from the front, then the two upper ones. Push it up: it should follow the Solo's outline with an even gap of about 1 mm. The slots in its flanges let it move about 1 mm up or down. Take it off again.
3. Clean both surfaces and put the foam tape on the hood's sloped top. Leave the tape's liner on for now.
4. Put threadlocker on the four screws. Peel off the liner, and hold the box **about 1 mm low** so the tape doesn't touch the Solo. Start all four screws, but leave them loose.
5. Push the box up firmly onto the Solo, then tighten the screws gently. The hood is plastic, so stop when they are snug.
6. Check that you can reach the Solo's on/off switch, and that no cable is in the way.

To take the box off later, undo the four screws at the front of the flanges and cut the tape. The controller can stay on the plate. To open it, just remove the tray.

The two boxes use the same holes, so either fits either pair of brackets. On the longer pair, the brackets show about 20 mm below the Arduino box. On the shorter pair, the relay box's flanges reach about 20 mm below them. No wires pass between the box and the Solo, and the detector keeps its own 12 VDC adapter.

## Limits

* **Not IP65.** The hood overhangs the tray and the floor has a drain hole, but a printed box isn't sealed against spray. On the Arduino box, keep the USB port's dust plug or cover on.
* **On the Arduino box, the ARM lever is close to the alarm.** There are about 26 mm from the switch's centre to the alarm's edge, so check that the lever swings less than that.
* **Warmth:** the box covers the Solo's sloped underside, which has no openings. Check that the underside stays below about 50°C (122°F) after an hour of heating.
* **Space below:** the cables and their connectors hang under the box, so leave room for them.
* **The USB opening fits one cable:** the [Adafruit 3318](https://www.adafruit.com/product/3318). For another, change the `USB` settings in `make_enclosure.py` before printing the Arduino hood. Its own plug is straight, so it also needs a [right-angle adapter](ARDUINO_UPGRADE.md#programming-port-panel-mount-usb-mini-b).
* **Measure the front switches before printing a hood.**
  * **Relay box:** two Daier ASW-07D-2 toggles in 12.2 mm holes, with bodies 28.3 × 16 mm and 27 mm deep, plus 10 mm for wires. A 14 mm nut is assumed. A nut or rubber boot wider than about 17 mm would cover the lettering. For another switch, change the `TOGGLE` settings in `make_enclosure.py`.
  * **Arduino box:** a Daier 16 mm RGB toggle in a 16.2 mm hole, with a round 16 mm body, 29.7 mm deep plus 10 mm for its leads. Its nut size isn't published, so 22 mm across is assumed. A wider nut or bezel would cover the lettering; change `SWITCH_NUT` to suit.
* **The relay box's front switches aren't sealed.** They are rated only IP40, so keep splashes off them, or fit clear rubber boots that let the lamps show.
* **Measure the power switch and the offset rocker before printing a hood.** Both openings are 13.2 × 19.4 mm, for a rocker with a 13 × 19.2 mm cutout, in wall thinned to 2 mm so the clips can catch. The suggested [E-Switch RCA1913F1ABLKBLKWHT3](https://www.e-switch.com/product/rca1913-series-sealed-power-rocker-switch/) is sealed (IP68); the joint around it may need a little silicone. The [offset rocker](ARDUINO_UPGRADE.md#offset-rocker) isn't sealed, so keep splashes off it. Their depth, 32 mm with wires, is assumed. For another switch, change the `ROCKER` settings in `make_enclosure.py`.
* **Measure the meter before printing the relay hood.** Its opening is 45.2 × 22.4 mm, for an [Auber SYL-1612B](https://www.auberins.com/index.php?main_page=product_info&products_id=83) with a 45 × 22 mm cutout. Only about 0.6 mm is left between its top rear edge and the sloped top, if all of its 75 mm is behind the panel. The size of its clip and the 10 mm for its wires are assumed. If yours differ, change the `METER` settings in `make_enclosure.py`.
* **Measure the capacitor before printing the relay tray.** Its cup fits one 18 mm across, and there is room for a length of 36 mm. If yours differs, change `CAP_D` and `CAP_L`.
* **Part sizes are typical values.** Check the parts you buy: a relay socket up to 72 mm long, 23 mm wide and 31.5 mm deep, standing no more than 64 mm from the upright with its relay fitted; PG7 cable glands in 12.7 mm holes, up to 17.4 mm across the corners; and a Switchcraft 721A jack in an 8.2 mm hole, with a pocket inside for its flange.
