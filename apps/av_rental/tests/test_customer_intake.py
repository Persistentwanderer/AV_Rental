"""Offline tests for public intake validation, matching, uploads and AI parsing."""

from __future__ import annotations

import json
import unittest
from unittest.mock import Mock

from av_rental import customer_intake_rules as rules


def _payload(**overrides):
    data = {
        "legal_name": "Harbour Lights Festival CLG",
        "trading_name": "Harbour Lights",
        "cro_number": "123456",
        "vat_number": "IE6388047V",
        "billing_line1": "1 Dock Road",
        "billing_city": "Galway",
        "billing_country": "Ireland",
        "delivery_same_as_billing": 1,
        "accounts_name": "Aoife Brennan",
        "accounts_email": "accounts@harbourlights.ie",
        "accounts_phone": "+353 91 000000",
        "payment_terms_requested": "30 days",
        "heard_about": "Festival or event",
        "gdpr_consent": 1,
        "production_contacts": [
            {"contact_name": "Sam Reid", "production_role": "Gaffer", "email": "gaffer@harbourlights.ie"}
        ],
        "coi_insurer": "Example Insurance",
        "coi_policy_number": "POL-99",
        "coi_coverage_limit": 6500000,
        "coi_expiry_date": "2027-06-01",
    }
    data.update(overrides)
    return data


