"""Panel wiring (harness) diagram for the Arduino controller PCB.

Usage: python make_arduino_harness.py <board.json> <out.drawio>
board.json comes from tools/pcb/dump_board.py (pad positions in board mm).
"""
import html
import json
import sys

board = json.load(open(sys.argv[1]))
out = sys.argv[2]
cells = []
nid = [0]


def esc(s):
    return html.escape(s, quote=True)


def new_id(p="c"):
    nid[0] += 1
    return f"{p}{nid[0]}"


def v(value, style, x, y, w, h, id=None):
    id = id or new_id()
    cells.append(f'<mxCell id="{id}" value="{esc(value)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry" /></mxCell>')
    return id


def line(pts, color, width=2.5, dashed=False):
    st = (f"endArrow=none;startArrow=none;html=1;rounded=0;strokeColor={color};strokeWidth={width};"
          + ("dashed=1;dashPattern=6 4;" if dashed else ""))
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    mids = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}" />' for x, y in pts[1:-1])
    arr = f'<Array as="points">{mids}</Array>' if mids else ""
    cells.append(f'<mxCell id="{new_id("e")}" value="" style="{st}" edge="1" parent="1">'
                 f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x0:.1f}" y="{y0:.1f}" as="sourcePoint" />'
                 f'<mxPoint x="{x1:.1f}" y="{y1:.1f}" as="targetPoint" />{arr}</mxGeometry></mxCell>')


def txt(align="center", size=11, color="#111111", bold=False, valign="middle"):
    return (f"text;strokeColor=none;fillColor=none;align={align};verticalAlign={valign};fontSize={size};"
            f"fontColor={color};html=1;whiteSpace=wrap;" + ("fontStyle=1;" if bold else ""))


def box(fill, stroke, dashed=False, arc=8, size=12):
    return (f"rounded=1;arcSize={arc};fillColor={fill};strokeColor={stroke};strokeWidth=1.5;fontColor=#111111;"
            f"fontSize={size};html=1;whiteSpace=wrap;verticalAlign=bottom;spacingBottom=6;"
            + ("dashed=1;dashPattern=6 4;" if dashed else ""))


PANEL = ("#FFF8E1", "#B28704")
EXT = ("#FFFFFF", "#444444")
WIRE = {"red": "#D32F2F", "black": "#212121", "orange": "#F57C00", "blue": "#1565C0",
        "green": "#2E7D32", "white": "#B0B0B0", "yellow": "#F9A825", "brown": "#795548"}
TERM = "rounded=0;fillColor=#9E9E9E;strokeColor=#424242;html=1;"

# ---- Board geometry ------------------------------------------------------------
S = 6.0                     # px per mm
BX, BY = 520.0, 360.0       # board origin on the page
BW, BH = 100.0, 85.0


def P(xy):
    return BX + S * xy[0], BY + S * xy[1]


def pad(ref, num):
    return P(board[ref]["pads"][num])


def fp_rect(ref, label, fill, stroke, dashed=False, size=11):
    x0, y0, x1, y1 = board[ref]["bbox"]
    v(label, box(fill, stroke, dashed, 4, size).replace("verticalAlign=bottom", "verticalAlign=middle"),
      BX + S * x0, BY + S * y0, S * (x1 - x0), S * (y1 - y0))


# frame, title, legend
v("<b>Stuck Sparge Detector: Arduino controller panel wiring</b>", txt("left", 20), 180, 30, 1000, 36)
v("<b>Control box (plastic enclosure)</b>",
  "rounded=1;arcSize=2;fillColor=#FAFAFA;strokeColor=#666666;strokeWidth=2;verticalAlign=top;align=left;"
  "spacingLeft=12;spacingTop=4;fontSize=13;fontColor=#444444;html=1;whiteSpace=wrap;", 180, 90, 1290, 1180)

