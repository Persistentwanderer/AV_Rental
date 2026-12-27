"""Frappe document hooks for automatic Code 128B barcode generation."""

from __future__ import annotations

from av_rental import barcodes


def ensure_item_barcode(doc, method=None):
    """Auto-generate a deterministic Code128 barcode on ERPNext Item save when blank."""
    if not getattr(doc, "item_code", None):
        return
    existing = getattr(doc, "barcodes", None) or []
    if existing:
        return
    if hasattr(doc, "meta") and not doc.meta.has_field("barcodes"):
        return
    doc.append(
        "barcodes",
        {
            "barcode": barcodes.generate_item_barcode(doc.item_code),
            "barcode_type": "Code128",
        },
    )


def ensure_serial_barcode(doc, method=None):
    """Auto-generate a deterministic AV Rental barcode on ERPNext Serial No save when blank."""
    serial = getattr(doc, "name", None) or getattr(doc, "serial_no", None)
    if not serial:
        return
    if hasattr(doc, "meta") and not doc.meta.has_field("av_barcode"):
        return
    if getattr(doc, "av_barcode", None):
        return
    doc.av_barcode = barcodes.generate_serial_barcode(serial)
