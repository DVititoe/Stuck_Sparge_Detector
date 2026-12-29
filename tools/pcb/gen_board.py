"""Build the controller PCB from the schematic's netlist (KiCad 10 Python).

Usage: python gen_board.py <scripts_dir> <project_dir>
Places every footprint, draws the outline, mounting holes and silkscreen, and
exports a Specctra DSN for Freerouting.
"""
import math
import os
import sys

import pcbnew

sys.path.insert(0, sys.argv[1])
from sexp import find, parse  # noqa: E402

PRJ = sys.argv[2]
NAME = "stuck_sparge_controller"
STD = os.environ.get("KICAD10_FOOTPRINT_DIR", "C:/Program Files/KiCad/10.0/share/kicad/footprints").rstrip("/\\") + "/"
W, H = 98.0, 64.0           # board size, mm (finish_board.py uses the same)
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
# That edge faces the back of the enclosure; the right side is the box's left.
TERM_Y = H - 5.6
PLACE = {
    # Arduino Nano: USB end toward the terminals, set back 16 mm so the plug
    # passes over the board through the gap between JP1 and J4
    "A1": (38.8, 5.8, 0),
    # MAX31865 breakout: header column on the right, RTD terminals to the left
    "A2": (33.6, 14.4, 90),
    # display connector, board buzzer and its driver (left)
    "J8": (23.0, 32.0, 0),           # DISPLAY, JST-XH 4
    "BZ1": (25.3, 42.6, 0),          # pin 1; the 12 mm body is centred 3.8 mm to its right
    # left edge
    "R7": (4.0, 31.0, 0),
    "D4": (4.5, 34.5, 0),
    "R6": (4.0, 38.0, 0),
    "Q3": (12.0, 46.5, 0),
    # right, front: only flat parts, because the panel switches sit above them
    "R9": (58.2, 21.0, 0),
    "R10": (58.2, 24.5, 0),
    "R1": (58.2, 2.5, 0),
    "R2": (58.2, 6.0, 0),
    "R3": (72.0, 6.0, 0),
    "R4": (58.2, 9.5, 0),
    "R5": (72.0, 9.5, 0),
    "D1": (85.2, 12.0, 0),
    "D3": (58.6, 13.2, 0),
    "D2": (82.2, 13.2, 180),
    # right, behind the switches and the alarm: transistors, capacitors, 5 V supply
    "J1": (89.0, 27.0, 0),           # DC IN, JST-XH 2
    "Q1": (59.0, 37.5, 0),
    "Q2": (69.0, 38.0, 0),
    "C1": (91.8, 38.0, 0),
    "C2": (59.5, 45.0, 0),
    "C3": (68.0, 43.5, 0),
    "C4": (68.0, 47.3, 0),
    "U1": (84.0, 47.0, 0),           # Pololu socket, module extends toward -Y
    # terminals, left to right, with a gap for the USB plug
    "J6": (3.7, TERM_Y, 0),          # FLOAT
    "J9": (14.95, TERM_Y, 0),         # OFFSET ROCKER, 3-pin
    "JP1": (31.73, TERM_Y, 90),      # UNITS jumper: a 2-pin header, clear of the USB plug
    "J4": (56.4, TERM_Y, 0),         # SIREN
    "J3": (67.8, TERM_Y, 0),         # ARM SW, 3-pin (lamp ground via Q2)
    "J2": (84.3, TERM_Y, 0),         # POWER SW, 3-pin (lamp ground)
    # M3 mounting holes; the lower pair sit above the terminals
    "H1": (4.0, 4.0, 0),
    "H2": (W - 4.0, 4.0, 0),
    "H3": (4.0, 47.5, 0),
    "H4": (W - 4.0, 47.5, 0),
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
    elif ref[0] in "RD":
        # Parts are packed closely: print the reference inside the part's outline
        fp.Reference().SetPosition(P(x + (-5.08 if rot == 180 else 5.08), y))
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
        fp.Reference().SetTextThickness(pcbnew.FromMM(0.12))
    elif ref in ("C1", "C2", "C3", "C4", "BZ1"):
        fp.Reference().SetPosition(P(x + (3.8 if ref == "BZ1" else 1.25 if ref in ("C1", "C2") else 2.5),
                                     y - (4.4 if ref in ("C1", "C2") else 0)))
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
        fp.Reference().SetTextThickness(pcbnew.FromMM(0.12))
    elif ref in ("A2", "U1"):
        fp.Reference().SetLayer(pcbnew.F_Fab)   # its name is already printed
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


# ---- Copper keep-outs under the mounting hardware ------------------------------
# A metal standoff, washer or heat-set insert at an M3 hole can wear through the
# solder mask, so keep all tracks, vias and pours clear of it on both layers.
# 3.5 mm covers a 5.5 mm hex standoff (3.2 mm to its corners) and a 7 mm washer.
KEEPOUT_R = 3.5
for ref in ("H1", "H2", "H3", "H4"):
    x, y, _ = PLACE[ref]
    area = pcbnew.ZONE(board)
    area.SetIsRuleArea(True)
    area.SetLayerSet(pcbnew.LSET.AllCuMask(2))
    area.SetZoneName(ref + " hardware")
    area.SetDoNotAllowTracks(True)
    area.SetDoNotAllowVias(True)
    area.SetDoNotAllowZoneFills(True)
    area.SetDoNotAllowPads(False)          # the hole itself is a pad
    area.SetDoNotAllowFootprints(False)
    outline = area.Outline()
    outline.NewOutline()
    r = KEEPOUT_R / math.cos(math.pi / 32)   # so the polygon's flats are at KEEPOUT_R
    for i in range(32):
        a = 2 * math.pi * i / 32
        outline.Append(P(x + r * math.cos(a), y + r * math.sin(a)))
    board.Add(area)


# ---- Silkscreen -----------------------------------------------------------------
def silk(text, x, y, size=1.0, rot=0, bold=False, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(layer)
    t.SetPosition(P(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(rot)
    t.SetMirrored(layer == pcbnew.B_SilkS)
    board.Add(t)


# Terminal names above each block, and what goes on each screw.
TERM_LABELS = {
    "J2": ("POWER SW", "IN", "+12V", "GND"),
    "J3": ("ARM SW", "+12V", "SIREN+", "LAMP-"),
    "J4": ("SIREN", "+", "-"),
    "J6": ("FLOAT", "PIN1", "PIN2"),
    "J9": ("OFFSET", "UP", "DN", "GND"),
}
for ref, (title, *pins) in TERM_LABELS.items():
    x, y, _ = PLACE[ref]
    silk(title, x + 2.54 * (len(pins) - 1), y - 8.2, 0.9, bold=True)
    for i, name in enumerate(pins):
        silk(name, x + 5.08 * i, y - 6.6, 0.8)
x, y, _ = PLACE["J1"]
silk("DC IN", x + 1.25, y - 5.3, 0.9, bold=True)
silk("+  -", x + 1.25, y - 3.9, 0.8)
x, y, _ = PLACE["J8"]
silk("DISPLAY", x - 4.6, y + 0.5, 0.9, rot=90, bold=True)
silk("+  -  D  C", x + 3.75, y - 3.9, 0.8)
x, y, _ = PLACE["JP1"]
for i, line in enumerate(("UNITS", "OPEN: F", "FITTED: C")):
    silk(line, x + 1.27, y - 5.9 + 1.5 * i, 0.9 if i == 0 else 0.8, bold=i == 0)
silk("USB", 46.4, 50.5, 1.0, bold=True)
# The top is full, so the title goes on the back
for i, line in enumerate(("STUCK SPARGE DETECTOR", "Arduino controller rev 4", "github.com/DVititoe/",
                          "Stuck_Sparge_Detector", "Optional: MAX31865,", "display, offset rocker")):
    silk(line, 21.0, 7.0 + 2.4 * i, 0.9, bold=i == 0, layer=pcbnew.B_SilkS)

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
