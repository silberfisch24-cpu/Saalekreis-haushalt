# Konsistenz-Checkliste Haushaltsatlas

Stand 04.12.2026 (T11, Vorgaben Christian vom 04.12.2026; Runde 3: Reiter in drei Stufen, Jahresfarben, Vorzeichenregel, Schriften, Hilfe & Info). Jede neue oder geänderte Seite wird gegen diese Liste
geprüft, bevor sie gemergt wird. P prüft Zahlen **und** Checkliste. Die maschinell prüfbaren Punkte (✓M) prüft
`tests/atlas_konsistenz.js` über alle Seiten (Aufruf siehe unten).

Was **einheitlich** sein muss: Aufbau, Begriffe, Kennzeichen und Farblogik.
Was **frei** ist: der Grafiktyp. Je Amt und je Auswertung wird die Grafik gewählt, die die entscheidende Aussage am
klarsten zeigt (Christian, 04.12.2026: „aussagekräftig und auf den entscheidenden Punkt gebracht“).

## 1 Aufbau jeder Seite

| # | Regel | Prüfung |
|---|---|---|
| 1.1 | Kopf: Zeile darüber (Teil des Atlas), Titel. | Sicht |
| 1.2 | **„Worum es geht“**: 2–3 Sätze ohne Fachjargon, was die Seite zeigt und warum es zählt. | ✓M |
| 1.3 | Zusammenfassung in 3–5 Sätzen: im Nachschlagewerk **„Auf einen Blick“**, in den Auswertungen **„Kernaussage“**. | ✓M |
| 1.4 | 1–2 Grafiken direkt unter der Zusammenfassung, wo die Daten es hergeben. | ✓M |
| 1.5 | Nachschlagewerk: höchstens **eine** offene Tabelle (die Kerntabelle der Seite, z. B. „Produkte“ beim Amt). Alles andere unter „Weitere Details“. | ✓M |
| 1.6 | Auswertungen: **keine** offene Tabelle; Teilabschnitte mit eigener Einführung, Tabellen eingeklappt. | ✓M |
| 1.7 | Eingeklapptes heißt immer **„Weitere Details“**: als Präfix im Aufklapper oder als Block „Weitere Details“ am Seitenende. | ✓M |
| 1.8 | Viele Teilabschnitte mit nur einer Tabelle werden zu Gruppen zusammengefasst (`AW[..].gruppen`). | Sicht |
| 1.9 | Reiter in drei Stufen, alle in der Kopfzeile: Stufe 1 die drei Hauptbereiche (Haushalt 2027, Auswertungen, Hilfe & Info), Stufe 2 die Reiter des aktiven Bereichs, Stufe 3 Unterseiten (Teilhaushalte, Ämter, Querbudgets) oder Sprungleiste ab vier Abschnitten; der Abschnitt, in dem man liest, ist markiert. Ab Tablet bleibt die ganze Kopfzeile beim Scrollen stehen; auf dem Handy scrollt sie bewusst mit, Stufe 3 ist dort eine Auswahlliste. Jede Stufe einzeilig (auf dem Tablet hochkant seitlich wischbar), Einträge höchstens zwei Wörter, voller Titel im Tooltip, aktiver Eintrag markiert, Beschriftung links durch Strich abgesetzt. Neue Seite: Eintrag in `NAV2`, bei langen Seiten Sprungziele in `SPRUNG`. Kopfzeile bei 1280 px höchstens 160 px. | ✓M |
| 1.10 | **Jede Teilauswertung hat eine Aussage** (Christian, 04.12.2026 11:33): Jeder Abschnitt, jede Zwischenüberschrift und jeder Aufklappblock einer Gruppe in den Auswertungen beginnt mit „Auf einen Blick:“ in höchstens zwei Sätzen. Die Aussage nennt das Ergebnis („Der Kreis hat sein Personalbudget seit 2020 jedes Jahr nicht ganz ausgeschöpft …“), nicht nur den Inhalt der Tabelle. Grafik nur, wo sie das Ergebnis schneller zeigt. Texte in der Konstante `TA` (index.html), Liste in `dashboard/TEILAUSWERTUNGEN.md`; ausgenommen „Weitere Details“ und „Hintergrund“. | ✓M |
| 1.11 | **Auswertungen in fünf Kategorien mit drei Ebenen** (Christian, 05.12.2026): Der Überblick zeigt die 5 wichtigsten Befunde, darunter stehen die Kategorien 1 Haushaltslage, 2 Wer zahlt?, 3 Große Ausgabenblöcke, 4 Spielräume und 5 Risiken und offene Fragen (Konstante `KAT`, Seiten `#kat-…`). Kopf und jede Teilauswertung haben auf Ebene 1 „Auf einen Blick“ mit höchstens 3 Sätzen und 1–2 Grafiken; dieselbe Grafik steht nicht in Kopf und Teil. Ebene 2 „Weitere Details“ ist fokussiert. Ebene 3 „Rohdaten und Rohanalysen“ gibt es nur, wo die Datenlage es erfordert. Entwurf in `dashboard/GLIEDERUNG_AUSWERTUNGEN.md`. Die bisherigen Auswertungsseiten (`#lage`, `#lage~A1` … `#lage~wzm`, `#schulden`, `#leuna`, `#stellen`, `#jugendhilfe`, `#aufgaben`, `#freiwillig`) leiten auf die passende Kategorie und Teilauswertung um (`ALT_SEITEN`, Sprungziel `#kat-…~teil`); neue Links zeigen direkt auf die Kategorie. Prüfskript: Umleitung und Sprungziel vorhanden. | ✓M |

