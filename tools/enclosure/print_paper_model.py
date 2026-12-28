"""Full-size paper model of the Arduino box, to cut out, fold and glue.

Usage: python print_paper_model.py [out.pdf]     (needs: pip install cadquery reportlab)
US Letter pages, landscape. Every size and position comes from make_enclosure.py.
"""
import math
import os
import sys

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import make_enclosure as m

INK, GREY, BLUE, TAB = HexColor("#111111"), HexColor("#607d8b"), HexColor("#1565c0"), HexColor("#e3e8ea")
RED, BRACKET, METAL, BOARD = HexColor("#c62828"), HexColor("#e65100"), HexColor("#cfd8dc"), HexColor("#dcedc8")
LEVER, SWING = 6.0, 9.0        # typical lever, and how far its tip leans (assumed)
ALARM_STICKS_OUT = 9.0         # assumed, as in the pictures
SEGMENTS = {"1": "bc", "2": "abged", "5": "afgcd", "F": "afge"}
W, H = (v / mm for v in landscape(letter))
COS = math.cos(math.radians(m.ANGLE))
m.configure(False)
LEFT = m.left_side()           # outline, front to back
EDGES = [(math.dist(p, q), p[1], q[1]) for p, q in zip(LEFT, LEFT[1:])]     # length, y at its front end, y at its back end
FRONT_X0, FRONT_LEN = LEFT[0][0], m.WIDTH - 2 * LEFT[0][0]
BACK_LEN = m.WIDTH - 2 * LEFT[-1][0]

# A wider spacing for the bottom connectors, to compare: 23 mm apart instead of 16.
# Checked for collisions with make_enclosure.py's own checks.
WIDER = {"12 VDC": 46.0, "FLOAT": 69.0, "RTD": 92.0}      # y

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(__file__), "..", "..", "HW", "enclosure", "arduino", "arduino-paper-model.pdf")
c = canvas.Canvas(out, pagesize=landscape(letter))
c.setTitle("Stuck Sparge Detector: paper model of the Arduino box")
page_no = 0


# ---- Drawing helpers, in mm ------------------------------------------------
def text(s, x, y, size=3.2, bold=False, colour=INK, centre=False):
    c.setFillColor(colour)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    (c.drawCentredString if centre else c.drawString)(x, y, s)


def line(p, q, kind="cut"):
    """cut: solid. fold: dashed, folds back. valley: blue dash-dot, folds toward you. thin: a mark. bracket: orange."""
    colour, width, dash = {"cut": (INK, 0.35, []), "fold": (INK, 0.25, [2.5, 1.5]), "valley": (BLUE, 0.35, [4, 1.2, 0.8, 1.2]),
                           "thin": (GREY, 0.18, []), "snip": (INK, 0.2, []), "bracket": (BRACKET, 0.5, [])}[kind]
    c.setStrokeColor(colour)
    c.setLineWidth(width)
    c.setDash(dash)
    c.line(*p, *q)
    c.setDash([])


def fill(points, colour):
    c.setFillColor(colour)
    p = c.beginPath()
    p.moveTo(*points[0])
    for q in points[1:]:
        p.lineTo(*q)
    p.close()
    c.drawPath(p, stroke=0, fill=1)


def tab(p, q, depth, inset=None):
    """Glue tab on the right-hand side of the edge p to q."""
    n = math.dist(p, q)
    ux, uy = (q[0] - p[0]) / n, (q[1] - p[1]) / n
    k = min(depth * 0.7 if inset is None else inset, n / 3)
    a = (p[0] + ux * k + uy * depth, p[1] + uy * k - ux * depth)
    b = (q[0] - ux * k + uy * depth, q[1] - uy * k - ux * depth)
    fill([p, a, b, q], TAB)
    line(p, a)
    line(a, b)
    line(b, q)
    line(p, q, "fold")


def circle(x, y, d, colour=None, dash=(), width=0.25, stroke=INK):
    c.setStrokeColor(stroke)
    c.setLineWidth(width)
    c.setDash(list(dash))
    if colour:
        c.setFillColor(colour)
    c.circle(x, y, d / 2, stroke=1, fill=1 if colour else 0)
    c.setDash([])


def cross(x, y, r=2.0):
    line((x - r, y), (x + r, y), "thin")
    line((x, y - r), (x, y + r), "thin")


def rect(x, y, w, h, colour=None, stroke=INK, width=0.25):
    c.setStrokeColor(stroke)
    c.setLineWidth(width)
    if colour:
        c.setFillColor(colour)
    c.rect(x, y, w, h, stroke=1, fill=1 if colour else 0)


