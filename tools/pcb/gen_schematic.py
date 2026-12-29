"""Generate the KiCad 10 project (schematic, symbol and footprint libraries)
for the Stuck Sparge Detector Arduino controller board.

Usage: python gen_schematic.py <scripts_dir> <out_dir>
"""
import json
import math
import os
import sys
import uuid

sys.path.insert(0, sys.argv[1])
from sexp import Sym, dump, find, parse, symbols_in_lib  # noqa: E402

OUT = sys.argv[2]
NAME = "stuck_sparge_controller"
KLIB = os.environ.get("KICAD10_SYMBOL_DIR", "C:/Program Files/KiCad/10.0/share/kicad/symbols").rstrip("/\\") + "/"
LIBNAME = "Stuck_Sparge"
os.makedirs(OUT, exist_ok=True)


def uid():
    return str(uuid.uuid4())


_NS = uuid.UUID("6f1c2b4e-6c1d-4a51-9a53-5b2a7f0d3e10")


def stable_uid(key):
    """Same ID on every run, so the board's links to the symbols survive a redraw."""
    return str(uuid.uuid5(_NS, key))


ROOT_UUID = stable_uid("root")

# --------------------------------------------------------------------------
# Custom symbols
# --------------------------------------------------------------------------
FONT = "(effects (font (size 1.27 1.27)))"
HIDE_FONT = "(hide yes) (effects (font (size 1.27 1.27)))"


def pin(kind, x, y, ang, name, num, length=2.54):
    return (f'(pin {kind} line (at {x} {y} {ang}) (length {length}) '
            f'(name "{name}" {FONT}) (number "{num}" {FONT}))')


def custom_symbol(name, ref, value, fp, desc, rect, pins, extra=""):
    x1, y1, x2, y2 = rect
    return f'''(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)
  (property "Reference" "{ref}" (at {x1} {y1 + 1.27} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))
  (property "Value" "{value}" (at {x1} {y2 - 1.27} 0) (effects (font (size 1.27 1.27)) (justify left top)))
  (property "Footprint" "{fp}" (at 0 0 0) {HIDE_FONT})
  (property "Datasheet" "" (at 0 0 0) {HIDE_FONT})
  (property "Description" "{desc}" (at 0 0 0) {HIDE_FONT})
  (symbol "{name}_0_1"
    (rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.254) (type default)) (fill (type background)))
    {extra}
  )
  (symbol "{name}_1_1"
    {" ".join(pins)}
  )
)'''


MAX_PINS = [("power_in", "Vin"), ("power_in", "GND"), ("power_out", "3Vo"), ("input", "CLK"),
            ("output", "SDO"), ("input", "SDI"), ("input", "CS"), ("output", "RDY")]
max_sym = custom_symbol(
    "Adafruit_MAX31865_Breakout", "A", "Adafruit MAX31865 (3328)",
    f"{LIBNAME}:Adafruit_MAX31865_Breakout",
    "Adafruit PT100 RTD amplifier breakout (product 3328), socketed on a 1x8 female header",
    (-7.62, 11.43, 10.16, -11.43),
    [pin(t, -10.16, 8.89 - 2.54 * i, 0, n, i + 1) for i, (t, n) in enumerate(MAX_PINS)])

pololu_sym = custom_symbol(
    "Pololu_D24V5F5", "U", "Pololu D24V5F5",
    f"{LIBNAME}:Pololu_D24V5Fx",
    "Pololu 5 V 500 mA step-down regulator module, socketed on a 1x4 female header",
    (-7.62, 5.08, 7.62, -5.08),
    [pin("input", -10.16, -2.54, 0, "~{SHDN}", 1), pin("power_in", -10.16, 2.54, 0, "VIN", 2),
     pin("power_in", 0, -7.62, 90, "GND", 3), pin("power_out", 10.16, 2.54, 180, "VOUT", 4)])

lib_text = f'''(kicad_symbol_lib (version 20241209) (generator "stuck_sparge_gen") (generator_version "10.0")
{max_sym}
{pololu_sym}
)'''
lib_tree = parse(lib_text)[0]
with open(os.path.join(OUT, f"{LIBNAME}.kicad_sym"), "w", encoding="utf-8") as f:
    f.write(dump(lib_tree) + "\n")
custom = {e[1]: e for e in find(lib_tree, "symbol")}

# --------------------------------------------------------------------------
# Custom footprints
# --------------------------------------------------------------------------
PRETTY = os.path.join(OUT, f"{LIBNAME}.pretty")
os.makedirs(PRETTY, exist_ok=True)


def fp_text(kind, text, x, y, layer, size=1.0, rot=0, hide=False):
    h = " (hide yes)" if hide else ""
    return (f'(property "{kind}" "{text}" (at {x} {y} {rot}) (layer "{layer}"){h} '
            f'(effects (font (size {size} {size}) (thickness {size * 0.15:.3f}))))')


