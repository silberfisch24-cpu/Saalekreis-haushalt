# T9 – Status

**Stand:** 03.12.2026 (Thread „T9 – Hauptbefunde Gesamtebene vertiefen“, Auftrag vom Koordinator nach Christians Bitte,
zu den Hauptbefunden auf Gesamtebene je eine detaillierte Analyse zu erstellen; KISS, korrekt, verständlich, prägnant)

## Auftrag
Zu jedem Hauptbefund der Gesamtebene des Textberichts T8 („Auf einen Blick“) eine Vertiefung: Kernaussage oben, dann Treiber,
Zahlen mit Seitenbeleg, Fakt und Einschätzung getrennt. Bereits vertiefte Themen nur verknüpfen (T3 Jugendhilfe, T4 Personal,
T5 freiwillige Leistungen, T7 Kreisumlage/Leuna/FAG). Grundlage: geprüfte DB in `main`, Rechtsgrundlagen `docs/06`. Keine
Vorjahresdatenaufnahme (E-007).

## Erledigt
- Generator `analysen/hauptbefunde/erzeuge_hauptbefunde.py` (liest `db/haushalt.sqlite` nur lesend, reproduzierbar)
- `A1_DEFIZIT_HAUSHALTSAUSGLEICH.md` – Defizit 2027, Rücklagenrechnung, Treiber nach Teilhaushalten, Rechtsrahmen
  (§ 98 Abs. 3, § 100 Abs. 3 KVG LSA), Größenordnungen (Hebesatzpunkt, freiwillige Leistungen, Eigenkapital)
- `A2_LIQUIDITAET.md` – Finanzmittelbestand 2025–2030, Zerlegung laufend/investiv/Finanzierung, Liquiditätskredite gegen
  Satzung und Genehmigungsgrenze § 110 Abs. 3, gebundene Mittel und übertragene Ermächtigungen
- `A3_ANSAETZE_VS_IST.md` – Plan/Nachtrag/Ist 2025 und 2026 laut Vorbericht, 26 Produkte mit Ansatz weit über Ist 2025
  (Gruppen, Spitze 2027 vs. dauerhaft), Abgleich mit den Ergebnisverbesserungen 2025, Beispiel Personal
- `README.md` (Übersicht, Zuordnung zu T8 Nr. 1–7), `out/pruefungen.txt` (69/69 OK, inkl. 41 wörtlicher Textbelege),
  `out/ansaetze_vs_ist.csv`, `out/hauptbefunde_atlas.json`
- Abgleich mit T8: Produktmenge „Plan weit vom Ist“ identisch (34 Produkte)
- 03.12.2026 abends (Auftrag Koordinator nach Christians Fragen zu Zeitreihen, Stellenplan und „Erfüllungsquote“):
  - `Z_ZEITREIHEN_PRIORITAETEN.md` – Vorschlag, wo Vorjahresreihen am meisten bringen (1 Mittelabfluss, 2 Treffsicherheit
    der Planung, 3 Personal/Stellenplan → T4); Entscheidung bei Christian
  - `A4_MITTELABFLUSS.md` mit eigenem Generator `erzeuge_a4_mittelabfluss.py` (liest DBs, PDFs und Textfassungen nur lesend):
    Investitionen 2019–2027 (Ansatz, Übertrag, Ist, Quote), Teilhaushalte 2024/2025, Breitband und RPA-Beispiele,
    Bauunterhaltung 5211/5221, Faktencheck; `out/a4_pruefungen.txt`, `out/a4_mittelabfluss.csv`, `out/a4_mittelabfluss.svg`
  - Keine DB-Aufnahme: Vorjahreswerte als Textbelege aus Vorberichten, JA 2023/2024 und RPA-Prüfberichten
