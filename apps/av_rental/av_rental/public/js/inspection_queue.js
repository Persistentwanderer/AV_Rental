frappe.listview_settings["Rental Unit"] = {
	add_fields: ["inspection_type", "inspection_status", "next_inspection_due", "status"],
	onload(list) {
		list.page.add_inner_button(__("Inspections Due"), () => {
			frappe.set_route("List", "Rental Unit", {next_inspection_due:["<=", frappe.datetime.get_today()]});
		});
		if (!frappe.model.can_write("Rental Unit")) return;
		list.page.add_actions_menu_item(__("Record Safety Inspection"), () => {
			const units = list.get_checked_items();
			if (!units.length || units.length > 50) return frappe.msgprint(__("Choose 1 to 50 units"));
			const fields = [];
			units.forEach((unit, i) => {
				fields.push({fieldtype:"Section Break", label:frappe.utils.escape_html(unit.name)});
				fields.push({fieldname:"result_"+i, fieldtype:"Select", label:frappe.utils.escape_html(unit.inspection_type || __("Inspection Type")),
					options:"\nPass\nFail", reqd:1});
				fields.push({fieldname:"notes_"+i, fieldtype:"Small Text", label:__("Inspection Evidence"), reqd:1});
			});
			frappe.prompt(fields, values => {
				const inspections = units.map((unit, i) => ({unit:unit.name, inspection_type:unit.inspection_type,
					passed:Number(values["result_"+i] === "Pass"), notes:values["notes_"+i]}));
				frappe.call({method:"av_rental.operations.record_due_inspections", args:{inspections}, freeze:true,
					callback:r => { if (r.message) list.refresh(); }});
			}, __("Record Safety Inspection"));
		});
		if (!frappe.model.can_create("Bench QC Record")) return;
		list.page.add_actions_menu_item(__("Inspect Selected Units"), () => {
			const units = list.get_checked_items().map(row => row.name);
			if (!units.length || units.length > 50) return frappe.msgprint(__("Choose 1 to 50 units"));
			frappe.prompt([{fieldname:"template", fieldtype:"Link", options:"Bench QC Template",
				label:__("Bench QC Template"), reqd:1}], async ({template}) => {
				const doc = await frappe.db.get_doc("Bench QC Template", template);
				const fields = [];
				units.forEach((unit, i) => {
					fields.push({fieldtype:"Section Break", label:frappe.utils.escape_html(unit)});
					doc.items.forEach((item, j) => fields.push({
						fieldname:`result_${i}_${j}`, fieldtype:"Select", label:frappe.utils.escape_html(item.label),
						options:"\nPass\nFail", reqd:1,
					}));
					fields.push({fieldname:"notes_"+i, fieldtype:"Small Text", label:__("Inspection Evidence"), reqd:1});
				});
				frappe.prompt(fields, values => {
					const inspections = units.map((unit, i) => ({unit, notes:values["notes_"+i],
						results:doc.items.map((row,j) => ({code:row.code, passed:Number(values[`result_${i}_${j}`] === "Pass")}))}));
					frappe.call({method:"av_rental.operations.inspect_batch", args:{template, inspections},
						freeze:true, callback:r => {
							if (!r.message) return;
							list.refresh();
							frappe.msgprint(__("Quarantined units: {0}", [r.message.filter(row => row.auto_quarantined).length]));
						}});
				}, __("Inspect Selected Units"));
			});
		});
	},
};
