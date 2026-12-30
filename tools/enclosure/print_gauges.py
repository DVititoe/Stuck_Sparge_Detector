"""Full-size paper copies of the three gauges, and a side gauge, to check the Solo's shape before 3D printing anything.

Usage: python print_gauges.py [out.pdf]     (needs: pip install cadquery reportlab)
US Letter, landscape. The shapes come from make_enclosure.py.
"""
import math
import os
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import make_enclosure as m

INK, GREY, TINT = HexColor("#111111"), HexColor("#607d8b"), HexColor("#fff3e0")
W, H = (v / mm for v in landscape(letter))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure", "gauges-full-size.pdf")
c = canvas.Canvas(out, pagesize=landscape(letter))
c.setTitle("Stuck Sparge Detector: full-size paper gauges")


def text(s, x, y, size=3.2, bold=False, colour=INK, centre=False):
    c.setFillColor(colour)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    (c.drawCentredString if centre else c.drawString)(x, y, s)


def loop(wire):
    """Corners of a straight-sided wire, in order."""
    edges = [tuple((round(p.x, 3), round(p.y, 3)) for p in (e.startPoint(), e.endPoint())) for e in wire.Edges()]
    pts = list(edges.pop(0))
    while len(edges) > 1:
        i = next(i for i, e in enumerate(edges) if pts[-1] in e)
        a, b = edges.pop(i)
        pts.append(b if a == pts[-1] else a)
    return pts


def draw(gauge, x, y, flip=False):
    """Draw a gauge with its lower left corner at (x, y). flip puts the front edge at the top. Returns its width and height."""
    face = gauge.faces("<Z").val()
    loops = [loop(w) for w in [face.outerWire()] + face.innerWires()]
    xs, ys = [p[0] for p in loops[0]], [p[1] for p in loops[0]]
    place = lambda p: (x + p[0] - min(xs), y + (max(ys) - p[1] if flip else p[1] - min(ys)))
    path = c.beginPath()
    for pts in loops:
        path.moveTo(*place(pts[0]))
        for p in pts[1:]:
            path.lineTo(*place(p))
        path.close()
    c.setFillColor(TINT)
    c.setStrokeColor(INK)
    c.setLineWidth(0.25)
    c.drawPath(path, stroke=1, fill=1, fillMode=0)
    return max(xs) - min(xs), max(ys) - min(ys)


def page(title, note):
    c.scale(mm, mm)
    text(title, 14, H - 16, 6, True)
    text(note, 14, H - 22, 3.2)
    c.setStrokeColor(INK)
    c.setLineWidth(0.25)
    x, y = W - 68, H - 20
    c.line(x, y, x + 50, y)
    for i in range(6):
        c.line(x + 10 * i, y, x + 10 * i, y + (3 if i in (0, 5) else 1.6))
    text("50 mm: check with a ruler", x + 25, y - 4, 2.8, centre=True)


PRINT = 'Print one-sided at 100% ("Actual size"), not "Fit to page". Use card stock if you can.'
page("Outline gauge, full size", PRINT)
gauge = m.outline_gauge()
w, h = 200, m.FACE_D
x, y = (W - w) / 2, 74
gw, gh = draw(gauge, x, y, True)
text("FRONT EDGE", W / 2, y + gh - 9, 4, True, centre=True)
text("BACK EDGE, next to the plastic mount", W / 2, y + 5.5, 4, True, centre=True)
for i, s in enumerate(("Cut along the outer black line.", "The middle can stay in, or cut it out to see past the gauge.")):
    text(s, W / 2, y + gh / 2 + 2 - 6 * i, 3.4, centre=True)
for i, (s, bold) in enumerate((
        ("How to check", True),
        ("1. Measure the 50 mm line. If it is wrong, print again at 100%.", False),
        ("2. Hold the gauge flat against the controller's sloped underside, with the front edges level.", False),
        ("3. All eight edges should line up with the controller's. Look closely at the two short sides and the four angled corners.", False),
        ("If an edge is off, measure the gap and note which edge it is, before printing the box.", False))):
    text(s, x, 60 - 6.5 * i, 3.4, bold)
text(f'Size: {gw:.1f} × {gh:.1f} mm. The height is measured along the {m.ANGLE:g}° slope: 3.56" straight front to back.', x, 24, 3, colour=GREY)
c.showPage()

page("Mount and angle gauges, full size", PRINT)
x, y = 14, 141
gw, gh = draw(m.mount_gauge(), x, y)
text("BACK EDGE, against the mounting plate: 6 5/8\"", x + gw / 2, y + gh - 6.5, 3.4, True, centre=True)
text("FRONT EDGE, next to the sloped face: 6 3/8\"", x + gw / 2, y + 3.8, 3.4, True, centre=True)
text("Mount gauge", x, y - 9, 4.4, True)
for i, s in enumerate(("Hold it level under the plastic mount, behind the sloped part.",
                       "Its front, back and outer sides should line up with the mount's. The mount's feet stick out past it at the back.")):
    text(s, x, y - 15 - 5.5 * i, 3.4)
x, y = 14, 20
gw, gh = draw(m.angle_gauge(), x, y)
x += gw + 12
text("Angle gauge", x, y + 60, 4.4, True)
for i, s in enumerate(("Glue it to thick card first, so that it can't bend, then cut it out.",
                       "Hold it on edge at the middle of the controller's front edge, with the",
                       "long inside edges against the front face and the sloped underside.",
                       "Both should touch along their whole length, with no gap.",
                       f"It opens {m.ANGLE + m.FACE_TILT:.1f}° past square, the angle that fitted best.")):
    text(s, x, y + 54 - 5.5 * i, 3.4)
c.showPage()

# The angle gauge gives the total. This one checks the slope from the mounting plate
for slope, lean in ((m.ANGLE, m.FACE_TILT),):
    page("Side gauge, full size", PRINT)
    x, y = 40, 86
    gauge = m.paper_side_gauge(slope, lean)
    draw(gauge, x, y)
    b = gauge.val().BoundingBox()
    at = lambda px, py: (x + px - b.xmin, y + py - b.ymin)
    along = m.FACE_D / math.cos(math.radians(m.ANGLE))
    deep, drop = along * math.cos(math.radians(slope)), along * math.sin(math.radians(slope))
    back = at(b.xmax, 0)[0] + 3
    text("BACK EDGE", back, at(0, -drop - 6)[1], 3, True)
    text("against the", back, at(0, -drop - 10)[1], 2.8)
    text("mounting plate", back, at(0, -drop - 14)[1], 2.8)
    text(f"sloped face, {slope:g}°", *at(48, 0), 3, True)
    text("plastic mount", *at(deep + 8, -drop + 3), 3, True)
    text(f"front face, leans {lean:.1f}°", *at(4, 40), 3, True)
    for i, (s, bold) in enumerate((
            ("How to use it", True),
            ("1. Glue it to thick card, let it dry flat, then cut it out carefully.", False),
            ("2. Leave the controller on its mount. Put the gauge under it, standing on edge, near the middle.", False),
            ("3. Hold the short BACK EDGE flat against the mounting plate, below the mount, and slide the gauge up until it touches.", False),
            ("4. Look along the sloped face and the front face. It should touch both with no gap.", False),
            ("If there is a gap on the sloped face, note where it is (front or back end) and how wide it is.", False))):
        text(s, 14, 68 - 6.5 * i, 3.4, bold)
c.save()
print("wrote", os.path.normpath(out))
