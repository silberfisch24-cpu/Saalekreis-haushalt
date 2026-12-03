# V2 – Bundes-Sondervermögen Infrastruktur im Haushalt 2027

> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus `db/haushalt.sqlite` (SHA-256 3b12841cb4be…). HH 2027, Planstand **Vorlage**. Kein Abgleich mit Vorjahresplänen (E-007); das Vergleichsmodell liegt bereit (`out/vorjahresvergleich_modell.csv`).
>
> **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[These]** = These von Christian (Bewertung, keine Feststellung) · **[KI]** = Einschätzung der KI.

## Kernaussage

Der Landkreis erhält 56,7 Mio. EUR aus dem Infrastruktur-Sondervermögen des Bundes; im Investitionsprogramm 2026–2030 sind davon 32,9 Mio. EUR für 12 Maßnahmen eingeplant, 23,8 Mio. EUR sind noch frei [R] (S. 94, Anlage 3 S. 106–112). Der Plan belegt einen Teil von Christians These: Mindestens 3 Maßnahmen führen laut Plan schon vor 2026 Kosten, bei 2 davon decken die Bundesmittel auch vorher veranschlagte Kosten von zusammen 1.450,0 TEUR [R], und bei 5 Maßnahmen trägt das Sondervermögen die gesamten Kosten. Mit dem Nachtrag 2026, der die ersten Straßenbaumaßnahmen aus dem Sondervermögen brachte, sank die Kreditaufnahme 2026 um 9,6 Mio. EUR (S. 21–22, S. 110–112); einen ausdrücklichen Zusammenhang nennt der Vorbericht nicht. Dass dadurch Sozialausgaben finanziert werden, steht so in keinem Dokument; der Weg dahin läuft über die gemeinsame Kasse und ist nur mittelbar zu zeigen. Ob die Maßnahmen schon in früheren Plänen standen, lässt sich erst mit den Vorjahres-PDFs prüfen.

## 1 Was der Plan zum Sondervermögen sagt

- Der Landkreis erhält 56,7 Mio. EUR, die kreisangehörigen Gemeinden zusammen 71,2 Mio. EUR (`HH2027_ANL3` S. 20).
- „Von den Mitteln … in Höhe von 56,7 Mio. EUR sind bereits 32,8 Mio. EUR mittelfristig verplant.“ (S. 94)
- „Obwohl der Landkreis aus dem Infrastruktursondervermögen des Bundes 56,7 Mio. EUR zur Finanzierung wichtiger Investitionen erhält, wird die Neuverschuldung steigen.“ (`HH2027_ANL3` S. 14)
- Die Verwaltung nennt das Sondervermögen „eine finanzielle Entlastung der Kommunen“ (`HH2027_ANL3` S. 20).
- Im Haushalt laufen die Mittel als „Zuweisungen vom Land“ auf Konto 234600; eine Maßnahme nutzt den Landesarm nach § 3 Abs. 3 Infra-SVG (Konto 234100, S. 109).

| TEUR | 2026 | 2027 | 2028 | 2029 | 2030 | Summe |
|---|---:|---:|---:|---:|---:|---:|
| Sondervermögen Hochbau | 1.500,0 | 4.255,0 | 15.345,0 | 7.050,0 | 0,0 | 28.150,0 |
| Sondervermögen Tiefbau | 3.455,7 | 1.280,0 | 0,0 | 0,0 | 0,0 | 4.735,7 |
| **Sondervermögen gesamt** [R] | 4.955,7 | 5.535,0 | 15.345,0 | 7.050,0 | 0,0 | **32.885,7** |
| Investitionseinzahlungen gesamt (S. 121, Z. 19) | 17.507,2 | 19.519,2 | 26.507,8 | 14.349,8 | 6.797,2 | 84.681,2 |
| Investitionsauszahlungen gesamt (S. 121, Z. 22) | 22.239,8 | 33.432,9 | 43.281,5 | 31.136,9 | 7.445,4 | 137.536,5 |
| Eigener Finanzierungsbedarf (`HH2027_ANL3` S. 14) | 11.319,6 | 20.510,9 | 23.370,9 | 23.384,3 | 7.245,4 | 85.831,1 |

Die Summe aus Anlage 3 (32.885,7 TEUR) passt zu den „32,8 Mio. EUR“ auf S. 94 (Rundung). Der Landesarm für Landsberg (7,7 TEUR) ist nicht mitgezählt.

## 2 Die Maßnahmen

