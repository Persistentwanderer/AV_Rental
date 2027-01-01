"""Public company intake, staff review, job enquiries and optional AI extraction.

Guest callers may only create or complete intake and enquiry records. Customer,
Contact and Address writes happen after a staff approval.
"""

from __future__ import annotations

import base64
import hashlib
from datetime import timedelta
import json
import secrets
from urllib.parse import urlparse

import frappe
from frappe.utils import add_days, get_datetime, get_url, now_datetime, nowdate

from av_rental.customer_intake_rules import (
    CAPTCHA_TTL_SECONDS,
    MAX_AI_SOURCE,
    MAX_UPLOAD_BYTES,
    RATE_LIMIT_DEFAULT,
    IntakeError,
    captcha_digest,
    match_customer,
    parse_ai_output,
    rate_limit_exceeded,
    redact_text,
    validate_enquiry_payload,
    validate_intake_payload,
    validate_token,
    validate_upload,
)
from av_rental.guards import VALIDATED_INSERT

DEFAULT_GDPR = (
    "We collect these company, contact and insurance details to open or update a rental "
    "account, check credit and keep a current certificate of insurance. We use them only "
    "for account administration, hire compliance and related correspondence."
)
DEFAULT_RETENTION = (
    "We keep intake records for the retention period in Customer Intake Settings, then "
    "delete or anonymise them unless a live customer account or legal duty requires a longer hold."
)
REVIEW_ROLES = {"System Manager", "Rental Manager", "Sales User"}
CREDIT_ROLES = {"System Manager", "Rental Manager", "Accounts User", "Accounts Manager"}
PUBLIC_INTAKE_FIELDS = (
    "legal_name", "trading_name", "cro_number", "vat_number",
    "billing_line1", "billing_line2", "billing_city", "billing_county", "billing_postcode", "billing_country",
    "delivery_same_as_billing", "delivery_line1", "delivery_line2", "delivery_city", "delivery_county",
    "delivery_postcode", "delivery_country", "accounts_name", "accounts_email", "accounts_phone",
    "po_required", "po_notes", "payment_terms_requested", "heard_about", "apply_for_credit",
    "requested_credit_limit", "coi_insurer", "coi_policy_number", "coi_coverage_limit", "coi_expiry_date",
    "notes", "needs_info_message", "status",
)


def _settings():
    if not frappe.db.exists("DocType", "Customer Intake Settings"):
        return frappe._dict(
            public_intake_enabled=0, retention_days=730, rate_limit_per_hour=RATE_LIMIT_DEFAULT,
            gdpr_consent_text=DEFAULT_GDPR, retention_note=DEFAULT_RETENTION,
            enable_ai_intake=0, ai_base_url="", ai_model="", ai_redact_logs=1,
        )
    doc = frappe.get_single("Customer Intake Settings")
    if not doc.gdpr_consent_text:
        doc.gdpr_consent_text = DEFAULT_GDPR
    if not doc.retention_note:
        doc.retention_note = DEFAULT_RETENTION
    return doc


def public_form_context():
    settings = _settings()
    return {
        "enabled": bool(int(settings.public_intake_enabled or 0)),
        "gdpr_consent_text": settings.gdpr_consent_text or DEFAULT_GDPR,
        "retention_note": settings.retention_note or DEFAULT_RETENTION,
        "retention_days": int(settings.retention_days or 730),
    }


def _client_ip():
    request = getattr(frappe.local, "request", None)
    if not request:
        return "local"
    # Trust the peer address supplied by the configured proxy middleware.
    return request.remote_addr or "local"


def _rate_limit(bucket: str):
    limit = int(_settings().rate_limit_per_hour or RATE_LIMIT_DEFAULT)
    cache = frappe.cache()
    key = cache.make_key(f"av_intake_rl:{bucket}:{_client_ip()}")
    with cache.pipeline(transaction=True) as pipe:
        pipe.incr(key)
        pipe.expire(key, 3600, nx=True)
        count, _ = pipe.execute()
    if rate_limit_exceeded(count - 1, limit):
        frappe.throw("Too many submissions from this network. Try again later.")


