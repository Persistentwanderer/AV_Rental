"""Parse explicitly selected equipment lists and validate optional model suggestions."""
import csv
import io
import math
import re
from zipfile import ZipFile

MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 200
SPEC_FIELDS = ("dimensions_cm", "weight_kg", "power_watts", "volume_m3", "key_specs")


def normalize_rows(records):
    rows = []
    seen = set()
    for i, record in enumerate(records, 1):
        if i > MAX_ROWS + 1:
            raise ValueError("Use up to 200 rows")
        if not any(str(v or "").strip() for v in record):
            continue
        if len(record) != 2 or not isinstance(record[0], str):
            raise ValueError(f"Expected two columns and a text SKU on row {i}")
        sku, value = (str(v).strip() for v in record)
        if i == 1 and sku.lower() in ("sku", "item_code", "item code") and value.lower() in ("qty", "quantity"):
            continue
        if (len(rows) >= MAX_ROWS or not sku or len(sku) > 140 or sku.startswith(("=", "+", "-", "@"))
                or sku.casefold() in seen or not re.fullmatch(r"[1-9][0-9]{0,4}", value)):
            raise ValueError(f"Expected a distinct SKU and whole quantity from 1 to 99999 on row {i}")
        seen.add(sku.casefold())
        rows.append(dict(item_code=sku, qty=int(value)))
    if not rows:
        raise ValueError("No equipment rows found")
    return rows


def parse_equipment(filename, content):
    if not content or len(content) > MAX_BYTES:
        raise ValueError("Choose a non-empty file of at most 2 MiB")
    ext = filename.lower().rsplit(".", 1)[-1]
    if ext == "csv":
        return normalize_rows(csv.reader(io.StringIO(content.decode("utf-8-sig")), strict=True))
    if ext == "xlsx":
        import openpyxl
        with ZipFile(io.BytesIO(content)) as archive:
            files = archive.infolist()
            if len(files) > 200 or sum(f.file_size for f in files) > 12 * MAX_BYTES:
                raise ValueError("Use a smaller workbook")
        book = openpyxl.load_workbook(io.BytesIO(content), read_only=True, keep_links=False, data_only=False)
        try:
            if len(book.sheetnames) != 1:
                raise ValueError("Choose a single-sheet workbook")
            sheet = book.active
            sheet.reset_dimensions()
            return normalize_rows(sheet.iter_rows(values_only=True))
        finally:
            book.close()
    if ext == "pdf":
        from pypdf import PdfReader
        pdf = PdfReader(io.BytesIO(content), strict=True)
        if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 10:
            raise ValueError("Use an unencrypted text PDF of up to ten pages")
        lines = []
        for page in pdf.pages:
            text = page.extract_text()
            if not text.strip():
                raise ValueError("PDF page has no readable text")
            lines.extend(row.rsplit(None, 1) for row in text.splitlines() if row.strip())
        return normalize_rows(lines)
    raise ValueError("Choose CSV, XLSX or a text PDF")


def suggestions(data):
    """Treat model output as untrusted. Never accept prices, item IDs or executable markup."""
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    result = {}
    for key in SPEC_FIELDS:
        value = data.get(key)
        if value is None:
            continue
        if key in ("dimensions_cm", "key_specs"):
            if not isinstance(value, str) or re.search(r"[<>\x00-\x08]", value) or len(value) > (140 if key == "dimensions_cm" else 2000):
                raise ValueError("Invalid text specification")
            if value.strip():
                result[key] = value.strip()
        else:
            if type(value) not in (float, int) or not math.isfinite(value) or value <= 0 or value > 10000000:
                raise ValueError("Invalid numeric specification")
            result[key] = value
    if not result:
        raise ValueError("No supported specifications were returned")
    return result
