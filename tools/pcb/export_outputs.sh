#!/bin/sh
# Copy a checked build (tools/pcb/build/ by default) into HW/pcb, then
# regenerate the Gerbers, drill files, zip, BOM, schematic PDF/PNG and renders.
#
# Needs KiCad 10, Python 3 and pdftoppm (poppler).
set -e
T="$(cd "$(dirname "$0")" && pwd)"
W="${1:-$T/build}"
P="$T/../../HW/pcb"
KC="${KICAD_BIN:-/c/Program Files/KiCad/10.0/bin}/kicad-cli.exe"
N=stuck_sparge_controller
for f in $N.kicad_pro $N.kicad_sch $N.kicad_pcb sym-lib-table fp-lib-table Stuck_Sparge.kicad_sym; do cp "$W/$f" "$P/"; done
mkdir -p "$P/Stuck_Sparge.pretty" && cp "$W"/Stuck_Sparge.pretty/* "$P/Stuck_Sparge.pretty/"
cd "$P"
"$KC" sch erc --severity-all -o "$W/erc_final.rpt" $N.kicad_sch >/dev/null; grep "ERC messages" "$W/erc_final.rpt"
"$KC" pcb drc --schematic-parity --severity-all -o "$W/drc_final.rpt" $N.kicad_pcb >/dev/null || true
grep "^\*\* Found" "$W/drc_final.rpt"
rm -rf fabrication && mkdir -p fabrication/gerbers
"$KC" pcb export gerbers -l "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts" -o fabrication/gerbers/ $N.kicad_pcb >/dev/null
"$KC" pcb export drill --format excellon --excellon-units mm --generate-map --map-format pdf -o fabrication/gerbers/ $N.kicad_pcb >/dev/null
python -I -c "
import zipfile, os, glob
z = zipfile.ZipFile('fabrication/$N-gerbers.zip', 'w', zipfile.ZIP_DEFLATED)
[z.write(f, os.path.basename(f)) for f in sorted(glob.glob('fabrication/gerbers/*')) if not f.endswith('.pdf')]
z.close(); print(len(zipfile.ZipFile('fabrication/$N-gerbers.zip').namelist()), 'files in gerber zip')"
"$KC" sch export bom --fields 'Reference,Value,Footprint,Description,${QUANTITY}' --labels 'Refs,Value,Footprint,Description,Qty' \
    --group-by 'Value,Footprint' --exclude-dnp -o fabrication/$N-bom.csv $N.kicad_sch >/dev/null
"$KC" sch export pdf -o $N-schematic.pdf $N.kicad_sch >/dev/null
pdftoppm -png -r 120 -singlefile $N-schematic.pdf $N-schematic
"$KC" pcb render -o controller-board-3d.png -w 1400 -h 1000 --quality high --background opaque --rotate "-50,0,-15" --zoom 0.9 $N.kicad_pcb >/dev/null 2>&1
"$KC" pcb render -o controller-board-top.png -w 1400 -h 1150 --quality high --background opaque --side top --zoom 0.95 $N.kicad_pcb >/dev/null 2>&1
echo exported
