// {% include "av_rental/public/js/scan_dialog.js" %}
// {% include "av_rental/public/js/qr_labels.js" %}
frappe.ui.form.on("Gear List", {
	refresh(frm) {
		if (!frm.is_new()) frm.add_custom_button(__("QR Labels"), () => rental_qr_labels(frm.doctype, [frm.doc.name]));
		if (!frm.is_new()) frm.add_custom_button(__("Zebra Labels"), () => {
			frappe.call("av_rental.desk_tools.zebra_labels", {doctype:frm.doctype, name:frm.doc.name}).then(r => {
				if (!r.message) return;
				const link = document.createElement("a");
				link.href = URL.createObjectURL(new Blob([r.message], {type:"text/plain"}));
				link.download = "rental-labels.zpl";
				link.click();
				setTimeout(() => URL.revokeObjectURL(link.href), 5000);
			});
		});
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
		if (frappe.user.has_role("Rental Manager") || frappe.user.has_role("System Manager")) {
			frm.add_custom_button(__("Import SKU and Qty"), () => preview_equipment_file(frm), warehouse);
		}
		frm.add_custom_button(__("Packing List"), () => open_packing_list(frm), warehouse);
		frm.add_custom_button(
			__("Scan Checkout / Check-In"),
			() => open_rental_scanner(frm.doc.name, frm.doc.list_name, () => frm.reload_doc()),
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
						{ fieldname: "serial_numbers", fieldtype: "Small Text", label: __("Serial Nos (optional)") },
						{ fieldname: "seal_number", fieldtype: "Data", label: __("Tamper Seal Number") },
						{ fieldname: "target_warehouse", fieldtype: "Link", options: "Warehouse", label: __("Target Warehouse"), reqd: 1 },
						{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 },
					],
					(values) => {
						frappe.call({
							method: "av_rental.api.return_to_alternate_warehouse",
							args: {
								gear_list: frm.doc.name,
								lines: [{ rental_line: values.rental_line, qty: values.qty, seal_number: values.seal_number }],
								serial_numbers: values.serial_numbers,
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
				gear_list: frm.doc.name,
				reason: values.reason,
				serial_numbers: values.serial_numbers || "",
				lines: [{ rental_line: values.rental_line, qty: values.qty, seal_number: values.seal_number }],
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

function open_packing_list(frm) {
	const esc = value => frappe.utils.escape_html(String(value ?? ""));
	const key = "av-packing:" + frappe.session.user;
	const columns = {
		item_code: __("Item Code"), item_name: __("Item Name"), warehouse: __("Warehouse"),
		planned_qty: __("Planned Qty"), issued_qty: __("Issued"), returned_qty: __("Returned"),
		to_pull_qty: __("To Pull"), serial_no: __("Serial No"), total_weight_kg: __("Weight (kg)"),
	};
	const groups = {list_path: __("Gear List"), warehouse: __("Warehouse"), item_code: __("Item Code")};
	let preferences = {};
	try { preferences = JSON.parse(localStorage.getItem(key)) || {}; } catch (_) {}
	let visible = Object.keys(columns).filter(k => k === "item_code" || preferences[k] !== false);
	let group = Object.hasOwn(groups, preferences.group) ? preferences.group : "list_path";
	const dialog = new frappe.ui.Dialog({
		title: __("Packing List"), size: "extra-large",
		fields: [{fieldname: "sheet", fieldtype: "HTML"}],
	});
	const host = dialog.fields_dict.sheet.$wrapper;
	let payload;
	function load() {
		return frappe.call("av_rental.operations.packing", {project: frm.doc.rental_project, gear_list: frm.doc.name})
			.then(r => { payload = r.message; draw(); });
	}
	function draw() {
		const t = payload.totals;
		const warning = t.unknown_weight || (t.capacity > 0 && t.total_weight_kg > t.capacity);
		const options = Object.keys(groups).map(k =>
			`<option value="${k}" ${k === group ? "selected" : ""}>${esc(groups[k])}</option>`).join("");
		const switches = Object.keys(columns).slice(1).map(k =>
			`<label style="margin-right:12px"><input type="checkbox" data-col="${k}" ${visible.includes(k) ? "checked" : ""}> ${esc(columns[k])}</label>`).join("");
		let previous;
		let body = "";
		payload.rows.slice().sort((a,b) => String(a[group]).localeCompare(String(b[group]))).forEach(row => {
			if (previous !== row[group]) {
				previous = row[group];
				body += `<tr class="bg-light"><td colspan="${visible.length+1}"><b>${esc(previous || "—")}</b></td></tr>`;
			}
			const index = payload.rows.indexOf(row);
			const menu = [["open", __("Rental Line")]];
			if (frappe.model.can_write("Gear List")) menu.push(["note", __("Notes")]);
			if (frappe.model.can_write("Rental Line") && !row.issued_qty) {
				menu.push(["serial", __("Serial No")]);
			}
			if (row.can_substitute && (frappe.model.can_write("Rental Line") ||
				(row.alternative && frappe.user.has_role("Warehouse Technician")))) {
				menu.push(["swap", __("Substitute")]);
			}
			if (frappe.model.can_create("Gear Maintenance Ticket")) menu.push(["damage", __("Record damage")]);
			body += `<tr>${visible.map(k => `<td>${esc(row[k])}</td>`).join("")}
				<td><select data-row="${index}" aria-label="${esc(__("Actions"))}" class="form-control input-xs">
				<option value="">${esc(__("Actions"))}</option>
				${menu.map(([k,label])=>`<option value="${k}">${esc(label)}</option>`).join("")}</select></td></tr>`;
		});
		const book = t.to_pull_qty > 0 && frappe.model.can_create("Rental Event")
			? `<button type="button" class="btn btn-primary btn-sm av-book-all">${esc(__("Book Everything"))}</button>` : "";
		host.html(`<div style="max-height:68vh;overflow:auto" class="av-pack">
			<div style="position:sticky;top:0;background:var(--card-bg);z-index:2;padding:12px 0">
			${book} <b>${esc(__("Issued"))} ${t.issued_qty} / ${t.planned_qty} · ${esc(__("Returned"))} ${t.returned_qty}</b>
			<span class="indicator-pill ${warning ? "red" : "blue"}">${esc(__("Weight (kg)"))} ${t.total_weight_kg} / ${t.capacity || "—"} ${t.unknown_weight ? esc(__("Missing weight")) : ""}</span>
			<label style="margin-left:20px">${esc(__("Group By"))} <select class="av-group">${options}</select></label>
			<details><summary style="cursor:pointer">${esc(__("Columns"))}</summary>${switches}</details></div>
			<table class="table table-bordered"><thead><tr>${visible.map(k=>`<th>${esc(columns[k])}</th>`).join("")}<th></th></tr></thead>
			<tbody>${body}</tbody></table></div>`);
		host.find(".av-book-all").on("click", () => {
			ask_reason(__("Book Everything"), __("Dispatch outstanding gear on this list and its children"), reason =>
				frappe.call({method:"av_rental.api.issue_gear_list",args:{gear_list:frm.doc.name,reason},freeze:true,
					callback:r => { if (r.message) { load(); frm.reload_doc(); } }}));
		});
		host.find("[data-col],.av-group").on("change", function () {
			if (this.dataset.col) preferences[this.dataset.col] = this.checked;
			else group = this.value;
			preferences.group = group;
			visible = Object.keys(columns).filter(k => k === "item_code" || preferences[k] !== false);
			try { localStorage.setItem(key, JSON.stringify(preferences)); } catch (_) {}
			draw();
		});
		host.find("[data-row]").on("change", function () {
			const action = this.value;
			this.value = "";
			edit(action, payload.rows[Number(this.dataset.row)]);
		});
	}
	function edit(action, row) {
		const line = row.rental_line;
		if (action === "open") {
			dialog.hide();
			return frappe.set_route("Form", "Rental Line", line);
		}
		if (action === "swap") {
			const swap = replacement => frappe.call("av_rental.operations.substitute",
				{line, original:row.item_code, replacement}).then(load);
			if (!frappe.model.can_write("Rental Line")) {
				return frappe.confirm(__("Replace {0} with {1}?", [esc(row.item_code), esc(row.alternative)]),
					() => swap(row.alternative));
			}
			return frappe.prompt([{fieldname:"replacement", fieldtype:"Link", options:"Item",
				label:__("Substitute"), default:row.alternative || "", reqd:1,
				get_query:() => ({filters:{disabled:0,is_stock_item:1}})}], v => swap(v.replacement));
		}
		if (action === "damage") {
			return frappe.prompt([
				{fieldname:"qty", fieldtype:"Float", label:__("Qty"), default:1, reqd:1},
				{fieldname:"serial_numbers", fieldtype:"Data", label:__("Serial No")},
				{fieldname:"reason", fieldtype:"Small Text", label:__("Reason"), reqd:1},
			], v => frappe.call("av_rental.api.record_damage", {lines:[{rental_line:line,qty:v.qty}],
				gear_list:row.gear_list, reason:v.reason, serial_numbers:v.serial_numbers, create_maintenance_ticket:1}).then(load));
		}
		if (action === "note") {
			return frappe.prompt([{fieldname:"note", fieldtype:"Small Text", label:__("Notes"), reqd:1}],
				v => frappe.call("av_rental.operations.packing_note", {line, note:v.note})
					.then(() => frappe.show_alert(__("Saved"))));
		}
		if (action !== "serial") return;
		const field = "serial_no";
		frappe.db.get_value("Rental Line", line, field).then(r => {
			frappe.prompt([{fieldname:field, fieldtype:"Small Text", default:r.message[field] || "",
				label:__("Serial No")}],
				v => frappe.db.set_value("Rental Line", line, field, v[field] || "").then(load));
		});
	}
	dialog.show();
	load();
}

function preview_equipment_file(frm) {
	const input = document.createElement("input");
	input.type = "file";
	input.accept = ".csv,.xlsx,.pdf";
	input.onchange = () => {
		const file = input.files[0];
		if (!file) return;
		if (file.size > 2097152) return frappe.msgprint(__("Maximum file size is 2 MiB"));
		const reader = new FileReader();
		reader.onload = async () => {
			const args = {gear_list:frm.doc.name, filename:file.name, content:reader.result.split(",")[1]};
			const method = "av_rental.smart_tools.equipment_import";
			const {message} = await frappe.call({method,args,freeze:true});
			if (!message) return;
			const d = new frappe.ui.Dialog({
				title:__("Review Equipment Import"),
				fields:[{fieldname:"preview",fieldtype:"HTML"}],
				primary_action_label:__("Add to Gear List"),
				primary_action() {
					frappe.call({method,args:{...args,approved:JSON.stringify(message)},freeze:true,
						callback:r => { if (r.message) { d.hide(); frm.reload_doc(); } }});
				},
			});
			for (const row of message) {
				$("<p>").text([row.item_code, row.item_name, "× " + row.qty].join(" · ")).appendTo(d.fields_dict.preview.$wrapper);
			}
			d.show();
		};
		reader.readAsDataURL(file);
	};
	input.click();
}
