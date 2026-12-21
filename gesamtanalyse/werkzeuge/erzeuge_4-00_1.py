# Erzeugt 0_einleitung/4_leitlinien/grafiken/4-00_1.svg (Leitlinien „was“ und Steuerung „wie“; Schema, keine Zahlen, Einstufung [E]).
# Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/werkzeuge/erzeuge_4-00_1.py [zielpfad]
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafik import Svg, TEXT, GEDAEMPFT, IST_HELL, GUT, GUT_HELL, RASTER

SCHRITTE = [  # Reihenfolge der Leitlinien (4-01)
    ("1  Aufwand senken", "Aufgaben, Standards, Personal nach Bedarf"),
    ("2  Entgelte anpassen", "Kosten decken, bevor Umlage steigt"),
    ("3  zuletzt die Kreisumlage", "nachrangig und rechtlich begrenzt"),
]
EBENEN = [  # Steuerung (4-01)
    ("Kreistag", "beschließt Ziel und Maßnahmen, drei Berichte im Jahr"),
    ("Landrat", "Eckwerte je Dezernat, Zahlen monatlich"),
    ("Dezernenten", "Gespräch mit jedem Amt im Quartal"),
    ("Amtsleiter", "Budget, Abweichung früh mit Vorschlag"),
]
B, H = 760, 310
svg = Svg("Was zu tun ist und wie es gesteuert wird",
          "Schema in zwei Spalten. Links die Leitlinien in ihrer Reihenfolge: Aufwand senken, Entgelte anpassen, "
          "zuletzt Kreisumlage; darunter Leistungen mit Rechtsanspruch über Preis, Leistungsform und Dauer steuern. "
          "Rechts die Steuerung auf vier Ebenen: Kreistag, Landrat, Dezernenten, Amtsleiter; darunter ein Zahlenwerk "
          "und eine Maßnahmentabelle.", B, H)
# linke Spalte
svg.text(20, 26, "Was getan wird", 14, TEXT, w=600)
for i, (kopf, unter) in enumerate(SCHRITTE):
    y = 40 + i * 62
    svg.rect(20, y, 340, 50, GUT_HELL)
    svg.text(34, y + 21, kopf, 13, TEXT, w=600)
    svg.text(34, y + 39, unter, 11.5, GEDAEMPFT)
    if i < len(SCHRITTE) - 1:
        svg.linie(190, y + 50, 190, y + 62, GUT, breite=2)
svg.rect(20, 240, 340, 58, IST_HELL)
svg.text(34, 262, "Leistungen mit Rechtsanspruch", 13, TEXT, w=600)
svg.text(34, 282, "Anspruch bleibt; Preis, Form und Dauer steuern", 11.5, GEDAEMPFT)
# rechte Spalte
svg.text(400, 26, "Wie gesteuert wird", 14, TEXT, w=600)
for i, (ebene, aufgabe) in enumerate(EBENEN):
    y = 40 + i * 47
    svg.rect(400, y, 340, 40, IST_HELL)
    svg.text(414, y + 17, ebene, 13, TEXT, w=600)
    svg.text(414, y + 33, aufgabe, 11.5, GEDAEMPFT)
svg.linie(400, 232, 740, 232, RASTER)
svg.rect(400, 240, 340, 58, GUT_HELL)
svg.text(414, 262, "ein Zahlenwerk, eine Maßnahmentabelle", 13, TEXT, w=600)
svg.text(414, 282, "Betrag, Jahr, Verantwortlicher, Prüftermin", 11.5, GEDAEMPFT)
ziel = sys.argv[1] if len(sys.argv) > 1 else "gesamtanalyse/0_einleitung/4_leitlinien/grafiken/4-00_1.svg"
svg.schreibe(ziel)
