# T1 – Status

**Stand:** 04.12.2026 · Session 2 (Cloud; Uploads durch Christian)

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
- Upload 6 (HH 2027, BV 062/2026): Vorlage (PDF, 2 S.) → `raw/pdf/2027_Vorlage_Vorlage.pdf`; Anl 2 Änderungen zum Entwurf (PDF, 1 S.) →
  `raw/pdf/2027_Vorlage_Anl2_Aenderungen-zum-Entwurf.pdf`; Teil II WP als Textfassung → `raw/text/2027_BV062_HH-Plan_Teil-II-WP_Textfassung.txt`.
  Teil II: keine Seitenzahlen im Text, Vollständigkeit nur über Inhalt geprüft (alle 10 Beteiligungen vorhanden, letzte = MITZ GmbH);
  Umlaute fehlerhaft kodiert (ü→¸, ä→‰, ö→ˆ, ß→fl), bei Auswertung beachten.
- 03.12.2026, PDF-Prüfung aller Dateien in `raw/pdf` (main + PR #2): alle echte, vollständige PDFs (Kopf/Ende, Seitenzahl,
  Bytes, SHA-256 = Manifest). Ohne Textebene (nur Bild, OCR nötig): 2024 Teil II WP Teil 2 (S. 52–71), 2025 Teil II WP Teil 3
  (23 von 25 S.), 2025 Teil II WP Teil 4 (ca. 25 S., v. a. 37–56), 2026 Teil II WP (ca. 8 S. zwischen 184 und 219).
