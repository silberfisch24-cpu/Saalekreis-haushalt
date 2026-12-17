# Überwachung Gesamtanalyse

> T20.Q, Stand 17.12.2026, 15:09 Uhr. Ampel siehe `README.md`. Quelle offene PRs: `ueberwache.py`.

**Kernaussage:** Alle vier Lieferungen der Welle 1 sind formgeprüft und nachgebessert (#261, #262, #264; #260 ist Steuerung). Vor dem Merge müssen #261, #262 und #264 main nach #260 hereinmergen, sonst landen die Inventardateien mit Chat-Kennungen im öffentlichen Repo. Offen bei T20: IDs für Teil 0 und ob der Vorname des Auftraggebers in Texten stehen darf.

## Statusampel der Pakete

| Paket | PR | Ampel | Stand |
|---|---|---|---|
| T20 Grundgerüst | #260 | grün | bei P; Inventar entfernt; Regel 11: nur Prüfhinweise |
| T20.V Register | #261 | gelb | bestanden; vor Merge main hereinmergen (Inventardateien im Branch) |
| T20.0 Maßstab | #262 | gelb | bestanden; vor Merge main hereinmergen; Vorname des Auftraggebers in 2 Dateien → T20 |
| T20.I Punkteliste | #264 | gelb | kleine Nachbesserung: Generator nach werkzeuge/; ID-Abgleich Teil 0 → T20 |
| T20.Q Qualität | #263 | grün | Prüfskript inkl. Regel 11, Protokolle, Überwachung |
| T20.AB, T20.C, T20.D05 | – | – | Welle 2, noch nicht gestartet (T20.C wartet auf #258) |

## Offene Fragen an T20
1. IDs Teil 0: Punkteliste `0-01` bis `0-04` gegen Dateien `0-massstab`, `0-rechtsbindung`, `0-vertiefung`. Im Register steht Teil 0 sonst doppelt (7 Einträge).
2. Regel 11: Darf der Vorname des Auftraggebers in Texten stehen (z. B. in RECHTSBINDUNG.md und VERTIEFUNG.md)? Das Skript meldet ihn als Prüfhinweis.

Entschieden 17.12. (DOKUPRAXIS §5): Kapitel-Mindestkopf, eine Definitionstabelle je Dokument in Teil 0/Kapitelanfang, RECHTSBINDUNG.md führend, `quellenstand` optional, Hilfsskripte nach `werkzeuge/`. Neu: Regel 11 öffentliches Repo.

## Wiederkehrende Fehler
- Hilfsskripte neben den Inhalten (#262 in `grafiken/`, #264 in `01_inventar/`), 2×. Regel steht jetzt in DOKUPRAXIS §5, das Skript prüft `grafiken/`.
- Branches auf #260 aufgesetzt tragen alte Dateien mit, die #260 inzwischen entfernt hat (#261, #262). Vor jedem Merge main hereinmergen.
