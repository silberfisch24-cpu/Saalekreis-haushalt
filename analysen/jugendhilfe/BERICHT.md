# Briefing Jugendhilfe HH 2027 – Abschnitt 1: Entwicklung in den Vergleichsspalten des Plans 2027

> **Stand:** 03.12.2026 · Thread „T3 – Analyse Jugendhilfe“ · Grundlage: `db/haushalt.sqlite` auf `main` (HH 2027, Planstand
> **Vorlage**, BV 062/2026 zur Kreistagssitzung 09.12.2026). Umfang nach E-009 Abschnitt 1 und E-007: nur der Plan 2027 mit seinen
> Vergleichsspalten **Ergebnis 2025 · Ansatz 2026 · Ansatz 2027 · Finanzplanung 2028–2030**; keine Vorjahres-PDFs.
>
> **Belege:** `HH2027_T1` = Haushaltsplan 2027 Teil I (Anl. 1 zur BV 062/2026), „S.“ = PDF-Seite. Alle Tabellen mit Belegspalte stehen
> in [`TABELLEN.md`](TABELLEN.md) (maschinell erzeugt von `auswertung.py` aus den Abfragen in `abfragen.sql`). Beträge in TEUR.
>
> **Kennzeichnung:** ohne Zusatz = **Fakt** aus dem Plan · **[Rechnung]** = aus Planzahlen abgeleitet, Methode angegeben ·
> **[Einstufung T5]** = begründete Annahme aus Tabelle `aufgabenart` · **[Bewertung T3]** = Einschätzung, nicht Teil der Datenbasis
> (nur in Abschnitt 8). Relevanz nach **E-011**: Beträge ab 50 TEUR und 5 % oder ab 250 TEUR; Jugendhilfe zusätzlich jede Änderung
> ≥ 5 % bei Fallzahl oder Aufwand je Fall je Hilfeart.

## Kernaussagen

1. Der **Zuschussbedarf des Teilhaushalts 07 Jugend** steigt von 69.865,1 (Ansatz 2026) auf **73.991,5 TEUR (Ansatz 2027)**, also um
   4.126,4 TEUR oder 5,9 %; gegenüber dem Ergebnis 2025 (62.156,5) um 11.835,0 TEUR oder 19,0 %; bis 2030 auf 84.997,6 TEUR
   (HH2027_T1 S. 623). Der Vorbericht nennt für das Teilbudget 07 ohne Querbudgets 63.413,6 TEUR und +3.893,0 TEUR (S. 74, Abgrenzung S. 44).
2. **85 % des Anstiegs 2026→2027** entfallen auf zwei Produkte [Rechnung]: Hilfen zur Erziehung 36331 (+2.526,8 TEUR, +7,9 %) und
   Eingliederungshilfe 36343 (+997,3 TEUR, +13,3 %) (S. 648, S. 660).
3. **Mengen- vs. Preiseffekt** [Rechnung, Methode Abschnitt 2]: Über alle SGB-VIII-Hilfearten steigt der Aufwand 2026→2027 um
   4.040,0 TEUR, davon **3.192,4 TEUR Mengeneffekt** (mehr Fälle) und 847,6 TEUR Preiseffekt (Aufwand je Fall). Von Ergebnis 2025
   zu Ansatz 2026 war es umgekehrt (4.910,2 TEUR Preis, 119,9 TEUR Menge). Die **Finanzplanung 2027→2030** steigt um 8.405,0 TEUR fast
   nur über den Aufwand je Fall (+9.075,3 TEUR Preis, −670,3 TEUR Menge) bei konstanten Fallzahlen.
4. **Stationäre Hilfen zur Erziehung** sind der größte Einzelposten: 268 Fälle und 24.500,0 TEUR im Jahr 2027 (2026: 242 Fälle,
   22.530,0 TEUR); bis 2030 bei gleicher Fallzahl 32.190,0 TEUR, der Aufwand je Fall steigt dabei von 7.618 auf 10.009 EUR im Monat
   (S. 645).
5. Der Vorbericht schreibt selbst, es sei „wie bereits in den letzten Jahren … nicht möglich, für die Produkte 36321, 36331, 36341,
   36342 und 36343 solide Planansätze zu bilden“ (S. 79), und begründet den Anstieg vor allem mit Entgelten (Fachleistungsstunden,
   Tagessätze) sowie höherem Hilfebedarf (S. 80).
