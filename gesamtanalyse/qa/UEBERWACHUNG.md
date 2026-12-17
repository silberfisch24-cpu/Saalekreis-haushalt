# Überwachung Gesamtanalyse

> T20.Q, Stand 17.12.2026, 15:17 Uhr. Ampel siehe `README.md`. Quelle offene PRs: `ueberwache.py`.

**Kernaussage:** Welle 1 ist fast abgeschlossen: Maßstab (#262) und Punkteliste (#264) sind gemergt. Das Register (#261) wartet nur noch auf den main-Merge und einen Neulauf von register.py. Welle 2 (Pilot Kultur, Datenlage) läuft; Formprüfung, sobald PRs kommen.

## Statusampel der Pakete

| Paket | PR | Ampel | Stand |
|---|---|---|---|
| T20 Grundgerüst | #260 | grün | gemergt (Squash), Inventar nur im Projektordner |
| T20.V Register | #261 | gelb | bestanden; wartet auf main-Merge + register.py-Neulauf (nach #264) |
| T20.0 Maßstab | #262 | grün | gemergt |
| T20.I Punkteliste | #264 | grün | gemergt |
| T20.Q Qualität | #263 | grün | Prüfskript inkl. Regel 11, Protokolle, Überwachung |
| T20.D05 Pilot Kultur, T20.AB | – | grün | in Arbeit, noch kein PR |
| T20.C | – | – | wartet auf #258 |

## Offene Fragen an T20
Keine.

Entschieden 17.12. (DOKUPRAXIS §5): Kapitel-Mindestkopf, eine Definitionstabelle je Dokument in Teil 0/Kapitelanfang, RECHTSBINDUNG.md führend, `quellenstand` optional, Hilfsskripte nach `werkzeuge/`. Neu: Regel 11 öffentliches Repo; Teil 0 = 0-01 MASSSTAB, 0-02 RECHTSBINDUNG, 0-03 VERTIEFUNG; Personennamen nur in Steuerungsdateien, nicht in Inhaltsdokumenten; „Projektchat“ als Quellenname ok.

## Wiederkehrende Fehler
- Hilfsskripte neben den Inhalten (#262 in `grafiken/`, #264 in `01_inventar/`), 2×. Regel steht jetzt in DOKUPRAXIS §5, das Skript prüft `grafiken/`.
- Branches auf #260 aufgesetzt tragen alte Dateien mit, die #260 inzwischen entfernt hat (#261, #262). Vor jedem Merge main hereinmergen.