def page(title, note=""):
    global page_no
    if page_no:
        c.showPage()
    page_no += 1
    c.scale(mm, mm)
    text(f"{page_no}. {title}", 10, H - 13, 5.2, True)
    text(note, 10, H - 18, 3)
    x, y = W - 10 - 50, H - 14           # a check of the scale on every page
    line((x, y), (x + 50, y), "snip")
    for i in range(6):
        line((x + 10 * i, y), (x + 10 * i, y + (3 if i in (0, 5) else 1.8)), "snip")
    text("50 mm: check with a ruler", x + 25, y - 3.4, 2.6, centre=True)


def digits(x, y):
    """152F on the 0.56 inch display."""
    w, h, t, pitch = 7.6, 14.2, 1.6, 12.4
    c.setFillColor(HexColor("#ff5252"))
    for i, ch in enumerate("152F"):
        x0, y0, mid = x + (i - 1.5) * pitch - w / 2, y - h / 2, h / 2
        spans = {"a": (t, h - t, w - 2 * t, t), "g": (t, mid - t / 2, w - 2 * t, t), "d": (t, 0, w - 2 * t, t),
                 "f": (0, mid + 0.4, t, mid - 0.8), "b": (w - t, mid + 0.4, t, mid - 0.8),
                 "e": (0, 0.4, t, mid - 0.8), "c": (w - t, 0.4, t, mid - 0.8)}
        for s in SEGMENTS[ch]:
            a, b, sw, sh = spans[s]
            c.rect(x0 + a, y0 + b, sw, sh, stroke=0, fill=1)


# ---- Front panel parts, centred on x, y ------------------------------------
def switch(x, y, colour=RED):
    circle(x, y, m.SWITCH_NUT, METAL)
    c.setStrokeColor(INK)
    c.setFillColor(colour)
    c.roundRect(x - LEVER / 2, y - LEVER / 2, SWING + LEVER, LEVER, LEVER / 2, stroke=1, fill=1)
    circle(x - SWING, y, LEVER, None, (0.8, 0.8), 0.2, GREY)
    cross(x, y)


def alarm(x, y):
    circle(x, y, m.ALARM_FRONT, RED)
    cross(x, y)


def display(x, y):
    w, h = m.WINDOW
    rect(x - w / 2, y - h / 2, w, h, INK)
    digits(x, y)


def engraved(X, Y):
    """The panel's lettering, at its real size."""
    for s, size, x, z in m.front_labels(True):
        b = m.engrave(s, size, x, z).val().BoundingBox()
        cap = b.zlen / 0.74
        if "  " in s:                    # OFF and ON are one engraving with a gap between
            text("OFF", X(b.xmin), Y(b.zmin), cap, True)
            text("ON", X(b.xmax) - c.stringWidth("ON", "Helvetica-Bold", cap), Y(b.zmin), cap, True)
        else:
            text(s, X((b.xmin + b.xmax) / 2), Y(b.zmin), cap, True, centre=True)


# ---- Walls -----------------------------------------------------------------
def walls(x0, y0, spans, folds, tabs):
    """A strip of walls seen from outside. spans: (length, y at its left, y at its right). Returns the left end of each.

    folds: how each inner edge folds. tabs: which ends have a glue tab.
    """
    bottom = lambda y: y0 - m.SLOPE * y
    top = lambda y: y0 + m.top_z(y)
    x, starts = x0, []
    for n, (length, ya, yb) in enumerate(spans):
        starts.append(x)
        line((x, bottom(ya)), (x + length, bottom(yb)))
        line((x, top(ya)), (x + length, top(yb)))
        if n:
            line((x, bottom(ya)), (x, top(ya)), folds[n - 1])
        x += length
    ya, yb = spans[0][1], spans[-1][2]
    if "left" in tabs:
        tab((x0, top(ya)), (x0, bottom(ya)), 9)
    else:
        line((x0, bottom(ya)), (x0, top(ya)))
    if "right" in tabs:
        tab((x, bottom(yb)), (x, top(yb)), 9)
    else:
        line((x, bottom(yb)), (x, top(yb)))
    return starts


back_to_front = lambda e: (e[0], e[2], e[1])


