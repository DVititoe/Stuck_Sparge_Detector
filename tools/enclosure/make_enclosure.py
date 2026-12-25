"""Generate the 3D-printed control box that bolts under a Spike Solo panel.

Usage: python make_enclosure.py [output_dir]     (needs: pip install cadquery)

Axes, in mm, with the box as the brewer sees it:
  x = left to right, y = front face (0) to back, z = up.
The top slopes to match the underside of the Solo panel, so the two front
faces line up, and the floor is parallel to it. The box is two parts: a hood
(front, sides, sloped top) that bolts to the panel, and a tray (floor, back)
that unscrews from below.

Everything on the tray is drawn in the floor's own frame, where the underside
of the floor is z = 0 and y runs back along it. tilt() then slopes it.
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cadquery as cq

# ---- Measure these on the Solo panel ---------------------------------------
WIDTH = 152.0          # panel body width, without the mounting flanges (ESTIMATE)
SOLO_DEPTH = None      # depth of the panel's underside, front to back (NOT KNOWN)
ANGLE = 15.0           # degrees the underside is off square to the front face (ESTIMATE)
                       # + : underside gets lower toward the back; - : higher
# (x, y) of the two M4 bolts into the Solo panel. The relay box needs its own, to clear the relay socket.
ARDUINO_BOLTS = [(14.0, 62.0), (120.0, 62.0)]
RELAY_BOLTS = [(46.0, 44.0), (106.0, 44.0)]
BOLTS = ARDUINO_BOLTS
                       # NOT CONFIRMED: check for clear space inside the panel first

# ---- Box -------------------------------------------------------------------
HEIGHT = 51.0          # front face height, both boxes; the display and its clamp set this
DEPTH = 100.0          # front to back
WALL = 3.0
TOP = 4.0              # thicker, because the bolts pull on it
FIT = 0.3              # gap between hood and tray

# ---- Panel holes: check against the parts you buy --------------------------
SWITCH_HOLE = 12.2     # lighted toggles; bodies up to 30 wide x 16 tall x 35 deep
ALARM_HOLE = 16.2      # Auber FLBuz-12 flashing buzzer: 19.2 mm front, 45 mm deep
ALARM_FRONT, ALARM_BODY, ALARM_DEPTH = 19.2, 16.0, 45.0
WINDOW = (51.0, 19.6)  # 0.56" 4-digit display
# Front panel positions: power switch, ARM switch and alarm (x), and the height of their centre line (z)
ARDUINO_FRONT = (18.5, 49.0, 74.0, 22.9)
RELAY_FRONT = (23.0, 76.0, 129.0, 25.5)    # evenly spaced about the middle
POWER_X, ARM_X, ALARM_X, FRONT_Z = ARDUINO_FRONT
DISPLAY_X = 122.0
# Adafruit 5604 display. MEASURE YOURS: the thicknesses are typical values, from the module's face to the back of its board.
DISPLAY_W, DISPLAY_H, DISPLAY_STACK = 50.0, 26.8, 9.6
CLAMP_X, CLAMP_Z = 16.0, 16.7    # display clamp posts, from the display's centre
POST_END = WALL - 0.2 + DISPLAY_STACK - 0.3   # just short of the back of the board, so the clamps press on it
CLAMP_INSERT = 3.5     # M2.5 heat-set inserts
# name: (y, z, hole diameter), in the floor's frame
RIGHT_HOLES = {"UNITS": (55.0, 25.5, 12.2)}     # clear of the RTD amplifier as the tray goes in
# Holes in the floor, in its frame. name: (x, y, hole diameter, space across, depth)
JACK_SEAT = (12.0, 0.8)   # Switchcraft 721A: pocket for its 11 mm flange. Leaves 2.2 mm of floor for its short thread
CONNECTORS = {"12 VDC": (13.5, 45.0, 8.2, 15, 21), "FLOAT": (13.5, 60.5, 12.2, 15, 21),
              "RTD": (13.5, 76.0, 12.2, 15, 21)}                  # the relay box has no RTD
# The USB hole is NOT FINAL: measure the Mini-B panel cable, which usually needs a slot and two screw holes
FLOOR_HOLES = {"USB": (36.0, 51.0, 22.2, 24, 24), "RESET": (36.0, 70.8, 12.2, 15, 22)}

# ---- Relay box: the socket lies on its side across the back, with the relay pointing forward between
# the ARM switch and the alarm.
# It stands on pads, so cable ties and water can pass under it.
SOCKET_PAD = 1.5
SOCKET_X, SOCKET_BACK, SOCKET_Z = 106.0, 81.5, WALL + SOCKET_PAD  # centre, back face, underside
SOCKET_W, SOCKET_H, SOCKET_D = 72.0, 23.0, 31.5
SOCKET_HOLES = [(-29.5, -7.5), (29.5, 7.5)]                       # Omron PYF08A and PYFZ-08, from the centre of the face
PADS = [(71.0, 87.0), (97.0, 101.0), (111.0, 115.0), (125.0, 141.0)]   # x0, x1
RELAY_W, RELAY_D = 28.0, 32.5                                     # beyond the front of the socket
# Stiffening for the relay tray. All 3 mm thick.
RIB_TOP, WEB_TOP = 10.0, 18.0
RIBS = [(13.5, 136.0, 11.0, 14.0), (13.5, 16.5, 12.0, 37.0), (80.5, 83.5, 12.0, 49.0),
        (126.5, 129.5, 12.0, 49.0)]                               # on the floor: x0, x1, y0, y1
WEBS = [71.5, 88.0, 124.0, 138.5]                                 # x of the webs from the upright to the back

# ---- Controller board (HW/pcb): terminals and USB face the back -------------
BOARD_X, BOARD_Y = 48.0, 16.0
BOARD_W, BOARD_D = 98.0, 64.0
BOARD_HOLES = [(4.0, 4.0), (94.0, 4.0), (4.0, 47.5), (94.0, 47.5)]   # as in gen_board.py
STANDOFF = 3.0
INSERT_D, INSERT_DEPTH = 4.0, 6.0   # M3 heat-set inserts

SLOPE = math.tan(math.radians(ANGLE))


RELAY = False


def configure(relay):
    """Choose the relay or Arduino box. Call before building a part."""
    global RELAY, BOLTS, POWER_X, ARM_X, ALARM_X, FRONT_Z
    RELAY = relay
    BOLTS = RELAY_BOLTS if relay else ARDUINO_BOLTS
    POWER_X, ARM_X, ALARM_X, FRONT_Z = RELAY_FRONT if relay else ARDUINO_FRONT


def top_z(y):
    """Height of the outside of the sloped top at depth y."""
    return HEIGHT - SLOPE * y


def tilt(shape):
    """Slope a shape drawn in the floor's frame."""
    return shape.rotate((0, 0, 0), (1, 0, 0), -ANGLE)


