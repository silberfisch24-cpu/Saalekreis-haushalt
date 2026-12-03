# Jugendhilfe im Haushalt 2027 (Teilhaushalt 07 Jugend)

> **Stand:** 03.12.2026 · Thread „T3 – Analyse Jugendhilfe“ · Grundlage: `db/haushalt.sqlite` auf `main`, Haushaltsplan 2027
> als **Vorlage** (BV 062/2026, Kreistag 09.12.2026). Ausgewertet werden nur die Vergleichsspalten des Plans 2027: Ergebnis 2025,
> Ansatz 2026, Ansatz 2027 und Finanzplanung 2028 bis 2030 (E-009, E-007). Pläne der Vorjahre fehlen noch.
>
> **Aufbau** nach der Mustervorlage von T8 (`/mnt/project-files/t8/MUSTERVORLAGE_ANALYSETEXT.md`): je Einheit ein Absatz in der
> Reihenfolge Kernaussage, Treiber, Gegenbewegung, Finanzplanung, Auffälligkeit; darunter der **Faktencheck** gegen den Vorbericht.
>
> **Belege:** „S.“ ist die PDF-Seite in `HH2027_T1` (Haushaltsplan 2027 Teil I). Die Tabellen mit Belegspalte stehen in
> [`TABELLEN.md`](TABELLEN.md); sie werden mit `auswertung.py` aus den Abfragen in `abfragen.sql` erzeugt.
>
> **Kennzeichnung:** Ohne Zusatz ist ein Satz ein **Fakt** aus dem Plan. **[R]** ist eine eigene Rechnung aus Planzahlen,
> **[E]** eine Einstufung von T5 (begründete Annahme), **[Muster]** ein regelbasierter Hinweis nach E-011 ohne Urteil. **[KI]** ist
> eine Einschätzung und steht nur in Abschnitt 10. Die politische Bewertung bleibt Christian vorbehalten.
>
> **Relevanz nach E-011:** Eine Änderung zählt ab 50 TEUR und zugleich 5 % oder ab 250 TEUR. In der Jugendhilfe zählt zusätzlich
> jede Änderung ab 5 % bei der Fallzahl oder beim Aufwand je Fall einer Hilfeart.
>
> **Faktencheck-Stufen:** bestätigt, teilweise, widersprüchlich, nicht belegt, keine Aussage (Definition in der Mustervorlage).
> Die Beträge des Vorberichts gelten für das Budget **ohne Querbudgets** (ohne Personal, Abschreibungen und interne
> Leistungsverrechnung, S. 44). Jedes Zitat ist wörtlich gegen den Seitentext der Datenbank geprüft (TABELLEN T11).

## Auf einen Blick

1. Der Zuschussbedarf der Jugendhilfe steigt 2027 um 4,1 Mio. EUR auf 74,0 Mio. EUR (+6 %) und bis 2030 laut Finanzplanung auf
   85,0 Mio. EUR (S. 623).
2. Den Anstieg 2027 tragen vor allem mehr Fälle, nicht höhere Preise: Von 4,0 Mio. EUR Mehraufwand der Hilfen gehen rechnerisch
   3,2 Mio. EUR auf zusätzliche Fälle zurück [R]. Der Vorbericht nennt dagegen die Entgelte als maßgeblichen Grund (S. 80).
3. Der größte Einzelposten sind die stationären Hilfen zur Erziehung mit 268 Fällen und 24,5 Mio. EUR Aufwand (S. 645).
4. Von zwölf geprüften Aussagen der Verwaltung sind sechs bestätigt, fünf teilweise zutreffend und eine
   nicht belegt (Abschnitt 8).

## 1 Teilhaushalt 07 Jugend (gesamt)

