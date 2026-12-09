# T10 – Status

**Stand:** 03.12.2026, Nachtschicht (Thread „T10 – Verbindlichkeiten, Rücklagen & Sondervermögen“, Auftrag vom Koordinator nach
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

## Nachtschicht 03.12.2026 (Auftrag Ü, Checkliste B13/B14; Freigabe 2024/2025 durch Christian, E-007)
- B14 erledigt: `out/vorjahresvergleich_modell.csv` gefüllt (13 Maßnahmen × Plan 2024 KF, 2025, 2026, 1. NT 2026),
  57 Belegzeilen wörtlich gegen Seitentext geprüft; 2025 direkt aus `raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf`
  (nicht aus `haushalt_2025.sqlite`, Anlagen dort ungeprüft), 2024 aus der Kurzfassung (PDF), 2026 aus `haushalt_2026.sqlite`.
  V2 Abschnitt 3.1, 3.2, 3.3, 3.4, 4, 5 und 6 aktualisiert. Ergebnis: 12 von 13 Maßnahmen standen in früheren Plänen,
  7 als Investition ohne Bundesmittel (23.783,0 TEUR im HH 2026), vier Straßen als Erhaltungsaufwand.
- B13 erledigt: V1 um Bilanzwerte 2022–2024 (`JA2023`, `JA2024`) ergänzt: Investitionskredite, Kreditaufnahmen,
  freie und gebundene ordentliche Rücklage, Sonderrücklage, liquide Mittel; Abgleich mit S. 22 und S. 36. Kopfvermerk
  „Keine Vorjahrespläne“ entfernt. Prüfungen 282/282 OK.
- BEF-T10-05 (Wallwitz 372 TEUR) aufgeklärt: = Haushaltsrest 312,0 + Rechnungsergebnis 2025 60,0 TEUR (`HH2026_NT1` S. 39);
  ebenso Leuna 500,0 = HHR 500,0 und Wettin 950,0 = HHR 919,1 + RE 30,9.
- Neue Befunde:
  - BEF-T10-06 S. 36 „Ist + HER“: Verschuldung 2022–2024 liegt um 4.617,8 / 4.000,0 / 2.000,0 TEUR über der Bilanz;
    entspricht genau den ermächtigten, erst später aufgenommenen Krediten (`JA2023` S. 25, `JA2024` S. 27, S. 20).
  - BEF-T10-07 Domnitz (167,0) und Holleben (550,0 TEUR): Erhaltungsansatz 2026 bleibt im Nachtrag neben der neuen
    Investition stehen (`HH2026_NT1` S. 35–36, 43–44) – Frage an die Verwaltung.
  - BEF-T10-08 Vorbericht S. 31 Wallwitz „gesamt 2026–2029“; laut Plan 2024 Auszahlungen ab 2024 (`HH2024_KF` S. 102).
  - BEF-T10-09 Nachtrag 2026 S. 21 „bisher nicht veranschlagt“: K 2272 Gatterstädt stand mit 553,0 TEUR im HH 2026 (S. 120).
  - Hinweis JA 2023: Entnahme Sonderrücklage 2.489.289,58 (S. 24) gegen 2.489.296,58 EUR (S. 25).
- Nicht lösbar: rechtlicher Maßnahmebeginn (Stichtag § 4 LuKIFG) und Abfluss der Ansätze 2023/2024 für Wettin und
  Wallwitz stehen in keinem Plan; JA 2025 liegt noch nicht vor (Bilanz 2025 nur über HH 2027 S. 22).

## V4 Eigenkapital und Überschuldung (Auftrag Christian über Koordinator, Freigabe 09.12.2026)
- `V4_EIGENKAPITAL.md`, Daten in `out/t10_atlas.json` unter `eigenkapital`, `export_suche.py` liefert `berichte.v4`.
  Ziel im Atlas: Auswertungen > Haushaltslage, neuer Abschnitt 1.5 (Einbau T11, Veröffentlichung T2).
- Kern: Eigenkapital Ende 2025 168,5 Mio. EUR, Fehlbeträge 2026–2030 206,3 Mio. EUR → 2030 aufgebraucht, Überschuldung
  nach § 98 Abs. 5 KVG LSA; Ende 2029 4,5 Mio. EUR (Variante Hochrechnung 2026 +10 Mio.: 14,5).
- P-24 geklärt: Verwaltung (Mitteilung Amt für Finanzwesen 07.12.2026) bestätigt 19,7 Mio. EUR (S. 92), S. 769 fehlerhaft;
  V1 Abschnitt 3, Kernaussage, Faktencheck und Fragen angepasst.

## V3 Tilgung, Zinsen, Verpflichtungsermächtigungen (Auftrag Christian über Koordinator, 04.12.2026)
- `V3_SCHULDENDIENST_VE.md` aus `erzeuge_t10.py`: je Teil Worum es geht, Auf einen Blick, Weitere Details; Faktencheck.
- Grafikdaten in `out/t10_atlas.json` unter `schuldendienst` (Serien mit Jahr, Wert, Ist/Plan/Finanzplanung, Beleg);
  `scripts/export_suche.py` liefert `berichte.v3`. Einbindung in `vSchulden` macht T11 nach dem Merge.
- Kern: Zinsen Kommunalkredite 2027–2030 7.120,0 TEUR (S. 767); Kreditaufnahme 2027–2030 45.954,5 gegen Tilgung
  15.540,0 TEUR; VE 2027 34.080,1 TEUR, davon 25.730,1 fällig 2028 (59 % der Investitionsauszahlungen 2028).
- 400/400 Prüfungen OK.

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
- BEF-T10-10 Zinsen für Kassenkredite fehlen im Plan, obwohl der Finanzmittelbestand ab 2028 negativ ist (S. 122, S. 767);
  Modell [M]: je Prozentpunkt Zins rund 0,9 Mio. EUR 2028–2030.
- BEF-T10-11 Dieselben Maßnahmen erhalten Jahr für Jahr neue VE (Leuna 2025–2027 viermal, K 2139 dreimal 3.164,0 TEUR).
- Hinweis: S. 35 Text „minus 85.098,6 TEUR“ Finanzmittelbestand 2030, Tabelle S. 35 und S. 122 −85.128,6 TEUR.

## Nächster Schritt
- V3: Prüfung durch P, danach Merge; T11 bindet in `vSchulden` ein, T2 veröffentlicht.
- Prüfung der Zahlen durch P (über den Koordinator), danach Merge und Atlas-Einbindung mit T2
  (`out/t10_atlas.json`, Schlüssel `gesamt.hauptbefunde[]` wie T9)
- Prüfung der Nachtschicht-Ergänzungen (V1 1, 3.1, 4, 5; V2 3.1–3.4, 4, 6) durch P, danach Atlas über T2

## Anfragen an andere Threads
- R (03.12.2026 beantwortet, eingearbeitet in V2 Abschnitt 5 und V1 Abschnitt 4; Fundstellen docs/06 Abschnitt 5.4, PR #58): Förderfähigkeit begonnener/früher veranschlagter Maßnahmen nach LuKIFG und Infra-SVG LSA
  (Stichtag, Zusätzlichkeit, Förderquote 100 %); Verwendung der Sonderrücklage für Investitionen zum Haushaltsausgleich;
  Bindung von Investitionskrediten (§ 108 KVG LSA).
- P: Nachprüfung V1/V2 gegen PDF, insbesondere S. 92, 106–112, 121–122, 768–769, `HH2027_ANL3` S. 14 und 20.
- Atlas: Einbindung umgesetzt (PR #60) und veröffentlicht (export_suche.py `schulden`, Block auf der Übersicht, DV 2026-12-03-1700), Abstimmung P.
