"""Panel wiring (harness) diagram for the relay control box.

Usage: python make_relay_harness.py <out.drawio>
Relay socket terminals follow Omron's PYFZ-08 top view (same numbers as the
MY2 relay pins): 4 1 / 8 5 / 12 9 / 14 13. MY2N-D2 coil: 14 = +, 13 = -.
"""
import html
import sys

out = sys.argv[1]
cells = []
nid = [0]


def esc(s):
    return html.escape(s, quote=True)


def new_id(p="c"):
    nid[0] += 1
    return f"{p}{nid[0]}"


def v(value, style, x, y, w, h):
    cells.append(f'<mxCell id="{new_id()}" value="{esc(value)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry" /></mxCell>')


def line(pts, color, width=2.5, dashed=False):
    st = (f"endArrow=none;startArrow=none;html=1;rounded=0;jumpStyle=arc;jumpSize=10;strokeColor={color};"
          f"strokeWidth={width};" + ("dashed=1;dashPattern=6 4;" if dashed else ""))
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    mids = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}" />' for x, y in pts[1:-1])
    arr = f'<Array as="points">{mids}</Array>' if mids else ""
    cells.append(f'<mxCell id="{new_id("e")}" value="" style="{st}" edge="1" parent="1">'
                 f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x0:.1f}" y="{y0:.1f}" as="sourcePoint" />'
                 f'<mxPoint x="{x1:.1f}" y="{y1:.1f}" as="targetPoint" />{arr}</mxGeometry></mxCell>')


def txt(align="center", size=11, color="#111111", valign="middle"):
    return (f"text;strokeColor=none;fillColor=none;align={align};verticalAlign={valign};fontSize={size};"
            f"fontColor={color};html=1;whiteSpace=wrap;")


def box(fill, stroke, valign="middle", dashed=False, extra=""):
    return (f"rounded=1;arcSize=8;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;fontColor=#111111;"
            f"fontSize=12;html=1;whiteSpace=wrap;verticalAlign={valign};" + extra
            + ("dashed=1;dashPattern=6 4;" if dashed else ""))


PANEL = ("#FFF8E1", "#B28704")
EXT = ("#FFFFFF", "#444444")
BUS = ("#ECEFF1", "#455A64")
WIRE = {"red": "#D32F2F", "black": "#212121", "orange": "#F57C00", "blue": "#1565C0"}
TERM = "rounded=0;fillColor=#9E9E9E;strokeColor=#424242;html=1;"
LBL = "#5D4037"


def term(x, y):
    v("", TERM, x - 6, y - 6, 12, 12)


def part(title, sub, x, y, w, h, terms, side, colors=PANEL, valign=None, dashed=False):
    """A part with terminals on one side; terms: list of (name, position along the side in px)."""
    va = valign or {"top": "bottom", "bottom": "top", "left": "middle", "right": "middle"}[side]
    extra = {"left": "spacingLeft=56;", "right": "spacingRight=56;", "top": "spacingBottom=6;",
             "bottom": "spacingTop=6;"}[side]
    v(f"<b>{title}</b><br><font style=\"font-size:11px\">{sub}</font>", box(*colors, va, dashed, extra), x, y, w, h)
    pts = {}
    for name, pos in terms:
        if side == "bottom":
            tx, ty = pos, y + h
            v(name, txt("center", 10, LBL), tx - 34, ty - 24, 68, 16)
        elif side == "top":
            tx, ty = pos, y
            v(name, txt("center", 10, LBL), tx - 34, ty + 8, 68, 16)
        elif side == "left":
            tx, ty = x, pos
            v(name, txt("left", 10, LBL), tx + 10, ty - 8, 60, 16)
        else:
            tx, ty = x + w, pos
            v(name, txt("right", 10, LBL), tx - 70, ty - 8, 60, 16)
        term(tx, ty)
        pts[name] = (tx, ty)
    return pts


def wid(text, x, y, color, align="left"):
    v(f"<b>{text}</b>", txt(align, 10, color), x if align == "left" else x - 40, y - 8, 40, 16)


# ---- Frame, title and legend ----------------------------------------------------------
v("<b>Stuck Sparge Detector: relay control box panel wiring</b>", txt("left", 20), 180, 30, 1000, 36)
v("<b>Control box (plastic enclosure)</b>",
  "rounded=1;arcSize=2;fillColor=#FAFAFA;strokeColor=#666666;strokeWidth=2;verticalAlign=top;align=left;"
  "spacingLeft=12;spacingTop=4;fontSize=13;fontColor=#444444;html=1;whiteSpace=wrap;", 180, 90, 1330, 1030)
