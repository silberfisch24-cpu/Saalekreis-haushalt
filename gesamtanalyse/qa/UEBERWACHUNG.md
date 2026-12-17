# Überwachung Gesamtanalyse

> T20.Q, Stand 17.12.2026, 15:13 Uhr. Ampel siehe `README.md`. Quelle offene PRs: `ueberwache.py`.

**Kernaussage:** Alle vier Lieferungen der Welle 1 sind formgeprüft und nachgebessert (#261, #262, #264; #260 ist Steuerung). Alle drei Lieferungen sind bestanden und liegen bei P. Wer von #261 und #264 als Zweiter gemergt wird, muss main nachziehen und register.py neu laufen lassen. Die Grundsatzfragen sind entschieden, offen sind nur noch kleine Nachbesserungen.

## Statusampel der Pakete

| Paket | PR | Ampel | Stand |
|---|---|---|---|
| T20 Grundgerüst | #260 | grün | gemergt (Squash), Inventar nur im Projektordner |
| T20.V Register | #261 | grün | bestanden (a2a7fb9), bei P; Zweiter von #261/#264 zieht main nach + register.py |
| T20.0 Maßstab | #262 | grün | bestanden (3b5ca54), bei P |
| T20.I Punkteliste | #264 | grün | bestanden (2cf95b6), bei P |
| T20.Q Qualität | #263 | grün | Prüfskript inkl. Regel 11, Protokolle, Überwachung |
| T20.AB, T20.C, T20.D05 | – | – | Welle 2, noch nicht gestartet (T20.C wartet auf #258) |

## Offene Fragen an T20
Keine.

Entschieden 17.12. (DOKUPRAXIS §5): Kapitel-Mindestkopf, eine Definitionstabelle je Dokument in Teil 0/Kapitelanfang, RECHTSBINDUNG.md führend, `quellenstand` optional, Hilfsskripte nach `werkzeuge/`. Neu: Regel 11 öffentliches Repo; Teil 0 = 0-01 MASSSTAB, 0-02 RECHTSBINDUNG, 0-03 VERTIEFUNG; Personennamen nur in Steuerungsdateien, nicht in Inhaltsdokumenten; „Projektchat“ als Quellenname ok.

## Wiederkehrende Fehler
- Hilfsskripte neben den Inhalten (#262 in `grafiken/`, #264 in `01_inventar/`), 2×. Regel steht jetzt in DOKUPRAXIS §5, das Skript prüft `grafiken/`.
- Branches auf #260 aufgesetzt tragen alte Dateien mit, die #260 inzwischen entfernt hat (#261, #262). Vor jedem Merge main hereinmergen.
