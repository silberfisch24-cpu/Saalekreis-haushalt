# A2 – Liquidität: Finanzmittelbestand ab 2028 negativ

> **Thread T9** · erzeugt mit `python3 -I analysen/hauptbefunde/erzeuge_hauptbefunde.py` aus `db/haushalt.sqlite` (SHA-256 eb99cf37294d…). HH 2027, Planstand **Vorlage** (BV 062/2026, Kreistag 09.12.2026). Vorjahre (E-007, Nachtschicht 03.12.2026): Vergleichsspalten aus HH 2025 (`HH2025_T1`, Beschluss) und HH 2026 (`HH2026_T1`, Beschluss), Jahresabschlüsse 2023/2024 (`REG_2023_JA_…`, `REG_2024_JA_…`).
>
> **Belege:** „S.“ = PDF-Seite in `HH2027_T1` (Haushaltsplan Teil I); andere Dokumente mit Kennung. **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[E]** = Einstufung T5 · **[KI]** = Einschätzung der KI, keine Feststellung und keine politische Bewertung. Rechtsnormen nach `docs/06_RECHTSGRUNDLAGEN.md` (Abschnitt in Klammern).

## Kernaussage

Das Geld geht in der **laufenden Verwaltung** verloren, nicht bei den Investitionen. Von 109,2 Mio. EUR Ende 2025 fällt der Finanzmittelbestand bis 2030 auf **−85,1 Mio. EUR** (S. 122). Von diesem Rückgang um 194,3 Mio. EUR stammen 178,4 Mio. EUR (92 %) aus Defiziten der laufenden Verwaltungstätigkeit [R]. Ab 2028 braucht der Kreis **Liquiditätskredite, um laufende Ausgaben zu bezahlen**. Die frei verfügbare Liquidität ist kleiner als der Bestand: 2025 waren rund 80 % gebunden (S. 35).

## 1 Zahlen (Finanzplan S. 121, Bestand S. 122)

| Mio. EUR | 2025 Ist | 2026 | **2027** | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|
| Z. 16 Saldo laufende Verwaltungstätigkeit | 57,9 | −33,9 | **−30,0** | −35,1 | −38,9 | −40,6 |
| Z. 23 Saldo Investitionstätigkeit | 7,7 | −4,7 | **−13,9** | −16,8 | −16,8 | −0,6 |
| Z. 25 Kreditaufnahme | 70,0 | 0,2 | **12,0** | 17,0 | 27,0 | 0,9 |
| Z. 26 Tilgung | 72,2 | 3,7 | **3,6** | 4,0 | 4,6 | 4,4 |
| Z. 28 Änderung Finanzmittelbestand | 63,5 | −42,0 | **−35,5** | −38,8 | −33,2 | −44,7 |
| Z. 30 **Finanzmittelbestand Jahresende** | 109,2 | 67,2 | **31,7** | −7,2 | −40,4 | −85,1 |

**Entwicklung bis 2025 und frühere Prognosen** (Mio. EUR, Bestand zum Jahresende):

| | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|
| Ist | 48,0 | 40,8 | 45,7 | 109,2 |
| Prognose HH 2025 (Beschluss) | – | 35,9 | 27,7 | 30,2 |
| Prognose HH 2026 (Beschluss) | – | – | 45,7 | 38,4 |

Belege: Ist 2022 REG_2023_JA_Jahresabschluss S. 85 (Anfangsbestand 2023), Ist 2023 ebd. S. 86, Ist 2024 REG_2024_JA_Jahresabschluss S. 92, Ist 2025 S. 122; Prognosen HH2025_T1 S. 30, HH2026_T1 S. 31. Die Spalten der Vorjahre in den Plänen sind teils vorläufig.

- Der Bestand hat sich von Ende 2022 bis Ende 2025 mehr als verdoppelt (48,0 auf 109,2 Mio. EUR). Für Ende 2025 erwarteten die Pläne 2025 und 2026 30,2 und 38,4 Mio. EUR; das Ist lag 70,7 Mio. EUR über der jüngeren Prognose [R]. Die Prognosen der Pläne 2022 bis 2027 im Vergleich: [A5](A5_TREFFSICHERHEIT.md), Abschnitt 2.
- **Zwei Quellen, zwei Werte:** Für Ende 2023 nennt der Plan 2025 35,9 Mio. EUR, der Jahresabschluss 40,8 Mio. EUR. Die Abweichung erklären die Unterlagen nicht (Frage an die Kämmerei, A5).
- [KI] Dass die Prognosen bisher zu pessimistisch waren, liegt vor allem an nicht abgeflossenen Investitionsmitteln (A4) und besseren Jahresergebnissen (A5). Beides verschiebt Auszahlungen in spätere Jahre; der gebundene Teil des Bestands (rund 80 % Ende 2025) wird noch fällig. Der Rückgang ab 2026 ist deshalb wahrscheinlich, sein Tempo aber unsicher.

