frappe.ui.form.on("Sub Hire RFQ", {
	setup(frm) {
		frm.set_query("gear_list", () => ({filters:{rental_project:frm.doc.rental_project}}));
		frm.set_query("supplier", "offers", () => ({filters:{disabled:0}}));
	},
	rental_project(frm) {
		frm.set_value("gear_list", null);
	},
	refresh(frm) {
		if (frm.doc.status === "Converted") {
			frm.disable_save();
			frm.set_intro(__("Open the requested orders to review logistics and confirmation."));
			for (const row of frm.doc.offers || []) {
				if (row.sub_hire_order) frm.add_custom_button(row.sub_hire_order,
					() => frappe.set_route("Form", "Sub Hire Order", row.sub_hire_order), __("Orders"));
			}
			return;
		}
		frm.set_intro(__("Enter daily rates in company currency. Save to compare costs using the three-day week."));
		if (frm.is_new() || frm.doc.remaining_qty || !frappe.model.can_create("Sub Hire Order")) return;
		frm.add_custom_button(__("Create requested orders"), () => {
			if (frm.is_dirty()) return frappe.msgprint(__("Save the offers first."));
			const modified = frm.doc.modified;
			frappe.confirm(__("Create one requested order per selected supplier? This locks the comparison."), () =>
				frappe.call({
					method:"av_rental.subhire_actions.create_orders",
					args:{rfq:frm.doc.name, modified}, freeze:true,
					callback:r => { if (r.message) frm.reload_doc(); },
				}));
		});
	},
});
