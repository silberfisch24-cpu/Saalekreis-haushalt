# Verwaltungstexte Haushalt 2026 – `texte_2026.jsonl`

Stand 16.12.2026 · Erfassung der beschreibenden Texte der Verwaltung zum HH 2026
(Satzung/Plan BV 871/2025 und 1. Nachtrag BV 973/2026), Grundlage für die spätere
chronologische Auswertung je Amt/Budget (Ausgabenlinien, Argumentationen 2020–2027).

## Schema (identisch für alle Jahre 2020–2027)
Eine Zeile je Textabschnitt:
`jahr, dokument (Plan|Nachtrag|Entwurf|Kurzfassung), quelle_pdf, seite, ebene (Vorbericht|Teilhaushalt|Budget|Amt|Produkt), th, budget, amt, produkt_nr, produkt_name, abschnitt (Beschreibung|Ziele|Auftragsgrundlage|Rechtsbindung|Personal|Kennzahlen|Erlaeuterung|Investitionen|Sonstiges), ueberschrift, text`

- **Text wörtlich** (pdfplumber-Seitentext aus `db/haushalt_2026.sqlite`, Tabelle `seite`; Produkttexte aus Tabelle `textabschnitt`). Keine Zusammenfassung, keine Korrektur.
- **Zuordnung wie im Original 2026**, keine Überleitung auf andere Jahre.
- Fließtexte (Vorbericht, Anlage 3, Nachtrag-Vorbericht) sind an **Überschriften und Seitengrenzen** geteilt: jede Zeile hat genau eine Seite; ein Abschnitt über drei Seiten ergibt drei Zeilen mit gleicher `ueberschrift`.

## Werteformate 2026 (einheitlich nach `/mnt/project-files/texte/SCHEMA_EINHEITLICH.md`, Referenz PR #229)
- `ebene` = **Fundort**: `Vorbericht` (Vorbericht Teil I, Satzung, Budgetierungsrichtlinie, Vorlagen, Anlagen 2/3, Nachtrag-Vorbericht und Änderungsübersicht – auch wenn der Abschnitt ein Budget, Amt oder Produkt behandelt), `Teilhaushalt` (Budget-Deckblätter S. 289–765), `Produkt` (Produktseiten S. 292–771).
- `th`: Teilhaushalt = Fachbudget `01`–`10`; bei Querbudgets 99-x und allgemeinen Abschnitten `null`.
- `budget`: nur Kennziffer der feinsten Zuordnung: Berechtigungsbudget (`06-3`, `99-1`), sonst Fachbudget (`04`, `07`). Mehrere mit `; `.
- `amt`: Bezeichnung dieses Budgets ohne Kennziffer aus Tabelle `budget` bzw. Übersicht S. 15 (z. B. `Jugendamt`, `Personal`, `Amt für Bildung und Ausbildungsförderung`). Wo das Original nur ein Fachbudget nennt (z. B. Budget 04, 07, 10), steht dessen Bezeichnung. Im Nachtrag wird die Amtszeile der Budgettabelle übernommen (z. B. `ÖPNV (54711)` für 06-3).
- `amt` = `null` (152 Zeilen, alle `ebene` Vorbericht): Abschnitte ohne Budgetbezug – Überblick, Satzung, Budgetierungsrichtlinie, Berechtigungsbudgets, Vorlagen, Anlage 2, Anlage 3 Kreisumlage, Vorbericht-Teile I (Rückblick), II allgemein (Ergebnis-/Finanzplan, FAG, Kreisumlage, Investitionen, Verschuldung) und III (Finanzplanung), im Nachtrag Änderungsübersicht und Investitionsteil (nach Maßnahmen gegliedert). Dort ist auch `budget` `null`.
- Produkte 36363 und 41442 fehlen in der Übersicht der Berechtigungsbudgets S. 15; sie tragen deshalb nur ihr Fachbudget (`07` bzw. `08`) mit dessen Bezeichnung.
- `produkt_nr`: fünfstellig; bei Sammelabschnitten mehrere Nummern mit `; ` (z. B. HzE-Produkte 36321; 36331; 36341; 36342; 36343, Teil I S. 75–76).
- Produkt-Abschnitte: Produktbeschreibung→Beschreibung, Ziele→Ziele, Auftragsgrundlage, Rechtsbindungsgrad→Rechtsbindung, Personaleinsatz und Produktverantwortung→Personal, Erläuterungen→Erlaeuterung, Zielgruppe→Sonstiges. Die Originalbezeichnung steht immer in `ueberschrift`.
- Korrektur gegenüber DB: Die Bezeichnung von Budget 10 enthält in Tabelle `budget` angehängten Fließtext; verwendet wird nur „zentrale Finanzleistungen“.

