"""Metadata & structural integrity tests for the av_rental Frappe app."""

from __future__ import annotations

import ast
import json
import re
import unittest
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1] / "av_rental"
MODULE_ROOT = APP_ROOT / "av_rental"


class AppMetadataTest(unittest.TestCase):
    def test_all_json_files_parse_cleanly(self):
        json_files = sorted(MODULE_ROOT.rglob("*.json"))
        self.assertGreaterEqual(len(json_files), 10)
        for path in json_files:
            with self.subTest(path=str(path.relative_to(APP_ROOT))):
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)
                self.assertIn("doctype", data)

    def test_all_python_files_parse_without_syntax_errors(self):
        py_files = sorted(APP_ROOT.rglob("*.py"))
        self.assertGreaterEqual(len(py_files), 15)
        for path in py_files:
            with self.subTest(path=str(path.relative_to(APP_ROOT))):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

    def test_rental_event_remains_append_only(self):
        event_json = json.loads(
            (MODULE_ROOT / "doctype" / "rental_event" / "rental_event.json").read_text(encoding="utf-8")
        )
        for perm in event_json["permissions"]:
            self.assertEqual(perm.get("write", 0), 0, f"Role {perm['role']} must not have write on Rental Event")
            self.assertEqual(perm.get("delete", 0), 0, f"Role {perm['role']} must not have delete on Rental Event")

        install_src = (APP_ROOT / "install.py").read_text(encoding="utf-8")
        event_grants = re.findall(r'"Rental Event":\s*\(([^)]+)\)', install_src)
        self.assertGreaterEqual(len(event_grants), 5)
        for grant in event_grants:
            self.assertNotIn('"write"', grant, "No role may have write on Rental Event")
            self.assertNotIn('"delete"', grant, "No role may have delete on Rental Event")

    def test_client_scripts_match_install_manifest(self):
        install_src = (APP_ROOT / "install.py").read_text(encoding="utf-8")
        scripts = re.findall(r'\("([^"]+)",\s*"([^"]+\.js)",\s*"([^"]+)"\)', install_src)
        self.assertGreaterEqual(len(scripts), 5)
        for _dt, filename, _name in scripts:
            js_path = APP_ROOT / "public" / "js" / filename
            self.assertTrue(js_path.exists(), f"Missing client script {js_path}")

    def test_workspace_shortcuts_resolve_to_existing_doctypes_or_reports(self):
        ws = json.loads(
            (MODULE_ROOT / "workspace" / "av_rental" / "av_rental.json").read_text(encoding="utf-8")
        )
        doctypes = {
            json.loads(p.read_text(encoding="utf-8"))["name"]
            for p in (MODULE_ROOT / "doctype").rglob("*.json")
        }
        reports = {
            json.loads(p.read_text(encoding="utf-8"))["name"]
            for p in (MODULE_ROOT / "report").rglob("*.json")
        }
        pages = {
            json.loads(p.read_text(encoding="utf-8"))["name"]
            for p in (MODULE_ROOT / "page").rglob("*.json")
        }
        for shortcut in ws["shortcuts"]:
            target = shortcut["link_to"]
            if shortcut["type"] == "DocType":
                self.assertIn(target, doctypes)
            elif shortcut["type"] == "Report":
                self.assertIn(target, reports)
            elif shortcut["type"] == "Page":
                self.assertIn(target, pages)

    def test_product_reference_photo_fields_and_hold_scheduler(self):
        prod_ref = json.loads(
            (MODULE_ROOT / "doctype" / "gear_product_reference" / "gear_product_reference.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(prod_ref.get("image_field"), "image")
        fieldnames = {f["fieldname"] for f in prod_ref["fields"]}
        self.assertTrue({"image", "photo_status", "photo_source_url"}.issubset(fieldnames))
        self.assertTrue(
            {"spare_parts", "set_contents", "is_combination", "part_number_unverified", "part_number_source_url", "rental_reference_url"}.issubset(
                fieldnames
            )
        )

        hooks_src = (APP_ROOT / "hooks.py").read_text(encoding="utf-8")
        self.assertIn("scheduler_events", hooks_src)
        self.assertIn("av_rental.api.expire_stale_holds", hooks_src)
        self.assertIn("ensure_item_barcode", hooks_src)
        self.assertIn("ensure_serial_barcode", hooks_src)

        gear_list = json.loads(
            (MODULE_ROOT / "doctype" / "gear_list" / "gear_list.json").read_text(encoding="utf-8")
        )
        gl_fields = {f["fieldname"]: f for f in gear_list["fields"]}
        self.assertIn("list_barcode", gl_fields)
        self.assertIn("Package", gl_fields["list_type"]["options"])

        rental_line = json.loads(
            (MODULE_ROOT / "doctype" / "rental_line" / "rental_line.json").read_text(encoding="utf-8")
        )
        rl_fields = {f["fieldname"] for f in rental_line["fields"]}
        self.assertIn("assigned_frankenstein_note", rl_fields)

    def test_project_ownership_client_refs_and_process_log(self):
        rp = json.loads(
            (MODULE_ROOT / "doctype" / "rental_project" / "rental_project.json").read_text(encoding="utf-8")
        )
        rp_fields = {f["fieldname"]: f for f in rp["fields"]}
        for required in (
            "account_manager",
            "warehouse_lead",
            "workshop_technician",
            "client_po_number",
            "production_reference",
            "primary_client_contact",
            "primary_client_email",
            "primary_client_phone",
            "client_contacts",
        ):
            self.assertIn(required, rp_fields)
        self.assertEqual(rp_fields["client_contacts"]["options"], "Project Client Contact")

        rh = json.loads(
            (MODULE_ROOT / "doctype" / "rental_hold" / "rental_hold.json").read_text(encoding="utf-8")
        )
        rh_fields = {f["fieldname"]: f for f in rh["fields"]}
        self.assertEqual(rh_fields["pricing_profile"]["options"], rp_fields["pricing_profile"]["options"])
        self.assertIn("account_manager", rh_fields)
        self.assertIn("client_po_number", rh_fields)

        gmt = json.loads(
            (MODULE_ROOT / "doctype" / "gear_maintenance_ticket" / "gear_maintenance_ticket.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertIn("assigned_technician", {f["fieldname"] for f in gmt["fields"]})

        log_path = APP_ROOT.parents[2] / "docs" / "project-development-log.md"
        self.assertTrue(log_path.exists())
        log_text = log_path.read_text(encoding="utf-8")
        self.assertIn("TODO — Justification needed", log_text)
        for num in range(1, 16):
            self.assertIn(f"## {num}. ", log_text)


if __name__ == "__main__":
    unittest.main()
