# T4 – Stellenplan über die Haushaltsjahre (Stufe 1 und 2, Langfristreihe 2017 bis 2027)

**Stand:** 03.12.2026, Nachtschicht, Thread „T4 – Stellenplan & Personal“. Stufe 1 (Abschnitte 1 bis 3) beruht auf
`db/haushalt_2026.sqlite` (`HH2026_T1`, Beschluss 2026, und `HH2026_NT1`, 1. Nachtrag) und `db/haushalt.sqlite` (`HH2027_T1`,
Vorlage 2027). Stufe 2 (Abschnitte 4 bis 8) liest die Pläne 2024 und 2025 und die Jahresabschlüsse 2023 und 2024 direkt aus den PDFs
in `raw/pdf/` und die Pläne 2020 bis 2023 aus den Textfassungen in `raw/text/`. Die Datenbanken bleiben unverändert. Alle Tabellen
erzeugt:

```
python3 -I analysen/personal/zeitreihe/teilstellenplaene.py
python3 -I analysen/personal/zeitreihe/auswertung_zeitreihe.py
python3 -I analysen/personal/zeitreihe/personalaufwand_2025.py
python3 -I analysen/personal/zeitreihe/langfrist.py
python3 -I analysen/personal/zeitreihe/befristete.py
python3 -I analysen/personal/zeitreihe/ku_vermerke.py
python3 -I analysen/personal/zeitreihe/grafiken.py
```

**Quellen Stufe 2** (Seite = PDF-Seite):

| dokument_id | Datei | genutzt |
|---|---|---|
| HH2024_KF | `raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf` | Vorbericht Personal S. 32–35, Gesamtergebnisplan S. 116, Gesamtstellenplan S. 122–134, Teilstellenpläne S. 136–268, befristete Stellen S. 269–271 |
| HH2025_T1 | `raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf` | Vorbericht Personal S. 32–35, Gesamtergebnisplan S. 122, Gesamtstellenplan S. 127–139, Teilstellenpläne S. 140–278, befristete Stellen S. 279–282, Teilergebnispläne S. 284–778 |
| JA2023 | `raw/pdf/2023_JA_Jahresabschluss.pdf` | Personalbudget S. 54 (gedruckt S. 44) |
| JA2024 | `raw/pdf/2024_JA_Jahresabschluss.pdf` | Personalbudget S. 57 (gedruckt S. 47) |
| TXT2020_HH | `raw/text/2020_HH-Plan_Textfassung.txt` | Beschluss 2020, Belege mit Zeilennummer (Z.) |
| TXT2021_ENTWURF | `raw/text/2021_Entwurf_HH-Plan_Textfassung.txt` | **Entwurf** 2021, nicht der Beschluss |
| TXT2022_VB, TXT2023_VB | `raw/text/2022_plan.txt`, `raw/text/2023_plan.txt` | Vorberichte 2022 und 2023 |

Belege aus den Textfassungen sind als „Textfassung“ gekennzeichnet (`beleg_art` in den CSV). Sie sind Abschriften, keine
Originalseiten. `langfrist.py` prüft bei jedem Lauf, ob jede zitierte Zahl genau so auf der genannten Seite oder Zeile steht
(`ergebnis/belegpruefung.txt`: 67 Belege, alle gefunden). Die Personalaufwendungen je Produkt aus dem PDF 2025 stimmen in allen
1.800 Werten mit der geprüften Tabelle `wert` in `db/haushalt_2025.sqlite` überein (Zeile 10 und Sachkonto 502100, 2023 bis 2028).
Die Tabelle `stelle` dieser Datenbank ist nicht geprüft und wird nicht verwendet.

**Kennzeichnung (Mustervorlage T8):** ohne Zusatz = Fakt aus dem Plan mit Seite; **[R]** = eigene Rechnung aus Planzahlen;
**[E]** = Einstufung (begründete Annahme); **[Muster]** = regelbasierter Hinweis, kein Urteil; **[KI]** = Einschätzung von T4,
nur im eigenen Abschnitt 10. Beträge in EUR, Stellen als Vollzeitäquivalente.

## Auf einen Blick

- **Zehn Jahre Stellenplan:** Das Soll sank von 929,6 Dauerstellen 2018 auf 906,1 im Jahr 2021 und stieg danach bis 2027 um
  115,5 auf 1.021,6 (TXT2022_VB Z. 1099; HH2027_T1 S. 38) [R]. Die besetzten Stellen folgen mit Abstand. Am 30.06.2026 waren es
  920,6, so viele wie nie in der Reihe [R]. Die Besetzungsquote liegt seit 2018 an jedem Stichtag zwischen 87 % und 91 % [R].
- **Das Personalbudget wird jedes Jahr unterschritten.** Von 2020 bis 2025 lag das Ergebnis des Querbudgets Personal immer unter
  dem Plan. Am größten war die Lücke 2023 mit 2,6 Mio. EUR (96,0 %), am kleinsten 2025 mit 0,5 Mio. EUR (99,4 %) [R].
- **Die Planungsmethode hat sich geändert.** Bis 2022 wurden Stellen „im vollen Umfang berücksichtigt“ (TXT2022_VB Z. 1223). Ab 2023
  wird die erwartete Fluktuation gegen die Tarifsteigerungen gerechnet, 2024 kommt eine negative Personalreserve von 1,5 Mio. EUR
  hinzu (TXT2023_VB Z. 1049; HH2024_KF S. 32). Seitdem schrumpft die Unterschreitung [R]. Es ist also keine reine Vollfinanzierung
  und kein fester Vakanzabschlag, sondern eine Mischkalkulation mit wechselnden Bausteinen [E].
- **Der Ansatz finanziert immer weniger vom Soll.** Gemessen an den tatsächlichen Kosten je besetzter Stelle deckt der Ansatz das
  Soll 2023 zu 94,8 %, 2025 nur noch zu 89,0 % [R]. Die Kosten je besetzter Stelle stiegen 2023 bis 2025 um 12,5 %, im Rahmen der
  TVöD-Abschlüsse (Abschnitt 6.1).
- **Die Finanzplanung wandert.** Jeder neue Plan setzt den Personalaufwand für dieselben Jahre höher an. Für 2027 standen im Plan 2024
  noch 74,8 Mio. EUR, im Plan 2027 sind es 81,8 Mio. EUR (+7,1 Mio. EUR) (HH2024_KF S. 116; HH2027_T1 S. 120) [R]. 2027 liegt erstmals
  unter dem Wert des Vorjahresplans.
- **Ämter:** Das Sozialamt (+33,0 Stellen) und das Jugendamt (+21,6) tragen das Wachstum seit 2019. Das Personalamt ist an allen
  sechs Stichtagen nur zu 68 % bis 80 % besetzt, die Wirtschaftsförderung ist von 95 % (2019) auf 63 % (2025) gefallen [R].
- Befristete Stellen werden meist verlängert, 2025 waren es 26,8 von 33,8 auslaufenden Stellen [R]. Neun ältere
  KU- und KW-Vermerke mit 11 Stellen stehen seit mindestens 2024 unverändert im Stellenplan, beschlossen 2017 bis 2020.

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

## 4 Langfristreihe Stellenplan und Besetzung 2018 bis 2027

