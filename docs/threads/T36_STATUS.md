# STATUS T36 – Kita-Kosten vertieft analysieren (Teil D, TH 07, Produkt 36111)

**Stand 23.12.2026:** Sonderkapitel D07-KITA fertig, Status „vorläufig“. Zahlenprüfung durch P ohne Befund, Hinweise eingearbeitet (PR #400, gemergt).

## Ergebnis (vorläufig)
- Zuschuss Ist 2025 16,4 Mio. EUR, +21 % seit 2020. 83 % sind die gesetzliche Pauschale je Kind (§ 12a KiFöG); der Anstieg kommt aus höheren Sätzen, nicht aus mehr Kindern.
- Erwarteter Zuschuss 2032: 17,7 Mio. EUR, ohne Personal 16,3 (−0,2 % im Jahr ab Plan 2027). Grundlage ist die Kinderprognose aus dem Kita-Bedarfsplan 2027+ des Kreises. Reserve gegenüber dem Zielpfad (3,5 %, 19,5), ohne Personal: 3,2 Mio. EUR.
- Spanne ohne Personal: ungünstig 17,4 (Reserve 2,1), Prognose des Landes 15,8 (Reserve 3,7).
- Bedarfsplan: 13.003 Kinder auf 15.800 Plätzen; Entgeltverträge in 9 von 15 Kommunen veraltet, fehlend oder strittig. Auslastung und Schließungen treffen die Gemeinden, nicht den Zuschuss des Kreises.
- Angesetzte Maßnahmen: 0. Satzung nach § 12a Abs. 4 KiFöG nur als Möglichkeit gezeigt (2032 0,2 Mio. EUR), weil sie Kosten auf die Gemeinden verlagert.
- Abgleich Realszenario: Kita aus dem Block „Jugend ohne Personal“ herausgelöst verbessert 2032 um 2,2 Mio. EUR. Nicht mit der Reserve addieren.

## Dateien
- Kapitel `gesamtanalyse/D_einzelanalysen/TH07/D07-KITA_1`–`_4`, Anhang `gesamtanalyse/anhang/AH-D07-KITA_kindertagesbetreuung.md`
- Generator `gesamtanalyse/werkzeuge/erzeuge_d07_kita.py`, Eingaben `TH07/eingabe/kita_*.csv`, Daten `TH07/daten/D07-KITA.json`
- Tabelle Teil D: Zeilen 36111 in `grundlage/eingabe/befunde.csv` und `hebel.csv`

## Befunde für andere Threads
- T0: Kennung T36 fehlt in `01_KENNUNGEN.md`.
- T20: `register.py` lässt jetzt Anhangskennungen wie `AH-D07-KITA` zu. § 12a Abs. 4 KiFöG ergänzt die Rechtsgrundlagen zu 36111.
- T19: Jahrespfad ohne Personal 2027–2032 in `pfad_zuschussbedarf` (Regel B0), Abstand zum Trend in `abweichung_trend`. Daneben `produkte`, `erreichbares_wachstum` (Format D06-SOZ), `realszenario` in `D07-KITA.json`.

## Offen (Fragen an die Verwaltung)
- Hat der Saalekreis eine Satzung nach § 12a Abs. 4 KiFöG? Öffentlich nicht gefunden, kein Beweis des Fehlens.
- Elternbeiträge je Gemeinde, Rückforderungen und digitale Verfahren: keine veröffentlichten Daten.
