"""Customer-facing records are independent of signed terms and dispatch decisions."""
from av_rental import domain


def current_contact(project, email):
    return bool(email and project.get("project_status") in ("Draft", "Confirmed", "In Progress")
                and email == (project.get("primary_client_email") or "").strip().lower())


def pickup_window(row, project, gear_project, now):
    """A future appointment is visible, but only a current one can be checked at the dock."""
    if (not project or row.get("rental_project") != project or gear_project != project
            or row.get("status") != "Active" or row.get("show_on_portal") != 1
            or row.get("signed_at") or row.get("signed_by") or row.get("signature_svg")):
        return None
    start, end = (domain.parse_dt(row.get(key)) for key in ("pickup_window_start", "pickup_window_end"))
    if not start or not end or end <= start or now >= end:
        return None
    return {"start": str(start), "end": str(end), "current": start <= now}


def certificate_pdf(upload):
    if (not upload or upload["ext"] != ".pdf" or not upload["content"].startswith(b"%PDF-")
            or not upload["content"].rstrip().endswith(b"%%EOF")):
        raise domain.DomainError("Choose a complete PDF certificate.")
    return upload["content"]
