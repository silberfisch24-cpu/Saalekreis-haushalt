---
id: A-02
teil: A
titel: Datenlücken und gesperrte Quellen
status: Entwurf
quellenstand: original
---

## Kernaussage

Vier fehlende Unterlagen begrenzen die Analyse: der Jahresabschluss 2025, die Unterlagen der Stadt Leuna, die Jahresrechnungsstatistik des Landes und die Niederschriften des Finanzausschusses ab August 2026. Ratsinfo, Landesrecht und die Seiten der Gemeinden sind aus der Arbeitsumgebung nicht erreichbar; Werte von dort sind über einen Rechner außerhalb der Arbeitsumgebung erhoben und hier nur auf Stimmigkeit geprüft. Auf Produktebene ist das Ist 2018 bis 2025 lückenlos erfasst, 2019 und 2020 aber nur vorläufig aus den Entwürfen der Pläne 2021 und 2022; die Steckbriefe verweisen dafür hierher.

## Befund · Fragen · Chancen

- Befund: Die Genehmigungsverfügungen der Kommunalaufsicht liegen seit 21.12.2026 für 2020 bis 2026 vor, für 2020 und 2022 auch zu den Nachträgen[^q1]; ob frühere Genehmigungen schon ein Konzept verlangten, wird für B-05 ausgewertet.
- Befund: Das Ist eines Jahres steht in der Vorjahresspalte des Plans zwei Jahre später. Teil I 2021 und 2022 enthält keine Produktpläne. Das Ist je Produkt 2019 und 2020 stammt deshalb aus den Entwürfen der Pläne 2021 (Stand 07.10.2020) und 2022 (Stand 13.09.2021), also vor dem Jahresabschluss: ordentliches Ergebnis 2019 3,70 Mio. € gegenüber 3,74 Mio. € im beschlossenen Plan und 2,90 Mio. € im Jahresabschluss; 2020 10,73 Mio. € wie im beschlossenen Plan gegenüber 10,45 Mio. € im Jahresabschluss[^q2]. Die Lücke 2022 ist seit 21.12.2026 mit dem vollständigen Plan 2024 geschlossen[^q3].
- Frage: 1. Bitte die Niederschriften des Finanzausschusses ab August 2026 bereitstellen.
- Chance: Über einen Rechner außerhalb der Arbeitsumgebung lassen sich Ratsinfo, Landesrecht und die Statistik nachholen; die Liste dafür führt Teil 0 (`0_massstab/VERTIEFUNG.md`).

[^q1]: LVwA_GEN_HH2026; Genehmigungsverfügungen des Landesverwaltungsamts 2020 bis 2025 (raw/pdf, MANIFEST).
[^q2]: HH2021_E S. 265–711 (Teilergebnispläne, Summe der Teilhaushalte); HH2021_T1 S. 108; REG_2019_JA_Jahresabschluss S. 53; HH2022_E S. 261–709 (Summe der Produkte); HH2022_HP S. 112; REG_2020_2021_JA_Jahresabschluss S. 55.
[^q3]: HH2024_HP S. 116 (Gesamtergebnisplan, Ergebnis 2022 = JA 2022) und Teilergebnispläne der 152 Produkte; Überleitung auf die Produkte 2027: `data/hh2024/ueberleitung_produkte_2024_2027.csv`.

<details><summary>Weitere Details</summary>

- Fehlend laut Inventar T1 und Vorjahre-Bestand: Jahresabschluss 2025 (erwartet Anfang 2027, HH2027_T1 S. 22), Vorlagen Nachtrag 2021 und 2023 (es gab keinen Nachtrag), Leunas Jahresabschlüsse und aktueller Plan, StaLA-Jahresrechnungsstatistik 6L202 (6K501 Erzieherische Hilfen liegt vor), Volltext der ORBIT-Bedarfserhebung Halle.
- Ist je Produkt, Quelle je Jahr: 2018 HH2020_HP, 2021 HH2023_HP, 2023 HH2025_T1, 2022 HH2024_HP, 2024 HH2026_T1, 2025 HH2027_T1 (jeweils `db/haushalt_<Planjahr>.sqlite`, Spalte Ergebnis). 2019 vorläufig HH2021_E, 2020 vorläufig HH2022_E (Entwürfe, Planstand „Entwurf“ in `db/haushalt_2021.sqlite` bzw. `db/haushalt_2022.sqlite`; Gesamt und Budget aus den Beschlüssen HH2021_T1, HH2022_HP). Im Entwurf 2022 steht der ÖPNV (Produkt 54711) noch im Teilhaushalt 04, im Beschluss in 06. Zuschnitt 2027 aller Jahre: `data/zeitreihe/ist_produkt_2027.csv`, `ansatz_produkt_2027.csv`, Überleitung `ueberleitung_produkte_2027.csv`. Im Plan 2024 ist der Teilergebnisplan Budget 10 (S. 764–765) nur als Grafik gedruckt; Budget 10 ist über seine zwei Produkte 61111 und 61211 belegt, Gesamt = Summe der Budgets 01–09 und dieser Produkte. Steckbriefe zeigen die Lücke in Grafiken als fehlenden Balken, nicht als Null, und interpolieren nicht.
- Antwort des Amts für Finanzwesen vom 07.12.2026 auf die Rückfragen zum HH 2027: nicht im Repo, Projektordner; zitiert in B-02, B-04 bis B-07.
- Nicht erfasste Bildseiten: JA 2024 Anlage 5 (S. 46–48), HH 2024 Vorbericht-Zeitreihen und Jugendhilfe-Tabellen S. 74/76/81 (`data/ja/README.md`, `data/hh2024/BERICHT_HH2024.md`).

</details>
