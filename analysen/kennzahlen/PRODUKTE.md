---
id: T28-P
titel: Vorbild-Kennzahlen für die 147 Produkte des HH 2027 (Stufe 3 Produktrecherche)
stand: 2026-12-21
---

# Vorbild-Kennzahlen für die Produkte des Haushalts 2027

## Kernaussage

1. Für **133 von 147 Produkten** gibt es mindestens eine Vorbild-Kennzahl aus anderen Kommunen, Ländern oder
   gesetzlichen Kennzahlensets, für **105 Produkte** eine mit Quelle (nicht nur eigener Vorschlag). Diese 105 Produkte
   tragen **87 %** des Zuschussbedarfs 2027 [R].
2. Die Vorbilder messen vor allem **Wirkung und Leistung**, nicht Kosten: Von 166 gefundenen Kennzahlen sind 47
   Wirkungs-, 49 Leistungs-, 33 Prozess- und nur 28 Finanzkennzahlen [R]. Der Haushalt 2027 hat dagegen fast nur
   Mengen und Kosten (Wissensbasis W7).
3. Die **Beleglage** ist besser geworden: 27 Vorbilder sind am Original geprüft (22 Produkte, 53 % des
   Zuschussbedarfs), 103 stützen sich auf Suchauszüge (◇), 35 sind eigene Vorschläge [KI], eines war nicht belegt.
   Prüfprotokoll: recherche/pruefung_original.tsv (PC-Browser, 21.12.2026).
4. **Keine Vorbilder mit Quelle** gibt es vor allem für Querschnittsprodukte (Steuerung, Organisation, Recht,
   Kommunikation), kleine Ordnungsaufgaben und einzelne Sozialprodukte (Einmalige Leistungen, AsylbLG Krankheit,
   unbegleitete Minderjährige). Fünf der 39 vertieft untersuchten Produkte gehören dazu: 11111, 11114, 11183, 24321, 31331.

## Wie gelesen wird

- **Vorbild** = eine Kennzahl, die eine andere Kommune, ein Land oder ein gesetzliches Kennzahlenset tatsächlich
  verwendet, mit Quelle. Je Vorbild: Formel, Ebene, Beispiel- oder Zielwert, Beleg (geprüft / ◇ / [KI]).
- **Ebene** (Wissensbasis W1/W6): Wirkung (was sich beim Bürger ändert), Output (Leistung, Menge, Reichweite),
  Prozess (Dauer, Fristen, Qualität), Finanz (Kosten, Zuschuss, Deckung), Input (Ressourcen).
- **Zuordnung**: Nennt die Recherche ein Produkt, gilt das Vorbild dafür; sonst über Stichworte (z. B. „Hilfeplan“ →
  36331 Hilfen zur Erziehung); ohne Treffer für alle Produkte der Produktgruppe („PG-weit“).
- Daten: `vorbilder.csv` (166 Zeilen), `produkte_recherche.csv` (147 Zeilen), erzeugt mit
  `erzeuge_produktrecherche.py` aus den Recherchetabellen in `recherche/` (je Zeile mit URL).

## Übersicht je Produktgruppe

W/O/P/F = Zahl der Vorbilder Wirkung/Output/Prozess/Finanz. „Grund-/Kennzahlen im HH“ = Zahl im Produktteil HH 2027.
Stärkstes Vorbild = geprüft vor ◇, Wirkung vor Output vor Prozess vor Finanz. Die Spalte „geprüft“ zeigt den Stand vor der Prüfung am Original; aktuell gilt `vorbilder.csv` (Spalte pruefung).