Der Zuschussbedarf des Teilhaushalts steigt 2027 um 4,1 Mio. EUR auf 74,0 Mio. EUR (Vorjahr 69,9 Mio. EUR, +6 %; S. 623).
Den Anstieg tragen zu 85 % zwei Produkte, die Hilfen zur Erziehung mit 2,5 Mio. EUR mehr (S. 648) und die Eingliederungshilfe
mit 997 TEUR mehr (S. 660) [R]. Bis 2030 steigt der Zuschussbedarf laut Finanzplanung auf 85,0 Mio. EUR (+15 %), zu vier Fünfteln
durch die Hilfen zur Erziehung (S. 623, 648) [R]. Auffällig [Muster]: Die Erträge sinken 2027 um 1,8 Mio. EUR auf 69,8 Mio. EUR,
obwohl die Aufwendungen um 2,4 Mio. EUR auf 143,8 Mio. EUR steigen; der Rückgang liegt vor allem bei der Kindertagesbetreuung,
deren Erträge um 1,9 Mio. EUR sinken (S. 623, 631) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Der Zuschuss im Budget 07 erhöht sich zum Vorjahr um 3.893,0 TEUR.“ (S. 74).
- *Zahlen:* Laut Tabelle des Vorberichts steigt der Zuschuss des Budgets ohne Querbudgets von 59.520,6 TEUR (2026) auf
  63.413,6 TEUR (2027) (S. 74); die Aussage ist rechnerisch stimmig [R]. Mit Personal, Abschreibungen und interner
  Leistungsverrechnung steigt der Zuschussbedarf des Teilhaushalts um 4,1 Mio. EUR (S. 623), also um 233 TEUR mehr [R].
- *Bewertung:* **bestätigt**. Richtung und Größenordnung stimmen; der Unterschied kommt aus den Querbudgets.

*Einstufung:* Alle 17 Produkte sind laut Produktblatt „100 % Pflichtaufgabe“ (z. B. S. 644). T5 stuft 13 davon als Pflicht ohne
Spielraum und vier als Pflicht mit gestaltbarem Umfang ein, nämlich 36231, 36251, 36311 und 36321 [E].
Tabellen: TABELLEN T1 (Teilhaushalt) und T2 (Produkte; die Summe der 17 Produkte stimmt in jedem Jahr auf den Cent).

## 2 Hilfen zur Erziehung (36331)

Der Zuschussbedarf der Hilfen zur Erziehung steigt 2027 um 2,5 Mio. EUR auf 34,6 Mio. EUR (Vorjahr 32,1 Mio. EUR, +8 %; S. 648).
Den Anstieg tragen vor allem die stationären Hilfen nach § 34 SGB VIII mit 268 statt 242 Fällen und 2,0 Mio. EUR mehr Aufwand
sowie die ambulanten Hilfen, deren Aufwand je Fall um 13 % auf 2.062 EUR im Monat und deren Aufwand um 700 TEUR steigt (S. 645).
Gegenläufig sinkt die Zahl der Kinder in Vollzeitpflege von 247 auf 218; die Entlastung von rechnerisch 545 TEUR wird durch
höhere Kosten je Pflegekind fast aufgezehrt, sodass der Aufwand nur um 90 TEUR steigt (S. 645) [R]. Bis 2030 steigt der
Zuschussbedarf laut Finanzplanung auf 43,4 Mio. EUR (+25 %), weil der Aufwand je stationärer Hilfe bei gleichbleibend 268 Fällen
auf 10.009 EUR im Monat wächst (S. 645, 648). Auffällig [Muster]: Der Aufwand je stationärer Hilfe sinkt 2027 leicht von 7.758 auf
7.618 EUR im Monat, nachdem er vom Ergebnis 2025 zum Ansatz 2026 um 19 % gestiegen war (S. 645) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Wie bereits in den letzten Jahren ist es zum jetzigen Zeitpunkt nicht möglich, für die Produkte
  36321, 36331, 36341, 36342 und 36343 solide Planansätze zu bilden.“ (S. 79).
- *Zahlen:* Die Tabelle des Vorberichts weist für diese fünf Produkte ohne Querbudgets einen Anstieg um 3.687.900 EUR auf
  43.597.100 EUR aus, davon 2.426.900 EUR bei den Hilfen zur Erziehung (S. 79). Die Produktblätter enthalten trotzdem für jede
  Hilfeart Fallzahlen und Kosten je Fall bis 2030 (S. 645–658). Wie sicher diese Ansätze sind, lässt sich erst am Ist 2026 prüfen.
- *Bewertung:* **nicht belegt**. Die Aussage betrifft die Planungssicherheit, die sich aus den Planzahlen nicht prüfen lässt.

- *Aussage der Verwaltung:* „Hier tragen die stetig steigenden Kosten für Fachleistungsstunden und Tagessätze maßgeblich zur
  Ausgabenentwicklung bei.“ (S. 80).
