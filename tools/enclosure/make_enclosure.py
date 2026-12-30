"""Generate the 3D-printed control box that mounts under a Spike Solo controller.

Usage: python make_enclosure.py [output_dir]     (needs: pip install cadquery)

There are two boxes. The primary one has a power light, a float alarm switch and the alarm, and is as low as those parts allow.
The alternate one is taller, and has a temperature meter and a temperature alarm switch instead of the power light.

Axes, in mm, with the box as the brewer sees it:
  x = left to right, y = front face (0) to back, z = up.
The box follows the underside of the Solo. Its body is under the sloped face and
slopes with it. Behind the body, two level legs run back under the Solo's plastic
mount to the aluminum brackets. The space between the legs is open, so that a hand
can reach the Solo's own on/off switch. Each leg ends in a flange that covers its
bracket and screws to it from the front.
The box is two printed parts: a hood (front, sides, back, top and legs), and a tray
(the floor of the body), which carries the electronics and unscrews from below.
See HW/enclosure/solo-mounting.drawio.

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
FACE_D, SIDE_FLAT = 3.56 * IN, 0.375 * IN     # the underside, straight front to back (3 11/16 along the slope); the flat at each side
SIDE_UP = 0.1875 * IN                        # the flats are this much nearer the front than the middle
MOUNT_D, MOUNT_W = 1.59 * IN, 6.63 * IN      # plastic mount behind it: depth, and width at its rear face
MOUNT_FRONT_W = 6.375 * IN                   # its width where it meets the controller, slightly wider than the controller there
ANGLE = 15.1                                 # the underside gets lower toward the back, measured from square to the mounting plate
FACE_TILT = 3.4                              # the front face leans forward at the top. ANGLE + FACE_TILT = 18.5 and the split were found with paper gauges. The boxes don't use it
# ---- Brackets --------------------------------------------------------------
BRACKET_LENGTHS = (1.75 * IN, 2.875 * IN)   # below the mount: primary box, alternate box (level with the bottom of its flanges)
BRACKET_L, BRACKET_T = BRACKET_LENGTHS[0], 0.125 * IN   # the length is set by configure()
BRACKET_IN, BRACKET_W = 2.25 * IN, 2.0 * IN  # from the middle of the box to the inner edge; width
BRACKET_R = 0.375 * IN                       # rounded corners, to match the Solo's feet (estimated from a photo)
BOLT_SPREAD = 7.5 * IN                       # between the left and right box holes: in line with the plate holes above them
BOLT_DROP = (0.5 * IN, 1.25 * IN)            # box holes, below the underside of the mount. The same on both boxes
# M4 x 8 flanged button-head screws, from the front of the flanges into threads in the brackets. The mounting plate is
# behind the brackets, so the screws must not be longer. The slots let the hood hang 1 mm low, clear of the
# Solo, until the screws are started; then it is pushed up onto the adhesive.
BOLT_SLOT, BOLT_TRAVEL = 4.5, 1.0            # width, and movement up and down from the middle
BOLT_HEAD, BOLT_HEAD_H, BOLT_L = 9.4, 2.2, 8.0

# ---- Box -------------------------------------------------------------------
HEIGHTS = (43.0, 72.0)  # front face height. Primary: the lowest at which the alarm, level, clears the sloped top behind it while its
#                         wires pass over the relay's socket. Alternate: the lowest for its meter
HEIGHT = HEIGHTS[0]
DEPTH = FACE_D + MOUNT_D
WALL = 3.0
BACK = 5.0             # the flanges, thicker because the brackets hold the box by them
TOP = 4.0
FLOOR = 4.0
FIT = 0.3              # gap between hood and tray
GAP = 1.0              # between the box and the Solo, for the adhesive

# ---- Panel holes: check against the parts you buy --------------------------
# Float alarm switch, and on the alternate box the temperature alarm switch below it: Daier ASW-07D-2 lighted toggles.
# The nut is typical. MEASURE YOURS before printing a hood
SWITCH_HOLE, SWITCH_NUT = 12.2, 14.0
SWITCH_BODY = (28.3, 16.0, 27.0)         # width, height, and depth with its terminals
SWITCH_WIRES = 10.0                      # room for the wires behind it
SWITCH_NUT_T = 4.0                       # thickness of a nut behind the panel (assumed)
ALARM_HOLE = 16.2      # Auber FLBuz-12 flashing buzzer: 19.2 mm front, 45 mm deep
ALARM_FRONT, ALARM_BODY, ALARM_DEPTH = 19.2, 16.0, 45.0
ALARM_NUT, ALARM_NUT_T = 22.0, 4.0       # ASSUMED: MEASURE YOURS before printing a hood
ALARM_WIRES = (10.0, 4.0, 10.0)          # room for its two wires, side by side: width, height, and depth behind it (assumed)
# Power light, primary box only: 8 mm sealed 12 V LED (APEM Q8 or similar). The front, nut and depth with its leads are
# ASSUMED: MEASURE YOURS before printing a hood
LED_HOLE, LED_FRONT, LED_NUT, LED_DEPTH = 8.2, 10.0, 14.0, 28.0
# Temperature meter, alternate box only: 1/32 DIN, 48 x 24 x 75 mm with a 45 x 22 mm cutout (Auber SYL-1612B or Sensor Connection
# PMD1XT, from their data sheets). Its lit display also shows that the power is on, so there is no power light.
# The depth is taken from the outside of the panel, though part of the 75 mm is the bezel. The clip and the room for wires are
# ASSUMED: MEASURE YOURS before printing a hood
METER_HOLE, METER_BODY, METER_BEZEL, METER_DEPTH = (45.2, 22.4), (45.0, 22.0), (48.0, 24.0), 75.0
METER_CLIP, METER_CLIP_D = (3.0, 2.0), 10.0           # beyond the body at each side, and above and below; and front to back
METER_WIRES = 10.0                                    # behind the terminals
# Front panel positions. Primary box: the power light, switch and alarm are evenly spaced about the middle, with the relay between
# the last two.
LED_X = 47.0
PRIMARY_FRONT = (100.0, 153.0, 17.5)       # x of the switch and of the alarm, and the height of their centre line
# Alternate box: the switches, alarm and meter. The alarm and meter are at half the height of the panel, and the two switches above
# and below it. The gaps between them, and to the ends of the front face, are all equal, counting the switches as 22 mm wide.
METER_GAP = (FRONT_W - 22.0 - ALARM_FRONT - METER_BEZEL[0]) / 4
_switch = (WIDTH - FRONT_W) / 2 + METER_GAP + 11.0
_alarm = _switch + 11.0 + METER_GAP + ALARM_FRONT / 2
METER_X = _alarm + ALARM_FRONT / 2 + METER_GAP + METER_BEZEL[0] / 2
ALTERNATE_FRONT = (_switch, _alarm, HEIGHTS[1] / 2)
SWITCH_Z = (48.0, 20.0)                    # alternate box: heights of the float alarm's switch and the temperature alarm's
SWITCH_X, ALARM_X, FRONT_Z = PRIMARY_FRONT
# ---- Rear corner and back openings ----
# In the back of the body, between the legs and close to the left one, so that the middle stays clear for a hand.
# On the alternate box, the 12 VDC cable is centered below the other two.
# name: (x, z, hole diameter)
PRIMARY_HOLES = {"12 VDC": (80.5, 0.0, 12.7), "FLOAT": (59.5, 0.0, 12.7)}
ALTERNATE_HOLES = {"12 VDC": (70.0, 0.0, 12.7), "FLOAT": (59.5, 18.5, 12.7), "TEMP": (80.5, 18.5, 12.7)}
REAR_HOLES = PRIMARY_HOLES
# All are PG7 cable glands (3 to 6.5 mm cable); the connectors are at the far ends of their cables.
GLAND_W, GLAND_IN, GLAND_OUT = 17.4, 9.0, 22.0    # across the corners; depth inside with its nut; length outside (typical sizes)
# Power switch: in the angled wall at the left rear corner. (distance along the wall from its rear end, height of the centre)
POWER_SPOTS = (36.0, 6.6), (31.0, 16.0)           # primary box, alternate box
POWER_AT = POWER_SPOTS[0]
# A sealed snap-in rocker, E-Switch RCA1913 or similar with a 19.2 x 13 mm cutout, upright. The wall is thinner around it so that
# its clips can catch. MEASURE YOURS: these switches vary by a few tenths of a millimetre.
ROCKER_HOLE = (13.2, 19.4)
ROCKER_POCKET, ROCKER_PANEL = (19.0, 25.0), 2.0    # the thinner area inside, and the thickness left there
ROCKER_BODY, ROCKER_DEPTH = (13.0, 19.2), 32.0     # depth from the outside of the wall, with room for terminals and wires

# ---- Tray: the relay socket lies on its side across the back, with the relay pointing forward: between the switch and the
# alarm on the primary box, and under the meter on the alternate one.
# It stands on pads, so cable ties and water can pass under it.
SOCKET_PAD = 1.5
SOCKET_X, SOCKET_BACK, SOCKET_Z = 130.0, 78.9, FLOOR + SOCKET_PAD  # centre, back face, underside
SOCKET_W, SOCKET_H, SOCKET_D = 72.0, 23.0, 31.5
SOCKET_HOLES = [(-29.5, -7.5), (29.5, 7.5)]                       # Omron PYF08A and PYFZ-08, from the centre of the face
PADS = [(95.0, 111.0), (121.0, 125.0), (135.0, 139.0), (149.0, 165.0)]   # x0, x1
RELAY_W, RELAY_D = 28.0, 32.5                                     # beyond the front of the socket
# Stiffening for the trays. All 3 mm thick.
RIB_TOP, WEB_TOP = 11.0, 19.0
PRIMARY_RIBS = [(37.5, 160.0, 11.0, 14.0), (37.5, 40.5, 12.0, 27.0), (104.5, 107.5, 12.0, 46.3),
                (144.8, 147.8, 12.0, 46.3)]                       # on the floor: x0, x1, y0, y1
ALTERNATE_RIBS = [(37.5, 160.0, 11.0, 14.0), (37.5, 40.5, 12.0, 27.0), (104.5, 107.5, 12.0, 46.3),
                  (150.5, 153.5, 12.0, 46.3)]
WEBS = [95.5, 112.0, 148.0, 162.5]                                # x of the small webs behind the upright
WEB_D = 6.0
SIDE_WEB = (90.5, 93.5, 56.0)                                     # brace beside the socket: x0, x1, front end

# Splash delay: a 4700 uF 25 V capacitor across the relay's coil. The size is typical: MEASURE YOURS
CAP_D, CAP_L = 18.0, 36.0
# Primary box: it lies front to back in a printed cradle at the right, held by a cable tie. Its underside is this far above the floor
CRADLE_X, CRADLE_Y, CRADLE_UP = 176.0, 43.5, 3.0               # the middle of the capacitor
# Alternate box: it stands in a printed cup beside the meter, with its leads up
CAP_X, CAP_Y = 170.0, 35.0
CUP_WALL, CUP_H = 2.0, 16.0                                    # the cup is open at one side, to drain and to pass a cable tie
INSERT_D, INSERT_DEPTH = 4.0, 6.0   # M3 heat-set inserts

SLOPE = math.tan(math.radians(ANGLE))
DRAIN = (42.0, 84.5)   # in the floor's frame: near a screw, because a hole in the middle of the back edge would weaken it


ALTERNATE = False
# Tray screws: (side of the outline, position along it from 0 to 1). The right side mirrors the left.
SCREW_SPOTS = ([("front corner", 0.36), ("rear corner", 0.69)],   # primary box: clear of the capacitor and its lower power switch
               [("front corner", 0.5), ("rear corner", 0.45)])
SCREWS = SCREW_SPOTS[0]
REAR_SCREW = 28.0      # x of the left one at the back
SCREW_IN = 4.4         # from the inside of the wall


def configure(alternate):
    """Choose the primary or alternate box. Call before building a part."""
    global ALTERNATE, HEIGHT, BRACKET_L, SWITCH_X, ALARM_X, FRONT_Z, REAR_HOLES, POWER_AT, SCREWS
    ALTERNATE = bool(alternate)
    SWITCH_X, ALARM_X, FRONT_Z = ALTERNATE_FRONT if alternate else PRIMARY_FRONT
    REAR_HOLES = ALTERNATE_HOLES if alternate else PRIMARY_HOLES
    HEIGHT, BRACKET_L, POWER_AT, SCREWS = (v[ALTERNATE] for v in (HEIGHTS, BRACKET_LENGTHS, POWER_SPOTS, SCREW_SPOTS))


def box_name():
    return "Alternate box" if ALTERNATE else "Primary box"


def front_switches():
    """The switches on the front of the box: (name, lettering, x, z)."""
    spots = zip(("FLOAT ALARM", "TEMP ALARM"), SWITCH_Z) if ALTERNATE else [("FLOAT ALARM", FRONT_Z)]
    return [(f"{label} switch", label, SWITCH_X, z) for label, z in spots]


def solo_z(y):
    """Height of the underside of the Solo and its mount at depth y."""
    return HEIGHT + GAP - SLOPE * min(y, FACE_D)


def bottom_z(y):
    """Height of the underside of the box at depth y. The legs are level."""
    return -SLOPE * min(y, FACE_D)


def top_z(y):
    """Height of the outside of the box's top at depth y. The legs are level."""
    return solo_z(y) - GAP


