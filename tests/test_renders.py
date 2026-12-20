"""Check the published views without a renderer on the print builder."""

import struct
import unittest

from export import ROOT


class RenderTests(unittest.TestCase):
    def test_gallery(self) -> None:
        views = []
        for finish in ("petg", "wood"):
            relative = f"docs/renders/tapofon-{finish}.jpg"
            preview = "https://raw.githubusercontent.com/sawicki-maciej/tapofon-case/main/"
            with self.subTest(finish=finish):
                for name in ("README.md", "README.pl.md"):
                    self.assertIn(f"]({preview}{relative})", (ROOT / name).read_text("utf-8"))
                data = (ROOT / relative).read_bytes()
                views.append(data)
                self.assertEqual(data[:2], b"\xff\xd8")
                self.assertEqual(data[-2:], b"\xff\xd9")
                # A baseline JPEG stripped of APPn (EXIF/XMP) and comment segments.
                pos = 2
                dimensions = None
                while pos < len(data) - 4:
                    prefix, marker, size = struct.unpack_from(">BBH", data, pos)
                    self.assertEqual(prefix, 0xFF)
                    self.assertIn(marker, (0xDB, 0xC0, 0xC4, 0xDA))
                    self.assertGreaterEqual(size, 2)
                    self.assertLess(pos + 2 + size, len(data) - 2)
                    if marker == 0xC0:
                        dimensions = struct.unpack_from(">HH", data, pos + 5)
                    if marker == 0xDA:
                        break
                    pos += 2 + size
                else:
                    self.fail("Missing JPEG scan")
                self.assertEqual(dimensions, (1200, 1600))
        self.assertEqual(len(set(views)), 2)
