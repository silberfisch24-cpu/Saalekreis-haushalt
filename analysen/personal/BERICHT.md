# T4 – Stellenplan & Personal · Abschnitt 1: Haushalt 2027

**Stand:** 03.12.2026 · Thread „T4 – Stellenplan & Personal“ · Grundlage: `db/haushalt.sqlite` (main, geprüft), Dokument
`HH2027_T1` = Haushaltsplan 2027 Teil I, Beschlussvorlage BV 062/2026 (Planstand **Vorlage**, Kreistag 09.12.2026).
Alle Seitenangaben beziehen sich auf `HH2027_T1`. Erzeugt mit `python3 -I analysen/personal/auswertung_2027.py`
(Ergebnisse in `analysen/personal/ergebnis_2027/`, Abstimmungen in `pruefungen.txt`, alle grün).

**Umfang (E-007, E-009):** nur Daten des Plans 2027 und seiner Vergleichsspalten (Ergebnis 2025, Ansatz 2026, Ansatz 2027,
Finanzplanung 2028–2030; Stellen Soll 2026/2027, Ist 30.06.2026). Vorjahrespläne sind nicht ausgewertet. Ob eine befristete Stelle
„fortgeschrieben“ wurde oder ein Ansatz „gewandert“ ist, lässt sich erst mit den Plänen 2024–2026 belegen (Abschnitt 2, E-013).

**Lesart:** Abschnitte **A** sind Fakten (Zahl + Seite). Abschnitte **E** sind Einstufungen nach festen Regeln (E-011), keine
Bewertung. Abschnitt **B** enthält die Bewertung von T4; sie ist als solche gekennzeichnet und nicht Teil der Datenbasis.

---

## A1 Gesamtbild Stellen

| | 2026 | 2027 | Beleg |
|---|---:|---:|---|
| Planstellen Beamte | 132,000 | 128,000 | S. 38, S. 126 |
| Planstellen Beamte Sondervermögen | 6,000 | 6,000 | S. 38, S. 136 |
| Stellen Beschäftigte | 883,599 | 887,599 | S. 38, S. 127–135 |
| **Dauerstellen gesamt** | **1.021,599** | **1.021,599** | S. 38 |
| davon neue Dauerstellen | 19,102 | 0,000 | S. 38 |
| Ist-Besetzung 30.06. des Vorjahres | 879,862 (30.06.2025) | 920,552 (30.06.2026) | S. 38 |
| anteilige Besetzung | 87,77 % | 90,11 % | S. 38 |

- Der Vorbericht nennt „keine signifikanten Veränderungen“ und „keine zusätzlichen Dauerstellen“; Bedarfe würden durch Umwidmung
  frei werdender Stellen gedeckt. „Mittels KU-Vermerk werden 4 Beamtenstellen … in Tarifstellen umgewandelt“ (S. 38).
- Die Summe bleibt gleich. Im Gesamtstellenplan ändern sich 110 Zeilen, brutto **69,769 Stellen
  Zugang und 69,769 Stellen Abgang** (S. 126–136, `stellen_gesamt_aenderungen.csv`). In den Teilstellenplänen je Produkt ändern
  sich 241 Zeilen (S. 138–277, `stellen_aenderungen_2027.csv`).
- **KU-Vermerke mit Stichtag 31.12.2026** (neu im Plan 2027, Sp. 6, S. 126–135): **35 Stellen Hebung**, 6 Stellen Absenkung,
  1 Stelle Wechsel S14 → EG 9b. Größte Einzelposten: 7 Schulhausmeister EG 5 → EG 7 (S. 134), 3 Schichtführer Leitstelle EG 9a
  → 9b (S. 130), 2 SB Beurkundungen/Unterhalt EG 8 → 9a (S. 132), SB Bauaufsicht EG 6 → 11 (S. 128), AL Kultur und Sport
  EG 11 → 14 (S. 127), je 1 Beamtenstelle A14 → A15 und A10 → A11 (S. 126). Liste: `ku_kw_vermerke_2027.csv`.

