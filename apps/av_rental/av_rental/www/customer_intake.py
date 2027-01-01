import frappe

from av_rental.customer_intake import get_intake_form, public_form_context


def get_context(context):
    context.no_cache = 1
    context.embedded = frappe.form_dict.get("embed") == "1"
    context.form = public_form_context()
    context.token = frappe.form_dict.get("token") or ""
    context.record = None
    context.error = None
    if context.token:
        try:
            context.record = get_intake_form(context.token)
        except Exception as exc:
            context.error = str(exc)
    return context
