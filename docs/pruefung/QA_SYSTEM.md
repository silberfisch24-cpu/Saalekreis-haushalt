# QA-System – Prüf-Gate, Kernzahlen, Prüfklassen

*Eingeführt 17.12.2026 (QA-Thread, Freigabe Christian 17.12.2026). Analyse: Projektordner `qa/QA_ANALYSE_2026-12-16.md`.*
Grundsatz: Die Maschine prüft die Zahlen bei jedem PR, P prüft die Aussagen, Christian gibt Kernzahlen frei.

## Ein Befehl
`python3 -I scripts/pruefen.py` vor jedem PR (Umfang nach geänderten Dateien), `--alles` für alles. Ergebnis GRÜN oder ROT.

| Stufe | läuft | rot, wenn |
|---|---|---|
| Plausibilität 2027 | immer | eine Summen-, Abgleichs-, Vollständigkeits- oder Zuordnungsprüfung scheitert |
| Plausibilität Vorjahre 2020–2026 | immer | ein Befund auftritt, der nicht in `tests/bekannte_befunde.csv` steht, oder dessen Frist abgelaufen ist |
| Kernzahlen | immer | ein Wert aus `tests/kernzahlen.csv` nicht mehr aus DB bzw. Belegseite kommt oder ein geklärter Falschwert ohne Hinweis in Bericht/Atlas steht |
| Generatoren und Drift | bei Änderung an db/, data/, scripts/, analysen/, raw/, tests/ | ein Generator abbricht, nicht eingetragen ist oder seine Ausgabe vom eingecheckten Stand abweicht |
| Gesamtanalyse | bei Änderung unter gesamtanalyse/ | ein Selbsttest (Register, Formprüfung) scheitert, das Register Form-/Ablagefehler meldet oder Regel 11 (öffentliches Repo) verletzt ist; die übrige Formprüfung ist nur Hinweis für T20.Q |
| Atlas | bei Änderung an dashboard/, Daten oder Auswertungen | der Konsistenztest einen nicht bekannten Befund meldet |

**Sperre ungeprüfter Tabellen:** Generatoren laufen unter `scripts/sperre.py`. Tabellen mit „nicht freigegeben“ in `pruefung` sind
nicht lesbar. Ausnahmen nur in `tests/sperre_ausnahmen.csv` mit Begründung; Status „offen“ heißt: Werte noch nicht gegen das PDF geprüft.
**Datenversion:** `scripts/export_suche.py <ordner>` schreibt `index.html` mit neuer DV daneben. Veröffentlicht wird dieser Ordner;
`dashboard/index.html` im Repo ist damit bis auf die Zeile `const DV` gleich. Keine eigenen DV-PRs mehr.

## GitHub
- `.github/workflows/pruefen.yml`: Prüf-Gate bei jedem PR. Branch-Schutz auf `main` (Status „Prüfen“ muss grün sein) setzt Christian.
- `.github/workflows/nachtlauf.yml`: 02:30 Uhr, aber nur nach Projektarbeit (Commit oder PR in 24 h). Stufe 2 mit PDF-Stichprobe,
  wenn Daten, Parser oder Kernzahlen geändert wurden. Der Koordinator lässt ihn über einen Thread gezielt starten (workflow_dispatch).
- `.github/workflows/register.yml` (T20.V): erzeugt `gesamtanalyse/register/*` nach jedem Merge auf `main` neu und committet es.
  PRs committen `register/*` nicht mit; Drift prüft es nicht. main hat derzeit keinen Branch-Schutz (Stand 17.12.). Wird „Prüfen“
  Pflicht, braucht der Bot-Push eine Ausnahme, sonst stellt T20.V die Action auf einen PR „[D] Register“ um.

## Regeln (P1–P5)
- **P1 Prüfklasse im PR-Titel:** `[A]` Parser/DB – P prüft vollständig gegen das PDF, Stichprobe Pflicht. `[B]` neue Zahlen oder
  Kernaussagen – P prüft gegen DB und PDF, Fakt/Bewertung. `[C]` Text/Darstellung ohne neue Zahlen – Gate grün, P sieht stichprobenhaft
  drauf. `[D]` Doku/Status – Gate grün genügt.
- **P2 Prüfnachweis am PR:** P schreibt als PR-Kommentar: geprüfter Commit, Klasse, Quelle (PDF/DB/Zwischenprodukt), Umfang, Ergebnis.
- **P3 Kernzahlen:** Änderungen an `tests/kernzahlen.csv` nur mit Freigabe durch Christian.
- **P4 Bekannt heißt nicht grün:** Einträge in `bekannte_befunde.csv` brauchen Begründung, Zuständigkeit und bei behebbaren Befunden eine Frist.
- **P6 Neue Generatoren:** Wer ein Skript mit Ausgabe unter `analysen/` liefert, trägt es im selben PR in `GENERATOREN` (`scripts/pruefen.py`) ein, in der Reihenfolge seiner Abhängigkeiten. Sonst ist das Gate rot.
- **P5 Fehler nie zweimal:** Jeder gefundene Fehlertyp bekommt eine Prüfung (Plausibilität, Kernzahl oder Atlas-Test).
