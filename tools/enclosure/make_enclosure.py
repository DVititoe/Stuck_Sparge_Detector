"""Generate the 3D-printed control box that mounts under a Spike Solo controller.

Usage: python make_enclosure.py [output_dir]     (needs: pip install cadquery)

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
BRACKET_LENGTHS = (2.0 * IN, 2.875 * IN)     # below the mount: Arduino box, relay box (level with the bottom of its flanges)
BRACKET_L, BRACKET_T = BRACKET_LENGTHS[0], 0.125 * IN   # the length is set by configure()
BRACKET_IN, BRACKET_W = 2.25 * IN, 2.0 * IN  # from the middle of the box to the inner edge; width
BRACKET_R = 0.375 * IN                       # rounded corners, to match the Solo's feet (estimated from a photo)
BOLT_SPREAD = 7.5 * IN                       # between the left and right box holes: in line with the plate holes above them
BOLT_DROP = (0.5 * IN, 1.5 * IN)             # box holes, below the underside of the mount
# M4 x 8 flanged button-head screws, from the front of the flanges into threads in the brackets. The mounting plate is
# behind the brackets, so the screws must not be longer. The slots let the hood hang 1 mm low, clear of the
# Solo, until the screws are started; then it is pushed up onto the adhesive.
BOLT_SLOT, BOLT_TRAVEL = 4.5, 1.0            # width, and movement up and down from the middle
BOLT_HEAD, BOLT_HEAD_H, BOLT_L = 9.4, 2.2, 8.0

# ---- Box -------------------------------------------------------------------
ARDUINO_HEIGHT = 52.0  # front face height; the display and its clamp set this
RELAY_HEIGHT = 72.0    # so that the meter, level and at mid-height, clears the sloped top behind it
HEIGHT = ARDUINO_HEIGHT
DEPTH = FACE_D + MOUNT_D
WALL = 3.0
BACK = 5.0             # the flanges, thicker because the brackets hold the box by them
TOP = 4.0
FLOOR = 4.0
FIT = 0.3              # gap between hood and tray
GAP = 1.0              # between the box and the Solo, for the adhesive

# ---- Panel holes: check against the parts you buy --------------------------
SWITCH_HOLE = 16.2     # Arduino box: Daier 16 mm RGB toggle, pre-wired
SWITCH_BODY, SWITCH_DEPTH = 16.0, 29.7   # round body; depth includes the nut (1.17 in)
SWITCH_WIRES = 10.0    # room for the leads to bend behind it
# Relay box: two Daier ASW-07D-2 lighted toggles, one above the other. The nut is typical. MEASURE YOURS before printing a hood
TOGGLE_HOLE, TOGGLE_NUT = 12.2, 14.0
TOGGLE_BODY = (28.3, 16.0, 27.0)         # width, height, and depth with its terminals
TOGGLE_Z = (48.0, 20.0)                  # heights of the float alarm's switch and the temperature alarm's
ALARM_HOLE = 16.2      # Auber FLBuz-12 flashing buzzer: 19.2 mm front, 45 mm deep
ALARM_FRONT, ALARM_BODY, ALARM_DEPTH = 19.2, 16.0, 45.0
WINDOW = (51.0, 19.6)  # 0.56" 4-digit display
# Temperature meter, relay box only: 1/32 DIN, 48 x 24 x 75 mm with a 45 x 22 mm cutout (Auber SYL-1612B or Sensor Connection
# PMD1XT, from their data sheets). Its lit display also shows that the power is on, so there is no power light.
# The depth is taken from the outside of the panel, though part of the 75 mm is the bezel. The clip and the room for wires are
# ASSUMED: MEASURE YOURS before printing a hood
METER_HOLE, METER_BODY, METER_BEZEL, METER_DEPTH = (45.2, 22.4), (45.0, 22.0), (48.0, 24.0), 75.0
METER_CLIP, METER_CLIP_D = (3.0, 2.0), 10.0           # beyond the body at each side, and above and below; and front to back
METER_WIRES = 10.0                                    # behind the terminals
# Front panel positions: switches and alarm (x), and the height of the centre line (z)
SWITCH_NUT = 22.0      # across the switch's nut. ASSUMED: MEASURE YOURS before printing a hood
SWITCH_NUT_T = 4.0     # thickness of a nut behind the panel (assumed)
# Arduino box: ARM switch, alarm and display. The gaps between them, and to the ends of the front face, are all equal.
FRONT_GAP = (FRONT_W - SWITCH_NUT - ALARM_FRONT - WINDOW[0]) / 4
_arm = (WIDTH - FRONT_W) / 2 + FRONT_GAP + SWITCH_NUT / 2
_alarm = _arm + SWITCH_NUT / 2 + FRONT_GAP + ALARM_FRONT / 2
DISPLAY_X = _alarm + ALARM_FRONT / 2 + FRONT_GAP + WINDOW[0] / 2
ARDUINO_FRONT = (_arm, _alarm, 23.1)
# Relay box: the same order, with the meter in place of the display. The alarm and meter are at half the height of the panel, and the
# two switches above and below it. The gaps are again equal, counting the switches as 22 mm wide.
METER_GAP = (FRONT_W - SWITCH_NUT - ALARM_FRONT - METER_BEZEL[0]) / 4
_arm = (WIDTH - FRONT_W) / 2 + METER_GAP + SWITCH_NUT / 2
_alarm = _arm + SWITCH_NUT / 2 + METER_GAP + ALARM_FRONT / 2
METER_X = _alarm + ALARM_FRONT / 2 + METER_GAP + METER_BEZEL[0] / 2
RELAY_FRONT = (_arm, _alarm, RELAY_HEIGHT / 2)
ARM_X, ALARM_X, FRONT_Z = ARDUINO_FRONT
# Adafruit 5604 display. MEASURE YOURS: the thicknesses are typical values, from the module's face to the back of its board.
DISPLAY_W, DISPLAY_H, DISPLAY_STACK = 50.0, 26.8, 9.6
CLAMP_X, CLAMP_Z = 16.0, 16.7    # display clamp posts, from the display's centre
POST_END = WALL - 0.2 + DISPLAY_STACK - 0.3   # just short of the back of the board, so the clamps press on it
CLAMP_INSERT = 3.5     # M2.5 heat-set inserts
# ---- Rear corner and back openings ----
# In the back of the body, between the legs and close to the left one, so that the middle stays clear for a hand. The jack is
# centered between the two glands and lower, so that its plug passes between the cables.
# name: (x, z, hole diameter)
JACK_PANEL, JACK_FLANGE = 2.2, 12.0          # Switchcraft 721A: its thread is short, so the wall is thinner inside, for its 11 mm flange
REAR_HOLES = {"12 VDC": (69.7, -5.0, 8.2), "FLOAT": (59.5, 10.0, 12.7), "RTD": (80.5, 10.0, 12.7)}
# FLOAT and RTD are PG7 cable glands (3 to 6.5 mm cable); the connectors are at the far ends of their cables.
GLAND_W, GLAND_IN, GLAND_OUT = 17.4, 9.0, 22.0    # across the corners; depth inside with its nut; length outside (typical sizes)
# In the angled walls at the rear corners: (distance along the wall from its rear end, height of the centre).
POWER_AT, USB_AT = (31.0, 16.0), (11.5, 6.0)      # left corner
OFFSET_AT = (23.5, 16.0)                          # right corner, Arduino box only
# USB port: Adafruit 3318 panel cable, from its maker's drawing, on its end. Its ears lie in a pocket inside the wall.
USB_OPENING, USB_EARS = (6.9, 9.6), (10.6, 25.6)  # the socket is 6.3 x 9, the ears 10 x 25
USB_SCREWS, USB_SCREW_HOLE, USB_PROUD = 17.0, 3.5, 2.0
# Power switch: sealed snap-in rocker, E-Switch RCA1913 or similar with a 19.2 x 13 mm cutout, upright. The offset rocker,
# a momentary (ON)-OFF-(ON) type, has the same cutout. The wall is thinner around each so that its clips can catch.
# MEASURE YOURS: these switches vary by a few tenths of a millimetre.
ROCKER_HOLE = (13.2, 19.4)
ROCKER_POCKET, ROCKER_PANEL = (19.0, 25.0), 2.0    # the thinner area inside, and the thickness left there
ROCKER_BODY, ROCKER_DEPTH = (13.0, 19.2), 32.0     # depth from the outside of the wall, with room for terminals and wires

# ---- Relay box: the socket lies on its side across the back, with the relay pointing forward, both
# under the meter.
# It stands on pads, so cable ties and water can pass under it.
SOCKET_PAD = 1.5
SOCKET_X, SOCKET_BACK, SOCKET_Z = 130.0, 78.9, FLOOR + SOCKET_PAD  # centre, back face, underside
SOCKET_W, SOCKET_H, SOCKET_D = 72.0, 23.0, 31.5
SOCKET_HOLES = [(-29.5, -7.5), (29.5, 7.5)]                       # Omron PYF08A and PYFZ-08, from the centre of the face
PADS = [(95.0, 111.0), (121.0, 125.0), (135.0, 139.0), (149.0, 165.0)]   # x0, x1
RELAY_W, RELAY_D = 28.0, 32.5                                     # beyond the front of the socket
# Stiffening for the trays. All 3 mm thick.
RIB_TOP, WEB_TOP = 11.0, 19.0
RELAY_RIBS = [(37.5, 160.0, 11.0, 14.0), (37.5, 40.5, 12.0, 27.0), (104.5, 107.5, 12.0, 46.3),
              (150.5, 153.5, 12.0, 46.3)]                         # on the floor: x0, x1, y0, y1
ARDUINO_RIBS = [(67.0, 150.0, 80.0, 83.0)]                         # stiffens the back edge, behind the board
ARDUINO_RIB_TOP = 9.5                                             # below the wires from the terminals
WEBS = [95.5, 112.0, 148.0, 162.5]                                # x of the small webs behind the upright
WEB_D = 6.0
SIDE_WEB = (90.5, 93.5, 56.0)                                     # brace beside the socket: x0, x1, front end

# Splash delay, relay box only: a 4700 uF 25 V capacitor across the relay's coil. It stands in a printed cup beside the meter, with
# its leads up. The size is typical: MEASURE YOURS
CAP_D, CAP_L = 18.0, 36.0
CAP_X, CAP_Y = 170.0, 35.0
CUP_WALL, CUP_H = 2.0, 16.0                                    # the cup is open at one side, to drain and to pass a cable tie

# ---- Controller board (HW/pcb): terminals and USB face the back -------------
BOARD_X, BOARD_Y = 76.0, 14.2
BOARD_W, BOARD_D = 98.0, 64.0
BOARD_HOLES = [(4.0, 4.0), (94.0, 4.0), (4.0, 47.5), (94.0, 47.5)]   # as in gen_board.py
STANDOFF = 3.0
INSERT_D, INSERT_DEPTH = 4.0, 6.0   # M3 heat-set inserts

SLOPE = math.tan(math.radians(ANGLE))
DRAIN = (42.0, 84.5)   # in the floor's frame: near a screw, because a hole in the middle of the back edge would weaken it


RELAY = False
# Tray screws: (side of the outline, position along it from 0 to 1). The right side mirrors the left.
SCREWS = [("front corner", 0.5), ("rear corner", 0.45)]
REAR_SCREW = 28.0      # x of the left one at the back
SCREW_IN = 4.4         # from the inside of the wall


def configure(relay):
    """Choose the relay or Arduino box. Call before building a part."""
    global RELAY, HEIGHT, BRACKET_L, ARM_X, ALARM_X, FRONT_Z
    RELAY = relay
    ARM_X, ALARM_X, FRONT_Z = RELAY_FRONT if relay else ARDUINO_FRONT
    HEIGHT = RELAY_HEIGHT if relay else ARDUINO_HEIGHT
    BRACKET_L = BRACKET_LENGTHS[bool(relay)]


def front_switches():
    """The switches on the front of the box: (name, lettering, x, z, hole, nut)."""
    if RELAY:
        return [(f"{label} switch", label, ARM_X, z, TOGGLE_HOLE, TOGGLE_NUT) for label, z in zip(("FLOAT ALARM", "TEMP ALARM"), TOGGLE_Z)]
    return [("ARM switch", "ARM", ARM_X, FRONT_Z, SWITCH_HOLE, SWITCH_NUT)]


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


def on_board(px, py):
    """Position in the floor's frame of a point on the board: KiCad's x runs right to left here."""
    return BOARD_X + BOARD_W - px, BOARD_Y + py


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


def corner_engraving(text, size, u, z, right):
    """Lettering on a rear corner. On the right the wall is mirrored, so the lettering is mirrored first to read correctly.
    Seen from outside, the front of the box is to the right on the left side, and to the left on the right side."""
    s = engrave(text, size, 0, z)
    if right:
        s = s.mirror("YZ", (0, 0, 0))
    return corner_frame(right)(s.translate((u, 0, 0)))


def corner_labels(relay):
    """Engraved lettering on the rear corners: (text, size, distance along the wall, height, on the right)."""
    labels = [("POWER", 3.4, POWER_AT[0], -0.5, False)]
    if not relay:
        u, z = OFFSET_AT
        labels += [("USB", 3.4, USB_AT[0], -8.5, False), ("OFFSET", 3.4, u, -0.5, True),
                   ("+", 5, u + 11.5, z + 6, True), ("–", 5, u + 11.5, z - 6, True)]
    return labels


def back_labels():
    """Engraved lettering on the back, between the legs: (text, size, x, z)."""
    above = GLAND_W / 2 + 4.0         # clear of the glands' nuts
    (jx, jz, _), (fx, fz, _), (tx, tz, _) = (REAR_HOLES[n] for n in ("12 VDC", "FLOAT", "RTD"))
    return [("12 VDC", 3.4, jx, jz - 9.5), ("FLOAT", 3.4, fx, fz + above), ("TEMP", 3.4, tx, tz + above)]      # the jack's is below its plug


def back_engraving(text, size, x, z):
    """Lettering on the back, turned round to read correctly from behind."""
    return engrave(text, size, 0, z).rotate((0, 0, 0), (0, 0, 1), 180).translate((x, FACE_D, 0))


def front_labels(display):
    """Engraved front panel lettering: (text, size, x, z)."""
    up = FRONT_Z - 23.9               # the labels move with the parts
    labels = [("ALARM", 4, ALARM_X, 10 + up)]
    for _, label, x, z, _, _ in front_switches():      # the relay box has both lines above each switch, so it is clear which they name
        labels += ([("OFF     ON", 3.4, x, z + 10.5), (label, 4, x, z + 16.5)] if RELAY
                   else [(label, 4, x, 10 + up), ("OFF     ON", 3.4, x, 38 + up)])
    labels.append(("TEMPERATURE", 4, DISPLAY_X, 39.5) if display else ("TEMPERATURE", 4, METER_X, FRONT_Z + METER_BEZEL[1] / 2 + 5))
    return labels


def hood(display=True, extras=True):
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
        body = body.union(tilt(ledge).intersect(outside))

    # Screw bosses. Each tapers into the wall at 45 degrees, so it prints without support.
    for x, y, (nx, ny) in screw_spots():
        plane = cq.Plane(origin=(x, y, z0), xDir=(nx, ny, 0), normal=(ny, -nx, 0))
        a, b, h = -SCREW_IN - 4, 3.8, 6.6
        boss = cq.Workplane(plane).polyline([(a, 0), (b, 0), (b, h), (a, h + b - a)]).close().extrude(4.3, both=True)
        body = body.union(tilt(boss).intersect(outside)).cut(tilt(rod("z", INSERT_D, INSERT_DEPTH, (x, y, z0 - 0.01))))

    # Front panel
    for _, _, x, z, hole, _ in front_switches():
        body = body.cut(rod("y", hole, WALL + 2, (x, -1, z)))
    if not display:
        w, h = METER_HOLE
        body = body.cut(box(METER_X - w / 2, METER_X + w / 2, -1, WALL + 1, FRONT_Z - h / 2, FRONT_Z + h / 2))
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

    # Back: 12 VDC jack and cable glands
    for x, z, d in REAR_HOLES.values():
        body = body.cut(rod("y", d, WALL + 2, (x, FACE_D - WALL - 1, z)))
    x, z, _ = REAR_HOLES["12 VDC"]
    body = body.cut(rod("y", JACK_FLANGE, 6, (x, FACE_D - JACK_PANEL - 6, z)))

    # Rear corners: power switch, USB port and offset rocker
    def opening(at, hole, pocket, left, right=False):
        u, z = at
        for (w, h), y0 in ((hole, -1), (pocket, left)):
            yield corner_frame(right)(box(u - w / 2, u + w / 2, y0, WALL + 1, z - h / 2, z + h / 2))
    cuts = list(opening(POWER_AT, ROCKER_HOLE, ROCKER_POCKET, ROCKER_PANEL))
    if extras:
        cuts += opening(OFFSET_AT, ROCKER_HOLE, ROCKER_POCKET, ROCKER_PANEL, True)
        cuts += opening(USB_AT, USB_OPENING, USB_EARS, USB_PROUD)
        for s in (-1, 1):
            cuts.append(corner_frame()(rod("y", USB_SCREW_HOLE, WALL + 2, (USB_AT[0], -1, USB_AT[1] + s * USB_SCREWS / 2))))
    for text, size, u, z, right in corner_labels(not extras):
        cuts.append(corner_engraving(text, size, u, z, right))
    for text, size, x, z in back_labels():
        cuts.append(back_engraving(text, size, x, z))
    for c in cuts:
        body = body.cut(c)
    for x, z in bolts():
        for dz in (-BOLT_TRAVEL, BOLT_TRAVEL):
            body = body.cut(rod("y", BOLT_SLOT, BACK + 2, (x, DEPTH - BACK - 1, z + dz)))
        body = body.cut(box(x - BOLT_SLOT / 2, x + BOLT_SLOT / 2, DEPTH - BACK - 1, DEPTH + 1, z - BOLT_TRAVEL, z + BOLT_TRAVEL))
    return body


def tray(relay=False):
    """The floor, carrying the electronics. Print it flat."""
    body = prism(outline(WALL + FIT, WALL + FIT)).intersect(tilt(box(-20, WIDTH + 20, -20, DEPTH + 40, 0, FLOOR)))
    for x, y in corners():
        body = body.cut(tilt(rod("z", 3.4, FLOOR + 2, (x, y, -1))))
    body = body.cut(tilt(rod("z", 4, FLOOR + 2, (*DRAIN, -1))))   # weep hole, at the lowest edge
    for rib in (RELAY_RIBS if relay else ARDUINO_RIBS):
        body = body.union(tilt(box(*rib, FLOOR - 1, RIB_TOP if relay else ARDUINO_RIB_TOP)))
    if relay:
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
        d, at = CAP_D + 0.6, (CAP_X, CAP_Y, FLOOR - 1)
        cup = rod("z", d + 2 * CUP_WALL, CUP_H + 1, at).cut(rod("z", d, CUP_H + 2, (CAP_X, CAP_Y, FLOOR)))
        body = body.union(tilt(cup.cut(box(CAP_X - 4, CAP_X + 4, CAP_Y, CAP_Y + CAP_D, FLOOR, FLOOR + CUP_H + 1))))
    else:
        for hole in BOARD_HOLES:
            x, y = on_board(*hole)
            body = body.union(tilt(rod("z", 7.5, STANDOFF + 1, (x, y, FLOOR - 1))))
            body = body.cut(tilt(rod("z", INSERT_D, INSERT_DEPTH, (x, y, FLOOR + STANDOFF - INSERT_DEPTH + 0.01))))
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
    pts = [(x, y - FACE_D) for x, y in mount_outline()]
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
    """Template: lay it on the Solo's front face and underside to check ANGLE and FACE_TILT together."""
    a = math.radians(ANGLE + FACE_TILT)
    ux, uz = math.cos(a), -math.sin(a)      # along the underside, toward the back
    nx, nz = -math.sin(a), -math.cos(a)     # away from the panel
    w = 10
    c = (-w, nz * w + (-w - nx * w) * uz / ux)  # outer corner
    pts = [(0, 0), (0, 60), (-w, 60), c, (70 * ux + nx * w, 70 * uz + nz * w), (70 * ux, 70 * uz)]
    return cq.Workplane("XY").polyline(pts).close().extrude(4)


