"""P1 integration checks. Run after the demo on a disposable site."""

import frappe
from frappe.utils import add_days, nowdate

from av_rental import api, assemblies, operations
from av_rental.portal_checks import _portal
from av_rental.site_checks import _fixture, _reject, _setup_accounts


def run():
    if not __debug__ or frappe.local.site != "safety.localhost":
        raise RuntimeError("Requires assertions and the disposable safety.localhost site")
    results = []
    for case in (_project, _fleet, _maintenance, _calendar_and_catalogue, _requests, _intake, _losses, _portal):
        try:
            case()
            results.append(case.__name__)
        finally:
            frappe.set_user("Administrator")
            frappe.db.rollback()
    return {"passed": results}


def _project():
    project, truck, line, uid = _fixture()
    _setup_accounts(project)
    note = operations.packing_note(line.name, "Check blue case")
    assert frappe.db.get_value("Comment", note, "reference_name") == line.name
    assert "Check blue case" not in str(api.get_online_quote(project.name))
    kind = frappe.get_doc({"doctype": "Rental Project Type", "type_name": uid,
                           "pricing_profile": "Linear Daily", "prep_buffer_hours": 3, "turnaround_hours": 4}).insert()
    project.reload()
    project.append("services", {"qty": 2, "unit_cost": 50, "rate": 100, "description": "Labour",
                                "item_code": line.item_code})
    project.append("additional_costs", {"qty": 1, "unit_cost": 30, "description": "Parking"})
    project.append("time_schedules", {"schedule_name": "Load", "period_type": "Prep",
                                      "start_datetime": project.planned_start, "end_datetime": project.planned_end,
                                      "linked_gear_list": truck.name})
    project.save()
    financials = api.project_financial_summary(project.name)
    assert financials["charge_total"] == 200 and financials["project_cost"] == 130
    assert api.get_online_quote(project.name)["grand_total"] == financials["grand_total"]
    invoice = api.create_sales_invoice_from_project(project.name)["sales_invoice"]
    assert frappe.db.get_value("Sales Invoice", invoice, "net_total") == financials["grand_total"]
    template = operations.save_template(project.name, "Template " + uid)
    target = frappe.get_doc({
        "doctype": "Rental Project", "customer": project.customer, "company": project.company,
        "project_title": "Clone " + uid, "warehouse": project.warehouse, "project_status": "Draft",
        "planned_start": add_days(nowdate(), 7), "planned_end": add_days(nowdate(), 9), "project_type": kind.name,
    }).insert()
    assert target.turnaround_hours == 4 and target.pricing_profile == "Linear Daily"
    assert operations.apply_template(target.name, template) == {"lists": 1, "lines": 1}
    target.reload()
    assert target.time_schedules[0].linked_gear_list != truck.name
    assert target.time_schedules[0].start_datetime == target.planned_start
    assert not target.services and not target.sales_invoice
    _reject(lambda: operations.apply_template(target.name, template))
    assert operations.packing(target.name)["totals"]["to_pull_qty"] == 2


def _fleet():
    project, truck, line, uid = _fixture()
    vehicle = frappe.get_doc({"doctype": "Rental Vehicle", "plate": uid, "max_payload_kg": 9}).insert()
    truck.list_type = "Truck"
    truck.fleet_vehicle = vehicle.name
    truck.save()
    assert operations.packing(project.name, truck.name)["totals"]["capacity"] == 9
    assert api.check_project_compliance(project.name)["blocking_issues"]
    shift = frappe.get_doc({
        "doctype": "Rental Crew Assignment", "role": "Driver", "external_crew_ref": uid,
        "crew_label": "Crew " + uid, "rental_project": project.name, "gear_list": truck.name,
        "start_at": project.planned_start, "end_at": project.planned_end, "status": "Confirmed",
    }).insert()
    orders = api.get_warehouse_day_board(nowdate(), project.warehouse)["allocations"]
    assert {shift.name, truck.name}.issubset({r["name"] for r in orders})
    operations.substitute(line.name, "SAFETY-BOND", line.item_code)
    line.reload()
    assert line.item_code == "SAFETY-BOND" and line.unit_weight_kg != 5
    api.issue_lines([{"rental_line": line.name, "qty": 1}], "Test", truck.name)
    _reject(lambda: operations.substitute(line.name, "CONSOLE-GMA", line.item_code))


