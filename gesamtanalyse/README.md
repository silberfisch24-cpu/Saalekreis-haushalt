# Gesamtanalyse Haushaltskonsolidierung

> Grundlage für das Gespräch mit der Kreisverwaltung zur Konsolidierung (HH 2028, Ziel 2028–2032).
> Konzept freigegeben von Christian am 17.12.2026. Struktur verwaltet T20.V; Steuerung T20.

**Einstieg:** `00_steuerung/KONZEPT.md` (was und warum) · `00_steuerung/DOKUPRAXIS.md` (wie geschrieben und gestaltet wird) · `00_steuerung/AUFTRAEGE.md` (wer was macht) · `register/punkte.csv` (alle Punkte mit Status).

| Ordner | Inhalt | Thread |
|---|---|---|
| `00_steuerung/` | Konzept, Dokupraxis, Vorlagen, Aufträge, Rohliste | T20 |
| `01_inventar/` | Punkteliste, Abgleich (Inventar G0–G6 nur im Projektordner) | T20.I |
| `0_einleitung/1_…` – `6_…` | Teile 1–6: Problemstellung bis Annahmen bis 2032 (ersetzt Teil 0) | T20 |
| `0_massstab/` | Teil 0 (bis Umzug nach 3 und 5) | T20.0 |
| `A_datenlage/` `B_gesamtlage/` | Teile A, B | T20.AB |
| `C_risiken_szenarien/` | Teil C | T20.C |
| `D_einzelanalysen/THxx/` | Steckbriefe je Produkt | T20.Dxx |
| `E_querschnitt/` | Teil E, Maßnahmen, Fragen | T20.E |
| `anhang/` | Anhänge AH-01 … (DOKUPRAXIS §8) | je Thread |
| `F_gesamtdokument/` | Gesamtdokument und Kurzfassung | T20 |
| `register/` | Register, nach jedem Merge automatisch erzeugt (nicht von Hand, nicht in PRs) | T20.V |
| `qa/` | Prüfprotokolle, Überwachung | T20.Q |
| `werkzeuge/` | Register-, Grafik-, Seitengenerator | T20.V / Pilot |

**Ablauf:** Lieferung im eigenen Ordner → PR → T20.Q (Form) → P (Zahlen, Merge) → T20.V (Register).

**Namensregeln (T20.V prüft):**
- Steckbrief Teil D: `D_einzelanalysen/THxx/<Produktnr>_<kurzname>.md` (Kleinbuchstaben, ohne Umlaute), Kopf nach `00_steuerung/VORLAGE_Steckbrief.md`, `id` eindeutig (z. B. `D05-26311`). Sonderkapitel (A5): `seitentyp: sonderkapitel`, id `Dxx-<KÜRZEL>`.
- Daten: `…/daten/<id>.json` · Grafiken: `…/grafiken/<id>_<n>.svg` (neben dem Steckbrief).
- Kapiteldokumente der Teile 0, A–C, E, F im eigenen Ordner, Mindestkopf `id, teil, titel, status` (DOKUPRAXIS §5).
- Kapitelanfang: `00_kapitelanfang.md`, id `A-00` usw. bzw. `Dxx-00` in `THxx/`; zählt nicht als Punkt. Sammelzeile `Dxx-REST` darin, Daten `daten/Dxx-REST.json`, Kapiteldaten `daten/Dxx-kapitel.json`.
- In `THxx/` nur `.md`; weitere Daten in `daten/` mit Präfix `Dxx-`, nur Bilder in `grafiken/`, Skripte in `werkzeuge/`.

**Register:** `python3 -I gesamtanalyse/werkzeuge/register.py` liest alle Dokumentköpfe und die Planliste `01_inventar/punkteliste.csv` und schreibt `register/punkte.csv`, `fragen.csv`, `STAND.md`. Das macht nach jedem Merge die Action „Register“ auf main; PRs committen `register/*` nicht mit. `--pruefen`: Exit 1 bei Form-/Ablagefehlern. Selbsttest: `werkzeuge/test_register.py`.

**Grafiken:** alle Generatoren zeichnen mit `werkzeuge/grafik.py` (Atlasfarben, Ist durchgezogen/Plan gestrichelt, Lücken bleiben Lücken). Selbsttest: `werkzeuge/test_grafik.py`.

**Stand:** siehe `register/STAND.md` (Zählung, Fehler, Hinweise).
