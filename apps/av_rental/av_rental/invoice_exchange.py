"""Portable invoice drafts. Reject unsupported charges instead of dropping or estimating them."""
import csv
import io
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID
from xml.etree import ElementTree as ET

from av_rental.domain import parse_dt


def amount(value):
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def required(doc, key):
    value = str(doc.get(key) or "").strip()
    if not value:
        raise ValueError(f"Missing export field or mapping: {key}")
    return value


def review(invoice, *, preview=False):
    if invoice.get("docstatus") not in ((0, 1) if preview else (1,)):
        raise ValueError("Choose a saved draft or submitted invoice" if preview else "Choose a submitted invoice")
    if (invoice.get("is_return") or invoice.get("is_pos") or invoice.get("total_advance")
            or invoice.get("discount_amount") or invoice.get("write_off_amount")
            or invoice.get("rounding_adjustment") or not invoice.get("items")):
        raise ValueError("Choose an invoice with items and no returns, advances, POS payments, "
                         "rounding or invoice discounts")
    if len(invoice.get("payment_schedule") or []) > 1:
        raise ValueError("Multiple instalments require a separate mapping")
    for field in ("name", "currency", "customer_name", "posting_date", "due_date"):
        required(invoice, field)
    net = Decimal(0)
    for line in invoice["items"]:
        required(line, "item_code")
        qty, rate = Decimal(str(line["qty"])), Decimal(str(line["net_rate"]))
        subtotal = amount(line["net_amount"])
        if qty <= 0 or rate < 0 or amount(qty * rate) != subtotal:
            raise ValueError("Line quantity, rate and amount must reconcile")
        net += subtotal
    taxes = invoice.get("taxes") or []
    if len(taxes) > 1 or any(t.get("charge_type") != "On Net Total" or t.get("included_in_print_rate") for t in taxes):
        raise ValueError("Only a single tax-exclusive rate on net total is supported")
    percent = Decimal(str(taxes[0]["rate"] if taxes else 0))
    tax = amount(net * percent / 100)
    if (net <= 0 or percent < 0 or net != amount(invoice["net_total"]) or tax != amount(invoice["total_taxes_and_charges"])
            or net + tax != amount(invoice["grand_total"])):
        raise ValueError("Invoice totals do not reconcile to a single tax rate")
    return net, percent, tax


def _csv(records):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    for row in records:
        if any(re.match(r"^\s*[=+@-]", str(cell)) or "\x00" in str(cell) for cell in row):
            raise ValueError("Unsafe spreadsheet cell. Review the invoice text.")
        writer.writerow(row)
    return output.getvalue()


def _ledger_review(invoice, target, settings, issued, due, tax_code, vat, total_tax):
    """Prepare base-currency review rows. Never spread a tax residual between accounts."""
    customer = required(settings.get("customers", {}), required(invoice, "customer"))
    reference = required(invoice, "name")
    if Decimal(str(invoice.get("conversion_rate", 1))) != 1:
        raise ValueError("Ledger review requires a base currency invoice")
    if target == "sage":
        if len(customer) > 8 or len(reference) > 30 or not re.fullmatch(r"T(?:0|[1-9][0-9]?)", tax_code):
            raise ValueError("Check Sage account, invoice reference and tax code (T0 to T99)")
        rows = [["Transaction Type", "Account", "Nominal Code", "Department", "Date", "Reference",
                 "Details", "Net", "T/C", "Tax"]]
    else:
        rows = [["Account", "GL Acc", "Date", "External Reference", "Description", "Net Amt",
                 "VAT Code", "VAT Amt", "Line Total", "Currency", "Due Date"]]

    totals = {}
    for item in invoice["items"]:
        account = required(settings.get("accounts", {}), required(item, "income_account"))
        totals[account] = totals.get(account, Decimal(0)) + amount(item["net_amount"])

    allocated = Decimal(0)
    for account, net in totals.items():
        tax = amount(net * vat / 100)
        allocated += tax
        date = issued.strftime("%d/%m/%Y")
        description = f"Sales Invoice {reference}"
        if target == "sage":
            if len(account) > 8 or max(net, tax) >= 100000000:
                raise ValueError("Sage nominal code or amount exceeds the audit trail field size")
            rows.append(["SI", customer, account, "", date, reference, description, net, tax_code, tax])
        else:
            rows.append([customer, account, date, reference, description, net, tax_code, tax, net + tax,
                         invoice["currency"], due.strftime("%d/%m/%Y")])
    if allocated != total_tax:
        raise ValueError("VAT rounded by ledger account differs from the invoice. Review manually.")
    return _csv(rows)


