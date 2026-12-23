"""Front panel concept for the Arduino control box, as the brewer sees it.

Usage: python make_front_panel.py <out.drawio>
Concept only, not to scale: tools/enclosure has the real dimensions. The
probe connectors, 12 VDC jack, units select button, reset button and
USB-C port are not on the front panel, so they are not drawn.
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
    v("OFF", txt("center", 12, INK, True), cx - 62, cy - 62, 40, 18)
    v("ON", txt("center", 12, INK, True), cx + 34, cy - 62, 40, 18)


def alarm(cx, cy, r):
    # flashing buzzer: red lens with a sound opening
    circle(cx, cy, r, "#C62828", "#7F0000", 2, "gradientColor=#EF5350;gradientDirection=north;")
    circle(cx, cy, r - 12, "#D32F2F", "#7F0000", 1.5)
    circle(cx, cy, 7, "#4A0000")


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
v("Arduino control box, as the brewer sees it. Concept only, not to scale.",
  txt("left", 13, "#555555"), 60, 48, 1000, 24)

X0, Y0, W, H = 60, 90, 1040, 350
# enclosure lip behind the panel, then the panel itself
rect(X0 - 10, Y0 - 10, W + 20, H + 20, "#90A4AE", "#546E7A", 2, 4)
rect(X0, Y0, W, H, "#E4E8EB", "#607D8B", 2.5, 3, "gradientColor=#F7F8F9;gradientDirection=north;")

# ---- left: controls ------------------------------------------------------
COLS = [X0 + 125, X0 + 335]
AX = X0 + 520
R1 = Y0 + 185

alarm(AX, R1 - 8, 48)
legend(AX, R1 + 62, "ALARM")
callout(AX - 62, R1 - 70, 3)
toggle(COLS[0], R1 - 8, "#43A047", "#1B5E20", glow="#B9F6CA")       # lit green while on
legend(COLS[0], R1 + 62, "POWER")
callout(COLS[0] - 62, R1 - 98, 1)

toggle(COLS[1], R1 - 8, "#FFD600", "#B28704", glow="#FFF59D")       # lit yellow: armed, probe in
legend(COLS[1], R1 + 62, "ARM")
callout(COLS[1] - 62, R1 - 98, 2)

# ---- right: temperature display ----------------------------------------
DX, DY, DWIN, DHT = X0 + 680, Y0 + 95, 320, 170
v("<b>TEMPERATURE</b>", txt("center", 15, INK), DX, DY - 34, DWIN, 24)
rect(DX - 12, DY - 12, DWIN + 24, DHT + 24, "#37474F", "#263238", 2, 6)     # gasketed bezel
rect(DX, DY, DWIN, DHT, "#140606", "#000000", 1.5, 3)                        # clear window
DW, GAP = 56, 18
x = DX + (DWIN - (4 * DW + 3 * GAP)) / 2
for ch in "152F":
    digit(x, DY + 35, ch)
    x += DW + GAP
rect(DX + 8, DY + 8, DWIN - 16, 18, "#FFFFFF", extra="opacity=7;")          # glare on the window
v("°F or °C: units button on the right side", txt("center", 11, "#555555"), DX, DY + DHT + 18, DWIN, 18)
callout(DX - 34, DY - 22, 4)

# ---- key -----------------------------------------------------------------
KY = Y0 + H + 40
v("<b>Key</b>", txt("left", 15), X0, KY, 200, 24)
key = [
    ("1", "POWER switch (lighted green)", "Turns the box on and off. The lever lights green while the power is on."),
    ("2", "ARM switch (lighted yellow)", "On: the siren can sound. The lamp is steady while the probe is plugged in, and "
     "blinks while it's unplugged. Turn it off to silence an alarm."),
    ("3", "ALARM", "Beeps and flashes red when rising wort lifts the float (ARM on)."),
    ("4", "TEMPERATURE display (optional)", "Shows 152F or 66.7C, and ---- when the probe is unplugged or faulty."),
]
for i, (n, name, desc) in enumerate(key):
    col, row = divmod(i, 2)
    kx, ky = X0 + col * 530, KY + 34 + row * 46
    callout(kx + 13, ky + 12, n)
    v(f"<b>{name}</b><br>{desc}", txt("left", 12, "#111111", valign="top"), kx + 34, ky - 4, 480, 44)

NY = KY + 34 + 2 * 46 + 22
rect(X0, NY, W, 62, "#FFF8E1", "#B28704", 1.5, 8)
v("<b>Not on the front panel:</b> the probe connectors and 12 VDC jack, on the left side; the units select button "
  "(°F / °C), on the right side; and the USB-C port and reset button, underneath.<br>"
  "<b>Inside the box:</b> a small buzzer on the circuit board beeps rapidly while the float probe is unplugged.",
  txt("left", 12), X0 + 14, NY + 3, W - 28, 56)

PAGE_H = NY + 82
xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="front-panel" name="Front Panel Concept">\n'
       f'    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" fold="1" page="1" pageScale="1" pageWidth="1160" pageHeight="{PAGE_H:.0f}" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
