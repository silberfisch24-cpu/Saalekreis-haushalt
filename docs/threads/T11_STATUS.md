# T11 – Status

**Stand:** 04.12.2026 · Thread „T11 – Atlas für die Fraktion verständlich aufbereiten“ · Branch `claude/project-thread-c69os7`

## Auftrag
Christian, 04.12.2026 (freigegeben 08:20): Struktur und Verständlichkeit des Atlas verbessern, **keine neuen Daten**.
Zwei Darstellungen trennen (Haushalt wie in der Satzung | Auswertungen zu gezielten Fragen); jedes Thema und jeder
Teilabschnitt nach dem Muster Einführung → Kernaussage mit 1–2 Grafiken → Tabellen für Spezialisten eingeklappt.

## Erledigt
- `dashboard/index.html`:
  - Navigation in zwei Gruppen „Haushalt 2027“ und „Auswertungen“.
  - Startseite neu: Erklärung der zwei Teile, Einstieg je Teil, „Der Haushalt 2027 in Zahlen“ (Werte aus dem
    Gesamtplan S. 120/121) mit Grafik Jahresergebnis; Hauptbefunde T9, Kernaussagen T10 und Textbericht T8 sind von der
    Startseite in die Auswertungen umgezogen.
  - Neue Seite `#auswertungen` (Übersicht, je Auswertung Frage, Kurzfassung, Grafik) und `#lage` (Haushaltslage aus
    T9 A1–A5, je Teilabschnitt Frage, Einführung, Kernaussage, Grafik, ausführliche Fassung eingeklappt; Anker `#lage~A1`…).
  - Kopf nach Muster (Funktion `kopf`, Texte in `AW`) für Schulden, Kreisumlage/Leuna, Personal, Jugendhilfe,
    Pflicht/freiwillig, freiwillige Leistungen; bisherige Methodik-Hinweise und Kernaussagen T10 eingeklappt im Kopf.
  - `musterAnwenden()`: Einführung je Teilabschnitt, Zusammenfassung der Faktencheck-Bewertungen, alle Tabellen und
    die Kurvenkarten der Jugendhilfe eingeklappt („Für Spezialisten“), lange Berichtsabschnitte T10 nach dem ersten Absatz
    eingeklappt; gilt auch nach Neuaufbau durch Filter (MutationObserver).
  - Nachschlage-Seiten: kurze Einführung je Seite; auf Teilhaushalt-, Amts- und Produktseiten sind Faktencheck und
    KI-Einschätzung des Textberichts T8 als „Einordnung (Auswertung)“ eingeklappt.
  - Grafiken (`grafik`, `hbalken`) als SVG mit Theme-Farben, Plan schraffiert bzw. hohle Punkte, Quelle je Grafik.
- `analysen/gesamtbericht/MUSTERVORLAGE_ANALYSETEXT.md`: Abschnitt „Muster für Auswertungen im Atlas“.

## Zahlen und Belege
Keine neuen Daten, keine neuen Rechnungen. Texte verdichten die geprüften Kernaussagen: T9 A1–A5 (hauptbefunde_atlas.json),
T10 V1/V2, T7 Kurzfassung, T4 BERICHT und BERICHT_ZEITREIHE, T3 BERICHT „Auf einen Blick“, T5 BERICHT Abschnitt 1 und
freiwillig/AUSWERTUNG „Auf einen Blick“. Grafiken rechnen mit daten.json (Gesamtplan Z. 22, Finanzplan Z. 30, T10-Tabelle
Schuldenstand, T7 Langfristreihe, T4 lang.gesamt/budget, T3 je_einwohner, T5 freiwillig/aufgaben, T9 A4-Tabelle).
Einzige feste Werte in Grafiken: T9 A3 (45/27 und 52/25 Produkte) und A1 (35,0 / 19,7 / 15,4 Mio. EUR), wie in T9.

## Befunde (→ Koordinator)
- T3 BERICHT „Auf einen Blick“ Nr. 2 nennt für 2026→2027 „3,2 von 4,0 Mio. EUR Mengeneffekt“; die Tabelle „Menge oder
  Preis?“ im Atlas (Zerlegung 2026–2027, 14 Zeilen) summiert sich auf 4,29 Mio. EUR Δ, davon 2,76 Mio. EUR Menge.
  Vermutlich andere Abgrenzung (zehn Hilfearten); der Satz ist deshalb nicht in die Kernaussage übernommen. Bitte T3 klären.

