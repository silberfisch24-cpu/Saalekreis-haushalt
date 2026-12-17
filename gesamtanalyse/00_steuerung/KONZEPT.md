# Gesamtanalyse Haushaltskonsolidierung – Konzept (freigegeben)

Stand 17.12.2026, T20. **Freigegeben von Christian am 17.12.2026, 14:53 Uhr.** Ersetzt v1. Neu gegenüber v1: **Teil 0 „Maßstab“ vorn** (Abschnitt 3), **Dokupraxis** (Abschnitt 6), **Look and Feel des Gesamtdokuments** (Abschnitt 7).

## 1 Ziel

Eine belegte, Punkt für Punkt geprüfte Grundlage für das Gespräch mit der Kreisverwaltung über die Haushaltskonsolidierung (Konsolidierungskonzept zum HH 2028, Zielhorizont 2028–2032). Je Punkt: **Befund, Fragen, Chancen** (Best Case). Kein Termin, Qualität vor Tempo. **Leitsatz: KISS. Mehr ist nicht besser. Eine gute Grafik schlägt eine Tabelle.**

## 2 Festgelegte Grundsätze (Christian, 17.12.)

| Thema | Festlegung |
|---|---|
| Aufbau | Teil 0 Maßstab, Teile A–E, Gesamtdokument mit Kurzfassung |
| Rechtsbindung | **echte Pflicht** (Ob und Umfang fest, 1:1 durchgereicht; = E-010) / **Pflicht mit Spielraum** (Art, Standard, Menge gestaltbar) / **freiwillig**. Unser Verständnis steht je Kapitel vorn. |
| Auswahl | ab 1 Mio. EUR Zuschussbedarf voller Steckbrief, 0,25–1 Mio. Kurzsteckbrief, Rest Sammelzeile |
| Je Punkt | Befund · Fragen · Chancen |
| Zusätzlich | Beteiligungen und Klinikum eigener Punkt; Abfall nur Vermerk (HH-neutral) |
| Quellen | alle 43 Threads und gemergten Analysen; Zahlen nur aus DB oder Original mit Seite |

## 3 Aufbau

| Teil | Inhalt | Grundlage |
|---|---|---|
| **0 Maßstab** | Was Konsolidierung erfolgreich macht (andere Kreise), Good-Governance-Regeln, Jugendhilfe-Konzepte; daraus unsere **Prüfmaßstäbe**, auf die jeder Steckbrief verweist | T16, T17, T18 (heute nur Suchauszüge; Vertiefung, sobald Christians PC online ist: LRH LSA Kommunalbericht 2024, MI-Hinweise HKK, Stendal, SRH 2024) |
| A Datenlage | HH 2020–2027, JA 2019–2024, Lücken, Begriffe, Verfahren | DB, Vorjahre-Bestand, QA-Analyse |
| B Gesamtlage | Defizit, Eigenkapital/Überschuldung, Liquidität, Planungstreue, Langfristlinien | T9, T10, T13, T15 |
| C Risiken und Szenarien | Leuna/Kreisumlage/FAG, Jugendhilfe, Personal, Konnexität; Ausgleichspfad, Best Case | T7, T3, T4, T12, T19 |
| D Einzelanalysen (Kern) | je Teilhaushalt, dann jedes Defizitprodukt nach Steckbrief | Atlas, T5, T13, T14, Texte 2020–2027 |
| E Querschnitt und Synthese | Personal, freiwillige Leistungen, Gebühren, Gebäude, Steuerung, Beteiligungen/Klinikum; Maßnahmenliste, Fragenliste | T4, T5, T16–T19, Beteiligungsbericht 2025 |

**Steckbrief (voll, 8 Schritte):** 1 Aufgabe und Rechtsbindung · 2 Zahlen Ist 2020–2025 und Plan bis 2030, Menge/Preis · 3 Planungsqualität · 4 Verwaltungstext gegen Zahlen · 5 Vergleich · 6 Hebel realistisch / Best Case · 7 Prüfung gegen Maßstab Teil 0 · 8 Befund, Fragen, Chancen, Ampel. **Kurzsteckbrief:** 1, 2, 6, 8.
Umfang Teil D: 44 volle + 66 Kurzsteckbriefe (Plan 2027, Zeile 25 [R], vor Verwendung durch P gegenprüfen).

