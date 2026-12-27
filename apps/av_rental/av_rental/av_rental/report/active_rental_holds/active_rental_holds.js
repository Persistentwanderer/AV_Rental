frappe.query_reports["Active Rental Holds"] = {
	filters: [
		{
			fieldname: "status",
			label: __("Status"),
			fieldtype: "Select",
			options: "\nActive\nChallenged\nConverted\nReleased\nExpired",
		},
		{
			fieldname: "hold_priority",
			label: __("Priority"),
			fieldtype: "Select",
			options: "\n1st Hold\n2nd Hold",
		},
		{
			fieldname: "customer",
			label: __("Customer"),
			fieldtype: "Link",
			options: "Customer",
		},
		{
			fieldname: "warehouse",
			label: __("Warehouse"),
			fieldtype: "Link",
			options: "Warehouse",
		},
	],
};
