"""Transactional portal cases, called by p1_checks on the disposable site."""
import base64
from datetime import timedelta
from io import BytesIO

from pypdf import PdfWriter

import frappe
from frappe.utils import now_datetime

from av_rental import api, portal
from av_rental.site_checks import _fixture, _reject, _user


def _portal():
    project, truck, line, uid = _fixture()
    manager = _user("Rental Manager", uid)
    warehouse = _user("Warehouse Technician", uid)
    client = frappe.get_doc({
        "doctype": "User", "email": f"portal-{uid.lower()}@example.com", "first_name": "Client",
        "send_welcome_email": 0, "user_type": "Website User",
    }).insert().name
    project.primary_client_email = client
    project.coi_insurer = "Existing insurer"
    project.save()
    token = api.prepare_online_quote(project.name)["quote_token"]
    pickup = api.prepare_online_pickup(project.name)["pickup_token"]
    now = now_datetime()
    appointment = frappe.get_doc({
        "doctype": "Rental Pickup Pass", "rental_project": project.name, "gear_list": truck.name,
        "dock_bay": "Dock 7", "pickup_window_start": now - timedelta(hours=1),
        "pickup_window_end": now + timedelta(hours=1), "vehicle_hint": "Internal vehicle",
    }).insert()
    def certificate(version):
        output = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=595, height=842)
        writer.add_metadata({"/Title": f"Fixture {uid} {version}"})
        writer.write(output)
        return base64.b64encode(output.getvalue()).decode()

    pdf = certificate(1)

    def upload():
        return portal.submit_insurance(project.name, token, pdf)

    frappe.set_user("Guest")
    _reject(upload, frappe.PermissionError)
    frappe.set_user(manager)
    _reject(upload, frappe.PermissionError)
    frappe.set_user(client)
    assert not portal.quote_services(project.name, token)["passes"]
    _reject(lambda: portal.submit_insurance(project.name, "wrong", pdf), frappe.PermissionError)
    _reject(lambda: portal.submit_insurance(project.name, token, "eA=="))
    malformed = base64.b64encode(b"%PDF-1.4\n%%EOF").decode()
    _reject(lambda: portal.submit_insurance(project.name, token, malformed))
    _reject(lambda: portal.check_pickup_pass(project.name, appointment.name), frappe.PermissionError)
    before = api.get_online_quote(project.name, token)
    assert upload() == upload() == {"status": "Pending"}
    pdf = certificate(2)
    _reject(upload)
    assert api.get_online_quote(project.name, token)["revision"] == before["revision"]
    assert portal.quote_services(project.name, token)["insurance"] == "Pending"
    frappe.set_user("Administrator")
    records = frappe.get_all(portal.SUBMISSION, filters={"rental_project": project.name}, pluck="name")
    assert len(records) == 1
    submission = frappe.get_doc(portal.SUBMISSION, records[0])
    assert submission.certificate.startswith("/private/files/")
    assert frappe.db.exists("File", {"attached_to_name": submission.name, "is_private": 1})
    appointment.show_on_portal = 1
    appointment.save()
    frappe.set_user(warehouse)
    assert not frappe.has_permission(portal.SUBMISSION, "read", submission.name)
    _reject(lambda: portal.review_insurance(submission.name, "Reviewed"), frappe.PermissionError)
    assert portal.check_pickup_pass(project.name, appointment.name)["gear_list"] == truck.name
    assert not frappe.db.exists("Rental Event", {"rental_project": project.name})
    frappe.set_user(manager)
    assert portal.review_insurance(submission.name, "Replacement Requested") == "Replacement Requested"
    _reject(lambda: portal.review_insurance(submission.name, "Reviewed"))
    frappe.set_user(client)
    assert not frappe.has_permission(portal.SUBMISSION, "read", submission.name)
    services = portal.quote_services(project.name, token)
    assert services["insurance"] == "Replacement Requested"
    assert services["passes"] == portal.pickup_services(project.name, pickup)
    card, = services["passes"]
    assert card["reference"] == appointment.name and card["bay"] == "Dock 7" and card["qr"]
    assert set(card) == {"reference", "bay", "qr", "start", "end", "current"}
    assert upload() == {"status": "Pending"}
    frappe.set_user(manager)
    latest = frappe.db.get_value(portal.SUBMISSION, {"rental_project": project.name, "status": "Pending"}, "name")
    assert latest != submission.name
    assert portal.review_insurance(latest, "Reviewed") == "Reviewed"
    assert portal.review_insurance(latest, "Reviewed") == "Reviewed"
    appointment.status = "Cancelled"
    appointment.save()
    _reject(lambda: portal.check_pickup_pass(project.name, appointment.name))
    frappe.set_user(client)
    assert portal.quote_services(project.name, token) == {"insurance": "Reviewed", "passes": []}
    frappe.set_user("Administrator")
    project.reload()
    assert project.coi_insurer == "Existing insurer" and not project.coi_document and not project.coi_policy_number