def _maintenance():
    from av_rental.av_rental.report.repair_history.repair_history import execute
    from av_rental.site_checks import _user

    project, truck, line, uid = _fixture()
    tech = _user("Service Technician", uid)
    units = [frappe.get_doc({
        "doctype": "Rental Unit", "unit_code": serial, "serial_no": serial, "item_code": line.item_code,
        "warehouse": project.warehouse,
    }).insert() for serial in ("A-" + uid, "B-" + uid)]
    ticket = frappe.get_doc({
        "doctype": "Gear Maintenance Ticket", "status": "In Repair", "severity": "Minor",
        "qty": 1, "item_code": line.item_code, "warehouse": project.warehouse,
        "serial_no": units[0].serial_no, "issue_description": "Scuffed label", "repair_cost": 17,
        "quarantined": 0,
    }).insert()
    assert ticket.quarantined
    spec = [dict(rental_line=line.name, qty=1)]
    def dispatch():
        api.issue_lines(spec, "Dispatch", truck.name, units[0].serial_no)

    frappe.db.set_value(ticket.doctype, ticket.name, "quarantined", 0)
    ticket.reload()
    _reject(dispatch)
    frappe.set_user(tech)
    _reject(lambda: operations.clear_repair(ticket.name, "Cosmetic"), frappe.PermissionError)
    ticket.repair_clearance = 1
    _reject(ticket.save, frappe.PermissionError)
    frappe.set_user("Administrator")
    _reject(lambda: operations.clear_repair(ticket.name, " "))
    operations.clear_repair(ticket.name, "Cosmetic")
    ticket.reload()
    assert ticket.cleared_by == "Administrator" and not ticket.quarantined
    frappe.db.savepoint("dispatch_cleared")
    dispatch()
    frappe.db.rollback(save_point="dispatch_cleared")
    ticket.severity = "Major"
    ticket.save()
    assert ticket.quarantined and not ticket.repair_clearance
    _reject(dispatch)
    _reject(lambda: operations.clear_repair(ticket.name, "Cosmetic"))
    assert "Scuffed label" in frappe.get_print(ticket.doctype, ticket.name, "Rental Repair Report")
    assert frappe.get_print(ticket.doctype, ticket.name, "Rental Repair Report", as_pdf=True).startswith(b"%PDF")
    filters = dict(item_code=line.item_code)
    detail = execute(filters)[1]
    assert ticket.name in {r.name for r in detail}
    total = execute(dict(filters, group_by_item=1))[1][0]
    assert total["tickets"] == len(detail) and total["repair_cost"] == sum(r.repair_cost or 0 for r in detail)
    template = frappe.get_doc({
        "doctype": "Bench QC Template", "template_name": "Test " + uid,
        "stage": "Pre-Dispatch", "items": [{"code": "power", "label": "Power", "critical": 1}],
    }).insert()
    checks = [dict(unit=u.name, results=[dict(code="power", passed=i)], notes="Checked " + u.name)
              for i, u in enumerate(units)]
    _reject(lambda: operations.inspect_batch(template.name, checks * 2))
    _reject(lambda: operations.inspect_batch(template.name, [dict(checks[0], notes=" ")]))
    records = operations.inspect_batch(template.name, checks)
    assert [bool(r["auto_quarantined"]) for r in records] == [True, False]
    due = []
    for i, unit in enumerate(units):
        frappe.db.set_value("Rental Unit", unit.name, dict(inspection_type="General QC",
                            next_inspection_due=nowdate(), inspection_interval_days=30))
        due.append(dict(unit=unit.name, inspection_type="General QC", notes=unit.name, passed=1-i))
    _reject(lambda: operations.record_due_inspections([dict(due[0], passed=None)]))
    _reject(lambda: operations.record_due_inspections([dict(due[0], inspection_type="PAT Electrical")]))
    dated = operations.record_due_inspections(due)
    assert dated[0]["next_inspection_due"] == add_days(nowdate(), 30)
    assert dated[0]["status"] == assemblies.UNIT_STATUS_QUARANTINED  # independent Bench QC failure remains
    assert dated[1]["inspection_status"] == "Failed" and dated[1]["status"] == assemblies.UNIT_STATUS_QUARANTINED
    _reject(lambda: operations.record_due_inspections(due))
    ticket.severity = "Minor"
    ticket.save()
    _reject(lambda: operations.clear_repair(ticket.name, "Cosmetic"))


