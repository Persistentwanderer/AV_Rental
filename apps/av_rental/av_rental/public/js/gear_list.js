frappe.ui.form.on("Gear List", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		const group = __("Hire");
		frm.add_custom_button(
			__("Issue outstanding"),
			() => {
				ask_reason(__("Issue gear list"), __("Dispatch outstanding gear on this list and its children"), (reason) => {
					hire_call(frm, "av_rental.api.issue_gear_list", {
						gear_list: frm.doc.name,
						reason,
					});
				});
			},
			group
		);
		frm.add_custom_button(
			__("Return remaining"),
			() => {
				ask_reason(__("Return gear list"), __("Check in remaining returnable gear on this list and its children"), (reason) => {
					hire_call(frm, "av_rental.api.return_gear_list", {
						gear_list: frm.doc.name,
						reason,
					});
				});
			},
			group
		);
		frm.add_custom_button(
			__("Partial return"),
			() => line_qty_dialog(frm, __("Partial return"), "av_rental.api.partial_return", false),
			group
		);
		frm.add_custom_button(
			__("Record damage"),
			() => line_qty_dialog(frm, __("Record damage"), "av_rental.api.record_damage", true),
			group
		);
		frm.add_custom_button(
			__("Record missing"),
			() => line_qty_dialog(frm, __("Record missing"), "av_rental.api.record_missing", false),
			group
		);
		frm.add_custom_button(
			__("Record found"),
			() => line_qty_dialog(frm, __("Record found"), "av_rental.api.record_found", false),
			group
		);
		frm.add_custom_button(
			__("Extend list"),
			() => {
				frappe.prompt(
					[
						{
							fieldname: "extended_until",
							fieldtype: "Datetime",
							label: __("Extended until"),
							reqd: 1,
						},
						{
							fieldname: "reason",
							fieldtype: "Small Text",
							label: __("Reason"),
							reqd: 1,
						},
					],
					(values) => {
						hire_call(frm, "av_rental.api.extend_gear_list", {
							gear_list: frm.doc.name,
							extended_until: values.extended_until,
							reason: values.reason,
						});
					},
					__("Extend gear list"),
					__("Extend")
				);
			},
			group
		);

		const warehouse = __("Warehouse");
		frm.add_custom_button(
			__("Add Gear Kit"),
			() => {
				frappe.prompt(
					[
						{ fieldname: "gear_kit", fieldtype: "Link", options: "Gear Kit", label: __("Gear Kit"), reqd: 1 },
						{ fieldname: "multiplier", fieldtype: "Float", label: __("Kit Qty"), default: 1, reqd: 1 },
						{ fieldname: "include_optional", fieldtype: "Check", label: __("Include optional items"), default: 0 },
					],
					(values) => {
						hire_call(frm, "av_rental.api.add_kit_to_gear_list", {
							gear_list: frm.doc.name,
							gear_kit: values.gear_kit,
							multiplier: values.multiplier,
							include_optional: values.include_optional,
						});
					},
					__("Add Gear Kit"),
					__("Add")
				);
			},
			warehouse
		);
		frm.add_custom_button(
			__("Pull sheet"),
			() => {
				frappe.set_route("query-report", "Warehouse Pull Sheet", {
					rental_project: frm.doc.rental_project,
					gear_list: frm.doc.name,
				});
			},
			warehouse
		);
		frm.add_custom_button(
			__("Create Stock Transfer"),
			() => {
				frappe.prompt(
					[
						{ fieldname: "target_warehouse", fieldtype: "Link", options: "Warehouse", label: __("Target Warehouse"), reqd: 1 },
					],
					(values) => {
						frappe.call({
							method: "av_rental.api.create_stock_transfer_for_gear_list",
							args: { gear_list: frm.doc.name, target_warehouse: values.target_warehouse },
							freeze: true,
							callback(res) {
								if (!res.exc && res.message && res.message.stock_entry) {
									frappe.set_route("Form", "Stock Entry", res.message.stock_entry);
								}
							},
						});
					},
					__("Create Material Transfer"),
					__("Create")
				);
			},
			warehouse
		);
	},
});

function ask_reason(title, seed, done) {
	frappe.prompt(
		[
			{
				fieldname: "reason",
				fieldtype: "Small Text",
				label: __("Reason"),
				reqd: 1,
				default: seed,
			},
		],
		(values) => done(values.reason),
		title,
		__("Confirm")
	);
}

function line_qty_dialog(frm, title, method, is_damage) {
	const fields = [
		{
			fieldname: "rental_line",
			fieldtype: "Link",
			options: "Rental Line",
			label: __("Rental Line"),
			reqd: 1,
			get_query() {
				return {
					query: "av_rental.api.rental_line_link_query",
					filters: { gear_list: frm.doc.name },
				};
			},
		},
		{ fieldname: "qty", fieldtype: "Float", label: __("Qty"), reqd: 1 },
		{ fieldname: "serial_numbers", fieldtype: "Small Text", label: __("Serial Nos (optional)") },
		{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 },
	];
	if (is_damage) {
		fields.push(
			{ fieldname: "create_maintenance_ticket", fieldtype: "Check", label: __("Open quarantine maintenance ticket"), default: 1 },
			{ fieldname: "severity", fieldtype: "Select", options: "Minor\nMajor\nCritical", label: __("Severity"), default: "Major" },
			{ fieldname: "repair_cost", fieldtype: "Currency", label: __("Estimated Repair Cost"), default: 0 },
			{ fieldname: "billable_to_customer", fieldtype: "Check", label: __("Billable to customer"), default: 0 }
		);
	}
	frappe.prompt(
		fields,
		(values) => {
			const args = {
				gear_list: frm.doc.name,
				reason: values.reason,
				serial_numbers: values.serial_numbers || "",
				lines: [{ rental_line: values.rental_line, qty: values.qty }],
			};
			if (is_damage) {
				args.create_maintenance_ticket = values.create_maintenance_ticket ? 1 : 0;
				args.severity = values.severity;
				args.repair_cost = values.repair_cost || 0;
				args.billable_to_customer = values.billable_to_customer ? 1 : 0;
			}
			hire_call(frm, method, args);
		},
		title,
		__("Confirm")
	);
}

function hire_call(frm, method, args) {
	frappe.call({
		method,
		args,
		freeze: true,
		callback(response) {
			if (!response.exc) {
				frappe.show_alert({ message: __("Action completed"), indicator: "green" });
				frm.reload_doc();
			}
		},
	});
}
