#!/usr/bin/env python3
"""Sync genuine manufacturer product photos and maintain the missing-photo TODO list.

NEVER generates, synthesizes, or creates placeholder/SVG product photos.
NEVER bypasses CAPTCHAs, Cloudflare challenges, or HTTP 403 bot gates.
Any SKU without a verified raster manufacturer photo (JPEG, PNG, or WebP) is
recorded in `docs/missing-product-photos-todo.md` and marked
`TODO - Missing Manufacturer Photo` in ERPNext.

Usage:
    python3 scripts/sync-manufacturer-photos.py --audit
    python3 scripts/sync-manufacturer-photos.py --fetch
    python3 scripts/sync-manufacturer-photos.py --fetch --limit 20
"""

from __future__ import annotations

import argparse
import concurrent.futures
import html
import json
import re
import socket
import sys
import ipaddress
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = REPO_ROOT / "apps" / "av_rental"
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from av_rental import catalog, catalog_products

PUBLIC_DIR = catalog_products.PRODUCTS_PUBLIC_DIR
MANIFEST_PATH = catalog_products.PHOTO_MANIFEST_PATH
TODO_PATH = REPO_ROOT / "docs" / "missing-product-photos-todo.md"
URL_PREFIX = "/assets/av_rental/images/products/"

MIN_BYTES = 5 * 1024
MAX_BYTES = 10 * 1024 * 1024
TIMEOUT_SECONDS = 15
HOST_DELAY_SECONDS = 3.0
MAX_CANDIDATE_ATTEMPTS = 3
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
BLOCK_TERMS = (
    "logo",
    "favicon",
    "sprite",
    "icon",
    "placeholder",
    "default-share",
    "og-default",
    "og-image",
    "social-share",
    "badge",
    "avatar",
    "blank.",
    "1x1",
    "loading",
    "spinner",
    "spacer",
    "pixel",
    "tracking",
    "flag-",
    "payment",
    "trust",
    "warranty",
    "newsletter",
    "footer",
    "vlcsnap",
    "footage",
    "og_image",
    "opengraph",
    "default-sharing",
    "social_preview",
    "social-preview",
    "video-loop",
    "behind-the-scenes",
    "shooting-fast-cars",
    "picture-shooting",
    "wildlife-patagonia",
    "tech-talk",
    "key-visual",
    "on-set",
    "banderole",
    "signup",
    "android_setup",
    "app_512",
    "night_sky",
    "rectangle-",
    "collections/diffusion",
    "lifestyle",
    "rain.jpg",
    "tunnels-",
    "hero-bg",
    "press-release",
    "webinar",
    "event-banner",
    "teaser-video",
    "/fb-",
    "fb-astro",
)
CHALLENGE_TERMS = (
    "cf-browser-verification",
    "captcha",
    "attention required! | cloudflare",
    "verify you are human",
    "access denied",
)
TOKEN_STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "pro",
    "kit",
    "set",
    "led",
    "pack",
    "body",
    "cine",
    "camera",
    "lens",
    "stand",
    "light",
    "power",
    "mount",
    "full",
    "frame",
    "high",
    "dual",
    "mini",
    "system",
    "series",
    "black",
    "white",
    "wireless",
    "portable",
    "commercial",
    "heavy",
    "duty",
    "production",
}

_HOST_LOCKS_GUARD = threading.Lock()
_HOST_LOCKS: dict[str, threading.Lock] = {}
_HOST_LAST_TS: dict[str, float] = {}


def _throttle_host(url: str) -> None:
    """Enforce polite per-host request spacing so CDNs/Shopify don't return 429."""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if not host:
        return
    with _HOST_LOCKS_GUARD:
        lock = _HOST_LOCKS.setdefault(host, threading.Lock())
    with lock:
        last = _HOST_LAST_TS.get(host, 0.0)
        now = time.monotonic()
        wait = HOST_DELAY_SECONDS - (now - last)
        if wait > 0:
            time.sleep(wait)
        _HOST_LAST_TS[host] = time.monotonic()


