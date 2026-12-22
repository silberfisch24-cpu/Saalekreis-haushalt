# T19 – Haushaltsszenarien 2027–2032: Status

Auftrag (Christian, 17.12.2026 11:12 Uhr): mathematisch-modellierende Szenarien. Basis Plan HH 2027 und eine korrigierte Planung
(Kosten, Jugendhilfe, Personal nach bisherigem Verlauf, Leuna-Effekt 2026–2029). Hebel: freiwillige Leistungen, Gebühren,
Kreisumlage, Regenschirm, bezuschusste Teilhaushalte, höchste Zuschüsse, höchste Steigerungen, Personal, Haushaltssperren; auch kombiniert.
Antworten auf die Rückfragen 11:29: Horizont 5 Jahre, Kern 2028/2029, Rücklage 2027 verbraucht, Trend 2020–2025, Einnahmeszenarien
a (wie bisher) / b (Leuna dauerhaft −20 Mio. Gewerbesteuer) / c (b + übrige Gemeinden −5 %), „echte Pflicht“ nur 1:1 festgeschrieben
oder durchgereicht, Personal 3 Varianten. 11:31: Good-Governance-Leitlinie (T18) einbeziehen.
12:24: Zielhorizont fünf Haushalte 2028–2032; 2027 nur Sofortmaßnahmen (Sperre, Gebühren ab Ende 2027).

## Erledigt (17.12.2026)
- Konzept + Rückfragen (`/mnt/project-files/t19/KONZEPT_Szenarien_2027-2030.md`).
- `analysen/szenarien/`: Skript `erzeuge_t19.py` (B0, B1 a/b/c, H1–H9, Pakete, notwendige Dämpfung, 2 SVG),
  `out/TABELLEN.md` S1–S13, CSV mit Belegen, `BERICHT.md`.
- Prüfungen im Skript: B0-Blöcke = Gesamtergebnisplan HH2027_T1 S. 120 je Jahr 2025–2030; Eigenkapitalpfad B0 = T10 V4.

- Update 17.12. nachmittags: Horizont bis 2032, linearer Ausgleichspfad (S4b), Sofortmaßnahmen 2027 (S4a), Paket 3 „Inflationsdeckel“.
- Best-Case-Varianten A/B unter Kostendeckel 2 % und 4 % (S6a, Christian 12:49; Burg: Bewirtschaftung wird mitgekürzt, 12:52).
- Gebührenregel (Christian 13:06) in `out/GEBUEHREN_KOSTENDECKUNG.md`: Abfall außen vor (Ergebnis ≈ 0, Rest über Papiervermarktung, Entgelte,
  Auflösung Gebührenausgleich, S. 736–738); Pflichtgebühren mit Bundes-/Landessätzen konstant (13 Produkte, 8,0); eigene Gebührenregelung des Kreises
  (12232, 55411) Merkposten; KVHS/Musikschulen 50 %, Museen + Burg 15 %; Musikschulen fünf Stufen bis 2032 (Christian 13:19), übrige drei bis 2030; voll 1,6/J. Ersetzt H2 ±10/20 % und Gebühren +5/+10 %/J.
  Bester Fall B + 2 % 2032 −15,9 (≈ 4,9 Hebesatzpunkte).
- Christian 13:25: „Stellen wie 2022“ nur als Maximalziel, gleichmäßig über fünf Jahre bis 2032 (Altersabgänge, Digitalisierung, keine Entlassungen).
  H8-3 2028 2,5 / 2032 15,2; B + 2 %: EK Ende 2031 −11,2, Ende 2032 −27,1.

## Kernergebnisse
- Korrigiert: Fehlbetrag 2028 62,4 / 2029 77,1 (Plan 40,5 / 44,7); worst case c 67,3 / 82,3; Eigenkapital Ende 2029 −49,8 (Plan 2030).
- Treiber 2029 ggü. Plan: übrige Fachbereiche −16,0, Personal −6,3, Soziales −4,8, Jugend −3,0, Kreisumlage −1,6.
- Korrigiert 2032: −118,1 (c −133,2). Ausgleichspfad verlangt ggü. B1-a 34,4 (2028) bis 118,1 (2032); Eigenkapital auf dem Pfad ≥ 19,7.
- Sofortmaßnahmen 2027 höchstens 2,2. Kein Hebel/Paket erreicht den Pfad; Paket 3 (Zuschussbedarf ≤ +2 %/J) 69,7 in 2032, Rest ≈ 15 Hebesatzpunkte (c ≈ 22).
- Ausgleich 2032 ohne Kreisumlage: Zuschussbedarf TH 01–09 213 statt 331 (−2,1 %/J).