v("", "rounded=0;fillColor=#FFFFFF;strokeColor=#999999;html=1;", 1110, 110, 340, 322)
v("<b>Legend</b>", txt("left", 13), 1122, 116, 200, 22)
for i, (c, t) in enumerate([("red", "Red: +12 V supply"), ("orange", "Orange: switched +12 V"),
                            ("black", "Black: ground"), ("blue", "Blue: float signal, display data"),
                            ("yellow", "Yellow: display clock"), ("green", "Green: units select button"),
                            ("white", "White: reset; PT100 single wire"), ("brown", "Brown: ARM lamp, switched by Q2")]):
    y = 148 + i * 22
    cells.append(f'<mxCell id="lg{i}" value="" style="line;strokeWidth=4;strokeColor={WIRE[c]};html=1;" vertex="1" '
                 f'parent="1"><mxGeometry x="1122" y="{y}" width="36" height="10" as="geometry" /></mxCell>')
    v(t, txt("left", 11), 1166, y - 6, 280, 22)
v("", "rounded=1;arcSize=8;fillColor=#FFFFFF;strokeColor=#444444;strokeWidth=1.5;dashed=1;dashPattern=6 4;html=1;",
  1122, 328, 36, 14)
v("Optional: temperature readout", txt("left", 11), 1166, 324, 280, 22)
v("<b>W1–W23</b>: wire numbers in the wire list<br>(ARDUINO_UPGRADE.md), with gauge and notes.<br>"
  "Colours are a suggestion; any colour works<br>if each wire is labelled.",
  txt("left", 11, valign="top"), 1122, 352, 320, 76)

# ---- The PCB -----------------------------------------------------------------------------
v("", "rounded=1;arcSize=2;fillColor=#E8F5E9;strokeColor=#2E7D32;strokeWidth=2;html=1;", BX, BY, S * BW, S * BH)
v("<b>Controller PCB</b> (top view)", txt("left", 12, "#2E7D32"), BX + 8, BY + S * BH - 150, 200, 20)
fp_rect("A1", "<b>Arduino Nano</b>", "#E3F2FD", "#1565C0")
fp_rect("A2", "<b>MAX31865</b><br>(optional)", "#F1F8E9", "#558B2F", dashed=True)
fp_rect("U1", "5 V reg", "#FFFFFF", "#2E7D32", size=10)
ux = P((44.4, 0))[0]
v("USB", "rounded=0;fillColor=#CFD8DC;strokeColor=#455A64;fontSize=9;html=1;", ux - 24, BY + 6, 48, 18)


def conn(ref, name, label_below=True, pitch_px=None):
    """Grey connector body around its pads, with pin squares and its name."""
    x0, y0, x1, y1 = board[ref]["bbox"]
    v("", "rounded=0;fillColor=#607D8B;strokeColor=#37474F;html=1;", BX + S * x0, BY + S * y0,
      S * (x1 - x0), S * (y1 - y0))
    for num, xy in board[ref]["pads"].items():
        x, y = P(xy)
        v(num, "rounded=0;fillColor=#ECEFF1;strokeColor=#37474F;fontSize=8;html=1;", x - 5, y - 5, 10, 10)
    ly = BY + S * y0 - 16 if label_below else BY + S * y1 + 2
    v(f"<b>{name}</b>", txt("center", 10, "#263238"), BX + S * x0 - 10, ly, S * (x1 - x0) + 20, 14)


conn("J1", "J1 DC IN", label_below=False)
conn("J8", "J8 DISPLAY", label_below=False)
for ref, name in (("J2", "J2"), ("J3", "J3"), ("J4", "J4"), ("J6", "J6"), ("J7", "J7"), ("J9", "J9")):
    conn(ref, name)

# ---- Panel parts and external parts -------------------------------------------------------------


