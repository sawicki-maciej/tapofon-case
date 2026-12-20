# Tapofon R1 · filament studies

[Glossy white PETG](tapofon-petg.jpg) · [Wood-filled PLA](tapofon-wood.jpg) · [Assembly guide](../../README.md#assemble-and-test)

The two views use a fixed 75 mm camera, studio lights and a neutral background.
The white finish reflects a vertical strip of light. The wood-filled finish
uses a warmer, rougher surface with colour variation between extrusion passes.
Both shaders simulate 0.20 mm print layers in the local Z direction of each
part. These are visual estimates. Test material performance and fit separately.

## Parts and placement

[The scene](../../scripts/render.py) reads the original triangles using
[the R1 mesh reader](../../export.py) at revision
[87433ab](https://github.com/sawicki-maciej/tapofon-case/tree/87433ab0facad52c657e1c2013ea527f917c9eef/meshes).
It applies rigid transforms and shading only. All positions below use
millimetres with the origin under the middle of the enclosure.

- The bottom of 01 rests at Z = 0. The top of 02 faces up after a 180° turn
  around X. The halves meet at Z = 75 and the rear lead openings line up.
- The display opening is centred at (0, −66.5, 123.5). The 1.6 mm flange of
  03 seats on the 45° outer face and its collar faces into 02.
- Before rendering, Blender checks the three pairs of printed surfaces for
  intersecting triangles. Test copies separate the mating planes by 0.001 mm
  to avoid counting the seam and the flange contact as collisions. All three
  pairs passed for R1. A separate control run shifting 03 by 1 mm along X
  caught a collision with 02. The rendered meshes retain the original contact.
- The visible black knob, acrylic lens and screw heads are scene props. The
  knob outline follows the [Elecrow reference assembly](https://github.com/Elecrow-RD/CrowPanel-1.46inch-HMI-ESP32-Rotary-Display/tree/15e82932c6cdde86bcf4f4de24794c906158b353/3D%20file)
  for the [1.46-inch panel](https://www.elecrow.com/crowpanel-1-46inch-hmi-esp32-rotary-display-360-360-ips-round-touch-knob-screen.html).
  Seating depth and hardware finish are illustrative. The display approximates
  the [ready screen](https://github.com/sawicki-maciej/tapofon-panel/blob/e6741468f3542b3226d19a115ec683a531cd9967/src/main.cpp)
  with Blender's built-in font. The wiring and internal electronics are omitted.

## Reproduce the views

The rendered JPEGs were made on Linux x86-64 with Blender 4.5.18 LTS
(Cycles, CPU, 10 samples, 1600 × 1200 px) and ExifTool 13.25 for metadata
removal. These optional tools are separate from OpenSCAD, CI and print exports.
The [official Linux archive](https://download.blender.org/release/Blender4.5/blender-4.5.18-linux-x64.tar.xz)
has [SHA-256](https://download.blender.org/release/Blender4.5/blender-4.5.18.sha256)
`1109ac2261edee8d1074283ddefc6f150a7590e1d6c73ac00144ce64cc81ffad`.

Run from the repository root with `blender` and `exiftool` on PATH. The commands
write to `build/renders/`, leaving the checked-in JPEGs and `dist/` untouched.

```sh
set -e
for finish in petg wood; do
    blender --background --threads 2 --factory-startup --python-exit-code 1 \
        --python scripts/render.py -- "$finish"
    exiftool -overwrite_original -all= -Comment= "build/renders/tapofon-$finish.jpg"
done
```

Append `--draft` after the material name on the Blender command for an
800 × 600 preview in `build/previews/`. Review both images and check the
metadata before copying final views into this directory. Denoising and CPU
differences can change the output bytes.