## Umfang (1.345 Zeilen, rund 552.000 Zeichen)
| Quelle | Seiten | Inhalt | Zeilen |
|---|---|---|---|
| HH-Plan Teil I (`HH2026_T1`) | 5, 9–15 | Überblick, Haushaltssatzung, Budgetierungsrichtlinie, Berechtigungsbudgets | 8 |
| HH-Plan Teil I | 19–90 | Vorbericht (I. Rückblick, II. HHJ 2026 mit Querbudgets 99-x und Teilbudgets 01–10, III. Mittelfristige Finanzplanung) | 64 + Zuordnungen Amt/Budget/Produkt |
| HH-Plan Teil I | 289–765 (16 Seiten) | Budget-Deckblätter: Produktgruppen und Produkte je Budget | 16 |
| HH-Plan Teil I | 292–771 | Produkttexte aller 149 Produkte (Verantwortung, Personal, Beschreibung, Zielgruppe, Auftragsgrundlage, Rechtsbindung, Ziele, Erläuterungen) | 1.042 |
| Beschlussvorlage BV 871/2025 | 1–2 | Vorlagentext | 2 |
| Anlage 2 Änderungen zum Entwurf | 1 | Änderungstabelle mit Begründungen | 1 |
| Anlage 3 Abwägung Kreisumlage | 1–18 | vollständiger Abwägungstext inkl. Tabellen | 49 |
| 1. Nachtrag: Vorlage BV 973/2026 | 1–2 | Vorlagentext | 2 |
| 1. Nachtrag (`HH2026_NT1`) | 5, 7–24 | Nachtragssatzung, Vorbericht mit Erläuterung der Planänderungen je Budget/Produkt, Übersicht Änderungen (Tabelle mit Erläuterungsspalte) | 46 |

**Nicht erfasst (bewusst):** Abkürzungsverzeichnis (S. 16–18), Anlagen 1–4 zum Vorbericht (S. 91–124, Tabellen), Gesamt- und Teilpläne (Zahlen, in der DB), Stellenplan (S. 133–288), Übersichten S. 772–774, Teil II Wirtschaftspläne der Beteiligungen, Anlage 3 Anhänge 1–3 (Gemeindedaten), NT-Anlagen und Teilpläne S. 25–93 (nur Zahlen, keine Produkttexte – geprüft: keine Seite mit „Produktbeschreibung“ oder „Erläuterung“). Teilhaushalte 2026 enthalten **keine** eigenen Budget-Einleitungstexte außer den Deckblättern; die budgetbezogenen Erläuterungen stehen im Vorbericht ab S. 33.

## Prüfung
1. **Vollständigkeit gegen Inhaltsverzeichnis** (Teil I S. 3, NT S. 3): alle Textbereiche oben vollständig. Fließtextbereiche Zeichenbilanz (ohne Leerraum): Vorbericht S. 19–90 72/72 Seiten, 144.644 von 144.786 Zeichen (Rest = entfernte Seitenzahl-Kopfzeilen); NT S. 7–24 18/18 Seiten, 30.420/30.453; Anlage 3 18/18 Seiten, 31.440/31.466.
2. **Produkte:** 149 von 149 Produkten aus `data/hh2026/produkte.csv` haben Texte. Zwei Produkte (36363, 41442) fehlen in der Übersicht der Berechtigungsbudgets S. 15 und tragen nur das Fachbudget.
3. **Seitenbelege:** Für alle 1.345 Zeilen steht die erste Textzeile wörtlich (Leerraum ignoriert) auf der belegten Seite (Produkte: Seite bis Seite+3). Stichprobe von Hand: Teil I S. 72 (36111 Elternbeiträge), S. 505 (42415 Ziele), S. 339 (11164 Beschreibung), NT S. 17 (Mehrzweckhalle Landsberg) – stimmen.
4. **Bekannte Grenze:** Bei 54 Produktabschnitten (v. a. Produktverantwortung, zweispaltiges Layout mit Personaleinsatz) hat der Parser aus T2 die Spalte „Personaleinsatz“ abgetrennt; der Text ist wörtlich, aber nicht in Seitenreihenfolge zusammenhängend. Die Überschriftenerkennung im Vorbericht ist heuristisch: Tabellenzeilen werden teilweise als Zwischenüberschrift erkannt (z. B. „Eigenkapitalquote I“); Text und Seite bleiben davon unberührt.

