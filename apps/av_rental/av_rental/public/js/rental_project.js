frappe.ui.form.on("Rental Project", {
	studio_venue(frm) {
		if (!frm.doc.studio_venue) {
			return;
		}
		frappe.db.get_value(
			"Studio Venue",
			frm.doc.studio_venue,
			["studio_name", "delivery_address", "phone"],
			(r) => {
				if (!r) {
					return;
				}
				frm.set_value("venue_name", r.studio_name);
				frm.set_value("venue_address", r.delivery_address);
				if (r.phone && !frm.doc.site_phone) {
					frm.set_value("site_phone", r.phone);
				}
			},
		);
	},
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		if (frm.doc.client_po_number || frm.doc.primary_client_contact) {
			const parts = [];
			if (frm.doc.client_po_number) parts.push(`${__("Client PO")}: <b>${frappe.utils.escape_html(frm.doc.client_po_number)}</b>`);
			if (frm.doc.production_reference) parts.push(`${__("Ref")}: <b>${frappe.utils.escape_html(frm.doc.production_reference)}</b>`);
			if (frm.doc.primary_client_contact) {
				let c = frappe.utils.escape_html(frm.doc.primary_client_contact);
				if (frm.doc.primary_client_phone) c += ` (${frappe.utils.escape_html(frm.doc.primary_client_phone)})`;
				parts.push(`${__("Contact")}: <b>${c}</b>`);
			}
			frm.dashboard.set_headline_alert(parts.join(" &nbsp;|&nbsp; "), "blue");
		}
		const reports = __("Reports");
		const manager = ["System Manager", "Rental Manager"].some(role => frappe.user.has_role(role));
		if (manager) {
			frm.add_custom_button(__("Insurance submissions"), () => {
				frappe.set_route("List", "Rental Insurance Submission", {rental_project:frm.doc.name});
			}, reports);
		}
		if (manager || frappe.user.has_role("Warehouse Technician")) {
			frm.add_custom_button(__("Check pickup pass"), () => frappe.prompt([
				{fieldname:"reference", fieldtype:"Data", label:__("Scan or enter pass reference"), reqd:1},
			], values => frappe.call({
				method:"av_rental.portal.check_pickup_pass",
				args:{rental_project:frm.doc.name, reference:values.reference}, freeze:true,
				callback({message}) {
					if (!message) return;
					const esc = frappe.utils.escape_html;
					frappe.msgprint({
						title:__("Current pickup appointment"),
						message:[esc(message.gear_list), esc(message.bay || ""), esc(message.end)].join(" · ")
							+ "<br>" + __("Check identity and complete the usual dispatch checks before issue."),
					});
				},
			}), __("Check pickup pass")), reports);
		}
		frm.add_custom_button(__("Effective on hire"), () => {
			frappe.set_route("query-report", "Effective On Hire", {
				rental_project: frm.doc.name,
			});
		}, reports);
		frm.add_custom_button(__("Pickup load"), () => {
			frappe.call({
				method: "av_rental.api.project_pickup_load",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) return;
					const esc = frappe.utils.escape_html;
					const rec = res.message.recommendation || {};
					const fleet = res.message.fleet_suggestion || {};
					const classes = (rec.classes || []).map((row) =>
						`<div>${esc(row.class_name)}: ${row.usable_m3 || 0} m³ usable, ${row.margin_adjusted_capacity_m3 || 0} m³ after margin, ${row.usable_payload_kg || 0} kg</div>`
					).join("");
					frappe.msgprint({
						title: __("Pickup load"),
						wide: true,
						message: `<p><b>${esc(rec.class_rating || rec.bring_at_least || "")}</b></p>
							<p>${esc(rec.bring_at_least || "")}</p>
							<p>${__("Load rating")}: ${res.message.total_packed_volume_m3} m³ raw, ${res.message.adjusted_volume_m3} m³ margin-adjusted ·
							${__("Total Weight")}: ${res.message.total_weight_kg} kg (${res.message.adjusted_weight_kg} kg) ·
							${__("Floor Space")}: ${res.message.floor_m2} m² (${res.message.adjusted_floor_m2} m²) ·
							${__("Load Metres")}: ${res.message.load_metres} (${res.message.adjusted_load_metres})</p>
							<p><b>${__("Fleet suggestion")}:</b> ${esc(fleet.summary || "")}</p>
							${classes}`,
					});
				},
			});
		}, reports);
		frm.add_custom_button(__("Prepare pickup page"), () => {
			frappe.call({
				method: "av_rental.api.prepare_online_pickup",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) return;
					frappe.msgprint({
						title: __("Pickup page"),
						message: `<a href="${frappe.utils.escape_html(res.message.portal_url)}" target="_blank">${frappe.utils.escape_html(res.message.portal_url)}</a>`,
					});
				},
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
		frm.add_custom_button(__("To buy or source before prep"), () => {
			frappe.call({
				method: "av_rental.api.source_before_prep",
				args: {
					from_date: frm.doc.planned_start,
					to_date: frm.doc.planned_end,
					warehouse: frm.doc.warehouse || null,
				},
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) return;
					const esc = frappe.utils.escape_html;
					const groups = res.message.source_before_prep || [];
					const html = groups.length
						? groups.map((group) => {
							const items = (group.items || []).map((item) =>
								`<div><b>${esc(item.item_code)}</b> · ${esc(item.action || "")}</div>`
							).join("");
							return `<div style="margin-bottom:8px;"><b>${esc(group.date)}</b>${items}</div>`;
						}).join("")
						: `<p class="text-muted">${__("No minor shortages to source.")}</p>`;
					frappe.msgprint({ title: __("To buy or source before prep"), message: html, wide: true });
				},
			});
		}, reports);
		frm.add_custom_button(__("Gear lists"), () => {
			frappe.set_route("List", "Gear List", { rental_project: frm.doc.name });
		}, reports);
		frm.add_custom_button(__("Project Cashflow"), () => {
			frappe.set_route("query-report", "Project Cashflow", { customer: frm.doc.customer });
		}, reports);
		frm.add_custom_button(__("Missing & Overdue Gear"), () => {
			frappe.set_route("query-report", "Missing and Overdue Gear", { rental_project: frm.doc.name });
		}, reports);
		frm.add_custom_button(__("Team Workload"), () => {
			frappe.set_route("query-report", "Project Management by Person", {
				assigned_user: frm.doc.account_manager || "",
			});
		}, reports);
		frm.add_custom_button(__("Fleet Utilization & ROI"), () => {
			frappe.set_route("query-report", "Fleet Utilization and ROI");
		}, reports);

		const compliance_grp = __("Compliance");
		frm.add_custom_button(__("Compliance & Safety Check"), () => {
			frappe.call({
				method: "av_rental.api.check_project_compliance",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) {
						return;
					}
					const r = res.message;
					const esc = frappe.utils.escape_html;
					const blocks = (r.blocking_issues || []).map((b) => `<li style="color:#b91c1c;"><b>${__("BLOCK:")}</b> ${esc(b)}</li>`).join("");
					const warns = (r.warnings || []).map((w) => `<li style="color:#b45309;"><b>${__("WARN:")}</b> ${esc(w)}</li>`).join("");
					const summary = `<p><b>${__("COI:")}</b> ${esc(r.coi.status)} &nbsp;|&nbsp; <b>${__("Deposit:")}</b> ${esc(r.deposit.status)} &nbsp;|&nbsp; <b>${__("Payload Checks:")}</b> ${(r.payloads || []).length} &nbsp;|&nbsp; <b>${__("Unit Inspections:")}</b> ${(r.inspections || []).length}</p>`;
					const list_html = blocks || warns ? `<ul>${blocks}${warns}</ul>` : `<p style="color:#15803d;">${__("All compliance, insurance, deposit, payload, and safety checks passed.")}</p>`;
					frappe.msgprint({
						title: r.passed ? __("Compliance Check Passed") : __("Compliance Check Failed"),
						indicator: r.passed ? "green" : "red",
						message: summary + list_html,
					});
				},
			});
		}, compliance_grp);
		frm.add_custom_button(__("ATA Carnet Manifest"), print_carnet, compliance_grp);
		function print_pat() {
			const win = window.open("", "_blank");
			if (!win) return frappe.msgprint(__("Allow popups to print the PAT inspection list."));
			win.opener = null;
			const doc = win.document;
			const add = (parent, tag, value) => {
				const node = doc.createElement(tag);
				node.textContent = value == null ? "" : String(value);
				parent.appendChild(node);
				return node;
			};
			doc.title = __("PAT inspection list") + " · " + frm.doc.name;
			add(doc.head, "style", `
				body{font:14px/1.5 system-ui;color:#172734;margin:32px}
				h1{font-size:24px;margin:0} h2{font-size:17px;margin:20px 0 6px}
				table{width:100%;border-collapse:collapse;font-size:13px}
				th,td{padding:7px;border-bottom:1px solid #ccd5de;text-align:left;overflow-wrap:anywhere}
				th{background:#edf3f7} tr{break-inside:avoid} .review{color:#8e340c;font-weight:bold}
				button{float:right;padding:8px 18px;cursor:pointer}
				@media print{button{display:none}body{margin:0}table{font-size:10pt}thead{display:table-header-group}}
			`);
			const status = add(doc.body, "p", __("Loading inspection records…"));
			frappe.call({
				method: "av_rental.api.project_pat_pack",
				args: {rental_project: frm.doc.name},
				error: () => { if (!win.closed) status.textContent = __("Unable to load inspection records."); },
				callback({message: pack}) {
					if (win.closed || !pack) return;
					status.remove();
					add(doc.body, "button", __("Print")).onclick = () => win.print();
					add(doc.body, "h1", __("PAT inspection list"));
					add(doc.body, "h2", [pack.title, pack.project, pack.as_of].join(" · "));
					add(doc.body, "p", __("Issued equipment still on hire. Check exceptions against original records. This list does not certify electrical safety."));
					if (!pack.rows.length) return add(doc.body, "p", __("No issued equipment outstanding."));
					const labels = {
						"Current": __("Current"), "Failed": __("Failed"), "Overdue": __("Overdue"),
						"Check dates": __("Check dates"), "Check result": __("Check result"),
						"Missing": __("Missing"), "Check serials": __("Check serials"),
						"No serial recorded": __("No serial recorded"), "No PAT record": __("No PAT record"),
						"Check return date": __("Check return date"), "Due before return": __("Due before return"),
					};
					const table = add(doc.body, "table");
					const header = add(add(table, "thead"), "tr");
					for (const text of [__("Gear List"), __("Item"), __("Qty"), __("Serial No"), __("Last PAT"),
						__("Next Inspection Due"), __("Expected return"), __("Status")]) add(header, "th", text);
					const body = add(table, "tbody");
					for (const row of pack.rows) {
						const tr = add(body, "tr");
						const item = [...new Set([row.item_code, row.item_name].filter(Boolean))].join(" · ");
						for (const value of [row.gear_list, item, row.qty, row.serial_no, row.last_test, row.due, row.expected_return]) {
							add(tr, "td", value || "—");
						}
						const result = add(tr, "td", labels[row.status] || row.status);
						if (row.status !== "Current") result.className = "review";
					}
				},
			});
		}
		function print_carnet() {
			frappe.call({
				method: "av_rental.api.generate_carnet_manifest",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) {
						return;
					}
					const m = res.message;
					const esc = frappe.utils.escape_html;
					const rows = (m.rows || [])
						.map(
							(r) => `<tr>
								<td>${r.item_no}</td>
								<td>${esc(r.list_path)}</td>
								<td>${esc(r.item_code)}</td>
								<td>${esc(r.item_name)}</td>
								<td>${esc(r.brand)}</td>
								<td>${esc(r.country_of_origin || "-")}</td>
								<td>${esc(r.serial_no || "-")}</td>
								<td style="text-align:right;">${r.qty}</td>
								<td style="text-align:right;">${r.total_weight_kg}</td>
								<td style="text-align:right;">${r.total_value}</td>
							</tr>`
						)
						.join("");
					const win = window.open("", "_blank", "width=1100,height=750");
					if (!win) {
						frappe.msgprint(__("Popup blocked — allow popups to print the ATA Carnet manifest."));
						return;
					}
					win.document.write(
						`<!doctype html><html><head><title>${esc(__("ATA Carnet — {0}", [m.project]))}</title></head>` +
							`<body style="font-family:Helvetica,Arial,sans-serif;padding:20px;">` +
							`<div style="margin-bottom:12px;"><button onclick="window.print()">${esc(__("Print Manifest"))}</button></div>` +
							`<h2>${esc(__("ATA Carnet / Customs Manifest"))}</h2>` +
							`<p><b>${esc(__("Project:"))}</b> ${esc(m.project_title)} (${esc(m.project)}) &nbsp;|&nbsp; <b>${esc(__("Customer:"))}</b> ${esc(m.customer)} &nbsp;|&nbsp; <b>${esc(__("Venue:"))}</b> ${esc(m.venue_name || "-")}</p>` +
							`<p><b>${esc(__("Window:"))}</b> ${esc(m.planned_start)} - ${esc(m.planned_end)} &nbsp;|&nbsp; <b>${esc(__("Currency:"))}</b> ${esc(m.currency)}</p>` +
							`<table border="1" cellspacing="0" cellpadding="6" style="border-collapse:collapse;width:100%;font-size:12px;">` +
							`<thead><tr><th>#</th><th>${esc(__("List Path"))}</th><th>${esc(__("SKU"))}</th><th>${esc(__("Description"))}</th><th>${esc(__("Brand"))}</th><th>${esc(__("Origin"))}</th><th>${esc(__("Serials"))}</th><th>${esc(__("Qty"))}</th><th>${esc(__("Weight (kg)"))}</th><th>${esc(__("Declared Value"))}</th></tr></thead>` +
							`<tbody>${rows}</tbody></table>` +
							`<p style="margin-top:12px;"><b>${esc(__("Totals:"))}</b> ${esc(__("{0} lines, {1} units, {2} kg, {3} {4}", [m.totals.total_items, m.totals.total_qty, m.totals.total_weight_kg, m.totals.total_declared_value, m.currency]))}</p>` +
							`</body></html>`
					);
					win.document.close();
				},
			});
		}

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
		frm.add_custom_button(__("Apply Invoice Moment Template"), () => {
			frappe.prompt(
				[
					{
						fieldname: "template_name",
						fieldtype: "Link",
						options: "Rental Invoice Moment Template",
						label: __("Invoice Moment Template"),
						reqd: 1,
					},
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.apply_invoice_moment_template",
						args: { rental_project: frm.doc.name, template_name: values.template_name },
						freeze: true,
						callback(res) {
							if (!res.exc) {
								frappe.show_alert({ message: __("Invoice moments applied"), indicator: "green" });
								frm.reload_doc();
							}
						},
					});
				},
				__("Apply Invoice Moment Template"),
				__("Apply")
			);
		}, commercial);
		frm.add_custom_button(__("Create Partial / Milestone Invoice"), () => {
			frappe.prompt(
				[
					{ fieldname: "percentage", fieldtype: "Percent", label: __("Percentage (leave blank for Final)"), default: 50 },
					{ fieldname: "deduct_previous", fieldtype: "Check", label: __("Deduct previous invoices"), default: 1 },
					{ fieldname: "is_final", fieldtype: "Check", label: __("Final Invoice (deduct all prior)"), default: 0 },
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.create_partial_sales_invoice",
						args: {
							rental_project: frm.doc.name,
							percentage: values.is_final ? null : values.percentage,
							deduct_previous: values.deduct_previous ? 1 : 0,
							is_final: values.is_final ? 1 : 0,
						},
						freeze: true,
						callback(res) {
							if (!res.exc && res.message && res.message.sales_invoice) {
								frappe.show_alert({ message: __("Draft Sales Invoice {0} created", [res.message.sales_invoice]), indicator: "green" });
								frappe.set_route("Form", "Sales Invoice", res.message.sales_invoice);
							}
						},
					});
				},
				__("Create Partial / Milestone Invoice"),
				__("Create")
			);
		}, commercial);

		const planning_grp = __("Planning");
		project_panels(frm);
		frm.add_custom_button(__("Project Timeline"), () => frappe.set_route("project-timeline"), planning_grp);
		frm.add_custom_button(__("Project Documents"), () => {
			frappe.prompt([{fieldname:"document", fieldtype:"Select", label:__("Document"), reqd:1,
				options:[
					{value:"pull",label:__("Warehouse pull sheet")},
					{value:"quote",label:__("Quote")},
					{value:"contract",label:__("Print Contract / Certificate")},
					{value:"carnet",label:__("ATA Carnet Manifest")},
					{value:"pat",label:__("PAT inspection list")},
				]}], ({document}) => {
				if (document === "pull") return frappe.set_route("query-report", "Warehouse Pull Sheet", {rental_project:frm.doc.name});
				if (document === "quote") return window.open("/online_quote?project="+encodeURIComponent(frm.doc.name), "_blank", "noopener");
				if (document === "contract") print_contract();
				if (document === "carnet") print_carnet();
				if (document === "pat") print_pat();
			}, __("Project Documents"), __("Open"));
		});
		if (frappe.model.can_create("Rental Project Template")) {
			frm.add_custom_button(__("Save as Template"), () => {
				frappe.prompt([{fieldname:"template_name", fieldtype:"Data", label:__("Template Name"), reqd:1}],
					values => frappe.call({method:"av_rental.operations.save_template",
						args:{project:frm.doc.name, ...values}, freeze:true,
						callback:r => { if (r.message) frappe.show_alert(__("Template saved")); }}));
			}, planning_grp);
		}
		if (frm.doc.project_status === "Draft" && frappe.model.can_write("Rental Project")) {
			frm.add_custom_button(__("Apply Project Template"), () => {
				frappe.prompt([{fieldname:"template", fieldtype:"Link", options:"Rental Project Template",
					label:__("Rental Project Template"), reqd:1}], values => frappe.call({
						method:"av_rental.operations.apply_template", args:{project:frm.doc.name,...values},
						freeze:true, callback:r => { if (!r.exc) frm.reload_doc(); },
					}));
			}, planning_grp);
		}

		frm.add_custom_button(__("View Subprojects"), () => {
			frappe.call({
				method: "av_rental.api.get_subprojects",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) return;
					const esc = frappe.utils.escape_html;
					const subs = res.message.subprojects || [];
					const rows = subs.map((s) => `<tr><td>${esc(s.name)}</td><td>${esc(s.project_title || "")}</td><td>${esc(s.project_status || "")}</td><td style="text-align:right;">${s.estimated_hire_total || 0}</td></tr>`).join("");
					const parentLine = res.message.parent_rental_project
						? `<p><b>${__("Parent Project")}:</b> ${esc(res.message.parent_rental_project)}</p>`
						: "";
					frappe.msgprint({
						title: __("Subprojects — {0}", [frm.doc.name]),
						wide: true,
						message: parentLine +
							`<p><b>${__("Combined Total")}:</b> ${res.message.combined_estimated_total || 0}</p>` +
							(rows
								? `<table class="table table-bordered table-condensed"><thead><tr><th>${__("Project")}</th><th>${__("Title")}</th><th>${__("Status")}</th><th>${__("Estimate")}</th></tr></thead><tbody>${rows}</tbody></table>`
								: `<p class="text-muted">${__("No subprojects linked.")}</p>`),
					});
				},
			});
		}, planning_grp);
		frm.add_custom_button(__("6-Hour Availability Timeline"), () => {
			frappe.call({
				method: "av_rental.api.project_six_hour_timeline",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) return;
					const esc = frappe.utils.escape_html;
					const slots = (res.message.slots || []).slice(0, 16);
					const head = slots.map((s) => `<th style="font-size:10px;white-space:nowrap;">${esc(s.label.slice(5))}</th>`).join("");
					const body = (res.message.rows || []).map((r) => {
						const cells = (r.cells || []).slice(0, 16).map((c) => {
							const bg = c.status === "shortage" ? "#fecaca" : c.status === "held" ? "#fef08a" : c.status === "tight" ? "#fed7aa" : "#dcfce7";
							return `<td style="background:${bg};text-align:center;font-size:11px;">${c.available_qty}</td>`;
						}).join("");
						return `<tr><td><b>${esc(r.item_code)}</b></td><td>${r.net_fleet_qty}</td>${cells}</tr>`;
					}).join("");
					frappe.msgprint({
						title: __("6-Hour Availability Strip"),
						wide: true,
						message: `<div style="overflow-x:auto;"><table class="table table-bordered table-condensed"><thead><tr><th>${__("Item")}</th><th>${__("Net Fleet")}</th>${head}</tr></thead><tbody>${body || `<tr><td colspan="18">${__("No reusable items planned.")}</td></tr>`}</tbody></table></div>`,
					});
				},
			});
		}, planning_grp);

		const quote_grp = __("Online Quote");
		frm.add_custom_button(__("Prepare Online Quote"), () => {
			frappe.prompt(
				[
					{ fieldname: "expiry_days", fieldtype: "Int", label: __("Quote Expiry (Days)"), default: 14, reqd: 1 },
					{ fieldname: "require_deposit", fieldtype: "Check", label: __("Prompt Deposit on Quote"), default: frm.doc.quote_require_deposit ? 1 : 0 },
					{ fieldname: "show_line_prices", fieldtype: "Check", label: __("Show Line Prices"), default: frm.doc.quote_show_line_prices ? 1 : 0 },
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.prepare_online_quote",
						args: {
							rental_project: frm.doc.name,
							expiry_days: values.expiry_days,
							require_deposit: values.require_deposit ? 1 : 0,
							show_line_prices: values.show_line_prices ? 1 : 0,
						},
						freeze: true,
						callback(res) {
							if (!res.exc && res.message) {
								const esc = frappe.utils.escape_html;
								frappe.msgprint({
									title: __("Online Quote Ready"),
									indicator: "green",
									message: `<p><b>${__("Portal URL")}:</b> <a href="${esc(res.message.portal_url)}" target="_blank">${esc(res.message.portal_url)}</a></p><p><b>${__("Expires At")}:</b> ${esc(res.message.quote_expires_at)}</p>`,
								});
								frm.reload_doc();
							}
						},
					});
				},
				__("Configure Online Quote"),
				__("Prepare")
			);
		}, quote_grp);
		frm.add_custom_button(__("Print Contract / Certificate"), print_contract, quote_grp);
		function print_contract() {
			frappe.call({
				method: "av_rental.api.render_project_contract",
				args: { rental_project: frm.doc.name },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) return;
					const esc = frappe.utils.escape_html;
					const win = window.open("", "_blank", "width=1000,height=780");
					if (!win) {
						frappe.msgprint(__("Popup blocked — allow popups to print the contract."));
						return;
					}
					win.document.write(res.message.html || esc("No contract HTML"));
					win.document.close();
				},
			});
		}
	},
});