def panel(title, sub, x, y, w, h, terms, side="top", opt=False, ext=False):
    """A part with terminal squares on one side. terms: list of names.
    Returns {name: (x, y)} wire attachment points."""
    fill, stroke = EXT if ext else PANEL
    st = box(fill, stroke, opt)
    if side == "bottom":
        st = st.replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=top;spacingTop=6")
    if side == "left":
        st = st.replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle;spacingLeft=40")
    v(f"<b>{title}</b><br><font style=\"font-size:11px\">{sub}</font>", st, x, y, w, h)
    pts = {}
    n = len(terms)
    for i, t in enumerate(terms):
        if side in ("top", "bottom"):
            tx = x + w * (i + 1) / (n + 1)
            ty = y if side == "top" else y + h
            v("", TERM, tx - 6, ty - 6, 12, 12)
            v(t, txt("center", 10, "#5D4037"), tx - 30, ty + (8 if side == "top" else -24), 60, 16)
        else:
            tx, ty = x, y + h * (i + 1) / (n + 1)
            v("", TERM, tx - 6, ty - 6, 12, 12)
            v(t, txt("left", 10, "#5D4037"), tx + 10, ty - 8, 40, 16)
        pts[t] = (tx, ty)
    return pts


def wid(text, x, y, color, side="right"):
    v(f"<b>{text}</b>", txt("left" if side == "right" else "right", 10, color),
      x + 4 if side == "right" else x - 44, y - 8, 40, 16)


# top row
jack = panel("DC jack", "Panel mount, 2.1 mm", 400, 170, 170, 80, ["Centre +", "Sleeve −"], side="bottom")
disp = panel("Temperature display", "HT16K33 backpack (optional)", 610, 170, 230, 80, ["+", "−", "D", "C"],
             side="bottom", opt=True)
