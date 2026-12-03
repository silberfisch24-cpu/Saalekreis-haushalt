# T5 – Status

**Stand:** 03.12.2026 (Thread „T5 – Einstufung Pflicht/freiwillig“)

## Erledigt
- Methodik nach E-010 (enge Pflichtdefinition) und E-011 (Relevanzschwelle): `analysen/aufgabenart/METHODIK.md`
- Rechtsgrundlagen-Katalog für alle 147 Produkte HH 2027: `analysen/aufgabenart/katalog_produkte.csv`
- Listengenerator bis Konto-/Maßnahmenebene: `analysen/aufgabenart/erzeuge_liste.py` (mit Summenprüfungen)
- Finaler Lauf auf `db/haushalt.sqlite` (main nach Merge PR #6): alle Prüfungen grün
- Briefing-Text: `analysen/aufgabenart/BERICHT.md`

## Ergebnisse (Dateien) – final auf geprüfter DB (nach Merge PR #6)
- `data/aufgabenart.csv` (Import durch T2)
- `analysen/aufgabenart/ergebnis_2027/` – `konten_2027.csv`, `teilpositionen_2027.csv`, `investitionen_2027.csv`,
  `produkte_2027.csv`, `UEBERSICHT.md`

## Befunde (→ T0)
- Selbsteinstufung der Verwaltung ist uneinheitlich: IT, Organisation, Datenschutz „freiwillig“, Medienzentrum „Pflicht“
  ohne genannte Rechtsgrundlage (S. 323–329, 462).
- KdU (31211) enthält Konto 531506 „Zuschüsse an verbundene Unternehmen“ 12,6 Mio. EUR – Zweck klären.
- Anl. 3 (Investitionsprogramm): Ortsangaben stehen teils in der Nachbarzeile (Druckbild); Abgleich Anl. 3 ↔ Finanzplan offen.

- Abgleich mit `docs/06_RECHTSGRUNDLAGEN.md` (PR #14) übernommen: A-1 bis A-10 und Fundstellen-Feinprüfung; Summe gestaltbar
  unverändert, 31341 von freiwillig nach gestaltbar (106.000 EUR). Skript auf Planstand „Vorlage“ (E-013) umgestellt.

## Detailauswertung freiwillige Leistungen (Auftrag Christian 03.12.2026)
- `analysen/aufgabenart/freiwillig/`: `objekte.csv` (30 Objekte, 6 Gruppen), `erzeuge_steckbriefe.py`,
  `STECKBRIEFE.md` (je Objekt Konten 2025–2030, Personal, Investitionen, Fundstellen), `kennzahlen.csv`, `AUSWERTUNG.md` (Text).
- Befunde (→ T0): Linie 5 Ergebnis 2025 318 TEUR im Konto 54711.531602 nicht durch S. 70–71 erklärt; Klinikum-Zuschuss 2025
  Vorbericht 2,5 Mio. (S. 19) vs. Konto 2,0 Mio. (S. 301); Musikschulen: Übernahme von Honorarkräften (15,5 Stellen, S. 279) vorbehaltlich Kreistagsbeschluss, Kosten nicht gesondert beziffert.
- Prüfung P (PR #27, Abschnitt 11) eingearbeitet: S. 279 ergänzt, Linie 5 Landkreisanteil getrennt ausgewiesen, Jugendarbeit an T3 verwiesen.
- Prüfung durch Thread P vor Merge angefragt.

## Nächster Schritt
- Abstimmung mit T2 zur Ansicht „Pflicht/freiwillig“ im Haushaltsatlas.
- Landesrecht (Prüfliste P-R03 bis P-R08 in 06_RECHTSGRUNDLAGEN) einarbeiten, sobald am Wortlaut geprüft.

## Konzeptfragen
- Beantwortet durch Christian (E-012, 03.12.2026) und umgesetzt: Pflicht ohne Spielraum aufgeführt, nicht in Summe;
  Querschnittsdienste eigener Block; Schulträgerschaft gelistet als „Pflicht im Ob, Umfang gestaltbar“.

## Anfragen an andere Threads
- **T2:** Tabelle `aufgabenart` um `spielraum`, `querschnitt`, `sicherheit` erweitern und `data/aufgabenart.csv` importieren;
  Feld Gemeinde/Ort (E-010) – T5 nutzt es, sobald vorhanden (Übergang: `analysen/aufgabenart/orte_produkte.csv`).
