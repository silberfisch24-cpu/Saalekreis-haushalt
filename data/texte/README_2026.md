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

## Werteformate 2026
- `th`: Teilhaushalt = Fachbudget, zweistellig (`"01"` … `"10"`); bei Querbudgets 99-x `null`.
- `budget`: Kennziffer + Bezeichnung aus Tabelle `budget`, z. B. `"07 Jugendamt"`, `"99-1 Personal"`.
- `amt`: Berechtigungsbudget (= Amt) aus der Übersicht S. 15, z. B. `"06-3 Stabsstelle Soziale Steuerung …"`; bei Produkten mit mehreren Berechtigungsbudgets durch `; ` getrennt.
- `produkt_nr`: fünfstellig; bei Sammelabschnitten im Vorbericht mehrere Nummern mit `, ` (z. B. HzE-Produkte 36321, 36331, 36341, 36342, 36343, Teil I S. 75–76).
- `ebene` ergibt sich aus der feinsten erkannten Zuordnung (Produkt > Amt > Budget > Vorbericht).
- Produkt-Abschnitte: Produktbeschreibung→Beschreibung, Ziele→Ziele, Auftragsgrundlage, Rechtsbindungsgrad→Rechtsbindung, Personaleinsatz und Produktverantwortung→Personal, Erläuterungen→Erlaeuterung, Zielgruppe→Sonstiges. Die Originalbezeichnung steht immer in `ueberschrift`.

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
2. **Produkte:** 149 von 149 Produkten aus `data/hh2026/produkte.csv` haben Texte. Zwei Produkte ohne Amtszuordnung, weil sie in der Übersicht der Berechtigungsbudgets S. 15 fehlen: 36363, 41442.
3. **Seitenbelege:** Für alle 1.345 Zeilen steht die erste Textzeile wörtlich (Leerraum ignoriert) auf der belegten Seite (Produkte: Seite bis Seite+3). Stichprobe von Hand: Teil I S. 72 (36111 Elternbeiträge), S. 505 (42415 Ziele), S. 339 (11164 Beschreibung), NT S. 17 (Mehrzweckhalle Landsberg) – stimmen.
4. **Bekannte Grenze:** Bei 54 Produktabschnitten (v. a. Produktverantwortung, zweispaltiges Layout mit Personaleinsatz) hat der Parser aus T2 die Spalte „Personaleinsatz“ abgetrennt; der Text ist wörtlich, aber nicht in Seitenreihenfolge zusammenhängend. Die Überschriftenerkennung im Vorbericht ist heuristisch: Tabellenzeilen werden teilweise als Zwischenüberschrift erkannt (z. B. „Eigenkapitalquote I“); Text und Seite bleiben davon unberührt.

## Erzeugung
Skript außerhalb des Repos (Auftrag: nur diese zwei Dateien ändern):
`/mnt/project-files/texte/erfassung_texte_2026.py`, Aufruf aus dem Repo-Root mit `python3 -I <pfad>`.
Liest nur `db/haushalt_2026.sqlite`, `data/dokumente_2026.csv`, `data/hh2026/produkte.csv`, `data/hh2026/amt_produkt.csv`.