def front_page():
    page("Front and front corners", "Printed side out. Poke a pin through the three + marks to find the same places on the back.")
    corner = EDGES[0]
    x0, y0 = (W - 2 * corner[0] - FRONT_LEN) / 2, 105
    _, xf, _ = walls(x0, y0, [back_to_front(corner), (FRONT_LEN, 0, 0), corner], ["fold", "fold"], ("left", "right"))
    X, Y = lambda x: xf + x - FRONT_X0, lambda z: y0 + z
    switch(X(m.ARM_X), Y(m.FRONT_Z))
    alarm(X(m.ALARM_X), Y(m.FRONT_Z))
    display(X(m.DISPLAY_X), Y(m.FRONT_Z))
    cross(X(m.DISPLAY_X), Y(m.FRONT_Z))
    engraved(X, Y)
    text("LEFT FRONT CORNER", x0 + corner[0] / 2, y0 + 22, 2.8, colour=GREY, centre=True)
    text("RIGHT FRONT CORNER", xf + FRONT_LEN + corner[0] / 2, y0 + 22, 2.8, colour=GREY, centre=True)
    text("glue behind LEFT SIDE", x0 - 1, y0 - 21, 2.8, colour=GREY)
    text("glue behind RIGHT SIDE", xf + FRONT_LEN + corner[0] - 28, y0 - 21, 2.8, colour=GREY)
    text("The red lever shows ON; the dashed circle shows where it goes for OFF. Nut size, lever size and swing are assumed: measure the real switch.",
         W / 2, 60, 3, centre=True)
    text("To try real parts, glue this sheet to thin card and cut the holes: 16.2 mm (5/8\") for the switch and alarm, "
         "51 x 19.6 mm for the display.", W / 2, 55, 3, centre=True)


def side_page():
    page("Sides and back", "Printed side out. Blue lines fold the other way: toward you.")
    y0, gap = 143, 20
    side = EDGES[1:]
    length = sum(e[0] for e in side)
    xl = (W - 2 * length - gap) / 2
    left = walls(xl, y0, [back_to_front(e) for e in reversed(side)], ["valley", "fold"], ("left",))
    right = walls(xl + length + gap, y0, side, ["fold", "valley"], ("right",))
    text("LEFT SIDE", left[1] + 10, y0 + 12, 3.4, True)
    text("RIGHT SIDE", right[1] + 10, y0 + 12, 3.4, True)
    text("front", left[2] + 4, y0 + 30, 2.8, colour=GREY)
    text("front", right[0] + 4, y0 + 30, 2.8, colour=GREY)
    text("glue tab: back", xl + 6, y0 - 1, 2.8, colour=GREY)
    text("glue tab: back", right[2] + 14, y0 - 1, 2.8, colour=GREY)
    for name, (y, z, d) in m.RIGHT_HOLES.items():
        _, by, bz = m.tilted(0, y, z)
        x = right[0] + by - side[0][1]
        circle(x, y0 + bz, 15, METAL)
        circle(x, y0 + bz, 9, white)
        cross(x, y0 + bz)
        text(name, x, y0 + bz - 11.5, 2.8, colour=GREY, centre=True)
    # The back, seen from behind, so its x runs right to left
    x0, z0 = (W - BACK_LEN) / 2, 30
    low, high = -m.SLOPE * m.DEPTH, m.top_z(m.DEPTH)
    rect(x0, z0, BACK_LEN, high - low, width=0.35)
    # The brackets lie flat against the back. Their outer edges are just past its ends.
    zb = z0 + m.solo_z(m.DEPTH) - m.BRACKET_L - low
    for s in (-1, 1):
        inner, end = W / 2 + s * m.BRACKET_IN, W / 2 + s * BACK_LEN / 2
        fill([(inner, zb), (end, zb), (end, z0 + high - low), (inner, z0 + high - low)], HexColor("#fff3e0"))
        line((inner, zb), (inner, z0 + high - low), "bracket")
        line((inner, zb), (end, zb), "bracket")
        text("BRACKET", (inner + end) / 2, zb + 3, 2.8, True, BRACKET, True)
    rect(x0, z0, BACK_LEN, high - low, width=0.35)
    for x, z in m.bolts():
        px, pz = x0 + m.WIDTH - LEFT[-1][0] - x, z0 + z - low
        c.setStrokeColor(INK)
        c.roundRect(px - m.BOLT_SLOT / 2, pz - m.BOLT_SLOT / 2 - m.BOLT_TRAVEL, m.BOLT_SLOT, m.BOLT_SLOT + 2 * m.BOLT_TRAVEL,
                    m.BOLT_SLOT / 2, stroke=1, fill=0)
        cross(px, pz, 3.5)
    text("BACK, seen from behind", W / 2, z0 + 32, 3.4, True, centre=True)
    text("bracket screw slots, two at each end", W / 2, z0 + 26, 2.8, colour=GREY, centre=True)
    text("this edge at the top", W / 2, z0 + high - low - 5, 2.8, colour=GREY, centre=True)
    text(f"Orange: the two brackets, flat against the back. Each is {m.BRACKET_W:.1f} mm wide here, so its outer edge is "
         f"{m.BRACKET_IN + m.BRACKET_W - BACK_LEN / 2:.1f} mm past the end of the back.", W / 2, 22, 3, centre=True)
    text("Finished size: 200 mm wide, 131 mm deep, 52 mm tall at the front.", W / 2, 17, 3, centre=True)


