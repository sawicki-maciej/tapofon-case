"""Compare geometry against measurements and the pre-import print files."""

import json
import math
import struct
import unittest
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import lib3mf

from export import COLORS, PARTS, ROOT, SETS, Mesh, Point, export, source

DIMENSIONS = (
    (190, 186, 88),
    (190, 186, 75),
    (72, 72, 14.1),
    (98, 105, 21),
    (10.05455, 18, 3.45),
    (98, 21, 21),
)
ORDERS = ("0102030506", "01020304", "01020304040505", "0305050606")
ENVELOPES = ((388, 266), (388, 299), (388, 299), (178, 76))
TOLERANCE = 0.0001


def minus(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def cross(a: Point, b: Point) -> Point:
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def dot(a: Point, b: Point) -> float:
    return sum(i * j for i, j in zip(a, b, strict=True))


def bounds(mesh: Mesh) -> tuple[Point, Point]:
    coordinates = list(zip(*mesh.vertices, strict=True))
    return tuple(map(min, coordinates)), tuple(map(max, coordinates))


def model_hash(obj: ET.Element) -> str:
    points = [
        struct.pack("<3d", *(float(vertex.attrib[k]) for k in "xyz"))
        for vertex in obj.findall(".//{*}vertex")
    ]
    result = sha256()
    for triangle in obj.findall(".//{*}triangle"):
        for key in ("v1", "v2", "v3"):
            result.update(points[int(triangle.attrib[key])])
    return result.hexdigest()


class PrintChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.folder = Path(tmp.name)
        cls.hashes = json.loads((ROOT / "tests/reference.json").read_text())
        export(cls.folder)

    def test_one_closed_oriented_solid(self) -> None:
        for i, name in enumerate(PARTS, 1):
            with self.subTest(part=name):
                mesh = source(i)
                low, high = bounds(mesh)
                for actual, expected in zip(minus(high, low), DIMENSIONS[i - 1], strict=True):
                    self.assertAlmostEqual(actual, expected, delta=TOLERANCE)
                adjacency = defaultdict(set)
                edges = Counter()
                volume = 0.0
                for indices, normal in zip(mesh.faces, mesh.normals, strict=True):
                    a, b, c = (mesh.vertices[j] for j in indices)
                    area = cross(minus(b, a), minus(c, a))
                    self.assertGreater(dot(area, area), 1e-14)
                    self.assertGreater(dot(area, normal), 0)
                    volume += dot(a, area) / 6
                    for start, end in zip(indices, indices[1:] + indices[:1], strict=True):
                        edges[start, end] += 1
                        adjacency[start].add(end)
                self.assertGreater(volume, 0)
                self.assertTrue(all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items()))
                seen = set()
                todo = [0]
                while todo:
                    node = todo.pop()
                    if node not in seen:
                        seen.add(node)
                        todo.extend(adjacency[node] - seen)
                self.assertEqual(len(seen), len(mesh.vertices))

    def test_quantities_spacing_and_footprint(self) -> None:
        for placements, order, envelope in zip(SETS.values(), ORDERS, ENVELOPES, strict=True):
            self.assertEqual("".join(p.name[:2] for p in placements), order)
            boxes = [bounds(source(p.part).at(p)) for p in placements]
            for (lo, hi), (other, end) in combinations(boxes, 2):
                gap = max(max(lo[j] - end[j], other[j] - hi[j]) for j in (0, 1))
                self.assertGreaterEqual(gap, 8 - TOLERANCE)
            for axis, expected in enumerate(envelope):
                span = max(b[axis] for _, b in boxes) - min(a[axis] for a, _ in boxes)
                self.assertAlmostEqual(span, expected, delta=TOLERANCE)
            for lo, _ in boxes:
                self.assertAlmostEqual(lo[2], 0, delta=TOLERANCE)

    def test_stand_slot_width_pitch_and_count(self) -> None:
        # Project the slot's horizontal mouth onto the normal to its 10 degree slope.
        for part, count in [(4, 10), (6, 2)]:
            for rail in (4.6, 93.4):
                lips = sorted(
                    y
                    for x, y, z in source(part).vertices
                    if abs(x - rail) < TOLERANCE and abs(z - 21) < TOLERANCE
                )
                self.assertEqual(len(lips), 2 * count)
                for left, right in zip(lips[::2], lips[1::2], strict=True):
                    self.assertAlmostEqual(
                        (right - left) * math.cos(math.radians(10)), 2.25, delta=TOLERANCE
                    )
                for a, b in zip(lips[::2], lips[2::2]):
                    self.assertAlmostEqual(b - a, 10.5, delta=TOLERANCE)

    def test_original_stl_payloads(self) -> None:
        files = list((self.folder / "STL").glob("*/*.stl"))
        self.assertEqual(len(files), 21)
        for path in files:
            with self.subTest(file=path):
                data = path.read_bytes()
                self.assertEqual(data[:80].rstrip(), f"Tapofon / mm / {path.stem}".encode())
                reference = self.hashes[f"{path.parent.name}/{path.stem}"]
                self.assertEqual(sha256(data[80:]).hexdigest(), reference["stl_payload"])

    def test_3mf_coordinates_names_colors_and_order(self) -> None:
        for name, placements in SETS.items():
            path = self.folder / "3MF" / f"Tapofon-{name}.3mf"
            with ZipFile(path) as archive:
                self.assertEqual(len(archive.namelist()), 3)
                root = ET.fromstring(archive.read("3D/3dmodel.model"))
            self.assertEqual(root.get("unit"), "millimeter")
            self.assertFalse(root.findall(".//{*}metadata"))
            self.assertEqual(
                [x.get("displaycolor") for x in root.findall(".//{*}base")],
                [color for _, color in COLORS],
            )
            objects = root.findall(".//{*}object")
            self.assertEqual(
                [x.get("objectid") for x in root.findall(".//{*}item")],
                [x.get("id") for x in objects],
            )
            for obj, place in zip(objects, placements, strict=True):
                self.assertEqual(obj.get("name"), place.name)
                self.assertEqual(obj.get("pindex"), str(place.color))
                self.assertEqual(
                    model_hash(obj), self.hashes[f"{name}/{place.name}"]["3mf_triangles"]
                )

    def test_strict_lib3mf_import(self) -> None:
        wrapper = lib3mf.get_wrapper()
        for name, placements in SETS.items():
            model = wrapper.CreateModel()
            reader = model.QueryReader("3mf")
            reader.SetStrictModeActive(True)
            reader.ReadFromFile(str(self.folder / "3MF" / f"Tapofon-{name}.3mf"))
            self.assertEqual(reader.GetWarningCount(), 0)
            self.assertEqual(model.GetBuildItems().Count(), len(placements))
            objects = model.GetMeshObjects()
            names = []
            while objects.MoveNext():
                mesh = objects.GetCurrentMeshObject()
                self.assertTrue(mesh.IsManifoldAndOriented())
                names.append(mesh.GetName())
            self.assertEqual(names, [p.name for p in placements])

    def test_repeatable(self) -> None:
        with TemporaryDirectory() as second:
            export(Path(second))
            self.assertEqual(
                (self.folder / "SHA256SUMS").read_bytes(),
                (Path(second) / "SHA256SUMS").read_bytes(),
            )
