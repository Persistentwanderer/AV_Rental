from collections import defaultdict

import frappe
from frappe.model.document import Document

from av_rental import assemblies, barcodes, catalog_products, compliance


class RentalUnit(Document):
    def validate(self):
        self.rfid_tag = (self.rfid_tag or "").strip().upper() or None
        self.unit_code = (self.unit_code or self.serial_no or "").strip().upper()
        self.serial_no = (self.serial_no or self.unit_code).strip().upper()
        if not self.unit_barcode:
            self.unit_barcode = barcodes.generate_serial_barcode(self.serial_no)

        template_roles = self._template_roles()
        if not self.components and template_roles:
            for spec in template_roles:
                count = int(spec.get("qty") or 1)
                rcode = (spec.get("role_code") or "").strip().upper()
                for idx in range(1, count + 1):
                    suffix = f"{rcode}{idx}" if count > 1 else rcode
                    comp_serial = f"{self.serial_no}-{suffix}"
                    self.append(
                        "components",
                        {
                            "role_code": rcode,
                            "component_role": spec.get("component_role") or rcode,
                            "component_serial_no": comp_serial,
                            "component_barcode": barcodes.generate_component_barcode(
                                self.serial_no, rcode, index=idx
                            ),
                            "home_unit": self.unit_code,
                            "condition": assemblies.COMP_OPERATIONAL,
                            "is_critical": int(spec.get("is_critical", 1)),
                            "notes": spec.get("notes") or "",
                        },
                    )

        seen_role_idx: dict[str, int] = defaultdict(int)
        for row in self.components or []:
            row.role_code = (row.role_code or "").strip().upper()
            seen_role_idx[row.role_code] += 1
            if not row.home_unit:
                row.home_unit = self.unit_code
            if not row.component_barcode:
                row.component_barcode = barcodes.generate_component_barcode(
                    self.serial_no, row.role_code, index=seen_role_idx[row.role_code]
                )

        health = assemblies.evaluate_unit_health(
            {
                "unit_code": self.unit_code,
                "status": self.status,
                "components": [row.as_dict() for row in (self.components or [])],
            },
            required_roles=template_roles or None,
        )
        self.status = health["status"]
        self.is_frankenstein = 1 if health["is_frankenstein"] else 0
        self.frankenstein_summary = health["provenance_summary"]

        if self.last_inspection_date and not self.next_inspection_due:
            due = compliance.compute_next_inspection_due(
                self.last_inspection_date,
                int(self.inspection_interval_days or 180),
            )
            if due:
                self.next_inspection_due = due.isoformat()
        insp = compliance.evaluate_unit_inspection(
            {
                "unit_code": self.unit_code,
                "inspection_type": self.inspection_type,
                "last_inspection_date": self.last_inspection_date,
                "inspection_interval_days": self.inspection_interval_days,
                "next_inspection_due": self.next_inspection_due,
                "inspection_status": self.inspection_status,
            }
        )
        self.inspection_status = insp["status"]
        if self.status == assemblies.UNIT_STATUS_RETIRED:
            return
        if self.inspection_status == compliance.INSPECTION_FAILED or self.seal_status == compliance.SEAL_BROKEN:
            self.status = assemblies.UNIT_STATUS_QUARANTINED
        # A component swap cannot clear a failed checklist. Only a later pass of
        # the same template can do so. Tickets remain independent dispatch holds.
        latest = {}
        if not self.is_new():
            for record in frappe.get_all(
                "Bench QC Record", filters={"rental_unit": self.name},
                fields=["template", "passed"], order_by="creation desc, name desc",
            ):
                latest.setdefault(record.template, record.passed)
        if any(not passed for passed in latest.values()):
            self.status = assemblies.UNIT_STATUS_QUARANTINED

    def _template_roles(self) -> list[dict]:
        if not self.item_code:
            return []
        prod_ref = None
        if frappe.db.exists("DocType", "Item") and frappe.get_meta("Item").has_field("av_product_reference"):
            prod_ref = frappe.db.get_value("Item", self.item_code, "av_product_reference")
        code = prod_ref or self.item_code
        if code and frappe.db.exists("Gear Product Reference", code):
            rows = frappe.get_all(
                "Gear Product Assembly",
                filters={"parent": code, "parenttype": "Gear Product Reference"},
                fields=["role_code", "component_role", "qty", "is_critical", "is_serialized", "notes"],
                order_by="idx asc",
            )
            if rows:
                return rows
        return catalog_products.assembly_template(code)
