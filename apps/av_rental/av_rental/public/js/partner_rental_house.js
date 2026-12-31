frappe.ui.form.on("Partner Rental House", {
	refresh(frm) {
		frm.add_custom_button(__("Rental House Directory"), () => {
			frappe.set_route("query-report", "Rental House Directory");
		});
		if (frm.doc.supplier) {
			frm.add_custom_button(__("Open Supplier"), () => {
				frappe.set_route("Form", "Supplier", frm.doc.supplier);
			});
		}
		if (!frm.is_new() && (frm.doc.address || frm.doc.latitude)) {
			frm.add_custom_button(__("Open in Google Maps"), () => {
				const q = frm.doc.latitude && frm.doc.longitude
					? `${frm.doc.latitude},${frm.doc.longitude}`
					: frm.doc.address;
				window.open(`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(q)}`, "_blank", "noopener");
			});
		}
	},
});
