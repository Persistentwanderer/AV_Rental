frappe.ui.form.on("Gear Maintenance Ticket", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		frm.add_custom_button(__("Repair Report"), () => {
			window.open("/printview?" + new URLSearchParams({doctype:frm.doctype, name:frm.doc.name,
				format:"Rental Repair Report"}), "_blank", "noopener");
		});
		if (frm.doc.severity === "Minor" && ["In Repair", "Awaiting Parts"].includes(frm.doc.status)
			&& !frm.doc.repair_clearance && (frappe.user.has_role("Rental Manager") || frappe.user.has_role("System Manager"))) {
			frm.add_custom_button(__("Clear for Use"), () => frappe.prompt([
				{fieldname:"reason", fieldtype:"Small Text", label:__("Clearance Reason"), reqd:1},
			], v => frappe.call("av_rental.operations.clear_repair", {ticket:frm.doc.name, ...v}).then(() => frm.reload_doc())));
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