## Offen / Hinweise
- Neue Kennung T19 und Pfad `analysen/szenarien/` bitte im Thread-Protokoll ergänzen (Koordinator).
- Einstufung „echte Pflicht“ (S12) ist T19-Einstufung nach Christians Definition – von Christian zu bestätigen.
- Annahmen zur Prüfung: Fluktuation 4 % (nur noch Obergrenze, bindet nicht), Leuna ab 2030 Mittel 2019–2027 ohne 2025 (23,3), Kassenkreditzins 3 %, FAG-Ausgleich 60–80 %.
- Christian 13:21: Burg Querfurt 15 % bestätigt; eigene Amtsgebühren im Modell konstant.
- Frage an Kämmerei: Tarifstellen und Ertrag der Verwaltungskostensatzung / Gebührenordnung des Landkreises; Ausschöpfung von Rahmengebühren.
- Kein Atlas-Einbau (Bauen erst nach Christians Freigabe).

## Teil 6 der Gesamtanalyse (Auftrag T20, 17.12.2026 20:13; Umbau nach T20-Vorgabe 20:23)
- `gesamtanalyse/0_einleitung/6_grundannahmen/`: 6-00 Kapitelanfang, 6-01 Rahmen/Trend, 6-02 Einnahmen, 6-03 Ausgaben,
  6-04 Rechenregeln. Je Annahme Wert, Herleitung, Beleg, Status, Empfindlichkeit 2032. Keine Maßnahmen (Teil 5/C).
- Generator `gesamtanalyse/werkzeuge/erzeuge_6.py`: lädt das Szenariomodell, ändert je Variante genau eine Annahme (16 Varianten),
  Bezug B1-a ohne Maßnahmen (2032 −118,1, EK −353,5, EK negativ ab 2029 in allen Varianten). Gegenproben gegen `t19_szenarien.csv`.
- `daten/6-ZAHLEN.json` für T20.AB (Teile 1/2): B0, B1 a/b/c, EK-Pfad, Ausgleichspfad, Punkte (Zielpaket nur als Datensatz).
- 17.12. 21:10 Christian bestätigt die vier offenen Annahmen (Leuna ab 2030 23,3, Fluktuation 4 %, Zins 3 %, echte Pflicht als Arbeitsliste).
- Empfindlichkeit: Trend ±1 Pp ≈ ±12; übrige Bereiche nach Plan +22,4; Einnahmen c −15,1; Leuna ±5 → ±5,3; Zins 5 % −3,0;
  Stellen/Fluktuation/echte Pflicht ohne Wirkung auf B1. Rückrechnung: Trend 2020–2023 lag für 2025 15,6 zu niedrig.
- PR erst nach Merge #292 (Struktur 0_einleitung); bis dahin rot nur wegen „teil 6“ im Register/Formprüfung.

## 18.12.2026 – Basisjahr Ist 2025 + Plausibilitätslauf
- Prüfung Basisjahr: Modell (erzeuge_t19.py, IST_DB 2025 = HH 2027), Teil 6 und AH-03 rechnen bereits mit Ist 2025 aus HH 2027 („Ergebnis 2025“); keine 2024-Basis gefunden, keine Zahl geändert.
- Neuer Prüflauf `gesamtanalyse/werkzeuge/pruefe_ist2025_t19.py` (in GENERATOREN): je Produkt Zuschussbedarf (−Zeile 25) und Aufwand (Zeile 17), Ist 2025 gegen Ist 2024 und linearen Trend aus Produkt-Ist 2021/2023/2024 (2020/2022 nicht auf Produktebene vorhanden); Schwelle ≥ 0,25 Mio. EUR und ≥ 20 % gegen beide Bezüge.
- Ergebnis: 37 Zeilen (gemeldet_von=T19) in `gesamtanalyse/qa/AUFFAELLIGKEITEN_IST2025.csv`; Prüfung gegen JA 2025 und Kämmerei-Fragen offen.