## 1a Schriften

| Element | Schrift |
|---|---|
| Stufe 1 | IBM Plex Sans 14 px, halbfett, Petrol |
| Stufe 2 | IBM Plex Sans 14 px, aktiv halbfett mit Petrol-Strich |
| Stufe 3 | IBM Plex Sans 13,5 px, aktiv weiß auf Petrol; Beschriftung kursiv grau, durch Strich abgesetzt |
| Seitentitel (h1) | IBM Plex Sans Condensed 26 px, halbfett |
| Abschnitt (h2) | IBM Plex Sans Condensed 18 px, halbfett (auch Karten auf Übersichtsseiten) |
| „Worum es geht“, „Auf einen Blick“, „Kernaussage“ | IBM Plex Sans Condensed 15 px, Großbuchstaben, grau |
| Grafiktitel | IBM Plex Sans Condensed 15 px, halbfett; Zeile darunter 12,5 px grau |
| Fließtext | IBM Plex Sans 15 px |
| Zahlen in Tabellen und Achsen | IBM Plex Mono (nur dort) |

## 2 Begriffe

| Begriff | Bedeutung | nicht verwenden |
|---|---|---|
| Worum es geht | Einführung | Einleitung, Überblick |
| Auf einen Blick | Faktenzusammenfassung im Nachschlagewerk | Kernaussage (im Nachschlagewerk) |
| Kernaussage | Aussage einer Auswertung | Auf einen Blick (in Auswertungen) |
| Weitere Details | alles Eingeklappte | Für Spezialisten |
| Einordnung (Auswertung) | Vorjahre, Treffsicherheit, Muster, Faktencheck, KI auf Nachschlage-Seiten | |
| Zuschussbedarf | negatives Ergebnis nach interner Leistungsverrechnung (Zeile 25) | Defizit (nur Gesamtergebnis) |
| Ergebnis / Ist, Ansatz, Plan, Finanzplanung | 2025 Ergebnis, 2026 Ansatz, 2027 Plan, 2028–2030 Finanzplanung | |
| Mio. EUR, TEUR | in Texten und Grafiken | €, Mio. € (nur Einheitenschalter der Tabellen) |

## 3 Fakt und Bewertung

| # | Regel | Prüfung |
|---|---|---|
| 3.1 | Nachschlagewerk zeigt sichtbar nur Fakten mit Seitenbeleg. Muster, Faktencheck, Einschätzung der KI und Einstufungen stehen eingeklappt unter „Einordnung (Auswertung)“. | ✓M |
| 3.2 | Kennzeichen überall gleich: Fakt ohne Zusatz · [R] Rechnung · [E] Einstufung · [M] Modellrechnung · [KI] Einschätzung der KI · [Muster] Hinweis nach E-011. | Sicht |
| 3.3 | Zahlen in ganzen Sätzen, keine Pfeilketten. | ✓M |
| 3.4 | Jede Zahl mit Seitenbeleg (Link) oder Verweis auf die Auswertung mit Beleg. | Sicht, P |
| 3.5 | Zahlen in Texten und Grafiken stammen aus der geprüften Auswertung bzw. aus `daten.json`; keine neuen Rechnungen im Atlas ohne [R]. | P |