6. **Personal Jugendamt:** Personalaufwand +316,9 TEUR (+2,9 %) auf 11.193,6 TEUR bei **unveränderten 135,933 Soll-Stellen**;
   am 30.06.2026 waren 125,273 Stellen besetzt (S. 623; Teilstellenpläne S. 222–248).
7. **Prüfbefunde:** In den Produktblättern der UMA (S. 649) und der Kita-Elternbeiträge (S. 628) passen Fallzahl, Kosten je Fall und
   Aufwand nicht zusammen; dazu ein Vorzeichenfehler (S. 645) und ein falscher Spaltenkopf (S. 649) – Abschnitt 7.

## 1 Teilhaushalt 07 im Überblick (TABELLEN T1, T2)

| TEUR | Ergebnis 2025 | Ansatz 2026 | Ansatz 2027 | FiPla 2030 | Δ 26→27 | Beleg |
|---|---:|---:|---:|---:|---:|---|
| Ordentliche Erträge (Z. 9) | 69.119,9 | 71.589,3 | 69.833,8 | 72.850,1 | −2,5 % | S. 623 |
| Personalaufwendungen (Z. 10) | 10.113,9 | 10.876,7 | 11.193,6 | 11.542,6 | +2,9 % | S. 623 |
| Transferaufwendungen (Z. 13) | 110.377,1 | 119.190,3 | 121.308,1 | 134.761,2 | +1,8 % | S. 623 |
| Ordentliche Aufwendungen (Z. 17) | 131.276,4 | 141.454,4 | 143.825,3 | 157.847,7 | +1,7 % | S. 623 |
| **Ergebnis (Z. 25)** | **−62.156,5** | **−69.865,1** | **−73.991,5** | **−84.997,6** | **−4.126,4** | S. 623 |

- Transferaufwendungen machen 2027 84,3 % der ordentlichen Aufwendungen aus [Rechnung].
- Die **Erträge sinken** 2026→2027 um 1.755,5 TEUR, vor allem in Z. 2 „Zuwendungen und allgemeine Umlagen“ (47.697,1 → 45.965,3).
  Der Zuschussbedarf steigt damit stärker als die Aufwendungen (TABELLEN T1).
- Produkte mit relevanter Änderung des Ergebnisses 2026→2027 nach E-011 (TABELLEN T2): 36331 HzE −2.526,8; 36343 Eingliederungshilfe
  −997,3; 36111 Kita −331,3; 36341 junge Volljährige −169,4; 36342 Inobhutnahme −165,0; 36311 Jugendsozialarbeit −87,5;
  36251 sonstige Jugendarbeit +54,8 (Verbesserung).
- Summe der 17 Produkte = Teilhaushalt 07, Z. 25 in allen Jahren auf den Cent (Abgleich TABELLEN T2).
- Laut Produktblättern sind alle 17 Produkte „100 % Pflichtaufgabe“ (eigener oder übertragener Wirkungskreis, z. B. S. 644). Nach T5
  sind 36231, 36251, 36311, 36321 „Pflicht im Ob, Umfang gestaltbar“, alle übrigen „Pflicht, kein Spielraum“ [Einstufung T5].

## 1a Rechtlicher Rahmen (knapp, aus `docs/06_RECHTSGRUNDLAGEN.md`, E-014)

Nur was für das Lesen der Zahlen nötig ist. ✔ = Wortlaut von Thread R am amtlichen Text geprüft, ○ = offen; Quellen-IDs siehe 06.
- **Leistungen mit Rechtsanspruch und Einzelfallbedarf:** HzE § 27 Abs. 1–2 SGB VIII ✔ („Art und Umfang … nach dem erzieherischen
  Bedarf im Einzelfall“), Eingliederungshilfe § 35a ✔, junge Volljährige § 41 ✔, Inobhutnahme §§ 42, 42a ✔, Kita § 24 ✔ (06, B.1).
  Die Fallzahl ist damit nicht frei planbar; gestaltbar sind nach 06 vor allem die **Entgelte** (§§ 78a ff. SGB VIII ○) und die
  Steuerung im Einzelfall. Das passt zur Zerlegung in Abschnitt 2: Mengeneffekt = Bedarf, Preiseffekt = u. a. Entgelte.