LX, LY = 1170, 110
v("", "rounded=0;fillColor=#FFFFFF;strokeColor=#999999;html=1;", LX, LY, 320, 250)
v("<b>Legend</b>", txt("left", 13), LX + 12, LY + 6, 200, 22)
for i, (c, t) in enumerate([("red", "Red: +12 V"), ("orange", "Orange: switched by ARM or K1"),
                            ("blue", "Blue: float loop to the relay coil"), ("black", "Black: ground")]):
    y = LY + 38 + i * 22
    cells.append(f'<mxCell id="lg{i}" value="" style="line;strokeWidth=4;strokeColor={WIRE[c]};html=1;" vertex="1" '
                 f'parent="1"><mxGeometry x="{LX + 12}" y="{y}" width="36" height="10" as="geometry" /></mxCell>')
    v(t, txt("left", 11), LX + 56, y - 6, 260, 22)
v("<b>W1–W14</b>: wire numbers in the wire list<br>(HARDWARE.md). All wires 22 AWG.<br>"
  "Colours are a suggestion; label both ends.<br>Wires cross without connecting (arcs).<br>"
  "Shown: Omron MY2N-D2 relay in a PYFZ-08<br>or PYF08A socket, socket top view.",
  txt("left", 11, valign="top"), LX + 12, LY + 128, 300, 120)

# ---- Top row: DC jack, S1, D1, +12 V junction ---------------------------------------------------
jack = part("DC jack", "Panel mount, 2.1 mm", 230, 150, 170, 80, [("Sleeve −", 287), ("Centre +", 343)], "bottom")
s1 = part("S1 power switch", "SPST toggle", 450, 150, 170, 80, [("1", 507), ("2", 563)], "bottom")
d1 = part("D1 1N5819", "Joined to W2 with a<br>2-way lever connector", 660, 150, 160, 80,
          [("Anode", 700), ("Stripe", 780)], "bottom", colors=("#E8F5E9", "#2E7D32"))
v("<b>12 VDC adapter</b><br><font style=\"font-size:11px\">Plugs into the jack</font>", box(*EXT), 20, 155, 140, 70)
line([(160, 190), (230, 190)], "#444444", 2)
v("<b>+12 V junction</b><br><font style=\"font-size:11px\">5-way lever connector</font>",
  box(*BUS, "top", extra="spacingTop=4;"), 860, 140, 240, 70)
bus12 = {}
for i, x in enumerate([890, 935, 980, 1025, 1070]):
    term(x, 210)
    bus12[i] = (x, 210)
v("spare", txt("center", 9, "#757575"), 1050, 182, 40, 14)

# ---- Relay socket (top view) ---------------------------------------------------------------------
SX0, SX1 = 700, 900
v("", box("#E3F2FD", "#1565C0"), SX0, 420, SX1 - SX0, 440)
v("<b>K1 relay socket</b><br><font style=\"font-size:11px\">top view<br>MY2N-D2-DC12 plugged in</font>",
  txt("center", 12), SX0, 358, SX1 - SX0, 60)
rows = {"4": ("left", 480, "4  NC 2", True), "8": ("left", 590, "8  NO 2", False),
        "12": ("left", 700, "12  COM 2", False), "14": ("left", 810, "14  Coil +", False),
        "1": ("right", 480, "NC 1  1", False), "5": ("right", 590, "NO 1  5", True),
        "9": ("right", 700, "COM 1  9", False), "13": ("right", 810, "Coil −  13", False)}
K = {}
for num, (side, y, name, unused) in rows.items():
    x = SX0 if side == "left" else SX1
    term(x, y)
    col = "#9E9E9E" if unused else "#0D47A1"
    v(name + ("<br><font style=\"font-size:9px\">not used</font>" if unused else ""),
      txt("left" if side == "left" else "right", 11, col), x + 10 if side == "left" else x - 100, y - 14, 90, 30)
    K[num] = (x, y)
v("Coil polarity matters: 14 = +, 13 = −.<br>D2 (1N4001, stripe to 14) only if the<br>relay has no built-in diode.",
  txt("center", 10, "#B71C1C"), SX0 - 20, 870, SX1 - SX0 + 40, 48)

