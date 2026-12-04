# Farbkonzept Haushaltsatlas – Vorschlag (nicht umgesetzt)

Stand 04.12.2026, T11. Auftrag Christian: „Denke über ein sinnvolles Farbkonzept nach. Gut/neutral/schlecht etc.
Grundsätzlich ist es im Augenblick OK.“ Das heutige Schema bleibt, bis Christian entscheidet.

## Heute

Blau steht für „günstig für den Kreishaushalt“ und ist zugleich die Standardfarbe jeder Reihe. Orange steht für
„ungünstig“. Grau steht für Bezugsreihen. Dadurch ist nicht immer klar, ob Blau eine Wertung ist. Ein Beispiel: Der
Zuschussbedarf je Amt ist blau, obwohl Zuschussbedarf nicht „günstig“ ist.

## Vorschlag: vier Bedeutungen, eine Regel

| Bedeutung | Farbe | wofür |
|---|---|---|
| **neutral** | Petrol (Akzentfarbe des Atlas) | Mengen und Bestände ohne Richtung: Zuschussbedarf, Erträge, Stellen, Beträge je Gemeinde. Standard im Nachschlagewerk. |
| **günstig** | Blau | nur dort, wo eine Richtung die Aussage ist: weniger Zuschussbedarf, besser als geplant, mehr Ertrag. |
| **ungünstig** | Orange | dasselbe in die andere Richtung: mehr Zuschussbedarf, Fehlbetrag, schlechter als geplant. |
| **Bezug** | Grau | Soll, Plan als Vergleich, nicht gestaltbare Teile, Summen „zusammen“. |

Regel: **Eine Grafik wertet nur, wenn ihre Aussage eine Richtung ist.** Bestände sind neutral, Veränderungen und
Plan-Ist-Vergleiche dürfen blau/orange sein. Plan und Ist werden über die Form unterschieden (schraffiert bzw. hohl),
nie über die Farbe. Blau und Orange bleiben, weil sie auch bei Rot-Grün-Schwäche unterscheidbar sind.

## Was sich dadurch ändern würde

1. Grafiken mit Beständen (Zuschussbedarf eines Amts, je Teilhaushalt, je Gemeinde, Stellen) werden petrol statt blau.
2. Veränderungsgrafiken („Was sich 2027 gegenüber 2026 ändert“, Änderungen zum Entwurf, Leuna-Schaubild) bleiben blau/orange.
3. Verlaufskurven in den Tabellen des Nachschlagewerks: zwei Möglichkeiten zur Wahl.
   a) Sie bleiben blau/orange wie heute (Christians Wunsch vom 03.12.).
   b) Sie werden neutral grau, und die Wertung steht nur in den Auswertungen. Das wäre die strengere Trennung von Fakt und Bewertung.
4. Technisch: drei Farbvariablen (`--neutral`, `--gut`, `--schlecht`) und eine Helferfunktion für die Richtung, damit
   jede neue Grafik automatisch dieselbe Logik nutzt.

Aufwand: klein (rund eine Stunde), kein Eingriff in Zahlen.
