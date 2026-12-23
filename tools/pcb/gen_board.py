"""Build the controller PCB from the schematic's netlist (KiCad 10 Python).

Usage: python gen_board.py <scripts_dir> <project_dir>
Places every footprint, draws the outline, mounting holes and silkscreen, and
exports a Specctra DSN for Freerouting.
"""
import os
import sys

import pcbnew

sys.path.insert(0, sys.argv[1])
from sexp import find, parse  # noqa: E402

PRJ = sys.argv[2]
NAME = "stuck_sparge_controller"
STD = os.environ.get("KICAD10_FOOTPRINT_DIR", "C:/Program Files/KiCad/10.0/share/kicad/footprints").rstrip("/\\") + "/"
W, H = 100.0, 85.0          # board size, mm
OX, OY = 100.0, 100.0       # board origin on the KiCad page


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))


# ---- Read the netlist exported from the schematic --------------------------
net_root = parse(open(os.path.join(PRJ, "net.net"), encoding="utf-8").read())[0]
comps = {}
for c in find(find(net_root, "components")[0], "comp"):
    ref = find(c, "ref")[0][1]
    comps[ref] = {
        "value": find(c, "value")[0][1],
        "footprint": find(c, "footprint")[0][1],
        "uuid": find(c, "tstamps")[0][1],
        "description": (find(c, "description") or [[None, ""]])[0][1],
    }
pad_nets = {}
for n in find(find(net_root, "nets")[0], "net"):
    name = find(n, "name")[0][1]
    for node in find(n, "node"):
        pad_nets[(find(node, "ref")[0][1], find(node, "pin")[0][1])] = name

# ---- Placement (x, y, rotation in degrees), board coordinates in mm --------
# Screw terminals sit on the bottom edge with their wire entries facing out.
TERM_Y = H - 5.6
PLACE = {
    # power input and 5 V supply (top left)
    "J1": (12.0, 6.0, 0),            # DC IN, JST-XH 2
    "J8": (24.0, 6.0, 0),            # DISPLAY, JST-XH 4
    "D1": (5.0, 14.0, 0),
    "C1": (19.0, 15.0, 0),
    "U1": (10.0, 32.0, 0),           # Pololu socket, module extends toward -Y
    "D2": (25.16, 39.0, 180),
    "C2": (20.0, 48.0, 0),
    "C3": (27.0, 48.0, 0),
    # Arduino Nano: rotated so its USB end faces the top edge
    "A1": (52.0, 44.0, 180),
    # MAX31865 breakout: header column on the left, RTD terminals toward the right edge
    "A2": (72.0, 30.0, 270),
    # siren and ARM lamp drivers (above the terminals)
    "R3": (30.0, 51.0, 0),
    "R2": (30.0, 56.0, 0),
    "Q1": (38.0, 63.0, 0),
    "D3": (25.5, 68.5, 0),
    "R5": (52.0, 51.0, 0),
    "R4": (52.0, 56.0, 0),
    "Q2": (54.0, 63.0, 0),
    # board buzzer and its driver (top right, between the Nano and the corner hole)
    "R6": (55.0, 4.0, 0),
    "R7": (55.0, 8.5, 0),
    "Q3": (57.0, 14.5, 0),
    "D4": (68.0, 4.0, 0),
    "BZ1": (82.2, 10.5, 0),          # pin 1; the 12 mm body is centred 3.8 mm to its right
    # float input
    "R1": (62.0, 68.5, 0),
    "C4": (66.0, 62.0, 0),
    # units select button pull-up
    "R8": (76.0, 66.0, 0),
    # terminals, left to right
    "J2": (10.6, TERM_Y, 0),         # POWER SW, 3-pin (lamp ground)
    "J3": (27.08, TERM_Y, 0),        # ARM SW, 3-pin (lamp ground via Q2)
    "J4": (43.56, TERM_Y, 0),        # SIREN
    "J6": (54.96, TERM_Y, 0),        # FLOAT
    "J7": (66.36, TERM_Y, 0),        # UNITS SELECT BUTTON
    "J9": (77.76, TERM_Y, 0),        # RESET BUTTON
    # M3 mounting holes in the corners
    "H1": (4.0, 4.0, 0),
    "H2": (W - 4.0, 4.0, 0),
    "H3": (4.0, H - 4.0, 0),
    "H4": (W - 4.0, H - 4.0, 0),
}

board = pcbnew.NewBoard(os.path.join(PRJ, NAME + ".kicad_pcb"))
ds = board.GetDesignSettings()
ds.SetCopperLayerCount(2)

nets = {}


def net(name):
    if name not in nets:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni
    return nets[name]


