# T1 – Status

**Stand:** 02.12.2026 · Session 2 (Cloud, neue Umgebung; Uploads durch Christian)

## Erledigt
- Google Drive nach Haushaltsdokumenten durchsucht; alle Dateien ≤ 10 MB für HH 2024–2026 und NT 2025 übernommen (11 PDFs).
- Bytegröße jeder Datei gegen Drive-Metadaten geprüft; SHA-256, Seitenzahl (pdfplumber), Drive-ID in `raw/pdf/MANIFEST.csv`.
- `MANIFEST.csv` um die Spalten `seiten` und `bytes` erweitert (auch für die Bestandsdatei 2020).
- `docs/04_QUELLEN.md`: Status der Vorlagen aktualisiert, Abschnitt „Ins Repo übernommen am 02.12.2026“ ergänzt.

## Session 2 (02.12.2026, abends)
- Ratsinfo erneut geprüft: Proxy lässt `ratsinfo.saalekreis.de` jetzt durch, der Server bricht aber den TLS-Handshake ab
  (Connection reset). Vermutlich Sperre von Rechenzentrums-IPs. Domain-Freigabe allein reicht nicht.
- Christian hat entschieden: Dokumente lädt er selbst hoch.
- Upload 1: HH-Plan 2027 Teil I (BV 062/2026 Anl 1) als **Textfassung** (.txt, 1,7 MB), kein PDF.
  Abgelegt als `raw/text/2027_BV062_HH-Plan_Teil-I_Textfassung.txt`, neu: `raw/text/MANIFEST.csv`.
  Vollständigkeit: Inhaltsverzeichnis nennt S. 1–770; im Text stehen 769 von 770 Seitenzahlen, S. 715 fehlt nur als Zahl
  (Inhalt zwischen 714 und 716 vorhanden, Teilergebnisplan Produkt 09-11171). Letzte Seite 770 (Zuwendungen an Fraktionen) vorhanden.
  Einschränkung: Spalten in Tabellen teils zusammengezogen → Zahlen gegen PDF prüfen; PDF selbst weiter offen.
- Upload 2 (5 Dateien), Prüfung über Inhaltsverzeichnis und Seitenzahl-Zeilen:
  - HH-Plan 2026 Teil I (BV 871/2025 Anl 1), Textfassung, 774 S. vollständig → `raw/text/2026_BV871_HH-Plan_Teil-I_Textfassung.txt`
  - Entwurf HH-Plan 2025, Textfassung, 776 S. vollständig → `raw/text/2025_Entwurf_HH-Plan_Textfassung.txt` (**Entwurf**, nicht Beschlussfassung)
  - ⚠️ **Außerhalb Kernzeitraum 2024–2027 (nur Kontext):** Entwurf HH-Plan 2021 (609 S., nur Seitenzahl 397 nicht erkannt) →
    `raw/text/2021_Entwurf_HH-Plan_Textfassung.txt`; 1. NT 2020 (119 S.) → `raw/text/2020_NT1_Haushaltsplan_Textfassung.txt`
    (Textfassung zum vorhandenen PDF)
  - **Nicht übernommen:** „Nachtrags HH 2026.pdf“ ist ein 2-seitiger Redebeitrag im Kreistag zum 1. NT 2026, kein Haushaltsdokument.
    Der NT 2026 (BV 973/2026) fehlt weiterhin.
- Upload 3 (2 Dateien): HH-Plan 2020 (Teil I 98 S. + Teil II 598 S., vollständig) → `raw/text/2020_HH-Plan_Textfassung.txt`,
  ⚠️ außerhalb Kernzeitraum, nur Kontext. Erneuter Upload „1. Nachtragshaushaltsplan 2020“ ist bytegleich (SHA-256) mit der
  bereits übernommenen Textfassung → als Dublette verworfen.
- Upload 4: 1. NT 2026 Lesefassung (BV 973/2026) als **PDF**, 93 S., vollständig lt. Inhaltsverzeichnis (S. 1–93),
  10.613.174 Bytes = Größe der Drive-Datei → `raw/pdf/2026_NT1_HH-Plan_Lesefassung.pdf`, Zeile in `raw/pdf/MANIFEST.csv`.
