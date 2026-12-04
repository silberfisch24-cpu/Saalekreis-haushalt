# Konsistenz-Checkliste Haushaltsatlas

Stand 04.12.2026 (T11, Vorgaben Christian vom 04.12.2026, Runde 3: Reiter in drei Stufen, Jahresfarben). Jede neue oder geänderte Seite wird gegen diese Liste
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
| 1.9 | Reiter in drei Stufen: Stufe 1 die zwei Teile, Stufe 2 die Reiter des aktiven Teils (beide in der Kopfzeile; ab Tablet bleiben sie beim Scrollen stehen, auf dem Handy scrollt die Kopfzeile bewusst mit, damit mehr Platz für den Inhalt bleibt). Stufe 3 unter der Kopfzeile, scrollt mit weg: Unterseiten (Teilhaushalte, Ämter, Querbudgets) oder Sprungleiste ab vier Abschnitten. Einträge höchstens zwei Wörter, voller Titel im Tooltip, aktiver Eintrag markiert, auf dem Handy Auswahlliste. Neue Seite: Eintrag in `NAV2`, bei langen Seiten Sprungziele in `SPRUNG`. Kopfzeile auf dem Tablet höchstens 130 px. | ✓M |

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
