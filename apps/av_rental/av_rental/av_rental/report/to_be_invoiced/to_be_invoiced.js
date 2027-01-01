frappe.query_reports["To Be Invoiced"] = {
	filters: [
		{ fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
		{ fieldname: "account_manager", label: __("Account Manager"), fieldtype: "Link", options: "User" },
		{ fieldname: "include_drafts", label: __("Include Draft Projects"), fieldtype: "Check", default: 0 },
	],
};
