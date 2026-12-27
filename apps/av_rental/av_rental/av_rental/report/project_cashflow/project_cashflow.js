frappe.query_reports["Project Cashflow"] = {
	filters: [
		{ fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
		{ fieldname: "account_manager", label: __("Sales / Account Mgr"), fieldtype: "Link", options: "User" },
		{
			fieldname: "project_status",
			label: __("Project Status"),
			fieldtype: "Select",
			options: "\nDraft\nConfirmed\nIn Progress\nClosed\nCancelled",
		},
		{ fieldname: "from_date", label: __("Planned Start From"), fieldtype: "Datetime" },
		{ fieldname: "to_date", label: __("Planned End To"), fieldtype: "Datetime" },
	],
	onload(report) {
		report.page.add_inner_button(__("My Cashflows"), () => {
			report.set_filter_value("account_manager", frappe.session.user);
			report.refresh();
		});
		report.page.add_inner_button(__("All Projects"), () => {
			report.set_filter_value("account_manager", "");
			report.set_filter_value("project_status", "");
			report.refresh();
		});
	},
};