for ref, c in comps.items():
    lib, fpname = c["footprint"].split(":")
    libpath = os.path.join(PRJ, lib + ".pretty") if lib == "Stuck_Sparge" else STD + lib + ".pretty"
    fp = pcbnew.FootprintLoad(libpath, fpname)
    assert fp is not None, (ref, c["footprint"])
    fp.SetFPID(pcbnew.LIB_ID(lib, fpname))
    fp.SetReference(ref)
    fp.SetValue(c["value"])
    fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
    fp.SetLibDescription(c["description"])
    fp.SetField("Description", c["description"])
    x, y, rot = PLACE[ref]
    board.Add(fp)
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(rot)
    if ref.startswith(("J", "H")):
        # Connectors are labelled by name on the silkscreen; keep the
        # reference designator on the assembly (fab) layer only.
        fp.Reference().SetLayer(pcbnew.F_Fab)
        fp.Reference().SetPosition(fp.GetPosition())
    for pad in fp.Pads():
        n = pad_nets.get((ref, pad.GetNumber()))
        if n:
            pad.SetNet(net(n))

# ---- Outline -------------------------------------------------------------------
corners = [(0, 0), (W, 0), (W, H), (0, H)]
for i in range(4):
    seg = pcbnew.PCB_SHAPE(board)
    seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
    seg.SetLayer(pcbnew.Edge_Cuts)
    seg.SetWidth(pcbnew.FromMM(0.1))
    seg.SetStart(P(*corners[i]))
    seg.SetEnd(P(*corners[(i + 1) % 4]))
    board.Add(seg)


# ---- Silkscreen -----------------------------------------------------------------
def silk(text, x, y, size=1.0, rot=0, bold=False, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(layer)
    t.SetPosition(P(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(rot)
    board.Add(t)


# Terminal names above each block, and what goes on each screw.
TERM_LABELS = {
    "J2": ("POWER SW", "IN", "+12V", "GND"),
    "J3": ("ARM SW", "+12V", "SIREN+", "LAMP-"),
    "J4": ("SIREN", "+", "-"),
    "J6": ("FLOAT", "PIN1", "PIN2"),
    "J7": ("UNITS SEL", "D4", "GND"),
    "J9": ("RESET", "RST", "GND"),
}
for ref, (title, *pins) in TERM_LABELS.items():
    x, y, _ = PLACE[ref]
    silk(title, x + 2.54 * (len(pins) - 1), y - 8.2, 0.9, bold=True)
    for i, name in enumerate(pins):
        silk(name, x + 5.08 * i, y - 6.6, 0.8)
x, y, _ = PLACE["J1"]
silk("DC IN", x + 1.25, y + 4.8, 0.9, bold=True)
silk("+  -", x + 1.25, y - 3.9, 0.8)
x, y, _ = PLACE["J8"]
silk("DISPLAY", x + 3.75, y + 4.8, 0.9, bold=True)
silk("+  -  D  C", x + 3.75, y - 3.9, 0.8)
silk("USB", 44.4, 3.0, 1.0, bold=True)
silk("STUCK SPARGE DETECTOR", 83.5, 50.0, 1.2, bold=True)
silk("Arduino controller rev 2", 83.5, 52.5, 0.9)
silk("github.com/DVititoe/Stuck_Sparge_Detector", 80.5, 55.0, 0.8)
silk("Optional: MAX31865, display, units button", 83.5, 57.5, 0.8)

pcbnew.SaveBoard(os.path.join(PRJ, NAME + ".kicad_pcb"), board)
print("DSN export:", pcbnew.ExportSpecctraDSN(board, os.path.join(PRJ, NAME + ".dsn")))

# Report pad positions of interest so placement can be checked.
for ref in ("A1", "A2", "U1"):
    fp = board.FindFootprintByReference(ref)
    pads = sorted(fp.Pads(), key=lambda p: int(p.GetNumber()) if p.GetNumber().isdigit() else 0)
    print(ref, [(p.GetNumber(), round(pcbnew.ToMM(p.GetPosition().x) - OX, 2),
                 round(pcbnew.ToMM(p.GetPosition().y) - OY, 2)) for p in pads if p.GetNumber() in ("1", "4", "8", "15", "16", "30")])
    bb = fp.GetBoundingBox(False)
    print("   bbox x", round(pcbnew.ToMM(bb.GetX()) - OX, 1), round(pcbnew.ToMM(bb.GetRight()) - OX, 1),
          "y", round(pcbnew.ToMM(bb.GetY()) - OY, 1), round(pcbnew.ToMM(bb.GetBottom()) - OY, 1))
print("netclass of +12V:", board.FindNet("+12V").GetNetClassName(),
      " /FLOAT:", board.FindNet("/FLOAT").GetNetClassName())