def outline_points(X, Y, flat):
    """The outline as page points, front left round to front right. flat: distance along the sheet at depth y."""
    pts = LEFT + [(m.WIDTH - x, y) for x, y in reversed(LEFT)]
    return [(X(x), Y(flat(y))) for x, y in pts]


def top_page():
    page("Top", "Printed side up. This face goes against the underside of the Solo. Fold all the flaps down.")
    flat = lambda y: y / COS if y <= m.FACE_D else m.FACE_D / COS + y - m.FACE_D
    x0, y0 = (W - m.WIDTH) / 2, 27
    pts = outline_points(lambda x: x0 + x, lambda v: y0 + v, flat)
    for p, q in zip(pts, pts[1:] + pts[:1]):
        tab(q, p, 9)
    line(pts[3], pts[-4], "valley")
    yb = y0 + flat(m.DEPTH)
    for s in (-1, 1):                    # where the brackets pass behind the back edge
        inner, end = W / 2 + s * m.BRACKET_IN, W / 2 + s * BACK_LEN / 2
        line((inner, yb), (inner, yb - 12), "bracket")
        line((inner, yb - 0.6), (end, yb - 0.6), "bracket")
        text("BRACKET", (inner + end) / 2, yb - 6, 2.8, True, BRACKET, True)
        text("behind this edge", (inner + end) / 2, yb - 10, 2.4, colour=BRACKET, centre=True)
    text("FRONT EDGE", W / 2, y0 + 5, 3.4, True, centre=True)
    text("TOP, sloped part: under the Solo", W / 2, y0 + 48, 4, True, centre=True)
    text("Level part: under the Solo's plastic mount", W / 2, y0 + 112, 3.4, True, centre=True)
    text("fold slightly toward you (12 degrees)", W / 2, y0 + flat(m.FACE_D) + 2.5, 2.8, colour=BLUE, centre=True)
    text("BACK EDGE", W / 2, y0 + flat(m.DEPTH) - 5, 3.4, True, centre=True)


# ---- Floor -----------------------------------------------------------------
def floor_parts():
    """Bottom connectors and reset button: name, x, y, hole."""
    names = {"RTD": "TEMP PROBE"}
    return [(names.get(n, n), *v[:3]) for n, v in {**m.CONNECTORS, **m.FLOOR_HOLES}.items()]


def rocker(x, y, face):
    """The power switch, centred on x, y: from outside, or the space it takes inside."""
    w, h = (15, 21) if face else m.ROCKER_BODY          # typical size of its rim
    rect(x - w / 2, y - h / 2, w, h, INK if face else METAL)
    if face:
        rect(x - 5, y - 8, 10, 16, HexColor("#424242"), white)
        text("I", x, y + 3, 4.5, True, white, True)
        text("O", x, y - 6, 4.5, True, white, True)
    else:
        text("POWER", x, y - 0.8, 2.6, True, centre=True)


def floor_outside():
    page("Floor, underside", "Printed side down. You see this looking up from the front. Fold the flaps back, and don't glue them: they tuck inside the walls.")
    x0, y1 = (W - m.WIDTH) / 2, H - 38
    X, Y = lambda x: x0 + x, lambda y: y1 - y
    pts = outline_points(X, Y, lambda y: y / COS)
    for p, q in zip(pts, pts[1:] + pts[:1]):
        tab(p, q, 14, 11)
    text("FRONT EDGE", W / 2, Y(6), 3.4, True, centre=True)
    text("BACK EDGE, the lowest", W / 2, Y(m.DEPTH / COS - 20), 3.4, True, centre=True)
    for name, x, y, d in floor_parts():
        circle(X(x), Y(y), 15, None, (1, 1), 0.2, GREY)
        circle(X(x), Y(y), d, METAL)
        cross(X(x), Y(y))
        if name == "TEMP PROBE":
            text(name, X(x), Y(y) - 11, 2.8, True, centre=True)
        else:
            text(name, X(x) + (9 if name == "RESET" else -c_width(name, 2.8) - 9), Y(y) - 1, 2.8, True)
    rocker(X(m.ROCKER[0]), Y(m.ROCKER[1]), True)
    text("POWER", X(m.ROCKER[0]) + 9.5, Y(m.ROCKER[1]) - 1, 2.8, True)
    x, y = m.USB
    (w, h), (ew, eh) = m.USB_OPENING, m.USB_EARS
    c.setDash([1, 1])
    rect(X(x) - ew / 2, Y(y) - eh / 2, ew, eh, None, GREY, 0.2)
    c.setDash([])
    rect(X(x) - w / 2, Y(y) - h / 2, w, h, METAL)
    text("USB", X(x) + ew / 2 + 1.5, Y(y) - 1, 2.8, True)
    for x, y in m.corners():
        circle(X(x), Y(y), 5.5, METAL)
        circle(X(x), Y(y), 2.5)
    circle(X(m.WIDTH / 2), Y(m.back_y() - 5), 4, INK)
    text("drain", X(m.WIDTH / 2) + 4, Y(m.back_y() - 5) - 1, 2.8, colour=GREY)
    text("The real box has no labels here yet. These names are only for the model.", X(128), Y(46), 3, colour=GREY, centre=True)
    text("Dashed circles: 15 mm, the space allowed for each connector. Small circles near the edge: tray screws.",
         X(128), Y(41), 3, colour=GREY, centre=True)


