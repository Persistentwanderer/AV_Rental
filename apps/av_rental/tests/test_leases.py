"""Lease availability and period billing. No Frappe runtime required."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import availability, leases


class LeaseEngineTest(unittest.TestCase):
    def test_monthly_periods_and_open_end_bill_started_periods_only(self):
        closed = leases.billing_periods(
            "2026-01-15 00:00:00",
            "2026-04-15 00:00:00",
            "Monthly",
            1000,
        )
        self.assertEqual(len(closed), 3)
        self.assertEqual(leases.period_cost("2026-01-15", "2026-04-15", "Monthly", 1000), 3000)

        open_rows = leases.billing_periods(
            "2026-01-01 00:00:00",
            None,
            "Monthly",
            500,
            as_of="2026-03-01 00:00:00",
        )
        self.assertEqual(len(open_rows), 2)
        self.assertEqual(open_rows[-1]["period_end"].isoformat(sep=" "), "2026-03-01 00:00:00")

    def test_weekly_four_weekly_and_show_rates(self):
        self.assertEqual(len(leases.billing_periods("2026-06-01", "2026-06-22", "Weekly", 100)), 3)
        self.assertEqual(len(leases.billing_periods("2026-06-01", "2026-07-27", "Four-weekly", 400)), 2)
        show = leases.billing_periods("2026-06-01", "2026-09-01", "Show or season", 12000)
        self.assertEqual(len(show), 1)
        self.assertEqual(show[0]["amount"], 12000)

    def test_leased_in_gear_is_available_for_the_term_and_gone_after_return_due(self):
        lease = {
            "name": "SLA-1",
            "status": "Confirmed",
            "start_date": "2026-03-01 08:00:00",
            "end_date": "2026-06-01 08:00:00",
            "items": [{"item_code": "DOLLY", "qty": 2, "serial_numbers": "CL-1\nCL-2"}],
        }
        supply = leases.supply_rows([lease])
        during = availability.availability_rows(
            [{"item_code": "DOLLY", "item_name": "Dolly"}],
            {"DOLLY": 0},
            [],
            supply,
            {},
            "2026-03-10 00:00:00",
            "2026-03-11 00:00:00",
        )
        self.assertEqual(during[0]["available_qty"], 2)
        self.assertEqual(during[0]["subhire_qty"], 2)

        after = availability.availability_rows(
            [{"item_code": "DOLLY", "item_name": "Dolly"}],
            {"DOLLY": 0},
            [],
            supply,
            {},
            "2026-06-01 08:00:00",
            "2026-06-02 08:00:00",
        )
        self.assertEqual(after[0]["available_qty"], 0)
        self.assertEqual(after[0]["subhire_qty"], 0)

    def test_draft_lease_does_not_add_supply_and_open_lease_stays_until_returned(self):
        draft = leases.supply_rows(
            [{"status": "Draft", "start_date": "2026-01-01", "items": [{"item_code": "CRANE", "qty": 1}]}]
        )
        self.assertEqual(draft, [])
        open_lease = {
            "status": "Received",
            "start_date": "2026-01-01 00:00:00",
            "end_date": "",
            "items": [{"item_code": "CRANE", "qty": 1}],
        }
        supply = leases.supply_rows([open_lease])
        rows = availability.availability_rows(
            [{"item_code": "CRANE", "item_name": "Crane"}],
            {"CRANE": 0},
            [],
            supply,
            {},
            "2027-01-01 00:00:00",
            "2027-01-02 00:00:00",
        )
        self.assertEqual(rows[0]["available_qty"], 1)
        open_lease["returned_at"] = "2026-12-01 00:00:00"
        open_lease["status"] = "Received"
        returned = leases.supply_rows([open_lease])
        self.assertEqual(returned[0]["needed_until"].isoformat(sep=" "), "2026-12-01 00:00:00")

    def test_minimum_term_serials_and_insurance_gate(self):
        errors = leases.validate_agreement(
            {
                "status": "Confirmed",
                "start_date": "2026-01-01",
                "end_date": "2026-01-10",
                "billing_period": "Monthly",
                "rate_per_period": 100,
                "minimum_term_days": 28,
                "insurance_certificate_required": 1,
                "insurance_certificate_on_file": 0,
                "items": [{"item_code": "DOLLY", "qty": 2, "serial_numbers": "ONLY-ONE"}],
            }
        )
        self.assertTrue(any("minimum term" in err for err in errors))
        self.assertTrue(any("Insurance certificate" in err for err in errors))
        self.assertTrue(any("Serial count" in err for err in errors))

    def test_renewal_reminder_is_before_return_due(self):
        dates = leases.reminder_dates({"end_date": "2026-06-01 00:00:00"}, reminder_days=14)
        self.assertEqual(dates["return_due_on"].isoformat(sep=" "), "2026-06-01 00:00:00")
        self.assertEqual(dates["renewal_reminder_on"].isoformat(sep=" "), "2026-05-18 00:00:00")
        self.assertFalse(dates["open_ended"])
