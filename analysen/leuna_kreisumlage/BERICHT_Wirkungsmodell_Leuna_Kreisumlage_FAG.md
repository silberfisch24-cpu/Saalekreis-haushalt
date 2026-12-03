# Wirkungsmodell: Gewerbesteuer Leuna, Umlagen an Land/Bund und Kreis, Finanzausgleich (HH 2027)

> Thread T7 · Stand 03.12.2026 · Datenbasis: `db/haushalt.sqlite` (HH 2027, BV 062/2026, Planstand Vorlage) und
> Anl. 3 zur BV 062/2026 mit Anhängen. Belegliste: [`belege.csv`](belege.csv) (B01–B190; B118–B177 Langfristreihe 2019–2027, B178–B190 je Einwohner, aus den Haushalten 2020–2027; B58–B70 und B82–B84 aus Quellen der Stadt Leuna, des Landes und des StaLa, Stand 03.12.2026). Nachrechnung und
> Rechenbeispiel: [`wirkungsmodell.py`](wirkungsmodell.py), Ausgabe [`wirkungsmodell.json`](wirkungsmodell.json).
>
> Kennzeichnung: **[F]** Fakt (Dokument + Seite) · **[N]** Normtext (Quelle unten) · **[M]** Modellannahme / Einstufung
> von T7 · **[B]** Bewertung (Interpretation, nicht Teil der Datenbasis).

## 1. Kurzfassung

1. **Ein Euro Gewerbesteuer in Leuna wirkt im Kreishaushalt erst zwei Jahre später** – und dann über drei Kanäle mit
   unterschiedlichen Vorzeichen: Kreisumlage steigt (t+2), Schlüsselzuweisungen des Landes an den Kreis sinken (t+2),
   und über die Finanzausgleichsumlage Leunas sinkt die Kreisumlage ein Jahr danach wieder etwas (t+3). [N][M]
2. **Brutto ist der Effekt groß, netto klein.** Bei +10 Mio. EUR Gewerbesteuer in Leuna (Hebesatz 350 v. H.) steigt die
   Kreisumlage nach zwei Jahren um rd. **4,05 Mio. EUR**. Nach Abzug der Gegenwirkungen bleiben dem Kreis über zwei Jahre
   verteilt nur zwischen **rd. +0,7 Mio. EUR und rd. 0 EUR** (je nach Auslegung von § 15 FAG, Abschnitt 5). [M]
3. **Die Schwankung selbst ist das Problem, nicht der Saldo.** Weil die Kanäle zeitversetzt (t+2, t+3) und mit
   Schwellen wirken (Kreis-Schlüsselzuweisung kann nicht unter 0 fallen), kommen Leuna-Spitzen als Ertragsspitze an und
   „hallen“ ein Jahr später negativ nach. Das zeigt der reale Verlauf von 2023 bis 2027 (Abschnitt 4). [F][B]
4. **Das Land spart über den Finanzausgleich nichts**, solange die Finanzausgleichsmasse als fester Betrag festgelegt ist:
   Weniger Schlüsselzuweisungen für den Saalekreis heißt mehr für die anderen Landkreise, die Finanzausgleichsumlage Leunas
   fließt in die Schlüsselmasse aller kreisangehörigen Gemeinden des Landes. Echte Mehreinnahmen für Land und Bund
   entstehen nur über die Gewerbesteuerumlage. [N][M]
5. **Stand der offenen Punkte (03.12.2026):** Leunas Gewerbesteuer-Hebesatz beträgt 2026 und 2027 amtlich 350 v. H.
   (der Pressewert 470 v. H. ist nicht bestätigt). Ein FAG 2027 ist nicht in Kraft. Leuna plant die Gewerbesteuer von
   71,6 Mio. EUR (Ergebnis 2024) auf 16,6 Mio. (2026) und 20,25 Mio. EUR (2027). Offen bleibt, wie das Statistische
   Landesamt die Umlagekraftmesszahl rechnet; die Grundlagen sind nur der Verwaltung zugänglich (Abschnitt 7). [F]
6. **Langfristig verschiebt sich die Last zu den übrigen 19 Gemeinden.** Ihre Kreisumlage stieg von 2019 bis 2026 von
   70,0 auf 96,5 Mio. EUR (+38 %), bei allen 19. Leunas Kreisumlage schwankte zwischen 10,1 und 85,9 Mio. EUR. Der Anteil
   der übrigen stieg von 70 % auf 88 %. Die Finanzplanung des Kreises lag für t+1 bis t+3 um bis zu 16 Mio. EUR daneben
   (Abschnitt 4a, FC-7). [F][B]
7. **Je Einwohner** zahlten die übrigen 19 Gemeinden 2019 410 EUR und 2026 573 EUR (+40 %), Leuna das 1,7- bis
   13,7-Fache ihres Medians. Ungeklärt ist der Anstieg in Farnstädt auf 1.187 EUR je Einwohner 2027 (Abschnitt 4b). [R][B]

## 2. Die Beteiligten und die Geldflüsse (Schema)

```mermaid
flowchart LR
  U[Unternehmen am Chemiestandort] -- "Gewerbesteuer (Jahr t)" --> L[Stadt Leuna]
  L -- "Gewerbesteuerumlage 35 % des Grundbetrags (t)<br/>§ 6 GemFinRefG" --> BL[Bund 14,5 / Land 20,5]
  L -. "Ist-Aufkommen t ergibt Steuerkraftzahl t+2<br/>§ 14 FAG" .-> SKZ((Steuerkraftzahl<br/>Gewerbesteuer))
  SKZ -- "45 % in die Kreisumlage (t+2)<br/>§ 19 FAG, Satzung § 5" --> K[Landkreis Saalekreis]
  SKZ -- "25 % des Überschusses über<br/>Bedarfsmesszahl als FAU (t+2)<br/>§ 12 Abs. 4 Nr. 1 FAG" --> M[Teilschlüsselmasse<br/>kreisangehörige Gemeinden LSA]
  L -- "Finanzausgleichsumlage (t+2)" --> M
  SKZ -- "40 % in die Umlagekraftmesszahl<br/>§ 15 FAG" --> UK((Umlagekraft-<br/>messzahl Kreis))
  UK -- "Lücke zur Bedarfsmesszahl zu 90 %<br/>ausgeglichen § 12 Abs. 3" --> SZ[Schlüsselzuweisung<br/>an den Kreis (t+2)]
  SZ --> K
  L -- "FAU = negative Schlüsselzuweisung<br/>39 % davon mindern die Kreisumlage (t+3)" --> K
```

Lesehilfe: Durchgezogene Pfeile sind Zahlungen, gestrichelte sind Bemessungsgrößen. Die Kreisumlage ist eine Zahlung
Leunas an den Kreis; ihre Höhe hängt aber nicht an der aktuellen Gewerbesteuer, sondern an der Steuerkraftzahl auf Basis
des **vorvergangenen** Jahres und an den Schlüsselzuweisungen des **vergangenen** Jahres (§ 19 Abs. 2, § 14 Abs. 3 FAG;
so auch der Vorbericht: Grundlage 2027 ist die Kassenstatistik 2025, HH2027_T1 S. 28; wörtlich S. 93: „wirken sich zwei Jahre später auf die Erträge der Kreisumlage aus“). [N][F]

## 3. Regeln im Einzelnen (Normen)

| Schritt | Regel | Quelle |
|---|---|---|
| Gewerbesteuerumlage | Istaufkommen ÷ Hebesatz × Vervielfältiger; Vervielfältiger = Bund 14,5 % + Land 20,5 % = 35 %. Abschläge vierteljährlich, Rest bis 1. Februar des Folgejahres. | § 6 Abs. 2, 3, 7 GemFinRefG [N] (Q1) |
| Steuerkraftzahl Gewerbesteuer | Istaufkommen des **vorvergangenen** Jahres ÷ eigener Hebesatz × 350 v. H. (kreisangehörige Gemeinden), abzüglich der im vorvergangenen Jahr abgeführten Gewerbesteuerumlage. | § 14 Abs. 3 Nr. 2 und 4 FAG [N] (Q2, S. 9) |
| Steuerkraftmesszahl | Summe der Steuerkraftzahlen GrSt A/B, GewSt, Gemeindeanteile ESt und USt. | § 14 Abs. 2 FAG [N] (Q2, S. 9) |
| Finanzausgleichsumlage (FAU) | Übersteigt die Steuerkraftmesszahl die Bedarfsmesszahl um mehr als 10 v. H., werden 25 v. H. des Unterschiedsbetrags erhoben; festgesetzt als **negative Schlüsselzuweisung**, fließt in die Teilschlüsselmasse der kreisangehörigen Gemeinden. | § 12 Abs. 4 Satz 1 Nr. 1, Satz 2 FAG [N] (Q2, S. 7) |
| Schlüsselzuweisung Landkreis | Bleibt die Umlagekraftmesszahl hinter der Bedarfsmesszahl zurück, werden 90 v. H. der Lücke ausgeglichen. | § 12 Abs. 3 FAG [N] (Q2, S. 7) |
| Umlagekraftmesszahl | 40 v. H. der Steuerkraftmesszahlen und der Schlüsselzuweisungen der kreisangehörigen Gemeinden. | § 15 FAG [N] (Q2, S. 10) |
| Kreisumlage | Vomhundertsätze der Umlagegrundlagen: Schlüsselzuweisungen des vergangenen Jahres und Steuerkraftzahlen; negative Grundlage führt zu einem Erstattungsanspruch der Gemeinde. Erhoben, soweit die sonstigen Erträge des Kreises nicht ausreichen; Sätze für jedes Jahr in der Haushaltssatzung. | § 19 Abs. 1–2 FAG [N] (Q2, S. 11); § 99 Abs. 3 Satz 1–2 KVG LSA [N] (Q5) |
| Abwägung und Mindestausstattung (neu) | Vor der Festsetzung ermittelt der Kreis den Finanzbedarf der Gemeinden und wägt ihn **gleichrangig** mit dem eigenen ab. Er stellt sicher, dass die finanzielle Mindestausstattung gewahrt ist. Das gilt als gewahrt, wenn in **neun Jahren** (das Festsetzungsjahr und die acht Jahre davor) (1) höchstens ein Viertel der Gemeinden „durch die Festsetzung der Umlagesätze“ weniger als drei ausgeglichene Salden aus laufender Verwaltungstätigkeit hat und (2) keine Gemeinde ausschließlich unausgeglichene Salden hat. Auswertung in Abschnitt 6a. | § 99 Abs. 3 Satz 3–6 KVG LSA i. d. F. G v. 17.12.2025 (GVBl. LSA S. 834) [N] (Q5) |
| Hebesätze Saalekreis 2027 | 45 v. H. SKZ Gewerbesteuer; 41 v. H. übrige Steuerkraftzahlen; 39 v. H. Schlüsselzuweisungen (unverändert seit 2011). | HH2027_T1 S. 9; HH2027_ANL3 S. 2 [F] (B01–B03) |
| Fester Rahmen | Finanzausgleichsmasse und Teilmassen sind feste Beträge (für 2024–2026 beziffert); Grundbetrag wird so gesetzt, dass die Masse aufgebraucht wird. Für 2027 ff. nicht beschlossen (Stand 03.12.2026: letzte Änderung 25.02.2025, B69). | § 2 Abs. 1 und 3, § 12 Abs. 1, § 13 Abs. 5 FAG [N]; HH2027_T1 S. 27 [F] |

