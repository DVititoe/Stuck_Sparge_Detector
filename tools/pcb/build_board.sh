#!/bin/sh
# Rebuild the controller PCB from scratch in tools/pcb/build/:
# schematic -> netlist -> placed board -> Freerouting -> GND pours -> checks.
# Nothing in HW/pcb changes; run export_outputs.sh afterwards to publish.
#
# Needs KiCad 10, Python 3, Java and Freerouting 2.6 (see tools/README.md).
set -e
T="$(cd "$(dirname "$0")" && pwd)"
W="${1:-$T/build}"
KBIN="${KICAD_BIN:-/c/Program Files/KiCad/10.0/bin}"
KP="$KBIN/python.exe"; KC="$KBIN/kicad-cli.exe"
JAR="${FREEROUTING_JAR:-$T/freerouting.jar}"
[ -f "$JAR" ] || { echo "Freerouting not found: $JAR (see tools/README.md)"; exit 1; }
mkdir -p "$W"
python -I "$T/gen_schematic.py" "$T" "$W" >/dev/null
cd "$W"
"$KC" sch erc --severity-all -o erc.rpt stuck_sparge_controller.kicad_sch >/dev/null; grep "ERC messages" erc.rpt
"$KC" sch export netlist -o net.net stuck_sparge_controller.kicad_sch >/dev/null
rm -f stuck_sparge_controller.kicad_pcb stuck_sparge_controller.ses
"$KP" "$T/gen_board.py" "$T" "$W" | grep DSN
java -jar "$JAR" -de stuck_sparge_controller.dsn -do stuck_sparge_controller.ses -mp 100 2>&1 \
    | grep "Auto-routing stage completed" | sed 's/.*completed: //'
"$KP" "$T/finish_board.py" "$W" | grep SES
"$KP" "$T/stitch_islands.py" "$W" | grep added
"$KC" pcb drc --schematic-parity --severity-all -o drc.rpt stuck_sparge_controller.kicad_pcb >/dev/null || true
grep -E "^\*\* Found|^\[" drc.rpt | sed 's/(.*//' | sort | uniq -c