## 21.12.2026 – Abgänge nach Christian 21.12. und Preisstand §13
- Fluktuation 4 % ersetzt: frei werdende Stellen = Altersabgänge HH2027_T1 S. 41 + 2 % sonstige [E], ohne Fallsteuerung HzE (wie T25, PR #335). Bis 2032 kumuliert 178,1; begrenzt den Stellenabbau nie, daher keine Ergebnisänderung im Modell.
- 6-ZAHLEN.json Abschlussrechnung: Zinsfaktor je 1 Mio. Wirkung 2032 nach DOKUPRAXIS §13 (Pfad 1,035^(J−2032)) 1,115 statt 1,126; Schlüssel umbenannt in je_1_mio_wirkung_2032_inkl_zins.
- Anhang 3 Nr. 10 neu gefasst. Offen bei T20.C: C-11 nennt noch „Fluktuation 4 %“ als unbestätigt.

## 21.12.2026 – Hebelbasis Ist 2025 (Regelwerk B1/B5, §13)
- Alle Hebelbasen aus Ist 2025 (HH 2027, Spalte Ergebnis 2025) statt Plan 2027: Regenschirm 105,8 (bisher 125,5), freiwillige Leistungen 8,0, Sperre 38,4, echte Pflicht 23,9, Gebühren 8,1, Entgeltlücke 1,40.
- Prozenthebel wachsen mit dem Block der korrigierten Planung ab 2025; Stellen (83,9 T€ je besetzter Stelle 2025, wie T25) und Entgelte nominal × 1,035^(J−2025). Best Case: Prozenthebel mit B1 auf 2027, dann im Deckel; Mengenhebel nominal (best_case_zus, auch von erzeuge_6 genutzt).
- Wirkung: Teil 6 unverändert; Best Case B nach Regelwerk B4 (freiwillige −25 % des Rests statt −50 %): 2032 −17,3, 5,3 Punkte, zulässiger Anstieg Zielpaket 3,25/2,44/1,85 % (bisher 3,4/2,6/2,0); Sperre 2027 1,1–2,3. C-11 und erzeuge_c-Gegenproben angepasst, BERICHT.md nachgezogen.
- 21.12. Musikschulen: Zieldeckung realistisch 40 %, Best Case 50 % (Christian; VdM 37,4 % 2024). H2/Pakete realistisch, Best Case unverändert. C-10: Werterhaltung Teil V steckt ab 2029 im Trend der übrigen Bereiche (T30); zusätzlich nur Förderende (Schulsozialarbeit ~3, übrige 0–1,5 Mio./J) als Risikoband.
- 21.12. Musikschul-Wirkung aus TH 05 (Regelwerk B7, Vorgabe T20): Modell liest pfad_real/pfad_best aus gesamtanalyse/D_einzelanalysen/TH05/daten/D05-2631x.json (T20.D05, PR #349), statt selbst zu rechnen. Musikschulen 2032 1,15 (Best Case 1,64), Museen und Burg 0,32 (drei Stufen bis 2030), ebenfalls aus D05 (pfad_real, pfad_entgelt_best; Kürzung −25 % bleibt in B4); H2 gesamt 2032 1,5 (2,0). Pakete 1/2 2032 −93,2/−81,9; Best Case B 2032 −17,1 (c −31,1), EK −36,0, 5,2 Punkte; Zielpaket 3,26/2,45/1,86 %. Hängt an #349.
- 21.12. Analyse Saldo laufende Verwaltungstätigkeit (Auftrag Christian 13:19, kein Ziel): erzeuge_t19_saldo.py → out/SALDO_LFD.md, t19_saldo_lfd.svg/.json. Ist 2020–2024 0,5–14,6, 2025 57,9 (Leuna-Effekt KU +69,2, Schlüsselzuweisung −21,9); Plan −30 bis −41; korrigiert 2032 −110,7, Kassenkredit 389; Dämpfung realistisch 2032 +4,3 (KK max. 28,5), Best Case +22,9 (KK max. 0,5).
- 21.12. Basis „realistisch“ neu (Vorgabe 21.12.2026, Koordinator): Trend + automatische Folgen zu heutigen Bedingungen. Zins 3 % auf den ganzen Kassenkredit im Jahresmittel (zins_kk, Finanzmittelbestand des Plans minus Mehrfehlbetrag; ersetzt 3 % auf Mehrfehlbetrag, deckt T30 A6 + B10), UVG-Rückgriff Ist 2025 0,92 statt Plan 2,3 (NS07). B1-a 2032 −126,6 (c −141,9), EK −378,0; Best Case B −19,1 / 5,9 Punkte; Zielpaket 3,26/2,45/1,86 % unverändert. Regel in AH-03 C, A8 neu. C-10/C-11, erzeuge_c-Gegenproben, T30-Gegenproben (Konstanten) nachgezogen; T30 muss B1/B10 aus Gruppe B nehmen.
- 22.12. Vergleich Leuna-Mechanik T7 (Auftrag 22.12., Basis unverändert): erzeuge_t19_leuna_t7.py → out/LEUNA_T7_VERGLEICH.md. Basis enthält Kreisumlage Leuna t+2, nicht die Schlüsselzuweisung t+2 (Plan 26/26/22) und nicht gesondert die FAU t+3. Volle Mechanik: 2032 −122,6 bis −118,9 statt −126,6, EK −354,1 bis −329,6 statt −378,0; EK weiter ab 2029 negativ.
- 22.12. Landeszuweisungen nach Trend (Vorgabe 22.12.2026): Auftragskostenpauschale + Ergänzungszuweisungen (61111.413101, 411104–106) ab Plan 2027 + 4,0/Jahr (linear Ist 2020–2025), Schlüsselzuweisung bleibt Plan. B1-a 2032 −105,6 (vorher −126,6), EK 2032 −316,5 (−378,0), EK 2029 −43,0. Spanne S4c. Trendraten Kosten mit Datenstand #374 bestätigt. Gegenproben C, AB, Einleitung 1/2, T30 nachgezogen; AH-03, C-10, C-11 Zahlen angepasst.
- 22.12. Investitionen (Vorgabe 22.12.2026, Daten T31 V-06): freie Bundesmittel 23,9 ersetzen Investitionskredite (46,0 → 22,1); Entlastung Ergebnis 2032 +1,1, Kasse +1,6 (im KK-Zins). B1-a 2032 −104,3, EK −311,7, Best Case B +3,2. Varianten realistisch/Best Case in S4d (Abschlussrechnung). Investitionsbedarf nach 2030 nicht abgebildet (Grenze).