- **Nachtschicht 03./04.12.2026** (Vorgabe Christian, Checkliste `docs/archiv/NACHTSCHICHT_CHECKLISTE.md` B3–B7, C5; Überwachung Ü):
  - B6/C5 `A5_TREFFSICHERHEIT.md` (neu, Generator `erzeuge_a5_treffsicherheit.py`): Jahresergebnis Plan (Satzung, Nachtrag)
    gegen Ist 2019–2025, Finanzmittelbestand-Prognosen der Pläne 2022–2027 gegen Ist 2021–2025, wandernde Finanzplanung
    2025–2028 aus HH 2024–2027, Faktencheck; `out/a5_pruefungen.txt` (40/40)
  - B5 A3 Abschnitt 2: Plan-Ist je Produkt 2024 (Ansatz HH2025_T1, Ist HH2026_T1) und 2025 (Ansatz HH2026_T1 nach Nachtrag,
    Ist HH2027_T1); Verknüpfung mit den 26 Produkten „Ansatz weit über Ist“; `out/plan_ist_produkte.csv`
  - B3 A1: Rücklage (frei verfügbarer Teil) 2022–2024 aus JA 2023/2024, Erwartungen HH 2025/2026 für 2025/2026, FC-4
    („im HHJ 2026 vollständig aufgebraucht“ – nicht eingetreten)
  - B4 A2: Finanzmittelbestand Ist 2022–2025 gegen Prognosen HH 2025/2026
  - Kopfzeile ohne „Keine Vorjahrespläne“; Belege der Vorjahre werden seitengenau gegen DB-Seitentext bzw. PDF geprüft
    (`out/pruefungen.txt` 95/95)
  - B7 A4: Nachträge 2020 (Investitionen −1.008,1 TEUR auf 20.449,0, REG_2020_NT1_Haushaltsplan S. 26) und 2022 (VE Digitalpakt;
    Investitionsansatz nach Nachtrag nicht im Repo) ergänzt; 2019/2021/2023/2024 laut Vorberichten ohne Nachtrag (76/76)
  - D6 A5 Abschnitt 4 / A1: Jahresergebnis, Zuschussbedarf TH 01–09 und Kreisumlage je Einwohner 2019–2027; Ausreißer
    Kreisumlage 2025 begründet; Hinweis P zu #112 umgesetzt (Ist 2025 „vorläufig“) (A5 50/50, Hauptbefunde 96/96)
  - Nicht lösbar heute Nacht: Vergleich je Einwohner mit anderen Landkreisen (Statistisches Landesamt aus der Cloud nicht
    erreichbar); Ist 2019–2021 nur als vorläufiges, bereinigtes Ergebnis aus Vorberichten (JA 2019–2022 nicht
    im Repo; Christians PC aus); Pläne 2020–2023 nur als Textfassung, Seitenzahlen dort ungeprüft

## Befunde (→ T0 / 05_OFFENE_PUNKTE)
- BEF-T9-08 (A1, 05.12.2026): Genehmigungsverfügung HH 2026 (LVwA_GEN_HH2026 S. 3–4) – Pflicht zum Konsolidierungskonzept
  schon 2026 (§ 100 Abs. 5), erwartet spätestens mit Beschluss HH 2027; Vorlage 2027 enthält keins. Frage 1.4 (Prio A) angepasst.
- BEF-T9-06 (A5/A2): Finanzmittelbestand Ende 2023 laut HH2025_T1 S. 30 35.919,8 TEUR, laut REG_2023_JA_Jahresabschluss
  S. 86 40.849,6 TEUR; Abweichung 4,9 Mio. EUR nicht erläutert. Frage an Kämmerei.
- BEF-T9-07 (A1): HH 2025 (S. 83) und HH 2026 (S. 88) erwarteten, dass die Rücklage 2026 aufgebraucht ist; HH 2027 erwartet
  zum 31.12.2026 noch 19.666,1 TEUR (S. 92). Bilanzwert Rücklage aus Überschüssen 2024 73.015,2 TEUR, davon frei 31.231,0 TEUR
  (REG_2024_JA_Jahresabschluss S. 26) – Verwechslungsgefahr bei Berichten.
- BEF-T9-01 HH2027_VORLAGE S. 1: „Der Bestand der Rücklage beträgt gemäß Jahresabschluss 2025 19,6 Mio. EUR.“ Laut HH2027_T1
  S. 92 beträgt die Rücklage 36.485,6 TEUR zum 31.12.2025 und voraussichtlich 19.666,1 TEUR zum 31.12.2026.