## Nächster Schritt
PR → Prüfung P → Merge → Veröffentlichung durch T2 (DV erhöhen). Danach entscheidet Christian über die nächsten Schritte.

## Runde 2 (04.12.2026, Freigabe Christian 08:24)
Vorgaben: „Weitere Details“ statt „Für Spezialisten“; Kurznamen der Ämter passen; Querbudgets als eigener Reiter, jedes
ein- und ausklappbar; Jahresvergleich teilen; Grafiktyp je Amt/Auswertung frei, Aufbau, Begriffe und Farblogik einheitlich.
- `dashboard/index.html`:
  - 3. Navigationszeile „Ämter“ (Kurzbezeichnungen, gruppiert nach Teilhaushalt, offen auf Ämter- und Querbudgetseiten,
    auf dem Handy Auswahlliste) mit Reiter „Querbudgets“ (`#querbudgets`, 99-1 bis 99-9 je aufklappbar; `#a-99-x` öffnet dort).
  - Ämter-, Teilhaushalts- und Produktseiten nach demselben Muster wie die Auswertungen (`nachKopf`): Worum es geht →
    „Auf einen Blick“ (Kurzfassung des T8-Textes: Kernaussage, Treiber, Gegenbewegung, Finanzplanung) → Grafik
    Zuschussbedarf 2025–2030 und Grafik „Was sich 2027 gegenüber 2026 ändert“ → Kerntabelle → „Weitere Details“.
    Vorjahre, Treffsicherheit, Planverschiebung, Rechensätze, Muster, Faktencheck und KI eingeklappt als „Einordnung (Auswertung)“.
  - Übersichten Teilhaushalte/Ämter mit Balken je Einheit; Teilhaushalte jetzt Zeile 25 (wie Texte und Grafiken).
  - Gesamtplan, Änderungen zum Entwurf (Zusammenfassung aus Anlage 2, deckt sich mit den Summenzeilen), Gemeinden (Grafik
    zehn größte, Methodik eingeklappt) nach Muster. Datenprüfung aus der Navigation in die Fußzeile.
  - Jahresvergleich geteilt: Plan 2026/2027 bleibt; Plan-Ist und Planverschiebung jetzt in Haushaltslage A5, Bilanz und
    Finanzrechnung in A2 (eingeklappt).
  - Auswertungen: A5-Grafik nachgebaut (Werte T9 A5 Tabelle 1), Jugendhilfe Grafik Menge/Preis (Zerlegung T3, zehn
    Hilfearten, 4,04/2,43/1,61 Mio. EUR), Leuna Schaubild „was ankommt“ (Rechenbeispiel T7 Variante A, B im Quellsatz),
    Personal in Gruppen (Stellen insgesamt, je Amt), Schulden Recht/Methode gruppiert, Relevanzschwelle eingeklappt ans Ende.
- `dashboard/KONSISTENZ_CHECKLISTE.md` (neu), `tests/atlas_konsistenz.js` (prüft alle 198 Seiten; Stand: keine Befunde
  außer zwei Fehlzählungen des Satzzählers bei Abkürzungen „J. J.“ und „Kap.“ in t-05 und a-06-1).
- `dashboard/FARBKONZEPT_VORSCHLAG.md` (nur Vorschlag, nicht umgesetzt).
- Mustervorlage: Begriff „Weitere Details“, Aufbau Nachschlage-Seiten, Trennregel des T8-Textes.
Nicht umgesetzt: zweite Grafik „Rücklagen 2022–2027“ bei Schulden, weil Bilanz (Rücklage aus Überschüssen) und Vorbericht
(ordentliche Rücklage) verschiedene Größen ausweisen; eine gemeinsame Reihe wäre irreführend.

## Runde 3 (04.12.2026): Reiter in drei Stufen, Jahresfarben
Freigabe Christian 04.12.2026 („Gern mit Kurznamen … visuell nutzbar … Umsetzung kann losgehen“), Grundlage
`/mnt/project-files/t11/PRUEFUNG_Stufe3_Navigation_2026-12-04.md`.
- Kopfzeile: Stufe 1 (Haushalt 2027 | Auswertungen) als Umschalter neben dem Titel, Stufe 2 nur die Reiter des aktiven
  Teils. Höhe auf dem Tablet quer 113 px statt rund 200 px mit offener Ämterzeile. Stufe 3 unter der Kopfzeile, scrollt mit weg.
