"""Panel wiring (harness) diagram for either control box.

Usage: python make_harness_diagram.py primary|alternate <out.drawio>
Wires W1 to W20 are the same on both boxes, except that W5 and W15 go to the power light on the primary box and to the
temperature meter on the alternate one. W21 to W28 are only on the alternate box.
Relay socket terminals follow Omron's PYFZ-08 top view (same numbers as the
MY2 relay pins): 4 1 / 8 5 / 12 9 / 14 13. MY2N-D2 coil: 14 = +, 13 = -.
Meter terminals follow the Auber SYL-1612B manual (version 2.9), 12 V model.
"""
import html
import sys

box_name, out = sys.argv[1:3]
ALT = {"primary": False, "alternate": True}[box_name]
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
WIRE = {"red": "#D32F2F", "black": "#212121", "orange": "#F57C00", "blue": "#1565C0", "purple": "#7B1FA2"}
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


def caption(title, sub, x, y, w, h=50):
    """Text at a fixed place in a part whose own title would run into its terminal names."""
    v(f"<b>{title}</b><br><font style=\"font-size:11px\">{sub}</font>", txt("center", 12), x, y, w, h)


def wid(text, x, y, color, align="left"):
    v(f"<b>{text}</b>", txt(align, 10, color), x if align == "left" else x - 40, y - 8, 40, 16)


# ---- Frame, title and legend ----------------------------------------------------------
v(f"<b>Stuck Sparge Detector: {box_name} control box panel wiring</b>", txt("left", 20), 180, 30, 1000, 36)
v("<b>Control box (plastic enclosure)</b>",
  "rounded=1;arcSize=2;fillColor=#FAFAFA;strokeColor=#666666;strokeWidth=2;verticalAlign=top;align=left;"
  "spacingLeft=12;spacingTop=4;fontSize=13;fontColor=#444444;html=1;whiteSpace=wrap;", 180, 90, 1330, 1225)
LX, LY = 1170, 110
v("", "rounded=0;fillColor=#FFFFFF;strokeColor=#999999;html=1;", LX, LY, 320, 277)
v("<b>Legend</b>", txt("left", 13), LX + 12, LY + 6, 200, 22)
for i, (c, t) in enumerate([("red", "Red: +12 V"), ("orange", "Orange: switched by S2, S3, K1 or the meter" if ALT else "Orange: switched by S2 or K1"),
                            ("blue", "Blue: float loop to the relay coil"), ("black", "Black: ground")]
                           + ([("purple", "Purple: PT100 temperature probe")] if ALT else [])):
    y = LY + 38 + i * 22
    cells.append(f'<mxCell id="lg{i}" value="" style="line;strokeWidth=4;strokeColor={WIRE[c]};html=1;" vertex="1" '
                 f'parent="1"><mxGeometry x="{LX + 12}" y="{y}" width="36" height="10" as="geometry" /></mxCell>')
    v(t, txt("left", 11), LX + 56, y - 6, 260, 22)
v(("<b>W1–W28</b>: wire numbers in the wire lists<br>(HARDWARE.md, ALTERNATE.md). 22 AWG.<br>" if ALT
   else "<b>W1–W20</b>: wire numbers in the wire list<br>(HARDWARE.md). All wires 22 AWG.<br>")
  + "Colours are a suggestion; label both ends.<br>Wires cross without connecting (arcs).<br>"
  "Shown: Omron MY2N-D2 relay in a PYFZ-08<br>or PYF08A socket, socket top view.<br>"
  + ("S2 and S3: terminal" if ALT else "S2: terminal") + " names vary by maker,<br>so check yours.",
  txt("left", 11, valign="top"), LX + 12, LY + 150, 300, 122)

# ---- Top row: power connector, D1, S1, +12 V junction ---------------------------------------------------
pwr = part("Power connector", "3-pin waterproof, on a cable", 230, 150, 170, 80, [("Pin 2  −", 287), ("Pin 1  +", 343)], "bottom")
d1 = part("D1 1N5819", "Joined to W1 and W2 with<br>2-way lever connectors", 430, 150, 180, 80,
          [("Anode", 470), ("Stripe", 570)], "bottom", colors=("#E8F5E9", "#2E7D32"))
s1 = part("S1 power switch", "SPST rocker, no lamp", 640, 150, 190, 80, [("Supply", 690), ("Load", 780)], "bottom")
if ALT:
    tcon = part("", "", 230, 335, 112, 150, [("Pin 1", 400), ("Pin 2", 430), ("Pin 3", 460)], "right", valign="top")
    met = part("", "", 392, 335, 138, 190, [("1  +", 410), ("2  −", 440), ("4", 470), ("5", 500)], "right", valign="top")
    caption("Temperature<br>connector", "on a cable", 230, 337, 112)
    caption("Temperature meter", "Auber SYL-1612B,<br>12 V model", 392, 337, 138)
    for name, y in (("6", 400), ("7", 430), ("8", 460)):
        term(392, y)
        v(name, txt("left", 10, LBL), 402, y - 8, 30, 16)
        met[name] = (392, y)
    v("<b>PT100 probe</b><br><font style=\"font-size:11px\">3-wire. Pins 1 and 2:<br>the matching pair</font>", box(*EXT), 20, 370, 140, 80)
    line([(160, 410), (230, 410)], "#444444", 2)