def silk_text(text, x, y, size=0.8, rot=0, layer="F.SilkS"):
    return (f'(fp_text user "{text}" (at {x} {y} {rot}) (layer "{layer}") '
            f'(effects (font (size {size} {size}) (thickness {size * 0.15:.3f}))))')


def rect(x1, y1, x2, y2, layer, w):
    return (f'(fp_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) '
            f'(fill no) (layer "{layer}"))')


def th_pad(num, x, y, first=False, size=1.7, drill=1.0):
    shape = "rect" if first else "circle"
    return (f'(pad "{num}" thru_hole {shape} (at {x} {y}) (size {size} {size}) (drill {drill}) '
            f'(layers "*.Cu" "*.Mask"))')


def npth(x, y, d):
    return (f'(pad "" np_thru_hole circle (at {x} {y}) (size {d} {d}) (drill {d}) '
            f'(layers "*.Cu" "*.Mask"))')


def write_fp(name, descr, body):
    text = f'''(footprint "{name}" (version 20241229) (generator "stuck_sparge_gen") (layer "F.Cu")
  (descr "{descr}")
  (attr through_hole)
  {body}
)'''
    with open(os.path.join(PRETTY, name + ".kicad_mod"), "w", encoding="utf-8") as f:
        f.write(dump(parse(text)[0]) + "\n")


# Adafruit MAX31865 (product 3328): from Adafruit's Eagle board file.
# Board 25.4 x 27.94 mm; 1x8 header 2.667 mm from one short edge, centred;
# two 2.5 mm mounting holes 2.54 mm in from the far edge's corners.
# Local origin: centre of the header row; the board extends toward -Y.
HY = 2.667
labels = [n for _, n in MAX_PINS]
body = [fp_text("Reference", "REF**", 0, 4.2, "F.SilkS"),
        fp_text("Value", "Adafruit_MAX31865_Breakout", 0, -12, "F.Fab"),
        rect(-12.7, -27.94 + HY, 12.7, HY, "F.SilkS", 0.15),
        rect(-12.95, -28.19 + HY, 12.95, HY + 0.25, "F.CrtYd", 0.05),
        rect(-12.7, -27.94 + HY, 12.7, HY, "F.Fab", 0.1),
        silk_text("MAX31865", 0, -11, 1.2),
        silk_text("RTD terminals on this end", 0, -17.5, 0.8),
        silk_text("M2.5 standoffs", 0, -22.73, 0.8)]
for i, n in enumerate(labels):
    x = -8.89 + 2.54 * i
    body.append(th_pad(i + 1, x, 0, first=(i == 0)))
    body.append(silk_text(n, x, -2.8, 0.8, 90))
body += [npth(-10.16, -(25.4 - HY), 2.7), npth(10.16, -(25.4 - HY), 2.7)]
write_fp("Adafruit_MAX31865_Breakout",
         "Adafruit MAX31865 PT100 breakout (3328) on a 1x8 2.54 mm female header, with two M2.5 standoff holes",
         "\n".join(body))

# Pololu D24V5Fx: 0.4 x 0.5 in board, four pins at 0.1 in along one 0.4 in edge.
# Component-side order: SHDN, VIN, GND, VOUT (per Pololu's labelled photos).
pl = ["SHDN", "VIN", "GND", "VOUT"]
body = [fp_text("Reference", "REF**", 0, 3.2, "F.SilkS"),
        fp_text("Value", "Pololu_D24V5Fx", 0, -6, "F.Fab"),
        rect(-5.08, -11.43, 5.08, 1.27, "F.SilkS", 0.15),
        rect(-5.33, -11.68, 5.33, 1.52, "F.CrtYd", 0.05),
        rect(-5.08, -11.43, 5.08, 1.27, "F.Fab", 0.1),
        silk_text("5V REG", 0, -8.5, 1.0),
        silk_text("parts up", 0, -6.6, 0.8)]
for i, n in enumerate(pl):
    x = -3.81 + 2.54 * i
    body.append(th_pad(i + 1, x, 0, first=(i == 0)))
    body.append(silk_text(n, x, -3.0, 0.8, 90))
write_fp("Pololu_D24V5Fx",
         "Pololu D24V5Fx step-down regulator on a 1x4 2.54 mm female header (SHDN, VIN, GND, VOUT)",
         "\n".join(body))

# --------------------------------------------------------------------------
# Library tables and project file
# --------------------------------------------------------------------------
with open(os.path.join(OUT, "sym-lib-table"), "w") as f:
    f.write(f'(sym_lib_table\n  (version 7)\n  (lib (name "{LIBNAME}")(type "KiCad")'
            f'(uri "${{KIPRJMOD}}/{LIBNAME}.kicad_sym")(options "")(descr "Stuck Sparge Detector parts"))\n)\n')