- **Personal:** § 79 Abs. 3 SGB VIII ✔ verlangt eine dem Bedarf entsprechende Zahl von Fachkräften und ein Verfahren zur
  Personalbemessung (06, B.1/B.8) – Bezug zu Abschnitt 5 (unveränderte Stellen bei steigenden Fallzahlen).
- **Finanzierung:** Die besondere Ergänzungszuweisung SGB VIII nach **§ 9 FAG** ✔ ist eine Zuweisung für den eigenen Wirkungskreis;
  über die Verwendung entscheidet der Landkreis, soweit keine Zweckbindung bestimmt ist (§ 6 FAG ✔). Die Beträge der §§ 9–11 FAG
  gelten nur für 2024–2026; die Planung 2027 beruht laut Vorbericht auf vorläufigen Zahlen, ein Übergangs-FAG ist geplant
  (HH2027_T1 S. 27; 06, A.2). Der Ansatz 10.459,6 TEUR (S. 765) ist deshalb unsicherer als die Vorjahreswerte [Rechnung aus Fakten].
- **Kreisumlage:** § 99 Abs. 3 KVG LSA ✔ – Erhebung, „soweit seine sonstigen Erträge … nicht ausreichen“; die Kreisumlage deckt den
  Bedarf insgesamt, nicht einzelne Aufgaben (Lesart für den Größenvergleich in Abschnitt 4).

## 2 Hilfearten: Fallzahl × Aufwand je Fall (TABELLEN T3, T4)

**Methode [Rechnung]:** Aus den Grundzahlen der Produktblätter (Fallzahl, Aufwand je Hilfeart) wird der Aufwand je Fall abgeleitet
(Aufwand ÷ Fallzahl). Die Veränderung des Aufwands wird ohne Rest zerlegt: Mengeneffekt = ΔFälle × mittlerer Aufwand je Fall,
Preiseffekt = ΔAufwand je Fall × mittlere Fallzahl. „Preis“ umfasst Entgelte, Hilfedauer und Zusammensetzung innerhalb der Hilfeart.
Kontrolle: Fallzahl × gedruckte Kennzahl („je Monat“ × 12 bzw. „je Jahr“) trifft den gedruckten Aufwand auf ±0,05 %, außer bei
UMA (alle Jahre außer 2026), Kita-Elternbeiträgen (2029/2030) und Unterhaltsvorschuss (2029) – siehe Abschnitt 7.

| Hilfeart (Produkt, Beleg) | Fälle 25 / 26 / 27 / 30 | Aufwand je Fall/Monat EUR 25 / 26 / 27 / 30 | ΔA 26→27 | Menge | Preis | E-011 |
|---|---|---|---:|---:|---:|---|
| HzE stationär (36331, S. 645) | 247 / 242 / **268** / 268 | 6.525 / 7.758 / 7.618 / 10.009 | 1.970,0 | 2.398,7 | −428,7 | Fälle +10,7 % |
| HzE ambulant (36331, S. 645) | 265 / 284 / 280 / 280 | 1.777 / 1.827 / **2.062** / 2.084 | 700,0 | −93,3 | 793,3 | je Fall +12,8 % |
| Vollzeitpflege minderj. (36331, S. 645) | 225 / 247 / **218** / 218 | 1.603 / 1.451 / **1.679** / 1.893 | 90,0 | −544,7 | 634,7 | Fälle −11,7 %, je Fall +15,7 % |
| Eingliederungshilfe ambulant (36343, S. 658) | 135 / 132 / **155** / 150 | 1.692 / 2.229 / 2.258 / 2.333 | 670,0 | 619,2 | 50,8 | Fälle +17,4 % |
| Eingliederungshilfe stationär (36343, S. 658) | 31 / 31 / 29 / 25 | 8.323 / 8.804 / **10.273** / 11.917 | 300,0 | −228,9 | 528,9 | Fälle −6,5 %, je Fall +16,7 % |
| Junge Volljährige stationär (36341, S. 652) | 15 / 15 / **19** / 19 | 5.050 / 7.306 / 6.864 / 6.864 | 250,0 | 340,1 | −90,1 | Fälle +26,7 % |
| Junge Volljährige ambulant (36341, S. 652) | 19 / 22 / 19 / 19 | 1.204 / 1.402 / 1.140 / 1.360 | −110,0 | −45,8 | −64,2 | beide > 5 % |
| Inobhutnahme Einrichtungen (36342, S. 655) | 89 / 100 / 100 / 100 | abgeleitet 680 / 625 / **750** / 750 | 150,0 | 0,0 | 150,0 | je Fall +20,0 % |
| UMA Hilfen (36332, S. 649) | 65 / 55 / **66** / 66 | abgeleitet 5.705 / 6.333 / **5.278** / 5.278 | 0,0 | 766,3 | −766,3 | Befund, Abschn. 7 |

