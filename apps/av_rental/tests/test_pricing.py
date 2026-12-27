"""Unit tests for AV dry-hire pricing rules. No Frappe runtime required."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import domain, pricing


class PricingTest(unittest.TestCase):
    def test_hire_days_rounds_up_minimum_one(self):
        self.assertEqual(pricing.hire_days("2026-11-12 09:00:00", "2026-11-12 18:00:00"), 1)
        self.assertEqual(pricing.hire_days("2026-11-12 09:00:00", "2026-11-13 10:00:00"), 2)
        self.assertEqual(pricing.hire_days("2026-11-12 09:00:00", "2026-11-14 18:00:00"), 3)

    def test_charge_factors_across_profiles(self):
        self.assertEqual(pricing.charge_factor(1, pricing.PROFILE_3_DAY_WEEK), 1.0)
        self.assertEqual(pricing.charge_factor(2, pricing.PROFILE_3_DAY_WEEK), 1.5)
        self.assertEqual(pricing.charge_factor(3, pricing.PROFILE_3_DAY_WEEK), 2.0)
        self.assertEqual(pricing.charge_factor(5, pricing.PROFILE_3_DAY_WEEK), 3.0)
        self.assertEqual(pricing.charge_factor(7, pricing.PROFILE_3_DAY_WEEK), 3.0)
        self.assertEqual(pricing.charge_factor(9, pricing.PROFILE_3_DAY_WEEK), 4.0)

        self.assertEqual(pricing.charge_factor(5, pricing.PROFILE_LINEAR), 5.0)

        self.assertEqual(pricing.charge_factor(3, pricing.PROFILE_WEEKEND), 1.0)
        self.assertEqual(pricing.charge_factor(6, pricing.PROFILE_WEEKEND), 2.5)
        self.assertEqual(pricing.charge_factor(9, pricing.PROFILE_WEEKEND), 3.5)

    def test_line_charge_consumable_and_discount(self):
        res = pricing.line_charge(
            4,
            50.0,
            "2026-11-12 09:00:00",
            "2026-11-16 09:00:00",
            discount_pct=10.0,
            profile=pricing.PROFILE_3_DAY_WEEK,
        )
        self.assertEqual(res["days"], 4)
        self.assertEqual(res["charge_days"], 3.0)
        self.assertEqual(res["gross"], 600.0)
        self.assertEqual(res["discount_amount"], 60.0)
        self.assertEqual(res["net_total"], 540.0)

        cons = pricing.line_charge(
            10,
            12.0,
            "2026-11-12 09:00:00",
            "2026-11-20 09:00:00",
            is_consumable=True,
        )
        self.assertEqual(cons["charge_days"], 1.0)
        self.assertEqual(cons["net_total"], 120.0)

    def test_extension_charge_and_project_financials(self):
        line = {
            "name": "RL-1",
            "gear_list": "FOH",
            "item_code": "WASH-AURA",
            "item_name": "Moving Head Wash",
            "qty": 8,
            "daily_rate": 45.0,
            "replacement_value": 1850.0,
            "discount_pct": 0.0,
            "planned_out": "2026-11-12 09:00:00",
            "planned_in": "2026-11-14 18:00:00",
        }
        events = [
            {"rental_line": "RL-1", "event_type": domain.EVENT_ISSUE, "qty": 8},
            {
                "rental_line": "RL-1",
                "event_type": domain.EVENT_EXTEND,
                "qty": 6,
                "extended_until": "2026-11-17 18:00:00",
            },
            {"rental_line": "RL-1", "event_type": domain.EVENT_MISSING, "qty": 1},
        ]
        tickets = [
            {
                "name": "GMT-1",
                "item_code": "WASH-AURA",
                "qty": 1,
                "repair_cost": 320.0,
                "billable_to_customer": 1,
                "issue_description": "Cracked lens",
            }
        ]
        summary = pricing.project_financials([line], events, maintenance_tickets=tickets)
        # Base: 3d -> factor 2.0 * 8 * 45 = 720
        self.assertEqual(summary["baseline_total"], 720.0)
        # Extended: 6d -> factor 3.0; extra = 1.0 * 6 * 45 = 270
        self.assertEqual(summary["extension_total"], 270.0)
        self.assertEqual(summary["damage_total"], 320.0)
        self.assertEqual(summary["missing_total"], 1850.0)
        self.assertEqual(summary["grand_total"], 3160.0)


if __name__ == "__main__":
    unittest.main()
