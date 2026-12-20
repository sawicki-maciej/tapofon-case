"""Export OpenSCAD candidates independently of dist and verify the actual STL bytes."""

import argparse
import math
import struct
import subprocess
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from export import PARTS, ROOT, STL_FACE, Mesh, Point, source
from tests.test_print import bounds, check_slots, check_solid, minus

MODELS = {
    3: "03_ring.scad",
    5: "05_connector.scad",
    4: "04_stand.scad",
    6: "06_sample.scad",
    1: "01_lower.scad",
    2: "02_upper.scad",
}
SPAN_MM = 0.01
VOLUME_FRACTION = 0.005
SURFACE_MM = 0.05
BUILD = ROOT / "build"
CHECKER = BUILD / "surface"


def order_facets(path: Path) -> None:
    """OpenSCAD can enumerate identical facets in different orders across hosts."""
    data = path.read_bytes()
    size = STL_FACE.size
    facets = sorted(data[i : i + size] for i in range(84, len(data), size))
    path.write_bytes(data[:84] + b"".join(facets))


def read_stl(path: Path) -> Mesh:
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    if not count or len(data) != 84 + STL_FACE.size * count:
        raise ValueError(f"Truncated or empty STL {path}")
    ids: dict[Point, int] = {}
    normals = []
    faces = []
    for row in STL_FACE.iter_unpack(data[84:]):
        if not all(map(math.isfinite, row)):
            raise ValueError("Non-finite STL coordinate")
        normals.append(row[:3])
        faces.append(tuple(ids.setdefault(row[i : i + 3], len(ids)) for i in (3, 6, 9)))
    return Mesh(tuple(ids), tuple(normals), tuple(faces))


def triangles(mesh: Mesh) -> str:
    return (
        str(len(mesh.faces))
        + "\n"
        + "".join(
            " ".join(str(x) for i in face for x in mesh.vertices[i]) + "\n" for face in mesh.faces
        )
    )


def compare_faces(reference: str, candidate: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [CHECKER],
        input=f"{SURFACE_MM}\n{reference}{candidate}",
        text=True,
        stdout=subprocess.PIPE,
        check=False,
    )


def test_checker() -> None:
    # Same footprint and vertices, different diagonals. The discrepancy lies inside.
    flat = "2\n0 0 0  4 0 0  4 4 0\n0 0 0  4 4 0  0 4 0\n"
    other = "2\n0 0 0  4 0 0  0 4 0\n4 4 0  0 4 0  4 0 0\n"
    half = "1\n0 0 0  4 0 0  0 4 0\n"
    case = unittest.TestCase()
    case.assertEqual(compare_faces(flat, other).returncode, 0)
    for offset, code in [(0.049, 0), (0.051, 1)]:
        shifted = f"1\n0 0 {offset}  4 0 {offset}  0 4 {offset}\n"
        case.assertEqual(compare_faces(half, shifted).returncode, code)
    case.assertEqual(
        compare_faces(flat.replace("4 4 0", "4 4 1"), other.replace("4 4 0", "4 4 1")).returncode, 1
    )
    for result in (compare_faces(flat, half), compare_faces(half, flat)):
        case.assertEqual(result.returncode, 1)
        case.assertEqual(result.stdout.count("uncovered"), 1)


def verify(part: int, path: Path) -> str:
    case = unittest.TestCase()
    reference = source(part)
    candidate = read_stl(path)
    ref_volume = check_solid(case, reference)
    volume = check_solid(case, candidate)
    if part in (4, 6):
        check_slots(case, candidate, {4: 10, 6: 2}[part])
    lo, hi = bounds(reference)
    low, high = bounds(candidate)
    error = max(abs(x - y) for x, y in zip(minus(hi, lo), minus(high, low), strict=True))
    delta = abs(volume / ref_volume - 1)
    result = compare_faces(triangles(reference), triangles(candidate))
    report = (
        f"{path.stem} | span error {error:.8f} mm | volume error {delta:.8%}\n"
        f"R1 bounds {lo} to {hi}, candidate {low} to {high}\n" + result.stdout
    )
    print(report, flush=True)
    case.assertEqual(result.returncode, 0)
    case.assertLessEqual(error, SPAN_MM)
    for x, y in zip(lo + hi, low + high, strict=True):
        case.assertAlmostEqual(x, y, delta=SPAN_MM)
    case.assertLessEqual(delta, VOLUME_FRACTION)
    return report


def main() -> None:
    if set(MODELS) != set(range(1, len(PARTS) + 1)):
        raise ValueError("Every R1 part must have a candidate")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="*", type=int, metavar="PART")
    selection = parser.parse_args().parts
    parts = selection or list(MODELS)
    if not set(parts) <= MODELS.keys():
        parser.error(f"Choose from {list(MODELS)}")
    BUILD.mkdir(exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            ROOT / "tests/surface.cpp",
            "-o",
            CHECKER,
        ],
        check=True,
    )
    test_checker()
    with TemporaryDirectory(dir=BUILD) as tmp:
        folder = Path(tmp)
        reports = []
        for part in parts:
            path = folder / (PARTS[part - 1] + ".stl")
            subprocess.run(
                [ROOT / "scripts/openscad", "-o", path, ROOT / "cad" / MODELS[part]], check=True
            )
            order_facets(path)
            reports.append(verify(part, path))
        (folder / "comparison.txt").write_text("\n".join(reports))
        sums = "".join(
            f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(folder.iterdir())
        )
        (folder / "SHA256SUMS").write_text(sums)
        dest = BUILD / ("selection" if selection else "candidates")
        dest.mkdir(exist_ok=True)
        for old in dest.glob("*.stl"):
            old.unlink()
        for p in folder.iterdir():
            p.replace(dest / p.name)


if __name__ == "__main__":
    main()
