import frappe

from av_rental.customer_intake import public_form_context


def get_context(context):
    context.no_cache = 1
    context.embedded = frappe.form_dict.get("embed") == "1"
    context.form = public_form_context()
    context.token = frappe.form_dict.get("token") or ""
    return context
