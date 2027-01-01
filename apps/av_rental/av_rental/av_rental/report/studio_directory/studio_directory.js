frappe.query_reports["Studio Directory"] = {
	filters: [
		{fieldname: "country", fieldtype: "Data", label: __("Country")},
		{fieldname: "city", fieldtype: "Data", label: __("City")},
		{fieldname: "studio_type", fieldtype: "Data", label: __("Studio Type")},
		{fieldname: "min_stage_sqm", fieldtype: "Float", label: __("Minimum Stage m2")},
		{
			fieldname: "directory_status",
			fieldtype: "Select",
			label: __("Directory Status"),
			options: "\nActive\nClosed\nMerged\nRebranded\nUnverified\nNot a studio",
			default: "Active",
		},
	],
};
