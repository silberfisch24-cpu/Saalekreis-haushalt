# HH 2024 – Erfassung des vollständigen Plans (Stand 21.12.2026)

**Quelle:** `raw/pdf/2024_Beschluss_HH-Plan_Teil-I-II_vollstaendig.pdf` (772 S., Beschluss BV 575/2023/1), dokument_id `HH2024_HP`.
Ersetzt in `db/haushalt_2024.sqlite` die bisherige Kurzfassung `HH2024_KF` (318 S., nur Gesamt- und Budgetebene). Die Kurzfassung
bleibt als Dokument mit Seitentext in der DB (Volltextsuche, alte Belege).

## Umfang

| Inhalt | Ergebnis |
|---|---|
| Ergebnis- und Finanzplan | 55.014 Werte: gesamt, Budgets 01–09, 152 Produkte, Sachkonten; Spalten Ergebnis 2022, Ansatz 2023/2024, Finanzplanung 2025–2027 |
| Finanzplan | nur Gesamtfinanzplan (S. 117–118); der Plan 2024 enthält keine Teilfinanzpläne und keine Verpflichtungsermächtigungen je Budget |
| Produkte | 152 Produkte, 1.063 Abschnitte Produktinformation, 2.954 Kennzahlwerte (12 verworfen, Druckfehler) |
| Stellenplan | 5.799 Stellenwerte (wie 2025: Sondervermögen, Summenzeile Arbeitnehmer, Projektstellen nicht sicher → Tabelle gesperrt) |
| Anlagen 1–4 des Vorberichts | 844 Zeilen, 3.954 Werte (Summenprüfungen offen → Tabelle gesperrt) |
| Ämter/Budgets | S. 15: 24 Berechtigungsbudgets, 6 Querbudgets, 146 Zuordnungen Amt → Produkt |
| Vorbericht-Zeitreihen | 0 Werte: Druckbild 2024 vom Extraktor nicht erkannt (wie Jugendhilfe-Tabellen S. 74/76/81) |

Aufbau: Extraktoren wie 2025 (`extract_plaene.py`, `extract_produkte.py`, `extract_stellenplan.py`, `extract_anlagen.py`,
`extract_aemter.py`, `extract_vorbericht.py`) mit dokument_id `HH2024_HP` nach `data/hh2024/`, dann `python3 -I scripts/build_db.py 2024`.

## Prüfungen

- Satzung § 1 (S. 9) = Gesamtergebnis-/Gesamtfinanzplan: 8 von 8 Beträgen gleich.
- Ergebnis 2022 laut Plan = Jahresabschluss 2022 (Ergebnis- und Finanzrechnung): 13 von 13 Eckwerten gleich, u. a. Jahresergebnis 5.438.727,14 €.
- Ansatz 2024 = Planspalte JA 2024 und = Spalte „Ansatz Vorjahr“ im Plan 2025: alle Eckwerte gleich (Jahresergebnis −2.111.200 €).
- Zeilenidentitäten 5.826, Sachkonten → Produktzeile 5.886, Finanzplan 60 Identitäten: 0 Abweichungen.
- Gesamt- und Budgetwerte sind dieselben wie aus der Kurzfassung (1.662 Werte, 0 Abweichungen); nur die Seiten der Budgets ändern sich.
- `tests/plausi_vorjahre.py 2024`: 49 Prüfungen, 47 ok, 2 bekannte Befunde (Budget 10, s. u.).

## Grenzen

- **Budget 10:** Der Teilergebnisplan Budget 10 (S. 764–765) ist nur als Grafik gedruckt (Text als Kurven, keine Textebene).
  Die Budgetebene 10 fehlt deshalb. Budget 10 ist über seine Produkte 61111 und 61211 belegt (S. 766 ff.):
  Gesamt = Σ Budgets 01–09 + Σ dieser Produkte, 132 Werte ohne Abweichung; Texterkennung von S. 764 (nur Gegenprobe, nicht in der DB)
  bestätigt Zeilen 1–22.
- Stellenplan, Anlagen und Kennzahlen gesperrt wie 2025 (`pruefung`, pruef_art „Freigabe“).
- Produktbezeichnungen über zwei Zeilen sind wie in den Plänen 2025–2027 nach der ersten Zeile abgeschnitten.

## Überleitung auf die Produkte 2027

`data/hh2024/ueberleitung_produkte_2024_2027.csv` (`scripts/ueberleitung_produkte_2024.py`): 152 Produkte 2024 → 147 Produkte 2027
mit Ist 2022 (ordentliches Ergebnis, Zeile 18) und Beleg. 134 gleich, 7 gleich mit geänderter Bezeichnung, 1 zusammengelegt
(21623 → 21914), 8 entfallen (22114, Ukraine 31551–31557), 2 ohne Teilplan 2027 (31332, 31352), 6 neu bis 2027.
Σ Ist 2022 der Produkte = ordentliches Ergebnis 2022 laut Gesamtergebnisplan (S. 116, 5.438.727,14 €).
