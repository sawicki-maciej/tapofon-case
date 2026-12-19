# Working on Tapofon

Tapofon plays albums selected with NFC cards. The three repositories under
`sawicki-maciej` are `tapofon-pi5` (NixOS and Rust), `tapofon-paneld`
(knob firmware and USB protocol), and `tapofon-case` (enclosure and stands).

- Use English for code, comments, commits and documentation. Update the linked
  Polish README with changes to the English instructions. The display is Polish.
- Never commit household data, logs with identifiers, private keys, credentials,
  factory backups or build products. Use `nas.example`, `192.0.2.0/24`,
  `00:00:5E:00:53:xx` and conspicuously synthetic UIDs. Keep state off Git
  and out of the Nix store. Review staged files and run the secret scan.
- Keep commits small, with imperative subjects and a reason. Pin build inputs
  and Actions by version or digest and update pins independently. CI uses
  read-only permissions and produces artifacts with SHA-256 checksums.
- Obtain maintainer approval before changing the protocol, pin assignments,
  geometry, licensing, adding a new dependency licence, changing these rules,
  or publishing a release. Record unresolved gaps in issues.
- Record revision, tools, environment and results. Distinguish compilation,
  simulations and physical checks. The prototype is unverified on hardware.

## Enclosure and stands

Run from the root with the Python environment in the README.

```sh
python -m ruff check .
python -m unittest discover -s tests
python export.py
```

- The six text meshes are the reference recovered from the print sets. Preserve
  part numbers 01–06, file names, millimetres, topology and placement. Keep
  exports deterministic. Change a part only with a revision and a changelog
  entry. Do not claim to have parametric originals.
- Use typed Python, named dimensions and clearances. Keep assumptions and
  measurements distinct. For future parametric work pin the CAD kernel, use
  one function per solid and compare against this baseline before adoption.
- Validate each mesh as one closed, oriented, positive-volume component
  without degenerate faces. Check bounds, slots, quantities, spacing, 3MF
  round trips and metadata. Preserve the separate ring, screw access, air
  path, antenna clearance, cable routing and print orientation. Test assembly
  collisions when assembly geometry is available.
- Strip identifying metadata and local paths from exports, photos and renders.
  Print fit pieces first. Record date, part revision, material, settings, fit,
  NFC range, thermal and radio results in docs/ after physical tests.