## 4 Grafiken

| # | Regel |
|---|---|
| 4.1 | Grafiktyp frei, passend zur Aussage: Säulen für Jahre, waagerechte Balken für Vergleiche und Veränderungen, Linien für lange Reihen, Balken mit Vorzeichen für „woher kommt die Veränderung“. |
| 4.2 | Titel sagt, was gezeigt wird; Zeile darunter: Einheit und Abgrenzung; unten: Quelle mit Beleg. |
| 4.3 | Säulen je Jahr mit einer Reihe (Christian, 04.12.2026): Ist kräftig grau (`--ist`), Plan 2027 voll in der Akzentfarbe, übrige Planjahre (Ansatz 2026, Finanzplanung) hell schraffiert; die Legende nennt die drei Arten. Mehrere Reihen: Ist voll, Plan schraffiert. Linien: Plan hohle Punkte und gestrichelt. |
| 4.4 | Farblogik wie in Abschnitt 5; Bezugsreihen (Soll, Plan) grau. |
| 4.5 | Grafiken lesbar im hellen und dunklen Modus und auf dem Handy (keine Bilder mit festem weißem Hintergrund). |
| 4.6 | **Vorzeichen** (Christian, 04.12.2026): Das Vorzeichen gehört zu der Größe, die im Text bzw. im Untertitel der Grafik genannt ist, und ist in Text und Grafik einer Seite dasselbe. Zuschussbedarf (nur wenn 2026 und 2027 Zuschussbedarf): + = mehr Zuschussbedarf. Ergebnis (Überschuss oder drehendes Ergebnis, gemischte Listen): + = besser. Posten (z. B. Anlage 2): + = mehr Ertrag bzw. Aufwand. Die Farbe zeigt immer die Wirkung: blau günstiger, orange ungünstiger. Jede Grafik mit Vorzeichen nennt die Größe im Untertitel („Veränderung des …“). Keine doppelte Verneinung („weniger … −2,4“). ✓M: Produktnummern mit Vorzeichen in der Kurzfassung (2026 bis 2027) haben dasselbe Vorzeichen wie in der Grafik. |
| 4.7 | **Reihenfolge nach Wirkung** (Christian, 04.12.2026): In Grafiken mit Veränderungen und Rangfolgen steht oben die größte Belastung für den Kreishaushalt (orange), unten die größte Entlastung (blau). Bei Erträgen gilt das sinngemäß: eine Mindereinnahme ist eine Belastung und steht oben, eine Mehreinnahme ist eine Entlastung und steht unten. Ausgewählt werden die größten Beträge, sortiert nach Wirkung. Die Balken gehen von einer Mittellinie aus. **Richtung = Veränderung des genannten Betrags** (steigt → rechts, sinkt → links), **Farbe = Wirkung** (orange belastet, blau entlastet). Mehr Aufwand: rechts, orange. Mehr Einnahmen: rechts, blau. Weniger Einnahmen: links, orange (Christian, 04.12. 11:05). Kopfzeile „← sinkt | steigt →“. Die Regel gilt auch für Tabellen und Listen mit Veränderungen in Nachschlagewerk und Auswertungen (Jahresvergleich, Konten im Steckbrief, Kreisumlage-Zerlegung, Jugendhilfe Menge/Preis, Stellenänderungen): sortiert nach Wirkung, größte Belastung oben. Tabellen, die nach Produkt- oder Blockordnung gegliedert sind (z. B. Pflicht/freiwillig), bleiben in dieser Ordnung. Prüfskript: Reihenfolge und Richtung je Rangfolge-Grafik. ✓M |
| 4.8 | **Baustein „Wer zahlt mit?“** (Christian, 04.12.2026 11:08): Jede Auswertung und jede Nachschlage-Seite für Produkt, Amt, Teilhaushalt und Gesamtplan hat einen eigenen Abschnitt „Wer zahlt mit?“ mit Einführung, Kernaussage (Deckungsquote 2027, Geldgeber, Entwicklung bis 2030, Auffälligkeit [Muster] bei deutlich sinkenden Mitteln von Bund und Land) und Grafik. Begriffe überall gleich: **Deckungsquote** = Erträge von anderen ÷ ordentliche Aufwendungen [R]; **Eigenanteil** = Aufwendungen minus Erträge. Allgemeine Deckungsmittel (Produkt 61111) zählen nicht als Mitfinanzierung. Geldgeber je Konto: Einstufung [E] in `analysen/gegenfinanzierung/GELDGEBER_KONTEN.md` (von T5 geprüft). Erträge ohne Geldgeber (Auflösung von Sonderposten, Bewertungsbuchungen) und Zins- und Finanzerträge zählen nicht zur Deckungsquote. Durchgeleitete Landesmittel nennt die Kernaussage gesondert. Die Entwicklung bis 2030 wird immer gegenüber 2027 beschrieben. Farben: Geld von anderen in Blautönen, Eigenanteil orange. Quelle nur HH 2027; wo der Plan keine Förderung nennt, steht „nicht ausgewiesen“. Prüfskript: Abschnitt vorhanden, Deckungsquote zwischen 0 und 100 % in den Säulen. ✓M |
| 4.9 | **Querbudgets und Prüfungsseite nach Muster** (Christian, 04.12.2026 11:17): Reiter Querbudgets mit „Worum es geht“, „Auf einen Blick“ und zwei Grafiken (Zuschussbedarf je Querbudget 2027, Veränderung 2026→2027 nach Regel 4.7); jedes Querbudget aufgeklappt mit eigenem „Auf einen Blick“ und Grafik 2025–2027. Werte aus den Budgettabellen im Vorbericht S. 37–43, 99-2/99-3 aus den Sachkonten [R]. Seiten ohne Kernaussage und Grafik sind nur noch Einstiegs- und Hilfeseiten (Start, Alle Auswertungen, Hilfe). ✓M |
| 4.10 | **Reiter „Stellenplan“** (Christian, 04.12.2026 11:30): Im Nachschlagewerk steht der Stellenplan als eigener Reiter nach dem Muster (Worum es geht, Auf einen Blick, Stellen je Teilhaushalt, Veränderung je Produkt). Werte wie gedruckt (S. 126–137, Anlage S. 278–280); Summen je Teilhaushalt, Amt und Produkt sind Rechnung [R]. Veränderungsgrafik in Stellen, Art „stellen“: + = mehr Stellen, Farbe nach Wirkung (mehr Stellen = mehr Personalaufwand = orange). Die Stellen-Tabellen auf Amts- und Teilhaushaltsseiten verweisen auf den Reiter. |

## 5 Farblogik (geltend; Vorschlag zur Weiterentwicklung in `FARBKONZEPT_VORSCHLAG.md`)

| Farbe | Bedeutung |
|---|---|
| Blau (`--gut`) | günstig für den Kreishaushalt bzw. Standardfarbe einer Reihe |
| Orange (`--schlecht`) | ungünstig für den Kreishaushalt (mehr Zuschussbedarf, Fehlbetrag) |
| Grau (`--muted`) | Bezugsreihe, neutral, nicht gestaltbar |
| Petrol (`--accent`) | Ergebnis, Summe, Navigation, Plan 2027 in Jahres-Säulen |
| Grau kräftig (`--ist`) | Ist-Jahre in Jahres-Säulen |

## 6 Ablauf bei Änderungen

1. Seite nach Abschnitt 1–5 bauen, `node tests/atlas_konsistenz.js` gegen einen lokalen Server laufen lassen
   (`ATLAS_URL=http://127.0.0.1:8765/index.html`, Ordner mit index.html, daten.json, seiten.json, berichte.json).
2. Befunde beheben oder im PR begründen.
3. P prüft Zahlen und Checkliste, erst dann Merge; T2 veröffentlicht.