Hinweis zur Praxis [F]: Der Kreis rechnet die FAU tatsächlich in die Umlagegrundlage „Schlüsselzuweisungen“ ein
(„Schlüsselzuweisungen abzüglich der Finanzausgleichsumlage“, HH2027_ANL3 S. 4; Grundlage 2026 = −3.643.109 EUR, B08).

## 4. Der reale Verlauf: Leunas Sondereffekt 2023 und sein Echo [F]

| Jahr der Wirkung | Was passierte (Belege) |
|---|---|
| 2023 | Sehr hohes Steueraufkommen in Leuna (HH2027_ANL3 S. 4). Saldo lfd. Verwaltungstätigkeit Leuna 176,3 Mio. EUR, Jahresergebnis 81,0 Mio. EUR (B33, B36). Leuna führt 15,7 Mio. EUR Gewerbesteuerumlage ab (B27). |
| 2025 (= 2023 + 2) | Umlagegrundlage SKZ Gewerbesteuer aller Gemeinden 270,3 Mio. EUR (B04). Daraus folgt eine **Kreisumlage von 177,1 Mio. EUR** (B17). Zugleich **Schlüsselzuweisung an den Kreis 0 EUR** (B18; 2024: 21,9 Mio. EUR, B19). Leuna zahlt Finanzkraftumlage 46,3 Mio. EUR (vorläufig, B32), Saldo lfd. Verwaltungstätigkeit −61,5 Mio. EUR, Jahresergebnis −72,4 Mio. EUR (B34, B37). |
| 2026 (= 2023 + 3) | Die FAU Leunas 2025 drückt die Umlagegrundlage „Schlüsselzuweisungen“ auf **−3,6 Mio. EUR** (−31,2 Mio. EUR ggü. Vorjahr); die Kreisumlage 2026 wird „allein aus dem Grund mit 12,2 Mio. EUR belastet“ (HH2027_ANL3 S. 4; B08). Kreisumlage 2026 gesamt 110,2 Mio. EUR (B13), Leuna 13,7 Mio. EUR (B15). |
| 2027 | Grundlage SZW wieder +19,2 Mio. EUR, SKZ Gewerbesteuer +9,5 Mio. EUR (weniger GewSt-Umlage 2025 abgezogen). Die Kreisumlage steigt dadurch auf 123,7 Mio. EUR (+13,5 Mio. EUR), **Leuna +16,9 Mio. EUR**, „obwohl sich die Gewerbesteuererträge von 2024 zu 2025 nicht erhöht haben“ (HH2027_ANL3 S. 3–4; HH2027_T1 S. 29). |
| Sicht Leuna (eigener Haushalt 2026/2027) | Gewerbesteuer Ergebnis 2024 71,6 Mio. EUR, Plan 2025 51,2 Mio., 2026 16,6 Mio. (inkl. rd. 7 Mio. Rückzahlung), 2027 20,25 Mio. EUR (B60–B63). Leuna begründet den Einbruch ab 2026 mit Gestaltungen der großen Steuerzahler (Haushaltsplan Leuna PDF-S. 42). Kreisumlage lt. Leuna: 2024 28,5 Mio., Plan 2025 84,1 Mio., 2027 30,95 Mio. EUR (B64–B66). Der Einbruch 2026 erreicht den Kreis nach der Regel t+2 erst **2028**. [F][M] |

**Nachrechnung (Prüfung der Datenbasis):** Mit den Hebesätzen B01–B03 und den Umlagegrundlagen B04–B12 ergibt sich die
Kreisumlage auf den Euro genau (Rundungsdifferenz 8–10 EUR aus der Rundung je Gemeinde):

| Jahr | berechnet | Dokument | DB Konto 418200 |
|---|---:|---:|---:|
| 2025 | 177.070.337 | 177.070.329 (Ergebnis) | 177.070.329 |
| 2026 | 110.155.337 | 110.155.329 (Festsetzung) | 109.887.400 (Ansatz HH 2026) |
| 2027 | 123.654.740 | 123.654.730 (Planung) | 123.654.700 |

**Zerlegung des Anstiegs von 2026 auf 2027 (+13.499.401 EUR)** nach Grundlagen (Satz × Veränderung der Grundlage):
Schlüsselzuweisungen +8,91 Mio. · Gewerbesteuer +4,26 Mio. · Einkommensteuer +2,15 Mio. · Umsatzsteuer +0,34 Mio. ·
Grundsteuer B −1,83 Mio. · Grundsteuer A −0,32 Mio. EUR. Rund 66 % des Zuwachses (8,91 von 13,50 Mio. EUR) stammen aus
der Umlagegrundlage Schlüsselzuweisungen. [F berechnet] Dass dieser Anteil auf das Abklingen der Leuna-FAU zurückgeht, ist
eine Zuordnung von T7: Die Verwaltung nennt die FAU Leunas als „hauptsächlich“ ursächlich (HH2027_ANL3 S. 4); eine Aufteilung
der Schlüsselzuweisungen je Gemeinde liegt nicht vor. [B]

## 4a. Langfristreihe 2019–2027: Leuna gegen die übrigen 19 Gemeinden [F]

**Kernaussage.** Die Kreisumlage der 19 Gemeinden ohne Leuna ist von 2019 bis 2026 in jedem Jahr außer 2024 gestiegen,
von 70,0 auf 96,5 Mio. EUR (+26,5 Mio. EUR, +38 %, B118–B131, B165). Alle 19 Gemeinden zahlen 2026 mehr als 2019 (B166).
Leunas Kreisumlage schwankt im selben Zeitraum zwischen 10,1 Mio. EUR (2023) und 85,9 Mio. EUR (2025). Leunas Anteil an
der Kreisumlage liegt zwischen 11 % und 49 %. Von 2019 bis 2026 bewegte sich die Kreisumlage insgesamt, außer 2025,
zwischen 92,9 und 110,2 Mio. EUR, weil die Leuna-Ausschläge den stetigen Zuwachs der übrigen Gemeinden überlagern.

| Jahr | Kreisumlage gesamt | davon Leuna | übrige 19 | Anteil Leuna | Grundlage SKZ GewSt | Grundlage SZW | Belege |
|---|---:|---:|---:|---:|---:|---:|---|
| 2019 | 99,66 | 29,66 | 70,00 | 30 % | 119,65 | 23,77 | B118, B125, B132–B133 |
| 2020 | 96,55 | 25,66 | 70,89 | 27 % | 109,09 | 22,59 | B119, B126, B135–B136 |
| 2021 | 94,06 | 21,54 | 72,52 | 23 % | 99,51 | 22,61 | B120, B127, B138–B139 |
| 2022 | 101,24 | 26,83 | 74,41 | 27 % | 113,93 | 22,53 | B121, B128, B141–B142 |
| 2023 | 92,87 | 10,11 | 82,76 | 11 % | 89,23 | 25,06 | B122, B129, B144–B145 |
| 2024 | 107,85 | 28,52 | 79,33 | 26 % | 127,19 | 23,14 | B123, B130, B147–B148 |
| 2025 | 177,07 | 85,91 | 91,16 | 49 % | 270,30 | 27,55 | B124, B131, B04, B07 |
| 2026 | 110,16 | 13,68 | 96,48 | 12 % | 146,41 | −3,64 | B13, B15, B05, B08 |
| 2027 (Planung) | 123,65 | 30,57 | 93,09 | 25 % | 155,87 | 19,20 | B14, B16, B06, B09 |

