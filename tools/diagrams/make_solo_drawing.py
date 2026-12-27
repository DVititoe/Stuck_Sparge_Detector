"""Dimensioned drawing of the Spike Solo controller's underside and the enclosure brackets.

Usage: python make_solo_drawing.py <out.drawio> <controller photo> <mounting plate photo>
Pages: Controller, Brackets, Photos. Drawn to scale, in inches. Measurements were made
by hand on one controller. The dimensions' colours say where each number came from.
"""
import base64
import html
import math
import sys

out, photo_controller, photo_plate = sys.argv[1:4]

# ---- Measured on the controller (inches) -----------------------------------
FRONT_W = 6.06          # front and back edges of the underside
WIDEST = 7.875
FACE_D = 3.6            # sloped face, straight front to back (3 11/16 along the slope)
SIDE_FLAT = 0.69
TILT = 12.0             # degrees
MOUNT_D, MOUNT_W = 1.56, 6.63   # plastic mount at the back: depth, and width at its rear face
# ---- Brackets --------------------------------------------------------------
BAR_W, BAR_L, BAR_CC = 2.0, 8.0, 6.5
PLATE_HOLE_X = 0.5      # from the bracket's outer edge
KEY_Y, HOLE_Y = 1.69, 6.69                    # narrow end of the keyhole, and lower hole (checked with a paper template)
HOLE_D, KEY_D, KEY_DROP = 0.38, 0.58, 0.42
CORNER = 0.3
EXT_W = 1.2
BAR_T, EXT_L, BOX_HOLES, BOX_D = 0.125, 2.0, (0.5, 1.5), 0.1575   # from tools/enclosure; M4 thread
BOX_BACK = 2.38         # bottom of the enclosure's back, below the mount
PLATE_LOW = 0.8         # bottom of the mounting plate, below the mount (from a photo)

corner_y = (FACE_D - SIDE_FLAT) / 2
corner_angle = math.degrees(math.atan((WIDEST - FRONT_W) / 2 / corner_y))
rise = FACE_D * math.tan(math.radians(TILT))

MEASURED, CALC, PROPOSED = "#111111", "#1565C0", "#C2410C"
BODY, BODY_L, MOUNT, MOUNT_L = "#B3D4EA", "#3B7EA6", "#BFDDB2", "#4E8A3A"
METAL, METAL_L, GHOST = "#C3CCD2", "#546E7A", "#90A4AE"

pages, cells, nid = [], [], [0]


def esc(s):
    return html.escape(s, quote=True)


def add(value, style, geometry, kind):
    nid[0] += 1
    cells.append(f'<mxCell id="c{nid[0]}" value="{esc(value)}" style="{style}" {kind}="1" parent="1">{geometry}</mxCell>')


def v(value, style, x, y, w, h):
    add(value, style, f'<mxGeometry x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" as="geometry" />', "vertex")


def text(s, x, y, w, h=24, align="left", size=13, color="#111111", bg=None):
    v(s, f"text;strokeColor=none;fillColor={bg or 'none'};align={align};verticalAlign=middle;fontSize={size};"
         f"fontColor={color};html=1;whiteSpace=wrap;spacing=0;", x, y, w, h)


def line(pts, color="#111111", sw=1, dash=None, arrows=(False, False)):
    a, *mid, b = pts
    style = (f"html=1;rounded=0;strokeColor={color};strokeWidth={sw};endSize=5;startSize=5;"
             f"startArrow={'block' if arrows[0] else 'none'};endArrow={'block' if arrows[1] else 'none'};startFill=1;endFill=1;"
             + (f"dashed=1;dashPattern={dash};" if dash else ""))
    way = "".join(f'<mxPoint x="{x:.2f}" y="{y:.2f}" />' for x, y in mid)
    add("", style, '<mxGeometry relative="1" as="geometry">'
        f'<mxPoint x="{a[0]:.2f}" y="{a[1]:.2f}" as="sourcePoint" /><mxPoint x="{b[0]:.2f}" y="{b[1]:.2f}" as="targetPoint" />'
        + (f'<Array as="points">{way}</Array>' if way else "") + "</mxGeometry>", "edge")


