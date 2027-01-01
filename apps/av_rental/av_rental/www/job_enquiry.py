import frappe

from av_rental.customer_intake import enquiry_form, public_form_context


def get_context(context):
    context.no_cache = 1
    context.embedded = frappe.form_dict.get("embed") == "1"
    context.form = public_form_context()
    context.token = frappe.form_dict.get("token") or ""
    context.record = enquiry_form(context.token) if context.token and context.form["enabled"] else {}
    return context
