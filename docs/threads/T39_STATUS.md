# T39 – Status: Vergleichsdaten Mansfeld-Südharz 2026

Stand 23.12.2026. Auftrag: genehmigten Haushalt 2026 beschaffen und als eigene Datenbank aufbauen, ohne Bewertung.

## Ergebnis
- `analysen/vergleichskreise/msh/vergleich_msh.sqlite`: alle 133 Produkte mit Konten, Gesamtpläne, Investitionen, Stellenplan, 997 Kennzahlenwerte, Vorbericht und Genehmigungsverfügung als Text, Zuordnung zu Saalekreis-Produkten.
- Prüfung: `analysen/vergleichskreise/msh/PRUEFBERICHT.md`. Fassungen und Eigenheiten: `analysen/vergleichskreise/msh/README.md`.

## Offen
| Punkt | Wer |
|---|---|
| Haushaltskonsolidierungskonzept, 1. Fortschreibung 2026–2034 (KT 115-11/2026) fehlt | T34 lädt über Chrome |
| Ausnahmen prüfen: 312101 (nur Konto 546100), 363401 gegen Summe 36341–36343, Asylprodukte als Summe | P |
| Wohngeld: ob kreisangehörige Städte eigene Wohngeldstellen haben | offen |
| Teilfinanzplan B, Anlage zum Stellenplan (S. 61–64), Wirtschaftspläne nicht erfasst | T39 bei Bedarf |

## Befunde für andere
- `baue_db.py`: Hat ein Produkt im Finanzplan keine gedruckten Zeilen 24, 28 und 30, legt eine Änderung mit `alt_eur = 0` dort Werte an, die nur die Änderung enthalten. Hier umgangen, indem `alt_eur` leer bleibt (T38).
- FA-7-2026 (Blitzumfrage Landkreistag) im Ratsinfo Mansfeld-Südharz enthält Haushaltsdaten 2026 aller Landkreise (T38, T40).
