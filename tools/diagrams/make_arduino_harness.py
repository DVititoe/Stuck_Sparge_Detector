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
BX, BY = 520.0, 450.0       # board origin on the page
BW, BH = 98.0, 64.0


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
  "spacingLeft=12;spacingTop=4;fontSize=13;fontColor=#444444;html=1;whiteSpace=wrap;", 180, 90, 1290, 1040)

v("", "rounded=0;fillColor=#FFFFFF;strokeColor=#999999;html=1;", 1110, 110, 340, 336)
v("<b>Legend</b>", txt("left", 13), 1122, 116, 200, 22)
for i, (c, t) in enumerate([("red", "Red: +12 V supply"), ("orange", "Orange: switched +12 V"),
                            ("black", "Black: ground"), ("blue", "Blue: float signal, display data"),
                            ("yellow", "Yellow: display clock, offset down"), ("green", "Green: offset up"),
                            ("white", "White: PT100 single wire"), ("brown", "Brown: ARM lamp, switched by Q2")]):
    y = 148 + i * 22
    cells.append(f'<mxCell id="lg{i}" value="" style="line;strokeWidth=4;strokeColor={WIRE[c]};html=1;" vertex="1" '
                 f'parent="1"><mxGeometry x="1122" y="{y}" width="36" height="10" as="geometry" /></mxCell>')
    v(t, txt("left", 11), 1166, y - 6, 280, 22)
v("", "rounded=1;arcSize=8;fillColor=#FFFFFF;strokeColor=#444444;strokeWidth=1.5;dashed=1;dashPattern=6 4;html=1;",
  1122, 328, 36, 14)
v("Optional: temperature readout", txt("left", 11), 1166, 324, 280, 22)
v("<b>W1–W25</b>: wire numbers in the wire list<br>(ARDUINO_UPGRADE.md). W5, W13 and<br>W14 aren't used. "
  "Colours are a suggestion;<br>any colour works if each wire is labelled. <b>Cap</b> the ARM<br>switch's green and blue leads; never ground them.",
  txt("left", 11, valign="top"), 1122, 352, 320, 90)

# ---- The PCB -----------------------------------------------------------------------------
v("", "rounded=1;arcSize=2;fillColor=#E8F5E9;strokeColor=#2E7D32;strokeWidth=2;html=1;", BX, BY, S * BW, S * BH)
v("<b>Controller PCB</b> (top view)", txt("left", 12, "#2E7D32"), BX + S * 57, BY + S * 17, 180, 20)
fp_rect("A1", "<b>Arduino Nano</b>", "#E3F2FD", "#1565C0")
fp_rect("A2", "<b>MAX31865</b><br>(optional)", "#F1F8E9", "#558B2F", dashed=True)
fp_rect("U1", "5 V reg", "#FFFFFF", "#2E7D32", size=10)
ux, uy = P((46.4, 48.0))       # the Nano's USB end
v("USB", "rounded=0;fillColor=#CFD8DC;strokeColor=#455A64;fontSize=9;html=1;", ux - 24, uy - 20, 48, 18)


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


conn("J1", "J1 DC IN")
conn("J8", "")
v("<b>J8 DISPLAY</b>", txt("right", 10, "#263238"), BX + S * board["J8"]["bbox"][0] - 86, pad("J8", "1")[1] - 7, 80, 14)
for ref, name in (("J2", "J2"), ("J3", "J3"), ("J4", "J4"), ("J6", "J6"), ("J9", "J9")):
    conn(ref, name)
conn("JP1", "")
v("<b>JP1 UNITS</b><br>open °F<br>fitted °C", txt("center", 10, "#263238"), pad("JP1", "1")[0] - 32, BY + S * board["JP1"]["bbox"][1] - 44, 84, 42)

# ---- Panel parts and external parts -------------------------------------------------------------


