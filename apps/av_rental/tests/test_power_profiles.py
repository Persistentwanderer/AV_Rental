"""Power profile defaults, load-band mapping, and generator grounding kits."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental.catalog_connectors import connector_label
from av_rental.catalog_power_profiles import (
    DEFAULT_BANDS,
    connector_for_watts,
    feeder_for_watts,
    grounding_kit_warnings,
)
from av_rental.catalog_set_contents import set_contents_for
from av_rental import catalog_products


class PowerProfileTest(unittest.TestCase):
    def test_default_bands_and_profile_connectors(self):
        self.assertEqual(DEFAULT_BANDS["domestic_max_watts"], 2300.0)
        self.assertEqual(connector_for_watts(1800, "France/EU"), "SCHUKO")
        self.assertEqual(connector_for_watts(3000, "France/EU"), "CEE16-3P-230-6H")
        self.assertEqual(connector_for_watts(5000, "France/EU"), "CEE32-5P-400-6H")
        self.assertEqual(connector_for_watts(9000, "France/EU"), "CEE63-5P-400-6H")
        self.assertEqual(connector_for_watts(5000, "France/EU", long_run=True), "MAR-DSN3-32-5P")
        self.assertEqual(connector_for_watts(1800, "Ireland/UK"), "BS1363")
        self.assertEqual(connector_for_watts(1800, "US"), "NEMA-5-20")
        self.assertEqual(connector_for_watts(9000, "US"), "CAM16-SET")
        self.assertEqual(
            connector_for_watts(2500, "France/EU", bands={"domestic_max_watts": 2600}),
            "SCHUKO",
        )

    def test_feeder_follows_the_same_band(self):
        self.assertEqual(feeder_for_watts(1800, "France/EU"), "PW-CBL-SCHUKO-25M")
        self.assertEqual(feeder_for_watts(5000, "France/EU", long_run=True), "PW-CBL-MAR-DSN3-25M")
        products = catalog_products.product_map()
        self.assertIn("PW-CBL-SCHUKO-25M", products)
        self.assertIn("PW-CBL-MAR-DSN3-25M", products)

    def test_m18_uses_arri_published_currents_and_domestic_default(self):
        m18 = catalog_products.product_map()["LT-ARRI-M18"]
        self.assertEqual(m18["power_watts"], 1800.0)
        self.assertEqual(m18["current_230v_a"], 13.0)
        self.assertEqual(m18["current_120v_a"], 20.0)
        self.assertIn("arri.com", m18["power_draw_source_url"])
        self.assertEqual(m18["default_inlet_connector"], connector_label("SCHUKO"))
        self.assertEqual(m18["inlet_connector"], connector_label("SCHUKO"))
        self.assertNotIn("16A", m18["key_specs"])

    def test_lighting_fixtures_have_derived_inlets(self):
        products = catalog_products.product_map()
        lights = [p for p in products.values() if str(p.get("item_type") or "").startswith("LT-")]
        self.assertGreaterEqual(len(lights), 100)
        missing = [p["product_code"] for p in lights if float(p.get("power_watts") or 0) > 0 and not p.get("inlet_connector")]
        self.assertEqual(missing, [])

    def test_generator_kits_include_rod_lead_and_clamp(self):
        for code in ("PW-HND-EU22I", "PW-HND-EU30IS", "PW-HND-EU70IS", "CAT-HND-EU2200I", "CAT-HND-EU7000IS"):
            children = {row["component_product"] for row in set_contents_for(code)}
            self.assertEqual(children, {"PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP"}, code)
        lead = catalog_products.product_map()["PW-ETH-LEAD"]
        self.assertEqual(lead["cable_length_m"], 5.0)
        self.assertEqual(lead["conductor_section_mm2"], 6.0)
        warnings = grounding_kit_warnings(["PW-HND-EU70IS"])
        self.assertTrue(warnings)
        self.assertEqual(grounding_kit_warnings(["PW-HND-EU70IS", "PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP"]), [])
