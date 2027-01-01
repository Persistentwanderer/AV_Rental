frappe.ui.form.on("Gear Brand Template", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		frm.add_custom_button(__("Create ERPNext Item"), () => {
			const type_options = (frm.doc.supported_types || []).map((r) => r.item_type).filter(Boolean);
			if (!type_options.length) {
				frappe.msgprint(__("Add at least one Supported Gear Item Type first."));
				return;
			}
			frappe.prompt(
				[
					{
						fieldname: "item_type",
						fieldtype: "Select",
						label: __("Gear Item Type"),
						options: type_options.join("\n"),
						default: type_options[0],
						reqd: 1,
					},
					{
						fieldname: "model_name",
						fieldtype: "Data",
						label: __("Model Name"),
						description: __("e.g. LS 600d Pro, 087NW Wind-Up, Titan Tube FP1"),
						reqd: 1,
					},
					{
						fieldname: "item_code",
						fieldtype: "Data",
						label: __("Custom Item Code (optional)"),
					},
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.create_item_from_brand_template",
						args: {
							brand_template: frm.doc.name,
							item_type: values.item_type,
							model_name: values.model_name,
							item_code: values.item_code || "",
						},
						freeze: true,
						callback(res) {
							if (!res.exc && res.message && res.message.item_code) {
								frappe.show_alert({
									message: __("Created Item {0}", [res.message.item_code]),
									indicator: "green",
								});
								frappe.set_route("Form", "Item", res.message.item_code);
							}
						},
					});
				},
				__("Create Item from {0} Template", [frm.doc.brand]),
				__("Create")
			);
		});
		frm.add_custom_button(__("View Brand Items"), () => {
			frappe.set_route("List", "Item", { brand: frm.doc.brand });
		});
	},
});
