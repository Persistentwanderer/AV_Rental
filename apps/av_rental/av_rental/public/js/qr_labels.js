// A new window must open within the click gesture on mobile browsers.
async function rental_qr_labels(source, names) {
	if (!names.length) return;
	const win = window.open("", "_blank", "width=900,height=700");
	if (!win) return frappe.msgprint(__("Popup blocked — allow popups to print barcode labels."));
	win.opener = null;
	try {
		const {message} = await frappe.call("av_rental.desk_tools.qr_labels", {source,names});
		if (!message || win.closed) return;
		const doc = win.document;
		doc.title = __("QR Labels");
		const print = doc.createElement("button");
		print.textContent = __("Print Labels");
		print.onclick = () => win.print();
		doc.body.append(print);
		const style = doc.createElement("style");
		style.textContent = "figure{display:inline-grid;break-inside:avoid;text-align:center;justify-items:center;margin:8px;font:12px sans-serif;max-width:52mm;overflow-wrap:anywhere}button{display:block}@media print{button{display:none}}";
		doc.head.append(style);
		for (const label of message) {
			const figure = doc.createElement("figure");
			const image = doc.createElement("img");
			image.alt = label.code;
			image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(label.svg);
			figure.append(image);
			const caption = doc.createElement("figcaption");
			caption.textContent = [label.label,label.sublabel].filter(Boolean).join(" · ");
			figure.append(caption);
			doc.body.append(figure);
		}
	} catch (error) {
		win.close();
		throw error;
	}
}
