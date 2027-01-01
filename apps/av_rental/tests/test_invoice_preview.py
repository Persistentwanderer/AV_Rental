"""Offline regression checks for the three-profile Desk preview."""
import subprocess
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from av_rental import invoice_exchange as exchange, invoice_preview, invoice_validator as engine
from test_p2 import invoice_fixture


class InvoicePreviewTest(unittest.TestCase):
    def test_preview_documents_are_distinct_and_escaped(self):
        invoice, seller, buyer = invoice_fixture()
        invoice["docstatus"] = 0
        with self.assertRaises(ValueError):
            exchange.xrechnung(invoice, seller, buyer)
        generic = ET.fromstring(exchange.ubl(invoice, seller, buyer, "ubl23"))
        self.assertEqual(generic.findtext("{*}UBLVersionID"), "2.3")
        self.assertIsNone(generic.find("{*}CustomizationID"))
        peppol = ET.fromstring(exchange.ubl(invoice, seller, buyer, "peppol"))
        self.assertEqual(peppol.findtext("{*}CustomizationID"), exchange.PEPPOL)
        self.assertIsNone(peppol.find("{*}UBLVersionID"))
        cii = ET.fromstring(exchange.facturx(invoice, seller, buyer))
        self.assertTrue(cii.tag.endswith("}CrossIndustryInvoice"))
        self.assertEqual(cii.findtext(".//{*}BuyerTradeParty/{*}Name"), "A & B GmbH")
        self.assertEqual(cii.findtext(".//{*}SpecifiedTradeProduct/{*}Name"), "Camera & Grip")
        self.assertEqual(cii.findtext(".//{*}DuePayableAmount"), "238.00")
        self.assertEqual(cii.findtext(".//{*}IssueDateTime/{*}DateTimeString"), "20260415")
        del invoice["service_date"]
        self.assertIsNone(ET.fromstring(exchange.facturx(invoice, seller, buyer)).find(".//{*}ApplicableHeaderTradeDelivery"))

    def test_invalid_or_unmapped_invoices_do_not_reach_worker(self):
        invoice, seller, buyer = invoice_fixture()
        cases = [(invoice, seller, None), (invoice, None, buyer), (invoice, dict(seller, units={}), buyer),
                 (invoice, seller, dict(buyer, country="IE"))]
        for change in (dict(docstatus=2), dict(grand_total=239), dict(service_date="2026-02-31"),
                       dict(taxes=[], total_taxes_and_charges=0, grand_total=200), dict(is_return=1)):
            cases.append((dict(invoice, **change), seller, buyer))
        with patch.object(subprocess, "run") as worker:
            for case in cases:
                results = invoice_preview.preview(*case)
                self.assertEqual(set(results), {"ubl23", "facturx", "peppol"})
                self.assertTrue(all(result["status"] == "failed" for result in results.values()))
            worker.assert_not_called()

    def test_unavailable_timeout_and_missing_results_never_pass(self):
        for exc in (OSError(), subprocess.TimeoutExpired("invoice", 30)):
            with patch.object(subprocess, "run", side_effect=exc):
                self.assertTrue(all(r["status"] == "unavailable"
                                    for r in invoice_preview.preview(*invoice_fixture()).values()))
        with patch.object(subprocess, "run") as worker:
            worker.return_value.stdout = "{}"
            self.assertEqual(invoice_preview.preview(*invoice_fixture())["peppol"]["status"], "unavailable")
            self.assertNotIn("INV-TEST-1", str(worker.call_args.args))

    def test_svrl_requires_evidence_and_respects_severity(self):
        start = '<schematron-output xmlns="http://purl.oclc.org/dsdl/svrl">'
        end = "</schematron-output>"
        for empty in ("<other/>", start + end):
            with self.assertRaises(ValueError):
                engine.assertions(empty)
        warning = '<failed-assert id="W1" flag="warning"><text>Check</text></failed-assert>'
        failure = '<failed-assert id="E1" flag="fatal"><text>Bad &amp; wrong</text></failed-assert>'
        for body, status in (("", "passed"), (warning, "warning"), (warning * 35 + failure, "failed")):
            result = engine.assessment(engine.assertions(start + "<fired-rule/>" + body + end))
            self.assertEqual(result["status"], status)
        self.assertEqual(result["total"], 36)
        self.assertEqual(len(result["issues"]), 30)
        self.assertEqual(result["issues"][0]["message"], "Bad & wrong")

    def test_archive_digest_checked_before_extraction(self):
        from pathlib import Path
        import runpy
        from tempfile import TemporaryDirectory
        installer = runpy.run_path(str(Path(__file__).resolve().parents[3] / "scripts/install-invoice-rules.py"))
        with TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "UBL-2.3.zip").write_bytes(b"unexpected archive")
            with self.assertRaisesRegex(ValueError, "digest"):
                installer["install"](folder / "destination", folder)
            self.assertFalse((folder / "destination").exists())
