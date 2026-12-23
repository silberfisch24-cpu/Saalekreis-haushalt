# Welche Größen sind vergleichbar?

> Stand 23.12.2026, Ansatz 2026. Dieser Überblick nennt nur, **was** verglichen werden darf. Er enthält keine Vergleichsaussagen, diese stehen in `auswertung/`.
> Grundlage sind die Zuordnungen der sieben Kreisdatenbanken und die Entscheidungen von P2 vom 23.12.2026. Maßgeblich bleibt die Tabelle `zuordnung`.

**Ergebnis:** Bei mindestens drei Landkreisen und im Saalekreis vergleichbar sind ÖPNV mit Schülerbeförderung (nur als Summe), Hilfen zur Erziehung (nur als Gesamtsumme), Kita, Unterkunft (nur Leistungsaufwand) und zehn Sozialleistungen. Wohngeld, Schulen und Asyl bleiben gesperrt. Fallzahlen fehlen fast überall, deshalb sind Kosten je Fall nicht vergleichbar.

## 1 Zuschuss vor oder nach Verrechnung

| Kreis | vor Verrechnung | verrechnet, TEUR | Vergleichswert |
|---|---|---|---|
| Saalekreis | ja | 1.499 | Zuschuss |
| Burgenlandkreis | ja | 4.510 | Zuschuss |
| Mansfeld-Südharz | ja | 862 | Zuschuss |
| Anhalt-Bitterfeld | ja, Gebäudekosten fehlen dann | 24.906 | Zuschuss, nicht bei Schulen und Kultur |
| Halle (Saale) | ja | 1.492 | Zuschuss, nur Kreisaufgaben |
| Salzlandkreis | nein | 18.556 | Leistungsaufwand |
| Harz | ja, keine Verrechnung | 0 | Zuschuss |
| Wittenberg | bei 65 von 123 Produkten | 2.005 | Zuschuss, ohne Trennung des Personals |

Quellen und Seiten: `gemeinsam/verrechnung.csv`.

## 2 Vergleichbar

Kürzel: `README.md`. Halle steht in Klammern, weil es kein Landkreis ist.

| Thema (Produkt Saalekreis) | Kreise | Größe | Beachten |
|---|---|---|---|
| ÖPNV und Schülerbeförderung (54711, 24111) | blk, msh, abi, hrz, wb | Zuschuss | nur als Summe; abi ohne 1.915.200 EUR nach § 10 FAG; Linie 5 im Saalekreis, Schmalspurbahn im Harz |
| Hilfen zur Erziehung (36331, 36332, 36341, 36342, 36343) | blk, msh, abi, hrz | Zuschuss ohne Personal | nur als Gesamtsumme; abi ohne 8.230.600 EUR nach § 9 FAG |
| Kita (36111) | blk, msh, abi, hrz, wb | Zuschuss | Harz als Summe aus vier Produkten |
| Unterkunft und Heizung, § 22 SGB II | blk, msh, abi, slk | Leistungsaufwand | Konten gegen Konten, siehe README A6 |
| Hilfe zum Lebensunterhalt (31111) | blk, msh, abi, hrz, wb (hal) | Zuschuss | Harz mit Minderjährigen in Pflegefamilien |
| Hilfe zur Pflege (31121) | blk, msh, abi, hrz, wb (hal) | Zuschuss | nur Verwaltung, die Leistung zahlt das Land |
| Krankenhilfe (31141) | blk, msh, abi, slk, hrz (hal) | Leistungsaufwand | ohne Personal; slk als Kennzahl im Vorbericht; Wittenberg nur mit Zuschuss, weil Personal dort nicht gedruckt ist |
| Grundsicherung im Alter (31161) | blk, msh, abi, hrz, wb (hal) | Zuschuss | vor allem Verwaltung, die Leistung wird erstattet |
| Eingliederungshilfe SGB IX (31411) | blk, msh, abi, hrz, wb (hal) | Zuschuss | nur Verwaltung, die Leistung zahlt das Land |
| Unterhaltsvorschuss (34111) | blk, msh, abi, hrz, wb (hal) | Zuschuss | Rückgriff und Wertberichtigungen verschieden gebucht |
| Betreuungsbehörde (34311) | blk, msh, abi, hrz, wb | Zuschuss | fast nur Personal |
| Bildung und Teilhabe BKGG (34511) | blk, msh, abi, slk, hrz (hal) | Leistungsaufwand | ohne Personal; slk als Kennzahl im Vorbericht; Wittenberg nur als Summe mit 31261 |
| Bildung und Teilhabe SGB II (31261) | blk, msh, abi, slk (hal) | Leistungsaufwand | ohne Personal |
| Einmalige Leistungen SGB II (31231) | msh, abi, slk, hrz, wb (hal) | Leistungsaufwand | ohne Personal |

Alle Größen je Einwohner am 31.12.2024. Bei allen Kreisen gilt der Hauptplan 2026 ohne Nachtrag. Die Abzüge bei Anhalt-Bitterfeld stehen mit Konto in `auswertung/sonderwerte.csv`; ohne Abzug darf der Wert nicht verwendet werden.

## 3 Gesperrt, bis ein Punkt geklärt ist

| Thema | Was fehlt |
|---|---|
| Wohngeld (34611) | amtlicher Beleg, welche Städte eine eigene Wohngeldstelle haben |
| Schulen: Reinigung, Heizung, Strom | welche Schulkosten im Gebäudemanagement stehen |

## 4 Nicht vergleichbar

- **Asyl:** Unterkünfte, Personal und Landeserstattung stehen in jedem Kreis anders. Der Harz zahlt auch für die Anlaufstelle des Landes.
- **Kosten je Fall:** Keine gemeinsame Fallzahl liegt bei drei Kreisen vor. Unterhaltsvorschuss nennen nur Halle und Wittenberg.
- **Stellen gesamt:** Sechs Kreise nennen sie, aber ausgelagerte Betriebe und Einrichtungen sind nicht abgeglichen.
- **Kita, ÖPNV, Wohngeld in Halle:** Gemeindeaufgaben oder Straßenbahn sind nicht trennbar.

## 5 Bezugsgröße Wohngeld

Zuständig sind Landkreise, kreisfreie Städte und Gemeinden ab 20.000 Einwohnern (§ 3 Abs. 3 AllgZustVO-Kom, R-Q37). Der Landkreis bearbeitet also nur die übrigen Gemeinden.

| Kreis | Einwohner | davon in Städten ab 20.000 | verbleiben beim Landkreis |
|---|---|---|---|
| Saalekreis | 182.451 | 34.392 | 148.059 |
| Burgenlandkreis | 173.684 | 98.197 | 75.487 |
| Mansfeld-Südharz | 129.029 | 47.897 | 81.132 |
| Anhalt-Bitterfeld | 153.035 | 60.702, ohne Zerbst | 92.333 |
| Salzlandkreis | 180.771 | 110.239 | 70.532 |
| Harz | 205.484 | 93.204 | 112.280, mit Quedlinburg 135.419 |
| Wittenberg | 121.694 | 45.249 | 76.445 |

Stand 31.12.2024, Statistischer Bericht A I, A II, A III, 2. Halbjahr 2024, PDF-S. 9 und 33–38. Zerbst hat 21.124 Einwohner, dort bearbeitet der Landkreis das Wohngeld gegen Erstattung (153.000 EUR). Belege je Stadt: `gemeinsam/wohngeld_zustaendigkeit.csv`. Die Internetseiten wurden über die Websuche ausgewertet, nicht im Original geöffnet.
