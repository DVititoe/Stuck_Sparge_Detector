"""Generate the 3D-printed control box that mounts under a Spike Solo controller.

Usage: python make_enclosure.py [output_dir]     (needs: pip install cadquery)

Axes, in mm, with the box as the brewer sees it:
  x = left to right, y = front face (0) to back, z = up.
Seen from above, the box has the same outline as the underside of the Solo and
its plastic mount. Its top follows them too: sloped under the Solo, then level
under the mount. The box is two parts: a hood (front, sides, back and top),
whose back screws to two aluminum brackets, and a tray (the floor), which
carries the electronics and unscrews from below. See HW/enclosure/solo-mounting.drawio.

Everything on the tray is drawn in the floor's own frame, where the underside
of the floor is z = 0 and y runs back along it. tilt() then slopes it.
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cadquery as cq

IN = 25.4
# ---- Measured on the Solo (also in tools/diagrams/make_solo_drawing.py) -----
FRONT_W, WIDTH = 6.06 * IN, 7.875 * IN       # front and back edges of the Solo's underside; its widest point
FACE_D, SIDE_FLAT = 3.6 * IN, 0.69 * IN      # the underside, front to back; the flat at each side
MOUNT_D, MOUNT_W = 1.56 * IN, 6.63 * IN      # plastic mount behind it: depth, and width at its rear face
ANGLE = 12.0                                 # the underside gets lower toward the back
# ---- Brackets --------------------------------------------------------------
BOLT_SPREAD = 5.7 * IN                       # between the left and right box holes
BOLT_DROP = (0.5 * IN, 1.5 * IN)             # box holes, below the underside of the mount
BRACKET_L, BRACKET_T = 2.0 * IN, 0.125 * IN  # length below the mount, thickness
BRACKET_IN, BRACKET_W = 2.25 * IN, 1.2 * IN    # from the middle of the box to the inner edge; width behind the box
# M4 x 8 flanged button-head screws, from inside the box into threads in the brackets. The mounting plate is
# behind the brackets, so the screws must not be longer. The slots let the hood hang 1 mm low, clear of the
# Solo, until the screws are started; then it is pushed up onto the adhesive.
BOLT_SLOT, BOLT_TRAVEL = 4.5, 1.0            # width, and movement up and down from the middle
BOLT_HEAD, BOLT_HEAD_H, BOLT_L = 9.4, 2.2, 8.0

# ---- Box -------------------------------------------------------------------
HEIGHT = 52.0          # front face height, both boxes; the display and its clamp set this
DEPTH = FACE_D + MOUNT_D
WALL = 3.0
BACK = 5.0             # thicker, because the brackets hold the box by it
TOP = 4.0
FLOOR = 4.0
FIT = 0.3              # gap between hood and tray
GAP = 1.0              # between the box and the Solo, for the adhesive

# ---- Panel holes: check against the parts you buy --------------------------
SWITCH_HOLE = 16.2     # Daier 16 mm RGB toggle, pre-wired
SWITCH_BODY, SWITCH_DEPTH = 16.0, 29.7   # round body; depth includes the nut (1.17 in)
SWITCH_WIRES = 10.0    # room for the leads to bend behind it
ALARM_HOLE = 16.2      # Auber FLBuz-12 flashing buzzer: 19.2 mm front, 45 mm deep
ALARM_FRONT, ALARM_BODY, ALARM_DEPTH = 19.2, 16.0, 45.0
WINDOW = (51.0, 19.6)  # 0.56" 4-digit display
# Power light, relay box only: 8 mm sealed 12 V LED (APEM Q8 or similar). The front, nut and depth with its leads are
# ASSUMED: MEASURE YOURS before printing a hood
LED_HOLE, LED_FRONT, LED_NUT, LED_DEPTH = 8.2, 10.0, 14.0, 28.0
# Front panel positions: ARM switch and alarm (x), and the height of their centre line (z)
RELAY_LED_X = 47.0
RELAY_FRONT = (100.0, 153.0, 26.5)          # with the power light, evenly spaced about the middle
SWITCH_NUT = 22.0      # across the switch's nut. ASSUMED: MEASURE YOURS before printing a hood
SWITCH_NUT_T = 4.0     # thickness of a nut behind the panel (assumed)
# Arduino box: ARM switch, alarm and display. The gaps between them, and to the ends of the front face, are all equal.
FRONT_GAP = (FRONT_W - SWITCH_NUT - ALARM_FRONT - WINDOW[0]) / 4
_arm = (WIDTH - FRONT_W) / 2 + FRONT_GAP + SWITCH_NUT / 2
_alarm = _arm + SWITCH_NUT / 2 + FRONT_GAP + ALARM_FRONT / 2
DISPLAY_X = _alarm + ALARM_FRONT / 2 + FRONT_GAP + WINDOW[0] / 2
ARDUINO_FRONT = (_arm, _alarm, 23.9)
ARM_X, ALARM_X, FRONT_Z = ARDUINO_FRONT
LED_X = None           # the Arduino box has no power light
# Adafruit 5604 display. MEASURE YOURS: the thicknesses are typical values, from the module's face to the back of its board.
DISPLAY_W, DISPLAY_H, DISPLAY_STACK = 50.0, 26.8, 9.6
CLAMP_X, CLAMP_Z = 16.0, 16.7    # display clamp posts, from the display's centre
POST_END = WALL - 0.2 + DISPLAY_STACK - 0.3   # just short of the back of the board, so the clamps press on it
CLAMP_INSERT = 3.5     # M2.5 heat-set inserts
# name: (y, z, hole diameter), in the floor's frame
RIGHT_HOLES = {"UNITS": (41.3, 25.5, 12.2)}     # in the middle of the flat at the side
# Holes in the floor, in its frame. name: (x, y, hole diameter, space across, depth)
JACK_SEAT = (12.0, FLOOR - 2.2)   # Switchcraft 721A: pocket for its 11 mm flange. Its thread is short
CONNECTORS = {"12 VDC": (34.0, 47.0, 8.2, 15, 21), "FLOAT": (34.0, 63.0, 12.2, 15, 21),
              "RTD": (34.0, 79.0, 12.2, 15, 21)}                  # the relay box has no RTD
FLOOR_HOLES = {"RESET": (60.0, 73.0, 12.2, 15, 22)}
# USB port: Adafruit 3318 panel cable, from its maker's drawing. Its ears lie in a pocket inside the floor, so that
# the socket, which stands 2 mm proud of them, ends flush with the underside.
USB = (60.0, 51.0)
USB_OPENING, USB_EARS = (9.6, 6.9), (25.6, 10.6)   # the socket is 9 x 6.3, the ears 25 x 10
USB_SCREWS, USB_SCREW_HOLE, USB_PROUD = 17.0, 3.5, 2.0
# Power switch, at the back of the floor in both boxes, away from the ARM switch: sealed snap-in rocker, E-Switch RCA1913
# or similar with a 19.2 x 13 mm cutout, its long side front to back. The floor is thinner around it so that its clips can
# catch. MEASURE YOURS: these switches vary by a few tenths of a millimetre.
ROCKER = (60.0, 101.0)
ROCKER_HOLE = (13.2, 19.4)
ROCKER_POCKET, ROCKER_PANEL = (19.0, 25.0), 2.0    # the thinner area inside, and the thickness left there
ROCKER_BODY, ROCKER_DEPTH = (13.0, 19.2), 32.0     # depth from the underside of the floor, with room for terminals and wires

# ---- Relay box: the socket lies on its side across the back, with the relay pointing forward between
# the ARM switch and the alarm.
# It stands on pads, so cable ties and water can pass under it.
SOCKET_PAD = 1.5
SOCKET_X, SOCKET_BACK, SOCKET_Z = 130.0, 100.0, FLOOR + SOCKET_PAD  # centre, back face, underside
SOCKET_W, SOCKET_H, SOCKET_D = 72.0, 23.0, 31.5
SOCKET_HOLES = [(-29.5, -7.5), (29.5, 7.5)]                       # Omron PYF08A and PYFZ-08, from the centre of the face
PADS = [(95.0, 111.0), (121.0, 125.0), (135.0, 139.0), (149.0, 165.0)]   # x0, x1
RELAY_W, RELAY_D = 28.0, 32.5                                     # beyond the front of the socket
# Stiffening for the trays. All 3 mm thick.
RIB_TOP, WEB_TOP = 11.0, 19.0
RELAY_RIBS = [(37.5, 160.0, 11.0, 14.0), (37.5, 40.5, 12.0, 27.0), (104.5, 107.5, 12.0, 67.0),
              (150.5, 153.5, 12.0, 67.0)]                         # on the floor: x0, x1, y0, y1
ARDUINO_RIBS = []
WEBS = [95.5, 112.0, 148.0, 162.5]                                # x of the webs behind the upright
WEB_D = 22.0

# ---- Controller board (HW/pcb): terminals and USB face the back -------------
BOARD_X, BOARD_Y = 76.0, 16.0
BOARD_W, BOARD_D = 98.0, 64.0
BOARD_HOLES = [(4.0, 4.0), (94.0, 4.0), (4.0, 47.5), (94.0, 47.5)]   # as in gen_board.py
STANDOFF = 3.0
INSERT_D, INSERT_DEPTH = 4.0, 6.0   # M3 heat-set inserts

# ---- Gussets between the hood's top and back, mirrored left to right --------
GUSSETS = [38.5, 78.0]  # x
GUSSET_D, GUSSET_H = 34.0, 28.0

SLOPE = math.tan(math.radians(ANGLE))


RELAY = False
# Tray screws: (side of the outline, position along it from 0 to 1). The right side mirrors the left.
SCREWS = [("front corner", 0.5), ("rear corner", 0.45), ("mount", 0.36)]
SCREW_IN = 4.4         # from the inside of the wall


def configure(relay):
    """Choose the relay or Arduino box. Call before building a part."""
    global RELAY, LED_X, ARM_X, ALARM_X, FRONT_Z
    RELAY = relay
    ARM_X, ALARM_X, FRONT_Z = RELAY_FRONT if relay else ARDUINO_FRONT
    LED_X = RELAY_LED_X if relay else None


def solo_z(y):
    """Height of the underside of the Solo and its mount at depth y."""
    return HEIGHT + GAP - SLOPE * min(y, FACE_D)


def top_z(y):
    """Height of the outside of the box's top at depth y."""
    return solo_z(y) - GAP