def c_width(s, size):
    return c.stringWidth(s, "Helvetica-Bold", size)


def floor_inside():
    page("Floor, inside", "Glue this to the back of page 5, front edge to front edge. Then glue the stand-ins on it.")
    x0, y0 = (W - m.WIDTH) / 2, 35
    X, Y = lambda x: x0 + x, lambda y: y0 + y
    trim = 1.5
    pts = [(X(x), Y(y / COS)) for x, y in m.outline(trim, trim)]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        line(p, q)
    text("FRONT EDGE", W / 2, Y(5), 3.4, True, centre=True)
    text("BACK EDGE", W / 2, Y(m.DEPTH / COS - 12), 3.4, True, centre=True)
    for name, x, y, _ in floor_parts():
        circle(X(x), Y(y), 15, METAL)
        text(name, X(x), Y(y) - 0.8, 2.1, True, centre=True)
    rocker(X(m.ROCKER[0]), Y(m.ROCKER[1]), False)
    x, y = m.USB
    circle(X(x), Y(y), 12, METAL)
    text("USB", X(x), Y(y) - 0.8, 2.3, True, centre=True)
    rect(X(m.BOARD_X), Y(m.BOARD_Y), m.BOARD_W, m.BOARD_D, BOARD)
    text("CIRCUIT BOARD", X(m.BOARD_X + m.BOARD_W / 2), Y(m.BOARD_Y + m.BOARD_D / 2), 4, True, centre=True)
    text("space for the wires", X(m.BOARD_X + m.BOARD_W / 2), Y(m.BOARD_Y + m.BOARD_D + 18), 3, colour=GREY, centre=True)
    for x, y in m.corners():
        circle(X(x), Y(y), 7.6)
    text("screw post", X(m.WIDTH - 46), Y(m.corners()[2][1] - 1), 2.6, colour=GREY)


# ---- Stand-ins -------------------------------------------------------------
def tube(x, y, name, d, length):
    """Strip that rolls into a tube. The bottom edge has a fringe to fold inward and glue down."""
    w, over, fringe = math.pi * d, 8, 5
    fill([(x + w, y + fringe), (x + w + over, y + fringe), (x + w + over, y + fringe + length), (x + w, y + fringe + length)], TAB)
    rect(x, y, w + over, fringe + length, width=0.35)
    line((x, y + fringe), (x + w + over, y + fringe), "fold")
    line((x + w, y + fringe), (x + w, y + fringe + length), "thin")
    for i in range(1, int((w + over) / 5)):
        line((x + 5 * i, y), (x + 5 * i, y + fringe), "snip")
    middle = x + w / 2
    if length > 14:
        text(name, middle, y + fringe + length / 2 + 0.5, 3, True, centre=True)
        text(f"{d:g} x {length:.0f} mm", middle, y + fringe + length / 2 - 4, 2.6, colour=GREY, centre=True)
    else:
        text(f"{name}, {d:g} x {length:.0f} mm", middle, y + fringe + length / 2 - 1, 2.6, True, centre=True)
    return w + over


def sleeve(x, y, name, w, d, length):
    """Strip that folds into a rectangular tube, with the same fringe."""
    over, fringe = 8, 5
    end = x + 2 * (w + d)
    fill([(end, y + fringe), (end + over, y + fringe), (end + over, y + fringe + length), (end, y + fringe + length)], TAB)
    rect(x, y, end + over - x, fringe + length, width=0.35)
    line((x, y + fringe), (end + over, y + fringe), "fold")
    for xf in (x + d, x + d + w, x + 2 * d + w, end):
        line((xf, y), (xf, y + fringe), "snip")
        line((xf, y + fringe), (xf, y + fringe + length), "fold")
    text(name, x + d / 2, y + fringe + length / 2 + 0.5, 3, True, centre=True)
    text(f"{w:g} x {d:g} x {length:.0f}", x + d / 2, y + fringe + length / 2 - 4, 2.4, colour=GREY, centre=True)
    return end + over - x


