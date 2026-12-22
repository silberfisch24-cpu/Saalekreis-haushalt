# Haushaltsszenarien 2027–2032: Was braucht ein Ausgleich über fünf Haushalte? (T19)

*Thread T19 · Stand 17.12.2026 · Auftrag Christian 17.12.2026: Antworten auf die Rückfragen 11:29, Good Governance 11:31,
Zielhorizont fünf Haushalte 2028–2032 und für 2027 nur Sofortmaßnahmen 12:24.
Mio. EUR, Ergebnishaushalt. Erzeugt mit `python3 -I analysen/szenarien/erzeuge_t19.py`; alle Zahlen stehen mit Beleg in
`out/TABELLEN.md` (S1–S13) und den CSV-Dateien. Kennzeichnung: ohne Zusatz oder **[F]** = Fakt aus Plan/Ist ·
**[A]** = Annahme · **[R]** = eigene Rechnung · **[E]** = Einstufung T19 · **[KI]** = Bewertung, keine Feststellung.
Die Grundlagen sind übernommen, nicht neu erhoben: T15 (Wachstum, Leuna), T7 (Kreisumlage/FAG), T13, T5 (Einstufung), T10 (Eigenkapital), T18 (Good Governance).*

![Jahresergebnis](out/t19_ergebnis.svg)

> **Stand 22.12.2026 (gilt vor dem Text unten):** Die korrigierte Planung schreibt jetzt auch die Landeszuweisungen nach Trend fort
> (Vorgabe 22.12.2026: Kosten und Zuweisungen gleich behandeln). Auftragskostenpauschale und Ergänzungszuweisungen wachsen ab dem
> Plan 2027 um 4,0 Mio. EUR im Jahr wie 2020–2025 (2032 +19,5); die Schlüsselzuweisung bleibt beim Plan (Steuerkraft), fallbezogene
> Erträge und Gebühren bleiben unverändert. Personal, Jugend und Soziales werden in Prozent fortgeschrieben, weil sie Jahr für Jahr
> gleichmäßig gewachsen sind; die Zuweisungen als fester Betrag, weil das Land sie in Stufen (2022, 2024) erhöht hat und ein
> Prozentsatz diese Sprünge jedes Jahr neu aufzinsen würde (wie bei den übrigen Bereichen). Spanne in `out/TABELLEN.md` S4c:
> 2032 −89,5 bis −126,6. Seit 21.12. enthalten: 3 % Zins auf den ganzen Kassenkredit (2032 8,9), Unterhaltsvorschuss-Rückgriff nach Ist 2025.
> Damit: B1-a 2028 −60,5, 2030 −77,2, 2032 −105,6 (Fall c −120,9); Eigenkapital Ende 2029 −43,0, Ende 2032 −316,5. Best Case B 2032 +1,9
> (ohne Hebesatzpunkte), Pakete 1/2/3 2032 −80,6 / −69,2 / −33,5. Maßgeblich sind die Tabellen in `out/TABELLEN.md`; ältere Zahlen im
> Fließtext werden in der Schlussredaktion angeglichen.

## Kernaussage

1. **Ohne Gegensteuern wächst das Defizit bis 2032 auf über 100 Mio. EUR im Jahr.** Ab 2028 ist mit dem Wachstum gerechnet, das das Ist
   2020–2025 tatsächlich hatte. Dann fehlen 62 Mio. EUR (2028), 85 Mio. EUR (2030) und 118 Mio. EUR (2032) [R]. Der Plan rechnet mit
   40,5, 48,0 und fortgeschrieben 54,6 Mio. EUR. Im ungünstigsten Fall c sind es 2032 133 Mio. EUR. Das Eigenkapital ist schon **Ende 2029**
   aufgebraucht, ein Jahr früher als im Plan (S3, S4).