def left_side():
    """The left half of the outline seen from above, front to back."""
    c, side = WIDTH / 2, (FACE_D - SIDE_FLAT) / 2
    return [(c - FRONT_W / 2, 0), (0, side), (0, side + SIDE_FLAT), (c - FRONT_W / 2, FACE_D), (c - MOUNT_W / 2, DEPTH)]


def outline(wall=0.0, back=0.0):
    """The outline seen from above, moved in by `wall` at the front and sides and `back` at the back."""
    left = left_side()
    pts = left + [(WIDTH - x, y) for x, y in reversed(left)]       # front left, round the back, to front right
    lines = []
    for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy)
        d = back if i == len(left) - 1 else wall
        lines.append((p[0] + d * dy / n, p[1] - d * dx / n, dx, dy))
    moved = []
    for (x1, y1, a1, b1), (x2, y2, a2, b2) in zip(lines[-1:] + lines[:-1], lines):
        t = ((x2 - x1) * b2 - (y2 - y1) * a2) / (a1 * b2 - b1 * a2)
        moved.append((x1 + t * a1, y1 + t * b1))
    return moved


def prism(points):
    """Upright block with the given outline, taller than the box."""
    return cq.Workplane("XY").polyline(points).close().extrude(300).translate((0, 0, -150))


