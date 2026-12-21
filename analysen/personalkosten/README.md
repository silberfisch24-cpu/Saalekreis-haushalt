# T25 – Personalkosten: Stellschrauben modellieren

Modell: `P = Σ_g N_g · E_g · σ_g · (1 + a) + B + X − R` (besetzte VZÄ je Entgeltgruppe × Tabellenentgelt × Stufenfaktor ×
Arbeitgeberanteile, dazu Beamte/Versorgung, weiche Stellen/Honorare, Planabschläge). Konzept und Fragenkatalog: Projektordner `t25/`.

| Datei | Inhalt |
|---|---|
| `parameter.csv` | Tarifschritte, Versorgungsumlage, Schätzwerte; je Wert Quelle und Art (F Fakt, W Web-Suchauszug, S Schätzung) |
| `daten/tarif_jahresmittel_2020-2026.csv` | TVöD-VKA- und SuE-Tabellen, Jahresmittel je Gruppe und Stufe (T25.R, Projektordner t25/quellen/tarif/) |
| `stellenplan/` | Stellenplan je Entgeltgruppe 2019–2027 (T25.1) |
| `modell.py` | Tarifindex, Sachkonten, Gruppenmix, Zerlegung 2021→2025, Stellschrauben → `out/` |
| `out/ERGEBNIS.md` | automatisch erzeugte Ergebnistabellen |
| `daten/besoldung_lsa_A_jahresmittel_2020-2026.csv` | Besoldung A Sachsen-Anhalt, Jahresmittel je Gruppe und Stufe (T25.R, Projektordner t25/quellen/besoldung/) |
| `erweiterung.py` | Beamte und Versorgungsumlage, weiche Stellen (Fristende), Wirkung der Stellschrauben bis 2032 → `out/`, `out/ERGEBNIS_ERWEITERUNG.md` |
| `bericht.py` → `BERICHT.md`, `grafiken/` | Bericht mit Kernaussage und zwei Grafiken, Zahlen nur aus `out/` |

Aufruf (Repo-Root): `python3 -I analysen/personalkosten/modell.py`, `python3 -I analysen/personalkosten/erweiterung.py`, dann `python3 -I analysen/personalkosten/bericht.py`.


**Stand (vorläufig):** Tarif aus den Originaltabellen (T25.R); Referenzstufe 3, Gegenrechnung Stufe 6. Die Zerlegung ist logarithmisch: Die Anteile
addieren sich zu 100 %, der Rest (Stufen netto, weiche Stellen, Musikschule, Höhergruppierung je Person) ist ausgewiesen.

- `stellenentwicklung.py`: Stellen je Teilhaushalt, Amt und Produkt 2020–2025 (Ausblick 2027) aus den Teilstellenplänen (T4), Umgliederungen getrennt, dauerhaft unbesetzte Stellen 2023–2026; schreibt `out/stellen_*.csv`. Läuft nach `erweiterung.py`, vor `bericht.py`.