2. **Der Plan unterstellt eine Bremse, die es im Ist nie gab.** Personal wuchs 2020–2025 um 5,9 % im Jahr, der Plan rechnet mit 2,1 %.
   Die übrigen Fachbereiche (Schulen, Straßen, Verwaltung, Kultur) wuchsen um 4,5 Mio. EUR im Jahr, der Plan lässt sie ab 2028 sinken.
   Diese beiden Punkte machen 2029 gut 22 der 32 Mio. EUR Unterschied aus (S3).
3. **Der Ausgleichspfad bis 2032 verlangt steigende Verbesserungen: 34 Mio. EUR im Jahr 2028, 71 Mio. EUR im Jahr 2030 und 118 Mio. EUR im Jahr 2032.**
   Diese Beträge sind gegenüber dem bisherigen Verlauf gerechnet (S4b). Auf dem Pfad bleibt das Eigenkapital knapp positiv (Tiefpunkt 19,7 Mio. EUR Ende 2031).
   2027 lässt sich mit Sperre und Gebühren nur um gut 2 Mio. EUR verbessern (S4a).
4. **Kein einzelner Hebel und keines der Ausgabenpakete erreicht den Pfad.** Bis 2032 bringen alle freiwilligen Leistungen zusammen
   höchstens 12 Mio. EUR, höhere Entgelte der freiwilligen Einrichtungen 1,3 (Best Case 1,8) und eine Sperre gut 3 Mio. EUR im Jahr. Spürbar wirken nur breite Hebel. Den größten Beitrag liefert eine
   Begrenzung des Zuschussbedarfs auf +2 % im Jahr: 70 Mio. EUR im Jahr 2032. Danach kommen das Einfrieren der stärksten Kostentreiber (38),
   ein nominal konstantes Personalbudget (27) und 10 % Aufgabenkritik in allen nicht fest gebundenen Bereichen (18) (S5).
5. **Ausgleich 2032 heißt: Der Zuschussbedarf der Fachbereiche darf nicht mehr wachsen, sondern muss leicht sinken.** Er müsste von 237 (2027) auf
   213 Mio. EUR im Jahr 2032 zurückgehen, also um 2 % im Jahr; bei bisherigem Verlauf wären es 331 Mio. EUR (S7). Selbst wenn der Bedarf
   nur noch mit 2 % im Jahr wächst (Paket 3), fehlen 2032 noch 48 Mio. EUR. Das wären rund 15 Hebesatzpunkte Kreisumlage, im Fall c rund 22 (S6).
6. **Auch der beste Fall braucht einen kleinen Schritt bei der Kreisumlage.** Der beste Fall ist ein Deckel von 2 % zusammen mit Paket 2,
   halbierten freiwilligen Leistungen und Entgelten nach Zieldeckung. Er bleibt bis 2030 etwas hinter dem Pfad und lässt 2032 rund 16 Mio. EUR offen, das sind knapp 5 Hebesatzpunkte.
   Mit einem Deckel von 4 % sind es 40 Mio. EUR (Abschnitt 5a, S6a).
7. **Gebühren sind kein großer Hebel.** Fast alle Gebühren der Pflichtaufgaben legen Bund oder Land fest; sie bleiben konstant. Die Zielregel
   (KVHS 50 %, Musikschulen 40 %, im Best Case 50 %, Museen 15 % Kostendeckung) bringt 2032 1,5 Mio. EUR (Best Case 2,0), davon Musikschulen 1,15 (1,64) nach der Einzelanalyse TH 05, gut die Hälfte eines Hebesatzpunkts
   ([GEBUEHREN_KOSTENDECKUNG.md](out/GEBUEHREN_KOSTENDECKUNG.md)).

## Worum es geht

Christian fragt, welche Entwicklungen möglich sind und was nötig ist, damit der Kreis bei realistischer Einnahmenplanung wieder
ausgeglichen planen kann. Die Rücklage ist 2027 verbraucht. Ziel ist der Ausgleich über fünf Haushalte, 2028 bis 2032. Für 2027 kommen nur
Sofortmaßnahmen in Frage: eine Haushaltssperre und Gebührenanpassungen ab Ende 2027.

## 1 Das Modell in sechs Sätzen