- Stufe 3 Unterseiten: Teilhaushalte 01–10 mit Kurznamen; Ämter nach Teilhaushalt (aktiver Teilhaushalt aufgeklappt, übrige
  als Nummer, Klick klappt auf); Querbudgets als eigene Gruppe mit neun Kurznamen; Produktseiten markieren ihr Amt.
- Stufe 3 Sprungleisten: Änderungen zum Entwurf, Haushaltslage (ersetzt die Leiste im Seiteninhalt), Schulden & Rücklagen,
  Kreisumlage & Leuna, Personal, Jugendhilfe, Pflicht/freiwillig, Freiwillige Leistungen. Ohne Stufe 3: Übersicht,
  Gesamtplan, Gemeinden, Jahresvergleich, Alle Auswertungen. Handy: Stufe 3 als Auswahlliste, Stufe 2 waagerecht wischbar.
- Säulen je Jahr mit einer Reihe: Ist kräftig grau, Plan 2027 Akzentfarbe voll, übrige Planjahre hell schraffiert, Legende
  mit den drei Arten. Damit sind die bisher blauen bzw. orangen Einzelreihen (z. B. Zuschussbedarf freiwillige Leistungen)
  jetzt nach Jahresart gefärbt; Veränderungsgrafiken bleiben blau/orange.
- Prüfskript um Kopfzeilenhöhe, aktive Reiter, Stufe 3 und Jahresfarben ergänzt; Checkliste 1.9, 4.3, 5.

## Korrekturen Runde 3 und Hilfe & Info (04.12.2026)
Rückmeldung Christian 10:26 (Schriften, Beschriftung, Stufe 3 beim Scrollen, Vorzeichen) und Auftrag „Hilfe und Info in einem 3. Hauptbereich“.
- Vorzeichenregel (Checkliste 4.6): Vorzeichen gehört zur genannten Größe und ist in Text und Grafik gleich; Farbe = Wirkung.
  `grafVeraenderung` mit Art zuschuss/ergebnis/posten. Behoben: TH 10 und alle Einheiten mit Überschuss oder drehendem
  Ergebnis (zeigten Zuschussbedarf statt Ergebnis), Änderungen zum Entwurf (zeigten „Zuschussbedarf“ für Ertrags-/Aufwandsposten),
  Jahresvergleich (gemischte Produkte jetzt Ergebnis), Leuna-Schaubild (keine doppelte Verneinung). Einführungstext TH/Amt
  nennt Überschuss statt Zuschuss, wo zutreffend. Prüfskript vergleicht Vorzeichen Text/Grafik: vorher 16 Seiten mit Widerspruch, jetzt 0.
- Stufe 3 in der Kopfzeile, bleibt ab Tablet sichtbar; Sprungleiste markiert den aktuellen Abschnitt. Jede Stufe einzeilig
  (Ämter ohne Nummer in der Zeile, Nummer im Tooltip; bei offenen Querbudgets „Ämter 01–10“).
- Schriften: Navigation durchgehend IBM Plex Sans (keine Monoschrift mehr in Stufe 3), Größen je Stufe festgelegt, h2 der
  Übersichtskarten auf 18 px; Tabelle 1a in der Checkliste. Beschriftung links kursiv grau mit Trennstrich.