def _calendar_and_catalogue():
    project, truck, line, uid = _fixture()
    before = api.project_financial_summary(project.name)["grand_total"]
    calendar = frappe.get_doc({
        "doctype": "Holiday List", "holiday_list_name": uid,
        "from_date": nowdate(), "to_date": add_days(nowdate(), 10),
        "holidays": [{"holiday_date": nowdate(), "description": "Closed"}],
    }).insert()
    project.reload()
    project.non_working_days = calendar.name
    project.save()
    # Default 3-Day Week bills two days at 1.5x and one day at 1x.
    assert before == 750 and api.project_financial_summary(project.name)["grand_total"] == 500
    line.reload()
    assert line.charge_days == 1 and line.line_total == 500 and project.estimated_hire_total == 500
    calendar.append("holidays", {"holiday_date": add_days(nowdate(), 1), "description": "Closed too"})
    calendar.save()
    line.reload()
    assert line.line_total == 0 and api.project_financial_summary(project.name)["grand_total"] == 0
    project.reload()
    project.non_working_days = None
    project.save()
    line.reload()
    assert line.charge_days == 1.5 and line.line_total == before
    product = frappe.db.get_value("Gear Product Reference", {}, "name")
    frappe.db.set_value("Gear Product Reference", product, "linked_item", "SAFETY-BOND")
    _reject(lambda: operations.add_products(truck.name, [product, product]))
    added = operations.add_products(truck.name, [product], 3)
    assert frappe.db.get_value("Rental Line", added[0], "qty") == 3


