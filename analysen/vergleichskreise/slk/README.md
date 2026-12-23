# Salzlandkreis: Haushalt 2026 als eigene Datenbank

**Stand 23.12.2026 (T42).** Vollständig erfasst nach den gemeinsamen Regeln in [`../README.md`](../README.md). Diese Datenbank ist von der Saalekreis-Datenbank getrennt. Sie enthält Planwerte und noch keine Vergleichsaussage.

**Kern**

- Beschlossener Haushalt vom 03.12.2025, vom Landesverwaltungsamt mit Haushaltssperre genehmigt. Kreisumlage 38,22 v. H. Ein Nachtrag wurde nicht gefunden.
- Alle Teilhaushalte, Produkte, Leistungen, Investitionsmaßnahmen und Stellen sind erfasst. Die Summen stimmen mit dem Druck und mit § 1 der Satzung überein.
- **Zuschüsse je Produkt sind gesperrt.** Der Plan druckt sie nur mit verteilten Gemeinkosten für Gebäude, IT und zentrale Dienste. Der Saalekreis verteilt diese Kosten nicht auf diese Weise.
- Verwendbar sind vier Produkte des Jobcenters (31230 bis 31260), neun reine Leistungsaufwendungen aus dem Vorbericht und der Umlagesatz. Den Umlagesatz nur je Umlagegrundlage vergleichen, weil der Saalekreis 2026 staffelt (39, 41 und 45 v. H., HH2026_T1 S. 9).

## Dateien

| Datei | Inhalt |
|---|---|
| `erfassen.py` | Liest die PDFs und schreibt `daten/*.csv`; enthält die eigenen Gegenproben |
| `festlegungen.py` | Von Hand festgelegt: Satzung, Seiten, Bezeichnungen, Kennzahlen aus Text, Zuordnung, Lücken, Erklärungen |
| `daten/` | Ergebnis je Tabelle |
| `vergleich_slk.sqlite`, `PRUEFBERICHT.md` | Erzeugt von `../baue_db.py` |

Neu bauen (Repo-Root): `python3 -I analysen/vergleichskreise/slk/erfassen.py --neu`, danach `python3 -I analysen/vergleichskreise/baue_db.py slk`.
Quellen: `/mnt/project-files/vergleichskreise/salzlandkreis/` (Liste in `QUELLEN.md`), Einwohner aus dem Statistischen Bericht 6A102 zum 31.12.2024.

## Fassungen

Beide Fassungen sind derselbe beschlossene Haushalt. Der Plan druckt Ergebnisse vor und nach der Verteilung der Kostenstellen.

| Fassung | Gilt | Inhalt |
|---|---|---|
| Beschluss vor Verteilung | nein | Gesamt- und Teilergebnispläne S. 107–160. Näher an der Darstellung des Saalekreises, aber ohne Werte je Produkt |
| Beschluss | ja | Ergebnispläne S. 165–177, Produkte und Leistungen S. 80–93, Finanzplan S. 108–109, Investitionen S. 95–102 und Teilfinanzpläne A, Stellen S. 184–273 |

## Eigenheiten der Quelle

- **Produktwerte:** Je Leistung druckt der Plan nur Ertrag, Aufwand, Personalkosten und Ergebnis. Sie stehen in den Zeilen 9, 17, 10 und 25. Zeile 22 bleibt leer, weil das Ergebnis die Verteilung enthält. Ausnahme sind die vier freigegebenen Produkte im Teilhaushalt 5: Dort ist Zeile 22 gleich Zeile 25 (`herkunft = berechnet`). Ein Produktwert ist die Summe seiner Leistungen (`herkunft = berechnet`). Für 2027–2029 ist nur das Ergebnis gedruckt.
- **Teilhaushalt 5** (Jobcenter, allgemeine Finanzwirtschaft) ist vor und nach Verteilung gleich. Dort stören die Gemeinkosten nicht.
- **Mehrere Teilhaushalte:** Neun Produkte liegen in zwei bis vier Teilhaushalten. Jeder Teil hat eine eigene Zeile mit `th_nr`, die Teile sind zu addieren.
- **Zuweisungen des Landes:** Die besonderen Ergänzungszuweisungen für Jugendhilfe, Schülerbeförderung und Kreisstraßen (14.733.400 EUR, S. 33) sind zentral in 61100 gebucht, nicht in den Fachprodukten.
- **Produkt 36340** fasst §§ 41, 42 und 35a SGB VIII zusammen. Getrennt sind sie nur je Leistung (36340.01 bis .03).
- **ÖPNV 2026** enthält 2.163.000 EUR durchgereichten Ausgleich für das Deutschlandticket.
- **Finanzplan:** Kredite für Investitionen und zur Liquidität stehen als Unterzeilen `Investition` und `Liquidität`; Zeile 25 und 26 ist ihre Summe.
- **Stellen:** Beamte in Eigenbetrieben und Altersteilzeit stehen nicht in den Summen der Teilpläne. Gruppe `Sonstige` nicht zu Beamten und Arbeitnehmern addieren.
- **Vorläufiges Ergebnis 2024:** kein Jahresabschluss. Der Druck stimmt bei den außerordentlichen Posten in sich nicht überein (67.699,90 EUR).

## Geprüft

- 981 Summenprüfungen der gemeinsamen Prüfung, keine offene Abweichung (`PRUEFBERICHT.md`).
- Eigene Gegenproben ohne offene Abweichung: Leistungen gegen jede gedruckte Zwischensumme, beide Produktübersichten gegeneinander, Investitionsprogramm gegen Teilfinanzpläne, Verpflichtungsermächtigungen gegen § 3 der Satzung, Einzelstellen gegen alle Summen, ausgewählte Produkte des Vorberichts gegen die Leistungen.
- Jede Kennzahl steht gedruckt auf ihrer angegebenen Seite; das Skript bricht sonst ab.

## Was fehlt

Tabelle `luecke`. Wichtig: Genehmigungsbescheid (nur Pressemitteilung), Fallzahlen der Hilfen zur Erziehung und der Sozialleistungen, Leistungsdaten des ÖPNV, Produktblätter und Sachkonten.