def left_side():
    """The left half of the outline of the box seen from above, front to back. The first four points are the body, and match the Solo.
    The last is the back of the leg, which lines up with the back of the Solo's mount."""
    c, side = WIDTH / 2, (FACE_D - SIDE_FLAT) / 2 - SIDE_UP
    return [(c - FRONT_W / 2, 0), (0, side), (0, side + SIDE_FLAT), (c - FRONT_W / 2, FACE_D), (c - MOUNT_W / 2, DEPTH)]


def mount_outline():
    """Outline of the Solo's plastic mount seen from above: front left, back left, back right, front right."""
    c, f, b = WIDTH / 2, MOUNT_FRONT_W / 2, MOUNT_W / 2
    return [(c - f, FACE_D), (c - b, DEPTH), (c + b, DEPTH), (c + f, FACE_D)]


def outline(wall=0.0, back=0.0):
    """The outline of the body seen from above, moved in by `wall` at the front and sides and `back` at the back."""
    left = left_side()[:4]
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


def leg():
    """The left leg seen from above: outer front, outer back, inner back, inner front."""
    (xf, yf), (xb, yb) = left_side()[3:]
    w = WIDTH / 2 - BRACKET_IN - xb
    return [(xf, yf), (xb, yb), (xb + w, yb), (xf + w, yf)]


