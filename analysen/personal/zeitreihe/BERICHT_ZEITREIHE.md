# T4 – Stellenplan über die Haushaltsjahre, Stufe 1 (HH 2026 und HH 2027)

**Stand:** 03.12.2026, Thread „T4 – Stellenplan & Personal“. Grundlage sind `db/haushalt_2026.sqlite` (Dokument `HH2026_T1`,
Haushaltsplan 2026, Beschluss, und `HH2026_NT1`, 1. Nachtrag 2026) und `db/haushalt.sqlite` (Dokument `HH2027_T1`, Vorlage).
Die Datenbanken bleiben unverändert. Den Stellenplan 2026 liest `teilstellenplaene.py` selbst aus den Seitentexten, weil er in
der DB 2026 noch Lücken hat (Abstimmung mit T2). Alle Tabellen erzeugt:

```
python3 -I analysen/personal/zeitreihe/teilstellenplaene.py
python3 -I analysen/personal/zeitreihe/auswertung_zeitreihe.py
python3 -I analysen/personal/zeitreihe/grafiken.py
```

**Umfang:** Stufe 1 nutzt nur die freigegebenen Pläne 2026 und 2027 (E-007). Damit liegen vor: Soll 2025 bis 2027 und Besetzung am
30.06.2025 und 30.06.2026 je Amt und Produkt, dazu die Gesamtreihe 2020 bis 2027 aus den Vorberichten. Die Stellenpläne 2024 und
2025 und die Personalbudget-Abschnitte der Vorberichte 2021 bis 2025 folgen in Stufe 2, sobald Christian diese Jahre freigibt.

**Kennzeichnung (Mustervorlage T8):** ohne Zusatz = Fakt aus dem Plan mit Seite; **[R]** = eigene Rechnung aus Planzahlen;
**[E]** = Einstufung (begründete Annahme); **[Muster]** = regelbasierter Hinweis, kein Urteil; **[KI]** = Einschätzung von T4,
nur im eigenen Abschnitt 5. Beträge in EUR, Stellen als Vollzeitäquivalente.

## Auf einen Blick

- Der Stellenplan ist von 2021 bis 2027 um 115,5 Dauerstellen auf 1.021,6 gewachsen (+13 %) [R]. Die Zahl der Beamtenstellen
  sinkt dabei von 149 auf 134 (HH2026_T1 S. 34; HH2027_T1 S. 38).
- Besetzt waren am 30.06.2026 920,6 Stellen, 40,7 mehr als ein Jahr zuvor [R]. Damit steigt die Besetzungsquote von 87,8 % auf
  90,1 %. Über die sieben Stichtage seit 2020 schwankt sie zwischen 87,8 % und 91,0 % (HH2027_T1 S. 38).
- Am schwächsten besetzt sind die Stabsstelle Wirtschaftsförderung und Tourismus mit 64 % und das Personalamt mit 70 %. Das Amt für
  Bauordnung und Denkmalschutz hat sich in einem Jahr von 70 % auf 85 % verbessert [R].
- Wie der Stellenplan im Personalaufwand steckt: Die Verwaltung schreibt, unbesetzte Stellen seien „mit Kosten berücksichtigt“
  (HH2026_NT1 S. 8). Die Zahlen 2025 zeigen eher eine **Mischkalkulation** [E]. Produkte mit vielen freien Stellen haben einen
  niedrigeren Ansatz je Stelle und verbrauchen ihn trotzdem zu 94 %.
- Ausdrücklich ausgewiesen ist ein Abschlag nur in einzelnen Jahren. Der Nachtrag 2026 kürzt das Personalbudget um 1,0 Mio. EUR,
  für 2027 steht eine Personaldeckungsreserve von −0,5 Mio. EUR im Plan (HH2026_NT1 S. 8, 21; HH2027_T1 S. 767).

## 1 Stellenplan und Besetzung gesamt 2020 bis 2027