- *Zahlen:* Der Aufwand der SGB-VIII-Hilfearten steigt 2027 um 4,0 Mio. EUR; davon gehen rechnerisch 3,2 Mio. EUR auf mehr Fälle
  und 848 TEUR auf höhere Kosten je Fall zurück, ohne UMA sind es 2,4 Mio. EUR und 1,6 Mio. EUR (S. 645–658) [R]. Vom Ergebnis
  2025 zum Ansatz 2026 lag der Preiseffekt dagegen bei 4,9 Mio. EUR [R].
- *Bewertung:* **teilweise**. Die Preise treiben vor allem den Sprung im Ansatz 2026; im Schritt auf 2027 überwiegt die Fallzahl.

- *Aussage der Verwaltung:* „Insbesondere im Bereich der stationären Hilfen wirken sich zudem die gestiegenen Lebenshaltungskosten
  aus.“ (S. 80).
- *Zahlen:* Der Aufwand je stationärer Hilfe zur Erziehung liegt 2027 mit 7.618 EUR im Monat um 17 % über dem Ergebnis 2025
  (6.525 EUR), sinkt aber gegenüber dem Ansatz 2026 (7.758 EUR) (S. 645) [R]. Bei den stationären Hilfen für junge Volljährige
  sinkt er 2027 von 7.306 auf 6.864 EUR (S. 652).
- *Bewertung:* **teilweise**. Gegenüber dem Ist 2025 sichtbar, im Schritt vom Ansatz 2026 auf 2027 nicht.

- *Aussage der Verwaltung:* „Darüber hinaus ist wieder ein erhöhter Hilfebedarf bei den ambulanten und stationären Hilfen zur
  Erziehung erkennbar.“ (S. 80).
- *Zahlen:* Die stationären Hilfen steigen von 242 auf 268 Fälle (+11 %), die ambulanten Hilfen sinken von 284 auf 280 (−1 %)
  (S. 645) [R]. Gegenüber dem Ergebnis 2025 steigen beide, stationär von 247 und ambulant von 265 Fällen (S. 645).
- *Bewertung:* **teilweise**. Für die stationären Hilfen bestätigt, für die ambulanten nur gegenüber dem Ist 2025.

Tabellen: TABELLEN T3 (Hilfearten mit Fallzahl und Aufwand je Fall), T4 (Mengen- und Preiseffekt) und T6 (Vorbericht S. 81).

## 3 Eingliederungshilfe für seelisch behinderte Kinder und Jugendliche (36343)

Der Zuschussbedarf der Eingliederungshilfe nach § 35a SGB VIII steigt 2027 um 997 TEUR auf 8,5 Mio. EUR (Vorjahr 7,5 Mio. EUR,
+13 %; S. 660). Den Anstieg tragen die ambulanten Hilfen mit 155 statt 132 Fällen (+17 %) und 670 TEUR mehr Aufwand sowie die
stationären Hilfen, bei denen trotz 29 statt 31 Fällen der Aufwand je Fall um 17 % auf 10.273 EUR im Monat und der Aufwand um
300 TEUR steigt (S. 658) [R]. Bis 2030 bleibt der Zuschussbedarf laut Finanzplanung fast unverändert bei 8,5 Mio. EUR (+1 %), weil
beide Hilfearten mit dem Betrag von 2027 fortgeschrieben werden (S. 658, 660) [R]. Auffällig [Muster]: Dafür sinken die geplanten
Fallzahlen bis 2030 auf 150 ambulante und 25 stationäre Hilfen, und der Aufwand je stationärer Hilfe steigt auf 11.917 EUR im
Monat, während der Vorbericht steigende Fallzahlen und Anträge nennt (S. 658, 80).

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Bei den Eingliederungshilfen ist festzustellen, dass das Jugendamt (Fachteam Eingliederungshilfe
  (EGH)) zunehmend als Ausfallbürge für die Überlastungen in bestehenden Regelsystemen, insbesondere im Schulbereich, fungiert.“
  (S. 80).
- *Zahlen:* Die ambulanten Eingliederungshilfen steigen von 132 auf 155 Fälle und von 3,5 Mio. EUR auf 4,2 Mio. EUR Aufwand
  (S. 658). Eine Aufschlüsselung nach Schulbegleitung enthält der Plan nicht.
- *Bewertung:* **bestätigt**. Die Zahlen passen in Richtung und Größe; die Ursache selbst zeigt der Plan nicht.

## 4 Junge Volljährige, Inobhutnahmen und UMA (36341, 36342, 36332)

