"""Control box wiring (block) diagram, for either box.

Usage: python make_wiring_diagram.py primary|alternate <out.drawio>
"""
import sys, html
box, out = sys.argv[1:3]
ALT = {"primary": False, "alternate": True}[box]
cells = []
def esc(s): return html.escape(s, quote=True)
BOX_W = "rounded=1;arcSize=8;fillColor=#FFFFFF;strokeColor=#444444;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
BOX_Y = "rounded=1;arcSize=8;fillColor=#FFF8E1;strokeColor=#B28704;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
BOX_G = "rounded=1;arcSize=8;fillColor=#E8F5E9;strokeColor=#2E7D32;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
BOX_B = "rounded=1;arcSize=6;fillColor=#E3F2FD;strokeColor=#1565C0;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
GND = "rounded=1;arcSize=30;fillColor=#444444;strokeColor=none;fontColor=#FFFFFF;fontSize=10;fontStyle=1;html=1;whiteSpace=wrap;"
DOT = "ellipse;fillColor=#D32F2F;strokeColor=none;html=1;whiteSpace=wrap;"
DOTB = "ellipse;fillColor=#1565C0;strokeColor=none;html=1;whiteSpace=wrap;"
def txt(align, size=12, color="#111111"):
    return f"text;strokeColor=none;fillColor=none;align={align};verticalAlign=middle;fontSize={size};fontColor={color};html=1;whiteSpace=wrap;"
