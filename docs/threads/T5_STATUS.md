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

## Umstellung auf Mustervorlage T8, Faktencheck, Verteilung (Auftrag Christian 03.12.2026, 11:00)
- `freiwillig/AUSWERTUNG.md` neu nach Mustervorlage T8 (Analysetext in ganzen Sätzen, Faktencheck je Einheit, 14 Aussagen geprüft).
- `freiwillig/STECKBRIEFE.md`: je Objekt Analysetext und Faktencheck (Quellen `analyse_zusatz.csv`, `faktencheck.csv`), keine Zahlenketten mehr.
- `freiwillig/erzeuge_kultur_detail.py` → `KULTUR_DETAIL.md`, `kultur_fundstellen.csv`: Burg Querfurt und Amt 05-2 im ganzen Plan.
- `verteilung/`: Verteilung der freiwilligen Leistungen auf die Gemeinden nach Standortprinzip (2027), mehrjährig vorbereitet
  (`gemeinde_grunddaten.csv` je Planjahr, `zuordnung_standorte.csv` mit Gültigkeit).
- Fehlerkorrektur Steckbriefe: Investitionssaldo zählte Zuweisungen an Gemeinden (231…) als Einzahlung und ließ Fördermittel
  ohne Produktnummer weg; Burg Querfurt 2027 jetzt 621.500 EUR statt 558.400, Tourismus und Wirtschaftsförderung ebenfalls korrigiert.
- Korrektur nach P-Prüfung PR #43 (DB-Stand nach T2-Fix #47): Investitionen jetzt über `anlage_zeile` (nur Detailzeilen, Produktnummer der Anlagenzeile). Burg Querfurt 2027 brutto 3.865.200 EUR, Eigenanteil 651.400 EUR (2026: 526.500). Neu erfasst: Anl.-4-Ausstattung 25211, 25213, 26311–26313. Kreisbauernmuseum (25213) Querfurt zugeordnet (S. 505, 108–109, 127); Querfurt 2,9 Mio. EUR am Standort, 294 EUR je EW, Ort offen 0.
- Befunde (→ T0): Werterhaltung der Kulturgebäude (2026 273 TEUR) ab 2027 ohne Aufteilung in 11171 (S. 97, 716);
  „Dicker Heinrich“ Förderquote 43/35/22 % ohne Fördermittel in den Zahlen (S. 109); Text 90,4 TEUR vs. Tabelle 90,9 TEUR (S. 57).

## Nächster Schritt
- Abstimmung mit T2 zur Ansicht „Pflicht/freiwillig“ im Haushaltsatlas.
- Landesrecht (Prüfliste P-R03 bis P-R08 in 06_RECHTSGRUNDLAGEN) einarbeiten, sobald am Wortlaut geprüft.

## Konzeptfragen
- Beantwortet durch Christian (E-012, 03.12.2026) und umgesetzt: Pflicht ohne Spielraum aufgeführt, nicht in Summe;
  Querschnittsdienste eigener Block; Schulträgerschaft gelistet als „Pflicht im Ob, Umfang gestaltbar“.

## Anfragen an andere Threads
- **T2:** Tabelle `aufgabenart` um `spielraum`, `querschnitt`, `sicherheit` erweitern und `data/aufgabenart.csv` importieren;
  Feld Gemeinde/Ort (E-010) – T5 nutzt es, sobald vorhanden (Übergang: `analysen/aufgabenart/orte_produkte.csv`).

## Mehrjahresauswertung Zahlungen an Gemeinden (03.12.2026, Auftrag Christian über Koordinator)
- Neues Skript `analysen/aufgabenart/verteilung/erzeuge_transfers.py` → `gemeinde_transfer.csv` (lange Tabelle, Format mit
  T2 abgestimmt: zeitreihe, zaehlt_in_summe, in_summe_freiwillig, seite ganzzahlig), `gemeinde_jahr.csv`,
  `gemeinde_ausreisser.csv` (Regel > 50 % und > 100 TEUR vom Median, [Muster]), `TRANSFERS_TABELLEN.md`.
