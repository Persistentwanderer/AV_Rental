frappe.query_reports["Repair History"] = {
	filters: [
		{fieldname:"item_code", fieldtype:"Link", options:"Item", label:__("Item")},
		{fieldname:"warehouse", fieldtype:"Link", options:"Warehouse", label:__("Warehouse")},
		{fieldname:"status", fieldtype:"Select", options:["", "Open", "In Repair", "Awaiting Parts", "Resolved", "Written Off"], label:__("Status")},
		{fieldname:"group_by_item", fieldtype:"Check", label:__("Group by Item")},
	],
};
