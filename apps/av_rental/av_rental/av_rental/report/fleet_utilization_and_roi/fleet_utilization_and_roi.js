frappe.query_reports["Fleet Utilization and ROI"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.add_days(frappe.datetime.get_today(), -90),
			reqd: 1,
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
			reqd: 1,
		},
		{
			fieldname: "category",
			label: __("Department / Category"),
			fieldtype: "Select",
			options: "\nCamera Bodies\nCinema Lenses\nCamera Rigging & Cages\nViewfinders & Eyepieces\nCamera Support & Movement\nCamera Control & FIZ\nMatte Boxes & Filtration\nCamera Media & Power\nDIT, Timecode & Comms\nDrones & Aerial Systems\nVideo & Monitoring\nLighting\nLighting Control & Modifiers\nGrip & Support\nPower & Distribution\nAudio\nAtmospherics & FX\nCatering & Craft Services\nLocation & Production Support\nConsumables",
		},
		{ fieldname: "brand", label: __("Brand"), fieldtype: "Link", options: "Brand" },
		{
			fieldname: "recommendation",
			label: __("Recommendation"),
			fieldtype: "Select",
			options: "\nBuy More (Frequent Sub-Hire)\nHigh Demand (>75%)\nHealthy\nUnderutilized (<20%)\nNo Stock / Sub-Hire Only",
		},
	],
	onload(report) {
		report.page.add_inner_button(__("Last 30 Days"), () => {
			report.set_filter_value("from_date", frappe.datetime.add_days(frappe.datetime.get_today(), -30));
			report.set_filter_value("to_date", frappe.datetime.get_today());
			report.refresh();
		});
		report.page.add_inner_button(__("Last 90 Days"), () => {
			report.set_filter_value("from_date", frappe.datetime.add_days(frappe.datetime.get_today(), -90));
			report.set_filter_value("to_date", frappe.datetime.get_today());
			report.refresh();
		});
		report.page.add_inner_button(__("Buy-More Candidates"), () => {
			report.set_filter_value("recommendation", "Buy More (Frequent Sub-Hire)");
			report.refresh();
		});
		report.page.add_inner_button(__("Underutilized"), () => {
			report.set_filter_value("recommendation", "Underutilized (<20%)");
			report.refresh();
		});
	},
};
