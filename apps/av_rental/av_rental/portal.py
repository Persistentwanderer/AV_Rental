"""Live customer services. Never add mutable paperwork or passes to a quote revision."""
import base64
import hashlib
from io import BytesIO

import frappe
from frappe.utils import now_datetime

from av_rental import api, barcodes, customer_intake, domain, portal_rules
from av_rental.guards import VALIDATED_INSERT


SUBMISSION = "Rental Insurance Submission"
MANAGERS = {"System Manager", "Rental Manager"}


def _latest(project, *, lock=False):
    return frappe.db.get_value(
        SUBMISSION, {"rental_project": project, "submitted_by": frappe.session.user},
        ["name", "status", "file_digest"], order_by="creation desc", as_dict=True, for_update=lock,
    )


def quote_services(project, token):
    doc = frappe.get_doc("Rental Project", project)
    email = api._require_quote_recipient(doc, token)
    if not portal_rules.current_contact(doc, email):
        return {}
    last = _latest(project)
    return {"insurance": last.status if last else "New", "passes": _passes(doc)}


@frappe.whitelist(methods=["POST"])
def submit_insurance(rental_project: str, quote_token: str, content: str):
    """The project lock serialises submissions with quote changes and staff review."""
    doc = frappe.get_doc("Rental Project", rental_project, for_update=True)
    email = api._require_quote_recipient(doc, quote_token)
    if not portal_rules.current_contact(doc, email):
        frappe.throw("Insurance upload unavailable for this account", frappe.PermissionError)
    customer_intake._rate_limit("quote_insurance")
    upload = customer_intake._decode_upload({"filename": "certificate.pdf", "content": content}, "COI")
    try:
        pdf = portal_rules.certificate_pdf(upload)
    except domain.DomainError as exc:
        frappe.throw(frappe._(str(exc)))
    # Parse before creating any review record. Frappe still runs its own File checks.
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    try:
        reader = PdfReader(BytesIO(pdf))
        readable = not reader.is_encrypted and len(reader.pages) > 0
    except (PyPdfError, ValueError, TypeError, KeyError, IndexError, EOFError):
        readable = False
    if not readable:
        frappe.throw(frappe._("Choose a complete PDF certificate."))
    digest = hashlib.sha256(pdf).hexdigest()
    last = _latest(doc.name, lock=True)
    if last and last.file_digest == digest and last.status != "Replacement Requested":
        return {"status": last.status}
    if last and last.status == "Pending":
        frappe.throw("A certificate is already awaiting review")
    submission = frappe.get_doc({
        "doctype": SUBMISSION, "rental_project": doc.name, "submitted_by": frappe.session.user,
        "file_digest": digest, "status": "Pending",
    })
    submission.flags.rental_validation = VALIDATED_INSERT
    submission.insert(ignore_permissions=True)
    upload["filename"] = submission.name + ".pdf"
    customer_intake._save_private_file(submission, "certificate", upload)
    return {"status": "Pending"}


@frappe.whitelist(methods=["POST"])
def review_insurance(submission: str, decision: str):
    """Receipt review only. A manager separately records the policy details on the project."""
    api._require_roles(MANAGERS, "Insurance review requires a manager")
    api._require_perm(SUBMISSION, "write", submission)
    project = frappe.db.get_value(SUBMISSION, submission, "rental_project")
    api._require_perm("Rental Project", "write", project)
    frappe.get_doc("Rental Project", project, for_update=True)
    doc = frappe.get_doc(SUBMISSION, submission, for_update=True)
    if doc.rental_project != project or decision not in ("Reviewed", "Replacement Requested"):
        frappe.throw("Invalid insurance review")
    if doc.status != "Pending":
        if doc.status == decision:
            return doc.status
        frappe.throw("This certificate has already been reviewed")
    if decision == "Reviewed" and (not doc.certificate or not frappe.db.exists("File", {
        "attached_to_doctype": SUBMISSION, "attached_to_name": doc.name,
        "file_url": doc.certificate, "is_private": 1,
    })):
        frappe.throw("The private certificate is missing")
    doc.status = decision
    doc.reviewed_by = frappe.session.user
    doc.reviewed_at = now_datetime()
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    return doc.status


def pickup_services(project, token):
    doc = frappe.get_doc("Rental Project", project)
    email = api._require_pickup_recipient(doc, token)
    return _passes(doc) if token and portal_rules.current_contact(doc, email) else []


def _passes(project):
    if project.project_status not in ("Confirmed", "In Progress"):
        return []
    now = now_datetime()
    rows = frappe.get_all("Rental Pickup Pass", filters={
        "rental_project": project.name, "status": "Active", "show_on_portal": 1,
        "pickup_window_end": [">", now], "signature_svg": ["is", "not set"],
    }, fields=["name", "rental_project", "gear_list", "status", "show_on_portal", "signed_by", "signed_at",
               "pickup_window_start", "pickup_window_end", "dock_bay"], order_by="pickup_window_start asc")
    if not rows:
        return []
    lists = {r.name: r.rental_project for r in frappe.get_all(
        "Gear List", filters={"rental_project": project.name}, fields=["name", "rental_project"])}
    result = []
    for row in rows:
        window = portal_rules.pickup_window(row, project.name, lists.get(row.gear_list), now)
        if window:
            image = base64.b64encode(barcodes.qr_svg(row.name).encode()).decode()
            result.append(dict(reference=row.name, bay=row.dock_bay, qr=image, **window))
    return result


@frappe.whitelist(methods=["POST"])
def check_pickup_pass(rental_project: str, reference: str):
    """A reference identifies an appointment only. Use the normal issue flow for custody."""
    api._require_roles(MANAGERS | {"Warehouse Technician"}, "Warehouse access required")
    api._require_perm("Rental Project", "read", rental_project)
    name = frappe.db.get_value("Rental Pickup Pass", {
        "name": reference.strip(), "rental_project": rental_project, "show_on_portal": 1,
    }, "name")
    if not name:
        frappe.throw("No current pickup appointment for this project")
    api._require_perm("Rental Pickup Pass", "read", name)
    row = frappe.get_doc("Rental Pickup Pass", name)
    project = frappe.get_doc("Rental Project", rental_project)
    gear_project = frappe.db.get_value("Gear List", row.gear_list, "rental_project")
    window = portal_rules.pickup_window(row, project.name, gear_project, now_datetime())
    if not window or not window["current"] or project.project_status not in ("Confirmed", "In Progress"):
        frappe.throw("No current pickup appointment for this project")
    api._require_perm("Gear List", "read", row.gear_list)
    return {"gear_list": row.gear_list, "bay": row.dock_bay, "end": window["end"]}
