"""Private subprocess for generated invoice XML. Never accepts files, URLs or rules from Desk."""
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

RULES = Path(sys.prefix) / "share" / "av-invoice-rules"
PROFILES = {
    "ubl23": ("ubl23/maindoc/UBL-Invoice-2.3.xsd", ()),
    "facturx": ("facturx/FACTUR-X_EN16931.xsd", ("facturx/FACTUR-X_EN16931.xslt",)),
    "peppol": ("ubl21/maindoc/UBL-Invoice-2.1.xsd",
               ("peppol/CEN-EN16931-UBL.xslt", "peppol/PEPPOL-EN16931-UBL.xslt")),
}
SVRL = "{http://purl.oclc.org/dsdl/svrl}"


def assessment(issues):
    errors = sum(issue["severity"] == "error" for issue in issues)
    status = "failed" if errors else "warning" if issues else "passed"
    issues.sort(key=lambda i: i["severity"] != "error")
    return dict(status=status, issues=issues[:30], total=len(issues))


def unavailable():
    return dict(status="unavailable", issues=[], total=0)


def assertions(report):
    """Missing or empty validator output must never count as a pass."""
    root = ET.fromstring(report)
    if root.tag != SVRL + "schematron-output" or root.find(".//" + SVRL + "fired-rule") is None:
        raise ValueError("No rules applied")
    issues = []
    for node in root.iter():
        if node.tag not in (SVRL + "failed-assert", SVRL + "successful-report"):
            continue
        flag = (node.get("flag") or node.get("role") or "").lower()
        severity = "warning" if flag in ("warning", "info", "information") else "error"
        code = node.get("id") or "Schematron"
        message = " ".join("".join(node.itertext()).split()).removeprefix(f"[{code}]-")
        location = node.get("location", "")
        for group, party in (("AccountingSupplierParty", "Seller"), ("AccountingCustomerParty", "Buyer"),
                             ("SellerTradeParty", "Seller"), ("BuyerTradeParty", "Buyer")):
            if group in location:
                message = f"{party} · {message}"
                break
        issues.append(dict(code=code, severity=severity, message=message[:480]))
    return issues


def validate(profile, xml):
    from lxml import etree

    schema_path, styles = PROFILES[profile]
    parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
    schema = etree.XMLSchema(etree.parse(str(RULES / schema_path), parser))
    try:
        # Only the app's own serialized XML is passed to the engine.
        document = etree.fromstring(xml.encode(), parser)
    except etree.XMLSyntaxError:
        return assessment([dict(code="XML", severity="error", message="Malformed invoice XML")])
    if not schema.validate(document):
        return assessment([dict(code="XSD", severity="error", message=entry.message[:480])
                           for entry in schema.error_log])
    if not styles:
        return assessment([])

    from saxonche import PySaxonProcessor

    issues = []
    with PySaxonProcessor(license=False) as processor:
        xslt = processor.new_xslt30_processor()
        invoice = processor.parse_xml(xml_text=xml)
        for style in styles:
            executable = xslt.compile_stylesheet(stylesheet_file=str(RULES / style))
            issues.extend(assertions(executable.transform_to_string(xdm_node=invoice)))
    return assessment(issues)


if __name__ == "__main__":
    results = {}
    for key, document in json.load(sys.stdin).items():
        try:
            results[key] = validate(key, document)
        except Exception:
            # Keep failures local to the affected profile and keep native diagnostics private.
            results[key] = unavailable()
    json.dump(results, sys.stdout)
