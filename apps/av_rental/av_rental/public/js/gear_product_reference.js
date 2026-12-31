frappe.ui.form.on("Gear Product Reference", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}
		if (frappe.user.has_role("Rental Manager") || frappe.user.has_role("System Manager")) {
			frm.add_custom_button(__("Fill in with AI"), () => frappe.prompt([
				{fieldname:"source", fieldtype:"Long Text", reqd:1, label:__("Manufacturer text for the local model")},
			], async ({source}) => {
				const {message} = await frappe.call({method:"av_rental.smart_tools.suggest_specs",
					args:{product:frm.doc.name,source},freeze:true});
				if (!message) return;
				const fields = Object.keys(message).filter(key => !frm.doc[key]).map(key => ({
					fieldname:key, label:__(frm.fields_dict[key].df.label), default:message[key],
					fieldtype:typeof message[key] === "number" ? "Float" : "Small Text",
				}));
				if (!fields.length) return frappe.msgprint(__("No empty fields to fill"));
				fields.push({fieldname:"verified",fieldtype:"Check",label:__("I checked the suggested specifications against the source"),reqd:1});
				frappe.prompt(fields, values => {
					if (!values.verified) return;
					delete values.verified;
					frm.set_value(values);
				}, __("Review suggestions before saving"));
			}));
		}
		if (frm.doc.linked_item) {
			frm.add_custom_button(__("Open ERPNext Item"), () => {
				frappe.set_route("Form", "Item", frm.doc.linked_item);
			});
		} else {
			frm.add_custom_button(__("Create ERPNext Item"), () => {
				frappe.call({
					method: "av_rental.api.create_item_from_product_reference",
					args: { product_code: frm.doc.name },
					freeze: true,
					callback(res) {
						if (!res.exc && res.message && res.message.item_code) {
							frappe.show_alert({
								message: __("Linked Item {0}", [res.message.item_code]),
								indicator: "green",
							});
							frm.reload_doc();
						}
					},
				});
			});
		}

		frm.add_custom_button(__("Create Gear Kit"), () => {
			frappe.call({
				method: "av_rental.api.create_kit_from_product_reference",
				args: { product_code: frm.doc.name },
				freeze: true,
				callback(res) {
					if (!res.exc && res.message && res.message.gear_kit) {
						frappe.show_alert({
							message: __("Gear Kit {0} ready", [res.message.gear_kit]),
							indicator: "green",
						});
						frappe.set_route("Form", "Gear Kit", res.message.gear_kit);
					}
				},
			});
		});

		frm.add_custom_button(__("Place Temporary Hold"), () => {
			frappe.prompt(
				[
					{
						fieldname: "customer",
						label: __("Customer"),
						fieldtype: "Link",
						options: "Customer",
						reqd: 1,
					},
					{
						fieldname: "qty",
						label: __("Quantity"),
						fieldtype: "Float",
						default: 1,
						reqd: 1,
					},
					{
						fieldname: "hold_start",
						label: __("Hold Start"),
						fieldtype: "Datetime",
						reqd: 1,
					},
					{
						fieldname: "hold_end",
						label: __("Hold End"),
						fieldtype: "Datetime",
						reqd: 1,
					},
					{
						fieldname: "hold_priority",
						label: __("Hold Priority"),
						fieldtype: "Select",
						options: "1st Hold\n2nd Hold",
						default: "1st Hold",
						reqd: 1,
					},
					{
						fieldname: "expires_in_hours",
						label: __("Hold Duration (Hours)"),
						fieldtype: "Float",
						default: 48,
						reqd: 1,
					},
				],
				(values) => {
					frappe.call({
						method: "av_rental.api.create_hold_from_product_reference",
						args: {
							product_code: frm.doc.name,
							customer: values.customer,
							qty: values.qty,
							hold_start: values.hold_start,
							hold_end: values.hold_end,
							hold_priority: values.hold_priority,
							expires_in_hours: values.expires_in_hours,
						},
						freeze: true,
						callback(res) {
							if (!res.exc && res.message && res.message.rental_hold) {
								frappe.show_alert({
									message: __("Rental Hold {0} placed", [res.message.rental_hold]),
									indicator: "green",
								});
								frappe.set_route("Form", "Rental Hold", res.message.rental_hold);
							}
						},
					});
				},
				__("Book Temporary Hold — {0}", [frm.doc.product_name]),
				__("Create Hold")
			);
		}).addClass("btn-primary");

		if (frm.doc.product_url) {
			frm.add_custom_button(__("Open Spec Sheet"), () => {
				window.open(frm.doc.product_url, "_blank", "noopener,noreferrer");
			});
		}

		frm.add_custom_button(__("View Same-Type Products"), () => {
			frappe.set_route("List", "Gear Product Reference", { item_type: frm.doc.item_type });
		});

		if (frm.doc.is_composite_unit) {
			frm.add_custom_button(__("Atomize Sub-Components"), () => {
				frappe.call({
					method: "av_rental.api.atomize_product_reference",
					args: { product_code: frm.doc.name },
					freeze: true,
					callback(res) {
						if (!res.exc && res.message) {
							frappe.show_alert({
								message: __("Atomized: {0} created, {1} linked", [
									(res.message.created || []).length,
									(res.message.existing || []).length,
								]),
								indicator: "green",
							});
							frm.reload_doc();
						}
					},
				});
			});
		}
	},
});
