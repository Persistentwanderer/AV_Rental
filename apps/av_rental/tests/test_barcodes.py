"""Unit tests for automatic barcode generation, scan parsing, and Code 128B SVG output."""

from __future__ import annotations

import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import barcodes


class BarcodesTest(unittest.TestCase):
    def test_deterministic_generation_and_checksum(self):
        item_bc = barcodes.generate_item_barcode("LT-ARRI-S60C")
        ser_bc = barcodes.generate_serial_barcode("S60C-01")
        cmp_bc = barcodes.generate_component_barcode("S60C-01", "PSU", index=1)
        lst_bc = barcodes.generate_list_barcode("GL-2026-00001")

        self.assertEqual(item_bc, barcodes.generate_item_barcode("LT-ARRI-S60C"))
        self.assertTrue(item_bc.startswith("AVR-ITM-LT-ARRI-S60C-"))
        self.assertTrue(ser_bc.startswith("AVR-SER-S60C-01-"))
        self.assertTrue(cmp_bc.startswith("AVR-CMP-S60C-01-PSU1-"))
        self.assertTrue(lst_bc.startswith("AVR-LST-GL-2026-00001-"))

        for code in (item_bc, ser_bc, cmp_bc, lst_bc):
            self.assertTrue(barcodes.verify_barcode_checksum(code), f"Checksum failed for {code}")

        tampered = item_bc[:-1] + ("0" if item_bc[-1] != "0" else "1")
        self.assertFalse(barcodes.verify_barcode_checksum(tampered))

    def test_parse_scan_code_handles_scanner_suffix_and_raw_vendor_codes(self):
        ser_bc = barcodes.generate_serial_barcode("ALEXA35-001")
        parsed = barcodes.parse_scan_code(f"  {ser_bc}\r\n")
        self.assertEqual(parsed["kind"], "serial")
        self.assertTrue(parsed["checksum_valid"])
        self.assertEqual(parsed["identifier"], "ALEXA35-001")

        raw = barcodes.parse_scan_code("012345678905\n")
        self.assertEqual(raw["kind"], "raw")
        self.assertIsNone(raw["checksum_valid"])
        self.assertEqual(raw["identifier"], "012345678905")

    def test_code128b_encoding_and_svg_validity(self):
        code = barcodes.generate_component_barcode("S60C-01", "HEAD", index=1)
        syms = barcodes.encode_code128b(code)
        self.assertEqual(syms[0], 104)  # Start B
        self.assertEqual(syms[-1], 106)  # Stop
        self.assertEqual(len(syms), len(code) + 3)

        svg = barcodes.render_code128_svg(
            code,
            caption="S60C-01-HEAD & <PSU>",
            subcaption="LED Panel Head | Home: S60C-01",
        )
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn(code, svg)
        self.assertGreater(svg.count("<rect "), 20)


if __name__ == "__main__":
    unittest.main()