## A2 Stellenveränderungen 2026 → 2027 je Laufbahn / Entgeltgruppe (Gesamtstellenplan)

Beamte (S. 126): Laufbahngruppe 1, 2. Einstiegsamt **37 → 33** (A9mD −3, A8 −1); Laufbahngruppe 2 unverändert (64 bzw. 30),
innerhalb LG 2: A15 +1, A14 −1, A11 +1, A10 −1. Sondervermögen (S. 136): A15 „Leitende/r KVD“ −1, „KVD“ +1.

Arbeitnehmer (S. 127–135), größte Verschiebungen:

| Entgeltgruppe | Soll 2026 | Soll 2027 | Δ | Ist 30.06.2026 | Quote Ist/Soll 2026 |
|---|---:|---:|---:|---:|---:|
| EG 05 | 145,989 | 134,989 | −11,0 | 129,813 | 88,9 % |
| EG 09a | 202,281 | 209,281 | +7,0 | 176,497 | 87,3 % |
| EG 09b | 111,611 | 118,611 | +7,0 | 103,026 | 92,3 % |
| EG 07 | 23,000 | 27,000 | +4,0 | 20,038 | 87,1 % |
| EG 11 | 63,000 | 66,000 | +3,0 | 59,306 | 94,1 % |
| EG 09c | 57,000 | 54,000 | −3,0 | 50,731 | 89,0 % |
| EG 08 | 21,000 | 18,000 | −3,0 | 19,436 | 92,6 % |
| EG 06 | 54,269 | 52,269 | −2,0 | 47,257 | 87,1 % |

Vollständige Tabelle inkl. SuE-Gruppen: `stellen_laufbahn_2027.csv`.

## A3 Stellen, Besetzung und Personalaufwand je Amt

Ämter = Berechtigungsbudgets lt. S. 15; Stellen = Summe der Teilstellenpläne der zugeordneten Produkte (S. 138–277);
Personalaufwand = Zeile 10 der Teilergebnispläne (S. 285–767). Produkte in 04-1 **und** 04-2 (Bildung – Bau) zählen einmal bei 04-1.
Die Personaldeckungsreserve steht bei Produkt 61211 (Amt 10). Beträge in TEUR.

