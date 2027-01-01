frappe.ui.form.on("Rental Hold", {
	studio_venue(frm) {
		if (!frm.doc.studio_venue) {
			return;
		}
		frappe.db.get_value("Studio Venue", frm.doc.studio_venue, "studio_name", (r) => {
			if (r && r.studio_name) {
				frm.set_value("venue_name", r.studio_name);
			}
		});
	},
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		const isOpen = ["Active", "Challenged"].includes(frm.doc.status);

		frm.add_custom_button(__("Check Availability & Conflicts"), () => {
			const items = (frm.doc.items || []).map((row) => ({
				item_code: row.item_code,
				qty: row.qty,
			}));
			if (!items.length) {
				frappe.msgprint(__("Add at least one equipment item first."));
				return;
			}
			frappe.call({
				method: "av_rental.api.check_hold_conflicts",
				args: {
					hold_start: frm.doc.hold_start,
					hold_end: frm.doc.hold_end,
					items,
					warehouse: frm.doc.warehouse || null,
					ignore_hold_name: frm.doc.name,
				},
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) {
						return;
					}
					const report = res.message;
					const rows = (report.items || [])
						.map((r) => {
							const holdsList = (r.challengeable_holds || [])
								.map((h) => `${frappe.utils.escape_html(h.hold_name)} (${h.qty})`)
								.join(", ");
							return `<tr>
								<td>${frappe.utils.escape_html(r.item_code)}</td>
								<td>${r.requested_qty}</td>
								<td>${r.hard_available_qty}</td>
								<td>${r.held_qty}</td>
								<td>${r.available_after_holds_qty}</td>
								<td><b>${frappe.utils.escape_html(r.verdict)}</b></td>
								<td>${holdsList || "-"}</td>
							</tr>`;
						})
						.join("");
					frappe.msgprint({
						title: __("Conflict Check — Recommendation: {0}", [report.recommended_priority]),
						indicator:
							report.recommended_priority === "1st Hold"
								? "green"
								: report.recommended_priority === "2nd Hold"
								? "orange"
								: "red",
						message: `<table class="table table-bordered table-condensed">
							<thead>
								<tr>
									<th>${__("Item")}</th>
									<th>${__("Req")}</th>
									<th>${__("Hard Avail")}</th>
									<th>${__("1st Held")}</th>
									<th>${__("After Holds")}</th>
									<th>${__("Verdict")}</th>
									<th>${__("Overlapping 1st Holds")}</th>
								</tr>
							</thead>
							<tbody>${rows}</tbody>
						</table>`,
					});
				},
			});
		});

		if (isOpen) {
			frm.add_custom_button(__("Convert to Rental Project"), () => {
				frappe.prompt(
					[
						{
							fieldname: "list_name",
							label: __("Initial Gear List Name"),
							fieldtype: "Data",
							default: "Main Package",
							reqd: 1,
						},
					],
					(values) => {
						frappe.call({
							method: "av_rental.api.convert_hold_to_project",
							args: {
								rental_hold: frm.doc.name,
								list_name: values.list_name,
							},
							freeze: true,
							callback(res) {
								if (!res.exc && res.message && res.message.rental_project) {
									frappe.show_alert({
										message: __("Confirmed Rental Project {0}", [res.message.rental_project]),
										indicator: "green",
									});
									frappe.set_route("Form", "Rental Project", res.message.rental_project);
								}
							},
						});
					},
					__("Convert Hold to Confirmed Booking"),
					__("Convert")
				);
			}).addClass("btn-primary");

			if (frm.doc.hold_priority === "1st Hold") {
				frm.add_custom_button(__("Challenge Hold"), () => {
					frappe.prompt(
						[
							{
								fieldname: "challenger_customer",
								label: __("Challenger Customer"),
								fieldtype: "Link",
								options: "Customer",
								reqd: 1,
							},
							{
								fieldname: "challenge_hours",
								label: __("Challenge Window (Hours)"),
								fieldtype: "Float",
								default: 24,
								reqd: 1,
							},
							{
								fieldname: "reason",
								label: __("Reason"),
								fieldtype: "Small Text",
							},
						],
						(values) => {
							frappe.call({
								method: "av_rental.api.challenge_hold",
								args: {
									rental_hold: frm.doc.name,
									challenger_customer: values.challenger_customer,
									challenge_hours: values.challenge_hours,
									reason: values.reason || "",
								},
								freeze: true,
								callback(res) {
									if (!res.exc) {
										frm.reload_doc();
									}
								},
							});
						},
						__("Challenge 1st Hold"),
						__("Issue Challenge")
					);
				});
			}

			frm.add_custom_button(__("Extend Expiry"), () => {
				frappe.prompt(
					[
						{
							fieldname: "new_expires_at",
							label: __("New Expiry Datetime"),
							fieldtype: "Datetime",
							default: frm.doc.expires_at,
							reqd: 1,
						},
						{
							fieldname: "reason",
							label: __("Reason"),
							fieldtype: "Small Text",
						},
					],
					(values) => {
						frappe.call({
							method: "av_rental.api.extend_hold",
							args: {
								rental_hold: frm.doc.name,
								new_expires_at: values.new_expires_at,
								reason: values.reason || "",
							},
							freeze: true,
							callback(res) {
								if (!res.exc) {
									frm.reload_doc();
								}
							},
						});
					},
					__("Extend Hold Expiry"),
					__("Update Expiry")
				);
			});

			frm.add_custom_button(__("Release Hold"), () => {
				frappe.prompt(
					[
						{
							fieldname: "reason",
							label: __("Release Reason"),
							fieldtype: "Small Text",
						},
					],
					(values) => {
						frappe.call({
							method: "av_rental.api.release_hold",
							args: {
								rental_hold: frm.doc.name,
								reason: values.reason || "",
							},
							freeze: true,
							callback(res) {
								if (!res.exc) {
									frm.reload_doc();
								}
							},
						});
					},
					__("Release Hold Back to Fleet"),
					__("Release")
				);
			});
		}

		if (frm.doc.status === "Converted" && frm.doc.converted_project) {
			frm.add_custom_button(__("Open Rental Project"), () => {
				frappe.set_route("Form", "Rental Project", frm.doc.converted_project);
			});
		}
	},
});