with open(os.path.join(OUT, "fp-lib-table"), "w") as f:
    f.write(f'(fp_lib_table\n  (version 7)\n  (lib (name "{LIBNAME}")(type "KiCad")'
            f'(uri "${{KIPRJMOD}}/{LIBNAME}.pretty")(options "")(descr "Stuck Sparge Detector parts"))\n)\n')

# --------------------------------------------------------------------------
# Library symbols used by the schematic (flattened, as KiCad caches them)
# --------------------------------------------------------------------------
lib_cache = {}


def flatten(lib, name):
    syms = symbols_in_lib(KLIB + lib + ".kicad_sym")
    s = syms[name]
    ext = find(s, "extends")
    if not ext:
        return s
    parent = flatten(lib, ext[0][1])
    pname = parent[1]
    out = [Sym("symbol"), name]
    child_props = {p[1]: p for p in find(s, "property")}
    for e in parent[2:]:
        if isinstance(e, list) and e[0] == "property":
            out.append(child_props.pop(e[1], e))
        elif isinstance(e, list) and e[0] == "symbol":
            sub = [Sym("symbol"), e[1].replace(pname, name, 1)] + e[2:]
            out.append(sub)
        else:
            out.append(e)
    out[2:2] = []
    for p in child_props.values():
        out.append(p)
    return out


def lib_symbol(lib_id):
    if lib_id in lib_cache:
        return lib_cache[lib_id]
    lib, name = lib_id.split(":")
    s = custom[name] if lib == LIBNAME else flatten(lib, name)
    s = [Sym("symbol"), lib_id] + s[2:]
    lib_cache[lib_id] = s
    return s


def sym_pins(s):
    """{number: (x, y, angle)} in library coordinates (Y up)."""
    out = {}

    def walk(n):
        for e in n:
            if isinstance(e, list):
                if e and e[0] == "pin":
                    at = find(e, "at")[0]
                    out[find(e, "number")[0][1]] = (float(at[1]), float(at[2]), float(at[3]))
                else:
                    walk(e)
    walk(s)
    return out


# --------------------------------------------------------------------------
# Schematic content
# --------------------------------------------------------------------------
items = []           # top-level schematic items (as text)
instances = []       # symbol instance texts
pwr_count = [0]
conn_pts = []        # every pin and wire end, for junction dots
placed = {}          # ref -> {pin: (x, y)}

POWER = {"GND": "power:GND", "+5V": "power:+5V", "+12V": "power:+12V"}


def props_text(ref, value, fp, x, y, desc="", ref_at=None, val_at=None, hide_ref=False, hide_val=False,
               val_rot=0, val_just="left", ref_just="left", ref_rot=0):
    ra = ref_at or (x + 2.54, y - 1.27)
    va = val_at or (x + 2.54, y + 1.27)
    hr = "(hide yes) " if hide_ref else ""
    hv = "(hide yes) " if hide_val else ""
    return (f'(property "Reference" "{ref}" (at {ra[0]:.2f} {ra[1]:.2f} {ref_rot}) {hr}(effects (font (size 1.27 1.27)){" (justify " + ref_just + ")" if ref_just else ""}))'
            f'(property "Value" "{value}" (at {va[0]:.2f} {va[1]:.2f} {val_rot}) {hv}(effects (font (size 1.27 1.27)){" (justify " + val_just + ")" if val_just else ""}))'
            f'(property "Footprint" "{fp}" (at {x} {y} 0) (hide yes) (effects (font (size 1.27 1.27))))'
            f'(property "Datasheet" "" (at {x} {y} 0) (hide yes) (effects (font (size 1.27 1.27))))'
            f'(property "Description" "{desc}" (at {x} {y} 0) (hide yes) (effects (font (size 1.27 1.27))))')


def place_symbol(lib_id, ref, value, fp, x, y, rot=0, desc="", in_bom=True, on_board=True, mirror=False, **kw):
    s = lib_symbol(lib_id)
    pins = sym_pins(s)
    ca, sa = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
    absp = {}
    for n, (px, py, _a) in pins.items():
        if mirror:
            px = -px
        qx, qy = px * ca - py * sa, px * sa + py * ca
        absp[n] = (round(x + qx, 2), round(y - qy, 2))
        conn_pts.append(absp[n])
    placed[ref] = absp
    pin_txt = " ".join(f'(pin "{n}" (uuid "{stable_uid(ref + "/" + n)}"))' for n in pins)
    mir = " (mirror y)" if mirror else ""
    txt = (f'(symbol (lib_id "{lib_id}") (at {x} {y} {rot}){mir} (unit 1) (exclude_from_sim no) '
           f'(in_bom {"yes" if in_bom else "no"}) (on_board {"yes" if on_board else "no"}) (dnp no) (uuid "{stable_uid(ref)}") '
           + props_text(ref, value, fp, x, y, desc, **kw) + " " + pin_txt +
           f' (instances (project "{NAME}" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1)))))')
    items.append(txt)
    return pins