else:
    met = part("LED1 power light", "Red, 12 V panel LED,<br>resistor built in", 342, 380, 188, 90, [("+", 410), ("−", 440)], "right")
    met = {"1  +": met["+"], "2  −": met["−"]}
v("<b>12 VDC adapter</b><br><font style=\"font-size:11px\">Matching connector<br>on its cord</font>", box(*EXT), 20, 155, 140, 70)
line([(160, 190), (230, 190)], "#444444", 2)
v("<b>+12 V junction</b><br><font style=\"font-size:11px\">5-way lever connector</font>",
  box(*BUS, "top", extra="spacingTop=4;"), 860, 140, 240, 70)
bus12 = {}
for i, x in enumerate([890, 935, 980, 1025, 1070]):
    term(x, 210)
    bus12[i] = (x, 210)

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
v("Coil polarity matters: 14 = +, 13 = −.<br>D2 (1N4001, stripe to 14) only if<br>the relay has no built-in diode.",
  txt("center", 10, "#B71C1C"), SX0 + 5, 866, SX1 - SX0 - 10, 48)

# ---- Left: sensor connector, float probe ------------------------------------------------------------
sen = part("Sensor connector", "2-pin waterproof,<br>on a cable", 230, 750, 170, 120, [("Pin 1", 790), ("Pin 2", 830)], "right")
v("<b>Float probe</b><br><font style=\"font-size:11px\">Omega LVN-40,<br>optional 10 kΩ in plug</font>",
  box(*EXT), 20, 770, 140, 80)
line([(160, 810), (230, 810)], "#444444", 2)

# ---- Right: siren and S2; left: S3; D4 ----------------------------------------------------------------------------
sir = part("Siren", "12 VDC piezo", 1110, 450, 170, 90, [("+ (red)", 480), ("− (black)", 510)], "left")
s2 = part("S2 FLOAT ALARM switch", "SPST toggle, red lamp", 1110, 646, 170, 120,
          [("Supply", 673), ("Load", 700), ("Lamp", 740)], "left")
if ALT:
    s3 = part("S3 TEMP ALARM switch", "SPST toggle, red lamp", 230, 570, 170, 125,
              [("Load", 600), ("Supply", 636), ("Lamp", 672)], "right")
    v("<b>D4</b><br><font style=\"font-size:11px\">1N5819</font>", box("#E8F5E9", "#2E7D32"), 912, 362, 96, 76)
    for name, y, dy in (("anode", 362, 8), ("stripe", 438, -20)):
        term(960, y)
        v(name, txt("center", 10, LBL), 930, y + dy, 60, 12)

# ---- Splash delay ------------------------------------------------------------------------------------
v("Splash delay", "rounded=1;arcSize=4;fillColor=#F3E5F5;strokeColor=#7B1FA2;dashed=1;verticalAlign=bottom;align=left;"
  "spacingLeft=10;fontSize=12;fontStyle=1;fontColor=#7B1FA2;html=1;", 228, 960, 802, 172)
DLY = ("#FFFFFF", "#7B1FA2")
ca = part("", "", 245, 975, 125, 105, [("W10", 280), ("W16", 335)], "top", colors=BUS)
r1 = part("", "", 412, 975, 134, 105, [], "top", colors=DLY)
c1 = part("", "", 690, 975, 130, 105, [], "top", colors=DLY)
cb = part("", "", 875, 975, 125, 105, [("W11", 930)], "top", colors=BUS)
caption("Connector A", "3-way lever", 245, 1004, 125, 36)
caption("R1 and D3", "side by side:<br>100 Ω 3 W, 1N5819", 412, 984, 134)
caption("C1 capacitor", "4700 µF, 25 V", 690, 992, 130, 36)
caption("Connector B", "3-way lever", 875, 1004, 125, 36)
DY = 1058
D = {}
for key, x, label, side in (("A", 370, "", 0), ("R stripe", 412, "stripe", 1), ("R other", 546, "other end", -1),
                            ("C +", 690, "<b>+</b>", 1), ("C −", 820, "<b>−</b>", -1), ("B", 875, "", 0)):
    term(x, DY)
    D[key] = (x, DY)
    if side:
        v(label, txt("left" if side > 0 else "right", 10, LBL), x + 10 if side > 0 else x - 70, DY - 8, 60, 16)
term(930, 1080)
D["B out"] = (930, 1080)

# ---- Ground junction ----------------------------------------------------------------------------------
v("<b>Ground junction</b><br><font style=\"font-size:11px\">5-way lever connector</font>",
  box(*BUS, "bottom", extra="spacingBottom=4;"), 600, 1215, 400, 70)
gnd = {}
for i, x in enumerate([640, 720, 800, 880, 960]):
    term(x, 1215)
    gnd[i] = (x, 1215)

