frappe.ui.form.on("Rental Project", {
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
		frm.add_custom_button(__("ATA Carnet Manifest"), () => {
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
		}, compliance_grp);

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