def panel(title, sub, x, y, w, h, terms, side="top", opt=False, ext=False):
    """A part with terminal squares on one side. terms: list of names.
    Returns {name: (x, y)} wire attachment points."""
    fill, stroke = EXT if ext else PANEL
    st = box(fill, stroke, opt)
    if side == "bottom":
        st = st.replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=top;spacingTop=6")
    if side == "right":
        st = st.replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle;spacingRight=30")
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
            tx, ty = x if side == "left" else x + w, y + h * (i + 1) / (n + 1)
            v("", TERM, tx - 6, ty - 6, 12, 12)
            v(t, txt(side, 10, "#5D4037"), tx + 10 if side == "left" else tx - 50, ty - 8, 40, 16)
        pts[t] = (tx, ty)
    return pts


def wid(text, x, y, color, side="right"):
    v(f"<b>{text}</b>", txt("left" if side == "right" else "right", 10, color),
      x + 4 if side == "right" else x - 44, y - 8, 40, 16)


# left side: display, below the RTD connector; the leftmost pin turns first
disp = panel("Display", "HT16K33<br>backpack<br>(optional)", 200, 657, 170, 90, ["+", "−", "D", "C"], side="right", opt=True)
for i, (num, term, col, w) in enumerate([("1", "+", "red", "W17"), ("2", "−", "black", "W18"),
                                         ("3", "D", "blue", "W19"), ("4", "C", "yellow", "W20")]):
    sx, sy = pad("J8", num)
    tx, ty = disp[term]
    line([(sx, sy), (sx, ty), (tx, ty)], WIRE[col], dashed=True)
    wid(w, tx + 6, ty - 9, WIRE[col])

# right side: DC jack
jack = panel("DC jack", "Panel mount, 2.1 mm", 1250, 750, 190, 90, ["Centre +", "Sleeve −"], side="left")
for num, term, col, lane, dy, w in [("1", "Centre +", "red", 1186, -15, "W1"), ("2", "Sleeve −", "black", 1170, 0, "W2")]:
    sx, sy = pad("J1", num)
    tx, ty = jack[term]
    line([(sx, sy), (sx, sy + dy), (lane, sy + dy), (lane, ty), (tx, ty)], WIRE[col])
    wid(w, tx - 40, ty - 10, WIRE[col])