def bolts():
    """(x, z) of the four screws through the back into the brackets."""
    return [(WIDTH / 2 + s * BOLT_SPREAD / 2, solo_z(DEPTH) - d) for s in (-1, 1) for d in BOLT_DROP]


def tilt(shape):
    """Slope a shape drawn in the floor's frame."""
    return shape.rotate((0, 0, 0), (1, 0, 0), -ANGLE)


def tilted(x, y, z):
    """Box position of a point in the floor's frame."""
    a = math.radians(ANGLE)
    return x, y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a)


def back_y():
    """Inside of the back at floor level, in the floor's frame."""
    return (DEPTH - BACK) / math.cos(math.radians(ANGLE))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def side_profile(x0, x1, points):
    """Extrude a (y, z) outline from x0 to x1."""
    return cq.Workplane("YZ").polyline(points).close().extrude(x1 - x0).translate((x0, 0, 0))


def rod(axis, d, length, at):
    """Cylinder starting at `at` and running along +axis."""
    direction = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    return cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, length, cq.Vector(*at), cq.Vector(*direction)))


def on_board(px, py):
    """Position in the floor's frame of a point on the board: KiCad's x runs right to left here."""
    return BOARD_X + BOARD_W - px, BOARD_Y + py


def screw_spots():
    """Tray screws in the floor's frame: (x, y, inward direction from the nearest wall). Left three, then right three."""
    left, c = left_side(), math.cos(math.radians(ANGLE))
    sides = {"front corner": 0, "rear corner": 2, "mount": 3}
    spots = []
    for name, t in SCREWS:
        p, q = left[sides[name]], left[sides[name] + 1]
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy)
        nx, ny = dy / n, -dx / n
        d = WALL + SCREW_IN
        spots.append((p[0] + t * dx + d * nx, (p[1] + t * dy + d * ny) / c, (nx, ny)))
    return spots + [(WIDTH - x, y, (-nx, ny)) for x, y, (nx, ny) in spots]