Der Zuschussbedarf der drei Produkte steigt 2027 um 335 TEUR auf 3,7 Mio. EUR (+10 %; S. 651, 654, 657) [R]. Den Anstieg tragen
die stationären Hilfen für junge Volljährige mit 19 statt 15 Fällen und 250 TEUR mehr Aufwand (S. 652) und die Inobhutnahmen in
Einrichtungen, deren Aufwand bei gleichbleibend 100 Fällen um 150 TEUR auf 900 TEUR steigt (S. 655). Gegenläufig sinken die
ambulanten Hilfen für junge Volljährige von 22 auf 19 Fälle und um 110 TEUR auf 260 TEUR (S. 652). Bis 2030 steigt der
Zuschussbedarf laut Finanzplanung nur auf 3,8 Mio. EUR (+4 %), weil die meisten Beträge auf dem Stand von 2027 bleiben (S. 651,
654, 657) [R]. Auffällig [Muster]: Bei den unbegleiteten minderjährigen Ausländern (UMA) steigt die Fallzahl von 55 auf 66, Aufwand
(4,2 Mio. EUR) und Kennzahl (6.330 EUR je Fall und Monat) bleiben aber gleich; mit 66 Fällen ergäben sich 5,0 Mio. EUR, also 20 %
mehr als veranschlagt (S. 649) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die Planansätze für 2027 wurden trotz sinkender Fallzahlen nicht verändert.“ (S. 81).
- *Zahlen:* Der Aufwand bleibt 2027 mit 4,2 Mio. EUR auf dem Stand von 2026 (S. 649). Das Produktblatt plant aber 66 UMA-Fälle
  nach 55 im Ansatz 2026; im Ergebnis 2025 waren es 65 (S. 649). Laufende Fallzahlen 2026 enthält der Plan nicht.
- *Bewertung:* **teilweise**. Der unveränderte Ansatz ist belegt; sinkende Fallzahlen zeigt der Plan nicht, sie können sich aber
  auf den laufenden Bestand 2026 beziehen, der im Plan fehlt.

- *Aussage der Verwaltung:* „Die entstehenden Kosten für die Leistungen der Jugendhilfe für die UMA (inkl. Volljähriger) und auch
  die Dolmetscherkosten werden vom Land erstattet.“ (S. 81).
- *Zahlen:* Das Land erstattet 2027 4,9 Mio. EUR bei 5,1 Mio. EUR Aufwand; beim Landkreis bleibt ein Zuschussbedarf von 125 TEUR
  (S. 650, 651).
- *Bewertung:* **bestätigt**. Die Erstattung deckt den Aufwand bis auf einen kleinen Rest.

## 5 Kindertagesbetreuung (36111)

Der Zuschussbedarf der Kindertagesbetreuung steigt 2027 um 331 TEUR auf 17,8 Mio. EUR (Vorjahr 17,5 Mio. EUR, +2 %; S. 631).
Den Anstieg tragen vor allem die Erstattung von Elternbeiträgen, die bei gleich vielen Kindern (1.350) um 250 TEUR auf 2,3 Mio. EUR
steigt (S. 628), und der Wegfall der Landeszuweisung nach § 13a KiFöG von 300 TEUR (S. 629). Gegenläufig sinkt die Weitergabe an
die Gemeinden um 307 TEUR auf 39,3 Mio. EUR und damit stärker als die laufenden Landeszuweisungen, die um 143 TEUR auf 43,1 Mio. EUR
sinken (S. 629, 630) [R]. Bis 2030 steigt der Zuschussbedarf laut Finanzplanung auf 19,4 Mio. EUR (+9 %; S. 631) [R]. Auffällig
[Muster]: Für 2029 und 2030 nennt das Produktblatt 1.400 Kinder, der Vorbericht 1.350, bei gleichem Betrag von 2,3 Mio. EUR; nur die
Fassung des Vorberichts ist mit 1.716 EUR je Kind in sich stimmig (S. 628, 76) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die Planansätze für die Erstattung der Elternbeiträge mussten auch für 2027 erhöht werden.“ (S. 76).
- *Zahlen:* Die Erstattung steigt von 2,1 Mio. EUR auf 2,3 Mio. EUR, je Kind von 1.530 auf 1.716 EUR im Jahr (S. 628) [R].
- *Bewertung:* **bestätigt**. Der Anstieg ist ein reiner Preiseffekt bei gleicher Kinderzahl.

