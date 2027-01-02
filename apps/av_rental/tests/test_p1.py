"""Regression coverage for planning, warehouse, shortage and maintenance operations."""
from datetime import date, datetime
import unittest

from av_rental import availability, custody, domain, planning, pricing, quotes


class PlanningTest(unittest.TestCase):
    def test_fulfilment_requires_consistent_delivery_details(self):
        self.assertEqual(planning.fulfilment(None, None), ("", ""))
        self.assertEqual(planning.fulfilment("Collection", ""), ("Collection", ""))
        self.assertEqual(planning.fulfilment("Delivery", "  Rear gate\nCork "), ("Delivery", "Rear gate\nCork"))
        for method, address in (("Delivery", " "), ("Collection", "Dublin"), ("", "Dublin"),
                                ("Courier", ""), ("Delivery", "<b>"), ("Delivery", "A" * 501),
                                ("Delivery", []), ({"Delivery": True}, None)):
            with self.subTest(method=method), self.assertRaises(domain.DomainError):
                planning.fulfilment(method, address)

    def test_only_documented_clearance_releases_minor_repairs(self):
        ticket = dict(status="In Repair", severity="Minor", repair_clearance=1, cleared_at="2030-01-01",
                      cleared_by="Manager", clearance_reason="Cosmetic", qty=1, serial_no="123")
        self.assertFalse(custody.repair_blocks(ticket))
        for changed in (dict(status="Written Off"), dict(severity="Major"), dict(clearance_reason=" "),
                        dict(qty=2), dict(serial_no="123,456"), dict(quarantined=1), dict(cleared_by=None)):
            self.assertTrue(custody.repair_blocks(dict(ticket, **changed)))
        self.assertTrue(custody.repair_blocks(dict(status="Open", quarantined=0)))
        self.assertFalse(custody.repair_blocks(dict(status="Resolved")))

    def test_calendar_skips_closed_time_but_preserves_custody(self):
        closed = {date(2030, 5, 1)}
        a, b = datetime(2030, 4, 30, 22), datetime(2030, 5, 2, 2)
        self.assertEqual(planning.after_turnaround(a, 4, closed), b)
        midday = datetime(2030, 5, 1, 12)
        self.assertEqual(planning.after_turnaround(midday, 0, closed), midday)
        self.assertEqual(pricing.hire_days(a, b, closed), 1)
        self.assertEqual(pricing.line_charge(2, 100, a, b, holidays=closed)["net_total"], 200)
        manual = pricing.line_charge(1, 100, a, "2030-05-01", charge_days_override=2, holidays=closed)
        self.assertEqual(manual["net_total"], 200)
        day = "2030-05-01"
        self.assertEqual(pricing.line_charge(2, 100, day, "2030-05-02", holidays=closed)["net_total"], 0)
        line = dict(name="L", item_code="L", planned_out="2030-04-30", planned_in=a, qty=1)
        bookings = availability.reservation_intervals(line, [], dict(holidays=closed, turnaround_hours=4), a)
        self.assertEqual(bookings[0]["end"], b)
        row = availability.availability_rows([dict(item_code="L")], {}, bookings, [], {}, day, b)[0]
        self.assertEqual(row["shortage_reasons"], "Turnaround")

    def test_charges_keep_costs_private(self):
        charge = dict(qty=2, unit_cost=40, rate=60, item_code="CREW", description="Technician")
        result = planning.project_charges([charge], [dict(qty=1, unit_cost=15)])
        self.assertEqual((result["project_cost"], result["charge_total"]), (95, 120))
        payload = quotes.build_quote_payload({}, [], [], result)
        self.assertEqual(payload["lines"][0]["line_total"], 120)
        self.assertNotIn("unit_cost", str(payload))
        for bad in (dict(rate=-1), dict(item_code=""), dict(qty=0), dict(unit_cost=float("inf"))):
            with self.assertRaises(domain.DomainError):
                planning.project_charges([dict(charge, **bad)], [])

    def test_allocation_conflicts_only_on_overlap(self):
        truck = dict(name="A", list_name="Truck", vehicle_ref="V1", planned_out="2030-01-01",
                     planned_in="2030-01-02 09:00:00")
        run = dict(name="B", item_code="X", fleet_vehicle="V1", pickup_window_start="2030-01-02 09:00:00",
                   pickup_window_end="2030-01-02 11:00:00")
        shift = dict(name="S", role="Driver", crew_label="V1", start_at="2030-01-02", end_at="2030-01-03")
        rows = planning.day_allocations("2030-01-02", [truck], [run], [shift, dict(shift, status="Declined")])
        self.assertEqual(len(rows), 3)
        self.assertFalse(any(row["conflict"] for row in rows))
        run["pickup_window_start"] = "2030-01-02 08:00:00"
        rows = planning.day_allocations("2030-01-02", [truck], [run], [shift])
        self.assertEqual(sum(r["conflict"] for r in rows), 2)
        self.assertEqual(max(r["width"] for r in rows), 100)
