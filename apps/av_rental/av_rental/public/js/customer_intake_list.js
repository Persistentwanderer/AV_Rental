frappe.listview_settings["Customer Intake"] = {
	onload(listview) {
		listview.page.add_inner_button(__("Extract With AI"), () => {
			frappe.prompt([
				{fieldname: "source_text", fieldtype: "Small Text", label: __("Paste enquiry or email")},
				{fieldname: "file_url", fieldtype: "Attach", label: __("PDF")},
			], (values) => frappe.call({
				method: "av_rental.customer_intake.extract_intake_with_ai",
				args: {source_text: values.source_text || "", file_url: values.file_url || ""},
				freeze: true,
				callback: (r) => {
					if (r.message && r.message.intake) frappe.set_route("Form", "Customer Intake", r.message.intake);
				},
			}), __("Extract With AI"));
		});
	},
};
