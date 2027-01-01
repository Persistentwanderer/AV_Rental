"""Online quote review, contract rendering, and SHA-256 digital signing engine.

Pure Python, zero Frappe imports.
"""

from __future__ import annotations

import hashlib
import html
import json
import secrets
from datetime import timedelta

from av_rental import domain

DEFAULT_QUOTE_CONFIG = {
    "expiry_days": 14,
    "require_signature": True,
    "prompt_deposit": True,
    "show_line_prices": True,
}

MAX_STROKES = 200
MAX_POINTS_PER_STROKE = 2000


def generate_quote_token() -> str:
    """Generate a cryptographically random URL-safe quote review token."""
    return secrets.token_urlsafe(32)


def normalize_signature_strokes(strokes) -> list[list[list[float]]]:
    """Validate and bound canvas signature strokes (list of polylines of [x, y] pairs)."""
    if isinstance(strokes, str):
        try:
            strokes = json.loads(strokes)
        except json.JSONDecodeError as exc:
            raise domain.DomainError("Signature strokes must be valid JSON") from exc
    if not isinstance(strokes, list) or not strokes:
        raise domain.DomainError("Draw a signature before accepting")
    if len(strokes) > MAX_STROKES:
        raise domain.DomainError(f"Too many signature strokes (max {MAX_STROKES})")

    cleaned: list[list[list[float]]] = []
    total_points = 0
    for stroke in strokes:
        if not isinstance(stroke, list) or len(stroke) < 2:
            continue
        if len(stroke) > MAX_POINTS_PER_STROKE:
            raise domain.DomainError(f"Signature stroke exceeds {MAX_POINTS_PER_STROKE} points")
        pts: list[list[float]] = []
        for pt in stroke:
            if not isinstance(pt, (list, tuple)) or len(pt) < 2:
                continue
            try:
                x = round(max(0.0, min(2000.0, float(pt[0]))), 2)
                y = round(max(0.0, min(1000.0, float(pt[1]))), 2)
            except (TypeError, ValueError) as exc:
                raise domain.DomainError("Signature coordinates must be numeric") from exc
            pts.append([x, y])
        if len(pts) >= 2:
            cleaned.append(pts)
            total_points += len(pts)

    if total_points < 2:
        raise domain.DomainError("Signature must contain at least one drawn stroke")
    return cleaned


def strokes_to_safe_svg(strokes, width: int = 420, height: int = 140) -> str:
    """Render sanitized inline SVG polyline paths strictly from validated floats."""
    norm = normalize_signature_strokes(strokes)
    w = max(100, min(1200, int(width)))
    h = max(60, min(600, int(height)))
    polylines = []
    for stroke in norm:
        pts_str = " ".join(f"{x:.2f},{y:.2f}" for x, y in stroke)
        polylines.append(
            f'<polyline fill="none" stroke="#111827" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round" points="{pts_str}"/>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="Digital signature">'
        f'<rect width="{w}" height="{h}" fill="#ffffff"/>'
        + "".join(polylines)
        + "</svg>"
    )


def quotation_description(path, line, charge_days):
    label = f"[{path}] {line.get('item_name') or line['item_code']} ({charge_days:g} charge days)"
    return "<br>".join(html.escape(text) for text in (label, line.get("external_remarks")) if text)


