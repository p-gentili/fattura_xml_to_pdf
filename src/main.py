import argparse
import logging
import sys
from io import BytesIO
from pathlib import Path

import lxml.etree as ET
from xhtml2pdf import pisa

STYLES_DIR = Path(__file__).parent / "styles"

# The SdI stylesheets use CSS that xhtml2pdf ignores (box-shadow, float):
# harmless for the PDF, so don't warn about it on every run.
logging.getLogger("xhtml2pdf.parser").setLevel(logging.ERROR)

# Stylesheet name -> file in STYLES_DIR
STYLES = {
    "ordinaria": "ordinaria.xsl",
    "pa": "pa.xsl",
    "semplificata": "semplificata.xsl",
}
# Kept for backward compatibility with the previous CLI
ALIASES = {"sdi": "ordinaria"}

# FatturaElettronica "versione" attribute -> stylesheet name
VERSION_TO_STYLE = {
    "FPR12": "ordinaria",
    "FPA12": "pa",
    "FSM10": "semplificata",
}


def detect_style(dom: ET._ElementTree) -> str:
    """Pick the stylesheet matching the invoice format declared in the XML."""
    root = dom.getroot()
    version = (root.get("versione") or "").upper()
    if version in VERSION_TO_STYLE:
        return VERSION_TO_STYLE[version]
    if ET.QName(root).localname == "FatturaElettronicaSemplificata":
        return "semplificata"
    return "ordinaria"


def convert(xml_file: Path, style: str = "auto") -> None:
    """Apply the style and convert to HTML/PDF."""

    dom = ET.parse(xml_file)

    detected = detect_style(dom)
    style = ALIASES.get(style, style)
    if style == "auto":
        style = detected
    elif style != detected:
        # FSM10 lives in a different XML namespace than FPR12/FPA12: the
        # stylesheet would match nothing and produce an empty document.
        if "semplificata" in (style, detected):
            raise ValueError(
                f"{xml_file} is a '{detected}' invoice and cannot be rendered "
                f"with the '{style}' stylesheet"
            )
        print(
            f"warning: {xml_file} is a '{detected}' invoice, "
            f"rendering it with the '{style}' stylesheet",
            file=sys.stderr,
        )

    transform = ET.XSLT(ET.parse(STYLES_DIR / STYLES[style]))
    newdom = transform(dom)

    html_content = ET.tostring(newdom, pretty_print=True, method="html")

    with open(f"{xml_file.stem}.html", "wb") as output:
        output.write(html_content)

    with open(f"{xml_file.stem}.pdf", "wb") as output:
        pisa.CreatePDF(BytesIO(html_content), output)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert an Italian XML electronic invoice to HTML and PDF."
    )
    parser.add_argument("xml", help="path to the XML invoice")
    parser.add_argument(
        "--xsl",
        default="auto",
        choices=["auto", *STYLES, *ALIASES],
        help="stylesheet to use (default: auto-detect from the invoice format)",
    )

    args = parser.parse_args(argv)
    try:
        convert(Path(args.xml), args.xsl)
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