- Umfang: freiwillige Leistungen am Standort, Mischnutzung, Investitions-Eigenanteil, Zuweisungen/Erstattungen an und von
  Gemeinden (5312…, 5452…, 4142…, 4482…), Investitionszuweisungen mit genannter Gemeinde (Anl. 3), Sondereffekt Linie 5.
  Kreisumlage nur in `gemeinde_jahr.csv`.
- E-007: nur Planjahr 2027 befüllt (Ergebnis 2025 bis Finanzplanung 2030). Ältere Pläne laufen ohne Codeänderung, sobald
  Christian die PDFs freigibt und T2 sie einliest; dann `gemeinde_grunddaten.csv` je Planjahr ergänzen (Einwohner, Kreisumlage).
- Offen: Aufteilung der Kita-Zuweisungen (39,3 Mio. EUR, S. 630) und der Linie 5 auf Gemeinden steht nicht im Plan.
- Ergänzung „mittelbar zugeordnet“ (Auftrag Christian 03.12., 12:37): richtung = mittelbar mit Kategorien
  mittelbar_standort, mittelbar_invest, mittelbar_anlage, mittelbar_rw_kanal, mittelbar_linie5; neue Spalten
  sicherheit, methode. Linie 5 nach Haltestellen (Wikipedia, 30 im Kreisgebiet); Kilometer nicht belegbar, weil
  Kartendienste aus der Cloud gesperrt sind. Anl.-3-Zeile „096200H Anteil MDSE“ ist Finanzierungsanteil Dritter (S. 111).

## Einstufungen an 06_RECHTSGRUNDLAGEN angepasst (03.12.2026, Auftrag P über Koordinator)
- Nur Änderungen, die 06 belegt; jede Zeile im Katalog nennt Paragraph und Abschnitt (B.x / A-n).
- Kategorie geändert: 36332 UMA übertragen → `Pflicht_eigen_gebunden` (§ 1 Abs. 3 KJHG-LSA; Widerspruch zum Produktblatt
  HH2027_T1, S. 649, vermerkt, T3 führt ihn im Faktencheck). 31341 Arbeitsgelegenheiten eigen → `Pflicht_uebertragen`
  (§ 1 AufnG LSA), Spielraum bleibt gestaltbar.
- Präzisiert, Kategorie bleibt: 31121 Hilfe zur Pflege und 31411 Eingliederungshilfe = Landesaufgabe, Kreis herangezogen
  (§§ 2–4, 6 AG SGB XII; §§ 1, 2 AG SGB IX). Kostenträgerschaft offen.
- Fundstellen ergänzt, Sicherheit auf „hoch“ (A-10): Schulträgerschaft (§§ 64, 65, 70 SchulG), Schülerbeförderung (§ 71),
  ÖPNV (ÖPNVG §§ 1, 4, 8), Brandschutz (§ 3 Abs. 1, 3, 4 BrSchG), Rettungsdienst (§ 4 RettDG), Katastrophenschutz
  (§§ 2, 2a KatSG). Schülerwohnheime 36711/36712 niedrig → mittel. Ohne Sicherheitsänderung ergänzt: KdU/SGB II
  (§ 1 Grundsicherungsgesetz LSA), AsylbLG (§§ 1, 2 AufnG), SGB XII örtlich (§ 1 AG SGB XII), Abfall (§ 3 AbfG), Kreisstraßen (§ 42 StrG).
- Summen „gestaltbar“ (E-012) neu gerechnet: unverändert, weil keine Spielraum-Einstufung geändert wurde.
- Gesundheitsamt 41411/41431/41441: § 19 Abs. 2 GDG ergänzt (gemischt), Kategorie bleibt übertragen (überwiegend).
  Bezifferung der eigenen Anteile offen (keine Kontenzuordnung zu GDG-Paragraphen).
- Offen: eigene Kategorie für „Heranziehung“ wäre
  Konzeptfrage für K/Christian.

## Abgleich 06 A-11 bis A-15 (03.12.2026, Auftrag P über Koordinator)
- Neu: `analysen/aufgabenart/katalog_teilpositionen.csv` – Einstufung einzelner Anl.-1-Positionen abweichend von der
  Verwaltungsangabe „freiwillig“; `erzeuge_liste.py` liest sie ein (Fehler, wenn ein Muster nicht trifft).
