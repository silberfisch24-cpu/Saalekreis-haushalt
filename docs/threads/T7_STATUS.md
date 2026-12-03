# T7 – Status

**Stand:** 03.12.2026 (Thread „T7 – Leuna, Kreisumlage & Finanzausgleich“, Auftrag vom Koordinator)

## Auftrag
Wechselspiel verständlich machen: Gewerbesteuer Leuna → Gewerbesteuerumlage (Bund/Land) → Kreisumlage → Kreishaushalt,
inkl. Zeitversatz und Rückkopplungen über den Finanzausgleich LSA. Erklärung, Schema, Rechenbeispiel ±10 Mio. EUR.

## Erledigt
- Bericht `analysen/leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md` (Schema als Mermaid, Normtabelle,
  realer Verlauf 2023 → 2027, Rechenbeispiel ±10 Mio. mit Varianten, Schwellen, Lücken)
- Belegliste `analysen/leuna_kreisumlage/belege.csv` (B01–B42, jede Zahl mit dokument_id + Seite)
- Skript `analysen/leuna_kreisumlage/wirkungsmodell.py` → `wirkungsmodell.json` (Nachrechnung + Rechenbeispiel, für den Atlas)
- Nachrechnung Kreisumlage 2025/2026/2027 aus Umlagegrundlagen (Anl. 3 S. 3) × Hebesätzen: Abweichung ≤ 10 EUR
- Leuna-Schreiben in Anl. 3 Anh. 3 Teil 1 (Scan, PDF-S. 30–37) gefunden und visuell gelesen (Kreisumlage,
  Gewerbesteuerumlage, Finanzkraftumlage 2018–2025)
- Normen: FAG §§ 12, 14, 15, 19 (R-Q02, selbst nachgelesen), § 6 GemFinRefG (gesetze-im-internet.de, XML)

## Nachtrag 03.12.2026 nachmittags (Auftrag P über Koordinator)
- Bericht um § 99 Abs. 3 KVG LSA n. F. (G v. 17.12.2025, R-Q14) ergänzt: Normzeile in Abschnitt 3, neuer Abschnitt 6a
  (Prüfung der Mindestausstattung in Anl. 3 nachgezählt; Leuna 4 von 9 ausgeglichenen Salden 2019–2027), Belege B51–B57

## Nachtrag 03.12.2026 abends (Recherche über Christians Browser, Auftrag Koordinator)
- P-T7-01: Hebesatz GewSt Leuna 2026 und 2027 = 350 v. H. (Haushaltssatzung Leuna 2026/2027 § 5, B58–B59). Pressewert
  470 v. H. nicht bestätigt, Variante aus Bericht und JSON entfernt.
- P-T7-03: Kein FAG 2027 in Kraft (landesrecht.sachsen-anhalt.de, Stand 03.12.2026, letzte Änderung 25.02.2025; B69).
- P-T7-04: GewSt Leuna Ergebnis 2024 71.567.249 EUR; Plan 2025/2026/2027 51,2 / 16,6 / 20,25 Mio. EUR (B60–B63).
  Ist 2023 und Ist 2025 nicht öffentlich gefunden.
- P-T7-02: Berechnungsgrundlagen StaLa nur im geschützten Bereich (Kommunen, Aufsicht) → über Kämmerei des Kreises (B70).
- Neue Befunde BEF-T7-06 (Kreisumlage Leuna 2027: Leuna 30.950.271 vs. Kreis 30.565.047 EUR) und BEF-T7-07
  (Umlage an das Land 2024: Leuna-Haushalt 12,5 Mio. vs. Leuna-Schreiben 25,9 Mio. EUR).
