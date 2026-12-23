"""Write footprint outlines and pad positions (board mm) to JSON, for the
Arduino panel wiring diagram.

Usage: python dump_board.py <board.kicad_pcb> <out.json>   (KiCad's Python)
"""
import json, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = lambda v: round(pcbnew.ToMM(v) - 100, 3)
out = {}
for fp in b.GetFootprints():
    bb = fp.GetBoundingBox(False)
    out[fp.GetReference()] = {
        "bbox": [mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())],
        "pads": {p.GetNumber(): [mm(p.GetPosition().x), mm(p.GetPosition().y)] for p in fp.Pads() if p.GetNumber()},
    }
json.dump(out, open(sys.argv[2], "w"), indent=1)
