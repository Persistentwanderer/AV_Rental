frappe.query_reports["Projects by Type"] = {
	filters: [
		{fieldname:"company", fieldtype:"Link", options:"Company", label:__("Company"), default:frappe.defaults.get_user_default("Company")},
		{fieldname:"from_date", fieldtype:"Date", label:__("From"), default:frappe.datetime.add_days(frappe.datetime.get_today(), -29), reqd:1},
		{fieldname:"to_date", fieldtype:"Date", label:__("To"), default:frappe.datetime.get_today(), reqd:1},
		{fieldname:"project_type", fieldtype:"Link", options:"Rental Project Type", label:__("Rental Project Type")},
		{fieldname:"customer", fieldtype:"Link", options:"Customer", label:__("Customer")},
	],
};
