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
        for shortcut in ws["shortcuts"]:
            target = shortcut["link_to"]
            if shortcut["type"] == "DocType":
                self.assertIn(target, doctypes)
            elif shortcut["type"] == "Report":
                self.assertIn(target, reports)


if __name__ == "__main__":
    unittest.main()