def _as_text(value):
    if isinstance(value, bytes):
        return value.decode()
    return "" if value is None else str(value)


def _captcha_secret():
    key = frappe.conf.get("encryption_key") or frappe.local.conf.get("encryption_key")
    if key:
        return _as_text(key)
    cached = frappe.cache().get_value("av_intake_captcha_secret")
    if cached:
        return _as_text(cached)
    secret = frappe.generate_hash(length=32)
    frappe.cache().set_value("av_intake_captcha_secret", secret)
    return secret


def _issue_captcha():
    left, right = secrets.randbelow(8) + 2, secrets.randbelow(8) + 2
    challenge_id = secrets.token_urlsafe(16)
    digest = captcha_digest(challenge_id, str(left + right), _captcha_secret())
    cache = frappe.cache()
    cache.setex(cache.make_key(f"av_intake_captcha:{challenge_id}"), CAPTCHA_TTL_SECONDS, digest)
    return {"challenge_id": challenge_id, "question": f"{left} + {right}"}


def _check_captcha(challenge_id, answer):
    if not challenge_id or answer in (None, ""):
        frappe.throw("Complete the anti-spam question")
    key = f"av_intake_captcha:{challenge_id}"
    cache = frappe.cache()
    expected = _as_text(cache.getdel(cache.make_key(key)))
    if not expected or expected != captcha_digest(str(challenge_id), str(answer).strip(), _captcha_secret()):
        frappe.throw("The anti-spam answer was not accepted")


