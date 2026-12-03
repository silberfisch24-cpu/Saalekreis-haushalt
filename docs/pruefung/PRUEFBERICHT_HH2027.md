# Prüfbericht – Datenbank HH 2027 (PR #6)

**Prüfgegenstand:** `db/haushalt.sqlite` (Schema 0.2) auf Branch `claude/project-thread-y98hhy`, Commit `17c84ca`
**Quellen:** `raw/pdf/2027_Vorlage_*` (BV 062/2026, Planstand „Vorlage“)
**Prüfauftrag:** Christian, 03.12.2026: „Überprüfe die Ergebnisse des Parsers mindestens mit intensiven, unabhängigen Stichproben. Die Datenbasis muss sitzen!“
**Prüfdatum:** 03.12.2026 · Prüf-Thread „P – Prüfung Parser HH 2027“

## Urteil

**Endurteil auf Commit `d433c2c`: freigabefähig JA** (Abschnitt 8). Ursprünglicher Stand 17c84ca: nein, noch nicht. Die erfassten **Beträge sind in allen geprüften Bereichen korrekt**
(Wert, Vorzeichen, Jahr/Spalte, Einheit). Nicht freigabefähig ist die DB wegen **Zuordnungs- und
Typisierungsfehlern**, die Auswertungen verfälschen würden:

| Nr. | Befund | Wirkung | Bereich |
|---|---|---|---|
| F1 | „darunter“-Zeilen und Gesamtzuschuss in Anl. 1 als `Detail` typisiert | Doppelzählung freiwillige Leistungen (2027: 7.276.600 € statt 3.590.950 €) | Anl. 1 S. 96–97 |
| F2 | Maßnahme-Nummern in Tiefbau-Anlagen verschoben (Nachbarzeile) | Falsche Maßnahmezuordnung bei 58 Detail- und 25 Summenzeilen | Anl. 2 S. 103–105, Anl. 3 S. 110–112 |
| F3 | Falscher Objektkontext „VG Burg-Café - 18 (Wettin)“ (von T2 selbst gemeldet) | Falsche Objektzuordnung | Anl. 2 S. 98–105 |
| F4 | `wert` mit planstand „Entwurf“ auf Konto-Ebene enthält Maßnahmebeträge statt Kontosummen | Entwurf-/Vorlage-Vergleich auf Kontoebene falsch | Anl. 2 BV |

Nach Korrektur von F1–F4 und erfolgreicher Nachprüfung (Abschnitt 6) empfehle ich die Freigabe.
Die Nebenbefunde N1–N8 können nachgezogen werden und stehen einer Freigabe nicht entgegen.

## 1. Methode

- **Unabhängige Extraktion:** PyMuPDF 1.28 (T2 nutzt pdfplumber/pdftotext). Keine Nutzung von T2-Skripten,
  -Tests oder -Textextrakten. Werkzeuge in `docs/pruefung/werkzeuge/`.
- **Spaltenzuordnung über Koordinaten:** Jahreskopf-Positionen (2025 … 2030, VE-Spalte als doppeltes Jahr)
  bestimmen die Spalte; die Textreihenfolge wird nicht verwendet (im Teilfinanzplan ist sie durcheinander).
  Gedrehter Randtext wird verworfen.
- **Zeilen:** über Linien (`get_drawings`) bzw. y-Cluster der Zahlen; Abgleich mit DB-Vektoren per Sequenzabgleich.
- **Sichtprüfung:** Jede vom Werkzeug gemeldete Abweichung wurde am gerenderten Seitenbild entschieden.
  Alle Werkzeug-Fehltreffer waren Werkzeugartefakte, keiner ein DB-Fehler (außer den Befunden unten).
- **Stichproben:** geschichtet, Zufall mit festem Seed (7, 99), damit reproduzierbar.

## 2. Umfang und Ergebnisse je Schicht

| Schicht | Umfang | Ergebnis |
|---|---|---|
| Ergebnis-/Finanzplan, alle Ebenen (Gesamt, Teilhaushalt/Budget, Produkt, Sachkonto), 2025–2030 | **Vollvergleich 50.022 Werte** | 0 Abweichungen in Wert, Vorzeichen, Jahr, Art |
| Seitenkopf Produkt/Teilhaushalt ↔ `produkt_nr`/`budget_kz` | 50.046 Werte | 0 Abweichungen |
| Verpflichtungsermächtigungen (Spalte VE + Fälligkeiten „VE-Vert“) | alle VE-Zeilen + 24 Fälligkeiten | korrekt; Summe 34.080.100 € = Satzung S. 9 |
| Produktliste (Übersicht S. 117–118 ↔ DB ↔ Produktblätter) | 147 Produkte | 147/147 |
| Produktstammdaten (Nr., Bezeichnung, VbE, Bindung, Verantwortung) | 40 | 40/40 (3 ohne VbE wie im Druck) |
| Amtszuordnung (`budget_produkt`, S. 15) | 187 | 187/187, inkl. Auflösung Produktgruppen |
| Stellenplan (Kern, Sondervermögen, Teilpläne, Nachwuchs; Soll 2027, Soll 2026, Ist; Detail/Summe) | 390 (2 Seeds) | 390/390 Werte korrekt |
| Vorbericht Stellenübersicht (S. 38/40) | 84 | 84/84 |
| Kennzahlen | 200 | alle vorhandenen Werte korrekt; s. N4–N6 |
| Anlagen 1–3 (freiwillige Leistungen, Erhaltung, Investitionen, Rücklagen, VE-Übersicht) | ca. 290 Einzelwerte + Rastervergleich **aller** Zeilen Anl. 2/3 | Beträge und TEUR→EUR korrekt; VE-Übersicht 59/59; Zuordnungsfehler F1–F3 |
| Anl. 2 BV (`planaenderung`) | 84 | 84/84 Werte auf der Seite gefunden; F4 |
| Gemeindewerte (Anl. 3 Anh. 2) | 180 | 180/180 |
| Sichtprüfung gerenderter Seiten | u. a. S. 96, 97, 103, 104, 108, 110, 112, 126, 630, 700, 742 | korrekt |

**Vollständigkeit:** Jede Plan-Seite hat DB-Werte; Seiten ohne Werte sind Produktinfo-/Kennzahlseiten
oder (Teil I S. 1, 2, 8, 119, 125, 302 …) per Sichtprüfung leer bzw. Titelseiten.
**Vorzeichen:** wie gedruckt (Aufwand positiv, Salden negativ). **Einheiten:** EUR-Pläne in EUR,
Anl. 2/3 und Rücklagen in TEUR gedruckt und korrekt ×1000 umgerechnet.
**Duplikate:** keine auf dem vollen Schlüssel. Die 23 „doppelten“ Stellen sind getrennt gedruckte Zeilen;
2 Kennzahl-Duplikate sind dokumentierte Druckfehler.

## 3. Fehlerliste (freigaberelevant)

### F1 – Doppelzählung in Anl. 1 (freiwillige Leistungen)
- S. 96: `anlage_zeile` zeile_id **106** („Gesamtzuschuss für freiwillige Aufgaben“) und die fünf kursiven
  „darunter“-Zeilen zu 41431 (zeile_id **73–77**) sind als `Detail` typisiert.
