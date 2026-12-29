"""Verify committed branding exports without requiring a graphics tool in CI."""
import struct
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

BRANDING = Path(__file__).resolve().parents[1] / "assets" / "branding"


class PluginBrandingTests(unittest.TestCase):
    def test_png_exports_have_expected_square_dimensions(self):
        for side in (16, 24, 32, 48, 64, 128, 256, 512):
            with self.subTest(side=side):
                data = (BRANDING / f"icon-{side}.png").read_bytes()
                self.assertEqual(b"\x89PNG\r\n\x1a\n", data[:8])
                self.assertEqual(b"IHDR", data[12:16])
                self.assertEqual((side, side), struct.unpack(">II", data[16:24]))

    def test_svg_masters_have_square_viewboxes(self):
        for name in ("icon.svg", "icon-compact.svg", "icon-micro.svg"):
            with self.subTest(name=name):
                svg = ET.parse(BRANDING / name).getroot()
                self.assertEqual("{http://www.w3.org/2000/svg}svg", svg.tag)
                title = svg.find("{http://www.w3.org/2000/svg}title")
                self.assertIsNotNone(title)
                self.assertTrue(title.text.startswith("EngCraft "))
                _, _, width, height = map(float, svg.get("viewBox").split())
                self.assertGreater(width, 0)
                self.assertEqual(width, height)


if __name__ == "__main__":
    unittest.main()
