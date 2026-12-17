<!--
Handgeschrieben von Thread T8 (KI) am 03.12.2026 (geprüft nach PR #47 und #74; Nr. 3 mit Vorjahresplänen HH 2025/2026 aktualisiert in der Nachtschicht) zu DB-Stand eb99cf37294d. Nachgeprüft 17.12.2026 (QA): Die DB b42599e7b306 unterscheidet sich davon nur im Produktnamen 53611 „Breitband“, alle Tabellen mit Zahlen sind gleich – db_sha256: b42599e7b306
Wird von erzeuge_bericht.py als Abschnitt 6 eingefügt. Ändert sich die DB, warnt der Generator; dann Zahlen neu prüfen.
Regeln: nur Zahlen, die im Bericht (Abschnitte 1–4) oder in out/*.csv mit Beleg stehen; Einschätzungen als solche formulieren.
-->
Die folgenden Punkte sind eine **Einschätzung der KI** auf Grundlage der belegten Zahlen in den Abschnitten 1–4. Sie sind
Lesehilfe und Prüfauftrag, keine Feststellung und keine politische Bewertung.

1. **Das Defizit ist strukturell, nicht einmalig.** Bis 2030 wachsen die Aufwendungen etwa doppelt so stark wie die Erträge
   (+24,3 gegenüber +11,4 Mio. EUR, Abschnitt 1.1). Größter Treiber sind die Transferaufwendungen, also Sozial- und
   Jugendhilfeleistungen (+14,4 Mio. EUR). Die Verwaltung nennt dieselben Treiber (S. 92). Nach Einschätzung der KI lässt sich
   die Lücke von 40 bis 48 Mio. EUR je Jahr (2028–2030) weder mit der Rücklage noch mit einzelnen Kürzungen schließen.

2. **Der Ausgleich 2027 hängt an einer Annahme.** Auch wenn sich das Ergebnis 2026 wie erhofft um rund 10 Mio. EUR verbessert,
   fehlen rund 5 Mio. EUR. Das ist eine Rechnung von T8: Die Verwaltung nennt etwa 30 Mio. EUR verfügbare Rücklage (S. 92)
   bei einem Defizit von 35,0 Mio. EUR (S. 26); siehe Auf einen Blick, Nr. 2. Ab 2028 ist laut Plan keine Rücklage mehr vorhanden.
   Damit stellt sich die Frage nach einem Haushaltskonsolidierungskonzept (§ 100 Abs. 3 KVG LSA). Den Bedarf daran beurteilt
   die KI nicht abschließend.

3. **Die Ansätze liegen häufig ungünstiger als das letzte Ist, und das wiederholt sich.** Bei 26 Produkten planen beide
   Ansätze (2026 und 2027) einen relevant höheren Zuschussbedarf als das Ist 2025, zusammen 41,7 Mio. EUR Abstand zwischen
   Ist 2025 und Ansatz 2027 [R]. Bei 7 Produkten liegt der Ansatz 2027 günstiger als das Ist, mit zusammen 9,6 Mio. EUR
   Abstand [R] (`out/auffaelligkeiten.csv`, Muster „Plan weit vom Ist“, ohne Produkt 61111). Der Plan-Ist-Vergleich mit
   den HH 2025 und 2026 zeigt, dass das überwiegend kein neuer Effekt ist: Bei 16 der 26 Produkte lag schon der Ansatz
   2025 deutlich in derselben Richtung neben dem Ergebnis, bei 12 davon auch der Ansatz 2024 (Abschnitt 3). Insgesamt fiel
   das Ergebnis 2024 um 7,6 Mio. EUR und 2025 um 17,2 Mio. EUR günstiger aus als angesetzt (Abschnitt 1.4) [R]. Nach
   Einschätzung der KI spricht das für eine vorsichtige Planung; das Defizit 2027 dürfte im Plan eher höher ausgewiesen
   sein, als es am Ende eintritt. Die Finanzplanung ist dagegen kein verlässlicher Anker: Für 2027 sah der HH 2025 einen
   Fehlbetrag von 15,8 Mio. EUR vor, der HH 2026 39,7 Mio. EUR, angesetzt sind jetzt 35,0 Mio. EUR (Abschnitt 1.4). Zwei
   Vergleichsjahre reichen für eine Regel noch nicht; ältere Pläne und die Jahresabschlüsse wären der nächste Prüfschritt.
   Es bleibt ein Schwerpunkt für die Prüfung auf Planungsfehler.

4. **Die Erträge schwanken stark und sind pauschal geplant.** Die Kreisumlage schwankt zwischen 110 und 177 Mio. EUR
   (2025–2027), weil Leunas Steueraufkommen zeitversetzt durchschlägt (Vertiefung T7). Für 2028 und 2029 sind je 116,0 Mio.
   EUR angesetzt, also runde Beträge unter dem Wert 2027 (S. 765). Laut Vorbericht stützt der Kreis die Planung der
   Folgejahre auf die mittelfristige Finanzplanung der Stadt Leuna, die eher mit rückläufigem Steueraufkommen rechnet (S. 93).
   Die KI hält die runden Werte trotzdem eher für vorsichtige Pauschalen als für eine Berechnung aus Umlagegrundlagen. Das
   Defizit der Finanzplanung reagiert darauf unmittelbar.

5. **Schulen 2027: Spitze durch Bauunterhaltung.** Der Teilhaushalt 04 steigt 2027 um 3,9 Mio. EUR und fällt 2028 um
   5,2 Mio. EUR (Abschnitt 2.4). Das tragen vor allem Unterhaltungsmaßnahmen, etwa bei Produkt 24321 (Zentrale schulbezogene
   Leistungen, Unterhaltung und Wartung 2027 zusammen 3,4 Mio. EUR, S. 460) und bei 22118 (GB Schule Merseburg/Mücheln,
   1,85 Mio. EUR Unterhaltung nur 2027, S. 448). Nach Einschätzung
   der KI ist das ein Einmaleffekt und kein Trend. Für die Frage, ob Maßnahmen verschoben werden können, ist er trotzdem
   relevant.

6. **Umschichtungen verdecken Bewegungen.** In den Teilhaushalten 04 und 06 bewegen sich die Produkte brutto um 15,7 bzw.
   8,5 Mio. EUR, netto aber nur um −3,9 bzw. +0,3 Mio. EUR (Abschnitt 2). Ein Beispiel sind die Versorgungskassenbeiträge
   im Personalmanagement (Teilhaushalt 02), deren Verlagerung T4 auswertet. Die KI rät, solche Verschiebungen nicht als
   Mehr- oder Minderbedarf zu lesen.

7. **Die Produktblätter sind nicht durchgängig gepflegt.** Beispiele: Unterhaltung je Straßenkilometer 2027 gedruckt
   −163.224,96 EUR statt rechnerisch −13.224,96 EUR (S. 742). In mehreren Schulen passen die Kennzahlen 2026 nicht zu den
   eigenen Grundzahlen. Teils stehen in drei Schulen identische Werte, und einmal steht die Klassenstärke 36,34, die dem
   Wert „Bewirtschaftungskosten je qm“ entspricht (S. 399). Im Vorbericht weichen Text und Tabelle zum Finanzmittelbestand
   2030 um 30 TEUR voneinander ab (S. 35). Nach Einschätzung der KI mindert das die Aussagekraft der Kennzahlen als
   Steuerungsgröße, nicht die Beträge des Plans.