- BEF-T9-02 HH2027_T1 S. 19: „Budget 02-1 Amt für IT & Kommunikation“; laut S. 15 ist 02-1 das Personalamt, 02-4 das Amt für IT.
  (Möglich: andere Budgetnummer 2025.)
- BEF-T9-03 HH2027_T1 S. 121, Spalte 2025: Kreditaufnahme 70.035,0 / Tilgung 72.195,6 TEUR; der Vorbericht nennt für 2025 nur
  einen aufgenommenen Kommunalkredit von 2.000,0 TEUR (S. 20). Zeilen enthalten sonstige Finanzierungsvorgänge; Klärung offen.
- Hinweis R, geklärt (Hinweis P): Tilgung 2027 3.609,5 TEUR (S. 121) = 3.300,0 TEUR Kredittilgung (S. 37) + 309,5 TEUR Ausleihungen an EFA (Anl. 2); in A2 aufgeschlüsselt.
- BEF-T9-04 (A4): 2025 verfügbar 83,8 Mio. EUR (Ansatz 59,7 + Übertrag 24,1), Ist 11,8, Übertrag nach 2026 51,3 Mio. EUR;
  20,8 Mio. EUR weder ausgezahlt noch übertragen und im Plan nicht erläutert (HH2026_T1 S. 19/20, HH2027_T1 S. 20). Frage an Kämmerei.
- BEF-T9-05 (Z): JA 2023 S. 54 „volle Personalaufwendungen eingeplant“, JA 2024 S. 57 „47 freie Planstellen berücksichtigt“ –
  Hinweis auf geänderte Personalkostenplanung (an T4).
- Hinweis: Der Begriff „Haushaltskonsolidierungskonzept“ kommt in keinem Dokument der BV 062/2026 vor (Volltextsuche).

- Korrektur nach R PR #58 (Auftrag P): § 98 Abs. 3 Satz 2 Nr. 2 KVG LSA gilt erst ab 01.01.2028; A2 Abschnitt 3 angepasst
  (2027 nur rechnerischer Hinweis, ab 2028 verfehlt).

## Nächster Schritt
- A4 und Zeitreihen-Vorschlag: Prüfung durch P, Entscheidung Christians zur Rangfolge; bei Zustimmung A5 „Treffsicherheit“
- Prüfung der Zahlen durch Thread P (über den Koordinator), danach Merge
- Atlas-Einbindung der Kernaussagen mit T2 abstimmen
- Offen: Vergleich je Einwohner mit anderen Landkreisen LSA (StaLa 6L202) – Quelle aus der Cloud gesperrt, über Christians PC nachholen

## Anfragen an andere Threads
- T0 ist geschlossen; mit Freigabe Christians (03.12.2026) selbst erledigt: T9 in `00_THREAD_PROTOKOLL.md`, BEF-T9-01…03 als P-19 bis P-21 in `05_OFFENE_PUNKTE.md` (Hinweis bei P-01)
- R (beantwortet 03.12.2026, in A1 Nr. 5.3 und A2 Abschnitt 3 eingearbeitet): (1) Zählt der Finanzmittelbestand als „Liquiditätsreserve“ im Sinne von § 98 Abs. 3 Satz 2 Nr. 2 KVG LSA, wenn der Plan
  Liquiditätsreserven mit 0 ausweist (S. 122)? (2) Ist nach § 100 Abs. 3 KVG LSA für HH 2027 ein Haushaltskonsolidierungskonzept
  erforderlich, wenn der Ausgleich nur mit einer erhofften Ergebnisverbesserung 2026 erreichbar wäre?
- T2: Atlas – `out/hauptbefunde_atlas.json`, Schlüssel `gesamt.hauptbefunde[]` mit `id`, `titel`, `datei`, `kernaussage` (Markdown)
- P: Nachprüfung der Zahlen in A1–A3 gegen PDF, insbesondere Rücklagenrechnung (S. 92), Eigenkapital (S. 22), Plan/Ist 2025
  (S. 19), Liquiditätstabelle (S. 121/122), Umlagegrundlagen (Anl. 3 S. 3)