- PR #1 als Zwischenstand nach main gemergt (02.12.2026); weitere Uploads auf Branch `claude/project-thread-425xm0`.
- Upload 5: HH-Plan 2024 **Kurzfassung** (BV 575/2023/1 Anl 1, Lesefassung), Textfassung, 318 S. vollständig →
  `raw/text/2024_BV575_HH-Plan_Kurzfassung_Textfassung.txt`. Teilhaushalte darin nur verkürzt (S. 273–315); der vollständige Plan 2024 bleibt offen.
- Upload 6 (HH 2027, BV 062/2026): Vorlage (PDF, 2 S.) → `raw/pdf/2027_Beschluss_Vorlage.pdf`; Anl 2 Änderungen zum Entwurf (PDF, 1 S.) →
  `raw/pdf/2027_Beschluss_Anl2_Aenderungen-zum-Entwurf.pdf`; Teil II WP als Textfassung → `raw/text/2027_BV062_HH-Plan_Teil-II-WP_Textfassung.txt`.
  Teil II: keine Seitenzahlen im Text, Vollständigkeit nur über Inhalt geprüft (alle 10 Beteiligungen vorhanden, letzte = MITZ GmbH);
  Umlaute fehlerhaft kodiert (ü→¸, ä→‰, ö→ˆ, ß→fl), bei Auswertung beachten.

## Ergebnisse (Dateien)
- `raw/pdf/`: 2025_NT1_HH-Plan_Lesefassung, 2025_NT1_Korrektur-Vorbericht-Ruecklagen, 2026_Beschluss_Vorlage,
  2026_Beschluss_HH-Plan_Teil-II-WP, 2026_Beschluss_Anl2/Anl3/Anl3-Anh1/Anl3-Anh2, 2025_Beschluss_HH-Plan_Teil-II-WP_Teil-3/-4,
  2024_Beschluss_HH-Plan_Teil-II-WP_Teil-2.

## Nicht beschafft (offen)
| Priorität | Dokument | Grund |
|---|---|---|
| 1 | BV 062/2026 HH 2027: Anl 3 + Anh 1–3; Teil I und Teil II als PDF (Textfassungen liegen vor) | Teil I liegt als Textfassung vor; Rest nicht in Drive, Ratsinfo aus der Cloud nicht erreichbar (TLS-Abbruch) → Upload durch Christian |
| 2 | Entwurf HH 2027 | nicht in Drive; Ratsinfo nötig |
| 3 | 1. NT 2026 – BV 973/2026 Vorlage (Beschlussvorlage selbst) | Lesefassung liegt als PDF vor; Vorlage nicht in Drive |
| 4 | HH 2026 Teil I (BV 871/2025) als PDF | vollständige Textfassung liegt vor; PDF für Zahlenprüfung offen |
| 5 | BV 833/2025 Vorlage (68910) | nicht in Drive |
| 6 | HH 2025 Teil I beschlossene Fassung (14,3 MB; Entwurf liegt als Text vor), HH 2024 vollständiger Plan (nur Kurzfassung 11,4 MB in Drive) | > Limit bzw. nicht vorhanden |
| 7 | Jahresabschlüsse 2023–2025 Landkreis | nicht in Drive |
| 8 | Beteiligungsbericht 2025, Wirtschaftsplan 2027 EfA | optional, nicht gesucht |

## Befunde (→ T0)
- **P-06 klärbar:** 1. Nachtragshaushalt 2026 hat die Vorlage-Nr. **BV 973/2026** (Dateiname in Drive).
- Die Drive-Dateien „Feststellung Jahresabschluss 2024/2025“ sind Aufsichtsratsbeschlüsse der Kreisentwicklungsgesellschaft
  Saalekreis mbH, **keine** Jahresabschlüsse des Landkreises.
- Teil II „WP“ enthält die Wirtschaftspläne; 2024 und 2025 nur teilweise im Repo (siehe oben).

## Nächster Schritt
- Restliche Dokumente über einen der Wege beschaffen:
  a) T1 lokal auf Christians PC (Ratsinfo + Drive ohne Größenlimit), oder
  b) Cloud-Umgebung mit erlaubter Domain `ratsinfo.saalekreis.de`, oder
  c) große Drive-Dateien von Christian direkt per GitHub-Weboberfläche hochladen (Limit dort 25 MB je Datei).

## Anfragen an andere Threads
- T0: P-06 mit BV 973/2026 aktualisieren; Phasenplan Phase 1 auf „teilweise“ setzen.