1. **B0 Plan:** der Ergebnisplan HH 2027 mit Finanzplanung bis 2030 (HH2027_T1 S. 120). 2031 und 2032 sind mit der Veränderung 2029→2030 fortgeschrieben [A].
2. **B1 korrigiert:** Ausgangspunkt ist der Plan 2027, denn im Planjahr treffen die Ansätze gut (T15). Ab 2028 wachsen Personal (+5,9 %),
   Jugend (+7,4 %) und Soziales (+8,8 %) wie im Ist 2020–2025, Jugend und Soziales jeweils ohne Personal. Die übrigen Bereiche wachsen linear um 4,5 Mio. EUR im Jahr (S1).
   Die Erträge der Fachbereiche (Erstattungen, Gebühren) sind enthalten, weil mit dem Zuschussbedarf gerechnet wird, also Aufwand minus Ertrag.
3. **Kreisumlage:** 2028 und 2029 gelten die bekannten Leuna-Zahlen (Kämmerei; Leunas Haushaltsplan), die übrigen 19 Gemeinden wachsen um 4,7 % im Jahr wie 2019–2026.
   Ab 2030 gibt es drei Szenarien. **a:** Leuna zahlt wie im Mittel 2019–2027. **b:** Leuna hat dauerhaft 20 Mio. EUR weniger Gewerbesteuer. **c:** wie b, dazu zahlen die übrigen 19 Gemeinden ab 2028 5 % weniger (S2).
4. **Ausgleichspfad [A]:** Der Fehlbetrag 2027 laut Plan (35,0) sinkt in fünf gleichen Schritten auf 0 im Jahr 2032 (S4b).
5. **Mehrfehlbetrag** gegenüber dem Plan wird als Kassenkredit mit 3 % verzinst [A].
6. **Hebel H1–H9** wirken gegenüber B1. Drei Pakete rechnen Überschneidungen heraus (S5, S6).

Die übrigen Bereiche sind linear fortgeschrieben, weil der Durchschnittssatz von +13,3 % im Jahr durch die Sprünge 2024/25 (Kreisstraßen, Abschreibungen) verzerrt ist.
Rechnet man sie wie im Plan, sind die Fehlbeträge rund 9 bis 22 Mio. EUR kleiner. Am Gesamtbild ändert das nichts (S3, Spalte „übrige Bereiche wie Plan“).

## 2 Die Lage ohne Gegensteuern

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Plan (B0) | −40,5 | −44,7 | −48,0 | −51,2 [A] | −54,6 [A] |
| korrigiert, a | −62,4 | −77,1 | −84,8 | −100,8 | −118,1 |
| korrigiert, b | −62,4 | −77,1 | −92,9 | −109,1 | −126,7 |
| korrigiert, c | −67,3 | −82,3 | −98,5 | −115,2 | −133,2 |
| Ausgleichspfad | −28,0 | −21,0 | −14,0 | −7,0 | 0,0 |
| nötige Verbesserung gegenüber a | 34,4 | 56,1 | 70,8 | 93,8 | 118,1 |

**Treiber [R].** Gegenüber dem Plan fehlen 2029 rund 32 Mio. EUR. Davon entfallen 16,0 auf die übrigen Fachbereiche, 6,3 auf
Personal, 4,8 auf Soziales, 3,0 auf Jugend, 1,6 auf die Kreisumlage und 0,7 auf Zinsen (S3). Bis 2032 wächst der Abstand, weil die
Raten aufeinander aufbauen. Werte nach 2030 sind deshalb unsicherer als die für 2028 und 2029.

**Gegenbewegung.** Das Ist lag 2019–2025 jedes Jahr besser als der Plan, im Mittel um 11,7 Mio. EUR (T15). Dieses Polster ist
bewusst nicht eingerechnet. Es kam vor allem aus nicht verausgabten Mitteln und schrumpft seit 2024 (T15 Abschnitt 1).

## 3 2027: nur Sofortmaßnahmen