def both(shape):
    """A shape on the left, and its mirror image on the right."""
    return shape.union(mirrored(shape))


def mirrored(shape):
    return shape.mirror("YZ", (WIDTH / 2, 0, 0))


def corner_frame(right=False):
    """Place a shape on the angled wall at a rear corner. The shape's x runs along the outside of the wall from its rear end
    toward the front, y runs into the box and z is up. On the right, everything is mirrored."""
    (x1, y1), (x0, y0) = left_side()[2:4]
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))

    def place(shape):
        s = shape.rotate((0, 0, 0), (0, 0, 1), a).translate((x0, y0, 0))
        return mirrored(s) if right else s
    return place


def on_corner(u, inward, z, right=False):
    """Box position of a point on the angled wall."""
    c = corner_frame(right)(box(u - 0.01, u + 0.01, inward - 0.01, inward + 0.01, z - 0.01, z + 0.01)).val().Center()
    return c.x, c.y, c.z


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
    return (FACE_D - WALL) / math.cos(math.radians(ANGLE))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def side_profile(x0, x1, points):
    """Extrude a (y, z) outline from x0 to x1."""
    return cq.Workplane("YZ").polyline(points).close().extrude(x1 - x0).translate((x0, 0, 0))


def rod(axis, d, length, at):
    """Cylinder starting at `at` and running along +axis."""
    direction = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    return cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, length, cq.Vector(*at), cq.Vector(*direction)))


