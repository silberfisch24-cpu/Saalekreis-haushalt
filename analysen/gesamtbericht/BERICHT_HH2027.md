# Haushalt 2027 von oben nach unten – Textbericht

> **Thread T8** · maschinell erzeugt mit `python3 -I analysen/gesamtbericht/erzeuge_bericht.py` aus `db/haushalt.sqlite` (SHA-256 4d4a9c3e8e60…). Planjahr 2027, Planstand **Vorlage** (BV 062/2026, Kreistag 09.12.2026). Vergleichsspalten des Plans: 2025 Ergebnis · 2026 Ansatz · 2027 Ansatz · 2028–2030 Finanzplanung. Keine Vorjahrespläne (E-007).
>
> **Belege:** „S.“ = PDF-Seite in `HH2027_T1` (Haushaltsplan Teil I). Beträge in TEUR, wenn nicht anders angegeben. Ergebnis = Zeile 25 des Teilergebnisplans (nach interner Leistungsverrechnung); negativ = Zuschussbedarf.
>
> **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[E]** = Einstufung T5 (begründete Annahme) · **[Muster]** = regelbasierter Hinweis nach E-011, kein Urteil · **[KI]** = KI-Einschätzung, nur in Abschnitt 6, nicht Teil der Datenbasis. Die politische Bewertung bleibt Christian vorbehalten.
>
> **Relevanz (E-011):** Veränderung ≥ 50 TEUR und ≥ 5 % oder ≥ 250 TEUR. Abstimmungen: alle grün (`out/pruefungen.txt`).

## Auf einen Blick

1. **Defizit in allen Planjahren.** Jahresergebnis 2025 +28,7 Mio. EUR (Ist), 2026 −38,1, **2027 −35,0**, 2030 −48,0 Mio. EUR (S. 120). Die Fehlbeträge 2028–2030 summieren sich auf −133,2 Mio. EUR [R].
2. **Die Rücklage reicht nach Plan nicht für 2027.** Die ordentliche Rücklage liegt voraussichtlich bei 19.666,1 TEUR zum 31.12.2026; nur mit einer erhofften Ergebnisverbesserung 2026 von ca. 10 Mio. EUR stünden ca. 30 Mio. EUR zur Verfügung (S. 92). Gegenüber dem Defizit 2027 von 35.019,9 TEUR fehlen damit 15.353,8 TEUR ohne bzw. rund 5.020 TEUR mit dieser Annahme [R]. Die Verwaltung schreibt selbst, der Ausgleich „wäre … zunächst nicht vollständig gesichert“ (S. 26).
3. **Liquidität kippt 2028.** Finanzmittelbestand am Jahresende 2027 31,7 Mio. EUR, 2028 −7,2, 2030 **−85,1 Mio. EUR** (S. 122). Der Höchstbetrag der Liquiditätskredite in der Satzung 2027 beträgt 20,0 Mio. EUR (S. 9).
4. **Teilhaushalte 2026→2027** [R]: Mehrbedarf vor allem in 07 Jugend (−4.126,4), 04 Schulen und Sport (−3.938,9), 02 Interner Service (−3.923,3); Verbesserung vor allem in 10 Zentrale Finanzleistungen (+13.687,7), 09 Räumliche Planung (+1.572,4) TEUR (Ergebnis Z. 25, Abschnitt 2).
5. **Kreisumlage:** 177,1 Mio. EUR (2025, Ist) → 109,9 (2026) → **123,7** (2027) bei unveränderten Hebesätzen (S. 765, S. 28); Finanzplanung 2028/2029 je 116,0, 2030 125,0 Mio. EUR. Die Schwankung geht auf den Leuna-Effekt zurück (S. 29; Vertiefung T7).
6. **Investitionen steigen deutlich:** Auszahlungen 22,2 (2026) → **33,4 Mio. EUR** (2027) → 43,3 (2028); Kreditaufnahme 2027 12,0 Mio. EUR, Tilgung 3,6 (S. 121).
7. **Musterprüfung** [Muster]: 73 regelbasierte Hinweise, u. a. 34 × Plan weit vom Ist, 12 × Spitze im Planjahr, 13 × schleichend, 2 × Vorzeichenwechsel, 2 × neu, 9 × weggefallen, 1 × Finanzplanung eingefroren (Abschnitt 3, `out/auffaelligkeiten.csv`).

## 1 Gesamthaushalt

### 1.1 Ergebnisplan (S. 120)

| Mio. EUR | 2025 Ist | 2026 | **2027** | 2030 | Δ 2026→2027 | Δ 2027→2030 |
|---|---:|---:|---:|---:|---:|---:|
| Z. 2 Zuwendungen und allgemeine Umlagen | 374,2 | 340,5 | 354,3 | 358,1 | +13,8 (+4,0 %) | +3,8 (+1,1 %) |
| Z. 5 privatrechtl. Entgelte, Kostenerstattungen | 75,2 | 77,0 | 77,8 | 81,1 | +0,8 (+1,0 %) | +3,2 (+4,1 %) |
| **Z. 9 Ordentliche Erträge** | 499,5 | 465,6 | **480,3** | 491,7 | +14,6 (+3,1 %) | +11,4 (+2,4 %) |
| Z. 10 Personalaufwendungen | 73,8 | 79,3 | 81,8 | 87,2 | +2,5 (+3,2 %) | +5,3 (+6,5 %) |
| Z. 12 Aufwendungen für Sach- und Dienstleistungen | 55,2 | 57,9 | 59,4 | 54,1 | +1,5 (+2,7 %) | −5,4 (−9,0 %) |
| Z. 13 Transferaufwendungen | 187,7 | 198,1 | 202,1 | 216,5 | +4,0 (+2,0 %) | +14,4 (+7,1 %) |
| Z. 14 sonstige ordentliche Aufwendungen | 135,2 | 151,0 | 153,0 | 155,5 | +2,0 (+1,3 %) | +2,6 (+1,7 %) |
| Z. 16 bilanzielle Abschreibungen | 15,4 | 16,7 | 18,0 | 23,9 | +1,2 (+7,2 %) | +6,0 (+33,3 %) |
| **Z. 17 Ordentliche Aufwendungen** | 470,8 | 503,8 | **515,3** | 539,6 | +11,5 (+2,3 %) | +24,3 (+4,7 %) |
| **Z. 22 Jahresergebnis** | 28,7 | −38,1 | **−35,0** | −48,0 | +3,1 (+8,1 %) | −13,0 (−37,0 %) |

**Strukturkennzahlen 2027** [R]: Personalaufwand 15,9 % der ordentlichen Aufwendungen (2025: 15,7 %, 2030: 16,2 %); Transferaufwand 39,2 %; Aufwandsdeckung durch Erträge 93,2 % (2030: 91,1 %); Kreisumlage 25,7 % der ordentlichen Erträge.

Aufwand wächst 2027→2030 um +24,3 Mio. EUR, Erträge um +11,4 Mio. EUR [R]. Größte Aufwandstreiber bis 2030: Transferaufwand +14,4, Abschreibungen +6,0, Personal +5,3 Mio. EUR (S. 120).

### 1.2 Was das Ergebnis 2026→2027 bewegt – nach Sachkonten über alle Produkte [R]

Ergebniswirkung (+ = entlastet den Haushalt, − = belastet). Summe über alle Produkte; Belege = Seiten der Teilergebnispläne.

