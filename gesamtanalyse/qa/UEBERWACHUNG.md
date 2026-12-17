# Überwachung Gesamtanalyse

> T20.Q, Stand 17.12.2026, 15:04 Uhr. Ampel siehe `README.md`. Quelle offene PRs: `ueberwache.py`.

**Kernaussage:** Welle 1 läuft. Zwei Lieferungen sind formgeprüft (#261, #262). Sie widersprechen sich beim Register: `register.py` hält die Teil-0-Dokumente für fehlerhafte Steckbriefe. T20 entscheidet, dann können beide gemergt werden.

## Statusampel der Pakete

| Paket | PR | Ampel | Stand |
|---|---|---|---|
| T20 Grundgerüst | #260 | grün | bei P; Steuerung, keine Formprüfung durch T20.Q |
| T20.V Register | #261 | rot | Nachbesserung: Kapiteldokumente vom Steckbrief unterscheiden (`protokolle/PR261_T20.V.md`) |
| T20.0 Maßstab | #262 | gelb | kleine Nachbesserung RECHTSBINDUNG.md; offene Tabelle als Ausnahme → T20 (`protokolle/PR262_T20.0.md`) |
| T20.I Punkteliste | – | grün | in Arbeit, noch kein PR |
| T20.Q Qualität | dieser PR | grün | Prüfskript, Protokolle, Überwachung |
| T20.AB, T20.C, T20.D05 | – | – | Welle 2, noch nicht gestartet (T20.C wartet auf #258) |

## Offene Fragen an T20
1. Kapiteldokumente (Teil 0, A–C, E ohne Steckbriefkopf): eigener Mindestkopf `id, teil, titel, status` – in VORLAGE oder DOKUPRAXIS festhalten?
2. Definitionstabellen als Ausnahme von Regel 4 zulassen (RECHTSBINDUNG.md)?
3. Rechtsbindungsdefinition steht doppelt (DOKUPRAXIS §3 und `0_massstab/RECHTSBINDUNG.md`) – eine Stelle führen, die andere verweisen.
4. `quellenstand` (Teil 0) als optionales Kopffeld in die Vorlage aufnehmen?

## Wiederkehrende Fehler
Noch keine (erst 2 Lieferungen).
