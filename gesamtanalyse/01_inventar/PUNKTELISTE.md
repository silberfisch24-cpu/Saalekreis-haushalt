# Punkteliste der Gesamtanalyse (T20.I)

> Stand 17.12.2026. Erzeugt mit `werkzeuge/erzeuge_punkteliste.py` aus DB, Inventar G0–G6 und `00_steuerung/PUNKTE_ROH.md`. Den Stand je Punkt führt `register/punkte.csv` (maschinell, nach jedem Merge). Zuordnung jedes Befunds: `ABGLEICH.md`.

## Kernaussage

**Die Gesamtanalyse umfasst 166 Punkte, davon 119 in Teil D.** 44 Produkte ab 1 Mio. EUR Zuschussbedarf bekommen einen vollen Steckbrief; sie stehen für 85 % des Zuschussbedarfs der Teilhaushalte 01–09 von 236,8 Mio. EUR (Plan 2027, HH2027_T1 Ergebnisplan Zeile 25 [R]). 66 Produkte zwischen 0,25 und 1 Mio. EUR bekommen einen Kurzsteckbrief, der Rest steht in einer Sammelzeile je Teilhaushalt.

![Teil D Einzelanalysen trägt 72 % aller Punkte](grafiken/punkte_je_teil.svg)[^1]

## So ist die Liste gebaut

- **ID:** Teil und laufende Nummer (`B-05`), in Teil D Teilhaushalt und Produkt (`D05-26311`), Sammelzeile `D05-REST`.
- **Stufe:** voll (Steckbrief ≤ 300 Wörter) · kurz (≤ 120 Wörter) · Sammelzeile. Teil D nach Zuschussbedarf, Teile 0–C und E nach Gewicht im Inventar (Einschätzung T20.I).
- **Paket:** Arbeits-Thread laut `00_steuerung/AUFTRAEGE.md` (0, AB, C, D01-03, D04, D05, D06, D07, D08-09, E).
- **Fundstellen:** Inventardatei und Abschnitt (G1 T3 2 = G1, Thread T3, Abschnitt 2; Inventar im Projektordner `/mnt/project-files/gesamtanalyse/`, nicht im Repo); ROH n = Nummer in `PUNKTE_ROH.md`, ROH Zusatz n = n-ter Zusatzpunkt dort.
- **Zahlen:** Nur der Zuschussbedarf 2027 ist aus der DB übernommen und gegen die Seite im Plan geprüft (147 von 147 Werten auf der Belegseite gefunden, Summe je Teilhaushalt = Zeile 25 des Teilhaushalts). Alle Zahlen aus dem Inventar sind Thread-Aussagen und werden erst im Steckbrief gegen Quelle oder DB geprüft.
- **TH 10** (Deckungsmittel, Produkte 61111 und 61211) ist kein D-Punkt, sondern in C-01, C-03 und C-09 enthalten.
- **Einstufung T5** in `punkteliste.csv` ist nur Vorbefund; die Rechtsbindung (drei Stufen) legt jeder Steckbrief fest.

<details><summary>Weitere Details: alle Punkte</summary>


### Teil 0 Maßstab

| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |
|---|---|---|---|---:|---|
| 0-01 | Maßstab erfolgreicher Konsolidierung | voll | 0 |  | G3 6; G3 7; G3 8; G6 2.4; G6 2.9; G5 übergreifend 10; ROH 28 |
| 0-02 | Drei Stufen der Rechtsbindung | kurz | 0 |  | G0 K (E-010 E-012); G2 1.1; G2 5.2; G6 3; KONZEPT 2 |
| 0-03 | Vertiefungsliste Volltexte | kurz | 0 |  | G3 6.3; G3 7.3; G3 8.3; G5 übergreifend 10; G6 4 (Daten) |

### Teil A Datenlage

| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |
|---|---|---|---|---:|---|
| A-01 | Datenbestand Haushalte und Jahresabschlüsse | kurz | AB |  | G4 T1 2; G4 Vorjahre; G4 HH 2020/2021; G4 HH 2022/2023; G4 T2 2 |
| A-02 | Datenlücken und gesperrte Quellen | kurz | AB |  | G4 T1 4; G4 Vorjahre 4; G1 Querschnitt; G3 9 Nr. 9; G6 4 (Daten); G5 1.4 |
| A-03 | Fehler und Widersprüche im Planwerk | voll | AB |  | G5 1.2 (Quellbefunde); G4 T0 3; G1 Querschnitt; G1 T3 2; G1 T4 2; G3 1.2; G1 T7 2 (BEF-T7-08/09) |
| A-04 | Begriffe Abgrenzungen vorläufige Ist-Werte | kurz | AB |  | G1 T3 2 (Abgrenzung TH/Teilbudget); G3 1.2 (Querbudgets); G4 HH 2020/2021 3; G4 HH 2022/2023 3; G3 2.2 A5 |
| A-05 | Vergleichsdaten anderer Landkreise | kurz | AB |  | G3 2.1/2.3; G1 T3 2-3 (Nachbarkreise); G4 T1 3 (Vergleichskreise) |

### Teil B Gesamtlage

| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |
|---|---|---|---|---:|---|
| B-01 | Strukturelles Defizit 2027 bis 2030 | voll | AB |  | G3 2.2 (A1); G3 1.2; G6 2.1; ROH 1 |
| B-02 | Haushaltsausgleich 2027 und Rücklage | voll | AB |  | G3 2.2 (A1); G3 4.2 (KV-Antwort 1 und 3); G1 T10 V1; G2 5.2; G6 2.1 |
| B-03 | Eigenkapitalverzehr und Überschuldung 2030 | voll | AB |  | G1 T10 V4; G2 4.3; G6 2.1; ROH 2 |
| B-04 | Liquidität und Kassenkredite | voll | AB |  | G3 2.2 (A2); G1 T10 V3; G3 4.2 (Frage 7); G2 5.2; ROH 3; ROH Zusatz 2 |
| B-05 | Konsolidierungskonzept fehlt | voll | AB |  | G3 2.2 (A1 Abschnitt 3); G3 4.2 (KV-Antwort 2); G3 9 Nr. 1; G4 T1 3; G2 5.2; G2 6 Nr. 1; ROH 7; ROH Zusatz 1 |
| B-06 | Ist regelmäßig besser als Plan | voll | AB |  | G3 2.2 (A3 A5); G3 5.2; G6 2.1; ROH 4 |
| B-07 | Finanzplanung zu flach und wandernd | voll | AB |  | G3 5.2; G1 T4 2 (wandernde FP); G2 4.3 (Planverschiebung); G3 1.2; ROH 6 |
| B-08 | Nachträge und Erheblichkeitsgrenzen | voll | AB |  | G3 5.2 (Nachträge); G3 5.3; G3 9 Nr. 7; G3 2.2 (A4 Nachträge); ROH 5; ROH Zusatz 4 |
| B-09 | Planungsreserven in den Ansätzen | voll | AB |  | G1 T13; G3 1.2 (26 Produkte); G3 2.2 (A3); G6 2.8; ROH Zusatz 8 |
| B-10 | Verwaltungsaussagen gegen Zahlen | kurz | AB |  | G2 4.3 (Faktencheck gesamt); G3 1.2 (Faktencheck Ämter); G2 1.2 (Faktencheck Kultur) |
| B-11 | Ankündigungen ohne Umsetzung seit 2020 | voll | AB |  | G3 5.2; G3 5.5; G1 T4 (Org-Untersuchung); G6 2.9 |

### Teil C Risiken, Szenarien

| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |
|---|---|---|---|---:|---|
| C-01 | Kreisumlage Hebesatz und Belastungsgrenze | voll | C |  | G1 T7 2 (§ 99 Abs. 3); G1 T7 2 (Langfristreihe je Einwohner); G3 4.2; G3 4.5; G6 2.3; G2 5.2; ROH 8 |
| C-02 | Leuna-Effekt auf Kreisumlage 2028 | voll | C |  | G1 T7 2 (Wirkungsmodell FC-5 FC-6); G1 T7 3; G3 4.2 (KV-Antwort 5); G3 5.2 (Leuna); G3 9 Nr. 2; G6 2.3; ROH 9 |
| C-03 | Finanzausgleich und Schlüsselzuweisungen | kurz | C |  | G1 T7 2 (FAG FC-4); G1 T7 3; G2 5.2; G6 2.3; ROH 10 |
| C-04 | Konnexität Bund und Land | voll | C |  | G1 T12; G2 5.2 (Konnexität); G6 2.8; ROH 11 |
| C-05 | Asyl Erstattung über Pauschale | kurz | C |  | G3 1.2; G3 1.3; G1 T12 2 (Faktencheck Asyl); G3 9 Nr. 8; G5 1.2 (AufnG); ROH Zusatz 14 |
| C-06 | Kostenrisiko Jugendhilfe in der Finanzplanung | voll | C |  | G3 4.2 (Jugendhilfe); G3 4.3; G1 T3 2 (FP 2028–2030); G3 9 Nr. 3; G6 2.4 |
| C-10 | Korrigierte Planung und Lücke bis 2032 | voll | C |  | G6 2.9 (T19); T19-Bericht; ROH 1 |
| C-11 | Ausgleichspfad und Best Case | voll | C |  | G6 2.9 (T19); G6 4 Nr. 2; ROH 29 |
| C-09 | Kredite Zinsen Verpflichtungsermächtigungen | voll | C |  | G1 T10 V1 V3; G3 4.2 (Mittelfristige Themen); G6 2.2; G1 T10 3; ROH 12 |

### Teil V Vermögen, Investitionen

| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |
|---|---|---|---|---:|---|
| V-01 | Feste Folgelast aus Investitionen | voll | V |  | T26 (Netto-Abschreibung HH2027_T1 S. 37; Zinsen S. 121) |
| V-02 | Was der Plan nicht enthält | voll | V |  | T26 (Anlage 2 Werterhaltung; Förderenden) |
| V-03 | Mittelabfluss und gebundenes Geld | voll | V |  | G3 2.2 (A4); G3 4.2 (KV-Antwort 4); G3 9 Nr. 6; G4 T2 3; G6 2.2; ROH 12; ROH Zusatz 3 |
| V-04 | Sondervermögen Infrastruktur | kurz | V |  | G1 T10 V2; G2 5.2 (LuKIFG); G3 4.2 (Luppe-Brücke); G6 2.2; ROH 12 |
| V-05 | Förderquote und Pflichtangaben für Investitionen | voll | V |  | T26 (HH2027_T1 S. 35; § 11 Abs. 2 KomHVO LSA) |

### Teil D Einzelanalysen

| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |
|---|---|---|---|---:|---|
| D01-11111 | Verwaltungssteuerung und Kreistag | voll | D01-03 | 1,81 | G2 1.1 (E-012 Querschnitt) |
| D01-11112 | Beschäftigtenvertretung | kurz | D01-03 | 0,36 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D01-11122 | Rechnungsprüfung | kurz | D01-03 | 0,94 | G2 5.2 (A-3 § 138 KVG) |
| D01-11183 | Kommunikation/Öffentlichkeitsarbeit | kurz | D01-03 | 0,51 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D01-REST | Kleinere Produkte TH 01 | Sammelzeile | D01-03 | 0,20 | G2 1.2 (11114 freiwillig) |
| D02-11121 | Finanzmanagement | voll | D01-03 | 1,43 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D02-11132 | Vergabestelle | kurz | D01-03 | 0,27 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D02-11141 | Personalmanagement | voll | D01-03 | 7,02 | G1 T4 2 (Versorgungskasse); G1 T13 2 (keine Reserve) |
| D02-11142 | Rechtsangelegenheiten | kurz | D01-03 | 0,70 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D02-11151 | Kommunalaufsicht | kurz | D01-03 | 0,78 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D02-11161 | Informationsverarbeitung | voll | D01-03 | 9,35 | G1 T13 2 (Reserve IT); G1 T4 2 (IT an Schulen); G6 2.8 |
| D02-11162 | Stabsstelle Organisation | voll | D01-03 | 1,15 | G3 5.2 (Organisationsuntersuchung) |
| D02-11164 | Informationssicherheit und Informationsfreiheit | kurz | D01-03 | 0,29 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D02-12211 | Ordnungsangelegenheiten und Gewerbewesen | kurz | D01-03 | 0,73 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D02-12212 | Jagd- und Fischereiwesen, Waffen | kurz | D01-03 | 0,34 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D02-REST | Kleinere Produkte TH 02 | Sammelzeile | D01-03 | 0,63 | DB (Zeile 25 < 0,25 Mio.) |
| D03-12251 | Angelegenheiten des Straßenverkehrs | kurz | D01-03 | 0,53 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D03-12261 | Fahrerlaubnisse und Kfz-Zulassung | kurz | D01-03 | 0,48 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D03-12621 | Brandschutz | voll | D01-03 | 3,13 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D03-12811 | Katastrophenschutz | kurz | D01-03 | 0,95 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D03-REST | Kleinere Produkte TH 03 | Sammelzeile | D01-03 | 0,00 | DB (Zeile 25 < 0,25 Mio.) |
| D04-21611 | Sekundarschule „Quer-Bunt“ | kurz | D04 | 0,50 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21612 | Sekundarschule „Adolf Holst“ | voll | D04 | 1,69 | G3 1.2 (Zuschuss je Schüler) |
| D04-21613 | Sekundarschule „Saale-Elster-Auen“ Schkopau | kurz | D04 | 0,30 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21615 | Sekundarschule „August Bebel“ | kurz | D04 | 0,38 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21616 | Sekundarschule Unteres Geiseltal | kurz | D04 | 0,34 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21619 | Sekundarschule „J. W. von Goethe“ | kurz | D04 | 0,75 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21620 | Sekundarschule „Albrecht Dürer“ | kurz | D04 | 0,65 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21621 | Sekundarschule „Prof. Otto Schmeil“ | kurz | D04 | 0,39 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21622 | Sekundarschule „An der Doppelkapelle“ | kurz | D04 | 0,48 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21624 | Sekundarschule „An der Weinstraße“ | kurz | D04 | 0,40 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21625 | Sekundarschule „Am Petersberg“ | kurz | D04 | 0,51 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21711 | Gymnasium „J. G. Herder“ | kurz | D04 | 0,82 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21712 | Domgymnasium Merseburg | voll | D04 | 1,68 | G3 1.2 (Zuschuss je Schüler) |
| D04-21713 | Burgstadt Gymnasium Querfurt | kurz | D04 | 0,59 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21714 | Burg-Gymnasium Wettin | voll | D04 | 2,02 | G3 1.2 (Zuschuss je Schüler) |
| D04-21715 | Gymnasium Landsberg | kurz | D04 | 0,91 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21911 | Gemeinschaftsschule J. G. Borlach | kurz | D04 | 0,55 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21912 | Gemeinschaftsschule „Goethe-Schule“ Bad Lauchstädt | kurz | D04 | 0,56 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21913 | Gemeinschaftsschule „Bertolt Brecht“ | kurz | D04 | 0,47 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-21914 | Gemeinschaftsschule „Würdetal“ Teutschenthal | kurz | D04 | 0,40 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-22111 | Förderschule am Südpark | kurz | D04 | 0,58 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-22116 | Förderschule „Heinrich Kielhorn“ Großkayna | kurz | D04 | 0,43 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-22117 | Regenbogenschule Landsberg | kurz | D04 | 0,44 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D04-22118 | GB-Schule Merseburg/Mücheln | voll | D04 | 2,85 | G3 1.2 (Zuschuss je Schüler; Unterhaltung); G1 T13 2 (einmalig Schulen) |
| D04-23111 | Berufsbildende Schulen | voll | D04 | 2,65 | G3 1.2 (Zuschuss je Schüler) |
| D04-24111 | Schülerbeförderung | voll | D04 | 14,18 | G1 T13 2 (Reserve Schülerbeförderung); G6 2.8 |
| D04-24321 | Zentrale schulbezogene Leistungen | voll | D04 | 7,58 | G1 T13 2 (einmalig Schulen); G3 1.2 (Kennzahlen Schulen) |
| D04-27111 | Kreisvolkshochschule Saalekreis | kurz | D04 | 0,54 | G2 1.2 (VHS je Teilnehmer); G2 1.3; G2 6 Nr. 4; G2 5.2 (A-16) |
| D04-36711 | Schülerwohnheim Leuna | kurz | D04 | 0,54 | G2 1.2 (Hallen und Wohnheime); G6 2.7 (Mischnutzung) |
| D04-36712 | Schülerwohnheim Burg Wettin | kurz | D04 | 0,46 | G2 1.2 (Hallen und Wohnheime); G6 2.7 (Mischnutzung) |
| D04-42411 | Merseburger Rischmühlen-Halle | kurz | D04 | 0,38 | G2 1.2 (Hallen und Wohnheime); G6 2.7 (Mischnutzung) |
| D04-42412 | Mehrzweckhalle Querfurt | kurz | D04 | 0,26 | G2 1.2 (Hallen und Wohnheime); G6 2.7 (Mischnutzung) |
| D04-42414 | Sporthalle Wettin | kurz | D04 | 0,62 | G2 1.2 (Hallen; Rettungsweg Wettin); G6 2.7 (Mischnutzung) |
| D04-42415 | Sporthalle Landsberg | kurz | D04 | 0,31 | G2 1.2 (Hallen und Wohnheime); G6 2.7 (Mischnutzung) |
| D04-REST | Kleinere Produkte TH 04 | Sammelzeile | D04 | 0,64 | G1 T4 2 (24322 Medienzentrum); G2 1.2 (42413 42416 Hallen) |
| D05-25211 | Museum Schloss Merseburg | voll | D05 | 1,00 | G2 1.2 (je Besucher Gegencheck); G3 1.2 (Normierung) |
| D05-25212 | Burg Querfurt | voll | D05 | 1,72 | G2 1.2 (Burg Investitionen Besucher Gegencheck); G2 1.3; G2 6 Nr. 3; G3 1.2; G4 T2 3; G6 2.6 |
| D05-25213 | Kreisbauernmuseum | kurz | D05 | 0,40 | G2 1.2 (Bauernmuseum Gegencheck); G2 6 Nr. 4 |
| D05-26311 | Musikschule Merseburg | voll | D05 | 1,16 | G2 2 (T14 Musikschulen); G1 T4 2 (Honorarkräfte); G3 1.2; G2 5.2 (A-16); G6 2.6 |
| D05-26312 | Musikschule Außenstelle Querfurt | kurz | D05 | 0,78 | G2 2 (T14 Musikschulen); G6 2.6 |
| D05-26313 | Musikschule „Carl Loewe“ Halle | kurz | D05 | 0,77 | G2 2 (T14 Musikschulen; Halle); G6 2.6 |
| D05-28121 | Kulturförderung (Goethe-Theater, Petersberg) | kurz | D05 | 0,96 | G2 3 (Goethe-Theater Petersberg); G2 6 Nr. 6; G2 1.2 |
| D05-53611 | Breitband | kurz | D05 | 0,37 | G3 4.2 (Breitband); G1 T12 2 (Bezeichnung) |
| D05-57111 | Wirtschaftsförderung | kurz | D05 | 0,48 | G1 T4 2 (Besetzung); G2 1.3 (Nutzerzahlen) |
| D05-57511 | Tourismus | kurz | D05 | 0,59 | G2 1.2 (Anstieg); G1 T13 2 (Reserve-Gruppe) |
| D05-REST | Kleinere Produkte TH 05 | Sammelzeile | D05 | 0,10 | G3 1.2 (42111 Sportförderung) |
| D06-12281 | Aufenthalt von Ausländern | voll | D06 | 1,95 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-31111 | Hilfe zum Lebensunterhalt | voll | D06 | 3,06 | G1 T13 2 (Reserve Hilfe zum Lebensunterhalt) |
| D06-31121 | Hilfe zur Pflege | kurz | D06 | 0,59 | G2 5.2 (A-4 Heranziehung); G2 1.3 |
| D06-31141 | Hilfe zur Gesundheit | voll | D06 | 1,87 | G3 5.2 (Krankenhilfe Nachtrag; Zuordnung prüfen) |
| D06-31151 | Hilfe in besonderen sozialen Schwierigkeiten | kurz | D06 | 0,49 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-31161 | Grundsicherung im Alter | voll | D06 | 1,14 | G1 T12 2 (Konto 448100) |
| D06-31211 | Kosten der Unterkunft (KdU) | voll | D06 | 15,06 | G1 T13 2 (KdU); G2 1.2 (verbundene Unternehmen); G2 6 Nr. 7; G2 1.2 (Wer zahlt mit) |
| D06-31231 | Einmalige Leistungen SGB II | kurz | D06 | 0,72 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-31331 | AsylbLG Krankheit, Schwangerschaft, Geburt | voll | D06 | 2,86 | G1 T13 2 (Unterdeckung AsylbLG Krankheit) |
| D06-31351 | Sonstige Leistungen AsylbLG | kurz | D06 | 0,42 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-31411 | Eingliederungshilfe SGB IX | voll | D06 | 2,89 | G2 5.2 (A-5 Heranziehung); G2 1.3 |
| D06-33111 | Förderung der Wohlfahrtspflege | kurz | D06 | 0,26 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-34311 | Betreuungsleistungen | kurz | D06 | 0,69 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-34511 | Bildung und Teilhabe (BKGG) | kurz | D06 | 0,48 | G1 T12 2 (Wirkungskreis BuT) |
| D06-34611 | Wohngeld | voll | D06 | 1,06 | G4 T2 3 (Stellen Wohngeld); G5 1.2 (Beschriftung) |
| D06-35171 | Schuldnerberatung | kurz | D06 | 0,33 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-35172 | Stabsstelle Soziale Steuerung | kurz | D06 | 0,60 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D06-54711 | ÖPNV (mit Linie 5) | voll | D06 | 14,76 | G2 3 (Linie 5); G2 1.2; G2 6 Nr. 2; G3 1.2 (ÖPNVG § 9); G4 T0 3 (P-08); G6 2.7; ROH 17 |
| D06-REST | Kleinere Produkte TH 06 | Sammelzeile | D06 | -1,60 | G1 T12 2 (31341 AGH AsylbLG); G2 5.2 (A-1); G3 1.2 (Asyl 31311 31321) |
| D07-34111 | Unterhaltsvorschuss | voll | D07 | 3,26 | G1 T3 2 (UVG 30/70); G1 T3 3; G1 T3 5; G6 2.4; ROH Zusatz 6 |
| D07-36111 | Kindertagesbetreuung (Kita) | voll | D07 | 17,84 | G1 T3 2 (KiFöG); G2 3.2 (Kita-Transfers offen); G2 1.2; G1 T13 2; G5 1.2 (Kita S. 628/76) |
| D07-36251 | Sonstige Jugendarbeit | kurz | D07 | 0,70 | G1 T3 2 (§ 31 KJHG-LSA Eigenanteil); G2 5.2 |
| D07-36311 | Jugendsozialarbeit und Jugendschutz | voll | D07 | 1,41 | G2 5.2 (A-2 § 13a SGB VIII); G2 3.2 (Schulsozialarbeit offen) |
| D07-36321 | Weitere Hilfen (u. a. § 19) | voll | D07 | 1,43 | G1 T3 3 (§ 19 fehlt im Atlas); G1 T13 2 (Reserve-Gruppe) |
| D07-36331 | Hilfen zur Erziehung | voll | D07 | 34,65 | G1 T3 2; G1 T3 3; G1 T13 2; G3 4.2 (Jugendhilfe); G6 2.4; G4 T1 3 (Halle ORBIT); ROH 13 |
| D07-36341 | Junge Volljährige | voll | D07 | 2,30 | G1 T3 2 (Inobhutnahme Dauer); G1 T3 3 |
| D07-36342 | Inobhutnahme | voll | D07 | 1,24 | G3 1.2 (Inobhutnahmen Ist gegen Plan); G1 T3 3 |
| D07-36343 | Eingliederungshilfe seelisch behinderte Kinder | voll | D07 | 8,49 | G1 T3 2 (EGH ambulant); G1 T13 2; G3 4.2 |
| D07-36351 | Beistandschaft | kurz | D07 | 0,99 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D07-36353 | Jugendgerichtshilfen | kurz | D07 | 0,33 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D07-36354 | Amtspflegschaft, Amtsvormundschaft | kurz | D07 | 0,64 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D07-36371 | Bundeselterngeld | kurz | D07 | 0,27 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D07-REST | Kleinere Produkte TH 07 | Sammelzeile | D07 | 0,46 | G1 T3 2 (36332 UMA Kennzahl); G1 T12 2 (36332 Wirkungskreis); G1 T3 2 (36363 Personal) |
| D08-12231 | Lebensmittelüberwachung | voll | D08-09 | 1,41 | ROH 19 |
| D08-12241 | Tierseuchenbekämpfung und Tierschutz | voll | D08-09 | 1,27 | ROH 19 |
| D08-41411 | Gesundheitsförderung | voll | D08-09 | 1,07 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D08-41431 | Gesundheitshilfe | voll | D08-09 | 2,24 | G1 T12 2 (§ 19 Abs. 2 GDG); G2 5.2 (GDG PsychKG); G2 1.2 (Rechtsabgleich) |
| D08-41441 | Gesundheitsschutz | voll | D08-09 | 1,17 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D08-REST | Kleinere Produkte TH 08 | Sammelzeile | D08-09 | 0,01 | DB (Zeile 25 < 0,25 Mio.) |
| D09-11131 | Zentrale Dienste | voll | D08-09 | 1,02 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-11171 | Immobilienmanagement | voll | D08-09 | 7,13 | G1 T13 2 (Reserve Immobilien); G2 1.2 (Gebäudeunterhalt verlagert); G3 1.2 |
| D09-11172 | Hochbaumanagement | voll | D08-09 | 1,25 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-11182 | Bürgerinformationsdienste | kurz | D08-09 | 0,41 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-12622 | Brandsicherheitsschau | kurz | D08-09 | 0,36 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-51111 | Räumliche Planung | kurz | D08-09 | 0,31 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-52311 | Denkmalschutz und Denkmalpflege | kurz | D08-09 | 0,27 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-54211 | Kreisstraßen | voll | D08-09 | 7,56 | G3 1.2 (Kennzahl S. 742); G2 1.2 (RW-Kanal-Anteile); G6 2.7; ROH 20 |
| D09-55211 | Gewässer und wasserbauliche Anlagen | voll | D08-09 | 1,10 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-55411 | Naturschutz und Landschaftspflege | voll | D08-09 | 1,04 | G1 T13 2 (Reserve-Gruppe) |
| D09-56141 | Immissionsschutz | kurz | D08-09 | 0,69 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-56151 | Altlasten, Bodenschutz, Abfall | kurz | D08-09 | 0,98 | DB (Zeile 25 ≥ 0,25 Mio.) |
| D09-REST | Kleinere Produkte TH 09 | Sammelzeile | D08-09 | -0,94 | G1 T13 2 (53711 Reserve-Gruppe); ROH 31 (53710 Abfall, siehe E-14) |

