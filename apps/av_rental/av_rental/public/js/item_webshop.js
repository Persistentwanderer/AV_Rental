// {% include "av_rental/public/js/qr_labels.js" %}
frappe.ui.form.on("Item", {
	refresh(frm) {
		const refs = [];
		if (frm.doc.av_product_url) {
			refs.push(`<a href="${frappe.utils.escape_html(frm.doc.av_product_url)}" target="_blank" rel="noopener">${__("Product page URL")}</a>`);
		}
		if (frm.doc.av_image_source_url) {
			refs.push(`<a href="${frappe.utils.escape_html(frm.doc.av_image_source_url)}" target="_blank" rel="noopener">${__("Image source URL")}</a>`);
		}
		if (refs.length) frm.dashboard.set_headline_alert(refs.join(" &nbsp;|&nbsp; "), "blue");
		if (!frm.is_new()) frm.add_custom_button(__("QR Labels"), () => rental_qr_labels(frm.doctype, [frm.doc.name]));
		if (!frm.is_new()) frm.add_custom_button(__("Zebra Labels"), () => {
			frappe.call("av_rental.desk_tools.zebra_labels", {doctype:frm.doctype, name:frm.doc.name}).then(r => {
				if (!r.message) return;
				const link = document.createElement("a");
				link.href = URL.createObjectURL(new Blob([r.message], {type:"text/plain"}));
				link.download = "rental-labels.zpl";
				link.click();
				setTimeout(() => URL.revokeObjectURL(link.href), 5000);
			});
		});
		if (frm.is_new() || !frappe.model.can_write("Gear Product Reference")) return;
		frm.add_custom_button(__("Webshop Settings"), async () => {
			const products = await frappe.db.get_list("Gear Product Reference", {
				filters:{linked_item:frm.doc.name}, fields:["name","published_online","featured_online","online_rate"],
				limit:2,
			});
			if (products.length !== 1) {
				return frappe.set_route("List", "Gear Product Reference", {linked_item:frm.doc.name});
			}
			const product = products[0];
			frappe.prompt([
				{fieldname:"published_online", fieldtype:"Check", label:__("Published Online"), default:product.published_online},
				{fieldname:"featured_online", fieldtype:"Check", label:__("Featured Online"), default:product.featured_online},
				{fieldname:"online_rate", fieldtype:"Currency", label:__("Online Rate"), default:product.online_rate},
			], values => frappe.db.set_value("Gear Product Reference", product.name, values)
				.then(() => frappe.show_alert(__("Saved"))), __("Webshop Settings"));
		});
	},
});