def tube_page():
    page("Stand-ins: tubes", "Roll each strip so the grey end is covered, and glue it. Snip the fringe, fold it inward and glue the tube in place. POWER folds into a square tube.")
    wall = m.WALL
    y = 121
    x = 12
    x += sleeve(x, y, "POWER", *m.ROCKER_BODY, m.ROCKER_DEPTH) + 3
    x += tube(x, y, "ARM switch", m.SWITCH_BODY, wall + m.SWITCH_DEPTH) + 3
    x += tube(x, y, "ALARM body", m.ALARM_BODY, wall + m.ALARM_DEPTH) + 3
    tube(x, y, "UNITS button", 15, wall + 22)
    y, x = 78, 12
    for name, v in {**m.CONNECTORS, **m.FLOOR_HOLES}.items():
        x += tube(x, y, {"RTD": "TEMP PROBE"}.get(name, name), 15, m.FLOOR + v[4]) + 5
    x = 12
    x += tube(x, 40, "USB", 12, m.USB_PROUD + 20) + 5
    x += tube(x, 40, "ALARM front", m.ALARM_FRONT, ALARM_STICKS_OUT) + 5
    text("Behind the front panel: ARM and ALARM body. Behind the right side: UNITS.", x + 2, 62, 3)
    text("On the floor: POWER, 12 VDC, FLOAT, TEMP PROBE, RESET and USB.", x + 2, 57, 3)
    text("Outside, on the red circle: ALARM front (its height is assumed).", x + 2, 52, 3)
    text("ARM lever: glue on a 20 mm (3/4\") piece of drinking straw, leaning toward", x + 2, 47, 3)
    text("ON or OFF. The length is a guess: measure your switch.", x + 2, 42, 3)
    text("The tubes are the space each part is allowed, not its real shape. Wires need room too: about 10 mm behind the ARM switch.", 12, 30, 3, colour=GREY)


def carton(x, y, name, w, d, h, face=None, colour=white):
    """Open box, printed side out: its lid with four walls. x, y: lower left of the net. Returns the size of the net."""
    f = 5                                 # flanges that fold inward, to glue it down
    x1, y1 = x + h + f, y + h + f
    x2, y2 = x1 + w, y1 + d
    fill([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], colour)
    # front and back walls, with corner tabs
    for ya, s in ((y1, -1), (y2, 1)):
        yb = ya + s * h
        for xa, t in ((x1, -1), (x2, 1)):
            p, q = (xa, ya), (xa, yb)
            tab(*((q, p) if s * t > 0 else (p, q)), 5, 1.5)
        line((x1, ya), (x2, ya), "fold")
        tab(*(((x1, yb), (x2, yb)) if s < 0 else ((x2, yb), (x1, yb))), f, 1.5)
    # side walls
    for xa, s in ((x1, -1), (x2, 1)):
        xb = xa + s * h
        line((xa, y1), (xb, y1))
        line((xa, y2), (xb, y2))
        line((xa, y1), (xa, y2), "fold")
        tab(*(((xb, y2), (xb, y1)) if s < 0 else ((xb, y1), (xb, y2))), f, 1.5)
    if face:
        face(x1, y1)
    else:
        text(name, (x1 + x2) / 2, (y1 + y2) / 2 - 1, 2.6 if w < 25 else 3, True, centre=True)
    return w + 2 * (h + f), d + 2 * (h + f)


def board_parts():
    """Size and place of the tall parts on the board, from the collision check's stand-ins: name -> (x, y, w, d, height)."""
    env = m.envelopes(False)
    top = m.FLOOR + m.STANDOFF + 1.6
    found = {}
    for name in ("Nano", "RTD amplifier", "terminals", "DISPLAY plug", "DC IN plug", "Q1", "board buzzer"):
        level = env[name].rotate((0, 0, 0), (1, 0, 0), m.ANGLE)      # undo the floor's slope
        for i, s in enumerate(sorted(level.solids().vals(), key=lambda s: s.BoundingBox().xmin)):
            b = s.BoundingBox()
            found[f"{name} {i + 1}" if name == "terminals" else name] = (
                b.xmin - m.BOARD_X, b.ymin - m.BOARD_Y, b.xlen, b.ylen, b.zmax - top)
    return top, found