v("<b>12 VDC adapter</b><br><font style=\"font-size:11px\">Plugs into the jack</font>",
  box(*EXT).replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle"), 1500, 760, 190, 70)
line([(1440, 795), (1500, 795)], "#444444", 2)

# left side: RTD. The breakout's Vin end is toward the terminals, so F+ is at the top (then RTD+, RTD−, F−)
x0, y0, x1, y1 = board["A2"]["bbox"]
rx = BX + S * x0 + 22
v("", "rounded=0;fillColor=#2E7D32;strokeColor=#1B5E20;html=1;", rx - 8, BY + S * y0 + 4, 16, 120)
rconn = panel("RTD connector", "4-pin waterproof,<br>at the end of a cable<br>(optional)", 200, 450, 170, 160, ["1", "2", "3", "4"],
              side="right", opt=True)
for (name, pin, col, w) in [("F+", "1", "red", "W21"), ("RTD+", "2", "red", "W22"), ("RTD−", "3", "white", "W23")]:
    tx, ty = rconn[pin]
    line([(rx - 8, ty), (tx, ty)], WIRE[col], dashed=True)
    v(f"<b>{w}</b> {name}", txt("left", 10, WIRE[col] if col != "white" else "#757575"), tx + 10, ty - 17, 70, 16)
v("spare", txt("left", 10, "#757575"), rconn["4"][0] + 10, rconn["4"][1] - 8, 40, 16)
v("<b>PT100 probe</b> (optional)<br><font style=\"font-size:11px\">3-wire: joined pair to pins 1, 2; "
  "single wire to pin 3</font>",
  box(*EXT, dashed=True).replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle"),
  0, 480, 150, 100)
line([(150, 530), (200, 530)], "#444444", 2, dashed=True)

# bottom row: screw terminals -> panel parts
ROW_Y, ROW_H = 990, 90
parts = [  # title, sub, width, terminal names, optional; left to right as on the board
    ("Float connector", "At the end of a cable", 140, ["Pin 1", "Pin 2"], False),
    ("Offset rocker", "Momentary (optional)", 150, ["Up", "Down", "Com"], True),
    ("USB port", "Panel mount, Mini-B", 160, ["Cable"], False),
    ("Alarm (siren)", "12 VDC buzzer", 140, ["+ (red)", "− (black)"], False),
    ("ARM switch", "SPST toggle, lighted red", 190, ["Supply", "Load", "LED +", "Red −"], False),
    ("Power switch", "SPST rocker, no lamp", 160, ["Supply", "Load"], False),
]
gap = 20
total = sum(p[2] for p in parts) + gap * (len(parts) - 1)
x = BX + S * BW / 2 - total / 2
targets = []
for title, sub, w, terms, opt in parts:
    pts = panel(title, sub, x, ROW_Y, w, ROW_H, terms, opt=opt)
    targets += [(pts[t], opt) for t in terms]
    x += w + gap
v("<b>Parts on the enclosure</b>", txt("left", 12, "#7A5C00"), BX + S * BW / 2 - total / 2 + 160, ROW_Y + ROW_H + 6, 200, 20)

sources = [("J6", "1", "blue", "W11"), ("J6", "2", "black", "W12"),
           ("J9", "1", "green", "W15"), ("J9", "2", "yellow", "W16"), ("J9", "3", "black", "W24"),
           ("USB", "", "usb", "USB"),
           ("J4", "1", "red", "W9"), ("J4", "2", "black", "W10"),
           ("J3", "1", "red", "W6"), ("J3", "2", "orange", "W7"), ("J3", "2", "orange", "W25"), ("J3", "3", "brown", "W8"),
           ("J2", "1", "red", "W3"), ("J2", "2", "orange", "W4")]
WIRE["usb"] = "#7B1FA2"
edge_y = BY + S * BH
src = [(ux, uy) if r == "USB" else pad(r, n) for r, n, _, _ in sources]
for i, s in enumerate(sources):              # two wires in one terminal: draw them side by side
    if s[3] == "W7":
        (ax, ay), (bx, by) = src[i], src[i + 1]
        src[i], src[i + 1] = (ax - 4, ay), (bx + 4, by)
left = [i for i in range(len(sources)) if targets[i][0][0] < src[i][0]]
right = [i for i in range(len(sources)) if i not in left]
lane = {}
for k, i in enumerate(left):                 # leftmost turns first
    lane[i] = edge_y + 26 + 16 * k
for k, i in enumerate(reversed(right)):      # rightmost turns first; closer together, as there are more
    lane[i] = edge_y + 20 + 12 * k
for i, ((ref, num, col, w), (sx, sy)) in enumerate(zip(sources, src)):
    (tx, ty), opt = targets[i]
    line([(sx, sy), (sx, lane[i]), (tx, lane[i]), (tx, ty)], WIRE[col],
         4 if ref == "USB" else 2.5, dashed=opt)
    wid(w, tx + (12 if ref == "USB" else 0), ty - 16, WIRE[col] if col != "white" else "#757575")

# float probe outside the box
fx, fy = targets[0][0]
v("<b>Float probe</b><br><font style=\"font-size:11px\">Omega LVN-40, plugs into the float connector</font>",
  box(*EXT).replace("verticalAlign=bottom;spacingBottom=6", "verticalAlign=middle"), fx - 30, 1150, 200, 60)
line([(fx + 30, ROW_Y + ROW_H), (fx + 30, 1150)], "#444444", 2)

xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="harness" name="Panel Wiring">\n'
       '    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" '
       'fold="1" page="1" pageScale="1" pageWidth="1720" pageHeight="1240" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