Der Stellenplan wächst bis 2026 jedes Jahr und bleibt 2027 erstmals gleich, bei 1.021,6 Dauerstellen (HH2027_T1 S. 38). Das Wachstum
tragen allein die Beschäftigtenstellen. Sie steigen von 757,1 (2021) auf 887,6 (2027), die Beamtenstellen sinken von 149,0 auf 134,0
(HH2026_T1 S. 34; HH2027_T1 S. 38). Die besetzten Stellen wachsen fast im gleichen Umfang, von 809,8 am 30.06.2020 auf 920,6 am
30.06.2026 (+111 Stellen, +14 %) [R]. Die Lücke zwischen Soll und Besetzung lag deshalb in allen Jahren bei rund 80 bis 120 Stellen.
Am größten war sie 2025 mit 122,6 Stellen [R]. Bis 30.06.2026 wurden 40,7 Stellen mehr besetzt, mehr als doppelt so viele, wie 2026
neu hinzukamen (19,1) [R]. Auffällig [Muster]: Die Vorberichte 2026 und 2027 nennen für 2023 unterschiedlich viele neue
Dauerstellen. 2026 sind es 4,000, 2027 sind es 6,955; rechnerisch stimmt 6,955 (HH2026_T1 S. 34; HH2027_T1 S. 38) [R].

![Stellen im Stellenplan und besetzte Stellen](grafiken/stellen_soll_ist.svg)

| Jahr | Beamte | Beschäftigte | Soll Dauerstellen | neue Dauerstellen | besetzt am 30.06. | Quote | unbesetzt [R] | Beleg |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 2020 | – | – | – | – | 809,8 | 89,3 % | – | HH2026_T1 S. 34 |
| 2021 | 149,0 | 757,1 | 906,1 | 0,0 | 824,3 | 91,0 % | 81,8 | HH2026_T1 S. 34, HH2027_T1 S. 38 |
| 2022 | 149,0 | 783,2 | 932,2 | 26,1 | 832,6 | 89,3 % | 99,6 | HH2027_T1 S. 38 |
| 2023 | 141,0 | 798,1 | 939,1 | 7,0 | 847,4 | 90,2 % | 91,8 | HH2027_T1 S. 38 |
| 2024 | 141,0 | 824,0 | 965,0 | 25,9 | 858,8 | 89,0 % | 106,2 | HH2027_T1 S. 38 |
| 2025 | 139,0 | 863,5 | 1.002,5 | 37,5 | 879,9 | 87,8 % | 122,6 | HH2027_T1 S. 38 |
| 2026 | 138,0 | 883,6 | 1.021,6 | 19,1 | 920,6 | 90,1 % | 101,0 | HH2027_T1 S. 38 |
| 2027 | 134,0 | 887,6 | 1.021,6 | 0,0 | – | – | – | HH2027_T1 S. 38 |

Beamte einschließlich Sondervermögen. Die Vorberichte führen die Besetzung am 30.06. jeweils in der Spalte des Folgejahres; hier
steht sie beim Jahr des Stichtags, also neben dem Soll, an dem sie gemessen wird.

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die durchschnittliche Stellenbesetzung liegt bei rund 88 v. H.“ (HH2026_T1 S. 36).
- *Zahlen:* Am 30.06.2025 waren 879,862 von 1.002,497 Stellen besetzt, das sind 87,77 % (HH2027_T1 S. 38).
- *Bewertung:* **bestätigt**.

- *Aussage der Verwaltung:* „Für die Aufgabenerledigung stehen dadurch effektiv 12 v. H. der Stellenanteile nicht als
  Personalkapazität zur Verfügung. Das sind in Summe rund 122 Vollbeschäftigteneinheiten (VBE).“ (HH2026_T1 S. 36). Mit „dadurch“
  ist die Teilzeit gemeint.
- *Zahlen:* 122,6 Stellen ist genau die Lücke zwischen Soll 2025 und Besetzung am 30.06.2025 [R]. Darin stecken auch unbesetzte
  Stellen. Bis zum 30.06.2026 ist die Lücke auf 101,0 Stellen gesunken, ohne dass sich die Teilzeitregeln geändert haben [R].
- *Bewertung:* **teilweise**. Die Rechnung stimmt, der Wert umfasst aber mehr als die Teilzeit.

- *Aussage der Verwaltung:* Ist-Besetzung der Soll-Stellen zum 30.06.2025: 879,862 Stellen (HH2026_T1 S. 34).
- *Zahlen:* Der Stellenplan 2026 selbst nennt 121,701 besetzte Beamtenstellen, 754,408 Beschäftigtenstellen und 4,750 Beamtenstellen
  im Sondervermögen, zusammen 880,859 (HH2026_T1 S. 134, 143, 144) [R]. Das ist 0,997 Stellen mehr als im Vorbericht.
- *Bewertung:* **widersprüchlich**. Die Abweichung ist klein, der Vorbericht stimmt aber nicht mit dem eigenen Stellenplan überein.

## 2 Stellen und Besetzung je Amt 2025 bis 2027