Der Stellenplan ist in zwei Phasen verlaufen. Bis 2021 schrumpfte er von 929,6 auf 906,1 Dauerstellen (−23,5). Danach wuchs er in
sechs Jahren um 115,5 Stellen auf 1.021,6 (+12,7 %) (TXT2022_VB Z. 1099; HH2025_T1 S. 33; HH2027_T1 S. 38) [R]. Die Besetzung zog
erst spät mit. Am 30.06.2017 waren 828,1 Stellen besetzt, am 30.06.2020 nur noch 809,8. Bis zum 30.06.2026 stieg die Zahl auf 920,6
(TXT2022_VB Z. 1101; HH2026_T1 S. 34; HH2027_T1 S. 38). Die Lücke zwischen Soll und Besetzung schwankt deshalb stark. 2018 waren
119,4 Stellen unbesetzt, 2021 nur 81,8 und 2025 wieder 122,6 [R]. Die Quote bleibt trotzdem in einem engen Band von 87,2 % bis
91,0 % [R]. Als Gegenbewegung wachsen die befristeten haushaltsfinanzierten Stellen neben dem Stellenplan. 2018 waren es 10,6, 2025
schon 56,8 und 2027 sind es 53,0 (TXT2022_VB Z. 1119; HH2027_T1 S. 40). Ein Teil des Personalbedarfs wird also außerhalb der
Dauerstellen gedeckt. Auffällig [Muster]: Die Vorberichte rechnen ältere Jahre im Nachhinein anders. Die Quote für 2022 steht im
Vorbericht 2025 mit 88,43 %, im Vorbericht 2026 mit 90,97 % (HH2025_T1 S. 33; HH2026_T1 S. 34). Seit 2026 teilt der Vorbericht die
Besetzung durch das Soll des Vorjahres statt durch das Soll desselben Jahres [R]. Ein Hinweis auf die neue Rechenweise fehlt.

![Stellen im Stellenplan und besetzte Stellen 2017 bis 2027](grafiken/stellen_soll_ist.svg)

| Jahr | Soll Dauerstellen | Beleg Soll | besetzt am 30.06. | Beleg besetzt | Quote [R] | unbesetzt [R] | befristet haushaltsfinanziert | Einarbeitung | Projektstellen |
|---|---:|---|---:|---|---:|---:|---:|---:|---:|
| 2017 | – | – | 828,1 | TXT2022_VB Z. 1101 | – | – | – | – | – |
| 2018 | 929,6 | TXT2022_VB Z. 1099 | 810,3 | TXT2022_VB Z. 1101 | 87,2 % | 119,4 | 10,6 | 0,0 | 17,8 |
| 2019 | 910,8 | TXT2022_VB Z. 1099 | 819,0 | HH2025_T1 S. 33 | 89,9 % | 91,8 | 27,5 | 8,0 | 19,8 |
| 2020 | 906,6 | HH2025_T1 S. 33 | 809,8 | HH2026_T1 S. 34 | 89,3 % | 96,8 | 26,1 | 16,3 | 16,8 |
| 2021 | 906,1 | HH2026_T1 S. 34 | 824,3 | HH2027_T1 S. 38 | 91,0 % | 81,8 | 38,8 | 16,0 | 15,3 |
| 2022 | 932,2 | HH2027_T1 S. 38 | 832,6 | HH2027_T1 S. 38 | 89,3 % | 99,6 | 27,5 | 11,0 | 24,1 |
| 2023 | 939,1 | HH2027_T1 S. 38 | 847,4 | HH2027_T1 S. 38 | 90,2 % | 91,8 | 35,1 | 9,3 | 21,2 |
| 2024 | 965,0 | HH2027_T1 S. 38 | 858,8 | HH2027_T1 S. 38 | 89,0 % | 106,2 | 32,6 | 3,5 | 17,6 |
| 2025 | 1.002,5 | HH2027_T1 S. 38 | 879,9 | HH2027_T1 S. 38 | 87,8 % | 122,6 | 56,8 | 7,0 | 19,8 |
| 2026 | 1.021,6 | HH2027_T1 S. 38 | 920,6 | HH2027_T1 S. 38 | 90,1 % | 101,0 | 52,5 | 4,0 | 21,8 |
| 2027 | 1.021,6 | HH2027_T1 S. 38 | – | – | – | – | 53,0 | 2,0 | 15,8 |

Je Wert gilt der jüngste Vorbericht, der ihn nennt. Die Vorberichte führen die Besetzung am 30.06. in der Spalte des Folgejahres;
hier steht sie beim Jahr des Stichtags. Quote = besetzt am 30.06. zu Soll desselben Jahres. Befristete, Einarbeitungs- und
Projektstellen sind Planwerte des Jahres (2018 bis 2019 TXT2022_VB Z. 1119, 1121, 1129; 2020 HH2025_T1 S. 35; 2021 HH2026_T1 S. 36;
ab 2022 HH2027_T1 S. 40). Alle Werte mit Beleg: `ergebnis/stellen_gesamt_lang.csv`; abweichende Angaben älterer Vorberichte:
`ergebnis/stellen_revisionen.csv`.

**Faktencheck** (Vorbericht 2025)

- *Aussage der Verwaltung:* „Die durchschnittliche Stellenbesetzung liegt bei rund 89 v. H.“ (HH2025_T1 S. 35).
- *Zahlen:* Am 30.06.2024 waren 858,831 von 964,996 Stellen besetzt, das sind 89,00 % (HH2025_T1 S. 33) [R].
- *Bewertung:* **bestätigt**.

- *Aussage der Verwaltung:* „Für die Aufgabenerledigung stehen dadurch effektiv 11 v. H. der Stellenanteile nicht als
  Personalkapazität zur Verfügung. Das sind in Summe rund 110 Vollbeschäftigteneinheiten (VBE).“ (HH2025_T1 S. 35). Mit „dadurch“ ist
  die Teilzeit gemeint.
- *Zahlen:* 964,996 Soll-Stellen weniger 858,831 besetzte sind 106,2 Stellen oder 11,0 % [R]. Das ist die gesamte Lücke zwischen Soll
  und Besetzung, also einschließlich unbesetzter Stellen.
- *Bewertung:* **teilweise**. Wie im Vorbericht 2026 stimmt die Rechnung, der Wert umfasst aber mehr als die Teilzeit.

- *Aussage der Verwaltung:* Ist-Besetzung der Soll-Stellen zum 30.06.2024: 858,831 Stellen (HH2025_T1 S. 33).
- *Zahlen:* Der Gesamtstellenplan 2025 nennt 123,200 besetzte Beamtenstellen, 730,112 Beschäftigtenstellen und 4,750 Beamtenstellen
  im Sondervermögen, zusammen 858,062 (HH2025_T1 S. 128, 137, 138) [R]. Die Teilstellenpläne ergeben 859,829 (HH2025_T1 S. 140–278) [R].
- *Bewertung:* **widersprüchlich**. Für denselben Stichtag stehen im Plan 2025 drei Werte. Die Abweichung ist klein (bis 1,8 Stellen),
  wiederholt aber das Muster aus dem Plan 2026 (Abschnitt 1).

## 5 Stellen und Besetzung je Amt 2019 bis 2027

