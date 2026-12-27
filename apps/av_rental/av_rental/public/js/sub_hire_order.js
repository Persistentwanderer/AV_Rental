frappe.ui.form.on("Sub Hire Order", {
	refresh(frm) {
		if (frm.is_new() || frm.doc.purchase_order) {
			return;
		}
		frm.add_custom_button(__("Create Purchase Order"), () => {
			frappe.call({
				method: "av_rental.api.create_purchase_order_from_sub_hire",
				args: { sub_hire_order: frm.doc.name },
				freeze: true,
				callback(res) {
					if (!res.exc && res.message && res.message.purchase_order) {
						frappe.show_alert({ message: __("Draft PO {0} created", [res.message.purchase_order]), indicator: "green" });
						frappe.set_route("Form", "Purchase Order", res.message.purchase_order);
					}
				},
			});
		});
	},
});
