# V3 – Tilgung, Zinsen und Verpflichtungsermächtigungen 2021–2030

> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus `db/haushalt.sqlite` (SHA-256 eb99cf37294d…). HH 2027, Planstand **Vorlage**; Ist und Finanzplanung so, wie der HH 2027 sie ausweist. Frühere VE aus den Haushaltsplänen 2024–2026.
>
> **Belege:** „S.“ = PDF-Seite in `HH2027_T1`; andere Dokumente mit Kennung (`HH2024_KF`, `HH2025_T1`, `HH2026_T1`, `HH2026_NT1` = 1. Nachtrag 2026, `HH2027_ANL3`, `HH2027_VORLAGE`). **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung · **[M]** = Modellrechnung mit Annahme · **[KI]** = Einschätzung der KI, keine Feststellung.

## Kernaussage

Für Zinsen auf seine Investitionskredite plant der Landkreis 2027 bis 2030 zusammen **7,1 Mio. EUR**; der Jahresbetrag steigt von 0,85 Mio. EUR (2027) auf 2,30 Mio. EUR (2030) (S. 767). Die Tilgung wächst nur leicht auf 3,30 bis 4,35 Mio. EUR im Jahr; weil der Kreis 2027 bis 2030 dreimal so viel neue Kredite aufnimmt (46,0 Mio. EUR) wie er tilgt (15,5 Mio. EUR), steigen die Schulden bis 2030 auf 69,3 Mio. EUR [R]. Zinsen für die ab 2028 erwarteten Kassenkredite sind nicht veranschlagt; je Prozentpunkt Zins kämen 2028 bis 2030 rund 0,9 Mio. EUR hinzu [M]. Mit dem HH 2027 sollen Verpflichtungsermächtigungen von 34,1 Mio. EUR beschlossen werden; sie binden 2028 bereits 25,7 Mio. EUR, 59 % der für 2028 geplanten Investitionsauszahlungen [R] (S. 124, S. 121). Dieselben Großprojekte stehen seit 2025 Jahr für Jahr mit neuen VE im Plan, allen voran die Sekundarschule Leuna.

## 1 Tilgung

### Worum es geht

Tilgung ist die Rückzahlung der Kredite, mit denen der Kreis Schulen, Straßen und andere Investitionen bezahlt hat. Sie läuft über den Finanzhaushalt und muss aus laufenden Einzahlungen erwirtschaftet werden. Ob die Schulden sinken oder steigen, hängt davon ab, ob der Kreis mehr tilgt als er neu aufnimmt.

### Auf einen Blick

Bis 2025 sank die Tilgung von 3.795,0 TEUR (2021) auf 3.133,5 TEUR (S. 36); 2024 und 2025 nahm der Kreis je 2,0 Mio. EUR neue Kredite auf, weniger als er tilgte. Ab 2027 steigt sie wieder, auf 4.350,0 TEUR im Jahr 2029 (S. 37). Zugleich nimmt der Kreis 2027 bis 2029 jedes Jahr 11,7 bis 16,8 Mio. EUR neue Kredite auf (S. 124). Zusammen tilgt er 2027 bis 2030 15,5 Mio. EUR und leiht sich 46,0 Mio. EUR; die Schulden steigen dadurch um 30,4 Mio. EUR auf 69,3 Mio. EUR [R]. Nach 2026 tilgt der Kreis erst 2030 wieder mehr, als er aufnimmt.

**Grafik (Atlas):** Säulen je Jahr 2021–2030, Tilgung und Kreditaufnahme nebeneinander; Linie Schuldenstand (Daten: `out/t10_atlas.json`, Schlüssel `schuldendienst.tilgung`).

### Weitere Details

| TEUR | Ist 2021 | Ist 2022 | Ist 2023 | Ist 2024 | Ist 2025 | Plan 2026 | Plan 2027 | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tilgung | 3.795,0 | 3.764,3 | 3.727,3 | 3.655,8 | 3.133,5 | 3.230,0 | 3.300,0 | 3.750,0 | 4.350,0 | 4.140,0 |
| Kreditaufnahme |  |  | 4.617,8 | 2.000,0 | 2.000,0 | 0,0 | 11.745,5 | 16.773,7 | 16.787,1 | 648,2 |
| Saldo (Aufnahme − Tilgung) [R] |  |  | +890,5 | −1.655,8 | −1.133,5 | −3.230,0 | +8.445,5 | +13.023,7 | +12.437,1 | −3.491,8 |
| Schuldenstand 31.12. | 47.771,2 | 48.624,7 | 48.897,4 | 45.241,6 | 42.108,1 | 38.878,1 | 47.323,6 | 60.347,3 | 72.784,4 | 69.292,6 |

