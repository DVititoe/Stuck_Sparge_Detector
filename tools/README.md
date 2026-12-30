# Generator Scripts

Scripts that generate the controller PCB, the wiring diagrams and the front panel concept in `HW/`. The committed files in `HW/` are the result. You can still edit those files by hand in KiCad or draw.io, but a script overwrites them the next time it runs. For each file, choose one method: edit the script and regenerate, or edit by hand and stop using the script for that file.

## Requirements

| Tool | Used for | Notes |
| :--- | :--- | :--- |
| [KiCad 10](https://www.kicad.org/) | Board scripts (its Python has `pcbnew`), `kicad-cli` checks and exports | Default path `C:/Program Files/KiCad/10.0/bin`; set `KICAD_BIN` for another |
| Python 3 | Schematic and diagram scripts | Standard library only |
| Java and [Freerouting 2.6](https://github.com/freerouting/freerouting/releases) | Routing the board | Tested with Java 25. Save the jar as `tools/pcb/freerouting.jar` (not committed) or set `FREEROUTING_JAR` |
| [draw.io desktop](https://www.drawio.com/) | Exporting diagram PNGs | Default `C:/Program Files/draw.io/draw.io.exe`; set `DRAWIO` for another |
| `pdftoppm` | Schematic PNG | Part of poppler; TeX Live also includes it |

The scripts run in Git Bash (or any POSIX shell) from any folder.

## Controller PCB (`tools/pcb/`)

```sh
sh tools/pcb/build_board.sh       # rebuild from scratch in tools/pcb/build/, with checks
sh tools/pcb/export_outputs.sh    # copy the build into HW/pcb and regenerate all outputs
```

`build_board.sh` changes nothing in `HW/pcb`. Check its summary (ERC, routing, DRC) before running `export_outputs.sh`.

| Script | What it does |
| :--- | :--- |
| `gen_schematic.py` | Writes the schematic, the project symbols and footprints (MAX31865 breakout, Pololu regulator), the library tables and the project file with its net classes. Symbol IDs are fixed per reference, so a redrawn schematic still matches the board. |
| `gen_board.py` | Builds the board from the schematic's netlist: outline, placement, mounting holes, silkscreen. Exports a Specctra DSN for Freerouting. |
| `finish_board.py` | Imports Freerouting's routes and adds the GND pours on both layers. |
| `stitch_islands.py` | Adds a GND via to any pour island tied to ground through a single pad. |
| `relink_board.py` | Points an existing board's footprints at a regenerated schematic, keeping its routing. Use it after changing only the drawing, not the connections. |
| `dump_board.py` | Writes connector and module positions to JSON, for the Arduino panel wiring diagram. |
| `sexp.py` | Reads and writes KiCad's S-expression files. |

To change only how the schematic is drawn, without re-routing the board: run `gen_schematic.py` into a copy of `HW/pcb`, export its netlist with `kicad-cli sch export netlist -o net.net`, then run `relink_board.py` on the copy, and check it with DRC before copying it back.

## Enclosure (`tools/enclosure/`)

```sh
pip install cadquery
python tools/enclosure/make_enclosure.py      # check for collisions and the tray's path, write STL and STEP files to HW/enclosure/relay and /arduino
python tools/enclosure/render_enclosure.py    # regenerate the pictures
```

The dimensions are settings at the top of `make_enclosure.py`. See `HW/ENCLOSURE.md`. The Solo's measurements are also in `tools/diagrams/make_solo_drawing.py`; change both together.

`print_front_panels.py` draws both front panels at full size on one page, `HW/enclosure/front-panels.pdf`, to print on paper. It also needs `pip install reportlab`.

`print_paper_model.py` draws the outside of the Arduino box as a full-size paper model to cut out and fold, `HW/enclosure/arduino/arduino-paper-model.pdf`. It needs the same packages. Run it again after changing `make_enclosure.py`.

`print_gauges.py` draws the three gauges and a side gauge at full size to cut out of paper, `HW/enclosure/gauges-full-size.pdf`. It needs the same packages. Run it again after changing the Solo's measurements.

`stress_enclosure.py` works out the strength table in that guide. It also needs `pip install gmsh scikit-fem pypardiso`, and takes under a minute.

## Wiring diagrams (`tools/diagrams/`)

```sh
sh tools/diagrams/build_diagrams.sh    # regenerate all the diagrams below (draw.io and PNG)
```

| Script | Diagram |
| :--- | :--- |
| `make_relay_diagram.py` | `HW/relay-wiring`: relay box, how it works |
| `make_relay_harness.py` | `HW/relay-harness`: relay box panel wiring, W1–W28 |
| `make_arduino_diagram.py` | `HW/arduino-wiring`: Arduino box overview |
| `make_arduino_harness.py` | `HW/arduino-harness`: controller PCB panel wiring, W1–W25. Reads connector positions from `HW/pcb` |
| `make_front_panel.py` | `HW/front-panel`: front panel concept for the Arduino box, not to scale |
| `make_solo_drawing.py` | `HW/enclosure/solo-mounting`: the Solo controller's underside, the enclosure and its brackets, to scale with dimensions. The measurements are at the top of the script. Pages 1 to 3 are also exported as `solo-controller.png`, `solo-enclosure.png` and `solo-brackets.png` |
| `print_brackets.py` | `HW/enclosure/brackets-full-size.pdf`: the brackets at full size, to print on paper. Run it by hand after changing `make_solo_drawing.py`, whose dimensions it reads. Needs `pip install reportlab` |

Wire numbers in the panel wiring diagrams match the wire lists in `HW/HARDWARE.md` and `HW/ARDUINO_UPGRADE.md`. Change both together.

`HW/mechanical-layout.drawio` has no script; edit it in draw.io.