def screw_spots():
    """Tray screws in the floor's frame: (x, y, inward direction from the nearest wall). Left three, then right three."""
    left, c = left_side(), math.cos(math.radians(ANGLE))
    sides = {"front corner": 0, "rear corner": 2}
    spots = []
    for name, t in SCREWS:
        p, q = left[sides[name]], left[sides[name] + 1]
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy)
        nx, ny = dy / n, -dx / n
        d = WALL + SCREW_IN
        spots.append((p[0] + t * dx + d * nx, (p[1] + t * dy + d * ny) / c, (nx, ny)))
    spots.append((REAR_SCREW, back_y() - SCREW_IN, (0, -1)))
    return spots + [(WIDTH - x, y, (-nx, ny)) for x, y, (nx, ny) in spots]


def corners():
    """Tray screw positions (x, y) in the floor's frame."""
    return [(x, y) for x, y, _ in screw_spots()]


def engrave(text, size, x, z):
    return (cq.Workplane("XZ").center(x, z).text(text, size, -0.6, kind="bold", combine=False))


def corner_engraving(text, size, u, z):
    """Lettering on the left rear corner. Seen from outside, the front of the box is to the right."""
    return corner_frame()(engrave(text, size, 0, z).translate((u, 0, 0)))


def corner_labels():
    """Engraved lettering on the rear corners: (text, size, distance along the wall, height)."""
    return [("POWER", 3.4, POWER_AT[0], POWER_AT[1] - (16.5 if ALTERNATE else 15.0))]


def back_labels():
    """Engraved lettering on the back, between the legs: (text, size, x, z). Each is above its cable, except below the lower one on the alternate box."""
    away = GLAND_W / 2 + 4.0         # clear of the glands' nuts
    return [(name, 3.4, x, z - away if ALTERNATE and name == "12 VDC" else z + away) for name, (x, z, _) in REAR_HOLES.items()]


def back_engraving(text, size, x, z):
    """Lettering on the back, turned round to read correctly from behind."""
    return engrave(text, size, 0, z).rotate((0, 0, 0), (0, 0, 1), 180).translate((x, FACE_D, 0))


def front_labels():
    """Engraved front panel lettering: (text, size, x, z). Every switch has its name and OFF and ON above it."""
    labels = []
    for _, label, x, z in front_switches():
        labels += [("OFF     ON", 3.4, x, z + 10.5), (label, 4, x, z + 16.5)]
    if ALTERNATE:
        return labels + [("ALARM", 4, ALARM_X, FRONT_Z - 13.9), ("TEMPERATURE", 4, METER_X, FRONT_Z + METER_BEZEL[1] / 2 + 5)]
    return labels + [("POWER", 4, LED_X, FRONT_Z + 16.5), ("ALARM", 4, ALARM_X, FRONT_Z + 16.5)]


