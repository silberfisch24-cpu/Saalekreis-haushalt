# Verwaltungstexte HH 2027 – `texte_2027.jsonl`

Ziel: alle beschreibenden Texte der Verwaltung im Haushaltsplan 2027 wörtlich erfassen, damit später je Amt/Budget
chronologisch Ausgabenlinien und Argumentationen ausgewertet werden können (gleiches Schema für 2020–2027).

## Quelle
- `raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf` (dokument_id `HH2027_T1`, BV 062/2026, 770 S.), Seitentext aus `db/haushalt.sqlite` (Tabelle `seite`, pdfplumber).
- `dokument` = `Entwurf`: Beschlussvorlage, der Vorbericht heißt „zum Haushaltsplanentwurf“ (S. 19). Kein Nachtrag 2027.
- Erzeugt mit `python3 -I data/texte/build_texte_2027.py` (reproduzierbar).

## Nachtrag 16.12.2026: Tabellen und Abbildungen (Vorgabe Christian 22:14, Schema P)
Jetzt **1.433 Zeilen**. Neu:
| abschnitt | Zeilen | Herkunft |
|---|---|---|
| Tabelle (Vorbericht) | 78 | alle Tabellen im Vorbericht S. 19–94, mit pdfplumber `find_tables` erkannt, wörtlich als Markdown (mehrzeilige Zellen mit `<br>`); davon 1 Bildtabelle (36332 Kennzahlen, S. 82) vom Seitenbild abgeschrieben |
| Abbildung (Vorbericht) | 13 | alle Diagramme S. 24–91: Titel, Achsen, Legende, gedruckte Werte bzw. Verweis auf die Tabelle mit denselben Werten; zwei mit „[aus Grafik abgelesen]“ (S. 61 soziale Leistungen je Fall, S. 91 Abfallmengen 2014–2025) |
| Tabelle (Produkt) | 140 | Grund- und Kennzahlentabellen der Produktblätter (99 Produkte; abschnitt `Tabelle` lt. Festlegung Koordinator 22:20) aus `data/hh2027/kennzahlen.csv`, Druckwerte (`roh`) |

- Tabellen stehen **nicht mehr zusätzlich** im Fließtext: der Vorbericht wird jetzt direkt mit pdfplumber gelesen, Tabellenbereiche werden ausgespart und an ihrer Stelle als eigene Zeile eingefügt (Reihenfolge und Gliederungspfad bleiben). Die Fließtext-Zeilen des Vorberichts ändern sich dadurch gegenüber #229 (Tabellenzahlen fehlen dort jetzt).
- `ueberschrift` einer Tabelle = Gliederungspfad + Tabellentitel (Zeile direkt darüber oder „Abbildung …“-Unterschrift); ohne Titel nur der Pfad.
- Bild-Inhalte (Diagramme, Bildtabelle) sind von Hand vom Seitenbild erfasst in `data/texte/abbildungen_2027.json` und werden vom Skript eingelesen.
- Prüfung: Für alle Tabellenzeilen steht jedes Wort/jede Zahl auf der Belegseite (Ausnahme: 2 Spaltenköpfe mit „*“ aus der DB). Sichtvergleich mit dem Seitenbild für S. 26, 27, 36, 37, 38, 40, 62, 63, 76, 82: übereinstimmend. Skript zweimal gelaufen, Ausgabe byte-gleich.
- Grenzen: Kleine Tabellen ohne Rahmenlinien (z. B. Landkreis-/Landeszuweisung KiFöG S. 76, Formelzeilen der Bilanzkennzahlen S. 23–25) erkennt pdfplumber nicht als Tabelle; sie stehen weiter im Fließtext. Bei einigen Tabellen ist der „Titel“ eine Kopfzeile (z. B. „2023 2024 2025 2026“). Achsenbeschriftungen von Vektordiagrammen (z. B. S. 41) stehen zusätzlich im Fließtext.

### Nacharbeit „ein Betrag je Zelle“ (16.12.2026, Vorgabe Koordinator/P)
- Blöcke mit untereinander gedruckten Beträgen (Erträge/Aufwendungen/Zuschuss, „darunter“-Zeilen, Fallzahlen) sind in Einzelzeilen mit eigener Bezeichnung aufgeteilt; umbrochene Bezeichnungen werden wieder zusammengesetzt, eine überzählige erste Zeile (z. B. „99-1 Personalbudget“, „SGB XII“) steht als Zwischenzeile ohne Beträge davor.
- Leere Zwischenspalten aus verbundenen Zellen sind entfernt; Wertzeilen ohne Bezeichnung, die zum Bezeichnungsblock der Vorzeile gehören, sind angehängt (z. B. S. 59 SGB XII).
- Zwei Tabellen liest pdfplumber mit verschobenen Spalten; sie sind vom Seitenbild erfasst und ersetzen die automatische Fassung (`ersetzt_tabelle` in `abbildungen_2027.json`): S. 37 Abschreibungen/Sonderposten/Tilgung, S. 79 Kennzahlen Schulsozialarbeit.
- Ergebnis: 0 Zellen mit mehr als einem Betrag. Einzige Zelle mit zwei Zahlengruppen ist eine Bezeichnung mit Kontonummern (S. 77, „531207/51.1003 + 531809/51.1003*“), kein Betrag.