- Folge: Summe aller Detail-Zeilen 2027 = **7.276.600 €**, gedruckt **3.590.950 €**.
- S. 97: zeile_id **116** (11171.414107-13.00104, ÖGD-Pakt Förderung) als `Detail` ohne Sachkonto → 27,3 TEUR doppelt.
- **Soll:** Gesamtzuschuss als `Summe`, „darunter“-Zeilen als eigener Typ (z. B. `Davon`), nicht summierbar.
  Kontrolle: Summe Detail = gedruckte Gesamtsumme.

### F2 – Verschobene Maßnahme-Nummern (Tiefbau)
- Anl. 2 Tiefbau S. 103–105: 20 Detail- + 1 Summenzeile; Anl. 3 Tiefbau S. 110–112: 37 Detail- + 24
  Summen-/Zuschuss-/Rekapitulationszeilen. Die Zeilen tragen die Nummer einer Nachbarmaßnahme.
- Beispiele: 02.0059 (16,2/10/14/7,5/8,5 TEUR) als 02.0050; S. 110: 02.0000 Grunderwerb als 02.0002,
  K 2064 Kütten (865,0 TEUR) als 02.0000; S. 112: K 2178 03.0031 als 03.0047; Rekapitulation S. 112 mit 05.0007.
- S. 103: Zeile „02. 522100“ mit sachkonto 522110 (zeile_id 230); Zeile 522110 (zeile_id 231) ohne Sachkonto
  und ohne Bezeichnung.
- Die falschen Nummern setzen sich in `wert.massnahme_nr` bzw. Schlüssel fort. Die **Beträge** stehen in
  der richtigen Zeile.
- Vollständige Liste je Zeile mit DB- und Druckwert: `docs/pruefung/P_F2_massnahmen_tiefbau.csv`.
- **Soll:** Maßnahme = letzte im Druck *über* der Zeile stehende Nummer `\d\d\.\d{4}` desselben Blocks;
  Summenzeilen ohne Maßnahme.

### F3 – Objektkontext „VG Burg-Café“ (T2-Befund, bestätigt)
- Von T2 gemeldet: 106 Zeilen Anl. 2 Hochbau S. 98–102 mit Kontext „VG Burg-Café - 18 (Wettin)“, auf S. 98
  fehlt bei einer 521102-Zeile Produkt 24321. Zusätzlich gefunden: auch die Tiefbau-Zeilen S. 103 tragen
  diesen Kontext.
- Korrektur durch T2 angekündigt; Nachprüfung steht aus (Abschnitt 6).

### F4 – „Entwurf“-Werte auf Konto-Ebene (Anl. 2 BV)
- `wert`-Zeilen mit planstand „Entwurf“ auf Ebene konto enthalten Maßnahmebeträge, keine Kontosummen.
- In 12 Ergebnisplan-Zeilen gilt Entwurf ≠ Vorlage − Differenz. Beispiel 35172.545501: Entwurf 0, Vorlage
  207.200, tatsächliche Änderung +81.500.
- Doppelte Schlüssel auf Planebene: 11171.521102, 35172.414107, 54211.681100, 54211.785200.
- **Soll:** Entwurf = Vorlage − Summe der Änderungen je Konto, oder Entwurf nur als Änderungssatz
  (`planaenderung`) führen, nicht als Kontowert.

## 4. Nebenbefunde (nicht freigabehindernd)

- **N1** Stellenplan Nachwuchs S. 278: `funktion`/`besoldung_eg` doppelt („Auszubildende Auszubildende“, „TVAÖD TVAÖD“).
- **N2** Beamte „Summe“/„insgesamt“ tragen gruppe „Laufbahngruppe 1 - 2. Einstiegsamt“, obwohl gruppenübergreifend.
- **N3** Kennzahlen: `spalte` läuft auf einigen Seiten (700, 742) 2–7 statt 1–6.
- **N4** 14 Kennzahlwerte mit fehlerhaftem Druck werden stillschweigend verworfen und nicht in `pruefung`
  dokumentiert: S. 355 „2.2000“; S. 383 „-184.7000,00“, „-508.,89“; S. 444 „-9.00,00“; S. 447 „-65.76“;
  S. 481 „2.320.00“ (5×) und „-33.97“ (3×); S. 625 „200.000,“. Soll: als Befund in `pruefung` eintragen.
