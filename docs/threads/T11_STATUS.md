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
