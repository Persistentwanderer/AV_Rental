"""Unit tests for fleet utilization, ROI, payback, and buy-vs-sub-hire analytics."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import domain, utilization


class UtilizationTest(unittest.TestCase):
    def test_prorated_utilization_roi_and_buy_more_signals(self):
        items = [
            {"item_code": "CAM-A", "item_name": "Camera A", "brand": "ARRI", "av_gear_category": "Camera Bodies", "valuation_rate": 10000.0},
            {"item_code": "LNS-B", "item_name": "Lens B", "brand": "Cooke", "av_gear_category": "Cinema Lenses", "valuation_rate": 5000.0},
            {"item_code": "GR-C", "item_name": "Idle Stand", "brand": "Manfrotto", "av_gear_category": "Grip & Support", "valuation_rate": 200.0},
        ]
        owned = {"CAM-A": 2, "LNS-B": 1, "GR-C": 4}
        lines = [
            {
                "name": "RL-1",
                "item_code": "CAM-A",
                "qty": 2,
                "is_consumable": 0,
                "planned_out": "2026-11-01 00:00:00",
                "planned_in": "2026-11-21 00:00:00",
                "line_total": 4000.0,
                "replacement_value": 10000.0,
            },
            {
                "name": "RL-2",
                "item_code": "LNS-B",
                "qty": 1,
                "is_consumable": 0,
                "planned_out": "2026-11-01 00:00:00",
                "planned_in": "2026-11-16 00:00:00",
                "line_total": 1500.0,
                "replacement_value": 5000.0,
            },
        ]
        subhires = [
            {"item_code": "CAM-A", "qty": 1, "status": "Confirmed", "supplier_rate": 300.0, "needed_from": "2026-11-05 00:00:00", "needed_until": "2026-11-08 00:00:00"},
            {"item_code": "CAM-A", "qty": 1, "status": "Received", "supplier_rate": 300.0, "needed_from": "2026-11-12 00:00:00", "needed_until": "2026-11-15 00:00:00"},
        ]
        rows = utilization.compute_utilization_rows(
            items,
            owned,
            lines,
            events=[],
            subhires=subhires,
            window_start="2026-11-01 00:00:00",
            window_end="2026-12-01 00:00:00",
        )
        by_code = {r["item_code"]: r for r in rows}

        cam = by_code["CAM-A"]
        self.assertEqual(cam["hired_unit_days"], 40.0)
        self.assertAlmostEqual(cam["utilization_pct"], 66.7, places=1)
        self.assertEqual(cam["hire_revenue"], 4000.0)
        self.assertEqual(cam["roi_pct"], 20.0)
        self.assertEqual(cam["subhire_count"], 2)
        self.assertEqual(cam["recommendation"], "Buy More (Frequent Sub-Hire)")

        lens = by_code["LNS-B"]
        self.assertEqual(lens["utilization_pct"], 50.0)
        self.assertEqual(lens["recommendation"], "Healthy")

        idle = by_code["GR-C"]
        self.assertEqual(idle["utilization_pct"], 0.0)
        self.assertEqual(idle["recommendation"], "Underutilized (<20%)")

    def test_invalid_window_rejected(self):
        with self.assertRaises(domain.DomainError):
            utilization.compute_utilization_rows(
                [], {}, [], [], [], "2026-12-01 00:00:00", "2026-11-01 00:00:00"
            )


if __name__ == "__main__":
    unittest.main()