| Sachkonto | Bezeichnung | Wirkung 2026→2027 | Wirkung 2027→2030 | Belege |
|---|---|---:|---:|---|
| 418200 | Kreisumlage | +13.767,3 | +1.345,3 | S. 765 |
| 533200 | Soziale Leistungen an natürliche Personen in Einrichtungen | −2.670,0 | −7.690,0 | S. 643, S. 647, S. 651 u. a. (6 S.) |
| 501200 | Dienstaufwendungen für tariflich Beschäftigte | −1.670,9 | −3.248,7 | S. 285, S. 288, S. 291 u. a. (134 S.) |
| 448106 | Kostenerstattung vom Land | +1.645,9 | −260,0 | S. 542, S. 575, S. 615 u. a. (5 S.) |
| 531602 | Zuschüsse für laufende Zwecke an sonstige öffentliche Sonder | −1.491,4 | +2.396,8 | S. 618 |
| 414114 | Zuweisungen vom Land - Investitionen im ÖPNV | +1.444,7 | −2.504,8 | S. 618 |
| 458200 | Erträge aus der Auflösung oder Herabsetzung von Rückstellung | −1.425,7 | 0,0 | S. 362, S. 374, S. 377 u. a. (37 S.) |
| 414104 | Zuweisungen vom Land - Investive Maßnahmen Kita | −1.417,0 | −1.000,0 | S. 629 |
| 533100 | Soziale Leistungen an natürliche Personen außerhalb von Einr | −1.370,0 | −915,0 | S. 545, S. 647, S. 650 u. a. (6 S.) |
| 522100 | Unterhaltung des sonstig. unbewegl. Vermögens | +1.345,0 | −1.663,0 | S. 743 |

### 1.3 Finanzplan, Investitionen, Liquidität (S. 121, Bestand S. 122)

| Mio. EUR | 2025 Ist | 2026 | **2027** | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|
| Z. 16 Saldo laufende Verwaltungstätigkeit | 57,9 | −33,9 | **−30,0** | −35,1 | −38,9 | −40,6 |
| Z. 19 Einzahlungen Investitionen | 19,5 | 17,5 | **19,5** | 26,5 | 14,3 | 6,8 |
| Z. 22 Auszahlungen Investitionen | 11,8 | 22,2 | **33,4** | 43,3 | 31,1 | 7,4 |
| Z. 23 Saldo Investitionstätigkeit | 7,7 | −4,7 | **−13,9** | −16,8 | −16,8 | −0,6 |
| Z. 25 Kreditaufnahme | 70,0 | 0,2 | **12,0** | 17,0 | 27,0 | 0,9 |
| Z. 26 Tilgung | 72,2 | 3,7 | **3,6** | 4,0 | 4,6 | 4,4 |
| Z. 28 Änderung Finanzmittelbestand | 63,5 | −42,0 | **−35,5** | −38,8 | −33,2 | −44,7 |
| Z. 30 Finanzmittelbestand Jahresende | 109,2 | 67,2 | **31,7** | −7,2 | −40,4 | −85,1 |

- **Stimmigkeit Vorbericht** [Muster]: Der Text auf S. 35 nennt für 2030 einen Finanzmittelbestand von „minus 85.098,6 TEUR“, die Tabelle derselben Seite und der Finanzplan (S. 122) −85.128,6 TEUR (Differenz −30,0 TEUR) [R].
- Liquiditätskredite sind ab dem Betrag von einem Fünftel der laufenden Einzahlungen genehmigungspflichtig (§ 110 Abs. 3 KVG LSA, `docs/06_RECHTSGRUNDLAGEN.md` A.7). 2030: ein Fünftel von 473,5 Mio. EUR = 94,7 Mio. EUR, Fehlbestand 85,1 Mio. EUR [R].
- Ist der Haushalt nicht ausgeglichen, verlangt § 100 Abs. 3 KVG LSA ein Haushaltskonsolidierungskonzept (06, A.4). Der Vorbericht: „Die mittelfristige Finanzplanung bis zum HHJ 2030 ist in den Erträgen und Aufwendungen nicht ausgeglichen.“ (S. 92); im Jahr 2027 keine allgemeine Deckungsreserve (S. 92).

## 2 Teilhaushalte

| TH | Bezeichnung | 2025 Ist | 2026 | **2027** | 2030 | Δ 2026→2027 | Δ 2027→2030 | Inv.-Saldo 2027 | Beleg |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 01 | Verwaltungssteuerung | −5.690,0 | −4.056,5 | **−3.825,6** | −4.019,5 | +230,9 (+5,7 %) | −193,9 | 0,0 | S. 282 |
| 02 | Interner Service, Finanzmanagement, Kommunala | −13.667,7 | −18.778,3 | **−22.701,6** | −23.681,3 | −3.923,3 (−20,9 %) | −979,7 | −1.000,0 | S. 304 |
| 03 | Sicherheit und Ordnung, Verkehrsangelegenheit | −4.815,3 | −5.025,1 | **−5.090,0** | −5.631,7 | −64,9 (−1,3 %) | −541,7 | −866,0 | S. 350 |
| 04 | Schulen und Sport | −38.582,6 | −42.899,0 | **−46.837,9** | −40.572,7 | −3.938,9 (−9,2 %) | +6.265,2 | −7.625,3 | S. 370 |
| 05 | Kultur | −7.497,4 | −8.045,6 | **−8.332,8** | −9.958,7 | −287,2 (−3,6 %) | −1.625,9 | −743,5 | S. 495 |
| 06 | Soziales | −41.626,6 | −47.974,8 | **−47.633,8** | −49.855,5 | +341,0 (+0,7 %) | −2.221,7 | 0,0 | S. 536 |
| 07 | Jugend | −62.156,5 | −69.865,1 | **−73.991,5** | −84.997,6 | −4.126,4 (−5,9 %) | −11.006,1 | 0,0 | S. 623 |
| 08 | Gesundheit, Veterinär- und Lebensmittelüberwa | −6.233,9 | −6.772,5 | **−7.171,4** | −7.655,8 | −398,9 (−5,9 %) | −484,4 | −1,1 | S. 678 |
| 09 | Räumliche Planung, Bauen und Umwelt | −24.419,5 | −22.760,5 | **−21.188,1** | −23.441,5 | +1.572,4 (+6,9 %) | −2.253,4 | −7.853,9 | S. 709 |
| 10 | Zentrale Finanzleistungen | 233.386,5 | 188.065,1 | **201.752,8** | 201.839,6 | +13.687,7 (+7,3 %) | +86,8 | 4.176,1 | S. 762 |

Summe der Teilhaushalte = Jahresergebnis des Gesamtergebnisplans in allen Spalten [R, `out/pruefungen.txt`]. Δ-Vorzeichen: + = Verbesserung für den Kreishaushalt. Inv.-Saldo = Saldo Investitionstätigkeit des Teilfinanzplans.

**Lesehilfe Ämter:** Amtssumme = Summe der Ergebnisse (Z. 25) der zugeordneten Produkte, also mit Personal, Abschreibungen und interner Leistungsverrechnung [R]. Die zitierten Sätze des Vorberichts beziehen sich auf das Berechtigungsbudget ohne Querbudgets und weichen deshalb in der Höhe ab. Je Teilhaushalt folgen die Produkte mit relevanter Veränderung und die größten regelbasierten Auffälligkeiten.

### 2.1 Teilhaushalt 01 – Verwaltungssteuerung

Der Zuschussbedarf sinkt von 4.056,5 (2026) auf **3.825,6 TEUR** (2027), +230,9 TEUR bzw. +5,7 % für den Haushalt; Ist 2025: −5.690,0, Finanzplanung 2030: −4.019,5 TEUR (S. 282).

- **Planzeilen mit relevanter Veränderung:** Z. 10 Personalaufwendungen 3.564,8 → 3.294,1 (−7,6 %, Wirkung +270,7) (S. 282).
- **Finanzplanung:** −3.825,6 → −3.865,9 → −3.949,2 → −4.019,5 TEUR (2027–2030).

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 01-1 Stabsstelle Landrat / Beteiligungen | 4 | −2.705,9 | **−2.529,5** | +176,4 | −2.625,6 | „Der Zuschuss im Budget 01-1 erhöht sich zum Vorjahr um 18,9 TEUR“ (S. 44) |
| 01-2 Personalrat, Gleichstellungs- u. Seniorenbeauftr | 2 | −1.350,6 | **−1.296,1** | +54,5 | −1.393,9 | „Der Überschuss im Budget 01-2 verringert sich zum Vorjahr um 8,1 TEUR“ (S. 45) |

**Produkte mit relevanter Veränderung 2026→2027** (2 von 6; größte 2):

- 11111 Verwaltungssteuerung, Kreistag: −1.962,5 → **−1.815,0** TEUR (+147,5, +7,5 %); 2030: −1.902,6 (S. 286) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)
- 11122 Rechnungsprüfung: −1.026,9 → **−935,7** TEUR (+91,2, +8,9 %); 2030: −1.010,3 (S. 296) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)

