// {% include "av_rental/public/js/schedule_week.js" %}
frappe.pages["my-rental-schedule"].on_page_load = wrapper => rental_week(wrapper, true);
frappe.pages["my-rental-schedule"].on_page_show = wrapper => wrapper.refresh_week();
