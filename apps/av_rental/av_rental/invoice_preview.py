"""Read-only electronic invoice preview. No raw invoices or seller mappings sent to Desk."""
from datetime import date
from decimal import InvalidOperation
import json
from pathlib import Path
import subprocess
import sys

from av_rental import invoice_exchange as exchange
from av_rental.invoice_validator import PROFILES, assessment, unavailable


def blocked(message):
    return assessment([dict(code="Mapping", severity="error", message=message)])


def preview(invoice, seller, buyer):
    """Validate three separate representations of the same saved invoice."""
    try:
        _, rate, _ = exchange.review(invoice, preview=True)
        if rate <= 0:
            raise ValueError("Select a single positive standard VAT rate. Exemption mappings are unsupported.")
        if not seller:
            raise ValueError("Configure av_invoice_exports for this company (einvoice or xrechnung).")
        if not buyer:
            raise ValueError("Select a billing address linked to this customer.")
        if not seller.get("country") or seller["country"] != buyer.get("country"):
            raise ValueError("The preview mapping supports domestic invoices only.")
        if invoice.get("service_date"):
            date.fromisoformat(str(invoice["service_date"]))
    except (ValueError, KeyError, TypeError, InvalidOperation) as exc:
        return {key: blocked(str(exc)) for key in PROFILES}

    results, documents = {}, {}
    for key in PROFILES:
        try:
            xml = (exchange.facturx(invoice, seller, buyer) if key == "facturx"
                   else exchange.ubl(invoice, seller, buyer, key))
            if len(xml.encode()) > 5_000_000:
                raise ValueError("Invoice XML exceeds the 5 MB preview limit.")
            documents[key] = xml
        except (ValueError, KeyError, TypeError, InvalidOperation) as exc:
            results[key] = blocked(str(exc))
    if documents:
        results.update(validate_documents(documents))
    return {key: results[key] for key in PROFILES}


def validate_documents(documents):
    # Isolate native Saxon/C state from threaded web workers. No disk copies of invoices.
    try:
        run = subprocess.run(
            [sys.executable, "-I", str(Path(__file__).with_name("invoice_validator.py"))],
            input=json.dumps(documents), capture_output=True, text=True, timeout=30, check=True,
        )
        output = json.loads(run.stdout)
        if not isinstance(output, dict):
            output = {}
    except (OSError, ValueError, subprocess.SubprocessError):
        output = {}
    results = {}
    for key in documents:
        result = output.get(key)
        if (not isinstance(result, dict) or result.get("status") not in ("passed", "failed", "warning")
                or not isinstance(result.get("issues"), list) or not isinstance(result.get("total"), int)
                or (result["status"] == "passed") != (result["total"] == 0 and not result["issues"])):
            result = unavailable()
        results[key] = result
    return results