Seit 2019 tragen zwei Ämter fast die Hälfte des Wachstums. In den Teilstellenplänen wuchs das Soll von 906,0 (2019) auf 1.021,6 Stellen (2027), also um 115,6 (TXT2020_HH; HH2027_T1 S. 138–277) [R]. Das Sozialamt wuchs von 76,4 auf 109,5 Stellen
(+33,0), das Jugendamt von 113,3 auf 134,9 (+21,6), zusammen 47 % des Zuwachses [R]. Dahinter folgen das Amt für IT und Kommunikation mit +17,2, davon 12,9
allein 2027 durch die IT-Betreuung der Schulen (siehe `../BERICHT.md`), und das Ausländeramt mit +10,8 [R]. Gegenläufig verlieren das
Amt für Finanzwesen 5,0 Stellen, die Stabsstelle mit Personalrat, Gleichstellung und Rechnungsprüfung 4,8, das Straßenverkehrsamt und
das SGB-II-Team je 2,8 [R]. Bei der Besetzung bleibt das Personalamt an allen sechs Stichtagen schwach, mit Quoten zwischen 68 % und
80 % [R]. Die Wirtschaftsförderung fällt von 95 % (2019) und 100 % (2020) auf 63 % (2025). Ihr Soll stieg im gleichen Zeitraum von
5,0 auf 9,0 Stellen, besetzt sind 5,7 [R]. Das Ausländeramt hatte am 30.06.2024 nur 69 % seiner Stellen besetzt und liegt seitdem bei
85 % bis 87 % [R]. Das Gesundheitsamt hat sich von 80 % (2019) auf 90 % (2026) verbessert [R]. Wo Stellen dauerhaft leer bleiben,
bleibt auch Geld liegen. Die Wirtschaftsförderung verbrauchte 2024 nur 67 % und 2025 nur 70 % ihres Personalansatzes, das
Ausländeramt 85 % und 84 % [R]. Auffällig [Muster]: Das Personalamt verbraucht trotz rund 70 % Besetzung 101 % (2024) und 94 % (2025)
seines Ansatzes. Dort stehen die Springer- und Leerstellen (HH2027_T1 S. 147), die im Ansatz offenbar nicht voll bewertet sind [E].

| Amt | Soll 2019 | Soll 2021 | Soll 2024 | Soll 2027 | Veränderung 2019 bis 2027 [R] | Quote 2019 | Quote 2020 | Quote 2023 | Quote 2024 | Quote 2025 | Quote 2026 | Ausschöpfung 2024 | Ausschöpfung 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 01-1 Stabsstelle Landrat / Beteiligungen | 22,6 | 21,0 | 20,3 | 22,5 | −0,1 | 88 % | 79 % | 103 % | 100 % | 81 % | 88 % | 94 % | 97 % |
| 01-2 Personalrat, Gleichstellungs- u. Seniorenbeauftragung, RPA | 19,4 | 17,2 | 15,2 | 14,6 | −4,8 | 95 % | 90 % | 87 % | 97 % | 90 % | 95 % | 100 % | 96 % |
| 02-1 Personalamt | 27,4 | 28,4 | 36,0 | 33,0 | +5,6 | 72 % | 70 % | 68 % | 80 % | 72 % | 70 % | 101 % | 94 % |
| 02-2 Rechtsamt, öffentliche Ordnung | 37,5 | 35,0 | 37,0 | 39,0 | +1,5 | 88 % | 104 % | 87 % | 89 % | 86 % | 85 % | 102 % | 89 % |
| 02-3 Amt für Finanzwesen | 32,0 | 30,9 | 29,0 | 27,0 | −5,0 | 94 % | 91 % | 95 % | 98 % | 90 % | 90 % | 106 % | 107 % |
| 02-4 Amt für IT und Kommunikation | 22,6 | 24,6 | 25,8 | 39,9 | +17,2 | 90 % | 93 % | 85 % | 85 % | 87 % | 91 % | 102 % | 100 % |
| 02-5 Stabsstelle Organisation, Controlling, Vergabe, Informationssicherheit | 13,9 | 12,8 | 13,6 | 20,7 | +6,8 | 87 % | 83 % | 70 % | 103 % | 82 % | 98 % | 113 % | 90 % |
| 03-1 Amt für Brand- und Katastrophenschutz | 36,1 | 41,5 | 39,4 | 44,3 | +8,2 | 96 % | 96 % | 91 % | 94 % | 89 % | 92 % | 101 % | 104 % |
| 03-2 Straßenverkehrsamt | 50,8 | 50,0 | 47,9 | 48,0 | −2,8 | 95 % | 97 % | 90 % | 90 % | 88 % | 95 % | 96 % | 107 % |
| 04-1 Amt für Bildung und Ausbildungsförderung | 117,0 | 115,8 | 128,1 | 118,8 | +1,9 | 91 % | 88 % | 95 % | 94 % | 95 % | 95 % | 98 % | 97 % |
| 05-1 Stabsstelle Wirtschaftsförderung und Tourismus | 5,0 | 6,0 | 9,0 | 9,0 | +4,0 | 95 % | 100 % | 88 % | 71 % | 63 % | 64 % | 67 % | 70 % |
| 05-2 Amt für Kultur und Sport | 52,9 | 54,8 | 56,7 | 57,3 | +4,5 | 97 % | 94 % | 94 % | 96 % | 95 % | 94 % | 106 % | 104 % |
| 06-1 Sozialamt | 76,4 | 79,5 | 88,3 | 109,5 | +33,0 | 90 % | 88 % | 93 % | 93 % | 81 % | 87 % | 92 % | 98 % |
| 06-2 Ausländeramt | 36,6 | 38,4 | 42,9 | 47,4 | +10,8 | 85 % | 89 % | 82 % | 69 % | 85 % | 87 % | 85 % | 84 % |
| 06-3 Stabsstelle Soziale Steuerung, ÖPNV | 6,1 | 6,1 | 6,1 | 7,1 | +1,0 | 49 % | 65 % | 97 % | 95 % | 96 % | 82 % | 90 % | 107 % |
| 06-4 SGB II | 8,8 | 8,0 | 6,0 | 6,0 | −2,8 | 94 % | 94 % | 79 % | 79 % | 79 % | 79 % | 91 % | 109 % |
| 07 Jugendamt | 113,3 | 114,3 | 130,6 | 134,9 | +21,6 | 91 % | 88 % | 92 % | 87 % | 90 % | 92 % | 89 % | 95 % |
| 08-1 Veterinär- und Lebensmittelüberwachungsamt | 28,5 | 28,5 | 28,5 | 30,5 | +2,0 | 92 % | 95 % | 95 % | 93 % | 91 % | 88 % | 91 % | 103 % |
| 08-2 Gesundheitsamt | 48,6 | 48,6 | 50,8 | 50,3 | +1,7 | 80 % | 81 % | 81 % | 87 % | 91 % | 90 % | 89 % | 102 % |
| 09-1 Amt für Bauordnung und Denkmalschutz | 32,8 | 29,6 | 32,8 | 34,0 | +1,2 | 83 % | 93 % | 90 % | 79 % | 70 % | 85 % | 92 % | 104 % |
| 09-2 Bauamt | 57,5 | 54,9 | 60,4 | 64,2 | +6,8 | 90 % | 95 % | 86 % | 88 % | 96 % | 91 % | 95 % | 104 % |
| 09-3 Umweltamt | 60,0 | 59,5 | 60,5 | 62,5 | +2,5 | 92 % | 90 % | 98 % | 87 % | 86 % | 95 % | 91 % | 96 % |

