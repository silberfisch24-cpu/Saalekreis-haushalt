# Konnexität: Bezahlen Bund und Land die Aufgaben, die sie dem Kreis zuweisen?

> **Thread T12** · Zahlen erzeugt mit `python3 -I analysen/konnexitaet/konnexitaet.py` aus `db/haushalt.sqlite`; alle Tabellen in
> [TABELLEN.md](TABELLEN.md). Grundlage ist allein der HH 2027 (BV 062/2026, Planstand Vorlage): Teilergebnispläne je Produkt und
> Sachkonto, Ergebnis 2025, Ansatz 2026, Plan 2027, Finanzplanung 2028–2030. „S.“ = PDF-Seite in `HH2027_T1`.
> Rechtsgrundlagen nach `docs/06_RECHTSGRUNDLAGEN.md` (Kennungen R-Qxx) und [RECHT.md](RECHT.md).
>
> **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung · **[E]** = Einstufung (begründete Annahme) ·
> **[M]** = Modellrechnung · **[KI]** = Einschätzung der KI, keine Feststellung.

## Kernaussage

Die Aufgaben, die Bund und Land dem Kreis zugewiesen haben, kosten 2027 rund **330 Mio. EUR**, wenn man die Gemeinkosten der
Verwaltung anteilig hinzurechnet [R][M]. Davon zahlen der Bund 36,4 Mio. EUR, das Land 102,9 Mio. EUR (zweckgebundene Mittel,
Ergänzungszuweisungen und Auftragskostenpauschale) und Gemeinden und Dritte 22,4 Mio. EUR; **168,1 Mio. EUR trägt der Kreis selbst**,
davon 28,7 Mio. EUR versteckte Gemeinkosten für Personalverwaltung, IT, Gebäude und Leitung [R][M]. Die Lücke liegt fast ganz bei
Pflichtaufgaben im eigenen Wirkungskreis, vor allem Jugendhilfe (46,5 Mio. EUR), Schulträgerschaft (35,3 Mio. EUR), Kita (18,6 Mio. EUR),
ÖPNV (14,9 Mio. EUR) und Schülerbeförderung (12,2 Mio. EUR). Bei den übertragenen Aufgaben deckt die Auftragskostenpauschale von
34,0 Mio. EUR (S. 765) die Kosten in den Produkten (24,1 Mio. EUR), aber nicht mehr die Gemeinkosten: Es fehlen 2027 je nach Ansatz
0,9 bis 4,9 Mio. EUR, bis 2030 4,0 bis 7,8 Mio. EUR [M].

## 1 Worum es geht

**Konnexität** heißt: Wer eine Aufgabe zuweist, muss für ihre Kosten sorgen. In Sachsen-Anhalt steht das in der Landesverfassung:
Wenn das Land den Kommunen durch Gesetz Pflichtaufgaben zuweist oder staatliche Aufgaben überträgt, ist „gleichzeitig die Deckung der
Kosten zu regeln“; führt die Aufgabe zu einer Mehrbelastung, „ist ein angemessener Ausgleich zu schaffen“ (Art. 87 Abs. 3 Verf LSA,
Wortlaut in [RECHT.md](RECHT.md)). Der Bund darf Gemeinden und Kreisen durch Bundesgesetz keine Aufgaben übertragen (Art. 84 Abs. 1
Satz 7, Art. 85 Abs. 1 Satz 2 GG). Ansprechpartner des Kreises für einen Ausgleich ist deshalb in der Regel das Land, auch bei Leistungen aus
Bundesgesetzen; der Bund zahlt nur, wo ein Bundesgesetz Geldleistungen ganz oder teilweise übernimmt (Art. 104a Abs. 3 GG) [E].
Das Verbot gilt erst für Bundesgesetze seit 2006, ältere Zuweisungen gelten fort (Art. 125a GG). Sicher ist der Anspruch gegen das Land
nur, wo ein Landesgesetz die Aufgabe zuweist oder neu fasst; das ist hier nicht je Gesetz geprüft.

