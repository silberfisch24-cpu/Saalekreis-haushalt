# V2 – Bundes-Sondervermögen Infrastruktur im Haushalt 2027

> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus `db/haushalt.sqlite` (SHA-256 b42599e7b306…). HH 2027, Planstand **Vorlage**. Vorjahresabgleich mit den Plänen 2024–2026 und dem 1. Nachtrag 2026 (Abschnitt 3.1 und 6, `out/vorjahresvergleich_modell.csv`).
>
> **Belege:** „S.“ = PDF-Seite in `HH2027_T1`; `HH2024_KF` = Haushalt 2024 Kurzfassung (BV 575/2023/1), `HH2025_T1` = Haushalt 2025 Teil I (BV 724/2024/1), `HH2026_T1` = Haushalt 2026 Teil I (BV 871/2025), `HH2026_NT1` = 1. Nachtrag 2026 (BV 973/2026), jeweils PDF-Seite.
>
> **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[These]** = These von Christian (Bewertung, keine Feststellung) · **[KI]** = Einschätzung der KI.

## Kernaussage

Der Landkreis erhält 56,7 Mio. EUR aus dem Infrastruktur-Sondervermögen des Bundes; im Investitionsprogramm 2026–2030 sind davon 32,9 Mio. EUR eingeplant, 23,9 Mio. EUR sind noch frei [R] (S. 94, Anlage 3 S. 106–112). Insgesamt erhalten 13 Maßnahmen Mittel aus dem Sondervermögen: 12 aus dem Bundesanteil des Kreises, eine (Hallenbeleuchtung Landsberg, 7,7 TEUR) aus dem Landesarm (S. 109). Der Abgleich mit den Haushalten 2024 bis 2026 bestätigt den ersten Teil von Christians These weitgehend: 12 der 13 Maßnahmen standen schon in früheren Plänen. 7 davon waren im Haushalt 2026 für 2025 bis 2029 als Investitionen ohne Bundesmittel mit zusammen 23.783,0 TEUR veranschlagt, also aus eigenen Mitteln oder Krediten [R]; jetzt trägt das Sondervermögen dort 29.983,0 TEUR. Die Straßenmaßnahmen standen vorher überwiegend als kleinere Erhaltungsansätze im Ergebnishaushalt. Bei Leuna, Wallwitz und Wettin decken die Bundesmittel zusätzlich Haushaltsreste und Zahlungen aus 2025 von zusammen 1.822,0 TEUR [R]. Mit dem Nachtrag 2026, der das Sondervermögen einführte, sank die Kreditaufnahme 2026 um 9,6 Mio. EUR (S. 22). Dass dadurch Sozialausgaben finanziert werden, steht in keinem Dokument; der Weg dahin läuft über die gemeinsame Kasse und ist nur mittelbar zu zeigen.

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

Die These hat drei Teile. Grundlage sind der Plan 2027 und die Pläne 2024 bis 2026 einschließlich des 1. Nachtrags 2026:

### 3.1 Früher geplante Vorhaben im Sondervermögen – **belegt für 12 von 13 Maßnahmen**

Wo die Maßnahmen in den Plänen standen (TEUR, Summe der Planjahre im jeweiligen Plan; I = Investition ohne Bundesmittel, E = Erhaltungsaufwand im Ergebnishaushalt):

| Maßnahme | Plan 2024 (2023–27) | Plan 2025 (2024–28) | Plan 2026 (2025–29) | Nachtrag 2026: Reste 2025 | Sondervermögen 2026–30 (HH 2027) |
|---|---:|---:|---:|---:|---:|
| FTZ Blösien, Neubau Kfz-Halle | 1.600,0 I | 2.050,0 I | 2.050,0 I | – | 6.000,0 |
| FTZ Blösien, Neubau Funktionsgebäude | – | 4.850,0 I | 7.450,0 I | – | 7.450,0 |
| SekS „A. Bebel“ Leuna, Ausbau Nebengebäude | 0,0 I | 8.000,0 I | 8.000,0 I | 500,0 | 8.000,0 |
| SekS „Am Petersberg“ Wallwitz, 1-Feld-Sporthalle | 2.200,0 I | 4.200,0 I | 3.800,0 I | 372,0 | 5.500,0 |
| Burg-Gymnasium Wettin, Kunsttrakt Brandschutz | 1.200,0 I | 1.200,0 I | 650,0 I | 950,0 | 1.200,0 |
| Mehrzweckhalle Landsberg, Hallenbeleuchtung (Landesarm) | 110,0 I | 342,0 I | 262,0 I | 325,9 | 7,7 |
| K 2064 Kütten | – | 150,0 E | 150,0 E | 150,0 | 500,0 |
| K 2065 Möhstinsdorf | – | – | – | 30,1 | 525,7 |
| K 2110 Domnitz | – | – | 167,0 E | 71,3 | 550,0 |
| K 2149 Etzdorf | 240,0 E | 920,0 E | 920,0 E | 756,3 | 470,0 |
| K 2150 Holleben | – | – | 550,0 E | 112,9 | 857,0 |
| K 2272 Knoten Gatterstädt | – | 380,0 E | 553,0 I + 380,0 E | – | 553,0 |
| K 2177 Brücke über die Luppe | 962,0 I | 1.310,0 I | 1.280,0 I | 122,4 | 1.280,0 |