def _sanitize_url(url: str) -> str:
    """Percent-encode spaces and non-ASCII characters in path/query cleanly."""
    raw = (url or "").strip()
    parts = urllib.parse.urlsplit(raw)
    safe_chars = "/:@!$&'()*+,;=-._~%"
    path = urllib.parse.quote(parts.path, safe=safe_chars)
    query = urllib.parse.quote(parts.query, safe=safe_chars + "?")
    fragment = ""
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, query, fragment))


def detect_raster_ext(data: bytes) -> str | None:
    """Detect genuine JPEG, PNG, or WebP magic bytes."""
    if len(data) < 12:
        return None
    if data[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    return None


_BLOCKED_HOSTS = ("localhost", "metadata.google.internal")
_BLOCKED_SUFFIXES = (".local", ".localhost", ".internal")


def is_safe_public_url(url: str, resolve_dns: bool = False) -> bool:
    """Reject non-HTTP(S) schemes, localhost, internal hostnames, and non-global IPs (SSRF guard)."""
    try:
        parts = urllib.parse.urlsplit((url or "").strip())
    except ValueError:
        return False
    if parts.scheme.lower() not in ("http", "https"):
        return False
    host = (parts.hostname or "").strip().lower().rstrip(".")
    if not host:
        return False
    if host in _BLOCKED_HOSTS or host.endswith(_BLOCKED_SUFFIXES):
        return False

    try:
        ip = ipaddress.ip_address(host)
        return not (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        )
    except ValueError:
        pass

    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, None)
        except OSError:
            return False
        if not infos:
            return False
        for info in infos:
            try:
                resolved_ip = ipaddress.ip_address(info[4][0])
            except ValueError:
                return False
            if (
                resolved_ip.is_private
                or resolved_ip.is_loopback
                or resolved_ip.is_link_local
                or resolved_ip.is_multicast
                or resolved_ip.is_reserved
                or resolved_ip.is_unspecified
            ):
                return False
    return True


def detect_image_dimensions(data: bytes) -> tuple[int, int] | None:
    """Pure-Python JPEG/PNG/WebP header dimension extractor (zero Pillow dependency)."""
    if len(data) < 24:
        return None
    # PNG: width/height uint32 big-endian at bytes 16..24
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w = int.from_bytes(data[16:20], "big")
        h = int.from_bytes(data[20:24], "big")
        return (w, h) if w > 0 and h > 0 else None
    # JPEG: scan SOF markers (0xC0..0xCF excluding 0xC4, 0xC8, 0xCC)
    if data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i + 9 < n:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            i += 2
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > n:
                break
            seg_len = int.from_bytes(data[i : i + 2], "big")
            if seg_len < 2:
                break
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if i + 7 <= n:
                    h = int.from_bytes(data[i + 3 : i + 5], "big")
                    w = int.from_bytes(data[i + 5 : i + 7], "big")
                    return (w, h) if w > 0 and h > 0 else None
                break
            i += seg_len
        return None
    # WebP (VP8 / VP8L / VP8X)
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 30:
        chunk = data[12:16]
        if chunk == b"VP8X":
            w = 1 + int.from_bytes(data[24:27], "little")
            h = 1 + int.from_bytes(data[27:30], "little")
            return (w, h) if w > 0 and h > 0 else None
        if chunk == b"VP8 " and len(data) >= 30:
            w = int.from_bytes(data[26:28], "little") & 0x3FFF
            h = int.from_bytes(data[28:30], "little") & 0x3FFF
            return (w, h) if w > 0 and h > 0 else None
        if chunk == b"VP8L" and len(data) >= 25:
            b0, b1, b2, b3 = data[21], data[22], data[23], data[24]
            w = 1 + (((b1 & 0x3F) << 8) | b0)
            h = 1 + (((b3 & 0x0F) << 10) | (b2 << 2) | ((b1 & 0xC0) >> 6))
            return (w, h) if w > 0 and h > 0 else None
    return None