Quote = besetzt am 30.06. des Jahres zu Soll desselben Jahres, beide aus demselben Teilstellenplan des Folgejahres (Spalten
Vorjahr). Quellen: Soll 2019 und Quote 2019 TXT2020_HH, Soll 2020 TXT2020_HH, Soll 2021 und Quote 2020 TXT2021_ENTWURF (Entwurf),
Soll 2024 und Quote 2023 HH2024_KF S. 136–268, Quote 2024 HH2025_T1 S. 140–278, Quote 2025 HH2026_T1 S. 146–284, Soll 2027 und
Quote 2026 HH2027_T1 S. 138–277. Für 2022 liegt kein Teilstellenplan vor, die Textfassungen 2022 und 2023 enthalten nur den
Vorbericht. Zuordnung der Produkte zu Ämtern nach dem Plan 2027 (HH2027_T1 S. 15) für alle Jahre; zehn Produkte, die 2027 nicht mehr
vorkommen, sind nach ihrer Produktgruppe zugeordnet [E]. Ausschöpfung = Personalaufwand Ergebnis zu Ansatz, je ohne Sachkonto 502100;
2024: Ansatz HH2025_T1, Ergebnis HH2026_T1; 2025: Ansatz HH2026_T1 (Vorjahresspalte, in der Summe gleich dem Beschluss
HH2025_T1), Ergebnis HH2027_T1. Die Werte 2019 bis 2021 stammen aus
Textfassungen. Ihre Summen weichen vom Vorbericht ab: Die Teilstellenpläne 2020 ergeben für den 30.06.2019 813,2 besetzte Stellen, der
Vorbericht nennt 819,0 (TXT2020_HH; HH2025_T1 S. 33) [R]. Je Produkt: `ergebnis/teilstellenplaene.csv`; je Amt:
`ergebnis/stellen_amt_lang.csv`.

## 6 Wie der Stellenplan im Personalaufwand steckt: Methode über die Jahre

Die Kernfrage war, ob Stellen zu 100 % durchfinanziert werden oder ob ein Abschlag eingerechnet ist. Die Antwort ändert sich mit den
Jahren. 2020 bis 2022 plante der Landkreis Stellen „im vollen Umfang“, 2020 und 2021 neue Stellen ab dem geplanten
Besetzungszeitpunkt (TXT2020_HH Z. 988, 1010; TXT2021_ENTWURF Z. 1145, 1252; TXT2022_VB Z. 1223). 2021 waren Tariferhöhungen „noch nicht eingeplant“ (TXT2021_ENTWURF Z. 1145). Ab 2023
plant er weiter volle Stellen, rechnet aber die Tarifsteigerung von über 5 Mio. EUR gegen die erwartete Fluktuation „vollständig
entgegen“ (TXT2023_VB Z. 1043, 1047, 1049). 2024 kommt ein ausgewiesener Abschlag hinzu, eine negative Personalreserve von 1,5 Mio. EUR
(HH2024_KF S. 32; gebucht als Personaldeckungsreserve beim Produkt 61211, HH2025_T1 S. 775). 2025 entfällt sie wieder, 2026 kürzt der
Nachtrag um 1,0 Mio. EUR, 2027 sind −0,5 Mio. EUR geplant (HH2026_NT1 S. 8; HH2027_T1 S. 767). Treiber der Änderung waren die
Unterschreitungen der Vollplanung. 2021 blieben 1,7 Mio. EUR übrig, 2022 2,3 Mio. EUR, 2023 2,6 Mio. EUR [R]. Der Jahresabschluss 2023
nennt die Ursache: Rund 25 Stellen blieben im Jahresdurchschnitt unbesetzt, „obwohl volle Personalaufwendungen eingeplant waren“
(JA2023 S. 54). Als Gegenbewegung schrumpft die Unterschreitung, seit Abschläge eingerechnet werden, auf 1,3 Mio. EUR (2024) und
0,5 Mio. EUR (2025) [R]. 2024 zeigt, wo der Abschlag sitzt. Die Produkte selbst verbrauchten nur 94,6 % ihres Ansatzes (63,8 von
67,5 Mio. EUR ohne Sachkonto 502100), der Abschlag von 1,5 Mio. EUR stand zentral beim Produkt 61211 (HH2025_T1; HH2026_T1) [R].
Die Fachämter planen also weiter mit vollen Stellen, gekürzt wird zentral [E]. Auffällig [Muster]: Ausgewiesen wird der Abschlag nur
in einzelnen Jahren und in wechselnder Höhe (−1,5 / 0 / −1,0 / −0,5 Mio. EUR), obwohl die Vorberichte jedes Jahr dieselbe
Fluktuation erwarten.

![Personalbudget: Ergebnis zu Plan 2020 bis 2025](grafiken/ausschoepfung_personalbudget.svg)

| Jahr | Methode laut Vorbericht oder Jahresabschluss | Beleg | Plan Querbudget Personal | Ergebnis | Differenz [R] | Ausschöpfung [R] |
|---|---|---|---:|---:|---:|---:|
| 2020 | vorhandene Stellen voll, neue ab Besetzung, Stellenpool kostenneutral | TXT2020_HH Z. 988, 1010 | 55,5 Mio. EUR | 55,4 Mio. EUR | −137 TEUR | 99,8 % |
| 2021 | wie 2020, Tariferhöhungen nicht eingeplant (Entwurf) | TXT2021_ENTWURF Z. 1145 | 59,0 Mio. EUR | 57,4 Mio. EUR | −1,7 Mio. EUR | 97,2 % |
| 2022 | Stellen „im vollen Umfang berücksichtigt“ | TXT2022_VB Z. 1223 | 62,7 Mio. EUR | 60,4 Mio. EUR | −2,3 Mio. EUR | 96,3 % |
| 2023 | volle Stellen, Tarifsteigerung gegen Fluktuation gerechnet | TXT2023_VB Z. 1043, 1049; JA2023 S. 54 | 65,4 Mio. EUR | 62,8 Mio. EUR | −2,6 Mio. EUR | 96,0 % |
| 2024 | wie 2023, dazu negative Personalreserve −1,5 Mio. EUR | HH2024_KF S. 32; HH2025_T1 S. 775 | 69,6 Mio. EUR | 68,3 Mio. EUR | −1,3 Mio. EUR | 98,2 % |
| 2025 | Fluktuation gegen Tarif, keine Reserve | HH2025_T1 S. 32 | 74,3 Mio. EUR | 73,9 Mio. EUR | −0,5 Mio. EUR | 99,4 % |
| 2026 | wie 2025; Nachtrag −1,0 Mio. EUR für unbesetzte Stellen | HH2026_T1 S. 33; HH2026_NT1 S. 8 | 79,8 Mio. EUR, nach Nachtrag 78,8 Mio. EUR | – | – | – |
| 2027 | wie 2025, Personaldeckungsreserve −0,5 Mio. EUR, ab 2028 keine | HH2027_T1 S. 37, 767 | 81,3 Mio. EUR | – | – | – |

Plan und Ergebnis des Querbudgets 99-1 Personal (Aufwendungen) aus dem jeweils nächsten Vorbericht oder Jahresabschluss: 2020
TXT2021_ENTWURF Z. 1010 und TXT2022_VB Z. 1085; 2021 TXT2022_VB Z. 1085 und TXT2023_VB Z. 1035; 2022 TXT2023_VB Z. 1035 und HH2024_KF
S. 32; 2023 JA2023 S. 54; 2024 JA2024 S. 57; 2025 HH2025_T1 S. 32 und HH2027_T1 S. 37. Das Querbudget ist nicht deckungsgleich mit
Zeile 10 des Gesamtergebnisplans. Dort lag die Ausschöpfung 2023 bei 95,2 %, 2024 bei 96,8 % und 2025 bei 98,6 % (HH2025_T1 S. 122;
HH2026_T1 S. 128; HH2027_T1 S. 120) [R]. Alle Werte: `ergebnis/personalbudget_lang.csv`.

**Faktencheck** (Vorberichte 2022 bis 2025, Jahresabschlüsse 2023 und 2024)

- *Aussage der Verwaltung:* „Im Sinne der Grundsätze von Haushaltswahrheit und Haushaltsklarheit wurden Stellen im vollen Umfang
  berücksichtigt, sofern zum gegenwärtigen Zeitpunkt keine anteilige Besetzung … bekannt ist.“ (TXT2022_VB Z. 1223, Textfassung).
