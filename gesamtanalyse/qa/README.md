# qa/ – Formprüfung und Überwachung (T20.Q)

**Kernaussage:** Jede Lieferung unter `gesamtanalyse/` geht vor P durch die Formprüfung von T20.Q. Das Skript prüft die Prüfliste DOKUPRAXIS Abschnitt 4 maschinell, T20.Q entscheidet die Verdachtsfälle von Hand und hinterlässt Protokoll und PR-Kommentar. P merged erst danach; Zahlen prüft weiter nur P.

**Ablauf je PR**
1. `python3 -I gesamtanalyse/qa/ueberwache.py` – offene PRs mit Änderungen unter `gesamtanalyse/`, Protokoll vorhanden?
2. Im PR-Branch: `python3 -I gesamtanalyse/qa/pruefe_form.py --seit <Basis> --protokoll <PR> --kennung <Kennung>` (Basis = `origin/main`, solange ein PR auf einem anderen aufsetzt dessen Branch).
3. Handprüfung im Protokoll `protokolle/PR<nr>_<Kennung>.md` ausfüllen, Entscheidung: **bestanden** · **kleine Nachbesserung** (ohne erneute Prüfung) · **Nachbesserung** (erneute Prüfung).
4. Kurzer PR-Kommentar mit Ergebnis und Punkten; Protokolle kommen mit dem nächsten T20.Q-PR ins Repo.
5. `UEBERWACHUNG.md` nachführen. Bericht an T20 nur bei Aktivität oder Widerspruch.

**Regel 11 öffentliches Repo** (zusätzlich zur Prüfliste, Vorgabe 17.12.): keine Chat-Zitate, persönlichen Vermerke oder Namen von Gesprächspartnern unter `gesamtanalyse/`. Muster in `oeffentlich.csv`; geprüft werden alle Textdateien (`.md .csv .py .svg .json`). Einzeln: `pruefe_form.py --oeffentlich`.

**Stufen im Skript:** FEHLER = Regel sicher verletzt. PRÜFEN = maschineller Verdacht (Beleg, Wertung ohne Kennzeichen, Grafiktitel, Dubletten …), T20.Q entscheidet. Art je Datei: Steckbrief / Kurzsteckbrief (Kopf nach Vorlage), Dokument (Kapitel, Kopf nur id/teil/titel/status), Anhang/Arbeitsdatei (Tabellen erlaubt).

**Dateien**
| Datei | Zweck |
|---|---|
| `pruefe_form.py` | Formprüfung, `--stand` schreibt `FORMSTAND.md` (alle Dateien + Querschnitt Rechtsbindung/Ampel) |
| `test_pruefe_form.py`, `testfaelle/` | Regressionstest mit fiktiven Fällen (TH 99) |
| `oeffentlich.csv` | Muster für Regel 11 (Chat-Kennungen, Links, E-Mail, Namen) |
| `begriffe.csv` | falsche → richtige Begriffe (Text oder nur Überschrift) |
| `ueberwache.py` | offene PRs unter `gesamtanalyse/` und Protokollstand |
| `UEBERWACHUNG.md` | Statusampel der Pakete, offene PRs, wiederkehrende Fehler |
| `protokolle/` | ein Protokoll je geprüftem PR |

**Statusampel der Pakete:** grün = im Ablauf, keine offene Nachbesserung · gelb = Nachbesserung offen oder seit 1 Tag ohne Bewegung · rot = blockiert (Widerspruch zwischen Paketen, Grundsatzfrage an T20) oder seit 3 Tagen ohne Bewegung.
