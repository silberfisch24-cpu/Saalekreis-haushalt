# T1 – Quellen & Download · Auftrag 01 (Phase 1)

> ⚠️ **Teilweise überholt (03.12.2026).** Der Download aus dem Ratsinfo ist aus der Cloud nicht möglich; Quellen lädt Christian
> per GitHub-Website nach `raw/pdf/` hoch (E-008). BV 062/2026 (Priorität 1) liegt vollständig vor. Aktuelle Lückenliste:
> `docs/threads/T1_STATUS.md`. Fehlende Dateien liefert Christian über die Claude-App auf seinem PC nach, wenn dieser online ist
> (voraussichtlich am Abend des 03.12.2026).
> Weiter gültig: Dateinamensschema, Manifest- und Quellenpflege, Größenlimits.

**Werkzeug:** Claude Code **lokal auf Christians PC** (Ratsinfo ist nur von dort erreichbar).
**Ziel:** Alle Quelldokumente für Stufe 1 (HH 2024–2027) als PDF im Repo unter `raw/pdf/`, vollständig im Quellenverzeichnis.

## Regeln
- Nur **öffentliche** Dokumente aus `https://ratsinfo.saalekreis.de/bi/` laden, ruhig und einzeln (kein Massen-Scan von ID-Bereichen;
  Vorlagen über die Suchfunktion `recherche.asp` / Sitzungs-Tagesordnungen finden).
- Dateinamen: `<HHJahr>_<Stand>_<Kurzname>.pdf`, z. B. `2027_Vorlage_HH-Plan_Teil-I.pdf` (Stand vor Kreistagsbeschluss, E-013), `2026_Beschluss_HH-Plan_Teil-II-WP.pdf`, `2026_NT1_HH-Plan.pdf`, `2025_JA_Jahresabschluss.pdf`.
- Für jede Datei: SHA-256, Seitenzahl, Quell-URL, Vorlagen-Nr. → Zeile in `docs/04_QUELLEN.md` und `raw/pdf/MANIFEST.csv`.
- Dateien > 95 MB nicht committen (GitHub-Limit) → in STATUS melden.

## Zu beschaffen (Priorität)
1. **BV 062/2026 – Haushaltssatzung 2027** (Vorlage `__kvonr=5244`): alle 9 Dokumente (getfile-IDs 81353, 81366, 81393, 81368, 81422, 81375, 81376, 81377, 81378).
2. **Entwurf HH 2027** (Einbringung, vermutlich Kreistag Sept./Okt. 2026) – falls als eigene Vorlage vorhanden.
3. **1. Nachtragshaushalt 2026** (Kreistag 30.06.2026) – Vorlage + Nachtragshaushaltsplan.
4. **HH 2026** – BV 871/2025 Teil I (+ Teil II nur falls schnell).
5. **1. Nachtragshaushalt 2025** – BV 833/2025 (Dokument-IDs 68910, 68929, 69995).
6. **HH 2025** – BV 724/2024 Teil I. **HH 2024** – BV 575/2023 vollständiger Plan (nicht nur Kurzfassung).
7. **Jahresabschlüsse 2023, 2024, 2025** (Feststellungsbeschlüsse inkl. Anlagen) – Vorlagen über Recherche suchen.
8. Optional: Beteiligungsbericht 2025 (BV 048/2026), Wirtschaftsplan 2027 EfA (BV 014/2026).

## Abschluss
`docs/threads/T1_STATUS.md` ausfüllen (geladen / nicht gefunden / Auffälligkeiten), committen, pushen.
Commit-Nachricht auf Deutsch in Stichpunkten, z. B. „Quellen HH 2027 (BV 062/2026) geladen – 9 Dateien, Manifest ergänzt“.