Das Land gleicht auf drei Wegen aus (§ 3 FAG, R-Q02): mit der **Auftragskostenpauschale** für alle übertragenen Aufgaben zusammen
(§ 4 FAG), mit **besonderen Ergänzungszuweisungen** für Jugendhilfe, Schülerbeförderung und Kreisstraßen (§§ 9–11 FAG) und mit
**Schlüsselzuweisungen** für den eigenen Wirkungskreis allgemein (§ 12 FAG). Dazu kommen zweckgebundene Erstattungen in einzelnen
Fachgesetzen (z. B. Asyl, Unterhaltsvorschuss, Kita).

**Abgrenzung [E]:** 20 Aufgaben mit 110 Produkten, alle Pflichtaufgaben nach der Einstufung T5. Nicht einbezogen sind freiwillige
Aufgaben, die gebühren- und entgeltfinanzierte Abfallwirtschaft und der Rettungsdienst, der Bürgerservice sowie die Querschnittsdienste,
deren Kosten als Gemeinkosten verteilt werden (Liste: TABELLEN.md, Abschnitt 6). Geld, das der Kreis nur weiterreicht
(139,3 Mio. EUR, z. B. Grundsicherungsgeld an das Jobcenter, Kita-Zuweisung an die Gemeinden, ÖPNV-Investitionsmittel), ist herausgerechnet (TABELLEN.md,
Abschnitt 4).

## 2 Auf einen Blick: Wer bezahlt die zugewiesenen Aufgaben 2027?

| Mio. EUR, Plan 2027 [R] | Aufgaben aus Bundesgesetzen | Aufgaben aus Landesgesetzen | zusammen |
|---|---:|---:|---:|
| Kosten in den Produkten (ohne Durchleitung) | 184,1 | 117,1 | 301,2 |
| Gemeinkosten [M] | 10,8 | 17,9 | 28,7 |
| **Kosten insgesamt** | **194,9** | **135,0** | **329,9** |
| zahlt der Bund | 36,3 | 0,1 | 36,4 |
| zahlt das Land zweckgebunden und über Ergänzungszuweisungen | 52,5 | 16,5 | 68,9 |
| zahlt das Land über die Auftragskostenpauschale | | | 34,0 |
| zahlen Gemeinden und Dritte (Gebühren, Kostenbeiträge, Unterhalt) | 7,2 | 15,2 | 22,4 |
| **trägt der Kreis vor Auftragskostenpauschale** | **99,0** | **103,2** | **202,1** |
| **trägt der Kreis nach Auftragskostenpauschale** | | | **168,1** |

Belege je Aufgabe und die Werte 2025 und 2030: TABELLEN.md, Abschnitt 1. Die Auftragskostenpauschale ist nicht einzelnen Aufgaben
zugeordnet (S. 765). Der Kreis bezahlt seinen Anteil aus allgemeinen Deckungsmitteln, vor allem der Kreisumlage der Gemeinden
(123,7 Mio. EUR) und den Schlüsselzuweisungen des Landes (21,0 Mio. EUR, S. 765), und aus dem Fehlbetrag von 35,0 Mio. EUR (S. 120).

Über die Jahre wächst die Lücke vor Auftragskostenpauschale von 171,4 Mio. EUR (Ist 2025) auf 202,1 Mio. EUR (2027) und
213,5 Mio. EUR (2030) [R][M]. Treiber ist die Jugendhilfe (+12,3 Mio. EUR von 2025 auf 2027, bis 2030 weitere +8,6 Mio. EUR).

## 3 Übertragene Aufgaben und Auftragskostenpauschale

**Worum es geht:** Für übertragene Aufgaben (z. B. Kfz-Zulassung, Bauaufsicht, Ausländerbehörde, Gesundheitsamt, Asyl) zahlt das Land
eine Pauschale nach Einwohnerzahl. Sie soll alle Kosten dieser Aufgaben abdecken, auch Personal und Verwaltung. Mehrere Fachgesetze
verweisen für die Verwaltungskosten ausdrücklich auf den Finanzausgleich, etwa § 41 Abs. 1 PsychKG LSA, § 24 Abs. 2 FamBeFöG und
§ 32 Abs. 2 LWaldG; die Asylpauschale gilt ausdrücklich ohne Personalkosten der Verwaltung (§ 2 Abs. 2 AufnG; R-Q26, R-Q33, R-Q36,
R-Q45).

