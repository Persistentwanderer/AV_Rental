"""Regression cases for the ERPNext safety backlog. Pure rules need no site."""
import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from av_rental import availability, compliance, domain, holds


class SafetyTests(unittest.TestCase):
    def test_role_checks_use_sets_and_denial_messages(self):
        tree = ast.parse((ROOT / "av_rental/api.py").read_text())
        checks = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                  and getattr(n.func, "id", None) == "_require_roles"]
        self.assertGreaterEqual(len(checks), 14)
        for node in checks:
            with self.subTest(line=node.lineno):
                self.assertEqual(len(node.args), 2)
                self.assertIsInstance(node.args[0], ast.Set)
                self.assertIsInstance(ast.literal_eval(node.args[1]), str)

    def test_unknown_and_invalid_loads(self):
        truck = dict(name="truck", list_type="Truck", max_payload_kg=10)
        child = dict(name="room", list_type="Department", parent_gear_list="truck")
        line = dict(name="extra", gear_list="room", qty=2, line_type=domain.LINE_TYPE_TEMP)
        assess = compliance.evaluate_vehicle_payload
        self.assertEqual(assess([truck, child], [line])[0]["unweighed_lines"], ["extra"])
        self.assertTrue(assess([truck, child], [line])[0]["blocking"])
        self.assertFalse(assess([truck, child], [dict(line, unit_weight_kg=5)])[0]["blocking"])
        for kind in ("Truck", "Case / Rack"):
            result = assess([dict(truck, list_type=kind, max_payload_kg=None), child], [line])
            self.assertEqual([r["status"] for r in result], ["Capacity missing"])
        for value in (-1, float("nan"), float("inf")):
            with self.assertRaises(domain.DomainError):
                assess([truck, child], [dict(line, unit_weight_kg=value)])
            with self.assertRaises(domain.DomainError):
                assess([dict(truck, max_payload_kg=value)], [])

    def test_deposit_label_cannot_replace_funds(self):
        for status, amount in [("Held", 0), ("Waived", 40), ("Refunded", 100)]:
            row = compliance.evaluate_deposit(dict(deposit_status=status, security_deposit_required=100,
                                                    security_deposit_received=amount))
            self.assertTrue(row["blocking"])
            self.assertGreater(row["shortfall"], 0)

    def test_subhire_cannot_cover_later_demand(self):
        start, mid, end = ["2026-12-01 " + hour + ":00:00" for hour in ("08", "10", "12")]
        items = [dict(item_code="X", qty=1)]
        sh = dict(item_code="X", qty=1, status="Confirmed", needed_from=start, needed_until=mid)
        booking = dict(item_code="X", qty=1, start=mid, end=end)
        for supply, expected in [([sh], 1), ([dict(sh, needed_until=end)], 0),
                                 ([dict(sh, needed_until=end, logistics_blocked=1)], 1),
                                 ([dict(sh, needed_until=end, effective_available_from="2026-12-01 11:00:00")], 1)]:
            args = items, {}, [booking], supply, {}, start, end
            self.assertEqual(availability.availability_rows(*args)[0]["shortage_qty"], expected)
            cell = availability.six_hour_availability_timeline(*args)["rows"][0]["cells"][0]
            self.assertEqual(cell["shortage_qty"], expected)
        check = holds.assess_hold_request(items, {}, [], [], [sh], {}, start, end, as_of=start)
        self.assertEqual(check["recommended_priority"], "Shortage")

    def test_partially_issued_and_overdue(self):
        start, due, later = "2026-12-01", "2026-12-05", "2026-12-10"
        line = dict(item_code="X", qty=8, planned_out=start, planned_in=due)
        events = [dict(event_type="Issue", qty=2)]
        self.assertEqual(availability.booking_qty(line, events), 8)
        events.append(dict(event_type="Partial Return", qty=1, event_timestamp="2026-12-02"))
        rows = availability.reservation_intervals(line, events, {"turnaround_hours": 24}, later)
        peak = availability.peak_demand_in_window
        self.assertEqual(peak(rows, "2026-12-02", due)["peak_qty"], 8)
        self.assertEqual(peak(rows, "2026-12-03", due)["peak_qty"], 7)
        self.assertEqual(peak(rows, later, "2027-01-01")["peak_qty"], 1)
        events.append(dict(event_type="Missing", qty=1))
        rows = availability.reservation_intervals(line, events, {}, start)
        self.assertEqual(peak(rows, later, "2027-01-01")["peak_qty"], 1)

    def test_stock_serial_must_be_active_at_the_origin(self):
        from av_rental import custody
        stock = dict(item_code="X", status="Active", warehouse="A")
        custody.check_stock_serial(stock, "X", "A")
        for override in (dict(item_code="Y"), dict(status="Delivered"), dict(status="Inactive"),
                         dict(warehouse="B"), dict(warehouse=None)):
            with self.assertRaises(domain.DomainError):
                custody.check_stock_serial({**stock, **override}, "X", "A")

    def test_serial_movements_require_distinct_eligible_units(self):
        from av_rental import custody
        prior = [{"event_type": "Issue", "serial_numbers": "A, B"},
                 {"event_type": "Missing", "serial_numbers": "B"}]
        for kind, serial, qty in [("Issue", "a", 1), ("Issue", "C,c", 2),
                                  ("Partial Return", "B", 1), ("Found", "A", 1), ("Issue", "", 1)]:
            with self.assertRaises(domain.DomainError):
                custody.check_movement({}, dict(event_type=kind, serial_numbers=serial, qty=qty), prior, True)
        custody.check_movement({}, dict(event_type="Partial Return", serial_numbers="A", qty=1), prior, True)
        custody.check_movement({}, dict(event_type="Found", serial_numbers="B", qty=1), prior, True)
        custody.check_movement({}, dict(event_type="Issue", qty=3), [], False)

    def test_qc_uses_template_flags_and_explicit_outcomes(self):
        from av_rental import custody
        template = [dict(code="power", critical=1, label="Power")]
        fail = dict(code="power", critical=0, passed="0")
        for invalid in [[], [fail, fail], [dict(code="power")], [dict(fail, code="unknown")],
                        [dict(fail, passed="yes")], [dict(fail, passed=2)]]:
            with self.assertRaises(domain.DomainError):
                custody.evaluate_qc(template, invalid)
        rows, failed = custody.evaluate_qc(template, [fail])
        self.assertEqual(failed, ["power"])
        self.assertEqual(rows[0]["critical"], 1)

    def test_quarantine_deduplicates_units_and_tickets(self):
        from av_rental import custody
        unit = dict(item_code="X", serial_no="ABC", status="Ready", inspection_status="Failed")
        ticket = dict(item_code="X", serial_no="abc", qty=1)
        self.assertEqual(custody.quarantine_counts([unit], [ticket, ticket], "2026-01-01"), {"X": 1})
        self.assertEqual(custody.quarantine_counts([unit], [dict(ticket, serial_no=None)], "2026-01-01"), {"X": 2})

    def test_catalogue_urls_fit_and_unspecified_barcode_type_is_allowed(self):
        import json
        from av_rental import barcode_hooks, catalog_products
        from types import SimpleNamespace
        schema = ROOT / "av_rental/av_rental/doctype/gear_product_reference/gear_product_reference.json"
        field = next(f for f in json.loads(schema.read_text())["fields"] if f["fieldname"] == "photo_source_url")
        manifest = catalog_products.load_photo_manifest()
        for code in manifest:
            url = catalog_products.photo_metadata(code, manifest=manifest)["photo_source_url"]
            self.assertLessEqual(len(url or ""), field.get("length", 140))
        url_fields = {
            f["fieldname"]: f.get("length", 140)
            for f in json.loads(schema.read_text())["fields"]
            if f["fieldname"] in {"product_url", "manual_url", "part_number_source_url", "rental_reference_url", "power_draw_source_url"}
        }
        spare_schema = ROOT / "av_rental/av_rental/doctype/gear_product_spare_part/gear_product_spare_part.json"
        spare_fields = {
            f["fieldname"]: f.get("length", 140)
            for f in json.loads(spare_schema.read_text())["fields"]
            if f["fieldname"] in {"source_url", "compatible_with", "notes", "part_name", "manufacturer_part_no"}
        }
        spare_limit = spare_fields["source_url"]
        for product in catalog_products.product_map().values():
            for fieldname, limit in url_fields.items():
                self.assertLessEqual(len(product.get(fieldname) or ""), limit, product["product_code"])
            for row in product.get("spare_parts") or []:
                for fieldname, limit in spare_fields.items():
                    self.assertLessEqual(len(str(row.get(fieldname) or "")), limit, f"{product['product_code']} {fieldname}")
        rows = []
        barcode_hooks.ensure_item_barcode(SimpleNamespace(item_code="TEST", append=lambda key, row: rows.append(row)))
        self.assertTrue(rows[0]["barcode"])
        self.assertFalse(rows[0].get("barcode_type"))

    def test_billing_cap_and_revision(self):
        from av_rental import pricing, quotes
        with self.assertRaises(domain.DomainError):
            pricing.build_partial_invoice_plan(1000, 800, amount=300, deduct_previous=False)
        self.assertEqual(pricing.with_waiver(dict(grand_total=1100, baseline_total=1000), 5)["grand_total"], 1150)
        original = {"terms": "one", "grand_total": 5}
        self.assertNotEqual(quotes.revision(original), quotes.revision(dict(original, terms="two")))

    def test_project_links_have_list_and_document_permissions(self):
        import json
        import runpy
        from types import SimpleNamespace
        from unittest.mock import patch

        package = ROOT / "av_rental"
        linked, optional = set(), set()
        for path in (package / "av_rental/doctype").glob("*/*.json"):
            schema = json.loads(path.read_text())
            for field in schema["fields"]:
                if field["fieldname"] == "rental_project" and field.get("options") == "Rental Project":
                    linked.add(schema["name"])
                    if not field.get("reqd"):
                        optional.add(schema["name"])
        with patch.dict(sys.modules, {"frappe": SimpleNamespace()}):
            rules = runpy.run_path(str(package / "permissions.py"))
            self.assertEqual(linked, rules["PROJECT_RECORDS"])
            self.assertEqual(optional, rules["OPTIONAL_PROJECT"])
            sys.modules["av_rental.permissions"] = SimpleNamespace(PROJECT_RECORDS=linked)
            hooks = runpy.run_path(str(package / "hooks.py"))
        for name in ("permission_query_conditions", "has_permission"):
            self.assertTrue((linked | {"Rental Project", "Rental Hold"}).issubset(hooks[name]))

    def test_legacy_invoice_hints_are_deduplicated_and_never_guessed(self):
        import runpy
        from types import SimpleNamespace as Row
        from unittest.mock import patch

        def get_all(doctype, **kwargs):
            if doctype == "Rental Project Invoice Moment":
                return ["milestone"]
            if doctype == "Sales Invoice":
                return [Row(name=n, docstatus=0) for n in ("header", "milestone", "old", "bulk", "other")]
            self.assertEqual(doctype, "Sales Invoice Item")
            self.assertEqual(set(kwargs["filters"]["parent"][1]), {"old", "bulk", "other"})
            return [
                Row(parent="old", description="Partial — Summer (RP-1)"),
                Row(parent="old", description="Balance (RP-1)"),
                Row(parent="bulk", description="Hire: Equipment (3 charge days)"),
                Row(parent="other", description="Unrelated (RP-10)"),
            ]

        with patch.dict(sys.modules, {"frappe": Row(get_all=get_all)}):
            review = runpy.run_path(str(ROOT / "av_rental/reconciliation.py"))
            candidates = review["invoice_candidates"]([Row(name="RP-1", sales_invoice="header")])
        self.assertEqual(candidates, [
            {"invoice": "bulk", "docstatus": 0, "possible_projects": []},
            {"invoice": "old", "docstatus": 0, "possible_projects": ["RP-1"]},
        ])
