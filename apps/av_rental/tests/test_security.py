"""Automated safety, security, RBAC, injection, SSRF, and hygiene test suite."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from av_rental import assemblies, barcodes, compliance, domain, holds, pricing

GUARD_TOKENS = (
    "_require_perm",
    "_require_roles",
    "_require_quote_recipient",
    "_require_finance_read",
    "_require_event_create",
    "_snapshot",
    "has_permission",
    # Authorized delegators inside api.py
    "_project_of_list",
    "issue_lines",
    "partial_return",
    "record_found",
    "record_missing",
    "create_item_from_product_reference",
    "atomize_product_reference",
    "_apply",
)

ALLOWED_IGNORE_PERMS_FUNCS = {
    "seed_reference_catalog",
    "backfill_barcodes",
    "atomize_product_reference",
}

SECRET_PATTERNS = (
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"ghp_[A-Za-z0-9]{36}"),
    re.compile(r"sk-[A-Za-z0-9]{32,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def _load_sync_script():
    spec = importlib.util.spec_from_file_location("sync_photos", REPO_ROOT / "scripts" / "sync-manufacturer-photos.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SecurityAuditTest(unittest.TestCase):
    def test_every_whitelisted_api_method_has_rbac_guard_and_no_guest_access(self):
        api_path = APP_ROOT / "av_rental" / "api.py"
        src = api_path.read_text(encoding="utf-8")
        self.assertNotIn("allow_guest=True", src)
        tree = ast.parse(src, filename=str(api_path))

        whitelisted = []
        for node in tree.body:
            if not isinstance(node, ast.FunctionDef):
                continue
            is_wl = any(
                (isinstance(dec, ast.Attribute) and dec.attr == "whitelist")
                or (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) and dec.func.attr == "whitelist")
                for dec in node.decorator_list
            )
            if not is_wl:
                continue
            whitelisted.append(node.name)
            body_src = ast.get_source_segment(src, node) or ""
            called = {
                n.func.id if isinstance(n.func, ast.Name) else (n.func.attr if isinstance(n.func, ast.Attribute) else "")
                for n in ast.walk(node)
                if isinstance(n, ast.Call)
            }
            self.assertTrue(
                bool(called & set(GUARD_TOKENS)),
                f"Whitelisted endpoint {node.name!r} lacks explicit RBAC guard (calls={sorted(called)})",
            )
            if "ignore_permissions=True" in body_src:
                self.assertIn(
                    node.name,
                    ALLOWED_IGNORE_PERMS_FUNCS,
                    f"Unexpected ignore_permissions=True in whitelisted endpoint {node.name!r}",
                )
        self.assertGreaterEqual(len(whitelisted), 30)

    def test_guest_whitelist_is_limited_to_public_intake_creates(self):
        allowed = {
            "get_intake_challenge",
            "get_intake_form",
            "submit_customer_intake",
            "submit_job_enquiry",
        }
        found = set()
        for py_file in (APP_ROOT / "av_rental").rglob("*.py"):
            src = py_file.read_text(encoding="utf-8")
            if "allow_guest=True" not in src:
                continue
            self.assertEqual(py_file.name, "customer_intake.py", f"Guest access is not allowed in {py_file}")
            tree = ast.parse(src, filename=str(py_file))
            for node in tree.body:
                if not isinstance(node, ast.FunctionDef):
                    continue
                guest = False
                for dec in node.decorator_list:
                    if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) and dec.func.attr == "whitelist":
                        for kw in dec.keywords:
                            if kw.arg == "allow_guest" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                                guest = True
                if guest:
                    found.add(node.name)
                    body_src = ast.get_source_segment(src, node) or ""
                    self.assertNotIn("approve_customer_intake", body_src)
                    self.assertNotIn('doctype": "Customer"', body_src)
                    self.assertNotIn("doctype': 'Customer'", body_src)
        self.assertEqual(found, allowed)

    def test_no_unparameterized_sql_interpolation(self):
        for py_file in (APP_ROOT / "av_rental").rglob("*.py"):
            src = py_file.read_text(encoding="utf-8")
            tree = ast.parse(src, filename=str(py_file))
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "sql"
                    and node.args
                ):
                    arg0 = node.args[0]
                    self.assertNotIsInstance(
                        arg0,
                        (ast.JoinedStr, ast.BinOp),
                        f"Dynamic SQL interpolation forbidden in {py_file}:{node.lineno}",
                    )
                    if isinstance(arg0, ast.Call) and isinstance(arg0.func, ast.Attribute):
                        self.assertNotEqual(
                            arg0.func.attr,
                            "format",
                            f"SQL .format() interpolation forbidden in {py_file}:{node.lineno}",
                        )

    def test_js_has_no_dangerous_xss_sinks(self):
        js_files = list((APP_ROOT / "av_rental" / "public" / "js").glob("*.js")) + list(
            (APP_ROOT / "av_rental" / "av_rental" / "report").rglob("*.js")
        )
        self.assertTrue(js_files)
        for js_file in js_files:
            content = js_file.read_text(encoding="utf-8")
            self.assertNotIn("eval(", content, f"eval() forbidden in {js_file}")
            self.assertNotIn("new Function(", content, f"new Function() forbidden in {js_file}")
            self.assertIsNone(re.search(r"\.innerHTML\s*=", content), f"innerHTML sink in {js_file}")
            if "document.write(" in content:
                self.assertIn("escape_html", content, f"document.write without escape_html in {js_file}")

    def test_rbac_matrix_and_append_only_rental_event(self):
        install_src = (APP_ROOT / "av_rental" / "install.py").read_text(encoding="utf-8")
        tree = ast.parse(install_src)
        role_matrix = None
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "ROLE_MATRIX":
                        role_matrix = ast.literal_eval(node.value)
        self.assertIsNotNone(role_matrix)
        for role, doctypes in role_matrix.items():
            ev_perms = set(doctypes.get("Rental Event", ()))
            for forbidden in ("write", "delete", "cancel", "amend"):
                self.assertNotIn(forbidden, ev_perms, f"{role} must not have {forbidden} on Rental Event")
        for tech_role in ("Warehouse Technician", "Service Technician"):
            self.assertNotIn("delete", role_matrix[tech_role]["Rental Project"])
            self.assertNotIn("delete", role_matrix[tech_role]["Rental Hold"])

        re_json = json.loads(
            (APP_ROOT / "av_rental" / "av_rental" / "doctype" / "rental_event" / "rental_event.json").read_text()
        )
        for perm in re_json["permissions"]:
            for forbidden in ("write", "delete", "cancel", "amend"):
                self.assertEqual(perm.get(forbidden, 0), 0)

    def test_barcode_svg_xml_escaping_and_checksum_fuzz(self):
        xss_caption = '<script>alert("xss")</script>'
        xss_sub = '" onload="alert(1)'
        svg = barcodes.render_code128_svg("AVR-ITM-TEST-1", caption=xss_caption, subcaption=xss_sub)
        root = ET.fromstring(svg)
        self.assertIsNone(root.find(".//{http://www.w3.org/2000/svg}script"))
        self.assertNotIn("<script>", svg)
        self.assertNotIn('" onload="', svg)

        parsed = barcodes.parse_scan_code("\x00\x1bAVR-ITM-CAM-0\r\n")
        self.assertNotIn("\x00", parsed["raw"])
        self.assertNotIn("\x1b", parsed["raw"])

        good = barcodes.generate_serial_barcode("SN-999")
        self.assertTrue(barcodes.verify_barcode_checksum(good))
        bad = good[:-1] + ("A" if good[-1] != "A" else "B")
        self.assertFalse(barcodes.verify_barcode_checksum(bad))

        with self.assertRaises(ValueError):
            barcodes.encode_code128b("BAD\nNONASCII\u2603")

    def test_ssrf_and_media_pipeline_guards(self):
        smp = _load_sync_script()
        for unsafe_url in (
            "http://127.0.0.1/admin",
            "http://localhost:8000/api",
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.5/internal.jpg",
            "http://192.168.1.1/router.png",
            "http://[::1]/secret",
            "http://service.internal/x.jpg",
            "http://metadata.google.internal/computeMetadata/v1/",
            "file:///etc/passwd",
            "javascript:alert(1)",
            "ftp://example.com/a.jpg",
        ):
            self.assertFalse(smp.is_safe_public_url(unsafe_url), f"SSRF check failed to block {unsafe_url}")

        self.assertTrue(smp.is_safe_public_url("https://www.arri.com/resource/image/example.jpg"))
        self.assertFalse(smp._is_candidate_image_url("https://www.robe.cz/static/og-image@2x.png"))
        self.assertIsNone(smp.detect_raster_ext(b"<svg xmlns='http://www.w3.org/2000/svg'></svg>"))
        self.assertIsNone(smp.detect_raster_ext(b"<html><body>not an image</body></html>"))
        self.assertEqual(smp.detect_raster_ext(b"\xff\xd8\xff\xe0" + b"\x00" * 16), ".jpg")

    def test_adversarial_domain_pricing_holds_and_compliance_fuzz(self):
        with self.assertRaises(domain.DomainError):
            domain.subtree_names(
                [
                    {"name": "A", "parent_gear_list": "B"},
                    {"name": "B", "parent_gear_list": "A"},
                ],
                "A",
            )
        over_disc = pricing.line_charge(1, 100, "2026-12-01 00:00:00", "2026-12-04 00:00:00", discount_pct=150, profile=pricing.PROFILE_LINEAR)
        self.assertEqual(over_disc["net_total"], 0.0)
        neg_disc = pricing.line_charge(1, 100, "2026-12-01 00:00:00", "2026-12-04 00:00:00", discount_pct=-20, profile=pricing.PROFILE_LINEAR)
        self.assertEqual(neg_disc["discount_amount"], 0.0)
        with self.assertRaises(domain.DomainError):
            holds.challenge_plan({"status": "Expired", "hold_priority": "1st Hold", "expires_at": "2026-12-30 12:00:00"}, "Other", "2026-12-20 12:00:00")
        with self.assertRaises(domain.DomainError):
            compliance.evaluate_coi({"damage_waiver_pct": -5}, [], as_of="2026-12-20")
        with self.assertRaises(domain.DomainError):
            compliance.evaluate_deposit({"security_deposit_required": 100, "security_deposit_received": -10})
        with self.assertRaises(domain.DomainError):
            assemblies.build_frankenstein_plan(
                {"unit_code": "U1", "components": [{"role_code": "PSU", "component_role": "PSU", "component_serial_no": "U1-PSU", "condition": "Faulty", "is_critical": 1}]},
                [{"unit_code": "U2", "components": [{"role_code": "PSU", "component_role": "PSU", "component_serial_no": "U2-PSU", "condition": "Faulty", "is_critical": 1}]}],
            )

    def test_infrastructure_and_secret_hygiene(self):
        compose = (REPO_ROOT / "compose.yaml").read_text(encoding="utf-8")
        self.assertIn("127.0.0.1:", compose)
        self.assertNotIn("0.0.0.0:", compose)
        db_section = compose.split("\n  db:\n", 1)[1].split("\n  redis-cache:\n", 1)[0]
        redis_section = compose.split("\n  redis-cache:\n", 1)[1]
        self.assertNotIn("ports:", db_section)
        self.assertNotIn("ports:", redis_section)

        dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("USER frappe", dockerfile)

        gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".env", gitignore)

        for scan_root in (APP_ROOT / "av_rental", REPO_ROOT / "scripts", REPO_ROOT / "docs"):
            for path in scan_root.rglob("*"):
                if not path.is_file() or path.suffix not in (".py", ".js", ".json", ".sh", ".md", ".yaml", ".yml"):
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                for pattern in SECRET_PATTERNS:
                    self.assertIsNone(pattern.search(text), f"Potential secret pattern in {path}")


if __name__ == "__main__":
    unittest.main()
