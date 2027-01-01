// {% include "av_rental/public/js/qr_labels.js" %}
frappe.ui.form.on("Rental Unit", {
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
		if (frm.doc.is_frankenstein) {
			frm.dashboard.set_headline_alert(
				`<b>${__("Service-Swap Unit")}:</b> ${frappe.utils.escape_html(frm.doc.frankenstein_summary || "")}`,
				"orange"
			);
		}
		if (["Overdue", "Failed"].includes(frm.doc.inspection_status)) {
			frm.dashboard.set_headline_alert(
				`<b>${__("Safety Inspection {0}", [frappe.utils.escape_html(frm.doc.inspection_status)])}:</b> ${frappe.utils.escape_html(frm.doc.inspection_type || "QC")} (${frappe.utils.escape_html(frm.doc.next_inspection_due || "no due date")})`,
				"red"
			);
		}
		if (frm.doc.seal_status === "Broken") {
			frm.dashboard.set_headline_alert(
				`<b>${__("Tamper Seal Broken")}:</b> ${frappe.utils.escape_html(frm.doc.seal_number || "")}`,
				"red"
			);
		}

		frm.add_custom_button(__("Apply / Verify Tamper Seal"), () => {
			frappe.prompt(
				[
					{
						fieldname: "action",
						fieldtype: "Select",
						label: __("Action"),
						options: "seal\nverify\nbreak\nclear",
						default: frm.doc.seal_number ? "verify" : "seal",
						reqd: 1,
					},
					{
						fieldname: "seal_number",
						fieldtype: "Data",
						label: __("Seal Number"),
						default: frm.doc.seal_number || "",
					},
				],
				(values) => {
					const method = values.action === "verify" ? "av_rental.api.verify_unit_seal" : "av_rental.api.update_unit_seal";
					const args = values.action === "verify"
						? { rental_unit: frm.doc.name, presented_seal: values.seal_number || "" }
						: { rental_unit: frm.doc.name, seal_number: values.seal_number || "", action: values.action };
					frappe.call({
						method,
						args,
						freeze: true,
						callback(res) {
							if (!res.exc && res.message) {
								const tampered = Boolean(res.message.tampered);
								frappe.show_alert({
									message: res.message.message || __("Seal updated: {0}", [res.message.seal_status || ""]),
									indicator: tampered ? "red" : "green",
								});
								frm.reload_doc();
							}
						},
					});
				},
				__("Tamper-Evident Seal Tracking"),
				__("Submit")
			);
		});

		frm.add_custom_button(__("Record Safety Inspection"), () => {
			frappe.prompt(
				[
					{
						fieldname: "inspection_type",
						fieldtype: "Select",
						options: "PAT Electrical\nLens Collimation\nDrone Airworthiness\nPressure Vessel\nGeneral QC",
						label: __("Inspection Type"),
						default: frm.doc.inspection_type || "PAT Electrical",
						reqd: 1,
					},
					{ fieldname: "passed", fieldtype: "Check", label: __("Inspection Passed"), default: 1 },
					{ fieldname: "interval_days", fieldtype: "Int", label: __("Next Due In (Days)"), default: frm.doc.inspection_interval_days || 180, reqd: 1 },
					{ fieldname: "notes", fieldtype: "Small Text", label: __("Inspector Notes") },
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.record_unit_inspection",
						args: {
							rental_unit: frm.doc.name,
							inspection_type: values.inspection_type,
							passed: values.passed ? 1 : 0,
							interval_days: values.interval_days,
							notes: values.notes || "",
						},
						freeze: true,
						callback(res) {
							if (!res.exc) {
								frappe.show_alert({ message: __("Safety inspection recorded"), indicator: values.passed ? "green" : "red" });
								frm.reload_doc();
							}
						},
					});
				},
				__("Record Safety Inspection / PAT Test"),
				__("Save")
			);
		});

		frm.add_custom_button(__("Print Unit & Component Barcodes"), () => {
			frappe.call({
				method: "av_rental.api.get_barcode_labels",
				args: { doctype: "Rental Unit", name: frm.doc.name },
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
						`<!doctype html><html><head><title>${frappe.utils.escape_html(__("Unit Barcodes — {0}", [frm.doc.name]))}</title></head>` +
							`<body style="font-family:Helvetica,Arial,sans-serif;padding:16px;">` +
							`<div style="margin-bottom:12px;"><button onclick="window.print()">${frappe.utils.escape_html(__("Print Labels"))}</button></div>` +
							`<div>${cards}</div></body></html>`
					);
					win.document.close();
				},
			});
		});

		frm.add_custom_button(__("Find Frankenstein Candidates"), () => {
			frappe.call({
				method: "av_rental.api.frankenstein_candidates",
				args: { item_code: frm.doc.item_code },
				freeze: true,
				callback(res) {
					if (res.exc || !res.message) {
						return;
					}
					const data = res.message;
					if (!data.can_assemble) {
						frappe.msgprint({
							title: __("No Frankenstein Recovery Available"),
							indicator: "orange",
							message: __("Quarantined/incomplete units ({0}) do not form a complete set of critical components.", [data.quarantined_before || 0]),
						});
						return;
					}
					const plan = data.plans[0];
					const d = new frappe.ui.Dialog({
						title: __("Frankenstein Rescue Found ({0} recoverable unit(s))", [data.recoverable_units]),
						fields: [
							{
								fieldname: "summary",
								fieldtype: "HTML",
								options: `<p><b>${frappe.utils.escape_html(plan.summary)}</b></p>
									<p class="text-muted">${__("Host Unit")}: ${frappe.utils.escape_html(plan.host_unit)} | ${__("Donor(s)")}: ${frappe.utils.escape_html(plan.donor_units.join(", "))}</p>`,
							},
						],
						primary_action_label: __("Assemble Frankenstein Kit"),
						primary_action() {
							frappe.call({
								method: "av_rental.api.assemble_frankenstein_unit",
								args: { host_unit: plan.host_unit, donor_units: plan.donor_units },
								freeze: true,
								callback(r2) {
									if (!r2.exc) {
										d.hide();
										frappe.show_alert({ message: __("Assembled Frankenstein unit {0}", [plan.host_unit]), indicator: "green" });
										frappe.set_route("Form", "Rental Unit", plan.host_unit);
									}
								},
							});
						},
					});
					d.show();
				},
			});
		});

		if (frm.doc.is_frankenstein) {
			frm.add_custom_button(__("Restore to Home Units"), () => {
				frappe.confirm(
					__("Return all borrowed sub-components on {0} back to their home units?", [frm.doc.name]),
					() => {
						frappe.call({
							method: "av_rental.api.restore_frankenstein_unit",
							args: { frankenstein_unit: frm.doc.name },
							freeze: true,
							callback(res) {
								if (!res.exc) {
									frappe.show_alert({ message: __("Components returned to home units"), indicator: "green" });
									frm.reload_doc();
								}
							},
						});
					}
				);
			}).addClass("btn-primary");
		}
	},
});