def v(id, value, style, x, y, w, h):
    cells.append(f'<mxCell id="{id}" value="{esc(value)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
def label(title, sub):
    return f"<b>{title}</b><br><font style=\"font-size:11px\">{sub}</font>"
COL = {"red":"#D32F2F","blue":"#1565C0","orange":"#F57C00","grey":"#444444","purple":"#7B1FA2"}
def e(id, src, tgt, color, value="", exit=None, entry=None, points=()):
    c = COL[color]
    st = f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=none;startArrow=none;jumpStyle=arc;strokeColor={c};strokeWidth=2.5;fontSize=11;fontColor={c};labelBackgroundColor=#FFFFFF;"
    if exit: st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
    if entry: st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
    pts = ""
    if points:
        pts = '<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in points) + "</Array>"
    cells.append(f'<mxCell id="{id}" value="{esc(value)}" style="{st}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')

# frame
v("title", f"<b>Stuck Sparge Detector: {box} control box wiring</b>", txt("left", 20), 200, 15, 900, 36)
v("enclosure", "<b>Control box (plastic enclosure)</b>", "rounded=1;arcSize=2;fillColor=#FAFAFA;strokeColor=#666666;strokeWidth=2;verticalAlign=top;align=left;spacingLeft=12;spacingTop=4;fontSize=13;fontColor=#444444;html=1;whiteSpace=wrap;", 200, 70, 1200, 945)
# legend
v("legend", "", "rounded=0;fillColor=#FFFFFF;strokeColor=#999999;html=1;", 1010, 90, 370, 222)
v("lg_t", "<b>Legend</b>", txt("left", 13), 1022, 96, 200, 24)
for i, (c, t) in enumerate([("red", "+12 VDC"), ("blue", "Float loop: through the float to the relay coil")]
                           + ([("orange", "Alarm: switched by S2, S3, K1 or the meter"), ("purple", "PT100 temperature probe")] if ALT
                              else [("orange", "Alarm: switched by S2 or K1"), ("grey", "Ground")])):
    y = 128 + i * 24
    cells.append(f'<mxCell id="lg_l{i}" value="" style="line;strokeWidth=4;strokeColor={COL[c]};html=1;" vertex="1" parent="1"><mxGeometry x="1022" y="{y}" width="40" height="10" as="geometry" /></mxCell>')
    v(f"lg_x{i}", t, txt("left", 12), 1072, y - 7, 300, 24)
v("lg_n", "All <b>DC GND</b> tags connect together.<br>Shown with the float probe dry and S2 on:<br>K1 held in, siren off, S2's lamp lit.<br>Component values: see HARDWARE.md.", txt("left", 12), 1022, 222, 350, 84)

# power entry
v("adapter", label("12 VDC adapter", "UL-listed, 1 A or more<br>Its cord ends in the<br>matching connector<br><br>Plugs into an outlet<br>(GFCI recommended)"), BOX_W, 20, 150, 140, 130)
v("pconn", label("Power connector", "3-pin waterproof,<br>on a cable"), BOX_Y, 265, 183, 130, 64)
v("d1", label("D1 Reverse-polarity diode", "1N5819, stripe toward S1"), BOX_W, 445, 185, 180, 60)
v("s1", label("S1 Power switch", "SPST rocker, no lamp<br>Left rear corner"), BOX_Y, 665, 180, 180, 70)
v("g_pconn", "DC GND", GND, 282, 290, 96, 24)
if ALT:
    v("led1", label("Temperature meter", "Auber SYL-1612B, 12 V<br>PT100, °F or °C<br>Its alarm contact: far right"), BOX_Y, 665, 295, 180, 70)
    v("tconn", label("Temperature connector", "On a cable"), BOX_Y, 250, 375, 165, 50)
    v("pt100", label("PT100 probe", "3-wire. Goes wherever<br>you want to measure"), BOX_W, 20, 365, 140, 70)
    e("w_tcab", "pt100", "tconn", "purple", "", (1, .5), (0, .5))
    e("w_rtd", "tconn", "led1", "purple", "3 wires, to 6, 7 and 8", (1, .5), (.5, 1), [(755, 400)])
else:
    v("led1", label("LED1 Power light", "Red, 12 V, built-in resistor<br>Lit while the power is on"), BOX_Y, 665, 295, 180, 70)
v("g_led", "DC GND", GND, 530, 318, 96, 24)
e("w_ad", "adapter", "pconn", "red", "12 VDC", (1, .5), (0, .5))
e("w_jd", "pconn", "d1", "red", "Pin 1", (1, .5), (0, .5))
e("w_ds", "d1", "s1", "red", "", (1, .5), (0, .5))
e("w_jg", "pconn", "g_pconn", "grey", "Pin 2", (.5, 1), (.5, 0))

# +12 V bus
v("j1", "", DOT, 875, 325, 10, 10)
v("j2", "", DOT, 995, 325, 10, 10)
e("w_s1j1", "s1", "j1", "red", "+12 VDC", (1, .5), (.5, 0), [(880, 215)])
e("w_led", "j1", "led1", "red", "", (0, .5), (1, .5))
e("w_ledg", "led1", "g_led", "grey", "", (0, .5), (1, .5))
e("w_j1j2", "j1", "j2", "red", "", (1, .5), (0, .5))

# relay K1 (x 560-780, y 420-840)
RX, RY, RW, RH = 560, 420, 220, 420
v("k1", label("K1 relay", "12 VDC, double pole<br>Omron MY2N-D2-DC12<br>in PYF08A socket<br><br>Coil about 75 mA"), BOX_B, RX, RY, RW, RH)
def fy(y): return round((y - RY) / RH, 6)
for id, t, y in [("p_com1", "COM 1", 445), ("p_no2", "NO 2", 485), ("p_nc1", "NC 1", 550), ("p_coilp", "Coil +", 730)]:
    v(id, f"<b>{t}</b>", txt("right", 12), RX + RW - 85, y - 10, 78, 20)
for id, t, y in [("p_com2", "COM 2", 485)]:
    v(id, f"<b>{t}</b>", txt("left", 12), RX + 7, y - 10, 78, 20)
v("p_coilm", "<b>Coil −</b>", txt("center", 12), RX + 70, RY + RH - 24, 80, 20)
v("g_k1", "DC GND", GND, 622, 870, 96, 24)
e("w_k1g", "k1", "g_k1", "grey", "", (.5, 1), (.5, 0))

# pole 2: grounds S2's lamp while the relay is held in
v("g_com2", "DC GND", GND, 430, 473, 96, 24)
e("w_com2", "g_com2", "k1", "grey", "", (1, .5), (0, fy(485)))

# pole 1: float alarm switch and siren
v("arm", label("S2 FLOAT ALARM switch", "SPST toggle, red lamp<br>Lit while on, with the<br>probe plugged in and dry"), BOX_Y, 900, 420, 200, 80)
v("siren", label("Siren", "12 VDC alarm"), BOX_Y, 900, 520, 200, 60)
v("g_siren", "DC GND", GND, 952, 610, 96, 24)
e("w_arm", "j2", "arm", "red", "", (.5, 1), (.5, 0))
e("w_com1", "arm", "k1", "orange", "To COM 1", (0, .3125), (1, fy(445)))
e("w_no2", "k1", "arm", "orange", "Lamp (−)", (1, fy(485)), (0, .8125))
e("w_nc1", "k1", "siren", "orange", "Siren (+)", (1, fy(550)), (0, .5))
e("w_sirg", "siren", "g_siren", "grey", "", (.5, 1), (.5, 0))

# float loop
v("conn", label("Sensor connector", "2-pin waterproof, on a cable<br>Pin 1: +12 V, Pin 2: to coil"), BOX_Y, 1130, 690, 200, 80)
v("probe", label("Float probe", "Omega LVN-40<br>Closed when dry<br>Optional 10 kΩ resistor<br>across pins, inside plug"), BOX_W, 1460, 670, 180, 120)
PIN1 = [(1385, 330), (1385, 672), (1230, 672)]
if ALT:
    v("j5", "", DOT, 1205, 325, 10, 10)
    e("w_j2j5", "j2", "j5", "red", "", (1, .5), (0, .5))
e("w_pin1", "j5" if ALT else "j2", "conn", "red", "", (1, .5), (.5, 0), PIN1)
v("t_pin1", "+12 VDC to Pin 1", txt("right", 11, COL["red"]), 1236, 650, 140, 18)

if ALT:      # temperature alarm: S3, the meter's contact and D4, to the same siren
    v("s3", label("S3 TEMP ALARM switch", "SPST toggle, red lamp<br>Lit while on"), BOX_Y, 1120, 354, 180, 66)
    v("g_s3", "DC GND", GND, 1322, 375, 52, 24)
    v("mcon", label("Meter's alarm contact", "Terminals 4 and 5"), BOX_Y, 1120, 440, 180, 50)
    v("d4", label("D4 Blocking diode", "1N5819, stripe<br>toward the siren"), BOX_G, 1140, 514, 140, 72)
    e("w_s3", "j5", "s3", "red", "", (.5, 1), (.5, 0))
    e("w_s3g", "s3", "g_s3", "grey", "", (1, .5), (0, .5))
    e("w_s3m", "s3", "mcon", "orange", "", (.5, 1), (.5, 0))
    e("w_md4", "mcon", "d4", "orange", "", (.5, 1), (.5, 0))
    e("w_d4s", "d4", "siren", "orange", "", (0, .5), (1, .5))
e("w_cable", "conn", "probe", "blue", "2-wire cable", (1, .5), (0, .5))
v("j3", "", DOTB, 935, 725, 10, 10)
e("w_pin2", "conn", "j3", "blue", "Pin 2 (float loop)", (0, .5), (1, .5))
e("w_coil", "j3", "k1", "blue", "", (0, .5), (1, fy(730)))
v("j4", "", DOTB, 835, 725, 10, 10)
v("r1", label("R1 and D3, side by side", "100 Ω 3 W, and 1N5819<br>with its stripe toward Coil +"), BOX_G, 745, 905, 190, 70)
v("c1", label("C1 Splash delay", "4700 µF, 25 V<br>+ toward R1 and D3"), BOX_G, 990, 905, 160, 70)
v("g_c1", "DC GND", GND, 1200, 928, 96, 24)
e("w_r1", "j4", "r1", "blue", "", (.5, 1), (.5, 0))
e("w_c1", "r1", "c1", "blue", "", (1, .5), (0, .5))
e("w_c1g", "c1", "g_c1", "grey", "", (1, .5), (0, .5))
v("d2", label("D2 Flyback diode", "1N4001, stripe to Coil +<br>(omit if built into K1)"), BOX_G, 860, 785, 160, 60)
v("g_d2", "DC GND", GND, 1050, 803, 96, 24)
e("w_d2", "j3", "d2", "blue", "", (.5, 1), (.5, 0))
e("w_d2g", "d2", "g_d2", "grey", "", (1, .5), (0, .5))

xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="' + box + '-box" name="Control Box Wiring">\n'
       '    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" fold="1" page="1" pageScale="1" pageWidth="1660" pageHeight="1035" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