def hood():
    """Front, sides, back and top. Print with the sloped top down."""
    far, drop = FACE_D + 10, SLOPE * (FACE_D + 10)
    slope_top = lambda y: HEIGHT - SLOPE * y
    t = TOP / math.cos(math.radians(ANGLE))
    outside = prism(outline()).intersect(side_profile(-5, WIDTH + 5, [
        (-5, 5 * SLOPE), (far, -drop), (far, slope_top(far)), (-5, slope_top(-5))]))
    inside = prism(outline(WALL, WALL)).intersect(side_profile(-5, WIDTH + 5, [
        (-5, -60), (far, -60), (far, slope_top(far) - t), (-5, slope_top(-5) - t)]))
    body = outside.cut(inside)

    # Legs: hollow, and open to the body through a window in its back. Each has a flange that covers its bracket.
    z0, z1 = bottom_z(DEPTH), top_z(DEPTH)
    (xf, yf), (xb, yb), (xi, _), (xj, _) = leg()
    k = (xb - xf) / (yb - yf)                       # the legs lean outward
    side = WALL * math.hypot(1, k)
    plan = lambda pts, lo, hi: cq.Workplane("XY").polyline(pts).close().extrude(hi - lo).translate((0, 0, lo))
    solid = plan([(xf - k, yf - 1), (xb, yb), (xi, yb), (xj - k, yf - 1)], z0, z1)
    y0, y1 = yf - 0.01, yb - BACK
    cavity = plan([(xf + side, y0), (xf + k * (y1 - yf) + side, y1), (xj + k * (y1 - yf) - side, y1), (xj - side, y0)], z0 + WALL, z1 - TOP)
    flange = box(WIDTH / 2 - BRACKET_IN - BRACKET_W, xi, y1, yb, z0, z1).edges("|Y").edges("<X").edges("<Z").fillet(BRACKET_R)
    solid = solid.union(flange).cut(cavity)
    solid = solid.cut(rod("z", 4, WALL + 2, ((xf + xj) / 2 - 3, yf + 12, z0 - 1)))      # weep hole
    window = box(xf + side + 1.5, xj - side - 1.5, yf - WALL - 1, yf + 1, z0 + 13.4, z1 - 8.6)
    body = body.union(both(solid.intersect(cq.Workplane("XY").box(400, 400, 400).translate((0, yf - 1 + 200, 0))))).cut(both(window))

    # Ledges along the front and back stop the floor being pushed in
    z0 = FLOOR + FIT
    for y, s in ((WALL, 1), (back_y(), -1)):
        ledge = side_profile(40, WIDTH - 40, [(y - 2.5 * s, z0), (y + 2.5 * s, z0), (y - 2.5 * s, z0 + 5)])
        if s > 0 and not ALTERNATE:      # gaps for the switch's body and the alarm's nut, which sit low in this box
            for x, w in ((SWITCH_X, SWITCH_BODY[0]), (ALARM_X, ALARM_NUT)):
                ledge = ledge.cut(box(x - w / 2 - 1, x + w / 2 + 1, -10, 20, -10, 30))
        body = body.union(tilt(ledge).intersect(outside))

    # Screw bosses. Each tapers into the wall at 45 degrees, so it prints without support.
    for x, y, (nx, ny) in screw_spots():
        plane = cq.Plane(origin=(x, y, z0), xDir=(nx, ny, 0), normal=(ny, -nx, 0))
        a, b, h = -SCREW_IN - 4, 3.8, 6.6
        boss = cq.Workplane(plane).polyline([(a, 0), (b, 0), (b, h), (a, h + b - a)]).close().extrude(4.3, both=True)
        body = body.union(tilt(boss).intersect(outside)).cut(tilt(rod("z", INSERT_D, INSERT_DEPTH, (x, y, z0 - 0.01))))

    # Front panel
    for _, _, x, z in front_switches():
        body = body.cut(rod("y", SWITCH_HOLE, WALL + 2, (x, -1, z)))
    body = body.cut(rod("y", ALARM_HOLE, WALL + 2, (ALARM_X, -1, FRONT_Z)))
    if ALTERNATE:
        w, h = METER_HOLE
        body = body.cut(box(METER_X - w / 2, METER_X + w / 2, -1, WALL + 1, FRONT_Z - h / 2, FRONT_Z + h / 2))
    else:
        body = body.cut(rod("y", LED_HOLE, WALL + 2, (LED_X, -1, FRONT_Z)))
    for label in front_labels():
        body = body.cut(engrave(*label))

    # Back: cable glands
    for x, z, d in REAR_HOLES.values():
        body = body.cut(rod("y", d, WALL + 2, (x, FACE_D - WALL - 1, z)))

    # Power switch: the opening, and the thinner wall around it inside
    u, z = POWER_AT
    cuts = [corner_frame()(box(u - w / 2, u + w / 2, y0, WALL + 1, z - h / 2, z + h / 2))
            for (w, h), y0 in ((ROCKER_HOLE, -1), (ROCKER_POCKET, ROCKER_PANEL))]
    cuts += [corner_engraving(*label) for label in corner_labels()] + [back_engraving(*label) for label in back_labels()]
    for c in cuts:
        body = body.cut(c)
    for x, z in bolts():
        for dz in (-BOLT_TRAVEL, BOLT_TRAVEL):
            body = body.cut(rod("y", BOLT_SLOT, BACK + 2, (x, DEPTH - BACK - 1, z + dz)))
        body = body.cut(box(x - BOLT_SLOT / 2, x + BOLT_SLOT / 2, DEPTH - BACK - 1, DEPTH + 1, z - BOLT_TRAVEL, z + BOLT_TRAVEL))
    return body


