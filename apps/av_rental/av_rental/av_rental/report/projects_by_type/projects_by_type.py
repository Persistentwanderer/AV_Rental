from frappe import _

from av_rental import analytics, reporting


def execute(filters=None):
    filters = filters or {}
    company, currency, window = reporting.context(filters)
    rows = analytics.project_groups(reporting.projects(company, window, filters))
    columns = [
        dict(fieldname="project_type", label=_("Project Type"), fieldtype="Link", options="Rental Project Type", width=250),
        dict(fieldname="project_status", label=_("Status"), fieldtype="Data", width=175),
        dict(fieldname="projects", label=_("Projects"), fieldtype="Int", width=120),
    ]
    return columns, rows
