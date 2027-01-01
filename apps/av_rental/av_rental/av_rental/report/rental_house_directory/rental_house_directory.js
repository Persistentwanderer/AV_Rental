frappe.query_reports["Rental House Directory"] = {
	filters: [
		{fieldname: "country", fieldtype: "Data", label: __("Country")},
		{fieldname: "city", fieldtype: "Data", label: __("City")},
		{fieldname: "category", fieldtype: "Data", label: __("Category")},
		{fieldname: "brand", fieldtype: "Data", label: __("Brand")},
		{
			fieldname: "directory_status",
			fieldtype: "Select",
			label: __("Directory Status"),
			options: "\nActive\nClosed\nMerged\nRebranded\nUnverified\nNot a rental house\nDemo",
			default: "Active",
		},
	],
};