def accounting_file(invoice, target, settings):
    _, vat, total_tax = review(invoice)
    if invoice["currency"] != required(settings, "currency"):
        raise ValueError("Choose a matching company and currency mapping")
    tax_code = required(settings.get("tax_codes", {}), format(vat.normalize(), "f"))
    customer = invoice["customer_name"]
    name = invoice["name"]
    issued, due = (parse_dt(invoice[field]) for field in ("posting_date", "due_date"))
    if target in ("sage", "accountsiq"):
        return _ledger_review(invoice, target, settings, issued, due, tax_code, vat, total_tax)
    if target == "quickbooks":
        rows = [["Invoice number", "Customer", "Invoice date", "Due date", "Product/Service", "Quantity",
                 "Item rate", "Item amount", "Item tax code"]]
        for r in invoice["items"]:
            rows.append([name, customer, issued.strftime("%d/%m/%Y"), due.strftime("%d/%m/%Y"),
                         r["item_code"], r["qty"], r["net_rate"], amount(r["net_amount"]), tax_code])
    elif target == "xero":
        rows = [["*ContactName", "EmailAddress", "POAddressLine1", "POAddressLine2", "POAddressLine3",
                 "POAddressLine4", "POCity", "PORegion", "POPostalCode", "POCountry", "*InvoiceNumber",
                 "Reference", "*InvoiceDate", "*DueDate", "InventoryItemCode", "*Description", "*Quantity",
                 "*UnitAmount", "Discount", "*AccountCode", "*TaxType", "TrackingName1", "TrackingOption1",
                 "TrackingName2", "TrackingOption2", "Currency", "BrandingTheme"]]
        for r in invoice["items"]:
            rows.append([customer, *([""] * 9), name, invoice.get("po_no") or "", issued.strftime("%m/%d/%Y"),
                         due.strftime("%m/%d/%Y"), r["item_code"], r.get("item_name") or r["item_code"],
                         r["qty"], r["net_rate"], "", required(settings.get("accounts", {}), r["income_account"]),
                         tax_code, "", "", "", "", invoice["currency"], ""])
    elif target == "exact":
        account = str(UUID(required(settings.get("customers", {}), invoice["customer"])))
        payload = dict(OrderedBy=account, InvoiceTo=account, InvoiceDate=issued.date().isoformat(),
                       Description=name, Journal=required(settings, "journal"), SalesInvoiceLines=[])
        for r in invoice["items"]:
            payload["SalesInvoiceLines"].append(dict(
                Item=str(UUID(required(settings.get("items", {}), r["item_code"]))),
                Quantity=float(r["qty"]), UnitPrice=float(r["net_rate"]), VATCode=tax_code,
            ))
        return json.dumps(payload, allow_nan=False, indent=2)
    else:
        raise ValueError("Unknown export target")
    return _csv(rows)


UBL = "urn:oasis:names:specification:ubl:schema:xsd:"
PROFILE = "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
PEPPOL = "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"


def xrechnung(invoice, seller, buyer):
    """XRechnung 3.0 German domestic standard VAT, EUR credit transfer profile."""
    return ubl(invoice, seller, buyer, "xrechnung")


