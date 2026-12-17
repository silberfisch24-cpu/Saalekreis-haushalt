# Vorschlag: Prüf-Gate deckt gesamtanalyse/ ab

> T20.Q, 17.12.2026, Auftrag T20. Umsetzung in `scripts/pruefen.py` durch P oder T2; fertiger Patch: `pruefen_gesamtanalyse.patch` (gegen main nach #260).

**Kernaussage:** Generatoren und Prüfwerkzeuge unter `gesamtanalyse/` laufen bisher an der Drift-Prüfung vorbei. Mit 4 kleinen Änderungen prüft das Gate sie mit und hält zusätzlich Chat-Kennungen aus dem öffentlichen Repo fern. Erprobt auf main + #261, #262, #264, #263: alle neuen Stufen grün. Mit den alten Inventardateien schlägt Regel 11 an, so wie sie soll.

**Änderungen**
1. `GENERATOREN` um `gesamtanalyse/werkzeuge/erzeuge_punkteliste.py`, `erzeuge_0-01_1.py` und `register.py` ergänzen (register.py zuletzt). Den Seitengenerator des Piloten D05 trägt der Pilot selbst ein.
2. `DRIFT_PFADE` und `fingerabdruck()` um `gesamtanalyse/` ergänzen. Die Suche nach nicht eingetragenen Generatoren schließt `gesamtanalyse/werkzeuge/*.py` ein, ohne `test_*.py`.
3. Neue Stufe `gesamtanalyse()` bei Änderungen unter `gesamtanalyse/`, blockierend: Selbsttest Register, Selbsttest Formprüfung, `register.py --pruefen` (Register aktuell) und `pruefe_form.py --oeffentlich` (Regel 11).
4. Die Formprüfung `pruefe_form.py` läuft nur als Hinweis mit (Zahl der Fehler und Prüfhinweise). Über die Form entscheidet T20.Q im Protokoll, weil es begründete Ausnahmen gibt.

**Folge für die Threads:** Wer unter `gesamtanalyse/` liefert, muss `register.py` laufen lassen und dessen Ausgaben mitcommitten. Sonst ist „Register aktuell“ rot.