Eine Haushaltssperre von 5 % auf Sachaufwand und freiwillige Zuschüsse bringt 2027 je nach Vollzug 1,1 bis 2,3 Mio. EUR. Höhere Entgelte der
freiwilligen Einrichtungen ab 1. Dezember 2027 (erste Stufe) bringen 2027 nur 0,02 Mio. EUR, ab 2032 voll 1,3 Mio. EUR im Jahr (S4a).
Gebühren mit Bundes- oder Landessätzen kann der Kreis nicht anheben. Das Jugendamt ist von
der Sperre ausgenommen (Rechtsansprüche, T18 Regel 10). Gegen den Fehlbetrag 2027 von 35 Mio. EUR ist das wenig. Der Wert für 2027 liegt eher darin,
dass die Sperre zeigt, wo Mittel tatsächlich verzichtbar sind. Das ist eine Vorbereitung der Aufgabenkritik für 2028 [KI].

## 4 Was die Hebel bringen

![Hebel 2032](out/t19_hebel_2032.svg)

| Hebel | Stellschraube | Wirkung 2028 / 2032 | Einordnung |
|---|---|---:|---|
| H1 freiwillige Leistungen | 25 / 50 / 100 % weniger | 2028: 2,4 / 4,8 / 9,7; 2032: 3,1 / 6,2 / 12,4 | 15 Produkte (T5), vor allem Kultur, Musikschulen, Museen; mit Personal, ohne Abschreibungen; Basis Ist 2025, wächst mit Sach- und Personalbedarf |
| H2 Gebühren, Entgelte | Zieldeckung: KVHS 50 %, Musikschulen 40 % (Best Case 50 %, Christian 21.12.), Museen und Burg 15 % (Christian 13:06); Musikschulen in fünf Stufen bis 2032 (13:19), übrige in drei Stufen bis 2030 | 0,3 / 1,5 | Lücke Ist 2025 × 1,035 je Jahr, Musikschulen Wirkung je Jahr aus TH 05 (Regelwerk B7); Gebühren mit Bundes-/Landessätzen (8,1 Mio. EUR Ist 2025) konstant; eigene Amtsgebühren ebenfalls konstant (13:21); Abfall außen vor |
| H3 Kreisumlage | +1 Hebesatzpunkt auf alle Sätze | 2,6 / 3,3 je Punkt | wirkt voll, weil der Satz die Schlüsselzuweisung nicht ändert; Belastung je Gemeinde S11 |
| H4 Regenschirm | 5 / 10 / 15 / 20 % weniger | 10 %: 13,5 / 17,9 | Basis Ist 2025 105,8 Mio. EUR, wächst wie die korrigierte Planung: alles außer „echter Pflicht“ (S12), ohne Personal und Abschreibungen |
| H5 Zuschussbedarf der Teilhaushalte deckeln | höchstens +0 / +2 / +3 % im Jahr | 2 %: 11,8 / 69,7 | Gesamtdeckel für TH 01–09 inkl. Personal; Aufteilung nach Anteil S8 (Jugend 31 %, Soziales 20 %, Schulen 20 %) |
| H6 größte Zuschussprodukte | −10 / −20 % | 10 %: 10,2 / 13,6 | HzE, KdU, ÖPNV, Schülerbeförderung, IT u. a. (S9); Kita als echte Pflicht ausgenommen |
| H7 stärkste Kostentreiber | höchstens +2 % oder eingefroren | 5,7 / 28,3 oder 7,5 / 37,5 | ÖPNV, HzE, Kreisstraßen, § 35a, Immobilien u. a. (S10) |
| H8 Personal | Zuwachs halbiert · Stellen wie 2022 bis 2032 · nominal konstant | 2,4 / 14,4 · 2,5 / 15,2 · 4,8 / 27,3 | „Stellen wie 2022“ heißt 89 Stellen weniger, gleichmäßig rund 18 im Jahr bis 2032, nur über Altersabgänge und Digitalisierung, ohne Entlassungen. Das ist das Maximalziel (Christian 13:25) |
| H9 Haushaltssperre | 5 %, Wirkung 50–100 % | 1,2–2,4 / 1,6–3,3 | wirkt nur im Sperrjahr; Jugendhilfe ausgenommen; überschneidet sich mit dem üblichen Minderausgaben-Polster |

