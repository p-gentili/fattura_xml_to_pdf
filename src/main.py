import argparse
import logging
import sys
from io import BytesIO
from pathlib import Path

import lxml.etree as ET
from xhtml2pdf import pisa
from xhtml2pdf.config.resources import ResourceAccessPolicy

STYLES_DIR = Path(__file__).parent / "styles"

# The stylesheets use CSS that xhtml2pdf ignores (box-shadow, float, web
# fonts, ...): harmless for the PDF, so only report actual errors.
logging.getLogger("xhtml2pdf").setLevel(logging.ERROR)

# Some stylesheets link remote resources (Aruba loads a Google Font): never
# reach out to the network while rendering an invoice.
OFFLINE = ResourceAccessPolicy(allow_remote=False)

FORMATS = ("ordinaria", "pa", "semplificata")

# Provider -> stylesheet file for each invoice format
PROVIDERS = {
    "sdi": {f: f"sdi/{f}.xsl" for f in FORMATS},
    "aruba": {f: f"aruba/{f}.xsl" for f in FORMATS},
    # A single stylesheet that handles every format
    "assosoftware": {f: "assosoftware/assosoftware.xsl" for f in FORMATS},
}

# Extra CSS applied to the PDF only, for layouts xhtml2pdf cannot render
PDF_CSS = {
    # Aruba puts sections side by side with inline-block, which xhtml2pdf
    # does not support: the right-hand one ends up off the page. Stack them,
    # as Aruba's own small-screen rules do, and let the fixed-position footer
    # flow after the content instead of overlapping it. The footer logos are
    # inline SVG, which xhtml2pdf prints as stray "image/svg+xml" text.
    "aruba": (
        ".block, .block.fattura { display: block; width: 100%;"
        " padding-left: 0; padding-right: 0; }"
        " .report-footer { position: static; height: auto; }"
        " .report-footer-space td { height: auto; }"
        " .report-footer .loghi { display: none; }"
    ),
}

# FatturaElettronica "versione" attribute -> invoice format
VERSION_TO_FORMAT = {
    "FPR12": "ordinaria",
    "FPA12": "pa",
    "FSM10": "semplificata",
}


def detect_format(dom: ET._ElementTree) -> str:
    """Return the invoice format declared in the XML."""
    root = dom.getroot()
    version = (root.get("versione") or "").upper()
    if version in VERSION_TO_FORMAT:
        return VERSION_TO_FORMAT[version]
    if ET.QName(root).localname == "FatturaElettronicaSemplificata":
        return "semplificata"
    return "ordinaria"


def resolve_format(dom: ET._ElementTree, xml_file: Path, fmt: str) -> str:
    """Pick the format to render, checking a forced one against the XML."""
    detected = detect_format(dom)
    if fmt == "auto" or fmt == detected:
        return detected

    # FSM10 lives in a different XML namespace than FPR12/FPA12: the
    # stylesheet would match nothing and produce an empty document.
    if "semplificata" in (fmt, detected):
        raise ValueError(
            f"{xml_file} is a '{detected}' invoice and cannot be rendered "
            f"as '{fmt}'"
        )
    print(
        f"warning: {xml_file} is a '{detected}' invoice, rendering it as '{fmt}'",
        file=sys.stderr,
    )
    return fmt


def convert(xml_file: Path, provider: str = "sdi", fmt: str = "auto") -> None:
    """Apply the style and convert to HTML/PDF."""

    dom = ET.parse(xml_file)
    fmt = resolve_format(dom, xml_file, fmt)

    transform = ET.XSLT(ET.parse(STYLES_DIR / PROVIDERS[provider][fmt]))
    newdom = transform(dom)

    html_content = ET.tostring(newdom, pretty_print=True, method="html")

    with open(f"{xml_file.stem}.html", "wb") as output:
        output.write(html_content)

    if provider in PDF_CSS:
        style = ET.SubElement(newdom.getroot().find("head"), "style")
        style.text = PDF_CSS[provider]
        html_content = ET.tostring(newdom, method="html")

    with open(f"{xml_file.stem}.pdf", "wb") as output:
        pisa.CreatePDF(BytesIO(html_content), output, resource_policy=OFFLINE)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert an Italian XML electronic invoice to HTML and PDF."
    )
    parser.add_argument("xml", help="path to the XML invoice")
    parser.add_argument(
        "--xsl",
        default="sdi",
        choices=list(PROVIDERS),
        help="stylesheet provider (default: sdi)",
    )
    parser.add_argument(
        "--format",
        default="auto",
        choices=["auto", *FORMATS],
        help="invoice format (default: auto-detect from the XML)",
    )

    args = parser.parse_args(argv)
    try:
        convert(Path(args.xml), args.xsl, args.format)
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
