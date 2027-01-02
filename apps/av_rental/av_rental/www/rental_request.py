import frappe

from av_rental.operations import guest_catalogue, published_products


def get_context(context):
    context.no_cache = 1
    context.embedded = frappe.form_dict.get("embed") == "1"
    context.browsing = not frappe.session.user or frappe.session.user == "Guest"
    if context.browsing:
        target = "/rental_request" + ("?embed=1" if context.embedded else "")
        context.login_url = "/login?redirect-to=" + frappe.utils.quote(target)
        context.products = guest_catalogue()
        if context.products is None:
            frappe.local.flags.redirect_location = context.login_url
            raise frappe.Redirect
    else:
        context.products = published_products()
    context.currency = frappe.defaults.get_global_default("currency") or ""
    context.timezone = frappe.utils.get_system_timezone()
    return context