- **N5** Geteilte Kennzahl-Bezeichnungen: S. 735 „Veranlagte Haushalte (Objekte) Landkreis“ als zwei Namen
  (4 + 2 Werte); S. 700 vermischte Bezeichnung „Belehrungen) - online (getrennte“.
- **N6** S. 447: 2028–2030 positiv gedruckt (1.257,71), so erfasst – Quellbefund, kein DB-Fehler.
- **N7** Gemeindewerte Anl. 3 Anh. 2: Einheit TEUR steht nicht auf der Seite, von T2 angenommen; Annahme dokumentieren.
- **N8** Nachwuchs-Ist mit Stichtag 01.10.2026 – entspricht dem Druck, Hinweis für Auswertungen.

## 5. Abdeckungslücken (keine Fehler, aber für Recherche wichtig)

- Anl. 3 Anh. 1 S. 1–4 (Gemeindedaten, Hebesätze/Kreisumlage-Tabellen in TEUR) und die Abwägungstabellen
  der Anl. 3 sind nur als Seitentext erfasst, nicht strukturiert. Anh. 1 S. 5–7 sind leer.
- Anl. 3 Anh. 3 (78 Scanseiten der Gemeinden): nur OCR, auf vielen Seiten sehr schlecht (u. a. Teil 1
  S. 26, 36, 37, 40; Teil 2 S. 3–5, 7, 32–35). Zu Recht keine Zahlen übernommen; die Volltextsuche ist dort
  aber unzuverlässig. Für das Briefing (Kreisumlage) im Zweifel das PDF-Bild heranziehen.
- Teil II (Wirtschaftspläne) nur als Text.
- Hinweis: 32.832,0 TEUR VE auf S. 21 beziehen sich auf HH 2026 – kein Widerspruch zur VE-Summe 2027.

## 6. Nachprüfung nach Korrektur

Siehe Abschnitt 7.

## 7. Nachprüfung auf Commit `c7074b0` (03.12.2026)

**Urteil: freigabefähig nein – zwei kleine Restkorrekturen (F4, F5).** Danach genügt eine gezielte
Gegenprüfung dieser beiden Punkte; eine erneute Gesamtprüfung ist nicht nötig.

**Unverändert geblieben (Tabellenvergleich alt ↔ neu):** alle Tabellen außer `anlage_zeile`, `wert`,
`pruefung` und Suchindex sind identisch; alle 53.030 `wert`-Beträge (Seite, Plan, Jahr, Art, Betrag)
identisch. Die Stichprobenergebnisse aus Abschnitt 2 gelten damit fort.

| Prüfung | Ergebnis |
|---|---|
| Vollvergleich Ergebnis-/Finanzpläne | erneut 50.022 Werte + 24 VE-Fälligkeiten, 0 Abweichungen |
| **F1** Anl. 1 Typisierung | **behoben.** T2s Lesart ist richtig: Obersumme 41431 (94.700 € = 2.300 + 10.000 + 8.100 + 69.300 + 5.000, die fünf „darunter“-Zeilen) war die Doppelzählung; jetzt `Summe`. Summe Detail = Gesamtzuschuss in allen Jahren (2025: 4.633.420,03 €; 2026: 3.720.700 €; 2027: 3.590.950 €). Meine Formulierung in Abschnitt 3 (darunter-Zeilen) war ungenau, die Wirkung dieselbe. |
| **F2** Maßnahme-Nummern Tiefbau | **behoben.** Rastervergleich S. 103–105 und 110–112: alle Schlüssel korrekt; die verbleibenden Werkzeugmeldungen (S. 111 Z. 398, S. 112 Z. 426, Z. 444–446, Summenzeilen ohne Schlüssel) sind per Sichtprüfung Seitenwechsel-/Werkzeugartefakte, DB richtig. Z. 230/231 (S. 103) mit Sachkonto 522100/522110 und Bezeichnung korrekt. |
| **F3** Objektkontext | **behoben.** „VG Burg-Café - 18 (Wettin)“ nur noch auf den zwei eigenen Zeilen (S. 98); alle Objektkontexte Anl. 2 S. 97–105 gegen den Druck geprüft (S. 98 per Seitenbild). Produkt 24321 bei 521102 S. 98 gesetzt. Kleinigkeit: Kontext „VG Kirchplan Querfurt - 1 H3H-Vermerk …“ ist im Text verstümmelt (Druck: „- 13“ und „HH-Vermerk“). |
| Hochbau Anl. 2/3 S. 97–102, 106–109 | Ergebnis wie vor der Korrektur (nur bekannte Werkzeugartefakte) |
| T2-Quellbefund S. 112 FAG 2028 | **bestätigt.** „Zuwendungen vom Land - FAG“ 2028 = 5.175,2 TEUR = 2.421,1 + 2.754,1 („Stadt und Land“); Gesamtzeile 4.434,9 rechnet die Zeile „Stadt und Land“ nicht erneut ab. In der DB sind beide Rekapitulationszeilen `Summe`, also keine Doppelzählung. |
| **F4** Entwurf auf Kontoebene | **offen, unverändert.** 69 `wert`-Zeilen planstand „Entwurf“, ebene „konto“, teils mit Maßnahme-Nr.; bei 12 Kontoschlüsseln gilt Entwurf ≠ Vorlage − Summe Änderungen (z. B. 35172.545501: Entwurf 0, Vorlage 207.200, Änderung +81.500; 11171.521102: zwei Entwurfszeilen 650.000/402.000 für Maßnahmen 01.0201/01.0213). |

### F5 (neu) – Finanzierungszeile in Anl. 2 Hochbau als `Detail`
- S. 97, zeile_id **116** „11171.414107-13.00104 100 % - ÖGD-Pakt / Umsetzung Fördermittel in InvestitionsHH“
  (Ertragskonto 414107, 27.300 € in 2026) ist `Detail`. Der Druck addiert sie nicht: „07-11171-521102 gesamt“
  2026 = 27,3 TEUR = nur Zeile 115. Summe der Detail-Zeilen ergibt 54.600 € → Doppelzählung 27.300 €.
- Einziger Fall: Abgleich aller „… gesamt“-Zeilen der Anl. 2 gegen ihre Detail-Zeilen ergab nur diese Abweichung.
- **Soll:** Zeilentyp `Nachrichtlich` (oder eigener Typ Finanzierung).

### Was für „ja“ fehlt
1. F4: Entwurfswerte entweder als ebene „massnahme“ führen oder je Konto korrekt summieren
   (Entwurf = Vorlage − Summe der Änderungen); alternativ Entwurf nur in `planaenderung`.
2. F5: Zeile 116 umtypisieren.
3. Empfohlen (nicht freigabehindernd): Nebenbefunde N1–N5 und Kontexttext „Kirchplan Querfurt“.

## 8. Gegenprüfung auf Commit `d433c2c` (03.12.2026) – Endurteil

**Urteil: freigabefähig JA.**

**Unverändert gegenüber `c7074b0`:** alle `wert`-Zeilen außer planstand „Entwurf“ (Seite, Plan, Jahr, Art,
Betrag identisch), alle Tabellen außer `anlage_zeile` (nur Z. 116 und 229), `stelle` (nur Textfelder),
`wert` (Entwurf) und `pruefung`. Der Vollvergleich der Pläne (Abschnitt 7) gilt damit fort.

| Punkt | Ergebnis |
|---|---|
| **F4** Entwurf | **behoben.** 53 Entwurfszeilen, ebene konto, Ergebnisplan 2027, ohne Maßnahme, ohne Doppelschlüssel. Für alle 53 gilt Entwurf = Vorlage (genau eine Kontozeile) − Σ Änderungen Anl. 2; Herleitung im Feld `hinweis`. Ohne Entwurf bleiben 5 Änderungskonten: 41411.414003 und 41441.531809 (Quellbefund, in `pruefung` als offen dokumentiert; 41411.531809 S. 692 = 25.000 € bestätigt) sowie „verschiedene“/„Schulen“ (kein einzelnes Sachkonto, Ableitung nicht möglich – sachgerecht). Investitions-, Finanzierungs- und VE-Änderungen nur in `planaenderung`. |
| **F5** Z. 116 S. 97 | **behoben**, jetzt `Nachrichtlich`; „07-11171-521102 gesamt“ = Summe der Detailzeilen. Z. 229 (S. 102 „Zuschuss“) jetzt `Summe`, sachgerecht. |
| **N1** Nachwuchs S. 278 | **behoben**, Dopplungen in `funktion`/`besoldung_eg` entfernt (122/124 Zeilen); `anzahl` unverändert. |
| **N2** Gruppe bei Summen | **behoben**, 252 Beamten-/Beschäftigten-Summenzeilen ohne Gruppe. Stichprobe Org. 11112: „Insgesamt“ 2,0 = 1,0 (LG 2/2. EA) + 1,0 (LG 2/1. EA), also gruppenübergreifend – richtig. |
| **F2** drei von T2 bestrittene Zeilen | **T2 hat recht, DB richtig.** S. 111 (115/1.562/1.602 TEUR) gehört zu 02.0038, S. 112 oben „(Richtung Erdeborn)“ zu 02.0080 (Fortsetzung von S. 111), Radweg K 2267 zu 05.0007 (Kopfzeile „54211.05.0007“ im Seitenbild). Diese Zeilen hatte ich in Abschnitt 7 bereits als Werkzeugartefakte (Seitenwechsel) eingestuft; sie waren nie Teil von F2. |

**Verbleibend, nicht freigabehindernd (Folge-PR):** N3 (Kennzahl-Spaltenindex), N5 (geteilte
Kennzahl-Bezeichnungen), verstümmelter Kontexttext „VG Kirchplan Querfurt - 1 H3H-Vermerk“ (S. 98),
Abdeckungslücken aus Abschnitt 5 (Anl. 3 Anh. 1 nur Text, Scanseiten Anl. 3 Anh. 3 nur OCR).

## 9. Prüfung Folge-PR #12 (Commit `9dd0bbf`, 03.12.2026)

**Urteil: freigabefähig JA.** Gegenstand: Gemeinde/Ort (E-010), Aufgabenart-Felder, Planstand „Vorlage“ (E-013),
Textkorrekturen. Vergleich der DB von PR #12 mit der DB auf `main` (`e33cf7f`).

| Prüfpunkt | Ergebnis |
|---|---|
| Beträge unverändert | **ja.** `wert`: alle 52.961 verbleibenden Zeilen identisch in Dokument, Seite, Ebene, Schlüssel, Produkt, Sachkonto, Maßnahme, Plan, Jahr, Art, Betrag, Anlagenzeile; geändert nur `planstand` (Beschlussvorlage → Vorlage) und bei 75 Zeilen der Positionstext. Entfernt genau die 53 abgeleiteten Entwurfswerte. `stelle` und `planaenderung` bis auf den Planstand identisch. `kennzahl`: alle 3.008 Werte identisch; geändert Spaltenindex und Bezeichnungen (N3/N5) sowie Einheit „Anzahl“ für 4 Werte S. 735. Unverändert: `budget`, `budget_produkt`, `produkt`, `konto`, `seite`, `gemeinde_wert`, Textabschnitte. |
| Planstand „Vorlage“ (E-013) | durchgängig umgestellt (`wert`, `stelle`, `kennzahl`, `planaenderung`, 12 Dokumente) |
| Differenzsicht `v_aenderung_vorlage` = Anl. 2 | **ja.** 75 Zeilen = 75 Detailposten der Anl. 2 (die 84/84 in Abschnitt 2 gegen den Druck geprüft), keine Vervielfachung durch den Join. Summe der Detailposten = gedruckte Summenzeilen (Erträge −3.772.800, Aufwendungen 423.900, Inv. Einz. −2.879.400, Ausz. −3.730.100, Fin. Einz. −845.700, Ausz. 52.000). Ansatz Vorlage fehlt sachgerecht bei 7 Ergebnisplan-Posten (41411.414003, 41441.531809, „verschiedene“, „Schulen“) und bei allen Investitions-/Finanzierungsposten. |
| Objektüberschriften Anl. 3 Hochbau S. 106–109 | **richtig.** Alle 21 geänderten Zeilen gegen den Druck geprüft (S. 107/108 per Seitenbild); Überschrift steht jetzt bei der eigenen Maßnahme (z. B. „SK Prof. Otto Schmeil Gröbers“ bei 01.0136, „Zentrale schulbezogene Leistungen“ bei 01.0200). |
| Kontext S. 98 | richtig: „VG Kirchplan Querfurt - 13“; HH-Vermerke aus den Kontexten entfernt |
| N3 Kennzahl-Spalten | behoben, S. 700/742 jetzt 1–6 |
| N5 Kennzahl-Bezeichnungen | behoben (S. 700, 735 u. a.; alle 504 Bezeichnungen wortweise auf ihrer Seite gefunden, außer dem Zusatz „davon“ S. 38). **Rest (Kleinigkeit):** S. 745 „Anzeigebestätigungen“ und S. 748 „Biotopkartierungen/“ hängen an der Zeile darüber statt am Anfang der eigenen Zeile (Seitenbild); Werte richtig zugeordnet. |
| Gemeinde-/Ortszuordnung | **keine geratene Zuordnung gefunden**, Einzelheiten unten |

**Gemeinde-/Ortszuordnung im Einzelnen**
- Vollprüfung aller 356 Anlagen-Zuordnungen: Der Ort steht in jedem Fall im angegebenen Feld der Zeile
  (Kontext/Bezeichnung/Bemerkung). In 340 Fällen steht er auch auf derselben Druckseite; die 16 übrigen
  erben die Objektüberschrift von der Vorseite (S. 98–100, 107) oder sind die dokumentierte Druckform
  „Möhstinsdorf“ → Mösthinsdorf (S. 110).
- Alle 97 verschiedenen Paare Ort → Gemeinde durchgesehen. Die nicht offensichtlichen Paare habe ich
  unabhängig an den Gemeindeartikeln nachgeprüft (Beuditz, Naundorf → Kabelsketal; Krimpe, Gorsleben, Pfützthal,
  Schwittersdorf → Salzatal; Trebitz → Petersberg/Ortschaft Wallwitz; Deutleben → Wettin-Löbejün; Braschwitz,
  Plößnitz → Landsberg). Alle bestätigt.
- Mehrdeutige Namen (Ostrau, Naundorf, Trebitz, Zscherben) sind nur über eindeutige Nachbarorte derselben
  Straßenzeile aufgelöst (z. B. „K 2133 Ostrau - Drobitz - Kütten“ → Petersberg). Alle vier Auflösungen sind richtig.
- 2 Orte bleiben „offen“: Friedrichsbad und „Zachswitzsch“. Hinweis: „Zachswitzsch“ ist vermutlich die
  Druckform von Zaschwitz (Wettin-Löbejün, Ortschaft Wettin). Ein Alias wie bei Möhstinsdorf wäre möglich,
  offen lassen ist aber vertretbar.
- 33 Produktstandorte: jeweils aus Produktbezeichnung oder Objektüberschrift der Anlagen belegt, richtig.
  Hinweis: Die BBS (23111) wird nach Anl. 2 S. 101 Leuna zugeordnet. Andere Standorte der BBS bildet das nicht ab.
- Ortsteilverzeichnis: 325 Einträge, 18 von 20 Gemeinden. Quelle ist je Eintrag der Wikipedia-Gemeindeartikel
  mit Abrufdatum, also eine Sekundärquelle. Für die Hauptsatzungen wäre sie bei Bedarf nachzuschärfen.

**Hinweis zur Nutzung (kein Fehler):** `v_wert_gemeinde` enthält alle Ebenen (gesamt, budget, produkt, konto)
sowie Anlagenwerte nebeneinander. Summen je Gemeinde sind nur mit Filter auf eine Ebene bzw. Planart sinnvoll.
Produktstandorte gelten für alle Werte des Produkts. Mehrere Gemeinden einer Straßenzeile erscheinen als
„A; B“ und werden nicht aufgeteilt.

**Nicht geprüft:** Aufgabenart-Blocksummen. Die Tabelle `aufgabenart` ist in PR #12 noch leer und wird erst
mit PR #8 geladen. Diese Prüfung gehört zur Prüfung von PR #8.

**Altbefund am Rand (unverändert seit #6):** In `planaenderung` trägt der Saldo „Investitionsplan“
(850.700 = −2.879.400 + 3.730.100) den Teil „VE“. Er ist keine VE-Summe. Der einzige VE-Posten ist 3.060.100 (K 2267).

## 10. Prüfung PR #22 – T7 Wirkungsmodell Leuna / Kreisumlage / FAG (Commit `d0fef55`, 03.12.2026)

**Urteil: freigabefähig – ja.** Kein Zahlenfehler gefunden; eine Kennzeichnungs-Empfehlung (10.5).

### 10.1 Belege B01–B42 gegen PDF/DB (Vollprüfung, keine Stichprobe)
- B01–B03 Hebesätze 39/41/45 v. H.: HH2027_T1 S. 9 (§ 5 Satzung) und HH2027_ANL3 S. 2 ✓.
- B04–B16 Umlagegrundlagen je Art, Summen, Kreisumlage gesamt/Leuna 2026/2027: HH2027_ANL3 S. 3; Leuna-Zeile auch
  HH2027_T1 S. 29 (30.565.047 / 13.678.844 / +16.886.203) ✓.
- B17/B18 und Konten 418200/411101: HH2027_T1 S. 765 und DB `wert` (Ergebnis 2025 177.070.329 / 0; Ansatz 2027
  123.654.700 / 21.038.700) ✓. B19–B23: HH2027_T1 S. 28 ✓ (B23 = Zwischensumme ohne Investpauschale/Straßenbau).
- B33–B35 (Anh. 2, Leuna-Zeile), B36–B39 (Anh. 1, Spalte Leuna) ✓. B41 51,50 % / Durchschnitt 40,76 % (ANL3 S. 4) ✓.
  B42 −35.019,9 TEUR (ANL3 S. 8) ✓.
- **Scan-Werte** (HH2027_ANL3_ANH3_1 S. 31/32, keine Textebene): Seitenbilder mit 200 dpi gerendert und visuell gelesen.
  B24–B32 (Kreisumlage, GewSt-Umlage, Finanzkraftumlage 2023–2025), B40 (Defizit 2026 25.530.005,00), gebundene Mittel
  Transferaufwand 2027 46.856.055,00 und Saldo 2023 176.322.141,95 – **alle ziffergenau** ✓. HINW-T7-01 damit erledigt.
- Befunde BEF-T7-01 (Δ 14,0 TEUR), BEF-T7-02 (S. 7 „34.725,9 Mio.“, S. 9 „109,9 TEUR“) und BEF-T7-04 („vom 28.03.2024“,
  ANL3 S. 1) im PDF bestätigt.

### 10.2 Nachrechnung Kreisumlage aus Umlagegrundlagen × Hebesätzen
| Jahr | 0,41 × (GrSt A+B, ESt, USt) + 0,45 × GewSt + 0,39 × SZW | Dokument (ANL3 S. 3 / T1 S. 765) | Δ |
|---|---:|---:|---:|
| 2025 | 177.070.337 | 177.070.329 | 8 |
| 2026 | 110.155.337 | 110.155.329 | 8 |
| 2027 | 123.654.740 | 123.654.730 | 10 |

Differenzen aus Rundung je Gemeinde, unwesentlich. Zerlegung des Anstiegs 2026 → 2027 (SZW +8,91, GewSt +4,26, ESt +2,15,
USt +0,34, GrSt B −1,83, GrSt A −0,32 Mio. EUR) nachgerechnet ✓. `wirkungsmodell.py` läuft fehlerfrei und erzeugt
`wirkungsmodell.json` unverändert (reproduzierbar).

### 10.3 Rechenbeispiel ±10 Mio. EUR und Normbezug
Normtext gegen FAG LSA (R-Q02, Ausdruck MF, „Seite x von 15“) gelesen: § 12 Abs. 3 (90 %), Abs. 4 Satz 1 Nr. 1 (FAU 25 %
bei mehr als 10 % Überschreitung), Abs. 4 Satz 2 (FAU als negative Schlüsselzuweisung), Nr. 2 (80 %), § 13 Abs. 5
(Grundbetrag), § 14 Abs. 3 Nr. 2 und 4 (Normhebesatz GewSt 350 v. H. für kreisangehörige Gemeinden, Abzug der im
vorvergangenen Jahr abgeführten GewSt-Umlage), § 15 (40 % der Steuerkraftmesszahlen und Schlüsselzuweisungen der Gemeinden),
§ 19 Abs. 2 (SZW des vergangenen Jahres; negative Grundlage → Erstattungsanspruch) – **Zitate zutreffend** ✓.

Arithmetik nachgerechnet: GewSt-Umlage 10 ÷ 3,5 × 0,35 = 1,00; SKZ 9,0; KU t+2 4,05; FAU 2,25; Kreis-SZW −2,43 (A) /
−3,24 (B); KU t+3 −0,8775; Kreis netto +0,74 / −0,07; Leuna netto +3,58. Variante 470 v. H.: SKZ 6,70; 3,02 / 1,81 / 2,41 /
0,65; netto +0,55 / −0,05; Leuna +5,22 ✓. Schwelle „Kreis-SZW = 0“: 4,05 − 0,88 = 3,17 ✓. Die Zeitlogik t → t+2 → t+3
stimmt mit dem realen Verlauf überein: 2023 Spitze → 2025 KU 177,1 Mio. und SZW 0 → 2026 SZW-Grundlage −3,6 Mio.
Annahmen (abundant, Kreis-SZW > 0, Hebesatz, Variante A/B, Grundbetrag) sind als [M] offengelegt; Variante A/B zu Recht
offen (P-T7-02). GemFinRefG § 6 (Vervielfältiger 35 %) nicht gegen den Gesetzestext geprüft (Bundesrecht; plausibel).

### 10.4 Aussagen 2025/2026/2027
- 2025 KU 177,1 Mio. EUR, Kreis-SZW 0 EUR: HH2027_T1 S. 765 / S. 28 ✓.
- 2026 „allein aus dem Grund mit 12,2 Mio. EUR belastet“: wörtlich HH2027_ANL3 S. 4 und HH2027_T1 S. 29 ✓ (als Zitat der
  Verwaltung gekennzeichnet; 0,39 × 31,2 Mio. = 12,2 Mio. rechnerisch stimmig).
- 2027 Leuna +16,9 Mio. EUR, „obwohl sich die Gewerbesteuererträge … nicht erhöht haben“: ANL3 S. 4 / T1 S. 29 ✓.

### 10.5 Trennung Fakt / Norm / Modell / Bewertung
Kennzeichnung [F]/[N]/[M]/[B] durchgängig vorhanden; die Bewertung (Abschnitt 6, „Schwankungsrisiko mit zwei Jahren
Vorwarnzeit“) ist als [B] abgesetzt. **Empfehlung (nicht freigabehindernd):** In Abschnitt 4 trägt der Satz „Zwei Drittel des
Zuwachses sind also das Abklingen der Leuna-FAU, nicht neue Steuerkraft“ die Marke [F berechnet]. Berechnet ist nur der
SZW-Anteil (8,91 von 13,50 Mio. EUR = 66 %); dass er vollständig auf die Leuna-FAU zurückgeht, ist eine Zuordnung (die
Verwaltung schreibt „hauptsächlich“, ANL3 S. 4). Vorschlag: „Rd. zwei Drittel des Zuwachses entfallen auf die Grundlage
Schlüsselzuweisungen [F berechnet]; nach ANL3 S. 4 hauptsächlich Folge der Leuna-FAU [F/B].“

## 11. Prüfung PR #25 – T5 Detailauswertung freiwillige Leistungen/Zuwendungen (Commit `e4e0756`, 03.12.2026)

**Urteil: in der vorliegenden Fassung nein, nach einer kleinen Korrektur ja.** Alle Zahlen stimmen. Ein Quellbefund
(Musikschulen, „kein Planbeleg“) ist durch HH2027_T1 S. 279 widerlegt und muss korrigiert werden (11.4). Die übrigen Punkte
sind Empfehlungen.

### 11.1 Zahlen gegen PDF (unabhängig mit PyMuPDF aus dem PDF gelesen, nicht aus der DB)
- **Zuschussbedarf 2025–2030 aller 25 Produkt-Objekte** (Zeile 25 „Ergebnis“ der Teilergebnispläne, Seiten laut
  `kennzahlen.csv`): 150 von 150 Werten stimmen ✓.
- **Sachkonten-Tabellen aller Steckbriefe:** 795 Kontozeilen × 6 Jahre gegen die Kontozeilen der Teilergebnispläne:
  0 Abweichungen ✓.
- **Konto-Objekte:** Goethe-Theater 28121.531703 410.000 und Museum Petersberg 28121.531801 184.000 in allen Jahren (S. 520);
  MDV 54711.531600 (S. 618); Klinikum 57311.531506 2.000.000 / 0 (S. 301, auch Anl. 1 S. 96) ✓. Linie 5 netto =
  531602 − 414114 (S. 618): 3.139.239,58 / 3.344.300 / 3.391.000 / 3.704.000 / 3.835.000 / 3.499.000 ✓.
- **Kontrollsumme:** 15 freiwillige Produkte 2027 = 10.132.800 EUR (≈ 10.133.000) ✓. Sie ist identisch mit Block A
  „freiwillig“ in `ergebnis_2027/produkte_2027.csv`; Gruppensummen 2025–2030 und Gesamtsumme (17.469 / 17.500 / 16.920 /
  17.289 / 17.013 / 18.178 TEUR) nachgerechnet ✓. Musikschulen +619,4 TEUR (+29,6 %), gegenüber Ist 2025 +9,9 % ✓.
- **Textbelege** wörtlich gefunden: Goethe-Theater Beschluss 76-08/25 vom 07.05.2025, Festbetrag, Landesbedingung (S. 58, 95);
  Petersberg Übernahmevertrag 07.03.2001, Beschluss 2000/167-11 (S. 58, 95); Fürstenhaus 1.200 TEUR 2030, Bauernmuseum
  Dachstuhl 100 TEUR (S. 98); Flachdach Mehrzweckhalle Querfurt 570 TEUR 2026 (S. 101); 2. Rettungsweg Wettin 230/360 TEUR
  (S. 102); Besucher 47.830 / 12.110 / 1.529 (S. 501, 497, 505); Sportförderung 125 TEUR einmalig 2026 (S. 57) ✓.

### 11.2 Vollständigkeit der Objektliste
- Alle 15 als freiwillig eingestuften Produkte aus `produkte_2027.csv` sind enthalten ✓. 31341 (AsylbLG) ist nach der
  Umstufung (BERICHT.md, T5_STATUS) richtig in Gruppe 5.
- **Empfehlung:** Gruppe 5 ist definiert als „Zuwendungen innerhalb von Pflichtaufgaben, deren Höhe oder Form der Landkreis
  selbst bestimmt“. Die Zuschüsse der Jugendarbeit und Jugendsozialarbeit (36251: 606.000 + 600.000; 36311: 583.600 + 100.000
  EUR, S. 636–640, Einstufung „Pflicht im Ob, Umfang gestaltbar“) erfüllen diese Definition und sind größer als MDV oder
  Wohlfahrtspflege. Sie fehlen ohne Abgrenzungssatz. Entweder aufnehmen oder ausdrücklich auf T3 (Jugendhilfe) verweisen.

### 11.3 Quellbefunde Linie 5 und Klinikum
- **Linie 5:** bestätigt. Konto netto 2025 3.139.239,58 EUR, Zahlung gesamt laut S. 71 RE 2025 2.820.916,00 EUR,
  Differenz 318.323,58 EUR; S. 70–71 erklärt sie nicht. 2026/2027 stimmt das Konto netto genau mit „Zahlung gesamt“ überein ✓.
  **Empfehlung:** In Tabelle 2.5 heißt der Wert „netto“, enthält aber 500.000 EUR Landesmittel nach § 8 ÖPNVG (S. 71). Der
  Landkreisanteil beträgt 2.891.000 EUR. Die Spaltenbezeichnung sollte das sagen („netto der durchgeleiteten
  Investitionsmittel, inkl. § 8 ÖPNVG“), sonst liest sich die Gruppensumme als reiner Kreisanteil.
- **Klinikum:** bestätigt. S. 19 nennt „weiteren Investitionszuschuss in Höhe von 2,5 Mio. EUR im HHJ 2025“ (1. Nachtrag);
  Konto 57311.531506 und Anl. 1 S. 96 zeigen 2.000.000,00 EUR; S. 20 nennt den Minderbedarf. Eine weitere Buchung zum
  Klinikum in 57311 für 2025 findet sich in der DB nicht. Offen ist der Punkt zu Recht.

### 11.4 Musikschulen – Befund zu korrigieren (freigabehindernd)
AUSWERTUNG 2.2 und Offener Punkt 3: „Kein Planbeleg für den Personalanstieg 2026→2027 gefunden.“ **Das trifft nicht zu.**
HH2027_T1 **S. 279** (Anlage zum Stellenplan, befristete Stellen) führt „Musikschullehrer/in, EG 09c, **15,500** Stellen 2027,
**13,365** tatsächlich besetzt am 01.10. des Vorjahres, bis 31.12.2027, **Übernahme Honorarkräfte, vorbehaltlich
Kreistagsbeschluss**“. Der Stellenplan selbst bleibt nahezu gleich (S. 205–207: 13,738 / 9,140 / 9,806). Die Mehrkosten
stehen in den Tarifkonten 501200/503200 (S. 510, 513, 517). Richtig ist nur, dass der *Budgettext* (S. 50, 57) keine
Begründung nennt. Vorschlag: Fakt S. 279 aufnehmen; Offener Punkt 3 auf „Kreistagsbeschluss zur Übernahme und Kosten der
15,5 Stellen nicht beziffert“ eingrenzen. Die Einordnung „Rückkehr auf das Ist-Niveau 2025“ wird durch die Besetzung
13,365 am 01.10.2026 gestützt (die Lehrkräfte waren 2026 schon beschäftigt).

### 11.5 Trennung Fakt / Einordnung / Bewertung
Durchgängig *Fakt* / *Einordnung* gekennzeichnet. Eine Bewertung gibt es nicht; Abschnitt 5 überlässt sie ausdrücklich
Christian ✓. Die Einordnungen (z. B. „Rückkehr auf das Ist-Niveau“, 61 % des Anstiegs; „Ausschläge sind Bauunterhaltung“)
sind rechnerisch bzw. mit Fundstellen gedeckt.

## 12. Prüfung PR #26 – T8 Textbericht HH 2027 top-down (Commit `4b594c7`, 03.12.2026)

**Urteil: in der vorliegenden Fassung nein, nach einer Korrektur ja.** Die Datenbasis des Berichts stimmt vollständig mit dem
PDF überein. In der KI-Einschätzung (Abschnitt 6, Nr. 5) steht ein falscher Betrag (12.4). Die übrigen Punkte sind
Empfehlungen.

### 12.1 Zahlen gegen PDF (unabhängig mit PyMuPDF aus dem PDF gelesen)
- **`out/produkte.csv`:** alle 147 Produkte × 6 Jahre (Zeile 25 der Teilergebnispläne, Seite laut CSV) – 882 Werte,
  0 Abweichungen ✓.
- **Teilhaushalt-Tabelle (Abschnitt 2):** 10 Teilhaushalte × 4 Spalten gegen Zeile 25 der Teilergebnispläne ✓.
  **Produktzeilen in Abschnitt 2:** 39 Zeilen (2026, 2027, 2030) ✓.
- **1.1 Ergebnisplan (S. 120):** alle Zeilenwerte, Δ und Prozentangaben nachgerechnet ✓. Strukturkennzahlen (Personal 15,9 /
  15,7 / 16,2 %, Transfer 39,2 %, Deckung 93,2 / 91,1 %, Kreisumlage 25,7 % der Erträge) ✓.
- **1.3 Finanzplan (S. 121/122):** Zeilen 16, 19, 22, 23, 25, 26, 28, 30 für 2025–2030 ✓. Ein Fünftel von 473,5 Mio. EUR
  = 94,7 Mio. EUR ✓. § 110 Abs. 3 und § 100 Abs. 3 KVG LSA entsprechen `docs/06_RECHTSGRUNDLAGEN.md` A.7/A.4 ✓.
- **„Auf einen Blick“:** Nr. 1 (−133,2 Mio. EUR = Summe 2028–2030) ✓; Nr. 2: Rücklage 19.666,1 TEUR, ca. 10 / ca. 30 Mio. EUR
  (S. 92), Zitat S. 26 wörtlich, 35.019,9 − 19.666,1 = 15.353,8 TEUR ✓; Nr. 3 und Liquiditätskredit 20,0 Mio. EUR (S. 9) ✓;
  Nr. 4 = Teilhaushalt-Tabelle ✓; Nr. 5 Konto 418200 (S. 765) ✓; Nr. 6 ✓; Nr. 7 Musterzählung = `auffaelligkeiten.csv` ✓.
- **1.2 Sachkonten** (Stichprobe): 418200 +13.767,3 / +1.345,3; 531602 −1.491,4 / +2.396,8; 414114 +1.444,7 / −2.504,8 ✓.

### 12.2 Befunde S. 35, S. 742, S. 399 – bestätigt
- **S. 35:** Text „minus 85.098,6 TEUR“, Tabelle derselben Seite und S. 122 −85.128,6 TEUR (Δ 30,0 TEUR) ✓.
- **S. 742 (54211):** Grundzahlen 2027 Unterhaltung −4.613.000 EUR, 348,81 km → −13.224,96 EUR/km; gedruckt −163.224,96 ✓.
  Die übrigen Jahre passen (z. B. 2026 −6.166.700 ÷ 348,81 = −17.679,25).
- **S. 399 (21622):** Klassenstärke 2026 gedruckt 36,34; 457 Schüler ÷ 19 Klassen = 24,05; 36,34 ist der Wert
  „Bewirtschaftungskosten je qm“ 2026 derselben Seite ✓.

### 12.3 Kennzeichnung Fakt / Rechnung / KI
Abschnitte 1–5 enthalten keine Bewertung; Rechnungen tragen [R], Muster [Muster], Einstufungen [E]. Die KI-Einschätzung
steht nur in Abschnitt 6, ist im Titel und im Vorspann als „KI – nicht Teil der Datenbasis“ gekennzeichnet, und jede
Einschätzung ist als „nach Einschätzung der KI“ formuliert ✓. Zahlen der KI-Punkte nachgerechnet: Nr. 1 (+24,3 / +11,4 /
+14,4 Mio. EUR; Lücke 40,5–48,0) ✓; Nr. 3 (26 Produkte 41,7 Mio. EUR / 7 Produkte 9,6 Mio. EUR ohne 61111) ✓; Nr. 4 ✓;
Nr. 5 Teilhaushalt 04 +3,9 / −5,2 Mio. EUR (2028: −41,66) ✓; Nr. 6 brutto 15,7 / 8,5, netto −3,9 / +0,3 Mio. EUR ✓; Nr. 7 ✓.

### 12.4 Fehler – zu korrigieren (freigabehindernd)
KI-Einschätzung Nr. 5: „22118 (GB Schule Merseburg/Mücheln, **3,7 Mio. EUR** Unterhaltung nur 2027, S. 448)“. Auf S. 448
steht für 2027 Konto 521102 „Unterhaltung Grundstücke, bauliche Anlagen ohne wesentliche Wertsteigerung“ **1.850.000 EUR**
(2026: 65.000, 2028: 0). Sach- und Dienstleistungen gesamt 2027: 2.716.300 EUR; Zuschussbedarf −2.850,1 TEUR (S. 449).
3,7 Mio. EUR ist das Doppelte und kommt im Plan nicht vor. Korrektur: 1,85 Mio. EUR.

### 12.5 Empfehlungen (nicht freigabehindernd)
- KI Nr. 2: „fehlen **nach dem Vorbericht** rund 5 Mio. EUR“. Der Vorbericht nennt die 5 Mio. EUR nicht, er sagt nur „nicht
  vollständig gesichert“ (S. 26). Die 5 Mio. EUR sind eine Rechnung von T8 [R]. „Ab 2028 ist laut Plan keine Rücklage mehr
  vorhanden“ besser mit dem Wortlaut S. 92 belegen („durch Eigenmittel bzw. Rücklagen nicht mehr kompensiert werden können“).
- KI Nr. 3: „zusammen 41,7 Mio. EUR im Ansatz 2027“ meint die Summe der Abstände zum Ist 2025, nicht die Ansätze. Präziser
  formulieren.
- KI Nr. 4: Neben der Einschätzung „eher Platzhalter“ sollte stehen, dass die Verwaltung die Folgejahre nach der
  mittelfristigen Finanzplanung der Stadt Leuna plant (S. 93).

## 13. Prüfung PR #33 – T8 Texte Querbudgets 99-1 bis 99-9 (Commit `8898e06`, 03.12.2026)

**Urteil: in der vorliegenden Fassung nein, nach einer kleinen Korrektur ja.** Alle Vorberichtsbeträge und Zitate stimmen. Das
Volumen von 99-3 passt nicht zur im selben Text genannten Abgrenzung (13.3).

### 13.1 Vorberichtsbeträge (Ergebnis 2025 · Plan 2026 · Plan 2027, „Budget - Zuschuss/Überschuss“)
Gegen den PDF-Text gelesen: 99-1 −71.158,0 · −76.125,4 · −79.484,8 TEUR (S. 37); 99-4 −1.423,2 · −1.978,3 · −1.894,5
(S. 42); 99-7 −10.523,0 · −6.166,7 · −4.613,0 (S. 42); 99-6 −117,8 · −165,3 · −135,0 (S. 42); 99-8 −980,6 · −1.235,3 ·
−1.418,3 (S. 43); 99-9 −425,7 · −437,3 · −625,6 (S. 43) ✓. Δ und Prozentwerte nachgerechnet ✓; die Zitate zu 99-6 und 99-8
wörtlich ✓. Abgrenzungen 99-1 bis 99-9 entsprechen S. 15 ✓. 99-1 „136 Produkte mit Personalaufwand 2027“ ✓.

### 13.2 99-2 und 99-5
- **99-2** aus den Sachkonten (Präfixe laut S. 15: Erträge 4531, 4534, 4571, 4581; Aufwand 5711, 5471) nachgerechnet:
  −5.699,4 (2025) · −6.533,9 (2026) · **−6.975,6** (2027) · −7.906,6 TEUR (2030); Aufwendungen 2027 18.115,3 TEUR ✓.
  **Empfehlung:** „Kein eigener Abschnitt im Vorbericht“ stimmt, aber die Tabelle auf **S. 37** („Nettoabschreibungen inkl.
  Wertveränderungen“ 6.533,9 / 6.975,6 / 7.264,8 / 7.545,7 / 7.906,6 TEUR; Abschreibungen 17.950,3 + Wertveränderungen 165,0
  = 18.115,3) bestätigt die Rechnung genau und sollte als Beleg genannt werden.
- **99-5:** beide Zitate S. 35 wörtlich ✓.

### 13.3 99-3 – zu korrigieren
Netto 0 in allen Jahren ✓. Das Volumen 2027 von **1.395,2 TEUR** ist die Summe aller Konten 4811*/5811* (Skript
`QB_KONTEN["99-3"]`). Die im Text zitierte Abgrenzung S. 15 nennt aber nur **481100 + 581100 + 581102**. Danach beträgt das Volumen
**1.371,2 TEUR**. Die Differenz von 24,0 TEUR sind die Konten 481101/581101, die S. 15 nicht nennt (2026: 38,4 TEUR; 2030:
48,0 TEUR). Korrektur: entweder 1.371,2 TEUR nach S. 15 ausweisen oder ausdrücklich „alle internen Leistungskonten
(einschl. 481101/581101, nicht in S. 15)“ schreiben.

## 14. Prüfung PR #35 – T9 Hauptbefunde A1–A3 (Commits `1774bd9` bis `9da8ac3`, 03.12.2026)

**Urteil: freigabefähig – ja; gemergt (36e8809).** Alle geprüften Zahlen stimmen mit dem PDF überein. Es gibt nur Empfehlungen.

### 14.1 A1 Defizit und Ausgleich
- Rücklagenrechnung S. 92 (36.485,6 + 26.950,2 − 5.657,4 − 38.112,3 = 19.666,1 TEUR), Lücke 15.353,8 bzw. 5.019,9 TEUR ✓;
  Zitate S. 26 und S. 92 ✓; keine Deckungsreserve (S. 92) ✓.
- Entwurf → Vorlage −30.823,2 → −35.019,9 TEUR, Kreisumlage −6.045.300 EUR (HH2027_ANL2 S. 1) ✓.
- Teilhaushalte Ist 2025 / 2027 / 2030 und Δ (vgl. Abschnitt 12) ✓; Kreisumlage 177,1 → 123,7, SZW 0 → 21,0 (S. 765) ✓.
- Eigenkapital 168.496.468,31 EUR Ende 2025 (S. 22) ✓; Fortschreibung 95,4 / 54,9 / 10,2 / −37,8 Mio. EUR, Fehlbeträge
  2026–2030 206,3 Mio. EUR ✓. Erheblichkeitsgrenze 5.000.000 EUR (§ 6 Nr. 3 Satzung, S. 10) ✓.
- Hebesatzpunkt 1 % × 287,3 Mio. EUR (HH2027_ANL3 S. 3) = 2,9 Mio. EUR, Lücke ≈ 5,3 Punkte ✓; 119,3 Mio. EUR gestaltbar ✓.
- Vorlage S. 1: Zitat „19,6 Mio. EUR“ und „Haushaltskonsoli-dierungsmaßnahmen“ wörtlich ✓ (BEF-T9-01 bestätigt).

### 14.2 A2 Liquidität
- Finanzplan S. 121/122 alle Tabellenwerte ✓. Zerlegung 2026–2030: lfd. −178,4, Invest −52,9, Finanzierung +36,9,
  Summe −194,3 Mio. EUR ✓; Invest 2027–2030 115,3 / 67,2 / 56,9 / 16,6 ✓; Genehmigungsgrenze ein Fünftel 93,1 / 92,5 / 92,8 /
  94,7 und Abstand 85,3 / 52,3 / 9,6 ✓.
- S. 768: Investitionskredite 38.878.092 EUR zu Beginn 2027, Liquiditätskredite 0 ✓; S. 94: Verschuldung 2030 69.292,6 TEUR,
  Zitat Kassenkredite ✓; S. 35: „ca. 80 v. H. gebundene Mittel“ ✓; S. 20: 51.286,6 TEUR übertragen, Kommunalkredit 2.000,0 TEUR ✓.
- **Empfehlung:** Der Hinweis R „Tilgung 2027 3.609,5 (S. 121) gegenüber 3.300,0 TEUR (S. 37) – noch zu klären“ lässt sich
  auflösen: Zeile 26 enthält auch die Gewährung von Ausleihungen an die EFA mit 309.500 EUR (HH2027_ANL2 S. 1,
  Finanzierungstätigkeit); 3.300,0 + 309,5 = 3.609,5 TEUR. Für die Prüfung nach § 98 Abs. 3 Nr. 2 ist die planmäßige Tilgung
  3,3 Mio. EUR maßgeblich (Ergebnis unverändert: nicht erfüllt).

### 14.3 A3 Ansätze gegen Ist
- Plan/Nachtrag/Ist 2025: 17.166,7 / 11.501,8 / 28.697,1 (bereinigt 21.292,8) TEUR (S. 19, S. 120) ✓; 2026: −35.456,1 /
  −38.112,3, Erhöhung 2.656,2 TEUR (S. 20, S. 22) ✓; neun Budgets 12,4 Mio. EUR ✓.
- 26 Produkte −41,7 Mio. EUR, 7 Produkte +9,6 Mio. EUR, davon Spitze 2027 −8,8 Mio. EUR, Aufteilung je Teilhaushalt aus
  `out/ansaetze_vs_ist.csv` nachgerechnet ✓; zehn größte Abstände gegen die PDF-geprüfte Produktliste (Abschnitt 12) ✓.
- 502100 in 11141: 190.224,85 → 2.939.200 EUR (S. 315) ✓; S. 93 „ca. 2 v. H.“ ✓; S. 38 Besetzung 90,11 % ✓;
  99-1 Aufwand 73.869,4 → 81.280,0 TEUR (+10,0 %) ✓.

### 14.4 Kennzeichnung und Empfehlungen
- Fakt / [R] / [E] / [KI] durchgängig getrennt; die KI-Abschnitte sind eigens überschrieben ✓.
- **Empfehlung A1:** Die Kernaussage „nach Plan nicht ausgeglichen“ ist eine Rechnung [R]. Die Verwaltung schreibt auf
  **S. 94** selbst, der Ausgleich „mit Inanspruchnahme Rücklage“ sei „ab dem HHJ 2028 nicht mehr gegeben“, sieht 2027 also
  anders. Diese Stelle sollte neben S. 26 genannt werden.
- **Empfehlung:** Die Einstufung von Thread R zu § 98 Abs. 3 Nr. 2 und § 100 Abs. 3 (zitiert in A1 Nr. 3 und A2 Abschnitt 3)
  steht noch nicht in `docs/06_RECHTSGRUNDLAGEN.md`. R sollte sie dort festhalten, damit der Verweis belegbar bleibt.

## 15. Gesamtreview Projektstand (03.12.2026, `main` auf `861bb4a`)

Eigener Bericht: [`GESAMTREVIEW_2026-12-03.md`](GESAMTREVIEW_2026-12-03.md). Ergebnis: Datenbasis bestätigt (200/200
Zufallswerte, Kernzahlen, 131 Prüfungen grün, alle Generatoren reproduzierbar, Atlas = `main`). Kritisch: Rücklage zu Beginn
2027 auf S. 92 und S. 769 verschieden (P-24). Stichprobe: `werkzeuge/gesamtreview_stichprobe.py`.

## Werkzeuge (Reproduktion)

Aus einem Checkout von PR #6 (DB und PDFs), z. B.:
```
python3 -I docs/pruefung/werkzeuge/vergleich_plaene.py db/haushalt.sqlite raw/pdf/<Teil-I>.pdf docs/pruefung/werkzeuge <ausgabe.json>
python3 -I docs/pruefung/werkzeuge/raster.py db/haushalt.sqlite raw/pdf/<Teil-I>.pdf docs/pruefung/werkzeuge 103 105 zahlzeilen
```
`plaene_extract.py` (Plan-Tabellen), `zelle.py` (Zellprüfung), `raster.py` (Anl. 2/3), `stichprobe_*.py`
(Anlagen, Stellen, Kennzahlen; Argumente: DB, PDF, Werkzeugordner, Ausgabe-JSON, ggf. Seed). Benötigt `pymupdf`.
