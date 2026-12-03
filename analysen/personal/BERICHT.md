# T4 – Stellenplan & Personal, Abschnitt 1: Haushalt 2027

**Stand:** 03.12.2026, Thread „T4 – Stellenplan & Personal“. Grundlage ist `db/haushalt.sqlite` (main, geprüft) mit dem Dokument
`HH2027_T1`, also Teil I des Haushaltsplans 2027 zur Beschlussvorlage BV 062/2026 (Planstand **Vorlage**, Kreistag 09.12.2026).
Alle Seitenangaben beziehen sich auf `HH2027_T1`. Die Tabellen erzeugt `python3 -I analysen/personal/auswertung_2027.py`
(Ausgabe in `analysen/personal/ergebnis_2027/`, Abstimmungen in `pruefungen.txt`, alle „ok“).

**Umfang (E-007, E-009):** Ausgewertet sind nur der Plan 2027 und seine Vergleichsspalten, also Ergebnis 2025, Ansatz 2026,
Ansatz 2027 und Finanzplanung 2028–2030 sowie die Stellen Soll 2026, Soll 2027 und Ist 30.06.2026. Ob eine befristete Stelle
fortgeschrieben wurde oder ein Ansatz über Jahre zu hoch lag, zeigt erst der Vergleich mit den Plänen 2024–2026 (Abschnitt 2, E-013).

**Kennzeichnung (Mustervorlage T8):** ohne Zusatz = Fakt aus dem Plan mit Seite; **[R]** = eigene Rechnung aus Planzahlen;
**[Muster]** = regelbasierter Hinweis nach E-011, kein Urteil; **[KI]** = Einschätzung von T4, nur im eigenen Abschnitt 8.
Beträge in EUR. Stellen mit einer Nachkommastelle, außer der Plan hat mehr.

## Auf einen Blick

Die Zahl der Dauerstellen bleibt 2027 mit 1.021,599 Stellen genau gleich (S. 38). Unter dieser Summe ändern sich aber 110 Zeilen
des Stellenplans, und 35 Stellen werden zum 31.12.2026 höher bewertet (S. 126–135). Der Personalaufwand steigt um 2,5 Mio. EUR
auf 81,8 Mio. EUR (+3 %) und laut Finanzplanung bis 2030 auf 87,2 Mio. EUR (S. 120). Zwei Verschiebungen prägen die Ämterzahlen:
IT an Schulen wechselt vom Bildungsamt zum IT-Amt, und die Versorgungskassenbeiträge der Beamten werden beim Personalamt gebündelt.
Der Abgleich mit dem Vorbericht bestätigt die Gesamtzahlen; die Aussage „keine signifikanten Veränderungen“ trifft nur für die
Summe zu.

---

## 1 Stellenplan gesamt

Die Dauerstellen bleiben 2027 bei 1.021,599 Stellen, darunter 128 Beamtenstellen (Vorjahr 132) und 887,599 Stellen für
Beschäftigte (Vorjahr 883,599) (S. 38). Hinter der gleichen Summe stehen 110 geänderte Zeilen im Gesamtstellenplan mit 69,8 Stellen
Zugang und ebenso vielen Stellen Abgang [R] (S. 126–136). Den größten Teil tragen Höherbewertungen: Für 35 Stellen steht ein
KU-Vermerk zum 31.12.2026 mit höherer Entgelt- oder Besoldungsgruppe, für 6 Stellen einer mit niedrigerer (S. 126–135) [R].
Größter Einzelposten sind 7 Schulhausmeisterstellen, die von EG 5 auf EG 7 gehen (S. 134). Auffällig [Muster]: In den
Teilstellenplänen der Produkte ändern sich sogar 241 Zeilen (S. 138–277), die Summe bleibt dennoch unverändert.

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Mit dem Haushaltsjahr 2027 werden keine zusätzlichen Dauerstellen ausgebracht.“ (S. 38).
- *Zahlen:* Die Dauerstellen betragen 2026 und 2027 jeweils 1.021,599 Stellen, die Zeile „neue Dauerstellen“ weist für 2027
  0,000 aus (S. 38). Die Summe der Teilstellenpläne ergibt denselben Wert [R] (S. 138–277).
- *Bewertung:* **bestätigt**. Die Gesamtzahl der Dauerstellen ist unverändert.

- *Aussage der Verwaltung:* „Im Stellenplan 2027 ergeben sich keine signifikanten Veränderungen gegenüber dem Haushaltsjahr 2026.“ (S. 38).
- *Zahlen:* Die Summe ist gleich, aber 110 Zeilen des Gesamtstellenplans ändern sich mit je 69,8 Stellen Zu- und Abgang [R].
  35 Stellen werden zum 31.12.2026 höher bewertet (S. 126–135) [R], und 12,9 Stellen wechseln vom Bildungsamt zum IT-Amt (S. 150, 201).
- *Bewertung:* **teilweise**. Für die Gesamtzahl zutreffend; innerhalb des Stellenplans gibt es deutliche Verschiebungen und Höherbewertungen.

- *Aussage der Verwaltung:* „Entstandene Bedarfe werden durch Umwidmung freiwerdender Stellen - bspw. bei Eintritt des
  Stelleninhabers oder der Stelleninhaberin in den Ruhestand - gedeckt.“ (S. 38).
