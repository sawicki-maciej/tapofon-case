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

## Reading the shell parameters

Use the frame of the OBJ without rotating it into assembly orientation.
For each XY corner take distances from the two closest side walls and the
print bed. Plane intercepts come from sums of these coordinates on each
flat face. For instance, the front left six-sided face has X + Y + Z = 105.
Moving that plane inwards by distance d adds sqrt(3) times d to this sum.
A two-coordinate plane uses sqrt(2) instead. Intersecting one plane of each
type with an axis plane gives the three coordinates in `junction()`.

The inner wall has sharp intersections. For an outside corner, the junction
at the fitted radius gives the sphere centre. Project the vertices around
this centre onto a unit sphere and order axes by the adjacent planar faces.
Each patch has 19, 15 and 23 segments on its three edges. Interior sites
follow staggered rows about one of the three face normals. The grid entries
record how many interior sites the OBJ has in each patch. They select the
measured rows and their partial runs near the opposite boundary. The outer
hull joins the resulting spherical patches, straight spans and bevel.
R1 remains the reference for the way planar faces are triangulated.

For 01 the first full export produced 44 degenerate triangles on the inclined
vent walls. The oblique cutters now use matching integer translations in
X and Z to keep their sides planar when converted to OpenSCAD's coordinate
grid. Their end faces are beyond the material. The radius, centre, span and
74 chords at each rounded end come from the R1 openings.

The second complete local export passed with 13,081 vertices, 26,250
triangles and no degenerate faces. The checker tries progressive fractions
of the same 0.05 mm limit to report a tighter upper bound on the blends.

For 02 the same plane intercepts and edge radii apply in the print frame.
Count the interior rows again, since the four grid patterns occur at
different positions. The display circle is measured in X and (Y + Z)/sqrt(2).
The opposing air slots use X and (Y - Z)/sqrt(2). The mirrored cable opening
shares both arc counts with 01. At Z=0.5 there are three engraving loops,
two rounded rectangles of 152 points each and one 260-point note. Each
head uses 126 chords between the straight stem edges.

For 02 the first local comparison located an incorrect endpoint angle
on the music note at (89.373, 98, 0) mm, a 0.12676 mm gap. The other
direction detected a 0.06991 mm gap near (89.427, 99.155, 0) mm.
The head ends below its centre in the print frame. Using the measured
negative angle restored the arc. The full second version passed both
directions without any exception to the checks.

The second export had two additional vertices on the cable bevel. The
third version cuts the opening before mirroring the shell. This preserves
the 12,787 vertices and 25,634 triangles counted in 02, with a bound below
0.0025 mm in both directions. The original triangulation remains in R1.
