# Verwaltungstexte Haushaltsplan 2025 – `texte_2025.jsonl`

Stand 16.12.2026. Wörtliche Erfassung aller beschreibenden Texte der Verwaltung im HH-Plan 2025
(Beschluss, BV 724/2024/1) und im 1. Nachtrag 2025 (BV 833/2025). Ziel: spätere Auswertung je Amt/Budget
über die Jahre (Ausgabenlinien, Argumentationen). **Keine Zusammenfassung, keine Bewertung, keine Überleitung** –
Zuordnungen (TH, Budget, Amt, Produkt) so wie im Plan 2025.

## Schema (identisch für alle Jahre 2020–2027)
Eine JSON-Zeile je Textabschnitt:
`jahr, dokument (Plan|Nachtrag|Entwurf|Kurzfassung), quelle_pdf, seite, ebene (Vorbericht|Teilhaushalt|Budget|Amt|Produkt),
th, budget, amt, produkt_nr, produkt_name, abschnitt (Beschreibung|Ziele|Auftragsgrundlage|Rechtsbindung|Personal|Kennzahlen|Erlaeuterung|Investitionen|Sonstiges), ueberschrift, text`

- Feldauslegung nach `SCHEMA_EINHEITLICH.md` (Vorgabe P): `ebene` = Fundort, `quelle_pdf` = Dateiname ohne Pfad (liegt in `raw/pdf/`), leere Werte `null`.
- `seite` = PDF-Seite = gedruckte Seitenzahl (2025 deckungsgleich, Plan und Nachtrag). Jeder Abschnitt liegt auf genau einer Seite;
  läuft ein Abschnitt über mehrere Seiten, folgt je Seite ein eigener Datensatz mit `ueberschrift` „… (Forts.)“.
- `th` = Teilhaushalt („01“–„10“), `budget` = Berechtigungs-/Querbudget lt. S. 15 f. („06-1“, „99-4“), `amt` = Bezeichnung dieses Budgets lt. S. 15 f.

## Umfang und Quellen (1.448 Abschnitte: 1.211 Text + 97 Tabellen/Abbildungen im Textteil + 140 Kennzahlentabellen)

| dokument | ebene | abschnitt | Anzahl | Quelle |
|---|---|---|---|---|
| Plan | Vorbericht | Sonstiges | 17 | Allgemeine Angaben S. 5–8, Budgetierungsrichtlinie S. 11–14, Berechtigungsbudgets S. 15 (neu aus PDF; Fundort Vorspann, daher ebene Vorbericht) |
| Plan | Vorbericht | Erlaeuterung | 114 | Vorbericht S. 19–85 (neu aus PDF, gegliedert nach Überschriften) |
| Plan | Teilhaushalt | Beschreibung | 16 | Einleitungsseiten Budget 1–10 (Produktgliederung, Budgeteinheiten) |
| Plan | Produkt | Beschreibung/Ziele/Auftragsgrundlage/Rechtsbindung/Personal/Erlaeuterung | 1.043 | Bestand `db/haushalt_2025.sqlite` (= `data/hh2025/produktinfo.jsonl`, 1.042) + 1 ergänzte Erläuterung (S. 690) |
| Nachtrag | Vorbericht | Erlaeuterung | 21 | Vorbericht 1. Nachtrag S. 7–17 + Korrekturblatt S. 17 (`2025_NT1_Korrektur-Vorbericht-Ruecklagen.pdf`) |
| Plan | Vorbericht | Tabelle | 77 | Tabellen S. 7 und S. 19–85 als Markdown (pdfplumber, Kopf + alle Zeilen wörtlich), darin 2 Tabellen nur als Bild (S. 71, 74, abgeschrieben) |
| Plan | Vorbericht | Abbildung | 7 | Grafiken S. 6, 22, 23, 31, 36, 66, 82 (Seiten gerendert und gelesen) |
| Nachtrag | Vorbericht | Tabelle | 13 | Tabellen im Nachtrag-Vorbericht S. 8–16 |
| Plan | Produkt | Tabelle | 140 | Kennzahlentabellen der Produktblätter („Kennzahlen – Grundzahlen“ u. a.), aus `data/hh2025/kennzahlen.csv` (= DB-Tabelle `kennzahl`), Werte als gedruckter Rohwert |

Abschnitt-Zuordnung Produktinfo: Produktbeschreibung und Zielgruppe → Beschreibung; Produktverantwortung und Personaleinsatz → Personal;
Rechtsbindungsgrad → Rechtsbindung; die Originalbezeichnung steht in `ueberschrift`.
Vorbericht: `produkt_nr`/`budget` werden nur gesetzt, wenn die Überschrift sie nennt (z. B. „Produkt 24111 – Schülerbeförderung“, „Teilbudget 06 – Soziales“).

**Nicht erfasst (bewusst):** Haushaltssatzung S. 9–10 (Rechtstext, Werte in DB), Abkürzungsverzeichnis S. 17–18, Anlagen 1–4 zum Vorbericht
S. 86–118 und Produktübersicht/Gesamthaushalt/Stellenplan (Tabellen), Teilergebnis-/Teilfinanzpläne (Zahlen), Kennzahlentabellen der Produkte,
Teil II (Wirtschaftspläne der Beteiligungen), Nachtrag S. 18–61 (Änderungslisten und Pläne). Der vorhandene Datensatz `data/vorbericht_abschnitte.jsonl`
(Quelle `2025_plan`, 39 Abschnitte, ohne Seitenangabe) wurde **nicht** übernommen, sondern durch die seitengenaue Neuerfassung ersetzt.

