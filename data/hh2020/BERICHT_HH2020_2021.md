# Haushalte 2020 und 2021 – Erfassung Gesamt- und Budgetebene

Stand 16.12.2026 · Freigabe Christian 16.12.2026 (Parsen HH 2020–2023, Gesamt- und Budgetebene)

## Kernaussage
Die Haushaltspläne 2020 und 2021 sind strukturiert in eigenen DBs erfasst (`db/haushalt_2020.sqlite`, `db/haushalt_2021.sqlite`,
gleiches Schema wie 2024–2027). Gesamtergebnis- und Gesamtfinanzplan sowie die Teilpläne aller zehn Teilhaushalte stimmen mit
der Haushaltssatzung (§ 1) und mit den Plan-Spalten der Jahresabschlüsse 2020/2021 auf den Euro überein.
Damit ist Plan-Ist ab 2020 auf Gesamt- und Budgetebene möglich.

## Was erfasst ist
| Planjahr | Quelle | Inhalt | Werte |
|---|---|---|---|
| 2020 | HH-Plan (`HH2020_HP`, 696 S.) | Gesamt, 10 Teilhaushalte, zusätzlich 133 Produkte mit Sachkonten (Ergebnisplan) | 47.142 |
| 2020 | 1. Nachtrag (`HH2020_NT1`, BV 047/2020) | Änderungsebene: 622 Planzeilen (Gesamt + Teilhaushalte, Ergebnis- und Finanzplan), bisheriger/neuer Ansatz | 622 Zeilen |
| 2021 | HH-Plan Teil I (`HH2021_T1`, 304 S.) | Gesamt, 10 Teilhaushalte (Teil I enthält keine Produktpläne) | 3.762 |

Je Plan alle Spalten: Ergebnis Vorvorjahr, Ansatz Vorjahr, Ansatz Planjahr, Finanzplanung +1…+3, VE. Jede Zahl mit Seite.
Der Nachtrag liegt in Tabelle `planaenderung` (`stand_neu = 'Nachtrag1'`, `zeilentyp = 'Planzeile'`).

## Prüfergebnis (Details: `data/hh2020/plausi_vorjahre.txt`, `data/hh2021/plausi_vorjahre.txt`)
- Zeilenidentitäten Ergebnis-/Finanzplan, Σ Produkte = Budget, Σ Konten = Produkt, Σ Budgets = Gesamt: stimmen (Ausnahmen unten).
- Satzung § 1 = Gesamtplan: 8 von 8 Beträgen je Jahr stimmen.
- Jahresabschluss-Spalte „Plan“ = Ansatz (2020 nach Nachtrag, 2021): alle 13 Eckwerte je Jahr stimmen.
- Plan 2021, Spalte „Ansatz Vorjahr“ = Ansatz 2020 nach Nachtrag: stimmt (Gesamtebene).

## Befunde (Fakt)
1. **HH-Plan 2020 ist der Druckstand vor den letzten Änderungen des Kreisausschusses (27.11.2019).** Aufwendungen und
   Auszahlungen lfd. Verwaltung liegen um 510.000 € unter der beschlossenen Satzung (Anl. 1: 358.627.500 € statt 358.117.500 €;
   Investitionszuschuss Klinikum 500.000 € + Innovationszuschuss Schulen 10.000 €, Anl. 2 S. 2). Der Nachtrag weist den
   beschlossenen Wert als „bisherigen Ansatz“ aus (NT S. 66). Für 2020 maßgeblich ist daher der Nachtrag.
2. **Nachtrag 2020: „bisheriger Ansatz“ je Teilhaushalt weicht vom Plan-Druck ab** (TH 01, 02, 04: Umgliederungen zwischen
   Teilhaushalten, z. B. Personal TH 01 2.952.600 € statt 3.192.600 €). Auf Gesamtebene gleich bis auf die 510.000 € aus Befund 1.
3. **Nachtrag 2020: Σ Teilhaushalte ≠ Gesamt** in Zeile 4 (600 €) und Zeile 5 (4.700 €); Ursache TH 02 (NT S. 74). Druckfehler
   im Nachtrag, Erfassung geprüft (Zeile = bisheriger Ansatz + Erhöhung − Verminderung stimmt).