# ---- Left: status light, sensor connector, float probe ----------------------------------------------
led = part("LED1 status light", "12 V, built-in resistor", 230, 560, 170, 90, [("+", 590), ("−", 620)], "right")
sen = part("Sensor connector", "2-pin waterproof", 230, 750, 170, 120, [("Pin 1", 790), ("Pin 2", 830)], "right")
v("<b>Float probe</b><br><font style=\"font-size:11px\">Omega LVN-40,<br>10 kΩ in the plug</font>",
  box(*EXT), 20, 770, 140, 80)
line([(160, 810), (230, 810)], "#444444", 2)

# ---- Right: siren and S2 ----------------------------------------------------------------------------
sir = part("Siren", "12 VDC piezo", 1110, 450, 170, 90, [("+ (red)", 480), ("− (black)", 510)], "left")
s2 = part("S2 ARM switch", "SPST toggle, lighted", 1110, 646, 170, 108,
          [("Supply", 673), ("Load", 700), ("Lamp", 727)], "left")

# ---- Ground junction ----------------------------------------------------------------------------------
v("<b>Ground junction</b><br><font style=\"font-size:11px\">5-way lever connector</font>",
  box(*BUS, "bottom", extra="spacingBottom=4;"), 600, 1010, 400, 70)
gnd = {}
for i, x in enumerate([640, 720, 800, 880, 960]):
    term(x, 1010)
    gnd[i] = (x, 1010)

# ---- Wires ----------------------------------------------------------------------------------------------
R, O, B, Bk = WIRE["red"], WIRE["orange"], WIRE["blue"], WIRE["black"]
# W1 jack centre -> S1
line([jack["Centre +"], (343, 262), (507, 262), s1["1"]], R); wid("W1", 347, 250, R)
# W2 S1 -> D1 anode
line([s1["2"], (563, 262), (700, 262), d1["Anode"]], R); wid("W2", 567, 250, R)
# D1 cathode lead -> +12 V junction
line([d1["Stripe"], (780, 252), (890, 252), bus12[0]], R, 2)
v("D1 lead", txt("left", 9, R), 820, 236, 60, 14)
# W3 jack sleeve -> ground
line([jack["Sleeve −"], (287, 250), (210, 250), (210, 945), (720, 945), gnd[1]], Bk); wid("W3", 214, 400, Bk)
# W6 +12 V -> sensor pin 1 (lane 300)
line([bus12[1], (935, 300), (600, 300), (600, 790), sen["Pin 1"]], R); wid("W6", 604, 400, R)
# W5 +12 V -> COM 2 (lane 320)
line([bus12[2], (980, 320), (640, 320), (640, 700), K["12"]], R); wid("W5", 644, 660, R)
# W4 +12 V -> S2 supply
line([bus12[3], (1025, 673), s2["Supply"]], R); wid("W4", 1029, 420, R)
# W7 S2 load -> COM 1
line([s2["Load"], K["9"]], O); wid("W7", 1040, 690, O)
# W8 NC 1 -> siren +
line([K["1"], sir["+ (red)"]], O); wid("W8", 1050, 470, O)
# W9 NO 2 -> LED +
line([K["8"], led["+"]], O); wid("W9", 410, 580, O)
# W10 sensor pin 2 -> coil +
line([sen["Pin 2"], (660, 830), (660, 810), K["14"]], B); wid("W10", 410, 840, B)
# W11 coil - -> ground
line([K["13"], (930, 810), (930, 940), (800, 940), gnd[2]], Bk); wid("W11", 934, 870, Bk)
# W12 siren - -> ground
line([sir["− (black)"], (1060, 510), (1060, 975), (880, 975), gnd[3]], Bk); wid("W12", 1064, 600, Bk)
# W13 LED - -> ground
line([led["−"], (560, 620), (560, 960), (640, 960), gnd[0]], Bk); wid("W13", 410, 632, Bk)
# W14 S2 lamp -> ground
line([s2["Lamp"], (1085, 727), (1085, 990), (960, 990), gnd[4]], Bk); wid("W14", 1089, 860, Bk)

xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="relay-harness" name="Relay Panel Wiring">\n'
       '    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" '
       'fold="1" page="1" pageScale="1" pageWidth="1530" pageHeight="1140" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
