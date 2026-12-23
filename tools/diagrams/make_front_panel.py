"""Front panel concept for the Arduino control box, as the brewer sees it.

Usage: python make_front_panel.py <out.drawio>
Concept only, not to scale: the enclosure has not been chosen. The probe
connectors, 12 VDC jack, units select button, reset button and USB-C port
are not on the front panel, so they are not drawn.
"""
import html
import sys

out = sys.argv[1]
cells = []
nid = [0]


def esc(s):
    return html.escape(s, quote=True)


def v(value, style, x, y, w, h):
    nid[0] += 1
    cells.append(f'<mxCell id="c{nid[0]}" value="{esc(value)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry" /></mxCell>')


def txt(align="center", size=12, color="#111111", bold=False, valign="middle"):
    return (f"text;strokeColor=none;fillColor=none;align={align};verticalAlign={valign};fontSize={size};"
            f"fontColor={color};fontStyle={1 if bold else 0};html=1;whiteSpace=wrap;")


def circle(cx, cy, r, fill, stroke="none", sw=1, extra=""):
    v("", f"ellipse;fillColor={fill};strokeColor={stroke};strokeWidth={sw};html=1;{extra}", cx - r, cy - r, 2 * r, 2 * r)


def rect(x, y, w, h, fill, stroke="none", sw=1, arc=None, extra=""):
    rr = f"rounded=1;arcSize={arc};" if arc is not None else "rounded=0;"
    v("", f"{rr}fillColor={fill};strokeColor={stroke};strokeWidth={sw};html=1;{extra}", x, y, w, h)


INK = "#263238"        # panel legend colour
CHROME = "#B0BEC5"
CHROME_D = "#78909C"


def legend(cx, y, text, size=15, w=170):
    v(f"<b>{text}</b>", txt("center", size, INK), cx - w / 2, y, w, 22)


def callout(cx, cy, n):
    circle(cx, cy, 13, "#1565C0")
    v(f"<b>{n}</b>", txt("center", 13, "#FFFFFF"), cx - 13, cy - 11, 26, 22)


def toggle(cx, cy, lever_fill, lever_stroke, glow=None):
    # panel nut, bushing and a side-to-side lever thrown right (ON); glow: lit lamp colour
    if glow:
        circle(cx + 48, cy, 30, glow, extra="opacity=45;")
    circle(cx, cy, 34, CHROME, CHROME_D, 2, "gradientColor=#ECEFF1;gradientDirection=north;")
    circle(cx, cy, 20, "#90A4AE", "#607D8B", 1.5)
    rect(cx - 2, cy - 8, 64, 16, lever_fill, lever_stroke, 1.5, 50)
    circle(cx + 64, cy, 11, lever_fill, lever_stroke, 1.5)
    v("OFF", txt("center", 11, INK, True), cx - 62, cy - 58, 40, 18)
    v("ON", txt("center", 11, INK, True), cx + 44, cy - 58, 40, 18)


def siren(cx, cy, r):
    circle(cx, cy, r, "#C62828", "#7F0000", 2, "gradientColor=#EF5350;gradientDirection=north;")
    circle(cx, cy, r - 12, "#B71C1C", "#7F0000", 1.5)
    for rr in (r - 24, r - 38):
        circle(cx, cy, rr, "none", "#E57373", 2)
    circle(cx, cy, 12, "#D32F2F", "#7F0000", 1.5)


# 7-segment digits: segment boxes in a cell of width DW, height DH
SEG = {"1": "bc", "2": "abged", "5": "afgcd", "F": "afge"}


def digit(x, y, ch, DW=56, DH=100, t=11, lit="#FF3D2E", off="#3B1210"):
    h2 = (DH - 3 * t) / 2
    boxes = {
        "a": (t, 0, DW - 2 * t, t), "g": (t, t + h2, DW - 2 * t, t), "d": (t, DH - t, DW - 2 * t, t),
        "f": (0, t, t, h2), "b": (DW - t, t, t, h2),
        "e": (0, 2 * t + h2, t, h2), "c": (DW - t, 2 * t + h2, t, h2),
    }
    on = SEG.get(ch, "")
    for s, (bx, by, bw, bh) in boxes.items():
        rect(x + bx + 1, y + by + 1, bw - 2, bh - 2, lit if s in on else off, arc=50)


# ---- page --------------------------------------------------------------
v("<b>Stuck Sparge Detector: front panel concept</b>", txt("left", 20), 60, 15, 900, 36)
v("Arduino control box, as the brewer sees it. Concept only, not to scale: the enclosure has not been chosen.",
  txt("left", 13, "#555555"), 60, 48, 1000, 24)

