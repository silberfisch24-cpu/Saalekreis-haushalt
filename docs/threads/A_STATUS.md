# A – Status (Aufräumlauf)

**Stand:** 16.12.2026 · Thread „A – Aufräumlauf alle 2 Nächte“ · Konzept `/mnt/project-files/a/KONZEPT_Aufraeumlauf.md` (E-020)

## Grundreinigung 16.12.2026 (dieser PR)
- `00_PROJEKTAUFTRAG.md`, `01_PHASENPLAN.md`, `threads/00_THREAD_PROTOKOLL.md` auf ≤ 3 KB gekürzt und aktualisiert
  (Vorjahre freigegeben, Stand 16.12., Kennungen T11–T14 und A ergänzt). Langfassungen unverändert in `docs/archiv/`.
- Abgeschlossene Dokumente nach `docs/archiv/`: Nachtschicht-Checkliste und -Abschlussbericht, Übergabe claude.ai.
- E-020 im Entscheidungslog, README-Verweise angepasst.

## Braucht Freigabe
1. **Branches löschen:** alle 45 Branches außer `main` sind vollständig in `main` enthalten (44 mit gemergtem PR,
   `Upload_2027_1` ohne PR, 585 Commits hinter `main`, nichts voraus). Liste unten.
2. **Projektordner:** `t5/STECKBRIEFE.md` ist identisch mit `t5/STECKBRIEFE_freiwillige_Leistungen_2027.md` (273 KB) → archivieren.

## Befunde für andere Threads (nicht selbst geändert)
- T2: `scripts/build_db.py` Z. 108 schreibt für Vorjahres-Dokumente noch „Datenaufnahme Vorjahre noch nicht freigegeben“.
- Zu groß, nächster Lauf: `05_OFFENE_PUNKTE.md` 9,6 KB (offen/erledigt trennen), `03_ENTSCHEIDUNGEN.md` 20 KB (Kurzindex),
  STATUS-Dateien bis 32 KB (T2), Memory `haushaltsatlas.md` 8,7 KB.

## Branch-Liste (alle in `main` enthalten, geprüft 16.12.2026: 0 Commits voraus)
Wiederherstellen: `git push origin <hash>:refs/heads/<branch>`

- `Upload_2027_1` 114cd5e3a9
- `claude/project-thread-5cdbgm` 244c000349
- `claude/project-thread-9h6tt3` 0a1737a85b
- `claude/project-thread-21oyrv` e80fdbb744
- `claude/project-thread-33msgj` 5ebc2177c1
- `claude/project-thread-425xm0` 42184b15e0
- `claude/project-thread-688f4q` 80ba65f05f
- `claude/project-thread-be53of` bf9a319585
- `claude/project-thread-bjmxq2` 1d334b2be6
- `claude/project-thread-bxrfht` 504af728b9
- `claude/project-thread-c69os7` f2aec0d56a
- `claude/project-thread-efw9md` 3156108dfc
- `claude/project-thread-gxhgo7` ef61e1b910
- `claude/project-thread-lm220x` 573019b4bd
- `claude/project-thread-msal2y` 7acf64472e
- `claude/project-thread-s2a733` 817cbb9657
- `claude/project-thread-thlkac` ff7c2b5461
- `claude/project-thread-vfmym5` 35e9fd4604
- `claude/project-thread-wahcfx` bc43da9aa6
- `claude/project-thread-y98hhy` e80fdbb744
- `claude/project-thread-zl10xt` e80fdbb744
- `claude/t11-abschluss-1796465804` 0db77d82b9
- `claude/t11-aend-label-1796373851` 388b6a3187
- `claude/t11-gegenfinanzierung-1796382630` 6e273b3521
- `claude/t11-gliederung-1796463003` b43c980e4a
- `claude/t11-hochkant-1796380652` d4cb97aa91
- `claude/t11-jh-langfrist-1796471635` 022f0eef2a
- `claude/t11-jugend-menge-1796369967` 9bd6e0c7de
- `claude/t11-kat1-1796463674` f4729b258b
- `claude/t11-kat2-1796463879` 32c7bbe5cc
- `claude/t11-kat3-1796464016` 217faa339e
- `claude/t11-kat4-1796464170` ec259ac2c5
- `claude/t11-kat5-1796464578` 2aa705d300
- `claude/t11-korrektur-vorzeichen-1796380001` 281c040e78
- `claude/t11-leuna-m-1796369801` d1716a8f6c
- `claude/t11-nachbarkreise-1796390370` f93b305a36
- `claude/t11-querbudgets-1796383256` 513ce726cf
- `claude/t11-richtung-1796382178` 16b7d70906
- `claude/t11-runde2-1796372693` 59c5617c57
- `claude/t11-sortierung-1796381701` 42812ba06a
- `claude/t11-stellenplan-1796383891` a15f408339
- `claude/t11-stufe3-1796378246` be5e63e11d
- `claude/t11-stufe3-hinweise-1796378870` 4afc6e7d9d
- `claude/t11-teilauswertungen-1796384286` f49a7d4f92
- `claude/t11-umleitung-1796464778` 5f8500e048