def _decode_upload(entry, field):
    if not entry:
        return None
    if isinstance(entry, str):
        try:
            entry = json.loads(entry)
        except json.JSONDecodeError:
            frappe.throw(f"Invalid {field} upload")
    if not isinstance(entry, dict):
        frappe.throw(f"Invalid {field} upload")
    raw = entry.get("content") or ""
    if len(raw) > 4 * ((MAX_UPLOAD_BYTES + 2) // 3) + 8:
        frappe.throw("Each upload must be 5 MiB or smaller")
    try:
        content = base64.b64decode(raw, validate=True)
    except Exception:
        frappe.throw(f"Invalid {field} upload")
    try:
        meta = validate_upload(entry.get("filename") or field, content)
    except IntakeError as exc:
        frappe.throw(str(exc))
    return {"content": content, **meta} if meta else None


def _save_private_file(doc, field, upload):
    if not upload:
        return
    saved = frappe.get_doc({
        "doctype": "File",
        "file_name": upload["filename"],
        "attached_to_doctype": doc.doctype,
        "attached_to_name": doc.name,
        "attached_to_field": field,
        "is_private": 1,
        "content": upload["content"],
    }).insert(ignore_permissions=True)
    doc.db_set(field, saved.file_url, update_modified=False)


def _new_token():
    return secrets.token_urlsafe(32)


def _retention_until(settings):
    return add_days(nowdate(), int(settings.retention_days or 730))


def _apply_intake_fields(doc, data):
    for key, value in data.items():
        if key == "production_contacts":
            doc.set("production_contacts", [])
            for row in value:
                doc.append("production_contacts", row)
        elif key != "gdpr_consent":
            doc.set(key, value)
    doc.gdpr_consent = 1
    doc.gdpr_consent_at = now_datetime()


def _issue_reply(doc, field):
    token = _new_token()
    doc.set(field, hashlib.sha256(token.encode()).hexdigest())
    doc.reply_expires_at = now_datetime() + timedelta(hours=48)
    return token


def _close_reply(doc, field):
    doc.set(field, None)
    doc.reply_expires_at = None


def _reply_record(doctype, field, token, *, writing=False):
    if not public_form_context()["enabled"]:
        frappe.throw("Public intake is closed")
    digest = hashlib.sha256(validate_token(token).encode()).hexdigest()
    name = frappe.db.get_value(doctype, {field: digest}, "name")
    error = "This link is invalid or has expired"
    if not name:
        frappe.throw(error)
    doc = frappe.get_doc(doctype, name, for_update=writing)
    # Another request may have used or rotated the link before we got the lock.
    if (doc.status != "Needs info" or doc.get(field) != digest
            or not doc.reply_expires_at or get_datetime(doc.reply_expires_at) <= now_datetime()):
        frappe.throw(error)
    return doc


def enquiry_form(token):
    _rate_limit("enquiry_read")
    doc = _reply_record("Job Enquiry", "enquiry_token", token)
    return {k: doc.get(k) for k in (
        "enquiry_kind", "company_name", "contact_name", "contact_email", "contact_phone",
        "starts_on", "ends_on", "location", "crew_notes", "equipment_notes", "notes", "needs_info_message",
    )}


def _public_intake_view(doc):
    payload = {field: doc.get(field) for field in PUBLIC_INTAKE_FIELDS}
    payload["production_contacts"] = [
        {k: row.get(k) for k in ("contact_name", "production_role", "email", "phone")}
        for row in (doc.production_contacts or [])
    ]
    payload["name"] = doc.name
    payload["can_edit"] = doc.status in ("Needs info", "Draft")
    return payload


def _customer_index():
    rows = frappe.get_all("Customer", fields=["name", "tax_id", "email_id", "customer_name"])
    extras = {}
    if frappe.db.has_column("Customer", "av_cro_number"):
        extras = {
            r.name: r.av_cro_number
            for r in frappe.get_all("Customer", fields=["name", "av_cro_number"])
        }
    indexed = []
    for row in rows:
        indexed.append({
            "name": row.name,
            "tax_id": row.tax_id,
            "email_id": row.email_id,
            "email_domain": (row.email_id or "").split("@")[-1].lower() if row.email_id else "",
            "av_cro_number": extras.get(row.name) or "",
        })
    contacts = frappe.get_all("Contact", fields=["name", "email_id", "company_name"])
    by_company = {}
    for contact in contacts:
        if contact.company_name:
            by_company.setdefault(contact.company_name, contact.email_id)
    for row in indexed:
        if not row["email_domain"] and by_company.get(row["name"]):
            email = by_company[row["name"]]
            row["email_id"] = email
            row["email_domain"] = email.split("@")[-1].lower() if email and "@" in email else ""
    return indexed


def _country_name(value):
    if value and frappe.db.exists("Country", value):
        return value
    frappe.throw("Choose a valid ERPNext country before approving this address")


def _ensure_address(customer, title, kind, data, prefix):
    existing = frappe.db.get_value(
        "Address",
        {"address_title": title, "address_type": kind},
        "name",
    )
    values = {
        "address_line1": data[f"{prefix}_line1"],
        "address_line2": data.get(f"{prefix}_line2") or "",
        "city": data[f"{prefix}_city"],
        "county": data.get(f"{prefix}_county") or "",
        "pincode": data.get(f"{prefix}_postcode") or "",
        "country": _country_name(data.get(f"{prefix}_country") or "Ireland"),
    }
    if existing:
        address = frappe.get_doc("Address", existing, for_update=True)
        owners = {(row.link_doctype, row.link_name) for row in address.links}
        if owners != {("Customer", customer)}:
            frappe.throw("This address is shared or belongs to another record. Review its links before approval.")
        address.update(values)
        address.save()
        return address.name
    address = frappe.get_doc({
        "doctype": "Address",
        "address_title": title,
        "address_type": kind,
        "links": [{"link_doctype": "Customer", "link_name": customer}],
        **values,
    })
    address.insert()
    return address.name


def _ensure_contact(customer, first_name, email, phone, role):
    if email:
        found = frappe.db.get_value("Contact", {"email_id": email}, "name")
        if found:
            contact = frappe.get_doc("Contact", found)
            if not any(link.link_name == customer for link in contact.links):
                contact.append("links", {"link_doctype": "Customer", "link_name": customer})
                contact.save()
            return contact.name
    contact = frappe.get_doc({
        "doctype": "Contact",
        "first_name": first_name,
        "email_id": email or "",
        "phone": phone or "",
        "designation": role,
        "company_name": customer,
        "links": [{"link_doctype": "Customer", "link_name": customer}],
    })
    if email:
        contact.append("email_ids", {"email_id": email, "is_primary": 1})
    if phone:
        contact.append("phone_nos", {"phone": phone, "is_primary_phone": 1})
    contact.insert()
    return contact.name


def _send_mail(recipients, subject, message):
    if not recipients:
        return
    try:
        frappe.sendmail(recipients=recipients, subject=subject, message=message, now=False)
    except Exception:
        frappe.log_error(title="AV intake mail failed", message="Mail delivery failed")


def _staff():
    from av_rental import api
    api._require_roles(REVIEW_ROLES, "Intake review required")


def _credit_staff():
    from av_rental import api
    api._require_roles(CREDIT_ROLES, "Credit approval required")


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def get_intake_challenge():
    if not public_form_context()["enabled"]:
        frappe.throw("Public intake is closed")
    _rate_limit("challenge")
    return _issue_captcha()


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def get_intake_form(token: str):
    _rate_limit("intake_read")
    doc = _reply_record("Customer Intake", "intake_token", token)
    return _public_intake_view(doc)


@frappe.whitelist(allow_guest=True, methods=["POST"])
def submit_customer_intake(payload=None, **kwargs):
    settings = _settings()
    if not int(settings.public_intake_enabled or 0):
        frappe.throw("Public intake is closed")
    _rate_limit("intake")
    data = payload if isinstance(payload, dict) else frappe.parse_json(payload or kwargs or "{}")
    if not isinstance(data, dict):
        frappe.throw("Submit the company form as a record")
    _check_captcha(data.get("challenge_id"), data.get("captcha_answer"))
    try:
        cleaned = validate_intake_payload(data, public=True)
    except IntakeError as exc:
        frappe.throw(str(exc))
    uploads = {
        "coi_document": _decode_upload(data.get("coi_file"), "COI"),
        "id_document": _decode_upload(data.get("id_file"), "ID"),
        "credit_document": _decode_upload(data.get("credit_file"), "credit"),
    }
    token = data.get("token") or data.get("intake_token")
    if token:
        doc = _reply_record("Customer Intake", "intake_token", token, writing=True)
        if doc.status not in ("Needs info", "Draft"):
            frappe.throw("This intake can no longer be edited")
    else:
        doc = frappe.get_doc({"doctype": "Customer Intake", "status": "Submitted", "source": "Public form"})
    _close_reply(doc, "intake_token")
    _apply_intake_fields(doc, cleaned)
    doc.status = "Submitted"
    doc.source = doc.source or "Public form"
    doc.retention_until = _retention_until(settings)
    match = match_customer(cleaned["vat_number"], cleaned["cro_number"], cleaned["accounts_email"], _customer_index())
    doc.matched_customer = match["customer"] if match and not match.get("ambiguous") else None
    doc.flags.rental_validation = VALIDATED_INSERT
    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)
    for field, upload in uploads.items():
        _save_private_file(doc, field, upload)
    return {"name": doc.name, "status": doc.status}