| Amt | Soll 2026 | Soll 2027 | Δ | Ist 30.06.26 | Quote | PA 2025 (Erg.) | PA 2026 | PA 2027 | Δ PA | Δ PA ohne 502100 | PA je Stelle 2027 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 01-1 Stabsstelle Landrat / Beteiligungen | 22,500 | 22,500 | 0,0 | 19,679 | 87,5 % | 1.800,0 | 2.054,4 | 1.847,6 | −206,8 (−10,1 %) | −82,0 (−4,7 %) | 82,1 |
| 01-2 Personalrat, Gleichst., RPA | 14,600 | 14,600 | 0,0 | 13,897 | 95,2 % | 1.529,6 | 1.510,4 | 1.446,5 | −63,9 (−4,2 %) | 4,0 (0,4 %) | 99,1 |
| 02-1 Personalamt | 34,000 | 33,000 | −1,0 | 23,884 | 70,2 % | 2.482,4 | 3.164,3 | 5.940,7 | 2.776,4 (87,7 %) | 43,1 (1,5 %) | 180,0 |
| 02-2 Rechtsamt, öffentl. Ordnung | 39,200 | 39,000 | −0,2 | 33,234 | 84,8 % | 2.884,5 | 3.230,5 | 3.084,7 | −145,8 (−4,5 %) | 39,1 (1,4 %) | 79,1 |
| 02-3 Amt für Finanzwesen | 27,000 | 27,000 | 0,0 | 24,288 | 90,0 % | 2.224,1 | 2.353,4 | 1.898,2 | −455,2 (−19,3 %) | −218,3 (−11,1 %) | 70,3 |
| 02-4 Amt für IT und Kommunikation | 27,000 | 39,900 | +12,9 | 24,551 | 90,9 % | 2.075,4 | 2.208,0 | 3.576,3 | 1.368,3 (62,0 %) | 1.368,3 (62,0 %) | 89,6 |
| 02-5 Organisation, Controlling, Vergabe … | 20,500 | 20,700 | +0,2 | 20,114 | 98,1 % | 1.420,7 | 1.775,4 | 1.714,0 | −61,4 (−3,5 %) | −39,3 (−2,3 %) | 82,8 |
| 03-1 Brand- und Katastrophenschutz | 43,300 | 44,300 | +1,0 | 39,757 | 91,8 % | 3.019,7 | 3.102,6 | 3.081,6 | −21,0 (−0,7 %) | 75,2 (2,5 %) | 69,6 |
| 03-2 Straßenverkehrsamt | 48,000 | 48,000 | 0,0 | 45,535 | 94,9 % | 3.245,0 | 3.425,4 | 3.271,4 | −154,0 (−4,5 %) | 5,8 (0,2 %) | 68,2 |
| 04-1 Bildung und Ausbildungsförderung | 130,743 | 118,843 | −11,9 | 124,289 | 95,1 % | 8.119,1 | 8.839,7 | 7.347,6 | −1.492,1 (−16,9 %) | −1.418,5 (−16,3 %) | 61,8 |
| 05-1 Wirtschaftsförderung und Tourismus | 9,000 | 9,000 | 0,0 | 5,718 | 63,5 % | 509,0 | 523,9 | 649,3 | 125,4 (23,9 %) | 153,7 (31,0 %) | 72,1 |
| 05-2 Kultur und Sport | 58,342 | 57,342 | −1,0 | 55,154 | 94,5 % | 4.955,5 | 4.586,2 | 5.358,5 | 772,3 (16,8 %) | 800,6 (17,6 %) | 93,4 |
| 06-1 Sozialamt | 109,451 | 109,451 | 0,0 | 94,935 | 86,7 % | 7.045,9 | 8.238,1 | 8.180,9 | −57,2 (−0,7 %) | 229,5 (2,9 %) | 74,7 |
| 06-2 Ausländeramt | 47,390 | 47,390 | 0,0 | 41,177 | 86,9 % | 2.788,7 | 3.380,0 | 3.278,0 | −102,0 (−3,0 %) | −31,5 (−1,0 %) | 69,2 |
| 06-3 Soziale Steuerung, ÖPNV | 7,100 | 7,100 | 0,0 | 5,844 | 82,3 % | 721,6 | 1.003,0 | 911,4 | −91,6 (−9,1 %) | −47,8 (−5,2 %) | 128,4 |
| 06-4 SGB II | 6,000 | 6,000 | 0,0 | 4,750 | 79,2 % | 683,6 | 688,7 | 471,1 | −217,6 (−31,6 %) | −11,8 (−3,8 %) | 78,5 |
| 07 Jugendamt | 134,933 | 134,933 | 0,0 | 124,504 | 92,3 % | 10.071,4 | 10.817,4 | 11.133,2 | 315,8 (2,9 %) | 435,3 (4,2 %) | 82,5 |
| 08-1 Veterinär- u. Lebensmittelüberw. | 30,513 | 30,513 | 0,0 | 26,775 | 87,7 % | 2.408,8 | 2.486,3 | 2.667,0 | 180,7 (7,3 %) | 315,6 (13,8 %) | 87,4 |
| 08-2 Gesundheitsamt | 50,293 | 50,293 | 0,0 | 45,415 | 90,3 % | 4.079,8 | 4.622,2 | 4.033,3 | −588,9 (−12,7 %) | −503,7 (−11,3 %) | 80,2 |
| 09-1 Bauordnung und Denkmalschutz | 34,000 | 34,000 | 0,0 | 28,823 | 84,8 % | 2.520,8 | 2.655,5 | 2.635,5 | −20,0 (−0,8 %) | 133,0 (5,6 %) | 77,5 |
| 09-2 Bauamt | 64,238 | 64,238 | 0,0 | 58,181 | 90,6 % | 4.659,5 | 4.856,8 | 4.859,7 | 2,9 (0,1 %) | 203,7 (4,4 %) | 75,7 |
| 09-3 Umweltamt | 62,500 | 62,500 | 0,0 | 59,286 | 94,9 % | 4.511,1 | 4.733,8 | 4.890,3 | 156,5 (3,3 %) | 250,8 (5,7 %) | 78,2 |
| 10 zentrale Finanzleistungen (Reserve) | – | – | – | – | – | 0,0 | −1.000,0 | −500,0 | +500,0 | +500,0 | – |
| ohne Amtszuordnung (36363, 41442) | 1,000 | 1,000 | 0,0 | 0,769 | 76,9 % | 42,5 | 59,3 | 60,4 | 1,1 | 1,1 | 60,4 |