def poly(pts, fill, stroke, sw=1.5, dash=None):
    """One closed shape from a list of page points."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0, w, h = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
    coords = ",".join(f"[{(x - x0) / w:.4f},{(y - y0) / h:.4f}]" for x, y in pts)
    v("", f"shape=mxgraph.basic.polygon;polyCoords=[{coords}];polyline=0;html=1;fillColor={fill};strokeColor={stroke};"
          f"strokeWidth={sw};" + (f"dashed=1;dashPattern={dash};" if dash else ""), x0, y0, w, h)


def circle(cx, cy, d, fill="#FFFFFF", stroke=METAL_L):
    v("", f"ellipse;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;", cx - d / 2, cy - d / 2, d, d)


def arc(cx, cy, r, a0, a1, n=8):
    """Points on an arc. Degrees, clockwise on the page from +x."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def size_label(inches, shown=None, approx=False):
    return f'<b>{"≈ " if approx else ""}{shown or format(inches, "g")}"</b> ({inches * 25.4:.1f} mm)'


def dim_h(x0, x1, y, label, color=MEASURED, ext=(None, None), bg="#FFFFFF", w=122, below=None):
    """Horizontal dimension. ext: page y where each extension line starts. below: put the label under the line."""
    for x, e in zip((x0, x1), ext):
        if e is not None:
            s = 1 if y > e else -1
            line([(x, e + 4 * s), (x, y + 6 * s)], color, 0.6)
    line([(x0, y), (x1, y)], color, 1, arrows=(True, True))
    c = (x0 + x1) / 2
    text(label, c - w / 2, y + 5 if below else y - 10, w, 20, "center", 13, color, None if below else bg)


def dim_v(y0, y1, x, label, color=MEASURED, ext=(None, None), bg="#FFFFFF", w=122, side=False):
    """Vertical dimension. side: put the label to the right of the line instead of on it."""
    for y, e in zip((y0, y1), ext):
        if e is not None:
            s = 1 if x > e else -1
            line([(e + 4 * s, y), (x + 6 * s, y)], color, 0.6)
    line([(x, y0), (x, y1)], color, 1, arrows=(True, True))
    c = (y0 + y1) / 2
    text(label, x + 8 if side else x - w / 2, c - 10, w, 20, "left" if side else "center", 13, color, None if side else bg)


def heading(title, sub, keys=(0, 1, 2)):
    text(f"<b>{title}</b>", 50, 20, 1000, 34, size=22)
    text(sub, 50, 54, 1150, 24, size=14, color="#555555")
    x = 50
    names = [("Measured or drawn by the owner", MEASURED), ("Calculated from the measurements", CALC),
             ("Set by the enclosure design", PROPOSED)]
    for name, c in (names[k] for k in keys):
        line([(x, 98), (x + 34, 98)], c, 1.5, arrows=(True, True))
        text(name, x + 42, 86, 250, 24, color=c)
        x += 290


def note(s, x, y, w, h):
    v(s, "rounded=1;arcSize=6;html=1;whiteSpace=wrap;fillColor=#FFF8E1;strokeColor=#B8860B;align=left;verticalAlign=middle;"
         "spacingLeft=14;spacingRight=14;fontSize=13;fontColor=#111111;", x, y, w, h)


def page(name, w, h):
    pages.append(f'<diagram id="{name.lower()}" name="{name}"><mxGraphModel dx="1400" dy="900" grid="0" gridSize="10" guides="1" '
                 f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{w}" pageHeight="{h}" math="0" '
                 'shadow="0" background="#FFFFFF"><root><mxCell id="0" /><mxCell id="1" parent="0" />' + "".join(cells)
                 + "</root></mxGraphModel></diagram>")
    cells.clear()


# ==== Page 1: controller =====================================================
S = 90
heading("Spike Solo controller: shape of the underside", "Controller lying on its back, so its front faces up. "
        "Both views are to the same scale.")
ex, ey = lambda x: 400 + S * x, lambda y: 265 + S * y
total = FACE_D + MOUNT_D
f, m, k = FRONT_W / 2, WIDEST / 2, MOUNT_W / 2
text("<b>Underside</b>", ex(-1.5), 130, 3 * S, 28, "center", 18)
for side in (-1, 1):       # ends of the brackets, behind the mount
    c = side * BAR_CC / 2
    v("", f"html=1;fillColor={METAL};strokeColor={METAL_L};strokeWidth=1;", ex(c - BAR_W / 2), ey(total), BAR_W * S, BAR_T * S)