**Auf einen Blick:** Die Kosten der übertragenen Aufgaben in den Produkten, nach Abzug von Erstattungen und Gebühren, liegen 2027 bei
24,1 Mio. EUR; die Pauschale beträgt 34,0 Mio. EUR (S. 765) [R]. Rechnet man die Gemeinkosten hinzu (14,8 Mio. EUR [M]), kosten die
übertragenen Aufgaben 38,9 Mio. EUR, 4,9 Mio. EUR mehr als die Pauschale. Mit dem niedrigeren Gemeinkostensatz aus dem Ist 2025
sind es 0,9 Mio. EUR [M]. Im Ist 2025 hat die Pauschale (32,9 Mio. EUR) die Kosten einschließlich Gemeinkosten noch knapp gedeckt.
Bis 2030 steigt die Pauschale laut Plan nur noch um 0,3 Mio. EUR auf 34,3 Mio. EUR, die Kosten steigen auf 42,1 Mio. EUR; die Lücke
wächst auf 4,0 bis 7,8 Mio. EUR [M].

| Mio. EUR [R][M] | Ist 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|
| Kosten in den Produkten (nach Erstattungen) | 22,7 | 25,3 | 24,1 | 24,9 | 26,1 | 26,8 |
| Gemeinkosten [M] | 9,9 | 12,9 | 14,8 | 15,0 | 14,9 | 15,4 |
| Auftragskostenpauschale § 4 FAG (S. 765) | 32,9 | 33,9 | 34,0 | 34,1 | 34,2 | 34,3 |
| Lücke nach Pauschale [M] | −0,3 | 4,3 | 4,9 | 5,8 | 6,8 | 7,8 |
| dto. mit Gemeinkostensatz Ist 2025 [M] | −0,3 | 2,4 | 0,9 | 1,8 | 3,2 | 4,0 |

Die größten Posten: übrige übertragene Aufgaben wie Ordnung, Verkehr, Ausländerbehörde, Bauaufsicht und Umwelt (18,4 Mio. EUR mit
Gemeinkosten, davon Personal 15,4 Mio. EUR; Gebühren und andere Erträge Dritter decken 8,4 Mio. EUR), Gesundheitsamt (6,7 Mio. EUR), Veterinär- und
Lebensmittelüberwachung (4,2 Mio. EUR), Unterhaltsvorschuss (3,9 Mio. EUR) [R][M].

**Nicht geregelt:** Hilfe zur Pflege und Eingliederungshilfe sind nach Landesrecht **Aufgaben des Landes**, der Kreis wird nur zur
Durchführung herangezogen (§§ 2–4 AG SGB XII, §§ 1, 2 AG SGB IX; R-Q23, R-Q24). Der Kreis setzt dafür 2027 Personal von 3,5 Mio. EUR
ein (S. 548, 595), mit Gemeinkosten 5,4 Mio. EUR [M]; erstattet werden 81,5 TEUR (S. 595). Wer die Verwaltungskosten der Heranziehung
trägt, regeln die beiden Ausführungsgesetze nach der Wortsuche von R nicht. Ob die Auftragskostenpauschale sie abdeckt, ist offen.

## 4 Aufgaben aus Bundesgesetzen

Werte 2027 mit Gemeinkosten [R][M]; Belege in TABELLEN.md, Abschnitt 1.

- **Kinder- und Jugendhilfe ohne Kita und UMA (B10):** Aufwand 57,5 Mio. EUR, davon Personal 8,1 Mio. EUR (S. 633–673). Das Land gibt
  zweckgebunden 2,4 Mio. EUR und die Ergänzungszuweisung Hilfe zur Erziehung von 10,5 Mio. EUR (§ 9 FAG, S. 765). Der Kreis trägt
  46,5 Mio. EUR, 2025 waren es 34,2 Mio. EUR, 2030 sind es 55,1 Mio. EUR. Die Ergänzungszuweisung bleibt dabei fast gleich
  (10,3 Mio. EUR 2025, 10,6 Mio. EUR 2030; S. 28, 765).
- **Kindertagesbetreuung (B12):** Ohne die an die Gemeinden weitergeleiteten Landesmittel (44,9 Mio. EUR, S. 629–630) kostet die Kita den
  Kreis 23,0 Mio. EUR; das Land zahlt davon 5,0 Mio. EUR. Der Kreis trägt 18,6 Mio. EUR. Er muss nach § 12a KiFöG „aus eigenen Mitteln“
  feste Pauschalen je Kind zahlen (R-Q20), also aufgrund eines Landesgesetzes.
