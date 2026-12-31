frappe.ui.form.on("Customer Intake", {
	refresh(frm) {
		if (frm.is_new()) return;
		if (["Submitted", "Needs info", "Draft"].includes(frm.doc.status)) {
			frm.add_custom_button(__("Approve Intake"), () => {
				frappe.prompt([
					{fieldname: "credit_account_approved", fieldtype: "Check", label: __("Credit Account Approved"), default: frm.doc.apply_for_credit},
					{fieldname: "approved_credit_limit", fieldtype: "Currency", label: __("Approved Credit Limit"), default: frm.doc.requested_credit_limit},
				], (values) => frappe.call({
					method: "av_rental.customer_intake.approve_customer_intake",
					args: {intake: frm.doc.name, ...values},
					freeze: true,
					callback: (r) => { if (r.message) { frappe.show_alert({message: __("Customer intake approved"), indicator: "green"}); frm.reload_doc(); } },
				}), __("Approve Intake"));
			});
			frm.add_custom_button(__("Request More Info"), () => {
				frappe.prompt([
					{fieldname: "message", fieldtype: "Small Text", label: __("Needs Info Message"), reqd: 1},
				], (values) => frappe.call({
					method: "av_rental.customer_intake.request_intake_info",
					args: {intake: frm.doc.name, message: values.message},
					freeze: true,
					callback: (r) => { if (r.message) { frappe.msgprint(__("The customer can update the same form") + ": " + r.message.link); frm.reload_doc(); } },
				}), __("Request More Info"));
			});
			frm.add_custom_button(__("Reject Intake"), () => {
				frappe.prompt([
					{fieldname: "reason", fieldtype: "Small Text", label: __("Staff Notes")},
				], (values) => frappe.call({
					method: "av_rental.customer_intake.reject_customer_intake",
					args: {intake: frm.doc.name, reason: values.reason || ""},
					freeze: true,
					callback: () => frm.reload_doc(),
				}), __("Reject Intake"));
			});
		}
		if (frm.doc.source === "AI draft" && frm.doc.status === "Draft") {
			frm.add_custom_button(__("Confirm AI Draft"), () => frappe.call({
				method: "av_rental.customer_intake.confirm_ai_intake",
				args: {intake: frm.doc.name},
				freeze: true,
				callback: () => frm.reload_doc(),
			}));
		}
		frm.add_custom_button(__("Extract With AI"), () => {
			frappe.prompt([
				{fieldname: "source_text", fieldtype: "Small Text", label: __("Paste enquiry or email")},
				{fieldname: "file_url", fieldtype: "Attach", label: __("PDF")},
			], (values) => frappe.call({
				method: "av_rental.customer_intake.extract_intake_with_ai",
				args: {source_text: values.source_text || "", file_url: values.file_url || ""},
				freeze: true,
				callback: (r) => {
					if (!r.message) return;
					if (r.message.intake) frappe.set_route("Form", "Customer Intake", r.message.intake);
					else frappe.msgprint(__("No intake draft was created"));
				},
			}), __("Extract With AI"));
		});
	},
});
