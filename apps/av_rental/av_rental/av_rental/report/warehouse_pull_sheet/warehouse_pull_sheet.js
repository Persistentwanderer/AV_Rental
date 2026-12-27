frappe.query_reports["Warehouse Pull Sheet"] = {
	filters: [
		{ fieldname: "rental_project", label: __("Rental Project"), fieldtype: "Link", options: "Rental Project", reqd: 1 },
		{ fieldname: "gear_list", label: __("Gear List"), fieldtype: "Link", options: "Gear List" },
		{ fieldname: "outstanding_only", label: __("Outstanding to Pull Only"), fieldtype: "Check", default: 0 },
	],
};