**Auffälligkeiten** [Muster] (1 Hinweise zu 1 Produkten/Konten, größte 1; alle in `out/auffaelligkeiten.csv`):

- *Plan weit vom Ist*: 57311 Wirtschaftliche Unternehmen: Ist 2025 −1.924,9, Ansätze 2026/2027 −85,9/−55,6 TEUR – beide Ansätze planen günstiger als das letzte Ist (2027: +1.869,3 TEUR) (S. 301)

### 2.2 Teilhaushalt 02 – Interner Service, Finanzmanagement, Kommunalaufsicht, Ordnungsangelegenheiten

Der Zuschussbedarf steigt von 18.778,3 (2026) auf **22.701,6 TEUR** (2027), −3.923,3 TEUR bzw. −20,9 % für den Haushalt; Ist 2025: −13.667,7, Finanzplanung 2030: −23.681,3 TEUR (S. 304).

- **Planzeilen mit relevanter Veränderung:** Z. 10 Personalaufwendungen 12.731,6 → 16.213,9 (+27,4 %, Wirkung −3.482,3); Z. 12 Aufwendungen für Sach- und Dienstleistungen 5.577,2 → 6.325,6 (+13,4 %, Wirkung −748,4); Z. 14 sonstige ordentliche Aufwendungen 1.781,6 → 1.329,1 (−25,4 %, Wirkung +452,5) (S. 304).
- **Finanzplanung:** −22.701,6 → −22.632,1 → −23.422,1 → −23.681,3 TEUR (2027–2030).

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 02-1 Personalamt | 1 | −4.022,6 | **−7.020,5** | −2.997,9 | −7.284,5 | „Der Zuschuss im Budget 02-1 erhöht sich zum Vorjahr um 30,8 TEUR“ (S. 45) |
| 02-2 Rechtsamt, öffentliche Ordnung | 7 | −3.453,1 | **−2.913,9** | +539,2 | −3.065,2 | – |
| 02-3 Amt für Finanzwesen | 1 | −1.854,9 | **−1.430,7** | +424,2 | −1.558,4 | „Der Überschuss im Budget 02-3 erhöht sich zum Vorjahr um 37,5 TEUR“ (S. 46) |
| 02-4 Amt für IT und Kommunikation | 1 | −7.823,2 | **−9.354,1** | −1.530,9 | −9.981,0 | „Der Zuschuss im Budget 02-4 erhöht sich zum Vorjahr um 142,2 TEUR“ (S. 46) |
| 02-5 Stabsstelle Organisation, Controlling, Vergabest | 5 | −1.624,5 | **−1.982,4** | −357,9 | −1.792,2 | „Der Zuschuss im Budget 02-5 erhöht sich zum Vorjahr um 263,7 TEUR“ (S. 47) |

**Produkte mit relevanter Veränderung 2026→2027** (8 von 15; größte 5):

- 11141 Personalmanagement: −4.022,6 → **−7.020,5** TEUR (−2.997,9, −74,5 %); 2030: −7.284,5 (S. 316) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)
- 11161 Informationsverarbeitung: −7.823,2 → **−9.354,1** TEUR (−1.530,9, −19,6 %); 2030: −9.981,0 (S. 325) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)
- 12121 Wahlen: −580,0 → **−83,0** TEUR (+497,0, +85,7 %); 2030: −88,7 (S. 335) · [E] Pflicht, kein Spielraum
- 11121 Finanzmanagement: −1.854,9 → **−1.430,7** TEUR (+424,2, +22,9 %); 2030: −1.558,4 (S. 310) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)
- 11162 Stabsstelle Organisation: −882,6 → **−1.150,7** TEUR (−268,1, −30,4 %); 2030: −901,5 (S. 328) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)

**Auffälligkeiten** [Muster] (6 Hinweise zu 4 Produkten/Konten, größte 4; alle in `out/auffaelligkeiten.csv`):

- *schleichend*: 11161 Informationsverarbeitung: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 4.580,6 auf 9.981,0 TEUR (+117,9 %) (S. 325); außerdem: Plan weit vom Ist
- *Plan weit vom Ist*: 11141 Personalmanagement: Ist 2025 −3.176,1, Ansätze 2026/2027 −4.022,6/−7.020,5 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −3.844,4 TEUR) (S. 316)
- *Plan weit vom Ist*: 11162 Stabsstelle Organisation: Ist 2025 −715,8, Ansätze 2026/2027 −882,6/−1.150,7 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −434,9 TEUR) (S. 328); außerdem: Spitze im Planjahr
- *weggefallen*: 12121.545200 Erstattungen an Gemeinden/ Gemeindeverbände (Aufwand): 405,0 TEUR in 2026, 2027 kein Ansatz (S. 334)

Vertiefung: Personal/Querbudget 99-1: [`analysen/personal/BERICHT.md`](../personal/BERICHT.md) (T4)

### 2.3 Teilhaushalt 03 – Sicherheit und Ordnung, Verkehrsangelegenheiten

Der Zuschussbedarf steigt von 5.025,1 (2026) auf **5.090,0 TEUR** (2027), −64,9 TEUR bzw. −1,3 % für den Haushalt; Ist 2025: −4.815,3, Finanzplanung 2030: −5.631,7 TEUR (S. 350).

- **Planzeilen mit relevanter Veränderung:** Z. 14 sonstige ordentliche Aufwendungen 1.286,0 → 1.917,6 (+49,1 %, Wirkung −631,6); Z. 5 privatrechtliche Leistungsentgelte, Kostenerstattungen und Kostenumlagen 2.079,6 → 2.465,4 (+18,6 %, Wirkung +385,8); Z. 6 sonstige ordentliche Erträge 140,3 → 337,2 (+140,3 %, Wirkung +196,9) (S. 350).
- **Finanzplanung:** −5.090,0 → −5.152,2 → −5.422,0 → −5.631,7 TEUR (2027–2030).
- **Umschichtung** [Muster, R]: Die Produkte bewegen sich brutto um 495,7 TEUR (Verbesserungen +215,4, Verschlechterungen −280,3), netto nur −64,9 TEUR.

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 03-1 Amt für Brand- und Katastrophenschutz | 3 | −3.839,9 | **−4.080,8** | −240,9 | −4.463,0 | „Das Budget 03-1 hat zum Vorjahr einen Mehrbedarf von 170,4 TEUR“ (S. 47) |
| 03-2 Straßenverkehrsamt | 2 | −1.185,2 | **−1.009,2** | +176,0 | −1.168,7 | „Der Überschuss im Budget 03-2 verringert sich zum Vorjahr um 7,0 TEUR“ (S. 50) |

**Produkte mit relevanter Veränderung 2026→2027** (3 von 5; größte 3):

- 12261 Fahrerlaubnisse, Kfz-Angelegenheiten: −684,9 → **−484,5** TEUR (+200,4, +29,3 %); 2030: −634,5 (S. 357) · [E] Pflicht, kein Spielraum
- 12621 Brandschutz: −2.972,2 → **−3.134,0** TEUR (−161,8, −5,4 %); 2030: −3.359,2 (S. 360) · [E] Pflicht im Ob, Umfang gestaltbar
- 12811 Katastrophenschutz: −852,7 → **−946,8** TEUR (−94,1, −11,0 %); 2030: −1.103,8 (S. 366) · [E] Pflicht, kein Spielraum

**Auffälligkeiten** [Muster] (3 Hinweise zu 2 Produkten/Konten, größte 2; alle in `out/auffaelligkeiten.csv`):

- *schleichend*: 12811 Katastrophenschutz: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 613,3 auf 1.103,8 TEUR (+80,0 %) (S. 366); außerdem: Plan weit vom Ist
- *Plan weit vom Ist*: 12261 Fahrerlaubnisse, Kfz-Angelegenheiten: Ist 2025 −799,2, Ansätze 2026/2027 −684,9/−484,5 TEUR – beide Ansätze planen günstiger als das letzte Ist (2027: +314,7 TEUR) (S. 357)

