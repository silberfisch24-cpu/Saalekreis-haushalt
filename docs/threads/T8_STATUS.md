# T8 – Status

**Stand:** 03.12.2026, Nachtschicht (Thread „T8 – Textbericht HH 2027 von oben nach unten“, Auftrag vom Koordinator nach Christians Bitte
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

- **Nachtschicht 03./04.12. (B1/B2, Checkliste Ü):** Vorjahresplan HH 2026 (Beschluss, `db/haushalt_2026.sqlite`, HH2026_T1)
  eingebunden. Alle Atlas-Texte (Gesamt, 10 TH, 24 Ämter, 147 Produkte, Querbudgets 99-1/2/3/6/8/9) mit Satz „Über die Jahre“
  (Ergebnis 2024 bis Ansatz 2027), bei Relevanz „Treffsicherheit der Planung“ (Plan-Ist 2025), „Planverschiebung“ (FP 2027 im
  HH 2026 gegen Ansatz 2027) und „Vergleichsbasis“ (Ansatz 2026 laut HH 2026 vs. HH 2027). Tabellen mit Spalte 2024 Ist,
  Produkttabellen zusätzlich 2025 Plan. Neuer Abschnitt 1.4 (Plan-Ist 2025, wandernde Finanzplanung, je Teilhaushalt),
  „Auf einen Blick“ Nr. 7, neue Muster „Plan-Ist-Abweichung“ (31) und „Planverschiebung“ (38). „Plan weit vom Ist“ gegen das
  echte Plan-Ist geprüft: 19 von 34 wiederholt (Ansatz 2025 lag schon ≥ 20 % des heutigen Abstands daneben). Teilhaushalte
  werden über die Produktzuordnung 2027 summiert (Musikschulen 26311–26313 wechseln von TH 04 zu 05). Neue Prüfungen:
  HH 2026 Summe TH = Summe Produkte = Gesamt Z.22, alle Jahre grün; 147/147 Produkte vorhanden. KI-Einschätzung Nr. 3 aktualisiert.
- **Nachtschicht, Teil 2 (nach T2 #102):** HH 2025 (Beschluss, `db/haushalt_2025.sqlite`, HH2025_T1, nur Ergebnispläne laut
  Vorgabe P) eingebunden: Reihe Ergebnis 2023 bis FP 2030, Plan-Ist 2024 (Ansatz HH 2025 gegen Ergebnis HH 2026), FP 2027 aus
  HH 2025 und 2026. Abschnitt 1.4 mit Dreieck „wandernde Finanzplanung“ (Z. 22 je Plan), Plan-Ist 2024/2025 gesamt und je TH.
  Muster „Plan-Ist-Abweichung“ jetzt je Jahr (2024: 26, 2025: 31; 11 Produkte in beiden Jahren gleichgerichtet).
  Umgliederungen 11163/11164 (01→02), 12211/12212/12271 (03→02), 26311–26313 (04→05); 21623 (nur 2023, −325,5 TEUR) als
  „nicht enthalten“ ausgewiesen. Gegenprobe gegen T2 `plan_ist.csv`/`fp_wandernd.csv`: 292 Plan-Ist- und 147 FP-Werte identisch.
- **Nicht lösbar (Nachtschicht):** Querbudgets 99-4, 99-5, 99-7 ohne Zeitreihe, weil schon für 2027 keine Ergebniszeile/Kontenabgrenzung im
  Generator vorliegt. Produkte 31332 und 31352 gibt es nur im HH 2026 (Ergebnis 2024 6,0 bzw. 2,3 TEUR, danach 0) – unerheblich.
  Der 1. Nachtrag 2026 liegt nicht als Planebene in der DB; nur Gesamt (S. 22: Defizit 2026 +2.656,2 TEUR auf 38.112,3 TEUR) ist belegt.

- **D4 Zuschuss je Mengeneinheit (Vorgabe Christian 03.12., 21:46):** 57 Produkte mit Mengengröße aus den Grundzahlen
  (Besucher, Schüler, Fälle, BG, Leistungsberechtigte …): Satz „Je <Einheit> beträgt der Zuschussbedarf …“ (Ist 2024, Ist 2025,
  Plan 2027, Plan 2030) und Tabellenzeilen Menge/Zuschuss je Einheit. Plausibilität als [Muster]: Menge pauschal geplant (9),
  Mengenplanung weicht vom Ist ab (16), Sprung je Einheit (32), Menge und Zuschuss gegenläufig (5). Abschnitt 3: Vergleich
  Sekundarschulen/Gymnasien je Schüler (Median 1.178 EUR, vier Ausreißer ≥ 1,5-fach). Kennzahlen HH 2025 nicht verwendet (P).
  Abgeglichen mit T5-Pilot (#113, normierung.csv): Formulierung und zwei Nachkommastellen übernommen, Ist 2023/Plan 2024 aus
  HH 2025 nur mit wörtlichem PDF-Beleg; Mengen und Werte je Einheit identisch (neue Prüfung, 56 Werte grün).

## Befunde (→ T0 / 05_OFFENE_PUNKTE)
- BEF-T8-01 S. 35: Text „minus 85.098,6 TEUR“ Finanzmittelbestand 2030, Tabelle derselben Seite und S. 122: −85.128,6 TEUR
- BEF-T8-02 S. 742 (54211): Kennzahl „Unterhaltung pro Straßenkilometer“ 2027 gedruckt −163.224,96 €, Grundzahlen ergeben −13.224,96 €
- BEF-T8-03 S. 399 (21622): Klassenstärke 2026 gedruckt 36,34 (= Wert „Bewirtschaftungskosten je qm“), Schüler/Klassen = 24,05
- BEF-T8-05 Querbudget 99-1: Ansatz 2026 79.752,5 (HH2026_T1 S. 33) vs. 78.752,5 TEUR (S. 37) – **geschlossen**: durch den
  1. Nachtrag 2026 erklärt (HH2026_NT1 S. 21, 99-1/11141/501999 „Reduzierung Personalbudget“, S. 8; Prüfung P zu #104)
- BEF-T8-04 Schul-Produktblätter: Kennzahlen 2026 passen in mehreren Schulen nicht zu den eigenen Grundzahlen 2026
  (`out/kennzahlen_nachrechnung.csv`); 21615/21616/21619 mit identischen Werten 2026 (S. 383, 387, 390)

- Prüfung P (PR #30): Zahlen bestätigt; Korrektur KI-Einschätzung Nr. 5 (22118: 1,85 statt 3,7 Mio. EUR – Fehler stammte aus einer Ad-hoc-Abfrage ohne Planfilter, die Ergebnisplan- und Erhaltungskonten doppelt zählte; der Generator war nicht betroffen). Neue Prüfung im Generator: Kontensumme je Produkt = Produktzeilen Z.9/Z.17.

## Nächster Schritt
- Prüfung der Zahlen durch Thread P (über den Koordinator angefragt)
- Einbindung `out/bericht_atlas.json` in den Haushaltsatlas mit T2 abstimmen
- Querbudget-Vorberichte und Kennzahlen des HH 2025 erst nach Prüfung durch P einbeziehen; ältere Pläne (HH 2024 nur Kurzfassung) offen

## Anfragen an andere Threads
- T0: T8 in `00_THREAD_PROTOKOLL.md` aufnehmen (Pfade `analysen/gesamtbericht/`, `docs/threads/T8_STATUS.md`); Befunde BEF-T8-01…04 in 05
- T2: Atlas-Einbindung je Ebene (Schlüssel: `gesamt`, `teilhaushalt[kz]`, `amt[kz]`, `produkt[nr]`, Feld `text` = Markdown)
- P: Nachprüfung der Zahlen in `BERICHT_HH2027.md` (Stichprobe gegen PDF), insbesondere Abschnitt „Auf einen Blick“ und 1.3

### 03.12.2026, nach Merge #122 – Hinweis P umgesetzt
- Muster „Mengenplanung weicht vom Ist ab“: erreichtes Ist trägt jetzt eigenen Beleg (z. B. 44.699 → HH2026_T1 S. 517). Nur Belegzeile, keine Zahl geändert.
- Hinweis P nach #125: Bei Mengen aus mehreren Grundzahlzeilen (36342 Inobhutnahmen) nennt das Muster „Mengenplanung weicht vom Ist ab“ die Summe als [R] und die Bestandteile getrennt (Einrichtungen 100 geplant / 89 erreicht, Pflegefamilien 16 / 15). Keine Zahl geändert.

### 04.12.2026 – Mustervorlage: Verweisregel für den Atlas
- Auf Bitte von T2 (Atlas zeigt .md-Berichte als eigene Seiten, PR #131): Abschnitt „Verweise auf andere Berichte“ in MUSTERVORLAGE_ANALYSETEXT.md. Relative .md-Links, keine github.com-Adressen, Beleg ist Dokument + Seite. Bestehende Texte unverändert.

### 04.12.2026 – Seitenangaben ohne Dokumentkennung (Befund P aus #152)
- Vorjahresmuster (Plan-Ist-Abweichung, Planverschiebung) bekamen in der Auffälligkeitenliste eine angehängte „(S. n)“ ohne Kennung, die zur Seite im HH 2026/2025 gehörte (61211: „HH2026_T1 S. 771) (S. 771)“, 41441 analog). Jetzt entfällt sie, wenn der Satz sie schon nennt, sonst mit Kennung.
- „Plan weit vom Ist“: Die eigene Seite (HH 2027) stand hinter den Vorjahresbelegen („HH2025_T1 S. 328) (S. 325)“, 15 Stellen). Sie steht jetzt direkt am Grundsatz.
- Neue Prüfung in pruefungen.txt: keine Seitenangabe ohne Kennung hinter der letzten Seite von HH2027_T1 (770). Gegenprobe: alte Fassung hätte 771 gemeldet.
- Nur Belegstellen verschoben/entfernt, Text sonst identisch (Diff ohne Seitenangaben leer).