def corners():
    """Tray screw positions (x, y) in the floor's frame."""
    return [(x, y) for x, y, _ in screw_spots()]


def engrave(text, size, x, z):
    return (cq.Workplane("XZ").center(x, z).text(text, size, -0.6, kind="bold", combine=False))


def front_labels(display):
    """Engraved front panel lettering: (text, size, x, z)."""
    up = FRONT_Z - ARDUINO_FRONT[2]   # the labels move with the parts
    labels = [("ARM", 4, ARM_X, 10 + up), ("ALARM", 4, ALARM_X, 10 + up), ("OFF     ON", 3.4, ARM_X, 38 + up)]
    if LED_X is not None:
        labels.append(("POWER", 4, LED_X, 10 + up))
    if display:
        labels.append(("TEMPERATURE", 4, DISPLAY_X, 39.5))
    return labels


def hood(display=True, extras=True):
    """Front, sides, back and top. Print with the sloped top down."""
    far, drop = DEPTH + 10, SLOPE * (DEPTH + 10)
    t = TOP / math.cos(math.radians(ANGLE))
    outside = prism(outline()).intersect(side_profile(-5, WIDTH + 5, [
        (-5, 5 * SLOPE), (far, -drop), (far, top_z(far)), (FACE_D, top_z(FACE_D)), (-5, top_z(-5))]))
    crease = FACE_D - TOP * math.tan(math.radians(ANGLE / 2))       # keeps the top's thickness even
    inside = prism(outline(WALL, BACK)).intersect(side_profile(-5, WIDTH + 5, [
        (-5, -60), (far, -60), (far, top_z(far) - TOP), (crease, top_z(FACE_D) - TOP), (-5, top_z(-5) - t)]))
    body = outside.cut(inside)

    # Gussets between the top and the back, beside the bracket screws
    under, yb = top_z(DEPTH) - TOP, DEPTH - BACK
    for x in GUSSETS:
        for gx in (x, WIDTH - x):
            body = body.union(side_profile(gx - 2, gx + 2, [(yb - GUSSET_D, under + 1), (yb + 1, under + 1), (yb + 1, under - GUSSET_H),
                                                            (yb - 2, under - GUSSET_H), (yb - GUSSET_D, under - 2)]))

    # Ledges along the front and back stop the floor being pushed in
    z0 = FLOOR + FIT
    for y, s in ((WALL, 1), (back_y(), -1)):
        ledge = side_profile(40, WIDTH - 40, [(y - 2.5 * s, z0), (y + 2.5 * s, z0), (y - 2.5 * s, z0 + 5)])
        body = body.union(tilt(ledge).intersect(outside))

    # Screw bosses. Each tapers into the wall at 45 degrees, so it prints without support.
    for x, y, (nx, ny) in screw_spots():
        plane = cq.Plane(origin=(x, y, z0), xDir=(nx, ny, 0), normal=(ny, -nx, 0))
        a, b, h = -SCREW_IN - 4, 3.8, 6.6
        boss = cq.Workplane(plane).polyline([(a, 0), (b, 0), (b, h), (a, h + b - a)]).close().extrude(4.3, both=True)
        body = body.union(tilt(boss).intersect(outside)).cut(tilt(rod("z", INSERT_D, INSERT_DEPTH, (x, y, z0 - 0.01))))

    # Front panel
    body = body.cut(rod("y", SWITCH_HOLE, WALL + 2, (ARM_X, -1, FRONT_Z)))
    if LED_X is not None:
        body = body.cut(rod("y", LED_HOLE, WALL + 2, (LED_X, -1, FRONT_Z)))
    body = body.cut(rod("y", ALARM_HOLE, WALL + 2, (ALARM_X, -1, FRONT_Z)))
    labels = front_labels(display)
    if display:
        w, h = WINDOW
        body = body.cut(box(DISPLAY_X - w / 2, DISPLAY_X + w / 2, -1, WALL + 1, FRONT_Z - h / 2, FRONT_Z + h / 2))
        # Pocket behind the opening for a 1 mm clear sheet
        body = body.cut(box(DISPLAY_X - w / 2 - 0.7, DISPLAY_X + w / 2 + 0.7, WALL - 1.2, WALL + 1,
                            FRONT_Z - h / 2 - 2, FRONT_Z + h / 2 + 2))
        for x in (DISPLAY_X - CLAMP_X, DISPLAY_X + CLAMP_X):   # posts for the two display clamps
            for z in (FRONT_Z - CLAMP_Z, FRONT_Z + CLAMP_Z):
                body = body.union(rod("y", 6.5, POST_END - WALL + 0.5, (x, WALL - 0.5, z)))
                body = body.cut(rod("y", CLAMP_INSERT, INSERT_DEPTH, (x, POST_END - INSERT_DEPTH, z)))
    for text, size, x, z in labels:
        body = body.cut(engrave(text, size, x, z))

    if extras:
        for y, z, d in RIGHT_HOLES.values():
            body = body.cut(tilt(rod("x", d, WALL + 2, (WIDTH - WALL - 1, y, z))))
    for x, z in bolts():
        for dz in (-BOLT_TRAVEL, BOLT_TRAVEL):
            body = body.cut(rod("y", BOLT_SLOT, BACK + 2, (x, DEPTH - BACK - 1, z + dz)))
        body = body.cut(box(x - BOLT_SLOT / 2, x + BOLT_SLOT / 2, DEPTH - BACK - 1, DEPTH + 1, z - BOLT_TRAVEL, z + BOLT_TRAVEL))
    return body


