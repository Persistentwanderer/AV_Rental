frappe.query_reports["Lost Gear"] = {
	filters: [
		{fieldname:"rental_project", label:__("Rental Project"), fieldtype:"Link", options:"Rental Project", reqd:1},
	],
	formatter(value, row, column, data, default_formatter) {
		const formatted = default_formatter(value, row, column, data);
		if (!data || !data.missing_qty || column.fieldname !== "status" || !frappe.model.can_create("Rental Event"))
			return formatted;
		return `<button class="btn btn-xs btn-default av-recover" data-line="${frappe.utils.escape_html(data.rental_line)}">${__("Record Found")}</button>`;
	},
	onload(report) {
		$(report.page.wrapper).off("click.avLost").on("click.avLost", ".av-recover", function () {
			const line = this.dataset.line;
			frappe.prompt([
				{fieldname:"qty", fieldtype:"Float", label:__("Qty Found"), default:1, reqd:1},
				{fieldname:"serial_numbers", fieldtype:"Small Text", label:__("Serial Nos")},
				{fieldname:"reason", fieldtype:"Small Text", label:__("Recovery Notes"), reqd:1},
			], v => frappe.call({
				method:"av_rental.api.record_found", freeze:true,
				args:{lines:[{rental_line:line, qty:v.qty}], reason:v.reason, serial_numbers:v.serial_numbers || ""},
				callback:() => report.refresh(),
			}), __("Record Found") + " · " + frappe.utils.escape_html(line));
		});
		if (frappe.model.can_create("Sales Invoice") && frappe.model.can_write("Rental Project")) {
			report.page.add_inner_button(__("Draft Project Invoice"), () => {
				const rental_project = report.get_filter_value("rental_project");
				if (!rental_project) return;
				frappe.confirm(__("Draft the full project invoice including all unrecovered gear?"), () =>
					frappe.call({method:"av_rental.api.create_sales_invoice_from_project", args:{rental_project},
						freeze:true, callback:r => {
							if (r.message) frappe.set_route("Form", "Sales Invoice", r.message.sales_invoice);
						}}));
			});
		}
	},
};