Belege: Tilgung 2021–2027 und Schuldenstand bis 2027 S. 36, Tilgung 2028–2030 S. 37; Kreditaufnahme 2023 `JA2023` S. 25, 2024 `JA2024` S. 27, 2025 S. 20, 2026 keine (Stand 2026 = Stand 2025 minus Tilgung, S. 36) [R], 2027–2030 S. 124 und `HH2027_ANL3` S. 14; Schuldenstand 2028–2030 fortgeschrieben, 2030 = S. 94 (V1). Schuldenstände bis 2024 „Ist + HER“, also einschließlich ermächtigter, noch nicht aufgenommener Kredite (V1, Abschnitt 1).

- **Rückzahlungsdauer [R]:** Schuldenstand geteilt durch Jahrestilgung: 2021 12,6 Jahre, 2025 13,4 Jahre, 2027 14,3 Jahre, 2030 16,7 Jahre. Die neuen Kredite werden also langsamer getilgt als die alten [KI].
- **Finanzplan Zeile 26** (S. 121) liegt über der Tilgung, 2027 bei 3.609,5 TEUR statt 3.300,0 TEUR: Die Zeile enthält neben der Tilgung „sonstige Auszahlungen aus Finanzierungstätigkeit“. Diese Analyse verwendet die Tilgung laut S. 36/37.
- Ab 2028 rechnet der Kreis damit, Tilgung und Zinsen nicht mehr aus eigenen Mitteln zahlen zu können: „Schuldendienst nicht mehr aus eigenen Mitteln erbracht werden kann und zukünftig über Kassenkredite finanziert werden muss.“ (S. 94).


## 2 Zinsen

### Worum es geht

Zinsen sind der Preis der Kredite. Sie belasten anders als die Tilgung direkt das Jahresergebnis und erhöhen damit das Defizit. Umgekehrt bringen Guthaben bei Banken Zinserträge, solange der Kreis Geld auf dem Konto hat.

### Auf einen Blick

Die Zinsen für Kommunalkredite steigen von 244,6 TEUR (2021) und 608,0 TEUR (Ist 2025) auf 850,0 TEUR (2027) und 2.340,0 TEUR (2029) (S. 36, S. 767). **2027 bis 2030 sind es zusammen 7,1 Mio. EUR** [R], 3,4-mal so viel wie in den vier Jahren 2023 bis 2026 (2,1 Mio. EUR) [R]. Zugleich plant der Kreis ab 2028 keine Zinserträge von Banken mehr; 2027 sind es noch 1,3 Mio. EUR (S. 767, Konto 461700). Netto dreht das Zinsergebnis damit von +450,0 TEUR (2027) auf −1.630,0 TEUR (2028) [R]. Nicht eingeplant sind Zinsen für Kassenkredite, obwohl der Plan selbst sagt, dass sie ab 2028/2029 nötig werden (S. 92); je Prozentpunkt Zins wären das 2028 bis 2030 rund 0,9 Mio. EUR [M].

**Grafik (Atlas):** Säulen Zinsaufwand 2021–2030 (Summe 2027–2030 hervorgehoben); dazu Zinserträge von Banken 2025–2030, die ab 2028 wegfallen (Daten: `schuldendienst.zinsen`).

### Weitere Details

| TEUR | Ist 2021 | Ist 2022 | Ist 2023 | Ist 2024 | Ist 2025 | Plan 2026 | Plan 2027 | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zinsaufwand Kredite | 244,6 | 230,8 | 347,3 | 460,9 | 608,0 | 670,0 | 850,0 | 1.630,0 | 2.340,0 | 2.300,0 |
| Zinserträge von Banken (461700) |  |  |  |  | 1.417,2 | 1.300,0 | 1.300,0 | 0,0 | 0,0 | 0,0 |
| Zinssaldo (Erträge − Aufwand der Zeile darüber) [R] |  |  |  |  | +809,2 | +630,0 | +450,0 | −1.630,0 | −2.340,0 | −2.300,0 |
| Zinsen in % des mittleren Schuldenstands [R] |  |  |  |  |  | 1,7 | 2,0 | 3,0 | 3,5 | 3,2 |