Mio. EUR; Festsetzungen, 2027 Planung. „Übrige 19“ und „Anteil“ sind gerechnet [R]. Die Werte je Gemeinde für alle neun
Jahre stehen mit Dokument und Seite in [`zeitreihe_kreisumlage_gemeinden.csv`](zeitreihe_kreisumlage_gemeinden.csv)
(Skript [`zeitreihe_kreisumlage.py`](zeitreihe_kreisumlage.py)). Ergebnis 2018 (Konto 418200): 92,30 Mio. EUR (B152).

**Prüfung der Datenbasis.** Für jedes Jahr ergibt die Summe der 20 Gemeinden die gedruckte Summe auf den Euro. Mit den
unveränderten Hebesätzen (39/41/45 v. H., seit 2011, B150) und den Umlagegrundlagen lässt sich jede Festsetzung
2019–2026 und die Planung 2027 auf 1 bis 12 EUR genau nachrechnen. Für die nur 2023 vorhandene „Zuweisung zum Ausgleich
weiterer Steuerausfälle“ (3,09 Mio. EUR, B151) nennt kein Dokument einen Satz; mit 41 v. H. stimmt die Rechnung auf
10 EUR, mit 45 v. H. läge sie 123.603 EUR daneben. [M]

**Treiber.** Die Gewerbesteuer-Grundlage aller Gemeinden schwankt zwischen 89,2 Mio. EUR (2023) und 270,3 Mio. EUR (2025).
Das folgt im Abstand von zwei Jahren dem Gewerbesteueraufkommen, vor allem dem Leunas (`raw/text/2023_plan.txt`
S. 72; FC-1). Der stetige
Zuwachs der übrigen Gemeinden kommt aus breiteren Grundlagen: Der Gemeindeanteil an der Einkommensteuer stieg von
55,3 Mio. EUR (2019) auf 72,7 Mio. EUR (2026, B170, B47). Bei 41 v. H. sind das allein 7,1 Mio. EUR mehr Kreisumlage im
Jahr, verteilt auf alle Gemeinden [R].

**Gegenbewegung.** In zwei Jahren sank die Kreisumlage der übrigen 19, jeweils um 3,4 Mio. EUR. 2024 fiel die nur 2023
gezahlte Ausgleichszuweisung für Steuerausfälle weg (−1,3 Mio. EUR Kreisumlage, B151), und die Grundlagen
Schlüsselzuweisungen (−0,8 Mio. EUR) und Umsatzsteueranteil (−0,5 Mio. EUR) waren niedriger. 2027 (Planung) sinken unter
anderem die Grundlagen Grundsteuer A und B zusammen um 5,3 Mio. EUR, das sind −2,2 Mio. EUR Kreisumlage (B43–B46). Die
Ursache des Grundsteuer-Rückgangs nennt Anl. 3 nicht. Die Wirkungen gelten für alle 20 Gemeinden; eine Aufteilung der
Grundlagen je Gemeinde enthalten die Dokumente nicht. [R]

**Auffälligkeit.** 2023 sank die Kreisumlage um 8,4 Mio. EUR, obwohl die übrigen 19 Gemeinden 8,4 Mio. EUR mehr
zahlten: Leuna allein zahlte 16,7 Mio. EUR weniger (B128, B129). 2025 ist der Ausschlag nicht nur Leuna: Auch die übrigen
19 zahlten 11,8 Mio. EUR mehr als 2024. Die Last verschiebt sich damit dauerhaft zu den übrigen Gemeinden: 2019 trugen
sie 70 % der Kreisumlage, 2026 88 % [R].

**Treffsicherheit der Finanzplanung (Konto 418200).** Die Planung für das jeweils nächste Jahr trifft die Festsetzung
fast genau, weil die Steuerkraftzahlen dann schon bekannt sind (2020–2026 Abweichung höchstens 0,3 %, z. B. Planung
2026 109,89 Mio. EUR gegen Festsetzung 110,16 Mio. EUR; B171–B177). Die Jahre der Finanzplanung (t+1 bis t+3) setzt der Kreis
dagegen als runde Pauschalwerte an. Sie lagen in beide Richtungen um 1 bis 16 Mio. EUR daneben:

| Haushalt (Beleg) | Planjahr | Finanzplanung | Festsetzung / Planung 2027 | Abweichung |
|---|---|---:|---:|---:|
| HH 2020 (B153–B155) | 2021 / 2022 / 2023 | 98,50 / 96,55 / 98,30 | 94,06 / 101,24 / 92,87 | −4,4 / +4,7 / −5,4 |
| HH 2021, Entwurf (B156–B158) | 2022 / 2023 / 2024 | 94,00 / 94,00 / 97,41 | 101,24 / 92,87 / 107,85 | +7,2 / −1,1 / +10,4 |
| HH 2025 (B159–B161) | 2026 / 2027 / 2028 | 100,85 / 115,00 / 115,00 | 110,16 / 123,65 / – | +9,3 / +8,7 / – |
| HH 2026 (B162–B164) | 2027 / 2028 / 2029 | 108,00 / 108,00 / 96,50 | 123,65 / – / – | +15,7 / – / – |
| HH 2027 (B76–B78) | 2028 / 2029 / 2030 | 116,00 / 116,00 / 125,00 | – | – |

Mio. EUR; Abweichung = Festsetzung minus Finanzplanung [R]. Die Finanzpläne der Haushalte 2022–2024 liegen nur als
Teilextrakte ohne Teilergebnisplan vor und fehlen daher.

## 4b. Kreisumlage je Einwohner 2019–2027 und Plausibilitätsprüfung [F][R]

**Kernaussage.** Je Einwohner zahlten die 19 Gemeinden ohne Leuna 2019 im Schnitt 410 EUR Kreisumlage und 2026
573 EUR (+40 %); 2027 sind 556 EUR geplant. Leuna zahlte je Einwohner das 1,7- bis 13,7-Fache des Medians der übrigen
19, im Jahr 2025 6.074 EUR je Einwohner. Unter den übrigen 19 liegen Schkopau und Kabelsketal fast durchgehend oben, die
kleinen Gemeinden der Verbandsgemeinde Weida-Land schwanken stark. Auffällig und ungeklärt ist Farnstädt: von 408 EUR
(2024) auf 1.187 EUR je Einwohner (Planung 2027).

| Jahr | Kreis je EW | übrige 19 je EW | Leuna je EW | Median der 19 | Leuna / Median | niedrigster / höchster Wert der 19 | Einwohner zum |
|---|---:|---:|---:|---:|---:|---|---|
| 2019 | 540 | 410 | 2.123 | 347 | 6,1 | Steigra 297 / Schkopau 695 | 31.12.2018 |
| 2020 | 523 | 415 | 1.837 | 371 | 4,9 | Petersberg 316 / Schkopau 589 | 31.12.2018 |
| 2021 | 510 | 425 | 1.542 | 376 | 4,1 | Steigra 296 / Schkopau 618 | 31.12.2018¹ |
| 2022 | 552 | 439 | 1.929 | 371 | 5,2 | Obhausen 314 / Kabelsketal 684 | 31.12.2020 |
| 2023 | 508 | 490 | 727 | 421 | 1,7 | Steigra 363 / Schkopau 821 | 31.12.2021 |
| 2024 | 586 | 467 | 2.036 | 384 | 5,3 | Schraplau 286 / Kabelsketal 742 | 31.12.2022 |
| 2025 | 962 | 537 | 6.074 | 444 | 13,7 | Barnstädt 374 / Schkopau 1.022 | 30.06.2023 |
| 2026 | 604 | 573 | 968 | 496 | 2,0 | Petersberg 386 / Farnstädt 929 | 31.12.2024 |
| 2027 (Planung) | 682 | 556 | 2.181 | 513 | 4,3 | Nemsdorf-Göhrendorf 354 / Farnstädt 1.187 | 31.12.2025 |

EUR je Einwohner [R]. Kreisumlage aus Abschnitt 4a; Einwohner je Gemeinde aus der Tabelle „Gemeinden /
Verbandsgemeinden“ im Vorbericht des jeweiligen Haushalts (S. 7, 2019 aus HH 2020). Je Haushalt ergibt die Summe der
20 Gemeinden die gedruckte Kreissumme genau (B178–B185). Alle 180 Werte mit Dokument und Seite:
[`kreisumlage_je_einwohner.csv`](kreisumlage_je_einwohner.csv) (Skript [`kreisumlage_je_einwohner.py`](kreisumlage_je_einwohner.py)).
Anlage 3 enthält keine einheitliche Einwohnertabelle je Gemeinde, nur Einzelangaben der Gemeinden mit verschiedenen
Stichtagen; deshalb der Vorbericht. ¹ Der Entwurf HH 2021 übernimmt den Stand 31.12.2018 aus dem HH 2020 unverändert.

**Prüfregel und Ergebnis.** Auffällig ist ein Wert, der mehr als doppelt so hoch ist wie der Median der übrigen 19 im
selben Jahr, oder der sich je Einwohner um mehr als 25 % zum Vorjahr ändert. Das trifft 40 Mal zu, bei 12 Gemeinden.
Die Fälle lassen sich in vier Gruppen ordnen:

