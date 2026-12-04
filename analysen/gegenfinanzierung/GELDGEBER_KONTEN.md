---
name: GELDGEBER_KONTEN
description: Zuordnung der Ertragskonten HH 2027 zu Geldgebern für den Baustein „Wer zahlt mit?“ (Einstufung T11, Prüfung T5)
---

# Wer zahlt mit? Zuordnung der Ertragskonten zu den Geldgebern

Stand 04.12.2026, T11. Grundlage ist allein der Haushaltsplan 2027: alle Sachkonten der ordentlichen Erträge (Zeilen 1 bis 8) in den Teilergebnisplänen, 2025 bis 2030. Die Kontensummen stimmen in allen 147 Produkten und allen Jahren mit Zeile 9 überein (geprüft beim Bau).

Die Zuordnung folgt der Kontenbezeichnung im Plan (Kontenrahmen Sachsen-Anhalt). Sie ist eine **Einstufung [E]**, keine Angabe des Landkreises. Die Regel steht in `dashboard/index.html`, Funktion `geldgeber()`; diese Liste ist daraus erzeugt.

## Regeln

| Geldgeber | Konten | Begründung |
|---|---|---|
| allgemeine Deckungsmittel | alle Ertragskonten des Produkts 61111; 461500, 461700, 469300 (Produkt 61211) | Kreisumlage, Schlüsselzuweisungen, Bedarfszuweisungen und Auftragskostenpauschale nach dem FAG, Leistungen des Landes SGB II, Zins- und Finanzerträge: an keine Aufgabe gebunden. Sie zählen nicht als Mitfinanzierung. |
| ohne Geldgeber (nicht zahlungswirksam) | 453100, 453400, 458xxx, 459101, 459102 | Auflösung von Sonderposten (frühere Investitionszuschüsse gegen die Abschreibung), Auflösung von Rückstellungen, zweifelhafte Forderungen, Niederschlagungen, Wertberichtigungen: Buchungen ohne Zahlung 2027. Sie zählen nicht zur Deckungsquote, mindern aber den Eigenanteil. |
| Bund | 4140xx, 4480xx, 4190xx–4193xx | „Zuweisungen/Kostenerstattung vom Bund“. SGB II: 419100 Bundesbeteiligung an den Kosten der Unterkunft (S. 73), 419200 Bürgergeld und 419300 Eingliederung trägt bei der Optionskommune der Bund (§ 6b Abs. 2 SGB II). Bildung und Teilhabe (Bund) in 448003. |
| Land | 405xxx, 411xxx, 413xxx, 4141xx, 4481xx (außerhalb 61111) | „Zuweisungen/Kostenerstattung vom Land“. |
| Gemeinden | 418xxx, 4142xx, 4482xx außer 448206 | „Zuweisungen/Erstattung von Gemeinden“. 448206 „Erstattung vom Sozialamt“ (36331, S. 646) ist wohl die Erstattung eines anderen Trägers und zählt zu den übrigen Dritten. |
| übrige Dritte | alle anderen | Gebühren (auch 453300 Gebührenausgleich), Entgelte, Kostenbeiträge Privater, Sozialleistungsträger, sonstige öffentliche Stellen, sonstige Erträge. |

## Durchgeleitete Landesmittel

Ein Teil der Landesmittel geht weiter an andere und finanziert keine eigene Aufgabe des Kreises mit. Diese Mittel bleiben beim Land, die Kernaussage nennt sie aber gesondert, wenn sie mindestens 2 % des Aufwands ausmachen (Einstufung [E], Hinweis T5):

| Konto | Weitergeleitet 2027 | an | Beleg |
|---|---:|---|---|
| 414107 (36111) | 39.252.000 (531207 an Gemeinden) von 43,1 Mio. EUR Kita-Zuweisung | Gemeinden (531207) | S. 629–630 |
| 448104 | ganzer Betrag (Geschwisterregelung) | Gemeinden (545204) | S. 630 |
| 414114 | ganzer Betrag (ÖPNV) | HAVAG | S. 618 |

414104 Kita-Investitionen (1,0 Mio. EUR, S. 629) ist nicht als durchgeleitet gekennzeichnet, weil der Plan den Empfänger nicht nennt.

