# Anhalt-Bitterfeld: Haushalt 2026

> Eigene Datenbank `vergleich_abi.sqlite`, unabhängig vom Saalekreis. Regeln: [../README.md](../README.md). Prüfergebnis: [PRUEFBERICHT.md](PRUEFBERICHT.md).

**Neu bauen:** `python3 -I analysen/vergleichskreise/abi/erfassen.py`, danach `python3 -I analysen/vergleichskreise/baue_db.py abi`.

## Welche Fassung gilt
| Fassung | Woraus | Kreisumlage | Erträge / Aufwendungen |
|---|---|---:|---|
| Entwurf | Gesamtplan im Ratsinfo (BV/0203/2026) | 43,83 % | 403.086.000 / 414.016.600 EUR |
| **Beschluss (gilt)** | Entwurf und drei angenommene Änderungsanträge vom 29.01.2026 | 42,00 % | 399.508.300 / 414.031.600 EUR |
| Nachtrag1 | Beschluss und 1. Nachtrag vom 03.09.2026 | 42,00 % | 400.026.300 / 418.571.100 EUR |

- Ein Gesamtplan in beschlossener Fassung ist nicht veröffentlicht. Alle acht Gesamtbeträge jeder Fassung stimmen mit § 1 der jeweiligen Satzung überein.
- Die Teilung der Jugendpauschale (102.000 EUR) auf zwei Konten steht nicht im Antrag, sondern im 1. Nachtrag (S. 217, Spalte „bisher“).

## Was beim Lesen zu beachten ist
- **Verwendbar sind zwölf Produkte**, Begründung mit Seiten je Produkt in der Tabelle `zuordnung`:
  - Zuschuss: Kita (361001), Hilfe zum Lebensunterhalt (311101), Hilfe zur Pflege (311201), Hilfe in besonderen Lebenslagen (311501), Grundsicherung (311601), Eingliederungshilfe SGB IX (314101), Unterhaltsvorschuss (341101), Betreuungsbehörde (343101).
  - Nur Leistungsaufwand (Zeile 17 ohne Zeile 10): Hilfe zur Gesundheit (311401), einmalige Leistungen SGB II (312301), Bildung und Teilhabe (312601, 345101). In den letzten drei steht Personal des Jobcenters.
- **Ausnahmen, genehmigt von P2 (PR #428), nur als Summe und nur ohne die FAG-Zuweisung.** Der Wert ohne Abzug darf nie verwendet werden, `v_vergleich` zeigt den Abzug nicht:

  | Größe, Ansatz 2026 | Rechenweg | Wert |
  |---|---|---:|
  | Hilfen zur Erziehung 363301 + 363302 + 363401, Zeile 22 ohne Zeile 10 | 22.599.800 − 2.559.100 Personal + 8.230.600 nach § 9 FAG (Konto 411100, S. 6947) | 28.271.300 EUR |
  | Schülerbeförderung und ÖPNV 241101 + 547001, Zeile 22 | 5.927.100 + 1.540.600 + 1.915.200 nach § 10 FAG (Konto 411100, S. 6591) | 9.382.900 EUR |

- **Unterkunft:** Freigegeben ist nur der Leistungsaufwand, Konto 533300 mit 28.596.000 EUR (S. 7025), gegen 546100 + 546110 des Saalekreises. Das Produkt 312101 bleibt gesperrt, es enthält die Landesmittel zum SGB II, Konten 405200 (3.641.000 EUR) und 405300 (362.400 EUR; S. 7024).
- **Wohngeld (346101) gesperrt:** Der Landkreis bearbeitet es auch für die Stadt Zerbst, gegen Erstattung von 153.000 EUR (S. 6913). Bezugsgröße: Aufwand mit Zerbst (92.333 Einwohner), Zuschuss ohne Zerbst (71.209 Einwohner).
- Der Saalekreis bucht FAG-Zuweisungen und Landesmittel zum SGB II zentral in 61111 (HH2026_T1, S. 769).
- **Gesperrt:** Asyl (Unterkunft steht in 315501), Kreisstraßen (3.141.300 EUR nach § 11 FAG), Schulen und Kultur (Gebäudekosten stehen zentral in 111701). Alle übrigen Produkte sind noch nicht geprüft.
- **Geteilte Produkte:** Einige Produktblätter stehen vollständig in mehreren Budgets. Sie sind einmal erfasst, im Hauptbudget. Daraus folgen Abweichungen zwischen Budget und Produktsumme, jede ist im Prüfbericht genannt.
- **Musterzeilen je Produkt** sind aus den Konten berechnet (`herkunft = 'berechnet'`), der Plan druckt sie nicht. Summe der Erträge und der Aufwendungen je Produktblatt ist gedruckt und stimmt.
- **Unterkonten** geänderter Konten zeigen den Entwurf. Maßgeblich ist die Zeile ohne Unterkonto.
- **Stellen:** Manche Produkte haben mehrere Teilsummen. Sie addieren sich (Hinweis am Datensatz).
- **Ergebnis 2024** ist vorläufig.

## Was fehlt
- Fallzahlen, Mengen und Kostensätze für Hilfen zur Erziehung, Kita, ÖPNV, Schülerbeförderung, Unterkunft, Eingliederungshilfe, Asyl, Wohngeld und Krankenhilfe: Der Haushalt 2026 nennt keine.
- Der Genehmigungsbescheid selbst. Belegt ist die Genehmigung durch Satzung, Pressemitteilung und Vollzugsbericht.
- Vollständige Liste: Tabelle `luecke`.

## Originale
Der Gesamtplan hat 871 MB und liegt nicht im Repo. Die Kreisteile liegen unter `/mnt/project-files/vergleichskreise/abi/`, Adressen und Prüfsummen stehen in der Tabelle `dokument`. Seitenangaben sind PDF-Seiten des Originals.