Belege: `out/vorjahresvergleich_modell.csv` (Dokument und Seite je Zeile). Reste 2025 = Haushaltsrest (HHR VJ) plus Rechnungsergebnis Vorjahr bzw. Rückstellung 2025 laut Nachtrag (`HH2026_NT1` S. 35–45).

Fakten:
- **12 von 13 Maßnahmen** standen schon in einem der Pläne 2024 bis 2026. Nur K 2065 Möhstinsdorf taucht in keinem davon auf; der Nachtrag 2026 nennt aber auch dort Reste aus 2025 (Rückstellung 9,7 TEUR, Haushaltsrest 20,4 TEUR, `HH2026_NT1` S. 35, 43).
- **Gleiche Kosten, neue Finanzierung:** Das FTZ-Funktionsgebäude stand im Plan 2025 mit 2.250,0 TEUR Planung 2027 und „2028/29 - Neubau Funktionsgebäude - 5.200,0 T€“, zusammen 7.450,0 TEUR, im Plan 2026 mit 7.450,0 TEUR für 2027 bis 2029 (`HH2025_T1` S. 108, `HH2026_T1` S. 114), Leuna mit 8.000,0 TEUR (500,0 + 5.000,0 + 2.500,0; `HH2025_T1` S. 108, `HH2026_T1` S. 115) und der Kunsttrakt Wettin seit dem Plan 2024 mit 1.200,0 TEUR (`HH2024_KF` S. 102). Fördermittel waren dort nicht veranschlagt; für Leuna stand nur der Hinweis „Finanzierung im Rahmen eines Förderprogramms geplant“. Heute zahlt das Sondervermögen jeweils genau diese Summe (Abschnitt 2).
- **Teurer geworden:** Die Kfz-Halle im FTZ (3. Bauabschnitt) stand 2024 mit 1.600,0 TEUR im Plan (`HH2024_KF` S. 102), 2025 und 2026 mit 2.050,0 TEUR, seit dem Nachtrag mit 6.000,0 TEUR (`HH2026_NT1` S. 38). Die Sporthalle Wallwitz stieg von 2.200,0 TEUR (Plan 2024, Auszahlungen ab 2024) über 4.200,0 TEUR (Plan 2025) auf 5.500,0 TEUR (`HH2026_NT1` S. 39).
- **Verschoben:** Die Luppe-Brücke war für 2025 veranschlagt (Plan 2024: 865,0 TEUR mit Verpflichtungsermächtigung, Pläne 2025 und 2026: 1.280,0 TEUR) und steht jetzt mit denselben 1.280,0 TEUR für 2027 im Plan, voll aus dem Sondervermögen (`HH2026_NT1` S. 45). Leuna wanderte von 2025/2026 nach 2027 bis 2029.
- **Reste aus 2025 werden mitfinanziert:** Die Spalte „SV minus Auszahlungen“ aus Abschnitt 2 erklärt sich vollständig aus dem Nachtrag 2026: Leuna 500,0 TEUR = Haushaltsrest 500,0 TEUR; Wallwitz 372,0 TEUR = Haushaltsrest 312,0 + Rechnungsergebnis 2025 60,0 TEUR; Wettin 950,0 TEUR = Haushaltsrest 919,1 + Rechnungsergebnis 30,9 TEUR (`HH2026_NT1` S. 39) [R]. Die Bundesmittel decken also auch Geld, das 2025 schon ermächtigt oder ausgegeben war, zusammen 1.822,0 TEUR.
- **Straßenbau:** K 2272 Gatterstädt stand im Plan 2026 schon als Investition mit 553,0 TEUR; der Nachtrag erhöhte auf 1.000,0 TEUR und deckt genau 553,0 TEUR aus dem Sondervermögen, der eigene Anteil sank von 553,0 auf 447,0 TEUR (`HH2026_T1` S. 120, `HH2026_NT1` S. 45). K 2064 Kütten (150,0), K 2110 Domnitz (167,0), K 2149 Etzdorf (920,0) und K 2150 Holleben (550,0 TEUR) standen vorher als Erhaltungsaufwand im Ergebnishaushalt (`HH2025_T1` S. 105–106, `HH2026_T1` S. 110–111). Als Investitionen mit 800,0 bis 1.645,3 TEUR sind sie neu und deutlich größer. Alle sechs Straßenmaßnahmen 2026 zusammen (einschließlich K 2065 und K 2272) trägt das Sondervermögen zu 54 % (3.455,7 von 6.392,3 TEUR) [R].