| PG | Produkte | Zuschuss 2027 Mio. EUR | Grund-/Kennzahlen im HH | Vorbilder W/O/P/F | davon belegt (geprüft) | Stärkstes Vorbild |
|---|---:|---:|---:|---|---:|---|
| 111 | 19 | 34,9 | 24/0 | 10/2/5/3 | 18 (0) | Erfolgsquote Ausbildungsabschluss (LK Oberhavel, HH 2019/2020) |
| 121 | 1 | 0,1 | 0/0 | 0/0/0/1 | 0 (0) | kein belegtes Vorbild |
| 122 | 10 | 7,0 | 27/0 | 4/2/4/0 | 7 (0) | Anteil kontrollierter Betriebe mit Verstößen (Land Baden-Württemberg, Jahresbericht LM) |
| 126 | 2 | 3,5 | 3/0 | 1/1/0/0 | 3 (0) | Tagesalarmsicherheit; Brandverhütungsschauen fristgerecht durchgeführt (Stadt Halberstadt, Produkt 1260 Brandsch) |
| 127 | 1 | 0,0 | 0/0 | 1/0/0/0 | 1 (0) | Erfüllungsgrad Hilfsfrist (Land Sachsen-Anhalt, Antworten auf Klein) |
| 128 | 1 | 0,9 | 0/0 | 0/0/0/0 | 0 (0) | kein belegtes Vorbild |
| 216 | 11 | 6,4 | 55/44 | 0/2/0/2 | 3 (0) | Schülerzahlentwicklung zum Stichtag (Ist + Prognose je Schule) (LK Regen (BY), Vorbericht HH 2023 (auch ) |
| 217 | 5 | 6,0 | 24/12 | 0/2/0/2 | 3 (0) | Schülerzahlentwicklung zum Stichtag (Ist + Prognose je Schule) (LK Regen (BY), Vorbericht HH 2023 (auch ) |
| 219 | 4 | 2,0 | 24/12 | 0/2/0/2 | 3 (0) | Schülerzahlentwicklung zum Stichtag (Ist + Prognose je Schule) (LK Regen (BY), Vorbericht HH 2023 (auch ) |
| 221 | 4 | 4,3 | 20/16 | 0/2/0/2 | 3 (0) | Schülerzahlentwicklung zum Stichtag (Ist + Prognose je Schule) (LK Regen (BY), Vorbericht HH 2023 (auch ) |
| 231 | 1 | 2,7 | 5/4 | 0/2/0/2 | 3 (0) | Schülerzahlentwicklung zum Stichtag (Ist + Prognose je Schule) (LK Regen (BY), Vorbericht HH 2023 (auch ) |
| 241 | 1 | 14,2 | 2/0 | 1/1/0/2 | 4 (0) | Einhaltung der zumutbaren Beförderungszeit (Satzungswert: LK Anhalt-Bitterfeld (LSA)) |
| 242 | 1 | 0,1 | 0/0 | 0/1/1/0 | 2 (0) | Erst- und Folgeanträge Schüler-BAföG je Jahr, Stellen (LK Lüneburg, HH 2026, Produkt 242-000) |
| 243 | 2 | 7,8 | 1/0 | 0/3/0/0 | 1 (0) | Ausleihen/Online-Abrufe Medien, Nutzerschulen, Fortbildungen für Lehrk (LK Heidenheim, Satzung Medienzentrum (20) |
| 252 | 3 | 3,1 | 3/0 | 1/3/1/1 | 5 (0) | Planbesucherzahl als Grundlage der Ertragsplanung, Plan-Ist-Vergleich (LK Esslingen, PG 2520 „Kommunale Museen“) |
| 263 | 3 | 2,7 | 3/0 | 0/2/2/1 | 5 (0) | Jahreswochenstunden (JWS) je 1.000 Einwohner (Versorgungsdichte) (Land Berlin (Musikschulen, Abgeordnetenh) |
| 271 | 1 | 0,5 | 3/0 | 1/2/1/2 | 6 (2) | Kursteilnehmende je 1.000 Einwohner (Reichweite), nach Kreisen (Statistisches Landesamt Sachsen, Stat. B) |
| 281 | 1 | 1,0 | 0/0 | 0/1/0/2 | 2 (0) | Fördermittel des Kreises im Vergleich zu anderen Landkreisen (je EW) (LK Osnabrück, Kulturbericht „Kulturförde) |
| 311 | 5 | 7,2 | 8/0 | 1/2/3/0 | 5 (0) | Versorgungsstruktur Pflegebedürftiger (Kontext für „ambulant vor stati (Region Hannover, Pflegebericht 2025) |
| 312 | 6 | 16,2 | 4/0 | 5/0/1/2 | 8 (4) | K1 „Veränderung der Summe der Leistungen zum Lebensunterhalt (ohne KdU (Kennzahlen nach § 48a SGB II (SGB2§48aFK) |
| 313 | 7 | 1,1 | 5/0 | 0/2/0/2 | 3 (0) | Besetzte Arbeitsgelegenheiten nach § 5 AsylbLG (Bayerischer Landtag, Schriftliche Anfrag) |
| 314 | 1 | 2,9 | 1/0 | 2/1/0/0 | 4 (0) | Ambulantisierungsquote Wohnen (Eingliederungshilfe) (BAGüS/con_sens Kennzahlenvergleich EGH, ) |
| 331 | 1 | 0,3 | 0/0 | 0/1/0/0 | 0 (0) | kein belegtes Vorbild |
| 341 | 1 | 3,3 | 4/2 | 2/0/1/0 | 4 (1) | Anspruchsübergang als Rechtsgrundlage der Rückgriffskennzahl (UVG § 7) |
| 343 | 1 | 0,7 | 0/0 | 0/1/0/0 | 1 (0) | Fallzahlen Betreuungsbehörde: Sachverhaltsaufklärungen/Sozialberichte, (Deutscher Landkreistag, Betreuungsbehörd) |
| 344 | 1 | 0,0 | 0/0 | 0/0/1/0 | 0 (0) | kein belegtes Vorbild |
| 345 | 1 | 0,5 | 7/0 | 1/0/0/0 | 1 (0) | Inanspruchnahmequote BuT (BKGG: Kinderzuschlag/Wohngeld) je Leistungsa (BT-Drs. 19/5222; Paritätische Forschungs) |
| 346 | 1 | 1,1 | 1/0 | 0/0/2/0 | 2 (0) | Ø Bearbeitungsdauer Wohngeldanträge (Berlin, Schriftl. Anfragen S19-22668/S19) |
| 351 | 2 | 0,9 | 2/0 | 1/0/2/0 | 2 (0) | Anteil erfolgreich abgeschlossener Beratungen (Definition „erfolgreich (Stadt Karlsruhe, Gemeinderatsanfrage) |
| 361 | 1 | 17,8 | 5/0 | 0/2/1/0 | 2 (0) | Betreuungsquote unter 3 Jahre (Hochsauerlandkreis, Haushalt PB 06, Prod) |
| 362 | 2 | 0,8 | 4/2 | 0/1/0/1 | 1 (0) | Erreichte Personen der Jugendarbeit (LK Heidenheim, Teilplan Jugendarbeit und) |
| 363 | 13 | 52,1 | 45/10 | 4/5/3/0 | 12 (2) | Amtsvormundschaften je Vollzeitkraft (§ 55 Abs. 3 SGB VIII; Stadt Stuttgart, G) |
| 367 | 2 | 1,0 | 2/2 | 0/1/0/1 | 2 (0) | Auslastung Schülerwohnheim (Bayerischer Landtag, Schriftliche Anfrag) |
| 414 | 4 | 4,5 | 19/3 | 1/3/2/0 | 5 (2) | Impfquote Schulanfänger (MMR 2. Dosis), Erhebung bei Einschulung (Rechtsgrundlage: IfSG; Werte: Landesamt ) |
| 421 | 1 | 0,1 | 0/0 | 1/1/0/0 | 1 (0) | Organisationsgrad Sport (Kreis Segeberg (Vorschlag Mitgliederkenn) |
| 424 | 6 | 1,9 | 12/6 | 1/2/0/1 | 3 (0) | Versorgungsgrad Hallenflächen (LH Stuttgart, Verwaltungsvorlage) |
| 511 | 2 | 0,5 | 1/0 | 0/0/1/0 | 0 (0) | kein belegtes Vorbild |
| 521 | 1 | -1,1 | 0/0 | 0/0/1/1 | 1 (0) | durchschnittliche Verfahrensdauer Baugenehmigung (Stadt Braunschweig, Bericht Bearbeitungs) |
| 522 | 1 | 0,0 | 0/0 | 0/1/0/0 | 0 (0) | kein belegtes Vorbild |
| 523 | 1 | 0,3 | 3/1 | 0/1/0/0 | 0 (0) | kein belegtes Vorbild |
| 536 | 1 | 0,4 | 0/0 | 2/0/0/0 | 2 (0) | Versorgungsgrad Haushalte nach Bandbreite (LK Kaiserslautern (Presse); LK Holzminde) |
| 537 | 2 | 0,1 | 8/0 | 2/0/0/1 | 2 (0) | feste kommunale Abfälle je Einwohner (LAU Sachsen-Anhalt, Abfallbilanz 2023) |
| 542 | 1 | 7,6 | 2/1 | 2/1/0/0 | 3 (0) | Anteil Netz über Warn- bzw. Schwellenwert (ZEB) (Land BW, LT-Drs. 17/8121) |
| 547 | 1 | 14,8 | 1/0 | 1/1/0/2 | 3 (0) | Einhaltung Qualitätsstandards Nahverkehrsplan (Erschließung: Haltestel (LK Jerichower Land, Gesamtbericht ÖPNV 2) |
| 552 | 1 | 1,1 | 11/0 | 0/1/0/0 | 0 (0) | kein belegtes Vorbild |
| 554 | 1 | 1,0 | 12/0 | 1/1/0/0 | 2 (0) | Flächenerwerb für Naturschutz (LK Lüneburg, Kreistagsantrag 2017 / HH 2) |
| 555 | 1 | 0,1 | 5/0 | 0/1/0/0 | 0 (0) | kein belegtes Vorbild |
| 561 | 2 | 1,7 | 18/0 | 0/1/1/0 | 1 (0) | Erfüllungsquote Überwachungsprogramm (§ 52a BImSchG) (Kreis Viersen, Überwachungsplan/-program) |
| 571 | 1 | 0,5 | 0/0 | 0/1/0/0 | 1 (0) | Unternehmensbetreuungen/Ansiedlungen, gesicherte/geschaffene Arbeitspl (Stadt Warendorf, Agenda Wirtschaftsförde) |
| 573 | 1 | 0,1 | 0/0 | 0/0/0/1 | 0 (0) | kein belegtes Vorbild |
| 575 | 1 | 0,6 | 0/0 | 1/0/0/0 | 1 (0) | Übernachtungen; Aufenthaltsdauer; Tourismusintensität (LK Harburg, Faktenblatt Tourismus) |
| 611 | 1 | -200,8 | 1/0 | 0/0/0/1 | 1 (0) | Steuerquote / Zuwendungsquote; Kreisumlage je Einwohner (NKF-Kennzahlenset NRW, z. B. Stadt Bornh) |
| 612 | 1 | -1,0 | 0/0 | 0/0/0/1 | 1 (0) | Zinslastquote; Aufwandsdeckungsgrad (NKF-Kennzahlenset; Stadt Bad Soden HH 20) |

## Muster, die sich für den Saalekreis eignen

- **Gesetzliche Kennzahlensets nutzen, wo es sie gibt.** SGB II: Kennzahlen nach § 48a SGB II (K1 Leistungen zum
  Lebensunterhalt, K2 Integrationsquote, K3 Langzeitbezieher, Ergänzungsgröße Unterkunftskosten), monatlich je
  Jobcenter veröffentlicht (geprüft, recherche/vorbilder_C.md). Rettungsdienst: Hilfsfrist 12 Minuten in 95 % der Fälle
  (◇, Wortlaut RettDG LSA offen). Amtsvormundschaft: höchstens 50 Mündel je Vollzeitkraft (§ 55 Abs. 3 SGB VIII, geprüft).
- **Ziel mit Zielpfad statt konstanter Fortschreibung.** Beispiel Personal: Wiederbesetzungsdauer Ist 75 Arbeitstage,
  Plan 60 bis 65 (LK Oberhavel ◇). Im HH 2027 sind 411 von 490 Planwerten 2027 bis 2030 gleich (Inventar).
- **Ziel-Ist offen berichten.** Jugendhilfe LK Peine: fristgerechte Hilfeplanfortschreibung Ziel 90 %, Ist 44 % ◇.
- **Freiwillige Leistungen über Reichweite und Nutzung steuern.** Museen: Planbesucherzahl als Grundlage der
  Ertragsplanung mit Plan-Ist-Bericht (LK Esslingen ◇); Musikschule: Jahreswochenstunden je 1.000 Einwohner (Berlin,
  Richtwert 12 ◇) und Warteliste; VHS: Mindest-Unterrichtsstunden (LK Uelzen ◇), Ausfallquote (Kleve ◇).
  Vertiefung Musikschule: VORAB_MUSIKSCHULE.md.
- **Zustand statt Ausgaben bei Infrastruktur.** Kreisstraßen: Anteil des Netzes über Warnwert 3,5 nach ZTV ZEB-StB ◇;
  Gebäude: Wärmeverbrauch je m² mit Zeitreihe (Schwarzwald-Baar-Kreis ◇).

## Lücken und nächste Schritte

- **Prüfen am Original** (PC-Browser): Vorbilder der 34 vertieften Produkte mit ◇, zuerst HzE, Kita, KdU, ÖPNV,
  Schülerbeförderung, IT, Kreisstraßen, Burg Querfurt und die freiwilligen Leistungen.
- **gpaNRW-Kennzahlensets Kreise** (Hilfe zur Erziehung, Schulen, Verkehrsflächen, IT): über PC-Browser lesen.
- **Statistisches Landesamt LSA** (Kreistabellen Sozialhilfe, Jugendhilfe): wäre die beste Vergleichsbasis für den
  Saalekreis; Host aus der Cloud gesperrt.
- Danach Stufe 4: Bewertung der 490 Grund- und Kennzahlen des HH 2027 nach Raster W6 und Vorschläge je Produkt [KI].
