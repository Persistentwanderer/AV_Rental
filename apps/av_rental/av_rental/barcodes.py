"""Automatic barcode generator & pure-Python Code 128B SVG encoder. Zero Frappe imports.

Formats (deterministic, uppercase, Mod-36 check character):
- Item SKU:       AVR-ITM-<CODE>-<CHK>
- Serial / Unit:  AVR-SER-<SERIAL>-<CHK>
- Sub-Component:  AVR-CMP-<SERIAL>-<ROLE><IDX>-<CHK>
- Gear List/Case: AVR-LST-<NAME>-<CHK>

Hardware USB/Bluetooth wedge scanners and camera QR/barcode scanners can also
scan manufacturer UPC/EAN/Code128 codes or raw serial numbers directly.
"""

from __future__ import annotations

import re
from xml.sax.saxutils import escape

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_STRUCTURED_RE = re.compile(r"^([A-Z0-9]+)-(ITM|SER|CMP|LST)-([A-Z0-9-]+)-([0-9A-Z])$")

# ISO/IEC 15417 Code 128 bar/space module widths (0..106).
# Indices 0..105 sum to 11 modules (6 elements: B,S,B,S,B,S). Index 106 (Stop) sums to 13 (7 elements).
_CODE128_PATTERNS: tuple[str, ...] = (
    "212222", "222122", "222221", "121223", "121322", "131222", "122213", "122312",
    "132212", "221213", "221312", "231212", "112232", "122132", "122231", "113222",
    "123122", "123221", "223211", "221132", "221231", "213212", "223112", "312131",
    "311222", "321122", "321221", "312212", "322112", "322211", "212123", "212321",
    "232121", "111323", "131123", "131321", "112313", "132113", "132311", "211313",
    "231113", "231311", "112133", "112331", "132131", "113123", "113321", "133121",
    "313121", "211331", "231131", "213113", "213311", "213131", "311123", "311321",
    "331121", "312113", "312311", "332111", "314111", "221411", "431111", "111224",
    "111422", "121124", "121421", "141122", "141221", "112214", "112412", "122114",
    "122411", "142112", "142211", "241211", "221114", "413111", "241112", "134111",
    "111242", "121142", "121241", "114212", "124112", "124211", "411212", "421112",
    "421211", "212141", "214121", "412121", "111143", "111341", "131141", "114113",
    "114311", "411113", "411311", "113141", "114131", "311141", "411131", "211412",
    "211214", "211232", "2331112",
)
_START_B = 104
_STOP = 106


def _clean_segment(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "-", (value or "").strip()).strip("-").upper()
    return cleaned or "X"


def _mod36_check(body: str) -> str:
    total = 0
    for idx, ch in enumerate(body):
        val = ALPHABET.index(ch) if ch in ALPHABET else 0
        weight = 2 if (idx % 2 == 0) else 1
        total += val * weight
    return ALPHABET[(36 - (total % 36)) % 36]


def _make_barcode(kind: str, payload: str, prefix: str = "AVR") -> str:
    pfx = _clean_segment(prefix).replace("-", "")
    body = f"{pfx}-{kind}-{_clean_segment(payload)}"
    return f"{body}-{_mod36_check(body)}"


def generate_item_barcode(item_code: str, prefix: str = "AVR") -> str:
    return _make_barcode("ITM", item_code, prefix=prefix)


def generate_serial_barcode(serial_no: str, prefix: str = "AVR") -> str:
    return _make_barcode("SER", serial_no, prefix=prefix)


def generate_component_barcode(unit_serial: str, role_code: str, index: int = 1, prefix: str = "AVR") -> str:
    role = _clean_segment(role_code).replace("-", "")
    idx = max(1, int(index or 1))
    return _make_barcode("CMP", f"{_clean_segment(unit_serial)}-{role}{idx}", prefix=prefix)


def generate_list_barcode(gear_list_name: str, prefix: str = "AVR") -> str:
    return _make_barcode("LST", gear_list_name, prefix=prefix)


def verify_barcode_checksum(barcode: str) -> bool:
    cleaned = (barcode or "").strip().upper()
    match = _STRUCTURED_RE.match(cleaned)
    if not match:
        return False
    body = f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
    return _mod36_check(body) == match.group(4)


def parse_scan_code(raw_scan: str) -> dict:
    """Normalise hardware/camera scanner input and classify structured AV Rental barcodes."""
    cleaned = re.sub(r"[\x00-\x1f\x7f]+", "", (raw_scan or "")).strip()
    upper = cleaned.upper()
    match = _STRUCTURED_RE.match(upper)
    if not match:
        return {
            "raw": cleaned,
            "kind": "raw",
            "identifier": cleaned,
            "checksum_valid": None,
        }
    kind_map = {"ITM": "item", "SER": "serial", "CMP": "component", "LST": "gear_list"}
    body = f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
    valid = _mod36_check(body) == match.group(4)
    return {
        "raw": upper,
        "kind": kind_map[match.group(2)],
        "prefix": match.group(1),
        "identifier": match.group(3),
        "checksum_valid": valid,
    }