- *Zahlen:* 2022 blieb das Ergebnis 2,3 Mio. EUR unter dem Plan (96,3 %) [R]. Der Jahresabschluss 2023 bestätigt für das Folgejahr
  „volle Personalaufwendungen“ für unbesetzte Stellen (JA2023 S. 54).
- *Bewertung:* **bestätigt**. Die Unterschreitung ist die erwartbare Folge einer Vollplanung bei rund 90 % Besetzung [E].

- *Aussage der Verwaltung:* Die Fluktuation „hatte in den vergangenen Jahren regelmäßig zur Folge, dass das eingeplante
  Personalbudget in der unterjährigen Bewirtschaftung nicht vollständig aufgebraucht wurde“ (HH2024_KF S. 32).
- *Zahlen:* 2020 bis 2022 lag das Ergebnis jedes Jahr unter dem Plan, um 0,1, 1,7 und 2,3 Mio. EUR [R].
- *Bewertung:* **bestätigt**.

- *Aussage der Verwaltung:* „So sind im Jahresdurchschnitt ca. 25 Stellen (zusammengerechnet) unbesetzt geblieben, obwohl volle
  Personalaufwendungen eingeplant waren = ca. 1.800.000,00 EUR.“ (JA2023 S. 54).
- *Zahlen:* 1,8 Mio. EUR durch 25 Stellen sind 72 TEUR je Stelle [R]. Der Ansatz 2023 lag bei 70,6 TEUR je Soll-Stelle (66,3 Mio. EUR
  durch 939,1 Stellen; HH2024_KF S. 116; HH2027_T1 S. 38) [R]. Die Gesamtunterschreitung 2023 betrug 2,6 Mio. EUR (JA2023 S. 54).
- *Bewertung:* **bestätigt**. Betrag je Stelle und Gesamtbetrag passen zusammen. Am 30.06.2023 waren allerdings 91,8 Stellen nicht
  besetzt (Abschnitt 4); die 25 Stellen sind also nur der Teil, der über das ganze Jahr frei blieb [E].

- *Aussage der Verwaltung:* „Der Landkreis geht von ähnlichen Schwankungen in den kommenden Jahren aus und rechnet daher 1,5 Mio. EUR
  als negative Personalreserve dagegen.“ (HH2024_KF S. 32).
- *Zahlen:* Der Teilergebnisplan 61211 führt für 2024 das Konto 501999 Personaldeckungsreserve mit −1.500.000 EUR (HH2025_T1 S. 775).
  Das Ergebnis 2024 lag trotzdem 1,3 Mio. EUR unter dem Plan (JA2024 S. 57).
- *Bewertung:* **bestätigt**. Die Reserve ist gebucht und reichte nicht ganz aus.

- *Aussage der Verwaltung:* „So waren zum Zeitpunkt der Personalkostenplanung für das Jahr 2024 in Summe 47 freie Planstellen
  berücksichtigt. Nach Abschluss des Jahres 2024 ist festzustellen, dass im Jahresdurchschnitt ca. 45 Stellen unbesetzt geblieben
  sind.“ (JA2024 S. 57).
- *Zahlen:* Der Plan 2024 nennt keine Zahl freier Planstellen. Am 30.06.2024 waren 106,2 Soll-Stellen nicht besetzt, gerechnet in
  Stellenanteilen einschließlich Teilzeit (HH2025_T1 S. 33) [R]. Ob „berücksichtigt“ heißt, dass die 47 Stellen mit Kosten oder ohne
  Kosten eingeplant waren, sagt der Text nicht.
- *Bewertung:* **nicht belegt**. Die Aussage lässt sich aus dem Plan weder bestätigen noch widerlegen.

- *Aussage der Verwaltung:* „Die neu ausgebrachten Stellen wirken sich mit rund einer Mio. EUR auf den Planansatz aus. Hier ist
  berücksichtigt, dass erfahrungsgemäß nicht alle Stellen für die Dauer des Jahres und in vollem Umfang besetzt werden können.“
  (HH2024_KF S. 32). Für 2025 nennt der Vorbericht „ca. 2,0 Mio. EUR“ mit derselben Begründung (HH2025_T1 S. 32).
- *Zahlen:* 2024 kamen 25,85 neue Dauerstellen hinzu, 2025 37,501 (HH2027_T1 S. 38). Mit dem durchschnittlichen Ansatz je Soll-Stelle
  (73,2 TEUR 2024, 74,7 TEUR 2025) kosten sie ganzjährig 1,9 und 2,8 Mio. EUR [R]. Die genannten Beträge entsprechen 53 % und 71 %
  davon [R]. Der Durchschnitt enthält aber auch Befristete und Höhergruppierte.
- *Bewertung:* **nicht belegt**. Die Größenordnung passt zu einem Abschlag, rechnen lässt er sich aus dem Plan nicht.

| Aussage | Seite | Bewertung |
|---|---|---|
| Stellen „im vollen Umfang berücksichtigt“ (2022) | TXT2022_VB Z. 1223 | bestätigt |
| Budget in den Vorjahren regelmäßig nicht aufgebraucht | HH2024_KF S. 32 | bestätigt |
| 25 Stellen unbesetzt trotz voller Personalaufwendungen, ca. 1,8 Mio. EUR | JA2023 S. 54 | bestätigt |
| Negative Personalreserve 1,5 Mio. EUR | HH2024_KF S. 32 | bestätigt |
| 47 freie Planstellen berücksichtigt, 45 unbesetzt | JA2024 S. 57 | nicht belegt |
| Neue Stellen rund 1 Mio. EUR (2024) und 2,0 Mio. EUR (2025), mit Abschlag | HH2024_KF S. 32; HH2025_T1 S. 32 | nicht belegt |
| Durchschnittliche Stellenbesetzung rund 89 % | HH2025_T1 S. 35 | bestätigt |
| 11 % oder rund 110 VBE fehlen durch Teilzeit | HH2025_T1 S. 35 | teilweise |
| Ist-Besetzung 30.06.2024: 858,831 Stellen | HH2025_T1 S. 33 | widersprüchlich |

### 6.1 Personalaufwand je Stelle und Abgleich mit den Tarifsteigerungen

Der Personalaufwand je Stelle zeigt, wie viel vom Stellenplan der Ansatz tatsächlich finanziert. Je besetzter Stelle kostete das
Personal 2023 im Schnitt aller Ämter (Summe der Produkte ohne Amt 10 und ohne Sachkonto 502100) 69,4 TEUR, 2024 74,3 TEUR und 2025 78,1 TEUR (+12,5 % in zwei Jahren) [R]. Der Ansatz je
Soll-Stelle lag 2024 und 2025 dagegen bei nur 70,0 TEUR und steigt bis 2027 auf 75,3 TEUR [R]. Rechnet man auf der Basis des ganzen Gesamtergebnisplans (Zeile 10, mit 502100) den Ansatz je Soll-Stelle gegen die
tatsächlichen Kosten je besetzter Stelle (74,5 TEUR 2023, 83,9 TEUR 2025), deckt er das Soll 2023 zu 94,8 %, 2024 zu 91,9 % und 2025 zu 89,0 % (Gesamtergebnisplan
Zeile 10; HH2025_T1 S. 122; HH2026_T1 S. 128; HH2027_T1 S. 120; Stellen HH2027_T1 S. 38) [R]. Treiber ist die wachsende Zahl
freier Stellen, die nicht mehr voll mitfinanziert werden. Der Anteil sinkt fast im Gleichschritt mit der Besetzungsquote von 90,2 %
auf 87,8 % [R]. Das ist der rechnerische Kern des Methodenwechsels: 2025 deckt der Ansatz ungefähr die besetzten Stellen, für freie
Stellen bleibt wenig übrig [E]. Als Gegenbewegung steigt die Zahl der befristeten Kräfte, die im Aufwand stecken, aber nicht im Soll.
Zählt man befristete, Einarbeitungs- und Projektstellen auf beiden Seiten mit, ändert sich das Bild kaum: 95,4 %, 92,5 % und 90,0 %
(HH2027_T1 S. 40) [R]. Werte: `ergebnis/deckung_soll.csv`.

