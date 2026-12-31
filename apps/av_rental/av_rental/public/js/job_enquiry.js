frappe.ui.form.on("Job Enquiry", {
	refresh(frm) {
		if (frm.is_new() || frm.doc.status === "Rejected") return;
		frm.add_custom_button(__("Link Customer"), () => {
			frappe.prompt([
				{fieldname: "customer", fieldtype: "Link", options: "Customer", label: __("Customer"), default: frm.doc.customer},
			], (values) => frappe.call({
				method: "av_rental.customer_intake.link_job_enquiry",
				args: {enquiry: frm.doc.name, customer: values.customer || ""},
				freeze: true,
				callback: (r) => {
					if (!r.message) return;
					frappe.msgprint(__("Open the signed-in rental request form to continue the quote"));
					frm.reload_doc();
				},
			}), __("Link Customer"));
		});
		frm.add_custom_button(__("Request More Info"), () => {
			frappe.prompt([
				{fieldname: "message", fieldtype: "Small Text", label: __("Needs Info Message"), reqd: 1},
			], (values) => frappe.call({
				method: "av_rental.customer_intake.request_enquiry_info",
				args: {enquiry: frm.doc.name, message: values.message},
				freeze: true,
				callback: (r) => { if (r.message) { frappe.msgprint(r.message.link); frm.reload_doc(); } },
			}), __("Request More Info"));
		});
	},
});
