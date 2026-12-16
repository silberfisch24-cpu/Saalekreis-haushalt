# Jahresabschlüsse 2019–2024 (Landkreis Saalekreis)

Stand 16.12.2026. Quelle: `raw/pdf/<JJJJ>_JA_Jahresabschluss.pdf`. Der Abschluss 2020/2021 ist ein gemeinsames Dokument
(`2020-2021_JA_Jahresabschluss.pdf`, dokument_id `REG_2020_2021_JA_Jahresabschluss`). Der JA 2025 ist noch nicht veröffentlicht.

| Datei | Inhalt | Jahre |
|---|---|---|
| `ja_eckwerte.csv` | Bilanz (alle Positionen, Stichtag und Vorjahresspalte), Ergebnisrechnung gesamt (Plan/Ergebnis/Abweichung), Finanzrechnung je Tätigkeitsbereich (Plan/Ist) | 2019–2024 |
| `ja_verbindlichkeiten.csv` | Anlage 3 Verbindlichkeitenübersicht: Beginn/Ende des Jahres, Restlaufzeiten; nachrichtlich Haftungsverhältnisse | 2019, 2021–2024 (2020 = Spalte „Beginn“ 2021) |
| `ja_kredite.csv` | Anlage 4 Kreditübersicht: je Kredit Nennbetrag, Bank, Zins, Zinsbindung, Tilgung, Restkapital | 2019, 2021–2024 |
| `ja_ermaechtigungen.csv` | Anlage 5 übertragene Ermächtigungen: Teilhaushalte (Aufwand, lfd. Auszahlungen, Finanzierung) und Investitionsmaßnahmen (fortgeschriebener Ansatz, Ergebnis, übertragene Ansätze) | 2019, 2021–2023 |
| `ja_pruefungen.txt`, `ja_anlagen_pruefungen.txt` | Ergebnis aller Prüfungen und Druckbild-/Quellbefunde | |
| `abschrift/` | Abschriften von Seiten, die nur als Bild gedruckt sind (siehe unten) | |

Spalte `verfahren`: `Textebene` = maschinell aus der Textebene des PDF gelesen; `Abschrift Bild` = von Hand vom Seitenbild
abgeschrieben (keine OCR-Werte); `Textebene (von Hand übertragen)` = Textebene, Tabelle wegen Umbruch von Hand übertragen.

## Abschriften und ihre Absicherung

- **Bilanz 31.12.2020** (Vermögensrechnung 2020, JA 2020/21 Anlage 8, S. 50–52, nur Bild): Bezeichnungen wie Bilanz 2019 (Hauptposten als „Summe: …“), alle Teilsummen stimmen,
  Aktiva = Passiva, Anfangsspalte = Bilanz 31.12.2019 (59 Positionen), Jahresergebnis = Ergebnisrechnung 2020.
- **Anlage 3 2021–2024** (nur Bild): Restlaufzeiten = Endbestand je Zeile, Zeilen = Summe je Spalte,
  Anfangs- und Endbestand = Bilanz Passiva 4.1–4.7 und Summe Verbindlichkeiten.

## Lücken und Quellbefunde

- JA 2024 Anlage 5 (S. 46–48) ist nur als Bild mit geringer Auflösung gedruckt (Ziffern 5/6/8 nicht sicher lesbar) und nicht erfasst.
- Es gibt keinen eigenen Abschluss 2020. Erfasst sind die Bilanz 2020 (Anlage 8) und der Rechenschaftsbericht 2020 (Ergebnis- und Finanzrechnung). Anlagen 3–5 gibt es nur für 2021.
- JA 2020/21 Bilanz S. 13, Pos. 3.4 (Rückstellungen unterlassene Instandhaltung): Für 31.12.2021 ist kein Betrag gedruckt.
  Summe Rückstellungen und die Vorjahresspalte JA 2022 ergeben 1.687.063,39 EUR.
- JA 2023 Anlage 5, Bauinvestitionen Teilhaushalt 9 (S. 44): Die gedruckte Summe 1.690.515,77 EUR passt nicht zu den 21 Maßnahmen (Summe 8.518.149,23 EUR).
- Druckbilder: JA 2023 Bilanz S. 12 „3.249.331.11“ und JA 2019 Anlage 5 S. 48 „24321,Q082209/06“.

Ablauf (Repo-Root): `python3 -I scripts/extract_ja.py` → `python3 -I scripts/extract_ja_anlagen.py`.
