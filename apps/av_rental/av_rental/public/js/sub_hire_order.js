frappe.ui.form.on("Sub Hire Order", {
	refresh(frm) {
		frm.add_custom_button(__("Pick Rental House"), () => pick_rental_house(frm));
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
		frappe.db.get_value("Partner Rental House", frm.doc.partner_rental_house, ["supplier", "phone", "email", "address"], (r) => {
			if (r && r.supplier && !frm.doc.supplier) {
				frm.set_value("supplier", r.supplier);
			}
		});
	},
});

function pick_rental_house(frm) {
	const dialog = new frappe.ui.Dialog({
		title: __("Rental House Directory"),
		fields: [
			{ fieldname: "country", fieldtype: "Data", label: __("Country") },
			{ fieldname: "city", fieldtype: "Data", label: __("City") },
			{ fieldname: "category", fieldtype: "Data", label: __("Category") },
			{ fieldname: "brand", fieldtype: "Data", label: __("Brand") },
			{ fieldname: "results", fieldtype: "HTML" },
		],
		primary_action_label: __("Search"),
		primary_action() {
			frappe.call({
				method: "av_rental.rental_houses.list_rental_houses",
				args: {
					country: dialog.get_value("country"),
					city: dialog.get_value("city"),
					category: dialog.get_value("category"),
					brand: dialog.get_value("brand"),
					active_only: 1,
				},
				callback(res) {
					const rows = (res.message && res.message.houses) || [];
					const wrap = dialog.fields_dict.results.$wrapper;
					wrap.empty();
					if (!rows.length) {
						wrap.append($("<p>").text(__("No rental houses match these filters.")));
						return;
					}
					const table = $("<table class='table table-bordered table-condensed'>");
					const head = $("<tr>");
					[__("Partner Rental House"), __("Country"), __("City"), __("Phone"), __("Categories")].forEach((label) => {
						head.append($("<th>").text(label));
					});
					table.append($("<thead>").append(head));
					const body = $("<tbody>");
					rows.slice(0, 40).forEach((row) => {
						const tr = $("<tr>").css("cursor", "pointer");
						[row.partner_name, row.country, row.city, row.phone, row.categories].forEach((value) => {
							tr.append($("<td>").text(value || ""));
						});
						tr.on("click", () => {
							frm.set_value("partner_rental_house", row.name);
							if (row.supplier) {
								frm.set_value("supplier", row.supplier);
							}
							dialog.hide();
						});
						body.append(tr);
					});
					table.append(body);
					wrap.append(table);
				},
			});
		},
	});
	dialog.show();
	dialog.get_primary_action().click();
}