def tray(relay=False):
    """The floor, carrying the electronics. Print it flat."""
    body = prism(outline(WALL + FIT, BACK + FIT)).intersect(tilt(box(-20, WIDTH + 20, -20, DEPTH + 40, 0, FLOOR)))
    for x, y in corners():
        body = body.cut(tilt(rod("z", 3.4, FLOOR + 2, (x, y, -1))))
    body = body.cut(tilt(rod("z", 4, FLOOR + 2, (WIDTH / 2, back_y() - 5, -1))))   # weep hole, at the lowest point
    for rib in (RELAY_RIBS if relay else ARDUINO_RIBS):
        body = body.union(tilt(box(*rib, FLOOR - 1, RIB_TOP)))
    for name, (x, y, d, _, _) in CONNECTORS.items():
        if not (relay and name == "RTD"):
            body = body.cut(tilt(rod("z", d, FLOOR + 2, (x, y, -1))))
    x, y = CONNECTORS["12 VDC"][:2]
    body = body.cut(tilt(rod("z", JACK_SEAT[0], 5, (x, y, FLOOR - JACK_SEAT[1]))))
    x, y = ROCKER
    for (w, h), z in ((ROCKER_HOLE, -1), (ROCKER_POCKET, ROCKER_PANEL)):
        body = body.cut(tilt(box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, z, FLOOR + 1)))

    if relay:
        # The relay socket stands against this upright: two screw holes, or slots for cable ties
        # Its right end stops short of the socket's, to pass the rear screw boss as the tray goes in
        x0, x1, y = SOCKET_X - SOCKET_W / 2, SOCKET_X + SOCKET_W / 2 - 1.5, SOCKET_BACK + 0.3
        body = body.union(tilt(box(x0, x1, y, y + 2.6, FLOOR - 1, 28.5)))
        for x in WEBS:
            web = side_profile(x - 1.5, x + 1.5, [(y + 1, FLOOR - 1), (y + WEB_D, FLOOR - 1), (y + WEB_D, FLOOR + 2),
                                                  (y + 5, WEB_TOP), (y + 1, WEB_TOP)])
            body = body.union(tilt(web))
        for x in PADS:
            body = body.union(tilt(box(*x, SOCKET_BACK - SOCKET_D, y + 1, FLOOR - 1, SOCKET_Z)))
        for x in (114, 128, 142):
            body = body.cut(tilt(box(x, x + 4, y - 1, y + 3.6, 9.5, 21)))
            body = body.cut(tilt(box(x, x + 4, y - 1, y + 3.6, FLOOR, FLOOR + 2.5)))   # drain, and the way out for a tie
        for dx, dz in SOCKET_HOLES:
            body = body.cut(tilt(rod("y", 4.5, 5, (SOCKET_X + dx, y - 1, SOCKET_Z + SOCKET_H / 2 + dz))))
    else:
        for hole in BOARD_HOLES:
            x, y = on_board(*hole)
            body = body.union(tilt(rod("z", 7.5, STANDOFF + 1, (x, y, FLOOR - 1))))
            body = body.cut(tilt(rod("z", INSERT_D, INSERT_DEPTH, (x, y, FLOOR + STANDOFF - INSERT_DEPTH + 0.01))))
        for x, y, d, _, _ in FLOOR_HOLES.values():
            body = body.cut(tilt(rod("z", d, FLOOR + 2, (x, y, -1))))
        x, y = USB
        for (w, h), z in ((USB_OPENING, -1), (USB_EARS, USB_PROUD)):
            body = body.cut(tilt(box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, z, FLOOR + 1)))
        for s in (-1, 1):
            body = body.cut(tilt(rod("z", USB_SCREW_HOLE, FLOOR + 2, (x + s * USB_SCREWS / 2, y, -1))))
    return body


