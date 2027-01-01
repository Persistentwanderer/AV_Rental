// {% include "av_rental/public/js/scan_dialog.js" %}
frappe.pages["rental-scanner"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({parent:wrapper, title:__("Mobile Scanner"), single_column:true});
	const host = $("<div>").css({maxWidth:"480px",margin:"auto",padding:"20px"}).appendTo(page.main);
	const list = frappe.ui.form.make_control({
		parent:host, render_input:true,
		df:{fieldname:"gear_list",fieldtype:"Link",options:"Gear List",label:__("Gear List"),reqd:1},
	});
	const status = $("<p>").attr("role","status").appendTo(host);
	$('<button type="button" class="btn btn-primary btn-block av-scan-start">')
		.text(__("Scan Checkout / Check-In")).css("min-height","48px").appendTo(host)
		.on("click", async () => {
			const name = list.get_value();
			if (!name) return list.set_focus();
			const {message:row} = await frappe.db.get_value("Gear List", name, ["name","list_name"]);
			if (!row?.name || list.get_value() !== name) return;
			status.empty();
			open_rental_scanner(row.name, row.list_name, () => status.text(__("Action completed")+" · "+row.name));
		});
};
