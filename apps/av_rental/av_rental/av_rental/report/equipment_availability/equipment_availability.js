const AV_RENTAL_CATEGORIES = [
	"",
	"Camera Bodies",
	"Cinema Lenses",
	"Camera Rigging & Cages",
	"Viewfinders & Eyepieces",
	"Camera Support & Movement",
	"Camera Control & FIZ",
	"Matte Boxes & Filtration",
	"Camera Media & Power",
	"DIT, Timecode & Comms",
	"Drones & Aerial Systems",
	"Video & Monitoring",
	"Lighting",
	"Lighting Control & Modifiers",
	"Grip & Support",
	"Power & Distribution",
	"Audio",
	"Atmospherics & FX",
	"Catering & Craft Services",
	"Location & Production Support",
	"Consumables",
];

frappe.query_reports["Equipment Availability"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("From"),
			fieldtype: "Datetime",
			reqd: 1,
			default: `${frappe.datetime.now_date()} 08:00:00`,
		},
		{
			fieldname: "to_date",
			label: __("To"),
			fieldtype: "Datetime",
			reqd: 1,
			default: `${frappe.datetime.add_days(frappe.datetime.now_date(), 7)} 18:00:00`,
		},
		{
			fieldname: "category",
			label: __("Department / Category"),
			fieldtype: "Select",
			options: AV_RENTAL_CATEGORIES.join("\n"),
		},
		{
			fieldname: "gear_item_type",
			label: __("Gear Item Type"),
			fieldtype: "Link",
			options: "Gear Item Type",
		},
		{
			fieldname: "brand",
			label: __("Brand"),
			fieldtype: "Link",
			options: "Brand",
		},
		{ fieldname: "item_code", label: __("Item"), fieldtype: "Link", options: "Item" },
		{ fieldname: "warehouse", label: __("Warehouse"), fieldtype: "Link", options: "Warehouse" },
		{ fieldname: "include_drafts", label: __("Include Draft Projects"), fieldtype: "Check", default: 0 },
		{ fieldname: "include_holds", label: __("Include 1st Holds"), fieldtype: "Check", default: 1 },
		{ fieldname: "shortages_only", label: __("Shortages Only"), fieldtype: "Check", default: 0 },
	],
	formatter(value, row, column, data, default_formatter) {
		const formatted = default_formatter(value, row, column, data);
		if (!data || column.fieldname !== "shortage_incl_holds_qty" || !(data.shortage_incl_holds_qty > 0) ||
			!["Sub Hire Order", "Stock Entry"].some(dt => frappe.model.can_create(dt)) &&
			!frappe.model.can_write("Rental Line")) return formatted;
		const code = frappe.utils.escape_html(data.item_code);
		return `<button type="button" class="btn btn-xs btn-danger av-shortage" data-sku="${code}"
			data-qty="${Number(data.shortage_incl_holds_qty)}">${__("Resolve")} · ${Number(data.shortage_incl_holds_qty)}</button>`;
	},
	onload(report) {
		$(report.page.wrapper).off("click.avResolution").on("click.avResolution", ".av-shortage", function () {
			resolve_rental_shortage(report, this.dataset.sku, Number(this.dataset.qty));
		});
		const presets = [
			["All", "", 0],
			["Camera", "Camera Bodies", 0],
			["Lenses", "Cinema Lenses", 0],
			["Lighting", "Lighting", 0],
			["Grip", "Grip & Support", 0],
			["Drones", "Drones & Aerial Systems", 0],
			["Catering", "Catering & Craft Services", 0],
			["Shortages Only", "", 1],
		];
		presets.forEach(([label, category, shortages]) => {
			report.page.add_inner_button(__(label), () => {
				report.set_filter_value("category", category);
				report.set_filter_value("shortages_only", shortages);
				report.refresh();
			}, __("Quick Views"));
		});
	},
};

function resolve_rental_shortage(report, original, qty) {
	const actions = [];
	if (frappe.model.can_create("Sub Hire Order")) actions.push({value:"hire", label:__("Sub Hire Order")});
	if (frappe.model.can_create("Sub Hire RFQ")) actions.push({value:"rfq", label:__("Compare suppliers")});
	if (frappe.model.can_create("Stock Entry")) actions.push({value:"transfer", label:__("Material Transfer")});
	if (frappe.model.can_write("Rental Line")) actions.push({value:"swap", label:__("Substitute")});
	if (!actions.length) return;
	const dialog = new frappe.ui.Dialog({
		title: __("Resolve") + " · " + frappe.utils.escape_html(original),
		fields: [
			{fieldname:"method", fieldtype:"Select", label:__("Action"), options:actions, default:actions[0].value, reqd:1},
			{fieldname:"qty", fieldtype:"Float", label:__("Qty"), default:qty, depends_on:"eval:doc.method!=='swap'"},
			{fieldname:"source", fieldtype:"Link", label:__("Source Warehouse"), options:"Warehouse", depends_on:"eval:doc.method==='transfer'"},
			{fieldname:"target", fieldtype:"Link", label:__("Target Warehouse"), options:"Warehouse",
				default:report.get_filter_value("warehouse"), depends_on:"eval:doc.method==='transfer'"},
			{fieldname:"line", fieldtype:"Link", label:__("Rental Line"), options:"Rental Line",
				get_query:()=>({filters:{item_code:original}}), depends_on:"eval:doc.method==='swap'"},
			{fieldname:"replacement", fieldtype:"Link", label:__("Substitute"), options:"Item",
				get_query:()=>({filters:{is_stock_item:1, disabled:0}}), depends_on:"eval:doc.method==='swap'"},
		],
		primary_action_label: __("Continue"),
		primary_action(v) {
			if (v.method === "swap") {
				if (!v.line || !v.replacement) return frappe.msgprint(__("Select a line and replacement"));
				frappe.call("av_rental.operations.substitute", {line:v.line, original, replacement:v.replacement}).then(() => {
					dialog.hide();
					report.refresh();
				});
				return;
			}
			if (!(v.qty > 0)) return frappe.msgprint(__("Enter a positive quantity"));
			if (v.method === "hire" || v.method === "rfq") {
				dialog.hide();
				frappe.new_doc(v.method === "rfq" ? "Sub Hire RFQ" : "Sub Hire Order", {item_code:original, qty:v.qty,
					needed_from:report.get_filter_value("from_date"), needed_until:report.get_filter_value("to_date")});
			} else if (v.method === "transfer") {
				if (!v.source || !v.target || v.source === v.target) return frappe.msgprint(__("Choose two different warehouses"));
				dialog.hide();
				frappe.new_doc("Stock Entry", {stock_entry_type:"Material Transfer"}, doc => {
					const item = frappe.model.add_child(doc, "Stock Entry Detail", "items");
					Object.assign(item, {item_code:original, qty:v.qty, s_warehouse:v.source, t_warehouse:v.target});
				});
			}
		},
	});
	dialog.show();
}