- **Unterkunft und Heizung, Bildung und Teilhabe nach SGB II und BKGG (B1):** Der Bund trägt 62,8 % der Kosten der Unterkunft
  (19,6 Mio. EUR von 31,15 Mio. EUR, S. 72–73) und den größten Teil von Bildung und Teilhabe; das Land leitet 3,9 Mio. EUR, der Bund
  über das Land 0,5 Mio. EUR Sonderbedarfs-Ergänzungszuweisung weiter (S. 72, 765). Der Kreis trägt 12,7 Mio. EUR, darunter 3,1 Mio. EUR
  Erstattung an den Eigenbetrieb für Arbeit (Jobcenter), nach der Produktbeschreibung der Verwaltungskostenanteil des Kreises [E], und 100 TEUR „nicht vom Bund anerkannte Kosten“ (S. 561–562).
  Weil der Bund weniger als drei Viertel der Unterkunftskosten trägt, bleibt die Aufgabe eine eigene Aufgabe des Kreises und wird nicht
  im Auftrag des Bundes ausgeführt (Art. 104a Abs. 3 Satz 3 GG) [E].
- **Optionskommune SGB II (B2):** Grundsicherungsgeld (68,4 Mio. EUR) und Eingliederung (10,1 Mio. EUR) zahlt der Bund vollständig;
  der Kreis leitet sie an das Jobcenter weiter (S. 569, 571). Keine Lücke im Kernhaushalt.
- **Sozialhilfe: Lebensunterhalt, Gesundheit, besondere Lebenslagen (B4):** 5,5 Mio. EUR Aufwand, fast ohne Erstattung; der Kreis trägt
  5,8 Mio. EUR (S. 545–555).
- **Unterhaltsvorschuss (B8):** Das Land erstattet 6,7 Mio. EUR der Leistungen von 9,8 Mio. EUR, aus dem Rückgriff bei Unterhaltspflichtigen
  kommen 2,3 Mio. EUR (S. 626). Nach § 23 Abs. 2 FamBeFöG trägt der Kreis 30 % der Leistungen (R-Q36). Der Kreis trägt 3,9 Mio. EUR,
  davon Personal 1,3 Mio. EUR.
- **Wohngeld, Elterngeld, BAföG, Häftlingshilfe (B9):** Die Leistungen selbst laufen nicht über den Kreishaushalt; der Kreis bezahlt das
  Personal der Bewilligung (1,5 Mio. EUR), mit Gemeinkosten 2,3 Mio. EUR, ohne Erstattung (S. 457, 604, 609, 676).
- **Grundsicherung im Alter und bei Erwerbsminderung (B3):** Die Geldleistungen (14,1 Mio. EUR) werden zu 96 % erstattet (13,6 Mio. EUR,
  S. 557). Personal (1,1 Mio. EUR) und Gemeinkosten trägt der Kreis: 1,8 Mio. EUR.
- **Asyl (B7) und unbegleitete minderjährige Ausländer (B11):** Das Land erstattet 18,9 von 20,2 Mio. EUR (Asyl) und 4,9 von 5,1 Mio. EUR
  (UMA) (S. 575–593, 650). Der Kreis trägt 1,7 Mio. EUR und 0,2 Mio. EUR, fast nur Personal und Gemeinkosten.
- **Hilfe zur Pflege (B5) und Eingliederungshilfe (B6):** siehe Abschnitt 3, zusammen 5,4 Mio. EUR.

## 5 Aufgaben aus Landesgesetzen

- **Schulträgerschaft (L2):** 35,5 Mio. EUR in 35 Produkten für Schulen, Schülerwohnheime und Schulsporthallen, davon Personal 6,0 Mio. EUR
  (S. 374–492). Eine aufgabenbezogene Zuweisung gibt es nicht; Gemeinden und Dritte zahlen 3,4 Mio. EUR. Der Kreis trägt 35,3 Mio. EUR.
  Das Land gleicht nur allgemein über Schlüsselzuweisungen aus.
