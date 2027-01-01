// Shared scanner. A batch always stays bound to its original list and request ID.
function open_rental_scanner(gear_list, list_name, on_commit) {
	const soundKey = "av-scan-sound:" + frappe.session.user;
	let sound = false;
	try { sound = localStorage.getItem(soundKey) === "1"; } catch (_) {}
	function feedback(ok) {
		if (sound) frappe.utils.play_sound(ok ? "submit" : "error");
	}
	const rfid = ["System Manager","Rental Manager","Warehouse Technician"].some(role => frappe.user.has_role(role));
	const scanned = [];
	let pending = 0;
	const requestId = crypto.randomUUID();
	const dialog = new frappe.ui.Dialog({
		title: __("Scan Checkout / Check-In — {0}", [list_name]),
		size: "large",
		// The default delayed focus on the mode selector can interrupt a scan.
		no_focus_on_show: true,
		fields: [
			{
				fieldname: "mode",
				fieldtype: "Select",
				label: __("Scan Action"),
				options: "issue\nreturn\nfound\nmissing",
				default: "issue",
				reqd: 1,
			},
			{ fieldname: "scan_buffer", fieldtype: "HTML" },
			{ fieldname:"sound", fieldtype:"Check", label:__("Scan sounds"), default:Number(sound) },
			{ fieldname:"rfid", fieldtype:"Button", label:__("Read RFID tags"), hidden:!rfid },
			{ fieldname: "camera_btn", fieldtype: "Button", label: __("Camera QR / Barcode Scan") },
			{ fieldname: "reason", fieldtype: "Small Text", label: __("Batch Reason"), default: __("Scanner batch on {0}", [list_name]) },
			{ fieldname: "operators_html", fieldtype: "HTML" },
			{ fieldname: "results_html", fieldtype: "HTML" },
		],
		primary_action_label: __("Commit Scan Batch"),
		primary_action(values) {
			if (pending) return;
			if (!scanned.length) {
				frappe.msgprint(__("Scan at least one item before committing."));
				return;
			}
			frappe.call({
				method: "av_rental.api.commit_scan_batch",
				args: {
					gear_list,
					mode: values.mode,
					scans: scanned,
					request_id: requestId,
					reason: values.reason || "",
				},
				freeze: true,
				callback(res) {
					if (!res.exc) {
						frappe.show_alert({ message: __("Committed {0} scanned item(s)", [scanned.length]), indicator: "green" });
						dialog.hide();
						on_commit();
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
		wrapper.css("overflow-x","auto").html(`<table class="table table-bordered table-condensed" style="margin-top:8px;">
			<thead><tr><th>#</th><th>${__("Item")}</th><th>${__("Serial / Component")}</th><th>${__("Qty")}</th><th>${__("Status / Frankenstein")}</th></tr></thead>
			<tbody>${rows}</tbody>
		</table>`);
	}

	function handle_scan(raw_code) {
		const code = (raw_code || "").trim();
		if (!code) {
			return;
		}
		pending++;
		dialog.get_primary_btn().prop("disabled", true);
		frappe.call({
			method: "av_rental.api.resolve_scan",
			always() {
				if (--pending === 0) dialog.get_primary_btn().prop("disabled", false);
			},
			args: { code, gear_list },
			callback(res) {
				if (res.exc || !res.message) {
					return;
				}
				const payload = res.message;
				if (!payload.ok) {
					feedback(false);
					frappe.show_alert({ message: frappe.utils.escape_html(payload.error || __("Scan failed")), indicator: "red" });
					return;
				}
				if (!stage([{...payload.unit, serial_no:payload.serial_no, item_code:payload.item_code,
					rental_line:payload.line.rental_line, warning:payload.warning}])) return;
				if (payload.warning) {
					frappe.show_alert({ message: frappe.utils.escape_html(payload.warning), indicator: "orange" });
				} else {
					frappe.show_alert({ message: __("Scanned {0}", [frappe.utils.escape_html(payload.serial_no || payload.item_code)]), indicator: "green" });
				}
			},
		});
	}

	function stage(rows) {
		// Validate the entire burst before adding anything to this batch.
		const seen = new Set(scanned.map(row => row.serial_no).filter(Boolean));
		const batch = [];
		for (const row of rows) {
			if (row.serial_no && seen.has(row.serial_no)) {
				feedback(false);
				frappe.show_alert({message:__("Serial already staged"),indicator:"orange"});
				return false;
			}
			seen.add(row.serial_no);
			const seal = row.sealed ? window.prompt(__("Tamper Seal Number")+" · "+row.serial_no) : "";
			if (seal === null) return false;
			batch.push({seal_number:seal, rental_line:row.rental_line, item_code:row.item_code,
				serial_no:row.serial_no || "", qty:1, warning:row.warning || "",
				frankenstein_summary:row.is_frankenstein ? row.frankenstein_summary : ""});
		}
		scanned.push(...batch);
		feedback(!batch.some(row => row.warning));
		render();
		return true;
	}

	dialog.fields_dict.sound.$input.on("change", function () {
		sound = this.checked;
		try { localStorage.setItem(soundKey, sound ? "1" : "0"); } catch (_) {}
	});
	if (rfid) dialog.fields_dict.rfid.$input.on("click", () => {
		frappe.prompt([{fieldname:"tags", fieldtype:"Small Text", label:__("RFID tags, one per line"), reqd:1}],
			({tags}) => frappe.call({method:"av_rental.api.rfid_gate_scan",freeze:true,
				args:{gear_list,tags:tags.split(/[\n,]+/).map(x=>x.trim()).filter(Boolean)},
				callback:({message}) => {
					if (!message) return;
					if (message.unknown.length) {
						feedback(false);
						return frappe.msgprint(__("Unknown RFID tags: {0}", [frappe.utils.escape_html(message.unknown.join(", "))]));
					}
					stage(message.matched);
				},
			}), __("Read RFID tags"), __("Review"));
	});
	// A keyboard wedge can start the next barcode immediately after Enter.
	// Keep the transient buffer out of Frappe's asynchronous Data control updates.
	const buffer = dialog.fields_dict.scan_buffer.$wrapper;
	const inputId = "av-scan-" + requestId;
	$("<label>").attr("for", inputId).text(__("Scan Barcode / Serial / Item (USB Scanner or Enter)")).appendTo(buffer);
	const input = $("<input>", {
		id: inputId, type: "text", class: "form-control", autocomplete: "off",
		"data-fieldname": "scan_input", spellcheck: false,
	}).appendTo(buffer);
	$("<div>").addClass("help-box small text-muted")
		.text(__("Works with USB/Bluetooth keyboard-wedge scanners or click Camera Scan below.")).appendTo(buffer);
	input.on("keydown", (evt) => {
		if (evt.key === "Enter") {
			evt.preventDefault();
			evt.stopPropagation();
			const code = evt.currentTarget.value;
			evt.currentTarget.value = "";
			handle_scan(code);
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

	function presence(leave) {
		const host = dialog.fields_dict.operators_html.$wrapper;
		frappe.call({
			method:"av_rental.desk_tools.scan_presence", quiet:true,
			args:{gear_list, mode:leave ? "leave" : (dialog.fields_dict.mode.$input.val() || "issue"), staged:scanned.length},
			callback:r => {
				if (leave || !r.message) return;
				host.empty().append($("<b>").text(__("Active Operators")));
				for (const op of r.message) {
					$("<div>").addClass("small av-operator").text([op.operator, op.mode,
						__("Staged: {0}", [op.staged])].join(" · ")).appendTo(host);
				}
			},
		});
	}
	render();
	dialog.$wrapper.one("shown.bs.modal", () => {
		input[0].focus();
	});
	dialog.show();
	presence(false);
	const heartbeat = setInterval(() => presence(false), 5000);
	dialog.$wrapper.one("hide.bs.modal", () => { clearInterval(heartbeat); presence(true); });
}