def outline_gauge():
    """Flat plate the shape of the Solo's sloped underside, to check the fit before printing a hood."""
    c = math.cos(math.radians(ANGLE))
    left = left_side()[:4]
    pts = [(x, y / c) for x, y in left + [(WIDTH - x, y) for x, y in reversed(left)]]
    plate = cq.Workplane("XY").polyline(pts).close().extrude(1.6)
    return plate.cut(cq.Workplane("XY").polyline(pts).close().offset2D(-14).extrude(1.6))


def mount_gauge():
    """Flat frame the shape of the underside of the Solo's plastic mount. The wider edge goes at the back."""
    left = left_side()[3:]
    pts = [(x, y - FACE_D) for x, y in left + [(WIDTH - x, y) for x, y in reversed(left)]]
    plate = cq.Workplane("XY").polyline(pts).close()
    return plate.extrude(1.6).cut(cq.Workplane("XY").polyline(pts).close().offset2D(-10).extrude(1.6))


def display_clamp():
    """Bar that holds the display's top or bottom edge against the window. Print two.

    It touches only the outer 2.5 mm of the board near its corners. The middle is
    cut back to clear the wires, and the chip and connectors stay uncovered.
    """
    bar = box(-CLAMP_X - 5, CLAMP_X + 5, 0, 3, DISPLAY_H / 2 - 2.5, CLAMP_Z + 2.5)
    bar = bar.cut(box(-12, 12, -1, 4, 0, DISPLAY_H / 2 + 1))
    for x in (-CLAMP_X, CLAMP_X):
        bar = bar.cut(rod("y", 2.9, 6, (x, -1, CLAMP_Z)))
    return bar


def angle_gauge():
    """Template: lay it on the Solo's front face and underside to check ANGLE."""
    a = math.radians(ANGLE)
    ux, uz = math.cos(a), -math.sin(a)      # along the underside, toward the back
    nx, nz = -math.sin(a), -math.cos(a)     # away from the panel
    w = 10
    c = (-w, nz * w + (-w - nx * w) * uz / ux)  # outer corner
    pts = [(0, 0), (0, 60), (-w, 60), c, (70 * ux + nx * w, 70 * uz + nz * w), (70 * ux, 70 * uz)]
    return cq.Workplane("XY").polyline(pts).close().extrude(4)


