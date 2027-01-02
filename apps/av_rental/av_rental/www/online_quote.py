"""Authenticated customer portal view for online quote review & digital signing."""

from __future__ import annotations

import frappe

from av_rental import api as av_api


def get_context(context):
    context.no_cache = 1
    context.services = {}
    project = frappe.form_dict.get("project")
    token = frappe.form_dict.get("token")
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=" + frappe.utils.quote(
            frappe.request.full_path or "/online_quote"
        )
        raise frappe.Redirect
    if not project and not token:
        context.error = "Missing project or quote token."
        context.quote = None
        return context
    try:
        context.quote = av_api.get_online_quote(rental_project=project, quote_token=token)
        if token:
            from av_rental.portal import quote_services
            context.services = quote_services(context.quote["project"], token)
            context.timezone = frappe.utils.get_system_timezone()
        context.quote_token = token
        context.error = None
    except Exception as exc:
        context.quote = None
        context.error = str(exc)
    return context