Belege: 2021–2025 Zeile „Zinsen (inkl. Negativzins)“ S. 36; 2026–2030 Konto 551701 „Zinsaufwendungen für Kommunalkredite“ und 461700 „Zinserträge von Kreditinstituten“, Produkt 61211, S. 767 (Ist 2025 dort 611,3 TEUR). S. 36 weist für 2026/2027 je rund 3 TEUR weniger aus (667,0 und 847,1 TEUR) als S. 767.

- **Weitere Abgrenzungen:** Die gesamte Zeile 15 „Zinsen und sonstige Finanzaufwendungen“ des Produkts 61211 enthält zusätzlich sonstige Finanzaufwendungen und die Aufzinsung der Deponie-Rückstellung; sie beträgt 2027 bis 2030 7.370,4 TEUR (S. 767). Als Auszahlung (Finanzplan Zeile 14, S. 121) sind 2027 bis 2030 7.240,0 TEUR geplant.
- **Zinssatz [R]:** Zinsaufwand geteilt durch den mittleren Schuldenstand steigt von 2,0 % (2027) auf 3,5 % (2029). Der Plan unterstellt damit für die neuen Kredite deutlich höhere Zinsen als für den Altbestand [KI].
- **Kassenkredite [M]:** Der Finanzmittelbestand fällt auf −7,2 (2028), −40,4 (2029) und −85,1 Mio. EUR (2030) (S. 122). Ein Zinskonto für Liquiditätskredite gibt es im Plan nicht. Modell: mittlerer Fehlbestand je Jahr = Mittel aus Anfangs- und Endbestand, wobei ein positiver Bestand als null zählt (3,6, 23,8 und 62,8 Mio. EUR); je Prozentpunkt Zins ergibt das zusammen 0,9 Mio. EUR für 2028–2030. Annahme: gleichmäßiger Abfluss über das Jahr; der tatsächliche Verlauf ist nicht bekannt.
- **Schuldendienst gesamt [R]:** Tilgung und Zinsen für Kommunalkredite zusammen 2027–2030: 22,7 Mio. EUR (15,5 Tilgung, 7,1 Zinsen).


## 3 Verpflichtungsermächtigungen (VE)

### Worum es geht

Eine Verpflichtungsermächtigung erlaubt der Verwaltung, schon heute Bauaufträge zu vergeben, die erst in den Folgejahren bezahlt werden. Sie ist also ein Vorgriff auf künftige Haushalte: Wird sie genutzt, stehen die Zahlungen fest, bevor der Kreistag über diese Haushalte beschließt. Eine nicht genutzte VE erlischt mit der nächsten Haushaltssatzung (§ 107 KVG LSA).

### Auf einen Blick

Mit dem HH 2027 sollen VE von 34.080,1 TEUR beschlossen werden (S. 9, S. 34). Davon werden 25.730,1 TEUR im Jahr 2028 und 8.350,0 TEUR im Jahr 2029 fällig (S. 124). Die VE für 2028 entsprechen 59 % der Investitionsauszahlungen, die der Finanzplan für 2028 vorsieht (43,3 Mio. EUR, S. 121) [R]; dieser Teil des Investitionsprogramms ist damit faktisch vorentschieden [KI]. Die drei größten Posten sind Förderschule G Merseburg, Neubau (8.000,0 TEUR), Regenbogenschule Landsberg, Klassenräume (7.500,0 TEUR) und Sekundarschule Leuna, Sanierung Gebäudeteil (6.000,0 TEUR). 13.550,0 TEUR (40 %) betreffen Maßnahmen, die auch Mittel aus dem Sondervermögen Infrastruktur erhalten (V2) [R].

Die VE früherer Jahre schwanken stark: 4.930,0 TEUR (2022), 47.382,0 TEUR (2024), 32.832,0 TEUR (2026, im Nachtrag auf 23.706,7 TEUR gekürzt). Auffällig ist, dass dieselben Maßnahmen Jahr für Jahr neu ermächtigt werden: Die Sekundarschule Leuna steht in allen vier VE-Listen seit 2025, die K 2139 dreimal mit demselben Betrag von 3.164,0 TEUR, das FTZ Blösien dreimal. Eine genutzte VE müsste nicht erneuert werden; die Wiederholung spricht dafür, dass die Aufträge noch nicht vergeben waren und sich die Projekte verschieben [KI].