def tilted(x, y, z):
    """Box position of a point in the floor's frame."""
    a = math.radians(ANGLE)
    return x, y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a)


def back_y(z):
    """Inside of the back at height z, in the floor's frame. The back is upright, so there it leans forward."""
    a = math.radians(ANGLE)
    return (DEPTH - WALL - z * math.sin(a)) / math.cos(a)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def side_profile(x0, x1, points):
    """Extrude a (y, z) outline from x0 to x1."""
    return cq.Workplane("YZ").polyline(points).close().extrude(x1 - x0).translate((x0, 0, 0))


def rod(axis, d, length, at):
    """Cylinder starting at `at` and running along +axis."""
    direction = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    return cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, length, cq.Vector(*at), cq.Vector(*direction)))


def bolt_rod(x, y, d, below, above):
    """Cylinder square to the sloped top, through its outer surface at (x, y)."""
    a = math.radians(ANGLE)
    n = (0, math.sin(a), math.cos(a))
    at = cq.Vector(x, y - below * n[1], top_z(y) - below * n[2])
    return cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, below + above, at, cq.Vector(*n)))


def on_board(px, py):
    """Position in the floor's frame of a point on the board: KiCad's x runs right to left here."""
    return BOARD_X + BOARD_W - px, BOARD_Y + py


def corners():
    """Tray screw positions (x, y) in the floor's frame: front left, back left, front right, back right."""
    front, back = WALL + 3.7, DEPTH - WALL - 4.1
    left, right = WALL + 3.7, WIDTH - WALL - 3.7
    return [(left, front), (left, back), (right, front), (right, back)]


def engrave(text, size, x, z):
    return (cq.Workplane("XZ").center(x, z).text(text, size, -0.6, kind="bold", combine=False))


