#!/usr/bin/env python3
"""Install pinned invoice schemas and compiled Schematron. No downloads at invoice time."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

PHIVE = "https://repo.maven.apache.org/maven2/com/helger/phive/rules/phive-rules-"
ARCHIVES = (
    ("https://docs.oasis-open.org/ubl/os-UBL-2.3/UBL-2.3.zip",
     "623bef8310db4d979ff28000a96bcc56dbcdda4f6206cf094c0aa79b75817970",
     {"xsdrt/common/*.xsd": "ubl23/common", "xsdrt/maindoc/UBL-Invoice-2.3.xsd": "ubl23/maindoc"}),
    ("https://github.com/itplr-kosit/validator-configuration-xrechnung/releases/download/v2026-08-31/"
     "xrechnung-3.0.2-validator-configuration-2026-08-31.zip",
     "2530cd107c414511c5d0462ec10f886910395abfca820db82e83d70bf01221a8",
     {"resources/ubl/2.1/xsd/common/*.xsd": "ubl21/common",
      "resources/ubl/2.1/xsd/maindoc/UBL-Invoice-2.1.xsd": "ubl21/maindoc"}),
    (PHIVE + "peppol/5.1.4/phive-rules-peppol-5.1.4.jar",
     "5dab1a97c1dc2cfb0781c45aa7fc7555d49d49deac9b3c617a5b13e8fb8c6ee7",
     {"external/schematron/openpeppol/2026.5/xslt/*-EN16931-UBL.xslt": "peppol"}),
    (PHIVE + "zugferd/5.1.4/phive-rules-zugferd-5.1.4.jar",
     "38f7cb83a80577ef1a0565e7f88383c4a2154cf12acde9c3360d7fa0a0d93df3",
     {"external/schemas/2.6/en16931/*.xsd": "facturx",
      "external/schematron/2.6/FACTUR-X_EN16931*": "facturx"}),
)


def install(destination, cache):
    for url, digest, entries in ARCHIVES:
        source = cache / url.rsplit("/", 1)[-1]
        if not source.exists():
            print("Fetching", source.name, flush=True)
            last_error = None
            for attempt in range(5):
                try:
                    with urlopen(url, timeout=90) as response:
                        source.write_bytes(response.read())
                    last_error = None
                    break
                except Exception as exc:
                    last_error = exc
                    if getattr(exc, "code", None) != 429 or attempt == 4:
                        raise
                    import time
                    time.sleep(2 ** attempt)
            if last_error:
                raise last_error
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected digest for {source.name}")
        with ZipFile(source) as bundle:
            for pattern, folder in entries.items():
                target = destination / folder
                target.mkdir(parents=True, exist_ok=True)
                files = [name for name in bundle.namelist() if Path(name).match(pattern)]
                if not files:
                    raise ValueError(f"Missing artifacts: {pattern}")
                for name in files:
                    (target / Path(name).name).write_bytes(bundle.read(name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Local directory of original pinned archives")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        install(Path(sys.prefix) / "share" / "av-invoice-rules", args.cache or Path(work))