- A-11: 41431 Gemeindepsychiatrischer Verbund, Patientenfürsprecher, Psychiatriekoordinatorin → Pflicht_uebertragen/kein
  (§§ 4, 6–8, 41 Abs. 2 PsychKG). Faktencheck in AUSWERTUNG 2.6 (S. 96, S. 87): widersprüchlich.
- A-12: 41431 Schwangeren-, Aids-/Sexualberatung, Aidsprävention, Familienplanung, Gesundheits-/Ernährungsberatung →
  Pflicht_eigen_gestaltbar/gestaltbarer_Umfang (§ 19 Abs. 2 i. V. m. §§ 7, 8 GDG). Suchtprävention, Gesundheitstag bleiben freiwillig.
- A-13: 52311 Denkmalpflege bleibt freiwillig, Begründung § 9 Abs. 4 DenkmSchG. A-14: 34111 UVG Kreisanteil 30 %, 70 % der
  Rückgriffe ans Land (§§ 23, 24 FamBeFöG). A-15: Hinweis SEPl-VO bis 31.07.2027 bei Schulen, 24111, 36711/36712.
- Summen: Produktebene gestaltbar 119.343.300 EUR und freiwillig unverändert. Anl.-1-Teilpositionen in Pflichtprodukten
  (Ansatz 2027): freiwillig 362.250 → 334.650 EUR (23 → 15), neu Pflicht im Ob 27.600 EUR (5), Pflicht ohne Spielraum 0 EUR (3).

## Abgleich 06 A-16, A-17 (03.12.2026, Auftrag P über Koordinator)
- 26311–26313 Kreismusikschule bleibt freiwillig; Rechtsgrundlage um §§ 2, 6, 7 Abs. 1 MSG ergänzt. Faktencheck in
  AUSWERTUNG 2.3: Land 575.000 EUR (13,9 %), Kreis 2.709.200 EUR (65,6 %) der Gesamtkosten 4.127.800 EUR 2027.
- 27111 Kreisvolkshochschule bleibt freiwillig; Hinweis § 1 Abs. 7 EBG („sind gehalten“).
- 55511 Untere Forstbehörde: §§ 32, 33 LWaldG, Sicherheit hoch → mittel (übertragen nur Teil 6).
- Summen gestaltbar 119.343.300 EUR und freiwillig 10.132.800 EUR (Produktebene) unverändert; keine Spielraum-Änderung.

## Nachtschicht 03./04.12.2026: mehrjährige Auswertung (B10, B11, C3, C4)
- Freiwillige Leistungen mehrjährig: Ist 2023 und Ansatz 2024 aus HH 2025 (`HH2025_T1`, nur Produkte/Konten, von P
  geprüft), Ist 2024 und Ansatz 2025 aus HH 2026 (`HH2026_T1`). Steckbriefe, `kennzahlen.csv` (zb_2023, plan_2024_hh2025,
  zb_2024, plan_2025_hh2026, plan_2026_hh2026), `KULTUR_DETAIL.md` (Abschnitt 0, Werterhaltung ab 2023), `AUSWERTUNG.md`
  (alle Abschnitte mit Verlauf und Plan-Ist, Faktencheck Klinikum, Musikschulen, Museum Petersberg ergänzt).
- Verteilung: `erzeuge_grunddaten.py` neu (Einwohner und Kreisumlage je Gemeinde 2023–2027 aus Teil I S. 7 und
  Anlage 3 S. 3; HH 2024/2025 direkt aus dem PDF), `kreisumlage_reihe.csv` neu; `erzeuge_transfers.py` mit mehreren
  Plänen (2024 aus HH 2026, ab 2025 aus HH 2027), `VERTEILUNG_2026_TABELLEN.md` neu.
- Dokument-IDs ohne DB-Eintrag: `HH2024_KF` (Kurzfassung 2024) und `REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage`; Datei jeweils in `quelle_datei`. → T2
- Offen: Transfers für 2023 (Anlagenzeilen und Gemeindewerte HH 2025 noch ungeprüft); Langfristreihe 2020–2023
  (Prüfung folgt nach Pilot Normierung je Besucher, Teil D).
