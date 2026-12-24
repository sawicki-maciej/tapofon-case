# Tapofon · printed enclosure and modular card stand

[Polski](README.pl.md) · [Raspberry Pi player](https://github.com/sawicki-maciej/tapofon-pi5) · [CrowPanel firmware](https://github.com/sawicki-maciej/tapofon-panel)

Tapofon is an NFC album player. The print set encloses a cooled Raspberry Pi 5,
PN532 reader and a round CrowPanel. The cards stand in a separate row in front
of the player. **Start with set D to check fit.** The meshes have passed
automated checks. Assembly, cooling and radio range still need a real print.

## Compare filament finishes

| [Glossy white PETG](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/renders/tapofon-petg.jpg) | [Wood-filled PLA](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/renders/tapofon-wood.jpg) |
| --- | --- |
| ![Glossy white Tapofon with a recessed note and black rotary panel](https://raw.githubusercontent.com/sawicki-maciej/tapofon-case/main/docs/renders/tapofon-petg.jpg) | ![Wood-filled PLA Tapofon showing warm horizontal print layers](https://raw.githubusercontent.com/sawicki-maciej/tapofon-case/main/docs/renders/tapofon-wood.jpg) |

Both renders use the same camera, lighting and R1 meshes for parts 01–03.
The screen, knob and screw heads are illustrative. Actual colour, gloss and
layer texture will vary with the filament and print settings. The print sets
keep their original colours. [Scene and reproduction steps](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/renders/README.md).

## Choose a print set

Sign in to GitHub and open a successful [Print sets run on main](https://github.com/sawicki-maciej/tapofon-case/actions/workflows/print.yml).
Download `tapofon-case-<commit>`, unzip it and run `sha256sum -c SHA256SUMS`
in the extracted directory, or `shasum -a 256 -c SHA256SUMS` on macOS.
Stop if a file fails. Artifacts expire after 14 days. Use **Run workflow**
with write access or generate a fresh copy locally as described below.

| Set | Use | Parts | Count | Layout in mm |
| --- | --- | --- | ---: | --- |
| D | Ring and joint fit | 03, 2×05, 2×06 | 5 | 178 × 76 |
| B | Player and 10 cards | 01, 02, 03, 04 | 4 | 388 × 299 |
| C | Player and 20 cards | 01, 02, 03, 2×04, 2×05 | 7 | 388 × 299 |
| A | Original five-file quote, sample only | 01, 02, 03, 05, 06 | 5 | 388 × 266 |

1. Empty the quote or slicer project. Import **one** `3MF/Tapofon-*.3mf` as
   separate objects, or all the STL files from **one** corresponding folder.
2. Keep one of each file, including the numbered copies. Check the total
   after automatic duplicate detection. Reuse the ring and connectors from D
   if they fit and adjust the order accordingly. Part 06 has only two slots.
3. Use millimetres and 100% scale. Compare the dimensions below. Layouts
   have at least 8 mm between parts and can span several beds. Move the
   objects individually, keeping the supplied Z orientation. Switch to
   separate STL files if the tool treats the layout as one large object.

| Part | Function | Bounding box in mm | Suggested PETG |
| --- | --- | --- | --- |
| 01 | Lower shell | 190 × 186 × 88 | Deep green |
| 02 | Upper shell | 190 × 186 × 75 | Ivory |
| 03 | Replaceable display ring | 72 × 72 × 14.1 | Copper colour |
| 04 | Ten-card module | 98 × 105 × 21 | Deep green |
| 05 | Double dovetail connector | 10.05 × 18 × 3.45 | Deep green |
| 06 | Two-slot sample | 98 × 21 × 21 | Deep green |

Start with FDM, a 0.4 mm nozzle, 0.20 mm layers, four perimeters, 15–25%
infill for thick sections and solid connectors. Inspect bridges, overhangs,
supports, nut pockets and the first layer in the slicer. Select colours
manually if the importer ignores the material information.

## Assemble and test

The 26-face body is designed for about 190 × 186 × 150 mm, 2.4 mm walls and
a 45° display. The official Pi case (98.5 × 70.3 × 33 mm) and display
housing (60 × 60 × 27.5 mm) are **design assumptions**. Measure your units,
connectors and header pins before printing the shells. Allow space behind
the player for the power lead.

1. Test the [Pi](https://github.com/sawicki-maciej/tapofon-pi5) and
   [panel](https://github.com/sawicki-maciej/tapofon-panel) on the bench.
   Shut the Pi down and unplug power before changing wiring or fitting parts.
2. Fit 03 around the fixed portion of the panel. Check clearance for the
   USB plug, a full turn and a click. Stop if anything binds. Only the small
   ring may need a new revision. The ring only centres the panel. After a
   dry fit, the design proposes thin mounting tape on the parts that do not
   turn: between the inner shelf of 03 and the rim of the panel's base, and
   under the flange of 03. Without it the panel can turn with the knob. Put 03
   into the opening from the outside, lead the cable through it, and stick the
   panel. Power it from a computer for this and leave the Pi unplugged. The text
   “Czekam na Pi” shows when it is level. Do not put tape on electronic parts.
   [Issue 2](https://github.com/sawicki-maciej/tapofon-case/issues/2) collects
   ideas for a fit without tape.
3. Slide two 05 connectors into the underside joint between the two 06
   samples. Test a card with its cover. For set C, join the two 04 modules
   end to end the same way, forming one 210 mm row. Put cards on their long
   edges facing forward. Slots are 2.25 mm wide on 10.5 mm centres, tilted
   back 10°, with 88.8 mm available across each card.
4. Seat the Pi in 01 with its case, heat sink and fan intact. Set it on the
   two bars, on thin pads, with the USB ports to the left as seen from the front
   and USB-C to the back. Tie it down with cable ties through the openings in the bars, where
   they cover no vents. Keep the underside and rear vents clear. Position the
   PN532 directly beneath the note on 02. Hold it between the two ribs with a
   plastic cable tie through their windows and an insulating spacer. The ribs
   have no end stops, so the board can slide out. Keep metal away from the
   antenna. Check its pin height and follow the Pi wiring table for 3.3 V SPI
   and GPIO5 on physical pin 29.
5. Connect the display by USB data cable. Route the Pi power lead through the
   rear seam and relieve it with a soft tie at the loop inside. Dry-fit both
   halves and check that wires clear the fan, screws and seam. Secure with four
   M3 nuts and four M3 × 12 mm screws. The seats of the nuts are open to the
   inside, so keep the nuts from falling out until the screws catch. Stop if
   the halves need force. The D12 stays outside with its own power supply.
6. Recheck NFC through the shell, Wi-Fi access to the library, Bluetooth
   playback and the knob. Index the library and play for an hour. Monitor
   noise, CPU temperature and throttling. Below 70 °C during normal playback
   is a provisional goal. Record results in the [test log](docs/validation.md).

## Compare OpenSCAD candidates with R1

The editable [OpenSCAD models](https://github.com/sawicki-maciej/tapofon-case/tree/main/cad) reproduce the recovered meshes.
Use the separate `tapofon-case-candidates-<commit>` artifact to inspect the
candidate STLs and `comparison.txt`. Only [R1 meshes](https://github.com/sawicki-maciej/tapofon-case/tree/main/meshes) feed `dist/`
and the four print sets.

| Part | Source | Measured features |
| --- | --- | --- |
| 03 | [Ring](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/03_ring.scad) | 148 chords per full circle, separate arcs at the four reliefs |
| 05 | [Connector](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/05_connector.scad) | 0.55 mm radius, 7 + 26 + 19 chords per quadrant |
| 04 | [Ten-slot stand](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/04_stand.scad) | 10 slots on 10.5 mm centres, three bridges |
| 06 | [Two-slot sample](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/06_sample.scad) | Same stojak(n) module, front bridge and sockets only |
| 01 | [Lower shell](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/01_lower.scad) | 24 spherical blends, 14 inclined vents, four nut seats |
| 02 | [Upper shell](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/02_upper.scad) | Nine exhausts, display opening and recessed music note |

Keep the entire `cad/` directory together. Open a numbered file to inspect
one model. Both shells use `shell.scad` and 02 reuses the cable cut from 01.
The two stands call the same `stojak(n)` in `stand.scad`. For a quick check
after editing it, run `python -m tests.candidates 04 06`. Passing part numbers
writes to `build/selection/`. Each successful run replaces the previous
selection. Use the full run to refresh `build/candidates/`.

Use the Python environment below on Linux x86-64 with curl, sha256sum and
a C++17 compiler (g++). The wrapper downloads OpenSCAD 2021.01, checks the
[upstream SHA-256](https://files.openscad.org/OpenSCAD-2021.01-x86_64.AppImage.sha256)
against the pin and extracts the AppImage without FUSE. No external model
libraries or additional Python dependencies are required.

```sh
python -m tests.candidates 03  # quick check, output in build/selection/
python -m tests.candidates     # all models
(cd build/candidates && sha256sum -c SHA256SUMS)
```

[Verification](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/comparison.md) checks one closed, oriented solid, each
axis span and endpoint within 0.01 mm, volume within 0.5% and the entire
surface within 0.05 mm in **both** directions. Stop on any failure. A passing
comparison establishes fidelity to R1. Physical fit still needs a print.

## Regenerate and verify

In the [source repository](https://github.com/sawicki-maciej/tapofon-case),
run `python3 export.py` with Python 3.13 to generate `dist/`. The exporter
uses the standard library. To reproduce CI on Linux with Python 3.13.5, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -s tests -v
python export.py
(cd dist && sha256sum -c SHA256SUMS)
```

Six text OBJ meshes recovered from the print files define [revision R1](CHANGELOG.md).
No original parametric model or STEP assembly was available. The tests check
connectivity, orientation, dimensions, positive volume, slot geometry, spacing,
object counts, colours, strict lib3mf import and repeatability. They compare
the bytes after each 80-byte STL header and the ordered 3MF triangle coordinates
with hashes from the original layouts. Print layouts do not establish assembly
clearances. Confirm them on real parts.

[Hardware licence · CERN-OHL-P-2.0](LICENSE)