- **ÖPNV (L4):** 25,6 Mio. EUR Aufwand ohne die weitergeleiteten Investitionsmittel des Landes (3,3 Mio. EUR, S. 618); das Land gibt
  10,6 Mio. EUR für laufende Zwecke. Der Kreis trägt 14,9 Mio. EUR. Nach § 8 ÖPNVG LSA liegt die Finanzverantwortung beim Aufgabenträger (R-Q22).
- **Schülerbeförderung (L1):** 14,2 Mio. EUR Aufwand (S. 454), Ergänzungszuweisung 2,1 Mio. EUR (§ 10 FAG, S. 765). Der Kreis trägt
  12,2 Mio. EUR; 2025 waren es 8,6 Mio. EUR.
- **Kreisstraßen (L3):** 9,8 Mio. EUR Aufwand, davon 3,8 Mio. EUR Abschreibungen (S. 743), Ergänzungszuweisung 2,6 Mio. EUR (§ 11 FAG).
  Der Kreis trägt 5,5 Mio. EUR.
- **Gesundheitsamt (L5):** 5,2 Mio. EUR, davon Personal 4,0 Mio. EUR. Die Landesmittel sinken von 1,3 Mio. EUR (Ist 2025) auf 0,3 Mio. EUR,
  weil der Pakt für den öffentlichen Gesundheitsdienst ausläuft (S. 37, 86). Der Kreis trägt 6,7 Mio. EUR.
- **Veterinär- und Lebensmittelüberwachung (L6)** 4,2 Mio. EUR, **übrige übertragene Aufgaben (L7)** 18,4 Mio. EUR, **übrige Pflichtaufgaben
  im eigenen Wirkungskreis (L8)** 6,0 Mio. EUR, jeweils mit Gemeinkosten.

## 6 Versteckte Kosten: Personal, Gebäude, IT und Leitung

**Worum es geht:** Erstattungen decken meist die Leistung an die Bürger, nicht die Verwaltung dahinter. Die Kosten der Sachbearbeitung
stehen als Personalaufwand im jeweiligen Produkt. Die Kosten für Personalverwaltung, IT, Verwaltungsgebäude, Finanzen, Recht und
Leitung stehen dagegen in eigenen Querschnittsprodukten und werden im Plan kaum verrechnet (interne Leistungsbeziehungen 2027 in allen
Teilergebnisplänen zusammen nur 1,4 Mio. EUR, Zeile 23 [R]).

**Auf einen Blick:** In den 20 Aufgaben stecken 2027 52,3 Mio. EUR Personalaufwand. Ausdrücklich als Personal-, IT- oder
Verwaltungskosten erstatten Bund und Land davon nur 0,9 Mio. EUR (Ausländerbehörde 213 TEUR, Kita 203 TEUR, Jugendsozialarbeit
356 TEUR, Gesundheitshilfe 91 TEUR, UMA 15 TEUR; S. 542, 629, 639, 650, 697). Die Querschnittsdienste kosten 2027 netto
34,2 Mio. EUR (2025: 23,5 Mio. EUR), vor allem IT (9,8 Mio. EUR), Personalmanagement (7,2 Mio. EUR) und Immobilienmanagement
(7,3 Mio. EUR) (S. 315, 324, 715). Verteilt nach Personalaufwand entfallen 28,7 Mio. EUR davon auf die zugewiesenen Aufgaben [M].

**Modell [M]:** Gemeinkosten = Zuschussbedarf aller Produkte, die T5 als interne Querschnittsleistung kennzeichnet (15 Produkte, Liste
TABELLEN.md Abschnitt 3), verteilt im Verhältnis des Personalaufwands der Fachprodukte. 2027 sind das 0,55 EUR Gemeinkosten je Euro
Personalaufwand, im Ist 2025 0,40 EUR. Der Satz ist eher hoch angesetzt, weil er auch Kreistag, Rechnungsprüfung und im Plan 2027
zentral veranschlagte Personalkosten im Personalmanagement einschließt; deshalb steht in Abschnitt 3 die Variante mit dem Satz aus dem
Ist 2025 daneben. Gebäudekosten der Schulen stehen in den Schulprodukten selbst und sind schon in den Kosten der Schulträgerschaft
enthalten.

## 7 Hinweise: Benennung im HH-Entwurf und Rechtslage

Fakt ist jeweils die Angabe im Plan, die Abweichung ist eine Einstufung [E] nach den Wortlauten in `docs/06_RECHTSGRUNDLAGEN.md`.

