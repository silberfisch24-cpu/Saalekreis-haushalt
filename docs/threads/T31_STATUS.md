# T31 – Status

**Auftrag (22.12.2026, Christian):** Analyse, wie weit die geplanten Investitionen ab 2027 die Finanzmittel belasten (gefördert / nicht gefördert),
ob Investitionskredite bei leerer Kasse und Kassenkrediten rechtlich zulässig sind, wie Zins, Tilgung und Abschreibung bei negativem Saldo
zu bewerten sind, was sonst zu beachten ist; dazu ein einfach erklärbares Eckfall-Modell.

**Stand 22.12.2026:** Bericht `analysen/investitionen_tragbarkeit/BERICHT.md`, Generator `erzeuge_t31.py` (in GENERATOREN), Ausgaben `out/`
(TABELLEN.md I1–I6, vorhaben.csv, t31_werte.json, zwei Grafiken). Vorhabensliste je Jahr = Finanzplan Zeile 22 (im Skript geprüft).

**Kernzahlen (Mio. EUR, 2027–2030):** Investitionen 115,3; ohne Projektförderung 72,6; Eigenanteil 74,5; neue Kredite 46,0.
Verzicht auf alle kreditfinanzierten Vorhaben verbessert die Kasse bis Ende 2030 nur um 5,9.

**Neufassung 22.12.2026 (Auftrag Christian):** `BERICHT.md` neu geschrieben: Ist-Stand, Merseburg (was zu welchem Preis), Investitionen nach
Förderung, ungeförderte Vorhaben mit Förderregeln und freien Bundesmitteln abgeglichen, Vorschlag je Vorhaben. Recht, Zins und Eckfälle stehen jetzt in
`ANHANG_RECHT_ECKFAELLE.md`. Neuer Generator `erzeuge_t31b.py` mit Handeingabe `einstufung.csv` (Einstufung, keine Fakten),
Ausgabe `out/TABELLEN_UNGEFOERDERT.md` (U1–U6) und `t31b_werte.json`.
Kernzahlen: frei 23,9; Stufe 1 zum Planpreis 23,7; Merseburg 8,65 (HH 2027) gegen 31,1 (HH 2026); Kredite 46,0 → 22,4 → 10,2.

**Ratssystem ausgewertet (22.12.2026):** Protokolle des Bildungsausschusses 2025/2026, BV 894/2025 und BV 972/2026. Die Förderschule GE „Merseburg“
soll in Braunsbedra gebaut werden (12.10.2026); Bad Lauchstädt ist entfallen. Kosten nennen die Protokolle nicht. Die Verwaltung kündigt in beiden
Vorlagen an, die Schule später aus dem Sondervermögen anzumelden. Fundstellen (getfile-Nummern) in den Fußnoten des Berichts.

**Quelldatei Kreditwirkung (23.12.2026, Befund P aus der tiefen QA):** Neuer Generator `erzeuge_t31c.py`, Ausgabe `out/t31c_kreditwirkung.json` und
`out/TABELLEN_KREDITWIRKUNG.md` (K1–K4). Belegt die Investitionswerte (`INV`) in `analysen/szenarien/erzeuge_t19.py`, die bisher auf eine Datei außerhalb
des Repos verwiesen. Abweichung zu den dort eingetragenen Werten höchstens 0,005 Mio. EUR (Rundung der Kredite je Jahr). Abgrenzung: Die Variante „realistisch“
zählt die 23,9 Mio. EUR Bundesmittel nicht doppelt, ist aber eine Obergrenze. Kapitel V-06 bleibt Entwurf und ist nicht im Repo.

**Lesefassung:** https://claude.ai/artifact/RQRWqcsDrFAj2AFKdaHpPD

**Offen**
- Protokoll des Bildungsausschusses vom 23.11.2026 (TOP 6 Neubau Förderschule Braunsbedra, TOP 7 Haushalt 2027) nachlesen, sobald veröffentlicht.
- Zahlen von P geprüft (PR #386, 22.12.2026). Übernahme in die Gesamtanalyse entscheidet Christian.
- KVG LSA: Wortlaut aus der Broschüre des Ministeriums (Stand 05/2024), Abgleich mit der Fassung vom 17.12.2025 durch Thread R; landesrecht.sachsen-anhalt.de war aus der Cloud nicht erreichbar.