Gegenbefund:
- Kein Vorhaben ist nur umetikettiert: Bei Kfz-Halle, Wallwitz und den Straßen ist der Umfang gewachsen, die Bundesmittel bezahlen also auch Neues.
- Die Hallenbeleuchtung Landsberg läuft seit dem Plan 2024 und war schon zur Hälfte gefördert (Sportstättenförderung 50 %, `HH2025_T1` S. 112); der Landesarm ersetzt hier eine frühere Landesförderung.

Auffälligkeit:
- **Erhaltung und Investition nebeneinander:** Für K 2110 Domnitz (167,0 TEUR) und K 2150 Holleben (550,0 TEUR) bleibt der Erhaltungsansatz 2026 im Nachtrag stehen, obwohl dieselbe Straße zusätzlich als Investition mit 1.000,0 bzw. 1.645,3 TEUR veranschlagt ist (`HH2026_NT1` S. 35–36, 43–44). Ob es sich um verschiedene Abschnitte handelt, sagt der Plan nicht (Frage an die Verwaltung).
- **Laufzeit Wallwitz:** Der Vorbericht 2027 nennt „gesamt 2026–2029“ (S. 31). Tatsächlich standen Auszahlungen ab 2024 im Plan (`HH2024_KF` S. 102, Verpflichtungsermächtigung 1.800,0 TEUR), 2025 wurden 60,0 TEUR ausgegeben (`HH2026_NT1` S. 39).

### 3.2 Entlastung des Kreishaushalts – **im Finanzhaushalt belegt**

Fakten:
- Mit dem Nachtrag 2026 wurden die Bauinvestitionen (Budget 99-4) um 10.905,3 TEUR entlastet, die Kreditaufnahme um 9.622,0 TEUR und die Verpflichtungsermächtigungen um 9.125,3 TEUR gesenkt (S. 22), obwohl gleichzeitig neue Straßenbaumaßnahmen dazukamen (S. 21). 2026 ist nach dem Nachtrag kein Kommunalkredit mehr eingeplant (`HH2027_ANL3` S. 14).
- Für 7 Vorhaben, die der Haushalt 2026 mit 23.783,0 TEUR ohne Bundesmittel veranschlagt hatte, stehen jetzt 29.983,0 TEUR Sondervermögen im Plan [R] (Abschnitt 3.1). Im Nachtrag 2026 fielen dadurch 2026 allein bei Kfz-Halle, Leuna, Wettin und Gatterstädt eigene Ansätze weg oder wurden durch Bundesmittel ersetzt (`HH2026_NT1` S. 22–23, 38–39, 45).
- Ein Teil der Bundesmittel deckt Ausgaben, die 2025 schon ermächtigt oder bezahlt waren (Leuna, Wallwitz, Wettin, zusammen 1.822,0 TEUR [R]). Dieses Geld fließt in die Kasse zurück bzw. bleibt dort.
- Trotzdem bleibt ein eigener Finanzierungsbedarf von 20,5 Mio. EUR 2027 und 23,4 Mio. EUR 2028 und 2029, der überwiegend über Kredite gedeckt wird (`HH2027_ANL3` S. 14). Die Kreditschulden steigen bis 2030 um 27,2 Mio. EUR (S. 94, V1).

[KI] Das Sondervermögen entlastet den Kreis vor allem bei den Krediten und der Kasse. Den Fehlbetrag im Ergebnishaushalt (35,0 Mio. EUR 2027) deckt es nicht: Investitionszuweisungen gehen in Sonderposten und werden über die Nutzungsdauer aufgelöst, sie verbessern das Jahresergebnis nur in Höhe der Abschreibung der geförderten Anlagen.