## 2 Treiber

**Zerlegung 2026–2030** [R]: Der Bestand sinkt von 109,2 auf −85,1 Mio. EUR, also um −194,3 Mio. EUR:

| Mio. EUR, Summe 2026–2030 | Betrag | Anteil |
|---|---:|---:|
| laufende Verwaltungstätigkeit | −178,4 | 92 % |
| Investitionstätigkeit | −52,9 | 27 % |
| Finanzierungstätigkeit (Kredite − Tilgung) | +36,9 | entlastet |
| **Änderung Finanzmittelbestand** | **−194,3** | 100 % |

- **Investitionen 2027–2030:** Auszahlungen 115,3, Einzahlungen (v. a. Fördermittel) 67,2, Kreditaufnahme 56,9, Tilgung 16,6 Mio. EUR (S. 121). Netto belasten Investitionen und Kredite zusammen den Bestand nur um 7,8 Mio. EUR [R].
- **Laufende Verwaltung 2027–2030:** −144,5 Mio. EUR [R]. Der Saldo folgt dem Defizit im Ergebnisplan (A1); er ist weniger negativ als das Jahresergebnis, weil Abschreibungen nicht zahlungswirksam sind.
- **Folgekosten:** Zinsauszahlungen steigen von 0,7 Mio. EUR (2026) auf 2,3 Mio. EUR (2030) (Z. 14, S. 121); Abschreibungen steigen von 2027 bis 2030 um 6,0 Mio. EUR (A1).

## 3 Kredite und Grenzen

| Mio. EUR | 2027 | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|
| Bedarf Liquiditätskredit zum Jahresende (= negativer Bestand) [R] | 0,0 | 7,2 | 40,4 | 85,1 |
| Genehmigungsgrenze: ein Fünftel der lfd. Einzahlungen (§ 110 Abs. 3) [R] | 93,1 | 92,5 | 92,8 | 94,7 |
| Abstand zur Grenze [R] | 93,1 | 85,3 | 52,3 | 9,6 |

- **Satzung 2027:** Höchstbetrag der Liquiditätskredite 20,0 Mio. EUR (§ 4, S. 9). Zu Beginn 2027 bestehen keine Liquiditätskredite (S. 768). Nach Plan wird 2027 noch keiner gebraucht. 2028 läge der Bedarf zum Jahresende mit 7,2 Mio. EUR unter diesem Betrag, 2029 mit 40,4 Mio. EUR bei rund dem Doppelten [R]. Der Höchstbetrag wird jährlich in der Satzung festgesetzt.
- **Grenze § 110 Abs. 3 KVG LSA** (06 A.7): Bis 2030 bleibt der Bedarf zum Jahresende unter einem Fünftel der laufenden Einzahlungen; 2030 beträgt der Abstand nur noch 9,6 Mio. EUR [R]. Wird die Zahlungsfähigkeit nur durch Überschreiten dieser Grenze gesichert, ist ein Konsolidierungskonzept aufzustellen (§ 100 Abs. 5, 06 A.4).
- **Investitionskredite:** 38,9 Mio. EUR zu Beginn 2027 (S. 768), planmäßig 69,3 Mio. EUR 2030 (S. 94). Mit dem Fehlbestand 2030 zusammen rund 154,4 Mio. EUR Kredite [R].
- **Ausgleich Finanzhaushalt** (§ 98 Abs. 3 Satz 2 Nr. 2 KVG LSA, in Kraft erst ab 01.01.2028, 06 A.1 und 5.1): Der Saldo der laufenden Verwaltungstätigkeit soll mindestens die planmäßige Tilgung von Investitionskrediten decken; die Regel gilt als erfüllt, wenn der Fehlbetrag durch Liquiditätsreserven gedeckt werden kann. **Für 2027 ist sie noch keine Ausgleichsvoraussetzung.** Rein rechnerisch 2027: Saldo −30,0 Mio. EUR gegen 3.300,0 TEUR Tilgung von Investitionskrediten (S. 37; Z. 26 mit 3.609,5 TEUR enthält zusätzlich 309,5 TEUR Ausleihungen an die EFA, HH2027_ANL2 S. 1) [R]. **Ab 2028 gilt die Regel und ist nach Plan verfehlt:** Der Saldo bleibt negativ (−35,1 Mio. EUR), und der Finanzmittelbestand ist ab Ende 2028 negativ, Liquiditätsreserven zur Deckung fehlen (S. 121/122; Einstufung R, 06 5.1).
- Die Verwaltung: Ab 2028/2029 seien Liquiditätskredite nötig (S. 35, S. 92); der Schuldendienst könne „nicht mehr aus eigenen Mitteln erbracht werden“ und müsse „über Kassenkredite finanziert werden“ (S. 94).

