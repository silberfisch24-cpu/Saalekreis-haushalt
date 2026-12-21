# HH 2022 – Erfassung Gesamt- und Budgetebene (Stand 16.12.2026)

**Kernaussage:** Der Haushaltsplan 2022 ist auf Gesamt- und Budgetebene vollständig in `db/haushalt_2022.sqlite` erfasst
(3.759 Werte, jeder mit Dokument und Seite). Alle Summen- und Zeilenprüfungen sind grün; Satzung, Folgejahr 2021 und die
Plan-Spalte des Jahresabschlusses 2022 stimmen auf den Euro. Einzige Abweichung: die Ist-Spalte 2020 im Plan 2022 ist ein
vorläufiges Ergebnis und weicht vom festgestellten JA 2020 ab (wie schon Ist 2019 im Plan 2021).

## Umfang
- Quelle: Haushaltsplan 2022 Teil I, BV 260/2021, Kreistag 15.12.2021 (`HH2022_HP`, `raw/pdf/2022_Beschluss_HH-Plan.pdf`).
- Gesamtergebnisplan S. 112, Gesamtfinanzplan S. 113–114, Teilergebnis- und Teilfinanzpläne A der Teilhaushalte 01–10
  (S. 262–303), Verpflichtungsermächtigungen (Sp. 7) je Teilhaushalt.
- Spalten: Ergebnis 2020, Ansatz 2021, Ansatz 2022, Finanzplanung 2023–2025, VE 2022 mit Fälligkeiten 2023/2024.
- Keine Produkt- und Kontenebene: Teil I 2022 enthält keine Produktpläne (anders als 2020 und 2023).
- Extraktion: `scripts/extract_vorjahre.py` (gemeinsam mit HH 2020/2021, PR #231) → `data/hh2022/plaene.csv`.

## 1. Nachtrag 2022 (BV 398/2022, Kreistag 19.10.2022, `HH2022_NT1`)
Ändert keine Ansätze: Satzung § 1 (S. 3) und Finanzplan (S. 8) zeigen in allen Zeilen „erhöht um 0 / vermindert um 0“.
Geändert wurden nur die Verpflichtungsermächtigungen (§ 3) für den DigitalPakt Schule um 5.517.100 EUR auf
10.447.100 EUR (Teilhaushalt 04: 2.326.000 → 7.843.100 EUR, S. 9) sowie die Erheblichkeitsgrenze für Investitionen
(§ 6, kein Zahlenwert im Plan). Erfasst als Änderungsebene in `planaenderung` (`data/hh2022/nachtrag_plaene.csv`, 4 Zeilen).

## Prüfungen (`data/hh2022/plausi_vorjahre.txt`, `python3 -I tests/plausi_vorjahre.py 2022 <ja_eckwerte.csv>`)
| Prüfung | Ergebnis |
|---|---|
| Zeilenidentitäten Ergebnisplan (390) und Finanzplan (420) | 0 Abweichungen |
| Σ Teilhaushalte = Gesamtplan (Ergebnisplan 150, Finanzplan 114 Summen) | 0 Abweichungen |
| Satzung § 1 = Gesamtpläne (8 Beträge) | identisch |
| JA 2022 Spalte „Plan 2022“ = Ansatz 2022 (13 Eckwerte) | identisch |
| Plan 2022 Spalte „Ansatz Vorjahr“ = Plan 2021 (9 Eckwerte, Prüfung im Lauf für 2021) | identisch |
| Ist 2020 im Plan 2022 = JA 2020 (13 Eckwerte) | 10 Befunde, s. u. |

**Befund (Quelle, kein Erfassungsfehler):** Die Spalte „Ergebnis 2020“ des Plans 2022 (S. 112/113) ist ein vorläufiges
Ergebnis. Gegenüber dem festgestellten JA 2020 (gemeinsames Dokument JA 2020/21, S. 55/58/59) liegen die ordentlichen
Erträge um 1,12 Mio. EUR und die Aufwendungen um 1,40 Mio. EUR niedriger; das Jahresergebnis ist im Plan um 0,28 Mio. EUR
höher (10,73 statt 10,45 Mio. EUR). Finanzierungstätigkeit stimmt. Für Plan-Ist-Vergleiche gilt deshalb der JA, nicht die
Ergebnisspalte der Folgepläne.

Die übrigen Prüfzeilen in der Tabelle `pruefung` (Stellenplan, Anlagen, Kennzahlen, Vorlage BV 062/2026) sind
2027-spezifisch und laufen für 2022 ins Leere (bekannt aus QA-Analyse, R-Befund „Fehlalarme Vorjahres-DBs“).

## Aufbau
`python3 -I scripts/extract_vorjahre.py raw/pdf/2022_Beschluss_HH-Plan.pdf HH2022_HP data/hh2022/plaene.csv 2022`
→ `python3 -I scripts/build_db.py 2022` → `python3 -I tests/plausi_vorjahre.py 2022 <ja_eckwerte.csv>`

## Nachtrag 21.12.2026: Produktwerte aus dem Entwurf HH 2022
Ist 2020 (vorläufig) und Ansatz 2021 je Produkt und Sachkonto aus dem Entwurf HH 2022 (`HH2022_E`) als Planstand „Entwurf“
(`data/hh2022/plaene_entwurf.csv`), dazu Stellen je Produkt (Teilstellenpläne HH2022_HP S. 130–257) und Kennzahlen des
Entwurfs. Prüfungen und Grenzen: `data/zeitreihe/BERICHT_VERGLEICHBARKEIT.md`.