def side_gauge(slope=ANGLE, tilt=FACE_TILT):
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
    return (shell or hood(not RELAY, not RELAY)).intersect(box(edge, WIDTH - edge, -1, WALL, -60, 150))


def rear_pieces(shell=None):
    """The walls around the back openings and the power switch, in their places on the box."""
    shell, (u, z) = shell or hood(not RELAY, not RELAY), POWER_AT
    return (shell.intersect(box(50.6, 91, FACE_D - WALL, FACE_D + 1, -19, 26)),
            shell.intersect(corner_frame()(box(u - 17, u + 16, -1, WALL, z - 20, z + 18))))


def relay_front_gauge(shell=None):
    """The front panel on its own, lying on its back, to try the real switches, alarm and meter in it."""
    return front_piece(shell).rotate((0, 0, 0), (1, 0, 0), -90)


def relay_rear_gauge(shell=None):
    """The walls around the 12 VDC jack, the two cable glands and the power switch, joined in one flat plate."""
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


def relay_side_gauge():
    """The relay box seen from its left side, with the adhesive's gap added on top, so that it can rest against the Solo.
    It shows how low the box hangs, and how much room is left around it. Its back edge lines up with the back of the mount."""
    pts = [(y, solo_z(y)) for y in (0, FACE_D, DEPTH)] + [(y, bottom_z(y)) for y in (DEPTH, FACE_D, 0)]
    outer = cq.Workplane("XY").polyline(pts).close()
    return outer.extrude(3).cut(cq.Workplane("XY").polyline(pts).close().offset2D(-12).extrude(3))