def hood(display=True, extras=True):
    """Front, sides and top. Print with the front face down."""
    t = TOP / math.cos(math.radians(ANGLE))
    body = side_profile(0, WIDTH, [(0, 0), (DEPTH, -SLOPE * DEPTH), (DEPTH, top_z(DEPTH)), (0, HEIGHT)])
    outside, far = body, DEPTH + 1
    body = body.cut(side_profile(WALL, WIDTH - WALL,
                                 [(WALL, -SLOPE * WALL - 2), (far, -SLOPE * far - 2), (far, top_z(far) - t), (WALL, top_z(WALL) - t)]))

    # Lip in front of the top of the tray's back, so a push on the back can't bend it inward
    y0, y1 = DEPTH - WALL - FIT - 5, DEPTH - WALL - FIT
    body = body.union(side_profile(20, WIDTH - 20, [(y0, top_z(y0) - t + 1), (y0, top_z(y0) - t), (y1, top_z(y1) - t - 4.5),
                                                    (y1, top_z(y1) - t + 1)]))

    # Screw bosses: the rear pair taper toward the front at 45 degrees or steeper, so they print without support.
    z0, z1 = WALL + FIT, 9.9
    for x, y in corners():
        wall_x, inner_x = (WALL - 1, WALL + 7.5) if x < WIDTH / 2 else (WIDTH - WALL + 1, WIDTH - WALL - 7.5)
        front = y < DEPTH / 2
        y0, y1 = (-1.5, y + 3.8) if front else (y - 3.8, y + 3.8)
        ramp = y0 if front else y0 - 8.5
        boss = (cq.Workplane("XY").polyline([(wall_x, ramp), (inner_x, y0), (inner_x, y1), (wall_x, y1)])
                .close().extrude(z1 - z0).translate((0, 0, z0)))
        body = body.union(tilt(boss).intersect(outside)).cut(tilt(rod("z", INSERT_D, INSERT_DEPTH, (x, y, z0 - 0.01))))

    # Front panel
    for x in (POWER_X, ARM_X):
        body = body.cut(rod("y", SWITCH_HOLE, WALL + 2, (x, -1, FRONT_Z)))
    body = body.cut(rod("y", ALARM_HOLE, WALL + 2, (ALARM_X, -1, FRONT_Z)))
    up = FRONT_Z - ARDUINO_FRONT[3]   # the labels move with the parts
    labels = [("POWER", 4, POWER_X, 9 + up), ("ARM", 4, ARM_X, 9 + up), ("ALARM", 4, ALARM_X, 9 + up),
              ("OFF     ON", 3.4, POWER_X, 37 + up), ("OFF     ON", 3.4, ARM_X, 37 + up)]
    if display:
        w, h = WINDOW
        body = body.cut(box(DISPLAY_X - w / 2, DISPLAY_X + w / 2, -1, WALL + 1, FRONT_Z - h / 2, FRONT_Z + h / 2))
        # Pocket behind the opening for a 1 mm clear sheet
        body = body.cut(box(DISPLAY_X - w / 2 - 1.8, DISPLAY_X + w / 2 + 1.8, WALL - 1.2, WALL + 1,
                            FRONT_Z - h / 2 - 2, FRONT_Z + h / 2 + 2))
        body = body.cut(box(DISPLAY_X - 25.5, DISPLAY_X + 25.5, WALL, 12, FRONT_Z - 13.9, FRONT_Z))   # clear of the boss
        for x in (DISPLAY_X - CLAMP_X, DISPLAY_X + CLAMP_X):   # posts for the two display clamps
            for z in (FRONT_Z - CLAMP_Z, FRONT_Z + CLAMP_Z):
                body = body.union(rod("y", 6.5, POST_END - WALL + 0.5, (x, WALL - 0.5, z)))
                body = body.cut(rod("y", CLAMP_INSERT, INSERT_DEPTH, (x, POST_END - INSERT_DEPTH, z)))
        labels.append(("TEMPERATURE", 4, DISPLAY_X, 38.5))
    for text, size, x, z in labels:
        body = body.cut(engrave(text, size, x, z))

    if extras:
        for y, z, d in RIGHT_HOLES.values():
            body = body.cut(tilt(rod("x", d, WALL + 2, (WIDTH - WALL - 1, y, z))))
    for x, y in BOLTS:
        body = body.cut(bolt_rod(x, y, 4.5, TOP + 2, 2))
    return body


