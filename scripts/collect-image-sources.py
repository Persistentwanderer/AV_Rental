#!/usr/bin/env python3
"""Extend product_image_sources.csv from official manufacturer product pages.

Adds a row only when the product page yields an image URL that returns image
bytes. Existing rows are kept. Writes the CSV after each successful batch.
"""

from __future__ import annotations

import csv
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

REPO = Path(__file__).resolve().parents[1]
APP = REPO / "apps" / "av_rental"
sys.path.insert(0, str(APP))

from av_rental.catalog_products import GEAR_PRODUCTS  # noqa: E402

OUT = APP / "av_rental" / "data" / "product_image_sources.csv"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
TIMEOUT = 15
OG_RE = re.compile(
    r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]+content=["\']([^"\']+)["\']',
    re.I,
)
OG_RE_REV = re.compile(
    r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']',
    re.I,
)
IMG_RE = re.compile(
    r'(?:src|data-src|data-large_image)=["\']([^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*)["\']',
    re.I,
)
SKIP_TOKENS = (
    "logo",
    "favicon",
    "sprite",
    "placeholder",
    "icon",
    "avatar",
    "banner",
    "social",
    "payment",
)


def fetch(url: str, accept: str, limit: int) -> tuple[bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return resp.read(limit), resp.headers.get("Content-Type", "")


def looks_like_image(data: bytes) -> bool:
    return data.startswith((b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n", b"RIFF", b"GIF8"))


def candidate_urls(html: str, page_url: str) -> list[str]:
    found: list[str] = []
    for match in (OG_RE.search(html), OG_RE_REV.search(html)):
        if match:
            found.append(urljoin(page_url, match.group(1).strip()))
    for href in IMG_RE.findall(html):
        found.append(urljoin(page_url, href.strip()))
    cleaned: list[str] = []
    for url in found:
        if not url.startswith("https://") or len(url) > 512:
            continue
        low = url.lower()
        if any(token in low for token in SKIP_TOKENS):
            continue
        if url not in cleaned:
            cleaned.append(url)
    return cleaned[:8]


def image_ok(url: str) -> bool:
    try:
        data, ctype = fetch(url, "image/*,*/*", 64)
    except (urllib.error.URLError, TimeoutError, ValueError):
        return False
    if "html" in ctype.lower():
        return False
    return looks_like_image(data)


def load_rows() -> dict[str, dict]:
    rows: dict[str, dict] = {}
    if not OUT.exists():
        return rows
    with OUT.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows[row["sku"]] = row
    return rows


def write_rows(rows: dict[str, dict]) -> None:
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["sku", "brand", "product_page_url", "image_url", "image_url_2", "filename"],
        )
        writer.writeheader()
        for code in sorted(rows):
            writer.writerow(rows[code])


def main() -> int:
    rows = load_rows()
    added = 0
    for product in GEAR_PRODUCTS:
        code = product["product_code"]
        current = rows.get(code) or {}
        if (current.get("image_url") or "").startswith("https://"):
            continue
        page = (product.get("product_url") or "").strip()
        if not page.startswith("https://"):
            print(f"[NOPAGE] {code}", flush=True)
            continue
        html = ""
        for attempt in range(3):
            try:
                raw, ctype = fetch(page, "text/html", 900_000)
                if "html" in ctype.lower() or raw[:32].lstrip().startswith((b"<", b"<!")):
                    html = raw.decode("utf-8", errors="replace")
                break
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt < 2:
                    time.sleep(4 * (attempt + 1))
                    continue
                print(f"[SKIP] {code}: {exc}", flush=True)
                break
            except (urllib.error.URLError, TimeoutError, ValueError) as exc:
                print(f"[SKIP] {code}: {exc}", flush=True)
                break
        if not html:
            time.sleep(0.25)
            continue
        chosen = ""
        second = ""
        for url in candidate_urls(html, page):
            if not image_ok(url):
                continue
            if not chosen:
                chosen = url
            elif url != chosen:
                second = url
                break
        if not chosen:
            print(f"[NONE] {code}", flush=True)
            time.sleep(0.25)
            continue
        rows[code] = {
            "sku": code,
            "brand": product.get("brand") or "",
            "product_page_url": page,
            "image_url": chosen,
            "image_url_2": second,
            "filename": f"{code}.jpg",
        }
        added += 1
        print(f"[OK] {code}", flush=True)
        if added % 15 == 0:
            write_rows(rows)
        time.sleep(0.25)
    write_rows(rows)
    print(f"Wrote {len(rows)} rows, {added} new", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
