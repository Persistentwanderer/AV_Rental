"""Supplier comparison, timing and visibility of movements."""
from datetime import datetime
import unittest

from av_rental import domain, subhire


class SupplierTests(unittest.TestCase):
    def setUp(self):
        self.a = dict(supplier="A", offered_qty=4, supplier_rate=12, allocated_qty=1)
        self.b = dict(supplier="B", offered_qty=2, supplier_rate=10, allocated_qty=2)

    def compare(self, rows, convert=True):
        return subhire.compare_offers(3, "2027-01-01", "2027-01-03", rows, convert=convert)

    def test_split_uses_same_three_day_week_as_orders(self):
        plan = self.compare([self.a, self.b, {"supplier": "Waiting"}])
        self.assertEqual(plan["remaining"], 0)
        self.assertEqual(plan["total"], 48)
        self.assertEqual(plan["rows"][0], dict(quoted_cost=72, allocated_cost=18))
        self.assertEqual(self.compare([self.a], False)["remaining"], 2)

    def test_incomplete_duplicate_or_impossible_offers(self):
        for change in (dict(supplier=" a "), dict(allocated_qty=0), dict(offered_qty=1),
                       dict(allocated_qty=-1), dict(supplier_rate=0), dict(supplier_rate=float("inf")),
                       dict(supplier_rate=-1), dict(allocated_qty=1.999)):
            with self.subTest(change=change), self.assertRaises(domain.DomainError):
                self.compare([self.a, dict(self.b, **change)])
        with self.assertRaises(domain.DomainError):
            self.compare([dict(self.a, allocated_qty=2), self.b], False)
        with self.assertRaises(domain.DomainError):
            subhire.compare_offers(3, "2027-01-01", "2027-01-01", [self.a])

    def test_open_movements_only_and_carry_forward_today(self):
        order = dict(name="SH", supplier="A", status="Confirmed", rental_project="P", qty=1,
                     item_code="I", needed_from="2027-01-01", needed_until="2027-01-03",
                     pickup_window_start="2027-01-02", modified="v1", supplier_rate=42)
        def rows(day, **changes):
            return subhire.movements([dict(order, **changes)], day, datetime(2027, 1, 3, 10))
        self.assertEqual(rows("2027-01-01"), [])
        self.assertEqual(rows("2027-01-04"), [])
        self.assertEqual([r["direction"] for r in rows("2027-01-03")], ["in", "out"])
        self.assertTrue(rows("2027-01-03")[0]["overdue"])
        self.assertNotIn("supplier_rate", rows("2027-01-03")[0])
        self.assertEqual([r["direction"] for r in rows("2027-01-03", status="Received")], ["out"])
        for status in ("Requested", "Cancelled", "Returned to Supplier"):
            self.assertFalse(rows("2027-01-03", status=status))
        self.assertTrue(rows("2027-01-01", fulfillment_mode="Courier Shipping", courier_eta="2027-01-01"))