- belege.csv B58–B70; B33 CSV-Quoting repariert (Komma im Hinweis).
- Prüfvermerk P (PR #66, gemergt 03.12.2026): B58–B70 wurden über Christians Browser erhoben und von P **nicht
  unabhängig gegengeprüft** (leuna.de aus der Cloud gesperrt). Geprüft sind innere Stimmigkeit (B65 = B25; Δ B66–B16
  = 385.224 EUR) und der Modelllauf. Vor Übernahme in Faktentabellen erneut gegen die Leuna-PDFs prüfen.

## Nachtrag 03.12.2026 abends (Auftrag P nach PR #67, Abgrenzung durch Koordinator)
- Faktencheck FC-4 Grundsicherungsgesetz LSA § 4 / § 11 Abs. 3 FinAusglG: Ansätze 2027 SoBEZ 464.500 EUR (8,2 % der
  84 % von 6.732.000 EUR) und Umsetzung SGB II (Land) 3.919.200 EUR (6,9 % von 56,8 Mio. EUR); Größenordnung plausibel,
  Verteilungsverordnung nach § 4 Abs. 2 liegt nicht vor. Belege B71–B75, Quelle Q9.
- ÖPNVG § 9 und AufnG § 2 hat der Koordinator an T8 gegeben.

## Nachtrag 03.12.2026 (Frage Christian: Leuna in der mittelfristigen Planung?)
- Faktencheck FC-5: Kreisplan 2028–2030 nur teilweise im Einklang mit Leunas eigener Planung. Leunas Kreisumlage sinkt
  2028 um 25,8 Mio. EUR, die Kreisumlage im Kreisplan nur um 7,65 Mio. EUR; übrige Gemeinden müssten rund 17,8 Mio. EUR
  (+19 %) mehr zahlen (Basis 2027: Kreiswert Leuna 30,57 Mio.; Korrektur nach Prüfung P). Belege B76–B84. Empfehlung: Verwaltung nach angesetzter Leuna-Kreisumlage 2028–2030 fragen.

## Befunde (→ T0 / 05_OFFENE_PUNKTE)
- BEF-T7-05 Anh. 2 Bad Lauchstädt Ist 2025 „1.530.4“ (Druckfehler, ohne Einfluss auf die Zählung)
- BEF-T7-01 Saldo lfd. VT Leuna 2023: Anh. 2 176.308,1 TEUR vs. Leuna-Schreiben 176.322.141,95 EUR
- BEF-T7-02 Druckfehler Anl. 3: S. 7 „Mio. EUR“ statt TEUR; S. 9 „TEUR“ statt Mio. EUR
- BEF-T7-03 Anl. 3 Anh. 1 S. 5–7 leer; keine Hebesatz-Tabelle je Gemeinde enthalten
- BEF-T7-04 Anl. 3 S. 1: FAG „vom 28.03.2024“ vs. Bek. 20.03.2024
- BEF-T7-08 SKZ Grundsteuer B 2024: Anl. 3 HH 2025 S. 2 „21765937“ vs. Anl. 3 HH 2026 S. 3 21.248.440 EUR; nur der zweite Wert trifft die Festsetzung 2024
- BEF-T7-09 Festsetzung KU 2021: HH 2022 S. 29 94.055.469 EUR vs. HH 2023 S. 25 94.055.482 EUR (Δ 13 EUR)

## Offene Punkte / Lücken
- P-T7-01 weitgehend geklärt (350 v. H. 2026/2027); genauer Satz 2022–2025 offen, für das Modell ohne Belang. Anh. 1 der Anl. 3 2024–2026 enthalten keine Hebesätze (geprüft). **Wartet auf PC** (Haushaltssatzungen Leuna 2022–2025, leuna.de)
- P-T7-02 offen: FAU in Umlagekraftmesszahl? → Festsetzungsbescheid FAG 2026 / vorläufige Berechnung 2027 bei der Kämmerei des Kreises erfragen
- P-T7-03 geklärt (Stand 03.12.2026); bei Beschluss eines FAG 2027 Sätze §§ 12, 14, 15 prüfen
- P-T7-05 offen (Frage an Kämmerei): Anstieg Kreisumlage Farnstädt 2025–2027, Teutschenthal 2025, Petersberg 2025/2027
- P-T7-04 teilweise geklärt; Ist 2023/2025 offen. **Wartet auf PC** (Jahresabschlüsse Leuna 2023/2025 oder HH-Plan Leuna 2028, leuna.de; Christians PC aus)

## Anfragen an andere Threads
- T2: Ansicht „Leuna & Kreisumlage“ im Haushaltsatlas aus `wirkungsmodell.json` + `belege.csv` (Vorschlag in PR)
- P: Prüfung PR #22 inkl. der visuell gelesenen Scan-Werte B24–B32, B40 (laut Koordinator vor Merge)

## Nachtrag 03.12.2026 abends: Gegencheck Kreisumlage mit den Gemeinden (FC-6)
- Auftrag Christian „Gegencheck mit allen Kommunen“; Koordinator: FC-6 mit den ersten Funden, danach fortschreiben.
- Gefunden (8 größte Zahler): Leuna, Merseburg, Schkopau, Landsberg (nur vorl. HH 2026). Belege B85–B98, Quellen Q10–Q12.
- Ergebnis: 2027 setzen die 4 Gemeinden 3,1 Mio. EUR mehr an als der Kreis (ohne Landsberg 0,8 Mio.). 2028 planen sie
  28,3 Mio. EUR weniger als im eigenen Ansatz 2027 (25,2 Mio. weniger als der Kreisansatz 2027), der Kreis insgesamt nur 7,65 Mio. weniger → übrige 16 Gemeinden müssten +32 % zahlen.
- Nicht gefunden: Kabelsketal (nur Infovorlage), Teutschenthal (kein öffentliches Ratsinfo); Bad Dürrenberg, Wettin-Löbejün
  und die übrigen 12 Gemeinden in Arbeit.
- Anfrage an die Kämmerei (Aufteilung 2028–2030 je Gemeinde) als Textbaustein: `/mnt/project-files/t7/Anfrage_Kaemmerei_Kreisumlage_2028-2030.md`.

- Fortschreibung (PR nach #87): Bad Dürrenberg (Plan Stand 16.09.2025, S. 108) und Wettin-Löbejün (S. 154) gefunden,
  B99–B106, Q13–Q14. Jetzt 6 Gemeinden = 64 % der Kreisumlage 2027: 2027 +3,1 Mio. ggü. Kreis; 2028 −28,4 Mio. ggü.
  eigenem Ansatz 2027; übrige 14 Gemeinden müssten 2028 +40 % zahlen. Belegseiten in /mnt/project-files/t7/belege/.

- Abschluss Suche (alle 20 Gemeinden): Querfurt (1. NT 2026, S. 106) und Braunsbedra (NT 2026, S. 41–42) gefunden, B107–B117,
  Q15–Q16. 8 Gemeinden = 71 % der KU 2027; übrige 12 müssten 2028 +50 % zahlen. Nicht veröffentlicht: Teutschenthal,
  Salzatal, Petersberg, VG Weida-Land (6). Nicht auswertbar (Download blockiert): Kabelsketal, Mücheln. Nicht gefunden:
  Bad Lauchstädt.

## Nachtrag Nachtschicht 03./04.12.2026: Langfristreihe Kreisumlage (Auftrag Ü, Checkliste B12, H9, C4)
- Neuer Abschnitt 4a im Bericht, FC-7, Kurzfassung Punkt 6; Belege B118–B177; Reihe je Gemeinde 2019–2027 in
  `zeitreihe_kreisumlage_gemeinden.csv` (180 Werte, je Wert Dokument + Seite), Skript `zeitreihe_kreisumlage.py`.
- Quellen: Vorberichte HH 2020, Entwurf 2021, Teilextrakte 2022/2023, Anl. 3 2024–2027, Teil I HH 2025/2026 (Finanzplanung 418200).
- Prüfung: Summe der 20 Gemeinden = gedruckte Summe in allen 9 Jahren (Δ 0); Festsetzung aus Grundlagen × Hebesätzen
  nachgerechnet, Δ 1–12 EUR in allen Jahren.
- Ergebnis: übrige 19 Gemeinden 70,0 → 96,5 Mio. EUR (2019 → 2026, +38 %, alle 19 steigend); Leuna 10,1–85,9 Mio. EUR;
  Finanzplanung t+1 bis t+3 lag 1–16 Mio. EUR daneben.
- Hebesatz Leuna 2022–2025 steht nicht in den Anlagen (P-T7-01); Ist-Aufkommen Leuna 2023/2025 offen (P-T7-04): beide wartet auf PC.
- Nicht möglich ohne neue Quellen: Finanzplanung 418200 aus HH 2022–2024 (nur Teilextrakte S. 1–80 bzw. Kurzfassung).

## Nachtrag 03.12.2026 spät: Kreisumlage je Einwohner (Vorgabe Christian, Ü Checkliste D6)
- Abschnitt 4b im Bericht, Kurzfassung Punkt 7; `kreisumlage_je_einwohner.csv` (180 Werte), Skript `kreisumlage_je_einwohner.py`; Belege B178–B190.
- Einwohner aus dem Vorbericht des jeweiligen Haushalts (S. 7), nicht aus Anl. 3: Anl. 3 enthält keine einheitliche Einwohnertabelle.
  Summe der 20 Gemeinden = Kreissumme in allen 8 Haushalten. HH 2021 (Entwurf) übernimmt Stand 31.12.2018.
- Ergebnis: übrige 19 je EW 410 → 573 EUR (2019 → 2026, +40 %); Leuna 1,7- bis 13,7-faches des Medians.
- Plausibilität: 40 Auffälligkeiten bei 12 Gemeinden; Leuna begründet, Industriestandorte und kleine Gemeinden plausibel,
  offen als Frage P-T7-05: Farnstädt 2025–2027, Teutschenthal 2025, Petersberg 2025/2027.
- Gegenprobe Kreisumlage 2018–2025 gegen Anl. 3 HH 2027 S. 5: Δ 34.933 EUR (0,004 %).

## Nächster Schritt
- Wenn Christians PC an ist: Haushaltssatzungen Leuna 2022–2025 (Hebesatz) und Jahresabschlüsse 2023/2025 (Ist GewSt) holen.
- Antwort der Kämmerei abwarten (Aufteilung 2028–2030 je Gemeinde); danach Atlas-Hinweis an T2.
- Nach Klärung P-T7-02 (Kämmerei) Variante A/B festlegen.
