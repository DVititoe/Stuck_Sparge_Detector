#!/bin/sh
# Regenerate the wiring diagrams and the Solo mounting drawing in HW/ (draw.io source and PNG).
#
# Needs Python 3 and draw.io desktop.
set -e
T="$(cd "$(dirname "$0")" && pwd)"
HW="$T/../../HW"
DRAWIO="${DRAWIO:-/c/Program Files/draw.io/draw.io.exe}"
for b in primary alternate; do
    python -I "$T/make_wiring_diagram.py" $b "$HW/$b-wiring.drawio"
    python -I "$T/make_harness_diagram.py" $b "$HW/$b-harness.drawio"
done
python -I "$T/make_solo_drawing.py" "$HW/enclosure/solo-mounting.drawio" \
    "$HW/enclosure/Spike Controller.jpeg" "$HW/enclosure/Spike Controller Mount.jpeg"
for d in primary-wiring primary-harness alternate-wiring alternate-harness; do
    "$DRAWIO" -x -f png -s 1.5 -b 10 -o "$HW/$d.png" "$HW/$d.drawio" >/dev/null 2>&1
done
page=1
for d in solo-controller solo-enclosure solo-brackets; do    # pages 1 to 3; page 4 is photos
    "$DRAWIO" -x -f png -s 1.5 -b 10 -p $page -o "$HW/enclosure/$d.png" "$HW/enclosure/solo-mounting.drawio" >/dev/null 2>&1
    page=$((page + 1))
done
echo "diagrams written to HW/"
