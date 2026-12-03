# 05 – Offene Punkte, Befunde, Fragen

> **Leitdokument.** Gleichlauf mit Tabelle `pruefung`. Erledigte Punkte nach unten verschieben, nicht löschen.

## Offen
| Nr | Bezug | Befund / Frage | Nächster Schritt |
|---|---|---|---|
| P-01 | Rücklage 31.12.2025 | Vorbericht HH 2026: voraussichtlich **33.951,3 TEUR** Rücklage aus Überschüssen zum 31.12.2025. BV 062/2026: Bestand lt. Jahresabschluss 2025 = **19,6 Mio. EUR**. Differenz ≈ 14,4 Mio. EUR. | Jahresabschluss 2025 + Vorbericht HH 2027 auswerten; Rücklagenbegriffe abgleichen. Hinweis T9: HH 2027 Teil I S. 92 nennt 36.485,6 TEUR zum 31.12.2025 und 19.666,1 TEUR voraussichtlich zum 31.12.2026; die 19,6 Mio. EUR der BV entsprechen dem Stand 31.12.2026 (siehe P-19). |
| P-02 | NotebookLM-Analyse 2024–2026 | Fallzahlen/Kosten je Fall Jugendhilfe weichen vom Vorbericht 2026 ab (dort HzE minderjährig 711–773 Fälle, 23–31 Mio. EUR). | Analyse nur noch als Hinweis; Zahlen ausschließlich aus Originalen |
| P-03 | Datenbasis | Drive-Texte enden nach S. 80; Stellenplan (ab S. ~133) und Teilhaushalte fehlen. Für HH 2027 seit 03.12.2026 durch Voll-PDF behoben. | Vorjahre: PDFs per Upload (E-008), Lückenliste `docs/threads/T1_STATUS.md`; Datenaufnahme erst nach Freigabe Christian (E-007) |
| P-04 | Parser 0.1 | Stellenplan-Übersicht nur im Format 2022 vollständig erkannt; Jugendhilfe-Tabelle nur Format 2026; Budgets 07–10 und 2020 nicht erkannt. | In Phase 2 an Volltexten nachziehen |
| P-07 | HH 2027 Dateinamen | Dateien in `raw/pdf/` heißen `2027_Beschluss_…`, die Satzung ist aber erst am 09.12.2026 zur Beschlussfassung (Stand 03.12.2026 nicht beschlossen). | T1: Dateinamen/Manifest prüfen (z. B. `2027_Vorlage_…`) oder Stand im Manifest kennzeichnen; T2: Planstand als Vorlage erfassen; nach 09.12.2026 Beschluss nachtragen (Änderungen in der Sitzung?) |
| P-08 | HH 2027, Straßenbahn Linie 5 (Befund T5, PR #25) | Ergebnis 2025 im Konto 54711.531602: 318 TEUR werden durch die Tabelle HH 2027 Teil I S. 70–71 nicht erklärt (2026/2027 netto deckungsgleich mit S. 71). | Nachfrage Verwaltung bzw. Jahresabschluss 2025 |
| P-09 | HH 2027, Investitionszuschuss Klinikum 2025 (Befund T5, PR #25) | Vorbericht HH 2027 Teil I S. 19: 2,5 Mio. EUR; Konto S. 301: 2,0 Mio. EUR. | Klären, welcher Betrag gilt (Nachtrag, Teilbetrag?) |
| P-11 | HH 2027 Anl 3 Anh 2, Leuna (BEF-T7-01) | Saldo lfd. Verwaltungstätigkeit Leuna 2023: Anh. 2 176.308,1 TEUR vs. Leuna-Schreiben (Anl 3 Anh 3 Teil 1, Scan PDF-S. 30–37) 176.322.141,95 EUR. | Abweichung klären (Rundung/Stand?) |
| P-12 | HH 2027 Anl 3 (BEF-T7-02) | Einheitenfehler: S. 7 „Mio. EUR“ statt TEUR; S. 9 „TEUR“ statt Mio. EUR. | Bei Auswertung beachten; ggf. Hinweis an Verwaltung |
| P-13 | HH 2027 Anl 3 Anh 1 (BEF-T7-03) | S. 5–7 leer; keine Hebesatz-Tabelle je Gemeinde enthalten. | Hebesätze aus anderer Quelle (siehe P-T7-01 in `T7_STATUS.md`) |
| P-14 | HH 2027 Anl 3 S. 1 (BEF-T7-04) | FAG zitiert „vom 28.03.2024“, Bekanntmachung laut Fundstelle 20.03.2024. | Fundstelle prüfen (Thread R) |
| P-15 | HH 2027 Teil I S. 35 (BEF-T8-01) | Finanzmittelbestand 2030 im Text „minus 85.098,6 TEUR“, in der Tabelle derselben Seite und S. 122: −85.128,6 TEUR. | Tabellenwert verwenden; ggf. Hinweis an Verwaltung |
| P-16 | HH 2027 Teil I S. 742, Produkt 54211 (BEF-T8-02) | Kennzahl „Unterhaltung pro Straßenkilometer“ 2027 gedruckt −163.224,96 €, aus den Grundzahlen ergeben sich −13.224,96 €. | Druckfehler vermutet; Grundzahlen maßgeblich |
| P-17 | HH 2027 Teil I S. 399, Produkt 21622 (BEF-T8-03) | Klassenstärke 2026 gedruckt 36,34 (= Wert „Bewirtschaftungskosten je qm“); Schüler/Klassen = 24,05. | Druckfehler vermutet; Grundzahlen maßgeblich |
| P-18 | HH 2027 Teil I, Schul-Produktblätter (BEF-T8-04) | Kennzahlen 2026 passen in mehreren Schulen nicht zu den eigenen Grundzahlen 2026 (`analysen/gesamtbericht/out/kennzahlen_nachrechnung.csv`); 21615/21616/21619 mit identischen Werten 2026 (S. 383, 387, 390). | Bei Auswertung Kennzahlen aus Grundzahlen nachrechnen; ggf. Hinweis an Verwaltung |
| P-19 | BV 062/2026 S. 1 (BEF-T9-01) | „Der Bestand der Rücklage beträgt gemäß Jahresabschluss 2025 19,6 Mio. EUR.“ Laut HH 2027 Teil I S. 92: 36.485,6 TEUR zum 31.12.2025, voraussichtlich 19.666,1 TEUR zum 31.12.2026 (nach Ausgleich 2026). | Werte aus S. 92 verwenden; ggf. Hinweis an Verwaltung |
| P-20 | HH 2027 Teil I S. 19 (BEF-T9-02) | „Budget 02-1 Amt für IT & Kommunikation“; laut S. 15 ist 02-1 das Personalamt, 02-4 das Amt für IT (ggf. andere Budgetnummer 2025). | Mit Plan 2025 klären (nach Freigabe, E-007) |
| P-21 | HH 2027 Teil I S. 121, Spalte 2025 (BEF-T9-03) | Kreditaufnahme 70.035,0 / Tilgung 72.195,6 TEUR; Vorbericht nennt 2025 nur einen aufgenommenen Kommunalkredit von 2.000,0 TEUR (S. 20). Zeilen enthalten sonstige Finanzierungsvorgänge. | Spalte 2025 für Kredite nicht vergleichen; mit Jahresabschluss 2025 klären |
| P-22 | HH 2027 Teil I S. 97, 716; Kulturprodukte (Befund T5, PR #43) | Allgemeine Werterhaltung und Wartung der Kultureinrichtungen (Konten 521100/521101; 2026 zusammen 272,8 TEUR in 25211, 25212, 25213, 26311, 26312) steht ab 2027 nicht mehr in den Fachprodukten, sondern gesammelt in 11171 Immobilienmanagement (2027: 827,2 TEUR Werterhaltung, 255,3 TEUR Wartung) ohne Aufteilung je Gebäude. Rückgänge der Fachprodukte 2027 sind insoweit Verlagerung. | Aufteilung je Gebäude (v. a. Burg Querfurt) bei der Verwaltung erfragen; bei Vergleichen 2026/2027 berücksichtigen |
| P-23 | HH 2027 Teil I S. 109, Maßnahme 25212-01.2423 „Dicker Heinrich“ (Befund T5, PR #43) | Text: Sonderprogramm Denkmalschutz, 43 % Bund, 35 % Land, 22 % Eigenanteil; Zahlen: 2026 Auszahlung 350,0 TEUR, Zuweisungen Bund und Land 0 EUR, Eigenanteil damit 100 %. | Förderbescheid/Ansatz bei der Verwaltung klären |
| P-05 | HH 2027 | Entwurf (Einbringung) vs. Beschlussfassung: Anl. 2 listet Änderungen zum Entwurf – beide Planstände getrennt abbilden. | Phase 1/2 |

## Geklärt
| Nr | Bezug | Klärung |
|---|---|---|
| P-06 | 1. Nachtrag 2026 | Vorlage-Nr. **BV 973/2026** (Befund T1); Lesefassung liegt als PDF vor (`raw/pdf/2026_NT1_HH-Plan_Lesefassung.pdf`), Beschlussvorlage selbst noch offen (siehe `T1_STATUS.md`). |
