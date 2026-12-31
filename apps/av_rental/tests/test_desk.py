"""Desk calculations and customer-visible text."""
import unittest

from av_rental import pricing, quotes


class DeskTests(unittest.TestCase):
    def test_project_margin_counts_each_cost_once(self):
        order = dict(qty=2, supplier_rate=10, needed_from="2030-01-01", needed_until="2030-01-03")
        shift = dict(status="Confirmed", day_rate=20, start_at="2030-01-01 20:00:00", end_at="2030-01-02 04:00:00")
        result = pricing.projected_profit(
            dict(grand_total=100, project_cost=15), [order, dict(order, status="Cancelled")],
            [dict(repair_cost=5)], [shift, dict(shift, status="Declined"),
                                    dict(shift, status="Penciled", end_at="2030-01-02 20:01:00")])
        self.assertEqual(result, dict(crew_cost=60, subhire_cost=30, project_cost=15, repair_cost=5,
                                      expected_revenue=100, total_cost=110, projected_margin=-10))

    def test_only_external_copy_reaches_quotes_and_contracts(self):
        line = dict(name="L", item_code="LAMP", qty=2, item_name="Lamp", gear_list="Truck",
                    internal_remarks="staff only", external_remarks="<b>Included</b>")
        payload = quotes.build_quote_payload({}, [], [line], {})
        self.assertNotIn("staff only", str(payload))
        self.assertEqual(payload["lines"][0]["external_remarks"], "<b>Included</b>")
        for output in (quotes.render_contract_html({}, payload), quotes.quotation_description("Truck", line, 1)):
            self.assertIn("&lt;b&gt;Included&lt;/b&gt;", output)
            self.assertNotIn("staff only", output)
        changed = quotes.build_quote_payload({}, [], [dict(line, external_remarks="Changed")], {})
        self.assertNotEqual(quotes.revision(payload), quotes.revision(changed))

    def test_reader_preserves_order_and_rejects_malformed_bursts(self):
        from av_rental.barcodes import reader_tags
        self.assertEqual(reader_tags([" epc-2 ", "EPC1", "EPC-2"]), ["EPC-2", "EPC1"])
        for bad in (None, [], "abc", [" "], ["abc", 1], ["a\nb"], ["x"]*501, ["x"*141]):
            with self.assertRaises(ValueError):
                reader_tags(bad)
