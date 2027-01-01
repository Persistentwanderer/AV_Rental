import frappe

from av_rental.operations import published_products


def get_context(context):
    context.no_cache = 1
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=" + frappe.utils.quote(frappe.request.full_path)
        raise frappe.Redirect
    context.embedded = frappe.form_dict.get("embed") == "1"
    context.products = published_products()
    context.currency = frappe.defaults.get_global_default("currency") or ""
    context.timezone = frappe.utils.get_system_timezone()
    return context