def ubl(invoice, seller, buyer, profile):
    """Emit distinct UBL 2.3, Peppol BIS Billing and XRechnung documents."""
    if profile not in ("ubl23", "peppol", "xrechnung"):
        raise ValueError("Unknown UBL profile")
    german = profile == "xrechnung"
    net, rate, tax = review(invoice, preview=not german)
    if german and (invoice["currency"] != "EUR" or rate not in (7, 19)):
        raise ValueError("This UBL profile supports EUR at 7% or 19% VAT")
    root = ET.Element("Invoice", {"xmlns": UBL + "Invoice-2", "xmlns:cac": UBL + "CommonAggregateComponents-2",
                                  "xmlns:cbc": UBL + "CommonBasicComponents-2"})

    def group(parent, key):
        return ET.SubElement(parent, "cac:" + key)

    def field(parent, key, value, **attributes):
        ET.SubElement(parent, "cbc:" + key, attributes).text = str(value)

    def money(parent, key, value):
        field(parent, key, value, currencyID=invoice["currency"])

    if profile == "ubl23":
        field(root, "UBLVersionID", "2.3")
    else:
        field(root, "CustomizationID", PROFILE if german else PEPPOL)
        field(root, "ProfileID", "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0")
    field(root, "ID", invoice["name"])
    field(root, "IssueDate", parse_dt(invoice["posting_date"]).date())
    field(root, "DueDate", parse_dt(invoice["due_date"]).date())
    field(root, "InvoiceTypeCode", "380")
    field(root, "DocumentCurrencyCode", invoice["currency"])
    if german or buyer.get("buyer_reference"):
        field(root, "BuyerReference", required(buyer, "buyer_reference"))
    if invoice.get("po_no"):
        field(group(root, "OrderReference"), "ID", invoice["po_no"])
    for role, info in (("Supplier", seller), ("Customer", buyer)):
        if german and required(info, "country") != "DE":
            raise ValueError("Only domestic German parties are supported")
        party = group(group(root, "Accounting" + role + "Party"), "Party")
        if german or info.get("endpoint") or info.get("scheme"):
            field(party, "EndpointID", required(info, "endpoint"), schemeID=required(info, "scheme"))
        address = group(party, "PostalAddress")
        for key, source in (("StreetName", "street"), ("CityName", "city"), ("PostalZone", "postcode")):
            field(address, key, required(info, source))
        field(group(address, "Country"), "IdentificationCode", required(info, "country"))
        if role == "Supplier":
            scheme = group(party, "PartyTaxScheme")
            field(scheme, "CompanyID", required(info, "vat_id"))
            field(group(scheme, "TaxScheme"), "ID", "VAT")
        field(group(party, "PartyLegalEntity"), "RegistrationName", required(info, "name"))
        if role == "Supplier" and (german or info.get("contact")):
            contact = group(party, "Contact")
            for key, source in (("Name", "contact"), ("Telephone", "phone"), ("ElectronicMail", "email")):
                field(contact, key, required(info, source))
    if german or invoice.get("service_date"):
        field(group(root, "Delivery"), "ActualDeliveryDate", required(invoice, "service_date"))
    payment = group(root, "PaymentMeans")
    field(payment, "PaymentMeansCode", "58" if invoice["currency"] == "EUR" else "30")
    field(payment, "PaymentID", invoice["name"])
    field(group(payment, "PayeeFinancialAccount"), "ID", required(seller, "iban"))
    def category(parent, key):
        part = group(parent, key)
        field(part, "ID", "S")
        field(part, "Percent", rate)
        field(group(part, "TaxScheme"), "ID", "VAT")
    total = group(root, "TaxTotal")
    money(total, "TaxAmount", tax)
    sub = group(total, "TaxSubtotal")
    money(sub, "TaxableAmount", net)
    money(sub, "TaxAmount", tax)
    category(sub, "TaxCategory")
    legal = group(root, "LegalMonetaryTotal")
    for key, value in (("LineExtensionAmount", net), ("TaxExclusiveAmount", net),
                       ("TaxInclusiveAmount", net + tax), ("PayableAmount", net + tax)):
        money(legal, key, value)
    for i, row in enumerate(invoice["items"], 1):
        line = group(root, "InvoiceLine")
        field(line, "ID", i)
        field(line, "InvoicedQuantity", row["qty"], unitCode=required(seller.get("units", {}), row["uom"]))
        money(line, "LineExtensionAmount", amount(row["net_amount"]))
        item = group(line, "Item")
        field(item, "Name", row.get("item_name") or row["item_code"])
        field(group(item, "SellersItemIdentification"), "ID", row["item_code"])
        category(item, "ClassifiedTaxCategory")
        money(group(line, "Price"), "PriceAmount", row["net_rate"])
    return ET.tostring(root, encoding="utf-8", xml_declaration=True).decode()


