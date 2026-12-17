# Erfahrungen aus dem Piloten Kultur (T20.D05) – für Vorlage und Dokupraxis

> An T20. Stand 17.12.2026. Vorschläge, keine Änderung an `00_steuerung/` (Pfad T20).

## Kernaussage
Die Vorlage trägt: Alle zehn Steckbriefe passen auf eine Seite bzw. eine halbe Seite und bestehen die Formprüfung von T20.Q ohne Fehler. Offen sind vor allem eine einheitliche **Hebelregel** und eine **Ampelregel** für alle Pakete; ohne sie rechnet und bewertet jedes Paket anders. Die übrigen Punkte sind kleine Anpassungen an Vorlage, Prüfskript und Register.

## Zur Entscheidung (T20, ggf. Auftraggeber)
1. **Hebelregel für alle Pakete.** Im Piloten: realistisch = die Szenario-Vorgabe des Auftraggebers (Entgelte Musikschulen 50 %, Museen und Burg 15 %, fünf Stufen ab 2028, wie T19 H2), sonst 0; Best Case = zusätzlich 25 % des verbleibenden Zuschussbedarfs (T19 H1), außer wo nichts gestaltbar ist (Breitband: nur Abschreibungen). Für Pflichtaufgaben braucht es eine eigene Regel (z. B. Fallkosten auf Ist 2025, T13).
2. **Ampelregel.** Im Piloten von Hand [E]: rot = Bedarf steigt deutlich und eine Entscheidung steht an oder die Kennzahlen sind nicht belastbar (Musikschule Merseburg, Burg); gelb = Hebel ab 0,25 Mio. EUR oder offene Fragen; grün = kein Hebel. Vorschlag: so in DOKUPRAXIS §3 aufnehmen.
3. **Hebel voll wirksam.** Der Kopf kennt nur `hebel_ab`. Bei gestuften Hebeln (fünf Stufen) fehlt das Jahr der vollen Wirkung. Vorschlag: optionales Kopffeld `hebel_voll` (im Piloten 2032; steht in `daten/<id>.json`).

## Vorlage und Dokupraxis
- **Beispiel in `VORLAGE_Steckbrief.md`:** nennt die Musikschule „Pflicht mit Spielraum“, `0_massstab/RECHTSBINDUNG.md` dagegen „freiwillig“ (§ 2 MSG LSA). Beispiel angleichen.
- **Kapitelanfang in Teil D:** DOKUPRAXIS §5 nennt keinen Kopf für Teil D außer Steckbriefen. Der Pilot führt den Kapitelanfang ohne YAML-Kopf (`00_kapitelanfang.md`), sonst verlangt das Prüfskript den vollen Steckbriefkopf. Vorschlag: Kapitelanfang D mit Mindestkopf und Ausnahme in `pruefe_form.py`/`register.py`.
- **Sammelzeile:** Die Vorlage sagt nicht, wo sie steht. Im Piloten unter „Weitere Details“ des Kapitelanfangs, Daten in `daten/D05-REST.json`.
- **Zahlen nur einmal:** Kopf und Grafik lesen die Datendatei; die Zahlen im Text sind aus ihr übertragen. Ein Platzhalter-Mechanismus (`{zb_2027}`) wäre strenger, macht die Quelldatei aber für P schwerer lesbar. Vorschlag: so lassen, P prüft Text gegen `daten/*.json`.
- **Ist 2020 und 2022 fehlen auf Produktebene** (HH 2022 und HH 2024 nur Budgetebene in der DB). Jede Zeitreihe in Teil D hat diese Lücke; einmal in Teil A erklären, nicht je Steckbrief.
- **Gebäudeunterhalt ab 2027 im Immobilienmanagement:** betrifft alle Produkte mit eigenen Gebäuden (Schulen, Museen, Musikschulen). Gehört als Querschnittsbefund nach Teil E; die Steckbriefe verweisen nur.

## Prüfskript und Register (T20.Q, T20.V)
- Regel 9 meldet Textgleichheit bei festen Bausteinen der Vorlage („Best Case zusätzlich …“, Überschriften der Details). Vorschlag: Vorlagentexte und Details aus dem Dublettenvergleich ausnehmen.
- `ERFAHRUNGEN.md` ist eine Arbeitsdatei; Vorschlag: in die Liste der Arbeitsdateien (`ARBEITSDATEI`) aufnehmen.
- `scripts/pruefen.py`: Der Drift-Fingerabdruck umfasst nur `analysen/` und `data/`. Der neue Generator ist in `GENERATOREN` eingetragen; damit Drift greift, `gesamtanalyse/` in den Fingerabdruck aufnehmen.

## Layout (PDF)
- Steckbrief = genau eine Seite gelingt mit 9,6 pt Text, einer Grafik und drei Spalten Befund · Fragen · Chancen. Mehr als drei Befunde oder eine zweite Grafik sprengen die Seite.
- Kurzsteckbriefe stehen zu zweit auf einer Seite.
- Pfadangaben im sichtbaren Text (`0_massstab/MASSSTAB.md`) stören im PDF. Der Generator verschiebt die Maßstab-Zeile in die Fußzeile; Pfade im übrigen Text sollten im sichtbaren Teil vermieden werden.
- Schriften liegen in `werkzeuge/schriften/` (IBM Plex, SIL Open Font License), damit das PDF ohne Netz gleich aussieht.
