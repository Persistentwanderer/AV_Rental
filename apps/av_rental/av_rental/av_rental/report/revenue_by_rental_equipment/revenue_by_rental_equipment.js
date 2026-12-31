frappe.query_reports["Revenue by Rental Equipment"] = {
	filters: [
		{fieldname:"company", fieldtype:"Link", options:"Company", label:__("Company"), default:frappe.defaults.get_user_default("Company")},
		{fieldname:"from_date", fieldtype:"Date", label:__("From"), default:frappe.datetime.add_days(frappe.datetime.get_today(), -29), reqd:1},
		{fieldname:"to_date", fieldtype:"Date", label:__("To"), default:frappe.datetime.get_today(), reqd:1},
		{fieldname:"item_code", fieldtype:"Link", options:"Item", label:__("Item")},
		{fieldname:"av_gear_item_type", fieldtype:"Link", options:"Gear Item Type", label:__("Gear Item Type")},
		{fieldname:"item_group", fieldtype:"Link", options:"Item Group", label:__("Item Group")},
		{fieldname:"brand", fieldtype:"Link", options:"Brand", label:__("Brand")},
		{fieldname:"in_stock", fieldtype:"Check", label:__("In Stock")},
		{fieldname:"view", fieldtype:"Select", label:__("View"), options:["List","Data"], default:"List"},
		{fieldname:"chart_type", fieldtype:"Select", label:__("Chart Type"), options:["Bar","Line"], default:"Bar"},
		...["series_one","series_two"].map((fieldname,i) => ({
			fieldname, fieldtype:"Select", label:i ? __("Second Series") : __("First Series"),
			default:i ? "sub_cost" : "revenue", options:[
				{value:"revenue",label:__("Revenue")},{value:"sub_cost",label:__("Sub-Hire Cost")},
				{value:"repair_cost",label:__("Repair Cost")},{value:"planned_days",label:__("Planned Unit-Days")},
				{value:"sub_days",label:__("Sub-Hire Unit-Days")},{value:"repair_days",label:__("Repair Unit-Days")},
			],
		})),
	],
	get_datatable_options(options) {
		return {...options, checkboxColumn:true};
	},
	onload(report) {
		[[__("Today"),0,0],[__("Past 30 Days"),-29,0],[__("Next 30 Days"),0,29]].forEach(([label,a,b]) => {
			report.page.add_inner_button(label, () => {
				const day = frappe.datetime.get_today();
				report.set_filter_value({from_date:frappe.datetime.add_days(day,a),to_date:frappe.datetime.add_days(day,b)});
			}, __("Date Range"));
		});
		if (!frappe.model.can_export("Rental Project")) return;
		report.page.add_inner_button(__("Export Selected"), () => {
			const rows = report.datatable && report.get_checked_items();
			if (!rows || !rows.length) return frappe.msgprint(__("Select rows to export"));
			const columns = report.columns.filter(c => c.fieldname);
			const fields = columns.map((col,i) => ({fieldname:"c"+i,fieldtype:"Check",label:col.label,default:1}));
			frappe.prompt(fields, values => {
				const selected = columns.filter((col,i) => values["c"+i]);
				if (!selected.length) return frappe.msgprint(__("Select columns to export"));
				function cell(value) {
					let s = String(value ?? "");
					if (typeof value !== "number" && /^\s*[=+@-]/.test(s)) s = "'" + s;
					return '"' + s.replaceAll('"','""') + '"';
				}
				const records = [selected.map(c => c.label), ...rows.map(r => selected.map(c => r[c.fieldname]))];
				const csv = records.map(r => r.map(cell).join(",")).join("\r\n");
				const link = document.createElement("a");
				link.href = URL.createObjectURL(new Blob([csv], {type:"text/csv;charset=utf-8"}));
				link.download = "equipment-revenue.csv";
				link.click();
				setTimeout(() => URL.revokeObjectURL(link.href), 5000);
			}, __("Columns"), __("Export"));
		});
	},
};