Zwischen den Stichtagen 2025 und 2026 hat sich die Besetzung in den meisten Ämtern verbessert. Im Sozialamt waren am 30.06.2026
94,9 Stellen besetzt, 11,2 mehr als ein Jahr zuvor. Das Soll stieg dort im gleichen Jahr um 6,1 Stellen, die Quote deshalb von 81 %
auf 87 % (HH2026_T1 S. 218–235; HH2027_T1 S. 210–227) [R]. Ebenso deutlich steigen das Amt für Bauordnung und Denkmalschutz von 70 %
auf 85 % (+5,0 besetzte Stellen), das Umweltamt von 86 % auf 95 % und die Stabsstelle Organisation von 82 % auf 98 % [R].
Gegenläufig sinkt die Quote im Bauamt von 96 % auf 91 %. Dort kamen im Soll 6,0 Stellen hinzu, besetzt wurden 2,0 mehr [R]. Dauerhaft
niedrig bleiben die Stabsstelle Wirtschaftsförderung und Tourismus mit 63 % und 64 % und das Personalamt mit 72 % und 70 % [R]. Im
Personalamt stehen die 5 Springer- und Leerstellen, die zum Stichtag nicht besetzt sind (HH2027_T1 S. 147). Auffällig [Muster]: Für
18 Produkte weicht das Soll 2026 im Plan 2027 (Vorjahresspalte) vom beschlossenen Stellenplan 2026 ab. Beispiele sind die
Gesundheitsförderung mit 15,1 statt beschlossenen 16,9 Stellen und die Gesundheitshilfe mit 23,7 statt 21,9 Stellen. Im Saldo sind es 0,5 Stellen
weniger (HH2026_T1 S. 259, 260; HH2027_T1 S. 251, 252) [R]. Die Vorjahresspalte zeigt also nicht unverändert den Beschluss 2026.

![Besetzungsquote je Amt](grafiken/besetzung_aemter.svg)

| Amt | Soll 2025 | Soll 2026 | Soll 2027 | besetzt 30.06.2025 | besetzt 30.06.2026 | Quote 2025 [R] | Quote 2026 [R] | Ausschöpfung 2025 [R] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 01-1 Stabsstelle Landrat / Beteiligungen | 20,5 | 22,5 | 22,5 | 16,7 | 19,7 | 81 % | 88 % | 97 % |
| 01-2 Personalrat, Gleichstellungs- u. Seniorenbeauftragung, RPA | 15,3 | 14,6 | 14,6 | 13,9 | 13,9 | 90 % | 95 % | 96 % |
| 02-1 Personalamt | 35,0 | 34,0 | 33,0 | 25,1 | 23,9 | 72 % | 70 % | 94 % |
| 02-2 Rechtsamt, öffentliche Ordnung | 38,2 | 39,2 | 39,0 | 32,8 | 33,2 | 86 % | 85 % | 89 % |
| 02-3 Amt für Finanzwesen | 29,0 | 27,0 | 27,0 | 26,2 | 24,3 | 90 % | 90 % | 107 % |
| 02-4 Amt für IT und Kommunikation | 28,0 | 27,0 | 39,9 | 24,3 | 24,6 | 87 % | 91 % | 100 % |
| 02-5 Stabsstelle Organisation, Controlling, Vergabe, Informationssicherheit | 20,5 | 20,5 | 20,7 | 16,8 | 20,1 | 82 % | 98 % | 90 % |
| 03-1 Amt für Brand- und Katastrophenschutz | 44,3 | 43,3 | 44,3 | 39,6 | 39,8 | 89 % | 92 % | 104 % |
| 03-2 Straßenverkehrsamt | 47,9 | 48,0 | 48,0 | 42,1 | 45,5 | 88 % | 95 % | 107 % |
| 04-1 Amt für Bildung und Ausbildungsförderung | 130,9 | 130,7 | 118,8 | 124,4 | 124,3 | 95 % | 95 % | 97 % |
| 05-1 Stabsstelle Wirtschaftsförderung und Tourismus | 9,0 | 9,0 | 9,0 | 5,7 | 5,7 | 63 % | 64 % | 70 % |
| 05-2 Amt für Kultur und Sport | 57,8 | 58,3 | 57,3 | 54,7 | 55,2 | 95 % | 94 % | 104 % |
| 06-1 Sozialamt | 103,3 | 109,5 | 109,5 | 83,7 | 94,9 | 81 % | 87 % | 98 % |
| 06-2 Ausländeramt | 43,4 | 47,4 | 47,4 | 36,8 | 41,2 | 85 % | 87 % | 84 % |
| 06-3 Stabsstelle Soziale Steuerung, ÖPNV | 6,1 | 7,1 | 7,1 | 5,8 | 5,8 | 96 % | 82 % | 107 % |
| 06-4 SGB II | 6,0 | 6,0 | 6,0 | 4,8 | 4,8 | 79 % | 79 % | 109 % |
| 07 Jugendamt | 135,1 | 134,9 | 134,9 | 122,2 | 124,5 | 90 % | 92 % | 95 % |
| 08-1 Veterinär- und Lebensmittelüberwachungsamt | 29,5 | 30,5 | 30,5 | 26,9 | 26,8 | 91 % | 88 % | 103 % |
| 08-2 Gesundheitsamt | 49,8 | 50,3 | 50,3 | 45,3 | 45,4 | 91 % | 90 % | 102 % |
| 09-1 Amt für Bauordnung und Denkmalschutz | 34,0 | 34,0 | 34,0 | 23,8 | 28,8 | 70 % | 85 % | 104 % |
| 09-2 Bauamt | 58,2 | 64,2 | 64,2 | 56,2 | 58,2 | 96 % | 91 % | 104 % |
| 09-3 Umweltamt | 60,5 | 62,5 | 62,5 | 52,3 | 59,3 | 86 % | 95 % | 96 % |
| ohne Amtszuordnung (S. 15) | 0,0 | 1,0 | 1,0 | 0,8 | 0,8 | – | 77 % | – |