def wire(x1, y1, x2, y2):
    conn_pts.extend([(round(x1, 2), round(y1, 2)), (round(x2, 2), round(y2, 2))])
    items.append(f'(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) '
                 f'(stroke (width 0) (type default)) (uuid "{uid()}"))')


def label(name, x, y, d):
    ang, just = {"L": (180, "right"), "R": (0, "left"), "U": (90, "left"), "D": (270, "right")}[d]
    items.append(f'(label "{name}" (at {x:.2f} {y:.2f} {ang}) '
                 f'(effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{uid()}"))')


def power(net, x, y, d, hide_val=False):
    """Power symbol at (x, y), pointing away from the pin in direction d."""
    pwr_count[0] += 1
    ref = f"#PWR{pwr_count[0]:02d}"
    if net == "GND":
        rot = {"D": 0, "U": 180, "L": 270, "R": 90}[d]
    else:
        rot = {"U": 0, "D": 180, "L": 90, "R": 270}[d]
    off = {"D": (0, 5.08), "U": (0, -4.45), "L": (-5.6, 0), "R": (5.6, 0)}[d]
    just = {"L": "right", "R": "left"}.get(d, "")
    if rot == 90 and just:  # KiCad mirrors the justification of a field on a 90-degree symbol
        just = {"left": "right", "right": "left"}[just]
    va = (x + off[0], y + off[1])
    place_symbol(POWER[net], ref, net, "", x, y, rot, in_bom=False, on_board=False,
                 hide_ref=True, hide_val=hide_val, ref_at=(x, y), val_at=va, val_rot=(FIELD_ROT if d in "LR" else 0),
                 val_just=just, desc=f"Power symbol creates a global label with name \\\"{net}\\\"")


def no_connect(x, y):
    items.append(f'(no_connect (at {x:.2f} {y:.2f}) (uuid "{uid()}"))')


def text(t, x, y, size=1.27, bold=False, centered=False):
    b = " (bold yes)" if bold else ""
    j = "" if centered else " (justify left bottom)"
    items.append(f'(text "{t}" (exclude_from_sim no) (at {x} {y} 0) '
                 f'(effects (font (size {size} {size}){b}){j}) (uuid "{uid()}"))')


STUB = 2.54
FIELD_ROT = 90


def part(lib_id, ref, value, fp, x, y, nets, desc="", hide_power=(), **kw):
    """Place a symbol and give every pin a short wire ending in a label,
    a power symbol, or a no-connect flag. nets: {pin_number: net or None}."""
    pins = place_symbol(lib_id, ref, value, fp, x, y, 0, desc, **kw)
    for num, (px, py, ang) in pins.items():
        sx, sy = x + px, y - py                      # pin connection point
        d = {0: "L", 180: "R", 90: "D", 270: "U"}[int(ang) % 360]
        net = nets.get(num)
        if net is None:
            no_connect(sx, sy)
            continue
        dx, dy = {"L": (-1, 0), "R": (1, 0), "U": (0, -1), "D": (0, 1)}[d]
        length = 7.62 if (net in POWER and d in "LR") else STUB
        ex, ey = sx + dx * length, sy + dy * length
        wire(sx, sy, ex, ey)
        if net in POWER:
            power(net, ex, ey, d, hide_val=num in hide_power)
        else:
            label(net, ex, ey, d)


FP_SCREW = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
FP_SCREW3 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"
FP_JST2 = "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical"
FP_JST4 = "Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical"
FP_DIODE = "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal"
FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
FP_JUMPER = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
FP_CP = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
FP_C = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"

# ---- Readable layout: circuits drawn with wires, labels only to the Nano ---
# Every net keeps its earlier name, so the routed board still matches.


def put(lib_id, ref, value, fp, x, y, rot=0, mirror=False, desc="", **kw):
    """Place a symbol; return {pin number: (x, y)} in sheet coordinates."""
    place_symbol(lib_id, ref, value, fp, x, y, rot, desc, mirror=mirror, **kw)
    return placed[ref]


def path(*pts):
    for a, b in zip(pts, pts[1:]):
        wire(a[0], a[1], b[0], b[1])


def gnd(p, d="D"):
    power("GND", p[0], p[1], d)


def rail(net, p, d="U"):
    power(net, p[0], p[1], d)


