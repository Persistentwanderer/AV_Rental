"""Customer, handover, and warehouse visibility for kit contents.

Commercial documents show the kit as one priced line. Handover and return
documents list every returnable component. Warehouse documents list everything.
Minor component shortages warn staff and do not make the parent item short.
"""

from __future__ import annotations

from collections import defaultdict

INTERNAL_TOKENS = (
    "earth",
    "ground",
    "bond",
    "fuse",
    "cable tie",
    "gaffer",
    "tape",
)
CONSUMABLE_TOKENS = ("cable tie", "gaffer", "tape", "fuse")
WARNING_TOKENS = (
    "earth",
    "ground",
    "earth clamp",
    "earth lead",
    "sandbag",
    "shotbag",
    "safety",
    "fuse",
    "cable tie",
    "gel frame",
    "scrim",
    "spare lamp",
    "cable ramp",
    "cable crossover",
    "crossover",
    "spreader",
)
CUSTOMER_ADDON_TOKENS = (
    "sandbag",
    "shotbag",
    "safety chain",
    "safety bond",
    "gel frame",
    "scrim",
    "spreader",
)
STAND_TYPES = {
    "GR-STD-LW",
    "GR-STD-STEEL",
    "GR-STD-COMBO",
    "GR-STD-LOWBOY",
    "GR-STD-ROLLER",
    "GR-STD-CSTAND",
    "GR-STD-CRANK",
    "GR-STD-LONGJOHN",
    "GR-BOOM",
}
LIGHT_TYPES_PREFIX = "LT-"
TUNGSTEN_OR_HMI = {"LT-TUNGSTEN-FRESNEL", "LT-FRESNEL-HMI", "LT-ELLIPSOIDAL"}
DEFAULT_SANDBAG_PRODUCT = "GR-KPO-SW10B"
DEFAULT_SAFETY_PRODUCT = "GR-KPO-KCP700"
DEFAULT_SANDBAGS_PER_STAND = 2
SEVERITY_BLOCKING = "Blocking"
SEVERITY_WARNING = "Warning"


def _blob(component_product: str, notes: str = "", product_name: str = "", item_type: str = "") -> str:
    return f"{component_product} {notes} {product_name} {item_type}".lower()


def classify_product_severity(product: dict | None = None, notes: str = "") -> str:
    product = product or {}
    explicit = (product.get("default_shortage_severity") or "").strip()
    if explicit in {SEVERITY_BLOCKING, SEVERITY_WARNING}:
        return explicit
    blob = _blob(
        product.get("product_code") or "",
        notes,
        product.get("product_name") or "",
        product.get("item_type") or "",
    )
    if product.get("item_type") in {"GR-SANDBAG", "PW-EARTH", "LOC-CABLE-RAMPS", "GR-CLAMP-TRUSS"}:
        return SEVERITY_WARNING
    if any(token in blob for token in WARNING_TOKENS):
        return SEVERITY_WARNING
    return SEVERITY_BLOCKING


def classify_component(
    component_product: str,
    notes: str = "",
    product_name: str = "",
    is_consumable: int = 0,
    product: dict | None = None,
) -> dict:
    product = product or {}
    blob = _blob(component_product, notes, product_name or product.get("product_name") or "", product.get("item_type") or "")
    customer_addon = any(token in blob for token in CUSTOMER_ADDON_TOKENS) or product.get("item_type") == "GR-SANDBAG"
    internal = (bool(is_consumable) or any(token in blob for token in INTERNAL_TOKENS)) and not customer_addon
    consumable = bool(is_consumable) or any(token in blob for token in CONSUMABLE_TOKENS)
    severity = classify_product_severity(
        {
            **product,
            "product_code": component_product or product.get("product_code") or "",
            "product_name": product_name or product.get("product_name") or "",
        },
        notes,
    )
    removable = customer_addon
    return {
        "show_on_customer_documents": 0 if internal else 1,
        "returnable": 0 if consumable else 1,
        "is_mandatory": 1,
        "is_locked": 1,
        "allow_removal": 1 if removable else 0,
        "shortage_severity": severity,
        "bill_separately": 1 if customer_addon else 0,
    }


def enrich_content_row(row: dict, product: dict | None = None) -> dict:
    item = dict(row)
    product = product or {}
    defaults = classify_component(
        item.get("component_product") or "",
        item.get("notes") or "",
        product.get("product_name") or item.get("component_name") or "",
        int(product.get("is_consumable") or 0),
        product,
    )
    for key, value in defaults.items():
        if item.get(key) in (None, ""):
            item[key] = value
        elif key == "shortage_severity":
            item[key] = str(item.get(key) or value)
        else:
            item[key] = int(item.get(key) or 0)
    if item.get("shortage_severity") not in {SEVERITY_BLOCKING, SEVERITY_WARNING}:
        item["shortage_severity"] = defaults["shortage_severity"]
    return item


