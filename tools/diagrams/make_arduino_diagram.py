"""Arduino control box overview (block) diagram.

Usage: python make_arduino_diagram.py <out.drawio>
"""
import sys, html
out = sys.argv[1]
cells = []
def esc(s): return html.escape(s, quote=True)
BOX_W = "rounded=1;arcSize=8;fillColor=#FFFFFF;strokeColor=#444444;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
BOX_Y = "rounded=1;arcSize=8;fillColor=#FFF8E1;strokeColor=#B28704;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
BOX_G = "rounded=1;arcSize=8;fillColor=#E8F5E9;strokeColor=#2E7D32;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
BOX_B = "rounded=1;arcSize=4;fillColor=#E3F2FD;strokeColor=#1565C0;strokeWidth=1.5;fontColor=#111111;fontSize=13;html=1;whiteSpace=wrap;"
GND = "rounded=1;arcSize=30;fillColor=#444444;strokeColor=none;fontColor=#FFFFFF;fontSize=10;fontStyle=1;html=1;whiteSpace=wrap;"
V5 = "rounded=1;arcSize=30;fillColor=#F57C00;strokeColor=none;fontColor=#FFFFFF;fontSize=10;fontStyle=1;html=1;whiteSpace=wrap;"
DOT = "ellipse;fillColor=#D32F2F;strokeColor=none;html=1;whiteSpace=wrap;"
def txt(align, size=12, color="#111111"):
    return f"text;strokeColor=none;fillColor=none;align={align};verticalAlign=middle;fontSize={size};fontColor={color};html=1;whiteSpace=wrap;"
