# Überwachung Gesamtanalyse

> T20.Q, Stand 17.12.2026, 16:30 Uhr. Ampel siehe `README.md`. Quelle offene PRs: `ueberwache.py`.

**Kernaussage:** Welle 1 und Teil A/B (#266, #270) sind gemergt. Kapitelanfänge A/B (#275) und Register §6 (#273) haben die Formprüfung bestanden und liegen bei P; Teil C (#272) braucht eine kleine Nachbesserung am Kapitelanfang. Der Pilot Kultur (#268) wartet auf eine kleine Nachbesserung.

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
| T20.D05 Pilot Kultur | #268 | gelb | kleine Nachbesserung: Ampel Breitband, Personennamen, main-Merge, Kopf Kapitelanfang, lose Dateien TH05 |
| T20 Dokupraxis §6 | #269 | grün | geprüft, Prüfskript angepasst |
| T20.C Teil C | #272 | gelb | kleine Nachbesserung: Kapitelanfang umbenennen + Titel (§6, #277) |
| T20.AB Kapitelanfänge A/B | #275 | grün | bestanden |
| T20.V Register §6 | #273 | grün | bestanden |
| T20.Q Prüfskript §6 | #276 | grün | Kapitelanfänge aller Teile, lose Dateien |
| T20 Dokupraxis §6 Kapitelanfänge | #277 | grün | bestanden |

## Offene Fragen an T20
Keine. Entschieden 17.12. (#277): Kapitelanfänge aller Teile `00_kapitelanfang.md`, Titel „Teil X – …“, kein Diskussionspunkt.

Entschieden 17.12. (DOKUPRAXIS §5): Kapitel-Mindestkopf, eine Definitionstabelle je Dokument in Teil 0/Kapitelanfang, RECHTSBINDUNG.md führend, `quellenstand` optional, Hilfsskripte nach `werkzeuge/`. Neu: Regel 11 öffentliches Repo; Teil 0 = 0-01 MASSSTAB, 0-02 RECHTSBINDUNG, 0-03 VERTIEFUNG; Personennamen nur in Steuerungsdateien, nicht in Inhaltsdokumenten; „Projektchat“ als Quellenname ok.

## Wiederkehrende Fehler
- Personennamen in Inhaltsdokumenten (#262, #266, #268), 3×, meist als „Vorgabe <Name>“ in den Details. Prüfung läuft automatisch (Regel 11).
- Hilfsskripte neben den Inhalten (#262 in `grafiken/`, #264 in `01_inventar/`), 2×. Regel steht jetzt in DOKUPRAXIS §5, das Skript prüft `grafiken/`.
- Branches auf #260 aufgesetzt tragen alte Dateien mit, die #260 inzwischen entfernt hat (#261, #262). Vor jedem Merge main hereinmergen.
