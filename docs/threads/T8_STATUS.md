# T8 – Status

**Stand:** 03.12.2026 (Thread „T8 – Textbericht HH 2027 von oben nach unten“, Auftrag vom Koordinator nach Christians Bitte
„KI-basierte Auswertung als Text … von oben nach unten“)

## Auftrag
Prägnanter Textbericht zum HH 2027 (BV 062/2026), top-down: Gesamtergebnis-/Finanzplan → Teilhaushalte → Ämter → Produkte;
je Ebene Entwicklung (Ergebnis 2025, Ansatz 2026, Plan 2027, FiPla 2028–2030), Ausreißer, hervorzuhebende Kennzahlen.
Relevanz und Musterprüfungen nach E-011. Reproduzierbar aus der DB (Skript + Textbausteine). Fakt / Einstufung / KI-Einschätzung getrennt.

## Erledigt
- Generator `analysen/gesamtbericht/erzeuge_bericht.py` (liest `db/haushalt.sqlite` nur lesend; Parameter `--planjahr`, `--planstand`,
  damit nach dem Beschluss und mit Vorjahren neu erzeugbar)
- Bericht `analysen/gesamtbericht/BERICHT_HH2027.md` (Auf einen Blick · 1 Gesamthaushalt · 2 Teilhaushalte mit Ämtern und Produkten ·
  3 Muster E-011 · 4 Kennzahlen-Ausreißer und Nachrechnung · 5 Verweise · 6 KI-Einschätzung · 7 Methode)
- `textbelege.csv`: 18 wörtliche Zitate aus Vorbericht/Satzung, vom Generator gegen den Seitentext geprüft
- `KI_EINSCHAETZUNG.md`: handgeschriebene, gekennzeichnete Einschätzung (mit DB-Hash; Generator warnt bei geänderter DB)
- Ausgaben `out/`: `auffaelligkeiten.csv` (73 Musterbefunde mit Seite), `produkte.csv` (147 Produkte), `kennzahlen_nachrechnung.csv`,
  `bericht_atlas.json` (Textbausteine je Ebene für den Haushaltsatlas), `pruefungen.txt` (alle Abstimmungen grün)

- Umstellung Analysetexte (Christian, 03.12.): Ämter, Teilhaushalte, Produkte, Querbudgets als Analysetext in ganzen Sätzen
  (Kernaussage, Treiber, Gegenbewegung, Finanzplanung, Auffälligkeit), keine Zahlenketten; Tabellen darunter.
- Neuer Abschnitt **Faktencheck** je Amt, Teilhaushalt, Produkt: Aussage des Vorberichts, Planzahlen, Bewertung
  (bestätigt / teilweise / widersprüchlich / nicht belegt / keine Aussage). Vorberichtstabellen je Amt werden aus den
  Sachkonten ohne Querbudgets 99-1/2/3/4/7 nachgerechnet [R]; 2027 bei den meisten Ämtern exakt.
  Ergebnis: 18 Ämter bestätigt, 6 teilweise (01-1, 03-2, 05-1, 05-2, 08-1, 09-3), 0 widersprüchlich.
- Neues Muster „Delle im Vorjahresansatz“ (Personalansatz Vj unter Ist, Planjahr wieder höher): Musikschulen 26311/26312/26313.
- Mustervorlage für T3/T4/T5: `analysen/gesamtbericht/MUSTERVORLAGE_ANALYSETEXT.md`.
- Abstimmung T5 (PR #43): Werterhaltung/Wartung (521100, 521101) ab 2027 gebündelt in 11171 (Kultur) bzw. 24321 (Schulen), Anlage 2 S. 97–98.
  Wird als „nur verlagert“ ausgewiesen, mit Vergleichsrechnung (05-2: +507 statt +234 TEUR). Musikschulen: Kontext Stellenplan S. 279.

- Faktencheck Landesrecht (nach PR #67, R): § 9 ÖPNVG LSA bei 54711/06-3 (3.441,0 TEUR = 31 Mio. × 11,10 %, bestätigt)
  und Hinweis bei 24111; § 2 AufnG bei 06-2/31311/31321: Kosten je Person 14.652,85 EUR stimmig, geplante Landeserstattungen
  18.911,7 TEUR liegen 1.361,7 TEUR über Pauschale × 1.300 Personen (teilweise; Übernahme laut Verwaltung offen, S. 64).

## Befunde (→ T0 / 05_OFFENE_PUNKTE)
- BEF-T8-01 S. 35: Text „minus 85.098,6 TEUR“ Finanzmittelbestand 2030, Tabelle derselben Seite und S. 122: −85.128,6 TEUR
- BEF-T8-02 S. 742 (54211): Kennzahl „Unterhaltung pro Straßenkilometer“ 2027 gedruckt −163.224,96 €, Grundzahlen ergeben −13.224,96 €
- BEF-T8-03 S. 399 (21622): Klassenstärke 2026 gedruckt 36,34 (= Wert „Bewirtschaftungskosten je qm“), Schüler/Klassen = 24,05
- BEF-T8-04 Schul-Produktblätter: Kennzahlen 2026 passen in mehreren Schulen nicht zu den eigenen Grundzahlen 2026
  (`out/kennzahlen_nachrechnung.csv`); 21615/21616/21619 mit identischen Werten 2026 (S. 383, 387, 390)

- Prüfung P (PR #30): Zahlen bestätigt; Korrektur KI-Einschätzung Nr. 5 (22118: 1,85 statt 3,7 Mio. EUR – Fehler stammte aus einer Ad-hoc-Abfrage ohne Planfilter, die Ergebnisplan- und Erhaltungskonten doppelt zählte; der Generator war nicht betroffen). Neue Prüfung im Generator: Kontensumme je Produkt = Produktzeilen Z.9/Z.17.

## Nächster Schritt
- Prüfung der Zahlen durch Thread P (über den Koordinator angefragt)
- Einbindung `out/bericht_atlas.json` in den Haushaltsatlas mit T2 abstimmen
- Nach Freigabe der Vorjahres-PDFs (E-007): Plan-Ist-Vergleich gleicher Jahre und „wandernde Finanzplanung“ ergänzen

## Anfragen an andere Threads
- T0: T8 in `00_THREAD_PROTOKOLL.md` aufnehmen (Pfade `analysen/gesamtbericht/`, `docs/threads/T8_STATUS.md`); Befunde BEF-T8-01…04 in 05
- T2: Atlas-Einbindung je Ebene (Schlüssel: `gesamt`, `teilhaushalt[kz]`, `amt[kz]`, `produkt[nr]`, Feld `text` = Markdown)
- P: Nachprüfung der Zahlen in `BERICHT_HH2027.md` (Stichprobe gegen PDF), insbesondere Abschnitt „Auf einen Blick“ und 1.3