def commercial_quote_lines(lines: list[dict]) -> list[dict]:
    """Hide internal kit components. Keep the priced kit line and customer add-ons."""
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


def commercial_billing_lines(lines: list[dict]) -> list[dict]:
    """Invoice and price views use the same commercial filter as quotes."""
    return commercial_quote_lines(lines)


def handover_lines(lines: list[dict]) -> list[dict]:
    """Returnable physical components, including internal earth-kit parts."""
    rows = []
    for line in lines:
        if line.get("kit_component") and not int(line.get("returnable") or 0):
            continue
        rows.append(dict(line))
    return rows


def scaled_component_quantity(component_qty, old_parent_qty, new_parent_qty):
    """Keep the original booking ratio even if catalogue defaults have changed."""
    from av_rental.domain import DomainError, qty

    old, new, child = qty(old_parent_qty), qty(new_parent_qty), qty(component_qty)
    if min(old, new, child) <= 0:
        raise DomainError("Kit and component quantities must be positive")
    return qty(child * new / old)


def locked_component_removal_blocked(line: dict) -> bool:
    return bool(
        line.get("kit_component")
        and int(line.get("is_locked") or 0)
        and not int(line.get("allow_removal") or 0)
    )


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
            child["shortage_severity"] = row.get("shortage_severity") or SEVERITY_BLOCKING
            child["show_on_customer_documents"] = int(row.get("show_on_customer_documents") or 0)
            child["returnable"] = int(row.get("returnable") or 0)
            expanded.append(child)
    return expanded


def kit_demand_in_window(line_intervals, from_date, to_date):
    """Use the same warehouse, status and effective reservation times as availability."""
    from av_rental.domain import parse_dt

    start, end = parse_dt(from_date), parse_dt(to_date)
    return [
        line for line, intervals in line_intervals
        if any(row["start"] < end and row["end"] > start for row in intervals)
    ]


def _severity_for_component(code: str, contents_by_kit: dict[str, list[dict]], lines: list[dict]) -> str:
    for line in lines:
        if (line.get("item_code") or "").strip().upper() == code and line.get("shortage_severity"):
            return str(line.get("shortage_severity"))
    for rows in contents_by_kit.values():
        for row in rows:
            if row.get("component_product") == code:
                return str(row.get("shortage_severity") or SEVERITY_BLOCKING)
    return SEVERITY_BLOCKING


def roll_up_kit_shortages(rows: list[dict], lines: list[dict], contents_by_kit: dict[str, list[dict]]) -> list[dict]:
    """Only a Blocking component shortage makes the parent kit short."""
    short = {row["item_code"] for row in rows if float(row.get("shortage_qty") or 0) > 0}
    parent_codes = set()
    for line in lines:
        code = (line.get("item_code") or "").strip().upper()
        for row in contents_by_kit.get(code) or []:
            component = row.get("component_product")
            severity = row.get("shortage_severity") or _severity_for_component(component, contents_by_kit, lines)
            if int(row.get("is_mandatory") or 0) and component in short and severity == SEVERITY_BLOCKING:
                parent_codes.add(code)
    out = []
    for row in rows:
        item = dict(row)
        if item.get("item_code") in parent_codes and float(item.get("shortage_qty") or 0) <= 0:
            item["shortage_qty"] = 1.0
            item["shortage_incl_holds_qty"] = max(1.0, float(item.get("shortage_incl_holds_qty") or 0))
            item["shortage_reasons"] = ((item.get("shortage_reasons") or "") + ", kit component short").strip(", ")
        out.append(item)
    return out


def kit_shortage_warnings(rows: list[dict], lines: list[dict], contents_by_kit: dict[str, list[dict]]) -> list[dict]:
    """Staff-only warnings for Warning-severity component shortages."""
    short_rows = {row["item_code"]: row for row in rows if float(row.get("shortage_qty") or 0) > 0}
    warnings = []
    seen = set()
    demand = expand_kit_demand(lines, contents_by_kit)
    for line in demand:
        code = (line.get("item_code") or "").strip().upper()
        if code not in short_rows:
            continue
        severity = line.get("shortage_severity") or _severity_for_component(code, contents_by_kit, demand)
        if severity != SEVERITY_WARNING:
            continue
        parent = line.get("parent_rental_line") or ""
        key = (line.get("gear_list"), parent, code, str(line.get("planned_out") or "")[:10])
        if key in seen:
            continue
        seen.add(key)
        parent_line = next((row for row in lines if row.get("name") == parent), None)
        warnings.append(
            {
                "item_code": code,
                "qty_short": float(short_rows[code].get("shortage_qty") or 0),
                "shortage_severity": SEVERITY_WARNING,
                "parent_item_code": (parent_line or {}).get("item_code") or "",
                "parent_rental_line": parent,
                "gear_list": line.get("gear_list") or "",
                "planned_out": line.get("planned_out") or "",
                "action": "Source, buy, or sub-hire before prep",
            }
        )
    return warnings