function project_panels(frm) {
	const project = frm.doc.name;
	const filters = {rental_project:project};
	const panel = name => frm.fields_dict[name].$wrapper.empty();
	const progress = panel("progress_header");
	const profit = panel("profit_panel");
	const equipment = panel("equipment_panel");
	const transport = panel("transport_panel");
	const subrent = panel("subrent_panel");

	function related(host, doctype, fields, label) {
		if (!frappe.model.can_read(doctype)) return;
		const section = $("<section>").css("margin-bottom","16px").appendTo(host);
		$('<button type="button" class="btn btn-default btn-sm">').text(label)
			.on("click", () => frappe.set_route("List", doctype, filters)).appendTo(section);
		if (frappe.model.can_create(doctype)) {
			$('<button type="button" class="btn btn-xs btn-secondary ml-2">').text(__("New"))
				.on("click", () => frappe.new_doc(doctype, {...filters})).appendTo(section);
		}
		frappe.db.get_list(doctype, {fields:["name", ...fields], filters, limit:10}).then(rows => {
			for (const row of rows) {
				$("<a>").addClass("d-block mt-2").attr("href", frappe.utils.get_form_link(doctype,row.name))
					.text([row.name,...fields.map(f=>row[f])].filter(Boolean).join(" · ")).appendTo(section);
			}
		});
	}
	related(equipment, "Gear List", ["list_name","list_status","fleet_vehicle"], __("Gear lists"));
	related(equipment, "Rental Line", ["item_code","qty"], __("Rental Line"));
	related(transport, "Rental Crew Assignment", ["role","start_at","status"], __("Rental Crew Assignment"));
	related(transport, "Rental Shipment", ["direction","carrier","status"], __("Rental Shipment"));
	related(subrent, "Sub Hire Order", ["item_code","qty","status"], __("Sub Hire Order"));

	const status = $("<div>").addClass("av-progress").appendTo(progress);
	frappe.call("av_rental.operations.packing", {project}).then(({message}) => {
		if (!message) return;
		const t = message.totals;
		$("<strong>").text([__("Project Progress"),__(message.status)].join(" · ")).appendTo(status);
		$("<progress>").attr({max:t.planned_qty || 1,value:t.issued_qty,"aria-label":__("Issued")})
			.css({display:"block",width:"100%",height:"16px"}).appendTo(status);
		$("<div>").text([__("Issued")+" "+t.issued_qty+" / "+t.planned_qty,
			__("Returned")+" "+t.returned_qty, __("Missing")+" "+t.missing_qty].join(" · ")).appendTo(status);
	});

	if (!frappe.user.has_role("Rental Manager") && !frappe.user.has_role("System Manager")) return;
	const card = $("<div>").addClass("av-profit").appendTo(profit);
	frappe.call("av_rental.api.project_profit", {rental_project:project}).then(({message}) => {
		if (!message) return;
		$("<h5>").text(__("Profit and Loss")).appendTo(card);
		const table = $("<table>").addClass("table table-bordered").appendTo(card);
		const labels = {expected_revenue:__("Expected Revenue"), subhire_cost:__("Sub-Hire Cost"),
			crew_cost:__("Crew Cost"), repair_cost:__("Repair Cost"), project_cost:__("Services and Additional Costs"),
			total_cost:__("Total Cost"), projected_margin:__("Projected Margin")};
		for (const [field,label] of Object.entries(labels)) {
			const row = $("<tr>").appendTo(table);
			$("<th>").text(label).appendTo(row);
			$("<td>").addClass("text-right").text(format_currency(message[field],frm.doc.currency)).appendTo(row);
		}
	});
}