def two_pin_h(x, y, rot):
    """Centred fields above and below a horizontal two-pin part at (x, y).
    KiCad adds the symbol's rotation to a field's angle."""
    a = (360 - rot) % 360 if rot in (90, 270) else 0
    return dict(ref_at=(x, y - 2.54), val_at=(x, y + 3.18), ref_just="", val_just="",
                ref_rot=a, val_rot=a)


def conn_left(x, y, n):
    """Fields left of a mirrored connector whose first pin is at height y."""
    # Mirroring flips the justification, so "left" draws leftward from the anchor.
    return dict(ref_at=(x - 2.54, y), val_at=(x - 2.54, y + 2.54 * max(n - 1, 1)),
                ref_just="left", val_just="left")


def conn_right(x, ytop, n):
    return dict(ref_at=(x + 5.08, ytop), val_at=(x + 5.08, ytop + 2.54 * max(n - 1, 1)))


# ---- Power input and 5 V supply ----------------------------------------------
text("POWER INPUT AND 5 V SUPPLY", 25.4, 43.18, 2, True)
J1 = put("Connector_Generic:Conn_01x02", "J1", "DC IN", FP_JST2, 35.56, 55.88, mirror=True,
         desc="JST-XH 2-pin: from the panel DC jack (1 = centre +, 2 = sleeve -)", **conn_left(35.56, 55.88, 2))
J2 = put("Connector:Screw_Terminal_01x03", "J2", "POWER SW", FP_SCREW3, 35.56, 73.66, mirror=True,
         desc="Screw terminal: panel power switch (1 = supply, 2 = load; 3 = GND, spare)",
         **conn_left(35.56, 71.12, 3))
path(J1["2"], (45.72, 58.42)); gnd((45.72, 58.42))
text("12 VDC \\nPower In", 34.036, 51.054, centered=True)
# The diode comes before the switch, so nothing after it sees a reversed adapter.
D1 = put("Diode:1N5819", "D1", "1N5819", FP_DIODE, 60.96, 55.88, 180,
         desc="Reverse-polarity protection", **two_pin_h(60.96, 55.88, 180))
path(J1["1"], D1["2"]); label("DC_IN", 50.8, 55.88, "R")
path(D1["1"], (68.58, 55.88), (68.58, 66.04), (48.26, 66.04), (48.26, 71.12), J2["1"])
label("VSW", 55.88, 66.04, "R")
path(J2["3"], (45.72, 76.2)); gnd((45.72, 76.2))
C1 = put("Device:C_Polarized", "C1", "47uF 25V", FP_CP, 78.74, 77.47,
         desc="12 V input bulk capacitor (Pololu: 33 uF or more for long leads)")
U1 = put("Stuck_Sparge:Pololu_D24V5F5", "U1", "Pololu D24V5F5", f"{LIBNAME}:Pololu_D24V5Fx", 111.76, 76.2,
         ref_at=(104.14, 67.31), val_at=(114.3, 85.09))
path(J2["2"], C1["1"], U1["2"]); rail("+12V", C1["1"]); gnd(C1["2"])
no_connect(*U1["1"]); gnd(U1["3"])
D2 = put("Diode:1N5819", "D2", "1N5819", FP_DIODE, 134.62, 73.66, 180,
         desc="Back-feed protection: stops USB power reaching the regulator output", **two_pin_h(134.62, 73.66, 180))
path(U1["4"], (124.46, 73.66), D2["2"]); label("VREG_5V", 124.46, 73.66, "R")
C2 = put("Device:C_Polarized", "C2", "100uF 16V", FP_CP, 147.32, 77.47, desc="5 V bulk capacitor")
C3 = put("Device:C", "C3", "100nF", FP_C, 162.56, 77.47, desc="5 V decoupling")
path(D2["1"], C2["1"], C3["1"], (172.72, 73.66)); rail("+5V", (172.72, 73.66))
gnd(C2["2"]); gnd(C3["2"])
# Power flags: +12V and GND have no driving power pin on the board.
for i, net in enumerate(["+12V", "GND"]):
    x, y = 187.96 + i * 12.7, 63.5
    place_symbol("power:PWR_FLAG", f"#FLG0{i + 1}", "PWR_FLAG", "", x, y, 0, in_bom=False, on_board=False,
                 hide_ref=True, ref_at=(x, y), val_at=(x - 3.8, y - 5.5))
    wire(x, y, x, y + 2.54)
    power(net, x, y + 2.54, "D")