### 2.4 Teilhaushalt 04 – Schulen und Sport

Der Zuschussbedarf steigt von 42.899,0 (2026) auf **46.837,9 TEUR** (2027), −3.938,9 TEUR bzw. −9,2 % für den Haushalt; Ist 2025: −38.582,6, Finanzplanung 2030: −40.572,7 TEUR (S. 370).

- **Planzeilen mit relevanter Veränderung:** Z. 12 Aufwendungen für Sach- und Dienstleistungen 17.077,0 → 19.435,9 (+13,8 %, Wirkung −2.358,9); Z. 10 Personalaufwendungen 8.839,7 → 7.347,6 (−16,9 %, Wirkung +1.492,1); Z. 14 sonstige ordentliche Aufwendungen 15.438,5 → 16.735,4 (+8,4 %, Wirkung −1.296,9) (S. 370).
- **Finanzplanung:** −46.837,9 → −41.658,9 → −40.170,0 → −40.572,7 TEUR (2027–2030); Sprung 2027→2028 +5.179,0 TEUR.
- **Umschichtung** [Muster, R]: Die Produkte bewegen sich brutto um 15.676,7 TEUR (Verbesserungen +5.868,9, Verschlechterungen −9.807,8), netto nur −3.938,9 TEUR.

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 04-1 Amt für Bildung und Ausbildungsförderung ¹ | 38 | −42.899,0 | **−46.837,9** | −3.938,9 | −40.572,7 | – |
| 04-2 Amt für Bildung und Ausbildungsförderung - Bau ¹ | 34 | −26.878,4 | **−31.808,1** | −4.929,7 | −25.532,0 | – |

¹ Produkte sind mehreren Ämtern zugeordnet (z. B. Schulen: Bildung und Bildung – Bau); Amtssummen nicht addieren.

**Produkte mit relevanter Veränderung 2026→2027** (24 von 38; größte 5):

- 24321 Zentrale schulbezogene Leistungen: −3.530,7 → **−7.580,8** TEUR (−4.050,1, −114,7 %); 2030: −6.623,5 (S. 461) · [E] Pflicht im Ob, Umfang gestaltbar
- 22118 GB Schule Merseburg/ Mücheln: −908,1 → **−2.850,1** TEUR (−1.942,0, −213,9 %); 2030: −1.249,5 (S. 449) · [E] Pflicht im Ob, Umfang gestaltbar
- 24322 Medienzentrum: −2.073,4 → **−171,2** TEUR (+1.902,2, +91,7 %); 2030: −141,5 (S. 464) · [E] Pflicht im Ob, Umfang gestaltbar
- 21714 Burg-Gymnasium Wettin: −1.019,9 → **−2.022,9** TEUR (−1.003,0, −98,3 %); 2030: −1.652,3 (S. 421) · [E] Pflicht im Ob, Umfang gestaltbar
- 24111 Schülerbeförderung: −13.227,3 → **−14.180,9** TEUR (−953,6, −7,2 %); 2030: −14.227,0 (S. 455) · [E] Pflicht im Ob, Umfang gestaltbar

**Auffälligkeiten** [Muster] (25 Hinweise zu 20 Produkten/Konten, größte 4; alle in `out/auffaelligkeiten.csv`):

- *Plan weit vom Ist*: 24321 Zentrale schulbezogene Leistungen: Ist 2025 −2.644,8, Ansätze 2026/2027 −3.530,7/−7.580,8 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −4.936,0 TEUR) (S. 461); außerdem: Spitze im Planjahr
- *schleichend*: 24111 Schülerbeförderung: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 10.627,5 auf 14.227,0 TEUR (+33,9 %) (S. 455); außerdem: Plan weit vom Ist
- *Plan weit vom Ist*: 22118 GB Schule Merseburg/ Mücheln: Ist 2025 −756,0, Ansätze 2026/2027 −908,1/−2.850,1 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −2.094,1 TEUR) (S. 449); außerdem: Spitze im Planjahr
- *Plan weit vom Ist*: 21612 Sekundarschule "Adolf Holst" - offene Ganztagsschule: Ist 2025 −732,8, Ansätze 2026/2027 −1.394,9/−1.690,8 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −958,0 TEUR) (S. 378); außerdem: Spitze im Planjahr

Vertiefung: Einstufung Schulträgerschaft: [`analysen/aufgabenart/BERICHT.md`](../aufgabenart/BERICHT.md) (T5)

### 2.5 Teilhaushalt 05 – Kultur

Der Zuschussbedarf steigt von 8.045,6 (2026) auf **8.332,8 TEUR** (2027), −287,2 TEUR bzw. −3,6 % für den Haushalt; Ist 2025: −7.497,4, Finanzplanung 2030: −9.958,7 TEUR (S. 495).

- **Planzeilen mit relevanter Veränderung:** Z. 10 Personalaufwendungen 5.110,1 → 6.007,8 (+17,6 %, Wirkung −897,7); Z. 12 Aufwendungen für Sach- und Dienstleistungen 2.147,9 → 1.848,3 (−13,9 %, Wirkung +299,6); Z. 13 Transferaufwendungen 1.123,5 → 1.004,2 (−10,6 %, Wirkung +119,3) (S. 495).
- **Finanzplanung:** −8.332,8 → −8.554,2 → −8.506,5 → −9.958,7 TEUR (2027–2030).
- **Umschichtung** [Muster, R]: Die Produkte bewegen sich brutto um 1.203,8 TEUR (Verbesserungen +458,3, Verschlechterungen −745,5), netto nur −287,2 TEUR.

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 05-1 Stabsstelle Wirtschaftsförderung und Tourismus | 3 | −1.393,7 | **−1.447,0** | −53,3 | −1.426,0 | „Der Zuschuss im Budget 05-1 verringert sich zum Vorjahr um 82,2 TEUR“ (S. 55) |
| 05-2 Amt für Kultur und Sport | 8 | −6.651,9 | **−6.885,8** | −233,9 | −8.532,7 | „Der Zuschuss im Budget 05-2 verringert sich zum Vorjahr um 223,3 TEUR“ (S. 57) |

**Produkte mit relevanter Veränderung 2026→2027** (7 von 11; größte 5):

- 26311 Kreismusikschule "J. J. Quantz" Merseburg: −837,6 → **−1.155,8** TEUR (−318,2, −38,0 %); 2030: −1.261,0 (S. 511) · [E] freiwillig
- 25212 Burg Querfurt: −2.011,4 → **−1.723,1** TEUR (+288,3, +14,3 %); 2030: −2.905,6 (S. 504) · [E] freiwillig
- 26312 Kreismusikschule "J. J. Quantz" Außenstelle Querfurt: −591,0 → **−782,1** TEUR (−191,1, −32,3 %); 2030: −851,4 (S. 515) · [E] freiwillig
- 26313 Kreismusikschule "Carl Loewe" Halle: −661,2 → **−771,3** TEUR (−110,1, −16,7 %); 2030: −836,4 (S. 518) · [E] freiwillig
- 25211 Kulturhistorisches Museum Schloss Merseburg: −1.083,1 → **−1.001,1** TEUR (+82,0, +7,6 %); 2030: −1.084,4 (S. 500) · [E] freiwillig

**Auffälligkeiten** [Muster] (1 Hinweise zu 1 Produkten/Konten, größte 1; alle in `out/auffaelligkeiten.csv`):

- *Plan weit vom Ist*: 57511 Tourismus: Ist 2025 −244,7, Ansätze 2026/2027 −654,6/−591,6 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −346,9 TEUR) (S. 531)

Vertiefung: Freiwillige Leistungen: [`analysen/aufgabenart/BERICHT.md`](../aufgabenart/BERICHT.md) (T5)

### 2.6 Teilhaushalt 06 – Soziales

Der Zuschussbedarf sinkt von 47.974,8 (2026) auf **47.633,8 TEUR** (2027), +341,0 TEUR bzw. +0,7 % für den Haushalt; Ist 2025: −41.626,6, Finanzplanung 2030: −49.855,5 TEUR (S. 536).