| Maßnahme | Laufzeit ab (laut Plan) | Gesamtkosten | Auszahlungen 2026–30 | Sondervermögen 2026–30 | SV minus Auszahlungen | Beleg |
|---|---|---:|---:|---:|---:|---|
| FTZ Blösien, Neubau Kfz-Halle | 2026 | 6.000,0 | 6.000,0 | 6.000,0 | 0,0 | S. 106, 31 |
| FTZ Blösien, Neubau Funktionsgebäude | 2027 | 7.450,0 | 7.450,0 | 7.450,0 | 0,0 | S. 106, 31 |
| SekS „A. Bebel“ Leuna, Ausbau Nebengebäude | 2025 | 8.000,0 | 7.500,0 | 8.000,0 | +500,0 | S. 107, 31 |
| SekS „Am Petersberg“ Wallwitz, 1-Feld-Sporthalle | 2026 | 5.500,0 | 5.128,0 | 5.500,0 | +372,0 | S. 107, 31 |
| Burg-Gymnasium Wettin, Kunsttrakt Brandschutz | vor 2026 | 1.200,0 | 250,0 | 1.200,0 | +950,0 | S. 107 |
| Mehrzweckhalle Landsberg, Hallenbeleuchtung (Landesarm) | 2027 | 15,4 | 15,4 | 7,7 | −7,7 | S. 109 |
| K 2064 Kütten | 2026 | – | 865,0 | 500,0 | −365,0 | S. 110 |
| K 2065 Möhstinsdorf | 2026 | – | 1.082,0 | 525,7 | −556,3 | S. 110 |
| K 2110 Domnitz | 2026 | – | 1.000,0 | 550,0 | −450,0 | S. 110 |
| K 2149 Etzdorf | 2026 | – | 800,0 | 470,0 | −330,0 | S. 111 |
| K 2150 Holleben | 2026 | – | 1.645,3 | 857,0 | −788,3 | S. 111 |
| K 2272 Knoten Gatterstädt | 2026 | – | 1.000,0 | 553,0 | −447,0 | S. 112 |
| K 2177 Brücke über die Luppe | 2023 | 1.426,8 | 1.280,0 | 1.280,0 | 0,0 | S. 112, 34 |

TEUR. Laufzeitbeginn (nicht rechtlicher Maßnahmebeginn, siehe Abschnitt 5) und Gesamtkosten aus dem Vorbericht (S. 31–34) bzw. der Maßnahmenbeschreibung in Anlage 3; Auszahlungen und Sondervermögen aus Anlage 3. Volle Liste: `out/sv_massnahmen.csv`.

## 3 Prüfung der These

**[These]** Vorhaben, die schon in Vorjahren geplant waren, laufen jetzt als „neue“ Investitionen über das Sondervermögen. Das ist faktisch eine Sanierung des Kreishaushalts: Eigenmittel werden frei, und mit Bundesschulden werden mehr Sozialausgaben zu Lasten eigener Investitionen finanziert.

Die These hat drei Teile. Der Plan 2027 allein erlaubt folgende Aussagen:

### 3.1 Vor 2026 laufende oder geplante Vorhaben im Sondervermögen – **im Plan belegt, teilweise**

Fakten:
- **SekS Leuna:** Laufzeit „gesamt 2025–2029“, Gesamtkosten 8.000,0 TEUR, beantragt aus dem Sondervermögen 8.000,0 TEUR (S. 31). In Anlage 3 fließen 2026 schon 150,0 TEUR Bundesmittel ohne Auszahlung, 2027 1.175,0 TEUR bei 825,0 TEUR Auszahlung (S. 107). Über 2026–2029 stehen 8.000,0 TEUR Bundesmittel 7.500,0 TEUR Auszahlungen gegenüber; da die Laufzeit 2025 beginnt, betreffen die 500,0 TEUR Differenz Ausgaben, die schon 2025 veranschlagt waren [R].
- **Burg-Gymnasium Wettin, Kunsttrakt:** Gesamtkosten 1.200,0 TEUR, Auszahlung ab 2026 nur noch 250,0 TEUR, Bundesmittel 2026 aber 1.200,0 TEUR, „Zuschuss“ −950,0 TEUR (S. 107). Das Objekt läuft unter „Burg-Gymnasium Wettin 2015 - 2026“. 950,0 TEUR der Kosten stehen nicht mehr im Programm ab 2026, waren also vorher veranschlagt (bezahlt oder als Ermächtigung übertragen), und werden nun aus dem Sondervermögen gedeckt [R].
- **Brücke über die Luppe (K 2177):** Laufzeit „gesamt 2023–2027“, 1.426,8 TEUR; 1.280,0 TEUR (90 %) kommen aus dem Sondervermögen (S. 34). Die übrigen 146,8 TEUR fielen vor 2026 an und blieben beim Landkreis [R].
- **Vollfinanzierung:** Bei 5 Maßnahmen (FTZ Blösien, Neubau Kfz-Halle; FTZ Blösien, Neubau Funktionsgebäude; SekS „A. Bebel“ Leuna, Ausbau Nebengebäude; SekS „Am Petersberg“ Wallwitz, 1-Feld-Sporthalle; Burg-Gymnasium Wettin, Kunsttrakt Brandschutz) entsprechen die eingeplanten Bundesmittel den gesamten Kosten (S. 31, S. 106–107). Ein Eigenanteil des Landkreises ist dort nicht vorgesehen.