| Produkt | Im HH-Entwurf | Rechtslage [E] | Folge |
|---|---|---|---|
| 31161 Grundsicherung im Alter und bei Erwerbsminderung | Erstattung 13,6 Mio. EUR als „Kostenerstattung vom Land“ (Konto 448100, S. 557) | Das Geld stammt vom Bund: Er erstattet den Ländern 100 % der Nettoausgaben für die Geldleistungen (§ 46a Abs. 1 SGB XII, R-Q05); das Land leitet weiter | In dieser Auswertung als Bund gezählt; im Baustein „Wer zahlt mit?“ erscheint der Betrag als Land |
| 31121 Hilfe zur Pflege, 31411 Eingliederungshilfe | „100 % Pflichtaufgabe im übertragenen Wirkungskreis“ (S. 547, 594) | Träger ist das Land, der Kreis wird zur Durchführung herangezogen (§§ 2–4 AG SGB XII, §§ 1, 2 AG SGB IX; R-Q23, R-Q24) | Kein übertragener Wirkungskreis im Sinne von § 6 KVG LSA; ob die Auftragskostenpauschale die 5,4 Mio. EUR abdeckt, ist ungeklärt |
| 31151 Blindenhilfe (Teil) | „Pflichtaufgabe im übertragenen Wirkungskreis (24 % der Personal- und Sachkosten)“ (S. 553) | Blindenhilfe ist Aufgabe des Landes als überörtlicher Träger, der Kreis wird herangezogen (§ 3 Abs. 1, § 4 AG SGB XII) | wie oben, Betrag klein |
| 36332 Unbegleitete minderjährige Ausländer | „100% Pflichtaufgabe im übertragenen Wirkungskreis“ (S. 649) | Jugendhilfe ist Pflichtaufgabe des eigenen Wirkungskreises (§ 1 Abs. 3 KJHG-LSA, R-Q21) | Die Landeserstattung beruht auf eigener Regel; die Aufgabe zählt nicht zur Auftragskostenpauschale |
| 34511 Bildung und Teilhabe nach BKGG | „100 % Pflichtaufgabe im übertragenen Wirkungskreis“ (S. 605) | „Pflichtaufgaben im eigenen Wirkungskreis“ (§ 1 Abs. 1 Grundsicherungsgesetz LSA, R-Q25) | wie bei UMA |
| 31341 Arbeitsgelegenheiten nach § 5 AsylbLG | „100 % freiwillige Aufgabe im eigenen Wirkungskreis“ (S. 587); Vorbericht: „freiwillige Aufgabe des Landkreises“, nicht vom Land erstattet (S. 64) | Arbeitsgelegenheiten „sollen soweit wie möglich“ zur Verfügung gestellt werden (§ 5 Abs. 1 Satz 2 AsylbLG); Aufnahme und Leistungen sind übertragener Wirkungskreis (§ 1 AufnG; R-Q07, R-Q26). T5 stuft das Produkt als Pflicht ein | Pflicht dem Grunde nach mit offenem Umfang; die Bezeichnung „freiwillig“ trägt nicht. Betrag 2027: 106 TEUR (S. 588), im Vorbericht 100,0 TEUR (S. 64) |
| 41431 Gesundheitshilfe (Teil, 8 %) | „freiwillige Aufgaben im eigenen Wirkungskreis gem. §§ 7, 8 u. tw. 10 GDG LSA“ (S. 695) | Diese Aufgaben „erfüllen“ die Kreise „als Angelegenheiten des eigenen Wirkungskreises nach ihrem finanziellen Leistungsvermögen“ (§ 19 Abs. 2 GDG LSA, R-Q30) | Pflicht mit gestaltbarem Umfang, nicht freiwillig |
| 34111 Unterhaltsvorschuss, 34611 Wohngeld | „100 % Pflichtaufgabe im übertragenen Wirkungskreis“ (S. 625, 608) | Die Gesetze enthalten keinen Satz zum Wirkungskreis (R-Q36, R-Q37) | Einstufung des Plans übernommen, nicht belegt |

## 8 Faktencheck

