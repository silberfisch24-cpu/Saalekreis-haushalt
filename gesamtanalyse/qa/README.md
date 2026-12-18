# qa/ – Formprüfung und Überwachung (T20.Q)

**Kernaussage:** In der Aufbauphase (Schalter `AUFBAUPHASE` in `pruefe_form.py`) meldet die Formprüfung nur Hinweise; blockierend sind allein Regel 11 und das Gate (Drift). Es gilt DOKUPRAXIS §9 „QA leicht, Logik zuerst“: T20.Q prüft Logik der Argumentation, Nachvollziehbarkeit (Herkunft und Kennzeichen vorhanden, nicht nachgerechnet) und Konsistenz zwischen den Teilen. Blockierend sind nur ein rotes Gate, Regel 11 und erkennbare Widersprüche. Formhinweise sammelt `ENDREDAKTION.md`, ohne Nachbesserungsauftrag; Detail- und Abnahmeprüfung erst nach Abnahme Teil D.

**Ablauf je PR (Aufbauphase)**
1. Reine Form-/Fußnoten-PRs ohne neue Aussagen: grünes Gate genügt, keine Prüfung durch T20.Q.
2. PRs mit neuen Aussagen: Lesen auf Logik und Konsistenz zu den anderen Teilen (gleiche Zahl, gleicher Begriff, gleiches Kürzel). `pruefe_form.py` nur als Hilfe; seine FEHLER blockieren nur bei Regel 11.
3. Ein Satz als PR-Kommentar („T20.Q: keine Einwände“ oder der Widerspruch). Keine Protokolldatei je PR.
4. Formhinweise (Wortzahl, Fußnotenform, Layout, Pfade) eine Zeile in `ENDREDAKTION.md`, kein Auftrag an die Threads.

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
| `protokolle/` | Protokolle bis 17.12.2026 (seither nur PR-Kommentar, §9) |
| `ENDREDAKTION.md` | Sammelliste Formhinweise für die Endredaktion |

**Statusampel der Pakete:** grün = im Ablauf, keine offene Nachbesserung · gelb = Nachbesserung offen oder seit 1 Tag ohne Bewegung · rot = blockiert (Widerspruch zwischen Paketen, Grundsatzfrage an T20) oder seit 3 Tagen ohne Bewegung.