Gegenbefund:
- Die sechs Straßenmaßnahmen von 2026 (K 2064, K 2065, K 2110, K 2149, K 2150, K 2272) kamen laut Vorbericht mit dem Nachtrag 2026 als „bisher nicht veranschlagte Auszahlungen … im Bereich Straßenbau“ hinzu (S. 21), fünf davon mit Kreistagsbeschluss 917/26 (S. 110–112). Sie sind zu 54 % aus dem Sondervermögen finanziert (3.455,7 von 6.392,3 TEUR) [R], der Rest aus eigenen Mitteln. Gegenüber dem Haushalt 2026 waren sie also neu.
- FTZ-Funktionsgebäude (ab 2027) und Hallenbeleuchtung Landsberg (2027) beginnen laut Plan erst mit dem Sondervermögen; SekS Wallwitz läuft laut Plan 2026–2029 (S. 31).

Auffälligkeit:
- **SekS Wallwitz, Sporthalle:** Laufzeit „gesamt 2026–2029“, Gesamtkosten 5.500,0 TEUR, alles aus dem Sondervermögen beantragt (S. 31). Anlage 3 zeigt 2026–2030 nur 5.128,0 TEUR Auszahlungen, 2029 0,0 TEUR, aber 5.500,0 TEUR Bundesmittel (S. 107). 372,0 TEUR Bundesmittel stehen keiner Auszahlung im Programm gegenüber [R]. Vor 2026 kann der Betrag nach der Laufzeit nicht veranschlagt sein; die Ursache ist offen (Frage an die Verwaltung).

Offen: Ob die Maßnahmen in früheren Haushalten oder Finanzplanungen mit Eigenmitteln oder Krediten vorgesehen waren, zeigt nur der Abgleich mit den Plänen 2024–2026. Das Modell dafür steht bereit (Abschnitt 6).

### 3.2 Entlastung des Kreishaushalts – **im Finanzhaushalt belegt**

Fakten:
- Mit dem Nachtrag 2026 wurden die Bauinvestitionen (Budget 99-4) um 10.905,3 TEUR entlastet, die Kreditaufnahme um 9.622,0 TEUR und die Verpflichtungsermächtigungen um 9.125,3 TEUR gesenkt (S. 22), obwohl gleichzeitig neue Straßenbaumaßnahmen dazukamen (S. 21). 2026 ist nach dem Nachtrag kein Kommunalkredit mehr eingeplant (`HH2027_ANL3` S. 14).
- Ein Teil der Bundesmittel deckt Ausgaben, die vor 2026 mit eigenen Mitteln veranschlagt waren (Leuna, Wettin, zusammen 1.450,0 TEUR [R]). Dieses Geld fließt in die Kasse zurück bzw. bleibt dort.
- Trotzdem bleibt ein eigener Finanzierungsbedarf von 20,5 Mio. EUR 2027 und 23,4 Mio. EUR 2028 und 2029, der überwiegend über Kredite gedeckt wird (`HH2027_ANL3` S. 14). Die Kreditschulden steigen bis 2030 um 27,2 Mio. EUR (S. 94, V1).

[KI] Das Sondervermögen entlastet den Kreis vor allem bei den Krediten und der Kasse. Den Fehlbetrag im Ergebnishaushalt (35,0 Mio. EUR 2027) deckt es nicht: Investitionszuweisungen gehen in Sonderposten und werden über die Nutzungsdauer aufgelöst, sie verbessern das Jahresergebnis nur in Höhe der Abschreibung der geförderten Anlagen.

### 3.3 Mehr Sozialausgaben zu Lasten eigener Investitionen – **nicht direkt belegt, mittelbar plausibel**

