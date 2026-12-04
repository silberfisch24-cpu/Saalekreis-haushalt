# T12 – Konnexität Land und Bund: Status

Auftrag (Christian, 04.12.2026 14:23 Uhr, über den Koordinator): Auswertung zum Konnexitätsprinzip in den Auswertungen
(Haushaltslage), aufgeschlüsselt nach Land und Bund, direkten Erstattungen und versteckten Kosten (Personal, Gebäude, IT);
Hinweise, wo die Benennung im HH-Entwurf von der Rechtslage abweicht. Datenbasis nur HH 2027.

## Erledigt (04.12.2026)
- Wortlaut Art. 87, 88 Verf LSA (über Christians Browser) und Art. 84, 85, 104a GG gelesen: `analysen/konnexitaet/RECHT.md`.
- 20 Aufgaben (110 Produkte) mit Rechtsquelle und Wirkungskreis nach Rechtslage zugeordnet: `aufgaben.csv` [E].
- Skript `analysen/konnexitaet/konnexitaet.py`: Kosten, Erstattungen nach Geldgeber (Regel „Wer zahlt mit?“), FAG-Zuweisungen,
  Durchleitungen, Gemeinkosten der Querschnittsdienste [M], Lücke je Aufgabe 2025–2030; Ausgaben `out/`, `TABELLEN.md`.
- Bericht `analysen/konnexitaet/BERICHT.md` (Kernaussage, Bund/Land, übertragener Wirkungskreis gegen Auftragskostenpauschale,
  versteckte Kosten, 8 Hinweise zur Benennung, Faktencheck, Grenzen, KI-Einschätzung).
- Atlas: Abschnitt A6 „Bezahlen Bund und Land die Aufgaben, die sie dem Kreis zuweisen?“ in der Haushaltslage, Sprungmarke
  „Konnexität“, Daten über `scripts/export_suche.py` (Block `konnex`). Konsistenzprüfung: keine neuen Befunde
  (zwei bestehende: t-05, a-06-1).

## Ergebnisse
- Kosten der zugewiesenen Aufgaben 2027 rund 330 Mio. EUR (mit Gemeinkosten [M]); der Kreis trägt 168,1 Mio. EUR.
- Übertragener Wirkungskreis: Auftragskostenpauschale 34,0 Mio. EUR deckt die Kosten in den Produkten (24,1 Mio. EUR);
  mit Gemeinkosten fehlen 0,9 bis 4,9 Mio. EUR (2030: 4,0 bis 7,8 Mio. EUR) [M].

## Befunde an T0 / offene Punkte
- 31161: Bundesmittel (§ 46a SGB XII) als „Kostenerstattung vom Land“ gebucht; im Baustein „Wer zahlt mit?“ erscheinen sie als Land.
- Hilfe zur Pflege und Eingliederungshilfe: im Plan „übertragener Wirkungskreis“, rechtlich Heranziehung für das Land; Kostenregel fehlt.
- 31341 Arbeitsgelegenheiten AsylbLG im Plan „freiwillig“, rechtlich Soll-Pflicht.
- Rechtsprechung LVerfG LSA zu Art. 87 Abs. 3 Verf LSA nicht ausgewertet (P-R09).
- Ausgleichsanspruch gegen das Land nur je Gesetz begründbar (Art. 125a GG, Hinweis R); nicht je Gesetz geprüft.
- DB: Produkt 53611 (Breitband) hat 2027 keine Bezeichnung in der Tabelle produkt (an T2); im Skript ergänzt.

## Nachbesserung nach Prüfung P (04.12.)
- hinweise.csv ohne Semikolons im Text, Skript prüft die Spaltenzahl.
- 31341: 106 TEUR (S. 588), Vorbericht 100,0 TEUR (S. 64).
- GDG-Hinweis nur noch 41431 (S. 695); 41411 gestrichen (S. 689: 99,9 % übertragen).
- Asyl-Zitat S. 64 und Zitat S. 93 wörtlich. Atlas: „Beträge in EUR“ gestrichen.

## Anfragen an andere Threads
- **T0/Koordinator:** Kennung T12 in `docs/threads/00_THREAD_PROTOKOLL.md` eintragen.
- **R:** erledigt in PR #176 (R-Q47, R-Q48).
- **T11:** Einbau A6 gegen Muster und Farblogik prüfen. **T2:** nach Merge veröffentlichen (DV erhöhen).
- **T5/T11:** Geldgeber-Regel für 31161/448100 (Bund statt Land) prüfen.

## Nächster Schritt
Prüfung durch P, danach Veröffentlichung durch T2.
