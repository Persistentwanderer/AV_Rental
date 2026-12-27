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
	onload(report) {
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
