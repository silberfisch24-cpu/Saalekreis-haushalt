# T25 – Personalkosten: Stellschrauben modellieren

Modell: `P = Σ_g N_g · E_g · σ_g · (1 + a) + B + X − R` (besetzte VZÄ je Entgeltgruppe × Tabellenentgelt × Stufenfaktor ×
Arbeitgeberanteile, dazu Beamte/Versorgung, weiche Stellen/Honorare, Planabschläge). Konzept und Fragenkatalog: Projektordner `t25/`.

| Datei | Inhalt |
|---|---|
| `parameter.csv` | Tarifschritte, Versorgungsumlage, Schätzwerte; je Wert Quelle und Art (F Fakt, W Web-Suchauszug, S Schätzung) |
| `daten/tarif_jahresmittel_2020-2026.csv` | TVöD-VKA- und SuE-Tabellen, Jahresmittel je Gruppe und Stufe (T25.R, Projektordner t25/quellen/tarif/) |
| `daten/entgeltgruppen_vorlaeufig.py` | vorläufige Erfassung Stellenplan Teil B je Entgeltgruppe 2021–2027 (wird durch T25.1 `stellenplan/out/entgeltgruppen.csv` ersetzt) |
| `modell.py` | Tarifindex, Sachkonten, Gruppenmix, Zerlegung 2021→2025, Stellschrauben → `out/` |
| `out/ERGEBNIS.md` | automatisch erzeugte Ergebnistabellen |
| `bericht.py` → `BERICHT.md`, `grafiken/` | Bericht mit Kernaussage und zwei Grafiken, Zahlen nur aus `out/` |

Aufruf: `python3 -I analysen/personalkosten/daten/entgeltgruppen_vorlaeufig.py` und `python3 -I analysen/personalkosten/modell.py`.

**Stand (vorläufig):** Tarif aus den Originaltabellen (T25.R); Referenzstufe 3, Gegenrechnung Stufe 6. Die Zerlegung ist logarithmisch: Die Anteile
addieren sich zu 100 %, der Rest (Stufen netto, weiche Stellen, Musikschule, Höhergruppierung je Person) ist ausgewiesen.
