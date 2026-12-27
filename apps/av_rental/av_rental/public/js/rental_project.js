frappe.ui.form.on("Rental Project", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		const reports = __("Reports");
		frm.add_custom_button(__("Effective on hire"), () => {
			frappe.set_route("query-report", "Effective On Hire", {
				rental_project: frm.doc.name,
			});
		}, reports);
		frm.add_custom_button(__("Warehouse pull sheet"), () => {
			frappe.set_route("query-report", "Warehouse Pull Sheet", {
				rental_project: frm.doc.name,
			});
		}, reports);
		frm.add_custom_button(__("Fleet availability"), () => {
			frappe.set_route("query-report", "Equipment Availability", {
				from_date: frm.doc.planned_start,
				to_date: frm.doc.planned_end,
				warehouse: frm.doc.warehouse || "",
			});
		}, reports);
		frm.add_custom_button(__("Gear lists"), () => {
			frappe.set_route("List", "Gear List", { rental_project: frm.doc.name });
		}, reports);

		const commercial = __("Commercial");
		frm.add_custom_button(__("Refresh totals"), () => {
			frappe.call({
				method: "av_rental.api.refresh_logistics",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (!res.exc) {
						frappe.show_alert({ message: __("Weight, power, and hire totals updated"), indicator: "green" });
						frm.reload_doc();
					}
				},
			});
		}, commercial);
		frm.add_custom_button(__("Create Quotation"), () => {
			frappe.call({
				method: "av_rental.api.create_quotation_from_project",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (!res.exc && res.message && res.message.quotation) {
						frappe.show_alert({ message: __("Draft Quotation {0} created", [res.message.quotation]), indicator: "green" });
						frappe.set_route("Form", "Quotation", res.message.quotation);
					}
				},
			});
		}, commercial);
		frm.add_custom_button(__("Create Sales Invoice"), () => {
			frappe.call({
				method: "av_rental.api.create_sales_invoice_from_project",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (!res.exc && res.message && res.message.sales_invoice) {
						frappe.show_alert({ message: __("Draft Sales Invoice {0} created", [res.message.sales_invoice]), indicator: "green" });
						frappe.set_route("Form", "Sales Invoice", res.message.sales_invoice);
					}
				},
			});
		}, commercial);
	},
});
