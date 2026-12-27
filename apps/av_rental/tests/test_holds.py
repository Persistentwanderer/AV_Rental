"""Unit tests for temporary rental holds (pencils) and availability integration."""

from __future__ import annotations

import sys
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import availability, domain, holds


class HoldsEngineTest(unittest.TestCase):
    def test_is_hold_blocking_and_expired(self):
        as_of = "2026-08-01 12:00:00"
        first_active = {
            "name": "RH-2026-0001",
            "hold_priority": "1st Hold",
            "status": "Active",
            "expires_at": "2026-08-02 12:00:00",
        }
        first_challenged = {
            "name": "RH-2026-0002",
            "hold_priority": "1st Hold",
            "status": "Challenged",
            "expires_at": "2026-08-01 18:00:00",
        }
        second_active = {
            "name": "RH-2026-0003",
            "hold_priority": "2nd Hold",
            "status": "Active",
            "expires_at": "2026-08-03 12:00:00",
        }
        first_expired = {
            "name": "RH-2026-0004",
            "hold_priority": "1st Hold",
            "status": "Active",
            "expires_at": "2026-08-01 12:00:00",
        }
        first_released = {
            "name": "RH-2026-0005",
            "hold_priority": "1st Hold",
            "status": "Released",
            "expires_at": "2026-08-05 12:00:00",
        }
        first_converted = {
            "name": "RH-2026-0006",
            "hold_priority": "1st Hold",
            "status": "Converted",
            "expires_at": "2026-08-05 12:00:00",
        }

        self.assertTrue(holds.is_hold_blocking(first_active, as_of))
        self.assertTrue(holds.is_hold_blocking(first_challenged, as_of))
        self.assertFalse(holds.is_hold_blocking(second_active, as_of))
        self.assertFalse(holds.is_hold_blocking(first_expired, as_of))
        self.assertFalse(holds.is_hold_blocking(first_released, as_of))
        self.assertFalse(holds.is_hold_blocking(first_converted, as_of))

        stale = holds.find_expired_holds(
            [first_active, first_challenged, second_active, first_expired, first_released, first_converted],
            as_of,
        )
        self.assertEqual([h["name"] for h in stale], ["RH-2026-0004"])

    def test_challenge_plan_tightens_but_never_extends(self):
        now = "2026-08-01 10:00:00"
        long_hold = {
            "name": "RH-2026-0010",
            "hold_priority": "1st Hold",
            "status": "Active",
            "expires_at": "2026-08-04 10:00:00",
        }
        plan = holds.challenge_plan(long_hold, "Acme Pictures", now, challenge_hours=24)
        self.assertEqual(plan["status"], "Challenged")
        self.assertEqual(plan["challenged_by"], "Acme Pictures")
        self.assertEqual(plan["expires_at"], datetime(2026, 8, 2, 10, 0, 0))

        short_hold = {
            "name": "RH-2026-0011",
            "hold_priority": "1st Hold",
            "status": "Active",
            "expires_at": "2026-08-01 16:00:00",
        }
        plan_short = holds.challenge_plan(short_hold, "Acme Pictures", now, challenge_hours=24)
        self.assertEqual(plan_short["expires_at"], datetime(2026, 8, 1, 16, 0, 0))

        with self.assertRaises(domain.DomainError):
            holds.challenge_plan(
                {**long_hold, "hold_priority": "2nd Hold"},
                "Acme Pictures",
                now,
            )
        with self.assertRaises(domain.DomainError):
            holds.challenge_plan(
                {**long_hold, "status": "Released"},
                "Acme Pictures",
                now,
            )
        with self.assertRaises(domain.DomainError):
            holds.challenge_plan(
                {**long_hold, "expires_at": "2026-08-01 09:00:00"},
                "Acme Pictures",
                now,
            )

    def test_assess_hold_request_verdicts(self):
        as_of = "2026-08-01 09:00:00"
        owned = {"CAM-A": 2, "CAM-B": 2, "CAM-C": 2}
        confirmed = [
            {
                "item_code": "CAM-C",
                "qty": 2,
                "start": "2026-08-10 08:00:00",
                "end": "2026-08-12 18:00:00",
                "project": "Feature A",
            }
        ]
        existing_holds = [
            {
                "name": "RH-2026-0100",
                "customer": "Studio One",
                "hold_priority": "1st Hold",
                "status": "Active",
                "hold_start": "2026-08-10 08:00:00",
                "hold_end": "2026-08-12 18:00:00",
                "expires_at": "2026-08-03 09:00:00",
                "items": [{"item_code": "CAM-B", "qty": 2}],
            }
        ]

        res_avail = holds.assess_hold_request(
            [{"item_code": "CAM-A", "qty": 1}],
            owned,
            confirmed,
            existing_holds,
            [],
            {},
            "2026-08-10 08:00:00",
            "2026-08-12 18:00:00",
            as_of,
        )
        self.assertEqual(res_avail["recommended_priority"], "1st Hold")
        self.assertEqual(res_avail["items"][0]["verdict"], "available")

        res_challenge = holds.assess_hold_request(
            [{"item_code": "CAM-B", "qty": 1}],
            owned,
            confirmed,
            existing_holds,
            [],
            {},
            "2026-08-10 08:00:00",
            "2026-08-12 18:00:00",
            as_of,
        )
        self.assertEqual(res_challenge["recommended_priority"], "2nd Hold")
        self.assertEqual(res_challenge["items"][0]["verdict"], "challengeable")
        self.assertEqual(res_challenge["items"][0]["challengeable_holds"][0]["hold_name"], "RH-2026-0100")

        res_short = holds.assess_hold_request(
            [{"item_code": "CAM-C", "qty": 1}],
            owned,
            confirmed,
            existing_holds,
            [],
            {},
            "2026-08-10 08:00:00",
            "2026-08-12 18:00:00",
            as_of,
        )
        self.assertEqual(res_short["recommended_priority"], "Shortage")
        self.assertEqual(res_short["items"][0]["verdict"], "shortage")

    def test_availability_combines_holds_without_double_counting_non_overlapping(self):
        items = [{"item_code": "WASH-AURA", "item_name": "Aura Wash"}]
        owned = {"WASH-AURA": 4}
        bookings = [
            {
                "item_code": "WASH-AURA",
                "qty": 3,
                "start": "2026-08-10 08:00:00",
                "end": "2026-08-11 18:00:00",
                "project": "Show 1",
            }
        ]
        # Hold starts after Show 1 ends -> should NOT stack to 6!
        non_overlapping_holds = [
            {
                "name": "RH-2026-0200",
                "hold_priority": "1st Hold",
                "status": "Active",
                "hold_start": "2026-08-11 18:00:00",
                "hold_end": "2026-08-13 18:00:00",
                "expires_at": "2026-08-05 00:00:00",
                "items": [{"item_code": "WASH-AURA", "qty": 3}],
            }
        ]
        rows = availability.availability_rows(
            items,
            owned,
            bookings,
            [],
            {},
            "2026-08-10 00:00:00",
            "2026-08-14 00:00:00",
            holds=non_overlapping_holds,
            as_of="2026-08-01 12:00:00",
        )
        row = rows[0]
        self.assertEqual(row["committed_qty"], 3.0)
        self.assertEqual(row["held_qty"], 3.0)
        self.assertEqual(row["available_qty"], 1.0)
        self.assertEqual(row["available_after_holds_qty"], 1.0)
        self.assertEqual(row["shortage_incl_holds_qty"], 0.0)
        self.assertIn("RH-2026-0200", row["active_holds"])

        # Overlapping 1st Hold MUST combine with confirmed booking -> shortage_incl_holds = 2.
        overlapping_holds = [
            {
                "name": "RH-2026-0201",
                "hold_priority": "1st Hold",
                "status": "Challenged",
                "hold_start": "2026-08-11 08:00:00",
                "hold_end": "2026-08-12 18:00:00",
                "expires_at": "2026-08-05 00:00:00",
                "items": [{"item_code": "WASH-AURA", "qty": 3}],
            },
            # 2nd Hold and expired hold must be ignored.
            {
                "name": "RH-2026-0202",
                "hold_priority": "2nd Hold",
                "status": "Active",
                "hold_start": "2026-08-11 08:00:00",
                "hold_end": "2026-08-12 18:00:00",
                "expires_at": "2026-08-05 00:00:00",
                "items": [{"item_code": "WASH-AURA", "qty": 4}],
            },
            {
                "name": "RH-2026-0203",
                "hold_priority": "1st Hold",
                "status": "Active",
                "hold_start": "2026-08-11 08:00:00",
                "hold_end": "2026-08-12 18:00:00",
                "expires_at": "2026-08-01 00:00:00",
                "items": [{"item_code": "WASH-AURA", "qty": 4}],
            },
        ]
        rows_ov = availability.availability_rows(
            items,
            owned,
            bookings,
            [],
            {},
            "2026-08-10 00:00:00",
            "2026-08-14 00:00:00",
            holds=overlapping_holds,
            as_of="2026-08-01 12:00:00",
        )
        row_ov = rows_ov[0]
        self.assertEqual(row_ov["available_qty"], 1.0)
        self.assertEqual(row_ov["available_after_holds_qty"], -2.0)
        self.assertEqual(row_ov["shortage_incl_holds_qty"], 2.0)
        self.assertIn("RH-2026-0201", row_ov["active_holds"])
        self.assertNotIn("RH-2026-0202", row_ov["active_holds"])
        self.assertNotIn("RH-2026-0203", row_ov["active_holds"])

    def test_availability_backwards_compatible_without_holds(self):
        rows = availability.availability_rows(
            [{"item_code": "TUBE-LED", "item_name": "LED Tube"}],
            {"TUBE-LED": 6},
            [],
            [],
            {},
            "2026-08-10 00:00:00",
            "2026-08-12 00:00:00",
        )
        self.assertEqual(rows[0]["available_qty"], 6.0)
        self.assertEqual(rows[0]["held_qty"], 0.0)
        self.assertEqual(rows[0]["available_after_holds_qty"], 6.0)


if __name__ == "__main__":
    unittest.main()