- **Planzeilen mit relevanter Veränderung:** Z. 2 Zuwendungen und allgemeine Umlagen 110.482,5 → 112.770,4 (+2,1 %, Wirkung +2.287,9); Z. 13 Transferaufwendungen 76.685,4 → 78.649,2 (+2,6 %, Wirkung −1.963,8); Z. 14 sonstige ordentliche Aufwendungen 117.655,1 → 118.526,0 (+0,7 %, Wirkung −870,9) (S. 536).
- **Finanzplanung:** −47.633,8 → −48.687,1 → −49.442,3 → −49.855,5 TEUR (2027–2030); Sprung 2027→2028 −1.053,3 TEUR.
- **Umschichtung** [Muster, R]: Die Produkte bewegen sich brutto um 8.459,2 TEUR (Verbesserungen +4.400,1, Verschlechterungen −4.059,1), netto nur +341,0 TEUR.

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 06-1 Sozialamt | 12 | −13.695,8 | **−12.877,8** | +818,0 | −13.565,6 | „Der Zuschuss im Budget 06-1 verringert sich zum Vorjahr um 692,7 TEUR“ (S. 58) |
| 06-2 Ausländeramt | 11 | −3.581,6 | **−3.205,6** | +376,0 | −3.644,3 | „Der Zuschuss im Budget 06-2 verringert sich um 328,6 TEUR“ (S. 63) |
| 06-3 Stabsstelle Soziale Steuerung, ÖPNV | 2 | −14.524,9 | **−15.359,2** | −834,3 | −16.268,9 | „Der Zuschuss im Budget 06-3 erhöht sich zum Vorjahr um 801,5 TEUR“ (S. 65) |
| 06-4 SGB II | 6 | −16.172,5 | **−16.191,2** | −18,7 | −16.376,7 | „Der Zuschuss im Budget 06-4 erhöht sich zum Vorjahr um 230,2 TEUR“ (S. 71) |

**Produkte mit relevanter Veränderung 2026→2027** (11 von 29; größte 5):

- 31331 Leistungen bei Krankheit, Schwangerschaft und Geburt nach § 4: −167,8 → **−2.863,0** TEUR (−2.695,2, −1.606,2 %); 2030: −2.875,4 (S. 586) · [E] Pflicht, kein Spielraum
- 31311 Leistungen in besonderen Fällen nach § 2 AsylbLG: −258,4 → **1.460,3** TEUR (+1.718,7, +665,1 %); 2030: 1.443,3 (S. 577) · [E] Pflicht, kein Spielraum
- 31321 Grundleistungen nach § 3 AsylbLG: −683,4 → **829,3** TEUR (+1.512,7, +221,3 %); 2030: 802,1 (S. 581) · [E] Pflicht, kein Spielraum
- 54711 ÖPNV: −13.926,8 → **−14.757,4** TEUR (−830,6, −6,0 %); 2030: −15.835,9 (S. 619) · [E] Pflicht im Ob, Umfang gestaltbar
- 31141 Hilfe zur Gesundheit (5. Kap. SGB XII): −2.473,0 → **−1.865,9** TEUR (+607,1, +24,5 %); 2030: −1.869,2 (S. 552) · [E] Pflicht, kein Spielraum

**Auffälligkeiten** [Muster] (11 Hinweise zu 9 Produkten/Konten, größte 4; alle in `out/auffaelligkeiten.csv`):

- *schleichend*: 54711 ÖPNV: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 12.309,0 auf 15.835,9 TEUR (+28,7 %) (S. 619); außerdem: Plan weit vom Ist
- *Vorzeichenwechsel*: 31311 Leistungen in besonderen Fällen nach § 2 AsylbLG: Ergebnis wechselt von −258,4 (2026) zu 1.460,3 TEUR (2027) (S. 577)
- *Vorzeichenwechsel*: 31321 Grundleistungen nach § 3 AsylbLG: Ergebnis wechselt von −683,4 (2026) zu 829,3 TEUR (2027) (S. 581)
- *weggefallen*: 31331.448100 Kostenerstattung vom Land (Ertrag): 1.042,0 TEUR in 2026, 2027 kein Ansatz (S. 585)

Vertiefung: Freiwillige Leistungen/Zuschüsse: [`analysen/aufgabenart/BERICHT.md`](../aufgabenart/BERICHT.md) (T5)

### 2.7 Teilhaushalt 07 – Jugend

Der Zuschussbedarf steigt von 69.865,1 (2026) auf **73.991,5 TEUR** (2027), −4.126,4 TEUR bzw. −5,9 % für den Haushalt; Ist 2025: −62.156,5, Finanzplanung 2030: −84.997,6 TEUR (S. 623).

- **Planzeilen mit relevanter Veränderung:** Z. 13 Transferaufwendungen 119.190,3 → 121.308,1 (+1,8 %, Wirkung −2.117,8); Z. 2 Zuwendungen und allgemeine Umlagen 47.697,1 → 45.965,3 (−3,6 %, Wirkung −1.731,8); Z. 10 Personalaufwendungen 10.876,7 → 11.193,6 (+2,9 %, Wirkung −316,9) (S. 623).
- **Finanzplanung:** −73.991,5 → −76.996,3 → −80.769,8 → −84.997,6 TEUR (2027–2030); Sprung 2027→2028 −3.004,8 TEUR.

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 07 Jugendamt | 16 | −69.803,6 | **−73.929,0** | −4.125,4 | −84.931,0 | „Der Zuschuss im Budget 07 erhöht sich zum Vorjahr um 3.893,0 TEUR“ (S. 74) |

**Produkte mit relevanter Veränderung 2026→2027** (7 von 17; größte 5):

- 36331 Hilfen zur Erziehung: −32.119,3 → **−34.646,1** TEUR (−2.526,8, −7,9 %); 2030: −43.383,6 (S. 648) · [E] Pflicht, kein Spielraum
- 36343 Eingliederungshilfe für seelisch behinderte Kinder und: −7.489,8 → **−8.487,1** TEUR (−997,3, −13,3 %); 2030: −8.544,4 (S. 660) · [E] Pflicht, kein Spielraum
- 36111 Förderung von Kindern in Tageseinrichtungen/Tagespflege §§: −17.505,2 → **−17.836,5** TEUR (−331,3, −1,9 %); 2030: −19.448,3 (S. 631) · [E] Pflicht, kein Spielraum
- 36341 Hilfen für junge Volljährige, Inobhutnahme: −2.133,8 → **−2.303,2** TEUR (−169,4, −7,9 %); 2030: −2.418,7 (S. 654) · [E] Pflicht, kein Spielraum
- 36342 Vorläufige Maßnahmen zum Schutz von Kindern und Jugendlichen,: −1.073,9 → **−1.238,9** TEUR (−165,0, −15,4 %); 2030: −1.260,2 (S. 657) · [E] Pflicht, kein Spielraum

**Auffälligkeiten** [Muster] (15 Hinweise zu 9 Produkten/Konten, größte 4; alle in `out/auffaelligkeiten.csv`):

- *schleichend*: 36331 Hilfen zur Erziehung: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 27.415,7 auf 43.383,6 TEUR (+58,2 %) (S. 648); außerdem: Plan weit vom Ist
- *schleichend*: 36111 Förderung von Kindern in Tageseinrichtungen/Tagespflege §§: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 16.434,1 auf 19.448,3 TEUR (+18,3 %) (S. 631); außerdem: Plan weit vom Ist
- *schleichend*: 36343 Eingliederungshilfe für seelisch behinderte Kinder und: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 6.491,8 auf 8.544,4 TEUR (+31,6 %) (S. 660); außerdem: Plan weit vom Ist
- *schleichend*: 36341 Hilfen für junge Volljährige, Inobhutnahme: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 1.677,9 auf 2.418,7 TEUR (+44,2 %) (S. 654); außerdem: Plan weit vom Ist

Vertiefung: Jugendhilfe im Detail: [`analysen/jugendhilfe/BERICHT.md`](../jugendhilfe/BERICHT.md) (T3)

### 2.8 Teilhaushalt 08 – Gesundheit, Veterinär- und Lebensmittelüberwachung

