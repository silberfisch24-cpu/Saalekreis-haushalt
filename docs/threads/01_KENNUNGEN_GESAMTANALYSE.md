# Thread-Kennungen der Gesamtanalyse

> **Leitdokument (≤ 3 KB),** ausgelagert aus `01_KENNUNGEN.md` (25.12.2026). Steuerung: `gesamtanalyse/00_steuerung/STEUERUNG.md`.

| Kennung | Thema | Pfade |
|---|---|---|
| T20 / T20.x | Gesamtanalyse Konsolidierung (Steuerung T20; T20.V Register, T20.Q Formprüfung, T20.0, T20.I, T20.AB Teile 1–6/A/B und Schlussredaktion, T20.C, T20.Dxx, T20.E) | `gesamtanalyse/` (je Kennung: `00_steuerung/AUFTRAEGE.md`) |
| T23 / T24 | Leitlinien und Handlungsrahmen / Kreisumlage § 99 KVG LSA (Teile der Gesamtanalyse) | `gesamtanalyse/0_einleitung/`, `gesamtanalyse/anhang/` |
| T26 | Geförderte Maßnahmen, Teil V Vermögen/Investitionen/Förderung | `gesamtanalyse/V_vermoegen/` |
| T27 / T33 | Teil D: Hilfen zur Erziehung / Datengrundlage | `gesamtanalyse/D_einzelanalysen/`, `…/grundlage/` |
| T35 / T36 / T37 | Teil D: ÖPNV und Schülerbeförderung / Kita / Soziales | `gesamtanalyse/D_einzelanalysen/TH06/` (D06-OEPNV, D06-SOZ), `…/TH07/` (D07-KITA), eigene Zeilen in `…/grundlage/eingabe/`; T35 auch `analysen/oepnv_schuelerbefoerderung/` (Sonderrecherche) |
| T46 / T47 / T48 | Teil D: Kreisstraßen, Immobilien und Umwelt, ganzer Bereich Bau, Straßen, Umwelt plus 11171/11172 (D09-BAU) / Schulen, ganzer Bereich Schulen ohne Schülerbeförderung (TH 04, D04-SCHULEN, `werkzeuge/erzeuge_d04_schulen.py`) / übrige Jugend mit Abschnitt Jugend-Gesamtkosten (TH 07, D07-UEJ) | `gesamtanalyse/D_einzelanalysen/TH09/`, `…/TH04/`, `…/TH07/`, Anhänge `anhang/AH-<Kapitel-ID>_…`, eigene Zeilen in `…/grundlage/eingabe/` |
| T49 | Abschnitt K Klinikum | `gesamtanalyse/K_klinikum/`, `anhang/AH-K_klinikum.md`, `werkzeuge/erzeuge_k.py`; Zeilen in `…/grundlage/eingabe/klinikum_fakten.csv` |
| T51 / T52 | Teil D: Verwaltung und Digitalisierung (D01-VERW) / Ordnung und Gesundheit (D02-ORDG) | `gesamtanalyse/D_einzelanalysen/TH01/`, `…/TH02/`, Anhänge `anhang/AH-D01-VERW…`, `anhang/AH-D02-ORDG…`, eigene Zeilen in `…/grundlage/eingabe/` |
| T50 | Teil E: eigene Gebühren (E-ERTR) und übrige Beteiligungen (E-BET) | `gesamtanalyse/E_querschnitt/`, `anhang/AH-E-ERTR…`, `anhang/AH-E-BET…` |
| T38–T44 | Vergleichsdaten HH 2026: Burgenlandkreis (T38, Schema und Regeln), Mansfeld-Südharz (T39), Anhalt-Bitterfeld (T40), Halle (T41), Salzlandkreis (T42), Harz (T43), Wittenberg (T44) | `analysen/vergleichskreise/` (je Kreis eigener Unterordner, getrennt von der eigenen DB) |
| T45 | Nahverkehrspläne und Schülerbeförderungssatzungen der elf Landkreise (nur Ist-Stand, Ergebnis für T35) | `analysen/satzungsvergleich_oepnv/` (getrennt von `vergleichskreise/`, eigene Fassungsdaten) |
| P2 | Unabhängige Prüfung der Vergleichsdatenbanken (T38–T44) | `analysen/vergleichskreise/` (Prüfvermerke), `docs/pruefung/` |
