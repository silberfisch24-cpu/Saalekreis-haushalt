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
- **Zuschuss gesperrt:** Hilfen zur Erziehung (3.6.3.3.01), Schülerbeförderung (2.4.1.1.01) und Kreisstraßen (5.4.2.1.01) enthalten Zuweisungen nach §§ 9 bis 11 FAG, die der Saalekreis zentral bucht.
- **Zuschuss gesperrt, Unterkunft (3.1.2.1.01):** Das Produkt enthält die Landesmittel zum SGB II, Konten 405200 (3.641.000 EUR) und 405300 (362.400 EUR; Gesamtplan S. 7024). Der Saalekreis bucht sie zentral in 61111 (HH2026_T1, S. 769).
- **Alle Produkte sind gesperrt**, bis die Abgrenzung zum Saalekreis geprüft ist.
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
