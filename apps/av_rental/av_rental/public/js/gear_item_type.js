frappe.ui.form.on("Gear Item Type", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		frm.add_custom_button(__("View Matching Items"), () => {
			frappe.set_route("List", "Item", { av_gear_item_type: frm.doc.type_code });
		});
		frm.add_custom_button(__("View Product References"), () => {
			frappe.set_route("List", "Gear Product Reference", { item_type: frm.doc.type_code });
		});
		frm.add_custom_button(__("View Brand Templates"), () => {
			frappe.set_route("List", "Gear Brand Template");
		});
	},
});