### 3.3 Mehr Sozialausgaben zu Lasten eigener Investitionen – **nicht direkt belegt, mittelbar plausibel**

Fakten:
- Kein Dokument der BV 062/2026 verknüpft das Sondervermögen mit Sozialausgaben (Volltextsuche).
- Die Investitionsauszahlungen fallen nach dem Höhepunkt 2028 (43,3 Mio. EUR) auf 7,4 Mio. EUR im Jahr 2030 (S. 121). Für 2030 ist kein Sondervermögen eingeplant; 23,9 Mio. EUR sind noch nicht verplant [R]. Der Durchschnitt 2025–2030 sinkt laut Vorbericht von 33.464,3 auf 24.884,7 TEUR (S. 93).
- Die Verwaltung schreibt selbst, dass „teils wichtige Investitionen verschoben werden“ müssen (`HH2027_ANL3` S. 20).
- Derselbe Nachtrag 2026 schob eigenfinanzierte Vorhaben nach hinten: Das Rechenzentrum im FTZ (Plan 2026: 3.350,0 TEUR in 2026) entfiel 2026 und steht jetzt mit 2.100,0 TEUR für 2027 im Plan; der Ersatzneubau der Förderschule GE sank 2026 von 2.400,0 auf 100,0 TEUR und folgt ab 2027 (`HH2026_T1` S. 114, `HH2026_NT1` S. 22, S. 106 und 108).
- Transferaufwendungen steigen von 198,1 Mio. EUR (2026) auf 216,5 Mio. EUR (2030) (S. 120).
- Die Rücklagenübersicht erklärt auch die Sonderrücklage für Investitionen als „zum Haushaltsausgleich zur Verfügung“ stehend (S. 769, V1 Abschnitt 4).

[KI] Rechtlich dürfen Investitionskredite und Investitionszuweisungen nicht für laufende Ausgaben eingesetzt werden (§ 108 Abs. 1 KVG LSA, `docs/06` Abschnitt 5.4, hier Abschnitt 5); auch die Sonderrücklage steht nach `docs/06` Abschnitt 5.3 nicht für den Haushaltsausgleich zur Verfügung. Der Kreis hat aber nur eine Kasse: Jeder Euro Bundesmittel, der eigene Mittel oder Kredite ersetzt, lässt den Finanzmittelbestand später ins Minus laufen und verschiebt den Zeitpunkt der Kassenkredite, aus denen dann auch die laufenden Fehlbeträge bezahlt werden. In diesem Sinn ist die These plausibel. Dass gezielt eigene Investitionen zugunsten von Sozialausgaben gestrichen werden, lässt sich aus den Plänen nicht belegen; die Verschiebungen im Nachtrag 2026 nennen keinen solchen Grund. Der Rückgang der Investitionen ab 2029 ist dokumentiert, die Ursache nennt der Plan mit der Finanzlage allgemein.

### 3.4 Ergebnis

| Teil der These | Stand | Belege |
|---|---|---|
| Früher geplante Vorhaben laufen über das Sondervermögen | weitgehend belegt: 12 von 13 Maßnahmen in früheren Plänen, 7 davon als eigenfinanzierte Investition (23.783,0 TEUR im Plan 2026); Umfang teils gewachsen, Straßen vorher nur Erhaltung | Abschnitt 3.1, `HH2024_KF`, `HH2025_T1`, `HH2026_T1`, `HH2026_NT1` |
| Eigenmittel werden frei, Haushalt wird entlastet | belegt für Kredite und Kasse; nicht für den Ergebnishaushalt | S. 22, 107, `HH2027_ANL3` S. 14 |
| Mehr Sozialausgaben zu Lasten eigener Investitionen über Bundesschulden | nicht direkt belegt; über die gemeinsame Kasse mittelbar plausibel | S. 120–122, 769, `HH2027_ANL3` S. 20 |
| Eigene Investitionen werden verschoben | belegt für Rechenzentrum FTZ und Förderschule GE im Nachtrag 2026; ein Bezug zu Sozialausgaben steht nicht im Plan | `HH2026_NT1` S. 22 |

## 4 Faktencheck