Je Produkt (147 Produkte, mit Seiten): `produkt_2027.csv`; je Amt: `amt_2027.csv`.

**Besetzung (Fakt):** Niedrigste Quoten Ist 30.06.2026 zu Soll 2026: 05-1 Wirtschaftsförderung/Tourismus 63,5 %, 02-1 Personalamt
70,2 % (darin 5,0 Leer-/Springerstellen EG 5 mit Ist 0,000, S. 147), 06-4 SGB II 79,2 %, 06-3 82,3 %. Nach Entgeltgruppen:
EG 15 73,4 %, EG 14 80,9 % (S. 127). Vorbericht: rund 32,7 % der Beschäftigten (379) arbeiten in Teilzeit, effektiv 9,9 % der
Stellenanteile nicht als Kapazität verfügbar, rund 691 VBE nach Abzug von Krankheit, Urlaub und Teilzeit (S. 40–41).

## A4 Personalaufwand gesamt 2025–2030

Gesamtergebnisplan Zeile 10 „Personalaufwendungen“ (S. 120), EUR:

| 2025 Ergebnis | 2026 Ansatz | 2027 Ansatz | 2028 FP | 2029 FP | 2030 FP |
|---:|---:|---:|---:|---:|---:|
| 73.798.612 | 79.315.300 | 81.837.200 | 83.775.700 | 85.500.900 | 87.185.500 |
| | +7,5 % | +3,2 % | +2,4 % | +2,1 % | +2,0 % |

- **Personaldeckungsreserve** (Konto 61211.501999, S. 767): 2026 **−1.000.000**, 2027 **−500.000**, 2028–2030 **0**.
  Ohne Reserve steigt der Ansatz 2026 → 2027 von 80.315.300 auf 82.337.200 (+2,5 %), 2027 → 2028 auf 83.775.700 (+1,7 %).
- Querbudget 99-1 „Personalbudget“ (andere Abgrenzung, S. 15, S. 37): Aufwendungen Ergebnis 2025 73.869.425,63, Plan 2026
  78.752.500, Plan 2027 81.280.000; Zuschuss +3.359,4 TEUR. Begründung lt. Vorbericht: Stufenaufstiege, Höhergruppierungen,
  Tarif +3 % ab 01.04.2027, Besoldung +2 % ab 01.03.2027; zugleich unterstellt der Landkreis „eine ähnlich hohe
  Mitarbeiterfluktuation“ und rechnet die Budgetschwankungen den Tarifsteigerungen „vollständig entgegen“. Erträge des Personalbudgets
  sinken von 2.627,1 auf 1.795,2 TEUR; als ein Grund wird der Wegfall der Förderungen aus dem Pakt ÖGD genannt (S. 37).
- Sachkonten (Σ aller Produkte, `personalaufwand_sachkonten.csv`): 501200 Dienstaufwendungen Tarifbeschäftigte
  54,06 → 55,73 Mio. (+3,1 %); 503200 Sozialversicherung +3,3 %; 501100 Dienstaufwendungen Beamte 5,22 → 4,92 Mio. (−5,8 %);
  502100 Versorgungskassen Beamte 5,13 → 5,44 Mio. (+6,2 %); 501201 Leistungsentgelt § 18 TVöD +11,5 %.

## A5 Befristete Stellen, Projektstellen (informatorischer Teil, S. 278–280; Vorbericht S. 38–40)

