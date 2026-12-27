"""Seed the Harbour Lights festival and prove Truck B is untouched by Truck A's incident.

Run inside a site:

    bench --site avrental.localhost execute av_rental.demo.run
"""

from __future__ import annotations

import json

import frappe

from av_rental.api import (
    extend_gear_list,
    issue_gear_list,
    partial_return,
    record_damage,
    refresh_logistics,
    seed_reference_catalog,
)
from av_rental.festival import (
    COMPANY_ABBR,
    COMPANY_NAME,
    CUSTOMER_NAME,
    LINES,
    LISTS,
    PLANNED_IN,
    PLANNED_OUT,
    PROJECT_TITLE,
    evaluate,
    story_actions,
)


def run():
    frappe.set_user("Administrator")
    master = _ensure_master()
    frappe.db.commit()
    project, gear_ids, line_ids = _ensure_structure(master)
    frappe.db.commit()

    frozen = None
    if not frappe.db.exists("Rental Event", {"rental_project": project}):
        frozen = _apply_story(project, gear_ids, line_ids)
    checks = _verify(project, gear_ids, line_ids, frozen)
    failed = [check for check in checks if not check["ok"]]
    payload = {"ok": not failed, "project": project, "checks": checks}
    print(json.dumps(payload, indent=2, default=str))
    if failed:
        frappe.db.rollback()
        frappe.throw(
            "Festival demo failed: " + "; ".join(check["name"] for check in failed),
            frappe.ValidationError,
        )
    _ensure_gear_house_extras(master, project, gear_ids, line_ids)
    refresh_logistics(project)
    frappe.db.commit()
    return payload


def _ensure_master():
    _ensure_warehouse_types()
    _ensure_uom()
    if frappe.db.exists("DocType", "Gear Item Type") and frappe.db.exists("DocType", "Gear Brand Template"):
        seed_reference_catalog()
    company = _ensure_company()
    warehouse = _ensure_warehouse(company)
    customer = _ensure_customer()
    item_group = _ensure_item_group()
    item_tags = {
        "WASH-AURA": ("LT-MOVING-WASH", "Robe"),
        "CONSOLE-GMA": ("LC-CONSOLE", "MA Lighting"),
        "SPOT-ROGUE": ("LT-MOVING-SPOT", "Robe"),
        "DIM-12": ("PW-DIMMER", None),
        "TUBE-LED": ("LT-TUBE-LONG", "Astera"),
        "SOCA-25": ("PW-SOCA", None),
        "HAZER-TOUR": ("FX-HAZER", None),
    }
    for spec in LINES:
        item_type, brand = item_tags.get(spec["item_code"], (None, None))
        _ensure_item(
            spec["item_code"],
            spec["item_name"],
            item_group,
            daily_rate=spec.get("daily_rate", 0.0),
            unit_weight_kg=spec.get("unit_weight_kg", 0.0),
            replacement_value=spec.get("replacement_value", 0.0),
            gear_item_type=item_type,
            brand=brand,
            power_watts=spec.get("unit_power_watts", 0.0),
        )
    _ensure_item(
        "CLAMP-MEGA",
        "Trigger Clamp",
        item_group,
        daily_rate=2.0,
        unit_weight_kg=0.4,
        replacement_value=24.0,
        gear_item_type="GR-CLAMP-TRUSS",
        brand="Avenger",
    )
    _ensure_item(
        "SAFETY-BOND",
        "Safety Bond 1m",
        item_group,
        daily_rate=1.0,
        unit_weight_kg=0.15,
        replacement_value=8.0,
        gear_item_type="GR-CLAMP-TRUSS",
    )
    return {"company": company, "warehouse": warehouse, "customer": customer}


def _ensure_uom():
    if frappe.db.exists("UOM", "Nos"):
        return
    frappe.get_doc(
        {
            "doctype": "UOM",
            "uom_name": "Nos",
            "must_be_whole_number": 1,
        }
    ).insert(ignore_permissions=True)


