"""Full-size paper template of the two enclosure brackets, to check the hole positions.

Usage: python print_brackets.py [out.pdf]     (needs: pip install reportlab)
US Letter. Page 1: both brackets in position. Page 2: each bracket on its own, to cut out.
Both pages draw the primary box's 9-3/4" brackets. The alternate box's are too long for the paper, so page 2 has an end piece to add to each.
The dimensions are read from the top of make_solo_drawing.py.
"""
import ast
import math
import os
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
d = {}
for node in ast.parse(open(os.path.join(HERE, "make_solo_drawing.py"), encoding="utf-8").read()).body:
    if isinstance(node, ast.Assign):
        try:
            value = ast.literal_eval(node.value)
        except ValueError:
            continue
        t = node.targets[0]
        d.update(zip([e.id for e in t.elts], value) if isinstance(t, ast.Tuple) else [(t.id, value)])

INCH, L = 72, d["BAR_L"] + d["EXT_L"]
EXTRA = d["EXT_ALT"] - d["EXT_L"]
OUTER, INNER = (d["BAR_CC"] + d["BAR_W"]) / 2, (d["BAR_CC"] - d["BAR_W"]) / 2
HOLE_X = BOX_X = OUTER - d["PLATE_HOLE_X"]
INK, GREY, BLUE, ORANGE = (HexColor(c) for c in ("#111111", "#607d8b", "#1565c0", "#c2410c"))

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "HW", "enclosure", "brackets-full-size.pdf")
c = canvas.Canvas(out, pagesize=letter)
c.setTitle("Stuck Sparge Detector: full-size brackets")