def source_before_prep_list(warnings: list[dict]) -> list[dict]:
    """Group staff sourcing warnings by planned-out date."""
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in warnings:
        day = str(row.get("planned_out") or "")[:10] or "unscheduled"
        grouped[day].append(row)
    return [{"date": day, "items": grouped[day]} for day in sorted(grouped)]


def is_stand_or_boom(item_type: str = "", product_code: str = "") -> bool:
    code = (item_type or "").strip().upper()
    if code in STAND_TYPES:
        return True
    sku = (product_code or "").strip().upper()
    return sku.startswith("GR-") and any(token in sku for token in ("STAND", "CSTAND", "BOOM"))


def stand_units_for_line(line: dict, contents: list[dict] | None = None, products: dict[str, dict] | None = None) -> float:
    products = products or {}
    qty = float(line.get("qty") or 0)
    item_type = line.get("gear_item_type") or (products.get((line.get("item_code") or "").upper()) or {}).get("item_type") or ""
    if is_stand_or_boom(item_type, line.get("item_code") or ""):
        nested = 0.0
        for row in contents or []:
            child = products.get(row.get("component_product") or "") or {}
            if is_stand_or_boom(child.get("item_type") or "", row.get("component_product") or ""):
                nested += float(row.get("qty") or 0)
        return qty * (nested or 1.0)
    return 0.0


def sandbag_addon_for_line(
    line: dict,
    contents: list[dict] | None = None,
    products: dict[str, dict] | None = None,
    sandbags_per_stand: float = DEFAULT_SANDBAGS_PER_STAND,
    sandbag_product: str = DEFAULT_SANDBAG_PRODUCT,
) -> dict | None:
    units = stand_units_for_line(line, contents, products)
    if units <= 0:
        return None
    product = (products or {}).get(sandbag_product) or {}
    return {
        "item_code": sandbag_product,
        "item_name": product.get("product_name") or "Sandbag",
        "qty": units * float(sandbags_per_stand or DEFAULT_SANDBAGS_PER_STAND),
        "daily_rate": float(product.get("daily_rate") or 0),
        "show_on_customer_documents": 1,
        "returnable": 1,
        "is_locked": 1,
        "allow_removal": 1,
        "shortage_severity": SEVERITY_WARNING,
        "kit_component": 1,
        "bill_separately": 1,
    }


def default_addon_suggestions(product: dict, sandbags_per_stand: float = DEFAULT_SANDBAGS_PER_STAND) -> list[dict]:
    """Crew add-ons customers expect to see with stands and fixtures."""
    item_type = product.get("item_type") or ""
    suggestions = []
    if is_stand_or_boom(item_type, product.get("product_code") or ""):
        suggestions.append(
            {
                "companion_type": "GR-SANDBAG",
                "companion_product": DEFAULT_SANDBAG_PRODUCT,
                "qty": float(sandbags_per_stand or DEFAULT_SANDBAGS_PER_STAND),
                "is_required": 0,
                "notes": "Default ballast, editable",
            }
        )
        suggestions.append(
            {
                "companion_type": "GR-SPREADER",
                "companion_product": "GR-KPO-SPREAD",
                "qty": 1,
                "is_required": 0,
                "notes": "Spreader for stand legs",
            }
        )
    if str(item_type).startswith(LIGHT_TYPES_PREFIX) and item_type not in {"LT-LAMP-HALOGEN", "LT-LAMP-DISCHARGE", "LT-PRACTICAL-BULB"}:
        suggestions.append(
            {
                "companion_type": "GR-CLAMP-TRUSS",
                "companion_product": DEFAULT_SAFETY_PRODUCT,
                "qty": 1,
                "is_required": 0,
                "notes": "Safety chain or bond",
            }
        )
        if item_type in TUNGSTEN_OR_HMI:
            suggestions.append(
                {
                    "companion_type": "LC-GEL-FRAME",
                    "companion_product": "LC-ARRI-GELFRAME",
                    "qty": 1,
                    "is_required": 0,
                    "notes": "Gel frame",
                }
            )
            suggestions.append(
                {
                    "companion_type": "LC-SCRIM",
                    "companion_product": "LC-ARRI-SCRIMSET",
                    "qty": 1,
                    "is_required": 0,
                    "notes": "Scrim set",
                }
            )
    return suggestions


def kit_component_daily_rate(row: dict, product: dict | None = None) -> float:
    """Kit headline parts stay on the kit price. Customer add-ons keep their hire price."""
    product = product or {}
    if int(row.get("bill_separately") or 0) or any(
        token in _blob(row.get("component_product") or row.get("item_code") or "", row.get("notes") or "", product.get("product_name") or "")
        for token in CUSTOMER_ADDON_TOKENS
    ):
        return float(product.get("daily_rate") or row.get("daily_rate") or 0)
    return 0.0
