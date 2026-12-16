# Verwaltungstexte Haushaltsplan 2023 (`texte_2023.jsonl`)

Stand 16.12.2026. Wörtliche Erfassung der beschreibenden Texte der Verwaltung aus dem Haushaltsplan 2023,
damit später je Budget/Amt/Produkt Ausgabenlinien und Argumentationen chronologisch ausgewertet werden können.
Schema identisch zu den Dateien 2020–2027 (eine JSON-Zeile je Textabschnitt).

## Quelle
- `raw/pdf/2023_Beschluss_HH-Plan.pdf` (732 S., Haushaltssatzung beschlossen 01.03.2023, Ratsinfo kvonr 3581).
- 2023 gab es keinen Nachtrag (lt. Bestand Vorjahre) → `dokument` = `Plan`.
- Seitenangaben = gedruckte Seitenzahl = PDF-Seite (im Plan 2023 identisch).
- Erzeugt mit `python3 -I data/texte/build_texte_2023.py` (Laufzeit ca. 10 s, Ausgabe byte-gleich reproduzierbar).

## Inhalt (1.220 Zeilen, ca. 494.000 Zeichen)
| Ebene | Seiten | Zeilen | Was |
|---|---|---|---|
| Vorbericht | 19–74 | 91 | Gliederung nach den fetten Überschriften des Vorberichts; Abschnitte, die über eine Seite laufen, sind je Seite getrennt („(Forts.)“). Kapitel „Erläuterungen zu den Budgets“ mit `th`/`budget` (Teilbudget 01–10, Querbudget 99-8) und, wo der Vorbericht ein Produkt behandelt, `produkt_nr`/`produkt_name` (12711, 35172, 54711, 34111, 36111, 36231, 36251, 36311, 36343, 36332, 53710). |
| Teilhaushalt | Deckblätter Budget 1–10 (S. 261 ff.) | 16 | Produktgruppen und Produkte je Budget mit Hinweisen (z. B. Budgeteinheiten). Layout-Text. |
| Produkt | Produkt-Textseiten S. 264–728 | 1.113 | je Produkt: Produktverantwortung (`Sonstiges`), Personaleinsatz (`Personal`), Produktbeschreibung + Zielgruppe (`Beschreibung`), Auftragsgrundlage, Rechtsbindungsgrad (`Rechtsbindung`), Ziele, Erläuterungen (`Erlaeuterung`), Grund- und Kennzahlen (`Kennzahlen`, Tabellen im Layout-Text). |

Zuordnung wie im Original 2023, keine Überleitung auf 2027. Feldwerte nach der einheitlichen Auslegung
(`/mnt/project-files/texte/SCHEMA_EINHEITLICH.md`, Referenz PR #229):
- `ebene` = Fundort: `Vorbericht`, `Teilhaushalt` (Budget-Deckblätter), `Produkt`.
- `th` = zweistellige Nummer (`01`–`10`), sonst `null`.
- `budget` = Kennziffer: `01`–`10` (2023 entspricht Budget-Nr. = TH-Nr.), Querbudgets `99-1`, `99-8` im Vorbericht.
- `produkt_nr` im Vorbericht bei gemeinsamer Behandlung mit `; ` getrennt (S. 69–70: `53710; 53711`).
- `amt` = immer `null`: Der Plan 2023 nennt auf Produktseiten kein Amt, nur die Produktverantwortung (z. B. „Amtsleiter Herr Wanke“), die als eigener Abschnitt erfasst ist.
- `produkt_name` aus der Produktübersicht S. 103–104 (ohne Präfix „B0x“).

## Prüfung
- **Vollständigkeit Produkte:** Produktübersicht S. 103–104 nennt 139 Produkte. Mit Text erfasst: 137 + 2 ohne eigene Seiten im Teilhaushalt:
  21614 („ab 08/2020 in Produkt 21913“) und 36751 („ab 2021 im Produkt 36331“) – im Plan nur noch in der Übersicht. Damit 139/139.
- **Vollständigkeit Budgets:** 10/10 Budget-Deckblätter (Inhaltsverzeichnis: Budget 1 bis 10, S. 261–729); im Vorbericht Teilbudget 01–10.
- **Abschnitte je Produkt:** Rechtsbindungsgrad 138, Produktverantwortung 137, Auftragsgrundlage 136, Zielgruppe 136, Ziele 133, Personaleinsatz 130, Kennzahlen 104, Erläuterungen 38 (nur wo im Plan vorhanden).
- **Seitenbelege:** Für alle 1.220 Zeilen automatisch geprüft, dass die erste Textzeile auf der angegebenen Seite steht (0 Abweichungen).
  Stichprobe von Hand: S. 264 (11111 Ziele), S. 289 (11131 Rechtsbindung), S. 359 (21613), S. 363 (21615 Fortsetzung + Kennzahlen), S. 501 (28121 Ziele), S. 561 (31321) – stimmen.

## Bekannte Lücken / Grenzen
1. **Nicht erfasst:** Haushaltssatzung (S. 9–10), Budgetierungsrichtlinie (S. 11–14), Anlagen 1–4 zum Vorbericht (S. 75–102, Maßnahmenlisten), Stellenplan (S. 111–260),
   Teilergebnis-/Teilfinanzpläne und Investitionsübersichten je Produkt (Zahlentabellen), Anlagen S. 730–732, Teil II (Wirtschaftspläne).
2. **Tabellen im Vorbericht** sind als Textzeilen enthalten (Zahlen zeilenweise, Spalten nicht getrennt). Für Zahlen gilt weiter: aus dem PDF belegen.
3. Vorbericht S. 63: Die Überschriften der Produkte 36321, 36331, 36341, 36342 stehen ohne eigenen Text direkt hintereinander; der Text danach ist unter 36343 bzw.
   „Entwicklung der Aufwendungen für soziale Leistungen/Fallzahlen“ (S. 64–65, Teilbudget 07) erfasst.
4. Fett gesetzte Sätze und Summenzeilen (z. B. „um 8,3 Mio. EUR“, „Gesamt + 2.044,6 TEUR“) gelten als Text, nicht als Überschrift. Zwei Überschriften stehen
   im Original direkt untereinander und sind zusammengefasst („Finanzhaushalt/Verschuldung Liquidität“, „II. Haushaltsjahr 2023 Ergebnishaushalt“).
5. Abschnitt `Investitionen` im Vorbericht nur über Überschriften erkannt (Investitionshaushalt, Hochbau, Tiefbau, VE, bewegliches AV); Produktseiten haben keine Investitionstexte.
6. Silbentrennungen am Zeilenende sind wie im Original belassen (wörtlich).