@frappe.whitelist(allow_guest=True, methods=["POST"])
def submit_job_enquiry(payload=None, **kwargs):
    settings = _settings()
    if not int(settings.public_intake_enabled or 0):
        frappe.throw("Public intake is closed")
    _rate_limit("enquiry")
    data = payload if isinstance(payload, dict) else frappe.parse_json(payload or kwargs or "{}")
    if not isinstance(data, dict):
        frappe.throw("Submit the enquiry as a record")
    _check_captcha(data.get("challenge_id"), data.get("captcha_answer"))
    try:
        cleaned = validate_enquiry_payload(data, public=True)
    except IntakeError as exc:
        frappe.throw(str(exc))
    if cleaned["intake_token"] or cleaned.get("customer"):
        frappe.throw("Staff link enquiries to customer records")
    token = data.get("enquiry_token")
    if token:
        doc = _reply_record("Job Enquiry", "enquiry_token", token, writing=True)
    else:
        doc = frappe.get_doc({"doctype": "Job Enquiry"})
    for key, value in cleaned.items():
        if key not in ("intake_token", "customer"):
            doc.set(key, value)
    doc.status = "Submitted"
    _close_reply(doc, "enquiry_token")
    doc.flags.rental_validation = VALIDATED_INSERT
    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)
    return {"name": doc.name, "status": doc.status}