poly([(ex(x), ey(y)) for x, y in [(-f, FACE_D), (f, FACE_D), (k, total), (-k, total)]], MOUNT, MOUNT_L)
poly([(ex(x), ey(y)) for x, y in [(-f, 0), (f, 0), (m, corner_y), (m, corner_y + SIDE_FLAT), (f, FACE_D), (-f, FACE_D),
                                  (-m, corner_y + SIDE_FLAT), (-m, corner_y)]], BODY, BODY_L)
text("<b>Front</b> (display and switches)", ex(-1.5), ey(0) + 8, 3 * S, 22, "center", 13, "#1F4E6B")
text("<b>Controller</b><br>flat, no openings, slopes 12°", ex(-1.5), ey(FACE_D / 2) - 22, 3 * S, 44, "center", 14, "#1F4E6B")
text("<b>Plastic mount</b>", ex(-1.5), ey(FACE_D + MOUNT_D / 2) - 11, 3 * S, 22, "center", 13, "#2F5D22")
text("Bracket", ex(-4.25), ey(total + BAR_T) + 3, 70, 20, "left", 12, METAL_L)
text("Bracket", ex(4.25) - 70, ey(total + BAR_T) + 3, 70, 20, "right", 12, METAL_L)

dim_h(ex(-f), ex(f), ey(0) - 30, size_label(FRONT_W), ext=(ey(0), ey(0)))
dim_h(ex(-m), ex(m), ey(0) - 70, size_label(WIDEST, "7 7/8"), ext=(ey(corner_y), ey(corner_y)), w=136)
dim_h(ex(-k), ex(k), ey(total) + 48, size_label(MOUNT_W), ext=(ey(total + BAR_T), ey(total + BAR_T)))
right = ex(m)
dim_v(ey(corner_y), ey(corner_y + SIDE_FLAT), right + 28, size_label(SIDE_FLAT), ext=(right, right), side=True)
dim_v(ey(0), ey(FACE_D), right + 215, size_label(FACE_D), ext=(ex(f), ex(f)))
dim_v(ey(FACE_D), ey(total), right + 215, size_label(MOUNT_D), ext=(None, ex(k)), side=True)
dim_v(ey(0), ey(total), right + 345, size_label(total, f"{total:.2f}"), CALC, ext=(right + 215, right + 335))
# Corner angle, from a vertical line down from the front corner
line([(ex(-f), ey(0)), (ex(-f), ey(1.25))], CALC, 1, "6 4")
line(arc(ex(-f), ey(0), 0.95 * S, 90, 90 + corner_angle), CALC)
text(f"<b>{corner_angle:.0f}°</b><br>all four", ex(-f) + 6, ey(0.95) - 18, 60, 36, "left", 13, CALC)