def carton_page():
    page("Stand-ins: boxes", "Fold every line back. Glue the corner tabs inside, fold the outer flaps inward and glue the box down.")
    top, parts = board_parts()

    def board(x, y):
        for name, (px, py, w, d, _) in parts.items():
            rect(x + px, y + py, w, d, METAL if name in glued else None, GREY)
            label = glued.get(name, {"DISPLAY plug": "DISP", "DC IN plug": "DC IN", "board buzzer": "buzzer"}.get(name, name))
            text(label, x + px + w / 2, y + py + d / 2 - 0.8, 2.1, True, centre=True)
        text("this edge at the front", x + 21, y + 2, 2.4, colour=GREY, centre=True)

    glued = {"Nano": "NANO", "RTD amplifier": "AMPLIFIER", "terminals 1": "TERMINALS 1", "terminals 2": "TERMINALS 2"}
    w1, h1 = carton(9, 101, "", m.BOARD_W, m.BOARD_D, top, board, BOARD)
    sizes = {k: parts[k][2:] for k in glued}
    w2, h2 = carton(9 + w1 + 6, 97, "NANO", *sizes["Nano"])
    _, h3 = carton(9, 12, "AMPLIFIER", *sizes["RTD amplifier"])
    x = 9 + sizes["RTD amplifier"][0] + 2 * (sizes["RTD amplifier"][2] + 5) + 6
    depth = m.WALL - 0.2 + m.DISPLAY_STACK
    w4, _ = carton(x, 22, "DISPLAY", m.DISPLAY_W, m.DISPLAY_H, depth)
    x += w4 + 5
    _, h5 = carton(x, 10, "TERMINALS 1", *sizes["terminals 1"])
    carton(x, 10 + h5 + 4, "TERMINALS 2", *sizes["terminals 2"])
    for i, s in enumerate(("The green BOARD goes on the green", "area of page 6. NANO, AMPLIFIER", "and TERMINALS go on the board.",
                           "DISPLAY goes behind the front.")):
        text(s, 9 + w1 + 6 + w2 + 4, 186 - 4.6 * i, 3)


# ---- Another layout --------------------------------------------------------
def layout_page():
    page("Try other layouts", "Cut out a panel and hold it over the front of the model. Or put the loose parts on the blank panel and move them about.")
    x0, yb = 12, 129
    X, Y = lambda x: x0 + x - FRONT_X0, lambda z: yb + z
    f = m.FRONT_Z
    rect(x0, yb, FRONT_LEN, m.HEIGHT, INK, width=0.35)
    switch(X(m.ARM_X), Y(f))
    alarm(X(m.ALARM_X), Y(f))
    display(X(m.DISPLAY_X), Y(f))
    rect(X(m.DISPLAY_X) - m.WINDOW[0] / 2, Y(f) - m.WINDOW[1] / 2, *m.WINDOW, None, white)
    text("ARM", X(m.ARM_X), Y(6), 5, True, white, True)
    text("ALARM", X(m.ALARM_X), Y(6), 5, True, white, True)
    text("OFF", X(m.ARM_X) - 11, Y(38), 4, True, white)
    text("ON", X(m.ARM_X) + 11 - c_width("ON", 4), Y(38), 4, True, white)
    text("PROBE TEMP", X(m.DISPLAY_X), Y(38), 5, True, white, True)
    x = x0 + FRONT_LEN + 6
    text("Larger, white lettering", x, yb + 47, 4.5, True)
    for i, s in enumerate(("The parts are in the same places as on page 2.", "The lettering is larger and white, like the Solo's,",
                           "and the display's label says which temperature", "it is. The real design still has the small lettering.")):
        text(s, x, yb + 41 - 4.6 * i, 3)
    rect(x0, 68, FRONT_LEN, m.HEIGHT, width=0.35)
    text("BLANK PANEL", x0 + 3, 71, 2.6, colour=GREY)
    # Loose parts
    switch(x0 + 12, 50)
    alarm(x0 + 38, 50)
    display(x0 + 77, 50)
    xs = x0 + 3
    for s in ("ARM", "ALARM", "PROBE TEMP", "OFF   ON"):
        w = c_width(s, 5) + 4
        rect(xs, 27, w, 7, stroke=GREY)
        text(s, xs + 2, 28.8, 5, True)
        xs += w + 3
    # The bottom connectors, today's spacing and the wider one
    xs, base = x0 + FRONT_LEN + 24, 118
    names = {"12 VDC": "12 VDC", "FLOAT": "FLOAT", "RTD": "TEMP PROBE"}
    text("Bottom connectors", xs - 18, base, 4.5, True)
    first = m.CONNECTORS["12 VDC"][1]
    for title, places, x in (("Now: 16 mm apart", {n: v[1] for n, v in m.CONNECTORS.items()}, xs),
                             ("Wider: 23 mm", WIDER, xs + 44)):
        text(title, x - 18 + 4, base - 7, 3, True)
        for n, yy in places.items():
            py = base - 20 - (yy - min(places.values()))
            circle(x, py, 15, METAL)
            text(names[n], x, py - 0.8, 2, True, centre=True)
        rect(x - 14, base - 78, 28, 68, width=0.35)
    for i, s in enumerate(("Hold your fingers around the middle one, as if", "to unscrew its plug. Can you turn it without", "touching the others?")):
        text(s, xs - 18, 34 - 4.4 * i, 3)


