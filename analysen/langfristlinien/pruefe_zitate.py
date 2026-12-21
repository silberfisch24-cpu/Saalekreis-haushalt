"""T15: prüft, ob jedes Zitat aus zitate.csv wörtlich auf der genannten Seite der Textsammlung steht.

Vergleich nach Normalisierung: Silbentrennung am Zeilenende entfernt, Aufzählungszeichen der Symbolschrift entfernt, Leerraum zusammengefasst.
Aufruf: python3 -I analysen/langfristlinien/pruefe_zitate.py
"""
import csv, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOK = {"HH2020_HP": "2020_Beschluss_HH-Plan.pdf", "HH2021_T1": "2021_Beschluss_HH-Plan_Teil-I.pdf",
       "HH2022_HP": "2022_Beschluss_HH-Plan.pdf", "HH2023_HP": "2023_Beschluss_HH-Plan.pdf",
       "HH2024_KF": "2024_Beschluss_HH-Plan_Kurzfassung.pdf",
       "HH2024_HP": "2024_Beschluss_HH-Plan_Teil-I-II_vollstaendig.pdf", "HH2025_T1": "2025_Beschluss_HH-Plan_Teil-I.pdf",
       "HH2026_T1": "2026_Beschluss_HH-Plan_Teil-I.pdf",
       "HH2026_ANL3": "2026_Beschluss_Anl3_Abwaegung-Kreisumlage.pdf", "HH2027_T1": "2027_Vorlage_HH-Plan_Teil-I.pdf",
       "HH2020_NT1": "2020_NT1_Haushaltsplan.pdf", "HH2022_NT1": "2022_NT1_HH-Plan_Lesefassung.pdf",
       "HH2025_NT1": "2025_NT1_HH-Plan_Lesefassung.pdf", "HH2026_NT1": "2026_NT1_HH-Plan_Lesefassung.pdf"}

def norm(t):
    t = re.sub(r"[\uf000-\uf8ff•]", " ", t)  # Aufzählungszeichen/Pfeile (Symbolschrift)
    t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)
    return re.sub(r"\s+", " ", t).strip()

def main():
    seiten = {}
    for y in range(2020, 2028):
        for l in open(ROOT / f"data/texte/texte_{y}.jsonl", encoding="utf-8"):
            d = json.loads(l)
            k = (d["quelle_pdf"], d["seite"])
            seiten[k] = seiten.get(k, "") + "\n" + d["text"]
    seiten = {k: norm(v) for k, v in seiten.items()}
    ok = fehl = 0
    zeilen = []
    for z in csv.DictReader(open(ROOT / "analysen/langfristlinien/zitate.csv", encoding="utf-8"), delimiter=";"):
        pdf, s, q = DOK[z["dokument_id"]], int(z["seite"]), norm(z["zitat"])
        if q in seiten.get((pdf, s), ""):
            ok += 1; zeilen.append(f"OK   {z['id']} {z['dokument_id']} S. {s}")
        else:
            fehl += 1
            andere = [str(k[1]) for k, v in seiten.items() if k[0] == pdf and q in v]
            zeilen.append(f"FEHL {z['id']} {z['dokument_id']} S. {s} – gefunden auf S. {', '.join(andere) or '–'}")
    (ROOT / "analysen/langfristlinien/out").mkdir(exist_ok=True)
    (ROOT / "analysen/langfristlinien/out/zitatpruefung.txt").write_text(
        "\n".join(zeilen) + f"\n\n{ok} gefunden, {fehl} nicht auf der genannten Seite\n", encoding="utf-8")
    print(f"{ok} gefunden, {fehl} fehlen"); [print(x) for x in zeilen if x.startswith("FEHL")]

if __name__ == "__main__":
    main()
