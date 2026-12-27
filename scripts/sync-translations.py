#!/usr/bin/env python3
"""Extract, audit, and scaffold Frappe translation CSV catalogs for av_rental.

Pure Python (zero Frappe imports). Uses Frappe's native two-column CSV format:
    apps/av_rental/av_rental/translations/<lang>.csv

Usage:
    python3 scripts/sync-translations.py --list
    python3 scripts/sync-translations.py --audit
    python3 scripts/sync-translations.py --template it
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = REPO_ROOT / "apps" / "av_rental" / "av_rental"
TRANSLATIONS_DIR = APP_ROOT / "translations"
DEFAULT_LOCALES = ("fr", "es", "de")

_PLACEHOLDER_RE = re.compile(r"\{\d+\}")
_JS_T_RE = re.compile(r"""__\s*\(\s*(["'])((?:\\.|(?!\1).)*)\1""")
_PY_T_RE = re.compile(r"""(?<!\w)(?:frappe\.)?_\s*\(\s*(["'])((?:\\.|(?!\1).)*)\1""")
_PY_LABEL_RE = re.compile(r"""["']label["']\s*:\s*(?:(?:frappe\.)?_\(\s*)?["']([^"']+)["']""")
_PY_NAME_RE = re.compile(r"""["']name["']\s*:\s*(?:(?:frappe\.)?_\(\s*)?["']([^"']+)["']""")


def _unescape(raw: str) -> str:
    return raw.replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\").strip()


def _is_translatable(value: str) -> bool:
    s = (value or "").strip()
    if not s:
        return False
    if s.endswith(".-") or s.startswith(("RP-.", "GL-.", "RH-.", "SH-.", "GM-.")):
        return False
    if re.fullmatch(r"[0-9\s.,:/\-+%#]+", s):
        return False
    return True


def extract_ui_strings() -> list[str]:
    """Collect sorted unique translatable UI strings from JS, Python, DocTypes, and Workspace."""
    strings: set[str] = set()

    def _add(val: str) -> None:
        cleaned = _unescape(val)
        if _is_translatable(cleaned):
            strings.add(cleaned)

    # 1. Client JS & Report JS
    js_files = list((APP_ROOT / "public" / "js").glob("*.js")) + list(
        (APP_ROOT / "av_rental" / "report").rglob("*.js")
    )
    for path in js_files:
        text = path.read_text(encoding="utf-8")
        for m in _JS_T_RE.finditer(text):
            _add(m.group(2))

    # 2. Report Python files
    for path in (APP_ROOT / "av_rental" / "report").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for m in _PY_T_RE.finditer(text):
            _add(m.group(2))
        for m in _PY_LABEL_RE.finditer(text):
            _add(m.group(1))
        for m in _PY_NAME_RE.finditer(text):
            _add(m.group(1))

    # 3. API report column constants
    api_path = APP_ROOT / "api.py"
    if api_path.exists():
        api_text = api_path.read_text(encoding="utf-8")
        for block_name in ("REPORT_COLUMNS", "AVAILABILITY_COLUMNS", "PULL_SHEET_COLUMNS"):
            m = re.search(rf"{block_name}\s*=\s*\[(.*?)\]", api_text, re.DOTALL)
            if m:
                for lm in re.finditer(r'"label"\s*:\s*"([^"]+)"', m.group(1)):
                    _add(lm.group(1))

    # 4. DocType JSON schemas
    for path in (APP_ROOT / "av_rental" / "doctype").rglob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("name"):
            _add(data["name"])
        for field in data.get("fields", []):
            if field.get("label"):
                _add(field["label"])
            if field.get("fieldtype") == "Select" and field.get("options"):
                for opt in str(field["options"]).splitlines():
                    _add(opt)

    # 5. Workspace shortcuts
    ws_path = APP_ROOT / "workspace" / "av_rental" / "av_rental.json"
    if not ws_path.exists():
        ws_path = APP_ROOT / "av_rental" / "workspace" / "av_rental" / "av_rental.json"
    if ws_path.exists():
        ws = json.loads(ws_path.read_text(encoding="utf-8"))
        for sc in ws.get("shortcuts", []):
            if sc.get("label"):
                _add(sc["label"])

    # 6. Custom Field labels in install.py
    install_path = APP_ROOT / "install.py"
    if install_path.exists():
        install_text = install_path.read_text(encoding="utf-8")
        for block_name in ("ITEM_CUSTOM_FIELDS", "SERIAL_CUSTOM_FIELDS"):
            m = re.search(rf"{block_name}\s*=\s*\((.*?)\n\)", install_text, re.DOTALL)
            if m:
                for lm in re.finditer(r'"label"\s*:\s*"([^"]+)"', m.group(1)):
                    _add(lm.group(1))

    return sorted(strings)


def audit_translations(locales: tuple[str, ...] = DEFAULT_LOCALES) -> dict[str, dict]:
    """Validate Frappe translation CSV files against all extracted UI strings."""
    expected = extract_ui_strings()
    expected_set = set(expected)
    results: dict[str, dict] = {}

    for lang in locales:
        csv_path = TRANSLATIONS_DIR / f"{lang}.csv"
        if not csv_path.exists():
            results[lang] = {
                "exists": False,
                "path": str(csv_path),
                "total_expected": len(expected),
                "total_rows": 0,
                "missing": expected,
                "empty": [],
                "duplicates": [],
                "placeholder_errors": [],
                "malformed_rows": [],
            }
            continue

        seen: set[str] = set()
        duplicates: list[str] = []
        empty: list[str] = []
        placeholder_errors: list[str] = []
        malformed_rows: list[int] = []
        translated_map: dict[str, str] = {}

        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.reader(handle)
            for idx, row in enumerate(reader, start=1):
                if not row:
                    continue
                if len(row) < 2:
                    malformed_rows.append(idx)
                    continue
                src, dst = row[0].strip(), row[1].strip()
                if not src:
                    malformed_rows.append(idx)
                    continue
                if src in seen:
                    duplicates.append(src)
                seen.add(src)
                if not dst:
                    empty.append(src)
                else:
                    src_ph = sorted(_PLACEHOLDER_RE.findall(src))
                    dst_ph = sorted(_PLACEHOLDER_RE.findall(dst))
                    if src_ph != dst_ph:
                        placeholder_errors.append(f"{src} -> {dst} (expected {src_ph}, got {dst_ph})")
                translated_map[src] = dst

        missing = sorted(expected_set - set(translated_map.keys()))
        results[lang] = {
            "exists": True,
            "path": str(csv_path),
            "total_expected": len(expected),
            "total_rows": len(translated_map),
            "missing": missing,
            "empty": empty,
            "duplicates": duplicates,
            "placeholder_errors": placeholder_errors,
            "malformed_rows": malformed_rows,
        }
    return results


def write_template(lang: str) -> Path:
    strings = extract_ui_strings()
    TRANSLATIONS_DIR.mkdir(parents=True, exist_ok=True)
    out = TRANSLATIONS_DIR / f"{lang.strip().lower()}.csv"
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        for s in strings:
            writer.writerow([s, ""])
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="List extracted UI strings.")
    mode.add_argument("--audit", action="store_true", help="Audit fr/es/de translation CSV coverage.")
    mode.add_argument("--template", metavar="LANG", help="Generate starter CSV for a new locale.")
    parser.add_argument("--locales", default=",".join(DEFAULT_LOCALES), help="Comma-separated locales for --audit.")
    parser.add_argument("--dump-json", action="store_true", help="With --list, emit JSON array of strings.")
    args = parser.parse_args()

    if args.template:
        out = write_template(args.template)
        print(f"Wrote template {out.relative_to(REPO_ROOT)} ({len(extract_ui_strings())} strings)")
        return 0

    if args.list:
        strings = extract_ui_strings()
        if args.dump_json:
            print(json.dumps(strings, ensure_ascii=False, indent=2))
        else:
            print(f"Extracted {len(strings)} unique UI strings:")
            for s in strings:
                print(s)
        return 0

    locales = tuple(x.strip().lower() for x in args.locales.split(",") if x.strip())
    report = audit_translations(locales=locales)
    ok = True
    for lang, info in report.items():
        status = "OK"
        if (
            not info["exists"]
            or info["missing"]
            or info["empty"]
            or info["duplicates"]
            or info["placeholder_errors"]
            or info["malformed_rows"]
        ):
            status = "FAIL"
            ok = False
        print(
            f"[{status}] {lang}: rows={info['total_rows']}/{info['total_expected']} "
            f"missing={len(info['missing'])} empty={len(info['empty'])} "
            f"dup={len(info['duplicates'])} placeholder_err={len(info['placeholder_errors'])} "
            f"malformed={len(info['malformed_rows'])}"
        )
        if info["missing"]:
            print(f"  missing sample: {info['missing'][:5]}")
        if info["empty"]:
            print(f"  empty sample: {info['empty'][:5]}")
        if info["placeholder_errors"]:
            print(f"  placeholder errors: {info['placeholder_errors'][:5]}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