| | Soll 2027 | Ist 01.10.2026 | Vorbericht 2026 → 2027 (S. 40) |
|---|---:|---:|---|
| Befristete Stellen (haushaltsfinanziert), 40 Zeilen | 53,039 | 36,647 | 52,487 → 53,039 |
| Projektstellen (teil-)refinanziert, 17 Zeilen | 15,800 | 14,236 | 21,800 → 15,800 |
| Nachwuchskräfte | 31,000 | 27,000 | – |
| Sonstige (geringfügig, Fleischuntersuchung, BFD, Praktikum) | 41,000 | 23,000 | – |

- Vorbericht: „Die im Jahr 2026 zusätzlich ausgebrachten Befristungen werden weitgehend im Jahr 2027 fortgeschrieben“; Zweck u. a.
  Teilzeitausgleich, Wohngeldreform, Digitalisierung (S. 39). Die haushaltsfinanzierten Befristungen blieben wegen der
  Bewerberlage „zumeist weit unter den Planungen“ (S. 39).
- Größter Einzelposten: **15,5 Musikschullehrer/innen EG 9c**, befristet bis 31.12.2027, „Übernahme Honorarkräfte, vorbehaltlich
  Kreistagsbeschluss“, Ist 13,365 (S. 279).
- 14 befristete Stellen (13,538 Stellen) waren am 01.10.2026 unbesetzt; 10,5 befristete Stellen und 7,3 Projektstellen sind über
  2027 hinaus befristet (bis 2028–2030), z. B. 3 × „Erprobung Baubrigade Schloss Merseburg“ bis 30.06.2030 (S. 278–279).
- Befristete Stellen sind keinem Produkt zugeordnet; ihr Aufwand steckt im Personalaufwand der Produkte, aber nicht in deren
  Teilstellenplan (S. 38: „vollständig in die Finanzplanung einbezogen“).

---

## E1 Einstufung der Stellenänderungen (Regeln)

Jede Änderung zählt (E-011, Sonderregel Stellenplan). Regeln für die Spalte `einst_aenderungsart`:
- **Umbewertung:** gleiche Funktion im selben Produkt (bzw. Gesamtstellenplan), Summe über die Entgeltgruppen = 0.
- **Verlagerung zwischen Produkten:** gleiche Funktion und Entgeltgruppe, Summe über alle Produkte = 0.
- **Mehrung mit KU-Vermerk:** Zugang mit KU-Vermerk, das Gegenstück steht unter anderer Funktionsbezeichnung.
- **Mehrung / Minderung:** alle übrigen. Umbenennungen einer Funktion erscheinen hier als Mehrung + Minderung.

Ergebnis Gesamtstellenplan (110 Zeilen): 42 Umbewertungen (Σ 0), 13 Mehrungen mit KU-Vermerk (+17,0), 19 Mehrungen (+22,769),
36 Minderungen (−39,769).

**Größte Verlagerung zwischen Ämtern:** IT an Schulen. Teilstellenplan 24322 Medienzentrum 17,900 → **6,000** (S. 201), Teilstellenplan
11161 Informationsverarbeitung 27,000 → **39,900** (S. 150). Personalaufwand 24322: 1.308.400 → 122.500 (S. 463); 11161:
2.208.000 → 3.576.300 (S. 324). Folge je Amt: 04-1 −11,9 Stellen / −1,49 Mio.; 02-4 +12,9 Stellen / +1,37 Mio.

## E2 Abgleich Stellen ↔ Personalaufwand (Musterprüfung E-011)

Regeln (Spalte `einst_muster_E011`; Euro-Schwelle E-011: ≥ 50 TEUR und ≥ 5 % oder ≥ 250 TEUR). P1, P2 und P4 rechnen ohne Sachkonto
502100, weil dessen Verlagerung (E3) sonst fast alle Ämter verzerrt.

