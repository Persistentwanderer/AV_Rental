"""PAT print data must follow physical custody rather than the original booking."""
import itertools
import unittest

from av_rental.pat import inspection_rows


class PatListTests(unittest.TestCase):
    def setUp(self):
        self.lists = [dict(name="GL", list_name="Truck A")]
        self.lines = [dict(name="L", item_code="LAMP", gear_list="GL", planned_in="2027-01-21", qty=10)]
        self.unit = dict(item_code="LAMP", serial_no="a", inspection_type="PAT Electrical",
                         last_inspection_date="2026-07-01", next_inspection_due="2027-01-21",
                         inspection_status="Current", notes="private", valuation_rate=900)
        self.issue = self.move("Issue", "A")

    def move(self, kind, codes):
        return dict(rental_line="L", event_type=kind, serial_numbers=codes, qty=len(codes.split(",")))

    def rows(self, events, *units):
        return inspection_rows(self.lists, self.lines, events, units, "2027-01-01")

    def test_partial_returns_are_order_independent_and_do_not_leak_unit_fields(self):
        events = [self.move("Issue", "a, B"), self.move("Partial Return", "b"), self.move("Issue", "C")]
        for history in itertools.permutations(events):
            rows = self.rows(history, self.unit)
            self.assertEqual([(r["serial_no"], r["status"]) for r in rows], [("A", "Current"), ("C", "No PAT record")])
            self.assertEqual(rows[0]["last_test"], "2026-07-01")
            self.assertNotIn("private", str(rows))
            self.assertNotIn("valuation_rate", str(rows))
        self.assertEqual(self.rows([], self.unit), [])
        self.assertEqual(self.rows([self.issue, self.move("Partial Return", "a")], self.unit), [])

    def test_failed_or_missing_evidence_never_appears_current(self):
        for changes, status in [
            (dict(inspection_status="Failed"), "Failed"), (dict(inspection_status="Unscheduled"), "Check result"),
            (dict(inspection_type="General QC"), "No PAT record"), (dict(item_code="OTHER"), "No PAT record"),
            (dict(last_inspection_date=None), "Check dates"), (dict(next_inspection_due=None), "Check dates"),
            (dict(last_inspection_date="2027-01-02"), "Check dates"),
            (dict(next_inspection_due="2026-12-31"), "Overdue"),
            (dict(next_inspection_due="2027-01-20"), "Due before return"),
        ]:
            with self.subTest(changes=changes):
                row = self.rows([self.issue], dict(self.unit, **changes))[0]
                self.assertEqual(row["status"], status)
                if status == "No PAT record":
                    self.assertFalse(row["last_test"] or row["due"])

    def test_expiry_on_return_is_inclusive_and_extension_changes_coverage(self):
        events = [self.issue]
        self.assertEqual(self.rows(events, self.unit)[0]["status"], "Current")
        events.append(dict(rental_line="L", event_type="Extend", extended_until="2027-01-22 07:00:00"))
        row = self.rows(events, self.unit)[0]
        self.assertEqual((row["expected_return"], row["status"]), ("2027-01-22", "Due before return"))

    def test_missing_and_found_do_not_create_or_remove_custody(self):
        events = [self.issue, self.move("Missing", "A")]
        self.assertEqual(self.rows(events, self.unit)[0]["status"], "Missing")
        events.append(self.move("Found", "A"))
        self.assertEqual(self.rows(events, self.unit)[0]["status"], "Current")

    def test_bulk_and_ambiguous_movements_do_not_borrow_evidence(self):
        bulk = dict(self.issue, serial_numbers="", qty=5)
        row = self.rows([bulk], self.unit)[0]
        self.assertEqual((row["qty"], row["status"]), (5, "No serial recorded"))
        for events in ([self.move("Issue", "A,a")], [self.move("Issue", "A,B"), self.move("Partial Return", "")]):
            row = self.rows(events, self.unit)[0]
            self.assertEqual(row["status"], "Check serials")
            self.assertFalse(row["last_test"])
        self.lines[0]["is_consumable"] = 1
        self.assertFalse(self.rows([bulk], self.unit))

    def test_one_serial_cannot_support_two_lines(self):
        self.lines.append(dict(self.lines[0], name="L2"))
        rows = self.rows([self.issue, dict(self.issue, rental_line="L2")], self.unit)
        self.assertEqual([r["status"] for r in rows], ["Check serials"] * 2)
        self.assertTrue(all(not r["last_test"] for r in rows))
