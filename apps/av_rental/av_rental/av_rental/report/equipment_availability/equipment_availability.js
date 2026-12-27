frappe.query_reports["Equipment Availability"] = {
	filters: [
		{ fieldname: "from_date", label: __("From"), fieldtype: "Datetime", reqd: 1 },
		{ fieldname: "to_date", label: __("To"), fieldtype: "Datetime", reqd: 1 },
		{ fieldname: "item_code", label: __("Item"), fieldtype: "Link", options: "Item" },
		{ fieldname: "warehouse", label: __("Warehouse"), fieldtype: "Link", options: "Warehouse" },
		{ fieldname: "include_drafts", label: __("Include Draft Projects"), fieldtype: "Check", default: 0 },
		{ fieldname: "shortages_only", label: __("Shortages Only"), fieldtype: "Check", default: 0 },
	],
};