## 4 Thread-System „T20“

| Kennung | Rolle | Dauer |
|---|---|---|
| **T20 – Steuerung** | Konzept, Verfahren, Vorlagen, Punkteliste, Aufträge an den Koordinator, Zusammenführung | dauerhaft |
| **T20.V – Ablage und Register** | verwaltet den Hauptordner `gesamtanalyse/`; einziger Schreiber von Struktur, README und Register | dauerhaft |
| **T20.Q – Qualität und Überwachung** | prüft jede Lieferung gegen Vorlage und Dokupraxis (Aufbau, Länge, Begriffe, Einstufung, Belege, Grafik statt Tabelle, Layout), führt die Statusampel, Bericht an T20 nur bei Aktivität | dauerhaft |
| **P – Prüfung (bestehend)** | Zahlen gegen DB/Original, Merge | dauerhaft |
| **T20.0 – Maßstab** | Teil 0 aus T16–T18 verdichten (jetzt), Volltexte vertiefen (wenn PC online) | einmalig + Vertiefung |
| T20.I – Punkteliste | Inventar aller Threads liegt vor (G0–G6 von T19, nur im Projektordner `/mnt/project-files/gesamtanalyse/`); daraus endgültige Punkteliste `register/punkte.csv` mit Zuordnung zu Teil und Paket | einmalig |
| T20.AB / T20.C | Teile A/B; Teil C nach Merge von PR #258 (T19) | einmalig |
| T20.D05 – Pilot Kultur | erster Steckbriefsatz TH 05 **inkl. Layout-Muster**, Abnahme durch Christian | einmalig |
| T20.D07 / D06 / D04 / D01-03 / D08-09 | erst nach Pilot-Abnahme, höchstens 3 gleichzeitig | einmalig |
| T20.E – Querschnitt und Beteiligungen | Teil E inkl. Klinikum | einmalig |

**Ablauf je Lieferung:** Arbeits-Thread schreibt nur im eigenen Unterordner → PR → T20.Q (Form) → P (Zahlen, Merge) → T20.V (Register) → T20 sammelt Abnahmepunkte für Christian.

## 5 Ordner im Repo

```
gesamtanalyse/                 Hauptordner (Struktur: T20.V)
  README.md                    Einstieg, Stand (≤ 3 KB)
  00_steuerung/                KONZEPT, DOKUPRAXIS, VORLAGE_Steckbrief(_kurz), ENTSCHEIDUNGEN, STATUS
  0_massstab/  A_datenlage/  B_gesamtlage/  C_risiken_szenarien/
  D_einzelanalysen/TH01 … TH09/  je Produkt <Produktnr>_<kurzname>.md + daten/<id>.json
  E_querschnitt/               Themen, massnahmen.csv, fragen_verwaltung.csv
  F_gesamtdokument/            Zusammenführung, Kurzfassung
  register/                    punkte.csv (automatisch aus den Steckbrief-Köpfen erzeugt)
  qa/                          Prüfprotokolle T20.Q
  werkzeuge/                   Abfragen, Grafik- und Registergenerator
```

## 6–7 Dokupraxis und Look and Feel

Siehe `DOKUPRAXIS.md` (verbindlich für alle Lieferungen).

## 8 Reihenfolge

1. Freigabe dieses Konzepts.
2. T20 legt Ordner, Dokupraxis und Vorlagen an (erledigt). Start T20.V, T20.Q, T20.0 Maßstab, T20.I Punkteliste.
3. Pilot T20.D05 Kultur mit Layout-Muster → Abnahme durch Christian.
4. A/B und C (nach Merge #258), dann D-Pakete in Wellen zu höchstens 3, dann E.
5. Gesamtdokument und Kurzfassung, Abschlussprüfung P, danach Übernahme in den Atlas (Bereich „Konsolidierung“). Teil 0 wird vertieft, sobald der PC online ist.

## 9 Diskussionspunkte

Rohliste: `PUNKTE_ROH.md`. Verbindlich ist das Register `register/punkte.csv` (T20.I).