- *Aussage der Verwaltung:* „Dennoch fallen die Planansätze für das Jahr 2027 in beiden Bereichen geringer aus.“ (S. 76).
- *Zahlen:* Die Zuweisungen des Landes sinken von 43,2 Mio. EUR auf 43,1 Mio. EUR, die Weitergabe an die Gemeinden von 39,6 Mio. EUR
  auf 39,3 Mio. EUR (S. 629, 630).
- *Bewertung:* **bestätigt**. Beide Ansätze sinken leicht, wie beschrieben.

## 6 Unterhaltsvorschuss (34111)

Der Zuschussbedarf für den Unterhaltsvorschuss sinkt 2027 um 118 TEUR auf 3,3 Mio. EUR (−4 %; S. 627) [R]. Die Leistungen bleiben
mit 9,8 Mio. EUR auf dem Stand von 2026, bei 2.417 statt 2.525 Fällen im Monatsdurchschnitt (S. 625) [R]. Bis 2030 steigen die
Leistungen laut Finanzplanung auf 12,3 Mio. EUR und der Zuschussbedarf auf 3,8 Mio. EUR (+18 %; S. 625, 627) [R]. Auffällig
[Muster]: Der Anstieg bis 2030 kommt fast ganz aus dem Aufwand je Fall (+21 %), die Fallzahl steigt nur um 3 % (S. 625) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die Zahl der Leistungsberechtigten nach dem Unterhaltsvorschussgesetz (UhVorschG) ändert sich in den
  Jahren nur geringfügig.“ (S. 75).
- *Zahlen:* Die Zahlfälle liegen bei 28.380 im Ergebnis 2025, 30.300 im Ansatz 2026 und 29.000 im Ansatz 2027 (S. 625); die
  Schwankung beträgt höchstens 7 % [R].
- *Bewertung:* **bestätigt**. Die Fallzahl bewegt sich in einem engen Rahmen.

- *Aussage der Verwaltung:* „Für die Haushaltsplanung 2027 ist keine weitere Anpassung vorgesehen.“ (S. 75).
- *Zahlen:* Die Leistungen bleiben 2027 wie 2026 bei 9,8 Mio. EUR, steigen laut Finanzplanung aber bis 2030 auf 12,3 Mio. EUR
  (+25 %; S. 625) [R].
- *Bewertung:* **teilweise**. Für 2027 bestätigt; die Steigerung ab 2028 erläutert der Text nicht.

## 7 Personal des Jugendamts

Der Personalaufwand des ganzen Teilhaushalts 07 steigt 2027 um 317 TEUR auf 11,2 Mio. EUR (+3 %; S. 623) bei unverändert 135,933
Soll-Stellen (S. 222–248). Der Anstieg kommt damit aus den Kosten je Stelle; die Detailanalyse liegt bei T4. Bis 2030 steigt der
Personalaufwand laut Finanzplanung auf 11,5 Mio. EUR (+3 %; S. 623) [R]. Auffällig [Muster]: Am 30.06.2026 waren 125,273 Stellen
besetzt, 10,660 Stellen oder 8 % weniger als im Soll 2027, mit den größten Lücken bei den Hilfen zur Erziehung (2,292), der
Beistandschaft (1,588) und der Eingliederungshilfe (1,417) (S. 222–248) [R].

*Abgrenzung:* Gezählt ist der ganze Teilhaushalt 07 (Zeile 10, S. 623) einschließlich des Produkts 36363, das keinem Amt
zugeordnet ist und 2027 einen Personalaufwand von 60 TEUR hat (S. 673). Für das Amt 07 ohne dieses Produkt, wie bei T4, sind es
11,1 Mio. EUR (Produktblätter S. 626–675) [R].

*Faktencheck:* **keine Aussage**. Der Vorbericht erläutert den Personalaufwand nur für das gesamte Personalbudget (S. 37).

## 8 Faktencheck im Überblick

Die Blöcke stehen bei den Einheiten oben. Die Bewertung vergleicht nur Aussage und Planzahlen; ob eine genannte Ursache stimmt, lässt
sich aus dem Plan nicht prüfen.