Zuordnung der Produkte zu Ämtern nach dem Plan 2027 (HH2027_T1 S. 15), auch für 2025; Umorganisationen (z. B. Musikschulen von 04-1
zu 05-2) sind damit herausgerechnet. Soll 2025 und Besetzung 30.06.2025 aus den Teilstellenplänen 2026 (HH2026_T1 S. 146–284),
Soll 2026, Soll 2027 und Besetzung 30.06.2026 aus den Teilstellenplänen 2027 (HH2027_T1 S. 138–277). Quote = besetzt zu Soll
desselben Jahres. Ausschöpfung = Personalaufwand Ergebnis 2025 (HH2027_T1) zu Ansatz 2025 (HH2026_T1), je ohne Sachkonto 502100.
Je Produkt: `ergebnis/stellen_produkt_zeitreihe.csv`.

Eine weitere Abweichung liegt im Plan 2026 selbst [Muster]. Die Teilstellenpläne ergeben 1.022,1 Stellen, der Gesamtstellenplan
1.021,6 (HH2026_T1 S. 134–145, 146–284) [R]. Nach Entgeltgruppen verteilt sich die Differenz von 0,5 Stellen auf A12 (+0,5),
EG 9a (+0,9), EG 9c (+0,5), EG 5 (−0,5), S12 (−0,5) und S14 (−0,4) [R]. Welche Zeilen betroffen sind, zeigt erst ein Abgleich
Zeile für Zeile.

## 3 Wie der Stellenplan im Personalaufwand abgebildet ist

Die Verwaltung beschreibt jedes Jahr das gleiche Verfahren: Sie erwartet, dass wegen Fluktuation und schwieriger Bewerberlage
Geld übrig bleibt, und „rechnet diese Budgetschwankungen den Tarifsteigerungen vollständig entgegen“ (HH2026_T1 S. 33;
HH2027_T1 S. 37). 2025 ist das eingetreten. Der Personalaufwand lag mit 73,8 Mio. EUR um 1,0 Mio. EUR unter dem Ansatz von
74,8 Mio. EUR (98,6 %; HH2026_T1 S. 128; HH2027_T1 S. 120) [R]. Für 2026 kürzt der Nachtrag den Ansatz deshalb um 1,0 Mio. EUR,
weil „die in der Haushaltsplanung 2026 mit Kosten berücksichtigten unbesetzten Stellen nun doch weiterhin unbesetzt bleiben werden“
(HH2026_NT1 S. 8, 21). Für 2027 steht eine Personaldeckungsreserve von −0,5 Mio. EUR im Plan, ab 2028 keine mehr (HH2027_T1 S. 767).
Je Produkt zeigt sich eine Mischkalkulation [E]: Produkte mit vielen freien Stellen haben 2025 einen niedrigeren Ansatz je Soll-Stelle
und verbrauchen ihn dennoch fast ganz. Die 18 Produkte mit einer Quote unter 80 % hatten 70,6 % ihrer Stellen besetzt und verbrauchten
94,3 % ihres Ansatzes. Ihr Ansatz je Soll-Stelle lag bei 62,4 TEUR, in den Produkten mit 95 bis 100 % Besetzung bei 74,9 TEUR [R].
Wären freie Stellen voll veranschlagt, müssten schwach besetzte Produkte deutlich mehr übrig behalten [E]. Auffällig [Muster]: Für
2027 entfällt der ausgewiesene Abschlag ab 2028, obwohl die Verwaltung dieselbe Fluktuation „in den kommenden Jahren“ erwartet
(HH2027_T1 S. 37, 767).