def tray(relay=False):
    """Floor and back, carrying the electronics. Print floor down."""
    a = math.radians(ANGLE)
    t, floor = TOP / math.cos(a), WALL / math.cos(a)      # measured straight up
    x0, x1, front, yb = WALL + FIT, WIDTH - WALL - FIT, WALL + FIT, DEPTH - WALL
    low = lambda y: -SLOPE * y
    body = side_profile(x0, x1, [(front, low(front)), (DEPTH, low(DEPTH)), (DEPTH, top_z(DEPTH) - t - FIT),
                                 (yb, top_z(yb) - t - FIT), (yb, low(yb) + floor), (front, low(front) + floor)])
    for x in (62.0, 124.0):   # gussets stiffen the back
        body = body.union(tilt(side_profile(x - 1.5, x + 1.5, [(back_y(WALL) - 8, WALL - 1), (back_y(WALL) + 1, WALL - 1),
                                                               (back_y(15) + 1, 15)])))
    for x, y in corners():
        body = body.cut(tilt(rod("z", 3.4, WALL + 2, (x, y, -1))))
    body = body.cut(tilt(rod("z", 4, WALL + 2, (WIDTH / 2, back_y(WALL) - 3, -1))))   # weep hole, at the lowest point
    for name, (x, y, d, _, _) in CONNECTORS.items():
        if not (relay and name == "RTD"):
            body = body.cut(tilt(rod("z", d, WALL + 2, (x, y, -1))))
    x, y = CONNECTORS["12 VDC"][:2]
    body = body.cut(tilt(rod("z", JACK_SEAT[0], 5, (x, y, WALL - JACK_SEAT[1]))))

    if relay:
        # The relay socket stands against this upright: two screw holes, or slots for cable ties
        # Its right end stops short of the socket's, to pass the rear screw boss as the tray goes in
        x0, x1, y = SOCKET_X - SOCKET_W / 2, SOCKET_X + SOCKET_W / 2 - 1.5, SOCKET_BACK + 0.3
        body = body.union(tilt(box(x0, x1, y, y + 2.6, WALL - 1, 27.5)))
        for x in WEBS:
            web = side_profile(x - 1.5, x + 1.5, [(y + 1, WALL - 1), (back_y(WALL) + 1, WALL - 1),
                                                  (back_y(WEB_TOP) + 1, WEB_TOP), (y + 1, WEB_TOP)])
            # Notch at the floor's low edge, so water can reach the weep hole
            web = web.cut(box(x - 2, x + 2, back_y(WALL) - 5, back_y(WALL) - 1, WALL, WALL + 2.5))
            body = body.union(tilt(web))
        for rib in RIBS:
            body = body.union(tilt(box(*rib, WALL - 1, RIB_TOP)))
        for x in PADS:
            body = body.union(tilt(box(*x, SOCKET_BACK - SOCKET_D, y + 1, WALL - 1, SOCKET_Z)))
        for x in (90, 104, 118):
            body = body.cut(tilt(box(x, x + 4, y - 1, y + 3.6, 8.5, 20)))
            body = body.cut(tilt(box(x, x + 4, y - 1, y + 3.6, WALL, WALL + 2.5)))   # drain, and the way out for a tie
        for dx, dz in SOCKET_HOLES:
            body = body.cut(tilt(rod("y", 4.5, 5, (SOCKET_X + dx, y - 1, SOCKET_Z + SOCKET_H / 2 + dz))))
    else:
        for hole in BOARD_HOLES:
            x, y = on_board(*hole)
            body = body.union(tilt(rod("z", 7.5, STANDOFF + 1, (x, y, WALL - 1))))
            body = body.cut(tilt(rod("z", INSERT_D, INSERT_DEPTH, (x, y, 1))))
        for x, y, d, _, _ in FLOOR_HOLES.values():
            body = body.cut(tilt(rod("z", d, WALL + 2, (x, y, -1))))
    return body


