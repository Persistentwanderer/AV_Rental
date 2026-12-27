"""Unit tests for the sweep-line fleet availability engine. No Frappe runtime required."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import availability, domain


class AvailabilityTest(unittest.TestCase):
    def test_back_to_back_hires_do_not_double_count(self):
        bookings = [
            {
                "item_code": "WASH",
                "qty": 6,
                "start": "2026-11-12 09:00:00",
                "end": "2026-11-14 18:00:00",
                "project": "Show A",
            },
            {
                "item_code": "WASH",
                "qty": 6,
                "start": "2026-11-14 18:00:00",
                "end": "2026-11-16 18:00:00",
                "project": "Show B",
            },
        ]
        peak = availability.peak_demand_in_window(
            bookings,
            "2026-11-12 00:00:00",
            "2026-11-17 00:00:00",
        )
        self.assertEqual(peak["peak_qty"], 6.0)

    def test_buffers_and_extensions_create_overlap(self):
        line = {
            "name": "L1",
            "qty": 8,
            "planned_out": "2026-11-12 09:00:00",
            "planned_in": "2026-11-14 18:00:00",
        }
        events = [
            {
                "rental_line": "L1",
                "event_type": domain.EVENT_EXTEND,
                "qty": 8,
                "extended_until": "2026-11-17 18:00:00",
            }
        ]
        start, end = availability.effective_booking_window(line, events, prep_hours=12, turnaround_hours=6)
        self.assertEqual(start.strftime("%Y-%m-%d %H:%M:%S"), "2026-11-11 21:00:00")
        self.assertEqual(end.strftime("%Y-%m-%d %H:%M:%S"), "2026-11-18 00:00:00")

    def test_quarantine_and_subhire_availability_rows(self):
        items = [
            {"item_code": "WASH", "item_name": "Moving Head Wash"},
            {"item_code": "SPOT", "item_name": "Moving Head Spot"},
        ]
        owned = {"WASH": 10, "SPOT": 10}
        quarantined = {"WASH": 2}
        bookings = [
            {
                "item_code": "WASH",
                "qty": 6,
                "start": "2026-11-12 09:00:00",
                "end": "2026-11-15 18:00:00",
                "project": "Festival A",
            },
            {
                "item_code": "WASH",
                "qty": 5,
                "start": "2026-11-13 09:00:00",
                "end": "2026-11-16 18:00:00",
                "project": "Corporate B",
            },
            {
                "item_code": "SPOT",
                "qty": 4,
                "start": "2026-11-12 09:00:00",
                "end": "2026-11-15 18:00:00",
                "project": "Festival A",
            },
        ]
        subhires = [
            {
                "item_code": "WASH",
                "qty": 2,
                "status": "Confirmed",
                "needed_from": "2026-11-13 00:00:00",
                "needed_until": "2026-11-16 00:00:00",
            },
            {
                "item_code": "WASH",
                "qty": 5,
                "status": "Requested",  # not yet confirmed; must not count as supply
                "needed_from": "2026-11-13 00:00:00",
                "needed_until": "2026-11-16 00:00:00",
            },
        ]
        rows = availability.availability_rows(
            items,
            owned,
            bookings,
            subhires,
            quarantined,
            "2026-11-12 00:00:00",
            "2026-11-17 00:00:00",
        )
        by_item = {row["item_code"]: row for row in rows}
        # WASH: owned 10 - quarantined 2 = 8 net fleet + 2 confirmed subhire = 10 supply; peak 11 -> shortage 1
        self.assertEqual(by_item["WASH"]["net_fleet_qty"], 8.0)
        self.assertEqual(by_item["WASH"]["subhire_qty"], 2.0)
        self.assertEqual(by_item["WASH"]["committed_qty"], 11.0)
        self.assertEqual(by_item["WASH"]["shortage_qty"], 1.0)
        self.assertEqual(by_item["WASH"]["available_qty"], -1.0)

        shortages = availability.availability_rows(
            items,
            owned,
            bookings,
            subhires,
            quarantined,
            "2026-11-12 00:00:00",
            "2026-11-17 00:00:00",
            shortages_only=True,
        )
        self.assertEqual([r["item_code"] for r in shortages], ["WASH"])

    def test_booking_qty_handles_returned_and_consumable(self):
        line = {"name": "L1", "qty": 4, "is_consumable": 0}
        self.assertEqual(availability.booking_qty(line, []), 4.0)
        events = [
            {"rental_line": "L1", "event_type": domain.EVENT_ISSUE, "qty": 4},
            {"rental_line": "L1", "event_type": domain.EVENT_RETURN, "qty": 4},
        ]
        self.assertEqual(availability.booking_qty(line, events), 0.0)
        self.assertEqual(availability.booking_qty({"name": "C1", "qty": 10, "is_consumable": 1}, []), 0.0)


if __name__ == "__main__":
    unittest.main()