![Ausschöpfung des Personalansatzes 2025 nach Besetzungsquote](grafiken/ausschoepfung_nach_besetzung.svg)

| Besetzung 30.06.2025 [R] | Produkte | Soll 2025 | besetzt | Ansatz 2025 | Ergebnis 2025 | Ausschöpfung | Ansatz je Soll-Stelle | Ergebnis je besetzter Stelle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| unter 80 % | 18 | 159,5 | 112,6 | 9,9 Mio. EUR | 9,4 Mio. EUR | 94 % | 62.388 EUR | 83.319 EUR |
| 80 bis 90 % | 24 | 347,4 | 294,3 | 25,2 Mio. EUR | 23,9 Mio. EUR | 95 % | 72.440 EUR | 81.301 EUR |
| 90 bis 95 % | 15 | 194,0 | 180,1 | 13,2 Mio. EUR | 13,4 Mio. EUR | 101 % | 68.292 EUR | 74.561 EUR |
| 95 bis 100 % | 19 | 162,8 | 159,0 | 12,2 Mio. EUR | 12,5 Mio. EUR | 102 % | 74.897 EUR | 78.576 EUR |
| über 100 % | 5 | 47,9 | 51,3 | 3,7 Mio. EUR | 3,9 Mio. EUR | 106 % | 77.584 EUR | 76.664 EUR |

Produkte ab 3 Soll-Stellen, Personalaufwand ohne Sachkonto 502100; Ansatz 2025 und Soll/Besetzung 2025 aus HH2026_T1, Ergebnis
2025 aus HH2027_T1. Grenzen der Rechnung: Die Besetzung ist ein Stichtagswert, das Ergebnis ein Jahreswert. Im Ergebnis stecken auch
befristete Kräfte und Projektstellen, die nicht im Soll der Dauerstellen stehen. Unterschiedliche Entgeltgruppen verzerren den
Betrag je Stelle. Die Einstufung „Mischkalkulation“ ist deshalb ein begründeter Befund, kein Nachweis.

**Faktencheck** (Abgleich mit dem Vorbericht und dem Nachtrag)

- *Aussage der Verwaltung:* „Der Landkreis rechnet mit ähnlichen Schwankungen in den kommenden Jahren und rechnet diese
  Budgetschwankungen den Tarifsteigerungen vollständig entgegen.“ (HH2026_T1 S. 33; wortgleich HH2027_T1 S. 37).
- *Zahlen:* 2025 lag der Personalaufwand 1,0 Mio. EUR unter dem Ansatz (98,6 %) [R]. 2026 wird der Ansatz im Nachtrag um
  1,0 Mio. EUR gesenkt (HH2026_NT1 S. 8). Das Geld bleibt also trotz eingerechneter Fluktuation übrig.
- *Bewertung:* **bestätigt**. In beiden Jahren reicht die erwartete Fluktuation aus, der Ansatz wird sogar unterschritten.

- *Aussage der Verwaltung:* „Das führt dazu, dass in einem großen Umfang die in der Haushaltsplanung 2026 mit Kosten
  berücksichtigten unbesetzten Stellen nun doch weiterhin unbesetzt bleiben werden.“ (HH2026_NT1 S. 8).
- *Zahlen:* Je Produkt sinkt der Ansatz je Soll-Stelle mit der Besetzung. In schwach besetzten Produkten waren es 62,4 TEUR, in gut
  besetzten 74,9 TEUR. Schwach besetzte Produkte verbrauchten 2025 trotzdem 94 % ihres Ansatzes [R].
- *Bewertung:* **teilweise**. Unbesetzte Stellen sind mit Kosten enthalten, nach den Zahlen 2025 aber nicht in voller Höhe [E].

