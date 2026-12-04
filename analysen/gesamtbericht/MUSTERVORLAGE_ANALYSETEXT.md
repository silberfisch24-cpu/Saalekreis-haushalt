# Mustervorlage Analysetext mit Faktencheck (T8, Stand 04.12.2026)

Gilt für den Textbericht T8 und die Spezialberichte T3, T4, T5. Ziel (Christian): KISS – korrekt, aussagekräftig,
verständlich, prägnant. Kernaussage zuerst, Fakt und Bewertung getrennt, jede Zahl mit Seite.

## Aufbau je Einheit (Teilhaushalt, Amt, Produkt oder Thema)

```
### <Einheit> (<Schlüssel>)

<Analysetext: ein Absatz, 3–5 Sätze, feste Reihenfolge>
1. Kernaussage   – Richtung und Größe: „Der Zuschussbedarf steigt 2027 um 234 TEUR auf 6,9 Mio. EUR (Vorjahr 6,7 Mio. EUR, +4 %; S. 495–517).“
2. Treiber       – wer/was trägt es, mit Betrag und Seite: „Den Anstieg tragen vor allem … (S. …).“
3. Gegenbewegung – was entgegenwirkt (nur wenn relevant nach E-011): „Gegenläufig entwickelt sich … (S. …).“
4. Finanzplanung – ein Satz bis 2030: „Bis 2030 steigt der Zuschussbedarf laut Finanzplanung auf 8,5 Mio. EUR (+24 %), vor allem durch … (S. …).“
5. Auffälligkeit – „Auffällig [Muster]: …“ (regelbasiert, kein Urteil)
Sätze ohne Inhalt entfallen (kein „keine Gegenbewegung“).

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „<wörtliches Zitat>“ (S. x).
- *Zahlen:* <unsere Zahlen in ganzen Sätzen, mit Seite; Rechnungen mit [R]>
- *Bewertung:* **<Stufe>**. <ein Satz Begründung>

<Tabelle darunter (Produkte bzw. Kerntabelle), Belegspalte „S. n“>
```

Mehrere Aussagen zu einer Einheit: je Aussage ein Faktencheck-Block (drei Zeilen). Eine Übersichtstabelle
(Aussage | Seite | Bewertung) darf zusätzlich am Ende stehen, ersetzt aber die Blöcke nicht. Grund: lange Zitate und
Zahlensätze sind in Tabellenzellen (auch im Atlas) schlecht lesbar.

## Muster für Auswertungen im Atlas (Christian, 04.12.2026)

Der Atlas wird der ganzen Fraktion zur Verfügung gestellt; die meisten Leser sind nur oberflächlich eingearbeitet.
Er hat deshalb zwei getrennte Teile: **Haushalt 2027** (Nachschlagewerk wie in der Satzung, ohne Wertung) und
**Auswertungen** (gezielte Fragen). Jede Auswertung und jeder ihrer Teilabschnitte folgt drei Ebenen:

1. **Einführung** – zwei, drei Sätze: worum es geht und warum es zählt, ohne Fachjargon.
2. **Kernaussage mit ein bis zwei Grafiken** – die Grafik trägt die Aussage, der Text erklärt sie in ganzen Sätzen
   (Zahlen mit Seite, Kennzeichen [R], [E], [KI] wie unten). Lieber ein Satz weniger als einer zu viel.
3. **Weitere Details** – Tabellen, Zahlenreihen, Methodik und Belege, im Atlas standardmäßig eingeklappt
   (Begriff seit 04.12.2026 statt „Für Spezialisten“, Vorgabe Christian).

Regeln: Zahlen in Einführung, Kernaussage und Grafik stammen aus der geprüften Auswertung (keine neuen Rechnungen);
Grafiken rechnen nur mit Werten der Datenbasis und nennen ihre Quelle. Jede neue Auswertung liefert für den Atlas
Einführung, Kernaussage (höchstens vier Sätze), Frage als Überschrift und Kurzfassung (ein Satz) mit; T2 bzw. der
Atlas-Thread trägt sie in `AW` in `dashboard/index.html` ein, Einführungen der Teilabschnitte in `AW[..].abschnitte`.
„Weniger ist mehr.“

Seiten des Nachschlagewerks (Gesamtplan, Teilhaushalte, Ämter, Produkte) folgen demselben Aufbau, nur heißt die
Zusammenfassung dort **„Auf einen Blick“** und enthält nur Fakten: Kernaussage, Treiber, Gegenbewegung, Finanzplanung
(3–5 Sätze). Vorjahre, Treffsicherheit, Planverschiebung, Rechensätze [R] zu Verlagerungen, Muster, Faktencheck und
Einschätzung der KI stehen eingeklappt unter „Weitere Details: Einordnung (Auswertung)“. Der Atlas trennt den T8-Text
an den festen Satzanfängen („Über die Jahre“, „Treffsicherheit“, „Planverschiebung“, „Vergleichsbasis“, „Auffällig“,
„Netto verdeckt“, „Ein Teil der … ist nur verlagert“ …); wer die Reihenfolge in `erzeuge_bericht.py` ändert, muss das
mitprüfen oder die Felder `kurz` und `einordnung` in `bericht_atlas.json` liefern (der Atlas nimmt sie dann vorrangig).
Die vollständige Prüfliste steht in `dashboard/KONSISTENZ_CHECKLISTE.md`.