### Teil E Querschnitt

| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |
|---|---|---|---|---:|---|
| E-01 | Personalbestand und Personalbedarf | voll | E |  | G1 T4; G3 5.2 (Personal); G3 5.5; G3 8.5; G6 2.5; ROH 22 |
| E-02 | Personalplanung Vakanz und Mischkalkulation | voll | E |  | G1 T4 2 (Methode Deckung Soll); G3 2.2 (A5 Personal); G3 9 Nr. 4; G6 2.5; G4 T2 5; ROH Zusatz 7 |
| E-03 | Höherbewertungen Befristungen Projektstellen | kurz | E |  | G1 T4 2; G1 T4 3; G2 4.3 (Personal Projektstellen); G2 6 Nr. 11; G6 2.5 |
| E-04 | Freiwillige Leistungen im Gesamtbild | voll | E |  | G2 1.2 (Einstufung Gesamtentwicklung); G2 1.5; G3 4.2 (freiwillige reichen nicht); G6 2.6; ROH 23 |
| E-05 | Verteilung auf die Gemeinden | kurz | E |  | G2 1.2 (Gemeindeverteilung); G2 3.2 (Transferabgleich); G2 1.5; G6 2.7 |
| E-06 | Gebühren und Entgelte | voll | E |  | G6 2.8; G6 4 Nr. 2; G2 2.5 (Entgeltstruktur Musikschule); ROH 24 |
| E-07 | Standards in Pflichtaufgaben mit Spielraum | voll | E |  | G2 1.2 (Block A und B gestaltbar); G2 1.5; G3 4.2; G3 4.5; ROH 25 |
| E-08 | Gebäude Bauunterhaltung und Mischnutzung | voll | E |  | G2 1.2 (Gebäudeunterhalt verlagert; Hallen Wohnheime); G3 1.2 (Amt 05-2); G3 2.2 (A4 Bauunterhaltung); G6 2.6; G6 2.7; ROH 26 |
| E-09 | Steuerung Controlling und Haushaltssperre | voll | E |  | G3 5.5; G3 8.5; G3 4.2 (Haushaltssperre); G1 T3 5 (Steuerungsinstrumente); G4 T1 3 (FinA-Zusagen); ROH 27 |
| E-10 | Transparenz und Qualität des Planwerks | voll | E |  | G2 3.5 (Transfers ohne Empfänger); G3 1.5; G3 4.5; G1 T13 5; G2 4.6; ROH Zusatz 13 |
| E-11 | Einstufungen im Plan berichtigen | kurz | E |  | G1 T12 2 (Benennungshinweise); G2 1.2 (Rechtsabgleich); G2 5.2 (A-1 A-3 A-11); G1 Querschnitt; ROH Zusatz 12 |
| E-12 | Interkommunale Zusammenarbeit | kurz | E |  | ROH 28; G2 2.5 (Halle Musikschule); G3 6.5 |
| E-13 | Beteiligungen und Klinikum | voll | E |  | G3 4.2 (Klinikum-Darlehen); G3 5.3 (Klinikum 2025); G3 9 Nr. 5; G2 1.2 (Klinikum); G2 6 Nr. 7; G4 T1 2 (Beteiligungsbericht); ROH 21; ROH 30; ROH Zusatz 5 |
| E-14 | Abfallwirtschaft haushaltsneutral | Sammelzeile | E |  | ROH 31; G6 2.8 |

</details>

[^1]: `punkteliste.csv`; Teil D nach Zuschussbedarf Plan 2027, HH2027_T1 Ergebnisplan Zeile 25 [R].
