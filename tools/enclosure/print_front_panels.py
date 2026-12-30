"""Full-size paper template of both front panels, to hold against the Solo.

Usage: python print_front_panels.py [out.pdf]     (needs: pip install cadquery reportlab)
One US Letter page, landscape. Positions come from make_enclosure.py.
"""
import os
import sys

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import make_enclosure as m

INK, GREY, RED, METAL = HexColor("#111111"), HexColor("#78909c"), HexColor("#c62828"), HexColor("#cfd8dc")
LEVER, SWING = 6.0, 9.0       # lighted toggles: typical lever, and how far the tip leans (approximate)
SEGMENTS = {"1": "bc", "2": "abged", "5": "afgcd", "F": "afge"}

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure", "front-panels.pdf")
W, H = (v / mm for v in landscape(letter))
c = canvas.Canvas(out, pagesize=landscape(letter))
c.setTitle("Stuck Sparge Detector: full-size front panels")
c.scale(mm, mm)                          # everything below is in mm


def text(s, x, y, size, font="Helvetica", colour=INK, centre=False):
    c.setFillColor(colour)
    c.setFont(font, size)
    (c.drawCentredString if centre else c.drawString)(x, y, s)


def shape(points, stroke, width=0.25, dash=None):
    c.setStrokeColor(stroke)
    c.setLineWidth(width)
    c.setDash(*(dash or ([],)))
    p = c.beginPath()
    p.moveTo(*points[0])
    for q in points[1:]:
        p.lineTo(*q)
    p.close()
    c.drawPath(p)
    c.setDash([])


def circle(x, y, d, fill, stroke=INK, width=0.25, dash=None):
    c.setStrokeColor(stroke)
    c.setLineWidth(width)
    c.setDash(*(dash or ([],)))
    if fill:
        c.setFillColor(fill)
    c.circle(x, y, d / 2, stroke=1, fill=1 if fill else 0)
    c.setDash([])


def cross(x, y, r):
    c.setStrokeColor(INK)
    c.setLineWidth(0.12)
    c.line(x - r, y, x + r, y)
    c.line(x, y - r, x, y + r)


def digits(x, y, scale=1.0, colour=white):
    """152F on the 0.56 inch display, or smaller on the meter."""
    w, h, t, pitch = (v * scale for v in (7.6, 14.2, 1.6, 12.4))
    gap = 0.4 * scale
    c.setFillColor(colour)
    for i, ch in enumerate("152F"):
        x0, y0, mid = x + (i - 1.5) * pitch - w / 2, y - h / 2, h / 2
        spans = {"a": (t, h - t, w - 2 * t, t), "g": (t, mid - t / 2, w - 2 * t, t), "d": (t, 0, w - 2 * t, t),
                 "f": (0, mid + gap, t, mid - 2 * gap), "b": (w - t, mid + gap, t, mid - 2 * gap),
                 "e": (0, gap, t, mid - 2 * gap), "c": (w - t, gap, t, mid - 2 * gap)}
        for s in SEGMENTS[ch]:
            a, b, sw, sh = spans[s]
            c.rect(x0 + a, y0 + b, sw, sh, stroke=0, fill=1)


