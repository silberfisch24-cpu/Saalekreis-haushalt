# Überwachung Gesamtanalyse

> T20.Q, Stand 17.12.2026, 15:06 Uhr. Ampel siehe `README.md`. Quelle offene PRs: `ueberwache.py`.

**Kernaussage:** Welle 1 ist fast vollständig geliefert, drei Lieferungen sind formgeprüft (#261, #262, #264). Die Grundsatzfragen hat T20 entschieden (DOKUPRAXIS §5). Offen sind nur kleine Nachbesserungen und die Frage, welche IDs für Teil 0 gelten.

## Statusampel der Pakete

| Paket | PR | Ampel | Stand |
|---|---|---|---|
| T20 Grundgerüst | #260 | grün | bei P; Steuerung, keine Formprüfung durch T20.Q |
| T20.V Register | #261 | gelb | Nachbesserung: Kapiteldokumente nach DOKUPRAXIS §5 (`protokolle/PR261_T20.V.md`) |
| T20.0 Maßstab | #262 | gelb | kleine Nachbesserung: Belege-Absatz, quellenstand-Werte, Generator nach werkzeuge/ |
| T20.I Punkteliste | #264 | gelb | kleine Nachbesserung: Generator nach werkzeuge/; ID-Abgleich Teil 0 mit #262 → T20 |
| T20.Q Qualität | #263 | grün | Prüfskript, Protokolle, Überwachung |
| T20.AB, T20.C, T20.D05 | – | – | Welle 2, noch nicht gestartet (T20.C wartet auf #258) |

## Offene Fragen an T20
1. IDs Teil 0: Punkteliste `0-01` bis `0-04` gegen Dateien `0-massstab`, `0-rechtsbindung`, `0-vertiefung`. Welche gelten?

Entschieden 17.12. (DOKUPRAXIS §5): Kapitel-Mindestkopf, eine Definitionstabelle je Dokument in Teil 0/Kapitelanfang, RECHTSBINDUNG.md führend, `quellenstand` optional, Hilfsskripte nach `werkzeuge/`.

## Wiederkehrende Fehler
- Hilfsskripte neben den Inhalten (#262 in `grafiken/`, #264 in `01_inventar/`), 2×. Regel steht jetzt in DOKUPRAXIS §5, das Skript prüft `grafiken/`.
