"""Unit tests for composite sub-assemblies and Frankenstein kit rescue."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import assemblies, catalog_products, domain


def _make_s60_unit(unit_code: str, faulty_role: str | None = None) -> dict:
    comps = []
    for spec in catalog_products.assembly_template("LT-ARRI-S60C"):
        rc = spec["role_code"]
        comps.append(
            {
                "role_code": rc,
                "component_role": spec["component_role"],
                "component_serial_no": f"{unit_code}-{rc}",
                "home_unit": unit_code,
                "condition": assemblies.COMP_FAULTY if rc == faulty_role else assemblies.COMP_OPERATIONAL,
                "is_critical": spec["is_critical"],
            }
        )
    return {"unit_code": unit_code, "item_code": "LT-ARRI-S60C", "status": "Ready", "components": comps}


class AssembliesTest(unittest.TestCase):
    def test_intact_unit_has_empty_frankenstein_summary(self):
        unit = _make_s60_unit("S60C-00")
        roles = catalog_products.assembly_template("LT-ARRI-S60C")
        health = assemblies.evaluate_unit_health(unit, roles)
        self.assertTrue(health["is_ready"])
        self.assertEqual(health["status"], assemblies.UNIT_STATUS_READY)
        self.assertFalse(health["is_frankenstein"])
        self.assertEqual(health["provenance_summary"], "")

    def test_frankenstein_rescue_and_restore_lifecycle(self):
        roles = catalog_products.assembly_template("LT-ARRI-S60C")
        u1 = _make_s60_unit("S60C-01", faulty_role="PSU")
        u2 = _make_s60_unit("S60C-02", faulty_role="HEAD")

        # Before rescue, both units are unavailable.
        self.assertEqual(assemblies.effective_quarantined_units([u1, u2], roles), 2)

        cand = assemblies.find_frankenstein_candidates([u1, u2], roles)
        self.assertTrue(cand["can_assemble"])
        self.assertEqual(cand["recoverable_units"], 1)
        self.assertEqual(len(cand["plans"]), 1)

        plan = assemblies.build_frankenstein_plan(u1, [u2], roles)
        host = plan["host_unit"]
        donor = plan["donor_units"][0]

        self.assertEqual(host["status"], assemblies.UNIT_STATUS_READY)
        self.assertTrue(host["is_frankenstein"])
        self.assertIn("FRANKENSTEIN:", host["frankenstein_summary"])
        self.assertIn("S60C-02-PSU", host["frankenstein_summary"])
        self.assertIn("from S60C-02", host["frankenstein_summary"])
        self.assertEqual(donor["status"], assemblies.UNIT_STATUS_QUARANTINED)

        # After rescue, outage drops from 2 units -> 1 unit.
        self.assertEqual(assemblies.effective_quarantined_units([host, donor], roles), 1)

        # Restore once parts are repaired.
        restored = assemblies.build_restore_plan(host, [donor], roles)
        self.assertTrue(len(restored["returned_components"]) >= 1)
        self.assertFalse(restored["units"]["S60C-01"]["is_frankenstein"])
        self.assertEqual(restored["units"]["S60C-01"]["frankenstein_summary"], "")

    def test_frankenstein_plan_rejects_impossible_swap(self):
        roles = catalog_products.assembly_template("LT-ARRI-S60C")
        u1 = _make_s60_unit("S60C-03", faulty_role="PSU")
        u2 = _make_s60_unit("S60C-04", faulty_role="PSU")
        cand = assemblies.find_frankenstein_candidates([u1, u2], roles)
        self.assertFalse(cand["can_assemble"])
        with self.assertRaises(domain.DomainError):
            assemblies.build_frankenstein_plan(u1, [u2], roles)

    def test_composite_assemblies_cover_key_lighting_camera_drone_and_catering(self):
        pmap = catalog_products.product_map()
        for sku in (
            "LT-ARRI-S60C",
            "LT-APU-LS600DPRO",
            "LT-APU-F22C",
            "LT-LTG-LM2L",
            "LT-ARRI-M18",
            "LT-APU-100D",
            "LT-AST-TITAN-FP1",
            "LT-ETC-S4LED3",
            "LT-ROBE-SPIIDER",
            "CAM-ARRI-ALEXA35",
            "LNS-ARRI-SIGP-SET6",
            "LNS-COOKE-S4I-SET6",
            "SUP-DANA-DOLLY",
            "VD-TER-BOLT6-XT1500",
            "DRN-FRF-ALTAX",
            "DRN-DJI-X9AIR",
            "DRN-DJI-RCPLUS",
            "DRN-GRM-PIXYLR",
            "CAT-LMZ-LINEAMINI",
            "CAT-HND-EU2200I",
            "CAT-HND-EU7000IS",
            "CAT-DOM-CFX375DZ",
            "LOC-MOT-CP200D12",
            "LOC-PEP-BR1PRO5G",
            "LOC-JIF-J4000",
            "SUP-OCON-2575D",
            "SUP-SACH-AKTIV8",
            "SUP-MSE-DOORWAY",
            "EVF-ARRI-MVF2",
            "LNS-LAOWA-24PROBE",
            "LNS-ANG-EZ1-3090",
            "RIG-NAU-NAFX6",
            "GR-INOV-ECHO36",
        ):
            self.assertEqual(pmap[sku]["is_composite_unit"], 1, f"{sku} must be composite")
            self.assertGreaterEqual(len(pmap[sku]["assembly_components"]), 1)
        for atomic_sku in (
            "GR-KPO-SW10B",
            "MED-CODEX-2TB",
            "GR-MAN-1004BAC",
            "GR-MAN-035",
            "RIG-ARRI-DOVETAIL12",
            "CAT-YETI-TUNDRA110",
        ):
            self.assertEqual(pmap[atomic_sku]["is_composite_unit"], 0, f"{atomic_sku} should stay atomic")
            self.assertEqual(pmap[atomic_sku]["assembly_components"], [])
        self.assertGreaterEqual(len(catalog_products.COMPOSITE_ASSEMBLIES), 135)

    def test_atomic_component_item_payloads_are_hidden_from_sales(self):
        pmap = catalog_products.product_map()
        s60 = pmap["LT-ARRI-S60C"]
        self.assertEqual(
            catalog_products.atomic_component_item_code("LT-ARRI-S60C", "psu"),
            "CMP-LT-ARRI-S60C-PSU",
        )
        payloads = catalog_products.build_atomic_component_items(s60)
        self.assertEqual(len(payloads), len(s60["assembly_components"]))
        for p in payloads:
            self.assertTrue(p["item_code"].startswith("CMP-LT-ARRI-S60C-"))
            self.assertEqual(p["item_group"], "Internal Sub-Components")
            self.assertEqual(p["is_sales_item"], 0)
            self.assertEqual(p["is_stock_item"], 1)
            self.assertEqual(p["av_is_internal_component"], 1)
            self.assertEqual(p["av_parent_product_reference"], "LT-ARRI-S60C")


if __name__ == "__main__":
    unittest.main()