**Was auffällt [R].** Der Personalzuwachs besteht zu fast fünf Sechsteln aus Preis und Struktur (+4,9 % im Jahr) und nur zu einem Sechstel aus
mehr besetzten Stellen (+1,0 %). Ein Stellenabbau auf den Stand 2022 bremst deshalb auf Dauer weniger als ein nominal konstantes Budget.
Ein konstantes Budget ist ohne Abbau aber nicht zu halten: Es verlangt rund 45 Stellen weniger im Jahr, mehr als die 20 bis 45 Abgänge, die je Jahr frei werden (Renten laut Plan plus 2 % sonstige).

## 5 Pakete gegen den Ausgleichspfad

| Szenario a | Wirkung 2028 | Wirkung 2032 | Hebesatzpunkte bis zum Pfad 2028 / 2032 |
|---|---:|---:|---:|
| ohne Maßnahmen | – | – | 13,5 / 36,2 |
| Paket 1 „Dämpfen“: Personalzuwachs halbiert, 5 % Regenschirm, Entgelte nach Zieldeckung | 9,4 | 24,7 | 9,8 / 28,6 |
| Paket 2 „Konsequent“: Stellen wie 2022 bis 2032, 10 % Regenschirm, freiwillige Leistungen −50 %, Entgelte nach Zieldeckung | 17,4 | 36,0 | 6,6 / 25,2 |
| Paket 3 „Inflationsdeckel“: Zuschussbedarf TH 01–09 höchstens +2 % im Jahr | 11,8 | 69,7 | 8,8 / 14,8 |

In b und c ist die Lücke ab 2030 um 8 bis 15 Mio. EUR größer. Mit Paket 3 wären es dann 2032 rund 18 bzw. 22 Punkte (S6).
Zum Vergleich: Die Hebesätze liegen seit 2011 bei 39, 41 und 45 v. H. 15 Punkte mehr wären eine Erhöhung um gut ein Drittel.

**Notwendige Dämpfung (S7).** Ohne höhere Kreisumlage darf der Zuschussbedarf der Fachbereiche 2032 höchstens 213 Mio. EUR betragen.
Das sind 24 Mio. EUR weniger als 2027 und 118 Mio. EUR weniger, als bei bisherigem Verlauf zu erwarten wäre. Er müsste also um 2,1 % im Jahr sinken,
im Fall c um 3,5 %. Im Ist 2020–2025 wuchs dieser Bedarf um 8,2 % im Jahr.

## 5a Best-Case-Varianten unter Kostendeckel (Christian 12:49)

**Worum es geht.** Wie weit kommt man, wenn man die Pakete verschärft und zugleich das Kostenwachstum begrenzt? Der Zuschussbedarf der
Fachbereiche (TH 01–09, inklusive Personal) darf dabei höchstens um 2 % oder 4 % im Jahr wachsen. Er startet von dem Stand 2027, der um die
einmaligen Kürzungen gesenkt ist. Basis der Maßnahmen ist Ist 2025 (Regelwerk B1); Stellen und Entgelte werden mit 3,5 % je Jahr fortgeschrieben, Prozentkürzungen wachsen mit ihrem Block (DOKUPRAXIS §13). Dazu steigen die Entgelte freiwilliger Einrichtungen bis zur Zieldeckung (Regel vom 17.12. 13:06; S6a).

- **A „Paket 1 plus“:** 5 % Regenschirm, freiwillige Leistungen dauerhaft −25 % (mit Burg, Museen, Theater; bei der Burg bleibt nur die bauliche Unterhaltung ungekürzt, die Bewirtschaftung wird mitgekürzt), Entgelte nach Zieldeckung.
- **B „Paket 2 plus“:** Stellen wie 2022 bis 2032 (Maximalziel, ohne Entlassungen), 10 % Regenschirm, Entgelte nach Zieldeckung, freiwillige Leistungen zusätzlich −25 % des Rests (Regelwerk B4).

