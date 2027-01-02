"""Regression cases for reporting, print and review-only inputs."""
import unittest

from av_rental import analytics, barcodes, domain, intake


class AnalyticsTests(unittest.TestCase):
    def test_overlap_totals_and_weighted_rates(self):
        window = analytics.period("2026-03-02", "2026-03-02")
        base = dict(item_code="A", planned_out="2026-03-01", planned_in="2026-03-03",
                    qty=1, daily_rate=10, line_total=20)
        data = analytics.equipment_data([
            dict(base, name="1"), dict(base, name="2", qty=3, daily_rate=30, line_total=180, is_subrented=1),
            dict(base, name="3", is_consumable=1), dict(base, name="4", planned_in="2026-03-02"),
        ], [], [], window, window[1])
        self.assertEqual(len(data), 2)
        result = analytics.equipment_list([dict(r, item_group="G") for r in data], {"A": 2}, window)
        self.assertEqual([r["revenue"] for r in result], [100, 100, 100])
        self.assertEqual((result[-1]["usage"], result[-1]["daily_rate"]), (50, 25))
        with self.assertRaises(domain.DomainError):
            analytics.period("2026-03-02", "2026-03-01")

    def test_repairs_and_supplier_observations(self):
        window = analytics.period("2026-02-01", "2026-02-02")
        order = dict(supplier="Partner", needed_from="2026-02-02", needed_until="2026-02-04",
                     estimated_cost=100, qty=1, status="Confirmed")
        rows = analytics.supplier_rows([order, dict(order, received_at="2026-02-01"),
                                        dict(order, status="Cancelled")], window)
        self.assertEqual((rows[0]["sub_cost"], rows[0]["orders"], rows[0]["reliability"]), (100, 2, 100))
        self.assertIsNone(analytics.supplier_rows([order], window)[0]["reliability"])
        ticket = dict(name="T", item_code="A", status="Resolved", reported_on="2026-01-31",
                      resolved_on="2026-02-02", repair_cost=200, qty=2)
        row = analytics.equipment_data([], [], [ticket], window, window[1])[0]
        self.assertEqual((row["repair_days"], row["repair_cost"]), (2, 0))

    def test_zebra_data_cannot_inject_commands(self):
        text = barcodes.zpl_labels([dict(code="AB123", label="One^XZ~JA")])
        self.assertEqual(text.count("^XZ"), 1)
        self.assertNotIn("~JA", text)
        for code in ("INVALID^XZ", ">", "bad\n", "A"*61):
            with self.assertRaises(ValueError):
                barcodes.zpl_labels([dict(code=code)])

    def test_strict_files_and_untrusted_suggestions(self):
        for bad in (b"SKU,Qty\nX,1\nx,2", b"A,-1", b"A,=1", b"A,0", b"A,1,2", b"", b"=cmd,3"):
            with self.assertRaises(ValueError):
                intake.parse_equipment("a.csv", bad)
        for bad in (dict(weight_kg=float("nan")), dict(volume_m3=-2), dict(key_specs="<script>"),
                    dict(power_watts=True), dict(item_code="abc")):
            with self.assertRaises(ValueError):
                intake.suggestions(bad)
        self.assertEqual(intake.suggestions(dict(weight_kg=10, price=1)), {"weight_kg": 10})


class DemoTenantTests(unittest.TestCase):
    def test_create_only_and_stop_on_existing_site(self):
        import os
        from pathlib import Path
        import subprocess
        import tempfile

        script = Path(__file__).resolve().parents[3] / "scripts" / "demo-tenant.sh"
        with tempfile.TemporaryDirectory() as work:
            docker = Path(work) / "docker"
            log = Path(work) / "commands"
            docker.write_text('#!/bin/sh\necho "$*" >> "$CALLS"\nexit "$CODE"\n')
            docker.chmod(0o700)

            def run(site, mode, code="0"):
                env = dict(os.environ, PATH=work + ":" + os.environ["PATH"], CALLS=str(log),
                           CODE=code, DB_PASSWORD="example", ADMIN_PASSWORD="example")
                return subprocess.run([str(script), site, mode], env=env, capture_output=True).returncode

            self.assertEqual(run("production.localhost", "empty"), 2)
            self.assertFalse(log.exists())
            self.assertEqual(run("demo-a.localhost", "seed", "1"), 1)
            self.assertEqual(len(log.read_text().splitlines()), 1)
            self.assertFalse(run("demo-b.localhost", "empty"))
            self.assertNotIn("av_rental.demo.run", log.read_text())
            self.assertFalse(run("demo-c.localhost", "seed"))
            self.assertEqual(log.read_text().count("av_rental.demo.run"), 1)
            for unsafe in ("--force", "drop-site", "reinstall", "uninstall"):
                self.assertNotIn(unsafe, log.read_text())