def facturx(invoice, seller, buyer):
    """Factur-X EN 16931 CII invoice data, before PDF/A-3 packaging."""
    net, rate, tax = review(invoice, preview=True)
    prefix = "urn:un:unece:uncefact:data:standard:"
    root = ET.Element("rsm:CrossIndustryInvoice", {
        "xmlns:rsm": prefix + "CrossIndustryInvoice:100",
        "xmlns:ram": prefix + "ReusableAggregateBusinessInformationEntity:100",
        "xmlns:udt": prefix + "UnqualifiedDataType:100",
    })

    def add(parent, key, value=None, **attributes):
        element = ET.SubElement(parent, key if ":" in key else "ram:" + key, attributes)
        if value is not None:
            element.text = str(value)
        return element

    def when(parent, key, value):
        add(add(parent, key), "udt:DateTimeString", parse_dt(value).strftime("%Y%m%d"), format="102")

    def vat(parent, header=False):
        group = add(parent, "ApplicableTradeTax")
        if header:
            add(group, "CalculatedAmount", tax)
        add(group, "TypeCode", "VAT")
        if header:
            add(group, "BasisAmount", net)
        add(group, "CategoryCode", "S")
        add(group, "RateApplicablePercent", rate)

    context = add(root, "rsm:ExchangedDocumentContext")
    add(add(context, "GuidelineSpecifiedDocumentContextParameter"), "ID", "urn:cen.eu:en16931:2017")
    document = add(root, "rsm:ExchangedDocument")
    add(document, "ID", invoice["name"])
    add(document, "TypeCode", "380")
    when(document, "IssueDateTime", invoice["posting_date"])
    trade = add(root, "rsm:SupplyChainTradeTransaction")
    for number, row in enumerate(invoice["items"], 1):
        line = add(trade, "IncludedSupplyChainTradeLineItem")
        add(add(line, "AssociatedDocumentLineDocument"), "LineID", number)
        product = add(line, "SpecifiedTradeProduct")
        add(product, "SellerAssignedID", row["item_code"])
        add(product, "Name", row.get("item_name") or row["item_code"])
        agreement = add(line, "SpecifiedLineTradeAgreement")
        add(add(agreement, "NetPriceProductTradePrice"), "ChargeAmount", row["net_rate"])
        add(add(line, "SpecifiedLineTradeDelivery"), "BilledQuantity", row["qty"],
            unitCode=required(seller.get("units", {}), row["uom"]))
        settlement = add(line, "SpecifiedLineTradeSettlement")
        vat(settlement)
        add(add(settlement, "SpecifiedTradeSettlementLineMonetarySummation"), "LineTotalAmount",
            amount(row["net_amount"]))

    agreement = add(trade, "ApplicableHeaderTradeAgreement")
    if buyer.get("buyer_reference"):
        add(agreement, "BuyerReference", buyer["buyer_reference"])
    for role, info in (("Seller", seller), ("Buyer", buyer)):
        party = add(agreement, role + "TradeParty")
        add(party, "Name", required(info, "name"))
        address = add(party, "PostalTradeAddress")
        for key, source in (("PostcodeCode", "postcode"), ("LineOne", "street"),
                            ("CityName", "city"), ("CountryID", "country")):
            add(address, key, required(info, source))
        if info.get("endpoint") or info.get("scheme"):
            add(add(party, "URIUniversalCommunication"), "URIID", required(info, "endpoint"),
                schemeID=required(info, "scheme"))
        if role == "Seller":
            add(add(party, "SpecifiedTaxRegistration"), "ID", required(info, "vat_id"), schemeID="VA")
    if invoice.get("po_no"):
        add(add(agreement, "BuyerOrderReferencedDocument"), "IssuerAssignedID", invoice["po_no"])
    if invoice.get("service_date"):
        delivery = add(trade, "ApplicableHeaderTradeDelivery")
        when(add(delivery, "ActualDeliverySupplyChainEvent"), "OccurrenceDateTime", invoice["service_date"])
    settlement = add(trade, "ApplicableHeaderTradeSettlement")
    add(settlement, "PaymentReference", invoice["name"])
    add(settlement, "InvoiceCurrencyCode", invoice["currency"])
    means = add(settlement, "SpecifiedTradeSettlementPaymentMeans")
    add(means, "TypeCode", "58" if invoice["currency"] == "EUR" else "30")
    add(add(means, "PayeePartyCreditorFinancialAccount"), "IBANID", required(seller, "iban"))
    vat(settlement, header=True)
    when(add(settlement, "SpecifiedTradePaymentTerms"), "DueDateDateTime", invoice["due_date"])
    totals = add(settlement, "SpecifiedTradeSettlementHeaderMonetarySummation")
    add(totals, "LineTotalAmount", net)
    add(totals, "TaxBasisTotalAmount", net)
    add(totals, "TaxTotalAmount", tax, currencyID=invoice["currency"])
    add(totals, "GrandTotalAmount", net + tax)
    add(totals, "DuePayableAmount", net + tax)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True).decode()