| Gruppe | Fälle | Einstufung |
|---|---|---|
| Leuna | alle Jahre über dem doppelten Median außer 2023 und 2026; Änderungen −84 % bis +198 % | **begründet (Leuna-Effekt)**: Gewerbesteuer mit zwei Jahren Verzug (FC-1, Abschnitt 4a). Hinzu kommt eine höhere Abschöpfung: 2018–2025 zahlte Leuna 51,50 % seines Ist-Steueraufkommens als Kreisumlage, der Kreisdurchschnitt liegt bei 40,76 %. Die Verwaltung erklärt das mit einem Gewerbesteuer-Hebesatz unter dem FAG-Hebesatz bis 2021 (HH2027_ANL3 S. 4–5, B186–B187). [F] |
| Gewerbe- und Industriestandorte | Schkopau 2019, 2023, 2025 (2025: 1.022 EUR je EW, +3,3 Mio. EUR); Kabelsketal 2022, 2024; Braunsbedra 2020 | **plausibel**: Der Vorbericht nennt Schkopau, Kabelsketal und Braunsbedra als bedeutende Gewerbe- und Industriegebiete (HH2027_T1 S. 5, B188). Die Steuerkraft je Gemeinde steht in keinem Dokument; die Ursache im einzelnen Jahr ist daher nicht belegt. [B] |
| Kleine Gemeinden der VG Weida-Land (800–2.250 EW) | Steigra 2020–2023, Barnstädt 2023/2026, Nemsdorf-Göhrendorf 2023/2024/2026/2027, Schraplau 2024/2025, Obhausen 2026 | **plausibel wegen kleiner Basis**: Die Änderung je Jahr beträgt höchstens 0,34 Mio. EUR; ein einzelner Gewerbesteuerzahler verschiebt hier den Wert je Einwohner um ein Drittel. Ursache nicht belegt. [B] |
| Übrige Ausreißer | **Farnstädt** 2025 +33 %, 2026 +71 %, 2027 +28 % (Kreisumlage 0,60 Mio. EUR 2024 → 1,68 Mio. EUR 2027; 2027 mehr als der doppelte Median). **Teutschenthal** 2025 +40 % (+1,85 Mio. EUR). **Petersberg** 2025 +29 % und 2027 +33 % (+1,13 Mio. EUR) | **Frage**: Keine Unterlage erklärt den Anstieg. Bei Farnstädt passt er nicht zur niedrigsten Abschöpfungsquote aller Gemeinden 2018–2025 (31,99 %, HH2027_ANL3 S. 4, B189). Zur Klärung: Steuerkraftzahlen je Gemeinde 2023–2025 bei der Kämmerei erfragen (P-T7-05). [B] |

**Gegenprobe.** Die Kreisumlage 2018–2025 aus dieser Reihe (Ergebnis 2018 plus Festsetzungen 2019–2025) summiert sich
auf 861,61 Mio. EUR. Anl. 3 HH 2027 nennt für denselben Zeitraum 861,57 Mio. EUR „gezahlte Kreisumlage“
(HH2027_ANL3 S. 5, B190). Die Abweichung von 34.933 EUR (0,004 %) erklärt sich vermutlich aus Ist gegenüber Festsetzung. [R][B]

## 5. Rechenbeispiel: ±10 Mio. EUR Gewerbesteuer in Leuna im Jahr t

**Annahmen [M]:** (a) Leuna bleibt „abundant“ (Steuerkraftmesszahl > 110 % der Bedarfsmesszahl) – belegt dadurch, dass
Leuna 2018–2025 in jedem Jahr Finanzkraftumlage zahlte (Leuna-Schreiben, HH2027_ANL3_ANH3_1 S. 31); (b) der Kreis
erhält Schlüsselzuweisungen (wie 2026/2027, B20–B21), d. h. seine Umlagekraftmesszahl liegt unter der Bedarfsmesszahl;
(c) Sätze und Normen wie FAG-Fassung 2024–2026 (ein FAG 2027 ist zum 03.12.2026 nicht in Kraft, B69); (d) keine
Rückwirkung über den Grundbetrag (siehe unten); (e) Hebesatz Leuna 350 v. H. – amtlich für 2026 und 2027
(Haushaltssatzung Leuna § 5, B58–B59) und zugleich FAG-Normhebesatz.

Pro 10 Mio. EUR Istaufkommen ergibt sich bei 350 v. H. ein Grundbetrag von 2,857 Mio. EUR und daraus eine
Gewerbesteuerumlage von 1,0 Mio. EUR. Die Steuerkraftzahl beträgt dann 10,0 − 1,0 = **9,0 Mio. EUR**.

| Zeitpunkt | Wer | +10 Mio. EUR | Rechenweg |
|---|---|---:|---|
| t | Leuna: Gewerbesteuer | +10,00 | |
| t (Rest Feb. t+1) | Leuna: Gewerbesteuerumlage | −1,00 | 10 ÷ 3,5 × 0,35 |
| t | davon Bund / Land | +0,41 / +0,59 | 14,5 : 20,5 |
| t+2 | **Kreis: Kreisumlage** | **+4,05** | 45 % × 9,0 |
| t+2 | Leuna: Finanzausgleichsumlage | −2,25 | 25 % × 9,0; fließt in die Schlüsselmasse der Gemeinden LSA |
| t+2 | **Kreis: Schlüsselzuweisung** | **−2,43** (Var. A) / **−3,24** (Var. B) | −90 % × 40 % × (9,0 − 2,25) bzw. × 9,0 |
| t+3 | **Kreis: Kreisumlage** | **−0,88** | −39 % × 2,25 (FAU als negative SZW des Vorjahres) |
| | **Kreis netto (t+2 und t+3)** | **+0,74** (A) / **−0,07** (B) | |
| | Leuna netto | +3,58 | 10 − 1,0 − 4,05 − 2,25 + 0,88 |

Bei **−10 Mio. EUR** gelten alle Beträge mit umgekehrtem Vorzeichen (Kreisumlage t+2 −4,05; Schlüsselzuweisung +2,43 bzw.
+3,24; Kreisumlage t+3 +0,88), solange keine Schwelle überschritten wird (siehe unten).

**Hebesatz:** Die frühere Variante mit 470 v. H. (Presseangabe Q4) entfällt; Leunas Haushaltssatzung 2026/2027 setzt
350 v. H. fest (B58–B59). Allgemein gilt: Ein Hebesatz über 350 v. H. ließe mehr bei Leuna und weniger beim Kreis. [M]

**Variante A oder B?** § 15 FAG bemisst die Umlagekraftmesszahl an den „Schlüsselzuweisungen der kreisangehörigen
Gemeinden gemäß § 12“; § 12 Abs. 4 Satz 2 setzt die FAU als negative Schlüsselzuweisung fest. Daraus folgt Variante A
(FAU mindert die Umlagekraft). Ob das Statistische Landesamt so rechnet, ist **nicht belegt**: Die Berechnungsgrundlagen
stehen nur im geschützten Bereich des Kommunalen Infoportals des Landesamts, der Kommunen und Aufsicht vorbehalten ist
(B70). Die Kämmerei des Kreises kann sie dort abrufen. [M, offen P-T7-02]

**Was das Rechenbeispiel nicht enthält [M]:**
- *Grundbetrag-Effekt:* Die Schlüsselmasse der Landkreise ist fest; sinkt die Zuweisung an den Saalekreis, steigt rechnerisch
  der Grundbetrag für alle 11 Landkreise, und ein kleiner Teil fließt zurück. Größenordnung grob nach Einwohneranteil des
  Saalekreises an den Landkreisen – ohne Landesdaten nicht beziffert.
- *Rückfluss der FAU:* Die 2,25 Mio. EUR FAU erhöhen die Schlüsselzuweisungen aller kreisangehörigen Gemeinden im Land;
  der Anteil der Saalekreis-Gemeinden davon fließt ein Jahr später zu 39 % wieder in die Kreisumlage – ebenfalls klein.
- *Schwellen und Ecken* (bei großen Ausschlägen wesentlich):
  1. **Kreis-Schlüsselzuweisung kann nicht negativ werden.** Liegt die Umlagekraft über dem Bedarf, fällt Kanal „SZW“ weg –
     wie 2025 (B18: 0 EUR). Dann bekommt der Kreis bei einer weiteren Steuerspitze die volle Kreisumlage, verliert aber im
     Folgejahr den FAU-Nachhall (−39 % × FAU). Netto je 10 Mio.: +3,17 (350 v. H.).
  2. **FAU-Schwelle 110 %:** Fällt Leunas Steuerkraftmesszahl unter 110 % der Bedarfsmesszahl, entfällt die FAU; unter 100 %
     würde Leuna selbst Schlüsselzuweisungen erhalten (80 % der Lücke, § 12 Abs. 4 Nr. 2), die zu 39 % kreisumlagepflichtig sind.
  3. **Erstattungen > Einnahmen:** Erstattet Leuna in einem Jahr mehr Gewerbesteuer als es einnimmt, erhält es Gewerbesteuer-
     umlage zurück (§ 6 Abs. 6 GemFinRefG); eine negative Umlagegrundlage begründet einen Erstattungsanspruch gegen den Kreis
     (§ 19 Abs. 2 Satz 2 FAG). Leuna kündigt für 2026 Rückzahlungen von Vorauszahlungen 2024/2025 an (ANH3_1 S. 32).

## 6. Rückkopplungen – zusammengefasst

| Schleife | Richtung | Wirkung auf den Kreis | Verzögerung |
|---|---|---|---|
| Leunas Gewerbesteuer über die SKZ auf die Kreisumlage | gleichgerichtet | +45 % der SKZ | t+2 |
| SKZ über die Umlagekraftmesszahl auf die Schlüsselzuweisung des Kreises | gegengerichtet | −36 % (B) bzw. −27 % (A) der SKZ, nur solange SZW > 0 | t+2 |
| SKZ über die FAU Leunas und die Umlagegrundlage SZW auf die Kreisumlage | gegengerichtet | −9,75 % der SKZ | t+3 |
| FAU über die Schlüsselmasse der Gemeinden LSA und die SZW der Saalekreis-Gemeinden auf die Kreisumlage | gleichgerichtet, klein | nicht beziffert | t+3 |
| weniger Schlüsselzuweisung für den Kreis, höherer Grundbetrag der Landkreise | gleichgerichtet, klein | nicht beziffert | t+2 |
| Leuna: Kreisumlage + FAU + GewSt-Umlage auf Basis Vorjahre | Liquiditätsbelastung Leuna in schwachen Jahren | indirekt (Haushaltslage Leuna, Mindestausstattung nach § 99 Abs. 3 Satz 4–6 KVG LSA, Abschnitt 6a) | t+2 / t+3 |