def first_page():
    page("Paper model of the Arduino box, full size", "Generated from the 3D design. Print all pages one-sided at 100% (\"Actual size\"), not \"Fit to page\". Use card stock if you can.")
    steps = [
        ("You need", ["Scissors or a knife and ruler, a glue stick, removable tape, a pin and a 6 mm drinking straw.",
                      "Score each fold with an empty pen first."]),
        ("Quick version: pages 2 to 5", ["The outside only, with every control in its place. Leave out step 4 and the inside of the floor."]),
        ("1. Check the size", ["Measure the 50 mm line on each page. If it is wrong, print again at 100%."]),
        ("2. Front (page 2)", ["Cut out along the solid lines. Fold the two corners back."]),
        ("3. Walls (page 3)", ["Glue the front's tabs behind LEFT SIDE and RIGHT SIDE, then the side tabs inside BACK.",
                               "Match the top edges. You now have a ring of walls."]),
        ("4. Parts behind the walls (pages 7 and 8)", ["Glue ARM, ALARM body and DISPLAY behind the front, and UNITS behind the right side,",
                                                       "centered on the pinholes."]),
        ("5. Top (page 4)", ["Fold its flaps down and glue them inside the walls, with FRONT EDGE at the front."]),
        ("6. Floor (pages 5 to 8)", ["Glue page 6 to the back of page 5. Glue the other tubes and boxes on it, each on its own name.",
                                     "Tuck the floor in from below, FRONT EDGE at the front, and hold it with removable tape."]),
        ("7. Hold it under the Solo", ["Unplug the Solo first. Use removable tape, with the box's front edge in line with the Solo's."]),
    ]
    y = H - 28
    for head, lines in steps:
        text(head, 10, y, 3.7, True)
        y -= 4.6
        for s in lines:
            text(s, 10, y, 3.1)
            y -= 4.3
        y -= 1.9
    pictures = os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure", "arduino")
    for name, px in (("arduino-front.png", 10), ("arduino-below.png", 92)):
        c.drawImage(os.path.join(pictures, name), px, 9, 80, 80 * 1000 / 1400)
    x = 181
    text("Lines", x, H - 28, 3.7, True)
    for i, (kind, s) in enumerate((("cut", "Cut"), ("fold", "Fold back, away from you"), ("valley", "Fold toward you"), ("bracket", "Edge of a bracket"))):
        line((x, H - 33.5 - 5.5 * i), (x + 16, H - 33.5 - 5.5 * i), kind)
        text(s, x + 19, H - 34.5 - 5.5 * i, 3.1)
    fill([(x, H - 58), (x + 16, H - 58), (x + 16, H - 54), (x, H - 54)], TAB)
    text("Glue tab or tuck-in flap", x + 19, H - 57, 3.1)
    text("Try these with the box in place", x, H - 68, 3.7, True)
    tests = [("From where you stand to brew, can you", "read every label?"),
             ("Reach under and switch POWER. Can you find", "it, and tell by feel whether it's on?"),
             ("Flip ARM on and off. Do your knuckles hit", "the alarm?"),
             ("Do the bracket lines on the back match your", "brackets, and clear the POWER switch?"),
             ("Close your eyes and plug in each cable from", "below. Can you tell the connectors apart?"),
             ("Hold a plug and turn its ring. Is there room", "beside its neighbors?"),
             ("Press RESET and UNITS. Can you find them,", "and could you hit them by accident?"),
             ("Reach for the Solo's own switches. Does the", "box or its cables get in the way?"),
             ("Compare the lettering and connector spacing", "on page 9.")]
    y = H - 74
    for a, b in tests:
        rect(x, y - 0.6, 3.2, 3.2)
        text(a, x + 5.5, y, 3.1)
        if b:
            y -= 4.3
            text(b, x + 5.5, y, 3.1)
        y -= 6.6


for draw in (first_page, front_page, side_page, top_page, floor_outside, floor_inside, tube_page, carton_page, layout_page):
    draw()
c.save()
print(f"{page_no} pages; walls {sum(e[0] for e in EDGES):.1f} mm a side, front {FRONT_LEN:.1f}, back {BACK_LEN:.1f}")
