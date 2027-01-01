# T30 – Status

**Auftrag (21.12.2026, Christian):** Übergreifende Risikoanalyse aus DB und Gesamtanalyse: Sind die Risiken in der mittelfristigen
Finanzplanung ausreichend abgebildet? Wenn nicht, welche Wirkung auf die Haushalte bis 2032, unter welchen Umständen und mit welcher
Wahrscheinlichkeit (niedrig/mittel/hoch)? Plan, Kennung T30 und Pfad `analysen/risiken/` vom Koordinator freigegeben.

**Stand 21.12.2026:** Bericht `analysen/risiken/BERICHT.md`, Generator `erzeuge_t30.py` (in GENERATOREN), Ausgaben `out/`
(Register 19 Risiken, Fälle 2032: Plan 54,6 / Realszenario 104,3 / + Fortführung politischer Leistungen 115,9 / ungünstig 169,4 Mio. EUR; EK Ende 2032 −311,7 / −359,1 / −541,5, negativ ab 2029). Stand 22.12.: Realszenario mit freien Bundesmitteln 23,9 Mio. statt Kredit (T19 S4d); Förderschule Merseburg als Risiko ohne eigenen Betrag (Teil V, V-06). Stand 23.12.: Nebenziel Kassenkredite – Tabelle R8 Kassenkredit je Fall (Ende 2032 = Höchststand: 184,4 / 344,9 / 392,4 / 574,7) und Zinsrisiko +1/+2 Punkte über die Höhe des Kassenkredits.
**Stand 24.12.2026 (gilt):** Realszenario nach Methode B0 (Entscheidung 24.12.; T19 `t19_realszenario_b0.csv`, Szenario B0-real: ohne belegte Einmaleffekte, Unterhaltsvorschuss korrigiert, Umbuchung Ist 2020 bei den Landeszuweisungen, Kassenkredit mit Haushaltsresten 2025). Fälle 2032: Plan 54,6 / Realszenario 83,7 / + Fortführung 95,3 / ungünstig 147,5; EK Ende 2032 −149,3 / −250,3 / −297,8 / −476,6, negativ ab 2029; Kassenkredit Ende 2032 184,4 / 289,3 / 336,7 / 515,6; Abstand Realszenario zu Plan 29,1. E9 mit der Steigung 3,83/J wie im Realszenario (18,7). Werterhaltung Teil V jetzt größtenteils im Trend, Rest 2028 bis 5,8, 2029–2032 bis 2,9. Die Werte von 21.–23.12. oben sind überholt.
**Stand 01.01.2027:** Teil C vor Christians Lesung gestrafft (Regeln R1–R11 der Auswertung zu Teil 1–6): Seite C-RIS-2 entfällt (Doppelung mit Einleitung 6.1), Hauptteil jetzt C-RIS, C-RIS-3, C-RIS-4; Kernaussagen ohne Wiederholung von 1.1/1.2/3.2/6.1; keine Fragen an die Verwaltung in der Lesefassung (AH-C Abschnitt 5 jetzt „Finanzausgleich ab 2027“, Stand Gutachten 09/2026); Querverweise nur in Fußnoten, Beträge im Hauptteil ohne Nachkommastelle; E9-Satz „rund 7 Mio., ohne jede weitere Erhöhung bis 19 Mio.“. Zahlen, Modell und Risikoliste unverändert.
Abgrenzung Christian 21.12.: A = Realszenario T19 B1-a (Trends, Kassenkreditzins 3 %, Unterhaltsvorschuss nach Ist; Zerlegung B1-a minus B0 = 72,0), E = erhöhte Risiken, P = politische Risiken (mit Entscheidung wann/wer, Fortführung wahrscheinlicher). Register-Spalte „im Realszenario“.

**Befunde an T0/T20:**
- Teil V Werterhaltung (bis ~13 Mio./J) ist nicht additiv zur Lücke, sondern erklärt den größten Teil der übrigen Bereiche
  (Werterhaltung 2023→2025 +15,2 von +18,4 Mio.). Vorschlag Abschlussrechnung: benannter Teil des Balkens „übrige“, Gruppe B als Risikoband.
- Klinikum (E-13, bisher ohne Bearbeiter): WP-Fehlbeträge 2026–2028, Liquiditätsdarlehen Kreis 10 Mio. bis 31.12.2029,
  31,75 Mio. Investitionen ungedeckt (HH2027_T2WP S. 79, 80, 87) – größtes Einzelrisiko außerhalb des Modells.
