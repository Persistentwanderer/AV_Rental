frappe.ui.form.on("Supplier Lease Agreement", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		frm.add_custom_button(__("Create Period Purchase Order"), () => {
			frappe.call({
				method: "av_rental.api.create_purchase_order_from_lease",
				args: { lease_agreement: frm.doc.name },
				freeze: true,
				callback(res) {
					if (!res.exc && res.message && res.message.purchase_order) {
						frappe.show_alert({
							message: __("Draft PO {0} created", [res.message.purchase_order]),
							indicator: "green",
						});
						frappe.set_route("Form", "Purchase Order", res.message.purchase_order);
					}
				},
			});
		});
	},
	partner_rental_house(frm) {
		if (!frm.doc.partner_rental_house) {
			return;
		}
		frappe.db.get_value("Partner Rental House", frm.doc.partner_rental_house, ["supplier"], (r) => {
			if (r && r.supplier && !frm.doc.supplier) {
				frm.set_value("supplier", r.supplier);
			}
		});
	},
	end_date(frm) {
		frm.set_value("open_ended", frm.doc.end_date ? 0 : 1);
	},
});
