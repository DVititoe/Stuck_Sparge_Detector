"""Generate the 3D-printed control box that hangs under a Spike Solo panel.

Usage: python make_enclosure.py [output_dir]     (needs: pip install cadquery)

Axes, in mm, with the box as the brewer sees it:
  x = left to right, y = front face (0) to back, z = up.
The top slopes to match the underside of the Solo panel, so the two front
faces line up. The box is two parts: a hood (front, sides, sloped top) and a
tray (floor, back) that unscrews from below while the hood stays attached.
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cadquery as cq

# ---- Measure these on the Solo panel ---------------------------------------
WIDTH = 152.0          # panel body width, without the mounting flanges (ESTIMATE)
SOLO_DEPTH = None      # depth of the panel's underside, front to back (NOT KNOWN)
ANGLE = 15.0           # degrees the underside is off square to the front face.
                       # + : underside gets lower toward the back; - : higher

# ---- Box -------------------------------------------------------------------
HEIGHT = 84.0          # front face height; the siren needs this much
DEPTH = 118.0          # front to back; the 100 mm board needs this much
WALL = 3.0
FIT = 0.3              # gap between hood and tray

# ---- Panel holes: check against the parts you buy --------------------------
SWITCH_HOLE = 12.2     # lighted toggles
SIREN_HOLE = 28.5
SIREN_BODY = 43.0      # siren diameter behind or in front of the panel
WINDOW = (51.0, 19.6)  # 0.56" 4-digit display
FRONT_Z = 48.0         # centre line of the front panel parts
POWER_X, ARM_X, SIREN_X, DISPLAY_X = 17.0, 41.0, 73.0, 121.5
# name: (y, z, hole diameter)
RIGHT_HOLES = {"12 VDC": (50, 38, 12.2), "FLOAT": (75, 38, 12.2), "RTD": (98, 38, 12.2)}
LEFT_HOLES = {"USB-C": (60, 42, 22.2), "RESET": (84, 38, 12.2), "UNITS": (102, 38, 12.2)}

# ---- Controller board (HW/pcb): USB end to the left, terminals to the right -
BOARD_X, BOARD_Y = 33.0, 6.0
BOARD_W, BOARD_L = 85.0, 100.0
STANDOFF = 6.0
INSERT_D, INSERT_DEPTH = 4.0, 6.0   # M3 heat-set inserts

SLOPE = math.tan(math.radians(ANGLE))


def top_z(y):
    """Height of the outside of the sloped top at depth y."""
    return HEIGHT - SLOPE * y


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def side_profile(x0, x1, points):
    """Extrude a (y, z) outline from x0 to x1."""
    return cq.Workplane("YZ").polyline(points).close().extrude(x1 - x0).translate((x0, 0, 0))


def rod(axis, d, length, at):
    """Cylinder starting at `at` and running along +axis."""
    direction = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    return cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, length, cq.Vector(*at), cq.Vector(*direction)))


def corners():
    """Tray screw positions (x, y)."""
    return [(x, y) for x in (WALL + 5, WIDTH - WALL - 5) for y in (WALL + 5, DEPTH - WALL - 7)]


def engrave(text, size, x, z):
    return (cq.Workplane("XZ").center(x, z).text(text, size, -0.6, kind="bold", combine=False))


def hood(display=True, extras=True):
    """Front, sides and top. Print with the front face down."""
    t = WALL / math.cos(math.radians(ANGLE))
    body = side_profile(0, WIDTH, [(0, 0), (DEPTH, 0), (DEPTH, top_z(DEPTH)), (0, HEIGHT)])
    far = DEPTH + 1
    body = body.cut(side_profile(WALL, WIDTH - WALL,
                                 [(WALL, -1), (far, -1), (far, top_z(far) - t), (WALL, top_z(WALL) - t)]))

    # Screw bosses: the rear pair taper toward the front, so they print without support.
    z0, z1 = WALL + FIT, 13.0
    for x, y in corners():
        wall_x, inner_x = (WALL - 1, WALL + 10) if x < WIDTH / 2 else (WIDTH - WALL + 1, WIDTH - WALL - 10)
        front = y < DEPTH / 2
        y0, y1 = (WALL - 1, y + 5) if front else (y - 5, y + 5)
        ramp = y0 if front else y0 - 11
        boss = (cq.Workplane("XY").polyline([(wall_x, ramp), (inner_x, y0), (inner_x, y1), (wall_x, y1)])
                .close().extrude(z1 - z0).translate((0, 0, z0)))
        body = body.union(boss).cut(rod("z", INSERT_D, INSERT_DEPTH, (x, y, z0 - 0.01)))

    # Front panel
    for x, d in ((POWER_X, SWITCH_HOLE), (ARM_X, SWITCH_HOLE), (SIREN_X, SIREN_HOLE)):
        body = body.cut(rod("y", d, WALL + 2, (x, -1, FRONT_Z)))
    labels = [("STUCK SPARGE DETECTOR", 6, WIDTH / 2, 10), ("POWER", 4.5, POWER_X, 31), ("ARM", 4.5, ARM_X, 31),
              ("OFF  ON", 3.6, POWER_X, 62), ("OFF  ON", 3.6, ARM_X, 62), ("ALARM", 4.5, SIREN_X, 21)]
    if display:
        w, h = WINDOW
        body = body.cut(box(DISPLAY_X - w / 2, DISPLAY_X + w / 2, -1, WALL + 1, FRONT_Z - h / 2, FRONT_Z + h / 2))
        # Pocket behind the opening for a 1 mm clear sheet
        body = body.cut(box(DISPLAY_X - w / 2 - 1.8, DISPLAY_X + w / 2 + 1.8, WALL - 1.2, WALL + 1,
                            FRONT_Z - h / 2 - 2.5, FRONT_Z + h / 2 + 2.5))
        for z in (FRONT_Z - 20, FRONT_Z + 20):   # posts for the display clamp
            body = body.union(rod("y", 8, 9, (DISPLAY_X, WALL - 0.5, z)))
            body = body.cut(rod("y", INSERT_D, INSERT_DEPTH, (DISPLAY_X, WALL + 8.5 - INSERT_DEPTH, z)))
        labels.append(("TEMPERATURE", 4.5, DISPLAY_X, 21))
    for text, size, x, z in labels:
        body = body.cut(engrave(text, size, x, z))

    # Side panels. The relay box has only the 12 VDC jack and the float connector.
    for name, (y, z, d) in RIGHT_HOLES.items():
        if extras or name != "RTD":
            body = body.cut(rod("x", d, WALL + 2, (WIDTH - WALL - 1, y, z)))
    if extras:
        for y, z, d in LEFT_HOLES.values():
            body = body.cut(rod("x", d, WALL + 2, (-1, y, z)))
    return body


def tray(relay=False):
    """Floor and back, carrying the electronics. Print floor down."""
    t = WALL / math.cos(math.radians(ANGLE))
    x0, x1 = WALL + FIT, WIDTH - WALL - FIT
    yb = DEPTH - WALL
    body = box(x0, x1, WALL + FIT, DEPTH, 0, WALL)
    body = body.union(side_profile(x0, x1, [(yb, 0), (DEPTH, 0), (DEPTH, top_z(DEPTH) - t - FIT),
                                            (yb, top_z(yb) - t - FIT)]))
    for x in (28.0, WIDTH - 28.0):   # gussets stiffen the back
        body = body.union(side_profile(x - 1.5, x + 1.5, [(yb - 8, WALL - 1), (yb + 1, WALL - 1), (yb + 1, 30)]))
    for x, y in corners():
        body = body.cut(rod("z", 3.4, WALL + 2, (x, y, -1)))
    body = body.cut(rod("z", 4, WALL + 2, (WIDTH / 2, yb - 3, -1)))   # weep hole

    if relay:
        # The relay socket lies on its side against this upright: slots for its screws or cable ties.
        body = body.union(box(40, 44, 40, 112, WALL - 1, 37))
        for y in (46, 60, 74, 88, 102):
            body = body.cut(box(39, 45, y, y + 4, 8, 32))
    else:
        for px in (4.0, BOARD_L - 4.0):
            for py in (4.0, BOARD_W - 4.0):
                x, y = BOARD_X + py, BOARD_Y + px
                body = body.union(rod("z", 8, STANDOFF + 1, (x, y, WALL - 1)))
                body = body.cut(rod("z", INSERT_D, INSERT_DEPTH, (x, y, WALL + STANDOFF - INSERT_DEPTH)))
    return body


def display_clamp():
    """Bar that holds the display backpack against the window."""
    bar = box(-5, 5, 0, 4, -25, 25)
    for z in (-20, 20):
        bar = bar.cut(rod("y", 3.4, 6, (0, -1, z)))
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
    f, right, left = FRONT_Z, WIDTH - WALL, WALL
    parts = {
        "power switch": box(POWER_X - 8, POWER_X + 8, WALL, 38, f - 8, f + 8),
        "ARM switch": box(ARM_X - 8, ARM_X + 8, WALL, 38, f - 8, f + 8),
        "siren": rod("y", SIREN_BODY, 38, (SIREN_X, WALL, f)),
        "12 VDC jack": rod("x", 16, 22, (right - 22, *RIGHT_HOLES["12 VDC"][:2])),
        "float connector": rod("x", 16, 22, (right - 22, *RIGHT_HOLES["FLOAT"][:2])),
    }
    if relay:
        parts["relay and socket"] = box(44, 116, 42, 112, WALL, WALL + 30)
        return parts
    bz = WALL + STANDOFF

    def on_board(px0, px1, py0, py1, z0, z1):
        return box(BOARD_X + py0, BOARD_X + py1, BOARD_Y + px0, BOARD_Y + px1, bz + z0, bz + z1)

    parts.update({
        "board": on_board(0, 100, 0, 85, 0.01, 1.6),
        "low board parts": on_board(2, 98, 9, 84, 1.61, 13.5),
        "Nano": on_board(43, 61, 0, 46, 1.61, 21),
        "Nano USB plug": box(BOARD_X - 28, BOARD_X, BOARD_Y + 46, BOARD_Y + 58, bz + 10, bz + 20),
        "RTD amplifier": on_board(70, 100, 15, 45, 1.61, 24),
        "RTD wires": on_board(100, 108, 15, 45, 12, 24),
        "display": box(DISPLAY_X - 25.4, DISPLAY_X + 25.4, WALL, 15, f - 14, f + 14),
        "RTD connector": rod("x", 16, 22, (right - 22, *RIGHT_HOLES["RTD"][:2])),
        "USB-C socket": rod("x", 24, 24, (left, *LEFT_HOLES["USB-C"][:2])),
        "reset button": rod("x", 15, 22, (left, *LEFT_HOLES["RESET"][:2])),
        "units button": rod("x", 15, 22, (left, *LEFT_HOLES["UNITS"][:2])),
    })
    return parts


def overlap(a, b):
    return a.intersect(b).val().Volume() if a.intersect(b).vals() else 0.0


# Stand-ins on the circuit board overlap each other on purpose: KiCad checks those.
ON_BOARD = {"board", "low board parts", "Nano", "RTD amplifier"}


def check(relay):
    """List every pair of printed parts and components that overlap."""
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


PARTS = {
    "arduino-hood": hood,
    "arduino-tray": tray,
    "relay-hood": lambda: hood(False, False),
    "relay-tray": lambda: tray(True),
    "display-clamp": display_clamp,
    "angle-gauge": angle_gauge,
}


def export(name, out):
    """Build one part, check that it is a single valid solid, and write its STL and STEP."""
    part = PARTS[name]()
    solids = part.solids().vals()
    # STLs are turned the way they should be printed
    flat = part.rotate((0, 0, 0), (1, 0, 0), 90) if name.endswith("hood") or name == "display-clamp" else part
    b = flat.val().BoundingBox()
    flat = flat.translate((-b.xmin, -b.ymin, -b.zmin))
    cq.exporters.export(flat, os.path.join(out, name + ".stl"), tolerance=0.05, angularTolerance=0.2)
    cq.exporters.export(part, os.path.join(out, name + ".step"))
    ok = len(solids) == 1 and solids[0].isValid()
    return ok, (f"{name}: {'ok' if ok else 'BAD SOLID'}, {b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} mm, "
                f"{part.val().Volume() / 1000:.0f} cm3")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure")
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(check, r) for r in (False, True)] + [pool.submit(export, n, out) for n in PARTS]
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