## 4 Was der Plan nicht zeigt

- **Gebundene Mittel:** Vom Zahlungsmittelbestand 31.12.2025 (109.185,2 TEUR) sind „ca. 80 v. H. gebundene Mittel“ (S. 35). Frei verfügbar waren damit rund 21,8 Mio. EUR [R].
- **Übertragene Ermächtigungen:** Aus 2025 wurden investive Ermächtigungen von 51.286,6 TEUR nach 2026 übertragen (S. 20), dazu Haushaltsreste im Ergebnishaushalt von 5.657,4 TEUR (S. 92). Die Spalte 2026 des Finanzplans enthält Ansätze; ob die Übertragungen in der Bestandsentwicklung (S. 122) berücksichtigt sind, geht aus dem Plan nicht hervor.
- **Unterjährig:** Die Tabelle zeigt Jahresendstände. Der Liquiditätsbedarf im Jahresverlauf kann höher sein.
- **Spalte 2025:** Kreditaufnahme 70,0 und Tilgung 72,2 Mio. EUR (S. 121) enthalten laut Zeilentext auch sonstige Ein- und Auszahlungen aus Finanzierungstätigkeit; aufgenommen wurde 2025 laut Vorbericht ein Kommunalkredit von 2.000,0 TEUR (S. 20). Die Spalte 2025 ist deshalb für Kredite nicht vergleichbar.

## Faktencheck

Aussagen der Verwaltung, wörtlich und gegen den Seitentext geprüft, neben den Planzahlen.

**FC-1** · S. 20 · **bestätigt**

- *Aussage der Verwaltung:* „Die Liquidität war über das gesamte Haushaltsjahr gesichert, Kassenverstärkungskredite wurden nicht benötigt.“ (S. 20).
- *Zahlen:* Zahlungsmittelbestand 31.12.2025 109.185,2 TEUR (S. 35, S. 122); Verbindlichkeiten aus Liquiditätskrediten 0 EUR (S. 768).
- *Bewertung:* **bestätigt**. Für 2025 decken die Zahlen die Aussage.

**FC-2** · S. 92 · **bestätigt**

- *Aussage der Verwaltung:* „Ab den HHJ 2028/2029 wird zunehmend die Inanspruchnahme von Kassenkrediten erforderlich sein.“ (S. 92).
- *Zahlen:* Finanzmittelbestand Ende 2027 31.676,7 TEUR, Ende 2028 −7.170,9 TEUR, Ende 2030 −85.128,6 TEUR (S. 122).
- *Bewertung:* **bestätigt**. Der Bestand wird 2028 negativ. Weil rund 80 % des Bestands gebunden sind (S. 35), kann der Bedarf an Kassenkrediten nach Einschätzung der KI schon früher entstehen [KI].

**FC-3** · S. 94 · **bestätigt**

- *Aussage der Verwaltung:* „Das bedeutet, dass der Schuldendienst nicht mehr aus eigenen Mitteln erbracht werden kann und zukünftig über Kassenkredite finanziert werden muss.“ (S. 94).
- *Zahlen:* Saldo der laufenden Verwaltungstätigkeit 2027 −29.989,4 TEUR, Tilgung 3.609,5 TEUR (S. 121) [R].
- *Bewertung:* **bestätigt**. Schon 2027 deckt der laufende Saldo die Tilgung nicht.

## 5 Einschätzung [KI]

1. **Kassenkredite werden zur Dauerfinanzierung.** Nach Plan überbrücken sie ab 2028 keine kurzfristigen Engpässe, sondern decken wachsende laufende Defizite. Der Bestand an Liquiditätskrediten steigt jedes Jahr.
2. **Das Problem ist die laufende Rechnung, nicht das Investitionsprogramm.** Investitionen kürzen würde den Liquiditätsverlust kaum ändern, weil sie weitgehend über Fördermittel und Investitionskredite finanziert sind; es würde allerdings Abschreibungen und Zinsen in den Folgejahren senken.
3. **Der Engpass kann früher kommen als 2028.** Bei rund 80 % gebundenen Mitteln und übertragenen Ermächtigungen ist der frei verfügbare Teil des Bestands 2026/2027 deutlich kleiner als die Tabelle zeigt. Belastbar ist das nur mit der unterjährigen Liquiditätsplanung der Verwaltung.

## Verknüpfungen

- Ursache der laufenden Defizite: [A1](A1_DEFIZIT_HAUSHALTSAUSGLEICH.md) · Planungsgenauigkeit: [A3](A3_ANSAETZE_VS_IST.md)
- Gesamtbericht T8, „Auf einen Blick“ Nr. 3 und 6; Rechtsgrundlagen `docs/06_RECHTSGRUNDLAGEN.md` A.1, A.4, A.7
