# T36 – Kita-Kosten vertieft analysieren: Status

**Stand 23.12.2026: angehalten.** Der Auftrag (Methode Zielpfad, Startjahr) wird berichtigt. Kein PR, T33-Tabelle unverändert.

**Gesichert (Arbeitsstand, nicht von P geprüft)**
- Eingaben mit Belegen: `gesamtanalyse/D_einzelanalysen/TH07/eingabe/kita_*.csv` (Kinder am 1. März 2018–2026, Pauschalen und Zahlungen, Bevölkerungsprognose bis 2032).
- Generator `gesamtanalyse/werkzeuge/erzeuge_d07_kita.py`, Ausgabe `TH07/daten/D07-KITA.json` und zwei Grafiken (Grafiken noch nicht angesehen).

**Methodenunabhängige Ergebnisse**
- Zuschuss 2020 → 2025: +2,9 Mio. EUR. Davon höhere Sätze der Kreispauschale +2,1, weniger Kinder −0,2, übernommene Elternbeiträge +0,6, geringere Landeszuweisung § 13a +0,3.
- 83 % des Zuschusses 2025 sind die gesetzliche Pauschale je Kind (§ 12a KiFöG). Satz × Kinder des Vorjahres trifft die Zahlungen 2021–2025 auf 0,6 %.
- Betreute Kinder 2026 bis 2031 rechnerisch −18 %. Die Finanzplanung ab 2028 bildet das nicht ab (Pauschale +3,5 % im Jahr).

**Hängt am berichtigten Auftrag**
- Vergleich mit dem Zielpfad (3,2 bis 4,2 %, Bezugsjahr) und die Wirkungen der Maßnahmen. Maßnahmen setzen im Modell schon erst ab 2028 an.

**Offen danach**
- Kapitel D07-KITA, Anhang AH-D07-KITA, Zeilen 36111 der T33-Tabelle, Prüflauf, PR.
- Frage an die Verwaltung: Gibt es eine Satzung nach § 12a Abs. 4 KiFöG oder ist sie geplant? Die Zahlungen bis 2025 passen zum Stichtag des Vorjahres.
- Kennung T36 fehlt in `01_KENNUNGEN.md` (Koordinator).