def driver(q_lib, q_ref, q_val, q_fp, rg, rp, ctl, gate, yg, dx=0.0):
    """Low-side MOSFET driver: ctl label -> gate resistor -> gate, pull-down to GND."""
    label(ctl, 40.64 + dx, yg, "L")
    R_g = put("Device:R", rg, "220", FP_R, 53.34 + dx, yg, 90, desc="Gate resistor",
              **two_pin_h(53.34 + dx, yg, 90))
    R_p = put("Device:R", rp, "10k", FP_R, 60.96 + dx, yg + 7.62, desc="Gate pull-down",
              ref_at=(63.5 + dx, yg + 6.35), val_at=(63.5 + dx, yg + 8.89))
    Q = put(q_lib, q_ref, q_val, q_fp, 71.12 + dx, yg, ref_at=(76.2 + dx, yg - 1.27), val_at=(76.2 + dx, yg + 1.27))
    path((40.64 + dx, yg), R_g["1"])
    path(R_g["2"], (60.96 + dx, yg), Q["1" if q_ref == "Q1" else "2"])
    label(gate, 60.96 + dx, yg, "U")
    path((60.96 + dx, yg), R_p["1"]); gnd(R_p["2"])
    return Q


# ---- Siren driver -----------------------------------------------------------------
text("SIREN DRIVER", 25.4, 93.98, 2, True)
Q1 = driver("Transistor_FET:IRLZ44N", "Q1", "IRLZ44N", "Package_TO_SOT_THT:TO-220-3_Vertical",
            "R2", "R3", "SIREN_CTL", "Q1_GATE", 127.0)
gnd(Q1["3"])
J3 = put("Connector:Screw_Terminal_01x03", "J3", "ARM SW", FP_SCREW3, 111.76, 104.14,
         desc="Screw terminal: lighted panel ARM switch (3 = lamp ground, switched by Q2)", **conn_right(111.76, 101.6, 3))
J4 = put("Connector:Screw_Terminal_01x02", "J4", "SIREN", FP_SCREW, 111.76, 114.3,
         desc="Screw terminal: 12 V siren (1 = +, 2 = -)", **conn_right(111.76, 114.3, 2))
D3 = put("Diode:1N5819", "D3", "1N5819", FP_DIODE, 86.36, 113.03, 270,
         desc="Clamp diode across the siren", ref_at=(81.28, 110.49), val_at=(81.28, 113.03), ref_just="",
         val_just="", ref_rot=90, val_rot=90)
P = (96.52, 109.22)
path(D3["1"], P); path(P, (96.52, 104.14), J3["2"]); path(P, (96.52, 114.3), J4["1"])
label("SIREN_P", 88.9, 109.22, "R")
path(Q1["2"], (73.66, 116.84), D3["2"], J4["2"]); label("SIREN_N", 73.66, 116.84, "R")
path(J3["1"], (101.6, 101.6)); rail("+12V", (101.6, 101.6))
path(J3["3"], (101.6, 106.68)); label("LAMP_N", 101.6, 106.68, "L")
text("Panel ARM switch on J3:\\n1 supply, 2 load (siren +),\\n3 lamp ground (Q2)", 127.0, 101.6)

# ---- ARM switch lamp driver ----------------------------------------------------------
text("ARM LAMP DRIVER", 25.4, 147.32, 2, True)
Q2 = driver("Transistor_FET:2N7000", "Q2", "2N7000", "Package_TO_SOT_THT:TO-92_Inline_Wide",
            "R4", "R5", "LAMP_CTL", "Q2_GATE", 167.64)
gnd(Q2["1"])
path(Q2["3"], (73.66, 157.48)); label("LAMP_N", 73.66, 157.48, "R")
text("Q2 switches the ARM\\nlamp's ground (J3-3).\\nThe lamp lights only\\nwhile ARM is on.", 25.4, 160.02)

# ---- Board buzzer driver ---------------------------------------------------------------
BX = 55.88
text("BUZZER DRIVER", 25.4 + BX + 15.24, 149.86, 2, True)
Q3 = driver("Transistor_FET:2N7000", "Q3", "2N7000", "Package_TO_SOT_THT:TO-92_Inline_Wide",
            "R6", "R7", "BUZZ_CTL", "Q3_GATE", 170.18, dx=BX)
gnd(Q3["1"])
BZ1 = put("Device:Buzzer", "BZ1", "5V active buzzer", "Buzzer_Beeper:Buzzer_12x9.5RM7.6", 132.08, 157.48,
          desc="5 V internally driven (active) buzzer, 12 mm, 7.6 mm pin spacing, 30 mA or less",
          ref_at=(134.62, 156.21), val_at=(134.62, 158.75))
D4 = put("Diode:1N5819", "D4", "1N5819", FP_DIODE, 121.92, 157.48, 270,
         desc="Clamp diode across the buzzer", ref_at=(116.84, 154.94), val_at=(116.84, 157.48), ref_just="",
         val_just="", ref_rot=90, val_rot=90)
