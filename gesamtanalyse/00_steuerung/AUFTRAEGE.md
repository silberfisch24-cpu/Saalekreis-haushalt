# Aufträge der T20-Threads

> **ARCHIV (Stand 18.12.2026).** Nicht mehr maßgeblich; Verweise auf „DOKUPRAXIS §…“ betreffen die alte Fassung. Es gelten `STEUERUNG.md`, `DOKUPRAXIS.md`, `ARBEITSWEISE.md`, die Pfade in `docs/threads/01_KENNUNGEN.md` und die Aufträge in den Threads.

> Stand 17.12.2026, T20. Gestartet werden die Threads vom Koordinator. Für alle gilt:
> Pflichtlektüre `CLAUDE.md`, `gesamtanalyse/README.md`, `00_steuerung/KONZEPT.md`, `00_steuerung/DOKUPRAXIS.md`.
> Nur im eigenen Pfad schreiben, eigener Branch, PR an P. Vor P prüft T20.Q die Form. Grundsatzfragen an T20, nicht an Christian direkt.
> Zahlen nur aus DB oder Original mit Dokument und Seite. KISS: Kernaussage oben, Grafik vor Tabelle.
> Am Session-Ende `docs/threads/<Kennung>_STATUS.md` aktualisieren.
> Aufbauphase: QA leicht, Logik zuerst (DOKUPRAXIS §9) – keine Nachrechnungen, keine Formschleifen bis zur Endredaktion.

## Welle 1 (jetzt)

