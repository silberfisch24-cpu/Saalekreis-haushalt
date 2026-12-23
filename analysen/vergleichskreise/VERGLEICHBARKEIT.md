# Welche Größen sind vergleichbar?

> Stand 23.12.2026, Ansatz 2026. Dieser Überblick nennt nur, **was** verglichen werden darf. Er enthält keine Vergleichsaussagen.
> Grundlage sind die Zuordnungen der sieben Kreisdatenbanken, zum Teil noch in offenen PRs. Die Freigaben stammen von den Kreis-Threads, die Prüfung durch P2 steht aus, ausgenommen Burgenlandkreis (PR #405). Maßgeblich bleibt die Tabelle `zuordnung`.

**Ergebnis:** Bei mindestens drei Landkreisen und im Saalekreis passen heute ÖPNV mit Schülerbeförderung (nur als Summe) und acht Sozialleistungen. Hilfen zur Erziehung, Kita, Unterkunft und Wohngeld werden vergleichbar, sobald je ein benannter Punkt geklärt ist. Asyl passt nicht. Fallzahlen fehlen fast überall, deshalb sind Kosten je Fall nicht vergleichbar.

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

## 2 Schon vergleichbar

Kürzel: `README.md`. Halle steht in Klammern, weil es kein Landkreis ist.

| Thema (Produkt Saalekreis) | Kreise | Größe | Beachten |
|---|---|---|---|
| ÖPNV und Schülerbeförderung, Summe (54711, 24111) | blk, msh, hrz | Zuschuss je Einwohner | nur zusammen vergleichbar; Linie 5 im Saalekreis, Schmalspurbahn im Harz |
| Hilfe zum Lebensunterhalt (31111) | blk, msh, hrz (hal) | Zuschuss je Einwohner | Harz mit Minderjährigen in Pflegefamilien |
| Hilfe zur Pflege (31121) | blk, msh, hrz (hal) | Verwaltungsaufwand | Leistung zahlt das Land |
| Krankenhilfe (31141) | blk, msh, hrz (hal) | Leistungsaufwand | ohne Personal |
| Grundsicherung im Alter (31161) | blk, msh, hrz (hal) | Verwaltungsaufwand | Leistung wird erstattet |
| Eingliederungshilfe SGB IX (31411) | blk, msh, hrz (hal) | Verwaltungsaufwand | Leistung zahlt das Land |
| Unterhaltsvorschuss (34111) | blk, msh, hrz (hal) | Zuschuss je Einwohner | Rückgriff und Wertberichtigungen verschieden gebucht |
| Betreuungsbehörde (34311) | blk, msh, hrz | Zuschuss je Einwohner | fast nur Personal |
| Bildung und Teilhabe BKGG (34511) | blk, msh, hrz (hal) | Leistungsaufwand | ohne Personal |

Wittenberg kommt voraussichtlich bei mehreren dieser Themen hinzu, der Vorschlag von T44 liegt bei P2.

Knapp darunter liegt Bildung und Teilhabe SGB II (31261) mit blk, msh, slk (hal): Beim Salzlandkreis ist das Produkt nicht von der Verteilung betroffen, die Zeile 22 fehlt dort aber noch in der Datenbank. Dasselbe gilt für einmalige Leistungen SGB II (31231) mit msh, slk, hrz (hal).

## 3 Vergleichbar, wenn ein Punkt geklärt ist

| Thema | Mögliche Kreise | Größe | Was fehlt |
|---|---|---|---|
| Hilfen zur Erziehung, Summe 36331 bis 36343 | blk, msh, abi, slk, hrz (hal) | Leistungsaufwand | P gibt die Summe frei, weil die Kreise die Hilfen verschieden aufteilen. Zuschuss nur ohne slk, bei abi ohne 8.230.600 EUR nach § 9 FAG |
| Kita (36111) | blk, msh, hrz | Zuschuss je Einwohner | Harz als Summe aus vier Produkten freigeben; abi prüfen |
| Unterkunft und Heizung | blk, msh, abi, slk | Leistungsaufwand | P gibt den Kontenwert frei. Zuschuss nur zwischen Optionskommunen |
| Wohngeld (34611) | blk, msh, hrz | Verwaltungsaufwand je zuständigem Einwohner | Eigene Wohngeldstellen amtlich belegen, offen sind Zerbst und Quedlinburg |
| Schulen, Reinigung, Heizung und Strom | blk, sonst nur Summe Bewirtschaftung bei msh | Sachaufwand | weniger als drei Kreise; abi bucht Gebäude zentral, slk und hrz drucken keine Konten |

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
| Anhalt-Bitterfeld | 153.035 | 81.826 | 71.209, mit Zerbst 92.333 |
| Salzlandkreis | 180.771 | 110.239 | 70.532 |
| Harz | 205.484 | 93.204 | 112.280, mit Quedlinburg 135.419 |
| Wittenberg | 121.694 | 45.249 | 76.445 |

Stand 31.12.2024, Statistischer Bericht A I, A II, A III, 2. Halbjahr 2024, PDF-S. 9 und 33–38. Belege je Stadt: `gemeinsam/wohngeld_zustaendigkeit.csv`. Die Internetseiten wurden über die Websuche ausgewertet, nicht im Original geöffnet.
