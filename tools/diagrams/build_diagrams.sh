#!/bin/sh
# Regenerate the wiring diagrams, the front panel concept and the Solo mounting drawing in HW/ (draw.io source and PNG).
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
python -I "$T/make_solo_drawing.py" "$HW/enclosure/solo-mounting.drawio" \
    "$HW/enclosure/Spike Controller.jpeg" "$HW/enclosure/Spike Controller Mount.jpeg"
for d in relay-wiring relay-harness arduino-wiring arduino-harness front-panel; do
    "$DRAWIO" -x -f png -s 1.5 -b 10 -o "$HW/$d.png" "$HW/$d.drawio" >/dev/null 2>&1
done
page=1
for d in solo-controller solo-enclosure solo-brackets; do    # pages 1 to 3; page 4 is photos
    "$DRAWIO" -x -f png -s 1.5 -b 10 -p $page -o "$HW/enclosure/$d.png" "$HW/enclosure/solo-mounting.drawio" >/dev/null 2>&1
    page=$((page + 1))
done
echo "diagrams written to HW/"