# Side view, lined up with the underside view
sx = lambda x: 1500 + S * x
left = -2.75
text("<b>Side</b>", sx(-1.5), 130, 3 * S, 28, "center", 18)
zig = [(left + (0.1 if i % 2 else -0.1), FACE_D - i * FACE_D / 9) for i in range(1, 9)]
poly([(sx(x), ey(y)) for x, y in [(left, 0), (-rise, 0), (0, FACE_D), (left, FACE_D)] + zig], BODY, BODY_L)
poly([(sx(x), ey(y)) for x, y in [(left, FACE_D), (0, FACE_D), (0, total), (left, total)]], MOUNT, MOUNT_L)
v("", f"html=1;fillColor={METAL};strokeColor={METAL_L};strokeWidth=1;", sx(left), ey(total), (EXT_L - left) * S, BAR_T * S)
text("Controller", sx(left) + 14, ey(0.3), 90, 22, "left", 14, "#1F4E6B")
text("<b>Plastic mount</b>", sx(left) + 14, ey(FACE_D + MOUNT_D / 2) - 11, 130, 22, "left", 13, "#2F5D22")
text("Bracket", sx(left), ey(total + BAR_T) + 3, 80, 20, "left", 12, METAL_L)
text("Space for the<br>enclosure", sx(0.45), ey(2.2), 130, 44, "center", 14, "#78909C")
line([(sx(0), ey(FACE_D)), (sx(0), ey(0) - 8)], CALC, 1, "6 4")
text("Underside", sx(0) + 10, ey(3.05), 90, 22, "left", 12, "#1F4E6B")
line(arc(sx(0), ey(FACE_D), 2.3 * S, 270, 270 - TILT), MEASURED)
text("<b>12°</b>", sx(0) + 8, ey(FACE_D - 2.3) - 11, 44, 22)
dim_h(sx(-rise), sx(0), ey(0) - 30, size_label(rise, f"{rise:.2f}"), CALC, ext=(ey(0), None))
cells.pop()                # this label doesn't fit between the arrows, so move it beside them
text(size_label(rise, f"{rise:.2f}"), sx(0) + 10, ey(0) - 40, 130, 20, "left", 13, CALC)
t = math.radians(TILT)     # 3 11/16 along the slope, drawn just inside the body
ox, oy = -0.42 * math.cos(t), 0.42 * math.sin(t)
p, q = (-rise + ox, oy), (ox, FACE_D + oy)
line([(sx(p[0]), ey(p[1])), (sx(q[0]), ey(q[1]))], MEASURED, 1, arrows=(True, True))
for a, b in (((-rise, 0), p), ((0, FACE_D), q)):
    line([(sx(a[0]), ey(a[1])), (sx(b[0]), ey(b[1]))], MEASURED, 0.6)
text(size_label(3.6875, "3 11/16"), sx((p[0] + q[0]) / 2) - 148, ey((p[1] + q[1]) / 2) - 10, 140, 20, "right", 13)
dim_h(sx(0), sx(EXT_L), ey(total) + 48, size_label(EXT_L), PROPOSED, ext=(ey(total + BAR_T), ey(total + BAR_T)))
note("<b>Notes</b><br>"
     f"• The corners were first measured as 35°. The measured lengths give {corner_angle:.0f}°, and the drawing uses the lengths.<br>"
     f"• The two depth measurements agree: 3.6\" at a 12° slope is {FACE_D / math.cos(t):.2f}\" along the face, and 3 11/16\" is 3.69\".<br>"
     "• The mount and the 8\" part of each bracket end level with each other, so only the extension shows below the controller.",
     50, ey(total) + 95, 1010, 92)
page("Controller", 1740, 940)

# ==== Page 2: brackets =======================================================
S = 74
heading("Enclosure brackets", "Two aluminum brackets, mirror images, seen from the front. They fit between the controller's "
        "plastic mount and the mounting plate. To scale.")
bx, by = lambda x: 520 + S * x, lambda y: 220 + S * y
L = BAR_L + EXT_L
outer, inner = BAR_CC / 2 + BAR_W / 2, BAR_CC / 2 - BAR_W / 2
hole_x, box_x = outer - PLATE_HOLE_X, inner + EXT_W / 2
for side in (-1, 1):
    X = lambda x: bx(side * x)
    r = CORNER * S
    half = ([(inner, L), (inner, CORNER)] + arc(inner + CORNER, CORNER, CORNER, 180, 270)
            + arc(outer - CORNER, CORNER, CORNER, 270, 360) + arc(outer - CORNER, BAR_L - CORNER, CORNER, 0, 90)
            + [(inner + EXT_W, BAR_L), (inner + EXT_W, L)])
    poly([(X(x), by(y)) for x, y in half], METAL, METAL_L)
    # Keyhole: a slot running down into a larger circle
    big, small = KEY_D / 2, HOLE_D / 2
    a = math.degrees(math.asin(small / big))
    key = arc(hole_x, KEY_Y, small, 180, 360) + arc(hole_x, KEY_Y + KEY_DROP, big, 270 + a, 630 - a, 24)
    poly([(X(x), by(y)) for x, y in key], "#FFFFFF", METAL_L)
    circle(X(hole_x), by(HOLE_Y), HOLE_D * S)
    for y in BOX_HOLES:
        circle(X(box_x), by(BAR_L + y), BOX_D * S, stroke=PROPOSED)
    line([(X(BAR_CC / 2), by(0) - 28), (X(BAR_CC / 2), by(1.1))], MEASURED, 0.6, "12 3 3 3")
