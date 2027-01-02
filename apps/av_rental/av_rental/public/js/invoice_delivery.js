frappe.ui.form.on("Sales Invoice", {
	refresh(frm) {
		if (frm.is_new() || frm.doc.docstatus === 2 ||
			!["System Manager","Accounts Manager","Accounts User"].some(r => frappe.user.has_role(r))) return;
		if (!frm.doc.av_exclude_accounting_export && frappe.model.can_print("Sales Invoice")) {
			frm.add_custom_button(__("Electronic Invoice Validation"), () => {
				if (frm.is_dirty()) return frappe.msgprint(__("Save the invoice before validation."));
				frappe.set_route("print", "Sales Invoice", frm.doc.name);
			});
		}
		if (frm.doc.docstatus !== 1) return;
		if (!frm.doc.av_exclude_accounting_export && frappe.model.can_export("Sales Invoice")) {
			frm.add_custom_button(__("Accounting Export"), () => frappe.prompt([
				{fieldname:"target", fieldtype:"Select", label:__("Format"), reqd:1, options:[
					{value:"quickbooks",label:"QuickBooks CSV"}, {value:"xero",label:"Xero US CSV"},
					{value:"sage",label:__("Sage 50 review CSV")}, {value:"accountsiq",label:__("AccountsIQ review CSV")},
					{value:"exact",label:"Exact Online JSON"}, {value:"xrechnung",label:"XRechnung UBL XML"},
				]},
				{fieldname:"buyer_reference", fieldtype:"Data", label:__("Buyer Reference"), depends_on:"eval:doc.target==='xrechnung'"},
				{fieldname:"service_date", fieldtype:"Date", label:__("Service Date"), depends_on:"eval:doc.target==='xrechnung'"},
			], async values => {
				const {message} = await frappe.call("av_rental.desk_tools.invoice_export", {invoice:frm.doc.name,...values});
				if (!message) return;
				const link = document.createElement("a");
				const format = {xrechnung:"xml", exact:"json"}[values.target] || "csv";
				const review = ["sage", "accountsiq"].includes(values.target);
				link.download = frm.doc.name + "-" + values.target + (review ? "-review." : ".") + format;
				link.href = URL.createObjectURL(new Blob([message], {type:"application/octet-stream"}));
				link.click();
				setTimeout(() => URL.revokeObjectURL(link.href), 5000);
				if (review) frappe.msgprint(__("Review ledger rows and VAT before import. Each row represents one income account."));
				if (format === "xml") frappe.msgprint(__("Validate this XML with KoSIT before sending."));
			}, __("Accounting Export")));
		}
		frm.add_custom_button(__("Delivery History"), async () => {
			const invoice = frm.doc.name;
			const result = await frappe.call("av_rental.desk_tools.delivery_history", {invoice});
			const d = new frappe.ui.Dialog({
				title:__("Delivery History"),
				fields:[
					{fieldname:"history", fieldtype:"HTML"},
					{fieldname:"platform", label:__("Platform"), fieldtype:"Data", reqd:1},
					{fieldname:"reference", label:__("Delivery Reference"), fieldtype:"Data", reqd:1},
					{fieldname:"status", label:__("Delivery Status"), fieldtype:"Select", options:"\nQueued\nSent\nDelivered\nAccepted\nRejected\nFailed", reqd:1},
					{fieldname:"evidence", label:__("Delivery Evidence"), fieldtype:"Small Text", reqd:1},
				],
				primary_action_label:__("Record Status"),
				primary_action(values) {
					frappe.call({method:"av_rental.desk_tools.record_delivery", args:{invoice,...values},
						freeze:true, callback:r => { if (r.message) d.hide(); }});
				},
			});
			for (const row of result.message || []) {
				$("<p>").text([row.creation, row.platform, row.reference, row.status, row.owner, row.evidence].join(" · "))
					.appendTo(d.fields_dict.history.$wrapper);
			}
			d.show();
		});
	},
});
