frappe.ui.form.on("Rental Line", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		const group = __("Hire");
		frm.add_custom_button(__("Issue"), () => qty_action(frm, __("Issue"), "av_rental.api.issue_lines", false), group);
		frm.add_custom_button(
			__("Partial return"),
			() => qty_action(frm, __("Partial return"), "av_rental.api.partial_return", false),
			group
		);
		frm.add_custom_button(
			__("Record damage"),
			() => qty_action(frm, __("Record damage"), "av_rental.api.record_damage", true),
			group
		);
		frm.add_custom_button(
			__("Record missing"),
			() => qty_action(frm, __("Record missing"), "av_rental.api.record_missing", false),
			group
		);
		frm.add_custom_button(
			__("Record found"),
			() => qty_action(frm, __("Record found"), "av_rental.api.record_found", false),
			group
		);
		frm.add_custom_button(__("Extend"), () => extend_action(frm), group);
		frm.add_custom_button(__("Find Substitutes (Same Type)"), () => find_substitutes(frm), group);
	},
});

function find_substitutes(frm) {
	frappe.call({
		method: "av_rental.api.find_substitutes_for_line",
		args: { rental_line: frm.doc.name },
		freeze: true,
		callback(res) {
			if (res.exc || !res.message) {
				return;
			}
			const rows = res.message.substitutes || [];
			if (!rows.length) {
				frappe.msgprint(
					__("No substitute items found with Gear Item Type {0}.", [res.message.gear_item_type])
				);
				return;
			}
			const body = rows
				.map(
					(r) =>
						`<tr><td>${frappe.utils.escape_html(r.item_code)}</td>` +
						`<td>${frappe.utils.escape_html(r.item_name || "")}</td>` +
						`<td>${frappe.utils.escape_html(r.brand || "")}</td>` +
						`<td>${r.daily_rate}</td>` +
						`<td><b>${r.available_qty}</b> / ${r.owned_qty}</td></tr>`
				)
				.join("");
			frappe.msgprint({
				title: __("Substitutes for {0}", [res.message.gear_item_type]),
				message:
					`<table class="table table-bordered table-condensed">` +
					`<thead><tr><th>${__("Item")}</th><th>${__("Name")}</th><th>${__("Brand")}</th><th>${__("Rate")}</th><th>${__("Avail / Owned")}</th></tr></thead>` +
					`<tbody>${body}</tbody></table>`,
				wide: true,
			});
		},
	});
}

function qty_action(frm, title, method, is_damage) {
	const fields = [
		{ fieldname: "qty", fieldtype: "Float", label: __("Qty"), reqd: 1 },
		{ fieldname: "serial_numbers", fieldtype: "Small Text", label: __("Serial Nos (optional)") },
		{ fieldname: "seal_number", fieldtype: "Data", label: __("Tamper Seal Number") },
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
				reason: values.reason,
				serial_numbers: values.serial_numbers || "",
				lines: [{ rental_line: frm.doc.name, qty: values.qty, seal_number: values.seal_number }],
			};
			if (is_damage) {
				args.create_maintenance_ticket = values.create_maintenance_ticket ? 1 : 0;
				args.severity = values.severity;
				args.repair_cost = values.repair_cost || 0;
				args.billable_to_customer = values.billable_to_customer ? 1 : 0;
			}
			line_call(frm, method, args);
		},
		title,
		__("Confirm")
	);
}

function extend_action(frm) {
	frappe.prompt(
		[
			{ fieldname: "qty", fieldtype: "Float", label: __("Qty"), reqd: 1 },
			{ fieldname: "extended_until", fieldtype: "Datetime", label: __("Extended until"), reqd: 1 },
			{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 },
		],
		(values) => {
			line_call(frm, "av_rental.api.extend_lines", {
				reason: values.reason,
				extended_until: values.extended_until,
				lines: [{ rental_line: frm.doc.name, qty: values.qty }],
			});
		},
		__("Extend line"),
		__("Extend")
	);
}

function line_call(frm, method, args) {
	frappe.call({
		method,
		args,
		freeze: true,
		callback(response) {
			if (!response.exc) {
				frappe.show_alert({ message: __("Hire event recorded"), indicator: "green" });
				frm.reload_doc();
			}
		},
	});
}