def tray():
    """The floor, carrying the electronics. Print it flat."""
    body = prism(outline(WALL + FIT, WALL + FIT)).intersect(tilt(box(-20, WIDTH + 20, -20, DEPTH + 40, 0, FLOOR)))
    for x, y in corners():
        body = body.cut(tilt(rod("z", 3.4, FLOOR + 2, (x, y, -1))))
    body = body.cut(tilt(rod("z", 4, FLOOR + 2, (*DRAIN, -1))))   # weep hole, at the lowest edge
    for rib in (ALTERNATE_RIBS if ALTERNATE else PRIMARY_RIBS):
        body = body.union(tilt(box(*rib, FLOOR - 1, RIB_TOP)))
    # The relay socket stands against this upright: two screw holes, or slots for cable ties
    # Its right end stops short of the socket's, to pass the rear screw boss as the tray goes in
    x0, x1, y = SOCKET_X - SOCKET_W / 2, SOCKET_X + SOCKET_W / 2 - 1.5, SOCKET_BACK + 0.3
    body = body.union(tilt(box(x0, x1, y, y + 2.6, FLOOR - 1, 28.5)))
    for x in WEBS:
        web = side_profile(x - 1.5, x + 1.5, [(y + 1, FLOOR - 1), (y + WEB_D, FLOOR - 1), (y + WEB_D, FLOOR + 2), (y + 2.6, WEB_TOP), (y + 1, WEB_TOP)])
        body = body.union(tilt(web))
    a, b, front = SIDE_WEB
    body = body.union(tilt(box(a, x0 + 1, y, y + 2.6, FLOOR - 1, 28.5)))
    body = body.union(tilt(side_profile(a, b, [(front, FLOOR - 1), (y + 1, FLOOR - 1), (y + 1, 28.5), (y - 4, 28.5), (front, FLOOR + 4)])))
    for x in PADS:
        body = body.union(tilt(box(*x, SOCKET_BACK - SOCKET_D, y + 1, FLOOR - 1, SOCKET_Z)))
    for x in (114, 128, 142):
        body = body.cut(tilt(box(x, x + 4, y - 1, y + 3.6, 9.5, 21)))
        body = body.cut(tilt(box(x, x + 4, y - 1, y + 3.6, FLOOR, FLOOR + 2.5)))   # drain, and the way out for a tie
    for dx, dz in SOCKET_HOLES:
        body = body.cut(tilt(rod("y", 4.5, 5, (SOCKET_X + dx, y - 1, SOCKET_Z + SOCKET_H / 2 + dz))))
    if ALTERNATE:
        d, at = CAP_D + 0.6, (CAP_X, CAP_Y, FLOOR - 1)
        cup = rod("z", d + 2 * CUP_WALL, CUP_H + 1, at).cut(rod("z", d, CUP_H + 2, (CAP_X, CAP_Y, FLOOR)))
        return body.union(tilt(cup.cut(box(CAP_X - 4, CAP_X + 4, CAP_Y, CAP_Y + CAP_D, FLOOR, FLOOR + CUP_H + 1))))
    x, y, d = CRADLE_X, CRADLE_Y, CAP_D + 0.6
    cradle = box(x - 9.5, x + 9.5, y - 8, y + 8, FLOOR - 1, FLOOR + CRADLE_UP + 6)
    cradle = cradle.cut(rod("y", d, 20, (x, y - 10, FLOOR + CRADLE_UP + d / 2)))
    return body.union(tilt(cradle.cut(box(x - 12, x + 12, y - 2.5, y + 2.5, FLOOR, FLOOR + 2))))      # a tunnel for the cable tie


def outline_gauge():
    """Flat plate the shape of the Solo's sloped underside, to check the fit before printing a hood."""
    c = math.cos(math.radians(ANGLE))
    left = left_side()[:4]
    pts = [(x, y / c) for x, y in left + [(WIDTH - x, y) for x, y in reversed(left)]]
    plate = cq.Workplane("XY").polyline(pts).close().extrude(1.6)
    return plate.cut(cq.Workplane("XY").polyline(pts).close().offset2D(-14).extrude(1.6))


def mount_gauge():
    """Flat frame the shape of the underside of the Solo's plastic mount. The wider edge goes at the back."""
    pts = [(x, y - FACE_D) for x, y in mount_outline()]
    plate = cq.Workplane("XY").polyline(pts).close()
    return plate.extrude(1.6).cut(cq.Workplane("XY").polyline(pts).close().offset2D(-10).extrude(1.6))


def angle_gauge():
    """Template: lay it on the Solo's front face and underside to check ANGLE and FACE_TILT together."""
    a = math.radians(ANGLE + FACE_TILT)
    ux, uz = math.cos(a), -math.sin(a)      # along the underside, toward the back
    nx, nz = -math.sin(a), -math.cos(a)     # away from the panel
    w = 10
    c = (-w, nz * w + (-w - nx * w) * uz / ux)  # outer corner
    pts = [(0, 0), (0, 60), (-w, 60), c, (70 * ux + nx * w, 70 * uz + nz * w), (70 * ux, 70 * uz)]
    return cq.Workplane("XY").polyline(pts).close().extrude(4)