def build_quote_payload(
    project: dict,
    gear_lists: list[dict],
    lines: list[dict],
    financials: dict,
    config: dict | None = None,
) -> dict:
    """Build deterministic quote/contract payload including sections and temp equipment."""
    cfg = {**DEFAULT_QUOTE_CONFIG, **(config or {})}
    lists_by_name = {gl["name"]: gl for gl in gear_lists}
    show_prices = bool(cfg.get("show_line_prices", True))

    quote_lines = []
    prices = {r["rental_line"]: r for r in financials.get("baseline_rows", [])}
    from av_rental.catalog_kit_visibility import commercial_quote_lines

    lines = commercial_quote_lines(lines)
    for line in sorted(
        lines,
        key=lambda l: (
            domain.list_path(l["gear_list"], lists_by_name) if l.get("gear_list") in lists_by_name else "",
            l.get("item_code") or "",
            l.get("name") or "",
        ),
    ):
        ltype = line.get("line_type") or domain.LINE_TYPE_CATALOG
        is_comment = domain.is_comment_line(line)
        row = {
            "rental_line": line.get("name") or "",
            "list_path": (
                domain.list_path(line["gear_list"], lists_by_name)
                if line.get("gear_list") in lists_by_name
                else (line.get("gear_list") or "")
            ),
            "line_type": ltype,
            "item_code": "" if is_comment else (line.get("item_code") or ""),
            "item_name": line.get("item_name") or line.get("description") or "",
            "description": line.get("description") or "",
            "qty": 0.0 if is_comment else domain.qty(line.get("qty")),
            "is_comment": int(is_comment),
            "is_temporary": int(domain.is_temporary_line(line)),
        }
        if not is_comment and line.get("external_remarks"):
            row["external_remarks"] = line["external_remarks"]
        if line.get("includes"):
            row["includes"] = list(line["includes"])
        if show_prices and not is_comment:
            row["daily_rate"] = round(float(line.get("daily_rate") or 0), 2)
            row["charge_days"] = round(float(line.get("charge_days") or 1), 4)
            row["discount_pct"] = round(float(line.get("discount_pct") or 0), 2)
            price = prices.get(row["rental_line"])
            if price:
                row["charge_days"] = price["charge_days"]
            row["line_total"] = price["amount"] if price else round(float(line.get("line_total") or 0), 2)
        quote_lines.append(row)

    for charge in financials.get("charge_rows", []):
        row = dict(list_path=charge["group"], item_name=charge["description"], qty=charge["qty"],
                   item_code=charge["item_code"], is_temporary=0, is_comment=0)
        if show_prices:
            row["line_total"] = charge["amount"]
        quote_lines.append(row)

    expires_at = project.get("quote_expires_at")
    if not expires_at and project.get("planned_start"):
        start_dt = domain.parse_dt(project["planned_start"])
        if start_dt:
            expires_at = (start_dt + timedelta(days=int(cfg.get("expiry_days") or 14))).isoformat(sep=" ")

    return {
        "project": project.get("name") or "",
        "project_title": project.get("project_title") or "",
        "customer": project.get("customer") or "",
        "currency": project.get("currency") or "EUR",
        "planned_start": str(project.get("planned_start") or ""),
        "planned_end": str(project.get("planned_end") or ""),
        "venue_name": project.get("venue_name") or "",
        "contract_status": project.get("contract_status") or "Not Sent",
        "quote_expires_at": str(expires_at or ""),
        "require_signature": bool(cfg.get("require_signature", True)),
        "prompt_deposit": bool(cfg.get("prompt_deposit", True)),
        "show_line_prices": show_prices,
        "security_deposit_required": round(float(project.get("security_deposit_required") or 0), 2),
        "terms": (project.get("contract_terms") or cfg.get("default_contract_terms") or "").strip(),
        "baseline_total": round(float(financials.get("baseline_total") or 0), 2),
        "extension_total": round(float(financials.get("extension_total") or 0), 2),
        "grand_total": round(float(financials.get("grand_total") or 0), 2),
        "lines": quote_lines,
        "signed_by_name": project.get("signed_by_name") or "",
        "signed_by_email": project.get("signed_by_email") or "",
        "signed_at": str(project.get("signed_at") or ""),
        "signature_hash": project.get("signature_hash") or "",
    }