### T20.V – Ablage und Register der Gesamtanalyse
- **Pfade:** `gesamtanalyse/README.md`, `gesamtanalyse/register/`, Ordnerstruktur (`.gitkeep`), `gesamtanalyse/werkzeuge/register.py`.
- **Auftrag:** Hauptordner `gesamtanalyse/` dauerhaft in Ordnung halten. Einziger Thread, der Struktur und README schreibt. `register/*` ist reine Ausgabe von `register.py` (keine Handpflege); Planliste der Punkte ist `01_inventar/punkteliste.csv`. Sobald die Register-Automatik nach jedem Merge läuft (PR #311), committen Threads `register/*` nicht mehr mit.
  1. Skript `werkzeuge/register.py`: liest die YAML-Köpfe aller Steckbriefe und schreibt `register/punkte.csv` und `register/STAND.md` (Zählung je Teil/TH/Status/Ampel, Fragen gesammelt nach `register/fragen.csv`). Kein Wert von Hand.
  2. Nach jedem Merge einer Lieferung: Register neu erzeugen, README-Stand anpassen, tote Verweise und falsch abgelegte Dateien melden bzw. per PR korrigieren.
  3. Namensregeln durchsetzen: `D_einzelanalysen/THxx/<Produktnr>_<kurzname>.md`, Daten `…/daten/<id>.json`, Grafiken `…/grafiken/<id>_<n>.svg`.
- **Rhythmus:** nach Meldung von T20 oder P; kein Leerlauf-Nachtlauf.

### T20.Q – Qualität und Überwachung der Gesamtanalyse
- **Pfade:** `gesamtanalyse/qa/`.
- **Auftrag:** Dauerhafte Formprüfung und Überwachung, damit das Projekt nicht auseinanderläuft.
  1. Aufbauphase (DOKUPRAXIS §9): je PR nur Logik und Konsistenz, ein Satz im PR, kein Protokoll; Formhinweise in `qa/ENDREDAKTION.md`; je abgenommenem Teil ein Querschnittslauf (nur Widersprüche). Volle Prüfliste §4 erst in der Endredaktion.
  2. Möglichst viel maschinell: Skript `qa/pruefe_form.py` (Kopf vollständig, Wortzahl, Anzahl Grafiken, offene Tabellen, Begriffe, Belegmuster). Läuft auch über alle bestehenden Steckbriefe.
  3. Querschnittsblick: gleiche Begriffe, Einstufungen und Ampeln über alle Pakete stimmig? Widersprüche zwischen Steckbriefen an T20.
  4. `qa/UEBERWACHUNG.md`: offene PRs, Pakete im Verzug, wiederkehrende Fehler. Bericht an T20 nur bei Aktivität.
- Zahlenprüfung bleibt bei P.

### T20.0 – Maßstab: Konsolidierung und Good Governance
- **Pfade:** `gesamtanalyse/0_massstab/`.
- **Auftrag:** Teil 0 an den Anfang der Gesamtanalyse. Aus T16 (`analysen/konsolidierung_vergleich/`), T17 (`analysen/jugendhilfe_konzepte/`) und T18 (`analysen/good_governance/`) einen kurzen Maßstab ableiten:
  1. `MASSSTAB.md`: Kernaussage (≤ 3 Sätze); was erfolgreiche Konsolidierung ausmacht; die Prüfmaßstäbe mit festen Kürzeln (z. B. GG1–GG10 aus T18, K1–Kn aus T16, J1–Jn aus T17), je höchstens 2 Sätze; eine Grafik. ≤ 2 Druckseiten sichtbar.
  2. Unser Verständnis der drei Rechtsbindungsstufen (echte Pflicht / Pflicht mit Spielraum / freiwillig) mit je einem Beispiel aus dem Saalekreis.
  3. Kennzeichnen, was nur auf Suchauszügen beruht. Liste `VERTIEFUNG.md` der Volltexte, die nachzulesen sind, sobald Christians PC online ist (LRH LSA Kommunalbericht 2024, Beratende Äußerung 2020, MI-Hinweise HKK MBl. LSA 2024 S. 764, Stendal-Strategiekonzept, SRH Jahresbericht 2024 HzE, RH RLP Personalbedarf 2025). Vertiefung dann per Claude im Browser auf Christians PC.

### T20.I – Punkteliste der Gesamtanalyse
- **Pfade:** `gesamtanalyse/01_inventar/` (Planliste `punkteliste.csv`); `register/` schreibt nur `register.py`. Abgeschlossen 17.12.2026.
- **Auftrag:** Aus dem Inventar G0–G6 (alle 43 Threads + Projektchat; nur im Projektordner `/mnt/project-files/gesamtanalyse/`, wegen Chat-Zitaten nicht ins öffentliche Repo) und `00_steuerung/PUNKTE_ROH.md` die endgültige Liste der Diskussionspunkte.
  1. Jeder Punkt: ID, Teil (0/A–E), TH/Produkt falls zutreffend, Titel (≤ 6 Wörter), Fundstellen im Inventar, Paket (z. B. D05, D07, E).
  2. Dubletten zusammenführen, nichts verlieren: Abgleich, dass jeder Befund und jede offene Frage aus G1–G6 einem Punkt zugeordnet ist (`01_inventar/ABGLEICH.md`).
  3. Ergänzen: alle Produkte ≥ 0,25 Mio. EUR Zuschussbedarf Plan 2027 (Ergebnisplan Zeile 25, DB) als D-Punkte, Stufe voll/kurz.
  4. Ergebnis kurz: `01_inventar/PUNKTELISTE.md` (Kernaussage, eine Grafik „Punkte je Teil und Stufe“, Liste eingeklappt).

## Welle 2 (Start 17.12.2026, nach Punkteliste PR #264 und Maßstab PR #262)

Arbeitsgrundlage: Punkte aus `register/punkte.csv` (Spalte `paket`), Prüfkürzel aus `0_massstab/MASSSTAB.md`, Rechtsbindung nach `0_massstab/RECHTSBINDUNG.md`. Solange #260–#264 nicht gemergt sind, von deren Branches lesen.

### T20.D05 – Pilot Kultur (Steckbriefe TH 05 und Layout-Muster)
- **Pfade:** `gesamtanalyse/D_einzelanalysen/TH05/`, `gesamtanalyse/werkzeuge/` (Generator), `gesamtanalyse/F_gesamtdokument/muster/`.
- **Auftrag:** Das Muster für alle späteren Pakete. Qualität vor Tempo.
  1. Alle Punkte mit `paket = D05` nach Vorlage: volle Steckbriefe (≥ 1 Mio.), Kurzsteckbriefe, Sammelzeile. Kapitelanfang TH 05 (Worum es geht, Rechtsbindung, eine Übersichtsgrafik).
  2. Daten je Steckbrief in `daten/<id>.json` aus der DB (Ist 2020–2025, Plan 2026–2030); Grafiken daraus erzeugt, Titel = Aussage.
  3. Vorhandenes nutzen, nicht neu erfinden: T5 (freiwillige Leistungen, Burg Querfurt, Kultur), T14 (Musikschulen), T19 (Gebührenregel, Musikschulen 50 % in 5 Stufen, Museen/Burg 15 %), Texte 2020–2027 je Amt.
  4. Generator `werkzeuge/`: Steckbrief-Dateien → HTML → PDF (A4 hoch, Look and Feel nach DOKUPRAXIS §2, Schriften/Farben wie Atlas). Muster-PDF: Titelseite (Platzhalter), Kapitelanfang TH 05, zwei volle und ein Kurzsteckbrief.
  5. Erfahrungen für die Vorlage in `TH05/ERFAHRUNGEN.md` (was an Vorlage/Dokupraxis geändert werden sollte) → an T20.
- Abnahme des Musters durch Christian über T20, bevor Welle 3 startet.

### T20.AB – Datenlage und Gesamtlage (Teile A und B)
- **Pfade:** `gesamtanalyse/A_datenlage/`, `gesamtanalyse/B_gesamtlage/`.
- **Auftrag:** Alle Punkte mit `paket = AB`. Aus vorhandenen gemergten Analysen verdichten (T9 Hauptbefunde, T10 Eigenkapital/Verbindlichkeiten, T13, T15 Langfristlinien, Vorjahre-Bestand, QA-Analyse), nichts neu rechnen, was es schon gibt. Je Punkt Kapiteldokument mit Kernaussage, 1 Grafik, Befund · Fragen · Chancen. Teil A ≤ 2 Druckseiten, Teil B ≤ 1 Seite je Punkt.

### T20.C – Risiken und Szenarien (Teil C) – Start nach Merge PR #258 (T19)
- **Pfade:** `gesamtanalyse/C_risiken_szenarien/`. Auftrag wie T20.AB für `paket = C`; Grundlage T7, T3, T4, T12, T19 (Szenarien, Ausgleichspfad, Best Case).

## Einleitungsteil 1–6 (Start 17.12.2026, ersetzt Teil 0, von oben nach unten)

Ordner `0_einleitung/<n>_<name>/`, ids `<n>-00` (Kapitelanfang) ff. Abnahme in der Reihenfolge 1 → 6.
Schwerpunkt Recherche und Verdichtung: Quellen am Original prüfen, wo erreichbar; je Teil Kernaussage,
Argumentationslinie und erwartbare Einwände mit Antwort aus den Zahlen (Fakt und Bewertung getrennt).

| Teil | Inhalt | Thread |
|---|---|---|
| 1 Problemstellung | Fehlbeträge, Eigenkapitalverzehr, Kosten- vs. Ertragstrend, Erwartung des Landes | T20.AB (Zahlen T19, T10) |
| 2 Zielsetzung | HH 2032 ausgeglichen, EK 2032 nicht negativ, Kreisumlage so gering und so spät wie möglich, höchstens +10 Punkte; je Ziel eine Prüfgröße; keine Maßnahmen | T20.AB |
| 3 Handlungsrahmen | Was dürfen und müssen wir? Mindestanforderungen an das Konzept, 3-02 Kreisumlage-Abwägung § 99 KVG LSA | T23, 3-02 T24 |
| 4 Leitlinien und Good Governance | Was hat sich bewährt? Sechs Leitlinien, Good Governance, was nicht trägt | T23 |
| 5 Grundprinzipien | Nach welchen Regeln rechnen wir? Sechs Regeln je mit Herkunft und Folge für die Steckbriefe; Kürzelliste in den Details von 5-01 | T20.0 |
| 6 Grundannahmen | Mit welchen Zahlen? Fünf Kernannahmen mit Empfindlichkeit | T19 |
| 0-00 Übersicht | Raster der Teile 1–6 und D, Wegweiser je Teil (Grafik T20.D05) | T20.AB |
| Anhänge | AH-01 Recherche (dient 4, T23), AH-02 Kreisumlage-Recht (dient 3, T24), AH-03 Annahmenliste (dient 6, T19) | je Thread |

Aufbau als Raster (Christian 18.12.): Fundament 1 → 2; Maßstab 3 → 4; Modell 5 → 6; Teil D rechts über beiden.
Redaktion aus einem Guss für 1–6: T20.AB. Keine Kürzel im Lesetext. Struktur und Register: T20.V.
Teil D: Problem- und Chancenanalyse, danach Abschlussrechnung (realistisch und Best Case) und Fahrplan-Empfehlung auf einer Seite.
Teil C (Szenarien) folgt nach Teil 6 als Brücke zu Teil D.

## Welle 3 (erst nach Abnahme der Teile 1–6, höchstens 3 gleichzeitig)
T20.D07 Jugend · T20.D06 Soziales · T20.D04 Schulen und Sport · T20.D01-03 Verwaltung, Service, Ordnung · T20.D08-09 Gesundheit, Bauen, Umwelt · T20.E Querschnitt, Beteiligungen und Klinikum.
