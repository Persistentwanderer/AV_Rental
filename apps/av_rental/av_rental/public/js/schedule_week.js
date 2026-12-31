// Shared by the two standard Desk pages via Frappe's render_include.
function rental_week(wrapper, mine) {
	const page = frappe.ui.make_app_page({parent:wrapper, single_column:true,
		title:mine ? __("My Rental Schedule") : __("Project Timeline")});
	const today = frappe.datetime.get_today();
	const add = frappe.datetime.add_days;
	const start = page.add_field({fieldname:"start", fieldtype:"Date", label:__("From Date"),
		default:today, change:() => refresh()});
	page.add_inner_button(__("Previous week"), () => start.set_value(add(start.get_value() || today, -7)));
	page.add_inner_button(__("Today"), () => start.set_value(frappe.datetime.get_today()));
	page.add_inner_button(__("Next week"), () => start.set_value(add(start.get_value() || today, 7)));
	page.add_inner_button(__("Refresh"), () => refresh());
	if (!mine) page.add_inner_button(__("Rental Project"), () => frappe.set_route("List", "Rental Project"));
	const host = $("<div>").css({overflowX:"auto",padding:"16px"}).appendTo(page.main);
	let revision = 0;
	async function refresh() {
		const current = ++revision;
		const date = start.get_value() || frappe.datetime.get_today();
		const {message:rows} = await frappe.call("av_rental.desk_tools.schedule_week",
			{start:date, view:mine ? "mine" : "projects"});
		if (!rows || revision !== current) return;
		const grid = $("<div>").addClass("av-week").css({display:"grid",minWidth:"780px",
			gridTemplateColumns:"repeat(7,minmax(0,1fr))",gap:"6px"}).appendTo(host.empty());
		for (let i=0; i<7; i++) {
			const day = add(date,i);
			$("<strong>").text(frappe.datetime.str_to_user(day)).css({textAlign:"center",padding:"8px",
				background:day === frappe.datetime.get_today() ? "var(--blue-100)" : "var(--control-bg)"}).appendTo(grid);
		}
		if (!rows.length) $("<p>").text(__("No bookings this week")).appendTo(host);
		rows.forEach((row,index) => {
			const title = mine ? [row.role,row.rental_project,__(row.status)] : [row.project_title,__(row.project_status)];
			const dates = [row.start_at || row.planned_start,row.end_at || row.planned_end];
			const bar = $('<button type="button">').addClass("btn btn-default av-booking")
				.css({gridColumn:(row.offset+1)+" / span "+row.days,gridRow:index+2,textAlign:"left",
					whiteSpace:"normal",height:"auto",overflowWrap:"anywhere",padding:"8px",
					borderLeft:"4px solid var(--blue-500)"})
				.on("click", () => frappe.set_route("Form", mine ? "Rental Crew Assignment" : "Rental Project", row.name))
				.appendTo(grid);
			$("<b>").text(title.join(" · ")).appendTo(bar);
			$("<div>").addClass("small").text(dates.map(d=>d.slice(0,16)).join(" – ")).appendTo(bar);
		});
	}
	wrapper.refresh_week = refresh;
}
