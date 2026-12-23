"""Point each footprint of an existing board at its symbol in a regenerated
schematic (by reference), keeping placement and routing.

Usage: python relink_board.py <work dir>
"""
import os
import sys

import pcbnew

W = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import find, parse  # noqa: E402

net = parse(open(os.path.join(W, "net.net"), encoding="utf-8").read())[0]
stamps = {}
for c in find(find(net, "components")[0], "comp"):
    stamps[find(c, "ref")[0][1]] = find(c, "tstamps")[0][1]

pcb = os.path.join(W, "stuck_sparge_controller.kicad_pcb")
board = pcbnew.LoadBoard(pcb)
n = 0
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref in stamps:
        fp.SetPath(pcbnew.KIID_PATH("/" + stamps[ref]))
        n += 1
    else:
        print("no symbol for", ref)
pcbnew.SaveBoard(pcb, board)
print("relinked", n, "footprints")