usb = panel("USB-C port", "Panel mount, sealing cap", 870, 170, 170, 80, ["Cable"], side="bottom")
v("<b>12 VDC adapter</b><br><font style=\"font-size:11px\">Plugs into the jack</font>",
  box(*EXT).replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle"), 20, 170, 140, 70)
line([(160, 205), (400, 205)], "#444444", 2)

# J1 -> DC jack: fan left, leftmost turns first
for i, (num, term, col, lane, w) in enumerate([("1", "Centre +", "red", 340, "W1"), ("2", "Sleeve −", "black", 312, "W2")]):
    sx, sy = pad("J1", num)
    tx, ty = jack[term]
    line([(sx, sy), (sx, lane), (tx, lane), (tx, ty)], WIRE[col])
    wid(w, tx, ty + 30, WIRE[col])
# J8 -> display
for num, term, col, lane, w in [("1", "+", "red", 340, "W17"), ("2", "−", "black", 290, "W18"),
                                ("3", "D", "blue", 315, "W19"), ("4", "C", "yellow", 340, "W20")]:
    sx, sy = pad("J8", num)
    tx, ty = disp[term]
    line([(sx, sy), (sx, lane), (tx, lane), (tx, ty)], WIRE[col], dashed=True)
    wid(w, tx, ty + 22, WIRE[col])
# Nano USB -> panel USB-C
tx, ty = usb["Cable"]
line([(ux, BY + 6), (ux, 352), (tx, 352), (tx, ty)], "#7B1FA2", 4)
v("USB cable to the Nano's Mini-B port", txt("left", 10, "#7B1FA2"), tx + 6, 290, 150, 30)

# right side: RTD
x0, y0, x1, y1 = board["A2"]["bbox"]
rx = BX + S * x1 - 22
rtd_t = {}
v("", "rounded=0;fillColor=#2E7D32;strokeColor=#1B5E20;html=1;", rx - 8, BY + S * y0 + 30, 16, 100)
for i, name in enumerate(["F+", "RTD+", "RTD−"]):
    rtd_t[name] = (rx + 8, BY + S * y0 + 50 + 30 * i)
rconn = panel("RTD connector", "4-pin waterproof<br>(optional)", 1250, 470, 160, 160, ["1", "2", "3", "4"],
              side="left", opt=True)
for (name, pin, col, w) in [("F+", "1", "red", "W21"), ("RTD+", "2", "red", "W22"), ("RTD−", "3", "white", "W23")]:
    sx, sy = rtd_t[name]
    tx, ty = rconn[pin]
    mx = 1196 + 10 * int(pin)
    line([(sx, sy), (mx, sy), (mx, ty), (tx, ty)], WIRE[col], dashed=True)
    v(f"<b>{w}</b> {name}", txt("left", 10, WIRE[col] if col != "white" else "#757575"),
      BX + S * BW + 8, sy - 17, 70, 16)
v("spare", txt("left", 10, "#757575"), 1196, rconn["4"][1] - 8, 40, 16)
v("<b>PT100 probe</b> (optional)<br><font style=\"font-size:11px\">3-wire: the joined pair to pins 1, 2;<br>"
  "single wire to pin 3</font>",
  box(*EXT, dashed=True).replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle"),
  1500, 505, 190, 90)
line([(1410, 550), (1500, 550)], "#444444", 2, dashed=True)

# bottom row: screw terminals -> panel parts
ROW_Y, ROW_H = 1140, 90
parts = [  # title, sub, width, terminal names, optional
    ("Power switch", "SPST toggle, lighted green", 190, ["Supply", "Load", "Lamp"], False),
    ("ARM switch", "SPST toggle, lighted yellow", 190, ["Supply", "Load", "Lamp"], False),
    ("Siren", "12 VDC piezo", 150, ["+ (red)", "− (black)"], False),
    ("Float connector", "Panel socket", 150, ["Pin 1", "Pin 2"], False),
    ("Units select button", "Momentary (optional)", 150, ["1", "2"], True),
    ("Reset button", "Momentary", 150, ["1", "2"], False),
]
gap = 20
total = sum(p[2] for p in parts) + gap * (len(parts) - 1)
x = BX + S * BW / 2 - total / 2
targets = []
for title, sub, w, terms, opt in parts:
    pts = panel(title, sub, x, ROW_Y, w, ROW_H, terms, opt=opt)
    targets += [(pts[t], opt) for t in terms]
    x += w + gap
v("<b>Panel-mounted parts</b>", txt("left", 12, "#7A5C00"), BX + S * BW / 2 - total / 2, ROW_Y + ROW_H + 6, 200, 20)

sources = [("J2", "1", "red", "W3"), ("J2", "2", "orange", "W4"), ("J2", "3", "black", "W5"),
           ("J3", "1", "red", "W6"), ("J3", "2", "orange", "W7"), ("J3", "3", "brown", "W8"),
           ("J4", "1", "red", "W9"), ("J4", "2", "black", "W10"),
           ("J6", "1", "blue", "W11"), ("J6", "2", "black", "W12"),
           ("J7", "1", "green", "W13"), ("J7", "2", "black", "W14"),
           ("J9", "1", "white", "W15"), ("J9", "2", "black", "W16")]
edge_y = BY + S * BH
src = [pad(r, n) for r, n, _, _ in sources]
left = [i for i in range(len(sources)) if targets[i][0][0] < src[i][0]]
right = [i for i in range(len(sources)) if i not in left]
lane = {}
for k, i in enumerate(left):                 # leftmost turns first
    lane[i] = edge_y + 26 + 16 * k
for k, i in enumerate(reversed(right)):      # rightmost turns first
    lane[i] = edge_y + 26 + 16 * k
for i, ((ref, num, col, w), (sx, sy)) in enumerate(zip(sources, src)):
    (tx, ty), opt = targets[i]
    line([(sx, sy), (sx, lane[i]), (tx, lane[i]), (tx, ty)], WIRE[col], dashed=opt)
    wid(w, tx, ty - 16, WIRE[col] if col != "white" else "#757575")

# float probe outside the box
fx, fy = targets[8][0]
v("<b>Float probe</b><br><font style=\"font-size:11px\">Omega LVN-40, plugs into the float connector</font>",
  box(*EXT).replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle"), fx - 30, 1300, 200, 60)
line([(fx + 30, ROW_Y + ROW_H), (fx + 30, 1300)], "#444444", 2)

xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="harness" name="Panel Wiring">\n'
       '    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" '
       'fold="1" page="1" pageScale="1" pageWidth="1720" pageHeight="1390" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