def drill_template():
    """Marks the two bolt holes: hook the lip over the panel's front edge and centre it left to right."""
    a = math.radians(ANGLE)
    uy, uz = math.cos(a), -math.sin(a)      # along the underside, toward the back
    ny, nz = -math.sin(a), -math.cos(a)     # away from the panel
    end = (max(y for _, y in BOLTS) + 12) / uy
    plate = side_profile(0, WIDTH, [(0, 0), (end * uy, end * uz), (end * uy + 3 * ny, end * uz + 3 * nz),
                                    (3 * ny, 3 * nz)])
    part = plate.union(side_profile(0, WIDTH, [(-3, 10), (0, 10), (0, 0), (3 * ny, 3 * nz), (-3, 3 * nz)]))
    for x, y in BOLTS:
        part = part.cut(bolt_rod(x, y, 2.5, 6, 6).translate((0, 0, -HEIGHT)))
    # Turn it so the plate lies flat on the print bed
    return part.rotate((0, 0, 0), (1, 0, 0), ANGLE)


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
    parts = {
        "power switch": box(POWER_X - 15, POWER_X + 15, WALL, 38, f - 8, f + 8),
        "ARM switch": box(ARM_X - 15, ARM_X + 15, WALL, 38, f - 8, f + 8),
        "alarm": rod("y", ALARM_BODY, ALARM_DEPTH - WALL + 3, (ALARM_X, WALL, f)),
    }
    for i, (x, y) in enumerate(BOLTS):
        parts[f"bolt head {i + 1}"] = bolt_rod(x, y, 10, TOP + 7, -TOP)
    on_tray = {}      # drawn in the floor's frame
    for name, (x, y, _, size, depth) in CONNECTORS.items():
        if not (relay and name == "RTD"):
            on_tray[f"{name} connector"] = rod("z", size, depth, (x, y, WALL))
    if relay:
        front, top = SOCKET_BACK - SOCKET_D, SOCKET_Z + SOCKET_H
        on_tray["relay socket"] = box(SOCKET_X - SOCKET_W / 2, SOCKET_X + SOCKET_W / 2, front, SOCKET_BACK, SOCKET_Z, top)
        on_tray["relay"] = box(SOCKET_X - RELAY_W / 2, SOCKET_X + RELAY_W / 2, front - RELAY_D, front, SOCKET_Z, top)
        for i in range(2):   # 5-way for +12 V and ground, each with a 2-way beside it for D1
            on_tray[f"lever connector {i + 1}"] = box(25, 55, 50 + 19.5 * i, 69 + 19.5 * i, WALL, 12)
            on_tray[f"small lever connector {i + 1}"] = box(28 + 18 * i, 41 + 18 * i, 18, 37, WALL, 12)   # under the switches
        return {**parts, **{n: tilt(p) for n, p in on_tray.items()}}
    bz = WALL + STANDOFF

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
        "Nano USB plug": box(on_board(52, 0)[0], on_board(41, 0)[0], BOARD_Y + 48, BOARD_Y + 60, bz + 12, bz + 20.3),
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
        on_tray[f"{name} (floor)"] = rod("z", size, depth, (x, y, WALL))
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
    return (name in ("hood", "power switch", "ARM switch", "alarm", "display", "display clamp")
            or name.endswith("button") or name.startswith("bolt"))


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
    "arduino-drill-template": drill_template,
    "relay-drill-template": drill_template,
}


def folder(name):
    """Subfolder for a part: one for each box, and none for the angle gauge, which both use."""
    if name.startswith("relay"):
        return "relay"
    return "" if name == "angle-gauge" else "arduino"


def export(name, out):
    """Build one part, check that it is a single valid solid, and write its STL and STEP."""
    out = os.path.join(out, folder(name))
    os.makedirs(out, exist_ok=True)
    configure(name.startswith("relay"))
    part = PARTS[name]()
    solids = part.solids().vals()
    # STLs are turned the way they should be printed
    flat = part.rotate((0, 0, 0), (1, 0, 0), 90) if name.endswith("hood") or name == "display-clamp" else part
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
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(f, r) for f in (check, check_path) for r in (False, True)] + [pool.submit(export, n, out) for n in PARTS]
        results = [j.result() for j in jobs]
    for _, line in results:
        print(line)
    if SOLO_DEPTH is None:
        print("NOTE: SOLO_DEPTH is not set, so the box depth is unchecked against the Solo panel")
    elif DEPTH > SOLO_DEPTH:
        print(f"WARNING: the box is {DEPTH - SOLO_DEPTH:.0f} mm deeper than the Solo panel's underside")
    sys.exit(0 if all(ok for ok, _ in results) else 1)


if __name__ == "__main__":
    main()