def _ensure_warehouse_types():
    """ERPNext's company setup links a Goods In Transit warehouse to this type.

    A fresh `bench new-site` does not seed it; the setup wizard normally would.
    """
    if not frappe.db.exists("DocType", "Warehouse Type"):
        return
    if frappe.db.exists("Warehouse Type", "Transit"):
        return
    frappe.get_doc(
        {
            "doctype": "Warehouse Type",
            "name": "Transit",
            "description": "Goods moving between warehouses",
        }
    ).insert(ignore_permissions=True)


def _ensure_company():
    existing = frappe.db.get_value("Company", {"abbr": COMPANY_ABBR}, "name") or frappe.db.exists(
        "Company", COMPANY_NAME
    )
    if existing:
        return existing
    payload = {
        "doctype": "Company",
        "company_name": COMPANY_NAME,
        "abbr": COMPANY_ABBR,
        "default_currency": "EUR",
        "country": "Ireland",
    }
    meta = frappe.get_meta("Company")
    if meta.has_field("create_chart_of_accounts_based_on"):
        payload["create_chart_of_accounts_based_on"] = "Standard Template"
    doc = frappe.get_doc(payload)
    doc.insert(ignore_permissions=True)
    return doc.name


def _ensure_warehouse(company):
    existing = frappe.db.get_value(
        "Warehouse", {"company": company, "warehouse_name": "Stores", "is_group": 0}, "name"
    )
    if existing:
        return existing
    parent = frappe.db.get_value("Warehouse", {"company": company, "is_group": 1}, "name")
    doc = frappe.get_doc(
        {
            "doctype": "Warehouse",
            "warehouse_name": "Dry Hire",
            "company": company,
            "parent_warehouse": parent,
            "is_group": 0,
        }
    )
    doc.insert(ignore_permissions=True)
    return doc.name


def _ensure_root(doctype, name, group_field="is_group"):
    if frappe.db.exists(doctype, name):
        return
    payload = {"doctype": doctype, group_field: 1}
    # These trees are named by a title field, not by the document name alone.
    title_field = {
        "Territory": "territory_name",
        "Customer Group": "customer_group_name",
        "Item Group": "item_group_name",
    }[doctype]
    payload[title_field] = name
    frappe.get_doc(payload).insert(ignore_permissions=True)


def _ensure_customer():
    if frappe.db.exists("Customer", CUSTOMER_NAME):
        return CUSTOMER_NAME
    _ensure_root("Customer Group", "All Customer Groups")
    if not frappe.db.exists("Customer Group", "Commercial"):
        frappe.get_doc(
            {
                "doctype": "Customer Group",
                "customer_group_name": "Commercial",
                "parent_customer_group": "All Customer Groups",
                "is_group": 0,
            }
        ).insert(ignore_permissions=True)
    _ensure_root("Territory", "All Territories")
    if not frappe.db.exists("Territory", "Ireland"):
        frappe.get_doc(
            {
                "doctype": "Territory",
                "territory_name": "Ireland",
                "parent_territory": "All Territories",
                "is_group": 0,
            }
        ).insert(ignore_permissions=True)
    doc = frappe.get_doc(
        {
            "doctype": "Customer",
            "customer_name": CUSTOMER_NAME,
            "customer_type": "Company",
            "customer_group": "Commercial",
            "territory": "Ireland",
        }
    )
    doc.insert(ignore_permissions=True)
    return doc.name


def _ensure_item_group():
    if frappe.db.exists("Item Group", "AV Lighting"):
        return "AV Lighting"
    _ensure_root("Item Group", "All Item Groups")
    doc = frappe.get_doc(
        {
            "doctype": "Item Group",
            "item_group_name": "AV Lighting",
            "parent_item_group": "All Item Groups",
            "is_group": 0,
        }
    )
    doc.insert(ignore_permissions=True)
    return doc.name


