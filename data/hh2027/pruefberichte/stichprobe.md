# Unabhängige Stichprobe HH 2027 (Seed 20261209, 03.12.2026)

Werkzeug der Gegenprobe: poppler `pdftotext -layout` (Extraktion selbst: pdfplumber-Wortkoordinaten).
Geprüft wird je Wert, ob auf der Belegseite eine Zeile Merkmal (Sachkonto bzw. Zeilennummer/Bezeichnung)
und den Betrag im Druckbild enthält.

| Schicht | Grundgesamtheit | Stichprobe | bestätigt | nicht bestätigt |
|---|---:|---:|---:|---:|
| Sachkonto (Teilergebnis-/Teilfinanzplan) | 24.228 | 200 | 200 | 0 |
| Produkt-/Budget-/Gesamtzeile | 25.782 | 200 | 200 | 0 |
| Verpflichtungsermächtigung | 95 | 95 | 95 | 0 |
| Anlagen zum Vorbericht / Übersichten | 2.915 | 200 | 200 | 0 |
| Anl. 2 Änderungen zum Entwurf | 75 | 75 | 75 | 0 |
| Stellenplan | 4.874 | 200 | 200 | 0 |
| Kennzahlen (Produktblätter. Vorbericht) | 3.440 | 200 | 199 | 1 |
| Gemeinden (Anl. 3 Anh. 2) | 180 | 180 | 179 | 1 |
| **Summe** | | **1350** | **1348** | **2** |

Bei Plan-Zeilen (Sachkonto, Produkt/Budget/Gesamt) wird zusätzlich die Spalte geprüft: Der Betrag muss an
der Position seines Jahres unter den Zahlen der Druckzeile stehen (Ergebnis 2025, Ansatz 2026, Ansatz 2027,
Finanzplanung 2028–2030). Nur dann gilt er als bestätigt. Ebenso bei Kennzahlen (Spaltenfolge des Tabellenkopfs).
Stellenplan-Spalten (Soll 2027, Soll 2026, Ist 30.06.2026) sind zusätzlich über die Summenzeilen je Spalte
abgesichert (tests/test_plausibilitaet.py).

## Vollerhebung Anlagen zum Vorbericht

Jede Anlagenzeile mit Werten: Wertefolge (alle Jahre in Spaltenreihenfolge) muss im pdftotext-Text der Belegseite stehen.

| Anlage | Zeilen | bestätigt |
|---|---:|---:|
| Anl1_Zuschuesse | 106 | 106 |
| Anl2_Erhaltung | 162 | 162 |
| Anl3_Investitionen | 187 | 187 |
| Anl4_BeweglichesAV | 151 | 151 |
| Fraktionen | 5 | 5 |
| Ruecklagen | 6 | 6 |
| VE_Uebersicht | 25 | 25 |
| Verbindlichkeiten | 13 | 13 |


## Nicht bestätigte Werte (manuell nachzusehen)

| Schicht | Dokument | Seite | Merkmal | Bezeichnung | Jahr | Art | Wert |
|---|---|---:|---|---|---|---|---:|
| Kennzahlen (Produktblätter, Vorbericht) (Spalte/Jahr) | HH2027_T1 | 751 | None | Bescheide nach Landeswaldgesetz Sachsen-Anhalt | 2028 | Plan | 5.0 |
| Gemeinden (Anl. 3 Anh. 2) | HH2027_ANL3_ANH2 | 1 | None | Bad Lauchstädt | 2025 | Ist | 1530.4 |

Manuell nachgeprüft (Stand der Erstellung):
- S. 751 „Bescheide nach Landeswaldgesetz“: Werte 4 / 5 / 5 / 5 / 5 / 5 stehen so im Druck; die Bezeichnung ist
  auf zwei Zeilen umbrochen, daher findet die automatische Zeilensuche die Spaltenfolge nicht. Wert korrekt.
- Anl. 3 Anh. 2 Bad Lauchstädt 2025: Druckbild „1.530.4“ (Druckfehler der Quelle, als 1.530,4 TEUR gelesen,
  in der Tabelle pruefung als Befund dokumentiert).
