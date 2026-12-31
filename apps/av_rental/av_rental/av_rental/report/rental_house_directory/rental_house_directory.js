frappe.query_reports["Rental House Directory"] = {
	filters: [
		{
			fieldname: "country",
			fieldtype: "Select",
			label: __("Country"),
			options: "\nIreland\nNorthern Ireland\nUnited Kingdom",
		},
		{
			fieldname: "category",
			fieldtype: "Select",
			label: __("Category"),
			options: "\ncamera\nlenses\nlighting\ngrip\npower\nsound\nAV\nLED\nstaging\nrigging\nvehicles",
		},
		{
			fieldname: "operating_status",
			fieldtype: "Select",
			label: __("Operating Status"),
			options: "\nActive\nClosed\nMerged",
			default: "Active",
		},
		{
			fieldname: "record_kind",
			fieldtype: "Select",
			label: __("Record Kind"),
			options: "\nDirectory\nDemo",
			default: "Directory",
		},
	],
};
