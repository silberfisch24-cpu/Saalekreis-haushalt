# Erzeugt 0_einleitung/3_handlungsrahmen/grafiken/3-00_1.svg (Prüfliste Mindestanforderungen aus 3-01, Ampel = Bewertung [E]).
# Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/werkzeuge/erzeuge_3-00_1.py [zielpfad]
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafik import Svg, TEXT, GEDAEMPFT, AMPEL, IST_HELL

PUNKTE = [  # Anforderung, Ampel, Stand kurz (Quelle: 3-01 Prüfliste)
    ("Konzept, sobald der Ausgleich verfehlt wird", "rot", "kommt erst mit dem Haushalt 2028"),
    ("Ausgleichsjahr fest genannt", "rot", "kein Jahr genannt"),
    ("Maßnahmen je Produkt mit Betrag", "rot", "seit 2020 nur Ziel, nichts beziffert"),
    ("Beschluss durch den Kreistag", "rot", "kein Beschluss"),
    ("Aufgaben- und Produktkritik", "gelb", "Einstufung ja, Kritik nicht veröffentlicht"),
    ("Personal nach Bedarf", "gelb", "Untersuchung angekündigt, verschoben"),
    ("Entgelte vor Umlage", "rot", "keine Prüfung dokumentiert"),
    ("Kosten- und Leistungsrechnung", "gelb", "Kennzahlen ja, Controlling „freiwillig“"),
    ("Berichte an den Kreistag", "rot", "Kette endet beim Amt für Finanzwesen"),
    ("Zeitnahe Jahresabschlüsse", "grün", "bis 2024 vorhanden, 2025 im Verfahren"),
]
B, ZH, Y0 = 760, 26, 20
H = Y0 + len(PUNKTE) * ZH + 62
svg = Svg("Von zehn Mindestanforderungen erfüllt der Saalekreis eine weitgehend",
          "Prüfliste: zehn Mindestanforderungen an ein Konsolidierungskonzept nach Gesetz und Land, je mit Ampel "
          "für den Stand des Saalekreises (1 grün, 3 gelb, 6 rot). Eigene Bewertung.", B, H)
for i, (text, ampel, stand) in enumerate(PUNKTE):
    y = Y0 + i * ZH
    if i % 2 == 0:
        svg.rect(10, y, B - 20, ZH, IST_HELL, rx=0)
    svg.punkt(30, y + ZH / 2, AMPEL[ampel], r=7)
    svg.text(48, y + 17, f"{i + 1}. {text}", 12.5, TEXT)
    svg.text(390, y + 17, stand, 12, GEDAEMPFT)
svg.quelle("Eigene Bewertung [E]: grün erfüllt, gelb teilweise, rot nicht erfüllt oder nicht belegt.",
           "Grundlage: § 100 KVG LSA, §§ 20, 26 KomHVO, MI-Hinweise HKK; Stand Haushaltsplan 2027, Genehmigung 2026.")
ziel = sys.argv[1] if len(sys.argv) > 1 else "gesamtanalyse/0_einleitung/3_handlungsrahmen/grafiken/3-00_1.svg"
svg.schreibe(ziel)
