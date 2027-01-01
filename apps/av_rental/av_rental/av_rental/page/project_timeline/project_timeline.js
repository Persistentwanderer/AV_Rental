// {% include "av_rental/public/js/schedule_week.js" %}
frappe.pages["project-timeline"].on_page_load = wrapper => rental_week(wrapper, false);
frappe.pages["project-timeline"].on_page_show = wrapper => wrapper.refresh_week();