**Bewertung [B]:** Für den Kreishaushalt ist Leunas Gewerbesteuer weniger eine Einnahmequelle als ein **Schwankungsrisiko
mit zwei Jahren Vorwarnzeit**. Der Vorteil: Die Kreisumlage für t+2 ist zum Planungszeitpunkt durch das Ist-Aufkommen t
schon weitgehend bestimmt (2027 auf Basis Kassenstatistik 2025, HH2027_T1 S. 28). Das Risiko: Spitzen erzeugen im
übernächsten Jahr hohe Kreisumlage und null Schlüsselzuweisung, im Jahr danach einen Nachhall nach unten. Die Verwaltung
selbst plant die Folgejahre nach der Finanzplanung Leunas (HH2027_T1 S. 93; Kreisumlage 2028/2029 je 116,0 Mio. EUR,
2030 125,0 Mio. EUR, Konto 418200, S. 765) und schreibt, dass Rückgänge in Leuna „durch Steuermehrerträge anderer kreisangehöriger
Gemeinden nicht kompensiert werden“ können (HH2027_ANL3 S. 19). Für Leuna wirkt der Mechanismus umgekehrt: hohe
Transferlasten in den Jahren, in denen die Steuer schon wieder gesunken ist (Leuna-Schreiben, ANH3_1 S. 32; Defizit Plan
2026 25,5 Mio. EUR, B40).

## 6a. Mindestausstattung nach § 99 Abs. 3 KVG LSA: Prüfung in der Abwägung und der Fall Leuna

**Was Anl. 3 tut [F]:** Die Abwägung gibt beide Kriterien der neuen Fassung sinngemäß wieder (HH2027_ANL3 S. 2) und stellt
fest: „Das Gebot der finanziellen Mindestausstattung wird gewahrt. Gemäß der Übersicht im Anhang 2 hat keine der
kreisangehörigen Gemeinden in dem Neunjahreszeitraum von 2019-2027 weniger als drei ausgeglichene Salden.“ (S. 15,
Abschnitt 3.2.1). Grundlage ist Anh. 2 (HH2027_ANL3_ANH2 S. 1): Salden aus laufender Verwaltungstätigkeit je Gemeinde,
Ist 2019–2025 und Plan 2026–2027. Das sind genau die neun Jahre nach § 99 Abs. 3 Satz 6 (Festsetzungsjahr 2027 und die acht
Jahre davor). Den Finanzbedarf der Gemeinden hat der Kreis über eine Abfrage vom 29.07.2026 erhoben (S. 2; Antworten in
Anh. 3) und in Abschnitt 3.2 dargestellt.

**Nachzählung T7 [F berechnet]:** Gezählt ist ein Saldo ≥ 0 als „ausgeglichen“ (Werte aus `gemeinde_wert`, Anh. 2).

| ausgeglichene Salden 2019–2027 | Gemeinden |
|---|---|
| 3 | Farnstädt, Teutschenthal |
| 4 | **Leuna**, Mücheln, Schraplau, Steigra |
| 5 | Barnstädt, Braunsbedra, Obhausen, Petersberg, Querfurt |
| 6 | Bad Lauchstädt, Landsberg, Salzatal, Schkopau, Wettin-Löbejün |
| 7–8 | Bad Dürrenberg, Merseburg, Nemsdorf-Göhrendorf (7), Kabelsketal (8) |

Keine Gemeinde liegt unter drei, keine hat ausschließlich unausgeglichene Salden. Die Aussage auf S. 15 ist mit Anh. 2
**nachvollziehbar**. Zwei Gemeinden (Farnstädt, Teutschenthal) liegen genau auf der Grenze. 17 von 20 Gemeinden planen für
2027 einen negativen Saldo; nur Bad Lauchstädt, Kabelsketal und Nemsdorf-Göhrendorf planen ≥ 0.

**Leuna [F]:** Ausgeglichen sind 2020 (12.578,9), 2022 (19.081,5), 2023 (176.308,1) und 2024 (25.331,4 TEUR). Unausgeglichen
sind 2019 (−8.502,1), 2021 (−9.778,9), 2025 (−61.510,4, Ist vorläufig), 2026 (−21.651,5, Plan) und 2027 (−37.847,9 TEUR,
Plan) (HH2027_ANL3_ANH2 S. 1). Das sind **4 von 9** Salden. Bleiben alle späteren Salden negativ, sind es im Fenster 2028
(2020–2028) weiter 4 und in den Fenstern 2029 und 2030 noch 3. Unter drei fiele Leuna erst im Fenster 2031 (2023–2031). Leuna selbst plant 2028 einen
ausgeglichenen Haushalt (Leuna-Schreiben, ANH3_1 S. 32), Saldo-Werte dafür liegen nicht vor. [F/M]

**Einstufung T7 (keine rechtliche Feststellung) [M]:**
- *Was „ausgeglichen“ heißt, regelt § 99 Abs. 3 nicht selbst.* T7 zählt Saldo ≥ 0. Nach § 98 Abs. 3 Satz 2 Nr. 2 KVG LSA
  gilt der Finanzhaushalt erst als ausgeglichen, wenn der Saldo die planmäßige Tilgung deckt. Diese Vorschrift tritt aber
  erst am 01.01.2028 in Kraft (Fußnote, R-Q14). Mit Tilgungsmaßstab könnten einzelne Gemeinden weniger ausgeglichene
  Salden haben. Tilgungsbeträge je Gemeinde und Jahr liegen in Anl. 3 nicht vor; Anh. 1 nennt nur „Erwirtschaftung Tilgung
  ja/nein“.
- *„durch die Festsetzung der Umlagesätze“:* Das Gesetz knüpft an Salden an, die durch die Umlage entstehen. Anl. 3 prüft
  die Salden insgesamt und weist keinen Ursachenanteil der Kreisumlage aus. Für Leuna ist der Zusammenhang nach Abschnitt 4
  und 5 eng: Die negativen Salden 2025–2027 fallen in die Jahre, in denen Kreisumlage und Finanzausgleichsumlage auf der
  Steuerkraft von 2023 bzw. 2024 beruhen (Leuna-Schreiben, ANH3_1 S. 32: Defizite durch „hohe[] Transferaufwendungen für
  Kreisumlage, Finanzkraftumlage und Gewerbesteuerumlage“). Die Rücklage von 160,0 Mio. EUR und der Finanzmittelbestand
  von 130,7 Mio. EUR (B38, B39) tragen das derzeit.
- *Planwerte 2026/2027:* Die Gemeinden haben ihre Planungen in der Regel mit den bisherigen Umlagesätzen aufgestellt. Für
  2027 zählt damit die Planung bei unveränderten Sätzen, die der Kreis auch vorschlägt (S. 21). Bei höheren Sätzen müssten
  die Plansalden 2027 neu berechnet werden.
- *Bewertung [B]:* Kriterium 1 ist rechnerisch mit Abstand erfüllt (0 von 20 Gemeinden unter drei; zulässig wären fünf).
  Der Puffer ist gleichwohl klein, weil fast alle Gemeinden ab 2026 negativ planen und mit jedem Jahr positive Ist-Jahre aus
  dem Fenster fallen.

## Faktencheck

Aussagen der Verwaltung, wörtlich gegen den Seitentext geprüft, neben den Zahlen aus Anl. 3 (Belege B…).

**FC-1** · HH2027_T1 S. 93 · **bestätigt**
- *Aussage der Verwaltung:* „Insbesondere hohe Steuerschwankungen bei den finanzstarken Kommunen, wie bei der Stadt Leuna,
  wirken sich zwei Jahre später auf die Erträge der Kreisumlage aus.“ (HH2027_T1 S. 93).
- *Zahlen:* Die Kreisumlage 2025 von 177,1 Mio. EUR beruht auf der Steuerkraftzahl Gewerbesteuer aus dem Istaufkommen 2023
  (270,3 Mio. EUR, B04, B17); Grundlage 2027 ist die Kassenstatistik 2025 (HH2027_T1 S. 28). Rechtsgrundlage § 14 Abs. 3 FAG.
- *Bewertung:* **bestätigt**. Plan, Anl. 3 und FAG stimmen überein.

**FC-2** · HH2027_ANL3 S. 4 · **bestätigt**
- *Aussage der Verwaltung:* „Dadurch sank die Umlagegrundlage/Schlüsselzuweisungen für die Berechnung der Kreisumlage 2026
  zum Vorjahr um 31,2 Mio. EUR auf minus 3,6 Mio. EUR, so dass die Kreisumlage 2026 nur allein aus dem Grund mit
  12,2 Mio. EUR belastet wurde.“ (HH2027_ANL3 S. 4).
- *Zahlen:* Die Grundlage sank von 27.553.426 EUR (2025, B07) auf −3.643.109 EUR (2026, B08), also um 31.196.535 EUR. Mit dem
  Hebesatz von 39 v. H. (B03) ergibt das 12.166.649 EUR weniger Kreisumlage [R].
- *Bewertung:* **bestätigt**.