**Abgleich mit den Tarifsteigerungen (Plausibilisierung).** Die Tarifeinigung TVöD vom 22.04.2023 brachte steuerfreie
Inflationsausgleichszahlungen von 1.240 EUR im Juni 2023 und je 220 EUR von Juli 2023 bis Februar 2024 sowie ab 01.03.2024 eine
Erhöhung der Tabellenentgelte um 200 EUR und danach 5,5 %, mindestens 340 EUR (Pressemitteilung VKA, 22.04.2023,
https://oeffentlicher-dienst.info/tvoed/tr/2023/pressemitteilung.vka.5.html, abgerufen 03.12.2026). Der Vorbericht 2024 rechnet das
für die Beschäftigtenstruktur des Kreises in „rund 11,5 %“ um (HH2024_KF S. 32). Die Einigung 2025 bringt 3,0 % ab 01.04.2025,
mindestens 110 EUR, und 2,8 % ab 01.05.2026 (Pressemitteilung BMI, https://oeffentlicher-dienst.info/tvoed/tr/2025/pressemitteilung.bmi.5.html,
abgerufen 03.12.2026; ebenso HH2026_T1 S. 33). Für 2027 nimmt der Plan 3 % ab 01.04.2027 und für Beamte 2 % ab 01.03.2027 an
(HH2027_T1 S. 37).

- *2023 auf 2024:* Erwartet [E] sind rund 6 % bis 7 %. 11,5 % wirken 2024 zehn Monate, gleichzeitig fallen 2.120 EUR Inflationsausgleich
  je Vollzeitkraft weg (2.560 EUR 2023, 440 EUR 2024). Gemessen sind +7,0 % [R]. **plausibel**.
- *2024 auf 2025:* Erwartet [E] sind rund 3,5 % bis 4 %: zwei weitere Monate der Erhöhung 2024 (knapp 2 %) und neun Monate mit 3,0 % (gut 2 %),
  abzüglich des letzten Inflationsausgleichs. Gemessen sind +5,2 % [R]. Der Rest passt zu Stufenaufstiegen und zum Sprung der
  befristeten haushaltsfinanzierten Stellen von 32,6 auf 56,8, deren Kosten im Aufwand stehen, aber nicht in der Besetzung zählen
  (HH2027_T1 S. 40) [E]. **plausibel, mit Frage**.
- Der Ansatz je Soll-Stelle 2025 (70,0 TEUR) liegt nicht höher als 2024, obwohl der Vorbericht 2025 mit „ca. 5 v. H.“ Tarifsteigerung
  ab 01.01.2025 plant (HH2025_T1 S. 32) [R]. Die Tarifsteigerung ist also durch einen höheren Abschlag für freie Stellen ausgeglichen;
  das ist die im Vorbericht beschriebene Verrechnung „vollständig entgegen“ in Zahlen [E].

**Je Amt** (ohne Sachkonto 502100, Zuordnung nach HH2027_T1 S. 15). Die Werte streuen stark, auch weil die Entgeltgruppen verschieden
sind. Das Amt für Bildung liegt 2025 bei 64 TEUR je besetzter Stelle, die IT bei 85 TEUR [R]; im Bildungsamt
überwiegen niedrigere Entgeltgruppen, etwa Schulsekretariate und Hausmeister [E].
Auffällig [Muster] sind Ämter, deren Aufwand je besetzter Stelle 2023 bis 2025 mehr als 10 Punkte vom Durchschnitt (+12,5 %) abweicht
oder deren Ansatz je Soll-Stelle um mehr als 25 % schwankt. Sie sind hier mit möglicher Erklärung oder als Frage markiert:

- *09-1 Amt für Bauordnung und Denkmalschutz:* +34,3 %, von 69,3 auf 93,1 TEUR je besetzter Stelle. Die Besetzung am Stichtag sank
  2025 auf 70 % (Abschnitt 5), der Aufwand nicht im gleichen Maß. Möglich sind unterjährige Neubesetzungen nach dem Stichtag oder
  befristete Kräfte [E]. **Frage an die Verwaltung.**
- *01-1 Stabsstelle Landrat / Beteiligungen:* +38,2 %, Besetzung am Stichtag 2025 nur 81 %. Gleiche Lage wie 09-1 [E]. **Frage.**
- *06-3 Stabsstelle Soziale Steuerung, ÖPNV:* 114,8 TEUR je besetzter Stelle 2025 und ein Ansatz von 122 bis 129 TEUR je Soll-Stelle
  ab 2026, fast das Doppelte des Durchschnitts, bei nur 5,8 besetzten Stellen [R]. In so kleinen Einheiten verzerren einzelne
  Leitungsstellen oder Kosten ohne Stelle (zum Beispiel Erstattungen) den Wert [E]. **Frage an die Verwaltung.**
- *06-4 SGB II:* −11,7 % und mit 47 bis 55 TEUR der niedrigste Ansatz je Soll-Stelle [R]. Bei 4,8 besetzten Stellen genügt eine
  Erstattung oder Teilzeit, um das zu erklären [E]. **Frage.**
- *06-2 Ausländeramt:* 2025 so teuer je Stelle wie 2023 (69,0 TEUR) trotz Tarifsteigerung [R]. Die Besetzung stieg von 69 % auf 85 %;
  neue Kräfte beginnen in niedrigen Stufen [E]. **plausibel.**
- *02-1 Personalamt:* Ansatz je Soll-Stelle von 56,1 TEUR (2024) auf 89,6 TEUR (2026) [R]. Im Personalamt stehen Springer- und
  Leerstellen (HH2027_T1 S. 147); ob dort auch Kosten für Auszubildende ohne Soll-Stelle veranschlagt sind, sagt der Plan nicht [E].
  **Frage.**
- *05-2 Amt für Kultur und Sport:* Ansatz je Soll-Stelle 2027 93,4 TEUR nach 78,1 TEUR 2026 [R]. Die 15,5 befristeten
  Musikschullehrkräfte stehen im Aufwand, aber nicht im Soll (Abschnitt 8) [E]. **plausibel.**
- *02-4 IT und 05-1 Wirtschaftsförderung:* Der Ansatz je Stelle schwankt um mehr als 25 %. Bei der IT erklärt der Wechsel der
  IT-Betreuung der Schulen 2027 den Sprung (`../BERICHT.md`), bei der Wirtschaftsförderung (5,7 besetzte Stellen) der kleine Nenner [E].

| Amt | besetzt 30.06.2025 | Ergebnis je besetzte Stelle 2023 | 2024 | 2025 | Veränderung 2023 bis 2025 | Ansatz je Soll-Stelle 2024 | 2025 | 2026 | 2027 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 01-1 Stabsstelle Landrat / Beteiligungen | 16,7 | 65,3 | 74,3 | 90,2 | +38,2 % | 76,0 | 75,7 | 77,2 | 73,6 |
| 01-2 Personalrat, Gleichstellungs- u. Seniorenbeauftragung, RPA | 13,9 | 68,0 | 71,9 | 77,5 | +14,0 % | 70,6 | 72,9 | 72,2 | 72,4 |
| 02-1 Personalamt | 25,1 | 81,9 | 76,3 | 91,4 | +11,6 % | 56,1 | 71,5 | 89,6 | 91,0 |
| 02-2 Rechtsamt, öffentliche Ordnung | 32,8 | 66,1 | 70,7 | 73,5 | +11,3 % | 63,2 | 70,4 | 70,8 | 72,1 |
| 02-3 Amt für Finanzwesen | 26,2 | 65,6 | 68,8 | 73,3 | +11,7 % | 63,8 | 62,0 | 70,5 | 65,0 |
| 02-4 Amt für IT und Kommunikation | 24,3 | 77,6 | 81,7 | 85,1 | +9,7 % | 68,3 | 74,4 | 78,9 | 89,6 |
| 02-5 Stabsstelle Organisation, Controlling, Vergabe, Informationssicherheit | 16,8 | 75,0 | 67,8 | 80,2 | +7,0 % | 73,6 | 71,0 | 83,6 | 80,9 |
| 03-1 Amt für Brand- und Katastrophenschutz | 39,6 | 69,4 | 74,7 | 73,8 | +6,4 % | 70,9 | 64,7 | 68,6 | 69,6 |
| 03-2 Straßenverkehrsamt | 42,1 | 61,6 | 64,4 | 69,5 | +12,9 % | 60,5 | 57,0 | 64,8 | 64,9 |
| 04-1 Amt für Bildung und Ausbildungsförderung | 124,4 | 58,7 | 64,0 | 64,3 | +9,6 % | 61,1 | 63,1 | 66,7 | 61,5 |
| 05-1 Stabsstelle Wirtschaftsförderung und Tourismus | 5,7 | 82,3 | 78,6 | 84,4 | +2,7 % | 83,8 | 76,3 | 55,1 | 72,1 |
| 05-2 Amt für Kultur und Sport | 54,7 | 79,1 | 85,7 | 90,1 | +13,9 % | 77,9 | 82,3 | 78,1 | 93,4 |
| 06-1 Sozialamt | 83,7 | 71,9 | 76,8 | 79,3 | +10,3 % | 77,5 | 65,9 | 71,5 | 73,6 |
| 06-2 Ausländeramt | 36,8 | 69,0 | 72,0 | 69,0 | −0,0 % | 59,7 | 70,1 | 66,1 | 65,4 |
| 06-3 Stabsstelle Soziale Steuerung, ÖPNV | 5,8 | 78,7 | 94,9 | 114,8 | +45,8 % | 99,8 | 102,5 | 129,1 | 122,4 |
| 06-4 SGB II | 4,8 | 73,5 | 62,9 | 65,0 | −11,7 % | 54,7 | 47,1 | 52,3 | 50,3 |
| 07 Jugendamt | 122,2 | 72,6 | 78,7 | 79,5 | +9,5 % | 77,0 | 75,7 | 77,5 | 80,7 |
| 08-1 Veterinär- und Lebensmittelüberwachungsamt | 26,9 | 75,3 | 78,7 | 82,1 | +9,0 % | 80,7 | 72,3 | 74,8 | 85,1 |
| 08-2 Gesundheitsamt | 45,3 | 71,3 | 78,0 | 87,0 | +22,0 % | 75,0 | 78,0 | 88,6 | 78,6 |
| 09-1 Amt für Bauordnung und Denkmalschutz | 23,8 | 69,3 | 79,3 | 93,1 | +34,3 % | 68,8 | 62,7 | 68,2 | 74,1 |
| 09-2 Bauamt | 56,2 | 69,2 | 71,8 | 78,6 | +13,6 % | 65,4 | 71,2 | 74,2 | 75,1 |
| 09-3 Umweltamt | 52,3 | 69,7 | 77,8 | 80,3 | +15,2 % | 74,9 | 72,5 | 70,8 | 74,8 |
| **alle Ämter ohne 10** | 880,9 | 69,4 | 74,3 | 78,1 | +12,5 % | 70,0 | 70,0 | 73,6 | 75,3 |

Ergebnis je besetzte Stelle = Personalaufwand Ergebnis ohne 502100 durch besetzte Stellen am 30.06. desselben Jahres; Ansatz je
Soll-Stelle = Ansatz ohne 502100 durch Soll desselben Jahres; Beträge in TEUR [R]. Quellen wie Abschnitt 5; Ansatz 2026 HH2026_T1
(Beschluss, ohne Nachtrag), Ansatz 2027 HH2027_T1. Der Aufwand enthält befristete Kräfte, die nicht im Soll stehen, deshalb liegen
alle Werte etwas zu hoch. Spalten `einst_ergebnis_je_besetzte_stelle_*` und `einst_ansatz_je_soll_stelle_*` in
`ergebnis/stellen_amt_lang.csv`.

## 7 Wandernde Finanzplanung beim Personalaufwand

Jeder neue Haushaltsplan hat den Personalaufwand für dieselben Jahre höher angesetzt als der Plan davor. Für 2026 standen im Plan
2024 73,4 Mio. EUR, im Plan 2025 77,1 Mio. EUR und im Beschluss 2026 80,3 Mio. EUR (HH2024_KF S. 116; HH2025_T1 S. 122; HH2026_T1
S. 128). Für 2027 stieg der Wert von 74,8 Mio. EUR (Plan 2024) auf 82,9 Mio. EUR (Plan 2026) [R]. Treiber sind nach den Vorberichten die Tarifabschlüsse und
neue Stellen; in den Finanzplanungsjahren schreiben die Pläne dagegen meist nur gut 2 % pro Jahr fort [E]. Der Plan 2024 rechnet für 2025 bis
2027 mit je 1,9 % bis 2,0 % Zuwachs, der Plan 2026 mit 3,2 % bis 3,5 % [R]. Als Gegenbewegung bleibt das Ergebnis unter dem Ansatz
des eigenen Jahres. 2024 lag es 2,2 Mio. EUR unter dem Ansatz, 2025 aber schon 1,8 Mio. EUR über dem, was der Plan 2024 für 2025
vorgesehen hatte (HH2026_T1 S. 128; HH2027_T1 S. 120) [R]. Auffällig [Muster]: Der Plan 2027 setzt das Jahr 2027 erstmals niedriger
an als der Vorjahresplan, mit 81,8 statt 82,9 Mio. EUR (−1,0 Mio. EUR), und schreibt danach wieder nur mit 2,0 % bis 2,4 % pro Jahr fort
(HH2027_T1 S. 120) [R]. Nach dem Muster der Vorjahre ist zu erwarten, dass die Jahre 2028 bis 2030 im nächsten Plan wieder steigen [E].

![Personalaufwand in der Finanzplanung der Pläne 2024 bis 2027](grafiken/finanzplanung_wandernd.svg)

| Personalaufwand Zeile 10 | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Beleg |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Plan 2024 | 70,6 | 72,0 | 73,4 | 74,8 | | | | HH2024_KF S. 116 |
| Plan 2025 | | 74,8 | 77,1 | 78,6 | 80,8 | | | HH2025_T1 S. 122 |
| Plan 2026 | | | 80,3 | 82,9 | 85,8 | 88,8 | | HH2026_T1 S. 128 |
| Plan 2027 | | | | 81,8 | 83,8 | 85,5 | 87,2 | HH2027_T1 S. 120 |
| Ergebnis | 68,4 | 73,8 | | | | | | HH2026_T1 S. 128; HH2027_T1 S. 120 |

Mio. EUR, Gesamtergebnisplan Zeile 10 einschließlich Sachkonto 502100. Erste Spalte je Plan = Ansatz des Planjahres, danach
Finanzplanung. Der Nachtrag 2026 senkt den Ansatz 2026 auf 79,3 Mio. EUR (HH2027_T1 S. 120). Werte: `ergebnis/finanzplanung_wandernd.csv`.

## 8 Befristete Stellen und ältere KU- und KW-Vermerke

Befristete Stellen laufen selten wirklich aus. Von den Stellen, die laut informatorischem Teil 2025 im Jahr 2025 enden sollten
(22 Zeilen, 33,8 Stellen), stehen 14 Zeilen mit 26,8 Stellen im Plan 2026 mit späterem Enddatum wieder (HH2025_T1 S. 279–282; HH2026_T1
S. 285–287) [R]. Größter Posten sind 15,5 Stellen für Musikschullehrkräfte („Übernahme Honorarkräfte“), befristet bis 31.12.2025 und
im Plan 2026 bis 31.12.2027 verlängert (HH2025_T1 S. 281; HH2026_T1 S. 286). 2024 wurden 5 von 11 auslaufenden Zeilen verlängert
(5,0 von 10,0 Stellen), 2026 sind es 7 von 14 (HH2024_KF S. 269–271; HH2027_T1 S. 278–279) [R]. Als Gegenbewegung enden vor allem
Einarbeitungsstellen und kurze Projekte wie „Demokratie leben“ oder die beiden Stellen „Mitarbeiter/-in LAGA“ [R].

| Planjahr | auslaufende Zeilen | Stellen | davon im Folgeplan verlängert | Stellen | Beleg |
|---|---:|---:|---:|---:|---|
| 2024 | 11 | 10,0 | 5 | 5,0 | HH2024_KF S. 269–271; HH2025_T1 S. 279–281 |
| 2025 | 22 | 33,8 | 14 | 26,8 | HH2025_T1 S. 279–282; HH2026_T1 S. 285–287 |
| 2026 | 14 | 14,0 | 7 | 7,0 | HH2026_T1 S. 285–287; HH2027_T1 S. 278–279 |

„Auslaufend“ = Enddatum im Planjahr. Zuordnung zum Folgeplan über Funktion und Entgeltgruppe [E]; sie ist eine Näherung, weil die
Pläne keine Stellennummer führen. Bei den Musikschullehrkräften sind die drei Zeilen 2025 (15,5, 0,5 und 0,25 Stellen) derselben Zeile
2026 mit 15,5 Stellen zugeordnet. Je Zeile: `ergebnis/befristete_zeilen.csv`, `ergebnis/befristete_fortschreibung.csv`.

Die 13 Stellen mit KU- oder KW-Vermerk ohne Stichtag im Plan 2027 sind alte Vermerke. Neun von elf Vermerken (11 Stellen) nennen einen
Beschluss oder eine Stellenbewertung aus 08/2017 bis 12/2020. Alle neun stehen bereits im Stellenplan 2024 und unverändert in den
Plänen 2025 bis 2027 (HH2024_KF S. 122–131; HH2027_T1 S. 126–135). Bei fünf der neun greift der Vermerk erst „nach Ausscheiden
Stelleninhaber“, etwa bei den drei Hallenwartstellen (lt. StB 05/2019) und der Finanzwirtschaft (lt. StB 08/2017) (HH2027_T1 S. 130,
134, 135). Zwei Vermerke tragen nur „nach Stellenbewertung“ und lassen sich nicht eindeutig zurückverfolgen. Auffällig [Muster]: Die
Vermerke sind seit vier bis neun Jahren beschlossen und noch nicht umgesetzt. Bei den an das Ausscheiden gebundenen Vermerken liegt
es nahe, dass die Stelleninhaber noch im Dienst sind [E]. Je Vermerk mit Fundstelle je Plan: `ergebnis/ku_kw_herkunft.csv`.

## 9 Grenzen

- Die Textfassungen 2020 bis 2023 sind Abschriften. Ihre Summen weichen teils vom Vorbericht ab (Abschnitt 5). 2021 liegt nur als
  Entwurf vor. Für 2022 gibt es keinen Teilstellenplan, deshalb fehlt der Stichtag 30.06.2021 und 30.06.2022 je Amt.
- Der Plan 2024 liegt nur als Kurzfassung vor, ohne Teilergebnispläne je Produkt. Ansatz 2023 und Ansatz 2024 je Produkt stammen
  deshalb aus der Vorjahresspalte des Plans 2025 und können Nachträge enthalten.
- Die Gesamtstellentabelle des Vorberichts 2024 ist im PDF ein Bild ohne Text. Die Werte 2024 stammen deshalb aus den späteren
  Vorberichten (HH2025_T1 bis HH2027_T1).
- Querbudget 99-1 und Zeile 10 des Gesamtergebnisplans sind verschieden abgegrenzt. Die Abschnitte nennen jeweils, welche Größe gemeint
  ist.
- Die Zuordnung befristeter Stellen über Funktion und Entgeltgruppe ist eine Näherung (Abschnitt 8).

## 10 KI-Einschätzung T4 [KI]

Dieser Abschnitt ist eine Einschätzung, kein Befund aus dem Plan.

1. Die Kreisverwaltung plant das Personal anscheinend nicht streng „Stelle mal Durchschnittskosten“. Bis 2022 wurden volle Stellen
   geplant, und es blieben jedes Jahr Millionen übrig. Seit 2023 gleicht die Verwaltung das aus, indem sie Tarifsteigerungen nicht voll
   veranschlagt und in manchen Jahren einen zentralen Abschlag bucht. Das ist eine übliche, aber wenig transparente Mischkalkulation.
   Für den Kreistag ist nicht erkennbar, wie hoch der Abschlag in einem Jahr tatsächlich ist.
2. Die Methode wirkt. Die Unterschreitung fiel von 2,6 Mio. EUR (2023) auf 0,5 Mio. EUR (2025). Damit wird der Puffer aber auch
   kleiner. Der Sprung der Besetzung um 40,7 Stellen bis 30.06.2026 ist der größte in der Reihe. Hält er an, reicht der Puffer 2027
   nicht mehr, und der Personalaufwand könnte über dem Ansatz liegen.
3. Die Finanzplanung unterschätzt den Personalaufwand systematisch. Bis zum Plan 2026 legte jeder neue Plan für dieselben Jahre 3 bis
   4 Mio. EUR drauf.
   Für die Haushaltsberatung 2027 heißt das: Die Werte 2028 bis 2030 sind eher Untergrenzen.
4. Ämter mit dauerhaft niedriger Besetzung (Personalamt, Wirtschaftsförderung, zeitweise Ausländeramt) sind Kandidaten für eine
   Prüfung, ob die Stellen noch gebraucht werden oder ob die Besetzung an Bewerbern scheitert.
5. Befristete Stellen, die Jahr für Jahr verlängert werden (Musikschule, Fachberatung KITA, Sozialarbeit), sind faktisch Dauerbedarf.
   Sie gehörten dann in den Stellenplan (§ 5 KomHVO LSA, zitiert nach HH2027_T1 S. 38).
6. Fragen an die Verwaltung: Mit welcher Besetzungsquote rechnet die Personalkostenplanung 2027, und gilt sie für alle Ämter gleich?
   Wie hoch ist der nicht ausgewiesene Abschlag aus der Verrechnung mit den Tarifsteigerungen? Warum entfällt die
   Personaldeckungsreserve ab 2028?
