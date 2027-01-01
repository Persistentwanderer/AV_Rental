#!/usr/bin/env python3
"""Collect manufacturer specs from official product pages.

Only records a value when the page text states it clearly. Does not guess.
Writes apps/av_rental/av_rental/catalog_collected_specs.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

REPO = Path(__file__).resolve().parents[1]
APP = REPO / "apps" / "av_rental"
sys.path.insert(0, str(APP))

from av_rental.catalog_products import GEAR_PRODUCTS  # noqa: E402

OUT = APP / "av_rental" / "catalog_collected_specs.json"
USER_AGENT = "AV-Rental-spec-collector/1.0 (catalogue research)"
TIMEOUT = 12

WEIGHT_RE = re.compile(
    r"(?:weight(?:\s+in\s+kg)?(?:\s+net)?|net weight|nettogewicht|poids)\s*[:\s]*?(?:approx\.?\s*)?(\d+(?:[.,]\d+)?)\s*(kg|g)\b",
    re.I,
)
PACKED_WEIGHT_RE = re.compile(
    r"(?:packed|shipping|case)\s+weight\s*[:\s]*?(?:approx\.?\s*)?(\d+(?:[.,]\d+)?)\s*(kg|g)\b",
    re.I,
)
DIM_RE = re.compile(
    r"(?:dimensions?|measurements?|size)\s*(?:\([^)]*\))?\s*[:\s]*?(\d+(?:[.,]\d+)?)\s*[x×]\s*(\d+(?:[.,]\d+)?)\s*[x×]\s*(\d+(?:[.,]\d+)?)\s*(mm|cm)\b",
    re.I,
)
PDF_RE = re.compile(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', re.I)
POWER_RE = re.compile(r"(?:power consumption|power draw|rated power)\s*[:\s]*?(\d+(?:[.,]\d+)?)\s*W\b", re.I)
IP_RE = re.compile(r"\bIP\s?(\d{2})\b")


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/pdf"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        raw = resp.read(1_500_000)
        ctype = resp.headers.get("Content-Type", "")
    if "pdf" in ctype or url.lower().endswith(".pdf"):
        return ""
    return raw.decode("utf-8", errors="replace")


def _num(text: str) -> float:
    return float(text.replace(",", "."))


def _kg(value: str, unit: str) -> float:
    amount = _num(value)
    return round(amount / 1000.0, 3) if unit.lower() == "g" else round(amount, 3)


def _cm(value: str, unit: str) -> float:
    amount = _num(value)
    return round(amount / 10.0, 2) if unit.lower() == "mm" else round(amount, 2)


def extract(html: str, page_url: str) -> dict:
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)
    found: dict = {"source_url": page_url}
    weight = WEIGHT_RE.search(text)
    if weight:
        found["weight_kg"] = _kg(weight.group(1), weight.group(2))
        found["weight_source_url"] = page_url
        found["weight_data_tier"] = "Verified"
    packed = PACKED_WEIGHT_RE.search(text)
    if packed:
        found["packed_weight_kg"] = _kg(packed.group(1), packed.group(2))
    dims = DIM_RE.search(text)
    if dims:
        found["dimensions_cm"] = " x ".join(
            str(_cm(dims.group(i), dims.group(4))) for i in (1, 2, 3)
        )
        found["dimensions_source_url"] = page_url
    power = POWER_RE.search(text)
    if power:
        found["power_watts"] = _num(power.group(1))
        found["power_draw_source_url"] = page_url
    ip = IP_RE.search(text)
    if ip:
        found["ip_rating"] = f"IP{ip.group(1)}"
    manuals = []
    datasheets = []
    for href in PDF_RE.findall(html):
        absolute = urljoin(page_url, href)
        if not absolute.startswith("https://") or len(absolute) > 512:
            continue
        label = absolute.lower()
        if any(token in label for token in ("manual", "instruction", "user-guide", "userguide", "handbook")):
            manuals.append(absolute)
        elif any(token in label for token in ("datasheet", "data-sheet", "spec", "technical")):
            datasheets.append(absolute)
    if manuals:
        found["manual_url"] = manuals[0]
    if datasheets:
        found["datasheet_url"] = datasheets[0]
    useful = {k for k in found if k != "source_url"}
    return found if useful else {}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--brand", default="")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--delay", type=float, default=0.4)
    args = parser.parse_args()
    existing = {}
    if OUT.exists():
        existing = json.loads(OUT.read_text(encoding="utf-8"))
    rows = list(GEAR_PRODUCTS)
    if args.brand:
        rows = [row for row in rows if row.get("brand") == args.brand]
    if args.limit:
        rows = rows[: args.limit]
    ok = 0
    for row in rows:
        code = row["product_code"]
        url = (row.get("product_url") or "").strip()
        if not url.startswith("https://"):
            continue
        host = urlparse(url).netloc
        if host in {"www.mennekes.org", "www.lexproducts.com"} and row.get("brand") == "House Power":
            # House-built lines use a connector maker homepage, not an item page.
            continue
        try:
            html = fetch(url)
            found = extract(html, url) if html else {}
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            print(f"[SKIP] {code}: {exc}")
            time.sleep(args.delay)
            continue
        if found:
            existing[code] = found
            ok += 1
            print(f"[OK] {code}: {', '.join(k for k in found if k != 'source_url')}", flush=True)
        else:
            print(f"[NONE] {code}", flush=True)
        if ok and ok % 25 == 0:
            OUT.write_text(json.dumps(existing, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        time.sleep(args.delay)
    OUT.write_text(json.dumps(existing, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {ok} newly parsed records, {len(existing)} total, to {OUT}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
