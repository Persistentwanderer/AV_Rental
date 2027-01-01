"""Authenticated customer pickup view with packed sizes and vehicle recommendation."""

from __future__ import annotations

import frappe

from av_rental import api as av_api


def get_context(context):
    context.no_cache = 1
    project = frappe.form_dict.get("project")
    token = frappe.form_dict.get("token")
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=" + frappe.utils.quote(
            frappe.request.full_path or "/online_pickup"
        )
        raise frappe.Redirect
    if not project and not token:
        context.error = "Missing project or pickup token."
        context.pickup = None
        return context
    try:
        context.pickup = av_api.get_online_pickup(rental_project=project, pickup_token=token)
        context.error = None
    except Exception as exc:
        context.pickup = None
        context.error = str(exc)
    return context
