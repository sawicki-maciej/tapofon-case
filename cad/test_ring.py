"""Check the optional model against R1 independently of the release exporter."""

import unittest
from collections import Counter
from dataclasses import replace
from math import fsum
from pathlib import Path
from tempfile import TemporaryDirectory

import cadquery as cq

from cad.ring import PART, Dimensions, ring, write_model
from export import STL_FACE, Point, source

# Bounds on sampled surface deviations, in mm. R1 approximates curves by chords.
VERTEX_LIMIT = 0.00001
CENTROID_LIMIT = 0.01
RELATIVE_VOLUME_LIMIT = 0.0005


def signed_volume(a: Point, b: Point, c: Point) -> float:
    x, y, z = a
    return (
        x * (b[1] * c[2] - b[2] * c[1])
        + y * (b[2] * c[0] - b[0] * c[2])
        + z * (b[0] * c[1] - b[1] * c[0])
    ) / 6


class RingTest(unittest.TestCase):
    def test_surface_and_volume_against_r1(self) -> None:
        mesh = source(3)
        solid = ring()
        self.assertEqual(len(solid.Shells()), 1)
        # Distance to a solid would hide a point inside it. Use its boundary.
        boundary = solid.Shells()[0]
        vertices = [cq.Vertex.makeVertex(*p) for p in mesh.vertices]
        triangles = [tuple(mesh.vertices[i] for i in tri) for tri in mesh.faces]
        centres = [
            cq.Vertex.makeVertex(*(fsum(axis) / 3 for axis in zip(*tri, strict=True)))
            for tri in triangles
        ]
        vertex_error = max(boundary.distances(*vertices))
        centre_error = max(boundary.distances(*centres))
        volume = fsum(signed_volume(*tri) for tri in triangles)
        volume_error = abs(solid.Volume() / volume - 1)
        print(
            f"R1 sample maxima in mm for {len(vertices)} vertices and {len(centres)} centroids"
            f" = {vertex_error:.8f}, {centre_error:.8f}. Relative volume difference {volume_error:.5%}"
        )
        self.assertLess(vertex_error, VERTEX_LIMIT)
        self.assertLess(centre_error, CENTROID_LIMIT)
        self.assertLess(volume_error, RELATIVE_VOLUME_LIMIT)

    def test_bore_can_be_adjusted_independently(self) -> None:
        larger = ring(Dimensions(bore_diameter=62.0))
        self.assertLess(larger.Volume(), ring().Volume())
        self.assertAlmostEqual(larger.BoundingBox().xlen, 72.0)
        self.assertAlmostEqual(larger.BoundingBox().zlen, 14.1)

    def test_reject_inconsistent_dimensions(self) -> None:
        for field, value in [
            ("bore_diameter", 66),
            ("opening_diameter", 22),
            ("relief_depth", 1),
            ("relief_width", 26),
            ("height", float("nan")),
            ("lip_height", 0),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                ring(replace(Dimensions(), **{field: value}))

    def test_repeatable_exports_and_step_round_trip(self) -> None:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write_model(folder, Dimensions())
            expected = (folder / "SHA256SUMS").read_bytes()
            write_model(folder, Dimensions())
            self.assertEqual((folder / "SHA256SUMS").read_bytes(), expected)
            step = folder / f"{PART}.step"
            self.assertIn(
                b"FILE_NAME('03_Pierscien.step','2000-01-01T00:00:00',(''),('')", step.read_bytes()
            )
            self.assertNotIn(str(folder).encode(), step.read_bytes())
            loaded = cq.importers.importStep(str(step)).solids().vals()
            self.assertEqual(len(loaded), 1)
            self.assertTrue(loaded[0].isValid())
            self.assertAlmostEqual(loaded[0].Volume(), ring().Volume(), places=5)
            data = (folder / f"{PART}.stl").read_bytes()
            self.assertTrue(data.startswith(b"Tapofon / mm / 03_Pierscien"))
            edges = Counter()
            count = int.from_bytes(data[80:84], "little")
            self.assertGreater(count, 0)
            self.assertEqual(len(data), 84 + count * STL_FACE.size)
            for record in STL_FACE.iter_unpack(data[84:]):
                a, b, c = record[3:6], record[6:9], record[9:12]
                self.assertEqual(len({a, b, c}), 3)
                edges.update([(a, b), (b, c), (c, a)])
            self.assertTrue(all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items()))