- Upload 7 (03.12.2026, Christian per GitHub-Web, Branch `Upload_2027_1`, in PR #2 gemergt): **HH 2027 komplett als PDF**.
  Dateien aus Repo-Root und `raw/pdf` nach `raw/pdf` verschoben und nach Schema `2027_Beschluss_…` umbenannt (seit E-013: `2027_Vorlage_…`); Vorlage und Anl 2
  waren bytegleich mit vorhandenen Dateien → Dubletten entfernt. Neu: Teil I (770 S.), Teil II WP (285 S.), Anl 3 (21 S.),
  Anh 1 (7 S.), Anh 2 (1 S.), Anh 3 Teil 1 (43 S.) und Teil 2 (35 S.). Seitenzahlen = Ratsinfo-Angaben.
  ⚠️ Anh 3 Teil 1 und 2 sind reine Scans ohne Textebene (OCR nötig). Teil I/II: nur Leer- bzw. einzelne Bildseiten.
  Textfassungen 2027 in `raw/text/` bleiben als Hilfsfassung, Primärquelle ist jetzt das PDF.

- 03.12.2026, E-013 (P-07): die 9 Dateien `raw/pdf/2027_Beschluss_*` in `2027_Vorlage_*` umbenannt (Rest des Namens unverändert),
  weil BV 062/2026 erst am 09.12.2026 beschlossen wird. `MANIFEST.csv` (Dateiname, Stand „Vorlage“) und `04_QUELLEN.md` nachgezogen.
  `data/dokumente_2027.csv`, `scripts/extract_2027.py` und `docs/pruefung/PRUEFBERICHT_HH2027.md` im selben PR angepasst (abgestimmt mit T2); die DB baut T2 nach dem Merge neu.
  Nach dem Kreistag kommt der Beschluss als eigene Dateien `2027_Beschluss_…` hinzu.

- 03.12.2026 abends: Ratsinfo über Christians Chrome (Claude in Chrome) erreichbar. Vorlagen über die Recherche gezielt gesucht
  (Haushaltssatzung, Jahresabschluss), je Vorlage die Dokumentliste gelesen, 29 PDFs als ein ZIP in Christians Download-Ordner
  geladen (Einzel-Downloads blockte Chrome nach dem ersten), per Ordnerzugriff übernommen, ZIP-CRC ok. 27 neu in `raw/pdf/`,
  2 (WP 2025 Teil 3–4) bytegleich mit vorhandenen Dateien → bestätigt: Repo-Fassung = BV 724/2024/1.
  Alle 27 gültige PDFs (Kopf/Ende, Seitenzahl pdfinfo = pdfplumber). Ohne Textebene: 2024 WP Teil 1 (48/105 S.), Teil 3 (44/95),
  2025 WP Teil 2 (31/35); übrige nur Leer-/Einzelseiten. HH 2025 Teil I (Neufassung) hat 778 S., der Entwurf (Text) 776 S.
  Keine Datenaufnahme (wartet auf Christians Freigabe, E-007).

## Session 04.12.2026 – Vergleich Jugendhilfe Nachbarkommunen (Auftrag Christian, nicht bauen)
- 72 PDF nach `raw/pdf/vergleich/` mit eigenem `MANIFEST.csv`; Übersicht in `docs/04_QUELLEN.md` („Vergleichskommunen Jugendhilfe“).
- Alle Dateien: PDF-Kopf und `%%EOF` ok, Seitenzahl pdfinfo = Textseiten. Scans ohne Textebene u. a. LVwA-Verfügung Halle (S. 2–13),
  HKK Halle 2026 (S. 8–41), Änderungsdienst Halle 2026 (S. 5–54, 191–209).
- ABI HH-Plan 2027 (102,7 MB, 2778 S.) für GitHub seitengenau in 3 Teile geteilt; HH-Plan 2026 ABI (871 MB) nicht übernommen.
- Nachprüfung der eingefügten Recherche (nur Fakten, Bewertung bei T3):
  | Aussage | Ergebnis | Beleg |
  |---|---|---|
  | Halle: 3.118 Hilfen 2025, 58,4 % ambulant | ✅ bestätigt | ORBIT-Working-Paper S. 6 |
  | Halle: ORBIT-Bedarfserhebung Aug. 2026 | ✅ Redaktionsschluss 31.08.2026, Auftrag 19.12.2025 | ORBIT S. 2, 4 |
  | Halle: Inobhutnahme 76 Tage | ✅ 76,3 Tage (2024) | ORBIT S. 8 |
  | Halle: ~130 Mio € HzE | ⚠️ nur Presse; HH-Plan nennt Transferaufwand HzE RE 2025 111,0 / Plan 2026 121,9 / Plan 2027 110,7 Mio € | Halle HH 2027 Anl 1, S. 75 |
  | Halle: HH 2027 am 25.11.2026 beschlossen | ✅ Stadtrat, zugestimmt mit Änderungen (32/22/2) | Ratsinfo Beratungsfolge DV VIII/2026/03066 |
  | MSH: Haushaltssperre 9,6 Mio € | ✅ mind. 9.586.900 € (allgemeine Sperre, nicht HzE-spezifisch) | LVwA-Verfügung MSH S. 2 |
  | MSH: Sachverständiger für HzE vom LVwA gefordert | ❌ nicht gefunden (weder Verfügung noch Ratsinfo) | – |
  | BLK: Produkte 36330/36331, Sperre 3,6 Mio € | ✅ Produkte (Entwurf HH 2026 S. 516–522); Sperre mind. 3,6 Mio € (allgemein) | BLK Entwurf HH 2026; LVwA-PM 08.05.2026 S. 1 |
  | ABI: Sperre 3,0 Mio € | ✅ 3.050.100 € (2026, allgemein) | ABI HH-Vollzug 30.06.2026 S. 7 |
  | StaLA PM 287/2026 | ❓ Nummer nicht gefunden; Landeswert 33.383 Hilfen 2025 nur über Presse | – |
  | Saalekreis § 34: 268 Fälle / 91.418 € je Fall 2027 | ✅ 24,5 Mio € / 268 = 91.418 € (stationäre HzE) | HH2027_T1 S. 645 |
  | Saalekreis: 120.112 € je Fall 2030 (+53 %) | ✅ 32,19 Mio € / 268; +53 % gilt gegenüber Ergebnis 2025 (78.297 €), gegenüber Plan 2027 +31 % | HH2027_T1 S. 645 |

## Session 04.12.2026 – Saalekreis Vorjahre 2019–2023 (nur Ablage)
- 51 Dokumente aus Ratsinfo (kvonr 2995, 3117, 3179, 3367, 3528, 3581, 3751, 4919) geladen, 2 bytegleiche Dubletten verworfen, 49 neu in `raw/pdf/`.
- Alle PDF: Kopf/EOF ok, pdfinfo = Textseiten. Übersicht in `docs/04_QUELLEN.md`.
- Keine Datenaufnahme (Struktur zuerst, Vorgabe Koordinator 04.12.).

## Ergebnisse (Dateien)
- `raw/pdf/`: 2025_NT1_HH-Plan_Lesefassung, 2025_NT1_Korrektur-Vorbericht-Ruecklagen, 2026_Beschluss_Vorlage,
  2026_Beschluss_HH-Plan_Teil-II-WP, 2026_Beschluss_Anl2/Anl3/Anl3-Anh1/Anl3-Anh2, 2025_Beschluss_HH-Plan_Teil-II-WP_Teil-3/-4,
  2024_Beschluss_HH-Plan_Teil-II-WP_Teil-2.

## Nicht beschafft (offen)
| Priorität | Dokument | Grund |
|---|---|---|
| 1 | Jahresabschluss 2025 Landkreis | noch nicht in Ratsinfo (Stand 03.12.2026) |
| 2 | Entwurf HH 2027 als eigene Vorlage | in Ratsinfo nicht gefunden; Änderungen liegen als Anl 2 zur BV 062/2026 vor (E-013) |
| – | HH 2024 vollständiger Teil I | in Ratsinfo nicht veröffentlicht, nur Kurzfassung → keine Lücke mehr |
| 3 | Beteiligungsbericht 2025, Wirtschaftsplan 2027 EfA, JA 2022 | optional, nicht geladen |

Stufe-1-Quellen 2024–2027 und Jahresabschlüsse 2023/2024 liegen damit vollständig als PDF vor.

## Befunde (→ T0)
- **P-06 klärbar:** 1. Nachtragshaushalt 2026 hat die Vorlage-Nr. **BV 973/2026** (Dateiname in Drive).
- Die Drive-Dateien „Feststellung Jahresabschluss 2024/2025“ sind Aufsichtsratsbeschlüsse der Kreisentwicklungsgesellschaft
  Saalekreis mbH, **keine** Jahresabschlüsse des Landkreises.
- Teil II „WP“ enthält die Wirtschaftspläne; 2024 und 2025 nur teilweise im Repo (siehe oben).

## Nächster Schritt
- Weg entschieden (E-008, 03.12.2026): Christian lädt die fehlenden PDFs über die GitHub-Website nach `raw/pdf/` hoch
  (max. 25 MB je Datei). T1 prüft sie (gültiges PDF, Seitenzahl, Textebene), benennt nach Schema, trägt `raw/pdf/MANIFEST.csv`
  und `docs/04_QUELLEN.md` nach und liefert per PR. Bis dahin ruht T1.
- Verworfen: Ratsinfo aus der Cloud (Server bricht TLS-Handshake ab), Drive-Connector (max. 10 MB),
  Chat-Upload großer PDFs (kommt als .txt an, nur Hilfsfassung).

## Anfragen an andere Threads
- T0: P-06 mit BV 973/2026 aktualisieren; Phasenplan Phase 1 auf „teilweise“ setzen.