Fakten:
- Kein Dokument der BV 062/2026 verknüpft das Sondervermögen mit Sozialausgaben (Volltextsuche).
- Die Investitionsauszahlungen fallen nach dem Höhepunkt 2028 (43,3 Mio. EUR) auf 7,4 Mio. EUR im Jahr 2030 (S. 121). Für 2030 ist kein Sondervermögen eingeplant; 23,8 Mio. EUR sind noch nicht verplant [R]. Der Durchschnitt 2025–2030 sinkt laut Vorbericht von 33.464,3 auf 24.884,7 TEUR (S. 93).
- Die Verwaltung schreibt selbst, dass „teils wichtige Investitionen verschoben werden“ müssen (`HH2027_ANL3` S. 20).
- Transferaufwendungen steigen von 198,1 Mio. EUR (2026) auf 216,5 Mio. EUR (2030) (S. 120).
- Die Rücklagenübersicht erklärt auch die Sonderrücklage für Investitionen als „zum Haushaltsausgleich zur Verfügung“ stehend (S. 769, V1 Abschnitt 4).

[KI] Rechtlich dürfen Investitionskredite und Investitionszuweisungen nicht für laufende Ausgaben eingesetzt werden (§ 108 Abs. 1 KVG LSA, `docs/06` Abschnitt 5.4, hier Abschnitt 5); auch die Sonderrücklage steht nach `docs/06` Abschnitt 5.3 nicht für den Haushaltsausgleich zur Verfügung. Der Kreis hat aber nur eine Kasse: Jeder Euro Bundesmittel, der eigene Mittel oder Kredite ersetzt, lässt den Finanzmittelbestand später ins Minus laufen und verschiebt den Zeitpunkt der Kassenkredite, aus denen dann auch die laufenden Fehlbeträge bezahlt werden. In diesem Sinn ist die These plausibel. Dass gezielt eigene Investitionen zugunsten von Sozialausgaben gestrichen werden, lässt sich aus dem Plan 2027 nicht belegen. Der Rückgang der Investitionen ab 2029 ist dokumentiert, die Ursache nennt der Plan mit der Finanzlage allgemein.

### 3.4 Ergebnis

| Teil der These | Stand | Belege |
|---|---|---|
| Früher geplante Vorhaben laufen über das Sondervermögen | teilweise belegt (Leuna, Wettin, Luppe); Straßenbau 2026 war neu; Wallwitz: 372,0 TEUR ungeklärt | S. 21, 31, 34, 107 |
| Eigenmittel werden frei, Haushalt wird entlastet | belegt für Kredite und Kasse; nicht für den Ergebnishaushalt | S. 22, 107, `HH2027_ANL3` S. 14 |
| Mehr Sozialausgaben zu Lasten eigener Investitionen über Bundesschulden | nicht direkt belegt; über die gemeinsame Kasse mittelbar plausibel | S. 120–122, 769, `HH2027_ANL3` S. 20 |
| Vorjahresplanung der Maßnahmen | offen bis zur Freigabe der Vorjahres-PDFs (E-007) | – |

## 4 Faktencheck

| Aussage der Verwaltung | Zahlen im Plan | Bewertung |
|---|---|---|
| Sondervermögen ist „eine finanzielle Entlastung der Kommunen“ (`HH2027_ANL3` S. 20) | Kreditaufnahme 2026 um 9,6 Mio. EUR gesenkt (S. 22); 32,9 Mio. EUR bis 2029 eingeplant [R]. | Stimmt für Kredite und Kasse; der Fehlbetrag im Ergebnishaushalt bleibt. |
| „32,8 Mio. EUR mittelfristig verplant“ (S. 94) | Anlage 3: 32.885,7 TEUR [R]. | Stimmt (Rundung). |
| „wird die Neuverschuldung steigen“ trotz Sondervermögen (`HH2027_ANL3` S. 14) | Neuverschuldung 27,2 Mio. EUR bis 2030 (S. 94). | Stimmt. |
| Hochbau 2027: „davon 4.255,0 TEUR aus dem Sondervermögen“ (S. 31) | Anlage 3: 4.255,0 TEUR [R]. | Stimmt. |
| Maßnahmen werden als Investitionen 2027 dargestellt (S. 31–34) | Leuna „gesamt 2025–2029“, Luppe „gesamt 2023–2027“, Wettin-Erstattung 950,0 TEUR für Ausgaben vor 2026. | Darstellung als neue Vorhaben trifft auf diese Maßnahmen nicht zu; der Vorbericht nennt die frühere Laufzeit aber offen. |

## 5 Rechtliche Einordnung

