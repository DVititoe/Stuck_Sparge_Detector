"""Add a GND stitching via to any GND pour island that is tied to the rest of
ground through a single pad only, then refill the zones.

Usage: python stitch_islands.py <work dir>
"""
import math
import os
import sys

import pcbnew

W = sys.argv[1]
PCB = os.path.join(W, "stuck_sparge_controller.kicad_pcb")
board = pcbnew.LoadBoard(PCB)
gnd = board.FindNet("GND")

VIA_D, VIA_DRILL = 1.2, 0.6          # Power netclass via
MARGIN = VIA_D / 2 + 0.05            # via copper must sit inside both fills


def fills(layer):
    for z in board.Zones():
        if z.GetNetCode() == gnd.GetNetCode() and z.IsOnLayer(layer):
            return z.GetFilledPolysList(layer)
    return None


def inside(polys, x, y, r):
    """True if a circle of radius r at (x, y) mm lies inside polys."""
    pts = [(x, y)] + [(x + r * math.cos(a * math.pi / 8), y + r * math.sin(a * math.pi / 8))
                      for a in range(16)]
    return all(polys.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(px), pcbnew.FromMM(py)))
               for px, py in pts)


def gnd_anchors(layer):
    """GND copper that can tie an island to ground: pads and vias, plus the
    ends of GND tracks on this layer that do not land on a pad or via."""
    pts = [p.GetPosition() for fp in board.GetFootprints() for p in fp.Pads()
           if p.GetNetCode() == gnd.GetNetCode()]
    pts += [t.GetPosition() for t in board.GetTracks()
            if isinstance(t, pcbnew.PCB_VIA) and t.GetNetCode() == gnd.GetNetCode()]
    ends = []
    for t in board.GetTracks():
        if (t.GetNetCode() == gnd.GetNetCode() and not isinstance(t, pcbnew.PCB_VIA)
                and t.GetLayer() == layer):
            ends += [t.GetStart(), t.GetEnd()]
    near = pcbnew.FromMM(0.5)
    for q in ends:
        if all((q - p).EuclideanNorm() > near for p in pts):
            pts.append(q)
    return pts


added = 0
for layer, other in ((pcbnew.F_Cu, pcbnew.B_Cu), (pcbnew.B_Cu, pcbnew.F_Cu)):
    polys, other_polys = fills(layer), fills(other)
    if polys is None or other_polys is None:
        continue
    for i in range(polys.OutlineCount()):
        island = pcbnew.SHAPE_POLY_SET()
        island.AddOutline(polys.Outline(i))
        for h in range(polys.HoleCount(i)):
            island.AddHole(polys.Hole(i, h))
        # Pads sit in the cleared ring of their thermal relief, so test against
        # the island grown past that ring.
        grown = island.CloneDropTriangulation()
        grown.Inflate(pcbnew.FromMM(1.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS,
                      pcbnew.FromMM(0.01))
        touching = sum(1 for pos in gnd_anchors(layer) if grown.Contains(pos))
        if touching != 1:
            continue
        bb = island.BBox()
        best = None
        x0, y0 = pcbnew.ToMM(bb.GetX()), pcbnew.ToMM(bb.GetY())
        x1, y1 = x0 + pcbnew.ToMM(bb.GetWidth()), y0 + pcbnew.ToMM(bb.GetHeight())
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        y = y0
        while y <= y1:
            x = x0
            while x <= x1:
                if inside(island, x, y, MARGIN) and inside(other_polys, x, y, MARGIN):
                    d = (x - cx) ** 2 + (y - cy) ** 2
                    if best is None or d < best[0]:
                        best = (d, x, y)
                x += 0.25
            y += 0.25
        if best is None:
            print("island %d on %s: no room for a via" % (i, board.GetLayerName(layer)))
            continue
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(best[1]), pcbnew.FromMM(best[2])))
        v.SetWidth(pcbnew.FromMM(VIA_D))
        v.SetDrill(pcbnew.FromMM(VIA_DRILL))
        v.SetNet(gnd)
        board.Add(v)
        added += 1
        print("stitch via at (%.2f, %.2f) for island on %s"
              % (best[1] - 100, best[2] - 100, board.GetLayerName(layer)))

if added:
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
print("stitch vias added:", added)
