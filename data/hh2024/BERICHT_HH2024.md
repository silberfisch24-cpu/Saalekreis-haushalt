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
| Stellenplan | 5.799 Stellenwerte; seit 24.12.2026 Sondervermögen und Einarbeitungsstellen richtig zugeordnet, alle Summenzeilen und der Vorbericht stimmen (s. u.); freigegeben mit Einschränkung (24.12.2026) |
| Anlagen 1–4 des Vorberichts | 844 Zeilen, 3.954 Werte (Summenprüfungen offen → Tabelle gesperrt) |
| Ämter/Budgets | S. 15: 24 Berechtigungsbudgets, 6 Querbudgets, 146 Zuordnungen Amt → Produkt |
| Vorbericht-Zeitreihen | 301 Werte aus 7 Bildtabellen (S. 33, 35, 65, 67, 71), von Hand abgeschrieben, 220 davon geprüft (s. u.) |

Aufbau: Extraktoren wie 2025 (`extract_plaene.py`, `extract_produkte.py`, `extract_stellenplan.py`, `extract_anlagen.py`,
`extract_aemter.py`, `extract_vorbericht.py` mit Abschrift der Bildtabellen) mit dokument_id `HH2024_HP` nach `data/hh2024/`, dann `python3 -I scripts/build_db.py 2024`.

## Prüfungen

- Satzung § 1 (S. 9) = Gesamtergebnis-/Gesamtfinanzplan: 8 von 8 Beträgen gleich.
- Ergebnis 2022 laut Plan = Jahresabschluss 2022 (Ergebnis- und Finanzrechnung): 13 von 13 Eckwerten gleich, u. a. Jahresergebnis 5.438.727,14 €.
- Ansatz 2024 = Planspalte JA 2024 und = Spalte „Ansatz Vorjahr“ im Plan 2025: alle Eckwerte gleich (Jahresergebnis −2.111.200 €).
- Zeilenidentitäten 5.826, Sachkonten → Produktzeile 5.886, Finanzplan 60 Identitäten: 0 Abweichungen.
- Gesamt- und Budgetwerte sind dieselben wie aus der Kurzfassung (1.662 Werte, 0 Abweichungen); nur die Seiten der Budgets ändern sich.
- `tests/plausi_vorjahre.py 2024`: 49 Prüfungen, 47 ok, 2 bekannte Befunde (Budget 10, s. u.).

## Bildtabellen des Vorberichts (Abschrift, 24.12.2026)

Der Vorbericht druckt sieben Tabellen nur als Bild (keine Textebene). Sie sind in `data/hh2024/vorbericht_abschrift.csv`
abgeschrieben (Spalte `roh` = Druckbild, `spalte` = Spaltenkopf, `pruefung` = Probe je Wert) und werden von
`extract_vorbericht.py` an `vorbericht_zeitreihen.csv` angehängt.

| Seite | Tabelle | Jahre | Werte | geprüft |
|---|---|---|---:|---:|
| 33 | Stellenübersicht (Planstellen, Stellen, Dauerstellen, Ist-Besetzung) | 2019–2024 | 60 | 60 |
| 35 | befristete Stellen, Einarbeitungsstellen, Projektstellen | 2019–2024 | 24 | 24 |
| 65 | 36111 Landkreispauschalen § 12a KiFöG je Kind; Landkreis- und Landeszuweisung § 12 KiFöG | 2020–2027 | 49 | 40 |
| 67 | 36231 geförderte Projekte und Ausgaben; 36311 Jugendschutz, Berufsvorbereitung, Schulsozialarbeit | 2020–2027 | 88 | 77 |
| 71 | 36332 Hilfen für UMA: Inobhutnahmen und Fallzahlen je Hilfeart | 2020–2027 | 80 | 19 |

Verfahren: Abschrift am Seitenbild (400 dpi), Zweitlesung mit Texterkennung (tesseract 5.3.4, deu): 289 von 301 Werten
gleich, die übrigen 12 durch Summe, Rechnung oder Gegenwert bestätigt. Prüfung `python3 -I tests/pruefe_abschrift_hh2024.py`:
Summenzeilen S. 33/35; Durchschnitt = Mittel / Anzahl (S. 67); Steigerung und Mittelwert aus den Beträgen (S. 65, mit 2018/2019
aus HH 2023 S. 60); Gegenwerte in HH 2022 (S. 35–37), HH 2023 (S. 60–62, 66), HH 2025 (S. 33, 35, 68, 70), HH 2026 (S. 73, 79).
Ohne Probe (81 Werte, nur abgeschrieben und zweitgelesen): UMA 2021, Stand 31.05.2023 und Plan 2024–2027; Landkreispauschalen
2020 und 2020/2; Plan- und Stichtagsspalten ohne Gegenwert.