Der Zuschussbedarf steigt von 6.772,5 (2026) auf **7.171,4 TEUR** (2027), −398,9 TEUR bzw. −5,9 % für den Haushalt; Ist 2025: −6.233,9, Finanzplanung 2030: −7.655,8 TEUR (S. 678).

- **Planzeilen mit relevanter Veränderung:** Z. 2 Zuwendungen und allgemeine Umlagen 1.404,2 → 403,4 (−71,3 %, Wirkung −1.000,8); Z. 10 Personalaufwendungen 7.108,5 → 6.700,3 (−5,7 %, Wirkung +408,2); Z. 12 Aufwendungen für Sach- und Dienstleistungen 470,9 → 308,0 (−34,6 %, Wirkung +162,9) (S. 678).
- **Finanzplanung:** −7.171,4 → −7.323,4 → −7.507,5 → −7.655,8 TEUR (2027–2030).

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 08-1 Veterinär-u.Lebensmittelüberwachungsamt | 3 | −2.552,2 | **−2.692,3** | −140,1 | −2.865,9 | „Der Zuschuss im Budget 08-1 verringert sich gegenüber dem Vorjahr um 33,3 TEUR“ (S. 86) |
| 08-2 Gesundheitsamt | 3 | −4.220,3 | **−4.479,1** | −258,8 | −4.789,9 | „Der Zuschuss im Budget 08-2 erhöht sich zum Vorjahr um 61,2 TEUR“ (S. 86) |

**Produkte mit relevanter Veränderung 2026→2027** (2 von 7; größte 2):

- 41441 Gesundheitsschutz: −834,3 → **−1.172,2** TEUR (−337,9, −40,5 %); 2030: −1.253,7 (S. 703) · [E] Pflicht, kein Spielraum
- 12231 Lebensmittelüberwachung: −1.287,1 → **−1.409,7** TEUR (−122,6, −9,5 %); 2030: −1.506,0 (S. 682) · [E] Pflicht, kein Spielraum

**Auffälligkeiten** [Muster] (2 Hinweise zu 2 Produkten/Konten, größte 2; alle in `out/auffaelligkeiten.csv`):

- *Plan weit vom Ist*: 41431 Gesundheitshilfe: Ist 2025 −1.908,2, Ansätze 2026/2027 −2.304,9/−2.241,2 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −333,0 TEUR) (S. 699)
- *weggefallen*: 41441.414105 Zuweisungen vom Land - Personal (Ertrag): 272,0 TEUR in 2026, 2027 kein Ansatz (S. 702)

### 2.9 Teilhaushalt 09 – Räumliche Planung, Bauen und Umwelt

Der Zuschussbedarf sinkt von 22.760,5 (2026) auf **21.188,1 TEUR** (2027), +1.572,4 TEUR bzw. +6,9 % für den Haushalt; Ist 2025: −24.419,5, Finanzplanung 2030: −23.441,5 TEUR (S. 709).

- **Planzeilen mit relevanter Veränderung:** Z. 12 Aufwendungen für Sach- und Dienstleistungen 30.560,8 → 29.349,8 (−4,0 %, Wirkung +1.211,0); Z. 4 öffentlich-rechtliche Leistungsentgelte 19.508,2 → 20.708,5 (+6,2 %, Wirkung +1.200,3); Z. 16 bilanzielle Abschreibungen 4.213,0 → 4.770,6 (+13,2 %, Wirkung −557,6) (S. 709).
- **Finanzplanung:** −21.188,1 → −22.456,4 → −21.956,4 → −23.441,5 TEUR (2027–2030); Sprung 2027→2028 −1.268,3 TEUR.

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 09-1 Amt für Bauordnung und Denkmalschutz | 5 | −65,0 | **175,8** | +240,8 | −1,3 | „Der Überschuss im Budget 09-1 erhöht sich zum Vorjahr um 216,6 TEUR“ (S. 88) |
| 09-2 Bauamt | 5 | −18.791,5 | **−17.380,3** | +1.411,2 | −19.124,3 | „Der Zuschuss im Budget 09-2 verringert sich zum Vorjahr um 236,2 TEUR“ (S. 88) |
| 09-3 Umweltamt | 7 | −3.904,0 | **−3.983,6** | −79,6 | −4.315,9 | „Der Überschuss im Budget 09-3 erhöht sich zum Vorjahr um 109,2 TEUR“ (S. 89) |

**Produkte mit relevanter Veränderung 2026→2027** (8 von 17; größte 5):

- 54211 Bau und Unterhaltung der Kreisstraßen: −9.245,6 → **−7.555,9** TEUR (+1.689,7, +18,3 %); 2030: −9.422,6 (S. 744) · [E] Pflicht im Ob, Umfang gestaltbar
- 11171 Immobilienmanagement: −6.879,3 → **−7.132,2** TEUR (−252,9, −3,7 %); 2030: −6.853,2 (S. 717) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)
- 52111 Aufgaben der Bauordnung und Bauaufsicht: 924,7 → **1.134,4** TEUR (+209,7, +22,7 %); 2030: 1.010,2 (S. 729) · [E] Pflicht, kein Spielraum
- 11131 Zentrale Dienste: −910,9 → **−1.023,0** TEUR (−112,1, −12,3 %); 2030: −1.067,5 (S. 713) · [E] Pflicht im Ob, Umfang gestaltbar (interner Dienst)
- 51111 Räumliche Planung: −405,5 → **−311,0** TEUR (+94,5, +23,3 %); 2030: −323,1 (S. 726) · [E] Pflicht, kein Spielraum

**Auffälligkeiten** [Muster] (7 Hinweise zu 5 Produkten/Konten, größte 4; alle in `out/auffaelligkeiten.csv`):

- *Plan weit vom Ist*: 54211 Bau und Unterhaltung der Kreisstraßen: Ist 2025 −13.236,5, Ansätze 2026/2027 −9.245,6/−7.555,9 TEUR – beide Ansätze planen günstiger als das letzte Ist (2027: +5.680,6 TEUR) (S. 744); außerdem: Spitze im Planjahr
- *Plan weit vom Ist*: 11171 Immobilienmanagement: Ist 2025 −5.192,7, Ansätze 2026/2027 −6.879,3/−7.132,2 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −1.939,5 TEUR) (S. 717)
- *schleichend*: 55411 Naturschutz und Landschaftspflege: Zuschussbedarf steigt in jedem Jahr 2025–2030, von 717,2 auf 1.101,0 TEUR (+53,5 %) (S. 750); außerdem: Plan weit vom Ist
- *Plan weit vom Ist*: 52111 Aufgaben der Bauordnung und Bauaufsicht: Ist 2025 751,4, Ansätze 2026/2027 924,7/1.134,4 TEUR – beide Ansätze planen günstiger als das letzte Ist (2027: +383,0 TEUR) (S. 729)

### 2.10 Teilhaushalt 10 – Zentrale Finanzleistungen

Der Überschuss steigt von 188.065,1 (2026) auf **201.752,8 TEUR** (2027), +13.687,7 TEUR bzw. +7,3 % für den Haushalt; Ist 2025: 233.386,5, Finanzplanung 2030: 201.839,6 TEUR (S. 762).

- **Planzeilen mit relevanter Veränderung:** Z. 2 Zuwendungen und allgemeine Umlagen 179.764,7 → 193.902,2 (+7,9 %, Wirkung +14.137,5); Z. 10 Personalaufwendungen −1.000,0 → −500,0 (+50,0 %, Wirkung −500,0); Z. 15 Zinsen und sonstige Finanzaufwendungen 720,0 → 912,6 (+26,8 %, Wirkung −192,6) (S. 762).
- **Finanzplanung:** 201.752,8 → 196.816,4 → 196.458,0 → 201.839,6 TEUR (2027–2030); Sprung 2027→2028 −4.936,4 TEUR.

| Amt (Berechtigungsbudget) | Produkte | 2026 | **2027** | Δ | 2030 | Aussage Vorbericht |
|---|---:|---:|---:|---:|---:|---|
| 10 zentrale Finanzleistungen | 2 | 188.065,1 | **201.752,8** | +13.687,7 | 201.839,6 | „Der Überschuss im Budget 10 erhöht sich zum Vorjahr um 14.020,7 TEUR“ (S. 91) |

