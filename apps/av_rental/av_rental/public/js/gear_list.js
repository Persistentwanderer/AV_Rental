frappe.ui.form.on("Gear List", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		if (frm.doc.max_payload_kg > 0 && frm.doc.total_weight_kg > frm.doc.max_payload_kg) {
			frm.dashboard.set_headline_alert(
				`<b>${__("Overweight Warning")}:</b> ${frm.doc.total_weight_kg} kg exceeds max payload ${frm.doc.max_payload_kg} kg`,
				"red"
			);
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
			__("Scan Checkout / Check-In"),
			() => open_scanner_dialog(frm),
			warehouse
		).addClass("btn-primary");
		frm.add_custom_button(
			__("Print Barcode Labels"),
			() => print_barcode_labels("Gear List", frm.doc.name),
			warehouse
		);
		frm.add_custom_button(
			__("Record Handoff Sign-Off"),
			() => {
				frappe.prompt(
					[
						{ fieldname: "signed_by", fieldtype: "Data", label: __("Signed By (Driver / Client / Tech)"), default: frm.doc.handoff_signed_by || "", reqd: 1 },
						{ fieldname: "notes", fieldtype: "Small Text", label: __("Condition / Handoff Notes") },
					],
					(values) => {
						hire_call(frm, "av_rental.api.record_handoff_signoff", {
							gear_list: frm.doc.name,
							signed_by: values.signed_by,
							notes: values.notes || "",
						});
					},
					__("Record Handoff Sign-Off"),
					__("Sign Off")
				);
			},
			warehouse
		);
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
			__("Smart Suggestions"),
			() => {
				frappe.call({
					method: "av_rental.api.get_smart_suggestions",
					args: { gear_list: frm.doc.name },
					freeze: true,
					callback(res) {
						if (res.exc || !res.message) return;
						const list = res.message.suggestions || [];
						if (!list.length) {
							frappe.msgprint(__("All companion items are already covered on this gear list."));
							return;
						}
						const esc = frappe.utils.escape_html;
						const rows = list.map((s) => `<tr><td>${esc(s.companion_item_name || s.companion_type)}</td><td>${esc(s.companion_type)}</td><td>${s.suggested_qty}</td><td>${s.is_required ? __("Required") : __("Optional")}</td></tr>`).join("");
						frappe.confirm(
							`<table class="table table-bordered table-condensed"><thead><tr><th>${__("Suggestion")}</th><th>${__("Type")}</th><th>${__("Qty")}</th><th>${__("Priority")}</th></tr></thead><tbody>${rows}</tbody></table><p>${__("Add all suggested companion items?")}</p>`,
							() => {
								hire_call(frm, "av_rental.api.apply_smart_suggestions", {
									gear_list: frm.doc.name,
									suggestions: list,
								});
							}
						);
					},
				});
			},
			warehouse
		);
		frm.add_custom_button(
			__("Add Extra Gear (Warehouse)"),
			() => {
				frappe.prompt(
					[
						{ fieldname: "item_code", fieldtype: "Link", options: "Item", label: __("Catalog Item (optional)") },
						{ fieldname: "is_temporary", fieldtype: "Check", label: __("Temporary / Uncatalogued Item"), default: 0 },
						{ fieldname: "item_name", fieldtype: "Data", label: __("Description / Name") },
						{ fieldname: "qty", fieldtype: "Float", label: __("Qty"), default: 1, reqd: 1 },
						{ fieldname: "daily_rate", fieldtype: "Currency", label: __("Daily Rate"), default: 0 },
						{ fieldname: "auto_issue", fieldtype: "Check", label: __("Auto-Issue Immediately"), default: 1 },
						{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 },
					],
					(values) => {
						hire_call(frm, "av_rental.api.add_extra_warehouse_equipment", {
							gear_list: frm.doc.name,
							item_code: values.item_code || null,
							qty: values.qty,
							reason: values.reason,
							auto_issue: values.auto_issue ? 1 : 0,
							is_temporary: values.is_temporary ? 1 : 0,
							item_name: values.item_name || null,
							daily_rate: values.daily_rate || 0,
						});
					},
					__("Add Extra Gear (Warehouse)"),
					__("Add")
				);
			},
			warehouse
		);
		frm.add_custom_button(
			__("Return to Another Warehouse"),
			() => {
				frappe.prompt(
					[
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
						{ fieldname: "qty", fieldtype: "Float", label: __("Qty"), default: 1, reqd: 1 },
						{ fieldname: "target_warehouse", fieldtype: "Link", options: "Warehouse", label: __("Target Warehouse"), reqd: 1 },
						{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 },
					],
					(values) => {
						frappe.call({
							method: "av_rental.api.return_to_alternate_warehouse",
							args: {
								gear_list: frm.doc.name,
								lines: [{ rental_line: values.rental_line, qty: values.qty }],
								target_warehouse: values.target_warehouse,
								reason: values.reason,
							},
							freeze: true,
							callback(res) {
								if (!res.exc && res.message) {
									const se = res.message.stock_entry;
									frappe.show_alert({
										message: se
											? __("Returned and created Stock Entry {0}", [se])
											: __("Returned to {0}", [values.target_warehouse]),
										indicator: "green",
									});
									frm.reload_doc();
								}
							},
						});
					},
					__("Return to Another Warehouse"),
					__("Return")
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

function open_scanner_dialog(frm) {
	const scanned = [];
	const dialog = new frappe.ui.Dialog({
		title: __("Scan Checkout / Check-In — {0}", [frm.doc.list_name]),
		size: "large",
		fields: [
			{
				fieldname: "mode",
				fieldtype: "Select",
				label: __("Scan Action"),
				options: "issue\nreturn\nfound\nmissing",
				default: "issue",
				reqd: 1,
			},
			{
				fieldname: "scan_input",
				fieldtype: "Data",
				label: __("Scan Barcode / Serial / Item (USB Scanner or Enter)"),
				description: __("Works with USB/Bluetooth keyboard-wedge scanners or click Camera Scan below."),
			},
			{ fieldname: "camera_btn", fieldtype: "Button", label: __("Camera QR / Barcode Scan") },
			{ fieldname: "reason", fieldtype: "Small Text", label: __("Batch Reason"), default: __("Scanner batch on {0}", [frm.doc.list_name]) },
			{ fieldname: "results_html", fieldtype: "HTML" },
		],
		primary_action_label: __("Commit Scan Batch"),
		primary_action(values) {
			if (!scanned.length) {
				frappe.msgprint(__("Scan at least one item before committing."));
				return;
			}
			frappe.call({
				method: "av_rental.api.commit_scan_batch",
				args: {
					gear_list: frm.doc.name,
					mode: values.mode,
					scans: scanned,
					reason: values.reason || "",
				},
				freeze: true,
				callback(res) {
					if (!res.exc) {
						frappe.show_alert({ message: __("Committed {0} scanned item(s)", [scanned.length]), indicator: "green" });
						dialog.hide();
						frm.reload_doc();
					}
				},
			});
		},
	});

	function render() {
		const wrapper = dialog.fields_dict.results_html.$wrapper;
		if (!scanned.length) {
			wrapper.html(`<div class="text-muted small" style="padding:8px 0;">${__("No scans recorded yet.")}</div>`);
			return;
		}
		const rows = scanned
			.map((row, idx) => {
				const note = row.frankenstein_summary
					? `<span class="indicator-pill orange">${frappe.utils.escape_html(row.frankenstein_summary)}</span>`
					: row.warning
					? `<span class="indicator-pill red">${frappe.utils.escape_html(row.warning)}</span>`
					: "";
				return `<tr>
					<td>${idx + 1}</td>
					<td><b>${frappe.utils.escape_html(row.item_code)}</b></td>
					<td>${frappe.utils.escape_html(row.serial_no || "-")}</td>
					<td>${row.qty}</td>
					<td>${note}</td>
				</tr>`;
			})
			.join("");
		wrapper.html(`<table class="table table-bordered table-condensed" style="margin-top:8px;">
			<thead><tr><th>#</th><th>${__("Item")}</th><th>${__("Serial / Component")}</th><th>${__("Qty")}</th><th>${__("Status / Frankenstein")}</th></tr></thead>
			<tbody>${rows}</tbody>
		</table>`);
	}

	function handle_scan(raw_code) {
		const code = (raw_code || "").trim();
		if (!code) {
			return;
		}
		frappe.call({
			method: "av_rental.api.resolve_scan",
			args: { code, gear_list: frm.doc.name },
			callback(res) {
				if (res.exc || !res.message) {
					return;
				}
				const payload = res.message;
				if (!payload.ok) {
					frappe.show_alert({ message: payload.error || __("Scan failed"), indicator: "red" });
					return;
				}
				const frank = payload.unit && payload.unit.is_frankenstein ? payload.unit.frankenstein_summary : "";
				scanned.push({
					rental_line: payload.line.rental_line,
					item_code: payload.item_code,
					serial_no: payload.serial_no || "",
					qty: 1,
					frankenstein_summary: frank,
					warning: payload.warning || "",
				});
				if (payload.warning) {
					frappe.show_alert({ message: payload.warning, indicator: "orange" });
				} else {
					frappe.show_alert({ message: __("Scanned {0}", [payload.serial_no || payload.item_code]), indicator: "green" });
				}
				dialog.set_value("scan_input", "");
				render();
			},
		});
	}

	dialog.fields_dict.scan_input.$input.on("keydown", (evt) => {
		if (evt.key === "Enter") {
			evt.preventDefault();
			handle_scan(dialog.get_value("scan_input"));
		}
	});
	dialog.fields_dict.camera_btn.$input.on("click", () => {
		if (frappe.ui && frappe.ui.Scanner) {
			new frappe.ui.Scanner({
				dialog: true,
				multiple: true,
				on_scan(data) {
					handle_scan(data && data.decodedText ? data.decodedText : "");
				},
			});
		} else {
			frappe.msgprint(__("Camera scanner unavailable in this browser; use the USB/manual scan input."));
		}
	});

	render();
	dialog.show();
	setTimeout(() => dialog.fields_dict.scan_input.$input.focus(), 200);
}

function print_barcode_labels(doctype, name) {
	frappe.call({
		method: "av_rental.api.get_barcode_labels",
		args: { doctype, name },
		freeze: true,
		callback(res) {
			if (res.exc || !res.message || !res.message.labels) {
				return;
			}
			const cards = res.message.labels
				.map(
					(lbl) => `<div style="border:1px solid #d1d5db;border-radius:6px;padding:10px;margin:8px;display:inline-block;background:#fff;page-break-inside:avoid;">
						${lbl.svg}
					</div>`
				)
				.join("");
			const win = window.open("", "_blank", "width=900,height=700");
			if (!win) {
				frappe.msgprint(__("Popup blocked — allow popups to print barcode labels."));
				return;
			}
			win.document.write(
				`<!doctype html><html><head><title>${frappe.utils.escape_html(__("Barcode Labels — {0}", [name]))}</title></head>` +
					`<body style="font-family:Helvetica,Arial,sans-serif;padding:16px;">` +
					`<div style="margin-bottom:12px;"><button onclick="window.print()">${frappe.utils.escape_html(__("Print Labels"))}</button></div>` +
					`<div>${cards}</div></body></html>`
			);
			win.document.close();
		},
	});
}
