frappe.listview_settings["Rental Project"] = {
	onload(list) {
		list.page.add_inner_button(__("Project Timeline"), () => frappe.set_route("project-timeline"));
	},
};