def panel(relay, y0):
    """Front of one box, its lower edge at y0 on the page."""
    m.configure(relay)
    ox = (W - m.WIDTH) / 2
    left, right = m.left_side()[0][0], m.WIDTH - m.left_side()[0][0]
    drop = m.SLOPE * m.left_side()[1][1]
    X, Y = lambda x: ox + x, lambda z: y0 + z
    for a, b in ((0, left), (m.WIDTH, right)):       # angled sides, as seen from straight ahead
        shape([(X(b), Y(0)), (X(a), Y(-drop)), (X(a), Y(m.HEIGHT - drop)), (X(b), Y(m.HEIGHT))], GREY, 0.2, ([1.5, 1],))
    shape([(X(left), Y(0)), (X(right), Y(0)), (X(right), Y(m.HEIGHT)), (X(left), Y(m.HEIGHT))], INK, 0.35)
    text("Relay box" if relay else "Arduino box", X(left), Y(m.HEIGHT) + 2.5, 4.2, "Helvetica-Bold")
    text("cut along the solid line", X(right) - 33, Y(m.HEIGHT) + 2.5, 3, colour=GREY)

    f = m.FRONT_Z
    for _, _, x, z, _, nut in m.front_switches():
        circle(X(x), Y(z), nut, METAL)
        c.setFillColor(RED)
        c.setStrokeColor(INK)
        c.roundRect(X(x) - LEVER / 2, Y(z) - LEVER / 2, SWING + LEVER, LEVER, LEVER / 2, stroke=1, fill=1)       # on
        circle(X(x) - SWING, Y(z), LEVER, None, GREY, 0.2, ([0.8, 0.8],))                                        # off
        cross(X(x), Y(z), 2)
    if relay:
        (w, h), (hw, hh) = m.METER_BEZEL, m.METER_HOLE
        c.setFillColor(METAL)
        c.setStrokeColor(INK)
        c.rect(X(m.METER_X) - w / 2, Y(f) - h / 2, w, h, stroke=1, fill=1)
        shape([(X(m.METER_X) + a * hw / 2, Y(f) + b * hh / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK, 0.2, ([1, 1],))
        digits(X(m.METER_X), Y(f) + 2, 0.5, RED)
    circle(X(m.ALARM_X), Y(f), m.ALARM_FRONT, RED)
    cross(X(m.ALARM_X), Y(f), 2)
    if not relay:
        w, h = m.WINDOW
        c.setFillColor(INK)
        c.rect(X(m.DISPLAY_X) - w / 2, Y(f) - h / 2, w, h, stroke=0, fill=1)
        digits(X(m.DISPLAY_X), Y(f))
    for s, size, x, z in m.front_labels(not relay):
        # Match the height and width of the engraved letters
        b = m.engrave(s, size, x, z).val().BoundingBox()
        word = " ".join(s.split())
        font, cap = "Helvetica-Bold", b.zlen / 0.74
        if "  " in s:                    # OFF and ON are one engraving with a gap between
            text("OFF", X(b.xmin), Y(b.zmin), cap, font)
            text("ON", X(b.xmax) - c.stringWidth("ON", font, cap), Y(b.zmin), cap, font)
        else:
            text(word, X((b.xmin + b.xmax) / 2), Y(b.zmin), cap, font, centre=True)


text("Front panels, full size", 15, H - 16, 6, "Helvetica-Bold")
text('Print at 100% ("Actual size"), not "Fit to page". Then check the ruler below before using it.', 15, H - 22.5, 3.6)
text("Cut out a panel and hold its top edge just under the Solo's lower front edge. Dashed: the box's angled sides, seen from straight ahead.",
     15, H - 27.5, 3.6)
panel(True, 107)
panel(False, 44)

x0, y = (W - 150) / 2, 20                # rulers
c.setStrokeColor(INK)
c.setLineWidth(0.2)
c.line(x0, y, x0 + 152.4, y)
for i in range(151):
    c.line(x0 + i, y, x0 + i, y + (4 if i % 10 == 0 else 2.8 if i % 5 == 0 else 1.6))
for i in range(0, 151, 10):
    text(str(i), x0 + i, y + 5, 2.6, centre=True)
for i in range(49):
    k = i * 25.4 / 8
    c.line(x0 + k, y, x0 + k, y - (4 if i % 8 == 0 else 2.8 if i % 4 == 0 else 1.6))
    if i % 8 == 0:
        text(f'{i // 8}"', x0 + k, y - 7, 2.6, centre=True)
text("mm", x0 - 8, y + 1, 3)
text("inches", x0 - 12, y - 4, 3)
text("Hole positions, the alarm and the display are exact. The switch nuts and levers are typical sizes. Dashed line in the meter: its cutout. Red lever: ON. Dashed circle: OFF.",
     W / 2, 30.5, 3, colour=GREY, centre=True)
c.save()