def invoice_fixture():
    invoice = dict(name="INV-TEST-1", docstatus=1, company="Seller", currency="EUR", posting_date="2026-04-15",
                   due_date="2026-05-15", service_date="2026-04-14", customer="C1", customer_name="A & B GmbH", net_total=200,
                   total_taxes_and_charges=38, grand_total=238, taxes=[dict(charge_type="On Net Total", rate=19)],
                   items=[dict(item_code="AV01", item_name="Camera & Grip", qty=2, net_rate=100, net_amount=200,
                               income_account="Sales", uom="Nos")])
    seller = dict(name="Test GmbH", country="DE", city="Bonn", postcode="53111", street="Testweg 1",
                  scheme="EM", endpoint="billing@example.org", email="billing@example.org", contact="Test Sales",
                  phone="+49 228 000000", iban="DE89370400440532013000", vat_id="DE123456789", units={"Nos": "C62"})
    buyer = dict(name=invoice["customer_name"], country="DE", city="Berlin", postcode="10115", street="Testweg 2",
                 scheme="EM", endpoint="buyer@example.org", buyer_reference="REF-123")
    return invoice, seller, buyer


class InvoiceTests(unittest.TestCase):
    def test_domestic_ubl(self):
        from av_rental.invoice_exchange import xrechnung
        from xml.etree import ElementTree as ET
        invoice, seller, buyer = invoice_fixture()
        doc = ET.fromstring(xrechnung(invoice, seller, buyer))
        self.assertEqual(doc.findtext(".//{*}PayableAmount"), "238.00")
        self.assertEqual(doc.findtext(".//{*}Item/{*}Name"), "Camera & Grip")
        for change in (dict(currency="USD"), dict(net_total=0), dict(docstatus=0), dict(grand_total=239),
                       dict(is_return=1), dict(discount_amount=2), dict(taxes=[])):
            with self.assertRaises(ValueError):
                xrechnung(dict(invoice, **change), seller, buyer)
        for missing in ("vat_id", "endpoint", "iban", "country"):
            with self.assertRaises(ValueError):
                xrechnung(invoice, dict(seller, **{missing: ""}), buyer)

    def test_export_mapping_and_formula_controls(self):
        import csv
        import json
        from uuid import uuid4
        from av_rental.invoice_exchange import accounting_file
        invoice, seller, buyer = invoice_fixture()
        mapping = dict(tax_codes={"19": "VAT19"}, currency="EUR", customers={"C1": str(uuid4())},
                       accounts={"Sales": "4000"}, journal="70", items={"AV01": str(uuid4())})
        for target in ("quickbooks", "xero"):
            head, line = list(csv.reader(accounting_file(invoice, target, mapping).splitlines()))
            self.assertEqual(len(head), len(line))
            self.assertIn("VAT19", line)
            self.assertIn("INV-TEST-1", line)
            with self.assertRaises(ValueError):
                accounting_file(dict(invoice, customer_name=" =FORMULA"), target, mapping)
        payload = json.loads(accounting_file(invoice, "exact", mapping))
        self.assertEqual(payload["SalesInvoiceLines"][0]["Item"], mapping["items"]["AV01"])
        for target in ("quickbooks", "xero", "exact"):
            with self.assertRaises(ValueError):
                accounting_file(invoice, target, dict(mapping, tax_codes={}))

    def test_ledger_reviews_group_mapped_accounts_and_reconcile_vat(self):
        import csv
        from av_rental.invoice_exchange import accounting_file
        invoice, _, _ = invoice_fixture()
        item = invoice["items"][0]
        invoice.update(items=[dict(item, qty=1, net_amount=100),
                              dict(item, qty=1, net_amount=100, income_account="Hire")],
                       total_taxes_and_charges=27, grand_total=227)
        invoice["taxes"][0]["rate"] = 13.5
        mapping = dict(currency="EUR", customers={"C1": "C001"}, accounts={"Sales": "4000", "Hire": "4000"},
                       tax_codes={"13.5": "T2"})
        def rows(target):
            return list(csv.reader(accounting_file(invoice, target, mapping).splitlines()))
        head, row = rows("sage")
        self.assertEqual(len(head), len(row))
        self.assertEqual(row, ["SI", "C001", "4000", "", "15/04/2026", "INV-TEST-1",
                               "Sales Invoice INV-TEST-1", "200.00", "T2", "27.00"])
        mapping["accounts"]["Hire"] = "4010"
        mapping["tax_codes"]["13.5"] = "LOW"
        head, first, second = rows("accountsiq")
        self.assertEqual(len(head), len(first))
        self.assertEqual(first, ["C001", "4000", "15/04/2026", "INV-TEST-1", "Sales Invoice INV-TEST-1",
                                 "100.00", "LOW", "13.50", "113.50", "EUR", "15/05/2026"])
        self.assertEqual(second[1], "4010")

    def test_ledger_reviews_fail_closed(self):
        from av_rental.invoice_exchange import accounting_file
        invoice, _, _ = invoice_fixture()
        mapping = dict(currency="EUR", customers={"C1": "C001"}, accounts={"Sales": "4000"}, tax_codes={"19": "T1"})
        for target in ("sage", "accountsiq"):
            for bad in (dict(customers={}), dict(accounts={}), dict(tax_codes={}), dict(currency="USD"),
                        dict(customers={"C1": " =HACK"}), dict(accounts={"Sales": "@HACK"})):
                with self.assertRaises(ValueError):
                    accounting_file(invoice, target, dict(mapping, **bad))
            for bad in (dict(conversion_rate=1.2), dict(docstatus=0), dict(name="+FORMULA"), dict(grand_total=200)):
                with self.assertRaises(ValueError):
                    accounting_file(dict(invoice, **bad), target, mapping)
            # Two three-cent accounts round to two cents of tax, versus one on the invoice.
            lines = [dict(invoice["items"][0], qty=1, net_rate=0.03, net_amount=0.03, income_account=key)
                     for key in ("A", "B")]
            split = dict(invoice, items=lines, net_total=0.06, total_taxes_and_charges=0.01, grand_total=0.07)
            with self.assertRaisesRegex(ValueError, "VAT rounded"):
                accounting_file(split, target, dict(mapping, accounts={"A": "4000", "B": "4001"}))
        for bad in (dict(tax_codes={"19": "T100"}), dict(accounts={"Sales": "1" * 9}),
                    dict(customers={"C1": "X" * 9})):
            with self.assertRaises(ValueError):
                accounting_file(invoice, "sage", dict(mapping, **bad))

    def test_kosit_acceptance_requires_positive_assessment(self):
        import runpy
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from av_rental.invoice_exchange import xrechnung
        script = Path(__file__).resolve().parents[3] / "scripts" / "validate-xrechnung.py"
        gate = runpy.run_path(str(script))
        with TemporaryDirectory() as work:
            invoice = Path(work) / "export.xml"
            invoice.write_text(xrechnung(*invoice_fixture()))
            with self.assertRaises(ValueError):
                gate["validate"](invoice, invoice, invoice)
            invoice.write_text("<Invoice/>")
            with self.assertRaises(ValueError):
                gate["validate"](invoice, invoice, invoice)
            with self.assertRaises(ValueError):
                gate["assess"](invoice, 0)
            invoice.write_text('<report xmlns="http://www.xoev.de/de/validator/varl/1"><assessment><accept/></assessment></report>')
            with self.assertRaises(ValueError):
                gate["assess"](invoice, 1)