## Bewertungsstufen (fest)

| Stufe | wann |
|---|---|
| bestätigt | Die Planzahlen stützen die Aussage in Richtung und Größenordnung. |
| teilweise | Die Aussage stimmt für ihre Abgrenzung, aber die Gesamtsicht weicht ab (z. B. Budget ohne Querbudgets sinkt, mit Personal steigt es) oder nur ein Teil ist belegbar. |
| widersprüchlich | Die Aussage passt nicht zu den Planzahlen oder zur eigenen Tabelle der Verwaltung. |
| nicht belegt | Es gibt eine Aussage, aber die Planzahlen reichen nicht, um sie zu prüfen. |
| keine Aussage | Zu der Einheit ist keine bezifferte Aussage erfasst (dann nur ein Satz statt Block). |

Wichtig: Die Vorberichtsbeträge je Amt gelten für das Budget **ohne Querbudgets** (ohne Personal, Abschreibungen,
interne Leistungsverrechnung, Bauunterhaltung 99-4/99-7). Abweichungen zu Produktsummen sind daher oft „teilweise“,
nicht „widersprüchlich“.

## Kennzeichnung

- ohne Zusatz = Fakt aus dem Plan (mit S.)
- **[R]** = eigene Rechnung aus Planzahlen
- **[E]** = Einstufung T5 (begründete Annahme)
- **[Muster]** = regelbasierter Hinweis nach E-011, kein Urteil
- **[KI]** = KI-Einschätzung, nur in einem eigenen Abschnitt, nie im Analysetext oder Faktencheck

## Zahlenformat

- Ab rund 1 Mio.: „6,9 Mio. EUR“ (eine Nachkommastelle); darunter ganze TEUR: „234 TEUR“.
- Zitate und Vorberichtsbeträge in der Genauigkeit der Quelle („223,3 TEUR“).
- Veränderungen in Klammern mit Vorzeichen: „(+318 TEUR)“, „(−1,2 Mio. EUR)“; Prozent ganzzahlig „+4 %“.
- Währung „EUR“, nicht „€“. Stellen mit einer Nachkommastelle, außer der Plan hat mehr.
- Keine Zahlenketten mit „→“ oder „-->“ und keine „·“-Reihen im Text; Zeitreihen gehören in die Tabelle.
- Seite: „(S. 503)“, mehrere „(S. 503, 517)“, Bereich „(S. 495–517)“; fremdes Dokument „(HH2027_T2 S. 12)“.

## Verweise auf andere Berichte

- Verweise auf andere Berichte immer als relativer Markdown-Link auf die .md-Datei, gern mit Abschnittsanker, z. B. [Bericht T4, Abschnitt 6.1](../personal/zeitreihe/BERICHT_ZEITREIHE.md#61-…). Der Atlas öffnet ihn als eigene Seite.
- Keine github.com-Adressen in Texten.
- Verweise auf CSV oder Skripte erscheinen im Atlas nur als Text. Für den Leser zählen deshalb Dokument und Seite (z. B. HH2027_T1 S. 92) als Beleg, nicht der Dateiname.

## Beispiel (Amt 05-2 Kultur und Sport, Entwurf, Zahlen werden vor PR von P geprüft)

Der Zuschussbedarf des Amts steigt 2027 um 234 TEUR auf 6,9 Mio. EUR. Den Anstieg tragen vor allem die drei
Musikschulen (+620 TEUR), jeweils vor allem durch mehr Personalaufwand (S. 511–517). Gegenläufig entwickelt sich die
Burg Querfurt (25212) mit 288 TEUR weniger, vor allem durch weniger Bauunterhaltung (S. 503). Bis 2030 steigt der
Zuschussbedarf laut Finanzplanung auf 8,5 Mio. EUR (+24 %). Auffällig [Muster]: Bei drei Musikschulen lag der
Personalansatz 2026 deutlich unter dem Ist 2025 und steigt 2027 wieder; der Anstieg ist deshalb zum Teil eine Rückkehr
auf das Niveau des Ist [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Der Zuschuss im Budget 05-2 verringert sich zum Vorjahr um 223,3 TEUR.“ (S. 57).
- *Zahlen:* Laut Tabelle des Vorberichts sinkt der Zuschuss von 957,1 TEUR (2026) auf 733,8 TEUR (2027) (S. 57); die
  Aussage ist rechnerisch stimmig [R]. Mit Personal, Abschreibungen und interner Leistungsverrechnung steigt der
  Zuschussbedarf der Produkte dagegen um 234 TEUR [R].
- *Bewertung:* **teilweise**. Für das Budget ohne Querbudgets zutreffend; mit allen Kosten entwickelt sich das Ergebnis gegenläufig.

Umsetzung im Code: `analysen/gesamtbericht/erzeuge_bericht.py` (Funktionen `mengen_text`, `produkt_text`,
`faktencheck`), sobald der PR gemergt ist.