## Prüfung

T5 hat die Liste am 04.12.2026 geprüft. Die Korrekturen zu Zinsen, Sonderposten, Bewertungsbuchungen und Durchleitung sind eingearbeitet; die SGB-II-Zuordnung ist bestätigt. P hat die Summen unabhängig nachgerechnet.

## Summen Plan 2027

| Geldgeber | Plan 2027 in EUR |
|---|---:|
| Bund | 113.919.300 |
| Land | 113.329.500 |
| Gemeinden | 2.106.100 |
| übrige Dritte | 38.977.200 |
| ohne Geldgeber (nicht zahlungswirksam) | 9.764.300 |
| allgemeine Deckungsmittel | 202.165.400 |

## Alle Ertragskonten

| Konto | Bezeichnung im Plan | Zeile | Geldgeber [E] | Unterart | Produkte | Plan 2027 in EUR |
|---|---|---:|---|---|---:|---:|
| 405200 | Leistungen des Landes - Umsetzung SGB II | 1 | allgemeine Deckungsmittel |  | 1 | 3.919.200 |
| 405300 | Sonderbedarfs- Bundesergänzungszuweisungen und Landesmittel | 1 | allgemeine Deckungsmittel |  | 1 | 464.500 |
| 411101 | Schlüsselzuweisungen § 12 (1), (3) FAG | 2 | allgemeine Deckungsmittel |  | 1 | 21.038.700 |
| 411104 | BEZ Hilfe zur Erziehung § 9 FAG | 2 | allgemeine Deckungsmittel |  | 1 | 10.459.600 |
| 411105 | BEZ Schülerbeförderung § 10 FAG | 2 | allgemeine Deckungsmittel |  | 1 | 2.116.600 |
| 411106 | BEZ Kreisstraßen § 11 FAG | 2 | allgemeine Deckungsmittel |  | 1 | 2.626.300 |
| 411107 | Einmalzahlung Schlüsselzuweisung | 2 | allgemeine Deckungsmittel |  | 1 | 0 |
| 413101 | Auftragskostenpauschale § 4 FAG | 2 | allgemeine Deckungsmittel |  | 1 | 34.006.300 |
| 414000 | Zuweisungen für laufende Zwecke vom Bund | 2 | Bund |  | 3 | 20.900 |
| 414003 | Zuweisungen für laufende Zwecke vom Bund | 2 | Bund |  | 2 | 140.000 |
| 414100 | Zuweisungen für laufende Zwecke vom Land | 2 | Land |  | 17 | 1.442.000 |
| 414101 | Zuweisungen vom Land - Personal | 2 | Land |  | 2 | 0 |
| 414104 | Zuweisungen vom Land - Investive Maßnahmen Kita | 2 | Land |  | 1 | 1.000.000 |
| 414105 | Zuweisungen vom Land - Personal | 2 | Land |  | 7 | 1.126.100 |
| 414107 | Zuweisungen für laufende Zwecke vom Land | 2 | Land |  | 18 | 55.134.300 |
| 414110 | Zuweisungen vom Land - Investitionen im ÖPNV | 2 | Land |  | 1 | 500.000 |
| 414114 | Zuweisungen vom Land - Investitionen im ÖPNV | 2 | Land |  | 1 | 2.778.100 |
| 414115 | Zuweisungen vom Land § 13a KiföG | 2 | Land |  | 1 | 0 |
| 414116 | Zuweisungen vom Land § 22 KiföG | 2 | Land |  | 1 | 1.500 |
| 414118 | Zuweisungen vom Land - IT | 2 | Land |  | 1 | 0 |
| 414200 | Zuweisungen für laufende Zwecke von Gemeinden und Gemeindeverbände | 2 | Gemeinden |  | 1 | 300 |
| 414225 | Zuweisungen für laufende Zwecke von Gemeinden und Gemeindeverbände | 2 | Gemeinden |  | 3 | 6.000 |
| 414403 | Zuweisungen für laufende Zwecke vom sonstigen öffentlichen Bereich | 2 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 83.200 |
| 414500 | Zuschüsse für laufende Zwecke von verbundenen Unternehmen, Beteiligungen und Sondervermögen | 2 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 0 |
| 414600 | Zuschüsse für laufende Zwecke von sonstigen öffentlichen Sonderrechnungen | 2 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 3 | 21.000 |
| 414601 | Zuschüsse für laufende Zwecke von sonstigen öffentlichen Sonderrechnungen | 2 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 3 | 0 |
| 414700 | Zuschüsse für laufende Zwecke - private Unternehmen | 2 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 3 | 900 |
| 414701 | Zuschüsse für laufende Zwecke - private Unternehmen | 2 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 4 | 0 |
| 414800 | Zuschüsse für laufende Zwecke - übrige Bereiche | 2 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 7 | 6.800 |
| 414803 | Zuschüsse für laufende Zwecke - übrige Bereiche | 2 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 6 | 52.400 |
| 418200 | Kreisumlage | 2 | allgemeine Deckungsmittel |  | 1 | 123.654.700 |
| 419100 | Leistungen für Unterkunft u. Heizung § 22 SGB II | 2 | Bund |  | 1 | 19.562.200 |
| 419200 | Bürgergeld | 2 | Bund |  | 1 | 68.400.000 |
| 419202 | Arbeitslosengeld II für Passiv- Aktiv-Tausch | 2 | Bund |  | 1 | 0 |
| 419300 | Eingliederung von Arbeitssuchenden § 16 SGB II | 2 | Bund |  | 1 | 10.146.000 |
| 421100 | Ersatz von sozialen Leistungen außerhalb von Einrichtungen: Kostenbeiträge und Aufwendungsersatz Ko | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 10 | 411.000 |
| 421106 | Kostenbeiträge und Aufwendungsersatz Kostenersatz - Grundsicherung bei Erwerbsminderung | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 65.000 |
| 421108 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Kostenbeiträge & Aufwendungsersatz Kostenersatz (EM-BW) | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 50.000 |
| 421299 | Übergeleitete Unterhaltsansprüche gegen bürgerlich-rechtliche Unterhaltsverpflichtete (§7 UVG) | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 2.300.000 |
| 421300 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Leistungen von Sozialleistungsträgern | 3 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 9 | 266.500 |
| 421301 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Leistungen von Sozialleistungsträgern bei EM | 3 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 1 | 150.000 |
| 421302 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Leistungen von Sozialleistungsträgern | 3 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 2 | 51.000 |
| 421303 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Leistungen von Sozialleistungsträgern (EM-BW) | 3 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 1 | 40.000 |
| 421400 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Sonstige Ersatzleistungen | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 2 | 4.000 |
| 421500 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Rückzahlung gewährter Hilfen (Tilgung und Zinsen von Dar | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 3 | 57.000 |
| 421502 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Rückzahlung Darlehen (Tilgung und Zinsen) EM | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 25.000 |
| 421503 | Ersatz soz. Leist. außerhalb v. Einrichtg.: Rückzahlung Darlehen (Tilgung und Zinsen) EM-BM | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 3.000 |
| 422100 | Ersatz von sozialen Leitungen in Einrichtungen: Kostenbeiträge und Aufwendungsersatz Kostenersatz | 3 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 8 | 356.500 |
| 422300 | Ersatz soz. Leist. in Einrichtg.: Leistungen von Sozialleistungsträgern | 3 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 7 | 606.500 |
| 422302 | Ersatz soz. Leist. in Einrichtg.: Leistungen von Sozialleistungsträgern | 3 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 1 | 2.000 |
| 431100 | Verwaltungsgebühren | 4 | übrige Dritte | Gebühren | 27 | 3.979.700 |
| 431101 | Genehmigungsgebühren, Gebühren für Bauüberwachung | 4 | übrige Dritte | Gebühren | 3 | 2.504.000 |
| 431102 | Gebühren für baurechtliche Stellungnahmen gem. BImSchG | 4 | übrige Dritte | Gebühren | 1 | 250.000 |
| 431103 | Verwaltungsgebühren - Überwachung von Tankstellen | 4 | übrige Dritte | Gebühren | 1 | 0 |
| 431104 | Verwaltungsgebühren - Prüfgebühren | 4 | übrige Dritte | Gebühren | 1 | 1.100.000 |
| 431105 | Gebühren für die Überwachung von Gewässern | 4 | übrige Dritte | Gebühren | 1 | 110.000 |
| 431106 | Kosten für Ersatzvornahmen | 4 | übrige Dritte | Gebühren | 3 | 153.500 |
| 431107 | Verwaltungsgebühren Schornsteinfeger | 4 | übrige Dritte | Gebühren | 1 | 0 |
| 431108 | Verwaltungsgebühren (Kostenfestsetzungsbescheide) | 4 | übrige Dritte | Gebühren | 2 | 16.200 |
| 431109 | Verwaltungsgebühren - Personal | 4 | übrige Dritte | Gebühren | 1 | 0 |
| 432100 | Benutzungsgebühren und ähnliche Entgelte | 4 | übrige Dritte | Gebühren | 3 | 15.338.200 |
| 432101 | Benutzungsgebühren u.ä. Entgelte - Großbehälter u.ä. | 4 | übrige Dritte | Gebühren | 1 | 795.900 |
| 432107 | Benutzungsgebühren und ähnliche Entgelte | 4 | übrige Dritte | Gebühren | 1 | 2.000 |
| 432108 | Benutzungsgebühren und ähnliche Entgelte | 4 | übrige Dritte | Gebühren | 1 | 4.600 |
| 441100 | Erträge aus Mieten u. Pachten | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 29 | 352.300 |
| 441101 | Erträge aus Mieten u. Pachten -Parkplätze | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 76.000 |
| 441102 | Erträge aus Mieten u. Pachten | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 7 | 34.000 |
| 441103 | stpfl. Erträge aus Mieten (7% UST) | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 2.000 |
| 442100 | Erträge aus dem Verkauf von Vorräten | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 7 | 78.800 |
| 442101 | Erträge aus dem Verkauf von Vorräten - Papiervermarktung | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 2 | 1.056.200 |
| 442102 | Erträge aus Schrottvermarktung | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 3 | 31.000 |
| 442200 | Erträge aus dem Verkauf von geringwertigen Vermögensgegenständen | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 0 |
| 446100 | Sonstige privatrechtliche Leistungsentgelte | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 33 | 2.312.200 |
| 446101 | Ersatzleistungen für Schadensfälle/ Regressansprüche | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 10 | 9.800 |
| 446102 | Sonstige privatrechtliche Leistungsentgelte | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 8 | 1.100.100 |
| 446103 | Sonstige privatrechtliche Leistungsentgelte - Mitbenutzungsentgelte PPK | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 2 | 1.413.400 |
| 446104 | Sonstige privatrechtliche Leistungsentgelte - Eintritt Veranstaltungen | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 4 | 36.200 |
| 446105 | BAU - Ersatzleistungen für Schadensfälle | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 4 | 5.000 |
| 446107 | Sonstige privatrechtliche Leistungsentgelte - Ablieferung nach NVO LSA und vergleichbares | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 0 |
| 446108 | Sonstige privatrechtliche Leistungsentgelte - Nebenentgelte Duale Systeme | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 305.000 |
| 446109 | Erstattungen von Versorgungs - und Versicherungsunternehmen | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 28 | 21.000 |
| 446110 | Sonstige privatrechtliche Leistungsentgelte | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 6 | 681.700 |
| 446111 | Sonstige privatrechtliche Leistungsentgelte - Eintritt Veranstaltungen | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 0 |
| 446112 | Sonstige privatrechtliche Leistungsentgelte | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 11.100 |
| 446114 | Sonstige privatrechtliche Leistungsentgelte - Entgelte für Brühhilfen | 5 | übrige Dritte | Entgelte, Mieten, Verkaufserlöse | 1 | 18.000 |
| 448000 | Kostenerstattung vom Bund | 5 | Bund |  | 13 | 12.730.800 |
| 448003 | Kostenerstattung vom Bund - Bildung und Teilhabe | 5 | Bund |  | 2 | 2.585.400 |
| 448005 | Kostenerstattung vom Bund | 5 | Bund |  | 1 | 334.000 |
| 448100 | Kostenerstattung vom Land | 5 | Land |  | 26 | 42.723.400 |
| 448101 | Kostenerstattung vom Land (für Schöffen/Zeugen) | 5 | Land |  | 1 | 0 |
| 448103 | Kostenerstattung 2. FRG § 5 (2) FAG | 5 | Land |  | 1 | 1.900 |
| 448104 | Erstattung vom Land - Einnahmeausfall Geschwisterregelgung §13 KiFöG | 5 | Land |  | 1 | 5.600.000 |
| 448105 | Kostenerstattung vom Land - Krankenkosten über 10.000 Euro | 5 | Land |  | 2 | 100.000 |
| 448106 | Kostenerstattung vom Land | 5 | Land |  | 5 | 2.694.300 |
| 448107 | Kostenerstattung vom Land - Verwaltungskostenpauschale | 5 | Land |  | 1 | 15.000 |
| 448109 | Kostenerstattung vom Land - IT | 5 | Land |  | 1 | 15.000 |
| 448111 | Kostenerstattung vom Land - Personal | 5 | Land |  | 1 | 0 |
| 448112 | Kostenerstattung vom Land - Personal | 5 | Land |  | 3 | 197.900 |
| 448113 | Kostenerstattung vom Land - Qualifizierung | 5 | Land |  | 4 | 0 |
| 448200 | Erstattung von Gemeinden/Gemeindeverbänden | 5 | Gemeinden |  | 19 | 1.579.200 |
| 448201 | Erträge aus Kostenerstattung v. Gemeinden - Personal | 5 | Gemeinden |  | 3 | 0 |
| 448202 | Erträge aus Kostenerstattung v. Gemeinden - FTZ | 5 | Gemeinden |  | 1 | 100.000 |
| 448203 | Erstattung von Gemeinden - Gastkinder § 12c KiFöG | 5 | Gemeinden |  | 1 | 150.000 |
| 448204 | Erstattung von Gemeinden/Gemeindeverbänden | 5 | Gemeinden |  | 6 | 270.600 |
| 448206 | Erstattung vom Sozialamt | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 50.000 |
| 448300 | Kostenerstattung von Zweckverbänden | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 65.000 |
| 448400 | Kostenerstattung von gesetzlichen Sozialversicherungen | 5 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 3 | 0 |
| 448401 | Kostenerstattung von gesetzlichen Sozialversicherungen (Krankenkassen) | 5 | übrige Dritte | Sozialleistungsträger und Sozialversicherung | 22 | 0 |
| 448500 | Kostenerstattung von verbundenen Unternehmen, Sondervermögen und Beteiligungen | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 10 | 458.700 |
| 448501 | Kostenerstattung von verbundenen Unternehmen (Eigenbetrieb für Arbeit) | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 471.200 |
| 448502 | Kostenerstattung von verbundenen Unternehmen, Sondervermögen und Beteiligungen | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 0 |
| 448504 | Kostenerstattungen von verbundenen Unternehmen - Jahreskorrektur Biomüll | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 0 |
| 448600 | Kostenerstattungen von sonstigen öffentlichen Sonderrechnungen | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 2 | 35.000 |
| 448601 | Kostenerstattungen von sonst. öffentl. Sonderrechnungen - Personal | 5 | übrige Dritte | sonstige öffentliche Stellen, eigene Unternehmen | 1 | 0 |
| 448700 | Kostenerstattung von privaten Unternehmen | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 11 | 20.400 |
| 448701 | Erstattungen aus Vorjahren von Versorgungs- und Versicherungsunternehmen (alt) | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 0 |
| 448703 | Kostenerstattung von privaten Unternehmen - Personal | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 0 |
| 448704 | Kostenerstattung von priv. Unternehmen - IT Miete & Wartung | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 0 |
| 448800 | Kostenerstattung von übrigen Bereichen | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 26 | 64.100 |
| 448801 | Kostenerstattung von übrigen Bereichen - (§31 KJHG) | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 0 |
| 448802 | Kostenerstattung von übrigen Bereichen - RZ der Eltern | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 1.500 |
| 448803 | Kostenerstattung von übrigen Bereichen | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 3 | 25.500 |
| 448804 | Kostenerstattung von übrigen Bereichen-Personal | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 2 | 0 |
| 448807 | Kostenerstattung von übrigen Bereichen-Qualifizierung | 5 | übrige Dritte | Kostenbeiträge, Unterhalt, Erstattungen Privater | 1 | 500 |
| 452100 | Erstattungen von Steuern | 6 | übrige Dritte | sonstige Erträge | 1 | 0 |
| 453100 | Auflösung von Sonderposten | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 58 | 8.199.300 |
| 453103 | Auflösung der Investpauschale/-hilfe | 6 | allgemeine Deckungsmittel |  | 1 | 2.505.000 |
| 453300 | Erträge aus der Auflösung von Sonderposten für den Gebührenausgleich | 6 | übrige Dritte | Auflösung von Sonderposten | 2 | 1.172.600 |
| 453400 | Erträge aus der Auflösung von sonstigen Sonderposten | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 10 | 435.400 |
| 456100 | Bußgelder | 6 | übrige Dritte | sonstige Erträge | 7 | 55.500 |
| 456101 | Zwangsgelder | 6 | übrige Dritte | sonstige Erträge | 9 | 26.600 |
| 456102 | Verwarngelder | 6 | übrige Dritte | sonstige Erträge | 1 | 800 |
| 456200 | öfftl./rechtl. Mahngebühren | 6 | übrige Dritte | sonstige Erträge | 1 | 40.000 |
| 456201 | privatrechtl. Mahngebühren | 6 | übrige Dritte | sonstige Erträge | 1 | 900 |
| 456202 | Vollstreckungskosten | 6 | übrige Dritte | sonstige Erträge | 1 | 45.000 |
| 456203 | Säumniszuschläge | 6 | übrige Dritte | sonstige Erträge | 1 | 45.000 |
| 456204 | Verzugszinsen | 6 | übrige Dritte | sonstige Erträge | 1 | 300 |
| 456205 | Rücklastgebühren | 6 | übrige Dritte | sonstige Erträge | 1 | 1.600 |
| 456207 | Vollstreckungskosten Allgemein | 6 | übrige Dritte | sonstige Erträge | 1 | 12.300 |
| 456208 | Gebühr Vollstreckungsankündigung | 6 | übrige Dritte | sonstige Erträge | 1 | 30.000 |
| 456209 | Gebühr für die Festsetzung eines Zahlungsplans | 6 | übrige Dritte | sonstige Erträge | 1 | 2.000 |
| 458100 | Erträge aus Zuschreibungen | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 3 | 0 |
| 458200 | Erträge aus der Auflösung oder Herabsetzung von Rückstellungen - Bau | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 37 | 0 |
| 458201 | Erträge aus der Auflösung oder Herabsetzung von Rückstellungen - Personal | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 2 | 0 |
| 458202 | Erträge aus der Auflösung oder Herabsetzung von Rückstellungen | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 1 | 106.000 |
| 458300 | Erträge aus der Auflösung zweifelhafter Forderungen | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 42 | 431.300 |
| 458310 | Wertminderung aus Sonderposten | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 4 | 0 |
| 459100 | Andere sonst. ordentl. Erträge | 6 | übrige Dritte | sonstige Erträge | 5 | 3.000 |
| 459101 | Erträge aus Auflösung Niederschlagung | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 24 | 577.400 |
| 459102 | Erträge aus der Auflösung von Wertberichtigungen aus öffentlich- rechtlichen Forderungen | 6 | ohne Geldgeber (nicht zahlungswirksam) |  | 9 | 14.900 |
| 461500 | Zinserträge von verbundenen Unternehmen, Beteiligungen und Sondervermögen | 7 | allgemeine Deckungsmittel |  | 1 | 39.000 |
| 461700 | Zinserträge von Kreditinstituten | 7 | allgemeine Deckungsmittel |  | 1 | 1.300.000 |
| 465100 | Erträge von Gewinnanteile aus verbundenen Unternehmen und Beteiligungen | 7 | übrige Dritte | sonstige Erträge | 1 | 0 |
| 469300 | Sonstige Finanzerträge - Verzinsung des Anlagekapitals | 7 | allgemeine Deckungsmittel |  | 1 | 35.500 |