**Grafik (Atlas):** liegende Balken VE 2027 je Maßnahme, größte oben, geteilt nach Fälligkeit 2028/2029; dazu Säulen VE je Haushaltssatzung 2022–2027 (Daten: `schuldendienst.ve`).

### Weitere Details

**VE 2027 nach Maßnahme** (TEUR; S. 123–124)

| Maßnahme | Nr. | VE 2027 | fällig 2028 | fällig 2029 | Sondervermögen |
|---|---|---:|---:|---:|---|
| Förderschule G Merseburg, Neubau | 01.0263 | 8.000,0 | 4.000,0 | 4.000,0 |  |
| Regenbogenschule Landsberg, Klassenräume | 01.0851 | 7.500,0 | 4.000,0 | 3.500,0 |  |
| Sekundarschule Leuna, Sanierung Gebäudeteil | 01.0132 | 6.000,0 | 6.000,0 |  | ja |
| FTZ Blösien, Neubau Halle B | 01.0219 | 4.350,0 | 4.350,0 |  | ja |
| Sekundarschule Wallwitz, Sporthalle | 01.0540 | 3.200,0 | 3.200,0 |  | ja |
| Radweg an der K 2267 Dornstedt–Steuden | 05.0007 | 3.060,1 | 3.060,1 |  |  |
| Verwaltungsgebäude Domstraße 4, Datennetz | 01.0205 | 1.000,0 | 500,0 | 500,0 |  |
| Gerätewagen Dekontamination | 06.0060 | 400,0 | 400,0 |  |  |
| Wechselladerfahrzeug | 06.0069 | 200,0 |  | 200,0 |  |
| Kommandowagen Rettungsdienst | 06.0072 | 150,0 |  | 150,0 |  |
| Digitalpakt | 06.0049 | 150,0 | 150,0 |  |  |
| LEADER-Projekt Geiseltalsee | 13.0177 | 70,0 | 70,0 |  |  |
| **Summe** | | **34.080,1** | **25.730,1** | **8.350,0** | |

Nach Bereichen (S. 34): Hochbau 30.050,0 TEUR, Tiefbau 3.060,1 TEUR, Brand- und Katastrophenschutz 750,0 TEUR, Digitalpakt 150,0 TEUR, Wirtschaftsförderung 70,0 TEUR.

**VE je Haushaltssatzung** (TEUR)

| Haushalt | VE | Beleg |
|---|---:|---|
| 2022 | 4.930,0 | `HH2024_KF` S. 19 |
| 2023 | 15.691,1 | `HH2024_KF` S. 20 |
| 2024 | 47.382,0 | `HH2024_KF` S. 9 |
| 2025 | 34.960,0 | S. 19 |
| 2026 | 32.832,0 | S. 21 |
| 2026 nach 1. Nachtrag | 23.706,7 | `HH2026_NT1` S. 54 |
| 2027 (Entwurf) | 34.080,1 | S. 9 |

**Wann die VE fällig werden** (TEUR, laut der jeweiligen Übersicht)

| VE aus | 2026 | 2027 | 2028 | 2029 | Beleg |
|---|---:|---:|---:|---:|---|
| VE 2025 (Satzung) | 23.388,0 | 11.547,0 | 25,0 |  | `HH2025_T1` S. 126 |
| VE 2026 (Satzung) |  | 29.501,0 | 3.331,0 |  | `HH2026_T1` S. 132 |
| VE 2026 (nach 1. Nachtrag) |  | 19.280,7 | 4.426,0 |  | `HH2026_NT1` S. 54 |
| VE 2027 (Entwurf) |  |  | 25.730,1 | 8.350,0 | S. 124 |

Die Zeilen lassen sich nicht addieren: Eine VE gilt nur bis zur nächsten Haushaltssatzung, und dieselben Maßnahmen werden mehrfach ermächtigt. Welche früheren VE tatsächlich durch Aufträge gebunden sind, weist der Plan nicht aus; deren Zahlungen stecken dann in den Auszahlungsansätzen 2027 ff.

**Maßnahmen mit wiederholter VE** (TEUR; leer = keine VE)