poly([(bx(x), by(y)) for x, y in [(-k, 0), (k, 0), (k, BAR_L), (-k, BAR_L)]], "none", MOUNT_L, 1.2, "7 5")
poly([(bx(x), by(y)) for x, y in [(-k, BAR_L), (k, BAR_L), (k, BAR_L + BOX_BACK), (-k, BAR_L + BOX_BACK)]], "none", GHOST, 1.2, "7 5")
text('<b>Plastic mount</b><br>8" long, 6.63" wide at the back', bx(-1.7), by(2.0), 3.4 * S, 44, "center", 13, "#2F5D22")
line([(bx(-inner), by(BAR_L + PLATE_LOW)), (bx(inner), by(BAR_L + PLATE_LOW))], "#6D4C41", 1.2, "3 4")
text('Bottom of the mounting plate, ≈ 0.8" below the mount', bx(-2.2), by(BAR_L + PLATE_LOW) + 2, 4.4 * S, 20, "center", 12, "#6D4C41")
text("<b>Back of the enclosure</b>", bx(-1.7), by(8.25), 3.4 * S, 24, "center", 13, METAL_L)

dim_h(bx(-outer), bx(outer), by(0) - 70, size_label(2 * outer), CALC, ext=(by(0.3), by(0.3)))
dim_h(bx(-BAR_CC / 2), bx(BAR_CC / 2), by(0) - 32, size_label(BAR_CC))
dim_h(bx(-inner), bx(inner), by(4.2), size_label(2 * inner), CALC)
dim_h(bx(-outer), bx(-inner), by(4.2), f'<b>{BAR_W:g}"</b> (50.8 mm)', bg=METAL, w=92)
dim_h(bx(-hole_x), bx(hole_x), by(HOLE_Y), size_label(2 * hole_x), CALC)
dim_h(bx(-box_x), bx(box_x), by(BAR_L + BOX_HOLES[1]), size_label(2 * box_x), PROPOSED)
dim_h(bx(-inner - EXT_W), bx(-inner), by(L) + 48, size_label(EXT_W), ext=(by(L), by(L)), below=True)
dim_h(bx(inner), bx(box_x), by(L) + 48, size_label(EXT_W / 2), PROPOSED, ext=(by(L), by(BAR_L + BOX_HOLES[1]) + 4), below=True)
x = bx(-outer)
dim_v(by(0), by(BAR_L), x - 100, size_label(BAR_L), ext=(x + 20, x + 20))
dim_v(by(BAR_L), by(L), x - 100, size_label(EXT_L), PROPOSED, ext=(None, bx(-inner - EXT_W)))
dim_h(bx(-outer), bx(-hole_x), by(7.35), "", ext=(None, by(HOLE_Y) + HOLE_D * S / 2))
cells.pop()
text(size_label(PLATE_HOLE_X).replace(" (", "<br>("), x - 72, by(7.35) - 20, 68, 40, "center", 13, MEASURED, "#FFFFFF")
x = bx(outer)
dim_v(by(0), by(KEY_Y), x + 30, size_label(KEY_Y), ext=(x - 20, bx(hole_x) + HOLE_D * S / 2), side=True, w=140)
dim_v(by(KEY_Y), by(HOLE_Y), x + 30, size_label(HOLE_Y - KEY_Y, "5.0"), ext=(None, bx(hole_x) + HOLE_D * S / 2), side=True, w=140)
e = bx(box_x) + BOX_D * S / 2
dim_v(by(BAR_L), by(BAR_L + BOX_HOLES[0]), x + 30, size_label(BOX_HOLES[0]), PROPOSED, ext=(x - 20, e), side=True)
dim_v(by(BAR_L), by(BAR_L + BOX_HOLES[1]), x + 175, size_label(BOX_HOLES[1]), PROPOSED, ext=(x + 36, e), side=True)