| Aussage der Verwaltung (Kurzfassung) | Seite | Bewertung |
|---|---|---|
| Zuschuss im Budget 07 steigt um 3.893,0 TEUR | S. 74 | bestätigt |
| Solide Planansätze für fünf Hilfeprodukte nicht möglich | S. 79 | nicht belegt |
| Steigende Fachleistungsstunden und Tagessätze maßgeblich | S. 80 | teilweise |
| Lebenshaltungskosten wirken bei stationären Hilfen | S. 80 | teilweise |
| Erhöhter Hilfebedarf ambulant und stationär | S. 80 | teilweise |
| Jugendamt als Ausfallbürge im Schulbereich | S. 80 | bestätigt |
| UMA: Ansätze trotz sinkender Fallzahlen unverändert | S. 81 | teilweise |
| UMA-Kosten werden vom Land erstattet | S. 81 | bestätigt |
| Erstattung der Elternbeiträge erhöht | S. 76 | bestätigt |
| Kita-Zuweisungen in beiden Bereichen geringer | S. 76 | bestätigt |
| Unterhaltsvorschuss: Berechtigte ändern sich nur geringfügig | S. 75 | bestätigt |
| Unterhaltsvorschuss: keine weitere Anpassung 2027 | S. 75 | teilweise |
| Personal des Jugendamts | – | keine Aussage |

## 9 Finanzierung: Bezug zur Kreisumlage und Ergänzungszuweisung

Die Kreisumlage bringt 2027 123,7 Mio. EUR (S. 765); der Zuschussbedarf der Jugendhilfe entspricht rechnerisch 60 % davon, die
Kindertagesbetreuung allein 14 % [R]. Dazu erhält der Landkreis die besondere Ergänzungszuweisung „Hilfe zur Erziehung“ nach § 9 FAG
von 10,5 Mio. EUR, die im Teilhaushalt 10 steht (S. 765). Bis 2030 wächst diese Zuweisung laut Finanzplanung nur um 140 TEUR, der
Zuschussbedarf der Hilfen zur Erziehung dagegen um 8,7 Mio. EUR (S. 765, 648) [R]. Der Vergleich mit der Kreisumlage zeigt nur die
Größenordnung, denn die Kreisumlage deckt den Bedarf des Landkreises insgesamt und ist keiner Aufgabe zugeordnet (§ 99 Abs. 3 KVG LSA).
Das Jahr 2025 fehlt im Vergleich, weil die Kreisumlage dort durch den Sondereffekt Leuna verzerrt ist (S. 29; Thread T7).

## 10 Rechtlicher Rahmen (knapp, aus `docs/06_RECHTSGRUNDLAGEN.md`)

Nur was zum Lesen der Zahlen nötig ist (E-014). ✔ bedeutet, dass Thread R den Wortlaut am amtlichen Text geprüft hat, ○ ist noch offen.
- Hilfen zur Erziehung (§ 27 SGB VIII ✔), Eingliederungshilfe (§ 35a ✔), Hilfen für junge Volljährige (§ 41 ✔), Inobhutnahmen
  (§§ 42, 42a ✔) und Kindertagesbetreuung (§ 24 ✔) sind Rechtsansprüche. Art und Umfang richten sich nach dem Bedarf im Einzelfall.
  Die Fallzahl ist daher nicht frei planbar; gestaltbar sind vor allem die Entgelte mit den Trägern (§§ 78a ff. SGB VIII ○) und die
  Steuerung im Einzelfall.
- § 79 Abs. 3 SGB VIII ✔ verlangt eine dem Bedarf entsprechende Zahl von Fachkräften und ein Verfahren zur Personalbemessung.
- Die Ergänzungszuweisung nach § 9 FAG ✔ ist nicht zweckgebunden (§ 6 FAG ✔). Ihre Beträge sind im Gesetz nur bis 2026 festgelegt;
  für 2027 plant der Landkreis mit vorläufigen Zahlen, ein Übergangs-FAG ist angekündigt (S. 27).
- Die Kreisumlage wird erhoben, soweit die sonstigen Erträge den Bedarf nicht decken (§ 99 Abs. 3 KVG LSA ✔).

## 11 Einschätzung [KI]

Dieser Abschnitt ist eine Einschätzung und nicht Teil der Datenbasis.

Der Anstieg 2027 ist in erster Linie ein Fallzahlanstieg bei den stationären Hilfen zur Erziehung und der ambulanten
Eingliederungshilfe. Der Vorbericht stellt dagegen die Entgelte in den Vordergrund. Beides schließt sich nicht aus, denn der
Preissprung steckt schon im Ansatz 2026; ob dieser Ansatz gereicht hat, zeigt erst das Ist 2026.

