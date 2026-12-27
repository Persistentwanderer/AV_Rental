"""Unit tests verifying Frappe i18n localization coverage and runtime translation wiring."""

from __future__ import annotations

import importlib.util
import re
import unittest
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1] / "av_rental"
REPO_ROOT = Path(__file__).resolve().parents[3]


def _load_sync_translations():
    spec = importlib.util.spec_from_file_location("sync_translations", REPO_ROOT / "scripts" / "sync-translations.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class LocalizationTest(unittest.TestCase):
    def test_fr_es_de_catalogs_have_full_coverage_and_valid_placeholders(self):
        mod = _load_sync_translations()
        results = mod.audit_translations(("fr", "es", "de"))
        for lang in ("fr", "es", "de"):
            info = results[lang]
            self.assertTrue(info["exists"], f"Missing translation catalog for {lang}")
            self.assertEqual(info["missing"], [], f"{lang} missing strings: {info['missing'][:10]}")
            self.assertEqual(info["empty"], [], f"{lang} empty translations: {info['empty'][:10]}")
            self.assertEqual(info["duplicates"], [], f"{lang} duplicate keys: {info['duplicates'][:10]}")
            self.assertEqual(info["placeholder_errors"], [], f"{lang} placeholder errors: {info['placeholder_errors'][:10]}")
            self.assertEqual(info["malformed_rows"], [], f"{lang} malformed CSV rows: {info['malformed_rows']}")
            self.assertGreaterEqual(info["total_rows"], 600)

    def test_no_untranslated_table_headers_in_client_js(self):
        bare_th = re.compile(r"<th[^>]*>([A-Za-z][^<{$]*)</th>")
        for js_file in (APP_ROOT / "public" / "js").glob("*.js"):
            text = js_file.read_text(encoding="utf-8")
            matches = bare_th.findall(text)
            self.assertEqual(matches, [], f"Untranslated <th> headers in {js_file.name}: {matches}")

    def test_all_script_reports_invoke_translation_helper(self):
        report_dir = APP_ROOT / "av_rental" / "report"
        report_files = [
            p for p in report_dir.rglob("*.py")
            if p.name != "__init__.py"
        ]
        self.assertGreaterEqual(len(report_files), 8)
        for rep in report_files:
            text = rep.read_text(encoding="utf-8")
            self.assertTrue(
                "frappe._(" in text or "from frappe import _" in text or "effective_on_hire(" in text or "warehouse_pull_sheet(" in text,
                f"Report {rep.name} does not localize labels/messages",
            )


if __name__ == "__main__":
    unittest.main()