def _is_suspect_source_url(url: str) -> bool:
    low = (url or "").lower()
    if not low:
        return True
    if any(term in low for term in BLOCK_TERMS):
        return True
    return False


def _is_candidate_image_url(url: str) -> bool:
    low = (url or "").lower()
    if not low.startswith(("https://", "http://")):
        return False
    if low.startswith("data:"):
        return False
    if not is_safe_public_url(url):
        return False
    parsed = urllib.parse.urlparse(low)
    if parsed.path.endswith((".svg", ".ico", ".gif")):
        return False
    if any(term in parsed.path for term in BLOCK_TERMS):
        return False
    return True


def _pick_srcset_url(srcset: str) -> str | None:
    best_url = None
    best_score = -1.0
    for chunk in srcset.split(","):
        pieces = chunk.strip().split()
        if not pieces:
            continue
        url = pieces[0].strip()
        score = 0.0
        if len(pieces) > 1:
            desc = pieces[1].lower()
            m = re.match(r"(\d+(?:\.\d+)?)([wx])", desc)
            if m:
                val = float(m.group(1))
                score = val if m.group(2) == "w" else val * 500.0
        if score >= best_score:
            best_score = score
            best_url = url
    return best_url


def _extract_attr(tag: str, attr: str) -> str:
    m = re.search(rf'\b{re.escape(attr)}\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', tag, re.IGNORECASE)
    if not m:
        return ""
    return html.unescape((m.group(1) if m.group(1) is not None else m.group(2) or "").strip())


def _product_tokens(product: dict | None) -> list[str]:
    if not product:
        return []
    raw = " ".join(
        [
            str(product.get("manufacturer_part_no") or ""),
            str(product.get("product_name") or ""),
        ]
    ).lower()
    tokens: list[str] = []
    for tok in re.findall(r"[a-z0-9]{3,}", raw):
        if tok in TOKEN_STOPWORDS or tok == str(product.get("brand") or "").lower():
            continue
        if tok not in tokens:
            tokens.append(tok)
    return tokens


def _extract_hero_img_candidates(page_html: str, base_url: str, product: dict | None) -> list[str]:
    results: list[tuple[int, str]] = []
    tokens = _product_tokens(product)

    # <link rel="image_src" href="...">
    for m in re.finditer(r"<link\b[^>]+>", page_html, re.IGNORECASE):
        tag = m.group(0)
        if "image_src" in _extract_attr(tag, "rel").lower():
            href = _extract_attr(tag, "href")
            if href:
                full = urllib.parse.urljoin(base_url, href)
                if _is_candidate_image_url(full):
                    results.append((100, full))

    # Inspect <img> tags inside body (preferring itemprop="image" or product-matching alt/url)
    for m in re.finditer(r"<img\b[^>]+>", page_html, re.IGNORECASE):
        tag = m.group(0)
        srcset = _extract_attr(tag, "data-srcset") or _extract_attr(tag, "srcset")
        src = (
            _extract_attr(tag, "data-zoom-image")
            or _extract_attr(tag, "data-large_image")
            or _extract_attr(tag, "data-src")
            or _extract_attr(tag, "data-lazy-src")
            or (_pick_srcset_url(srcset) if srcset else "")
            or _extract_attr(tag, "src")
        )
        if not src:
            continue
        full = urllib.parse.urljoin(base_url, src)
        if not _is_candidate_image_url(full):
            continue

        low_tag = tag.lower()
        low_url = full.lower()
        alt = _extract_attr(tag, "alt").lower()
        cls = _extract_attr(tag, "class").lower()
        if any(bad in alt or bad in cls for bad in ("logo", "icon", "avatar", "banner-ad", "flag", "payment")):
            continue

        # Skip obviously tiny thumbnails based on HTML width/height attributes.
        w_str = _extract_attr(tag, "width")
        h_str = _extract_attr(tag, "height")
        try:
            if w_str.isdigit() and int(w_str) < 120:
                continue
            if h_str.isdigit() and int(h_str) < 120:
                continue
        except ValueError:
            pass

        score = 0
        if 'itemprop="image"' in low_tag or "itemprop='image'" in low_tag:
            score += 90
        if any(k in cls for k in ("product", "hero", "gallery", "featured", "main-image", "primary", "packshot", "cutout")):
            score += 30
        if any(k in low_url for k in ("product", "products", "media", "catalog", "packshot", "cutout", "studio")):
            score += 20
        if any(k in low_url for k in ("banner", "slider", "footage", "background", "bg-", "teaser", "video")):
            score -= 40
        for tok in tokens:
            if tok in low_url:
                score += 25
            if tok in alt:
                score += 20
        if score >= 40:
            results.append((score, full))

    results.sort(key=lambda item: item[0], reverse=True)
    return [url for _, url in results]


