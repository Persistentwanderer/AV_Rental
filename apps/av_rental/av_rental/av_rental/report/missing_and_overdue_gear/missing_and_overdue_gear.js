frappe.query_reports["Missing and Overdue Gear"] = {
	filters: [
		{ fieldname: "issue_type", label: __("Issue Type"), fieldtype: "Select", options: "\nMissing\nOverdue" },
		{ fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
		{ fieldname: "rental_project", label: __("Rental Project"), fieldtype: "Link", options: "Rental Project" },
		{ fieldname: "client_po_number", label: __("Client PO / Ref"), fieldtype: "Data" },
		{ fieldname: "account_manager", label: __("Sales / Account Mgr"), fieldtype: "Link", options: "User" },
		{ fieldname: "warehouse_lead", label: __("Warehouse Lead"), fieldtype: "Link", options: "User" },
		{
			fieldname: "category",
			label: __("Department / Category"),
			fieldtype: "Select",
			options: "\nCamera Bodies\nCinema Lenses\nCamera Rigging & Cages\nViewfinders & Eyepieces\nCamera Support & Movement\nCamera Control & FIZ\nMatte Boxes & Filtration\nCamera Media & Power\nDIT, Timecode & Comms\nDrones & Aerial Systems\nVideo & Monitoring\nLighting\nLighting Control & Modifiers\nGrip & Support\nPower & Distribution\nAudio\nAtmospherics & FX\nCatering & Craft Services\nLocation & Production Support\nConsumables",
		},
		{ fieldname: "only_missing", label: __("Missing Units Only"), fieldtype: "Check", default: 0 },
	],
	onload(report) {
		report.page.add_inner_button(__("Missing Only"), () => {
			report.set_filter_value("issue_type", "Missing");
			report.set_filter_value("only_missing", 1);
			report.refresh();
		});
		report.page.add_inner_button(__("Overdue Only"), () => {
			report.set_filter_value("issue_type", "Overdue");
			report.set_filter_value("only_missing", 0);
			report.refresh();
		});
		report.page.add_inner_button(__("My Assigned Projects"), () => {
			report.set_filter_value("account_manager", frappe.session.user);
			report.refresh();
		});
		report.page.add_inner_button(__("Show All"), () => {
			report.set_filter_value("issue_type", "");
			report.set_filter_value("only_missing", 0);
			report.set_filter_value("account_manager", "");
			report.set_filter_value("warehouse_lead", "");
			report.refresh();
		});
		report.page.add_inner_button(__("Quick Mark Found"), () => {
			frappe.prompt(
				[
					{ fieldname: "rental_line", label: __("Rental Line"), fieldtype: "Link", options: "Rental Line", reqd: 1 },
					{ fieldname: "qty", label: __("Qty Found"), fieldtype: "Float", default: 1, reqd: 1 },
					{ fieldname: "serial_numbers", label: __("Serial Nos (optional)"), fieldtype: "Small Text" },
					{ fieldname: "reason", label: __("Recovery Notes"), fieldtype: "Small Text", reqd: 1 },
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.record_found",
						args: {
							lines: [{ rental_line: values.rental_line, qty: values.qty }],
							serial_numbers: values.serial_numbers || "",
							reason: values.reason,
						},
						freeze: true,
						callback(res) {
							if (!res.exc) {
								frappe.show_alert({ message: __("Recorded Found event"), indicator: "green" });
								report.refresh();
							}
						},
					});
				},
				__("Mark Missing Gear as Found"),
				__("Record Found")
			);
		});
	},
};