def _ensure_item(
    item_code,
    item_name,
    item_group,
    daily_rate=0.0,
    unit_weight_kg=0.0,
    replacement_value=0.0,
    gear_item_type=None,
    brand=None,
    power_watts=0.0,
):
    if frappe.db.exists("Item", item_code):
        return item_code
    payload = {
        "doctype": "Item",
        "item_code": item_code,
        "item_name": item_name,
        "item_group": item_group,
        "stock_uom": "Nos",
        "is_stock_item": 1,
    }
    meta = frappe.get_meta("Item")
    if meta.has_field("is_sales_item"):
        payload["is_sales_item"] = 1
    if meta.has_field("include_item_in_manufacturing"):
        payload["include_item_in_manufacturing"] = 0
    if meta.has_field("standard_rate") and daily_rate:
        payload["standard_rate"] = daily_rate
    if meta.has_field("valuation_rate") and replacement_value:
        payload["valuation_rate"] = replacement_value
    if meta.has_field("weight_per_unit") and unit_weight_kg:
        payload["weight_per_unit"] = unit_weight_kg
    if brand and meta.has_field("brand") and frappe.db.exists("Brand", brand):
        payload["brand"] = brand
    if gear_item_type and meta.has_field("av_gear_item_type") and frappe.db.exists("Gear Item Type", gear_item_type):
        payload["av_gear_item_type"] = gear_item_type
    if power_watts and meta.has_field("av_power_watts"):
        payload["av_power_watts"] = power_watts
    doc = frappe.get_doc(payload)
    doc.insert(ignore_permissions=True)
    return doc.name


