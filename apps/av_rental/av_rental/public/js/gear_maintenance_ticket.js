frappe.ui.form.on("Gear Maintenance Ticket", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		if (frm.doc.status !== "Resolved") {
			frm.add_custom_button(__("Mark Resolved & Release Quarantine"), () => {
				frm.set_value("status", "Resolved");
				frm.set_value("quarantined", 0);
				frm.save();
			});
		}
		if (frm.doc.rental_project) {
			frm.add_custom_button(__("Open Rental Project"), () => {
				frappe.set_route("Form", "Rental Project", frm.doc.rental_project);
			});
		}
	},
});
