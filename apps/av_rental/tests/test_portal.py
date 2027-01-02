"""Portal data must be current, project-scoped and separate from the signed quote."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import unittest

from av_rental import domain, portal_rules


class PortalTests(unittest.TestCase):
    start = datetime(2027, 1, 1, 10)
    end = datetime(2027, 1, 1, 12)
    appointment = dict(rental_project="P1", status="Active", show_on_portal=1,
                       pickup_window_start=start, pickup_window_end=end)

    def test_appointment_boundaries(self):
        def window(at):
            return portal_rules.pickup_window(self.appointment, "P1", "P1", at)
        self.assertFalse(window(self.start - timedelta(seconds=1))["current"])
        self.assertTrue(window(self.start)["current"])
        self.assertTrue(window(self.end - timedelta(seconds=1))["current"])
        self.assertIsNone(window(self.end))
        self.assertIsNone(window(self.end + timedelta(seconds=1)))

    def test_no_unpublished_signed_or_other_project_passes(self):
        for change in (dict(status="Cancelled"), dict(status="Expired"), dict(status="Picked Up"),
                       dict(signed_at=self.start), dict(signed_by="Alex"), dict(signature_svg="data"),
                       dict(pickup_window_start=None), dict(pickup_window_end=self.start),
                       dict(pickup_window_end=None), dict(show_on_portal=0), dict(rental_project="P2")):
            with self.subTest(change=change):
                row = dict(self.appointment, **change)
                self.assertIsNone(portal_rules.pickup_window(row, "P1", "P1", self.start))
        for other in (None, "P2"):
            self.assertIsNone(portal_rules.pickup_window(self.appointment, "P1", other, self.start))

    def test_former_signer_and_closed_projects_have_no_live_services(self):
        project = dict(project_status="Confirmed", primary_client_email="  Client@Example.com ")
        self.assertTrue(portal_rules.current_contact(project, "client@example.com"))
        for email in ("", None, "old@example.com"):
            self.assertFalse(portal_rules.current_contact(project, email))
        for status in ("Closed", "Cancelled", ""):
            self.assertFalse(portal_rules.current_contact(dict(project, project_status=status), "client@example.com"))

    def test_pdf_envelope_and_private_submission_roles(self):
        content = b"%PDF-1.4\n%%EOF\n"
        self.assertEqual(portal_rules.certificate_pdf(dict(ext=".pdf", content=content)), content)
        for invalid in (None, dict(ext=".png", content=b"image"), dict(ext=".pdf", content=b"%PDF-1.4"),
                        dict(ext=".pdf", content=b"bad%%EOF"), dict(ext=".pdf", content=content + b"bad")):
            with self.assertRaises(domain.DomainError):
                portal_rules.certificate_pdf(invalid)
        path = Path(__file__).parents[1] / "av_rental/av_rental/doctype/rental_insurance_submission"
        meta = json.loads((path / "rental_insurance_submission.json").read_text())
        self.assertEqual({p["role"] for p in meta["permissions"]}, {"Rental Manager", "System Manager"})
        for p in meta["permissions"]:
            self.assertFalse(any(p.get(k) for k in ("create", "delete", "export", "share")))
        self.assertTrue(all(f.get("read_only") for f in meta["fields"]))