**Produkte mit relevanter Veränderung 2026→2027** (2 von 2; größte 2):

- 61111 Steuern, allgemeine Zuweisungen, allgemeine Umlagen: 186.422,9 → **200.790,9** TEUR (+14.368,0, +7,7 %); 2030: 204.127,7 (S. 765) · [E] Deckungsmittel (keine Aufgabe)
- 61211 Sonstige allgemeine Finanzwirtschaft: 1.642,2 → **961,9** TEUR (−680,3, −41,4 %); 2030: −2.288,1 (S. 767) · [E] Deckungsmittel (keine Aufgabe)

**Auffälligkeiten** [Muster] (2 Hinweise zu 1 Produkten/Konten, größte 1; alle in `out/auffaelligkeiten.csv`):

- *Plan weit vom Ist*: 61111 Steuern, allgemeine Zuweisungen, allgemeine Umlagen: Ist 2025 232.544,4, Ansätze 2026/2027 186.422,9/200.790,9 TEUR – beide Ansätze planen ungünstiger als das letzte Ist (2027: −31.753,5 TEUR) (S. 765); außerdem: Spitze im Planjahr

Vertiefung: Kreisumlage/FAG/Leuna: [`analysen/leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md`](../leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md) (T7)

## 3 Muster und Auffälligkeiten (E-011) im Überblick

Regeln (nur innerhalb des Plans 2027 prüfbar; „wandernde Finanzplanung“ und echte Planungsfehler brauchen die Vorjahrespläne, E-007/E-009 Abschnitt 2):

| Muster | Regel | Anzahl | Volumen TEUR |
|---|---|---:|---:|
| Plan weit vom Ist | Produktergebnis: beide Ansätze 2026 und 2027 weichen relevant und in gleicher Richtung vom Ist 2025 ab, Abstand ≥ 250 TEUR – Hinweis auf Planungsgenauigkeit (Schwerpunkt Planungsfehler) | 34 | 83.099,0 |
| Spitze im Planjahr | Produktergebnis 2027 weicht relevant von 2026 und von 2028 in gleicher Richtung ab (Einmaleffekt?) | 12 | 24.919,4 |
| schleichend | Zuschussbedarf steigt in jedem Jahr 2025–2030, insgesamt ≥ 15 % und ≥ 250 TEUR | 13 | 36.724,6 |
| Vorzeichenwechsel | Produktergebnis wechselt 2026→2027 zwischen Überschuss und Zuschussbedarf | 2 | 3.231,4 |
| neu | Sachkonto ohne Ansatz 2026, mit ≥ 250 TEUR in 2027 | 2 | 1.002,5 |
| weggefallen | Sachkonto mit ≥ 250 TEUR in 2026, ohne Ansatz 2027 | 9 | 5.155,1 |
| Finanzplanung eingefroren | Sachkonto ≥ 1 Mio. EUR mit identischem Betrag in allen Finanzplanungsjahren, relevant abweichend von 2027 | 1 | 500,0 |

Volumen = Summe der Beträge je Befund (Veränderung bzw. Ansatz), nicht additiv mit anderen Mustern [R]. Umschichtungen innerhalb eines Teilhaushalts stehen in Abschnitt 2.

## 4 Kennzahlen der Produktblätter – Ausreißer 2026→2027

Kennzahlen (nicht Grundzahlen) mit Veränderung ≥ 20 % gegenüber dem Vorjahresansatz: 11. Die zehn größten:

| Produkt | Kennzahl | 2026 | 2027 | Veränderung | Beleg |
|---|---|---:|---:|---:|---|
| 54211 Bau und Unterhaltung der Kreisstraß | Durchschnittl. Aufwendungen für Unterhaltung pro Straßenkilometer (€) | −17.679,25 | −163.224,96 | −823,3 % | S. 742 |
| 21620 Sekundarschule "Albrecht Dürer" - o | Kosten Unterrichtsmittel je Schüler (€) | −16,40 | −42,08 | −156,6 % | S. 393 |
| 21619 Sekundarschule "Johann Wolfgang von | Bewirtschaftungskosten je Schüler (€) | −500,21 | −832,19 | −66,4 % | S. 390 |
| 23111 Berufsbildende Schulen des Landkrei | Durchschnittl. (Anzahl) | 8,37 | 12,71 | +51,9 % | S. 450 |
| 21624 Sekundarschule "An der Weinstraße"  | Kosten Unterrichtsmittel je Schüler (€) | −13,07 | −19,38 | −48,3 % | S. 403 |
| 21619 Sekundarschule "Johann Wolfgang von | Durchschnittl. Klassenstärke (Anzahl) | 23,85 | 13,90 | −41,7 % | S. 390 |
| 21625 Sekundarschule "Am Petersberg" - vo | Kosten Unterrichtsmittel je Schüler (€) | −15,52 | −20,22 | −30,3 % | S. 406 |
| 21912 Gemeinschaftsschule "Goethe-Schule  | Kosten Unterrichtsmittel je Schüler (€) | −16,84 | −21,86 | −29,8 % | S. 428 |
| 23111 Berufsbildende Schulen des Landkrei | Bewirtschaftungskosten je Schüler (€) | −463,32 | −325,28 | +29,8 % | S. 450 |
| 21622 Sekundarschule "An der Doppelkapell | Durchschnittl. Klassenstärke (Anzahl) | 36,34 | 26,11 | −28,2 % | S. 399 |

**Nachgerechnet** [R]: Die Kennzahl ergibt sich in den übrigen Jahren als Quotient zweier Grundzahlen desselben Produktblatts, im genannten Jahr nicht (13 Fälle, größte Abweichungen; alle in `out/kennzahlen_nachrechnung.csv`):

- 54211 Bau und Unterhaltung der Kreisstraßen, „Durchschnittl. Aufwendungen für Unterhaltung pro Straßenkilometer“ 2027: gedruckt −163.224,96, „Unterhaltung des sonst. unbewegl. Vermögens“ ÷ „km- Länge Kreisstraßen Landkreis gesamt“ = −13.224,96 (passt in 4 weiteren Planjahren) (S. 742)
- 21622 Sekundarschule "An der Doppelkapelle" - , „Durchschnittl. Klassenstärke“ 2026: gedruckt 36,34, „Schülerzahl“ ÷ „Klassenzahl“ = 24,05 (passt in 4 weiteren Planjahren) (S. 399)
- 21611 Sekundarschule "Quer-Bunt" - teilweise g, „Kosten Unterrichtsmittel je Schüler“ 2026: gedruckt −14,17, „Kosten f. UM“ ÷ „Schülerzahl“ = −12,00 (passt in 4 weiteren Planjahren) (S. 373)
- 21613 Sekundarschule "Saale-Elster-Auen" Schko, „Durchschnittl. Klassenstärke“ 2026: gedruckt 23,33, „Schülerzahl“ ÷ „Klassenzahl“ = 20,47 (passt in 4 weiteren Planjahren) (S. 379)
- 21613 Sekundarschule "Saale-Elster-Auen" Schko, „Kosten Unterrichtsmittel je Schüler“ 2026: gedruckt −20,00, „Kosten f. UM“ ÷ „Schülerzahl“ = −22,80 (passt in 4 weiteren Planjahren) (S. 379)
- 21613 Sekundarschule "Saale-Elster-Auen" Schko, „Bewirtschaftungskosten je Schüler“ 2026: gedruckt −235,43, „Bewirtschaftungskosten“ ÷ „Schülerzahl“ = −268,40 (passt in 4 weiteren Planjahren) (S. 379)
- 21615 Sekundarschule "August Bebel", „Durchschnittl. Klassenstärke“ 2026: gedruckt 23,85, „Schülerzahl“ ÷ „Klassenzahl“ = 21,47 (passt in 4 weiteren Planjahren) (S. 383)
- 23111 Berufsbildende Schulen des Landkreises S, „Kosten Unterrichtsmittel je Schüler“ 2026: gedruckt −18,42, „Kosten f. UM“ ÷ „Schülerzahl“ = −16,74 (passt in 4 weiteren Planjahren) (S. 450)