## Tabellen und Abbildungen (Nachtrag 16.12.2026, Auftrag Christian 22:14)
- `abschnitt` = `Tabelle` bzw. `Abbildung`, `ebene` = Fundort (`Vorbericht`). `ueberschrift` = „Tabelle S. n Nr. k – Vorberichtsabschnitt – Titelzeile über der Tabelle“.
  Zuordnung (TH/Budget/Produkt) vom umgebenden Vorberichtsabschnitt; nennt die Titelzeile eine Produktnummer in Klammern (S. 72), gilt diese.
- Abbildungen: Titel, Beschriftung, Werte. Stehen die Werte in einer Tabelle derselben Seite (S. 31) oder in der Grafik (S. 36, 66), sind sie übernommen;
  nur aus der Kurve geschätzte Werte (S. 82 Abfallmengen, auf ca. 100 t) tragen in `ueberschrift` den Zusatz „[aus Grafik abgelesen]“.
  Kreisdiagramme S. 22/23 haben keine Zahlen (Werte in der Tabelle S. 22). Karte S. 6 ohne Zahlen.
- **Ein Betrag je Zelle** (SCHEMA_EINHEITLICH, Nacharbeit 16.12. 22:36): Druckblöcke mit mehreren Beträgen untereinander (Erträge/Aufwendungen/Zuschuss,
  Stellenarten S. 35, SGB-II-Tabelle S. 63) sind in getrennte Zeilen mit eigener Bezeichnung „Vorsatz – Bezeichnung“ aufgeteilt (z. B. „99-8 IT Miete & Wartung – Erträge“).
  Verbundene Zelle S. 7 (VerbGem Weida-Land) auf ihren eigenen Text gekürzt, Zeile „Verband“ als eigene Zeile. Einzelwerte, die pdfplumber als eigene Zeilen liest
  (Spalte „Veränderung“ im Nachtrag), und um eine Spalte versetzte Spaltenköpfe sind zusammengeführt. Kontrolle: 0 Zellen mit mehr als einem Betrag;
  Stichprobe 15 Tabellen (Seed 11) zahlengleich mit dem PDF-Seitentext (15/15).
- **Kennzahlentabellen der Produktblätter** (Einheitlichkeit mit 2021/2026, Koordinator 22:20): je Seite/Produkt/Tabelle ein Datensatz, Spalten wie gedruckt (Ergebnis/Plan je Jahr).
  20 Werte, die der Bestandsparser wegen Druckfehlern verworfen hat (`data/hh2025/kennzahlen_verworfen.csv`, z. B. „-230,500,00“), fehlen in diesen Tabellen.
  Stichprobe 12 Kennzahlentabellen (Seed 3): alle Werte auf der PDF-Seite gefunden (12/12).
- **Ausgelassen, weil schon in der DB:** Anlagen 1–4 zum Vorbericht S. 86–118 (`anlage_zeile`),
  Änderungslisten Nachtrag S. 18–19 (`planaenderung`), Gesamt-/Teilpläne (`wert`), Berechtigungsbudgets S. 15 (`budget`). Einzeilige Rahmen/Textkästen ohne Tabellenstruktur
  sind nicht als Tabelle erfasst (Text steht schon im Abschnitt).
- **Prüfung Tabellen:** 12 zufällige Tabellen (Seed 7), alle Zahlen im Markdown gegen den PDF-Seitentext: 12/12 ohne Abweichung. Abgeschnittene Randwerte
  (rechter Tabellenrand, S. 72) werden durch erweiterten Zellausschnitt vollständig gelesen. Mehrzeilige Zeilenbeschriftungen stehen teils als eigene Zeile (wie im Druck umbrochen).

## Prüfung
- **Vollständigkeit gegen Inhaltsverzeichnis (S. 3–4):** Vorbericht S. 19–85 lückenlos (jede Seite ≥ 1 Datensatz); Nachtrag-Vorbericht S. 7–17 lückenlos;
  alle 16 Nicht-Tabellenseiten der Teilhaushalte S. 283–775 erfasst; 148 von 150 Produkten mit Produktbeschreibung. Ohne Beschreibung:
  21623 (Sekundarschule „Würdetal“, ab 2024 in anderem Produkt) und 41442 (Impfzentrum) – im Druck ohne Beschreibungsblock.
  31552 und 41442 haben keine Budgetzuordnung auf S. 15 f. (`budget`/`amt` leer).
- **Erläuterungen:** PDF-Seiten mit „Erläuterung(en)“ im Produktteil: 43; erfasst 39 Datensätze. Die übrigen Texte (S. 299, 593, 595, 693) sind im Bestand
  innerhalb anderer Abschnitte enthalten (Volltextsuche geprüft für S. 299 und 593).
- **Stichprobe Seitenbelege:** 25 zufällige Datensätze (Seed 2025), je 12 Prüfwörter aus dem Text auf der angegebenen PDF-Seite gesucht: 25/25 vollständig gefunden.
- **Bekannte Grenzen:** Text aus `pdftotext` (Lesereihenfolge); in Vorberichtsseiten mit eingebetteten Tabellen stehen Tabellenzeilen als Fließtext.
  Die Gliederung des Vorberichts nutzt erkannte Überschriften; sehr kurze Abschnitte (< 150 Zeichen) bleiben im vorherigen Abschnitt.
  Im Nachtrag S. 10 lautet eine Überschrift im Original „Teilbudget 05-1 – Räumliche Planung, Bauen, Umwelt“ (Zuordnung wie gedruckt übernommen).

## Erzeugung
`python3 -I data/texte/build_texte_2025.py` (aus dem Repo-Root; benötigt `pdftotext`). Ergebnis ist deterministisch.