X0, Y0, W, H = 60, 90, 1240, 380
# enclosure lip behind the panel, then the panel itself
rect(X0 - 10, Y0 - 10, W + 20, H + 20, "#90A4AE", "#546E7A", 2, 4)
rect(X0, Y0, W, H, "#E4E8EB", "#607D8B", 2.5, 3, "gradientColor=#F7F8F9;gradientDirection=north;")
for sx in (X0 + 22, X0 + W - 22):
    for sy in (Y0 + 22, Y0 + H - 22):
        circle(sx, sy, 8, CHROME, CHROME_D, 1.5)
        rect(sx - 5, sy - 1, 10, 2, CHROME_D)
v("<b>STUCK SPARGE DETECTOR</b>", txt("left", 20, INK), X0 + 50, Y0 + 22, 500, 30)

# ---- left: controls ------------------------------------------------------
COLS = [X0 + 160, X0 + 420]
R1 = Y0 + 225

# group outline, printed on the panel
rect(X0 + 40, Y0 + 95, 520, 225, "none", "#90A4AE", 1.5, 4)
rect(X0 + 62, Y0 + 87, 86, 16, "#EEF0F2")       # gap behind the group title
v("CONTROLS", txt("center", 11, "#607D8B", True), X0 + 60, Y0 + 85, 90, 20)

toggle(COLS[0] - 20, R1 - 8, "#43A047", "#1B5E20", glow="#B9F6CA")       # lit green while on
legend(COLS[0], R1 + 48, "POWER")
callout(COLS[0] - 62, R1 - 95, 1)

toggle(COLS[1] - 20, R1 - 8, "#FFD600", "#B28704", glow="#FFF59D")       # lit yellow: armed, probe in
legend(COLS[1], R1 + 48, "ARM")
v("Lit: armed, probe in. Blinking: probe out", txt("center", 11, "#555555"), COLS[1] - 120, R1 + 70, 240, 18)
callout(COLS[1] - 62, R1 - 95, 2)

# ---- middle: siren ------------------------------------------------------
SX, SY = X0 + 745, Y0 + 205
siren(SX, SY, 72)
legend(SX, SY + 82, "ALARM")
callout(SX - 78, SY - 78, 3)

# ---- right: temperature display ----------------------------------------
DX, DY, DWIN, DHT = X0 + 880, Y0 + 125, 320, 170
v("<b>TEMPERATURE</b>", txt("center", 15, INK), DX, DY - 34, DWIN, 24)
rect(DX - 12, DY - 12, DWIN + 24, DHT + 24, "#37474F", "#263238", 2, 6)     # gasketed bezel
rect(DX, DY, DWIN, DHT, "#140606", "#000000", 1.5, 3)                        # clear window
DW, GAP = 56, 18
x = DX + (DWIN - (4 * DW + 3 * GAP)) / 2
for ch in "152F":
    digit(x, DY + 35, ch)
    x += DW + GAP
rect(DX + 8, DY + 8, DWIN - 16, 18, "#FFFFFF", extra="opacity=7;")          # glare on the window
v("°F or °C: units button on the side", txt("center", 11, "#555555"), DX, DY + DHT + 18, DWIN, 18)
callout(DX - 30, DY - 30, 4)

# ---- key -----------------------------------------------------------------
KY = Y0 + H + 40
v("<b>Key</b>", txt("left", 15), X0, KY, 200, 24)
key = [
    ("1", "POWER switch (lighted green)", "Turns the box on and off. The lever lights green while the power is on."),
    ("2", "ARM switch (lighted yellow)", "On: the siren can sound. The lamp is steady while the probe is plugged in, and "
     "blinks while it's unplugged. Turn it off to silence an alarm."),
    ("3", "ALARM siren", "95–105 dB. Sounds when rising wort lifts the float (ARM on)."),
    ("4", "TEMPERATURE display (optional)", "Shows 152F or 66.7C, and ---- when the probe is unplugged or faulty."),
]
for i, (n, name, desc) in enumerate(key):
    col, row = divmod(i, 2)
    kx, ky = X0 + col * 630, KY + 34 + row * 46
    callout(kx + 13, ky + 12, n)
    v(f"<b>{name}</b><br>{desc}", txt("left", 12, "#111111", valign="top"), kx + 34, ky - 4, 580, 44)

NY = KY + 34 + 2 * 46 + 22
rect(X0, NY, W, 62, "#FFF8E1", "#B28704", 1.5, 8)
v("<b>Not on the front panel:</b> the float and temperature probe connectors and the 12 VDC jack; and, on the side "
  "of the box, the units select button (°F / °C), reset button and USB-C programming port.<br>"
  "<b>Inside the box:</b> a small buzzer on the circuit board beeps rapidly while the float probe is unplugged.",
  txt("left", 12), X0 + 14, NY + 3, W - 28, 56)

PAGE_H = NY + 82
xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="front-panel" name="Front Panel Concept">\n'
       f'    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" fold="1" page="1" pageScale="1" pageWidth="1360" pageHeight="{PAGE_H:.0f}" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