**Gleiche Werte in mehreren Produkten** [Muster] (Ansatz 2026, Hinweis auf übernommene statt eigens geplante Werte):

- „Durchschnittl. Klassenstärke“ = 23,85 in 3 Produkten: 21615 (S. 383), 21616 (S. 387), 21619 (S. 390)
- „Kosten Unterrichtsmittel je Schüler“ = −17,82 in 3 Produkten: 21615 (S. 383), 21616 (S. 387), 21619 (S. 390)

## 5 Vertiefungen in anderen Auswertungen

- Jugendhilfe (Teilhaushalt 07): Fallzahl × Kosten je Fall, Erstattungen – `analysen/jugendhilfe/BERICHT.md` (T3)
- Stellenplan und Personal: `analysen/personal/BERICHT.md` (T4)
- Pflicht/freiwillig, gestaltbarer Umfang: `analysen/aufgabenart/BERICHT.md` und `ergebnis_2027/UEBERSICHT.md` (T5)
- Kreisumlage, FAG, Leuna: `analysen/leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md` (T7)
- Prüfung der Datenbasis: `docs/pruefung/PRUEFBERICHT_HH2027.md` (P); Rechtsgrundlagen: `docs/06_RECHTSGRUNDLAGEN.md` (R)

## 6 KI-Einschätzung **[KI – nicht Teil der Datenbasis, keine Bewertung im Namen Christians]**

Die folgenden Punkte sind eine **Einschätzung der KI** auf Grundlage der belegten Zahlen in den Abschnitten 1–4. Sie sind
Lesehilfe und Prüfauftrag, keine Feststellung und keine politische Bewertung.

1. **Das Defizit ist strukturell, nicht einmalig.** Bis 2030 wachsen die Aufwendungen etwa doppelt so stark wie die Erträge
   (+24,3 gegenüber +11,4 Mio. EUR, Abschnitt 1.1). Größter Treiber sind die Transferaufwendungen, also Sozial- und
   Jugendhilfeleistungen (+14,4 Mio. EUR). Die Verwaltung nennt dieselben Treiber (S. 92). Nach Einschätzung der KI lässt sich
   die Lücke von 40 bis 48 Mio. EUR je Jahr (2028–2030) weder mit der Rücklage noch mit einzelnen Kürzungen schließen.

2. **Der Ausgleich 2027 hängt an einer Annahme.** Auch wenn sich das Ergebnis 2026 wie erhofft um rund 10 Mio. EUR verbessert,
   fehlen rund 5 Mio. EUR. Das ist eine Rechnung von T8: Die Verwaltung nennt etwa 30 Mio. EUR verfügbare Rücklage (S. 92)
   bei einem Defizit von 35,0 Mio. EUR (S. 26); siehe Auf einen Blick, Nr. 2. Ab 2028 ist laut Plan keine Rücklage mehr vorhanden.
   Damit stellt sich die Frage nach einem Haushaltskonsolidierungskonzept (§ 100 Abs. 3 KVG LSA). Den Bedarf daran beurteilt
   die KI nicht abschließend.

3. **Die Ansätze liegen häufig ungünstiger als das letzte Ist.** Bei 26 Produkten planen beide Ansätze (2026 und 2027)
   einen relevant höheren Zuschussbedarf als das Ist 2025. Der Abstand zwischen Ist 2025 und Ansatz 2027 beträgt bei diesen
   Produkten zusammen 41,7 Mio. EUR [R]. Bei 7 Produkten liegt der Ansatz 2027 günstiger als das Ist, mit zusammen 9,6 Mio. EUR
   Abstand [R] (`out/auffaelligkeiten.csv`, Muster „Plan weit vom Ist“, ohne Produkt 61111). Das passt zur
   erwarteten Ergebnisverbesserung 2026 (S. 92). Nach Einschätzung der KI könnte das Defizit 2027 im Plan deshalb höher
   ausgewiesen sein, als es am Ende eintritt. Belastbar ist das erst mit dem Plan-Ist-Vergleich der Vorjahre (E-007).
   Es ist ein Schwerpunkt für die Prüfung auf Planungsfehler.

4. **Die Erträge schwanken stark und sind pauschal geplant.** Die Kreisumlage schwankt zwischen 110 und 177 Mio. EUR
   (2025–2027), weil Leunas Steueraufkommen zeitversetzt durchschlägt (Vertiefung T7). Für 2028 und 2029 sind je 116,0 Mio.
   EUR angesetzt, also runde Beträge unter dem Wert 2027 (S. 765). Laut Vorbericht stützt der Kreis die Planung der
   Folgejahre auf die mittelfristige Finanzplanung der Stadt Leuna, die eher mit rückläufigem Steueraufkommen rechnet (S. 93).
   Die KI hält die runden Werte trotzdem eher für vorsichtige Pauschalen als für eine Berechnung aus Umlagegrundlagen. Das
   Defizit der Finanzplanung reagiert darauf unmittelbar.

5. **Schulen 2027: Spitze durch Bauunterhaltung.** Der Teilhaushalt 04 steigt 2027 um 3,9 Mio. EUR und fällt 2028 um
   5,2 Mio. EUR (Abschnitt 2.4). Das tragen vor allem Unterhaltungsmaßnahmen, etwa bei Produkt 24321 (Zentrale schulbezogene
   Leistungen, Unterhaltung und Wartung 2027 zusammen 3,4 Mio. EUR, S. 460) und bei 22118 (GB Schule Merseburg/Mücheln,
   1,85 Mio. EUR Unterhaltung nur 2027, S. 448). Nach Einschätzung
   der KI ist das ein Einmaleffekt und kein Trend. Für die Frage, ob Maßnahmen verschoben werden können, ist er trotzdem
   relevant.

6. **Umschichtungen verdecken Bewegungen.** In den Teilhaushalten 04 und 06 bewegen sich die Produkte brutto um 15,7 bzw.
   8,5 Mio. EUR, netto aber nur um −3,9 bzw. +0,3 Mio. EUR (Abschnitt 2). Ein Beispiel sind die Versorgungskassenbeiträge
   im Personalmanagement (Teilhaushalt 02), deren Verlagerung T4 auswertet. Die KI rät, solche Verschiebungen nicht als
   Mehr- oder Minderbedarf zu lesen.

7. **Die Produktblätter sind nicht durchgängig gepflegt.** Beispiele: Unterhaltung je Straßenkilometer 2027 gedruckt
   −163.224,96 EUR statt rechnerisch −13.224,96 EUR (S. 742). In mehreren Schulen passen die Kennzahlen 2026 nicht zu den
   eigenen Grundzahlen. Teils stehen in drei Schulen identische Werte, und einmal steht die Klassenstärke 36,34, die dem
   Wert „Bewirtschaftungskosten je qm“ entspricht (S. 399). Im Vorbericht weichen Text und Tabelle zum Finanzmittelbestand
   2030 um 30 TEUR voneinander ab (S. 35). Nach Einschätzung der KI mindert das die Aussagekraft der Kennzahlen als
   Steuerungsgröße, nicht die Beträge des Plans.

## 7 Methode und Grenzen

- Datenbasis: Tabelle `wert` (Ergebnisplan gesamt/Teilhaushalt/Produkt/Konto, Finanzplan), `budget_produkt`, `kennzahl`, `aufgabenart`, Seitentexte `seite`. Keine Zahlen aus anderen Berichten; Verweise dienen nur der Vertiefung.
- Vergleiche beziehen sich auf die Spalten des Plans 2027. Ein Plan-Ist-Vergleich desselben Jahres (Ansatz 2025 vs. Ergebnis 2025) und die Prüfung „wandernde Finanzplanung“ folgen, sobald die Vorjahrespläne freigegeben sind (E-007).
- Muster sind Hinweise nach festen Regeln, keine Feststellung von Fehlern. Zitate der Verwaltung sind wörtlich und gegen den Seitentext geprüft (`textbelege.csv`).
- Ämter: Summe der zugeordneten Produkte; Mehrfachzuordnungen (¹) nicht addieren. Produkte ohne Amt laut S. 15 fehlen in den Amtssummen.