def paper_side_gauge(slope=ANGLE, tilt=FACE_TILT):
    """Paper template of the Solo's underside seen from its left side: front face, sloped underside, mount and mounting plate.
    With its back edge on the plate, it checks ANGLE and FACE_TILT separately.
    The length along the sloped face stays the same whatever the slope."""
    t, a, w = math.radians(tilt), math.radians(slope), 14
    along = FACE_D / math.cos(math.radians(ANGLE))
    deep, drop = along * math.cos(a), along * math.sin(a)
    back = deep + DEPTH - FACE_D
    x, y = -60 * math.sin(t), 60 * math.cos(t)
    pts = [(x, y), (0, 0), (deep, -drop), (back, -drop), (back, -drop - w), (-w, -drop - w), (-w, 0), (x - w, y)]
    return cq.Workplane("XY").polyline(pts).close().extrude(1)


def front_piece(shell=None):
    """The hood's front panel, in its place on the box. Pass a hood that is already built to save time."""
    edge = (WIDTH - FRONT_W) / 2
    return (shell or hood()).intersect(box(edge, WIDTH - edge, -1, WALL, -60, 150))


def rear_pieces(shell=None):
    """The walls around the back openings and the power switch, in their places on the box."""
    shell, (u, z) = shell or hood(), POWER_AT
    z0, z1 = (-19, 35) if ALTERNATE else (-14, 17)
    return (shell.intersect(box(50.6, 91, FACE_D - WALL, FACE_D + 1, z0, z1)),
            shell.intersect(corner_frame()(box(u - 17, u + 16, -1, WALL, z - 20, z + 18))))


def front_gauge(shell=None):
    """The front panel on its own, lying on its back, to try the real parts in it."""
    return front_piece(shell).rotate((0, 0, 0), (1, 0, 0), -90)


def rear_gauge(shell=None):
    """The walls around the cable glands and the power switch, joined in one flat plate."""
    back, corner = rear_pieces(shell)
    back = back.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 180)
    (x1, y1), (x0, y0) = left_side()[2:4]
    corner = corner.translate((-x0, -y0, 0)).rotate((0, 0, 0), (0, 0, 1), -math.degrees(math.atan2(y1 - y0, x1 - x0)))
    corner = corner.rotate((0, 0, 0), (1, 0, 0), -90)
    out = None
    for part, x in ((back, 0), (corner, back.val().BoundingBox().xlen)):       # side by side, outsides up
        b = part.val().BoundingBox()
        part = part.translate((x - b.xmin, -b.ymin, -b.zmin))
        out = part if out is None else out.union(part)
    return out


def side_gauge():
    """The box seen from its left side, with the adhesive's gap added on top, so that it can rest against the Solo.
    It shows how low the box hangs, and how much room is left around it. Its back edge lines up with the back of the mount."""
    pts = [(y, solo_z(y)) for y in (0, FACE_D, DEPTH)] + [(y, bottom_z(y)) for y in (DEPTH, FACE_D, 0)]
    outer = cq.Workplane("XY").polyline(pts).close()
    return outer.extrude(3).cut(cq.Workplane("XY").polyline(pts).close().offset2D(-12).extrude(3))