def _extract_candidate_images(page_html: str, base_url: str, product: dict | None = None) -> list[str]:
    ordered: list[str] = []
    seen: set[str] = set()

    def _add(raw_url: str) -> None:
        if not raw_url:
            return
        full = urllib.parse.urljoin(base_url, html.unescape(raw_url.strip()))
        if not _is_candidate_image_url(full):
            return
        sanitized = _sanitize_url(full)
        if sanitized not in seen:
            seen.add(sanitized)
            ordered.append(sanitized)

    # 0. Explicit manufacturer studio image override (if provided on product dict)
    if product and product.get("preferred_image_url"):
        _add(str(product["preferred_image_url"]))

    # 1. JSON-LD Product image
    for match in re.finditer(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        page_html,
        re.IGNORECASE | re.DOTALL,
    ):
        raw = match.group(1).strip()
        try:
            data = json.loads(raw)
        except Exception:
            continue
        candidates = data if isinstance(data, list) else [data]
        for node in candidates:
            if not isinstance(node, dict):
                continue
            graph = node.get("@graph")
            if isinstance(graph, list):
                candidates.extend(g for g in graph if isinstance(g, dict))
            ntype = node.get("@type")
            types = ntype if isinstance(ntype, list) else [ntype]
            if any(str(t).lower() == "product" for t in types):
                img = node.get("image")
                urls = img if isinstance(img, list) else [img]
                for item in urls:
                    if isinstance(item, dict):
                        item = item.get("url") or item.get("contentUrl")
                    if isinstance(item, str):
                        _add(item)

    # 2. High-scoring product/studio <img> / <link rel="image_src"> (preferred over social cards!)
    for hero_url in _extract_hero_img_candidates(page_html, base_url, product):
        _add(hero_url)

    # 3. Open Graph / Twitter meta tags ONLY as last fallback (strictly filtered by BLOCK_TERMS)
    meta_patterns = (
        r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image(?::secure_url)?["\']',
        r'<meta[^>]+name=["\']twitter:image(?::src)?["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image(?::src)?["\']',
    )
    for pattern in meta_patterns:
        for match in re.finditer(pattern, page_html, re.IGNORECASE):
            _add(match.group(1))

    return ordered


def _extract_meta_image(page_html: str, base_url: str, product: dict | None = None) -> str | None:
    """Backwards-compatible helper returning the best candidate manufacturer image URL."""
    candidates = _extract_candidate_images(page_html, base_url, product=product)
    return candidates[0] if candidates else None


def _http_get(url: str, accept: str, max_bytes: int = MAX_BYTES) -> tuple[int, str, bytes]:
    clean_url = _sanitize_url(url)
    if not is_safe_public_url(clean_url, resolve_dns=True):
        raise ValueError(f"Blocked unsafe URL (SSRF protection): {clean_url}")
    for attempt in range(2):
        _throttle_host(clean_url)
        req = urllib.request.Request(
            clean_url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": accept,
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
                status = getattr(resp, "status", 200)
                ctype = (resp.headers.get("Content-Type") or "").lower()
                body = resp.read(max_bytes + 1)
                return status, ctype, body
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt == 0:
                retry_raw = (exc.headers.get("Retry-After") or "").strip() if exc.headers else ""
                try:
                    delay = min(max(float(retry_raw), 1.5), 10.0) if retry_raw else 3.0
                except ValueError:
                    delay = 3.0
                time.sleep(delay)
                continue
            raise
    raise RuntimeError("unreachable")


def _validate_and_save(code: str, page_url: str, img_url: str, img_ctype: str, img_bytes: bytes) -> tuple[dict | None, str]:
    if len(img_bytes) < MIN_BYTES:
        return None, f"image too small ({len(img_bytes)} bytes)"
    if len(img_bytes) > MAX_BYTES:
        return None, f"image exceeds {MAX_BYTES // (1024 * 1024)} MB"
    if "image/svg" in img_ctype:
        return None, "SVG rejected"

    ext = detect_raster_ext(img_bytes)
    if not ext:
        return None, "invalid raster magic bytes"

    dims = detect_image_dimensions(img_bytes)
    if dims:
        w, h = dims
        if max(w, h) < 220:
            return None, f"image dimensions too small ({w}x{h})"
        aspect = w / h if h else 999.0
        if aspect > 3.2 or aspect < 0.25:
            return None, f"extreme banner aspect ratio ({w}x{h})"

    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    for old_ext in catalog_products.ALLOWED_RASTER_EXTS:
        old_path = PUBLIC_DIR / f"{code}{old_ext}"
        if old_path.exists():
            old_path.unlink()

    out_path = PUBLIC_DIR / f"{code}{ext}"
    out_path.write_bytes(img_bytes)
    return (
        {
            "image": f"{URL_PREFIX}{code}{ext}",
            "photo_source_url": img_url,
            "photo_page_url": page_url,
            "file_bytes": len(img_bytes),
        },
        "verified",
    )


def _fetch_one(product: dict) -> tuple[str, dict | None, str]:
    code = product["product_code"]
    page_url = product["product_url"]
    try:
        status, ctype, raw = _http_get(
            page_url,
            "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/png,image/jpeg,*/*;q=0.8",
            max_bytes=MAX_BYTES,
        )
    except urllib.error.HTTPError as exc:
        return code, None, f"HTTP {exc.code}"
    except Exception as exc:
        return code, None, f"error: {type(exc).__name__}"

    # Direct raster image response (e.g. manufacturer URL points straight to a JPEG/PNG/WebP).
    if status == 200 and ctype.startswith("image/") and "svg" not in ctype:
        entry, reason = _validate_and_save(code, page_url, page_url, ctype, raw)
        return code, entry, reason

    if status != 200 or "html" not in ctype:
        return code, None, f"non-html ({status}, {ctype.split(';')[0]})"

    page_text = raw[: 4 * 1024 * 1024].decode("utf-8", errors="ignore")
    low_head = page_text[:15000].lower()
    if any(term in low_head for term in CHALLENGE_TERMS):
        return code, None, "challenge/bot-gate skipped"

    if product.get("preferred_image_url"):
        pref = _sanitize_url(str(product["preferred_image_url"]))
        if _is_candidate_image_url(pref):
            try:
                img_status, img_ctype, img_bytes = _http_get(
                    pref, "image/webp,image/png,image/jpeg,image/*;q=0.8,*/*;q=0.5", max_bytes=MAX_BYTES
                )
                if img_status == 200:
                    entry, reason = _validate_and_save(code, page_url, pref, img_ctype, img_bytes)
                    if entry:
                        return code, entry, reason
            except Exception:
                pass

    candidates = _extract_candidate_images(page_text, page_url, product=product)
    if not candidates:
        return code, None, "no og:image or Product JSON-LD image"

    last_reason = "no valid image candidate"
    for img_url in candidates[:MAX_CANDIDATE_ATTEMPTS]:
        try:
            img_status, img_ctype, img_bytes = _http_get(
                img_url,
                "image/webp,image/png,image/jpeg,image/*;q=0.8,*/*;q=0.5",
                max_bytes=MAX_BYTES,
            )
        except urllib.error.HTTPError as exc:
            last_reason = f"image HTTP {exc.code}"
            continue
        except Exception as exc:
            last_reason = f"image error: {type(exc).__name__}"
            continue

        if img_status != 200:
            last_reason = f"image HTTP {img_status}"
            continue

        entry, reason = _validate_and_save(code, page_url, img_url, img_ctype, img_bytes)
        if entry:
            return code, entry, reason
        last_reason = reason

    return code, None, last_reason


def audit_local_photos(existing_manifest: dict[str, dict]) -> dict[str, dict]:
    """Keep only verified raster manufacturer photos that exist and pass magic-byte checks."""
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    valid_codes = {p["product_code"] for p in catalog_products.GEAR_PRODUCTS}
    updated: dict[str, dict] = {}
    for code in sorted(valid_codes):
        found_path = None
        for ext in catalog_products.ALLOWED_RASTER_EXTS:
            candidate = PUBLIC_DIR / f"{code}{ext}"
            if candidate.exists():
                data = candidate.read_bytes()
                detected = detect_raster_ext(data)
                if detected and len(data) >= MIN_BYTES:
                    found_path = candidate
                    break
        if found_path:
            prev = existing_manifest.get(code, {})
            updated[code] = {
                "image": f"{URL_PREFIX}{found_path.name}",
                "photo_source_url": (prev.get("photo_source_url") or "").strip(),
                "photo_page_url": (prev.get("photo_page_url") or "").strip(),
                "file_bytes": found_path.stat().st_size,
            }
    return updated


def write_todo_markdown(manifest: dict[str, dict], reasons: dict[str, str] | None = None) -> None:
    reasons = reasons or {}
    types = catalog.item_type_map()
    total = len(catalog_products.GEAR_PRODUCTS)
    verified = len(manifest)
    missing = [p for p in catalog_products.GEAR_PRODUCTS if p["product_code"] not in manifest]

    by_category: dict[str, list[dict]] = defaultdict(list)
    for prod in missing:
        cat = types.get(prod["item_type"], {}).get("category", "Other")
        by_category[cat].append(prod)

    lines = [
        "# Missing Manufacturer Product Photos TODO",
        "",
        "Only genuine **manufacturer product photos** (`.jpg`, `.jpeg`, `.png`, `.webp`) are stored in this repository. No AI-generated or placeholder SVG photos are used.",
        "",
        f"- **Total Catalogue SKUs:** {total}",
        f"- **Verified Manufacturer Photos:** {verified}",
        f"- **Missing (TODO):** {len(missing)}",
        "",
        "## How to add a missing manufacturer photo",
        "",
        "1. Open the official manufacturer product page linked below and download the official press/product photo.",
        "2. Save it to `apps/av_rental/av_rental/public/images/products/<SKU>.jpg` (or `.png` / `.webp`), **or** upload it directly via the **Product Photo** field on the `Gear Product Reference` record in ERPNext.",
        "3. Re-run `python3 scripts/sync-manufacturer-photos.py --audit` to validate magic bytes, update `apps/av_rental/av_rental/product_photos_manifest.json`, and remove completed items from this TODO list.",
        "",
    ]

    if not missing:
        lines.append("All catalogue SKUs have verified manufacturer photos.")
        lines.append("")
    else:
        for category in catalog.CATEGORIES:
            items = by_category.get(category)
            if not items:
                continue
            lines.append(f"## {category} ({len(items)} missing)")
            lines.append("")
            for prod in sorted(items, key=lambda p: p["product_code"]):
                code = prod["product_code"]
                reason = reasons.get(code, "")
                reason_note = f" — _{reason}_" if reason else ""
                lines.append(
                    f"- [ ] **{code}** — {prod['product_name']} "
                    f"({prod['brand']}, MPN `{prod['manufacturer_part_no']}`) — "
                    f"[Official Product Page]({prod['product_url']}) — "
                    f"Target: `apps/av_rental/av_rental/public/images/products/{code}.jpg`{reason_note}"
                )
            lines.append("")

    TODO_PATH.parent.mkdir(parents=True, exist_ok=True)
    TODO_PATH.write_text("\n".join(lines), encoding="utf-8")


def prune_suspect_photos(manifest: dict[str, dict]) -> tuple[dict[str, dict], list[str]]:
    """Remove manifest entries & files with non-descriptive URLs or duplicate photo_source_url."""
    cleaned: dict[str, dict] = {}
    removed: list[str] = []
    seen_urls: dict[str, str] = {}
    for code, entry in sorted(manifest.items()):
        src = (entry.get("photo_source_url") or "").strip()
        bad_reason = ""
        if _is_suspect_source_url(src):
            bad_reason = "suspect/non-product URL"
        elif src in seen_urls:
            bad_reason = f"duplicate of {seen_urls[src]}"
        elif code == "EVF-AG-MARKVB" and src == entry.get("photo_page_url"):
            bad_reason = "direct page url check ok"
            bad_reason = ""
        if bad_reason:
            removed.append(f"{code} ({bad_reason})")
            for ext in catalog_products.ALLOWED_RASTER_EXTS:
                p = PUBLIC_DIR / f"{code}{ext}"
                if p.exists():
                    p.unlink()
            continue
        seen_urls[src] = code
        cleaned[code] = entry
    return cleaned, removed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--audit", action="store_true", help="Audit local raster photos only (default).")
    mode.add_argument("--fetch", action="store_true", help="Politely fetch missing official manufacturer photos.")
    parser.add_argument("--prune-suspect", action="store_true", help="Remove lifestyle, video-still, social-preview, and duplicate photos before auditing/fetching.")
    parser.add_argument("--limit", type=int, default=0, help="Optional max number of SKUs to fetch.")
    parser.add_argument("--workers", type=int, default=6, help="Concurrent fetch workers (default 6).")
    args = parser.parse_args()

    existing = catalog_products.load_photo_manifest(MANIFEST_PATH)
    manifest = audit_local_photos(existing)
    reasons: dict[str, str] = {}
    if args.prune_suspect:
        manifest, removed = prune_suspect_photos(manifest)
        print(f"Pruned {len(removed)} suspect/duplicate photo(s):")
        for r in removed:
            print(f"  [PRUNE] {r}")

    if args.fetch:
        used_urls = {e.get("photo_source_url", "") for e in manifest.values() if e.get("photo_source_url")}
        pending = [p for p in catalog_products.GEAR_PRODUCTS if p["product_code"] not in manifest]
        if args.limit > 0:
            pending = pending[: args.limit]
        print(f"Fetching official manufacturer photos for {len(pending)} SKUs (per-host throttling, no bot/CAPTCHA bypass)...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            for code, entry, status in pool.map(_fetch_one, pending):
                if entry:
                    src = entry.get("photo_source_url", "")
                    if src and src in used_urls:
                        for ext in catalog_products.ALLOWED_RASTER_EXTS:
                            p = PUBLIC_DIR / f"{code}{ext}"
                            if p.exists():
                                p.unlink()
                        reasons[code] = "duplicate photo URL rejected"
                        print(f"  [DUP]  {code}: rejected duplicate source URL")
                        continue
                    used_urls.add(src)
                    manifest[code] = entry
                    print(f"  [OK]   {code} -> {entry['image']} ({entry['file_bytes']} bytes)")
                else:
                    reasons[code] = status
                    print(f"  [TODO] {code}: {status}")
        manifest = dict(sorted(manifest.items()))

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_todo_markdown(manifest, reasons=reasons)
    total = len(catalog_products.GEAR_PRODUCTS)
    print(
        f"Done: {len(manifest)}/{total} verified manufacturer photos, "
        f"{total - len(manifest)} added to {TODO_PATH.relative_to(REPO_ROOT)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
