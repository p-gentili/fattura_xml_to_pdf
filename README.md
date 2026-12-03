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
fattura2pdf <path_to_xml>                      # auto-detect the invoice format
fattura2pdf --xsl pa <path_to_xml>             # force a specific stylesheet
```
This writes `<name>.html` and `<name>.pdf` in the current directory.

## Fogli di stile
Official stylesheets from [SDI](https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/) (specifiche tecniche v1.5).
With `--xsl auto` (default) the stylesheet is chosen from the `versione` attribute of the XML.

| `--xsl` | Formato | Foglio di stile |
|---|---|---|
| `ordinaria` (alias `sdi`) | FPR12 – fattura ordinaria (B2B/B2C) | [1.2.4](https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.5/Foglio_di_stile_fattura_ordinaria_ver1.2.4.xsl) |
| `pa` | FPA12 – fattura verso la PA | [1.2.4](https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.5/Foglio_di_stile_fatturaPA_v1.2.4.xsl) |
| `semplificata` | FSM10 – fattura semplificata | [1.0.3](https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.5/Foglio_di_stile_VFSM10_v1.0.3.xsl) |
