"""Optional analytic reconstruction of part 03, inferred from the R1 mesh in mm."""

import argparse
import math
import re
from dataclasses import dataclass, fields
from hashlib import sha256
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
PART = "03_Pierscien"


@dataclass(frozen=True)
class Dimensions:
    flange_diameter: float = 72.0
    flange_height: float = 1.6
    collar_diameter: float = 65.8
    bore_diameter: float = 61.6
    opening_diameter: float = 52.0
    height: float = 14.1
    lip_height: float = 2.5
    relief_width: float = 23.0
    relief_length: float = 61.0
    relief_depth: float = 3.4

    def validate(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{field.name} must be finite and positive")
        if (
            not self.opening_diameter
            < self.bore_diameter
            < self.collar_diameter
            < self.flange_diameter
        ):
            raise ValueError("Require opening < bore < collar < flange diameters")
        if not self.lip_height < self.relief_depth < self.height - self.flange_height:
            raise ValueError("The relief must cut through the lip and stop above the flange")
        if not self.relief_width < self.opening_diameter < self.relief_length < self.bore_diameter:
            raise ValueError("The rectangular cut must leave two opposing lip segments")
        diagonal = math.hypot(self.relief_width, self.relief_length)
        if not self.bore_diameter < diagonal < self.collar_diameter:
            raise ValueError("Relief corners must enter the bore wall without piercing the collar")


def ring(d: Dimensions = Dimensions()) -> cq.Solid:
    """Revolve the stepped section and cut the paired reliefs in one operation."""
    d.validate()
    flange, collar = d.flange_diameter / 2, d.collar_diameter / 2
    bore, opening = d.bore_diameter / 2, d.opening_diameter / 2
    shelf = d.height - d.lip_height
    section = [
        (bore, 0),
        (flange, 0),
        (flange, d.flange_height),
        (collar, d.flange_height),
        (collar, d.height),
        (opening, d.height),
        (opening, shelf),
        (bore, shelf),
    ]
    body = cq.Workplane("XZ").polyline(section).close().revolve(360, (0, 0), (0, 1))
    result = (
        body.faces(">Z")
        .workplane()
        .rect(d.relief_width, d.relief_length)
        .cutBlind(-d.relief_depth)
        .translate((flange, flange, 0))
    )
    solids = result.solids().vals()
    if len(solids) != 1 or not solids[0].isValid():
        raise ValueError("Expected one valid ring")
    return solids[0]


def write_model(folder: Path, d: Dimensions) -> None:
    solid = ring(d)
    folder.mkdir(parents=True, exist_ok=True)
    step = folder / f"{PART}.step"
    mesh = folder / f"{PART}.stl"
    solid.exportStep(str(step))
    # Remove workstation and timestamp fields from the STEP header.
    data, matches = re.subn(
        rb"FILE_NAME\(.*?\);",
        b"FILE_NAME('03_Pierscien.step','2000-01-01T00:00:00',(''),(''),'CadQuery','Tapofon','');",
        step.read_bytes(),
        count=1,
        flags=re.DOTALL,
    )
    if matches != 1:
        raise ValueError("Could not normalise STEP header")
    # OCCT increments the default product name for each export in a process.
    data, names = re.subn(rb"'Open CASCADE STEP translator [0-9.]+ [0-9]+'", b"'Tapofon 03'", data)
    if names != 2:
        raise ValueError("Unexpected STEP product metadata")
    step.write_bytes(data)
    if not solid.exportStl(
        str(mesh), tolerance=0.01, angularTolerance=0.08, relative=False, parallel=False
    ):
        raise ValueError("Could not export STL")
    header = b"Tapofon / mm / 03_Pierscien / experimental reconstruction".ljust(80)
    mesh.write_bytes(header + mesh.read_bytes()[80:])
    sums = "".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in (step, mesh))
    (folder / "SHA256SUMS").write_text(sums, encoding="ascii", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    for field in fields(Dimensions):
        parser.add_argument(
            "--" + field.name.replace("_", "-"),
            type=float,
            default=field.default,
            help=field.name.replace("_", " ") + " in mm",
        )
    args = parser.parse_args()
    try:
        write_model(ROOT / "build" / "ring", Dimensions(**vars(args)))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