def envelopes(relay=False):
    """Rough space taken by the parts, for the collision check."""
    f, right = FRONT_Z, WIDTH - WALL

    def switch(x):
        return (rod("y", SWITCH_BODY, SWITCH_DEPTH + SWITCH_WIRES, (x, WALL, f))
                .union(rod("y", SWITCH_NUT, SWITCH_NUT_T, (x, WALL, f))))

    parts = {
        "ARM switch": switch(ARM_X),
        "alarm": rod("y", ALARM_BODY, ALARM_DEPTH - WALL + 3, (ALARM_X, WALL, f)),
    }
    if LED_X is not None:
        parts["power light"] = rod("y", LED_NUT, LED_DEPTH, (LED_X, WALL, f))
    for i, (x, z) in enumerate(bolts()):
        parts[f"bracket screw head {i + 1}"] = rod("y", BOLT_HEAD, BOLT_HEAD_H, (x, DEPTH - BACK - BOLT_HEAD_H, z))
    on_tray = {}      # drawn in the floor's frame
    for name, (x, y, _, size, depth) in CONNECTORS.items():
        if not (relay and name == "RTD"):
            on_tray[f"{name} connector"] = rod("z", size, depth, (x, y, FLOOR))
    x, y = ROCKER
    w, h = ROCKER_BODY
    on_tray["power rocker (floor)"] = box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, 0, ROCKER_DEPTH)
    if relay:
        front, top = SOCKET_BACK - SOCKET_D, SOCKET_Z + SOCKET_H
        on_tray["relay socket"] = box(SOCKET_X - SOCKET_W / 2, SOCKET_X + SOCKET_W / 2, front, SOCKET_BACK, SOCKET_Z, top)
        on_tray["relay"] = box(SOCKET_X - RELAY_W / 2, SOCKET_X + RELAY_W / 2, front - RELAY_D, front, SOCKET_Z, top)
        for i in range(2):   # 5-way for +12 V and ground, each with a 2-way beside it for D1
            on_tray[f"lever connector {i + 1}"] = box(50, 80, 50 + 19.5 * i, 69 + 19.5 * i, FLOOR, 13)
            on_tray[f"small lever connector {i + 1}"] = box(53 + 18 * i, 66 + 18 * i, 18, 37, FLOOR, 13)   # under the switches
        return {**parts, **{n: tilt(p) for n, p in on_tray.items()}}
    bz = FLOOR + STANDOFF

    def zone(px0, px1, py0, py1, z0, z1):
        """Space on the board, in KiCad board coordinates."""
        (x1, y0), (x0, y1) = on_board(px0, py0), on_board(px1, py1)
        return box(x0, x1, y0, y1, bz + z0, bz + z1)

    on_tray.update({
        "board": zone(0, 98, 0, 64, 0.01, 1.6),
        "terminals": zone(0.5, 35, 52.6, 63.5, 1.61, 13).union(zone(53, 97.7, 52.6, 63.5, 1.61, 13)),
        "low parts, left": zone(2.5, 17, 29, 40, 1.61, 6),
        "Q3": zone(10.5, 18.5, 43.5, 49, 1.61, 11),
        "board buzzer": zone(22.7, 35.5, 36.2, 49, 1.61, 13),
        "DISPLAY plug": zone(20, 33.5, 29, 36, 1.61, 16),
        "DC IN plug": zone(86, 94.5, 24, 31, 1.61, 16),
        "Q1": zone(56, 67, 34, 39.2, 1.61, 22),
        "regulator and capacitors": zone(57, 97, 34, 49, 1.61, 15),
        "low parts, front": zone(57, 98, 0.5, 15, 1.61, 5),
        "Nano": zone(37, 56, 1.7, 48, 1.61, 21),
        "Nano USB plug": box(on_board(52, 0)[0], on_board(41, 0)[0], BOARD_Y + 48, BOARD_Y + 82, bz + 12, bz + 20.3),
        "RTD amplifier": zone(8, 37, 1.4, 27.5, 1.61, 24),
    })
    # The LED module is in front of its board; the chip and the two STEMMA connectors are behind it
    face, back, w, h = WALL - 0.2, WALL - 0.2 + DISPLAY_STACK, DISPLAY_W / 2, DISPLAY_H / 2
    parts["display"] = (box(-w, w, WALL, back - 1.6, -9.6, 9.6).union(box(-w, w, back - 1.6, back, -h, h))
                        .union(box(-9.5, 9.5, back, back + 2.7, -5.5, 5.5))
                        .union(box(-w, -w + 5.5, back, back + 3.2, -3.5, 3.5))
                        .union(box(w - 5.5, w, back, back + 3.2, -3.5, 3.5)).translate((DISPLAY_X, 0, f)))
    # Drawn where the screws pull them: on the back of the board
    top = display_clamp()
    parts["display clamp"] = top.union(top.rotate((0, 0, 0), (0, 1, 0), 180)).translate((DISPLAY_X, back, f))
    for name, (y, z, _) in RIGHT_HOLES.items():
        on_tray[f"{name} button"] = rod("x", 15, 22, (right - 22, y, z))
    for name, (x, y, _, size, depth) in FLOOR_HOLES.items():
        on_tray[f"{name} (floor)"] = rod("z", size, depth, (x, y, FLOOR))
    x, y = USB       # ears, body, then the cable with room to bend
    on_tray["USB (floor)"] = (box(x - 12.5, x + 12.5, y - 5, y + 5, USB_PROUD, USB_PROUD + 5)
                              .union(box(x - 6, x + 6, y - 5, y + 5, USB_PROUD, USB_PROUD + 20))
                              .union(rod("z", 8, 38, (x, y, USB_PROUD))))
    return {**parts, **{n: tilt(p) for n, p in on_tray.items()}}


def overlap(a, b):
    return a.intersect(b).val().Volume() if a.intersect(b).vals() else 0.0


# Stand-ins on the circuit board overlap each other on purpose: KiCad checks those.
ON_BOARD = {"board", "terminals", "low parts, left", "Q3", "board buzzer", "DISPLAY plug", "DC IN plug", "Q1",
            "regulator and capacitors", "low parts, front", "Nano", "RTD amplifier"}