Monatswerte gedruckt, wo vorhanden; „abgeleitet“ = Aufwand ÷ Fallzahl ÷ 12 [Rechnung]. Vollständige Reihen und alle Paare
(2025→2026, 2026→2027, 2025→2027, 2027→2030) in TABELLEN T3/T4 und `out/zerlegung.csv`.

**Summen über die SGB-VIII-Hilfearten** [Rechnung, TABELLEN T4]:

| TEUR | ΔAufwand | Mengeneffekt | Preiseffekt |
|---|---:|---:|---:|
| Ergebnis 2025 → Ansatz 2026 | 5.030,1 | 119,9 | 4.910,2 |
| Ansatz 2026 → Ansatz 2027 | 4.040,0 | 3.192,4 | 847,6 |
| Ergebnis 2025 → Ansatz 2027 | 9.070,1 | 3.063,0 | 6.007,1 |
| Ansatz 2027 → Finanzplanung 2030 | 8.405,0 | −670,3 | 9.075,3 |

Fakten zur Finanzplanung 2028–2030 (S. 645, 652, 655, 658, 649):
- HzE stationär, ambulant und Vollzeitpflege: Fallzahlen 2027–2030 konstant (268 / 280 / 218), Aufwand je Fall steigt
  (stationär +31,4 % bis 2030).
- Eingliederungshilfe ambulant und stationär, junge Volljährige stationär, Inobhutnahmen und UMA: **Aufwand 2027–2030 jeweils
  unverändert** (z. B. 36343 ambulant 4.200,0 TEUR, stationär 3.575,0 TEUR je Jahr), bei sinkenden Fallzahlen der stationären
  Eingliederungshilfe (29 → 25).

Weitere Leistungen im Budget 07 (TABELLEN T3/T4):
- **Unterhaltsvorschuss 34111** (S. 625, Vorbericht S. 74): Fälle im Monatsdurchschnitt 2.525 (2026) → 2.417 (2027), Aufwand
  unverändert 9.800,0 TEUR; Finanzplanung bis 2030 12.270,0 TEUR (+25,2 %), davon 2.096,5 TEUR Preiseffekt [Rechnung].
- **Kita-Elternbeitragserstattung 36111** (S. 628, Vorbericht S. 76): 1.350 Kinder, Erstattung je Kind 1.530 → 1.716 EUR (+12,1 %),
  Aufwand 2.066,0 → 2.316,0 TEUR – reiner Preiseffekt; danach bis 2030 unverändert.

## 3 Erstattungen und Netto-Belastung (TABELLEN T5, T6, T8)

- **Netto je Hilfeart lt. Vorbericht S. 81** (Aufwendungen − Erträge): HzE minderjährig 25.528,3 (Ist 2025) → 30.461,0 (2026) →
  **32.811,0 (2027)** → 41.374,9 TEUR (2030); davon stationär 23.300,0 TEUR 2027. Eingliederungshilfe 7.634,0 TEUR 2027,
  junge Volljährige 1.849,9, Inobhutnahmen 924,0 TEUR. Die Tabelle S. 81 enthält auch **Ist 2023 und 2024** (Teil des Plans 2027,
  keine Vorjahres-PDFs): HzE minderjährig Aufwand 23.302,2 (2023) und 24.451,2 TEUR (2024).
- Erträge 36331: „Kostenerstattung vom Land“ 448106 795,4 (2025) / 310,0 (2026) / 660,0 TEUR (2027), ab 2029 410,0;
  „Erstattung von Gemeinden“ 448204 548,5 / 128,0 / 228,0 TEUR (S. 646). Die Erträge HzE stationär sinken lt. S. 81 von 1.200,0
  (2027) auf 949,1 TEUR (2029).
- **UMA 36332:** Kostenerstattung vom Land 4.915,0 TEUR je Jahr 2026–2030 (S. 650); der Vorbericht nennt die Erstattung der Kosten
  durch das Land (S. 81). Zuschussbedarf 2027: 125,3 TEUR (S. 651).
