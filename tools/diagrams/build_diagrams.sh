#!/bin/sh
# Regenerate the wiring diagrams and the front panel concept in HW/ (draw.io source and PNG).
# The Arduino panel wiring diagram reads connector positions from HW/pcb.
#
# Needs Python 3, KiCad 10 (for its Python) and draw.io desktop.
set -e
T="$(cd "$(dirname "$0")" && pwd)"
HW="$T/../../HW"
KP="${KICAD_BIN:-/c/Program Files/KiCad/10.0/bin}/python.exe"
DRAWIO="${DRAWIO:-/c/Program Files/draw.io/draw.io.exe}"
B="$T/build"; mkdir -p "$B"
"$KP" "$T/../pcb/dump_board.py" "$HW/pcb/stuck_sparge_controller.kicad_pcb" "$B/board.json"
python -I "$T/make_relay_diagram.py" "$HW/relay-wiring.drawio"
python -I "$T/make_relay_harness.py" "$HW/relay-harness.drawio"
python -I "$T/make_arduino_diagram.py" "$HW/arduino-wiring.drawio"
python -I "$T/make_arduino_harness.py" "$B/board.json" "$HW/arduino-harness.drawio"
python -I "$T/make_front_panel.py" "$HW/front-panel.drawio"
for d in relay-wiring relay-harness arduino-wiring arduino-harness front-panel; do
    "$DRAWIO" -x -f png -s 1.5 -b 10 -o "$HW/$d.png" "$HW/$d.drawio" >/dev/null 2>&1
done
echo "diagrams written to HW/"