| Regel | Bedeutung | Ämter | Produkte |
|---|---|---:|---:|
| P1 | Personalaufwand steigt relevant ohne Stellenzuwachs | 6 | 12 |
| P2 | Personalaufwand sinkt relevant ohne Stellenabbau | 2 | 9 |
| P3 | Stellenzuwachs ohne höheren Personalaufwand | 1 | 3 |
| P4 | Stellenabbau, Personalaufwand steigt dennoch | 3 | 4 |
| P5 | Stellen ohne Personalaufwand oder umgekehrt | – | 2 |
| P6 | Stellenmehrung, obwohl Stellen unbesetzt sind (Ist < Soll 2026) | 3 | 12 |
| P7 | Ansatz 2026 relevant über Ergebnis 2025 | 14 | 39 |
| P8 | Personalaufwand je Soll-Stelle 2027 unter 50 % des Durchschnitts (Ø 80,6 TEUR) | – | 4 |
| P9 | Ansatz 2026 relevant unter Ergebnis 2025, 2027 wieder höher | 1 | 3 |

Auffällige Fälle (Fakten mit Seite, Einstufung = Regel):
1. **Personalaufwand steigt ohne Stellen (P1):** 05-2 Kultur und Sport +800,6 TEUR (+17,6 %) bei −1,0 Stelle, davon
   Kreismusikschulen 26311–26313 zusammen +740,1 TEUR bei +0,15 Stellen (S. 510, 513, 517; Teilstellenpläne S. 205–207).
   08-1 Veterinäramt +315,6 TEUR (+13,8 %) bei unveränderten 30,513 Stellen; 07 Jugendamt +435,3 TEUR (+4,2 %) bei
   unveränderten 134,933 Stellen; 05-1 +153,7 TEUR (+31,0 %). Zum Vergleich: alle Produkte ohne 502100 und ohne Reserve +2,3 %.
2. **Musikschulen, P9 (alle drei Produkte):** Personalaufwand 26311–26313 zusammen Ergebnis 2025 3.312,1 TEUR → Ansatz 2026
   2.768,9 TEUR → Ansatz 2027 3.509,0 TEUR (S. 510, 513, 517). Dazu die 15,5 befristeten Musikschullehrerstellen „Übernahme
   Honorarkräfte“ (S. 279), die in keinem Teilstellenplan stehen.
3. **Medienzentrum 24322, P8:** Soll 2027 6,000 Stellen (S. 201), Personalaufwand 2027 122.500 € (S. 463) = 20,4 TEUR je Stelle;
   Produktblatt „Personaleinsatz 1,00 VbE“ (S. 462). Stellenplan und Ansatz passen nicht zusammen (bereits T2-Befund 3).
4. **Stellenmehrung trotz Vakanz (P6):** 02-4 IT +12,9 Stellen bei Ist 24,551 von 27,000; 03-1 Brand-/Katastrophenschutz +1,0 bei
   Ist 39,757 von 43,300 (Produkte 12621, 12711); 36331 Hilfen zur Erziehung +0,09 bei Ist 31,861 von 34,063.
5. **Sinkender Personalaufwand ohne Stellenabbau (P2):** 08-2 Gesundheitsamt −503,7 TEUR (−11,3 %) bei unveränderten 50,293 Stellen,
   v. a. 41431 Gesundheitshilfe −412,2 TEUR und 41411 Gesundheitsförderung −221,5 TEUR (Personalaufwand gesamt, S. 691, 697). Der Vorbericht nennt den Wegfall der Förderungen aus dem Pakt ÖGD nur bei den Erträgen des Personalbudgets (S. 37); einen Zusammenhang mit dem Personalaufwand führt er nicht aus.
   02-3 Finanzwesen −218,3 TEUR (−11,1 %) bei unveränderten 27 Stellen (S. 309).
6. **Ansatz 2026 über Ergebnis 2025 (P7):** gesamt +5,52 Mio. (+7,5 %), in 14 von 22 Ämtern relevant. Ob der Ansatz 2025
   ähnlich über seinem Ergebnis lag (systematische Überplanung), zeigt erst der Plan 2025 (Abschnitt 2).

## E3 Umschichtung Versorgungskasse Beamte (Sachkonto 502100)