Spätere Haushalte drucken teils andere Werte (kein Abschreibfehler, Stichtag oder Korrektur):
- KiFöG-Zuweisungen 2023: HH 2024 Stand 15.04.2023 (12.855.400 / 37.749.500 EUR), HH 2025 S. 68 Ergebnis (12.855.217,56 / 38.567.607,86 EUR).
- Landkreispauschalen 2023: HH 2025 S. 68 druckt 145,94 / 86,31 / 39,66 EUR statt 144,13 / 85,23 / 39,17 EUR.
- 36231 Ausgaben 2022: HH 2025 S. 69 und HH 2026 S. 73 drucken 27.048,00 EUR statt 27.170 EUR.
- Die Zeile „Inobhutnahmen §42 kumuliert“ heißt in HH 2026 S. 79 „§42 i.V.m. §34 kumuliert“ (Wert 2022 gleich).
- „anteilige Besetzung“ S. 33 bezieht sich nicht in allen Jahren auf dieselbe Basis (2023/2024: Dauerstellen des Vorjahres);
  übernommen wie gedruckt.

Die Kennzahl-Tabelle 2024 bleibt insgesamt gesperrt (Produktblätter nicht unabhängig geprüft); die Abschrift ist über die
CSV und die Prüfspalte nutzbar.

## Stellenplan: Korrektur der Zuordnung (24.12.2026)

Die Sperre 2024–2026 hatte drei Gründe: Sondervermögen, Summenzeile Arbeitnehmer, Projektstellen. Ursache war in allen
Fällen die Zuordnung der Zeilen, nicht die Werte:
- Ab HH 2024 heißt die Überschrift „Teil A: Beamte Sondervermögen“ (2025/2026: „Stellenplan Teil A: Sondervermögen Beamte“).
  Der Extraktor erkannte sie nicht; die 6 Beamtenstellen des Sondervermögens landeten unter „Kernverwaltung Arbeitnehmer“
  (Detailsumme 829,996 statt 823,996). In HH 2024 trägt zudem Teil B des Sondervermögens (S. 133) die Kopfzeile „Teil A“.
- In der Anlage Nachwuchs/Projektstellen gibt es eine Gruppe „Einarbeitungsstellen“, die unter „Projektstellen“ mitgezählt wurde.

Nach der Korrektur (`extract_stellenplan.py`) gilt für 2024, 2025 und 2026: Detailzeilen = gedruckte Summenzeile für Beamte,
Arbeitnehmer und Sondervermögen; Projektstellen, Einarbeitungsstellen und befristete Stellen = Vorbericht (2024: 17,6 / 3,5 / 32,59,
S. 35). Die Stellen je Produkt (Teilpläne) sind unverändert. Offen: HH 2025 Spalte Vorjahr Arbeitnehmer Σ 824,010 gegen gedruckt
823,996; HH 2026 Teilpläne Beamte 138,5 gegen Gesamt 138,0. Freigabe 2024–2026 durch P am 24.12.2026 (2024 nach Vorbericht-Abgleich
über die Abschrift); Quellbefund 2024: Teilpläne Arbeitnehmer Soll 2023 798,2 gegen 798,146 (Druckrundung).

Beim Neubau der DB kamen 23 Dokumentzeilen hinzu (Register `dokument` für PDFs, die schon im Repo liegen).

## Grenzen

- **Budget 10:** Der Teilergebnisplan Budget 10 (S. 764–765) ist nur als Grafik gedruckt (Text als Kurven, keine Textebene).
  Die Budgetebene 10 fehlt deshalb. Budget 10 ist über seine Produkte 61111 und 61211 belegt (S. 766 ff.):
  Gesamt = Σ Budgets 01–09 + Σ dieser Produkte, 132 Werte ohne Abweichung; Texterkennung von S. 764 (nur Gegenprobe, nicht in der DB)
  bestätigt Zeilen 1–22.
- Anlagen und Kennzahlen gesperrt wie 2025 (`pruefung`, pruef_art „Freigabe“).
- Produktbezeichnungen über zwei Zeilen sind wie in den Plänen 2025–2027 nach der ersten Zeile abgeschnitten.

## Überleitung auf die Produkte 2027

`data/hh2024/ueberleitung_produkte_2024_2027.csv` (`scripts/ueberleitung_produkte_2024.py`): 152 Produkte 2024 → 147 Produkte 2027
mit Ist 2022 (ordentliches Ergebnis, Zeile 18) und Beleg. 134 gleich, 7 gleich mit geänderter Bezeichnung, 1 zusammengelegt
(21623 → 21914), 8 entfallen (22114, Ukraine 31551–31557), 2 ohne Teilplan 2027 (31332, 31352), 6 neu bis 2027.
Σ Ist 2022 der Produkte = ordentliches Ergebnis 2022 laut Gesamtergebnisplan (S. 116, 5.438.727,14 €).