- **Bedarfszuweisung „Hilfe zur Erziehung“ § 9 FAG** (61111.411104, S. 765): 10.459,6 TEUR 2027 (2026: 10.434,7; 2030: 10.600,0).
  Sie steht im Teilhaushalt 10, nicht im Budget 07. HzE 36331 abzüglich dieser Zuweisung: 24.186,5 TEUR 2027, 32.783,6 TEUR 2030
  [Rechnung]. Die Zuweisung wächst 2027→2030 um 140,4 TEUR, der Zuschussbedarf 36331 um 8.737,5 TEUR.

## 4 Kindertagesbetreuung (36111) und Bezug zur Kreisumlage (TABELLEN T7, T8)

- 36111 hat 2027 einen Zuschussbedarf von **17.836,5 TEUR** (2026: 17.505,2; 2030: 19.448,3) (S. 631). Der größte Teil der
  Aufwendungen sind Durchleitungen: Grundzahl „davon durchlaufende Gelder“ 49.674,5 TEUR 2027 (S. 628).
- Ertragsseite 2027: Landeszuweisung lfd. Zwecke 43.063,0 (414107), Erstattung Geschwisterregelung § 13 KiFöG 5.600,0 (448104);
  Aufwandsseite: Zuweisungen an Gemeinden 39.252,0 (531207), Zuschüsse an private Träger 12.602,0 (531700), Erstattung
  Geschwisterregelung an Gemeinden 5.600,0 (545204) (S. 629–630).
- Relevante Änderungen 2026→2027 (E-011): Zuweisung § 13a KiFöG 300,0 → 0 (414115); investive Kita-Mittel vom Land 2.417,0 → 1.000,0
  und Weitergabe 1.417,0 → 510,0 bzw. 1.000,0 → 500,0; Erstattungen an übrige Bereiche 1.200,0 → 1.400,0 (545800);
  Personal tariflich 950,5 → 1.084,3 (501200).
- Vorbericht S. 75–76: Landesbeteiligung 51 % an den Personalkosten nach Mindestpersonalschlüssel (§ 12 KiFöG); für 2027 +3 %
  (Landeszuweisung) bzw. +3,5 % (Landkreiszuweisung) je Platz angenommen, die Ansätze fallen wegen der Kinderzahl dennoch geringer aus;
  Elternbeiträge steigen, weil Träger Kostensteigerungen von 10 bis 20 % weitergeben.
- **Größenvergleich [Rechnung, keine Zweckbindung]:** Kreisumlage 2027 123.654,7 TEUR (S. 765). Der Zuschussbedarf des Teilhaushalts 07
  entspricht 59,8 % davon (2026: 63,6 %; 2030: 68,0 %), der Kita-Zuschussbedarf 14,4 %. Die Kreisumlage ist ein allgemeines
  Deckungsmittel; der Vergleich zeigt nur Größenordnungen. Der Vorbericht nennt als Mehrbedarf „Jugendamt von 59,5 auf 63,4 Mio. EUR“
  neben Mehrerträgen Kreisumlage von 110,1 auf 123,6 Mio. EUR (S. 30; ebenso Anl. 3 S. 8–9).

## 5 Personal Jugendamt (TABELLEN T1, T9)

- Personalaufwendungen Teilhaushalt 07: 10.113,9 (2025) → 10.876,7 (2026) → **11.193,6 TEUR (2027)**, +316,9 TEUR (+2,9 %),
  relevant nach E-011 (≥ 250 TEUR) (S. 623).
- Soll-Stellen der 17 Produkte: **135,933 in 2026 und 2027** (Summe Teilstellenpläne S. 222–248). Verschiebungen: 36331 +0,090,
  36321 −0,040, 36342 −0,050. Ist-Besetzung 30.06.2026: 125,273, also 10,660 Stellen (7,8 %) unter Soll 2027 [Rechnung];
  am größten bei 36331 (2,292), 36351 Beistandschaft (1,588) und 36343 (1,417).
- Muster nach E-011 „Personalaufwand ohne Stellenmehrung“: trifft zu (Aufwand +2,9 %, Stellen ±0). Die Ursachen (Tarif, Stufen,
  Fluktuationsannahme) erläutert der Vorbericht zum Personalbudget 99-1 (S. 37); Detailanalyse bei T4.