**FC-3** · HH2027_ANL3 S. 4 · **bestätigt**
- *Aussage der Verwaltung:* „Die Mehrerträge stehen hauptsächlich im Zusammenhang mit der Finanzausgleichsumlage, die die
  Stadt Leuna aufgrund eines sehr hohen Steueraufkommens 2023 im HHJ 2025 an das Land zahlen musste.“ (HH2027_ANL3 S. 4).
- *Zahlen:* Die Kreisumlage steigt von 110.155.329 EUR (B13) auf 123.654.730 EUR (B14), also um 13.499.401 EUR. Davon
  stammen 8,91 Mio. EUR aus der wieder positiven Grundlage Schlüsselzuweisungen (+22.839.528 EUR × 39 v. H.), das sind
  rund 66 % [R] (Abschnitt 4).
- *Bewertung:* **bestätigt**. Rund zwei Drittel des Anstiegs gehen auf diese Grundlage zurück; welcher Anteil davon allein
  auf Leuna entfällt, lässt sich ohne Aufteilung je Gemeinde nicht belegen.

**FC-4** · HH2027_T1 S. 72, 561, 765 · **in der Größenordnung plausibel, Aufteilung nicht prüfbar**
- *Aussage der Verwaltung:* „Die Sonderbedarfs-Bundesergänzungszuweisungen und Landesmittel SGB II werden unter dem
  Produkt 61111 geplant und verbucht.“ (HH2027_T1 S. 561). Ansätze 2027: „SoBEZ Bund“ 464.500 EUR und „Umsetzung SGB II
  (Land)“ 3.919.200 EUR (S. 72; Konten 405300 und 405200, S. 765; B71–B72).
- *Norm:* Das Land leitet 84 % seines Betrags nach § 11 Abs. 3 FAG (Bund) und seine Wohngeld-Einsparung von 56,8 Mio. EUR
  jährlich an die kommunalen Träger weiter; die Verteilung regelt eine Verordnung (§ 4 Grundsicherungsgesetz LSA, R-Q25).
  Der Betrag für Sachsen-Anhalt nach § 11 Abs. 3 FinAusglG beträgt 6.732.000 EUR jährlich (Q9, B73).
- *Zahlen [R]:* 84 % von 6.732.000 EUR sind 5.654.880 EUR. Der Saalekreis plant davon 464.500 EUR, das sind 8,2 %. Von den
  56,8 Mio. EUR plant er 3.919.200 EUR, das sind 6,9 %. Zusammen sind es 4.383.700 EUR von 62,45 Mio. EUR (7,0 %). Ergebnis
  2025: 405300 902.876 EUR, 405200 3.981.443 EUR (B74–B75).
- *Bewertung:* **in der Größenordnung plausibel.** Beide Ansätze liegen bei 7 bis 8 % der Landesbeträge. Ob die Zuordnung
  „SoBEZ“ = 84-%-Anteil und „Umsetzung SGB II (Land)“ = Wohngeld-Einsparung stimmt und ob die Anteile richtig sind, lässt
  sich ohne die Verteilungsverordnung nach § 4 Abs. 2 nicht prüfen. Die Verordnung liegt im Projekt nicht vor. Ebenfalls
  offen: Warum lag das Ergebnis 2025 bei Konto 405300 mit 902.876 EUR fast doppelt so hoch wie der Ansatz 2027? [B]

**FC-5** · HH2027_T1 S. 93, 765 · **teilweise berücksichtigt**
- *Aussage der Verwaltung:* „Da die Höhe der Kreisumlage hauptsächlich durch die Entwicklung des Steueraufkommens der
  Stadt Leuna bestimmt wird, hat der Landkreis für die Planung der Folgejahre die mittelfristige Finanzplanung der Stadt
  Leuna zugrunde gelegt.“ (HH2027_T1 S. 93).
- *Zahlen (Mio. EUR):*

  | | 2027 | 2028 | 2029 | 2030 | Beleg |
  |---|---:|---:|---:|---:|---|
  | Kreisumlage gesamt, Plan Kreis (Konto 418200) | 123,65 | 116,00 | 116,00 | 125,00 | B14, B76–B78 |
  | Schlüsselzuweisung Kreis (Konto 411101) | 21,04 | 26,00 | 26,00 | 22,00 | B21, B79–B81 |
  | Kreisumlage Leuna lt. Kreis (Anl. 3 S. 3) | 30,57 | – | – | – | B16 |
  | Kreisumlage lt. Haushaltsplan Leuna | 30,95 | 5,15 | 12,34 | 15,72 | B66, B82–B84 |
  | Rest für die übrigen Gemeinden [R] | 93,09¹ | 110,85² | 103,66² | 109,28² | Differenz |

  ¹ 2027 mit dem Kreiswert für Leuna (Anl. 3 S. 3); Leuna selbst setzt 2027 385 TEUR mehr an (BEF-T7-06).
  ² 2028–2030 mit Leunas eigenen Ansätzen, da der Kreis keine Werte je Gemeinde nennt.

  Leunas Ansätze passen zum eigenen Gewerbesteuerplan: Ist 2026 16,6 Mio. EUR (B62) wirkt 2028 (t+2). Leunas Kreisumlage
  sinkt 2028 um 25,80 Mio. EUR, die Kreisumlage im Kreisplan nur um 7,65 Mio. EUR [R].
- *Bewertung:* **teilweise berücksichtigt.** Die Richtung stimmt: Die Kreisumlage sinkt 2028, und die Schlüsselzuweisung
  steigt um 4,96 Mio. EUR (wie das Wirkungsmodell erwarten lässt, Abschnitt 5). Die Höhe ist nicht nachvollziehbar. Mit
  Leunas eigenen Ansätzen müssten die übrigen Gemeinden 2028 rund 17,8 Mio. EUR (+19 %) mehr zahlen als 2027. Dafür nennt
  der Plan keinen Grund, und eine Aufteilung je Gemeinde für 2028 ff. fehlt. Möglich ist, dass der Kreis neuere
  Leuna-Daten nutzt, etwa ein höheres Gewerbesteuer-Ist 2025; belegt ist das nicht. Empfehlung: Die Verwaltung fragen,
  welche Leuna-Kreisumlage sie für 2028–2030 angesetzt hat. [B]

**FC-6** · HH2027_ANL3 S. 3, Haushaltspläne der Gemeinden · **2027 bestätigt, ab 2028 nicht gedeckt (Teilprüfung)**
- *Frage:* Passt die Kreisumlage, die der Kreis plant, zu dem, was die Gemeinden selbst in ihren Haushalten ansetzen?
  Gesucht wurde für alle 20 Gemeinden (Stand 03.12.2026). Für 8 ist ein Plan mit Kreisumlage öffentlich auffindbar.
  Diese 8 zahlen nach Anl. 3 zusammen 71 % der Kreisumlage 2027.
- *Zahlen (Mio. EUR, Kreis = Planung 2027 je Gemeinde, Anl. 3 S. 3; Gemeinde = eigener Ansatz Kreisumlage):*

  | Gemeinde | Kreis 2027 | Gemeinde 2027 | Δ 2027 | Gemeinde 2028 | Gemeinde 2029 | Gemeinde 2030 | Beleg |
  |---|---:|---:|---:|---:|---:|---:|---|
  | Leuna | 30,57 | 30,95 | +0,39 | 5,15 | 12,34 | 15,72 | B16, B66, B82–B84 |
  | Merseburg | 20,06 | 20,28 | +0,22 | 20,63 | 21,72 | 22,71 | B85, B88–B91 |
  | Landsberg³ | 9,94 | 12,20 | +2,26 | 12,20 | 12,20 | – | B87, B95–B97 |
  | Schkopau | 8,62 | 8,83 | +0,20 | 6,03 | 6,17 | – | B86, B92–B94 |
  | Bad Dürrenberg⁶ | 5,13 | 5,24 | +0,12 | 5,05 | 5,05 | – | B99–B102 |
  | Wettin-Löbejün | 5,04 | 5,00 | −0,04 | 5,00 | 5,00 | – | B103–B106 |
  | Querfurt⁷ | 4,39 | 4,10 | −0,29 | 4,00 | 4,00 | – | B107–B110 |
  | Braunsbedra⁸ | 4,24 | 4,27 | +0,03 | 4,40 | 4,47 | – | B111–B114 |
  | Summe der 8 [R] | 87,99 | 90,87 | +2,88 | 62,46 | 70,94 | – | |
  | nicht veröffentlicht⁴ (Teutschenthal, Salzatal, Petersberg, 6 Gemeinden der VG Weida-Land) | 21,05 | – | | | | | B115 |
  | veröffentlicht, aber nicht auswertbar⁹ (Kabelsketal, Mücheln) | 10,29 | – | | | | | B116 |
  | nicht gefunden (Bad Lauchstädt) | 4,33 | – | | | | | B117 |
  | Kreis gesamt (Konto 418200) | 123,65 | | | 116,00⁵ | 116,00⁵ | 125,00⁵ | B14, B76–B78 |

  ³ Landsberg hat keinen beschlossenen Haushalt 2026; Werte aus dem vorläufigen Haushaltsplan 2026 (Stand 08.06.2026),
  der pauschal 12,2 Mio. EUR fortschreibt. ⁴ Teutschenthal und Petersberg haben kein öffentliches Ratsinfo und keinen
  Plan auf der Website; Salzatal hat die Haushaltssatzung 2026 am 05.05.2026 beschlossen, im Ratsinfo liegt dazu kein
  Dokument; das Ratsinfo der VG Weida-Land (Barnstädt, Farnstädt, Nemsdorf-Göhrendorf, Obhausen, Schraplau, Steigra)
  enthält nur Beschlusstexte, keine Pläne. Diese Lücke klärt nur die Anfrage an die Kämmerei
  (`/mnt/project-files/t7/Anfrage_Kaemmerei_Kreisumlage_2028-2030.md`). ⁵ Kreisplan gesamt, ohne Aufteilung je
  Gemeinde. ⁶ Haushaltsplan 2026 im Stand 16.09.2025, der dem Stadtrat am 20.11.2025 zur Beschlussempfehlung vorlag
  (BV 78-8-2025). ⁷ 1. Nachtragshaushaltsplan 2026. ⁸ Nachtragshaushaltsplan 2026 zum Doppelhaushalt 2025/2026
  (Vorlage SR-729/2026 vom 24.04.2026). ⁹ Kabelsketal: für 2026 nur die Informationsvorlage IV/0173/2026; Mücheln:
  Beschlussvorlage BV/303/2026 „Haushalt 2027“. Beide Dokumente ließen sich am 03.12.2026 technisch nicht herunterladen.
  Spalte „Kreis 2027“ der Zeilen 10–12 = Anl. 3 S. 3, Summe der jeweiligen Gemeinden [R].
