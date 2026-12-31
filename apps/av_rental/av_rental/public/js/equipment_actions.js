// {% include "av_rental/public/js/qr_labels.js" %}
function rental_equipment_actions(source) {
	const settings = frappe.listview_settings[source] ||= {};
	const original = settings.onload;
	settings.onload = function(list) {
		original?.call(this, list);
		const selected = () => list.get_checked_items().map(row => row.name);
		list.page.add_actions_menu_item(__("QR Labels"), () => rental_qr_labels(source, selected()));
		if (!frappe.model.can_create("Rental Line")) return;
		list.page.add_actions_menu_item(__("Add to Gear List"), () => {
			const products = selected();
			if (!products.length) return;
			frappe.prompt([
				{fieldname: "gear_list", label: __("Gear List"), fieldtype: "Link", options: "Gear List", reqd: 1},
				{fieldname: "qty", label: __("Qty"), fieldtype: "Float", default: 1, reqd: 1},
			], values => frappe.call({
				method: "av_rental.operations.add_products", args: {...values, products, source}, freeze: true,
				callback: r => { if (!r.exc) frappe.set_route("Form", "Gear List", values.gear_list); },
			}), __("Add to Gear List"));
		});
	};
}
