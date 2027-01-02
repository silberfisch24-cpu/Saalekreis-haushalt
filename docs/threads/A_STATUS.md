# A – Status (Aufräumlauf)

**Stand:** 02.01.2027 · Thread „A – Aufräumlauf alle 2 Nächte“ · Konzept `/mnt/project-files/a/KONZEPT_Aufraeumlauf.md` (E-020)
Berichte: `/mnt/project-files/a/BERICHT_JJJJ-MM-TT.md`. Lauf nur, wenn seit dem letzten Bericht auf `main` gearbeitet wurde (Christian 17.12.).

## Regeln (Kurzfassung)
- Branches werden **nicht gelöscht** (Christian 16.12.). Gemeldet werden nur Branches mit Commits, die nicht in `main` sind.
- Archivieren statt löschen, Änderungen nur per PR, Threads schließt der Koordinator, K und offene Entscheidungen nie anfassen.

## Erledigt
- 16.12.: Grundreinigung der Führungsdokumente (PR #223), Kennungsdatei `01_KENNUNGEN.md` (PR #259).
- 17.12.: Probelauf (Bericht ohne Änderungen).
- 19.12.: Phasenplan auf Stand (Vorjahre 2020–2023, Gesamtanalyse), Kennungen T21–T24 nachgetragen (PR #326).
- 21.12.: Kennungen T25 und T27, Phasenplan um Personalkostenmodell ergänzt (PR #337).
- 23.12.: Kennungen T29 und T33 nachgetragen, Kennungsdatei gestrafft; Phasenplan: HH 2024 voll, Genehmigungen 2020–2025 vorhanden (PR #394).
- 25.12.: CLAUDE.md (3,7 → 3,0 KB) gestrafft, alle Regeln erhalten, Umfang auf E-021 aktualisiert; Kennungen geteilt in `01_KENNUNGEN.md` und `01_KENNUNGEN_GESAMTANALYSE.md`; Phasenplan unter 3 KB. (PR #489)
- 31.12.: Phasenplan wieder unter 3 KB (Zeile HH 2027 und Teil D gekürzt, Stand 30.12.). (PR #494)
- 02.01.: Phasenplan erneut unter 3 KB; Nächste Schritte aktualisiert: QA-Gate umgesetzt, Teil 1–6 jetzt Teil A, Gesamtdruck A–D.

## Offen für die nächsten Läufe
- Zu groß (Arbeitsdokumente): `05_OFFENE_PUNKTE.md` 10 KB (offen/erledigt trennen), `03_ENTSCHEIDUNGEN.md` 23 KB (Kurzindex),
  STATUS-Dateien bis 32 KB (T2); Memory `haushaltsatlas.md` 8,7 KB.
- `04_QUELLEN.md` Z. 81 und 115 nennen „keine Datenaufnahme“ ohne Hinweis auf die spätere Freigabe (Pfad T1).
- T2: `scripts/build_db.py` Hinweis „Datenaufnahme Vorjahre noch nicht freigegeben“.
