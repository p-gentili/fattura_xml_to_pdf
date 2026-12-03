# Fattura XML to PDF
A simple Python script for formatting and printing any Italian plain XML invoice to HTML and PDF.

## Getting started
Requires [uv](https://docs.astral.sh/uv/).

Development:
```bash
uv sync                                        # create .venv and install the project
uv run fattura2pdf <path_to_xml>
```

Install as a tool:
```bash
uv tool install .
```

Run:
```bash
fattura2pdf <path_to_xml>                      # official SdI stylesheet
fattura2pdf --xsl aruba <path_to_xml>          # choose another provider
fattura2pdf --format pa <path_to_xml>          # force the invoice format
```
This writes `<name>.html` and `<name>.pdf` in the current directory.
The invoice format (ordinaria, PA, semplificata) is detected from the `versione`
attribute of the XML, so `--format` is rarely needed.

## Fogli di stile
Choose the provider with `--xsl`:

| `--xsl` | Provider | Ordinaria (FPR12) | PA (FPA12) | Semplificata (FSM10) |
|---|---|---|---|---|
| `sdi` (default) | [SdI – Agenzia delle Entrate](https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/) | [1.2.4](https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.5/Foglio_di_stile_fattura_ordinaria_ver1.2.4.xsl) | [1.2.4](https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.5/Foglio_di_stile_fatturaPA_v1.2.4.xsl) | [1.0.3](https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.5/Foglio_di_stile_VFSM10_v1.0.3.xsl) |
| `aruba` | Aruba | [✓](https://webmail.pec.it/fatturapa/xsl/aruba/fatturapa_vFPR12.xsl) | [✓](https://webmail.pec.it/fatturapa/xsl/aruba/fatturapa_vFPA12.xsl) | [✓](https://webmail.pec.it/fatturapa/xsl/aruba/fatturapa_vFSM10.xsl) |
| `assosoftware` | [AssoSoftware](https://www.assosoftware.it/allegati/assoinvoice/FoglioStileAssoSoftware.zip) (compact, one file for every format) | ✓ | ✓ | ✓ |

The PDF is rendered offline: remote resources linked by a stylesheet (e.g. web fonts) are never fetched.

The SdI stylesheets are published by the Agenzia delle Entrate; the Aruba and
AssoSoftware ones belong to their respective owners and are included unmodified
for convenience. They are not covered by this project's license.
