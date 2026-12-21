# T28 – Status

**Auftrag (21.12.2026):** Nebenrecherche Kennzahlen in Kreishaushalten und freiwilligen Leistungen: Plan → Basisrecherche (Wissensbasis) →
Selbstreview → Produktrecherche für alle Produkte HH 2027 → Gesamtbewertung nach Aussage, Vorhersage, Steuerungskraft. Eigenständig, nicht Teil D.

**Stand 21.12.2026 mittags:** Stufen 1–4 als Entwurf fertig: `PLAN.md`, `WISSENSBASIS.md`, `REVIEW_STUFE2.md`; Stufe 3 `PRODUKTE.md`
(166 Vorbilder, `vorbilder.csv`, `produkte_recherche.csv`); Stufe 4 `BERICHT.md`/`.pdf` mit `bewertung_*.csv`; Vorab `VORAB_MUSIKSCHULE.md`.
Offen: Vorbilder ◇ der großen und freiwilligen Produkte am Original prüfen (PC-Browser), Zwischenabnahme Christian.

**Befund an T2:** Die Vorbericht-Tabellen „Grund- und Kennzahlen“ im HH 2027 Teil I (u. a. S. 60–61 Sozialamt, S. 77–79 Jugendamt) sind in der
Tabelle `kennzahl` nicht erfasst (erfasst: S. 38, 40, 74, 76, 81).

**Befund an T2 (2):** Grund-/Kennzahlen der Vorjahre (HH 2025, HH 2026 Teil I) fehlen in der Tabelle `kennzahl`. T28 hat sie mit
`scripts/extract_produkte.py` gelesen (`analysen/kennzahlen/vorjahre/`); bitte in die DB übernehmen.

**Befund Datenqualität (für Bericht/Atlas):** Die „Ergebnis“-Kennzahlen der Schulprodukte 2025 (Stückkosten, Klassenstärke) passen nur in
23 von 96 Fällen zu den Ist-Grundzahlen desselben Produkts; im Plan 2027 in 92 von 96 (`bewertung_kennzahlen.csv`, Spalte ist_nachrechenbar).

## Stand 21.12.2026 mittags (Fassung 2)
- 26 Vorbilder am Original geprüft (PC-Browser): 16 bestätigt (6 mit Korrektur/Einschränkung), 1 nicht bestätigt, 9 nicht abrufbar. Protokoll analysen/kennzahlen/recherche/pruefung_original.tsv, eingelesen von erzeuge_produktrecherche.py.
- BERICHT.md nach Vorgabe Christian umgebaut: Hauptteil = Kennzahlen für das Konsolidierungsziel (große, freiwillige, Kurzliste 6 kleine/mittlere), allgemeine Kennzahlenkritik und Hinweise HH 2028 im Anhang.
- Befund (an T20/Teil D): Unterhaltsvorschuss 34111 Plan 2027 Rückforderungen 2,7 Mio. EUR gegen Ist 2025 1,11 Mio.; ausgewiesene Quote 12,5 % passt nicht zu den Grundzahlen (S. 625).
