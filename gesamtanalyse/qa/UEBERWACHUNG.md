# Überwachung Gesamtanalyse

> T20.Q, Stand 17.12.2026, 15:36 Uhr. Ampel siehe `README.md`. Quelle offene PRs: `ueberwache.py`.

**Kernaussage:** Welle 1 ist abgeschlossen: #260, #261, #262, #264 und #265 sind gemergt. Aus Welle 2 liegt Teil A/B vor (#266, 16 Punkte). Er hat die Formprüfung bestanden und liegt bei P. Der Pilot Kultur ist in Arbeit.

## Statusampel der Pakete

| Paket | PR | Ampel | Stand |
|---|---|---|---|
| T20 Grundgerüst | #260 | grün | gemergt (Squash), Inventar nur im Projektordner |
| T20.V Register | #261 | grün | gemergt |
| T20 Dokupraxis §5 | #265 | grün | gemergt |
| T20.0 Maßstab | #262 | grün | gemergt |
| T20.I Punkteliste | #264 | grün | gemergt |
| T20.Q Qualität | #263 | grün | Prüfskript inkl. Regel 11, Protokolle, Überwachung |
| T20.AB Teile A und B | #266 | grün | bestanden (837d592), bei P |
| T20.D05 Pilot Kultur | #268 | gelb | kleine Nachbesserung: Ampel Breitband, Personennamen, main-Merge |
| T20 Dokupraxis §6 | #269 | grün | geprüft, Prüfskript angepasst |
| T20.C | – | – | wartet auf #258 |

## Offene Fragen an T20
Keine.

Entschieden 17.12. (DOKUPRAXIS §5): Kapitel-Mindestkopf, eine Definitionstabelle je Dokument in Teil 0/Kapitelanfang, RECHTSBINDUNG.md führend, `quellenstand` optional, Hilfsskripte nach `werkzeuge/`. Neu: Regel 11 öffentliches Repo; Teil 0 = 0-01 MASSSTAB, 0-02 RECHTSBINDUNG, 0-03 VERTIEFUNG; Personennamen nur in Steuerungsdateien, nicht in Inhaltsdokumenten; „Projektchat“ als Quellenname ok.

## Wiederkehrende Fehler
- Personennamen in Inhaltsdokumenten (#262, #266, #268), 3×, meist als „Vorgabe <Name>“ in den Details. Prüfung läuft automatisch (Regel 11).
- Hilfsskripte neben den Inhalten (#262 in `grafiken/`, #264 in `01_inventar/`), 2×. Regel steht jetzt in DOKUPRAXIS §5, das Skript prüft `grafiken/`.
- Branches auf #260 aufgesetzt tragen alte Dateien mit, die #260 inzwischen entfernt hat (#261, #262). Vor jedem Merge main hereinmergen.