# ---- Wires ----------------------------------------------------------------------------------------------
R, O, B, Bk = WIRE["red"], WIRE["orange"], WIRE["blue"], WIRE["black"]
# W1 power connector pin 1 -> D1 anode
line([pwr["Pin 1  +"], (343, 262), (470, 262), d1["Anode"]], R); wid("W1", 347, 250, R)
# W2 D1 cathode -> S1 supply
line([d1["Stripe"], (570, 262), (690, 262), s1["Supply"]], R); wid("W2", 574, 250, R)
# W3 power connector pin 2 -> ground
line([pwr["Pin 2  −"], (287, 250), (210, 250), (210, 1150), (800, 1150), gnd[2]], Bk); wid("W3", 214, 722, Bk)
# W4 S1 load -> +12 V junction
line([s1["Load"], (780, 252), (890, 252), bus12[0]], R); wid("W4", 845, 243, R)
# W5 power light or meter - -> ground (lane x 570)
line([met["2  −"], (570, 440), (570, 1170), (720, 1170), gnd[1]], Bk); wid("W5", 566, 722, Bk, "right")
# W6 +12 V -> S2 supply
line([bus12[3], (1025, 673), s2["Supply"]], R); wid("W6", 1029, 420, R)
# W7 +12 V -> sensor pin 1 (lane 300)
line([bus12[1], (935, 300), (600, 300), (600, 790), sen["Pin 1"]], R); wid("W7", 604, 722, R)
# W8 S2 load -> COM 1
line([s2["Load"], K["9"]], O); wid("W8", 1040, 690, O)
# W9 NC 1 -> siren +
line([K["1"], sir["+ (red)"]], O); wid("W9", 1050, 470, O)
# W10 sensor pin 2 -> connector A; W16 A -> coil +; W17 A -> R1 and D3; W18 -> C1 +
line([sen["Pin 2"], (425, 830), (425, 905), (280, 905), ca["W10"]], B); wid("W10", 430, 865, B)
line([ca["W16"], (335, 940), (660, 940), (660, 810), K["14"]], B); wid("W16", 450, 930, B)
line([D["A"], D["R stripe"]], B); wid("W17", 378, 1046, B)
line([D["R other"], D["C +"]], B); wid("W18", 600, 1046, B)
# W11 coil - -> connector B; W19 C1 - -> B; W20 B -> ground
line([D["C −"], D["B"]], Bk); wid("W19", 834, 1046, Bk)
line([D["B out"], (930, 1160), (880, 1160), gnd[3]], Bk); wid("W20", 934, 1145, Bk)
line([K["13"], (930, 810), cb["W11"]], Bk); wid("W11", 934, 870, Bk)
# W12 siren - -> ground
line([sir["− (black)"], (1060, 510), (1060, 1180), (960, 1180), gnd[4]], Bk); wid("W12", 1064, 600, Bk)
# W13 ground -> COM 2 (pole 2 switches the ground of S2's lamp)
line([gnd[0], (640, 700), K["12"]], Bk); wid("W13", 644, 745, Bk)
# W14 NO 2 -> S2 lamp
line([K["8"], (680, 590), (680, 925), (1085, 925), (1085, 740), s2["Lamp"]], O); wid("W14", 636, 600, O)
# W15 +12 V junction -> power light or meter +, on the load side of S1
line([bus12[2], (980, 320), (550, 320), (550, 410), met["1  +"]], R); wid("W15", 984, 260, R)
if ALT:
    # W21 +12 V -> S3 supply (lane 585)
    line([bus12[4], (1070, 280), (585, 280), (585, 636), s3["Supply"]], R); wid("W21", 1074, 250, R); wid("W21", 440, 626, R)
    # W25 S3 load -> meter 4; W26 meter 5 -> D4; W27 D4 -> siren +, sharing socket terminal 1 with W9
    line([s3["Load"], (550, 600), (550, 470), met["4"]], O); wid("W25", 440, 590, O)
    line([met["5"], (620, 500), (620, 342), (960, 342), (960, 362)], O); wid("W26", 624, 480, O)
    line([(960, 438), (960, 460), (918, 460), (918, 480), K["1"]], O); wid("W27", 964, 452, O)
    # W28 S3 lamp -> ground at socket terminal 12, shared with W13
    line([s3["Lamp"], (665, 672), (665, 700), K["12"]], Bk); wid("W28", 440, 662, Bk)

    # W22 to W24 PT100: the matching pair to 6 and 7, the single wire to 8
    for w, pin, t in (("W22", "Pin 1", "6"), ("W23", "Pin 2", "7"), ("W24", "Pin 3", "8")):
        line([tcon[pin], met[t]], WIRE["purple"]); wid(w, 353, tcon[pin][1] - 10, WIRE["purple"])

xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="' + box_name + '-harness" name="Panel Wiring">\n'
       '    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" '
       'fold="1" page="1" pageScale="1" pageWidth="1530" pageHeight="1335" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
