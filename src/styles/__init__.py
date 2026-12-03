"""
Stylesheets for Italian electronic invoices, one folder per provider.

Each provider has a stylesheet per invoice format (ordinaria FPR12, PA FPA12,
semplificata FSM10), except AssoSoftware which handles all of them in one file.
Files are kept as published, only normalised to UTF-8 without BOM and LF.

# Sources
- sdi/: Agenzia delle Entrate, specifiche tecniche v1.5
  https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/
  - ordinaria.xsl: Foglio_di_stile_fattura_ordinaria_ver1.2.4.xsl
  - pa.xsl: Foglio_di_stile_fatturaPA_v1.2.4.xsl
  - semplificata.xsl: Foglio_di_stile_VFSM10_v1.0.3.xsl
- aruba/: Aruba (downloaded 2026-12-03)
  https://webmail.pec.it/fatturapa/xsl/aruba/fatturapa_v{FPR12,FPA12,FSM10}.xsl
- assosoftware/: AssoSoftware (version of 2026-11-30)
  https://www.assosoftware.it/allegati/assoinvoice/FoglioStileAssoSoftware.zip
"""
