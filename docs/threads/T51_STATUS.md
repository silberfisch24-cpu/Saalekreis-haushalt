# STATUS T51 – Verwaltung und Digitalisierung vertieft analysieren (Teil D, TH 01/02/09)

**Stand 23.12.2026:** Sonderkapitel D01-VERW mit Anhang fertig, Status „vorläufig“. PR #424 gemergt; Nachtrag (Trendregel B0, Hinweise der Zahlenprüfung) als eigener PR.

## Ergebnis (vorläufig)
- 17 Produkte (ohne 11171, 11172, 57311). Zuschuss Ist 2025 17,3 Mio. EUR, +30 % seit 2020; 80 % des Anstiegs sind Personal.
- Pfad ohne Personal: Plan 2027 7,61; 2032 8,87 (3,1 % im Jahr), realistisch = Best Case; ungünstig 10,6 (7,0 %). Angesetzte Maßnahmen: 0.
- Trend nach B0 (Plan 2027 plus fünf Jahre Ist-Steigung) 2032 8,54; Pfad 8,87, Rest +0,33 `fortschreibung`. Hinweis `plan_niveau` 2,89 geht nicht in die Summe ein. Spanne IT: Ausgleichskurve 8,02 statt 6,53.
- Zielpfad 2032 9,04: Reserve 0,17. Bleiben die drei Posten, die nur die Finanzplanung 2028 senkt, dauerhaft, ist sie aufgebraucht.
- Sprung Ist 2025 → Plan 2027 (+9,1): 4,1 sind Verlagerungen (Versorgung der Beamten 2,2; Personal Schul-IT 1,2; Fachverfahren 0,6). IT ohne Personal +2,2, übriges Personal +1,8, übrige Sachkosten +1,1.
- 11141: kein echter Anstieg. Konto 502100 ist 2027 gesammelt veranschlagt (+2,7), die übrigen Produkte sinken um 2,4.
- IT: Ist 2023–2025 im Schnitt 0,9 Mio. EUR im Jahr unter Ansatz. Befund ohne Betrag (B4).

## Dateien
- Kapitel `gesamtanalyse/D_einzelanalysen/TH01/D01-VERW_1`–`_4`, Anhang `gesamtanalyse/anhang/AH-D01-VERW_verwaltung.md`
- Generator `gesamtanalyse/werkzeuge/erzeuge_d01_verw.py`, Eingaben `TH01/eingabe/`, Daten `TH01/daten/D01-VERW.json`; Quellen von T34: Projektordner `t34/verwaltung/` (QUELLEN.md)
- Tabelle Teil D: Zeilen 11161 und 11141 in `grundlage/eingabe/hebel.csv` und `befunde.csv`

## Befunde für andere Threads
- T19/T20: Miete und Wartung der Fachverfahren (Konten 523107, 523108, 525507, 525508) sind nur bei 11161 geplant, aber in den Fachämtern gebucht (Ist 2025 1,08 Mio. EUR). Vergleiche Plan gegen Ist je Produkt sind an dieser Stelle verzerrt.
- T20: Kapitelpfad `TH01/daten/D01-VERW.json` in die Annahmen aufnehmen.
- T19: 25 % auf 11114 und 11183 zählen im Sparbündel, nicht im Kapitelpfad.
- T25: Organisationsuntersuchung (2025 nicht begonnen, 2027 350 TEUR neu), digitale Akte und Schul-IT-Personal (24322 → 11161) sind Personalthemen; hier ohne Betrag genannt.
- T26/T31: Neubau Rechenzentrum (3,5 Mio. EUR) und zweiter Standort (0,83) ohne Kostenvergleich im Haushalt; Betriebskosten danach fehlen.

## Offen
- Kosten, Umfang und Zeitplan der Organisationsuntersuchung sowie erwartete Einsparungen der Digitalisierung sind nicht veröffentlicht (Fragen an die Verwaltung).
- Die von der Verwaltung genannten 900 TEUR „Einsparung“ bei IT-Verträgen sind Ansatz minus Ergebnis; nicht als Maßnahme verwenden.
- Vergleich: IT Burgenlandkreis (Ansatz 2026) wäre ein Kandidat zur Freigabe durch P.