| Aussage der Verwaltung | Zahlen im Plan | Bewertung |
|---|---|---|
| Sondervermögen ist „eine finanzielle Entlastung der Kommunen“ (`HH2027_ANL3` S. 20) | Kreditaufnahme 2026 um 9,6 Mio. EUR gesenkt (S. 22); 32,9 Mio. EUR bis 2029 eingeplant [R]. | Stimmt für Kredite und Kasse; der Fehlbetrag im Ergebnishaushalt bleibt. |
| „32,8 Mio. EUR mittelfristig verplant“ (S. 94) | Anlage 3: 32.885,7 TEUR [R]. | Stimmt (Rundung). |
| „wird die Neuverschuldung steigen“ trotz Sondervermögen (`HH2027_ANL3` S. 14) | Neuverschuldung 27,2 Mio. EUR bis 2030 (S. 94). | Stimmt. |
| Hochbau 2027: „davon 4.255,0 TEUR aus dem Sondervermögen“ (S. 31) | Anlage 3: 4.255,0 TEUR [R]. | Stimmt. |
| Maßnahmen werden als Investitionen 2027 dargestellt (S. 31–34) | 12 von 13 Maßnahmen standen in den Plänen 2024–2026, Funktionsgebäude, Leuna und Wettin mit denselben Kosten (Abschnitt 3.1). | Darstellung als neue Vorhaben trifft nicht zu; der Vorbericht nennt frühere Laufzeiten nur teilweise. |
| „bisher nicht veranschlagte Auszahlungen … im Bereich Straßenbau“ (Nachtrag 2026, S. 21) | K 2272 Gatterstädt war mit 553,0 TEUR veranschlagt (`HH2026_T1` S. 120); vier weitere Straßen standen als Erhaltungsaufwand im Plan. | Für die Investitionen überwiegend richtig, für Gatterstädt nicht. |
| SekS Wallwitz „gesamt 2026–2029“ (S. 31) | Plan 2024: 400,0 TEUR in 2024 und 1.800,0 TEUR in 2025; Ausgabe 2025 60,0 TEUR (`HH2024_KF` S. 102, `HH2026_NT1` S. 39). | Ungenau, das Vorhaben läuft seit 2024. |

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
- **Hinweis aus den Vorjahresplänen:** Für den Kunsttrakt Wettin standen schon 2023 und 2024 Auszahlungen im Plan (50,0 und 550,0 TEUR, `HH2024_KF` S. 102), für Wallwitz ab 2024 (400,0 TEUR). Lag der rechtliche Maßnahmebeginn vor dem 01.01.2025, wären sie nur als selbständiger Abschnitt förderfähig; ob die Ansätze abgeflossen sind, zeigen die Pläne nicht (Frage an die Verwaltung).

## 6 Vorjahresvergleich – Methode und Daten

Geprüft wurden die Investitionsprogramme und Erhaltungsübersichten der Haushalte 2024 (nur Kurzfassung veröffentlicht), 2025 und 2026 sowie der 1. Nachtrag 2026, jeweils über Produkt und Maßnahmennummer. 57 Belegzeilen sind wörtlich gegen den Seitentext geprüft (`out/pruefungen.txt`); dass eine Maßnahme in einem Plan fehlt, ist über alle Seiten der Anlagen geprüft. Ergebnis je Maßnahme und Plan: `out/vorjahresvergleich_modell.csv` (Auszahlungen, Erhaltungsaufwand, Finanzierung, Dokument, Seite).

Antworten auf die vier Prüffragen:

1. **Enthalten?** 12 von 13 Maßnahmen: 7 als Investition ohne Fördermittel, die Hallenbeleuchtung Landsberg als geförderte Investition und vier Straßen als Erhaltungsaufwand (Abschnitt 3.1).
2. **Finanzierung vorher?** Ohne Fördermittel, also aus Investitionspauschale, Sonderrücklage oder Kredit; einzige Ausnahme ist die Hallenbeleuchtung Landsberg (50 % Sportstättenförderung).
3. **Ersetzte eigene Mittel [R]:** Gegenüber dem Haushalt 2026 vor dem Nachtrag 23.783,0 TEUR Investitionsansätze ohne Bundesmittel, dazu 1.822,0 TEUR Reste aus 2025. Ein Teil des Sondervermögens bezahlt zusätzlich die Kostensteigerungen.
4. **Weggefallen oder verschoben?** Keine Maßnahme ist weggefallen; verschoben wurden Luppe-Brücke (2025 → 2027) und Leuna (2025/26 → 2027–29). Im selben Nachtrag wurden das Rechenzentrum FTZ und die Förderschule GE auf 2027 ff. verschoben (Abschnitt 3.3).