def _ensure_gear_house_extras(master, project, gear_ids, line_ids):
    """Seed a sample Gear Kit, quarantine Maintenance Ticket, and Sub Hire Order."""
    if frappe.db.exists("DocType", "Gear Kit") and not frappe.db.exists("Gear Kit", "KIT-WASH-4WAY"):
        frappe.get_doc(
            {
                "doctype": "Gear Kit",
                "kit_code": "KIT-WASH-4WAY",
                "kit_name": "4-Way Moving Wash Flightcase",
                "category": "Lighting",
                "default_daily_rate": 180.0,
                "description": "Four Aura washes packed with trigger clamps and safety bonds.",
                "items": [
                    {
                        "item_code": "WASH-AURA",
                        "qty": 4,
                        "is_primary": 1,
                        "daily_rate": 45.0,
                        "unit_weight_kg": 11.2,
                        "unit_power_watts": 350.0,
                    },
                    {
                        "item_code": "CLAMP-MEGA",
                        "qty": 8,
                        "is_primary": 0,
                        "daily_rate": 2.0,
                        "unit_weight_kg": 0.4,
                    },
                    {
                        "item_code": "SAFETY-BOND",
                        "qty": 4,
                        "is_primary": 0,
                        "daily_rate": 1.0,
                        "unit_weight_kg": 0.15,
                    },
                ],
            }
        ).insert(ignore_permissions=True)

    if frappe.db.exists("DocType", "Gear Maintenance Ticket") and not frappe.db.exists(
        "Gear Maintenance Ticket", {"rental_project": project, "item_code": "WASH-AURA"}
    ):
        damage_event = frappe.db.get_value(
            "Rental Event",
            {"rental_project": project, "event_type": "Damage"},
            "name",
        )
        ticket = frappe.get_doc(
            {
                "doctype": "Gear Maintenance Ticket",
                "item_code": "WASH-AURA",
                "qty": 1,
                "warehouse": master["warehouse"],
                "rental_project": project,
                "rental_event": damage_event,
                "severity": "Major",
                "quarantined": 1,
                "status": "Open",
                "repair_cost": 320.0,
                "billable_to_customer": 1,
                "issue_description": "Cracked lens and bent yoke returned from Truck A / FOH.",
            }
        ).insert(ignore_permissions=True)
        if damage_event:
            frappe.db.set_value(
                "Rental Event", damage_event, "maintenance_ticket", ticket.name, update_modified=False
            )

    if frappe.db.exists("DocType", "Sub Hire Order") and not frappe.db.exists(
        "Sub Hire Order", {"rental_project": project, "item_code": "WASH-AURA"}
    ):
        supplier = _ensure_supplier()
        frappe.get_doc(
            {
                "doctype": "Sub Hire Order",
                "supplier": supplier,
                "company": master["company"],
                "rental_project": project,
                "gear_list": gear_ids.get("FOH"),
                "rental_line": line_ids.get(("FOH", "WASH-AURA")),
                "item_code": "WASH-AURA",
                "qty": 2,
                "needed_from": PLANNED_OUT,
                "needed_until": PLANNED_IN,
                "supplier_rate": 30.0,
                "status": "Confirmed",
                "notes": "Cross-rental spare washes covering festival peak demand.",
            }
        ).insert(ignore_permissions=True)

    # Seed a sample temporary 1st Hold on a separate future date window so
    # Harbour Lights Festival checks remain completely untouched.
    if frappe.db.exists("DocType", "Rental Hold") and not frappe.db.exists(
        "Rental Hold", {"hold_title": "Commercial Studio Shoot (Sample 1st Hold)"}
    ):
        from frappe.utils import add_days, add_to_date, now_datetime

        now_dt = now_datetime()
        frappe.get_doc(
            {
                "doctype": "Rental Hold",
                "hold_title": "Commercial Studio Shoot (Sample 1st Hold)",
                "customer": master["customer"],
                "company": master["company"],
                "hold_priority": "1st Hold",
                "status": "Active",
                "warehouse": master["warehouse"],
                "pricing_profile": "3-Day Week",
                "hold_start": add_days(now_dt, 14),
                "hold_end": add_days(now_dt, 17),
                "expires_at": add_to_date(now_dt, hours=48),
                "venue_name": "Stage 2",
                "notes": "Sample pencil hold demonstrating temporary booking, challenge, and conversion.",
                "items": [
                    {
                        "item_code": "WASH-AURA",
                        "qty": 4,
                        "gear_item_type": "LT-MOVING-WASH",
                        "daily_rate": 45.0,
                    },
                    {
                        "item_code": "TUBE-LED",
                        "qty": 6,
                        "gear_item_type": "LT-TUBE-LONG",
                        "daily_rate": 32.0,
                    },
                ],
            }
        ).insert(ignore_permissions=True)

    # Seed two sample serialized SkyPanel S60-C Rental Units illustrating composite
    # sub-component tracking & Frankenstein kit recovery (Unit 1 dead PSU, Unit 2 dead Head).
    if frappe.db.exists("DocType", "Rental Unit") and frappe.db.exists("Gear Product Reference", "LT-ARRI-S60C"):
        from av_rental.api import create_item_from_product_reference

        s60_item = create_item_from_product_reference("LT-ARRI-S60C")["item_code"]
        if not frappe.db.exists("Rental Unit", "S60C-01"):
            u1 = frappe.get_doc(
                {
                    "doctype": "Rental Unit",
                    "unit_code": "S60C-01",
                    "item_code": s60_item,
                    "serial_no": "S60C-01",
                    "warehouse": master["warehouse"],
                    "notes": "Demo unit with faulty PSU — pair with S60C-02 to assemble a Frankenstein kit.",
                }
            )
            u1.insert(ignore_permissions=True)
            for row in u1.components:
                if row.role_code == "PSU":
                    row.condition = "Faulty"
            u1.save(ignore_permissions=True)
        if not frappe.db.exists("Rental Unit", "S60C-02"):
            u2 = frappe.get_doc(
                {
                    "doctype": "Rental Unit",
                    "unit_code": "S60C-02",
                    "item_code": s60_item,
                    "serial_no": "S60C-02",
                    "warehouse": master["warehouse"],
                    "notes": "Demo unit with faulty LED panel head — working PSU can rescue S60C-01.",
                }
            )
            u2.insert(ignore_permissions=True)
            for row in u2.components:
                if row.role_code == "HEAD":
                    row.condition = "Faulty"
            u2.save(ignore_permissions=True)


def _ensure_supplier():
    supplier_name = "Emerald Cross-Hire Ltd"
    if frappe.db.exists("Supplier", supplier_name):
        return supplier_name
    if not frappe.db.exists("Supplier Group", "All Supplier Groups"):
        frappe.get_doc(
            {"doctype": "Supplier Group", "supplier_group_name": "All Supplier Groups", "is_group": 1}
        ).insert(ignore_permissions=True)
    if not frappe.db.exists("Supplier Group", "AV Partners"):
        frappe.get_doc(
            {
                "doctype": "Supplier Group",
                "supplier_group_name": "AV Partners",
                "parent_supplier_group": "All Supplier Groups",
                "is_group": 0,
            }
        ).insert(ignore_permissions=True)
    return frappe.get_doc(
        {
            "doctype": "Supplier",
            "supplier_name": supplier_name,
            "supplier_group": "AV Partners",
            "supplier_type": "Company",
        }
    ).insert(ignore_permissions=True).name


