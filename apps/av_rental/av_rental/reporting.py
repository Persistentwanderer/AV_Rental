"""Frappe report queries with explicit finance, assignment and company boundaries."""
from collections import defaultdict

import frappe
from frappe.utils import add_days, now_datetime, nowdate

from av_rental import analytics, api, domain


def context(filters):
    api._require_finance_read()
    api._require_perm("Rental Project")
    company = filters.get("company") or frappe.defaults.get_user_default("Company")
    if not company:
        companies = frappe.get_list("Company", pluck="name", limit_page_length=2)
        if len(companies) == 1:
            company = companies[0]
    if not isinstance(company, str) or not company or not frappe.db.exists("Company", company):
        frappe.throw("Choose a company")
    currency = frappe.db.get_value("Company", company, "default_currency")
    try:
        window = analytics.period(filters.get("from_date") or add_days(nowdate(), -29), filters.get("to_date") or nowdate())
    except (ValueError, domain.DomainError):
        frappe.throw("Choose a valid date range")
    return company, currency, window


def scoped(filters, *keys):
    return {k: filters[k] for k in keys if filters.get(k) and isinstance(filters[k], str)}


def projects(company, window, filters):
    return frappe.get_list("Rental Project", filters={
        "company": company, "planned_start": ["<", window[1]], "planned_end": [">", window[0]],
        **scoped(filters, "project_type", "project_status", "customer"),
    }, fields=["name", "project_type", "project_status", "currency"], limit_page_length=0)


def orders(company, window, filters):
    return frappe.get_list("Sub Hire Order", filters={
        "company": company, "needed_from": ["<", window[1]], "needed_until": [">", window[0]],
        **scoped(filters, "supplier", "item_code", "status", "partner_rental_house"),
    }, fields=["name", "supplier", "item_code", "status", "qty", "estimated_cost", "logistics_blocked",
               "needed_from", "needed_until", "received_at"], limit_page_length=0)


def equipment(filters):
    company, currency, window = context(filters)
    selected = scoped(filters, "item_code")
    # Include independently scheduled lines even if a job's header dates differ.
    parents = frappe.get_list("Rental Project", filters={"company": company, "project_status": ["not in", ["Draft", "Cancelled"]]},
                              fields=["name", "currency"], limit_page_length=0)
    names = [p.name for p in parents if not p.currency or p.currency == currency]
    lines = frappe.get_list("Rental Line", filters={"rental_project": ["in", names], **selected},
                            fields=["name", "item_code", "line_type", "qty", "line_total", "daily_rate", "discount_pct",
                                    "usage_start", "usage_end", "planned_out", "planned_in", "is_consumable", "is_subrented"],
                            limit_page_length=0) if names else []
    sub = orders(company, window, filters)
    warehouses = frappe.get_all("Warehouse", filters={"company": company, "is_group": 0}, pluck="name")
    tickets = frappe.get_list("Gear Maintenance Ticket", filters={"reported_on": ["<", window[1]], **selected},
                              fields=["name", "rental_project", "item_code", "warehouse", "qty", "repair_cost",
                                      "reported_on", "resolved_on", "status"], limit_page_length=0)
    linked, depots = set(names), set(warehouses)
    tickets = [t for t in tickets if (t.rental_project in linked if t.rental_project else t.warehouse in depots)]
    data = analytics.equipment_data(lines, sub, tickets, window, now_datetime())
    codes = list({row["item_code"] for row in data})
    if not codes:
        return [], [], currency
    groups = {r.name: r.item_group for r in frappe.get_all(
        "Item", filters={"name": ["in", codes], **scoped(filters, "item_group", "brand", "av_gear_item_type")},
        fields=["name", "item_group"])}
    stock = defaultdict(float)
    if warehouses:
        for row in frappe.get_all("Bin", filters={"warehouse": ["in", warehouses], "item_code": ["in", codes]},
                                  fields=["item_code", "actual_qty"]):
            stock[row.item_code] += row.actual_qty
    data = [dict(r, item_group=groups[r["item_code"]]) for r in data if r["item_code"] in groups
            and (filters.get("in_stock") not in (1, "1") or stock[r["item_code"]] > 0)]
    return data, analytics.equipment_list(data, stock, window), currency
