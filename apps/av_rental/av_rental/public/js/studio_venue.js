frappe.ui.form.on("Studio Venue", {
	refresh(frm) {
		if (frm.doc.delivery_address) {
			frm.dashboard.set_headline(__("Delivery address is ready for a job or route."));
		}
	},
});
