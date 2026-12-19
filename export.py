"""Produce the original Tapofon print layouts from indexed text meshes, in mm."""

import struct
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
PARTS = ("01_Dol", "02_Gora", "03_Pierscien", "04_Stojak10", "05_Lacznik", "06_Probka_2_sloty")
COLORS = (("Deep green", "#19524EFF"), ("Ivory", "#F1E4CEFF"), ("Copper", "#CC713EFF"))
Point = tuple[float, float, float]
Triangle = tuple[int, int, int]
F32 = struct.Struct("<f")
STL_FACE = struct.Struct("<12fH")
MICRO = 1_000_000


@dataclass(frozen=True)
class Placement:
    part: int
    x: int
    y: int
    copy: int = 0

    @property
    def name(self) -> str:
        suffix = f"_{self.copy}" if self.copy else ""
        return PARTS[self.part - 1] + suffix

    @property
    def color(self) -> int:
        return {2: 1, 3: 2}.get(self.part, 0)


SHELLS = (Placement(1, 4, 4), Placement(2, 202, 4))
SETS = {
    "A_Zrzut_5_plikow": (
        *SHELLS,
        Placement(3, 4, 198),
        Placement(5, 190, 198),
        Placement(6, 84, 198),
    ),
    "B_Zestaw_10_kart": (*SHELLS, Placement(3, 110, 198), Placement(4, 4, 198)),
    "C_Zestaw_20_kart": (
        *SHELLS,
        Placement(3, 216, 198),
        Placement(4, 4, 198, 1),
        Placement(4, 110, 198, 2),
        Placement(5, 296, 198, 1),
        Placement(5, 316, 198, 2),
    ),
    "D_Proba_pasowania": (
        Placement(3, 4, 4),
        Placement(5, 84, 62, 1),
        Placement(5, 104, 62, 2),
        Placement(6, 84, 4, 1),
        Placement(6, 84, 33, 2),
    ),
}


@dataclass(frozen=True)
class Mesh:
    vertices: tuple[Point, ...]
    normals: tuple[Point, ...]
    faces: tuple[Triangle, ...]

    def at(self, place: Placement) -> "Mesh":
        coordinates = tuple((x + place.x, y + place.y, z) for x, y, z in self.vertices)
        return Mesh(coordinates, self.normals, self.faces)


@lru_cache
def source(part: int) -> Mesh:
    """Read the repository's OBJ subset with one explicit normal per triangle."""
    path = ROOT / "meshes" / (PARTS[part - 1] + ".obj")
    vertices: list[Point] = []
    normals: list[Point] = []
    faces: list[Triangle] = []
    for line in path.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        kind, a, b, c = line.split()
        if kind in {"v", "vn"}:
            values = vertices if kind == "v" else normals
            values.append((float(a), float(b), float(c)))
        elif kind == "f":
            indices = []
            for token in (a, b, c):
                vertex, normal = map(int, token.split("//"))
                if not 1 <= vertex <= len(vertices) or normal != len(faces) + 1:
                    raise ValueError(f"{path.name} has an invalid face index")
                indices.append(vertex - 1)
            faces.append((indices[0], indices[1], indices[2]))
        else:
            raise ValueError(f"Unsupported OBJ record {kind}")
    if not faces or len(normals) != len(faces):
        raise ValueError(f"Incomplete mesh in {path.name}")
    return Mesh(tuple(vertices), tuple(normals), tuple(faces))


def stl(name: str, mesh: Mesh) -> bytes:
    header = f"Tapofon / mm / {name}".encode("ascii").ljust(80)
    data = bytearray(header + struct.pack("<I", len(mesh.faces)))
    for normal, (a, b, c) in zip(mesh.normals, mesh.faces, strict=True):
        data.extend(
            STL_FACE.pack(*normal, *mesh.vertices[a], *mesh.vertices[b], *mesh.vertices[c], 0)
        )
    return bytes(data)


def coordinate(value: float) -> str:
    # Preserve the original 3MF writer's single-precision conversion
    # to six decimal places, including truncation after scaling.
    single = F32.unpack(F32.pack(value))[0]
    scaled = int(F32.unpack(F32.pack(single * MICRO))[0])
    return f"{scaled // MICRO}.{scaled % MICRO:06d}"


CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
RELATIONSHIPS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel0"
    Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""


def write_3mf(path: Path, objects: list[tuple[Placement, Mesh]]) -> None:
    xml = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            '<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
            'unit="millimeter" xml:lang="en-US">'
        ),
        '<resources><basematerials id="1">',
    ]
    for name, color in COLORS:
        xml.append(f'<base name="PETG {name}" displaycolor="{color}"/>')
    xml.append("</basematerials>")
    items = []
    for i, (place, mesh) in enumerate(objects, 2):
        xml.append(
            f'<object id="{i}" type="model" name="{place.name}" pid="1" pindex="{place.color}">'
        )
        xml.append("<mesh><vertices>")
        for point in mesh.vertices:
            x, y, z = map(coordinate, point)
            xml.append(f'<vertex x="{x}" y="{y}" z="{z}"/>')
        xml.append("</vertices><triangles>")
        for a, b, c in mesh.faces:
            xml.append(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>')
        xml.append("</triangles></mesh></object>")
        items.append(f'<item objectid="{i}"/>')
    xml.extend(["</resources><build>", *items, "</build></model>"])
    # A fixed ZIP timestamp and stored entries make repeated exports identical.
    with ZipFile(path, "w") as archive:
        archive.writestr(ZipInfo("[Content_Types].xml"), CONTENT_TYPES)
        archive.writestr(ZipInfo("_rels/.rels"), RELATIONSHIPS)
        archive.writestr(ZipInfo("3D/3dmodel.model"), "\n".join(xml))


def export(directory: Path) -> None:
    folder = directory / "3MF"
    folder.mkdir(parents=True, exist_ok=True)
    outputs = []
    for variant, placements in SETS.items():
        subset = directory / "STL" / variant
        subset.mkdir(parents=True, exist_ok=True)
        objects = []
        for place in placements:
            mesh = source(place.part).at(place)
            target = subset / f"{place.name}.stl"
            target.write_bytes(stl(place.name, mesh))
            outputs.append(target)
            objects.append((place, mesh))
        package = folder / f"Tapofon-{variant}.3mf"
        write_3mf(package, objects)
        outputs.append(package)
    for name in ("README.md", "README.pl.md", "LICENSE", "CHANGELOG.md", "docs/validation.md"):
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
        outputs.append(target)
    sums = "".join(
        f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(directory).as_posix()}\n"
        for p in sorted(outputs)
    )
    (directory / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    export(ROOT / "dist")
