#!/usr/bin/env python3
"""Offline pre-send gate for German XRechnung UBL invoices. See docs/p2-workflows.md."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

JAR_SHA256 = "799e64befca97d4080e03608c80b85dd5a5ecc5f4ae4f35d1116ec2855b9a7c9"
CONFIG_SHA256 = "2530cd107c414511c5d0462ec10f886910395abfca820db82e83d70bf01221a8"
PROFILE = "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
REPORT = "{http://www.xoev.de/de/validator/varl/1}"


def checked_copy(source, destination, expected):
    content = source.read_bytes()
    if sha256(content).hexdigest() != expected:
        raise ValueError(f"Unexpected version or damaged dependency: {source.name}")
    destination.write_bytes(content)


def validate(invoice, jar, config):
    if invoice.stat().st_size > 5_000_000:
        raise ValueError("Check the invoice size")
    content = invoice.read_bytes()
    text = content.decode("utf-8")
    if "<!" in text or "\x00" in text or "<?" in text.lstrip().removeprefix("<?xml"):
        raise ValueError("Use the plain UTF-8 invoice from Accounting Export")
    root = ET.fromstring(text)
    if root.tag != "{urn:oasis:names:specification:ubl:schema:xsd:Invoice-2}Invoice" or root.findtext(
            "{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}CustomizationID") != PROFILE:
        raise ValueError("Expected XRechnung 3.0 UBL Invoice")
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        checked_copy(jar, work / "validator.jar", JAR_SHA256)
        checked_copy(config, work / "rules.zip", CONFIG_SHA256)
        with ZipFile(work / "rules.zip") as archive:
            archive.extractall(work / "rules")
        (work / "invoice.xml").write_bytes(content)
        process = subprocess.run(
            ["java", "-jar", "validator.jar", "-s", "rules/scenarios.xml", "-r", "rules", "invoice.xml"],
            cwd=work, timeout=90, capture_output=True, text=True,
        )
        result = work / "invoice-report.xml"
        assess(result, process.returncode)


def assess(result, exit_code):
    if not result.exists():
        raise ValueError("KoSIT failed to produce an assessment. Check Java and the rule bundle.")
    report = ET.parse(result)
    accepted = report.find(f"{REPORT}assessment/{REPORT}accept") is not None
    for issue in report.iter(f"{REPORT}message"):
        print(issue.get("code"), " ".join("".join(issue.itertext()).split())[:400])
    if exit_code or not accepted:
        raise ValueError("KoSIT rejected this invoice. Review its schema and business rule violations.")
    print("KoSIT accepted the XRechnung UBL invoice.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("invoice", type=Path)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()
    try:
        validate(args.invoice, args.jar, args.config)
    except (ValueError, OSError, ET.ParseError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"Validation failed. {exc}\n")
