frappe.pages["warehouse-day-board"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Warehouse Day Board"),
		single_column: true,
	});

	const state = {
		target_date: frappe.datetime.get_today(),
		warehouse: "",
		columns: [],
	};

	const dateField = page.add_field({
		label: __("Date"),
		fieldtype: "Date",
		fieldname: "target_date",
		default: state.target_date,
		change() {
			state.target_date = dateField.get_value() || frappe.datetime.get_today();
			refreshBoard();
		},
	});
	const whField = page.add_field({
		label: __("Warehouse"),
		fieldtype: "Link",
		options: "Warehouse",
		fieldname: "wh_filter",
		change() {
			state.warehouse = whField.get_value() || "";
			refreshBoard();
		},
	});

	page.set_primary_action(__("Scan Return"), () => openScanReturnDialog(refreshBoard), "scan");
	page.add_inner_button(__("Configure Statuses"), () => openStatusConfigDialog(state.columns, refreshBoard));
	page.add_inner_button(__("Refresh"), () => refreshBoard());

	const $body = $(wrapper).find(".layout-main-section");
	const $content = $('<div class="av-day-board-root" style="padding:12px;"></div>').appendTo($body);

	function refreshBoard() {
		frappe.call({
			method: "av_rental.api.get_warehouse_day_board",
			args: { target_date: state.target_date, wh_filter: state.warehouse || null },
			freeze: true,
			callback(res) {
				if (res.exc || !res.message) {
					return;
				}
				state.columns = res.message.columns || [];
				renderBoard(res.message);
			},
		});
	}

	function renderBoard(data) {
		const esc = frappe.utils.escape_html;
		const sum = data.summary || {};
		const summaryHtml = `<div style="display:flex;gap:16px;margin-bottom:12px;font-size:13px;">
			<span><b>${__("Active Lists")}:</b> ${sum.total_cards || 0}</span>
			<span><b>${__("Transports")}:</b> ${sum.transport_count || 0}</span>
			<span><b>${__("Cross-Dock Windows")}:</b> ${sum.cross_dock_count || 0}</span>
			<span style="color:#b91c1c;"><b>${__("Tight Turnarounds")}:</b> ${sum.tight_cross_dock_count || 0}</span>
		</div>`;

		const crossRows = (data.cross_docking || [])
			.map((w) => {
				const cls = w.severity === "tight" || w.severity === "direct" ? "av-cross-dock-tight" : "av-cross-dock-ok";
				return `<div class="${cls}">
					<b>${esc(w.item_code)}</b> (${w.overlapping_qty}) — ${esc(w.from_list_name)} (${esc(w.returning_at)}) &rarr; ${esc(w.to_list_name)} (${esc(w.departing_at)})
					&nbsp;|&nbsp; <b>${w.gap_hours}h</b> (${esc(w.severity)})
				</div>`;
			})
			.join("");
		const crossHtml = crossRows
			? `<div style="margin-bottom:14px;"><h5>${__("Cross-Docking Turnaround Windows")}</h5>${crossRows}</div>`
			: "";

		const statusOptions = (data.columns || []).map((c) => c.status_name);
		const colsHtml = (data.columns || [])
			.map((col) => {
				const lockBadge = col.is_locked ? ` <span title="${esc(__("Locked system status"))}">&#128274;</span>` : "";
				const cardsHtml = (col.cards || [])
					.map((c) => {
						const subTag = c.subrented_count > 0 ? ` &middot; <span class="indicator-pill orange">${c.subrented_count} ${esc(__("Sub"))}</span>` : "";
						const nextBtns = statusOptions
							.filter((s) => s !== col.status_name)
							.map(
								(s) =>
									`<option value="${esc(s)}">${esc(s)}</option>`
							)
							.join("");
						return `<div class="av-day-board-card">
							<div class="av-day-board-card-title">
								<a href="/app/gear-list/${encodeURIComponent(c.gear_list)}">${esc(c.list_name)}</a>
							</div>
							<div class="text-muted">${esc(c.rental_project)} ${c.vehicle_ref ? "| " + esc(c.vehicle_ref) : ""}</div>
							<div>${c.issued_qty}/${c.planned_qty} ${esc(__("units"))} &middot; ${c.total_weight_kg} kg${subTag}</div>
							<div style="margin-top:6px;">
								<select class="form-control input-xs av-move-status" data-list="${esc(c.gear_list)}">
									<option value="">${esc(__("Move to..."))}</option>
									${nextBtns}
								</select>
							</div>
						</div>`;
					})
					.join("");
				return `<div class="av-day-board-col">
					<div><b>${esc(col.status_name)}</b>${lockBadge} <span class="badge">${(col.cards || []).length}</span></div>
					${cardsHtml || `<div class="text-muted small" style="margin-top:8px;">${esc(__("Empty"))}</div>`}
				</div>`;
			})
			.join("");

		const transRows = (data.transports || [])
			.map(
				(t) => `<tr>
					<td>${esc(t.time)}</td>
					<td>${esc(t.kind)}</td>
					<td>${esc(t.title)}</td>
					<td>${esc(t.vehicle_ref || "-")}</td>
					<td>${esc(t.project || "-")}</td>
					<td>${esc(t.status || "-")}</td>
				</tr>`
			)
			.join("");
		const transHtml = `<div style="margin-top:16px;">
			<h5>${__("Transports Timeline")}</h5>
			<table class="table table-bordered table-condensed">
				<thead><tr><th>${__("Time")}</th><th>${__("Type")}</th><th>${__("Item / List")}</th><th>${__("Vehicle")}</th><th>${__("Project")}</th><th>${__("Status")}</th></tr></thead>
				<tbody>${transRows || `<tr><td colspan="6" class="text-muted">${esc(__("No transports scheduled for this date."))}</td></tr>`}</tbody>
			</table>
		</div>`;

		$content.html(summaryHtml + crossHtml + `<div class="av-day-board-columns">${colsHtml}</div>` + transHtml);
		$content.find(".av-move-status").on("change", function () {
			const gl = $(this).data("list");
			const nextStatus = $(this).val();
			if (!nextStatus) {
				return;
			}
			frappe.call({
				method: "av_rental.api.move_gear_list_status",
				args: { gear_list: gl, next_status: nextStatus },
				freeze: true,
				callback(r) {
					if (!r.exc) {
						frappe.show_alert({ message: __("Moved {0} to {1}", [gl, nextStatus]), indicator: "green" });
						refreshBoard();
					}
				},
			});
		});
	}

	function openScanReturnDialog(onDone) {
		frappe.prompt(
			[
				{ fieldname: "code", fieldtype: "Data", label: __("Barcode / Serial / Item"), reqd: 1 },
				{
					fieldname: "condition",
					fieldtype: "Select",
					label: __("Drop-Off Condition"),
					options: "Good\nNeeds Cleaning\nDamaged",
					default: "Good",
				},
				{ fieldname: "target_warehouse", fieldtype: "Link", options: "Warehouse", label: __("Return to Alternate Warehouse (optional)") },
				{ fieldname: "notes", fieldtype: "Small Text", label: __("Notes") },
			],
			(values) => {
				frappe.call({
					method: "av_rental.api.scan_return_on_board",
					args: values,
					freeze: true,
					callback(r) {
						if (!r.exc && r.message) {
							if (!r.message.ok) {
								frappe.show_alert({ message: r.message.error || __("Scan return failed"), indicator: "red" });
								return;
							}
							const msg = r.message.maintenance_ticket
								? __("Returned with damage ticket {0}", [r.message.maintenance_ticket])
								: __("Returned {0}", [r.message.serial_no || r.message.item_code]);
							frappe.show_alert({ message: msg, indicator: r.message.maintenance_ticket ? "orange" : "green" });
							onDone();
						}
					},
				});
			},
			__("Scan Return"),
			__("Process Return")
		);
	}

	function openStatusConfigDialog(columns, onDone) {
		const initial = (columns || []).map((c, idx) => ({
			status_name: c.status_name,
			display_order: c.display_order || idx + 1,
			color: c.color || "gray",
			is_locked: c.is_locked ? 1 : 0,
			allowed_next_statuses: "",
		}));
		frappe.prompt(
			[
				{
					fieldname: "statuses_json",
					fieldtype: "Code",
					options: "JSON",
					label: __("Statuses Configuration (Locked system statuses cannot be removed)"),
					default: JSON.stringify(initial, null, 2),
					reqd: 1,
				},
			],
			(values) => {
				frappe.call({
					method: "av_rental.api.save_warehouse_statuses",
					args: { statuses: values.statuses_json },
					freeze: true,
					callback(r) {
						if (!r.exc) {
							frappe.show_alert({ message: __("Warehouse statuses saved"), indicator: "green" });
							onDone();
						}
					},
				});
			},
			__("Configure Warehouse Statuses"),
			__("Save")
		);
	}

	refreshBoard();
};
