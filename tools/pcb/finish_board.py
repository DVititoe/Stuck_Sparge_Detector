"""Import Freerouting's session into the board, add GND pours and fill them.

Usage: python finish_board.py <project_dir>
"""
import os
import sys

import pcbnew

PRJ = sys.argv[1]
NAME = "stuck_sparge_controller"
path = os.path.join(PRJ, NAME + ".kicad_pcb")
board = pcbnew.LoadBoard(path)

ok = pcbnew.ImportSpecctraSES(board, os.path.join(PRJ, NAME + ".ses"))
print("SES import:", ok, "tracks:", len(board.GetTracks()))

W, H, OX, OY = 98.0, 64.0, 100.0, 100.0   # board size and origin, as in gen_board.py
gnd = board.FindNet("GND")

# The Nano's GND pads sit in a column with signal tracks close beside them on
# B.Cu, which leaves room for only one thermal spoke. A solid connection to the
# pour avoids a starved thermal; the header still solders easily.
for pad in board.FindFootprintByReference("A1").Pads():
    if pad.GetNetCode() == gnd.GetNetCode():
        pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
# The same goes for three pads that tracks hem in.
for ref, num in (("J2", "3"), ("J8", "2"), ("Q1", "3")):
    pad = board.FindFootprintByReference(ref).FindPadByNumber(num)
    assert pad.GetNetCode() == gnd.GetNetCode()
    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(gnd)
    z.SetIsFilled(False)
    z.SetLocalClearance(pcbnew.FromMM(0.4))
    z.SetMinThickness(pcbnew.FromMM(0.3))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.4))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.6))
    z.SetAssignedPriority(0)
    m = 0.5  # keep the pour back from the board edge
    outline = z.Outline()
    outline.NewOutline()
    for x, y in [(m, m), (W - m, m), (W - m, H - m), (m, H - m)]:
        outline.Append(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
    board.Add(z)

filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
pcbnew.SaveBoard(path, board)
print("saved", path)