- Hinweis: Produkt 36363 (1,0 Stelle) gehört zum Teilhaushalt 07, ist aber keinem Amt zugeordnet (S. 15). Auswertungen „je Amt“
  (`v_amt_stellen`) zeigen deshalb 134,933 Stellen.

## 6 Begründungen der Verwaltung neben den Zahlen

| Aussage im Vorbericht (Fakt: Text) | Beleg | Zahlen des Plans (Fakt/Rechnung) |
|---|---|---|
| Für 36321, 36331, 36341, 36342, 36343 seien solide Planansätze „nicht möglich“. | S. 79 | Diese fünf Produkte: Zuschussbedarf (Vorbericht, ohne Querbudgets) 39.909,2 → 43.597,1 TEUR (+3.687,9) (S. 79). |
| Steigende Kosten für Fachleistungsstunden und Tagessätze tragen „maßgeblich“ zur Ausgabenentwicklung bei. | S. 80 | 2026→2027 Preiseffekt 847,6 von 4.040,0 TEUR; Mengeneffekt 3.192,4 TEUR [Rechnung]. Aufwand je Fall HzE stationär sinkt 7.758 → 7.618 EUR/Monat (S. 645). |
| Erneut erhöhter Hilfebedarf bei ambulanten und stationären HzE. | S. 80 | Fälle stationär 242 → 268 (+10,7 %); ambulant 284 → 280 (−1,4 %) (S. 645). |
| Eingliederungshilfe: Jugendamt als „Ausfallbürge“ für Regelsysteme, v. a. Schulbegleitung. | S. 80 | Fälle ambulant 132 → 155 (+17,4 %), Aufwand 3.530,0 → 4.200,0 TEUR (S. 658). |
| UMA: Planansätze „trotz sinkender Fallzahlen nicht verändert“. | S. 81 | Fallzahl Hilfen UMA 55 → 66 (+20,0 %) (S. 649); Aufwand unverändert 4.180,0 TEUR. |
| Kita: Erstattung Elternbeiträge musste erhöht werden. | S. 76 | 2.066,0 → 2.316,0 TEUR, je Kind +12,1 % (S. 628). |

## 7 Prüf- und Musterbefunde (Fakten mit Beleg; vollständig in TABELLEN T10 und `out/befunde.csv`)

**Druck- und Stimmigkeitsbefunde** (an T0 für `05_OFFENE_PUNKTE.md`):
- S. 645: Aufwand ambulante HzE 2027 gedruckt „6.928.000“ ohne Minuszeichen (übrige Jahre negativ); Fallzahl × Kennzahl bestätigt den
  Betrag als Aufwand.
- S. 649: Kopf der UMA-Kennzahl lautet 2024–2029 statt 2025–2030; die Kennzahl (6.330 EUR/Monat für 2026–2030) passt nur 2026 zu
  Fallzahl und Aufwand. 2027: 66 Fälle × 6.330 × 12 = 5.013.360 EUR, gedruckt 4.180.000 EUR (+19,9 %); 2025: −17,5 %.
- S. 628 vs. Vorbericht S. 76: Kita-Elternbeiträge 2029/2030 im Produktblatt 1.400 Kinder, im Vorbericht 1.350; Aufwand in beiden
  2.316.000 EUR, Erstattung je Kind 1.716 EUR – nur die Vorberichtsfassung ist in sich stimmig.
- S. 625 vs. Vorbericht S. 74: UVG-Kosten je Zahlfall 2029 im Produktblatt 4.603 EUR, im Vorbericht 4.630,00 EUR (Aufwand ÷ Fälle = 4.630).
- Vorbericht S. 81 vs. Produktblätter, Ist 2025: Pflegekinder minderjährig 4.328.383 vs. 4.328.225 EUR (S. 645), volljährig 166.959
  vs. 167.560 (S. 652), Inobhutnahme Pflegefamilien 36.804 vs. 36.203 (S. 655), Einrichtungen 726.605 vs. 726.606 (S. 655).
  Plan 2026–2030 identisch.
- S. 15: Produkt 36363 ist keinem Berechtigungsbudget zugeordnet.

**Muster nach E-011** (Hinweise; die Prüfung auf Planungsfehler braucht Ist 2026 und die Vorjahrespläne, also Abschnitt 2):
- *Wandernde Finanzplanung:* Für 8 Hilfearten sind die Beträge 2027–2030 eingefroren (Eingliederungshilfe, junge Volljährige
  stationär, Inobhutnahmen, UMA, Kita-Elternbeiträge), für HzE wächst nur der Aufwand je Fall bei konstanter Fallzahl.