def _requests():
    from av_rental.site_checks import _user
    project, truck, line, uid = _fixture()
    manager = _user("Rental Manager", uid)
    customer = frappe.get_doc({
        "doctype": "User", "email": f"client-{uid.lower()}@example.com", "first_name": "Client",
        "send_welcome_email": 0, "user_type": "Website User",
    }).insert().name
    product = frappe.get_doc("Gear Product Reference", frappe.db.get_value("Gear Product Reference", {}, "name"))
    product.linked_item = line.item_code
    product.published_online = 1
    product.online_rate = -1
    _reject(product.save)
    product.reload()
    frappe.db.set_value(product.doctype, product.name, dict(published_online=0, linked_item=line.item_code))
    start, end = [add_days(nowdate(), n) + "T09:00" for n in (3, 5)]
    row = dict(product=product.name, qty=2, daily_rate=1, item_code="OTHER")
    frappe.db.set_single_value("AV Rental Settings", "allow_guest_catalogue", 0)
    frappe.set_user("Guest")
    assert operations.guest_catalogue() is None
    _reject(operations.published_products, frappe.PermissionError)
    _reject(lambda: operations.submit_request(start, end, [row]), frappe.PermissionError)
    frappe.set_user(customer)
    _reject(lambda: operations.submit_request(start, end, [row]))
    frappe.set_user("Administrator")
    product.reload()
    product.published_online = product.featured_online = 1
    product.online_rate = 45
    product.save()
    frappe.db.set_single_value("AV Rental Settings", "allow_guest_catalogue", 1)
    frappe.set_user("Guest")
    public = operations.guest_catalogue()
    assert all(set(r) == {"product_name", "featured_online", "online_rate"} for r in public)
    assert any(r["product_name"] == product.product_name and r["online_rate"] == 45 for r in public)
    _reject(lambda: operations.submit_request(start, end, [row]), frappe.PermissionError)
    frappe.set_user(customer)
    _reject(lambda: operations.submit_request(end, start, [row]))
    _reject(lambda: operations.submit_request(start, end, [row, row]))
    _reject(lambda: operations.submit_request(start, end, [dict(row, qty=-1)]))
    _reject(lambda: operations.submit_request(start, end, [row], fulfilment_method="Delivery"))
    _reject(lambda: operations.submit_request(start, end, [row], fulfilment_method="Collection", delivery_address="X"))
    name = operations.submit_request(start, end, [row], fulfilment_method="Delivery", delivery_address=" Dock 3, Dublin ")
    collection = operations.submit_request(start, end, [row], fulfilment_method="Collection")
    assert not frappe.has_permission("Rental Request", "read", name)
    args = (name, project.customer, project.company, project.warehouse)
    _reject(lambda: operations.request_hold(*args), frappe.PermissionError)
    frappe.set_user(manager)
    doc = frappe.get_doc("Rental Request", name)
    assert doc.requested_by == customer and not doc.rental_hold
    assert (doc.fulfilment_method, doc.delivery_address) == ("Delivery", "Dock 3, Dublin")
    pickup = frappe.get_doc("Rental Request", collection)
    assert pickup.fulfilment_method == "Collection" and not pickup.delivery_address
    doc.items[0].daily_rate = 1
    _reject(doc.save, frappe.PermissionError)
    hold = operations.request_hold(*args)
    assert hold == operations.request_hold(*args)
    record = frappe.get_doc("Rental Hold", hold)
    assert record.hold_priority == "2nd Hold" and record.items[0].item_code == line.item_code
    assert record.items[0].daily_rate == 45 and record.items[0].qty == 2
    assert (record.fulfilment_method, record.delivery_address) == ("Delivery", "Dock 3, Dublin")