## Inhalt Erstfassung #229 (1.181 Zeilen, rund 466.000 Zeichen)
| ebene | Zeilen | Herkunft |
|---|---|---|
| Vorbericht | 129 | Budgetierungsrichtlinie S. 11–14 (abschnitt `Sonstiges`) und Vorbericht S. 19–94, zerlegt nach Gliederung |
| Teilhaushalt | 17 | Einleitungsseiten Budget 1–10 (Produktgruppen-/Produktlisten), S. 281–761 |
| Produkt | 1.035 | Produktblätter aller 147 Produkte: Export `data/hh2027/produktinfo.jsonl` (= DB `textabschnitt`) + 2 ergänzte Erläuterungen (S. 329, 680), die dort fehlten |

## Regeln
- **Eine Zeile je Textabschnitt und Seite.** Ein Vorbericht-Abschnitt über mehrere Seiten wird je Seite geteilt
  (gleiche `ueberschrift`), damit jede Zeile eine exakte Belegseite hat. Produkttexte: `seite` = Anfangsseite des Abschnitts.
- `ueberschrift` im Vorbericht = Gliederungspfad, z. B. `Vorbericht > III. Haushaltsjahr 2027 > Teilbudget 07 - Jugendamt > Budget 07 Jugendamt > Produkt 36111 …`;
  bei Produkten die Originalüberschrift des Produktblatts (`Produktbeschreibung`, `Zielgruppe`, `Produktverantwortung` …).
- `ebene` = Ort der Textstelle im Plan (Vorbericht / Teilhaushalt / Produkt). Bezüge stehen in `th`, `budget`, `amt`, `produkt_nr`:
  - `th` = Teilhaushalt 01–10 (Querbudgets 99-x: `null`).
  - `budget` = Berechtigungsbudget lt. S. 15 (z. B. `06-4`; Jugendamt `07`, Finanzleistungen `10`), Querbudgets `99-x`.
    Produkte, die mehreren Berechtigungsbudgets zugeordnet sind (z. B. Schulen 04-1 und 04-2), mit `; ` getrennt.
  - `amt` = Bezeichnung des Berechtigungsbudgets lt. S. 15 (in 2027 = Amt/Stabsstelle).
- `abschnitt`-Zuordnung: Produktbeschreibung und Zielgruppe → `Beschreibung`; Produktverantwortung und Personaleinsatz → `Personal`;
  Rechtsbindungsgrad → `Rechtsbindung`; Erläuterungen → `Erlaeuterung`. Vorbericht: Querbudget 99-1 → `Personal`;
  Hochbau/Tiefbau (Anlage 3), Verpflichtungsermächtigungen, bewegliches Anlagevermögen → `Investitionen`; sonst `Erlaeuterung`.
- Text wörtlich aus dem Seitentext, nur die Seitenzahl-Kopfzeile entfernt. Tabellen im Vorbericht (Budgetzahlen) bleiben als Text im Abschnitt stehen.
- Zuordnungen wie im Original 2027, keine Überleitung auf andere Jahre.

## Nicht erfasst (bewusst)
- Tabellenteile ohne Fließtext: Anlagen 1–4 zum Vorbericht (S. 95–116), Produktübersicht, Gesamthaushalt, Stellenplan (S. 117–280),
  Teilergebnis-/Teilfinanzpläne, Grund- und Kennzahlentabellen (Zahlen liegen in `data/hh2027/kennzahlen.csv`), Anlagen S. 768–770.
- Allgemeine Angaben S. 5–8 (Strukturdaten) und Teil II (Wirtschaftspläne der Beteiligungen, keine Verwaltungstexte).

## Prüfung (16.12.2026)
- **Vollständigkeit gegen Inhaltsverzeichnis (S. 3):** Budgetierungsrichtlinie 4/4 Seiten, Vorbericht 76/76 Seiten mit Text erfasst,
  alle 10 Teilhaushalts-Einleitungen erfasst, 146 von 147 Produkten mit Beschreibung (41442 Impfzentrum hat im Original nur Produktverantwortung, S. 704).
  Alle 24 Berechtigungsbudgets und 6 Querbudgets (99-1, -4, -6, -7, -8, -9) mit Vorbericht-Erläuterung sind über `budget` auffindbar.
- **Seitenbelege, vollständig:** Für alle 1.181 Zeilen steht jedes Wort des Textes auf der angegebenen Seite (bzw. bei
  seitenübergreifenden Produkttexten auf Seite + Folgeseite); 1.138 Zeilen sind sogar als zusammenhängender Text enthalten. Die übrigen
  43 sind Produktblätter mit zweispaltigem Kopf (Produktverantwortung | Personaleinsatz), deren Zeilen im Export entflochten sind.
- **Stichprobe gegen das PDF (pdfplumber direkt, 12 Zufallszeilen, Seed 2027):** 12/12 übereinstimmend.

## Bekannte Grenzen
- Im DB-Export ist bei wenigen Produkten der Rechtsbindungsgrad mit der Zielgruppe verschmolzen (z. B. 11114, S. 290) – übernommen wie in der DB.
- Unterüberschriften im Vorbericht werden über Gliederungszeichen erkannt; Aufzählungspunkte bleiben im Text.