- *Planrevision (Hinweis zu Muster 3):* Richtungswechsel der Fallzahl Ergebnis 2025 → Ansatz 2026 → Ansatz 2027 bei HzE stationär
  (247 → 242 → 268), Vollzeitpflege (225 → 247 → 218), Eingliederungshilfe ambulant (135 → 132 → 155), UMA (65 → 55 → 66),
  junge Volljährige ambulant (19 → 22 → 19) und Inobhutnahme Pflegefamilien (15 → 16 → 11).
- *Preissprung im Ansatz 2026:* Aufwand je Fall HzE stationär +18,9 %, junge Volljährige stationär +44,7 %, Eingliederungshilfe
  ambulant +31,7 % von Ergebnis 2025 zu Ansatz 2026, im Ansatz 2027 dann −1,8 %, −6,0 % bzw. +1,3 % (TABELLEN T4).

## 8 Einordnung T3 **[Bewertung T3 – nicht Teil der Datenbasis]**

- Die Zahlen des Plans tragen die Begründung im Vorbericht für 2027 nur zum Teil: Die Steigerung 2026→2027 ergibt sich rechnerisch
  überwiegend aus **höheren Fallzahlen** (v. a. stationäre HzE, ambulante Eingliederungshilfe, junge Volljährige stationär), während
  der Text vor allem steigende Entgelte nennt. Die Preissteigerung steckt bereits im Ansatz 2026, der deutlich über dem Ergebnis 2025
  lag. Ob der Ansatz 2026 auskömmlich war, zeigt erst das Ist 2026.
- Die **Finanzplanung 2028–2030** ist in der Jugendhilfe uneinheitlich fortgeschrieben: bei HzE stationär +31 % je Fall bei
  konstanter Fallzahl, bei Eingliederungshilfe, Inobhutnahmen und UMA gar nicht. Beides ist eine Annahme, keine Prognose; das Defizit
  2028–2030 hängt stark davon ab.
- Die widersprüchlichen Kennzahlen bei UMA und Kita (Abschnitt 7) sowie die eigene Aussage, solide Ansätze seien nicht möglich, sind
  Ansatzpunkte für Nachfragen zur **Planungsmethodik** (Schwerpunkt Planungsfehler, E-011).
- Mögliche Fragen für die Sitzung: Welche Fallzahl- und Entgeltannahmen liegen den Ansätzen 36331/36343 zugrunde? Warum sinkt der
  Aufwand je stationärer Hilfe 2027 trotz steigender Tagessätze? Warum bleiben Eingliederungshilfe und Inobhutnahmen 2028–2030
  unverändert? Wie hoch war das Ist 2026 je Hilfeart?

## 9 Grenzen und nächster Schritt

- Nur Vergleichsspalten des Plans 2027 (E-009 Abschnitt 1). Ein Planstand-Vergleich (z. B. Ansatz 2026 lt. Plan 2026 und Nachtrag gegen
  Ansatz 2026 lt. Plan 2027) und Plan-Ist über 2024–2026 folgen in Abschnitt 2 / **Entscheidungsspur** (E-013), sobald Christian die
  Vorjahres-PDFs freigibt (E-007).
- Rechtliche Einordnung nur knapp (Abschnitt 1a) nach `docs/06_RECHTSGRUNDLAGEN.md` (PR #14); mit ○ markierte Normen
  (u. a. Entgelte §§ 78a ff. SGB VIII, KiFöG LSA, Landeserstattung UMA) sind dort noch nicht am Wortlaut geprüft.
- Zerlegung je Hilfeart: Verschiebungen zwischen Hilfearten (Mix-Effekt) stecken in den Summen, nicht getrennt.

## Reproduzierbarkeit

```
python3 -I analysen/jugendhilfe/auswertung.py   # aus dem Repo-Root, nach scripts/build_db.py
```
Erzeugt `TABELLEN.md` und `out/` (`hilfearten.csv`, `zerlegung.csv`, `produkte_07.csv`, `vorbericht_s81.csv`, `stellen_07.csv`,
`befunde.csv`, `jugendhilfe_atlas.json` als Datenpaket für den Haushaltsatlas).