path(Q3["3"], (129.54, 162.56), BZ1["2"])
path(D4["2"], (121.92, 162.56), (129.54, 162.56))
path(BZ1["1"], (129.54, 152.4))
path(D4["1"], (121.92, 152.4), (129.54, 152.4)); rail("+5V", (129.54, 152.4))
text("Rapid beeps while the float\\nprobe is unplugged.", 139.7, 165.1)

# ---- Float sensor input ------------------------------------------------------------------
text("FLOAT SENSOR INPUT", 25.4, 190.5, 2, True)
label("FLOAT", 40.64, 205.74, "L")
R1 = put("Device:R", "R1", "10k", FP_R, 60.96, 201.93, desc="EOL pull-up",
         ref_at=(63.5, 200.66), val_at=(63.5, 203.2))
C4 = put("Device:C", "C4", "100nF", FP_C, 73.66, 209.55, desc="60 Hz noise filter")
J6 = put("Connector:Screw_Terminal_01x02", "J6", "FLOAT", FP_SCREW, 111.76, 205.74,
         desc="Screw terminal: float connector (1 = Pin 1 signal, 2 = Pin 2 ground)", **conn_right(111.76, 205.74, 2))
path((40.64, 205.74), R1["2"], C4["1"], J6["1"])
rail("+5V", R1["1"]); gnd(C4["2"])
path(J6["2"], (101.6, 208.28)); gnd((101.6, 208.28))
text("The 10k end-of-line resistor is inside the probe plug:\\nabout 0 V dry, about 2.5 V wet, 5 V unplugged.", 25.4, 223.52)

# ---- Arduino Nano ------------------------------------------------------------------------------
text("ARDUINO NANO  (socketed on two 1x15 female headers)", 157.226, 93.218, 2, True)
A1 = put("MCU_Module:Arduino_Nano_v3.x", "A1", "Arduino Nano", "Module:Arduino_Nano", 193.04, 127.0,
         desc="Arduino Nano (A000005), socketed", ref_at=(208.28, 101.6), val_at=(208.28, 104.14))
for num, net in (("6", "SIREN_CTL"), ("7", "UNITS_SEL"), ("8", "LAMP_CTL"), ("9", "BUZZ_CTL"),
                 ("13", "RTD_CS"), ("14", "MOSI"), ("15", "MISO"), ("16", "SCK")):
    x, y = A1[num]
    path((x, y), (x - 2.54, y)); label(net, x - 2.54, y, "L")
for num, net in (("19", "FLOAT"), ("21", "OFFSET_UP"), ("22", "OFFSET_DN"), ("23", "SDA"), ("24", "SCL")):
    x, y = A1[num]
    path((x, y), (x + 2.54, y)); label(net, x + 2.54, y, "R")
for num in ("1", "2", "5", "10", "11", "12", "3", "18", "20", "25", "26", "28", "17", "30"):
    no_connect(*A1[num])
x, y = A1["27"]; path((x, y), (x, y - 2.54)); rail("+5V", (x, y - 2.54))
g1, g2 = A1["4"], A1["29"]
path(g1, (g1[0], g1[1] + 2.54), (g2[0], g2[1] + 2.54), g2)
gnd((g1[0], g1[1] + 2.54))
text("VIN is not used: the Nano runs from +5V on its 5V pin.", 170.942, 163.83)

# ---- Optional temperature readout and display ---------------------------------------
items.append(f'(rectangle (start 254 86.36) (end 400.05 200.66) (stroke (width 0.25) (type dash)) '
             f'(fill (type none)) (uuid "{uid()}"))')
text("TEMPERATURE READOUT (OPTIONAL)", 259.08, 93.98, 2, True)
part("Stuck_Sparge:Adafruit_MAX31865_Breakout", "A2", "Adafruit MAX31865 (3328)",
     f"{LIBNAME}:Adafruit_MAX31865_Breakout", 297.18, 121.92,
     {"1": "+5V", "2": "GND", "3": None, "4": "SCK", "5": "MISO", "6": "MOSI", "7": "RTD_CS", "8": None},
     ref_at=(289.56, 107.95), val_at=(289.56, 135.89))
text("The PT100 wires go to the breakout's own\\nscrew terminals, not to this board.\\nSet its jumpers for 3-wire.", 312.42, 116.84)
part("Connector_Generic:Conn_01x04", "J8", "DISPLAY", FP_JST4, 297.18, 157.48,
     {"1": "+5V", "2": "GND", "3": "SDA", "4": "SCL"},
     "JST-XH 4-pin: HT16K33 7-segment backpack (1 = +, 2 = -, 3 = D/SDA, 4 = C/SCL)",
     ref_at=(299.72, 154.94), val_at=(299.72, 165.1))