def _ensure_structure(master):
    project = frappe.db.get_value("Rental Project", {"project_title": PROJECT_TITLE}, "name")
    if not project:
        project = frappe.get_doc(
            {
                "doctype": "Rental Project",
                "project_title": PROJECT_TITLE,
                "customer": master["customer"],
                "company": master["company"],
                "project_status": "Confirmed",
                "planned_start": PLANNED_OUT,
                "planned_end": PLANNED_IN,
                "warehouse": master["warehouse"],
                "account_manager": "Administrator",
                "warehouse_lead": "Administrator",
                "workshop_technician": "Administrator",
                "client_po_number": "HLF-2026-PO-042",
                "production_reference": "HARBOUR-26",
                "primary_client_contact": "Maeve Gallagher",
                "primary_client_email": "maeve@harbourlights.example",
                "primary_client_phone": "+353 87 555 0142",
                "client_contacts": [
                    {
                        "contact_name": "Maeve Gallagher",
                        "production_role": "Production Manager",
                        "email": "maeve@harbourlights.example",
                        "phone": "+353 87 555 0142",
                        "is_primary": 1,
                    },
                    {
                        "contact_name": "Ciaran Doyle",
                        "production_role": "Site Contact",
                        "email": "site@harbourlights.example",
                        "phone": "+353 87 555 0199",
                        "is_primary": 0,
                    },
                ],
                "notes": "Lighting dry hire. Two trucks, nested lists, one shared project.",
            }
        ).insert(ignore_permissions=True).name

    gear_ids = {}
    for spec in LISTS:
        name = frappe.db.get_value(
            "Gear List",
            {"rental_project": project, "list_name": spec["list_name"]},
            "name",
        )
        if not name:
            parent = gear_ids.get(spec["parent"]) if spec["parent"] else None
            name = frappe.get_doc(
                {
                    "doctype": "Gear List",
                    "list_name": spec["list_name"],
                    "rental_project": project,
                    "parent_gear_list": parent,
                    "is_group": spec["is_group"],
                    "list_type": spec.get("list_type", "Room / Zone"),
                    "planned_out": PLANNED_OUT,
                    "planned_in": PLANNED_IN,
                    "warehouse": master["warehouse"],
                }
            ).insert(ignore_permissions=True).name
        gear_ids[spec["list_name"]] = name

    line_ids = {}
    for spec in LINES:
        gear = gear_ids[spec["list_name"]]
        name = frappe.db.get_value(
            "Rental Line",
            {"gear_list": gear, "item_code": spec["item_code"]},
            "name",
        )
        if not name:
            name = frappe.get_doc(
                {
                    "doctype": "Rental Line",
                    "gear_list": gear,
                    "rental_project": project,
                    "item_code": spec["item_code"],
                    "qty": spec["qty"],
                    "warehouse": master["warehouse"],
                    "planned_out": PLANNED_OUT,
                    "planned_in": PLANNED_IN,
                    "daily_rate": spec.get("daily_rate", 0.0),
                    "unit_weight_kg": spec.get("unit_weight_kg", 0.0),
                    "unit_power_watts": spec.get("unit_power_watts", 0.0),
                    "replacement_value": spec.get("replacement_value", 0.0),
                }
            ).insert(ignore_permissions=True).name
        line_ids[(spec["list_name"], spec["item_code"])] = name
    return project, gear_ids, line_ids


def _modified(doctype, name):
    return str(frappe.db.get_value(doctype, name, "modified"))


def _apply_story(project, gear_ids, line_ids):
    """Issue both trucks, then change only Truck A. Return modified stamps taken in between."""
    actions = story_actions()
    issues = [action for action in actions if action["action"] == "issue_list"]
    incident = [action for action in actions if action["action"] != "issue_list"]
    for action in issues:
        _run_action(action, gear_ids, line_ids)
    frozen = {
        "project": _modified("Rental Project", project),
        "gear_lists": {
            list_name: _modified("Gear List", gear_ids[list_name])
            for list_name in ("Show", "Truck B", "Stage Right", "Stage Left")
        },
        "lines": {key: _modified("Rental Line", name) for key, name in line_ids.items()},
    }
    for action in incident:
        _run_action(action, gear_ids, line_ids)
    return frozen