@frappe.whitelist(methods=["POST"])
def approve_customer_intake(intake: str, approved_credit_limit=None, credit_account_approved=0):
    from av_rental import api
    _staff()
    api._require_perm("Customer Intake", "write", intake)
    api._require_perm("Customer", "create")
    doc = frappe.get_doc("Customer Intake", intake, for_update=True)
    if doc.status == "Approved" and doc.customer:
        return {"customer": doc.customer, "intake": doc.name, "existing": True}
    if doc.status not in ("Submitted", "Needs info"):
        frappe.throw("Approve a submitted intake")
    if not doc.gdpr_consent:
        frappe.throw("GDPR consent is required before approval")
    match = match_customer(doc.vat_number, doc.cro_number, doc.accounts_email, _customer_index())
    if match and match.get("ambiguous"):
        frappe.throw("More than one customer matches this VAT, CRO or email domain")
    customer_name = (match or {}).get("customer") or doc.matched_customer
    created = False
    if customer_name and frappe.db.exists("Customer", customer_name):
        customer = frappe.get_doc("Customer", customer_name)
    else:
        customer = frappe.get_doc({
            "doctype": "Customer",
            "customer_name": doc.legal_name,
            "customer_type": "Company",
            "customer_group": (
                frappe.db.get_value("Customer", {}, "customer_group")
                or frappe.db.get_value("Customer Group", {"is_group": 0}, "name")
                or "Commercial"
            ),
            "territory": (
                frappe.db.get_value("Customer", {}, "territory")
                or frappe.db.get_value("Territory", {"is_group": 0}, "name")
                or "All Territories"
            ),
        })
        created = True
    customer.customer_name = doc.legal_name
    customer.tax_id = doc.vat_number or customer.tax_id
    if hasattr(customer, "av_trading_name"):
        customer.av_trading_name = doc.trading_name
    if hasattr(customer, "av_cro_number"):
        customer.av_cro_number = doc.cro_number
    if hasattr(customer, "av_po_required"):
        customer.av_po_required = doc.po_required
    if hasattr(customer, "av_payment_terms_requested"):
        customer.av_payment_terms_requested = doc.payment_terms_requested
    if hasattr(customer, "av_coi_insurer"):
        customer.av_coi_insurer = doc.coi_insurer
        customer.av_coi_policy_number = doc.coi_policy_number
        customer.av_coi_coverage_limit = doc.coi_coverage_limit
        customer.av_coi_expiry_date = doc.coi_expiry_date
        customer.av_coi_document = doc.coi_document
    credit_ok = int(credit_account_approved or 0)
    limit = approved_credit_limit if approved_credit_limit not in (None, "") else doc.approved_credit_limit
    if credit_ok or limit not in (None, ""):
        _credit_staff()
        customer.av_credit_account = 1 if credit_ok else customer.get("av_credit_account")
        if limit not in (None, ""):
            customer.av_credit_limit = float(limit)
            doc.approved_credit_limit = float(limit)
        doc.credit_account_approved = 1 if credit_ok else doc.credit_account_approved
    if created:
        customer.insert()
    else:
        customer.save()
    _ensure_contact(customer.name, doc.accounts_name, doc.accounts_email, doc.accounts_phone, "Accounts Payable")
    for row in doc.production_contacts or []:
        _ensure_contact(customer.name, row.contact_name, row.email, row.phone, row.production_role)
    _ensure_address(customer.name, f"{customer.name} Billing", "Billing", doc.as_dict(), "billing")
    _ensure_address(customer.name, f"{customer.name} Shipping", "Shipping", doc.as_dict(), "delivery")
    if hasattr(customer, "av_customer_intake"):
        customer.av_customer_intake = doc.name
        customer.save()
    doc.customer = customer.name
    doc.matched_customer = customer.name
    _close_reply(doc, "intake_token")
    doc.status = "Approved"
    doc.reviewed_by = frappe.session.user
    doc.reviewed_at = now_datetime()
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    return {"customer": customer.name, "intake": doc.name, "created": created}