def check(relay):
    """List every pair of printed parts and components that overlap."""
    configure(relay)
    name = "Relay box" if relay else "Arduino box"
    shell, base, parts = hood(not relay, not relay), tray(relay), envelopes(relay)
    solids = {"hood": shell, "tray": base, **parts}
    names = list(solids)
    boxes = {n: s.val().BoundingBox() for n, s in solids.items()}

    def near(a, b):
        p, q = boxes[a], boxes[b]
        return (p.xmin < q.xmax and q.xmin < p.xmax and p.ymin < q.ymax and q.ymin < p.ymax
                and p.zmin < q.zmax and q.zmin < p.zmax)

    bad = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if near(a, b) and not {a, b} <= ON_BOARD:
                v = overlap(solids[a], solids[b])
                if v > 0.5:
                    bad.append(f"{a} / {b}: {v:.0f} mm3")
    return not bad, f"{name}: {len(names)} parts, " + ("COLLISIONS: " + "; ".join(bad) if bad else "no collisions")


def in_hood(name):
    """True for the parts fitted to the hood. The rest go in with the tray."""
    return (name in ("hood", "power light", "ARM switch", "alarm", "display", "display clamp")
            or name.endswith("button") or name.startswith("bracket"))


def check_path(relay):
    """Lower the tray straight down in steps and list anything it catches on."""
    configure(relay)
    solids = {"hood": hood(not relay, not relay), "tray": tray(relay), **envelopes(relay)}
    boxes = {n: s.val().BoundingBox() for n, s in solids.items()}
    bad = set()
    for a in (n for n in solids if not in_hood(n)):
        for b in (n for n in solids if in_hood(n)):
            p, q = boxes[a], boxes[b]
            if p.xmin >= q.xmax or q.xmin >= p.xmax or p.ymin >= q.ymax or q.ymin >= p.ymax:
                continue
            for d in (1, 3, 6, 9, 12, 16, 20, 26, 32, 40):
                if p.zmin - d < q.zmax and q.zmin < p.zmax - d and overlap(solids[a].translate((0, 0, -d)), solids[b]) > 0.5:
                    bad.add(f"{a} / {b} at {d} mm")
                    break
    name = "Relay box" if relay else "Arduino box"
    return not bad, f"{name}: tray path " + ("BLOCKED: " + "; ".join(sorted(bad)) if bad else "clear")


PARTS = {
    "arduino-hood": hood,
    "arduino-tray": tray,
    "relay-hood": lambda: hood(False, False),
    "relay-tray": lambda: tray(True),
    "display-clamp": display_clamp,
    "angle-gauge": angle_gauge,
    "outline-gauge": outline_gauge,
    "mount-gauge": mount_gauge,
}


def folder(name):
    """Subfolder for a part: one for each box, and none for the gauges, which both use."""
    if name.startswith("relay"):
        return "relay"
    return "" if name.endswith("gauge") else "arduino"


def export(name, out):
    """Build one part, check that it is a single valid solid, and write its STL and STEP."""
    out = os.path.join(out, folder(name))
    os.makedirs(out, exist_ok=True)
    configure(name.startswith("relay"))
    part = PARTS[name]()
    solids = part.solids().vals()
    # STLs are turned the way they should be printed
    flat = part.rotate((0, 0, 0), (1, 0, 0), 90) if name == "display-clamp" else part
    if name.endswith("hood"):
        flat = part.rotate((0, 0, 0), (1, 0, 0), ANGLE + 180)
    if name.endswith("tray"):
        flat = part.rotate((0, 0, 0), (1, 0, 0), ANGLE)
    b = flat.val().BoundingBox()
    flat = flat.translate((-b.xmin, -b.ymin, -b.zmin))
    cq.exporters.export(flat, os.path.join(out, name + ".stl"), tolerance=0.05, angularTolerance=0.2)
    cq.exporters.export(part, os.path.join(out, name + ".step"))
    ok = len(solids) == 1 and solids[0].isValid()
    return ok, (f"{name}: {'ok' if ok else 'BAD SOLID'}, {b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} mm, "
                f"{part.val().Volume() / 1000:.0f} cm3")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure")
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        jobs = [pool.submit(f, r) for f in (check, check_path) for r in (False, True)] + [pool.submit(export, n, out) for n in PARTS]
        results = [j.result() for j in jobs]
    for _, line in results:
        print(line)
    print("Bracket screws: " + ", ".join(f"x {x:.1f} z {z:.1f}" for x, z in bolts())
          + f"; back {top_z(DEPTH) + SLOPE * DEPTH:.1f} mm tall, lowest point {SLOPE * DEPTH + HEIGHT + GAP:.0f} mm below the Solo's front edge")
    sys.exit(0 if all(ok for ok, _ in results) else 1)


if __name__ == "__main__":
    main()