- Befunde (→ T0): Ansätze der freiwilligen Produkte lagen 2024 um 5 % und 2025 um 17 % über dem Ist; VHS 2024 −39 %,
  2025 −51 % unter Ansatz. Klinikum 2025: 4,5 Mio. (HH2026_T1 S. 39, 92) / 2,5 Mio. (HH2027_T1 S. 19) / Ist 2,0 Mio.
  Musikschulen: Umstellung Honorar auf Tarif bereits 2024 (Honorare 474 → 147 TEUR).

## Normierung je Nutzer (Teil D, Christian 03.12. 21:46)
- D1 Pilot und D2: `analysen/aufgabenart/freiwillig/erzeuge_normierung.py`, `NORMIERUNG.md`, `normierung.csv`;
  Text in `AUSWERTUNG.md` Abschnitt 2.8. Objekte mit Mengen im Plan: Burg Querfurt, Museum Merseburg, Bauernmuseum
  (Besucher), drei Musikschulen (Schüler), VHS (Teilnehmer, Kursstunden). Ohne Nutzerzahl: Sporthallen (nur Fläche),
  Schülerwohnheime, Kulturförderung, Wirtschaftsförderung, Tourismus, Breitband.
- Befunde (→ T0): Burg je Besucher 55 → 36 EUR (2023–2025), Museum Merseburg 61 → 85 EUR; Besuchersprung Burg 2024 +82 %
  bei Eintritt +20 % (Frage Zählweise); Bauernmuseum 2025 Besucher −42 %, Entgelte ×2; Musikschule Merseburg je Schüler
  1.072 EUR (2023) → Plan 2027 1.491 EUR; VHS je Kursstunde Plan 2027 rund 60 % über Ist 2025.
- Fremdvergleiche (Rechnungshof BW, VdM über miz.org) nur als [KI]-Suchauszug; Volltext noch zu prüfen.

## Langfristreihe 2020–2023 (Nachtschicht C): geprüft, nicht aufgenommen
- Vorhanden sind nur `raw/text/2020_plan.txt`, `2022_plan.txt`, `2023_plan.txt` (Auszüge Vorbericht) und der Entwurf HH 2021
  als Textfassung. Kein PDF, keine dokument_id in einer DB, laut MANIFEST „Spalten teils zusammengezogen“; damit ist die
  Belegpflicht (Dokument und Seite, gegen PDF geprüft) nicht sicher erfüllbar.
- Die Vorberichte nennen Budget-Zuschüsse (z. B. Burg Querfurt Ergebnis 2018 −956.138 EUR, 2020_plan.txt Z. 1323), nicht den
  Zuschussbedarf des Teilergebnisplans mit Abschreibungen und interner Verrechnung; eine Reihe mit 2023–2027 wäre nicht
  vergleichbar. Der Entwurf 2021 ist keine beschlossene Fassung.
- E-007 gibt die Datenaufnahme für HH 2024–2027 frei; die Reihe reicht mit den Ist-Werten jetzt von 2023 bis 2030.
- Nutzen deshalb gering. Wenn Christian eine längere Reihe will: Beschluss-PDFs HH 2022 und 2023 (Teil I mit Produktblättern)
  beschaffen und von T2 einlesen lassen. Hinweis als Kontext: Der Entwurf 2021 nennt 817/660/787 Musikschüler (Ist 2019),
  2025 sind es 751/597/750 (ungeprüfte Textfassung).

## Gesamtübersicht 2023–2030 (04.12.2026, Auftrag Christian 14:20 über Koordinator)
- Neues Skript `analysen/aufgabenart/freiwillig/erzeuge_gesamtuebersicht.py`: alle 30 Objekte, Ist 2023–2025, Plan 2026/2027,
  FiPla 2028–2030, je Nutzer aus `normierung.csv`. Ausgaben `gesamtuebersicht.csv`, `grafiken/gesamt_jahre.svg`,
  `grafiken/gesamt_veraenderung.svg` (Mittellinie, orange Anstieg oben, blau Rückgang unten), Tabelle in AUSWERTUNG.md
  Abschnitt 1 unter „Weitere Details“ (Marker GESAMT).