def arc(x, y, r, a0, a1, n=24):
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def path(points, colour=INK, width=1, close=True, dash=()):
    c.setStrokeColor(colour)
    c.setLineWidth(width)
    c.setDash(*([list(dash), 0] if dash else []))
    p = c.beginPath()
    p.moveTo(*points[0])
    for q in points[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    c.drawPath(p)
    c.setDash()


def text(s, x, y, size=9, colour=INK, bold=False, centre=False):
    c.setFillColor(colour)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    (c.drawCentredString if centre else c.drawString)(x, y, s)


def bracket(at, square=False):
    """One bracket. at() turns inches (from the centre line, and down from the top) into page points.
    square: leave the lower end square, for an end piece, and mark its rounded corners with dashes."""
    r = d["CORNER_R"]
    low = arc(OUTER - r, L - r, r, 0, 90), arc(INNER + r, L - r, r, 90, 180)
    ends = [(OUTER, L), (INNER, L)] if square else low[0] + low[1]
    path([at(*p) for p in arc(INNER + r, r, r, 180, 270) + arc(OUTER - r, r, r, 270, 360) + ends])
    if square:
        for curve in low:
            path([at(*p) for p in curve], GREY, 0.6, False, (4, 3))
    big, small = d["KEY_D"] / 2, d["HOLE_D"] / 2
    a = math.degrees(math.asin(small / big))
    path([at(*p) for p in arc(HOLE_X, d["KEY_Y"], small, 180, 360) + arc(HOLE_X, d["KEY_Y"] + d["KEY_DROP"], big, 270 + a, 630 - a, 48)], BLUE)
    holes = [(HOLE_X, d["HOLE_Y"], d["HOLE_D"], BLUE)] + [(BOX_X, d["BAR_L"] + y, d["BOX_D"], ORANGE) for y in d["BOX_HOLES"]]
    for x, y, size, colour in holes:
        path([at(*p) for p in arc(x, y, size / 2, 0, 360, 48)], colour)
    for x, y, colour in [(HOLE_X, d["KEY_Y"], BLUE)] + [(x, y, k) for x, y, _, k in holes]:
        for p in ((0.3, 0), (0, 0.3)):
            path([at(x - p[0], y - p[1]), at(x + p[0], y + p[1])], colour, 0.3, False)


def ruler(x, y, n, dx, dy):
    """n inches long, in eighths, from (x, y) in the direction (dx, dy)."""
    path([(x, y), (x + n * INCH * dx, y + n * INCH * dy)], INK, 0.6, False)
    for i in range(8 * n + 1):
        k, t = i * INCH / 8, 12 if i % 8 == 0 else 8 if i % 4 == 0 else 4
        px, py = x + k * dx, y + k * dy
        path([(px, py), (px + t * dy, py + t * dx)], INK, 0.5, False)
        if i % 8 == 0:
            text(f'{i // 8}"', px + 20 * dy, py + (15 if dx else -3), 8, centre=True)


# ---- Page 1: both, in position
W, H = letter
top = (H + L * INCH) / 2
for side in (-1, 1):
    bracket(lambda x, y: (W / 2 + side * x * INCH, top - y * INCH))
k = d["MOUNT_W"] / 2
low = top - d["BAR_L"] * INCH
path([(W / 2 - INNER * INCH + 4, low), (W / 2 + INNER * INCH - 4, low)], GREY, 0.6, False, (6, 4))
y = top - 14
for s, size, bold, colour in (
        ("Brackets, full size", 16, True, INK),
        ("Seen from the front, both in position", 10, False, INK),
        ('Print at 100% ("Actual size"), not "Fit to page".', 10, True, INK),
        ("Check both rulers before using it.", 10, False, INK), ("", 6, False, INK),
        ("The brackets are as wide as the paper, so most printers", 9, False, INK),
        ("cut off their outer edges. That's fine: check the holes.", 9, False, INK), ("", 6, False, INK),
        ("Blue: holes for the mounting plate bolts.", 9, True, BLUE),
        ("Hold these against your own plate: they were", 9, False, BLUE),
        ("checked on only one.", 9, False, BLUE), ("", 6, False, INK),
        ("Orange: holes for the enclosure screws.", 9, True, ORANGE),
        ("Drill 3.3 mm and tap M4. The plate may cover the", 9, False, ORANGE),
        ("upper two: their screws go in from the front.", 9, False, ORANGE)):
    text(s, W / 2, y, size, colour, bold, True)
    y -= size + 5
text("Between hole centers", W / 2, 362, 10, bold=True, centre=True)
for i, (s, colour) in enumerate(((f'Plate holes, left to right: {2 * HOLE_X:g}"', BLUE),
                                 (f'Plate holes, narrow end of the keyhole to lower hole: {d["HOLE_Y"] - d["KEY_Y"]:g}"', BLUE),
                                 (f'Enclosure holes, left to right: {2 * BOX_X:.3g}"', ORANGE),
                                 (f'Enclosure holes, upper to lower: {d["BOX_HOLES"][1] - d["BOX_HOLES"][0]:g}"', ORANGE))):
    text(s, W / 2, 346 - 14 * i, 9, colour, centre=True)
text("Bottom of the Solo's plastic mount", W / 2, low + 5, 9, GREY, centre=True)
text("The enclosure's flanges go below this line", W / 2, low - 13, 9, GREY, centre=True)
text(f'Alternate box: its brackets are {EXTRA:g}" longer than these.', W / 2, low - 40, 9, bold=True, centre=True)
text("The holes are the same.", W / 2, low - 54, 9, centre=True)
ruler(W / 2 - 2 * INCH, 60, 4, 1, 0)
ruler(W / 2 - 1 * INCH, 382, 2, 0, 1)
c.showPage()

# ---- Page 2: each on its own
W, H = landscape(letter)
c.setPageSize((W, H))
x0 = (W - L * INCH) / 2
text("Brackets, full size: cut-out copies", x0, H - 46, 16, bold=True)
text('Print at 100% ("Actual size"), check the ruler, then cut along the black lines. Printed side toward you, as seen from the front.', x0, H - 62, 10)
for name, base, side in (("Left bracket", 374, 1), ("Right bracket", 216, -1)):
    # Top of the bracket at the left. Turning the page a quarter turn clockwise stands it upright.
    mid = base + d["BAR_W"] * INCH / 2
    bracket(lambda x, y: (x0 + y * INCH, mid - side * (x - d["BAR_CC"] / 2) * INCH), True)
    text(name, x0 + 3.2 * INCH, mid + 8, 12, bold=True)
    text("Top at this end", x0 + 12, mid - 3, 9, GREY)
# End pieces for the alternate box: the glue strip goes under the square end of the bracket
w, h, r, glue, base = d["BAR_W"] * INCH, EXTRA * INCH, d["CORNER_R"] * INCH, 18, 98
for x in (x0, x0 + w + 24):
    path([(x, base + h + glue), (x + w, base + h + glue)] + arc(x + w - r, base + r, r, 0, -90) + arc(x + r, base + r, r, 270, 180))
    path([(x, base + h), (x + w, base + h)], GREY, 0.6, False, (4, 3))
    text("Glue under the bracket's end", x + w / 2, base + h + 6, 7.5, GREY, centre=True)
    text("Alternate box: end piece", x + w / 2, base + h / 2 - 3, 10, bold=True, centre=True)
x = x0 + 2 * w + 42
for i, s in enumerate((f'Alternate box: {L + EXTRA:g}" brackets. Glue an end piece to the square end of each, up to its dashed line.',
                       f'Primary box: {L:g}" brackets. Leave out the end pieces and round the corners along the dashes.',
                       "The holes are the same for both boxes.")):
    text(s, x, base + 54 - 15 * i, 8.4)
ruler(x0 + 2 * INCH, 48, 6, 1, 0)
c.save()
