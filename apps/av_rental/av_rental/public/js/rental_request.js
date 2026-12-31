frappe.ui.form.on("Rental Request", {
	refresh(frm) {
		frm.disable_save();
		if (frm.is_new() || frm.doc.rental_hold) return;
		frm.add_custom_button(__("Create 2nd Hold"), () => frappe.prompt([
			{fieldname:"customer", fieldtype:"Link", options:"Customer", label:__("Customer"), reqd:1},
			{fieldname:"company", fieldtype:"Link", options:"Company", label:__("Company"), reqd:1},
			{fieldname:"warehouse", fieldtype:"Link", options:"Warehouse", label:__("Warehouse"), reqd:1},
		], values => frappe.call({
			method:"av_rental.operations.request_hold", args:{request:frm.doc.name, ...values}, freeze:true,
			callback:r => { if (r.message) frappe.set_route("Form", "Rental Hold", r.message); },
		}), __("Verify customer and warehouse")));
	},
});
