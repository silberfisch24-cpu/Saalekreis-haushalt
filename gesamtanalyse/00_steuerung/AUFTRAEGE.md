# Aufträge der T20-Threads

> Stand 17.12.2026, T20. Gestartet werden die Threads vom Koordinator. Für alle gilt:
> Pflichtlektüre `CLAUDE.md`, `gesamtanalyse/README.md`, `00_steuerung/KONZEPT.md`, `00_steuerung/DOKUPRAXIS.md`.
> Nur im eigenen Pfad schreiben, eigener Branch, PR an P. Vor P prüft T20.Q die Form. Grundsatzfragen an T20, nicht an Christian direkt.
> Zahlen nur aus DB oder Original mit Dokument und Seite. KISS: Kernaussage oben, Grafik vor Tabelle.
> Am Session-Ende `docs/threads/<Kennung>_STATUS.md` aktualisieren.

## Welle 1 (jetzt)

### T20.V – Ablage und Register der Gesamtanalyse
- **Pfade:** `gesamtanalyse/README.md`, `gesamtanalyse/register/`, Ordnerstruktur (`.gitkeep`), `gesamtanalyse/werkzeuge/register.py`.
- **Auftrag:** Hauptordner `gesamtanalyse/` dauerhaft in Ordnung halten. Einziger Thread, der Struktur, README und Register schreibt (Ausnahme: Erstbefüllung `register/punkte.csv` durch T20.I).
  1. Skript `werkzeuge/register.py`: liest die YAML-Köpfe aller Steckbriefe und schreibt `register/punkte.csv` und `register/STAND.md` (Zählung je Teil/TH/Status/Ampel, Fragen gesammelt nach `register/fragen.csv`). Kein Wert von Hand.
  2. Nach jedem Merge einer Lieferung: Register neu erzeugen, README-Stand anpassen, tote Verweise und falsch abgelegte Dateien melden bzw. per PR korrigieren.
  3. Namensregeln durchsetzen: `D_einzelanalysen/THxx/<Produktnr>_<kurzname>.md`, Daten `…/daten/<id>.json`, Grafiken `…/grafiken/<id>_<n>.svg`.
- **Rhythmus:** nach Meldung von T20 oder P; kein Leerlauf-Nachtlauf.

### T20.Q – Qualität und Überwachung der Gesamtanalyse
- **Pfade:** `gesamtanalyse/qa/`.
- **Auftrag:** Dauerhafte Formprüfung und Überwachung, damit das Projekt nicht auseinanderläuft.
  1. Jede Lieferung (PR) vor P gegen die Prüfliste `DOKUPRAXIS.md` Abschnitt 4 prüfen; Ergebnis als Protokoll `qa/<PR>_<id>.md` und kurzer PR-Kommentar (bestanden / Nachbesserung mit Punkten).
  2. Möglichst viel maschinell: Skript `qa/pruefe_form.py` (Kopf vollständig, Wortzahl, Anzahl Grafiken, offene Tabellen, Begriffe, Belegmuster). Läuft auch über alle bestehenden Steckbriefe.
  3. Querschnittsblick: gleiche Begriffe, Einstufungen und Ampeln über alle Pakete stimmig? Widersprüche zwischen Steckbriefen an T20.
  4. `qa/UEBERWACHUNG.md`: offene PRs, Pakete im Verzug, wiederkehrende Fehler. Bericht an T20 nur bei Aktivität.
- Zahlenprüfung bleibt bei P.

### T20.0 – Maßstab: Konsolidierung und Good Governance
- **Pfade:** `gesamtanalyse/0_massstab/`.
- **Auftrag:** Teil 0 an den Anfang der Gesamtanalyse. Aus T16 (`analysen/konsolidierung_vergleich/`), T17 (`analysen/jugendhilfe_konzepte/`) und T18 (`analysen/good_governance/`) einen kurzen Maßstab ableiten:
  1. `MASSSTAB.md`: Kernaussage (≤ 3 Sätze); was erfolgreiche Konsolidierung ausmacht; die Prüfmaßstäbe mit festen Kürzeln (z. B. GG1–GG10 aus T18, K1–Kn aus T16, J1–Jn aus T17), je höchstens 2 Sätze; eine Grafik. ≤ 2 Druckseiten sichtbar.
  2. Unser Verständnis der drei Rechtsbindungsstufen (echte Pflicht / Pflicht mit Spielraum / freiwillig) mit je einem Beispiel aus dem Saalekreis.
  3. Kennzeichnen, was nur auf Suchauszügen beruht. Liste `VERTIEFUNG.md` der Volltexte, die nachzulesen sind, sobald Christians PC online ist (LRH LSA Kommunalbericht 2024, Beratende Äußerung 2020, MI-Hinweise HKK MBl. LSA 2024 S. 764, Stendal-Strategiekonzept, SRH Jahresbericht 2024 HzE, RH RLP Personalbedarf 2025). Vertiefung dann per Claude im Browser auf Christians PC.

### T20.I – Punkteliste der Gesamtanalyse
- **Pfade:** `gesamtanalyse/01_inventar/`, Erstbefüllung `gesamtanalyse/register/punkte.csv`.
- **Auftrag:** Aus dem Inventar G0–G6 (`01_inventar/`, alle 43 Threads + Projektchat) und `00_steuerung/PUNKTE_ROH.md` die endgültige Liste der Diskussionspunkte.
  1. Jeder Punkt: ID, Teil (0/A–E), TH/Produkt falls zutreffend, Titel (≤ 6 Wörter), Fundstellen im Inventar, Paket (z. B. D05, D07, E).
  2. Dubletten zusammenführen, nichts verlieren: Abgleich, dass jeder Befund und jede offene Frage aus G1–G6 einem Punkt zugeordnet ist (`01_inventar/ABGLEICH.md`).
  3. Ergänzen: alle Produkte ≥ 0,25 Mio. EUR Zuschussbedarf Plan 2027 (Ergebnisplan Zeile 25, DB) als D-Punkte, Stufe voll/kurz.
  4. Ergebnis kurz: `01_inventar/PUNKTELISTE.md` (Kernaussage, eine Grafik „Punkte je Teil und Stufe“, Liste eingeklappt).

## Welle 2 (nach Punkteliste und Maßstab)
- **T20.D05 – Pilot Kultur:** alle Steckbriefe TH 05 + Layout-Muster (Titel, Kapitelanfang, 2 Steckbriefseiten als PDF) + Generator in `werkzeuge/` (Daten-JSON → Grafik → Seite). Abnahme durch Christian.
- **T20.AB – Datenlage und Gesamtlage**, **T20.C – Risiken und Szenarien** (nach Merge PR #258).

## Welle 3 (nach Abnahme Pilot, höchstens 3 gleichzeitig)
T20.D07 Jugend · T20.D06 Soziales · T20.D04 Schulen und Sport · T20.D01-03 Verwaltung, Service, Ordnung · T20.D08-09 Gesundheit, Bauen, Umwelt · T20.E Querschnitt, Beteiligungen und Klinikum.
