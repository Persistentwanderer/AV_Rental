frappe.query_reports["Project Management by Person"] = {
	filters: [
		{
			fieldname: "assigned_user",
			label: __("Assigned Person"),
			fieldtype: "Link",
			options: "User",
			default: frappe.session.user,
		},
		{
			fieldname: "role_filter",
			label: __("Role Filter"),
			fieldtype: "Select",
			options: "All Roles\nSales / Account Manager\nWarehouse / Prep Lead\nWorkshop / Service Tech",
			default: "All Roles",
		},
		{
			fieldname: "project_status",
			label: __("Project Status"),
			fieldtype: "Select",
			options: "\nDraft\nConfirmed\nIn Progress\nClosed\nCancelled",
		},
		{ fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
	],
	onload(report) {
		report.page.add_inner_button(__("My Projects"), () => {
			report.set_filter_value("assigned_user", frappe.session.user);
			report.set_filter_value("role_filter", "All Roles");
			report.refresh();
		});
		report.page.add_inner_button(__("All Team Projects"), () => {
			report.set_filter_value("assigned_user", "");
			report.set_filter_value("role_filter", "All Roles");
			report.refresh();
		});
		report.page.add_inner_button(__("Open Workshop Tickets"), () => {
			const user = report.get_filter_value("assigned_user");
			const routeFilters = { status: ["!=", "Resolved"] };
			if (user) {
				routeFilters.assigned_technician = user;
			}
			frappe.set_route("List", "Gear Maintenance Ticket", routeFilters);
		});
	},
};