@frappe.whitelist(methods=["POST"])
def reject_customer_intake(intake: str, reason: str = ""):
    from av_rental import api
    _staff()
    api._require_perm("Customer Intake", "write", intake)
    doc = frappe.get_doc("Customer Intake", intake, for_update=True)
    if doc.status == "Approved":
        frappe.throw("An approved intake cannot be rejected")
    _close_reply(doc, "intake_token")
    doc.status = "Rejected"
    doc.staff_notes = (reason or doc.staff_notes or "")[:2000]
    doc.reviewed_by = frappe.session.user
    doc.reviewed_at = now_datetime()
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    return doc.name


@frappe.whitelist(methods=["POST"])
def request_intake_info(intake: str, message: str):
    from av_rental import api
    _staff()
    api._require_perm("Customer Intake", "write", intake)
    text = (message or "").strip()
    if not text or len(text) > 2000:
        frappe.throw("Enter a request of up to 2000 characters")
    doc = frappe.get_doc("Customer Intake", intake, for_update=True)
    if doc.status not in ("Submitted", "Needs info", "Draft"):
        frappe.throw("Request more information on an open intake")
    token = _issue_reply(doc, "intake_token")
    doc.status = "Needs info"
    doc.needs_info_message = text
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    link = get_url(f"/customer_intake?token={token}")
    _send_mail(
        [doc.accounts_email],
        f"More information needed for {doc.name}",
        f"<p>{frappe.utils.escape_html(text)}</p><p><a href=\"{link}\">Update your company details</a></p>",
    )
    return {"name": doc.name, "link": link}


def _pdf_text(content: bytes) -> str:
    from io import BytesIO
    from pypdf import PdfReader
    pdf = PdfReader(BytesIO(content), strict=True)
    if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 10:
        raise IntakeError("Use an unencrypted text PDF of up to ten pages")
    pages = []
    for page in pdf.pages:
        text = page.extract_text() or ""
        if text.strip():
            pages.append(text)
    if not pages:
        raise IntakeError("PDF page has no readable text")
    return "\n".join(pages)


def _call_model(settings, source: str) -> str:
    from av_rental.customer_intake_rules import call_chat_completions
    key = settings.get_password("ai_api_key") if hasattr(settings, "get_password") else ""
    return call_chat_completions(settings.ai_base_url, settings.ai_model, source, key or "")


def _write_ai_log(settings, source_kind, prompt, response, outcome, intake=None, enquiry=None):
    redact = int(settings.ai_redact_logs or 0)
    prompt_text = redact_text(prompt) if redact else prompt
    response_text = redact_text(response) if redact else response
    host = urlparse(settings.ai_base_url or "").hostname or ""
    doc = frappe.get_doc({
        "doctype": "AI Intake Log",
        "requested_by": frappe.session.user,
        "model_name": settings.ai_model,
        "endpoint_host": host,
        "redacted": redact,
        "source_kind": source_kind,
        "prompt_excerpt": prompt_text[:4000],
        "response_excerpt": (response_text or "")[:4000],
        "customer_intake": intake,
        "job_enquiry": enquiry,
        "outcome": outcome,
    })
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.insert()
    return doc.name