def envelopes(relay=False):
    """Rough space taken by the parts, for the collision check."""
    f = FRONT_Z

    def switch(x, z, nut):
        if relay:
            w, h, d = TOGGLE_BODY
            body = box(x - w / 2, x + w / 2, WALL, WALL + d + SWITCH_WIRES, z - h / 2, z + h / 2)
        else:
            body = rod("y", SWITCH_BODY, SWITCH_DEPTH + SWITCH_WIRES, (x, WALL, z))
        return body.union(rod("y", nut, SWITCH_NUT_T, (x, WALL, z)))

    parts = {
        **{name: switch(x, z, nut) for name, _, x, z, _, nut in front_switches()},
        "alarm": rod("y", ALARM_BODY, ALARM_DEPTH - WALL + 3, (ALARM_X, WALL, f)),
    }
    for i, (x, z) in enumerate(bolts()):
        parts[f"bracket screw head {i + 1}"] = rod("y", BOLT_HEAD, BOLT_HEAD_H, (x, DEPTH - BACK - BOLT_HEAD_H, z))
    inner = FACE_D - WALL
    x, z, _ = REAR_HOLES["12 VDC"]
    parts["12 VDC jack"] = rod("y", 11.8, 21, (x, inner + WALL - JACK_PANEL - 21, z))
    parts["12 VDC plug, outside"] = rod("y", 12, 36, (x, FACE_D, z))
    for name, (x, z, _) in REAR_HOLES.items():
        if name != "12 VDC":      # the gland and its cable, bending sideways inside
            parts[f"{name} cable"] = rod("y", GLAND_W, GLAND_IN, (x, inner - GLAND_IN, z)).union(rod("y", 7, 22, (x, inner - 22, z)))
            parts[f"{name} cable, outside"] = rod("y", GLAND_W, GLAND_OUT, (x, FACE_D, z))

    def rocker(at, right=False):
        (u, z), (w, h) = at, ROCKER_BODY
        return corner_frame(right)(box(u - w / 2, u + w / 2, 0, ROCKER_DEPTH, z - h / 2, z + h / 2))
    parts["power rocker"] = rocker(POWER_AT)
    on_tray = {}      # drawn in the floor's frame
    if relay:
        def meter(w, h, y0, y1, dz=0.0):
            return box(METER_X - w / 2, METER_X + w / 2, y0, y1, f - h / 2 + dz, f + h / 2 + dz)
        (w, h), (side, edge) = METER_BODY, METER_CLIP
        parts["meter"] = meter(w, h, 0, METER_DEPTH).union(meter(w + 2 * side, h + 2 * edge, WALL, WALL + METER_CLIP_D))
        parts["meter wires"] = meter(w - 4, h - 4, METER_DEPTH, METER_DEPTH + METER_WIRES, -2)
        front, top = SOCKET_BACK - SOCKET_D, SOCKET_Z + SOCKET_H
        on_tray["relay socket"] = box(SOCKET_X - SOCKET_W / 2, SOCKET_X + SOCKET_W / 2, front, SOCKET_BACK, SOCKET_Z, top)
        on_tray["relay"] = box(SOCKET_X - RELAY_W / 2, SOCKET_X + RELAY_W / 2, front - RELAY_D, front, SOCKET_Z, top)
        for i in range(2):   # 5-way for +12 V and ground, each with a 2-way beside it for D1
            x0, y0 = ((73, 20), (41, 40))[i]
            on_tray[f"lever connector {i + 1}"] = box(x0, x0 + 30, y0, y0 + 19, FLOOR, 13)
            on_tray[f"small lever connector {i + 1}"] = box(44 + 14 * i, 57 + 14 * i, 20, 39, FLOOR, 13)   # under the switches
            x0, y0 = ((71.2, 39.5), (21, 40))[i]
            on_tray[f"delay connector {i + 1}"] = box(x0, x0 + 19, y0, y0 + 19, FLOOR, 13)               # 3-way
        on_tray["delay resistor and diode"] = box(107.8, 115.6, 15, 46, FLOOR, 16)                       # beside the relay
        on_tray["delay capacitor"] = rod("z", CAP_D, CAP_L, (CAP_X, CAP_Y, FLOOR))
        return {**parts, **{n: tilt(p) for n, p in on_tray.items()}}
    bz = FLOOR + STANDOFF

    def zone(px0, px1, py0, py1, z0, z1):
        """Space on the board, in KiCad board coordinates."""
        (x1, y0), (x0, y1) = on_board(px0, py0), on_board(px1, py1)
        return box(x0, x1, y0, y1, bz + z0, bz + z1)

    on_tray.update({
        "board": zone(0, 98, 0, 64, 0.01, 1.6),
        "terminals": zone(0.5, 28, 52.6, 63.5, 1.61, 13).union(zone(53, 97.7, 52.6, 63.5, 1.61, 13)),
        "units jumper": zone(30.4, 35.6, 57, 59.8, 1.61, 12),
        "low parts, left": zone(2.5, 17, 29, 40, 1.61, 6),
        "Q3": zone(10.5, 18.5, 43.5, 49, 1.61, 11),
        "board buzzer": zone(22.7, 35.5, 36.2, 49, 1.61, 13),
        "DISPLAY plug": zone(20, 33.5, 29, 36, 1.61, 16),
        "DC IN plug": zone(86, 94.5, 24, 31, 1.61, 16),
        "Q1": zone(56, 67, 34, 39.2, 1.61, 22),
        "regulator and capacitors": zone(57, 97, 34, 49, 1.61, 15),
        "low parts, front": zone(57, 98, 0.5, 15, 1.61, 5),
        "Nano": zone(37, 56, 1.7, 48, 1.61, 21),
        "Nano USB plug": box(on_board(52, 0)[0], on_board(41, 0)[0], BOARD_Y + 48, BOARD_Y + 63, bz + 13.2, bz + 28),   # right-angle, cable upward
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
    parts["offset rocker"] = rocker(OFFSET_AT, True)
    u, z = USB_AT       # ears, body, then the cable with room to bend
    parts["USB port"] = corner_frame()(box(u - 5, u + 5, USB_PROUD, USB_PROUD + 5, z - 12.5, z + 12.5)
                                       .union(box(u - 5, u + 5, USB_PROUD, USB_PROUD + 20, z - 6, z + 6))
                                       .union(rod("y", 8, 38, (u, USB_PROUD, z))))
    return {**parts, **{n: tilt(p) for n, p in on_tray.items()}}


def overlap(a, b):
    return a.intersect(b).val().Volume() if a.intersect(b).vals() else 0.0


# Stand-ins on the circuit board overlap each other on purpose: KiCad checks those.
ON_BOARD = {"board", "terminals", "units jumper", "low parts, left", "Q3", "board buzzer", "DISPLAY plug", "DC IN plug", "Q1",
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
    return (name in ("hood", "meter", "meter wires", "alarm", "display", "display clamp", "power rocker", "offset rocker",
                     "USB port", "12 VDC jack")
            or name.endswith(("switch", "cable", "outside")) or name.startswith("bracket"))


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
    "relay-front-gauge": relay_front_gauge,
    "relay-rear-gauge": relay_rear_gauge,
    "relay-side-gauge": relay_side_gauge,
}


def folder(name):
    """Subfolder for a part: one for each box, and none for the gauges that both use."""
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
          + f"; opening between the legs {WIDTH - 2 * leg()[3][0]:.0f} to {2 * BRACKET_IN:.0f} mm wide, {MOUNT_D:.0f} mm deep"
          + f"; lowest point {ARDUINO_HEIGHT + GAP - bottom_z(DEPTH):.0f} mm (Arduino box) and {RELAY_HEIGHT + GAP - bottom_z(DEPTH):.0f} mm "
          + "(relay box) below the Solo's front edge")
    sys.exit(0 if all(ok for ok, _ in results) else 1)


if __name__ == "__main__":
    main()