**Asyl: Pauschale nicht auskömmlich**
- *Aussage der Verwaltung:* „Die Fallpauschale ist somit nicht auskömmlich.“ Weiter: „Ob eine vollständige Kostenübernahme durch das
  Land erfolgt, ist derzeit offen. Es kann nicht ausgeschlossen werden, dass ein Eigenanteil aus kreiseigenen Haushaltsmitteln
  erforderlich wird. Planmäßig geht der Landkreis jedoch nicht davon aus, da es sich um eine Aufgabe im übertragenen Wirkungskreis
  handelt.“ (S. 64).
- *Zahlen:* Die Pauschale beträgt 13.500 EUR je Person und Jahr, die geplanten Kosten 14.652,85 EUR (S. 64). Der Plan setzt Erstattungen
  des Landes von 18,9 Mio. EUR bei 19,2 Mio. EUR Leistungen an (S. 63, 575–580). Gilt die Pauschale für alle 1.300 geplanten
  Leistungsberechtigten, fehlen bis zu 1,5 Mio. EUR [R].
- *Bewertung:* **bestätigt.** Die Planzahlen stützen die Aussage; die volle Erstattung ist ein Planungsrisiko.

**Finanzausstattung durch das Land**
- *Aussage der Verwaltung:* „Ohne eine auskömmliche Finanzausstattung durch das Land setzt sich jedoch die defizitäre Entwicklung der
  Kreisfinanzen fort“, genannt werden u. a. Personal, soziale Leistungen, Jugendhilfe, ÖPNV und Schülerbeförderung (S. 92); bei neuen
  übertragenen Aufgaben sei darauf hinzuwirken, dass „ein auskömmlicher Finanzausgleich durch das Land hergestellt wird“ (S. 93).
- *Zahlen:* Für die zugewiesenen Aufgaben trägt der Kreis 2027 168,1 Mio. EUR selbst [R][M]. 94 % davon entfallen auf Pflichtaufgaben im
  eigenen Wirkungskreis; bei den übertragenen Aufgaben deckt die Pauschale die Kosten in den Produkten und fehlen nur die Gemeinkosten
  (Abschnitt 3).
- *Bewertung:* **teilweise.** Die genannten Bereiche sind die größten Lücken. Sie liegen aber überwiegend im eigenen Wirkungskreis, für
  den das Land nur pauschal über Ergänzungs- und Schlüsselzuweisungen ausgleicht, nicht bei den übertragenen Aufgaben.

## 9 Grenzen und offene Punkte

- Ob ein Ausgleich „angemessen“ im Sinne von Art. 87 Abs. 3 Satz 3 Verf LSA ist, ist eine Rechtsfrage. Die Rechtsprechung des
  Landesverfassungsgerichts dazu ist nicht ausgewertet (06_RECHTSGRUNDLAGEN, Abschnitt A.2, ○).
- Für 2027 liegt noch kein FAG vor; die FAG-Beträge beruhen auf vorläufigen Zahlen (S. 27).
- Die Verwaltungskosten des Jobcenters stehen im Wirtschaftsplan des Eigenbetriebs für Arbeit (HH Teil II), nicht im Kernhaushalt;
  einbezogen ist nur der Verwaltungskostenanteil des Kreises (S. 562).
- Die Gemeinkosten sind eine Modellrechnung; der Plan verrechnet sie nicht.
- Aufgabenzuordnung und Wirkungskreis: Einstufung [E] in `aufgaben.csv`, Belege R-Qxx.

## Einschätzung der KI

[KI] Der stärkste Ansatz für ein Konnexitäts-Argument gegenüber dem Land sind nicht die übertragenen Aufgaben, sondern Pflichtaufgaben,
bei denen Landesgesetze den Kreis zu eigenen Zahlungen verpflichten oder die Ausgleichszahlung über Jahre nicht mitwächst: die
Ergänzungszuweisungen für Jugendhilfe und Schülerbeförderung sind seit 2024 fast unverändert, während die Kosten deutlich steigen; die
Kita-Pauschalen nach § 12a KiFöG zahlt der Kreis aus eigenen Mitteln; für die Heranziehung bei Eingliederungshilfe und Hilfe zur Pflege
fehlt eine Kostenregel. Bei Asyl, UMA und Grundsicherung erstatten Bund und Land die Leistungen fast vollständig; offen sind dort vor
allem Personal und Gemeinkosten. Wirtschaftlich tragen die Lücke über die Kreisumlage zum großen Teil die Gemeinden.