| Maßnahme | Nr. | Satzung 2025 | Satzung 2026 | 1. Nachtrag 2026 | Entwurf 2027 |
|---|---|---:|---:|---:|---:|
| Sekundarschule Leuna | 01.0132 | 7.500,0 | 2.500,0 | 1.400,0 | 6.000,0 |
| Gymnasium Landsberg, Klassenräume | 01.0645 | 15.000,0 | 14.000,0 | 0,0 |  |
| Förderschule G Merseburg | 01.0263 |  | 4.600,0 | 0,0 | 8.000,0 |
| FTZ Blösien, Halle B | 01.0219 | 1.450,0 |  | 1.220,0 | 4.350,0 |
| K 2139 Dieskau–Naundorf | 02.0038 | 3.164,0 | 3.164,0 | 3.164,0 |  |
| Breitband „Graue Flecken 26“ | 13.0136 |  | 7.000,0 | 7.000,0 |  |
| Burg Querfurt, Mauern | 01.0523 | 400,0 | 400,0 | 400,0 |  |
| Gerätewagen Dekontamination | 06.0060 |  | 400,0 | 400,0 | 400,0 |
| Sekundarschule Wallwitz, Sporthalle | 01.0540 |  |  | 3.000,0 | 3.200,0 |
| Regenbogenschule Landsberg | 01.0851 |  |  | 900,0 | 7.500,0 |
| Radweg an der K 2267 | 05.0007 |  |  | 3.060,1 | 3.060,1 |

Belege: `HH2025_T1` S. 125, `HH2026_T1` S. 131–132, `HH2026_NT1` S. 53–54 (Beträge dort spaltenweise; Zuordnung über die Zeilenfolge), S. 123–124. Im Nachtrag 2026 wurden die VE für das Gymnasium Landsberg (14.000,0 TEUR) und die Förderschule (4.600,0 TEUR) auf null gesetzt; die Förderschule kommt 2027 mit 8.000,0 TEUR wieder.

**Rechtlicher Rahmen.** VE sind nur für Investitionen zulässig, belasten höchstens die drei Folgejahre und dürfen den Ausgleich künftiger Haushalte nicht gefährden. Sie sind genehmigungspflichtig, soweit in den Jahren der Fälligkeit Kreditaufnahmen vorgesehen sind (§ 107 KVG LSA, `docs/06_RECHTSGRUNDLAGEN.md` A.7). Das trifft für 2028 und 2029 zu (Kreditaufnahme je rund 16,8 Mio. EUR, S. 124); die VE 2027 brauchen also die Genehmigung der Kommunalaufsicht [R]. Die Aufsicht stellt sie zurück, bis der Jahresabschluss 2025 dem Rechnungsprüfungsamt vorliegt (§ 102 Abs. 3); laut Plan ist er übergeben (S. 22).


## 4 Faktencheck

| Aussage der Verwaltung | Zahlen im Plan | Bewertung |
|---|---|---|
| „Auszahlungen für die Tilgung von Krediten sind in Höhe von 3.300,0 TEUR geplant.“ (S. 36) | Tilgung 3.300,0 TEUR (S. 36, S. 37); Satzung § 1 nennt 3.609,5 TEUR Auszahlungen aus Finanzierungstätigkeit (S. 9, S. 121). | Stimmt; die Differenz sind sonstige Finanzierungsauszahlungen. |
| „Die Zinsaufwendungen für Kommunalkredite steigen um 180,0 TEUR, die Zinserträge sinken um 111,0 TEUR.“ (S. 92) | Konto 551701: 670,0 → 850,0 TEUR (S. 767); Zins-Einzahlungen 1.450,0 → 1.339,0 TEUR (S. 121). | Stimmt. Nicht erwähnt: ab 2028 steigen die Zinsen auf 1.630,0 TEUR und die Bankzinsen entfallen. |
| „Ab den HHJ 2028/2029 wird zunehmend die Inanspruchnahme von Kassenkrediten erforderlich sein.“ (S. 92); Schuldendienst künftig über Kassenkredite (S. 94, `HH2027_ANL3` S. 20) | Finanzmittelbestand −7,2 / −40,4 / −85,1 Mio. EUR (S. 122); kein Zinsansatz für Liquiditätskredite. | Aussage stimmt; die Zinskosten dafür fehlen im Plan [R]. |
| VE 2027 „in Höhe von 34.080,1 TEUR“ (S. 34) | Satzung § 3 (S. 9), Übersicht S. 124 und die Summe der Maßnahmen ergeben 34.080,1 TEUR [R]. | Stimmt. |
| „Reduzierung VE 9.125,3 TEUR“ im 1. Nachtrag 2026 (S. 22) | 32.832,0 − 23.706,7 = 9.125,3 TEUR (S. 21, `HH2026_NT1` S. 54) [R]. | Stimmt. |