Die frühere Annahme „Gebühren +5 % bzw. +10 % je Jahr“ ist ersetzt: Gebühren mit Bundes-/Landessätzen bleiben konstant, nur die freiwilligen Einrichtungen steigen bis zum Ziel.

Der Deckel ersetzt den halbierten Personalzuwachs aus Paket 1; das Personal muss sich in den Deckel einfügen.

| Szenario a (c in Klammern) | Deckel | 2028 | 2030 | 2032 | Eigenkapital Ende 2032 | Hebesatzpunkte bis Ausgleich 2032 |
|---|---|---:|---:|---:|---:|---:|
| Ausgleichspfad | | −28,0 | −14,0 | 0,0 | | |
| B „Paket 2 plus“ | 2 % | −33,8 | −22,5 | −17,1 (−31,1) | −36,0 | 5,2 (10,6) |
| A „Paket 1 plus“ | 2 % | −41,7 | −34,3 | −33,4 (−47,5) | −95,8 | 10,2 (16,2) |
| nur Deckel | 2 % | −50,6 | −44,8 | −44,4 (−59,5) | −146,7 | 13,6 (20,3) |
| B „Paket 2 plus“ | 4 % | −38,3 | −36,7 | −42,1 (−56,4) | −108,2 | 12,9 (19,2) |
| A „Paket 1 plus“ | 4 % | −46,3 | −49,3 | −59,6 (−74,7) | −171,4 | 18,3 (25,4) |
| nur Deckel | 4 % | −55,4 | −60,3 | −72,6 (−87,7) | −226,7 | 22,3 (29,9) |

**Kernaussage [R].** Selbst der beste Fall erreicht den Ausgleich 2032 nicht. Gemeint ist B mit 2 %-Deckel: Er liegt bis 2030 um 6 bis 9 Mio. EUR hinter dem Pfad,
weil der Stellenabbau erst 2032 voll wirkt. 2032 bleiben rund 17 Mio. EUR offen. Das Eigenkapital ist Ende 2031 aufgebraucht (−18,9) und Ende 2032 negativ (−36,0).
Für den Ausgleich 2032 fehlen noch gut 5 Hebesatzpunkte (Fall c: gut 10). Der Deckel entscheidet mehr als die Einzelmaßnahmen:
Zwischen 2 % und 4 % liegen 2032 rund 25 Mio. EUR, mehr als alle Kürzungen in A zusammen. Bei 4 % steigt der Fehlbetrag ab 2031 wieder.

**Auffälligkeit.** Entgelte bringen wenig: Die Zieldeckung liefert 2032 voll 1,5 Mio. EUR (Musikschulen 40 %), im Best Case 2,0 und in B nach gekürzten freiwilligen Leistungen 1,5.
Die Musikschulen müssten ihre Entgelte dafür über fünf Jahre etwa verdoppeln bis verdreifachen (heute 19–21 % Deckung, je Stufe rund 6 Prozentpunkte); ob die Nachfrage das trägt, ist offen [A].
Freiwillige Leistungen −25 % bringen rund 2,3 Mio. EUR im Jahr.

## 6 Bewertung und Einordnung nach der Good-Governance-Leitlinie (T18) [KI]

- **Regel 1 „Ehrlich planen“.** Schon die korrigierte Basis ist das wichtigste Ergebnis. Ein Konsolidierungskonzept auf Basis der
  Finanzplanung 2027 würde die Lücke 2029 um gut 30 Mio. EUR unterschätzen und 2032 um über 60 Mio. EUR. Erste Forderung wäre daher eine Finanzplanung mit
  Ist-Trend und ausgewiesenem Prognosefehler.
- **Regel 2 „Früh handeln“.** 2028 ist das letzte Jahr mit positivem Eigenkapital ohne Gegensteuern. Der Ausgleichspfad hält das Eigenkapital nur
  dann positiv, wenn schon 2028 rund 34 Mio. EUR erreicht werden. Maßnahmen, die erst 2029 oder 2030 greifen, reichen dafür nicht.