Einordnung durch Thread R (03.12.2026), Fundstellen und Wortlaut in `docs/06_RECHTSGRUNDLAGEN.md` Abschnitt 5.3 (Rücklagen) und 5.4 (Sondervermögen), Wortlaut in `docs/recht/WORTLAUT_AUSZUEGE.md`:

- **Stichtag:** Förderfähig sind Maßnahmen, „sofern sie nicht vor dem 1. Januar 2025 begonnen wurden“ (§ 4 Abs. 1 LuKIFG). Früher begonnene Vorhaben nur als selbständiger Abschnitt. Für Maßnahmen mit Beginn vor dem 01.01.2026 verlangt § 9 Abs. 1 Satz 2 Infra-SVG eine nachgeholte Anzeige.
- **Zusätzlichkeit:** Für Kommunen gibt es keine Zusätzlichkeitsklausel und kein Verbot, bereits geplante Vorhaben umzufinanzieren. Art. 143h Abs. 1 Satz 2 GG misst Zusätzlichkeit nur am Bundeshaushalt.
- **Förderquote:** Das Pauschalbudget (Saalekreis laut Anlage zum Infra-SVG 56.752.675 EUR, im Plan 56,7 Mio. EUR) wird ohne Eigenanteil erstattet, also bis 100 % (§ 7 Abs. 4 Infra-SVG); beim Landesarm ist Vollfinanzierung zulässig (§ 6).
- **Erstattung bereits bezahlter Ausgaben:** nach § 11 Abs. 1 Infra-SVG („bereits fällig“) wahrscheinlich, aber nicht sicher; die Verwaltungsvereinbarung ist nicht geprüft.
- **Kredite:** nur für Investitionen, Investitionsförderung und Umschuldung (§ 108 Abs. 1 KVG LSA) und nachrangig, wenn eine andere Finanzierung möglich ist (§ 99 Abs. 5). Sondervermögen senkt den Kreditbedarf, finanziert aber nichts Konsumtives; der Ergebnishaushalt wird nur mittelbar entlastet (frei bleibende Eigenmittel, Zinsen).

**Laufzeit laut Plan ist nicht Maßnahmebeginn.** Die Laufzeiten in diesem Bericht („gesamt 2023–2027“ usw., S. 31–34) geben an, ab wann der Plan Kosten führt. Maßgeblich nach § 4 Abs. 1 LuKIFG ist der rechtliche Maßnahmebeginn (in der Regel Vergabe oder Baubeginn); den nennt der Plan für kein Vorhaben. Eine Laufzeit ab 2023 ist deshalb ein Hinweis auf einen Beginn vor dem Stichtag 01.01.2025, kein Beleg.

Folgen für diesen Bericht:

- Die Umfinanzierung früher geplanter Vorhaben (Abschnitt 3.1) ist **rechtlich zulässig**. „Sanierung des Kreishaushalts“ bleibt eine Bewertung, kein Rechtsverstoß.
- **Brücke über die Luppe:** Laufzeit laut Plan „gesamt 2023–2027“ (S. 34), also Kosten vor 2025. Liegt auch der rechtliche Maßnahmebeginn vor dem 01.01.2025, ist sie nur als selbständiger Abschnitt förderfähig; den Maßnahmebeginn nennt der Plan nicht (Frage an die Verwaltung).
- **Leuna (Laufzeit laut Plan ab 2025) und Wettin (Kosten vor 2026):** zulässig, sofern der rechtliche Maßnahmebeginn am oder nach dem 01.01.2025 liegt; bei Beginn vor 2026 ist die Anzeige nachzuholen (§ 9 Abs. 1 Satz 2 Infra-SVG). Den Beginn nennt der Plan auch hier nicht.

## 6 Vorjahresvergleich (Modell, noch ohne Daten)

Nach Freigabe der Vorjahres-PDFs (E-007) wird für jede Maßnahme aus Abschnitt 2 geprüft:

1. Stand die Maßnahme im Investitionsprogramm 2024, 2025 oder 2026 (Ursprungsplan und Nachtrag)?
2. Mit welchen Auszahlungen und welcher Finanzierung (Eigenmittel, Kredit, Sonderrücklage, andere Fördermittel)?
3. Welche eigenen Mittel ersetzt das Sondervermögen also gegenüber dem Vorjahresplan [R]?
4. Welche Maßnahmen sind gegenüber den Vorjahresplänen weggefallen oder nach hinten geschoben?

Die Tabelle `out/vorjahresvergleich_modell.csv` enthält dafür je Maßnahme und Vorjahr eine leere Zeile mit Belegfeldern (Dokument, Seite).