Die Finanzplanung 2028 bis 2030 ist uneinheitlich. Bei den Hilfen zur Erziehung steigen nur die Preise, bei Eingliederungshilfe,
Inobhutnahmen und UMA bleiben die Beträge fast gleich. Das Defizit dieser Jahre hängt stark von diesen Annahmen ab.

Die unstimmigen UMA-Fallzahlen, die abweichenden Kita-Zahlen und die eigene Aussage, solide Ansätze seien nicht möglich, sprechen für
Nachfragen zur Planungsmethode. Mögliche Fragen für die Sitzung:
- Welche Fallzahl- und Entgeltannahmen liegen den Ansätzen für Hilfen zur Erziehung und Eingliederungshilfe zugrunde?
- Warum sinkt der Aufwand je stationärer Hilfe 2027, obwohl die Tagessätze steigen?
- Warum bleiben Eingliederungshilfe und Inobhutnahmen bis 2030 fast unverändert?
- Wie hoch war das Ist 2026 je Hilfeart, und wie steht es um die 10,7 unbesetzten Stellen im Jugendamt?

## 12 Prüfbefunde im Plan

Diese Befunde sind an T2 gemeldet und stehen in der Tabelle `pruefung` der Datenbank.
- Auf S. 645 ist der Aufwand der ambulanten Hilfen zur Erziehung 2027 ohne Minuszeichen gedruckt. Der Betrag ist trotzdem ein Aufwand,
  wie Fallzahl mal Kennzahl bestätigt.
- Auf S. 649 trägt die UMA-Kennzahl den Kopf 2024 bis 2029 statt 2025 bis 2030. Die Kennzahl passt nur im Jahr 2026 zu Fallzahl und
  Aufwand (Abschnitt 4).
- Bei den Kita-Elternbeiträgen weichen Produktblatt (S. 628) und Vorbericht (S. 76) für 2029 und 2030 voneinander ab (Abschnitt 5).
- Beim Unterhaltsvorschuss nennt das Produktblatt für 2029 Kosten von 4.603 EUR je Fall (S. 625), der Vorbericht 4.630,00 EUR
  (S. 74); nur der Vorberichtswert passt zu Aufwand und Fallzahl.
- Im Ist 2025 weichen Vorbericht S. 81 und Produktblätter in vier Fällen um bis zu 601 EUR ab (Pflegekinder und Inobhutnahmen,
  S. 645, 652, 655). Die Planjahre stimmen überein.
- Das Produkt 36363 gehört zum Teilhaushalt 07, ist aber keinem Amt zugeordnet (S. 15).

## 13 Methode und Grenzen

- **Aufwand je Fall** ist der Aufwand einer Hilfeart geteilt durch ihre Fallzahl laut Produktblatt [R]. Die gedruckten Monatswerte
  bestätigen diese Rechnung auf 0,05 %, außer bei den in Abschnitt 12 genannten Fällen. Beim Unterhaltsvorschuss sind die Fälle
  Zahlfälle geteilt durch 12.
- **Mengen- und Preiseffekt** zerlegen die Änderung des Aufwands ohne Rest: Der Mengeneffekt ist die Änderung der Fallzahl mal dem
  mittleren Aufwand je Fall, der Preiseffekt die Änderung des Aufwands je Fall mal der mittleren Fallzahl. „Preis“ umfasst Entgelte,
  Hilfedauer und die Zusammensetzung innerhalb einer Hilfeart. Verschiebungen zwischen Hilfearten sind in den Summen enthalten und
  nicht getrennt ausgewiesen.
- **Zahlenformat** nach Mustervorlage T8: ab 1 Mio. EUR eine Nachkommastelle, darunter ganze TEUR, Prozent ganzzahlig. Zitate und
  Vorberichtsbeträge stehen in der Genauigkeit der Quelle; die genauen Werte stehen in `TABELLEN.md`.
- Es gibt nur die Vergleichsspalten des Plans 2027. Der Vergleich von Planständen und mit dem Ist 2024 bis 2026 folgt in der
  Entscheidungsspur (E-013), sobald Christian die Vorjahres-PDFs freigibt (E-007).
- Alle Zahlen lassen sich neu erzeugen: `python3 -I analysen/jugendhilfe/auswertung.py` aus dem Repo-Root. Die Ausgaben stehen in
  `TABELLEN.md` und `out/`; `out/jugendhilfe_atlas.json` ist das Datenpaket für den Haushaltsatlas.