def revision(payload):
    """Fingerprint exactly what the authenticated reviewer was shown."""
    data = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def compute_signature_digest(
    payload: dict,
    signer_name: str,
    signer_email: str,
    signed_at: str,
    strokes,
) -> str:
    """Compute canonical SHA-256 acceptance digest binding quote contents to signature."""
    norm_strokes = normalize_signature_strokes(strokes)
    envelope = {
        "revision": revision(payload),
        "project": payload.get("project"),
        "customer": payload.get("customer"),
        "grand_total": payload.get("grand_total"),
        "currency": payload.get("currency"),
        "planned_start": payload.get("planned_start"),
        "planned_end": payload.get("planned_end"),
        "lines": payload.get("lines"),
        "terms": payload.get("terms"),
        "signer_name": signer_name.strip(),
        "signer_email": signer_email.strip().lower(),
        "signed_at": str(signed_at),
        "strokes": norm_strokes,
    }
    canonical = json.dumps(envelope, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def evaluate_quote_acceptance(
    project: dict,
    payload: dict,
    now_dt,
    signer_name: str,
    signer_email: str,
    signature_strokes,
    accepted_terms: bool = True,
) -> dict:
    """Validate and produce a signed acceptance certificate with SHA-256 hash & SVG."""
    if not accepted_terms:
        raise domain.DomainError("You must accept the rental terms and conditions")
    if (project.get("contract_status") or "") == "Signed":
        raise domain.DomainError("This quote/contract has already been signed")

    now_parsed = domain.parse_dt(now_dt)
    if now_parsed is None:
        raise domain.DomainError("Valid acceptance timestamp is required")

    expires = domain.parse_dt(project.get("quote_expires_at") or payload.get("quote_expires_at"))
    if expires is not None and now_parsed >= expires:
        raise domain.DomainError("This online quote has expired")

    clean_name = (signer_name or "").strip()
    clean_email = (signer_email or "").strip().lower()
    if not clean_name:
        raise domain.DomainError("Signer name is required")
    if not clean_email or "@" not in clean_email:
        raise domain.DomainError("Valid signer email is required")

    norm_strokes = normalize_signature_strokes(signature_strokes)
    svg = strokes_to_safe_svg(norm_strokes)
    signed_at_str = now_parsed.strftime("%Y-%m-%d %H:%M:%S")
    digest = compute_signature_digest(payload, clean_name, clean_email, signed_at_str, norm_strokes)

    return {
        "contract_status": "Signed",
        "signed_by_name": clean_name,
        "signed_by_email": clean_email,
        "signed_at": signed_at_str,
        "signature_hash": digest,
        "signature_svg": svg,
    }


def render_contract_html(project: dict, payload: dict) -> str:
    """Render an HTML-escaped printable rental contract and e-signature certificate."""
    esc = html.escape
    show_prices = bool(payload.get("show_line_prices", True))
    rows_html = []
    for line in payload.get("lines") or []:
        if line.get("is_comment"):
            colspan = 6 if show_prices else 4
            rows_html.append(
                f'<tr style="background:#f3f4f6;"><td colspan="{colspan}"><b>{esc(str(line.get("item_name") or line.get("description") or ""))}</b></td></tr>'
            )
            continue
        badge = " (Temp)" if line.get("is_temporary") else ""
        if line.get("external_remarks"):
            badge += "<br/>" + esc(line["external_remarks"]).replace("\n", "<br/>")
        price_cols = ""
        if show_prices:
            price_cols = (
                f'<td style="text-align:right;">{float(line.get("daily_rate") or 0):.2f}</td>'
                f'<td style="text-align:right;">{float(line.get("line_total") or 0):.2f}</td>'
            )
        rows_html.append(
            "<tr>"
            f"<td>{esc(str(line.get('list_path') or ''))}</td>"
            f"<td>{esc(str(line.get('item_code') or '-'))}</td>"
            f"<td>{esc(str(line.get('item_name') or ''))}{badge}</td>"
            f'<td style="text-align:right;">{float(line.get("qty") or 0):g}</td>'
            f"{price_cols}"
            "</tr>"
        )

    price_hdr = (
        '<th style="text-align:right;">Rate</th><th style="text-align:right;">Total</th>'
        if show_prices
        else ""
    )
    terms_html = esc(str(payload.get("terms") or "Standard AV dry-hire terms apply.")).replace("\n", "<br/>")
    sig_block = ""
    if (project.get("contract_status") or payload.get("contract_status")) == "Signed":
        svg = project.get("signature_svg") or ""
        # Defense-in-depth: only embed SVG starting with our safe <svg header.
        safe_svg = svg if svg.startswith('<svg xmlns="http://www.w3.org/2000/svg"') else ""
        sig_block = (
            '<div style="margin-top:20px;padding:12px;border:1px solid #16a34a;border-radius:6px;background:#f0fdf4;">'
            "<h3>Digital Acceptance Certificate</h3>"
            f"<p><b>Signed By:</b> {esc(str(project.get('signed_by_name') or payload.get('signed_by_name') or ''))} "
            f"({esc(str(project.get('signed_by_email') or payload.get('signed_by_email') or ''))})</p>"
            f"<p><b>Signed At:</b> {esc(str(project.get('signed_at') or payload.get('signed_at') or ''))}</p>"
            f"<p><b>SHA-256 Digest:</b> <code>{esc(str(project.get('signature_hash') or payload.get('signature_hash') or ''))}</code></p>"
            f"{safe_svg}"
            "</div>"
        )
    else:
        sig_block = (
            '<div style="margin-top:20px;padding:12px;border:1px dashed #9ca3af;border-radius:6px;">'
            f"<p><b>Status:</b> {esc(str(payload.get('contract_status') or 'Not Sent'))} &nbsp;|&nbsp; "
            f"<b>Quote Valid Until:</b> {esc(str(payload.get('quote_expires_at') or '-'))}</p>"
            "</div>"
        )

    deposit_line = ""
    if payload.get("prompt_deposit") and float(payload.get("security_deposit_required") or 0) > 0:
        deposit_line = (
            f"<p><b>Security Deposit Required:</b> "
            f"{float(payload['security_deposit_required']):.2f} {esc(str(payload.get('currency') or 'EUR'))}</p>"
        )

    return (
        "<!doctype html><html><head><meta charset=\"utf-8\">"
        f"<title>Rental Contract - {esc(str(payload.get('project') or ''))}</title></head>"
        '<body style="font-family:Helvetica,Arial,sans-serif;padding:24px;color:#111827;">'
        f"<h1>Rental Contract: {esc(str(payload.get('project_title') or ''))}</h1>"
        f"<p><b>Ref:</b> {esc(str(payload.get('project') or ''))} &nbsp;|&nbsp; "
        f"<b>Customer:</b> {esc(str(payload.get('customer') or ''))} &nbsp;|&nbsp; "
        f"<b>Venue:</b> {esc(str(payload.get('venue_name') or '-'))}</p>"
        f"<p><b>Rental Window:</b> {esc(str(payload.get('planned_start') or ''))} to {esc(str(payload.get('planned_end') or ''))}</p>"
        '<table border="1" cellspacing="0" cellpadding="6" style="border-collapse:collapse;width:100%;font-size:12px;">'
        f"<thead><tr><th>Group</th><th>SKU</th><th>Description</th><th style=\"text-align:right;\">Qty</th>{price_hdr}</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table>"
        f"<p style=\"margin-top:12px;font-size:14px;\"><b>Grand Total:</b> "
        f"{float(payload.get('grand_total') or 0):.2f} {esc(str(payload.get('currency') or 'EUR'))}</p>"
        f"{deposit_line}"
        f"<h3>Terms &amp; Conditions</h3><p style=\"font-size:12px;line-height:1.5;\">{terms_html}</p>"
        f"{sig_block}"
        "</body></html>"
    )