# Section through a box hole, much enlarged
cx, top, th, mm = 1370, 285, 58, 58 / 3.175
text("<b>Section through a box hole</b>", cx - 190, 150, 380, 28, "center", 18)
text("Enlarged", cx - 190, 176, 380, 20, "center", 12, "#555555")
v("Back of the enclosure", f"html=1;fillColor=#F3F5F6;strokeColor={GHOST};dashed=1;fontSize=13;fontColor={METAL_L};",
  cx - 190, top - 50, 380, 50)
v("", f"html=1;fillColor={METAL};strokeColor={METAL_L};strokeWidth=1.5;", cx - 190, top, 380, th)
d, n = BOX_D * 25.4 * mm / 2, 8                       # threads, drawn as a zigzag
teeth = [(0.65 * mm / 2 if i % 2 else 0, th * i / n) for i in range(n + 1)]
poly([(cx - d + a, top + b) for a, b in teeth] + [(cx + d - a, top + b) for a, b in reversed(teeth)], "#FFFFFF", PROPOSED)
v("Mounting plate", f"html=1;fillColor=#E3E6E8;strokeColor={GHOST};dashed=1;fontSize=13;fontColor={METAL_L};", cx - 190, top + th, 380, 40)
text("Bracket", cx - 182, top + 18, 70, 22, "left", 13, "#37474F")
text("<b>M4</b>", cx - 30, top + 18, 60, 20, "center", 13, PROPOSED)
dim_v(top, top + th, cx + 205, '<b>1/8"</b> (3.2 mm)', PROPOSED, ext=(cx + 190, cx + 190), side=True, w=100)
text("Drill 3.3 mm and tap M4. An M4 × 8 screw goes in from inside the enclosure and must not stick out toward the plate.",
     cx - 190, top + th + 50, 400, 40, "left", 13, PROPOSED)

y = 480
text("<b>Holes in each bracket</b>", cx - 190, y, 380, 28, size=18)
rows = [("Keyhole", "1", "Copy from the Spike bracket"), ("Lower plate hole", "1", "Copy from the Spike bracket"),
        ("Box hole", "2", "Drill 3.3 mm, tap M4")]
for i, row in enumerate([("<b>Hole</b>", "<b>Qty</b>", "<b>Size</b>")] + rows):
    yy = y + 34 + 28 * i
    for s, dx, w in zip(row, (0, 135, 180), (130, 40, 230)):
        text(s, cx - 190 + dx, yy, w, 26, color=PROPOSED if i == 3 else MEASURED)
    line([(cx - 190, yy + 27), (cx + 215, yy + 27)], GHOST, 0.8)
note("<b>Before cutting</b><br>"
     "• Mark the keyholes and plate holes directly from the Spike bracket. Their positions "
     "were checked with a paper template, but their sizes are approximate.<br>"
     "• Best: print the hood first, and mark the box holes at the middle of the slots in its back. Its top sits 1 mm below the mount.<br>"
     '• Suggested material: 1/8" 6061-T6 aluminum. The controller mounting bolts will need to be longer by its thickness.<br>'
     "• Hang the brackets and controller on the plate first, then screw the enclosure on from inside. "
     "The plate covers the upper box holes, so nothing goes in from behind.",
     cx - 190, 660, 420, 235)
page("Brackets", 1640, 1090)

# ==== Page 3: photos =========================================================
heading("Reference photos", "Taken by the owner.", ())
for path, x, title, sub in ((photo_controller, 50, "Controller, lying on its back", "Seen from its left side. The flange with the "
                             "keyhole and round hole is the Spike bracket, and the plastic mount is just above it."),
                            (photo_plate, 610, "Mounting plate", "On the arm, with the controller removed. The controller hangs on "
                             "the four outer holes.")):
    text(f"<b>{title}</b>", x, 95, 480, 28, size=18)
    text(sub, x, 122, 480, 40, color="#555555")
    data = base64.b64encode(open(path, "rb").read()).decode()
    v("", f"shape=image;html=1;imageAspect=1;aspect=fixed;image=data:image/jpeg,{data};", x, 172, 480, 640)
page("Photos", 1150, 860)

with open(out, "w", encoding="utf-8", newline="\n") as fh:
    fh.write('<mxfile host="Electron">' + "".join(pages) + "</mxfile>\n")
