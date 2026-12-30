"""Full-size paper model of the outside of the Arduino box, to cut out, fold and glue.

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
SEGMENTS = {"1": "bc", "2": "abged", "5": "afgcd", "F": "afge"}
W, H = (v / mm for v in landscape(letter))
COS = math.cos(math.radians(m.ANGLE))
m.configure(False)
LEFT = m.left_side()[:4]       # outline of the body, front to back
EDGES = [(math.dist(p, q), p[1], q[1]) for p, q in zip(LEFT, LEFT[1:])]     # length, y at its front end, y at its back end
FRONT_X0, FRONT_LEN = LEFT[0][0], m.WIDTH - 2 * LEFT[0][0]
BACK_LEN = m.WIDTH - 2 * LEFT[-1][0]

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


def rocker(x, y, marks):
    """A rocker switch seen from outside, upright. marks: what is on its upper and lower ends."""
    rect(x - 7.5, y - 10.5, 15, 21, INK)            # typical size of its rim
    rect(x - 5, y - 8, 10, 16, HexColor("#424242"), white)
    text(marks[0], x, y + 3, 4.5, True, white, True)
    text(marks[1], x, y - 6, 4.5, True, white, True)
    cross(x, y)


def side_page():
    page("Sides", "Printed side out. The two rear corners carry the switches and the USB port.")
    y0, gap = 105, 20
    side = EDGES[1:]
    length = sum(e[0] for e in side)
    xl = (W - 2 * length - gap) / 2
    left = walls(xl, y0, [back_to_front(e) for e in reversed(side)], ["fold"], ("left",))
    right = walls(xl + length + gap, y0, side, ["fold"], ("right",))
    end = right[1] + side[1][0]                     # rear end of the right side
    u, z = m.POWER_AT
    rocker(left[0] + u, y0 + z, "IO")
    u, z = m.USB_AT
    (w, h), x = m.USB_OPENING, left[0] + u
    rect(x - w / 2, y0 + z - h / 2, w, h, METAL)
    for s in (-1, 1):
        circle(x, y0 + z + s * m.USB_SCREWS / 2, m.USB_SCREW_HOLE)
    rocker(end - m.OFFSET_AT[0], y0 + m.OFFSET_AT[1], "+-")
    for s, size, u, z, on_right in m.corner_labels(False):
        if len(s) > 1:                              # + and - are drawn on the rocker instead
            text(s, end - u if on_right else left[0] + u, y0 + z, size / 0.74 * 0.72, True, centre=True)
    for x, s in ((left[0] + side[1][0] / 2, "LEFT REAR CORNER"), (right[1] + side[1][0] / 2, "RIGHT REAR CORNER")):
        text(s, x, y0 - 12.8, 2.6, colour=GREY, centre=True)
    for x, s in ((left[1] + side[0][0] / 2, "LEFT SIDE"), (right[0] + side[0][0] / 2, "RIGHT SIDE")):
        for i, word in enumerate(s.split()):              # the panel is narrow
            text(word, x, y0 - 4 - 3 * i, 2.2, True, centre=True)
    text("glue tab: behind BACK", xl - 9, y0 - 28, 2.8, colour=GREY)
    text("glue tab: behind BACK", end - 20, y0 - 28, 2.8, colour=GREY)
    text("The front's tabs go behind the free edges of LEFT SIDE and RIGHT SIDE.", W / 2, 60, 3, centre=True)
    text("Rocker rims are typical sizes: measure the real switches.", W / 2, 55, 3, centre=True)


def back_page():
    page("Back and flanges", "Printed side out. The back faces the opening between the legs.")
    low, high = m.bottom_z(m.FACE_D), m.top_z(m.FACE_D)
    x0, z0 = (W - BACK_LEN) / 2, 118
    X, Z = lambda x: x0 + BACK_LEN - (x - LEFT[-1][0]), lambda z: z0 + z - low      # seen from behind: x runs right to left
    (xf, _), _, _, (xj, _) = m.leg()
    for a, b in ((xf, xj), (m.WIDTH - xj, m.WIDTH - xf)):
        a, b = sorted((X(a), X(b)))
        fill([(a, z0), (b, z0), (b, z0 + high - low), (a, z0 + high - low)], TAB)
        text("glue the leg here", (a + b) / 2, z0 + 24, 2.6, colour=GREY, centre=True)
    for x in (xj, m.WIDTH - xj):
        line((X(x), z0), (X(x), z0 + high - low), "thin")
    rect(x0, z0, BACK_LEN, high - low, width=0.35)
    for name, (x, z, d) in m.REAR_HOLES.items():
        circle(X(x), Z(z), m.GLAND_W if name != "12 VDC" else 12, METAL)
        circle(X(x), Z(z), 6 if name == "12 VDC" else 5, INK)
        cross(X(x), Z(z), 1.5)
    for s, size, x, z in m.back_labels(False):
        text(s, X(x), Z(z) - size * 0.35, size / 0.74 * 0.72, True, centre=True)
    text("BACK, seen from behind", X(118), z0 + 28, 3.4, True, centre=True)
    text("keep this part clear for your hand", X(118), z0 + 22, 2.8, colour=GREY, centre=True)
    # Flanges
    w, h = m.BRACKET_W, high - low
    zb = 28
    for s, name in ((-1, "RIGHT"), (1, "LEFT")):
        fx = W / 2 + s * 40 - w / 2
        inner = fx + w if s < 0 else fx            # the edge nearest the opening
        lw = m.leg()[2][0] - m.leg()[1][0]
        a, b = sorted((inner, inner + s * lw))
        fill([(a, zb), (b, zb), (b, zb + h), (a, zb + h)], TAB)
        r, o = m.BRACKET_R, fx if s < 0 else fx + w            # o: the outer edge, rounded at the bottom
        arc = [(o - s * r * (1 - math.sin(t)), zb + r * (1 - math.cos(t))) for t in (math.pi / 2 * i / 12 for i in range(13))]
        outline = [(inner, zb)] + arc + [(o, zb + h), (inner, zb + h)]
        for p, q in zip(outline, outline[1:] + outline[:1]):
            line(p, q)
        text("glue the leg here", (a + b) / 2, zb + h / 2, 2.4, colour=GREY, centre=True)
        for x, z in m.bolts()[:2]:
            px = inner + s * (m.WIDTH / 2 - x - m.BRACKET_IN)
            circle(px, zb + z - low, m.BOLT_HEAD, METAL)
            cross(px, zb + z - low, 3)
        text(f"{name} FLANGE", fx + w / 2, zb + 4, 2.8, True, BRACKET, True)
        text("front, facing you as you brew", fx + w / 2, zb - 5, 2.6, colour=GREY, centre=True)
    text("Each flange is as wide as its bracket (2\") and covers it. The real one is 5 mm thick: glue it to thick card if you like.",
         W / 2, 90, 3, centre=True)
    text("To try real parts, cut the holes: 8 mm (5/16\") for the jack, and 1/2\" for the cable glands or 5 mm for just a cable.",
         W / 2, 14, 3, centre=True)


def leg_page():
    page("Legs", "Printed side out. Fold every line back to make a box, and glue the tabs inside. The front tabs glue flat onto BACK.")
    (xf, yf), (xb, yb), (xi, _), _ = m.leg()
    long, wide, h = math.dist((xf, yf), (xb, yb)), xi - xb, m.top_z(m.DEPTH) - m.bottom_z(m.DEPTH)
    lean = (xf - xb) / long                          # sine of the angle the legs lean outward
    across, shift = wide * math.sqrt(1 - lean ** 2), wide * lean
    y0 = 78
    for s, x0, name in ((1, 17, "LEFT"), (-1, W - 17, "RIGHT")):
        # Seen from outside. Left leg, from the left: inner wall (front to back), back, outer wall (back to front).
        at = lambda x, y: (x0 + s * x, y0 + y)

        def edge_tab(p, q, d=8, inset=None):         # keeps the tab outside on the mirrored net too
            tab(*((p, q) if s > 0 else (q, p)), d, inset)
        edge_tab(at(0, h), at(0, 0), 8)
        edge_tab(at(2 * long + wide, 0), at(2 * long + wide, h), 8)
        for a, b in ((long, 0), (long + wide, 0)):
            line(at(a, 0), at(a, h), "fold")
        for y, up in ((0, -1), (h, 1)):
            edges = ((long, long + wide), (long + wide, 2 * long + wide))
            for a, b in edges:
                line(at(a, y), at(b, y))
            line(at(0, y), at(long, y), "fold")
            # Top and bottom, hinged on the inner wall. The front of the leg is at x = 0.
            p, q = at(shift, y + up * across), at(long + shift, y + up * across)
            tabs = ((at(0, y), p), (p, q), (q, at(long, y)))
            for i, (a, b) in enumerate(tabs):
                if i == 0:
                    line(a, b)                       # against BACK
                else:
                    edge_tab(*((a, b) if up < 0 else (b, a)), 7)
            text("TOP" if up > 0 else "UNDERSIDE", *at((long + shift) / 2, y + up * across / 2 - 1), 2.8, True, centre=True)
        text(f"{name} LEG", *at(long / 2, h / 2 + 3), 3, True, centre=True)
        text("side facing", *at(long / 2, h / 2 - 2), 2.5, colour=GREY, centre=True)
        text("the opening", *at(long / 2, h / 2 - 5.5), 2.5, colour=GREY, centre=True)
        text("glue on", *at(long + wide / 2, h / 2 + 1), 2.6, colour=GREY, centre=True)
        text("the flange", *at(long + wide / 2, h / 2 - 3), 2.6, colour=GREY, centre=True)
        text("outer side", *at(1.5 * long + wide, h / 2), 2.8, colour=GREY, centre=True)
    text("The legs are level and 52 mm tall. They lean outward toward the back.", W / 2, 30, 3, centre=True)


def outline_points(X, Y, flat):
    """The outline as page points, front left round to front right. flat: distance along the sheet at depth y."""
    pts = LEFT + [(m.WIDTH - x, y) for x, y in reversed(LEFT)]
    return [(X(x), Y(flat(y))) for x, y in pts]


def top_page():
    page("Top", "Printed side up. This face goes against the sloped underside of the Solo. Fold all the flaps down.")
    x0, y0 = (W - m.WIDTH) / 2, 45
    pts = outline_points(lambda x: x0 + x, lambda v: y0 + v, lambda y: y / COS)
    for p, q in zip(pts, pts[1:] + pts[:1]):
        tab(q, p, 9)
    text("FRONT EDGE", W / 2, y0 + 5, 3.4, True, centre=True)
    text("TOP: under the Solo's sloped face", W / 2, y0 + 46, 4, True, centre=True)
    text("BACK EDGE", W / 2, y0 + m.FACE_D / COS - 7, 3.4, True, centre=True)


def floor_page():
    page("Floor (the tray)", "Printed side down. You see this looking up from the front. Fold the flaps back, and don't glue them: they tuck inside the walls.")
    x0, y1 = (W - m.WIDTH) / 2, H - 52
    X, Y = lambda x: x0 + x, lambda y: y1 - y
    pts = outline_points(X, Y, lambda y: y / COS)
    for p, q in zip(pts, pts[1:] + pts[:1]):
        tab(p, q, 14, 11)
    text("FRONT EDGE", W / 2, Y(6), 3.4, True, centre=True)
    text("BACK EDGE, the lowest", W / 2, Y(m.FACE_D / COS - 12), 3.4, True, centre=True)
    text("Nothing is mounted on the floor. It comes off with six screws.", W / 2, Y(48), 3, colour=GREY, centre=True)
    for x, y in m.corners():
        circle(X(x), Y(y), 5.5, METAL)
        circle(X(x), Y(y), 2.5)
    circle(X(m.DRAIN[0]), Y(m.DRAIN[1]), 4, INK)
    text("drain", X(m.DRAIN[0]) + 4, Y(m.DRAIN[1]) - 1, 2.8, colour=GREY)


def first_page():
    page("Paper model of the Arduino box, full size", "The outside only. Print all pages one-sided at 100% (\"Actual size\"), not \"Fit to page\". Use card stock if you can.")
    steps = [
        ("You need", ["Scissors or a knife and ruler, a glue stick and removable tape.", "Score each fold with an empty pen first."]),
        ("1. Check the size", ["Measure the 50 mm line on each page. If it is wrong, print again at 100%."]),
        ("2. Front (page 2)", ["Cut out along the solid lines. Fold the two corners back."]),
        ("3. Sides and back (pages 3 and 4)", ["Glue the front's tabs behind LEFT SIDE and RIGHT SIDE, then the side", "tabs behind the ends of BACK. Match the top edges."]),
        ("4. Top (page 6)", ["Fold its flaps down and glue them inside the walls, FRONT EDGE at the front."]),
        ("5. Legs (page 5)", ["Fold each into a box. Glue its front tabs onto the grey areas of BACK,", "with the side that says so facing the opening."]),
        ("6. Flanges (page 4)", ["Glue one on the back of each leg, printed side toward the front,", "sticking out at the sides of the box."]),
        ("7. Floor (page 7)", ["Tuck it in from below, FRONT EDGE at the front. Hold it with removable tape."]),
        ("8. Hold it under the Solo", ["Unplug the Solo first. The box's front edge lines up with the Solo's."]),
    ]
    y = H - 28
    for head, lines in steps:
        text(head, 10, y, 3.7, True)
        y -= 4.6
        for s in lines:
            text(s, 10, y, 3.1)
            y -= 4.3
        y -= 1.9
    for name, px, pw, ratio in (("arduino-front.png", 8, 82, 1000 / 1400), ("arduino-below.png", 92, 82, 1300 / 1700)):
        c.drawImage(os.path.join(PICTURES, name), px, 9, pw, pw * ratio)
    x = 181
    text("Lines", x, H - 28, 3.7, True)
    for i, (kind, s) in enumerate((("cut", "Cut"), ("fold", "Fold back, away from you"))):
        line((x, H - 33.5 - 5.5 * i), (x + 16, H - 33.5 - 5.5 * i), kind)
        text(s, x + 19, H - 34.5 - 5.5 * i, 3.1)
    fill([(x, H - 47), (x + 16, H - 47), (x + 16, H - 43), (x, H - 43)], TAB)
    text("Glue tab, tuck-in flap or glue area", x + 19, H - 46, 3.1)
    text("Try these with the box in place", x, H - 60, 3.7, True)
    tests = [("Can you reach the Solo's own on/off switch", "between the legs, and work it easily?"),
             ("Do the jack and cables get in the way of", "your hand? Push real cables through to see."),
             ("Do the flanges cover the brackets, and line", "up with the edges of the Solo's own bracket?"),
             ("Is there room for a hex key at each of the", "four flange screws?"),
             ("Reach round the left side to POWER. Can you", "tell by feel whether it's on?"),
             ("Can you plug a cable into USB?", ""),
             ("Reach OFFSET at the right rear corner without", "looking. Can you tell + from −?"),
             ("Flip ARM on and off. Do your knuckles hit", "the alarm?"),
             ("From where you stand to brew, can you read", "every label?")]
    y = H - 66
    for a, b in tests:
        rect(x, y - 0.6, 3.2, 3.2)
        text(a, x + 5.5, y, 3.1)
        if b:
            y -= 4.3
            text(b, x + 5.5, y, 3.1)
        y -= 6.6


PICTURES = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure", "arduino")
for draw in (first_page, front_page, side_page, back_page, leg_page, top_page, floor_page):
    draw()
c.save()
print(f"{page_no} pages; walls {sum(e[0] for e in EDGES):.1f} mm a side, front {FRONT_LEN:.1f}, back {BACK_LEN:.1f}")
