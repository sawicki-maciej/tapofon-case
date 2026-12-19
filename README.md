# Tapofon · printed enclosure and modular card stand

[Polski](README.pl.md) · [Raspberry Pi player](https://github.com/sawicki-maciej/tapofon-pi5) · [CrowPanel firmware](https://github.com/sawicki-maciej/tapofon-panel)

Tapofon is an NFC album player. The print set encloses a cooled Raspberry Pi 5,
PN532 reader and a round CrowPanel. The cards stand in a separate row in front
of the player. **Start with set D to check fit.** The meshes have passed
automated checks. Assembly, cooling and radio range still need a real print.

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
   ring may need a new revision.
3. Slide two 05 connectors into the underside joint between the two 06
   samples. Test a card with its cover. For set C, join the two 04 modules
   end to end the same way, forming one 210 mm row. Put cards on their long
   edges facing forward. Slots are 2.25 mm wide on 10.5 mm centres, tilted
   back 10°, with 88.8 mm available across each card.
4. Seat the Pi in 01 with its case, heat sink and fan intact. Keep the
   underside and rear vents clear. Position the PN532 directly beneath the
   note on 02. Keep metal away from the antenna. Check its pin height and
   follow the Pi wiring table for 3.3 V SPI and GPIO5 on physical pin 29.
5. Connect the display by USB data cable. Route the Pi power lead through the
   rear seam. Dry-fit both halves and check that wires clear the fan, screws
   and seam. Secure with four M3 nuts and four M3 × 12 mm screws. Stop if
   the halves need force. The D12 stays outside with its own power supply.
6. Recheck NFC through the shell, Wi-Fi access to the library, Bluetooth
   playback and the knob. Index the library and play for an hour. Monitor
   noise, CPU temperature and throttling. Below 70 °C during normal playback
   is a provisional goal. Record results in the [test log](docs/validation.md).

## Adjust the display ring

Part 03 has an optional [editable CadQuery model](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/ring.py)
reconstructed from R1. The STEP and STL from this model are experimental.
Use the separate `tapofon-ring-experimental-<commit>` artifact for a trial
or follow the commands below from the source checkout. The four R1 print
sets still use their original meshes.

Use a separate environment with Python 3.13.5 on Linux x86_64. The optional
lock pins CadQuery 2.8.0 and cadquery-ocp 7.9.3.1.1. The print exporter works
without them.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r cad/requirements.txt
python -m unittest -v cad.test_ring
python -m cad.ring --help
python -m cad.ring
(cd build/ring && sha256sum -c SHA256SUMS)
```

All dimensions are in mm and inferred from the mesh. The 72 mm flange is
1.6 mm thick, the collar diameter is 65.8 and the overall height is 14.1.
The bore is 61.6 across. The 2.5 mm lip has a 52 mm opening. A centred
23 × 61 mm cut extends 3.4 mm down from the top.

For example, `python -m cad.ring --bore-diameter 62.0` increases radial
clearance by 0.2 mm. This is a trial value. Measure the actual part before
choosing it. Each run replaces the files in `build/ring/`. Save the previous
trial and record the parameters first. Check the plug, rotation, click and
retention with the small part before committing a revision.

The comparison uses all R1 vertices and triangle centroids, with surface
distance limits of 0.00001 and 0.01 mm respectively and a relative volume
difference below 0.05%. It also checks the STEP round trip and STL closure.
These are sampled checks on the default model. They cannot establish fit
or constrain a modified ring to the original surface.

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