## Ergänzung Tabellen, Kennzahlen und Abbildungen (16.12.2026, Folgeauftrag)
Zusätzliche 388 Zeilen (gesamt 1.733), gleiche Datei und Felder. `abschnitt` hat dafür zwei weitere Werte: `Tabelle` und `Abbildung` (Vorgabe Koordinator).

| Teil | Zeilen | Verfahren |
|---|---|---|
| Tabellen im Vorbericht S. 19–90, Anlage 3 und NT S. 7–24 | 80 | pdfplumber-Tabellenerkennung, Zeilen wörtlich aus dem Textbereich der Tabelle; **ein Betrag je Zelle**: jeder Lauf von Zahlen (ab zwei Zahlen oder am Zeilenende) wird je Zahl eine Spalte, € und % bleiben an der Zahl, Text davor/danach (z. B. Erläuterung im Nachtrag S. 20–24) bleibt eine Zelle; Kopfzeile ungeteilt. `ueberschrift` = „Tabelle zu: <Abschnitt>“ |
| Tabellen als Bild (Jugendamt S. 70, 72, 73, 75, 78, 79) | 8 | aus dem Seitenrender von Hand abgeschrieben, `ueberschrift` mit „[aus Bild abgeschrieben]“ |
| Kennzahlen der Produktblätter | 141 | je Produkt und Kennzahlentabelle eine Markdown-Tabelle aus `data/hh2026/kennzahlen.csv` (Spalte `roh`, 2.951 Werte), `abschnitt` = `Tabelle`, `ueberschrift` = „Kennzahlen – <Tabelle>“ (Festlegung Koordinator, SCHEMA_EINHEITLICH) |
| Produktverantwortung und Personaleinsatz | 148 | Kopfblock der Produktseite vollständig in Originalzeilen (schließt die bisher abgetrennte Spalte „Personaleinsatz“ ein) |
| Abbildungen | 10 | Titel, Diagrammart, Legende; Werte aus Datenbeschriftung oder Verweis auf die Tabelle mit denselben Werten. Abfallmengen S. 86 „[aus Grafik abgelesen]“ (± 250 t, Teile von der Legende verdeckt) |

**Ausgelassen:** Budgettabellen im Plan-Vorbericht (Erträge/Aufwendungen/Zuschuss je Budget) – Zahlen stehen bereits in `data/budgets_vorbericht.csv`; Teilergebnis- und Teilfinanzpläne (DB). Im Nachtrag sind die Budgettabellen enthalten (Plan/Plan neu/Nachtrag).

**Prüfung:** Zellen mit mehr als einem Betrag: 0 (einzige Zelle mit zwei Zahlenfolgen ist die Kontenangabe „531207/51.1003 + 531809/51.1003*“ S. 74 – Sachkonto/Maßnahme, kein Betrag). Alle 2.694 Zahlen der erkannten Tabellen stehen auf der belegten Seite (Seitentext, Leerraum ignoriert). Bild-Tabellen und abgelesene Werte haben keine Textebene: von Hand gegen den Render (150 dpi) abgeschrieben, Stichprobe zweimal gelesen; P sollte sie gegen das PDF prüfen.

**Zuordnung:** Tabellen erben `th/budget/amt/produkt` vom Textabschnitt der Seite, der die Tabelle enthält; nennt die Tabelle genau ein Berechtigungsbudget (z. B. NT „03-2 Straßenverkehrsamt“), gilt dieses. Bild-Tabellen tragen das Produkt aus ihrem Tabellenkopf (36341, 36342, 36343) bzw. Abschnitt (36111 Gastkinder, 36311 Schulsozialarbeit). Mehrbudget-Tabellen (NT S. 20–24) und allgemeine Vorberichtstabellen haben `budget`/`amt` `null`.

## Erzeugung
`python3 -I data/texte/build_texte_2026.py` aus dem Repo-Root erzeugt die jsonl byte-gleich neu (zweimal geprüft, SHA-256 identisch).
Liest nur `db/haushalt_2026.sqlite`, `data/dokumente_2026.csv`, `data/hh2026/produkte.csv`, `data/hh2026/amt_produkt.csv`.
