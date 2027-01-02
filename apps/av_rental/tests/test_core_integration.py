"""Exercise the integrated endpoints offline with a small Frappe test double."""

import importlib
import json
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import av_rental
from av_rental import rental_houses, studios

ROOT = Path(__file__).resolve().parents[1] / "av_rental"
NOW = datetime(2027, 1, 15, 12)


class CoreIntegration(unittest.TestCase):
    def setUp(self):
        self.f = MagicMock()
        self.f.whitelist.side_effect = lambda **kw: lambda fn: fn
        self.f.throw.side_effect = ValueError("rejected")
        self.f.utils.now_datetime.return_value = NOW
        self.f.utils.get_datetime.side_effect = lambda value: value
        self.f.utils.nowdate.return_value = NOW.date()
        self.f.has_permission.return_value = True
        modules = patch.dict(sys.modules, {"frappe": self.f, "frappe.utils": self.f.utils})
        modules.start()
        self.addCleanup(modules.stop)
        # Restore package attributes as well as sys.modules after offline imports.
        package = patch.dict(vars(av_rental))
        package.start()
        self.addCleanup(package.stop)
        self.api = importlib.import_module("av_rental.api")
        self.intake = importlib.import_module("av_rental.customer_intake")

    def test_repeat_subhire_locks_before_checking_existing_order(self):
        self.f.get_doc.return_value = SimpleNamespace(purchase_order="PO-1")
        result = self.api.create_purchase_order_from_sub_hire("SH-1")
        self.f.get_doc.assert_called_once_with("Sub Hire Order", "SH-1", for_update=True)
        self.assertEqual(result, {"existing": True, "purchase_order": "PO-1"})

    def test_closed_subhire_cannot_be_ordered(self):
        self.f.get_doc.return_value = SimpleNamespace(purchase_order=None, status="Cancelled")
        with self.assertRaises(ValueError):
            self.api.create_purchase_order_from_sub_hire("SH-1")
        self.f.db.set_value.assert_not_called()

    def test_lease_repeat_checks_current_period_under_lock(self):
        lease = SimpleNamespace(name="L1", status="Confirmed", start_date="2027-01-01",
                                end_date="2027-05-01", billing_period="Monthly", rate_per_period=300,
                                items=[SimpleNamespace(item_code="A", qty=2)], company="C", supplier="S")
        po = MagicMock()
        po.name = "PO-1"
        self.f.get_doc.side_effect = [lease, po, lease, lease]
        self.f.db.get_value.side_effect = [None, "PO-1"]
        self.api.create_purchase_order_from_lease("L1")
        data = self.f.get_doc.call_args_list[1].args[0]
        self.assertEqual(data["av_lease_period_start"], "2027-01-01")
        self.assertEqual(data["av_supplier_lease"], "L1")
        self.assertTrue(self.api.create_purchase_order_from_lease("L1")["existing"])
        self.f.get_doc.assert_called_with("Supplier Lease Agreement", "L1", for_update=True)
        self.f.db.get_value.assert_called_with("Purchase Order", {
            "av_supplier_lease": "L1", "av_lease_period_start": "2027-01-01",
            "docstatus": ["!=", 2]}, "name", for_update=True)
        with self.assertRaises(ValueError):
            self.api.create_purchase_order_from_lease("L1", "2027-02-01")
        po.insert.assert_called_once()

    def reply(self):
        doc = MagicMock()
        doc.name = "ENQ-1"
        doc.status = "Needs info"
        doc.is_new.return_value = False
        doc.set.side_effect = lambda key, value: setattr(doc, key, value)
        doc.get.side_effect = lambda key: getattr(doc, key, None)
        self.f.get_doc.return_value = doc
        self.f.db.get_value.return_value = doc.name
        return doc, self.intake._issue_reply(doc, "enquiry_token")

    def test_reply_uses_original_enquiry_once(self):
        doc, token = self.reply()
        self.assertNotEqual(doc.enquiry_token, token)
        payload = {"enquiry_token": token, "enquiry_kind": "Rental", "company_name": "Films",
                   "contact_name": "Alex", "contact_email": "alex@example.org", "gdpr_consent": 1,
                   "starts_on": "2027-01-16", "ends_on": "2027-01-17"}
        with patch.object(self.intake, "_rate_limit"), patch.object(self.intake, "_check_captcha"):
            self.assertEqual(self.intake.submit_job_enquiry(payload)["name"], doc.name)
            self.f.get_doc.assert_called_with("Job Enquiry", doc.name, for_update=True)
            self.assertIsNone(doc.enquiry_token)
            with self.assertRaises(ValueError):
                self.intake.submit_job_enquiry(payload)
        doc.insert.assert_not_called()
        doc.save.assert_called_once()

    def test_expired_rotated_and_closed_links_are_denied(self):
        doc, old = self.reply()
        new = self.intake._issue_reply(doc, "enquiry_token")
        read = lambda token: self.intake._reply_record("Job Enquiry", "enquiry_token", token)
        with self.assertRaises(ValueError):
            read(old)
        self.assertIs(read(new), doc)
        doc.reply_expires_at = NOW - timedelta(seconds=1)
        with self.assertRaises(ValueError):
            read(new)
        doc.reply_expires_at = NOW + timedelta(hours=1)
        with patch.object(self.intake, "public_form_context", return_value={"enabled": False}):
            with self.assertRaises(ValueError):
                read(new)
        doc.status = "Linked"
        with self.assertRaises(ValueError):
            read(new)

    def test_challenge_is_consumed_once(self):
        cache = self.f.cache.return_value
        challenge = self.intake._issue_captcha()
        cache.getdel.side_effect = [cache.setex.call_args.args[2], None]
        answer = sum(map(int, challenge["question"].split(" + ")))
        self.intake._check_captcha(challenge["challenge_id"], answer)
        with self.assertRaises(ValueError):
            self.intake._check_captcha(challenge["challenge_id"], answer)

    def test_rate_limit_counts_atomically_without_extending_expiry(self):
        cache = self.f.cache.return_value
        self.f.get_single.return_value.rate_limit_per_hour = 8
        pipe = cache.pipeline.return_value.__enter__.return_value
        pipe.execute.side_effect = [(8, False), (9, False)]
        self.intake._rate_limit("intake")
        with self.assertRaises(ValueError):
            self.intake._rate_limit("intake")
        cache.pipeline.assert_called_with(transaction=True)
        pipe.incr.assert_called_with(cache.make_key.return_value)
        pipe.expire.assert_called_with(cache.make_key.return_value, 3600, nx=True)

    def test_approval_never_substitutes_an_unknown_country(self):
        self.f.db.exists.return_value = False
        with self.assertRaises(ValueError):
            self.intake._country_name("Unrecognised country")
        self.f.db.get_value.assert_not_called()

    def test_approval_cannot_edit_a_shared_address_by_title(self):
        self.f.db.get_value.return_value = "ADDR-1"
        address = self.f.get_doc.return_value
        address.links = [SimpleNamespace(link_doctype="Customer", link_name="C1"),
                         SimpleNamespace(link_doctype="Supplier", link_name="S1")]
        with self.assertRaises(ValueError):
            self.intake._ensure_address("C1", "C1 Billing", "Billing",
                                        {"billing_line1": "1 Road", "billing_city": "Dublin"}, "billing")
        address.update.assert_not_called()
        address.save.assert_not_called()

    def test_denied_file_is_never_read(self):
        file = self.f.get_doc.return_value
        file.check_permission.side_effect = PermissionError
        with patch.object(self.intake, "_staff"), self.assertRaises(PermissionError):
            self.intake.extract_intake_with_ai(file_url="/private/files/example.pdf")
        file.check_permission.assert_called_once_with("read")
        file.get_content.assert_not_called()

    def test_directory_preview_and_repeated_imports_preserve_existing_records(self):
        for seed, kind in [(rental_houses.seed_rental_house_directory, "Partner Rental House"),
                           (studios.seed_studio_directory, "Studio Venue")]:
            self.f.reset_mock()
            self.f.db.exists.return_value = False
            seed(limit=1)
            self.f.get_doc.assert_not_called()
            seed(limit=1, preview=0)
            for call in self.f.get_doc.call_args_list:
                self.assertEqual(call.args[0]["doctype"], kind)
            self.f.get_doc.return_value.insert.assert_called()
            self.f.reset_mock()
            self.f.db.exists.return_value = True
            seed(limit=1, preview=0)
            self.f.get_doc.assert_not_called()
            self.f.db.commit.assert_not_called()

    def test_workspace_and_migrations(self):
        ws = json.loads((ROOT / "av_rental/workspace/av_rental/av_rental.json").read_text())
        blocks = json.loads(ws["content"])
        self.assertEqual(len(blocks), len({b["id"] for b in blocks}))
        shortcuts = {b["data"].get("shortcut_name") for b in blocks}
        self.assertTrue({"Customer Intake", "Job Enquiry", "Rental House Directory", "Studio Directory"} <= shortcuts)
        for name in ("install.py", "patches.txt"):
            content = (ROOT / name).read_text()
            self.assertNotIn("seed_rental_house", content)
            self.assertNotIn("seed_studio", content)

    def test_prep_alerts_cover_one_day_and_keep_explicit_end(self):
        self.f.session.user = "Administrator"
        with patch.object(self.api, "equipment_availability", return_value={}) as report:
            self.api.source_before_prep()
            start, end = report.call_args.args
            self.assertEqual(self.api.domain.parse_dt(end) - self.api.domain.parse_dt(start), timedelta(days=1))
            self.api.source_before_prep("2028-02-29", warehouse="East")
            start, end = report.call_args.args
            self.assertEqual(self.api.domain.parse_dt(end), datetime(2028, 3, 1))
            self.assertEqual(report.call_args.kwargs["warehouse"], "East")
            self.api.source_before_prep("2028-02-29", "2028-03-05")
            self.assertEqual(report.call_args.args, ("2028-02-29", "2028-03-05"))

    def test_alert_failures_do_not_masquerade_as_empty_results(self):
        self.f.session.user = "Administrator"
        with patch.object(self.api, "source_before_prep", side_effect=RuntimeError("unavailable")):
            with self.assertRaisesRegex(RuntimeError, "unavailable"):
                self.api.get_operational_alerts()

    def test_warning_details_respect_assignments_without_removing_demand(self):
        self.f.get_roles.return_value = ["Sales User"]
        self.f.get_all.return_value = [{"item_code": "LAMP", "item_name": "Lamp"}]
        self.f.get_list.return_value = ["P1"]
        self.f.db.exists.return_value = False

        def context(**kwargs):
            bookings = []
            for n in range(1, 4):
                line = dict(name=f"L{n}", item_code="LAMP", gear_list=f"G{n}", planned_out=NOW,
                            qty=1, rental_project="P1" if n < 3 else "P2", shortage_severity="Warning")
                interval = dict(item_code="LAMP", start=NOW, end=NOW + timedelta(days=1), qty=1,
                                project=line["rental_project"])
                kwargs["line_intervals"].append((line, [interval]))
                bookings.append(interval)
            return bookings, [], {}, []

        with patch.object(self.api, "_availability_context", side_effect=context):
            result = self.api.equipment_availability(NOW, NOW + timedelta(hours=1))
            self.assertEqual(result["rows"][0]["shortage_qty"], 3)
            self.assertEqual({w["gear_list"] for w in result["component_warnings"]}, {"G1", "G2"})
            self.assertNotIn("G3", str(result["source_before_prep"]))
            self.f.get_list.return_value = []
            self.f.get_roles.return_value = ["Sales User", "Availability Viewer"]
            result = self.api.equipment_availability(NOW, NOW + timedelta(hours=1))
            self.assertEqual(result["rows"][0]["committed_qty"], 3)
            self.assertFalse(result.get("component_warnings"))
            self.assertFalse(result.get("source_before_prep"))
