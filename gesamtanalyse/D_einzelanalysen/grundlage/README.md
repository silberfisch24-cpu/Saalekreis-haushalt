# Datengrundlage für Teil D

Eine gemeinsame Tabelle für alle Einzelanalysen: eine Zeile je Produkt und Hebel. Tatsachen und Annahmen stehen in getrennten Dateien. Die Wirkung 2032 wird immer berechnet, nie eingetragen. Stand: vorläufig, noch keine Abnahme der Hebel.

**Neu rechnen:** `python3 -I gesamtanalyse/werkzeuge/erzeuge_d_grundlage.py` (unter einer Sekunde bis wenige Sekunden).

| Was ändert sich? | Datei |
|---|---|
| Steigerungsrate, Startjahr, Hebelwerte | `eingabe/annahmen.json` |
| Hebel, Prüfauftrag oder offene Frage je Produkt | `eingabe/hebel.csv` |
| Befund aus den Haushaltsunterlagen mit Seite | `eingabe/befunde.csv` |
| Einmaleffekt im Ist 2025 | `eingabe/bereinigungen.csv` |
| Zuordnung von Mengen zu Kosten | `eingabe/mengen.csv` |
| Gruppen und Hinweise für die Rangliste | `eingabe/rangliste_gruppen.csv` |
| Klinikum: Fakten aus den Haushaltsunterlagen | `eingabe/klinikum_fakten.csv` |
| Fallzahl und klärende Frage je Personal-Warnzeichen | `eingabe/fallzahlen.csv` |
| ÖPNV: Zahlungen, Kosten der PNVG, Ursachen, Bindung, Linie 5 | `eingabe/oepnv_*.csv`, `eingabe/pnvg_guv.csv` |

## Ergebnisse in `daten/`

- `hebeltabelle.csv`: Haupttabelle. Kosten, Zuschuss, Rechtsbindung, Treiber, Befunde, Hebel, Wirkung 2032, offene Frage.
- `wirkung.json`: Jahreswerte 2028–2032 je Hebel und Bereich, zum Einlesen für die Abschlussrechnung. Jede Zahl in Mio. EUR des jeweiligen Jahres.
- `obergrenze.csv`: rechnerische Wirkung 2032 je Bereich, vorläufig.
- `produkte_zeitreihe.csv`, `konten_zeitreihe.csv`: Ist 2020–2025, Ansatz 2026, Plan 2027–2030, in EUR. Belege mit Dokument und Seite je Jahr.
- `mengen.csv`, `menge_preis.csv`: gedruckte Kennzahlen und Zerlegung in Menge und Kosten je Einheit.
- `rangliste.csv`: alle Produkte nach zwei Kriterien. Erstens Zuschuss 2025 (was der Kreis selbst zahlt), zweitens Anstieg dieses Zuschusses 2020 bis 2025, beides in EUR. `beide_oben` = bei beidem unter den ersten 20. Einmaleffekte 2025 sind bereinigt, aufgeteilte Produkte stehen als Gruppe (Kennung `G-…`).
- `personal_signale.csv`: stark gestiegene Stellen oder Personalkosten als Warnzeichen, daneben Fallzahl und Fälle je Stelle. Ob eine Pflicht übererfüllt oder zu wenig erfüllt wird, steht dort als „offen“ mit einer klärenden Frage.
- `oepnv_zerlegung.csv`: Anstieg nach Geldgeber, Kosten der PNVG nach Posten, eigene Entscheidungen, Bindung der Verträge.

## Regeln

- Ist 2020 ist vorläufig (Entwurf HH 2022). Zuschuss = Zeile 25 nach interner Verrechnung.
- Vorgängerprodukte sind nach der Überleitung eingerechnet. Produkte ohne Nachfolger stehen in `wirkung.json` unter `ohne_nachfolger_2027`.
- Personal ist in keiner Wirkung enthalten, ausgenommen die übernommenen Werte aus TH 05 und Hilfen zur Erziehung. Abschreibungen sind nicht enthalten.
- Echte Pflicht: 0. Rechtsanspruch oder Verkehrsvertrag: Trenddämpfung. Übrige Pflicht mit Spielraum: 5 % und 10 % des eigenfinanzierten Blocks (vorläufig, dafür gibt es noch keine Regel). Freiwillig: Best Case 25 %.
- Der eigenfinanzierte Block ist der Aufwand ohne Personal und Abschreibungen, vermindert um den Anteil aus Zuwendungen und Erstattungen, höchstens der Zuschuss.
- Kultur und Hilfen zur Erziehung werden aus ihren Datendateien übernommen, nicht neu gerechnet.
- Mengen stammen aus den gedruckten Kennzahlen und sind nicht unabhängig geprüft.
- Befunde: [F] Tatsache aus der Quelle, [E] eigene Einstufung oder Rechnung.

## Vor der Übernahme in die Abschlussrechnung

- Die Wirkungen sind gegen den Trend je Produkt gerechnet. Die Szenarien rechnen den Trend je Teilhaushalt. Weil der ÖPNV hier linear statt prozentual wächst, ist seine Wirkung vorsichtiger als mit der Rate des Teilhaushalts Soziales.
- Die Best-Case-Kürzung der Kultur (25 % vom Rest) enthält Personal. Vor dem Addieren mit dem Querschnitt Personal ist diese Überschneidung abzuziehen.
- Die Werte sind eine rechnerische Obergrenze. Sie belegen noch nicht, dass eine Maßnahme umsetzbar ist.