class IntakeRulesTest(unittest.TestCase):
    def test_irish_and_eu_vat_formats(self):
        self.assertEqual(rules.validate_vat("ie 6388047v"), "IE6388047V")
        self.assertEqual(rules.validate_vat("DE123456789"), "DE123456789")
        self.assertEqual(rules.validate_vat("FRXX123456789"), "FRXX123456789")
        with self.assertRaises(rules.IntakeError):
            rules.validate_vat("IE123")
        with self.assertRaises(rules.IntakeError):
            rules.validate_vat("1234567T")
        with self.assertRaises(rules.IntakeError):
            rules.validate_vat("US123456789")

    def test_public_payload_requires_gdpr_and_rejects_honeypot(self):
        cleaned = rules.validate_intake_payload(_payload())
        self.assertEqual(cleaned["vat_number"], "IE6388047V")
        self.assertEqual(cleaned["delivery_city"], "Galway")
        with self.assertRaises(rules.IntakeError):
            rules.validate_intake_payload(_payload(gdpr_consent=0))
        with self.assertRaises(rules.IntakeError):
            rules.validate_intake_payload(_payload(website="http://spam.test"))
        with self.assertRaises(rules.IntakeError):
            rules.validate_intake_payload(_payload(apply_for_credit=1, requested_credit_limit=""))

    def test_upload_magic_bytes_and_size(self):
        pdf = b"%PDF-1.4 test"
        self.assertEqual(rules.validate_upload("coi.pdf", pdf)["ext"], ".pdf")
        self.assertEqual(rules.detect_upload(b"\xff\xd8\xff\xe0" + b"\x00" * 8), ".jpg")
        self.assertIsNone(rules.detect_upload(b"<svg></svg>"))
        with self.assertRaises(rules.IntakeError):
            rules.validate_upload("note.pdf", b"<html>nope</html>")
        with self.assertRaises(rules.IntakeError):
            rules.validate_upload("big.pdf", b"%PDF" + b"a" * (rules.MAX_UPLOAD_BYTES + 1))

    def test_match_prefers_vat_then_cro_then_domain(self):
        customers = [
            {"name": "CUST-VAT", "tax_id": "IE6388047V", "av_cro_number": "1", "email_id": "a@other.ie"},
            {"name": "CUST-CRO", "tax_id": "", "av_cro_number": "123456", "email_id": "b@other.ie"},
            {"name": "CUST-DOM", "tax_id": "", "av_cro_number": "", "email_id": "desk@harbourlights.ie"},
        ]
        vat = rules.match_customer("IE6388047V", "123456", "accounts@harbourlights.ie", customers)
        self.assertEqual(vat["customer"], "CUST-VAT")
        cro = rules.match_customer("", "123456", "accounts@harbourlights.ie", customers)
        self.assertEqual(cro["customer"], "CUST-CRO")
        domain = rules.match_customer("", "", "accounts@harbourlights.ie", customers)
        self.assertEqual(domain["customer"], "CUST-DOM")
        generic = rules.match_customer("", "", "pat@gmail.com", [
            {"name": "CUST-G", "tax_id": "", "email_id": "other@gmail.com"}
        ])
        self.assertIsNone(generic)
        ambiguous = rules.match_customer("IE6388047V", "", "", [
            {"name": "A", "tax_id": "IE6388047V"},
            {"name": "B", "tax_id": "IE6388047V"},
        ])
        self.assertTrue(ambiguous["ambiguous"])

    def test_ai_parser_accepts_schema_and_rejects_approval(self):
        parsed = rules.parse_ai_output({
            "intake": {
                "legal_name": "North Quay Pictures",
                "vat_number": "IE6388047V",
                "accounts_email": "hello@northquay.ie",
                "coi_insurer": "Cover Ltd",
                "coi_policy_number": "PX-1",
                "coi_expiry_date": "2027-01-31",
            },
            "enquiry": {
                "enquiry_kind": "Rental",
                "company_name": "North Quay Pictures",
                "starts_on": "2027-02-01",
                "ends_on": "2027-02-03",
            },
        })
        self.assertEqual(parsed["intake"]["legal_name"], "North Quay Pictures")
        self.assertEqual(parsed["enquiry"]["enquiry_kind"], "Rental")
        with self.assertRaises(rules.IntakeError):
            rules.parse_ai_output({"intake": {"legal_name": "X"}, "approved": True})
        with self.assertRaises(rules.IntakeError):
            rules.parse_ai_output({"intake": {"status": "Approved"}})
        with self.assertRaises(rules.IntakeError):
            rules.parse_ai_output("not-json")

    def test_ai_url_allows_local_openai_compatible_servers(self):
        self.assertEqual(
            rules.chat_completions_url("http://127.0.0.1:11434/v1"),
            "http://127.0.0.1:11434/v1/chat/completions",
        )
        self.assertEqual(
            rules.chat_completions_url("http://127.0.0.1:8080"),
            "http://127.0.0.1:8080/v1/chat/completions",
        )
        with self.assertRaises(rules.IntakeError):
            rules.validate_ai_base_url("file:///etc/passwd")
        with self.assertRaises(rules.IntakeError):
            rules.validate_ai_base_url("http://user:pass@127.0.0.1:11434")

    def test_redaction_and_rate_limit_and_coi_windows(self):
        redacted = rules.redact_text("Mail accounts@harbourlights.ie VAT IE6388047V phone +353 91 000000")
        self.assertNotIn("harbourlights.ie", redacted)
        self.assertNotIn("IE6388047V", redacted)
        self.assertTrue(rules.rate_limit_exceeded(8, 8))
        self.assertFalse(rules.rate_limit_exceeded(7, 8))
        self.assertEqual(rules.coi_reminder_due("2027-01-31", "2027-01-01"), 30)
        self.assertEqual(rules.coi_reminder_due("2026-12-01", "2026-12-31"), -1)
        self.assertIsNone(rules.coi_reminder_due("2027-06-01", "2026-12-31"))

    def test_enquiry_dates_and_kind(self):
        cleaned = rules.validate_enquiry_payload({
            "enquiry_kind": "Crew",
            "company_name": "Harbour Lights",
            "contact_name": "Sam",
            "contact_email": "sam@harbourlights.ie",
            "starts_on": "2027-03-01",
            "ends_on": "2027-03-02",
            "gdpr_consent": 1,
        })
        self.assertEqual(cleaned["enquiry_kind"], "Crew")
        with self.assertRaises(rules.IntakeError):
            rules.validate_enquiry_payload({
                "enquiry_kind": "Rental",
                "company_name": "Harbour Lights",
                "contact_name": "Sam",
                "contact_email": "sam@harbourlights.ie",
                "starts_on": "2027-03-03",
                "ends_on": "2027-03-02",
                "gdpr_consent": 1,
            })


class IntakeAIClientTest(unittest.TestCase):
    def test_mocked_chat_completions_round_trip(self):
        body = {
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "intake": {"legal_name": "Mock Films", "vat_number": "IE6388047V"},
                        "enquiry": None,
                    })
                }
            }]
        }
        response = Mock()
        response.status = 200
        response.read.return_value = json.dumps(body).encode()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        captured = {}

        def opener(request, timeout=45):
            captured["url"] = request.full_url
            captured["body"] = json.loads(request.data.decode())
            captured["timeout"] = timeout
            return response

        raw = rules.call_chat_completions(
            "http://127.0.0.1:11434/v1", "llama3.2", "Please open an account for Mock Films", opener=opener
        )
        parsed = rules.parse_ai_output(raw)
        self.assertEqual(parsed["intake"]["legal_name"], "Mock Films")
        self.assertEqual(captured["url"], "http://127.0.0.1:11434/v1/chat/completions")
        self.assertEqual(captured["body"]["model"], "llama3.2")


if __name__ == "__main__":
    unittest.main()