- *Zahlen:* In 36 Zeilen fallen zusammen 39,8 Stellen weg; davon waren am 30.06.2026 rund 21,1 Stellen unbesetzt und 18,7 besetzt [R]
  (S. 126–135). Ob die besetzten Stellen durch Ruhestand frei werden, steht nicht im Plan.
- *Bewertung:* **teilweise**. Etwa die Hälfte der wegfallenden Stellenanteile war unbesetzt; der Rest ist aus dem Plan nicht prüfbar.

- *Aussage der Verwaltung:* „Mittels KU-Vermerk werden 4 Beamtenstellen aufgrund von Ruhestandseintritten und einhergehender
  Neubewertung bzw. Aufgabenänderung in Tarifstellen umgewandelt.“ (S. 38).
- *Zahlen:* Die Beamtenstellen sinken um 4, die Stellen für Beschäftigte steigen um 4 (S. 38). Die KU-Vermerke in Teil A betreffen
  aber Höherbewertungen innerhalb der Beamtenstellen, von A14 nach A15 und von A10 nach A11; ein Vermerk für eine Umwandlung in eine
  Tarifstelle steht dort nicht (S. 126).
- *Bewertung:* **teilweise**. Die Zahlen passen, die genannten KU-Vermerke finden sich im Stellenplan nicht.

| Stellenart | Soll 2026 | Soll 2027 | Veränderung | Ist 30.06.2026 | Beleg |
|---|---:|---:|---:|---:|---|
| Planstellen Beamte | 132,000 | 128,000 | −4,000 | 121,668 | S. 38, 126 |
| Planstellen Beamte Sondervermögen | 6,000 | 6,000 | 0,000 | 4,750 | S. 38, 136 |
| Stellen Beschäftigte | 883,599 | 887,599 | +4,000 | 794,134 | S. 38, 127–135 |
| Dauerstellen gesamt | 1.021,599 | 1.021,599 | 0,000 | 920,552 | S. 38 |

Nach Laufbahn- und Entgeltgruppen (S. 126–135, vollständig in `stellen_laufbahn_2027.csv`):

| Gruppe | Soll 2026 | Soll 2027 | Veränderung | Quote Ist/Soll 2026 |
|---|---:|---:|---:|---:|
| Beamte LG 1, 2. Einstiegsamt | 37,0 | 33,0 | −4,0 | 90 % |
| TVöD EG 05 | 145,989 | 134,989 | −11,0 | 89 % |
| TVöD EG 09a | 202,281 | 209,281 | +7,0 | 87 % |
| TVöD EG 09b | 111,611 | 118,611 | +7,0 | 92 % |
| TVöD EG 07 | 23,0 | 27,0 | +4,0 | 87 % |
| TVöD EG 11 | 63,0 | 66,0 | +3,0 | 94 % |
| TVöD EG 09c | 57,0 | 54,0 | −3,0 | 89 % |
| TVöD EG 08 | 21,0 | 18,0 | −3,0 | 93 % |

## 2 Besetzung

Am 30.06.2026 waren 920,552 der 1.021,599 Dauerstellen besetzt, das sind 90,11 % (S. 38). Ein Jahr zuvor lag die Quote bei 87,77 %
(S. 38). Am niedrigsten ist sie in der Stabsstelle Wirtschaftsförderung und Tourismus mit 64 % und im Personalamt mit 70 % [R]
(S. 147, 275, 277); im Personalamt stehen 5 Leer- und Springerstellen, die am Stichtag alle unbesetzt waren (S. 147). Nach
Entgeltgruppen fällt EG 15 mit 73 % auf [R], darunter die Stellen für Kinder- und Jugendärzte mit 2,853 Soll und 1,257 Ist (S. 127).

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Gemessen an den Dauerstellen liegt die durchschnittliche Stellenbesetzung bei rund 90 %.“ (S. 40).
- *Zahlen:* 920,552 besetzte von 1.021,599 Stellen ergeben 90,11 % (S. 38).
- *Bewertung:* **bestätigt**.

- *Aussage der Verwaltung:* „Für die Aufgabenerledigung stehen dadurch effektiv 9,9 % der Stellenanteile nicht als
  Personalkapazität zur Verfügung.“ (S. 40). Mit „dadurch“ ist die Teilzeit gemeint.
- *Zahlen:* 9,9 % sind genau die Lücke zwischen Soll und Ist, 101,0 Stellen [R] (S. 38). Diese Lücke enthält auch unbesetzte
  Stellen, etwa die 5 Springerstellen im Personalamt (S. 147).
- *Bewertung:* **teilweise**. Die Rechnung stimmt, aber der Wert umfasst mehr als die Teilzeit.

- *Aussage der Verwaltung:* „Bislang konnten wichtige Stellen in besonderen Bereichen wie Bauwesen, Gesundheitswesen und IT nur
  zögerlich oder gar nicht besetzt werden.“ (S. 42).