- „Auf einen Blick“ Punkt 1 neu: freiwillige Produkte 7,4 → 10,1 → 11,6 Mio. EUR (2023/2027/2030, +56 %), alle Objekte
  11,8 → 18,2 Mio. EUR. Keine Jahre vor 2023 (Christian). Musikschul-Text nicht verändert (kommt aus T14).

## Kosten je Nutzer 2023–2027 (04.12.2026, Christian 14:31 „Gesamtauswertung Kosten/Nutzer nicht sichtbar“)
- Neuer Abschnitt 1a in AUSWERTUNG.md mit „Auf einen Blick“, Grafik (zunächst Sammelgrafik, ab 04.12. 15 Uhr ersetzt durch Einzelgrafiken je Objekt)
  (Veränderung je Nutzer Ist 2023 → Plan 2027 in %, Strich = Ist 2025), Tabelle unter „Weitere Details“ (Marker JENUTZER).
- Skript `erzeuge_je_nutzer.py`, Daten `je_nutzer.csv` (aus `normierung.csv`). 7 Objekte mit Nutzerzahl (8 Kennzahlen);
  23 Objekte ohne Nutzerzahl im Plan benannt (Sporthallen/Wohnheime nur Fläche, Linie 5 nur EUR, übrige ohne Grundzahlen).
- Musikschul-Tiefe bleibt bei T14.
- 04.12. (Christian 14:46): Sammelgrafik ersetzt durch je Objekt eine Grafik `grafiken/je_nutzer_<produkt>.svg`
  (links Nutzer, rechts Kosten je Nutzer, gestrichelt ohne Gebäudeunterhalt 521100/521101, der ab 2027 in 11171 steht).
  Burg je Besucher ohne Gebäudeunterhalt 51,40 → 34,46 EUR (−33 %) statt 54,59 → 34,46 EUR (−37 %).

## Gegencheck Besucher und Main Finding Kultur (04.12.2026, Christian 14:49/14:53)
- `erzeuge_gegencheck.py`: Erlös 446102 ÷ Eintrittspreis (Spanne 3–6 EUR, Bauernmuseum 2–6 EUR, Recherche 04.12.) gegen
  gemeldete Besucher Ist 2023–2025; Grafik `grafiken/gegencheck_besucher.svg`, Tabelle in AUSWERTUNG 2.8 (Marker GEGENCHECK).
- `MAIN_FINDING_KULTUR.md`: fünf Befunde Burg/Museen (Zählung, Eintritt 27–54 %, Konto 446111 = 0, Gebäudeunterhalt nach
  11171, Bauernmuseum-Erlös zu hoch). Platz im Atlas klärt Koordinator mit Christian; T2 baut vorerst Block oben auf #freiwillig.

## Burg-Befund in Gesamtauswertung und Burg-Detail, Investitionen geprüft (04.12.2026, Christian 14:58)
- `erzeuge_burg_befund.py`: `grafiken/burg_befund.svg` (Besucher gemeldet/zahlend, Gebäudeunterhalt 25212 2023–2027) und
  `grafiken/gebaeudeunterhalt_verlagerung.svg` (521100+521101 Kulturprodukte vs. 11171, 2023–2028), `gebaeudeunterhalt.csv`.
- AUSWERTUNG: Abschnitt 1 „Datenlage Kultur [R]“ mit zwei Grafiken; 2.1 „Kernaussage Befund [R]“ mit Grafik und
  „Investitionen geprüft [R]“; Auf einen Blick Punkt 8 neu. MAIN_FINDING_KULTUR um Investitionen ergänzt.
- Investitionen: Plan 2026–2030 vollständig (Anl. 3/4), Lücken: kein Ist je Maßnahme, Förderung Dicker Heinrich fehlt,
  nur Zuwegung/Parkplatz verschoben (Eselstall/Dicker Heinrich 2025: Bau offen; Spaltenverschiebung Anl. 3 beachten), Scheune Bauernmuseum im Burg-Produkt, Fürstenhaus als Unterhaltung.
