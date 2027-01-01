frappe.ui.form.on("AV Rental Settings", {
	refresh(frm) {
		if (!frm.doc.power_profile_confirmed) {
			frappe.prompt(
				[
					{
						fieldname: "profile",
						fieldtype: "Select",
						label: __("Power Profile"),
						options: "France/EU\nIreland/UK\nUS",
						default: frm.doc.power_profile || "France/EU",
						reqd: 1,
					},
					{
						fieldname: "long_run_standard",
						fieldtype: "Select",
						label: __("Long Run Standard"),
						options: "P17\nMarechal",
						default: frm.doc.long_run_standard || "P17",
						reqd: 1,
					},
					{
						fieldname: "domestic_max_watts",
						fieldtype: "Float",
						label: __("Domestic Band Max Watts"),
						default: frm.doc.domestic_max_watts || 2300,
					},
					{
						fieldname: "band_16_max_watts",
						fieldtype: "Float",
						label: __("16 A Band Max Watts"),
						default: frm.doc.band_16_max_watts || 3680,
					},
					{
						fieldname: "band_32_max_watts",
						fieldtype: "Float",
						label: __("32 A Band Max Watts"),
						default: frm.doc.band_32_max_watts || 7360,
					},
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.apply_power_profile",
						args: values,
						callback: () => frm.reload_doc(),
					});
				},
				__("Power Connector Standard"),
			);
		}
		frm.add_custom_button(__("Stock Starter Preset"), () => {
			frappe.prompt(
				[
					{
						fieldname: "preset",
						fieldtype: "Select",
						label: __("Preset"),
						options: "camera_house\nlighting_grip\nfull_production",
						reqd: 1,
					},
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.apply_workshop_preset",
						args: { preset: values.preset },
						callback: (r) => {
							frappe.msgprint(__("Stocked {0} SKU(s) in workshop.", [r.message?.stocked_count || 0]));
							frm.reload_doc();
						},
					});
				},
				__("Workshop Onboarding Preset"),
			);
		});
		frm.add_custom_button(__("Open Warehouse Day Board"), () => {
			frappe.set_route("warehouse-day-board");
		});
		frm.add_custom_button(__("Reorder Warehouse Statuses"), () => {
			const rows = (frm.doc.warehouse_statuses || []).map((r, idx) => ({
				status_name: r.status_name,
				display_order: r.display_order || idx + 1,
				color: r.color || "gray",
				is_locked: r.is_locked ? 1 : 0,
				allowed_next_statuses: r.allowed_next_statuses || "",
			}));
			frappe.prompt(
				[
					{
						fieldname: "statuses_json",
						fieldtype: "Code",
						options: "JSON",
						label: __("Warehouse Statuses JSON"),
						default: JSON.stringify(rows, null, 2),
						reqd: 1,
					},
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.save_warehouse_statuses",
						args: { statuses: values.statuses_json },
						freeze: true,
						callback(res) {
							if (!res.exc) {
								frappe.show_alert({ message: __("Warehouse statuses saved"), indicator: "green" });
								frm.reload_doc();
							}
						},
					});
				},
				__("Reorder Warehouse Statuses"),
				__("Save")
			);
		});
	},
});