- *Zahlen:* Das Amt für Bauordnung und Denkmalschutz liegt mit 85 % unter dem Durchschnitt, ebenso EG 15 mit 73 % [R]. Das
  Gesundheitsamt mit 90 % und das IT-Amt mit 91 % liegen dagegen im Durchschnitt [R] (S. 150, 170, 251–253, 261, 263–265).
- *Bewertung:* **teilweise**. Für Bauordnung und ärztliche Stellen erkennbar, für IT und Gesundheitsamt insgesamt nicht.

## 3 Personalaufwand 2025–2030

Der Personalaufwand steigt 2027 um 2,5 Mio. EUR auf 81,8 Mio. EUR (+3 %; S. 120). Rund 500 TEUR davon kommen daher, dass die
pauschale Kürzung, die Personaldeckungsreserve, von 1,0 Mio. EUR auf 500 TEUR sinkt (S. 767); ohne sie steigt der Aufwand von
80,3 auf 82,3 Mio. EUR (+3 %) [R]. Den Anstieg tragen die Dienstaufwendungen der Tarifbeschäftigten mit 1,7 Mio. EUR mehr
(+3 %) [R]. Gegenläufig sinken die Dienstaufwendungen der Beamten um 305 TEUR (−6 %) [R]. Bis 2030 steigt der Personalaufwand laut
Finanzplanung auf 87,2 Mio. EUR (+7 % gegenüber 2027); die Reserve fällt ab 2028 weg (S. 120, 767). Auffällig [Muster]: Der Ansatz
2026 lag um 5,5 Mio. EUR (+7 %) über dem Ergebnis 2025 [R]; in 14 von 22 Ämtern ist dieser Abstand relevant nach E-011.

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Der Zuschuss im Personalbudget erhöht sich zum Vorjahr um 3.359,4 TEUR.“ (S. 37).
- *Zahlen:* Im Querbudget 99-1 steigen die Aufwendungen von 78,8 auf 81,3 Mio. EUR, die Erträge sinken von 2.627,1 auf
  1.795,2 TEUR; die Differenz ergibt 3.359,4 TEUR [R] (S. 37).
- *Bewertung:* **bestätigt**.

- *Aussage der Verwaltung:* „Diese Erhöhung ergibt sich aus anstehenden tariflichen Steigerungen der Individualentgelte der
  Mitarbeitenden (Stufenaufstiege, Höhergruppierungen […]) sowie voraussichtlichen Tarifsteigerungen […] ab dem 01.04.2027 in Höhe
  von 3 % sowie einer Besoldungserhöhung der Beamten ab dem 01.03.2027 in Höhe von 2 %.“ (S. 37).
- *Zahlen:* Die Dienstaufwendungen der Tarifbeschäftigten steigen um 3 %, die Sozialversicherung um 3 % [R]. Für 35 Stellen stehen
  Höherbewertungen zum 31.12.2026 im Stellenplan (S. 126–135); ihr Betrag ist nirgends ausgewiesen.
- *Bewertung:* **teilweise**. Richtung und Größe passen zur Tarifannahme; der Anteil der Höhergruppierungen ist nicht beziffert.

- *Aussage der Verwaltung:* „Der Landkreis rechnet mit ähnlichen Schwankungen in den kommenden Jahren und rechnet diese
  Budgetschwankungen den Tarifsteigerungen vollständig entgegen.“ (S. 37).
- *Zahlen:* Im Plan ist als Abzug nur die Personaldeckungsreserve sichtbar. Sie beträgt 2026 −1,0 Mio. EUR, 2027 −500 TEUR und ab
  2028 null (S. 767).
- *Bewertung:* **nicht belegt**. Die Höhe der unterstellten Fluktuation ist nicht beziffert, und die sichtbare Reserve sinkt.

- *Aussage der Verwaltung:* Die Fluktuation „hatte in den vergangenen Jahren regelmäßig zur Folge, dass das eingeplante
  Personalbudget in der unterjährigen Bewirtschaftung nicht vollständig aufgebraucht wurde.“ (S. 37).
- *Zahlen:* Das Ergebnis 2025 des Personalbudgets beträgt 73,9 Mio. EUR, der Plan 2026 78,8 Mio. EUR (S. 37). Der Ansatz 2025 steht
  nicht im Plan 2027.
- *Bewertung:* **nicht belegt**. Prüfbar erst mit dem Plan 2025 (Abschnitt 2).

| Jahr | Personalaufwand (Z. 10) | davon Personaldeckungsreserve | Beleg |
|---|---:|---:|---|
| 2025 Ergebnis | 73,8 Mio. EUR | 0 | S. 120, 767 |
| 2026 Ansatz | 79,3 Mio. EUR | −1,0 Mio. EUR | S. 120, 767 |
| 2027 Ansatz | 81,8 Mio. EUR | −500 TEUR | S. 120, 767 |
| 2028 Finanzplanung | 83,8 Mio. EUR | 0 | S. 120, 767 |
| 2029 Finanzplanung | 85,5 Mio. EUR | 0 | S. 120, 767 |
| 2030 Finanzplanung | 87,2 Mio. EUR | 0 | S. 120, 767 |

## 4 Ämter