def encode_code128b(text: str) -> list[int]:
    """Encode printable ASCII (32..126) into Code 128B symbol indices incl. start, checksum, stop."""
    if not text:
        raise ValueError("Cannot encode empty barcode value")
    values = [_START_B]
    checksum = _START_B
    for pos, ch in enumerate(text, start=1):
        code = ord(ch)
        if code < 32 or code > 126:
            raise ValueError(f"Unsupported non-ASCII character {ch!r} for Code 128B")
        sym = code - 32
        values.append(sym)
        checksum += sym * pos
    values.append(checksum % 103)
    values.append(_STOP)
    return values


def _xml_esc(value: str) -> str:
    return escape(value, entities={'"': "&quot;", "'": "&apos;"})


def render_code128_svg(
    value: str,
    caption: str = "",
    subcaption: str = "",
    width_px: int = 340,
    height_px: int = 104,
) -> str:
    """Render a scanner-readable Code 128B barcode label as standalone valid SVG XML."""
    clean_val = (value or "").strip()
    symbols = encode_code128b(clean_val)
    quiet = 10
    bar_modules = sum(sum(int(w) for w in _CODE128_PATTERNS[s]) for s in symbols)
    total_modules = quiet + bar_modules + quiet

    bar_top = 18 if caption else 8
    bar_height = 52 if subcaption else 62
    rects = []
    cursor = quiet
    for sym in symbols:
        pattern = _CODE128_PATTERNS[sym]
        for idx, digit in enumerate(pattern):
            w = int(digit)
            if idx % 2 == 0:  # even elements are black bars
                rects.append(f'<rect x="{cursor}" y="{bar_top}" width="{w}" height="{bar_height}" fill="#111"/>')
            cursor += w

    scale_x = width_px / float(total_modules)
    cap_xml = (
        f'<text x="{width_px / 2:.1f}" y="13" text-anchor="middle" font-family="Helvetica,Arial,sans-serif" '
        f'font-size="11" font-weight="700" fill="#111">{_xml_esc(caption)}</text>'
        if caption
        else ""
    )
    sub_y = bar_top + bar_height + 24
    sub_xml = (
        f'<text x="{width_px / 2:.1f}" y="{sub_y}" text-anchor="middle" font-family="Helvetica,Arial,sans-serif" '
        f'font-size="9" fill="#444">{_xml_esc(subcaption)}</text>'
        if subcaption
        else ""
    )
    code_y = bar_top + bar_height + 12
    total_h = max(height_px, sub_y + 8 if subcaption else code_y + 8)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width_px}" height="{total_h}" '
        f'viewBox="0 0 {width_px} {total_h}" role="img" aria-label="{_xml_esc(clean_val)}">'
        f'<rect width="{width_px}" height="{total_h}" fill="#ffffff"/>'
        f"{cap_xml}"
        f'<g transform="scale({scale_x:.4f},1)">{"".join(rects)}</g>'
        f'<text x="{width_px / 2:.1f}" y="{code_y}" text-anchor="middle" '
        f'font-family="Menlo,Consolas,monospace" font-size="10" fill="#111">{_xml_esc(clean_val)}</text>'
        f"{sub_xml}"
        f"</svg>"
    )


def zpl_labels(labels):
    """Emit 4 × 2 inch, 203 dpi Code 128 labels. Never truncate scanner data."""
    blocks = []
    for row in labels:
        code = row["code"]
        if not re.fullmatch(r"[A-Za-z0-9._/-]{1,60}", code):
            raise ValueError("Check barcode length and characters before exporting Zebra labels")
        # Code 128B uses 11 modules per character, start and checksum, then a 13-module stop.
        width = 2 if len(code) <= 30 else 1
        title = re.sub(r"[^a-zA-Z0-9 .()/_-]", " ", str(row.get("label") or ""))[:38]
        blocks.append(
            f"^XA^PW812^LL406^FO40,35^A0N,32,19^FD{title}^FS"
            f"^FO40,105^BY{width}^BCN,155,Y,N,N^FD{code}^FS^XZ"
        )
    return "\n".join(blocks)


def reader_tags(tags):
    """Deduplicate a bounded keyboard-wedge or middleware burst in scan order."""
    if not isinstance(tags, list) or not 1 <= len(tags) <= 500:
        raise ValueError("Provide 1 to 500 RFID tags")
    unique = {}
    for value in tags:
        if not isinstance(value, str) or not value.strip() or len(value) > 140 or not value.isprintable():
            raise ValueError("Invalid RFID tag")
        unique[value.strip().upper()] = None
    return list(unique)


def qr_svg(code):
    """Render the code locally with the same quiet zone on paper and in the portal."""
    import pyqrcode

    matrix = pyqrcode.create(code, error="M", mode="binary", encoding="utf-8").code
    size = len(matrix) + 8
    path = "".join(f"M{x+4} {y+4}h1v1h-1z" for y, row in enumerate(matrix)
                   for x, bit in enumerate(row) if bit)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
            'width="38mm" height="38mm" shape-rendering="crispEdges">'
            f'<rect width="100%" height="100%" fill="white"/><path d="{path}"/></svg>')
