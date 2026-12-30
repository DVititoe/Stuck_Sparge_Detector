# Generator Scripts

Scripts that generate the wiring diagrams, the enclosures and their pictures in `HW/`. The committed files in `HW/` are the result. You can still edit those files by hand in draw.io, but a script overwrites them the next time it runs. For each file, choose one method: edit the script and regenerate, or edit by hand and stop using the script for that file.

## Requirements

| Tool | Used for | Notes |
| :--- | :--- | :--- |
| Python 3 | All the scripts | Standard library only for the diagrams. The other scripts list what they need |
| [draw.io desktop](https://www.drawio.com/) | Exporting diagram PNGs | Default `C:/Program Files/draw.io/draw.io.exe`; set `DRAWIO` for another |

The scripts run in Git Bash (or any POSIX shell) from any folder.

## Enclosure (`tools/enclosure/`)

```sh
pip install cadquery
python tools/enclosure/make_enclosure.py      # check for collisions and the tray's path, write STL and STEP files to HW/enclosure/primary and /alternate
python tools/enclosure/render_enclosure.py    # regenerate the pictures
```

The dimensions are settings at the top of `make_enclosure.py`. `configure(False)` selects the primary box, and `configure(True)` the alternate box. See `HW/ENCLOSURE.md`. The Solo's measurements are also in `tools/diagrams/make_solo_drawing.py`; change both together.

`print_front_panels.py` draws both front panels at full size on one page, `HW/enclosure/front-panels.pdf`, to print on paper. It also needs `pip install reportlab`.

`print_paper_model.py` draws the outside of the primary box as a full-size paper model to cut out and fold, `HW/enclosure/primary/primary-paper-model.pdf`. It needs the same packages. Run it after `render_enclosure.py`, whose pictures it uses, and again after changing `make_enclosure.py`.

`print_gauges.py` draws the three gauges and a side gauge at full size to cut out of paper, `HW/enclosure/gauges-full-size.pdf`. It needs the same packages. Run it again after changing the Solo's measurements.

`stress_enclosure.py` works out the strength table in that guide. It also needs `pip install gmsh scikit-fem pypardiso`, and takes under a minute.

## Wiring diagrams (`tools/diagrams/`)

```sh
sh tools/diagrams/build_diagrams.sh    # regenerate all the diagrams below (draw.io and PNG)
```

| Script | Diagram |
| :--- | :--- |
| `make_wiring_diagram.py` | `HW/primary-wiring` and `HW/alternate-wiring`: how each box works |
| `make_harness_diagram.py` | `HW/primary-harness` and `HW/alternate-harness`: panel wiring, W1–W20 and W1–W28 |
| `make_solo_drawing.py` | `HW/enclosure/solo-mounting`: the Solo controller's underside, the enclosure and its brackets, to scale with dimensions. The measurements are at the top of the script. Pages 1 to 3 are also exported as `solo-controller.png`, `solo-enclosure.png` and `solo-brackets.png` |
| `print_brackets.py` | `HW/enclosure/brackets-full-size.pdf`: the brackets at full size, to print on paper. Run it by hand after changing `make_solo_drawing.py`, whose dimensions it reads. Needs `pip install reportlab` |

Wire numbers in the panel wiring diagrams match the wire lists in `HW/HARDWARE.md` and `HW/ALTERNATE.md`. W1–W20 have the same numbers on both boxes. Change the diagrams and lists together.

`HW/mechanical-layout.drawio` has no script; edit it in draw.io.