Stellen je Amt sind die Summe der Teilstellenpläne der Produkte, die laut S. 15 dem Amt zugeordnet sind. Der Personalaufwand ist
Zeile 10 der Teilergebnispläne. Die Zuordnung 2027 gilt für beide Jahre; Produkte, die 04-1 und 04-2 zugeordnet sind, zählen bei 04-1.
Der Vorbericht erläutert die Ämter nur ohne Querbudgets, also ohne Personal (S. 43–60). Zum Personalaufwand einzelner Ämter macht
er deshalb meist keine Aussage.

### IT an Schulen: Amt für IT und Kommunikation (02-4) und Amt für Bildung (04-1)

Das IT-Amt wächst 2027 um 12,9 auf 39,9 Stellen, das Bildungsamt verliert 11,9 Stellen und hat noch 118,8 (S. 150, 201) [R]. Treiber
ist die IT-Betreuung der Schulen: Der Teilstellenplan des Medienzentrums (24322) sinkt von 17,9 auf 6,0 Stellen (S. 201), der der
Informationsverarbeitung (11161) steigt von 27,0 auf 39,9 Stellen (S. 150). Der Personalaufwand folgt: Beim Medienzentrum sinkt er
von 1,3 Mio. EUR auf 123 TEUR (S. 463), bei der Informationsverarbeitung steigt er von 2,2 auf 3,6 Mio. EUR (S. 324). Insgesamt
bleibt 1,0 Stelle mehr und 182 TEUR mehr Personalaufwand [R]. Auffällig [Muster]: Für die 6,0 verbleibenden Stellen des
Medienzentrums sind nur 123 TEUR veranschlagt, das sind 20 TEUR je Stelle bei einem Durchschnitt von 81 TEUR [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Personaleinsatz 1,00 VbE“ im Produktblatt Medienzentrum (S. 462).
- *Zahlen:* Der Teilstellenplan des Medienzentrums weist für 2027 6,000 Stellen aus (S. 201), der Personalaufwand von 123 TEUR
  passt eher zu rund einer Stelle [R] (S. 463).
- *Bewertung:* **widersprüchlich**. Produktblatt und Personalaufwand passen zusammen, der Teilstellenplan nicht.

Zur Verlagerung der IT-Betreuung an Schulen vom Bildungsamt zum IT-Amt macht der Vorbericht **keine Aussage**.

### Personalamt (02-1)

Der Personalaufwand des Personalamts steigt 2027 um 2,8 Mio. EUR auf 5,9 Mio. EUR (+88 %; S. 315), obwohl es eine Stelle weniger
hat (S. 147). Treiber sind die Beiträge zu Versorgungskassen für Beamte (Konto 502100): Beim Produkt Personalmanagement (11141)
steigen sie von 206 TEUR auf 2,9 Mio. EUR (S. 315). Gegenläufig sinken sie bei den übrigen 80 Produkten zusammen um 2,4 Mio. EUR [R]
(S. 285–767). Über alle Produkte steigt das Konto nur um 316 TEUR (+6 %) [R]; ohne dieses Konto steigt der Personalaufwand des
Personalamts um 43 TEUR (+1 %) [R]. Auffällig [Muster]: Umschichtung bei stabiler Summe ohne Erläuterung (E-011, Muster 2); sie
senkt den Personalaufwand fast aller Ämter mit Beamten, etwa im Amt für Finanzwesen um 237 TEUR (S. 309).

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Dem Personalaufwand des Produktes sind die Auszubildenden und Springerstellen zugeordnet.“ (S. 314).
- *Zahlen:* Die Springerstellen stehen im Teilstellenplan 11141 (S. 147). Der Anstieg um 2,7 Mio. EUR entfällt aber auf die
  Versorgungskassenbeiträge der Beamten (S. 315), die die Erläuterung nicht nennt.
- *Bewertung:* **teilweise**. Die Erläuterung stimmt, erklärt den Anstieg aber nicht.

### Amt für Kultur und Sport (05-2)

Der Personalaufwand des Amts steigt 2027 um 772 TEUR auf 5,4 Mio. EUR (+17 %), bei einer Stelle weniger (S. 202–207, 209, 254, 498–523) [R].
Den Anstieg tragen die drei Musikschulen mit zusammen 740 TEUR mehr, von 2,8 auf 3,5 Mio. EUR, bei nur 0,15 Stellen mehr
(S. 510, 513, 517; S. 205–207) [R]. Gegenläufig sinken die Stellen der Kulturförderung (28121) von 2,7 auf 1,0, ihr Personalaufwand
steigt aber um 16 TEUR (S. 209, 520). Bis 2030 steigt der Personalaufwand des Amts laut Finanzplanung auf 5,7 Mio. EUR (+7 %) [R].
Auffällig [Muster]: Bei allen drei Musikschulen lag der Ansatz 2026 deutlich unter dem Ergebnis 2025 (3,3 Mio. EUR) und steigt 2027
wieder darüber; zudem stehen 15,5 befristete Stellen für Musikschullehrkräfte im informatorischen Teil, die in keinem
Teilstellenplan erscheinen (S. 279).

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Der Zuschuss im Budget 05-2 verringert sich zum Vorjahr um 223,3 TEUR.“ (S. 57).
- *Zahlen:* Laut Tabelle des Vorberichts sinkt der Zuschuss von 957,1 auf 733,8 TEUR (S. 57); das ist rechnerisch stimmig [R].
  Der Personalaufwand, der im Querbudget 99-1 steht, steigt für die Produkte des Amts dagegen um 772 TEUR [R].
- *Bewertung:* **teilweise**. Für das Budget ohne Personal zutreffend; mit Personal steigt der Aufwand des Amts.

- *Aussage der Verwaltung:* „Übernahme Honorarkräfte, vorbehaltlich Kreistagsbeschluss“ für 15,5 befristete Stellen
  Musikschullehrer/in EG 9c bis 31.12.2027 (S. 279).
- *Zahlen:* Am 01.10.2026 waren davon 13,365 Stellen besetzt (S. 279). Die Stellen sind keinem Produkt zugeordnet; wo die bisherigen
  Honorare veranschlagt waren, zeigt der Plan nicht.
- *Bewertung:* **nicht belegt**. Der Zusammenhang mit dem Anstieg bei den Musikschulen ist plausibel, aber nicht nachweisbar.

### Jugendamt (07)

Der Personalaufwand des Jugendamts steigt 2027 um 316 TEUR auf 11,1 Mio. EUR (+3 %), bei unveränderten 134,9 Stellen (S. 623; S. 222,
229–246, 248) [R]. Ohne die Umschichtung der Versorgungskassenbeiträge beträgt der Anstieg 435 TEUR (+4 %) [R]. Ihn tragen vor allem die
Kindertagesbetreuung (36111) mit 171 TEUR mehr und die Hilfen zur Erziehung (36331) mit 97 TEUR mehr (S. 629, 646). Gegenläufig
sinkt die Jugendsozialarbeit (36311) um 77 TEUR (S. 639). Bis 2030 steigt der Personalaufwand laut Finanzplanung auf 11,5 Mio. EUR,
nur +3 % gegenüber 2027, während die meisten Ämter +7 % haben [R]. Zum Personalaufwand des Jugendamts macht der Vorbericht
**keine Aussage**.

### Gesundheitsamt (08-2) und Veterinäramt (08-1)

Der Personalaufwand des Gesundheitsamts sinkt 2027 um 589 TEUR auf 4,0 Mio. EUR (−13 %), obwohl die 50,3 Stellen gleich bleiben
(S. 251–253) [R]. Den Rückgang tragen die Gesundheitshilfe (41431) mit 412 TEUR weniger und die Gesundheitsförderung (41411) mit
222 TEUR weniger (S. 691, 697). Gegenläufig steigt der Gesundheitsschutz (41441) um 45 TEUR (S. 702). Im Veterinäramt steigt der
Personalaufwand dagegen um 181 TEUR auf 2,7 Mio. EUR (+7 %) bei gleichen 30,5 Stellen, vor allem in der Lebensmittelüberwachung
(12231) mit 128 TEUR mehr (S. 681). Auffällig [Muster]: In beiden Ämtern ändert sich der Personalaufwand relevant ohne
Stellenänderung (E-011).

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Durch den Wegfall der Förderungen im Bereich des öffentlichen Gesundheitsdienstes (Pakt ÖGD) können im
  Jahr 2027 geringere Erträge als in den vergangenen Jahren geplant werden.“ (S. 37).
- *Zahlen:* Die Erträge des Personalbudgets sinken von 2.627,1 auf 1.795,2 TEUR (S. 37). Der Personalaufwand des Gesundheitsamts
  sinkt um 589 TEUR bei gleichen Stellen [R]; dazu sagt der Vorbericht nichts.
- *Bewertung:* **bestätigt**. Die Erträge sinken wie angekündigt; der Rückgang des Personalaufwands bleibt unerläutert.

### Alle Ämter

| Amt | Stellen Soll 2026 | Stellen Soll 2027 | Ist 30.06.2026 | Quote | Personalaufwand 2026 | Personalaufwand 2027 | Veränderung | ohne Konto 502100 [R] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 01-1 Stabsstelle Landrat / Beteiligungen | 22,5 | 22,5 | 19,7 | 87 % | 2,1 Mio. EUR | 1,8 Mio. EUR | −207 TEUR | −82 TEUR |
| 01-2 Personalrat, Gleichstellung, RPA | 14,6 | 14,6 | 13,9 | 95 % | 1,5 Mio. EUR | 1,4 Mio. EUR | −64 TEUR | +4 TEUR |
| 02-1 Personalamt | 34,0 | 33,0 | 23,9 | 70 % | 3,2 Mio. EUR | 5,9 Mio. EUR | +2,8 Mio. EUR | +43 TEUR |
| 02-2 Rechtsamt, öffentliche Ordnung | 39,2 | 39,0 | 33,2 | 85 % | 3,2 Mio. EUR | 3,1 Mio. EUR | −146 TEUR | +39 TEUR |
| 02-3 Amt für Finanzwesen | 27,0 | 27,0 | 24,3 | 90 % | 2,4 Mio. EUR | 1,9 Mio. EUR | −455 TEUR | −218 TEUR |
| 02-4 Amt für IT und Kommunikation | 27,0 | 39,9 | 24,6 | 91 % | 2,2 Mio. EUR | 3,6 Mio. EUR | +1,4 Mio. EUR | +1,4 Mio. EUR |
| 02-5 Organisation, Controlling, Vergabe | 20,5 | 20,7 | 20,1 | 98 % | 1,8 Mio. EUR | 1,7 Mio. EUR | −61 TEUR | −39 TEUR |
| 03-1 Brand- und Katastrophenschutz | 43,3 | 44,3 | 39,8 | 92 % | 3,1 Mio. EUR | 3,1 Mio. EUR | −21 TEUR | +75 TEUR |
| 03-2 Straßenverkehrsamt | 48,0 | 48,0 | 45,5 | 95 % | 3,4 Mio. EUR | 3,3 Mio. EUR | −154 TEUR | +6 TEUR |
| 04-1 Bildung und Ausbildungsförderung | 130,743 | 118,843 | 124,3 | 95 % | 8,8 Mio. EUR | 7,3 Mio. EUR | −1,5 Mio. EUR | −1,4 Mio. EUR |
| 05-1 Wirtschaftsförderung und Tourismus | 9,0 | 9,0 | 5,7 | 64 % | 524 TEUR | 649 TEUR | +125 TEUR | +154 TEUR |
| 05-2 Kultur und Sport | 58,342 | 57,342 | 55,2 | 95 % | 4,6 Mio. EUR | 5,4 Mio. EUR | +772 TEUR | +801 TEUR |
| 06-1 Sozialamt | 109,451 | 109,451 | 94,9 | 87 % | 8,2 Mio. EUR | 8,2 Mio. EUR | −57 TEUR | +230 TEUR |
| 06-2 Ausländeramt | 47,39 | 47,39 | 41,2 | 87 % | 3,4 Mio. EUR | 3,3 Mio. EUR | −102 TEUR | −32 TEUR |
| 06-3 Soziale Steuerung, ÖPNV | 7,1 | 7,1 | 5,8 | 82 % | 1,0 Mio. EUR | 911 TEUR | −92 TEUR | −48 TEUR |
| 06-4 SGB II | 6,0 | 6,0 | 4,8 | 79 % | 689 TEUR | 471 TEUR | −218 TEUR | −12 TEUR |
| 07 Jugendamt | 134,933 | 134,933 | 124,5 | 92 % | 10,8 Mio. EUR | 11,1 Mio. EUR | +316 TEUR | +435 TEUR |
| 08-1 Veterinär- und Lebensmittelüberwachung | 30,513 | 30,513 | 26,8 | 88 % | 2,5 Mio. EUR | 2,7 Mio. EUR | +181 TEUR | +316 TEUR |
| 08-2 Gesundheitsamt | 50,293 | 50,293 | 45,4 | 90 % | 4,6 Mio. EUR | 4,0 Mio. EUR | −589 TEUR | −504 TEUR |
| 09-1 Bauordnung und Denkmalschutz | 34,0 | 34,0 | 28,8 | 85 % | 2,7 Mio. EUR | 2,6 Mio. EUR | −20 TEUR | +133 TEUR |
| 09-2 Bauamt | 64,238 | 64,238 | 58,2 | 91 % | 4,9 Mio. EUR | 4,9 Mio. EUR | +3 TEUR | +204 TEUR |
| 09-3 Umweltamt | 62,5 | 62,5 | 59,3 | 95 % | 4,7 Mio. EUR | 4,9 Mio. EUR | +157 TEUR | +251 TEUR |
| 10 Zentrale Finanzleistungen (Reserve) | – | – | – | – | −1,0 Mio. EUR | −500 TEUR | +500 TEUR | +500 TEUR |
| ohne Amtszuordnung (36363, 41442) | 1,0 | 1,0 | 0,8 | 77 % | 59 TEUR | 60 TEUR | +1 TEUR | +1 TEUR |

Belege: Amtszuordnung S. 15, Teilstellenpläne S. 138–277, Teilergebnispläne S. 285–767; je Produkt mit Seiten in
`produkt_2027.csv`, je Amt in `amt_2027.csv`, Personalaufwand bis 2030 in beiden Dateien.

## 5 Befristete Stellen und Projektstellen

Im informatorischen Teil stehen 2027 53,0 befristete Stellen, Vorjahr 52,5 (S. 40, 278–280). Am 01.10.2026 waren davon 36,6
besetzt; 14 Stellen mit zusammen 13,5 Stellenanteilen waren unbesetzt [R] (S. 278–280). Größter Posten sind 15,5 Stellen für
Musikschullehrkräfte zur „Übernahme Honorarkräfte“ (S. 279). Gegenläufig sinken die teilweise refinanzierten Projektstellen von 21,8
auf 15,8 (S. 40). Auffällig [Muster]: 10,5 befristete Stellen und 7,3 Projektstellen sind über 2027 hinaus befristet, bis 2028 bis
2030, etwa 3 Stellen „Erprobung Baubrigade Schloss Merseburg“ bis 30.06.2030 (S. 278–279) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die im Jahr 2026 zusätzlich ausgebrachten Befristungen werden weitgehend im Jahr 2027 fortgeschrieben.“ (S. 39).
- *Zahlen:* Die Summe der haushaltsfinanzierten Befristungen steigt von 52,487 auf 53,039 Stellen (S. 40). Welche einzelnen Stellen
  2026 neu waren, steht nur im Stellenplan 2026.
- *Bewertung:* **teilweise**. Die Summe passt; die Fortschreibung je Stelle ist erst mit dem Plan 2026 prüfbar.

- *Aussage der Verwaltung:* Der Bereich der haushaltsfinanzierten Befristungen bleibt „aufgrund der i.d.R. problematischen
  Bewerberlage zumeist weit unter den Planungen zurück.“ (S. 39).
- *Zahlen:* Am 01.10.2026 waren 36,6 von 53,0 Stellen besetzt, das sind 69 % [R] (S. 278–280).
- *Bewertung:* **bestätigt**.

- *Aussage der Verwaltung:* „Stellen für befristete Beschäftigte werden gem. § 5 I S.4 KomHVO nachrichtlich aufgeführt und
  vollständig in die Finanzplanung einbezogen.“ (S. 38).
- *Zahlen:* Die befristeten Stellen sind keinem Produkt zugeordnet; ihr Aufwand ist in den Teilergebnisplänen nicht gesondert
  erkennbar (S. 278–280, 285–767).
- *Bewertung:* **nicht belegt**. Aus dem Plan nicht prüfbar.

## 6 Musterprüfung Stellen und Personalaufwand

Regeln (Spalte `einst_muster_E011` in `amt_2027.csv` und `produkt_2027.csv`). Die Euro-Schwelle nach E-011 ist 50 TEUR und zugleich
5 %, oder ab 250 TEUR. P1, P2 und P4 rechnen ohne Konto 502100, weil dessen Umschichtung (Abschnitt 4) sonst fast alle Ämter verzerrt.

| Regel | Bedeutung | Ämter | Produkte |
|---|---|---:|---:|
| P1 | Personalaufwand steigt relevant ohne Stellenzuwachs | 6 | 12 |
| P2 | Personalaufwand sinkt relevant ohne Stellenabbau | 2 | 9 |
| P3 | Stellenzuwachs ohne höheren Personalaufwand | 1 | 3 |
| P4 | Stellenabbau, Personalaufwand steigt dennoch | 3 | 4 |
| P5 | Stellen ohne Personalaufwand oder umgekehrt | – | 2 |
| P6 | Stellenmehrung, obwohl Stellen unbesetzt sind | 3 | 12 |
| P7 | Ansatz 2026 relevant über Ergebnis 2025 | 14 | 39 |
| P8 | Personalaufwand je Stelle 2027 unter der Hälfte des Durchschnitts (81 TEUR) | – | 4 |
| P9 | Ansatz 2026 relevant unter Ergebnis 2025, 2027 wieder höher | 1 | 3 |

Einstufung der Stellenänderungen (Spalte `einst_aenderungsart`): **Umbewertung** heißt gleiche Funktion, andere Gruppe, Summe null.
**Verlagerung** heißt gleiche Funktion und Gruppe, Summe über alle Produkte null. **Mehrung mit KU-Vermerk** heißt Zugang mit
KU-Vermerk, dessen Gegenstück unter anderer Bezeichnung steht. Alle übrigen Änderungen sind **Mehrung** oder **Minderung**;
Umbenennungen erscheinen deshalb als Mehrung und Minderung. Im Gesamtstellenplan ergibt das 42 Umbewertungen, 13 Mehrungen mit
KU-Vermerk mit 17,0 Stellen, 19 Mehrungen mit 22,8 Stellen und 36 Minderungen mit 39,8 Stellen [R].

## 7 Faktencheck im Überblick

| Aussage der Verwaltung | Seite | Bewertung |
|---|---|---|
| keine zusätzlichen Dauerstellen | S. 38 | bestätigt |
| keine signifikanten Veränderungen im Stellenplan | S. 38 | teilweise |
| Bedarfe durch Umwidmung freiwerdender Stellen gedeckt | S. 38 | teilweise |
| 4 Beamtenstellen per KU-Vermerk in Tarifstellen umgewandelt | S. 38 | teilweise |
| durchschnittliche Stellenbesetzung rund 90 % | S. 40 | bestätigt |
| 9,9 % der Stellenanteile durch Teilzeit nicht verfügbar | S. 40 | teilweise |
| Stellen in Bauwesen, Gesundheitswesen und IT schwer besetzbar | S. 42 | teilweise |
| Zuschuss Personalbudget +3.359,4 TEUR | S. 37 | bestätigt |
| Anstieg durch Stufen, Höhergruppierungen, Tarif 3 %, Besoldung 2 % | S. 37 | teilweise |
| Fluktuation wird den Tarifsteigerungen vollständig entgegengerechnet | S. 37 | nicht belegt |
| Personalbudget wurde regelmäßig nicht ausgeschöpft | S. 37 | nicht belegt |
| Medienzentrum Personaleinsatz 1,00 VbE | S. 462 | widersprüchlich |
| Personalmanagement: Auszubildende und Springerstellen zugeordnet | S. 314 | teilweise |
| Zuschuss Budget 05-2 sinkt um 223,3 TEUR | S. 57 | teilweise |
| Übernahme Honorarkräfte Musikschulen | S. 279 | nicht belegt |
| geringere Erträge durch Wegfall Pakt ÖGD | S. 37 | bestätigt |
| Befristungen 2026 werden 2027 weitgehend fortgeschrieben | S. 39 | teilweise |
| Befristungen bleiben weit unter den Planungen | S. 39 | bestätigt |
| befristete Stellen vollständig in der Finanzplanung | S. 38 | nicht belegt |
| Verlagerung IT an Schulen, Personalaufwand Jugendamt | – | keine Aussage |

## 8 KI-Einschätzung T4 [KI]

Die folgenden Punkte sind Einschätzungen von T4 und nicht Teil der Datenbasis. Sie eignen sich als Fragen an die Verwaltung für
den 09.12.2026. Ob es sich um Fehlentscheidungen handelt, lässt sich ohne die Vorjahrespläne nicht belegen.

1. **Gleiche Stellenzahl heißt nicht gleiche Kosten.** 35 Höherbewertungen erhöhen den Personalaufwand dauerhaft, ohne dass eine
   Stelle dazukommt. Frage: Welcher Mehraufwand entsteht 2027 und in den Folgejahren aus diesen Höherbewertungen?
2. **Die Finanzplanung ab 2028 wirkt knapp.** Die Reserve entfällt, und die meisten Ämter steigen bis 2030 einheitlich um rund 7 %,
   also gut 2 % pro Jahr, weniger als die für 2027 genannte Tarifannahme von 3 %. Frage: Welche Tarif- und Fluktuationsannahme gilt
   für 2028 bis 2030?
3. **Medienzentrum:** 6 Stellen im Stellenplan, aber Geld für etwa eine. Entweder ist der Stellenplan zu hoch oder der Ansatz zu
   niedrig. Das ist ein Kandidat für einen Planungsfehler, dem Schwerpunkt nach E-011.
4. **Musikschulen:** Der Ansatz 2026 lag 543 TEUR unter dem Ergebnis 2025, und 2027 kommen 15,5 befristete Stellen „vorbehaltlich
   Kreistagsbeschluss“ hinzu. Frage: Liegt dieser Beschluss vor, und ist die Übernahme auf Dauer gedacht? Dann gehörten die Stellen
   in den Stellenplan (§ 5 KomHVO LSA laut S. 38).
5. **Versorgungskasse:** Die Bündelung von 2,7 Mio. EUR beim Personalamt verändert die Summe kaum, erschwert aber jeden Vergleich
   der Ämter mit den Vorjahren. Für die Entscheidungsspur (E-013) muss sie herausgerechnet werden.

## Abschnitt 2: Vorjahre (erledigt in der Zeitreihe, Stand 03.12.2026)

Die offenen Punkte aus Abschnitt 1 sind mit den freigegebenen Vorjahresplänen (E-007) in
[`zeitreihe/BERICHT_ZEITREIHE.md`](zeitreihe/BERICHT_ZEITREIHE.md) bearbeitet:

- **Ansatz gegen Ergebnis je Amt 2024 und 2025:** Abschnitt 5 (Spalten Ausschöpfung). 2024 verbrauchten die Produkte 94,6 % ihres
  Ansatzes; der zentrale Abschlag von −1,5 Mio. EUR stand beim Produkt 61211 (HH2025_T1 S. 775) [R]. Schwach besetzte Ämter wie die
  Wirtschaftsförderung (67 % und 70 %) und das Ausländeramt (85 % und 84 %) lassen am meisten liegen [R].
- **Wandernde Finanzplanung Personalaufwand:** Abschnitt 7. Jeder Plan 2024 bis 2026 setzte dieselben Jahre höher an; 2027 liegt
  erstmals 1,0 Mio. EUR unter dem Vorjahresplan (HH2026_T1 S. 128; HH2027_T1 S. 120) [R]. Das stützt Frage 2 oben.
- **Methode Vollfinanzierung oder Abschlag:** Abschnitt 6. Bis 2022 volle Stellen, ab 2023 Verrechnung mit Tarifsteigerungen, Abschläge
  2024, 2026 (Nachtrag) und 2027.
- **Befristete und Projektstellen:** Abschnitt 8. 2025 wurden 26,8 von 33,8 auslaufenden Stellen verlängert, darunter 15,5 Stellen
  Musikschullehrkräfte bis 31.12.2027 (HH2025_T1 S. 281; HH2026_T1 S. 286) [R]. Das betrifft Frage 4 oben.
- **Ältere KU- und KW-Vermerke (13 Stellen):** Abschnitt 8. Neun der elf Vermerke sind 08/2017 bis 12/2020 beschlossen und stehen
  unverändert seit mindestens dem Plan 2024 im Stellenplan; zwei sind ohne Datum nicht eindeutig zuzuordnen.
- **Musikschulen im Budget 04 (2026):** Der Ämtervergleich der Zeitreihe ordnet alle Jahre nach dem Plan 2027 zu (HH2027_T1 S. 15).
  Die Musikschulen zählen damit in allen Jahren zum Amt für Kultur und Sport (05-2); die Umorganisation verzerrt die Reihe nicht.
