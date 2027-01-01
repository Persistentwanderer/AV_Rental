"""Customer, handover, and warehouse visibility for kit contents.

Commercial documents show the kit as one priced line. Handover and return
documents list every returnable component. Warehouse documents list everything.
"""

from __future__ import annotations

INTERNAL_TOKENS = (
    "earth",
    "ground",
    "bond",
    "sandbag",
    "safety",
    "fuse",
    "cable tie",
    "gaffer",
    "tape",
)
CONSUMABLE_TOKENS = ("cable tie", "gaffer", "tape", "fuse")


def classify_component(component_product: str, notes: str = "", product_name: str = "", is_consumable: int = 0) -> dict:
    blob = f"{component_product} {notes} {product_name}".lower()
    internal = bool(is_consumable) or any(token in blob for token in INTERNAL_TOKENS)
    consumable = bool(is_consumable) or any(token in blob for token in CONSUMABLE_TOKENS)
    return {
        "show_on_customer_documents": 0 if internal else 1,
        "returnable": 0 if consumable else 1,
        "is_mandatory": 1,
        "is_locked": 1,
    }


def enrich_content_row(row: dict, product: dict | None = None) -> dict:
    item = dict(row)
    product = product or {}
    defaults = classify_component(
        item.get("component_product") or "",
        item.get("notes") or "",
        product.get("product_name") or item.get("component_name") or "",
        int(product.get("is_consumable") or 0),
    )
    for key, value in defaults.items():
        if item.get(key) in (None, ""):
            item[key] = value
        else:
            item[key] = int(item.get(key) or 0)
    return item


def commercial_quote_lines(lines: list[dict]) -> list[dict]:
    """Hide internal kit components. Keep the priced kit line."""
    visible = []
    children_by_parent: dict[str, list[dict]] = {}
    for line in lines:
        parent = line.get("parent_rental_line") or ""
        if parent:
            children_by_parent.setdefault(parent, []).append(line)
    for line in lines:
        if line.get("kit_component") and not int(line.get("show_on_customer_documents") or 0):
            continue
        row = dict(line)
        includes = [
            child.get("item_name") or child.get("item_code")
            for child in children_by_parent.get(line.get("name") or "", [])
            if int(child.get("show_on_customer_documents") or 0)
        ]
        if includes:
            row["includes"] = includes
        visible.append(row)
    return visible


def handover_lines(lines: list[dict]) -> list[dict]:
    """Returnable physical components, including internal earth-kit parts."""
    rows = []
    for line in lines:
        if line.get("kit_component") and not int(line.get("returnable") or 0):
            continue
        rows.append(dict(line))
    return rows


def locked_component_removal_blocked(line: dict) -> bool:
    return bool(line.get("kit_component") and int(line.get("is_locked") or 0))


def missing_returnables(expected: list[dict], returned_codes: set[str]) -> list[str]:
    missing = []
    for row in expected:
        code = (row.get("item_code") or "").strip()
        if code and int(row.get("returnable") or 0) and code not in returned_codes:
            missing.append(code)
    return missing


def expand_kit_demand(lines: list[dict], contents_by_kit: dict[str, list[dict]]) -> list[dict]:
    """Add mandatory component demand for kit lines that have no child lines yet."""
    parents_with_children = {line.get("parent_rental_line") for line in lines if line.get("parent_rental_line")}
    expanded = [dict(line) for line in lines]
    for line in lines:
        code = (line.get("item_code") or "").strip().upper()
        contents = contents_by_kit.get(code) or []
        if not contents or line.get("name") in parents_with_children:
            continue
        for row in contents:
            if not int(row.get("is_mandatory") or 0):
                continue
            child = dict(line)
            child["name"] = f"{line.get('name')}-{row['component_product']}"
            child["item_code"] = row["component_product"]
            child["qty"] = float(line.get("qty") or 0) * float(row.get("qty") or 0)
            child["parent_rental_line"] = line.get("name")
            child["kit_component"] = 1
            child["daily_rate"] = 0
            child["line_total"] = 0
            expanded.append(child)
    return expanded


def roll_up_kit_shortages(rows: list[dict], lines: list[dict], contents_by_kit: dict[str, list[dict]]) -> list[dict]:
    """If a mandatory component is short, the parent kit is short too."""
    short = {row["item_code"] for row in rows if float(row.get("shortage_qty") or 0) > 0}
    parent_codes = set()
    for line in lines:
        code = (line.get("item_code") or "").strip().upper()
        for row in contents_by_kit.get(code) or []:
            if int(row.get("is_mandatory") or 0) and row.get("component_product") in short:
                parent_codes.add(code)
    out = []
    for row in rows:
        item = dict(row)
        if item.get("item_code") in parent_codes and float(item.get("shortage_qty") or 0) <= 0:
            item["shortage_qty"] = 1.0
            item["shortage_reasons"] = ((item.get("shortage_reasons") or "") + ", kit component short").strip(", ")
        out.append(item)
    return out