4. **HH 2020, Spalte Ergebnis 2018: Σ Teilhaushalte ≠ Gesamt um 42 €** (Zeile 13 Transferaufwendungen, S. 103). Druckbild.
5. **Ist 2019 im Plan 2021 ≠ Jahresabschluss 2019** (z. B. Erträge 345,0 statt 346,4 Mio. €, Jahresergebnis 3,74 statt 2,90 Mio. €).
   Der Plan 2021 (Druck Nov. 2020) enthält ein vorläufiges Ergebnis 2019. Für Ist-Reihen gilt der Jahresabschluss.
6. **Plan 2021 rechnet Vorjahresansätze in die neue Budgetstruktur um** (TH 02/04: Spalte „Ansatz 2020“ weicht vom Nachtrag ab).
   Für Budgetvergleiche 2020↔2021 die Ansätze aus dem jeweiligen Jahresplan nehmen.

## Einschränkungen
- Gesamtfinanzplan 2021 Zeile 25/26: zwei Druckzeilen (Kredite + sonstige) zu einer Zeile addiert (= Satzung § 1 e/f).
- Gesamtfinanzplan 2021 S. 109, Zeile 27, Spalte 2024: Druck beschädigt („272.6“); Wert 272.600 € = Zeile 25 − Zeile 26 (gerechnet).
- Abgleich mit JA 2019–2021 läuft gegen `data/ja/ja_eckwerte.csv` (PR #224, gemergt); Nachlauf 16.12. auf `main`: Ergebnis unverändert.
- Stellenplan, Anlagen und Produktinfos 2020/2021 nicht erfasst (nicht beauftragt). Atlas unverändert.

## Reproduktion
```
python3 -I scripts/extract_vorjahre.py raw/pdf/2020_Beschluss_HH-Plan.pdf HH2020_HP data/hh2020/plaene.csv 2020
python3 -I scripts/extract_vorjahre.py raw/pdf/2021_Beschluss_HH-Plan_Teil-I.pdf HH2021_T1 data/hh2021/plaene.csv 2021
python3 -I scripts/extract_nachtrag_vorjahre.py raw/pdf/2020_NT1_Haushaltsplan.pdf HH2020_NT1 data/hh2020/plaene.csv data/hh2020/nachtrag_plaene.csv
python3 -I scripts/build_db.py 2020 && python3 -I scripts/build_db.py 2021
python3 -I tests/plausi_vorjahre.py 2020 && python3 -I tests/plausi_vorjahre.py 2021
```

## Nachtrag 21.12.2026: Ist 2019 je Produkt aus dem Entwurf HH 2021

- Quelle: `raw/pdf/2021_Entwurf_HH-Plan_Teil-I-II.pdf` (Entwurf zu BV 100/2020, Stand 07.10.2020), dokument_id `HH2021_E`, Teilergebnispläne S. 265–711.
- Übernommen nur die Spalte „Ergebnis 2019“ des Ergebnisplans je Teilhaushalt (10), Produkt (135) und Sachkonto: 7.550 Werte in `data/hh2021/plaene_entwurf.csv`, in `db/haushalt_2021.sqlite` mit Planstand „Entwurf“ und Hinweis „vorläufiges Ist“. Ansätze des Entwurfs sind nicht übernommen (es gilt der Beschluss HH2021_T1).
- In sich stimmig: Σ Produkte = Teilhaushalt (250 Summen) und Σ Sachkonten = Produktzeile (879 Summen) ohne Abweichung (`tests/plausi_vorjahre.py 2021`, Prüfung 7).
- Vorläufig: Der Entwurf entstand vor dem Jahresabschluss 2019. Ordentliches Ergebnis 2019: Entwurf 3.695.422,54 €, beschlossener Plan 3.738.792,65 € (HH2021_T1 S. 108), Jahresabschluss 2.897.967,66 € (REG_2019_JA_Jahresabschluss S. 53). 77 Teilhaushaltswerte weichen zwischen Entwurf und Beschluss-Druck ab (meist unter 0,1 Mio. €).
- Zeitreihen (`scripts/zeitreihe.py`) nutzen für 2021 weiter nur den Beschluss.
