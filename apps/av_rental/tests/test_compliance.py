"""Unit tests for COI, damage waiver, deposit, payload, safety inspection, and ATA Carnet rules."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import compliance, domain


class ComplianceTest(unittest.TestCase):
    def setUp(self):
        self.gear_lists = [
            {"name": "GL-TRUCK", "list_name": "Truck A", "parent_gear_list": None, "vehicle_ref": "VAN-01", "max_payload_kg": 100.0},
            {"name": "GL-FOH", "list_name": "FOH", "parent_gear_list": "GL-TRUCK", "vehicle_ref": "", "max_payload_kg": 0.0},
        ]
        self.lines = [
            {
                "name": "RL-1",
                "gear_list": "GL-FOH",
                "item_code": "LT-ARRI-S60C",
                "item_name": "ARRI SkyPanel S60-C",
                "qty": 2,
                "unit_weight_kg": 20.0,
                "replacement_value": 5000.0,
                "is_consumable": 0,
                "serial_no": "S60-01, S60-02",
                "brand": "ARRI",
            },
            {
                "name": "RL-2",
                "gear_list": "GL-FOH",
                "item_code": "CON-GAFFER",
                "item_name": "Gaffer Tape",
                "qty": 10,
                "unit_weight_kg": 0.5,
                "replacement_value": 15.0,
                "is_consumable": 1,
                "brand": "ProGaff",
            },
        ]

    def test_coi_states_and_damage_waiver(self):
        base_proj = {"planned_end": "2026-12-30", "estimated_hire_total": 1000.0}

        missing = compliance.evaluate_coi(base_proj, self.lines, as_of="2026-12-20")
        self.assertEqual(missing["status"], compliance.COI_MISSING)
        self.assertTrue(missing["blocking"])
        self.assertEqual(missing["replacement_at_risk"], 10000.0)

        waived = compliance.evaluate_coi({**base_proj, "damage_waiver_pct": 10.0}, self.lines, as_of="2026-12-20")
        self.assertEqual(waived["status"], compliance.COI_WAIVED)
        self.assertFalse(waived["blocking"])
        self.assertEqual(waived["damage_waiver_amount"], 100.0)

        expired = compliance.evaluate_coi(
            {**base_proj, "coi_policy_number": "POL-1", "coi_coverage_limit": 20000.0, "coi_expiry_date": "2026-12-25"},
            self.lines,
            as_of="2026-12-20",
        )
        self.assertEqual(expired["status"], compliance.COI_EXPIRED)
        self.assertTrue(expired["blocking"])

        underinsured = compliance.evaluate_coi(
            {**base_proj, "coi_policy_number": "POL-1", "coi_coverage_limit": 4000.0, "coi_expiry_date": "2027-01-31"},
            self.lines,
            as_of="2026-12-20",
        )
        self.assertEqual(underinsured["status"], compliance.COI_UNDERINSURED)
        self.assertTrue(underinsured["blocking"])
        self.assertEqual(underinsured["coverage_shortfall"], 6000.0)

        valid = compliance.evaluate_coi(
            {**base_proj, "coi_policy_number": "POL-1", "coi_coverage_limit": 15000.0, "coi_expiry_date": "2027-01-31"},
            self.lines,
            as_of="2026-12-20",
        )
        self.assertEqual(valid["status"], compliance.COI_VALID)
        self.assertFalse(valid["blocking"])

        with self.assertRaises(domain.DomainError):
            compliance.evaluate_coi({**base_proj, "damage_waiver_pct": 120.0}, self.lines, as_of="2026-12-20")

    def test_deposit_evaluation(self):
        self.assertFalse(compliance.evaluate_deposit({})["blocking"])
        unpaid = compliance.evaluate_deposit({"security_deposit_required": 500, "security_deposit_received": 0})
        self.assertEqual(unpaid["status"], compliance.DEPOSIT_UNPAID)
        self.assertTrue(unpaid["blocking"])
        partial = compliance.evaluate_deposit({"security_deposit_required": 500, "security_deposit_received": 200})
        self.assertEqual(partial["status"], compliance.DEPOSIT_PARTIAL)
        self.assertEqual(partial["shortfall"], 300.0)
        self.assertTrue(partial["blocking"])
        held = compliance.evaluate_deposit({"security_deposit_required": 500, "security_deposit_received": 500})
        self.assertEqual(held["status"], compliance.DEPOSIT_HELD)
        self.assertFalse(held["blocking"])
        with self.assertRaises(domain.DomainError):
            compliance.evaluate_deposit({"security_deposit_required": -100})

    def test_vehicle_payload_checks(self):
        ok_checks = compliance.evaluate_vehicle_payload(self.gear_lists, self.lines)
        self.assertEqual(len(ok_checks), 1)
        self.assertEqual(ok_checks[0]["total_weight_kg"], 45.0)
        self.assertFalse(ok_checks[0]["blocking"])

        heavy_lists = [{**self.gear_lists[0], "max_payload_kg": 40.0}, self.gear_lists[1]]
        over = compliance.evaluate_vehicle_payload(heavy_lists, self.lines)
        self.assertEqual(over[0]["status"], "Overweight")
        self.assertEqual(over[0]["overweight_kg"], 5.0)
        self.assertTrue(over[0]["blocking"])

    def test_unit_inspection_and_aggregate_compliance(self):
        current = compliance.evaluate_unit_inspection(
            {"unit_code": "U-1", "inspection_type": "PAT Electrical", "last_inspection_date": "2026-12-01", "inspection_interval_days": 180},
            as_of="2026-12-20",
        )
        self.assertEqual(current["status"], compliance.INSPECTION_CURRENT)
        self.assertFalse(current["blocking"])

        due_soon = compliance.evaluate_unit_inspection(
            {"unit_code": "U-2", "inspection_type": "PAT Electrical", "next_inspection_due": "2026-12-30"},
            as_of="2026-12-20",
        )
        self.assertEqual(due_soon["status"], compliance.INSPECTION_DUE_SOON)
        self.assertFalse(due_soon["blocking"])

        overdue = compliance.evaluate_unit_inspection(
            {"unit_code": "U-3", "inspection_type": "Drone Airworthiness", "next_inspection_due": "2026-12-10"},
            as_of="2026-12-20",
        )
        self.assertEqual(overdue["status"], compliance.INSPECTION_OVERDUE)
        self.assertTrue(overdue["blocking"])

        failed = compliance.evaluate_unit_inspection(
            {"unit_code": "U-4", "inspection_type": "PAT Electrical", "inspection_status": "Failed"},
            as_of="2026-12-20",
        )
        self.assertEqual(failed["status"], compliance.INSPECTION_FAILED)
        self.assertTrue(failed["blocking"])

        agg_fail = compliance.assess_project_compliance(
            {"planned_end": "2026-12-30", "security_deposit_required": 500},
            self.gear_lists,
            self.lines,
            units=[{"unit_code": "U-3", "next_inspection_due": "2026-12-10"}],
            as_of="2026-12-20",
        )
        self.assertFalse(agg_fail["passed"])
        self.assertEqual(len(agg_fail["blocking_issues"]), 3)

        agg_pass = compliance.assess_project_compliance(
            {
                "planned_end": "2026-12-30",
                "coi_policy_number": "POL-OK",
                "coi_coverage_limit": 25000,
                "coi_expiry_date": "2027-06-01",
            },
            self.gear_lists,
            self.lines,
            units=[{"unit_code": "U-1", "next_inspection_due": "2027-05-01"}],
            as_of="2026-12-20",
        )
        self.assertTrue(agg_pass["passed"])
        self.assertEqual(agg_pass["blocking_issues"], [])

    def test_carnet_manifest_excludes_consumables_and_reconciles_totals(self):
        manifest = compliance.build_carnet_manifest(
            {"name": "RP-2026-0001", "project_title": "Berlin Shoot", "customer": "Studio X", "currency": "EUR"},
            self.gear_lists,
            self.lines,
            brand_countries={"ARRI": "Germany"},
        )
        self.assertEqual(len(manifest["rows"]), 1)
        row = manifest["rows"][0]
        self.assertEqual(row["country_of_origin"], "Germany")
        self.assertEqual(row["total_weight_kg"], 40.0)
        self.assertEqual(row["total_value"], 10000.0)
        self.assertEqual(manifest["totals"]["total_qty"], 2.0)
        self.assertEqual(manifest["totals"]["total_declared_value"], 10000.0)


if __name__ == "__main__":
    unittest.main()