- *Aussage der Verwaltung:* „Die neu ausgebrachten Stellen wirken sich mit rund einer Mio. EUR auf den Planansatz aus. Hier ist
  berücksichtigt, dass erfahrungsgemäß nicht alle Stellen für die Dauer des Jahres und in vollem Umfang besetzt werden können.“
  (HH2026_T1 S. 34).
- *Zahlen:* Neu eingeplant wurden 13,1 Stellen, weitere 7,0 sind Entfristungen und „grundsätzlich kostenneutral“ (HH2026_T1 S. 34).
  Mit dem durchschnittlichen Ansatz von 78,6 TEUR je Soll-Stelle 2026 kosten 13,1 Stellen ganzjährig 1,0 Mio. EUR [R]. Der Durchschnitt
  enthält aber auch befristete Kräfte und ist deshalb zu hoch.
- *Bewertung:* **nicht belegt**. Ob ein Abschlag für unterjährige Besetzung eingerechnet ist, lässt sich aus den Planzahlen nicht
  erkennen.

- *Aussage der Verwaltung:* Zur Personaldeckungsreserve 2027 von −0,5 Mio. EUR (HH2027_T1 S. 767) äußert sich der Vorbericht
  nicht (HH2027_T1 S. 37). **keine Aussage**.

| Aussage | Seite | Bewertung |
|---|---|---|
| Durchschnittliche Stellenbesetzung rund 88 % | HH2026_T1 S. 36 | bestätigt |
| 12 % oder 122 VBE fehlen durch Teilzeit | HH2026_T1 S. 36 | teilweise |
| Ist-Besetzung 30.06.2025: 879,862 Stellen | HH2026_T1 S. 34 | widersprüchlich |
| Fluktuation gleicht Tarifsteigerungen vollständig aus | HH2026_T1 S. 33, HH2027_T1 S. 37 | bestätigt |
| Unbesetzte Stellen mit Kosten berücksichtigt | HH2026_NT1 S. 8 | teilweise |
| Neue Stellen rund 1 Mio. EUR, mit Abschlag | HH2026_T1 S. 34 | nicht belegt |
| Personaldeckungsreserve 2027 | HH2027_T1 S. 767 | keine Aussage |

## 4 Grenzen und Stufe 2

- Je Amt liegen nur zwei Stichtage vor (30.06.2025 und 30.06.2026). Für eine Reihe ab 2023 braucht es die Stellenpläne 2024 und 2025
  (`raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf`, `raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf`). Das ist Stufe 2, nach Freigabe
  durch Christian (E-007).
- Ob das Verfahren über die Jahre gewechselt hat, lässt sich erst mit den Vorberichten 2021 bis 2025 prüfen. Die Textfassungen in
  `raw/text/` enthalten dazu Abschnitte zum Personalbudget mit Plan und Ergebnis je Jahr. Sie werden in Stufe 2 ausgewertet und gegen
  die PDFs belegt.
- Die Jahresabschlüsse 2023 und 2024 (`raw/pdf/2023_JA_*`, `2024_JA_*`) liefern den Personalaufwand im Ist, aber keinen Stellenplan.

## 5 KI-Einschätzung T4 [KI]

Dieser Abschnitt ist eine Einschätzung, kein Befund aus dem Plan.

1. Die Kreisverwaltung plant das Personal anscheinend nicht streng „Stelle mal Durchschnittskosten“. Sie geht eher vom aktuellen
   Personal aus und setzt für freie Stellen einen Teil der Kosten an. Die Tarifsteigerungen werden nicht voll veranschlagt, sondern
   gegen die erwartete Fluktuation gerechnet. Das ist eine übliche, aber wenig transparente Mischkalkulation.
2. Dass der Ansatz 2025 trotzdem um 1,0 Mio. EUR unterschritten wurde und 2026 erneut 1,0 Mio. EUR gekürzt werden, spricht dafür,
   dass der Puffer eher großzügig bemessen ist. Für 2027 wäre zu fragen, warum die Reserve auf −0,5 Mio. EUR sinkt und ab 2028 ganz
   entfällt.
3. Der Sprung der Besetzung um 40,7 Stellen bis 30.06.2026 ist der größte in der Reihe. Hält er an, trägt der bisherige Puffer
   nicht mehr, und der Personalaufwand 2027 könnte über dem Ansatz liegen.
4. Für die Sitzung wäre eine Frage an die Verwaltung sinnvoll: Mit welcher Besetzungsquote rechnet die Personalkostenplanung
   2027, und gilt sie für alle Ämter gleich?
