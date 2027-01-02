frappe.ui.form.on("Rental Insurance Submission", {
	refresh(frm) {
		frm.disable_save();
		if (frm.is_new() || frm.doc.status !== "Pending") return;
		frm.set_intro(__("Review the private PDF and record verified policy details on the project separately."));
		for (const [decision, label] of [
			["Reviewed", __("Mark reviewed")],
			["Replacement Requested", __("Request replacement")],
		]) {
			frm.add_custom_button(label, () => frappe.confirm(
				__("Record this decision? The customer will see the updated status on the quote page."),
				() => frappe.call({
					method:"av_rental.portal.review_insurance",
					args:{submission:frm.doc.name, decision}, freeze:true,
					callback:() => frm.reload_doc(),
				})
			));
		}
	},
});