def _run_action(action, gear_ids, line_ids):
    kind = action["action"]
    gear_list = gear_ids[action["list_name"]]
    if kind == "issue_list":
        issue_gear_list(gear_list, action["reason"])
    elif kind == "partial_return":
        partial_return(
            [{"rental_line": line_ids[(action["line_list"], action["item_code"])], "qty": action["qty"]}],
            action["reason"],
            gear_list=gear_list,
        )
    elif kind == "damage":
        record_damage(
            [{"rental_line": line_ids[(action["line_list"], action["item_code"])], "qty": action["qty"]}],
            action["reason"],
            gear_list=gear_list,
        )
    elif kind == "extend_list":
        extend_gear_list(gear_list, action["extended_until"], action["reason"])
    else:
        frappe.throw(f"Unknown story action {kind}")


def _verify(project, gear_ids, line_ids, frozen):
    project_doc = frappe.db.get_value(
        "Rental Project",
        project,
        ["project_title", "customer", "project_status", "planned_start", "planned_end"],
        as_dict=True,
    )
    customer_name = frappe.db.get_value("Customer", project_doc.customer, "customer_name")
    statuses = {}
    planned = {}
    for list_name, name in gear_ids.items():
        row = frappe.db.get_value(
            "Gear List",
            name,
            ["list_status", "planned_out", "planned_in"],
            as_dict=True,
        )
        statuses[list_name] = row.list_status
        planned[list_name] = {"planned_out": row.planned_out, "planned_in": row.planned_in}

    from av_rental.api import effective_on_hire

    view = effective_on_hire(project)
    rows = []
    name_to_list = {name: list_name for list_name, name in gear_ids.items()}
    line_meta = {}
    for (list_name, item_code), name in line_ids.items():
        line_meta[name] = {"list_name": list_name, "item_code": item_code}
    for row in view["rows"]:
        meta = line_meta[row["rental_line"]]
        rows.append({**row, "list_name": meta["list_name"], "item_code": meta["item_code"]})

    events = []
    for event in frappe.get_all(
        "Rental Event",
        filters={"rental_project": project},
        fields=[
            "rental_line",
            "gear_list",
            "event_type",
            "qty",
            "reason",
            "actor",
            "event_timestamp",
            "extended_until",
        ],
    ):
        meta = line_meta[event.rental_line]
        events.append(
            {
                "list_name": meta["list_name"],
                "item_code": meta["item_code"],
                "gear_list_name": name_to_list.get(event.gear_list),
                "event_type": event.event_type,
                "qty": event.qty,
                "reason": event.reason,
                "actor": event.actor,
                "event_timestamp": event.event_timestamp,
                "extended_until": event.extended_until,
            }
        )

    checks = evaluate(
        {
            "rows": rows,
            "statuses": statuses,
            "planned": planned,
            "events": events,
            "project": {
                "project_title": project_doc.project_title,
                "customer": project_doc.customer,
                "customer_name": customer_name,
                "project_status": project_doc.project_status,
                "planned_start": project_doc.planned_start,
                "planned_end": project_doc.planned_end,
            },
        }
    )
    if frozen:
        checks.append(
            {
                "name": "project document was not saved by the incident",
                "ok": _modified("Rental Project", project) == frozen["project"],
                "detail": "",
            }
        )
        for list_name, stamp in frozen["gear_lists"].items():
            checks.append(
                {
                    "name": f"{list_name} document was not saved by the incident",
                    "ok": _modified("Gear List", gear_ids[list_name]) == stamp,
                    "detail": "",
                }
            )
        for key, stamp in frozen["lines"].items():
            checks.append(
                {
                    "name": f"line {key[0]} {key[1]} was not rewritten",
                    "ok": _modified("Rental Line", line_ids[key]) == stamp,
                    "detail": "",
                }
            )
    return checks
