# R1 reconstruction checks

Run `python -m tests.candidates` from the checkout after setting up the
[tools](../README.md#compare-openscad-candidates-with-r1). Append part
numbers to check a subset. The wrapper runs OpenSCAD 2021.01 with hard
warnings and binary STL output. The CLI can emit identical facets in a
different order across hosts. Sort the complete 50-byte records before
testing and packaging, preserving every normal and triangle byte.
No translation, scaling, alignment, mesh
repair or vertex welding tolerance is applied after export.

The candidate and the corresponding OBJ share the solid checks from
`tests/test_print.py`. Each triangle must have positive area and winding
consistent with its normal. Each directed edge must occur once, with one
opposite edge. All vertices must be connected and signed volume positive.
Every axis length and both ends of each axis must match within 0.01 mm.
Absolute volume error divided by R1 volume must be at most 0.005.

## Continuous surface check

`tests/surface.cpp` uses only the C++17 standard library. For each triangle
it clips away patches covered by nearby target triangles. Each clipping
region is a triangle expanded by a box inside a ball of the test radius.
For every accepted convex patch the checker also bounds the distance from
**every vertex of the patch to the same target triangle**. Distance to a
convex set is convex, so every point in the patch obeys that bound.
Remaining fragments go to the next target triangle. The test begins with
small boxes to give tighter bounds on close matches.

Both directions must cover every triangle at a maximum of 0.05 mm.
The report gives conservative upper bounds in double precision. A failure
shows the first uncovered face (zero-based), a point in the print frame and
its distance to the opposite mesh. If the bound cannot be established,
investigate the patch even when the reported point alone looks close.
The checker exercises opposite diagonals, missing surface in either direction
and offsets on both sides of the limit before testing any model.

CI keeps the STL, comparison report and SHA-256 manifest in a separate
candidate artifact. Use the commit in the artifact name to reproduce a run.
Never substitute a candidate file in a print set.