@frappe.whitelist(methods=["POST"])
def extract_intake_with_ai(source_text: str = "", filename: str = "", content: str = "", file_url: str = ""):
    from av_rental import api
    _staff()
    api._require_perm("Customer Intake", "create")
    settings = _settings()
    if not int(settings.enable_ai_intake or 0):
        frappe.throw("AI-assisted intake is disabled on this site")
    source_kind = "Text"
    source = (source_text or "").strip()
    if file_url and not content:
        attached = frappe.get_doc("File", {"file_url": file_url})
        attached.check_permission("read")
        if attached.attached_to_doctype and attached.attached_to_name:
            api._require_perm(attached.attached_to_doctype, "read", attached.attached_to_name)
        filename = attached.file_name or filename or "upload.pdf"
        raw = attached.get_content()
        if isinstance(raw, str):
            raw = raw.encode()
        content = base64.b64encode(raw).decode()
    if content:
        source_kind = "PDF"
        raw = base64.b64decode(content, validate=True)
        meta = validate_upload(filename or "upload.pdf", raw, required=True)
        if meta["ext"] != ".pdf":
            frappe.throw("Upload a text PDF for extraction")
        try:
            source = _pdf_text(raw)
        except IntakeError as exc:
            frappe.throw(str(exc))
        except Exception:
            frappe.throw("Could not read that PDF")
    if not source or len(source) > MAX_AI_SOURCE:
        frappe.throw("Paste or upload up to 12000 characters of source text")
    try:
        raw_response = _call_model(settings, source)
        parsed = parse_ai_output(raw_response)
    except IntakeError as exc:
        _write_ai_log(settings, source_kind, source, str(exc), "Rejected")
        frappe.throw(str(exc))
    except Exception:
        _write_ai_log(settings, source_kind, source, "Model call failed", "Unavailable")
        frappe.throw("Check the AI endpoint and source text. No intake was saved.")
    intake_name = None
    enquiry_name = None
    intake_data = parsed.get("intake") or {}
    if intake_data:
        preview = {
            "legal_name": intake_data.get("legal_name") or "Draft company",
            "accounts_name": intake_data.get("accounts_name") or "Draft contact",
            "accounts_email": intake_data.get("accounts_email") or "draft@example.invalid",
            "billing_line1": intake_data.get("billing_line1") or "Draft address",
            "billing_city": intake_data.get("billing_city") or "Draft city",
            "billing_country": intake_data.get("billing_country") or "Ireland",
            "delivery_same_as_billing": 1,
            "gdpr_consent": 1,
            **intake_data,
        }
        cleaned = validate_intake_payload(preview, public=False)
        doc = frappe.get_doc({"doctype": "Customer Intake", "status": "Draft", "source": "AI draft"})
        _apply_intake_fields(doc, cleaned)
        doc.status = "Draft"
        doc.source = "AI draft"
        doc.retention_until = _retention_until(settings)
        doc.flags.rental_validation = VALIDATED_INSERT
        doc.insert()
        intake_name = doc.name
    enquiry_data = parsed.get("enquiry")
    if enquiry_data:
        enquiry = frappe.get_doc({
            "doctype": "Job Enquiry",
            "status": "Submitted",
            "enquiry_kind": enquiry_data.get("enquiry_kind") or "Rental",
            "company_name": enquiry_data.get("company_name") or intake_data.get("legal_name") or "Draft company",
            "contact_name": enquiry_data.get("contact_name") or intake_data.get("accounts_name") or "Draft contact",
            "contact_email": enquiry_data.get("contact_email") or intake_data.get("accounts_email") or "draft@example.invalid",
            "contact_phone": enquiry_data.get("contact_phone") or "",
            "starts_on": enquiry_data.get("starts_on") or nowdate(),
            "ends_on": enquiry_data.get("ends_on") or enquiry_data.get("starts_on") or nowdate(),
            "location": enquiry_data.get("location") or "",
            "crew_notes": enquiry_data.get("crew_notes") or "",
            "equipment_notes": enquiry_data.get("equipment_notes") or "",
            "notes": enquiry_data.get("notes") or "",
            "gdpr_consent": 1,
            "customer_intake": intake_name,
        })
        enquiry.flags.rental_validation = VALIDATED_INSERT
        enquiry.insert()
        enquiry_name = enquiry.name
    _write_ai_log(settings, source_kind, source, raw_response, "Draft", intake_name, enquiry_name)
    return {"intake": intake_name, "enquiry": enquiry_name, "preview": parsed}


