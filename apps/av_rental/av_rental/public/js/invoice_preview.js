// Attach to the standard print sidebar. No changes to the printed document or PDF.
(() => {
	const page = frappe.pages["print"];
	const original = page.on_page_load;
	page.on_page_load = function (wrapper) {
		original.call(this, wrapper);
		const sidebar = wrapper.page.sidebar;
		let revision = 0;
		let timer;
		function clear() {
			revision++;
			clearTimeout(timer);
			sidebar.find(".av-invoice-validation").remove();
		}
		$(wrapper).on("hide", clear).on("show", () => {
			clear();
			const [, doctype, ...path] = frappe.get_route();
			if (doctype !== "Sales Invoice" ||
				!["System Manager","Accounts Manager","Accounts User"].some(r => frappe.user.has_role(r))) return;
			const invoice = path.join("/");
			const current = revision;
			frappe.model.with_doc(doctype, invoice, () => {
				if (current !== revision) return;
				const doc = frappe.get_doc(doctype, invoice);
				if (!doc || doc.docstatus === 2 || doc.av_exclude_accounting_export ||
					!frappe.model.can_print(doctype)) return;
				const panel = $("<section>").addClass("av-invoice-validation")
					.css({padding:"10px 0", borderBottom:"1px solid var(--border-color)",overflowWrap:"anywhere"})
					.prependTo(sidebar);
				$("<strong>").text(__("Electronic Invoice Validation")).appendTo(panel);
				if (doc.__unsaved) {
					$("<p>").text(__("Save the invoice before validation.")).appendTo(panel);
					return;
				}
				if (doc.docstatus === 0) $("<div>").addClass("text-muted").text(__("Saved draft")).appendTo(panel);
				const profiles = {
					ubl23:["UBL 2.3", __("Invoice XML schema")],
					facturx:["ZUGFeRD / Factur-X", __("EN 16931 XML only. PDF/A-3 packaging is unchecked.")],
					peppol:["Peppol BIS 3.0", __("UBL 2.1 schema, EN 16931 and Peppol billing rules")],
				};
				const states = {passed:__("Passed"), warning:__("Warnings"), failed:__("Failed"),
					unavailable:__("Validation unavailable")};
				const colors = {passed:"green", warning:"orange", failed:"red", unavailable:"gray"};
				const rows = {};
				for (const [id,[title,description]] of Object.entries(profiles)) {
					const box = $("<details>").attr("data-profile",id).css("margin","10px 0").appendTo(panel);
					const summary = $("<summary>").css("cursor","pointer").text(title+" ").appendTo(box);
					const badge = $("<span>").appendTo(summary);
					$("<div>").addClass("small text-muted").text(description).appendTo(box);
					rows[id] = {badge,body:$("<div>").addClass("small").appendTo(box)};
				}
				function input(label,type) {
					const group = $("<label>").css({display:"block",margin:"8px 0"}).text(label).appendTo(panel);
					return $("<input>").attr({type,maxlength:140}).addClass("form-control input-sm").appendTo(group);
				}
				const reference = input(__("Buyer Reference"),"text");
				const service = input(__("Service Date"),"date");
				const button = $('<button type="button" class="btn btn-xs btn-default">')
					.text(__("Recheck")).appendTo(panel);
				function show(results) {
					for (const [id,{badge,body}] of Object.entries(rows)) {
						const result = results?.[id];
						const state = result?.status || "unavailable";
						badge.attr("class","indicator-pill "+colors[state]).text(states[state]);
						body.empty();
						if (state === "unavailable") $("<p>").text(__("Check the validator installation or reload the invoice.")).appendTo(body);
						for (const issue of result?.issues || []) {
							const item = $("<p>").css("margin","6px 0").appendTo(body);
							$("<b>").text(issue.code+" ").appendTo(item);
							$("<span>").text(issue.message).appendTo(item);
						}
						if (result?.total > result?.issues?.length) {
							$("<p>").text(__("Showing {0} of {1} findings", [result.issues.length,result.total])).appendTo(body);
						}
					}
				}
				function refresh(delay) {
					clearTimeout(timer);
					const token = ++revision;
					for (const {badge,body} of Object.values(rows)) {
						body.empty();
						badge.attr("class","text-muted").text(__("Checking…"));
					}
					button.prop("disabled",true);
					timer = setTimeout(async () => {
						try {
							const {message} = await frappe.call("av_rental.desk_tools.validate_invoice",
								{invoice, modified:doc.modified, buyer_reference:reference.val(),service_date:service.val()});
							if (token === revision) show(message);
						} catch (_) {
							if (token === revision) show(null);
						} finally {
							if (token === revision) button.prop("disabled",false);
						}
					}, delay);
				}
				reference.add(service).on("input", () => refresh(550));
				button.on("click", () => refresh(0));
				refresh(0);
			});
		});
	};
})();
