# Erzeugt 0_einleitung/4_leitlinien/grafiken/4-00_1.svg (Wer verlangt was; Einstufung [E], keine Zahlen).
# Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/werkzeuge/erzeuge_4-00_1.py [zielpfad]
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafik import Svg, TEXT, GEDAEMPFT, IST_HELL, RASTER, IST

SPALTEN = [["Konzept mit", "Ausgleichsjahr"], ["bezifferte", "Maßnahmen"], ["Beschluss", "des Kreistags"], ["Bericht und", "Kontrolle"]]
ZEILEN = [  # Stufe, Stelle, je Spalte zwei Zeilen
    ("muss", "Gesetz", "KVG LSA, KomHVO",
     [["Pflicht bei Fehlbetrag,", "Ausgleich bis 5. Jahr"], ["verbindlich, keine", "bloßen Prüfaufträge"],
      ["spätestens mit der", "Haushaltssatzung"], ["Kreistag mehrmals", "im Jahr unterrichten"]]),
    ("wird erwartet", "Land", "Ministerium, LVwA, LRH",
     [["früh, solange", "Rücklagen reichen"], ["Aufgabenkritik,", "Personal nach Bedarf"],
      ["Sperre mit Ziel", "in Euro (Landrat)"], ["Umsetzungsbericht,", "Berichte zur Sperre"]]),
    ("bewährt anderswo", "Praxis", "Kreise, Rechnungshöfe",
     [["fester Pfad, Konzept", "vor dem Konzept"], ["Tabelle mit Betrag", "und Verantwortlichem"],
      ["Grundsatzbeschluss,", "große Mehrheit"], ["3 Berichte im Jahr", "mit Prognose"]]),
]
B, H = 760, 345
X0, XS, SW = 20, 175, 146
Y0, ZH = 66, 78
svg = Svg("Je verbindlicher die Stelle, desto klarer die Forderung nach Konzept, Zahl, Beschluss und Bericht",
          "Matrix: drei Verbindlichkeitsstufen (Gesetz, Land, Praxis anderswo) mal vier Forderungen "
          "(Konzept mit Ausgleichsjahr, bezifferte Maßnahmen, Beschluss des Kreistags, Bericht und Kontrolle). Einstufung T23.",
          B, H)
for j, (s1, s2) in enumerate(SPALTEN):
    svg.text(XS + j * SW, Y0 - 28, s1, 12, TEXT, w=600)
    svg.text(XS + j * SW, Y0 - 12, s2, 12, TEXT, w=600)
for i, (stufe, stelle, wer, zellen) in enumerate(ZEILEN):
    y = Y0 + i * ZH
    if i % 2 == 0:
        svg.rect(10, y, B - 20, ZH - 4, IST_HELL, rx=0)
    svg.text(X0 + 8, y + 24, stufe, 14, TEXT, w=600)
    svg.text(X0 + 8, y + 43, stelle, 12, IST)
    svg.text(X0 + 8, y + 60, wer, 11, GEDAEMPFT)
    for j, (z1, z2) in enumerate(zellen):
        svg.text(XS + j * SW, y + 30, z1, 11.5, TEXT)
        svg.text(XS + j * SW, y + 48, z2, 11.5, TEXT)
svg.linie(10, Y0 + 3 * ZH + 4, B - 10, Y0 + 3 * ZH + 4, RASTER)
svg.quelle("Einstufung [E] T23. Gesetz: §§ 98–100 KVG LSA, § 26 KomHVO. Land: MI-Hinweise HKK 2024/2026,",
           "LVwA-Genehmigungen 2024–2026, LRH-Jahresberichte. Praxis: Hessen, Steglitz-Zehlendorf, Limburg-Weilburg u. a.")
ziel = sys.argv[1] if len(sys.argv) > 1 else "gesamtanalyse/0_einleitung/4_leitlinien/grafiken/4-00_1.svg"
svg.schreibe(ziel)
