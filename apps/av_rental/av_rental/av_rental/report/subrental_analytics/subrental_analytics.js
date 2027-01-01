frappe.query_reports["Subrental Analytics"] = {
	filters: [
		{fieldname:"company", fieldtype:"Link", options:"Company", label:__("Company"), default:frappe.defaults.get_user_default("Company")},
		{fieldname:"from_date", fieldtype:"Date", label:__("From"), default:frappe.datetime.add_days(frappe.datetime.get_today(), -29), reqd:1},
		{fieldname:"to_date", fieldtype:"Date", label:__("To"), default:frappe.datetime.get_today(), reqd:1},
		{fieldname:"supplier", fieldtype:"Link", options:"Supplier", label:__("Supplier")},
		{fieldname:"partner_rental_house", fieldtype:"Link", options:"Partner Rental House", label:__("Partner Rental House")},
		{fieldname:"item_code", fieldtype:"Link", options:"Item", label:__("Item")},
	],
};