- Unterhaltsvorschuss: Rückgriff Plan 2,8 vs. Ist 2025 0,92 (Konto 34111.421299).

- Förderprojekte (Liste T26, Kategorie A 4,06 Mio.): Schulsozialarbeit 2,78 Mio. als B6 „hoch“ (Kreistag 2022/2024), übrige 1,27 Mio. B7 „mittel“.

- Kassenkredit (Vorgabe 21.12., Basis B-04 aus #365): B10 Zinsen auf den Kassenkredit des Plans (hoch, 5,5–7,5 Mio. 2032),
  B9 Zinsänderung +1 Prozentpunkt (niedrig, bis 3,9 Mio. 2032), Kreditrahmen/Aufsicht ohne eigenen Betrag (hoch: Höchstbetrag 20 Mio.
  ab 2028 überschritten, Genehmigungsgrenze ab 2029). Fall „günstig“ enthält jetzt auch die B-Risiken „hoch“ (untere Werte).

- Neuordnung (PR #368, nach T19 #371): B1/B10 ins Realszenario (A2/A6), E1 Zins +1, E2 Tarif +1 über Trend (neu), E7 Klinikum-Darlehen, P1–P4 politisch (Tabelle R7 mit Lücke 2032 und EK).

**Abhängigkeit:** Generator liest `gesamtanalyse/V_vermoegen/eingabe/foerderprojekte_2027.csv` aus PR #354 (T26); Gate erst nach dessen Merge grün.
**Lokal:** `scripts/pruefen.py` hängt im Container (bekannt), Generator deterministisch geprüft; maßgeblich ist die CI-Action.

**Stand 23.12.2026, Teil C im Repo (vom Auftraggeber am 23.12. bestätigt), Status „vorläufig abgeschlossen“:**
Sonderkapitel C-RIS (`gesamtanalyse/C_risiken_szenarien/C-RIS_1–4`, je eine Seite) mit Anhang `gesamtanalyse/anhang/AH-C_risiken.md`;
Grafiken und Anhang erzeugt `gesamtanalyse/werkzeuge/erzeuge_c_ris.py` (in GENERATOREN) aus den T30- und T19-Ausgaben.
Lesefassung: `python3 -I gesamtanalyse/werkzeuge/erzeuge_pdf.py --sonder C-RIS`. Volle Risikoliste im Anhang, Schulsozialarbeit politisch,
Klinikum mit Verweis auf Abschnitt K. Die bisherigen Einzelkapitel C-00 bis C-11 bleiben als Vertiefungen unverändert stehen
(Zahlenstand vor dem Realszenario); Einordnung bei der Schlussredaktion.
Korrektur 23.12. (Befund T49): P3 Verlustausgleich Klinikum nach Erfolgsplan HH2027_T2WP S. 82–83 (2028 4,2 bis 2031 5,3, 2032 5,7 [A]) statt S. 87 (aus dem Vorjahresplan übernommen); E7 im Fall ungünstig nicht neben P3.

**Stand 01.01.2027 nachmittags:** Rückmeldungen zur Lesung von Teil C eingearbeitet. Titel „Zusätzliche Risiken bis 2032“; Hauptteil C-RIS (Überblick), C-RIS-2 (C.1 Risiken von außen), C-RIS-3 (C.2 politische Risiken, gleiche Tabellenform), C-RIS-4 (C.3 Was das bis 2032 bedeutet). Neues Risiko P5 Förderschule Merseburg (Höchstbetrag 32 statt 8,65 Mio. EUR, Mehrkosten über Kredit 2028/29, 3 % Zins, Tilgung 25 J., Abschreibung 50 J.; 2032 rund 1,1 Mio. EUR). Fälle 2032: 54,6 / 83,7 / 96,5 / 148,7; EK −149,3 / −250,3 / −301,9 / −480,8; KK 184,4 / 289,3 / 340,8 / 519,7. Anhang C je Abschnitt mit Einleitungssatz, drei neue Grafiken (Landeszuweisungen, Verlauf je Gruppe, Treffsicherheit), Verweis Kassenkredit je Jahr: Anhang 3, Abschnitt E. Register (Anhang C Abschnitt 2) im Querformat; Quelle Förderschule-Plan 8,65 Mio. EUR: HH2027_T1 S. 31 (Hinweis P).
