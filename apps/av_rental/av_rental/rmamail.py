"""Zero-PII supplier RMA email analyzer (unit/component SN match, carrier, tracking, ETA).

Scrubs personal email addresses and phone numbers before persisting any note.
Pure Python, zero Frappe imports.
"""

from __future__ import annotations

import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
PHONE_RE = re.compile(r"(?:\+?\d[\d\s\-()]{7,}\d)")
RMA_RE = re.compile(r"\b(?:RMA|RA|CASE|SR)[#:\s-]*([A-Z0-9][A-Z0-9-]{3,24})\b", re.IGNORECASE)
TRACKING_PATTERNS = (
    ("UPS", re.compile(r"\b(1Z[0-9A-Z]{16})\b")),
    ("DHL", re.compile(r"\b(?:JD|JJD)\d{10,20}\b|\b(\d{10})\b")),
    ("FedEx", re.compile(r"\b(\d{12}|\d{15}|\d{20})\b")),
)
ETA_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")

DOMAIN_BRAND_MAP = {
    "arri.com": ("ARRI", "ARRI Service"),
    "aputure.com": ("Aputure", "Aputure Support"),
    "astera-led.com": ("Astera", "Astera Service"),
    "cookeoptics.com": ("Cooke", "Cooke Optics Service"),
    "zeiss.com": ("ZEISS", "ZEISS Cine Service"),
    "sony.com": ("Sony", "Sony Pro Service"),
    "red.com": ("RED", "RED Service"),
    "rosco.com": ("Rosco", "Rosco Service"),
    "malighting.com": ("MA Lighting", "MA Lighting Support"),
    "robe.cz": ("Robe", "Robe Lighting Service"),
}


def extract_domain(sender_email: str) -> str:
    m = EMAIL_RE.search(sender_email or "")
    return m.group(1).lower() if m else ""


def sanitize_text(text: str, max_len: int = 500) -> str:
    """Scrub personal email addresses and phone numbers from email excerpts."""
    cleaned = EMAIL_RE.sub(lambda m: f"[redacted@{m.group(1).lower()}]", text or "")
    cleaned = PHONE_RE.sub("[redacted-phone]", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len]


def _detect_status(text_low: str) -> str:
    if any(k in text_low for k in ("shipped back", "dispatched back", "return shipment", "out for return")):
        return "Return In Transit"
    if any(k in text_low for k in ("received at", "on our bench", "service bench", "at bench", "diagnosis", "arrived at service")):
        return "At Supplier Bench"
    if any(k in text_low for k in ("delayed", "backorder", "awaiting parts", "exception")):
        return "Exception / Delayed"
    if any(k in text_low for k in ("delivered", "signed for")):
        return "Delivered"
    return "In Transit"


def analyze_email(
    subject: str,
    body: str,
    sender_email: str = "",
    known_units: list[str] | None = None,
    known_components: list[str] | None = None,
) -> dict:
    """Extract zero-PII structured RMA/tracking signals from a supplier service email."""
    domain = extract_domain(sender_email)
    brand_hint, supplier_label = ("", domain)
    for dom, pair in DOMAIN_BRAND_MAP.items():
        if domain == dom or domain.endswith("." + dom):
            brand_hint, supplier_label = pair
            break

    combined = f"{subject or ''}\n{body or ''}"
    combined_up = combined.upper()
    combined_low = combined.lower()

    matched_units = [u for u in (known_units or []) if u and u.upper() in combined_up]
    matched_comps = [c for c in (known_components or []) if c and c.upper() in combined_up]

    rma_match = RMA_RE.search(combined)
    rma_number = rma_match.group(1).upper() if rma_match else ""

    carrier, tracking = "", ""
    for cname, pat in TRACKING_PATTERNS:
        m = pat.search(combined)
        if m:
            carrier = cname
            tracking = next((g for g in m.groups() if g), m.group(0))
            break

    eta_match = ETA_RE.search(combined)
    eta = eta_match.group(1) if eta_match else ""

    return {
        "sender_domain": domain,
        "brand_hint": brand_hint,
        "supplier_label": supplier_label,
        "rma_number": rma_number,
        "carrier": carrier,
        "tracking_number": tracking,
        "status": _detect_status(combined_low),
        "estimated_delivery": eta,
        "matched_units": sorted(set(matched_units)),
        "matched_components": sorted(set(matched_comps)),
        "sanitized_subject": sanitize_text(subject, max_len=140),
        "sanitized_note": sanitize_text(body, max_len=360),
    }