def _intake():
    from av_rental import customer_intake
    from av_rental.customer_intake_rules import match_customer
    from av_rental.site_checks import _user

    # A disposable site skips ERPNext's setup wizard. Keep this fixture in
    # the rolled-back intake case, never in the app's installation hooks.
    if not frappe.db.exists("Address Template", "Ireland"):
        frappe.get_doc(dict(doctype="Address Template", country="Ireland", template="{{ address_line1 }}")).insert()
    frappe.db.set_single_value("Customer Intake Settings", "public_intake_enabled", 1)
    uid = frappe.generate_hash(length=6)
    payload = {
        "legal_name": "Intake Films " + uid,
        "trading_name": "Intake Films",
        "cro_number": "654321",
        "vat_number": "IE6388047V",
        "billing_line1": "2 Quay Street",
        "billing_city": "Cork",
        "billing_country": "Ireland",
        "delivery_same_as_billing": 1,
        "accounts_name": "Pat Byrne",
        "accounts_email": f"accounts-{uid.lower()}@intake-films.ie",
        "payment_terms_requested": "14 days",
        "heard_about": "Referral",
        "gdpr_consent": 1,
        "challenge_id": "x",
        "captcha_answer": "1",
    }
    frappe.set_user("Guest")
    spam = customer_intake._issue_captcha()
    left, right = [int(part) for part in spam["question"].split(" + ")]
    _reject(lambda: customer_intake.submit_customer_intake({
        **payload, "website": "spam", "challenge_id": spam["challenge_id"], "captcha_answer": str(left + right),
    }))
    challenge = customer_intake._issue_captcha()
    payload["challenge_id"] = challenge["challenge_id"]
    left, right = [int(part) for part in challenge["question"].split(" + ")]
    payload["captcha_answer"] = str(left + right)
    created = customer_intake.submit_customer_intake(payload)
    name = created["name"]
    assert created["status"] == "Submitted"
    assert not frappe.has_permission("Customer Intake", "read", name)
    frappe.set_user("Administrator")
    doc = frappe.get_doc("Customer Intake", name)
    assert doc.accounts_email.endswith("@intake-films.ie")
    match = match_customer(doc.vat_number, doc.cro_number, doc.accounts_email, customer_intake._customer_index())
    approved = customer_intake.approve_customer_intake(name)
    customer = approved["customer"]
    assert frappe.db.get_value("Customer", customer, "tax_id") == "IE6388047V"
    again = customer_intake.approve_customer_intake(name)
    assert again["existing"] is True and again["customer"] == customer
    frappe.set_user("Guest")
    challenge = customer_intake._issue_captcha()
    left, right = [int(part) for part in challenge["question"].split(" + ")]
    enquiry = customer_intake.submit_job_enquiry({
        "enquiry_kind": "Rental",
        "company_name": doc.legal_name,
        "contact_name": "Pat Byrne",
        "contact_email": doc.accounts_email,
        "starts_on": add_days(nowdate(), 10),
        "ends_on": add_days(nowdate(), 12),
        "gdpr_consent": 1,
        "challenge_id": challenge["challenge_id"],
        "captcha_answer": str(left + right),
    })
    frappe.set_user("Administrator")
    from unittest.mock import patch
    with patch.object(customer_intake, "_send_mail"):
        reply = customer_intake.request_enquiry_info(enquiry["name"], "Please confirm location")
    token = reply["link"].split("?token=", 1)[1]
    frappe.set_user("Guest")
    fields = customer_intake.enquiry_form(token)
    challenge = customer_intake._issue_captcha()
    left, right = [int(part) for part in challenge["question"].split(" + ")]
    updated = customer_intake.submit_job_enquiry({
        **fields, "location": "Cork", "enquiry_token": token, "gdpr_consent": 1,
        "challenge_id": challenge["challenge_id"], "captcha_answer": str(left + right),
    })
    assert updated["name"] == enquiry["name"]
    _reject(lambda: customer_intake.enquiry_form(token))
    frappe.set_user("Administrator")
    assert frappe.db.get_value("Job Enquiry", enquiry["name"], "location") == "Cork"
    linked = customer_intake.link_job_enquiry(enquiry["name"], customer)
    assert linked["customer"] == customer
    manager = _user("Rental Manager", uid)
    frappe.set_user(manager)
    assert frappe.has_permission("Customer Intake", "read", name)


def _losses():
    from av_rental.av_rental.report.lost_gear.lost_gear import execute
    project, truck, line, uid = _fixture()
    _setup_accounts(project)
    if not frappe.db.exists("Party Type", "Customer"):
        frappe.get_doc({"doctype": "Party Type", "party_type": "Customer", "account_type": "Receivable"}).insert()
    line.item_code = "SAFETY-BOND"
    line.replacement_value = 120
    line.save()
    spec = [dict(rental_line=line.name, qty=2)]
    api.issue_lines(spec, "Dispatch", truck.name)
    api.record_missing(spec, "Lost", truck.name)

    def loss():
        return execute(dict(rental_project=project.name))[1][0]

    assert loss()["missing_qty"] == 2 and not loss().get("invoice")
    name = api.create_sales_invoice_from_project(project.name)["sales_invoice"]
    assert loss()["billing"] == "Draft"
    doc = frappe.get_doc("Sales Invoice", name)
    doc.submit()
    assert loss()["billing"] == "Billed" and loss()["missing_qty"] == 2
    _reject(lambda: api.create_sales_invoice_from_project(project.name))
    api.record_found([dict(rental_line=line.name, qty=1)], "Located one", truck.name)
    assert loss()["billing"] == "Review invoice" and loss()["missing_qty"] == 1
    doc.cancel()
    assert not loss().get("invoice")
    api.record_found([dict(rental_line=line.name, qty=1)], "Located both", truck.name)
    assert loss()["status"] == "Found" and loss()["found_qty"] == 2