- *Bewertung:* **2027 bestätigt.** Die acht Gemeinden setzen 2027 zusammen 2,9 Mio. EUR (3 %) mehr an als der Kreis;
  ohne Landsberg sind es 0,6 Mio. EUR (1 %). **Ab 2028 nicht gedeckt.** Die acht Gemeinden planen 2028 zusammen
  28,4 Mio. EUR weniger als im eigenen Ansatz 2027 (25,5 Mio. weniger als der Kreisansatz 2027), vor allem Leuna
  (−25,8 Mio. EUR) und Schkopau (−2,8 Mio. EUR). Der Kreis plant insgesamt nur 7,65 Mio. EUR weniger. Damit verschärft
  der Gegencheck den Befund aus FC-5: Die übrigen 12 Gemeinden müssten 2028 rund 53,5 Mio. EUR statt 35,7 Mio. EUR
  zahlen (+50 %) [R]. Keine der acht geprüften Gemeinden plant einen solchen Anstieg. Ob der Kreis andere Grundlagen
  nutzt, kann nur die Kämmerei beantworten. Für 12 Gemeinden (29 % der Kreisumlage 2027) ist der Gegencheck öffentlich
  nicht möglich. [B]

**FC-7** · `raw/text/2023_plan.txt` S. 72, REG_2025_Beschluss_Anl3_Abwaegung_Kreisumlage S. 3 · **bestätigt; Finanzplanung systematisch pauschal**
- *Aussagen der Verwaltung:* (a) Hohe Steuerschwankungen bei Leuna wirken sich „zwei Jahre später“ auf die Kreisumlage
  aus; die Entwicklung sei „schwer einschätzbar“ (HH 2023, Vorbericht S. 72). (b) Bei einem Rückgang der Steuererträge
  Leunas auf ein normales Niveau zeichnen sich ab 2026 erhebliche Defizite im Kreishaushalt ab (Anl. 3 HH 2025 S. 3).
- *Zahlen:* Leunas Kreisumlage folgt dem eigenen Gewerbesteueraufkommen mit zwei Jahren Abstand: Tiefpunkt 2023
  (10,1 Mio. EUR) nach dem schwachen Steuerjahr 2021, Höchstwert 2025 (85,9 Mio. EUR) nach 2023, Rückgang 2026 auf
  13,7 Mio. EUR (Abschnitt 4a, B125–B131, B15). Die Kreisumlage fiel 2026 um 66,9 Mio. EUR gegenüber 2025 (B124, B13).
  Die Finanzplanung des Kreises für die Jahre t+1 bis t+3 lag 2021–2027 um 1 bis 16 Mio. EUR neben dem späteren Wert,
  in beide Richtungen (Tabelle in Abschnitt 4a).
- *Bewertung:* **(a) und (b) bestätigt.** Die Zweijahresregel ist in jedem Jahr der Reihe sichtbar. Die Finanzplanung
  setzt dagegen keine Leuna-Ausschläge an, sondern runde Werte zwischen 94 und 125 Mio. EUR. Das ist bei unsicherer
  Gewerbesteuer vertretbar, unterschätzt aber den Anstieg der übrigen 19 Gemeinden (+26,5 Mio. EUR seit 2019), der
  stetig verlief und deshalb planbar gewesen wäre. Für 2028 bedeutet das: Der Kreis plant 116 Mio. EUR (B76), die
  Gemeinden mit veröffentlichtem Plan setzen deutlich weniger an (FC-6). [B]

## 7. Lücken, offene Punkte, Befunde

| ID | Gegenstand | Stand |
|---|---|---|
| P-T7-01 | **Hebesatz Gewerbesteuer Leuna:** 350 v. H. für 2026 und 2027 (Haushaltssatzung Leuna § 5, B58–B59, Q6). Der Pressewert 470/520 v. H. (Q4) ist damit nicht bestätigt; das Rechenbeispiel rechnet nur noch mit 350 v. H. Offen bleibt der genaue Satz 2022–2025 (Anl. 3 S. 4: „bis 2021 unter“ 350 v. H.); für das Modell ohne Belang, solange er bei 350 liegt. Die Anhänge 1 zu Anl. 3 der Haushalte 2024–2026 („…Hebesaetze-KU“) enthalten keine Hebesätze, nur Jahresergebnis, Rücklage, Finanzmittel, Schulden und Anteil freiwilliger Leistungen je Gemeinde (geprüft 03.12.2026). Quelle wären Leunas Haushaltssatzungen 2022–2025 (Website Leuna, aus der Cloud nicht erreichbar): **wartet auf PC**. | weitgehend geklärt |
| P-T7-02 | Rechnet das StaLa die FAU in die Umlagekraftmesszahl ein (Variante A/B)? Die Berechnungsgrundlagen liegen nur im geschützten Bereich des StaLa-Infoportals (B70, Q8). Nächster Schritt: Kämmerei des Kreises (Festsetzungsbescheid FAG 2026, vorläufige Berechnung 2027). | offen, öffentlich nicht klärbar |
| P-T7-03 | **FAG 2027:** Zum 03.12.2026 ist kein FAG 2027 in Kraft; aktuellste Fassung mit letzter Änderung vom 25.02.2025, Beträge nur bis 2026 (B69, Q7). Die Kreisplanung 2027 beruht auf vorläufigen StaLa-Zahlen (B21). Sätze (§§ 12, 14, 15) können sich noch ändern. | geklärt (Stand 03.12.2026) |
| P-T7-04 | **Gewerbesteuer Leuna:** Ergebnis 2024 71.567.249 EUR; Plan 2025 51,2 Mio., 2026 16,6 Mio. (inkl. rd. 7 Mio. Rückzahlung), 2027 20,25 Mio. EUR (B60–B63, Q6). Ist 2023 und Ist 2025 sind darin nicht enthalten. Die Festsetzungen der Kreisumlage Leuna 2019–2026 (Abschnitt 4a) spiegeln das Aufkommen zwei Jahre zuvor nur über die Steuerkraftzahl, nicht als Ist. Quelle wären Leunas Jahresabschlüsse 2023/2025 oder der Haushaltsplan 2028 (Website Leuna): **wartet auf PC**. | teilweise geklärt |
| BEF-T7-06 | Kreisumlage Leuna 2027: Leuna plant 30.950.271 EUR (B66), der Kreis 30.565.047 EUR (B16), Δ 385.224 EUR. Vermutlich andere Planungsstände (Leunas Haushalt vom Dez. 2025). | Befund |
| BEF-T7-07 | Umlage an das Land 2024: Leunas Haushaltsplan nennt als Ergebnis 12.515.848 EUR (B67), das Leuna-Schreiben eine Finanzkraftumlage von 25.899.968 EUR (B31). Ursache (Periodenabgrenzung, Rückstellung, Lesefehler im Scan) offen. | Befund, an P |
| BEF-T7-01 | Saldo lfd. Verwaltungstätigkeit Leuna 2023: Anh. 2 nennt 176.308,1 TEUR, das Leuna-Schreiben 176.322.141,95 EUR (Δ 14,0 TEUR). | Befund |
| BEF-T7-02 | Anl. 3 S. 7: „34.725,9 Mio. EUR“ – gemeint TEUR (vgl. S. 6). Anl. 3 S. 9: „geplant waren 109,9 TEUR“ – gemeint Mio. EUR (Ansatz 2026 109.887.400 EUR, DB). | Befund (Druckfehler) |
| BEF-T7-03 | Anh. 1 (Dateiname „…Hebesaetze-KU“) hat 7 Seiten; S. 5–7 sind leer (nur Seitenzahl). Eine Hebesatz-/Kreisumlage-Tabelle je Gemeinde ist im Dokument nicht enthalten. | Befund |
| BEF-T7-04 | Anl. 3 S. 1 zitiert das FAG „vom 28.03.2024“, R-Q02 die Bekanntmachung vom 20.03.2024. | Befund (klein) |
| BEF-T7-05 | Anh. 2, Bad Lauchstädt Ist 2025: gedruckt „1.530.4“ (Punkt statt Komma). In der DB als 1.530,4 TEUR übernommen; Vorzeichen und Zählung in Abschnitt 6a hängen nicht davon ab. | Befund (Druckfehler) |
| P-T7-05 | **Kreisumlage-Anstieg Farnstädt (2025–2027), Teutschenthal (2025), Petersberg (2025, 2027)** ohne Erklärung in den Unterlagen (Abschnitt 4b). Steuerkraftzahlen je Gemeinde liegen nicht vor. Nächster Schritt: bei der Kämmerei erfragen (gemeinsam mit der Anfrage zu 2028–2030). | offen, Frage |
| BEF-T7-08 | Umlagegrundlage SKZ Grundsteuer B 2024: Anl. 3 HH 2025 S. 2 druckt „21765937“ (Summe 252.289.178 EUR, B167), Anl. 3 HH 2026 S. 3 nennt 21.248.440 EUR (Summe 251.771.681 EUR, B168). Nur mit dem zweiten Wert lässt sich die Festsetzung 2024 (107.851.246 EUR) nachrechnen (Δ 12 EUR); der erste ergäbe 212.174 EUR mehr. | Befund (Druck-/Übertragungsfehler) |
| BEF-T7-09 | Festsetzung Kreisumlage 2021: HH 2022 S. 29 nennt 94.055.469 EUR (B169), HH 2023 S. 25 94.055.482 EUR (B120). Die Nachrechnung aus den Grundlagen ergibt 94.055.481 EUR. Die Reihe nutzt den späteren Wert. | Befund (klein) |
| HINW-T7-01 | Werte aus dem Leuna-Schreiben (Anh. 3, Scan) wurden **visuell gelesen** (keine Textebene); vor Übernahme in Faktentabellen durch P gegenprüfen. Leuna-Kreisumlage nach eigener Buchung (2025: 85,9 Mio., vorl., ggf. inkl. Rückstellungen) ist nicht identisch mit der Festsetzung des Kreises. | Hinweis |

