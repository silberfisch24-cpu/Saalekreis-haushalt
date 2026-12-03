# T10 – Status

**Stand:** 03.12.2026 (Thread „T10 – Verbindlichkeiten, Rücklagen & Sondervermögen“, Auftrag vom Koordinator nach
Christians Nachricht vom 03.12.2026, 15:41 Uhr UTC)

## Auftrag
Neuer Teilbereich HH 2027: (1) Verbindlichkeiten, Rücklagen und Sonderrücklagen mit Entwicklung 2025–2030; bekannter
Widerspruch ordentliche Rücklage S. 92 (19.666,1 TEUR) gegen S. 769 (24.600,0 TEUR) beide zeigen, nicht auflösen.
(2) Christians These prüfen: Bereits früher geplante Vorhaben laufen als „neue“ Investitionen über das
Bundes-Sondervermögen Infrastruktur; faktisch Sanierung des Kreishaushalts, Eigenmittel werden frei, mehr Sozialausgaben zu
Lasten eigener Investitionen über Bundesschulden. Fakt und Bewertung trennen, These offen bestätigen oder widerlegen.
Vorjahresvergleich nur als Modell (E-007). Rechtsfragen mit R. Zahlen vor Merge durch P prüfen, danach Atlas.

## Erledigt
- Generator `analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` (liest `db/haushalt.sqlite` nur lesend, reproduzierbar)
- `V1_VERBINDLICHKEITEN_RUECKLAGEN.md` – Kreditschulden 2021–2030, Verbindlichkeiten S. 768, ordentliche Rücklage (beide
  Stände), Sonderrücklage mit Gegenbuchung S. 769, Finanzmittelbestand, Faktencheck, Fragen an die Verwaltung
- `V2_SONDERVERMOEGEN.md` – 13 Maßnahmen mit Sondervermögen (Anlage 3), Prüfung der These in drei Teilen, Faktencheck,
  Vorjahresmodell
- `out/sv_massnahmen.csv`, `out/vorjahresvergleich_modell.csv` (leer, E-007), `out/pruefungen.txt` (81/81 OK, davon
  Textbelege wörtlich gegen Seitentext), `out/t10_atlas.json`
- T10 in `00_THREAD_PROTOKOLL.md` eingetragen

## Befunde (→ Koordinator / 05_OFFENE_PUNKTE)
- BEF-T10-01 HH2027_T1 S. 769: Fußnote *1 „stehen zum Haushaltsausgleich zur Verfügung“ auch an der Sonderrücklage für
  Investitionen (2.168,2 TEUR); S. 35 setzt denselben Betrag zur Investitionsfinanzierung 2027 ein.
- BEF-T10-02 HH2027_T1 S. 121, Zeile 25, Jahr 2029: 27.017,1 TEUR gegenüber Kreditaufnahme 16.787,1 TEUR
  (`HH2027_ANL3` S. 14); 10.230,0 TEUR ohne Erläuterung (2027/2028/2030 nur 0,2–0,3 Mio. EUR Differenz).
- BEF-T10-03 `HH2027_ANL3` S. 14: „erwirtschaftete Abschreibung über die Tilgung hinaus“ 2026 3.303,9 TEUR bei Fehlbetrag
  2026 von 38.112,3 TEUR (S. 120).
- BEF-T10-04 Sondervermögen: Bei Leuna (+500,0) und Wettin Kunsttrakt (+950,0 TEUR) decken die Bundesmittel auch vor 2026
  veranschlagte Kosten (S. 31, 107); fünf Maßnahmen zu 100 % aus dem Sondervermögen.
- BEF-T10-05 SekS Wallwitz: Laufzeit 2026–2029 (S. 31), aber 372,0 TEUR Bundesmittel über den Auszahlungen 2026–2030
  (S. 107), Auszahlung 2029 = 0,0; Ursache offen (Korrektur nach Prüfung P).
- Bestätigt (zu P-24): ordentliche Rücklage S. 92 19.666,1 TEUR gegen S. 769 24.600,0 TEUR, Differenz 4.933,9 TEUR.
- Hinweis: S. 35 Text „minus 85.098,6 TEUR“ Finanzmittelbestand 2030, Tabelle S. 35 und S. 122 −85.128,6 TEUR.

## Nächster Schritt
- Prüfung der Zahlen durch P (über den Koordinator), danach Merge und Atlas-Einbindung mit T2
  (`out/t10_atlas.json`, Schlüssel `gesamt.hauptbefunde[]` wie T9)
- Nach Freigabe der Vorjahres-PDFs (E-007): `out/vorjahresvergleich_modell.csv` füllen (Investitionsprogramme 2024–2026,
  inkl. Nachtrag 2026) und V2 Abschnitt 3.1 abschließen

## Anfragen an andere Threads
- R (03.12.2026 beantwortet, eingearbeitet in V2 Abschnitt 5 und V1 Abschnitt 4; Fundstellen docs/06 Abschnitt 5.4, PR #58): Förderfähigkeit begonnener/früher veranschlagter Maßnahmen nach LuKIFG und Infra-SVG LSA
  (Stichtag, Zusätzlichkeit, Förderquote 100 %); Verwendung der Sonderrücklage für Investitionen zum Haushaltsausgleich;
  Bindung von Investitionskrediten (§ 108 KVG LSA).
- P: Nachprüfung V1/V2 gegen PDF, insbesondere S. 92, 106–112, 121–122, 768–769, `HH2027_ANL3` S. 14 und 20.
- Atlas: Einbindung umgesetzt (PR #60) und veröffentlicht (export_suche.py `schulden`, Block auf der Übersicht, DV 2026-12-03-1700), Abstimmung P.