text("HT16K33 backpack: + - D C", 312.42, 160.02)
part("Connector_Generic:Conn_01x02", "JP1", "UNITS", FP_JUMPER, 284.48, 182.88,
     {"1": "UNITS_SEL", "2": "GND"}, "Units jumper, 2-pin header and jumper cap: open = degF, fitted = degC",
     ref_at=(287.02, 182.88), val_at=(287.02, 185.42))
text("Units jumper: open = °F, fitted = °C.\\nRead at power-up, with the Nano's own pull-up.", 259.08, 194.31)
for i, (ref, net) in enumerate((("R9", "OFFSET_UP"), ("R10", "OFFSET_DN"))):
    x = 327.66 + 17.78 * i
    part("Device:R", ref, "10k", FP_R, x, 179.07, {"1": "+5V", "2": net},
         "Offset rocker pull-up (backs up the Nano's internal pull-up)", ref_at=(x + 2.54, 177.8), val_at=(x + 2.54, 180.34))
part("Connector:Screw_Terminal_01x03", "J9", "OFFSET", FP_SCREW3, 375.92, 182.88,
     {"1": "OFFSET_UP", "2": "OFFSET_DN", "3": "GND"},
     "Screw terminal: momentary offset rocker (1 = up, 2 = down, 3 = common)",
     ref_at=(378.46, 180.34), val_at=(378.46, 185.42))

# ---- Mounting holes -------------------------------------------------------------------------------
text("MOUNTING", 259.08, 218.44, 2, True)
for i in range(4):
    x = 264.16 + i * 12.7
    place_symbol("Mechanical:MountingHole", f"H{i + 1}", "M3", "MountingHole:MountingHole_3.2mm_M3",
                 x, 228.6, 0, "M3 mounting hole", in_bom=False, ref_at=(x - 2.54, 224.79), val_at=(x - 2.54, 233.68))

# ---- Junction dots wherever three or more connections meet ---------------------------
from collections import Counter  # noqa: E402
_count = Counter(conn_pts)
for (jx, jy), k in sorted(_count.items()):
    if k >= 3:
        items.append(f'(junction (at {jx:.2f} {jy:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')

# ---- Assemble the schematic file ---------------------------------------------------
lib_syms = "\n".join(dump(s) for s in lib_cache.values())
sch = f'''(kicad_sch (version 20250610) (generator "eeschema") (generator_version "10.0")
(uuid "{ROOT_UUID}")
(paper "A3")
(title_block (title "Stuck Sparge Detector - Arduino Controller Board") (date "2026-12-29") (rev "4")
  (comment 1 "Hardware: HW/ARDUINO_UPGRADE.md. Firmware: src/.")
  (comment 2 "Panel parts connect to J1-J4, J6, J8 and J9. Modules plug into female headers."))
(lib_symbols
{lib_syms}
)
{chr(10).join(items)}
(sheet_instances (path "/" (page "1")))
(embedded_fonts no)
)'''
tree = parse(sch)[0]
with open(os.path.join(OUT, NAME + ".kicad_sch"), "w", encoding="utf-8") as f:
    f.write(dump(tree) + "\n")

# Minimal project file; net classes give power nets wider tracks.
POWER_NETS = ["DC_IN", "VSW", "+12V", "SIREN_P", "SIREN_N", "LAMP_N", "GND", "VREG_5V", "+5V"]
pro = {
    "meta": {"filename": NAME + ".kicad_pro", "version": 3},
    "net_settings": {
        "classes": [
            {"name": "Default", "clearance": 0.25, "track_width": 0.4, "via_diameter": 0.8,
             "via_drill": 0.4, "priority": 2147483647, "schematic_color": "rgba(0, 0, 0, 0.000)",
             "pcb_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6, "bus_width": 12, "line_style": 0,
             "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2,
             "microvia_diameter": 0.3, "microvia_drill": 0.1},
            {"name": "Power", "clearance": 0.3, "track_width": 1.0, "via_diameter": 1.2,
             "via_drill": 0.6, "priority": 0, "schematic_color": "rgba(0, 0, 0, 0.000)",
             "pcb_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6, "bus_width": 12, "line_style": 0,
             "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2,
             "microvia_diameter": 0.3, "microvia_drill": 0.1},
        ],
        "meta": {"version": 4},
        "net_colors": None,
        "netclass_assignments": None,
        "netclass_patterns": [{"netclass": "Power", "pattern": p if p in ("+12V", "+5V", "GND") else "/" + p}
                              for p in POWER_NETS],
    },
}
with open(os.path.join(OUT, NAME + ".kicad_pro"), "w") as f:
    json.dump(pro, f, indent=2)
print("wrote", OUT)