## 8. Quellen

- Q1 Gemeindefinanzreformgesetz (GemFinRefG), § 6, Stand zuletzt geändert durch Art. 1 G v. 26.04.2024 (BGBl. I Nr. 140);
  `gesetze-im-internet.de/gemfinrefg/xml.zip`, abgerufen 03.12.2026.
- Q2 FAG LSA i. d. F. d. Bek. v. 20.03.2024, = R-Q02 (`docs/06_RECHTSGRUNDLAGEN.md`, Thread R): `mf.sachsen-anhalt.de/api/media/FAG_2025-2026.pdf?collection=document`,
  Seitenangaben „Seite x von 15“, abgerufen 03.12.2026.
- Q3 BV 062/2026 mit Anlagen: dokument_id `HH2027_T1`, `HH2027_ANL3`, `HH2027_ANL3_ANH1`, `HH2027_ANL3_ANH2`, `HH2027_ANL3_ANH3_1`
  (Seite = PDF-Seite).
- Q5 KVG LSA, zuletzt geändert durch Art. 1 G v. 17.12.2025 (GVBl. LSA S. 834), § 99 Abs. 3 und § 98 Abs. 3 mit Fußnote, = R-Q14,
  Wortlaut in `docs/recht/WORTLAUT_AUSZUEGE.md` (Thread R, PR #58; nichtamtliche konsolidierte Fassung).
- Q6 Stadt Leuna: Haushaltssatzung 2026/2027 (`EXT_LEUNA_HHSATZUNG_2026_27`, S. 2, § 5),
  `leuna.de/de/datei/anzeigen/id/74202,42/satzung_2026_2027_unterzeichnet_.pdf`; Haushaltsplan 2026/2027
  (`EXT_LEUNA_HHPLAN_2026_27`, Seite = PDF-Seite; Vorbericht 3.1 S. 40–42, 4.3 S. 56),
  `leuna.de/de/datei/anzeigen/id/74201,42/haushaltsplan_2026_2027.pdf`; Übersicht `leuna.de/de/haushalt-und-steuern.html`;
  alle abgerufen 03.12.2026.
- Q7 FAG LSA, Dokument jlr-NNLST000041CB auf `landesrecht.sachsen-anhalt.de` (`EXT_LANDESRECHT_FAG`): „zum 03.12.2026
  aktuellste verfügbare Fassung“, letzte Änderung Art. 3 G v. 25.02.2025 (GVBl. LSA S. 374); abgerufen 03.12.2026.
- Q8 Statistisches Landesamt, Kommunales Infoportal (`EXT_STALA_INFOPORTAL`),
  `statistik.sachsen-anhalt.de/themen/kommunales/kommunales-infoportal` und `…/oeffentliche-dokumente`; abgerufen 03.12.2026.
- Q9 Finanzausgleichsgesetz (Bund, FinAusglG), § 11 Abs. 3, zuletzt geändert durch Art. 2 G v. 20.11.2026 (BGBl. I Nr. 354);
  `gesetze-im-internet.de/finausglg_2005/xml.zip`, abgerufen 03.12.2026.
- Q10 Stadt Merseburg: Haushaltssatzung mit Haushaltsplan 2026/2027 (Stadtrat 18.12.2025) (`EXT_MERSEBURG_HHPLAN_2026_27`,
  Seite = PDF-Seite; Vorbericht 2.7 Transferaufwendungen S. 46),
  `merseburg.de/de/datei/anzeigen/id/145010,1055/2026-2027_haushaltssatzung_mit_haushaltsplan_2025-12-18_sr.pdf`, abgerufen 03.12.2026.
- Q11 Gemeinde Schkopau: Haushaltsplan 2026 (Gemeinderat 07.07.2026, Vorlage II/059/2026) (`EXT_SCHKOPAU_HHPLAN_2026`,
  Seite = PDF-Seite; Teilergebnisplan Allgemeine Finanzwirtschaft, Konto 53720000, S. 487),
  `ratsinfo.gemeinde-schkopau.de/bi/getfile.php?id=54209&type=do`, abgerufen 03.12.2026.
- Q12 Stadt Landsberg: vorläufiger Haushaltsplan 2026, Informationsvorlage IV/253/2026 (Finanzausschuss 15.06.2026),
  Anlage Ergebnisplan Stand 08.06.2026 (`EXT_LANDSBERG_VORL_HH2026`, Seite 5 von 7, Konto 537200),
  `ratsinfo.kitu-genossenschaft.de/landsberg_bi/getfile.asp?id=29761&type=do`, abgerufen 03.12.2026.
- Q13 Stadt Bad Dürrenberg: Haushaltsplan 2026, Stand 16.09.2025, Anlage zu BV 78-8-2025 (Stadtrat 20.11.2025)
  (`EXT_BADDUERRENBERG_HHPLAN_2026`, Seite = PDF-Seite; Ergebnisplan, Konto 537200, S. 108),
  `stadt-bad-duerrenberg.mein-intra.net/data/file/councilservice/9/0/4/6/Haushaltsplan_Stand_16.09.2025_Anlage-Link.pdf`, abgerufen 03.12.2026.
- Q14 Stadt Wettin-Löbejün: Haushaltsplan 2026, Anlage zur 13. Sitzung des Stadtrates (`EXT_WETTINLOEBEJUEN_HHPLAN_2026`,
  Seite = PDF-Seite; Teilergebnisplan 611100, Konto 53720000, S. 154),
  `stadt-wettin-loebejuen.mein-intra.net/data/file/councilservice/1/0/9/9/9/3/Haushalt_2026_Stadt_W-L.pdf`, abgerufen 03.12.2026.
- Q15 Stadt Querfurt: Unterlagen 1. Nachtragshaushaltssatzung 2026 (`EXT_QUERFURT_NT2026`, Seite = PDF-Seite;
  Teilergebnisplan 611100, Konto 537210, S. 106),
  `querfurt.mein-intra.net/data/file/councilservice/6/2/2/0/40_A_Unterlagen_1._Nachtragshaushaltssatzung_2026.pdf`, abgerufen 03.12.2026.
- Q16 Stadt Braunsbedra: Nachtragshaushaltsplan 2026, Anlage 1 zu Vorlage SR-729/2026 (`EXT_BRAUNSBEDRA_NT2026`,
  Seite = PDF-Seite; Ergebnisplan, Konto 537200, S. 41–42), `ratsinfo-online.de/braunsbedra-bi/vo020.asp?VOLFDNR=1368`,
  abgerufen 03.12.2026.
- Q17 Ältere Haushalte des Kreises im Repo (`raw/pdf`, `raw/text`, Datenaufnahme Vorjahre E-007): HH 2020
  (`REG_2020_HH_Plan_Textfassung`, Teil I/II eigene Zählung), Entwurf HH 2021 (`REG_2021_Entwurf_HH_Plan_Textfassung`),
  Teilextrakte HH 2022 und HH 2023 (`raw/text/2022_plan.txt`, `raw/text/2023_plan.txt`, Vorbericht S. 1–80, noch ohne
  REG-Kennung), HH 2025 und HH 2026 Teil I (`REG_2025_Beschluss_HH_Plan_Teil_I`, `REG_2026_Beschluss_HH_Plan_Teil_I`,
  Seite = PDF-Seite), Anl. 3 Abwägung Kreisumlage 2024–2026 (`REG_2024_…`, `REG_2025_…`, `REG_2026_Beschluss_Anl3_Abwaegung_Kreisumlage`,
  Seite = PDF-Seite) und deren Anhänge 1.
- Q4 (nur Hinweis, keine Datenbasis; Hebesatzangabe durch Q6 nicht bestätigt) Börse Express, „Gewerbesteuer-Krise: Kommunen verlieren Millionen …“,
  `boerse-express.com/news/articles/gewerbesteuer-krise-kommunen-verlieren-millionen-koenigswinter-erhoeht-saetze-915942`
  (Hebesatz Leuna von 470 auf 520 v. H. ab 01/2027; Datum der Meldung unklar).