- **Regel 3 „Beziffern statt ankündigen“.** Der Pfad in S4b ist der Maßstab für ein Konzept: Jahresziele von 34 bis 118 Mio. EUR gegenüber
  dem bisherigen Verlauf. Die Pakete hier sind Rechenbeispiele, kein Vorschlag mit Verantwortlichen.
- **Regel 6 „Preis und Menge trennen“.** Beim Personal treibt der Preis (+4,9 %), nicht die Menge (+1,0 %); in der Jugendhilfe die
  Kosten je Fall, nicht die Fallzahl (T15). Hebel, die nur auf Mengen zielen (Stellen, Fälle), greifen deshalb zu kurz. Hebel auf
  Preise sind Eingruppierung, Entgeltverträge mit Trägern und Standards.
- **Regel 10 „Rechtsansprüche wahren“.** Haushaltssperren wirken in der Jugendhilfe nicht und sind dort ausgenommen. HzE und
  § 35a liegen trotzdem in der Aufgabenkritik, weil ihre Höhe nicht 1:1 festgeschrieben ist. Der Weg führt über Steuerung und Verträge (T17, T18).
- **Gesamtbild.** Ein Deckel von 2 % auf den Zuschussbedarf ist der einzige Ausgabenhebel, der über fünf Jahre in die Größenordnung des Pfades kommt.
  Er verlangt, das Wachstum gegenüber dem Ist 2020–2025 auf ein Viertel zu senken. Der Rest müsste über die Kreisumlage kommen oder
  vom Land (FAG, Konnexität, T12). Eine Kreisumlage in dieser Höhe stößt an § 99 Abs. 3 KVG LSA (Mindestausstattung der Gemeinden).
  Die Gemeinden planen 2028 schon jetzt mit weniger Kreisumlage als der Kreis (T7). Das spricht dafür, das Konzept zum HH 2028 als
  Kombination anzulegen: Ausgabendeckel mit Aufgabenkritik, ein maßvoller und begründeter Schritt bei der Kreisumlage und eine Forderung an das Land.

## Grenzen

- Ist 2025 ist vorläufig (vor Jahresabschluss). 2031 und 2032 sind fortgeschrieben; je weiter weg, desto unsicherer.
- B1 schreibt Blöcke fort, nicht Einzelprodukte. Einmaleffekte im Plan 2027 laufen mit.
- Investitionen, Liquidität und Kredite sind nur über den Kassenkreditzins abgebildet. Die Abschreibungen stecken im Trend der Fachbereiche.
  Der Ausgleichspfad baut die aufgelaufenen Fehlbeträge nicht ab (§ 100 KVG LSA).
- Die Einstufung „echte Pflicht“ (S12) hat T19 auf Produktebene nach Christians Definition vorgenommen. Gemischte Produkte
  (Verwaltungsanteil in Pflichtleistungen) sind ganz einer Seite zugeordnet.
- Kreisumlage brutto. Ob die Schlüsselzuweisung ausgleicht, hängt am FAG ab 2027, das noch nicht beschlossen ist.
- Die Pakete sind für Szenario a gerechnet; die Hebel wirken in b und c fast gleich.
- Belastung je Gemeinde je Hebesatzpunkt ist eine Näherung über den Anteil an der Kreisumlage 2027.
- Wer Gebührensätze festlegt, ist aus den Produktseiten (Auftragsgrundlage, Rechtsbindungsgrad) und dem Bundesrecht abgeleitet. Die Volltexte des
  Landesrechts (AllGO LSA, Baugebührenverordnung) waren aus der Cloud nicht abrufbar. Die Verwaltungskostensatzung des Kreises ist im Haushalt genannt,
  aber nicht veröffentlicht gefunden. Die Burg Querfurt ist mit 15 % gerechnet (Christian 13:21); eigene Amtsgebühren bleiben im Modell konstant (13:21).