def v(id, value, style, x, y, w, h):
    cells.append(f'<mxCell id="{id}" value="{esc(value)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
def label(title, sub):
    return f"<b>{title}</b><br><font style=\"font-size:11px\">{sub}</font>"
COL = {"red":"#D32F2F","blue":"#1565C0","orange":"#F57C00","grey":"#444444","purple":"#7B1FA2"}
n = [0]
def e(src, tgt, color, value="", exit=None, entry=None, points=()):
    n[0] += 1
    c = COL[color]
    st = f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=none;startArrow=none;jumpStyle=arc;strokeColor={c};strokeWidth=2.5;fontSize=11;fontColor={c};labelBackgroundColor=#FFFFFF;"
    if exit: st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
    if entry: st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
    pts = '<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in points) + "</Array>" if points else ""
    cells.append(f'<mxCell id="w{n[0]}" value="{esc(value)}" style="{st}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')
def tag(id, kind, under, bx, bw, bottom, frac):
    # a GND or +5 V tag hanging below a block at fraction frac of its width
    cx = bx + bw * frac
    v(id, "DC GND" if kind == "gnd" else "+5 V", GND if kind == "gnd" else V5, cx - 32, bottom + 18, 64, 20)
    e(under, id, "grey" if kind == "gnd" else "orange", "", (frac, 1), (.5, 0))

# frame
v("title", "<b>Stuck Sparge Detector: Arduino upgrade overview</b>", txt("left", 20), 200, 15, 900, 36)
v("enclosure", "<b>Control box (plastic enclosure)</b>", "rounded=1;arcSize=2;fillColor=#FAFAFA;strokeColor=#666666;strokeWidth=2;verticalAlign=top;align=left;spacingLeft=12;spacingTop=4;fontSize=13;fontColor=#444444;html=1;whiteSpace=wrap;", 200, 70, 1300, 1325)
v("legend", "", "rounded=0;fillColor=#FFFFFF;strokeColor=#999999;html=1;", 1080, 90, 400, 228)
v("lg_t", "<b>Legend</b>", txt("left", 13), 1092, 96, 200, 24)
for i, (c, t) in enumerate([("red", "+12 VDC"), ("orange", "+5 VDC (regulator, through the back-feed diode)"), ("blue", "Signal, data or switched low side"), ("purple", "USB cable (programming)")]):
    y = 128 + i * 24
    cells.append(f'<mxCell id="lg_l{i}" value="" style="line;strokeWidth=4;strokeColor={COL[c]};html=1;" vertex="1" parent="1"><mxGeometry x="1092" y="{y}" width="40" height="10" as="geometry" /></mxCell>')
    v(f"lg_x{i}", t, txt("left", 12), 1142, y - 7, 330, 24)
v("lg_opt", "", "rounded=1;arcSize=8;fillColor=#FFFFFF;strokeColor=#444444;strokeWidth=1.5;dashed=1;dashPattern=6 4;html=1;", 1092, 223, 40, 16)
v("lg_ox", "Optional: temperature readout", txt("left", 12), 1142, 219, 330, 24)
v("lg_n", "All <b>DC GND</b> tags connect together, and<br>all <b>+5 V</b> tags connect to the Nano's 5V pin.<br>Overview only. Values and pins: see the schematic;<br>panel wiring: see the harness diagram.", txt("left", 12), 1092, 246, 380, 70)

# power entry
v("adapter", label("12 VDC adapter", "UL-listed, 1 A or more<br>2.1 mm plug, center +<br><br>Plugs into an outlet<br>(GFCI recommended)"), BOX_W, 20, 150, 140, 130)
v("jack", label("Power jack", "Panel mount, 2.1 mm"), BOX_W, 270, 190, 120, 50)
v("d1", label("Reverse-polarity diode", "1N5819, stripe toward switch"), BOX_W, 445, 185, 180, 60)
v("s1", label("Power switch", "SPST toggle, lighted red<br>Red LED lead to DC GND"), BOX_Y, 670, 180, 175, 70)
v("g_jack", "DC GND", GND, 298, 268, 64, 20)
v("g_s1", "DC GND", GND, 725, 275, 64, 20)
e("adapter", "jack", "red", "12 VDC plug", (1, .5), (0, .5))
e("jack", "d1", "red", "+ (center)", (1, .5), (0, .5))
e("d1", "s1", "red", "", (1, .5), (0, .5))
e("jack", "g_jack", "grey", "", (.5, 1), (.5, 0))
e("s1", "g_s1", "grey", "", (.5, 1), (.5, 0))

# +12 V bus at y=320
BUS = 320
v("j1", "", DOT, 875, BUS - 5, 10, 10)
v("j2", "", DOT, 1375, 495, 10, 10)
e("s1", "j1", "red", "+12 VDC", (1, .5), (.5, 0), [(880, 215)])
v("j3", "", DOT, 1020, BUS - 5, 10, 10)
v("cin", label("Input capacitor", "47 µF 25 V electrolytic,<br>+ lead to +12 V"), BOX_G, 930, 345, 190, 55)
e("j3", "cin", "red", "", (.5, 1), (.5, 0))
v("g_cin", "DC GND", GND, 1135, 362, 64, 20)
e("cin", "g_cin", "grey", "", (1, .5), (0, .5))

# 5 V regulator above the Nano
v("reg", label("5 V regulator", "Step-down module<br>Pololu D24V5F5, 5 V / 500 mA"), BOX_G, 580, 350, 200, 60)
e("j1", "reg", "red", "+12 VDC", (0, .5), (.5, 0), [(680, BUS)])
v("g_reg", "DC GND", GND, 805, 370, 64, 20)
e("reg", "g_reg", "grey", "", (1, .5), (0, .5))
v("dbf", label("Back-feed diode", "1N5819, stripe toward Nano"), BOX_G, 300, 355, 180, 50)
e("reg", "dbf", "orange", "+5 V", (0, .5), (1, .5))

# Nano
NX, NY, NW, NH = 300, 450, 180, 880
v("nano", label("Arduino Nano", "5 V, ATmega328P<br><br>Powered on its 5V pin;<br>VIN not used"), BOX_B, NX, NY, NW, NH)
e("dbf", "nano", "orange", "", (.5, 1), (.5, 0))
v("p_5v", "<b>5V</b>", txt("center", 12), NX + 70, NY + 4, 60, 18)
v("p_gnd", "<b>GND</b>", txt("center", 12), NX + 70, NY + NH - 22, 60, 18)
v("usb", label("USB port", "Panel mount,<br>Mini-B, covered<br><br>For loading<br>firmware"), BOX_Y, 120, 760, 130, 110)
v("p_usb", "<b>USB</b>", txt("left", 12), NX + 6, 805, 60, 20)
v("g_nano", "DC GND", GND, NX + NW / 2 - 32, NY + NH + 18, 64, 20)
e("nano", "g_nano", "grey", "", (.5, 1), (.5, 0))
rows = {"D5": 500, "D6": 600, "D3": 690, "A0": 810, "D4": 930, "SPI": 1050, "I2C": 1160, "RST": 1270}
pinlab = {"D5": "D5", "D6": "D6", "D3": "D3", "A0": "A0", "D4": "D4", "SPI": "D10–D13", "I2C": "A4, A5", "RST": "RESET"}
def fy(y): return round((y - NY) / NH, 6)
for k, y in rows.items():
    v(f"p_{k}", f"<b>{pinlab[k]}</b>", txt("right", 12), NX + NW - 90, y - 10, 84, 20)

MX, MW = 600, 190      # middle column (circuit blocks)
PX, PW = 900, 200      # panel column
OPT = "dashed=1;dashPattern=6 4;"
def mid(id, t, sub, y, h=60, opt=False):
    v(id, label(t + (" (optional)" if opt else ""), sub), BOX_G + (OPT if opt else ""), MX, y - h / 2, MW, h)
def pan(id, t, sub, y, h=60, opt=False):
    v(id, label(t + (" (optional)" if opt else ""), sub), BOX_Y + (OPT if opt else ""), PX, y - h / 2, PW, h)
v("panel", "<b>Panel-mounted parts</b>", txt("center", 12, "#7A5C00"), PX, 432, PW, 22)

# row D5: ARM switch lamp
y = rows["D5"]
mid("leddrv", "Lamp driver", "Q2 (2N7000)", y)
e("nano", "leddrv", "blue", "Lamp control", (1, fy(y)), (0, .5))
tag("g_led", "gnd", "leddrv", MX, MW, y + 30, .5)
e("j1", "j3", "red", "", (1, .5), (0, .5))
e("j3", "j2", "red", "", (1, .5), (.5, 0), [(1380, BUS)])

# row D6: board buzzer
y = rows["D6"]
v("buzz", label("Buzzer (on the board)", "Q3 (2N7000), 5 V active buzzer,<br>1N5819 clamp. Rapid beeps<br>while the probe is unplugged"),
  BOX_G, MX - 10, y - 26, MW + 20, 62)
e("nano", "buzz", "blue", "Buzzer control", (1, fy(y)), (0, .5))
v("v_buzz", "+5 V", V5, MX + MW + 25, y - 30, 64, 20)
v("g_buzz", "DC GND", GND, MX + MW + 25, y + 10, 64, 20)
e("buzz", "v_buzz", "orange", "", (1, .2), (0, .5))
e("buzz", "g_buzz", "grey", "", (1, .8), (0, .5))

# row D3: alarm via ARM switch
y = rows["D3"]
mid("alarmdrv", "Alarm driver", "Q1 (IRLZ44N)", y)
pan("alarm", "Alarm", "12 VDC piezo siren", y)
v("arm", label("ARM switch", "SPST toggle, lighted red<br>On: alarm enabled. Lamp:<br>steady = probe in, blinks = out"), BOX_Y, 1150, y - 40, 190, 80)
e("leddrv", "arm", "blue", "Lamp (−), to Q2", (1, .5), (.5, 0), [(1245, rows["D5"])])
e("nano", "alarmdrv", "blue", "Alarm control", (1, fy(y)), (0, .5))
e("alarmdrv", "alarm", "blue", "Alarm (−), to GND", (1, .5), (0, .5))
tag("g_al", "gnd", "alarmdrv", MX, MW, y + 30, .5)
e("j2", "arm", "red", "", (.5, 1), (1, .5), [(1380, y)])
e("arm", "alarm", "red", "Alarm (+)", (0, .5), (1, .5))
v("clamp", label("Siren clamp diode", "1N5819 across the siren,<br>stripe toward Alarm (+)"), BOX_G, PX, y - 125, PW, 55)
e("alarm", "clamp", "blue", "−", (.2, 0), (.2, 1))
e("alarm", "clamp", "red", "+", (.8, 0), (.8, 1))

# row A0: float sensor
y = rows["A0"]
mid("sense", "Sensor input", "10 kΩ pull-up to 5 V,<br>100 nF filter", y)
pan("conn", "Float connector", "2-pin waterproof<br>Pin 1: signal, Pin 2: GND", y, 70)
v("probe", label("Float probe", "Omega LVN-40<br>Closed when dry<br>10 kΩ resistor across<br>pins, inside plug"), BOX_W, 1560, y - 55, 170, 110)
e("nano", "sense", "blue", "Sensor reading", (1, fy(y)), (0, .5))
e("sense", "conn", "blue", "Signal to Pin 1", (1, .5), (0, .5))
e("conn", "probe", "blue", "2-wire cable", (1, .5), (0, .5))
tag("v_sense", "5v", "sense", MX, MW, y + 30, .3)
tag("g_sense", "gnd", "sense", MX, MW, y + 30, .7)
tag("g_conn", "gnd", "conn", PX, PW, y + 35, .5)

# row D4: units select button
y = rows["D4"]
pan("btn", "Units select button", "Momentary, normally open<br>Each press: °F ↔ °C", y, opt=True)
e("nano", "btn", "blue", "10 kΩ pull-up to 5 V;<br>press connects D4 to GND", (1, fy(y)), (0, .5))
tag("g_btn", "gnd", "btn", PX, PW, y + 30, .5)

# row SPI: RTD amplifier
y = rows["SPI"]
mid("rtdamp", "RTD amplifier", "Adafruit MAX31865 (PT100)<br>set for 3-wire", y, 70, opt=True)
pan("rtdconn", "RTD connector", "4-pin waterproof<br>(GX12 or M12)", y, opt=True)
v("rtd", label("PT100 probe (optional)", "3-wire RTD<br>316 SS sheath<br>Placed where the<br>brewer chooses"), BOX_W + OPT, 1560, y - 55, 170, 110)
e("nano", "rtdamp", "blue", "SPI (4 wires)", (1, fy(y)), (0, .5))
e("rtdamp", "rtdconn", "blue", "3 RTD wires", (1, .5), (0, .5))
e("rtdconn", "rtd", "blue", "3-wire cable", (1, .5), (0, .5))
tag("v_rtd", "5v", "rtdamp", MX, MW, y + 35, .3)
tag("g_rtd", "gnd", "rtdamp", MX, MW, y + 35, .7)

# row I2C: display
y = rows["I2C"]
pan("disp", "Temperature display", "0.56\" 4-digit 7-segment,<br>HT16K33 I2C backpack", y, opt=True)
e("nano", "disp", "blue", "I2C: SDA, SCL", (1, fy(y)), (0, .5))
v("v_disp", "+5 V", V5, PX + PW + 30, y - 22, 64, 20)
v("g_disp", "DC GND", GND, PX + PW + 30, y + 2, 64, 20)
e("disp", "v_disp", "orange", "", (1, .3), (0, .5))
e("disp", "g_disp", "grey", "", (1, .7), (0, .5))

# row RESET: reset button
y = rows["RST"]
pan("rst", "Reset button", "Momentary, normally open<br>Press: restarts the Nano", y)
e("nano", "rst", "blue", "Press connects RESET to GND", (1, fy(y)), (0, .5))
tag("g_rst", "gnd", "rst", PX, PW, y + 30, .5)

e("usb", "nano", "purple", "", (1, .5), (0, fy(815)))

xml = ('<mxfile host="app.diagrams.net">\n  <diagram id="arduino-box" name="Arduino Upgrade Wiring">\n'
       '    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="0" fold="1" page="1" pageScale="1" pageWidth="1760" pageHeight="1415" background="#FFFFFF" math="0" shadow="0">\n'
       '      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n'
       + "".join("        " + c + "\n" for c in cells) +
       '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(out, "w", encoding="utf-8").write(xml)