502100 „Beiträge zu Versorgungskassen für Beamte“ bei Produkt **11141 Personalmanagement: 205.900 (2026) → 2.939.200 (2027)**
(S. 315); bei den übrigen 80 Produkten zusammen **−2.417.300**; Summe über alle Produkte +316.000 (+6,2 %). Die Erläuterung des
Produkts 11141 (S. 314) nennt Auszubildende, Springerstellen und Unfallkasse, nicht die Versorgungskasse. Dadurch steigt der
Personalaufwand des Personalamts um 87,7 % und sinkt in fast allen Ämtern mit Beamten. Liste: `umschichtung_502100.csv`.
Einstufung: Muster „Umschichtung bei stabiler Summe“ (E-011, Muster 2), ohne Erläuterung im Plan.

---

## B Bewertung T4 (nicht Teil der Datenbasis)

Die folgenden Punkte sind Einschätzungen von T4 auf Grundlage der Fakten oben. Sie eignen sich als **Fragen an die Verwaltung**
für den 09.12.2026; ein Urteil im Sinne „Fehlentscheidung“ ist ohne die Vorjahrespläne nicht belegbar.

1. **„Keine Veränderung“ ist zu kurz.** Die Gesamtzahl bleibt gleich, aber 35 Stellen werden zum 31.12.2026 höher bewertet und
   rund 70 Stellen wechseln Funktion, Gruppe oder Produkt. Hebungen erhöhen den Personalaufwand dauerhaft, ohne dass eine Stelle
   dazukommt. Frage: Welcher Mehraufwand entsteht 2027 aus den 35 Hebungen?
2. **Die Planung der Personalkosten ist schwer prüfbar.** Die Reserve halbiert sich 2027 und fällt ab 2028 weg, während die
   Finanzplanung 2028–2030 nur +1,7 % bis +2,1 % je Jahr vorsieht – weniger als die für 2027 genannte Tarifannahme von 3 %. Wenn
   die Fluktuationsannahme nicht trägt, fehlt der Ausgleich. Frage: Welche Tarif- und Fluktuationsannahme liegt 2028–2030 zugrunde?
3. **Medienzentrum 24322:** 6 Stellen im Stellenplan, Geld für etwa eine. Entweder ist der Stellenplan zu hoch oder der Ansatz zu
   niedrig (Planungsfehler-Kandidat, Schwerpunkt E-011).
4. **Musikschulen:** Ansatz 2026 lag 543 TEUR unter dem Ergebnis 2025 und steigt 2027 um 740 TEUR auf über das Niveau 2025; parallel
   werden 15,5 Honorarkräfte befristet übernommen, „vorbehaltlich Kreistagsbeschluss“. Frage: Liegt dieser Beschluss vor, und ist
   die Übernahme dauerhaft gemeint (dann gehörten die Stellen in den Stellenplan, § 5 KomHVO LSA laut S. 38)?
5. **Versorgungskasse:** Die Verlagerung von 2,7 Mio. zum Personalamt ist buchhalterisch neutral, verschlechtert aber die
   Vergleichbarkeit der Ämter mit den Vorjahren. Für die Entscheidungsspur (E-013) muss sie herausgerechnet werden.
6. **Vorbericht S. 38 ↔ Stellenplan S. 126:** Der Text nennt 4 Beamtenstellen, die „mittels KU-Vermerk“ in Tarifstellen umgewandelt
   werden. Im Teil A stehen 2027 nur KU-Vermerke für Hebungen (A14 → A15, A10 → A11), keiner für eine Umwandlung in Tarifstellen.
   Die Beamtenstellen sinken um 4, die Tarifstellen steigen um 4. Prüffrage, kein Fehlerbeleg.

## Offene Punkte / Abschnitt 2 (nach Freigabe der Vorjahres-PDFs, E-007/E-013)
- Plan-Ist je Amt: Ansatz 2024/2025 gegen Ergebnis (Muster Planungsfehler), wandernde Finanzplanung Personalaufwand.
- Befristete und Projektstellen: tatsächliche Fortschreibung Stellenplan 2025 → 2026 → 2027 je Zeile.
- KU/KW-Vermerke ohne Stichtag 2026 (13 Stellen, ältere Vermerke): Herkunft und Umsetzung.
