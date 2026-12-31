#!/usr/bin/env python3
"""Exercise the local official validation engine against generated valid and invalid fixtures."""
import argparse
from pathlib import Path
import runpy
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "apps/av_rental"), str(root / "apps/av_rental/tests")]

from av_rental.invoice_exchange import xrechnung
from test_p2 import invoice_fixture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()
    validate = runpy.run_path(str(root / "scripts/validate-xrechnung.py"))["validate"]
    with tempfile.TemporaryDirectory() as work:
        invoice = Path(work) / "invoice.xml"
        xml = xrechnung(*invoice_fixture())
        invoice.write_text(xml)
        validate(invoice, args.jar, args.config)
        for changed in (xml.replace("238.00</cbc:PayableAmount>", "237.99</cbc:PayableAmount>"),
                        xml.replace("cbc:InvoiceTypeCode", "cbc:UnknownType")):
            invoice.write_text(changed)
            try:
                validate(invoice, args.jar, args.config)
            except ValueError as exc:
                if "KoSIT rejected" not in str(exc):
                    raise
            else:
                raise RuntimeError("Invalid fixture was accepted")
        print("PASS UBL schema and EN 16931 negative controls")


if __name__ == "__main__":
    main()