- Hilfe & Info (#hilfe, #hilfe-farben, #hilfe-begriffe, #hilfe-quellen, dazu Datenprüfung): Bedienung, Farben und Vorzeichen,
  15 Begriffe, Quellen, Stand, Grenzen.

## Richtung und Wirkung in allen Veränderungsgrafiken und -listen (04.12.2026, 11:05)
- Christians Regel: Die Richtung zeigt die Veränderung des genannten Betrags (steigt → rechts, sinkt → links), die Farbe zeigt die Wirkung (orange belastet, blau entlastet). Eine steigende Einnahme steht also rechts und ist blau, eine sinkende Einnahme steht links und ist orange.
- `grafVeraenderung`: Balken gehen von einer Mittellinie aus, Kopfzeile „← sinkt | steigt →“, Reihenfolge nach Wirkung bleibt.
- Tabellen sind nach Wirkung sortiert: Jahresvergleich (alle Produkte), Konten im Steckbrief der freiwilligen Leistungen, Kreisumlage-Zerlegung (Leuna), Jugendhilfe Menge/Preis, Stellenänderungen.
- Checkliste 4.7 ist ergänzt. tests/atlas_konsistenz.js prüft die Richtung jetzt nach dem Vorzeichen der angezeigten Zahl. 202 Seiten sind geprüft; es bleiben nur die 2 bekannten Fehlmeldungen (t-05, a-06-1).

## Baustein „Wer zahlt mit?“ (Gegenfinanzierung, 04.12.2026, Freigabe Christian 11:08)
- Grundlage nur HH 2027: Ertragskonten der Teilergebnispläne (Zeilen 1–8) je Produkt 2025–2030, Aufwand Zeile 17. Die Kontensummen stimmen in allen 147 Produkten mit Zeile 9 überein.
- Geldgeber je Konto (Bund, Land, Gemeinden, übrige Dritte, allgemeine Deckungsmittel) sind eine Einstufung [E] nach der Kontenbezeichnung: analysen/gegenfinanzierung/GELDGEBER_KONTEN.md. T5 prüft sie.
- Der Abschnitt steht auf allen Seiten zu Produkt, Amt, Teilhaushalt und Gesamtplan sowie in den Auswertungen Haushaltslage, Freiwillige Leistungen, Pflicht/freiwillig (je Block und Art), Jugendhilfe (brutto/netto je Produkt) und Personal (Förderung je Projekt- und befristeter Stelle aus Vorbericht S. 65–85 und Anlage 1 S. 95–96, sonst „nicht ausgewiesen“).
- Checkliste 4.8 ist neu, das Prüfskript prüft den Abschnitt. 202 Seiten sind geprüft; es bleiben nur die 2 bekannten Fehlmeldungen.

## Querbudgets nach Muster (04.12.2026, Christian 11:17)
- Der Reiter Querbudgets hat jetzt „Worum es geht“, „Auf einen Blick“ und zwei Grafiken: den Zuschussbedarf je Querbudget 2027 und die Veränderung 2026→2027 mit Mittellinie. Jedes Querbudget hat einen eigenen Kurztext und eine Grafik 2025–2027.
- Die Werte stammen aus den Budgettabellen im Vorbericht S. 37–43. 99-2 und 99-3 stehen dort nicht und sind aus den Sachkonten laut S. 15 gerechnet [R]. 99-5 enthält nur Investitionen.
- Die Prüfungsseite hat jetzt dasselbe Muster. Ein Fehler ist behoben: Auf Seiten mit „Worum es geht“ stand die Einführung doppelt (z. B. beim Gesamtplan).
- In Veränderungsgrafiken erscheinen sehr kleine Werte mit zwei Nachkommastellen statt „−0,0“.

## Reiter „Stellenplan“ im Nachschlagewerk (04.12.2026, Christian 11:30)
- Neuer Reiter `#stellenplan` in „Haushalt 2027“ (nach Ämter): Worum es geht, Auf einen Blick (Kernverwaltung 1.015,599 Stellen, Beamte 128 / Beschäftigte 887,599, Sondervermögen 6, Besetzung 30.06.2026, Anlage Nachwuchs/Projekt/befristet), Grafiken Stellen je Teilhaushalt und Veränderung je Produkt.
- Weitere Details: Stellen je Teilhaushalt und je Amt, Stellenplan Teil A und Teil B, Sondervermögen, Anlage, Stellenübersicht Vorbericht.
- `grafVeraenderung` kann andere Einheiten (`fmt`) und hat die Art „stellen“. Checkliste 4.10, Prüfskript prüft die Seite mit.

## Aussage je Teilauswertung (04.12.2026, Christian 11:33)
- Jede Teilauswertung der sieben Auswertungen hat oben „Auf einen Blick:“ in höchstens zwei Sätzen (63 Aussagen), sechs neue Grafiken: Personalbudget Plan/Ergebnis, Personalaufwand je Amt, Anstieg der Kreisumlage nach Umlagegrundlage, Tilgung und neue Kredite, Zinsaufwand und Zinserträge, VE je Satzung.
- Texte in Konstante `TA` (index.html), angewendet durch `taAnwenden()` aus `musterAnwenden()`. Liste: dashboard/TEILAUSWERTUNGEN.md. Checkliste 1.10, Prüfskript meldet Teilauswertungen ohne Aussage.
- V3 (T10, PR #162) in Schulden & Rücklagen eingebunden: Abschnitte Tilgung, Zinsen, Verpflichtungsermächtigungen und Faktencheck (`t10V3`, `grafSchuldendienst`), Sprungleiste „Schuldendienst“.

## Vergleich Nachbarkreise in der Jugendhilfe (04.12.2026, Christian 13:10)
- Neuer Abschnitt „Vergleich Nachbarkreise“ auf #jugendhilfe nach „Jugendhilfe je Einwohner“, Daten `D.jugend.nachbarkreise` (T3, PR #171), Sprungleiste „Nachbarkreise“.
- Auf einen Blick = Aussage T3; Grafiken: Hilfen je Einwohner 2027 je Kreis und Steigerung zum Vorjahr 2025 bis 2027 je Kreis (Mittellinie, ohne gut/schlecht, Saalekreis hervorgehoben).
- Unter „Weitere Details“: Werte je Kreis mit Belegen, Zeitverlauf je Einwohner, Steigerung zum Vorjahr, Heimerziehung und Fallzahlen, amtliche Statistik 2024, Hinweise zur Abgrenzung.

## Auswertungen neu gliedern, Schritt 1: Gerüst (05.12.2026, Christian 07:40/09:29)
- Entwurf: dashboard/GLIEDERUNG_AUSWERTUNGEN.md (auch /mnt/project-files/t11/).
- Überblick #auswertungen mit den 5 wichtigsten Befunden (Auswahl von T9 bestätigt, Wortlaut Konsolidierungskonzept von T9).
- Kategorieseiten #kat-lage, #kat-geld, #kat-ausgaben, #kat-spielraum, #kat-risiken (Konstante KAT, vKategorie): Kopf und Teilauswertungen mit Ebene 1. Ebene 2 und 3 liegen noch auf den bisherigen Seiten („Mehr dazu“); diese markieren in Stufe 2 ihre Kategorie (KAT_VON).
- Prüfregel 1.11 im Test: höchstens 3 Sätze in Kopf und Teil, 5 Befunde, Sprungleiste.
- Offen für die Kategorie-Schritte: Grafik für 1.4 Rücklagen, 4.1 Pflicht und gestaltbar, 5.1–5.3; Ebene 2/3 auf die Kategorieseiten holen, alte Adressen umleiten.

## Auswertungen neu gliedern, Schritt 2: Kategorie 1 Haushaltslage (05.12.2026)
- 1.1–1.4 mit Ebene 2 „Weitere Details“ auf der Kategorieseite: A1/A2 ausführlich (T9), T10 V1 Abschnitte Finanzmittelbestand, Kreditschulden, Verbindlichkeiten, Rücklagen, Faktencheck, V3 Tilgung/Zinsen/Faktencheck.
- Ebene 3 „Rohdaten und Rohanalysen“: Bilanz und Finanzrechnung (Jahresabschlüsse) sowie per ebeneKuerzen() alle Erläuterungen nach der ersten Tabelle.
- Neue Grafik grafRuecklagen (1.4), t10Widerspruch() als gemeinsamer Baustein; Aussagen „Auf einen Blick“ in Ebene 2 aus TA.lage und TA.schulden.
- Prüfskript erlaubt Aufklapper „Rohdaten und Rohanalysen“. Alte Seiten #lage/#schulden bleiben bis zum Abschluss aller Kategorien.

## Auswertungen neu gliedern, Schritt 3: Kategorie 2 Wer zahlt? (05.12.2026)
- 2.1 Ebene 2: Beträge je Geldgeber und größte Ertragskonten (gfTabelle), Link GELDGEBER_KONTEN.md.
- 2.2 Ebene 2: Zeitleiste, Veränderung 2026/2027, Rechenbeispiel (aus vLeuna per abschnitteAus); Ebene 3: Langfristreihe je Gemeinde, Nachrechnung.
- 2.3 Ebene 2: Auftragskostenpauschale mit Grafik, Kosten und Erstattungen je Aufgabe; Ebene 3: Benennung im Plan und Rechtslage.
- Bausteine abschnitteAus(), aufklappAuf(), ebene3() für die weiteren Kategorien.

## Auswertungen neu gliedern, Schritt 4: Kategorie 3 Große Ausgabenblöcke (05.12.2026)
- 3.1 Jugendhilfe: Ebene 2 Menge oder Preis, Nachbarkreise, je Einwohner, Wer zahlt mit?, Faktencheck; Ebene 3 Hilfearten, Kurven je Hilfeart, Plausibilität, Befunde.
- 3.2 Personal: Ebene 2 Stellenübersicht, Personalbudget, je Amt, Projektstellen, Faktencheck; Ebene 3 Stellenplan im Einzelnen, langfristig, Stellenänderungen.
- 3.3 Investitionen: Ebene 2 A4 ausführlich, Sondervermögen (V2), VE (V3), Faktencheck V2; Ebene 3 Mittel je Jahr, Prüfung der These, Recht, Vorjahresvergleich.
- ebeneKuerzen() verschiebt Tabellen über 30 Zeilen aus Ebene 2 in Ebene 3; das Prüfskript meldet solche Tabellen.

## Auswertungen neu gliedern, Schritt 5: Kategorie 4 Spielräume (05.12.2026)
- 4.1 Pflicht und gestaltbar: neue Grafik grafAufgabenJahre (Blöcke A–C 2025–2030); Ebene 2 Zusammenfassung, Blöcke A–D (lange Tabellen automatisch Ebene 3), Wer zahlt mit?; Ebene 3 Relevanzschwelle.
- 4.2 Freiwillige Leistungen: Ebene 2 Übersicht, Gemeinden, Kosten je Nutzer, Burg Querfurt, Musikschulen (T14), Wer zahlt mit?; Ebene 3 Gruppen 1–6, Leistungen für die Gemeinden mehrjährig, Fundstellen.
- 4.3 Planungsreserven: Ebene 2 A3 mit Grafik, A3/A5 ausführlich; Ebene 3 Plan und Ist langfristig (wandernde Finanzplanung seit Schritt 6 unter 5.4).

## Auswertungen neu gliedern, Schritt 6: Kategorie 5 Risiken und offene Fragen (05.12.2026)
- Kopf: Grafik Faktencheck je Auswertung (bestätigt, teilweise, nicht belegt, widersprüchlich, keine Aussage) aus D.faktencheck (T3, T4) und freiwillig_zusatz (T5).
- 5.1 Widersprüche: Ebene 2 Zusammenfassung T3-Befunde mit Verweisen auf 1.4 und 5.2; Ebene 3 alle Befunde T3.
- 5.2 Faktencheck: Kernaussage aus der Zählung; Ebene 2 nicht belegte und widersprüchliche Aussagen; Ebene 3 alle 47 Aussagen mit Stufe.
- 5.3 Offene Fragen: Ebene 2 Fragen T10 V1 Abschnitt 7, Verweise auf A4 und T14.
- 5.4 Planungsrisiken: Grafik grafPlanWandern; Ebene 2 Annahmen und Tabelle wandernde Finanzplanung.
- Neu: Sprung zu einer Teilauswertung per #kat-…~teil (z. B. #kat-lage~ruecklagen).

## Auswertungen neu gliedern, Schritt 7: alte Seiten umgeleitet (05.12.2026)
- `ALT_SEITEN` in route(): #lage (mit A1–A6, wzm), #schulden, #leuna, #stellen, #jugendhilfe, #aufgaben, #freiwillig führen zur Kategorie und Teilauswertung (replaceState, Sprung über lageAnker).
- Abdeckung geprüft: jeder Abschnitt der alten Seiten steht in einer Kategorie (Ebene 1, 2 oder 3).
- Verweise aus dem Nachschlagewerk zeigen direkt auf #kat-…~teil; Hilfe erklärt Kategorien und die dritte Stufe.
- tests/atlas_konsistenz.js: alte Seiten nicht mehr als Seiten geprüft, stattdessen Umleitung und Sprungziel.

## Abschlussprüfung P, Befunde T11 (05.12.2026)
- B2 Startseite: 5 Befunde (Sprung zur Teilauswertung) und 5 Kategorien statt der 7 alten Fragen.
- B3: Ämter ohne Amtsseite (ohne Amtszuordnung) in den Personaltabellen ohne Link.
- C6: Faktencheck-Kurzfassung nennt auch die 2 Aussagen ohne Äußerung des Vorberichts.
- C8: Zinsen 1.3 nennen Höchststand 2029 (2,34) und 2030 (2,30) mit S. 767, passend zu V3.
- C9: Links auf #stellen und #freiwillig direkt auf #kat-…~teil.

## Jugendhilfe langfristig nach oben (Christian 05.12. 11:53)
- 3.1 Ebene 1: neue Grafik grafJugendLang (Fälle und Aufwand je Fall 2016–2030, vier Hilfebereiche HzE, § 35a, § 41, § 42 als Summe der Hilfearten [R]).
- Kurven je Hilfeart (14) von Ebene 3 nach Ebene 2.