def envelopes():
    """Rough space taken by the parts, for the collision check."""
    f = FRONT_Z

    def switch(x, z):
        w, h, d = SWITCH_BODY
        return (box(x - w / 2, x + w / 2, WALL, WALL + d + SWITCH_WIRES, z - h / 2, z + h / 2)
                .union(rod("y", SWITCH_NUT, SWITCH_NUT_T, (x, WALL, z))))

    parts = {name: switch(x, z) for name, _, x, z in front_switches()}
    parts["alarm"] = rod("y", ALARM_BODY, ALARM_DEPTH - WALL + 3, (ALARM_X, WALL, f)).union(rod("y", ALARM_NUT, ALARM_NUT_T, (ALARM_X, WALL, f)))
    (w, h, d), y = ALARM_WIRES, ALARM_DEPTH + 3
    parts["alarm wires"] = box(ALARM_X - w / 2, ALARM_X + w / 2, y, y + d, f - h / 2, f + h / 2)
    for i, (x, z) in enumerate(bolts()):
        parts[f"bracket screw head {i + 1}"] = rod("y", BOLT_HEAD, BOLT_HEAD_H, (x, DEPTH - BACK - BOLT_HEAD_H, z))
    inner = FACE_D - WALL
    for name, (x, z, _) in REAR_HOLES.items():      # each gland and its cable, bending sideways inside
        parts[f"{name} cable"] = rod("y", GLAND_W, GLAND_IN, (x, inner - GLAND_IN, z)).union(rod("y", 7, 22, (x, inner - 22, z)))
        parts[f"{name} cable, outside"] = rod("y", GLAND_W, GLAND_OUT, (x, FACE_D, z))
    (u, z), (w, h) = POWER_AT, ROCKER_BODY
    parts["power rocker"] = corner_frame()(box(u - w / 2, u + w / 2, 0, ROCKER_DEPTH, z - h / 2, z + h / 2))
    if ALTERNATE:
        def meter(w, h, y0, y1, dz=0.0):
            return box(METER_X - w / 2, METER_X + w / 2, y0, y1, f - h / 2 + dz, f + h / 2 + dz)
        (w, h), (side, edge) = METER_BODY, METER_CLIP
        parts["meter"] = meter(w, h, 0, METER_DEPTH).union(meter(w + 2 * side, h + 2 * edge, WALL, WALL + METER_CLIP_D))
        parts["meter wires"] = meter(w - 4, h - 4, METER_DEPTH, METER_DEPTH + METER_WIRES, -2)
    else:
        parts["power light"] = rod("y", LED_NUT, LED_DEPTH, (LED_X, WALL, f))

    on_tray = {}      # drawn in the floor's frame
    front, top = SOCKET_BACK - SOCKET_D, SOCKET_Z + SOCKET_H
    on_tray["relay socket"] = box(SOCKET_X - SOCKET_W / 2, SOCKET_X + SOCKET_W / 2, front, SOCKET_BACK, SOCKET_Z, top)
    on_tray["relay"] = box(SOCKET_X - RELAY_W / 2, SOCKET_X + RELAY_W / 2, front - RELAY_D, front, SOCKET_Z, top)
    lever = lambda x, y, w: box(x, x + w, y, y + 19, FLOOR, 13)           # lever connectors, lying flat
    # 5-way for +12 V and ground, a 2-way at each end of D1, and 3-way for the splash delay
    on_tray["lever connector 1"], on_tray["lever connector 2"] = lever(73, 20, 30), lever(41, 40, 30)
    on_tray["small lever connector 1"], on_tray["small lever connector 2"] = lever(44, 20, 13), lever(58, 20, 13)
    on_tray["delay connector 1"] = lever(71.2, 39.5, 19)
    if ALTERNATE:
        on_tray["delay connector 2"] = lever(21, 40, 19)
        on_tray["delay resistor and diode"] = box(107.8, 115.6, 15, 46, FLOOR, 16)                       # beside the relay
        on_tray["delay capacitor"] = rod("z", CAP_D, CAP_L, (CAP_X, CAP_Y, FLOOR))
    else:
        on_tray["delay connector 2"] = lever(148.3, 16, 19)                                              # under the alarm
        on_tray["delay resistor and diode"] = box(41, 72, 60, 72, FLOOR, 12)                             # behind the ground junction
        on_tray["delay capacitor"] = rod("y", CAP_D, CAP_L, (CRADLE_X, CRADLE_Y - CAP_L / 2, FLOOR + CRADLE_UP + CAP_D / 2 + 0.3))
    return {**parts, **{n: tilt(p) for n, p in on_tray.items()}}


def overlap(a, b):
    return a.intersect(b).val().Volume() if a.intersect(b).vals() else 0.0


def check(alternate):
    """List every pair of printed parts and components that overlap."""
    configure(alternate)
    shell, base, parts = hood(), tray(), envelopes()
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
            if near(a, b):
                v = overlap(solids[a], solids[b])
                if v > 0.5:
                    bad.append(f"{a} / {b}: {v:.0f} mm3")
    return not bad, f"{box_name()}: {len(names)} parts, " + ("COLLISIONS: " + "; ".join(bad) if bad else "no collisions")


def in_hood(name):
    """True for the parts fitted to the hood. The rest go in with the tray."""
    return (name in ("hood", "meter", "meter wires", "power light", "alarm", "alarm wires", "power rocker")
            or name.endswith(("switch", "cable", "outside")) or name.startswith("bracket"))


def check_path(alternate):
    """Lower the tray straight down in steps and list anything it catches on."""
    configure(alternate)
    solids = {"hood": hood(), "tray": tray(), **envelopes()}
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
    return not bad, f"{box_name()}: tray path " + ("BLOCKED: " + "; ".join(sorted(bad)) if bad else "clear")


PARTS = {
    **{f"{b}-{n}": f for b in ("primary", "alternate") for n, f in (
        ("hood", hood), ("tray", tray), ("front-gauge", front_gauge), ("rear-gauge", rear_gauge), ("side-gauge", side_gauge))},
    "angle-gauge": angle_gauge,
    "outline-gauge": outline_gauge,
    "mount-gauge": mount_gauge,
}


def folder(name):
    """Subfolder for a part: one for each box, and none for the gauges that both use."""
    first = name.split("-")[0]
    return first if first in ("primary", "alternate") else ""


def export(name, out):
    """Build one part, check that it is a single valid solid, and write its STL and STEP."""
    out = os.path.join(out, folder(name))
    os.makedirs(out, exist_ok=True)
    configure(name.startswith("alternate"))
    part = PARTS[name]()
    solids = part.solids().vals()
    # STLs are turned the way they should be printed
    flat = part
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
          + f"; opening between the legs {WIDTH - 2 * leg()[3][0]:.0f} to {2 * BRACKET_IN:.0f} mm wide, {MOUNT_D:.0f} mm deep"
          + f"; lowest point {HEIGHTS[0] + GAP - bottom_z(DEPTH):.0f} mm (primary box) and {HEIGHTS[1] + GAP - bottom_z(DEPTH):.0f} mm "
          + "(alternate box) below the Solo's front edge")
    sys.exit(0 if all(ok for ok, _ in results) else 1)


if __name__ == "__main__":
    main()