@frappe.whitelist(methods=["POST"])
def confirm_ai_intake(intake: str):
    from av_rental import api
    _staff()
    api._require_perm("Customer Intake", "write", intake)
    doc = frappe.get_doc("Customer Intake", intake, for_update=True)
    if doc.source != "AI draft" or doc.status != "Draft":
        frappe.throw("Confirm an AI draft after reviewing the extracted fields")
    doc.status = "Submitted"
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    return doc.name


@frappe.whitelist(methods=["POST"])
def link_job_enquiry(enquiry: str, customer: str = "", create_hold=0, company: str = "", warehouse: str = ""):
    from av_rental import api
    _staff()
    api._require_perm("Job Enquiry", "write", enquiry)
    doc = frappe.get_doc("Job Enquiry", enquiry, for_update=True)
    if doc.customer_intake and not customer:
        intake = frappe.get_doc("Customer Intake", doc.customer_intake)
        customer = intake.customer or intake.matched_customer or ""
    if customer:
        api._require_perm("Customer", "read", customer)
        if frappe.db.get_value("Customer", customer, "disabled"):
            frappe.throw("Choose an active customer")
        doc.customer = customer
    if int(create_hold or 0):
        if not doc.customer:
            frappe.throw("Link a customer before creating a hold")
        if doc.rental_hold:
            return {"enquiry": doc.name, "rental_hold": doc.rental_hold, "existing": True}
        frappe.throw(
            "Create a 2nd Hold from a reviewed Rental Request, or open /rental_request. "
            "This enquiry keeps the dated brief and customer link."
        )
    if doc.customer or doc.customer_intake:
        _close_reply(doc, "enquiry_token")
        doc.status = "Linked"
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    return {
        "enquiry": doc.name,
        "customer": doc.customer,
        "rental_request": doc.rental_request,
        "rental_hold": doc.rental_hold,
        "rental_request_url": "/rental_request",
    }


@frappe.whitelist(methods=["POST"])
def request_enquiry_info(enquiry: str, message: str):
    from av_rental import api
    _staff()
    api._require_perm("Job Enquiry", "write", enquiry)
    text = (message or "").strip()
    if not text or len(text) > 2000:
        frappe.throw("Enter a request of up to 2000 characters")
    doc = frappe.get_doc("Job Enquiry", enquiry, for_update=True)
    if doc.status not in ("Submitted", "Needs info"):
        frappe.throw("Request more information on an open enquiry")
    doc.status = "Needs info"
    doc.needs_info_message = text
    token = _issue_reply(doc, "enquiry_token")
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    link = get_url(f"/job_enquiry?token={token}")
    _send_mail(
        [doc.contact_email],
        f"More information needed for {doc.name}",
        f"<p>{frappe.utils.escape_html(text)}</p><p><a href=\"{link}\">Update your enquiry</a></p>",
    )
    return {"name": doc.name, "link": link}


def remind_expiring_coi():
    """Daily reminder for customer COI records that hit a reminder window."""
    if not frappe.db.has_column("Customer", "av_coi_expiry_date"):
        return
    from av_rental.customer_intake_rules import coi_reminder_due
    today = nowdate()
    rows = frappe.get_all(
        "Customer",
        filters={"av_coi_expiry_date": ["is", "set"], "disabled": 0},
        fields=["name", "customer_name", "email_id", "av_coi_expiry_date"],
    )
    sent = 0
    for row in rows:
        window = coi_reminder_due(row.av_coi_expiry_date, today)
        if window is None:
            continue
        recipients = [row.email_id] if row.email_id else []
        subject = "Certificate of insurance expiry"
        if window < 0:
            body = f"<p>The certificate of insurance for {frappe.utils.escape_html(row.customer_name)} has expired.</p>"
        else:
            body = (
                f"<p>The certificate of insurance for {frappe.utils.escape_html(row.customer_name)} "
                f"expires in {window} day(s).</p>"
            )
        _send_mail(recipients, subject, body)
        sent += 1
    return sent
