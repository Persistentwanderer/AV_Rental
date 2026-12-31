frappe.ui.form.on("Sub Hire Order", {
	refresh(frm) {
		frm.add_custom_button(__("Rental House Directory"), () => {
			frappe.set_route("query-report", "Rental House Directory", {
				operating_status: "Active",
				record_kind: "Directory",
			});
		});
		if (frm.is_new()) {
			return;
		}
		if (frm.doc.google_maps_url) {
			frm.add_custom_button(__("Open Partner in Maps"), () => {
				window.open(frm.doc.google_maps_url, "_blank", "noopener");
			});
		}
		frm.add_custom_button(__("Optimize Pickup Route"), () => {
			frappe.call({
				method: "av_rental.api.plan_sub_hire_route",
				args: { sub_hire_names: [frm.doc.name] },
				freeze: true,
				callback(res) {
					const plan = res.message && res.message.route_plan;
					if (plan && plan.google_maps_route_url) {
						frappe.msgprint(
							__("Total {0} km ({1} min trip). <a href=\"{2}\" target=\"_blank\" rel=\"noopener\">Open Route in Google Maps</a>", [
								plan.total_distance_km,
								plan.total_trip_minutes,
								plan.google_maps_route_url,
							]),
							__("Sub-Rental Pickup Route"),
						);
					}
				},
			});
		});
		if (frm.doc.purchase_order) {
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
	partner_rental_house(frm) {
		if (!frm.doc.partner_rental_house) {
			return;
		}
		frappe.call({
			method: "av_rental.rental_house_api.get_partner_supplier",
			args: { partner_name: frm.doc.partner_rental_house },
			callback(res) {
				const supplier = res.message && res.message.supplier;
				if (supplier && frm.doc.supplier !== supplier) {
					frm.set_value("supplier", supplier);
				}
			},
		});
	},
});
