"""Ergebnis- und Finanzpläne der Haushaltspläne 2020–2023 (älteres SASKIA-Druckbild) → CSV.

Nutzt unverändert den Parser scripts/extract_plaene.py (gleiche Spalten, gleiche Konventionen wie 2024–2027).
Einzige Anpassung an das ältere Druckbild: Die Seiten des Gesamtergebnis- und Gesamtfinanzplans tragen keine
zusammenhängende Überschrift „Ergebnisplan/Finanzplan Haushaltsjahr JJJJ“ (Folgeseiten gar keine, 2020 steht
„1000 Landkreis Saalekreis“ dazwischen). Erkannt werden sie am Spaltenkopf „Ertrags- und Aufwandsarten“ bzw.
„Einzahlungs- und Auszahlungsarten“ (ohne „Teilergebnisplan“/„Teilfinanzplan“) und vor dem Parsen mit einer
unsichtbaren Kopfzeile „<Plan> Haushaltsjahr <planjahr>“ markiert (nur im Speicher, keine Änderung der PDFs oder des Caches).

Aufruf: python3 -I scripts/extract_vorjahre.py <pdf> <dokument_id> <out.csv> <planjahr>
"""
import csv, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import extract_plaene as ep  # noqa: E402
from hhlib import words as _words, line_text  # noqa: E402


def words_mit_kopf(planjahr):
    def w(pdf):
        allw = _words(pdf)
        out = []
        for ws in allw:
            kopf = line_text(ws[:80])
            kind, _ = ep.page_kind(ws) if ws else (None, None)
            plan = None
            if not kind and "Teilergebnisplan" not in kopf and "Teilfinanzplan" not in kopf:
                if "Einzahlungs- und" in kopf and "Auszahlungsarten" in kopf:
                    plan = "Finanzplan"
                elif "Ertrags- und" in kopf and "Aufwandsarten" in kopf:
                    plan = "Ergebnisplan"
            if plan:
                ws = [[plan, 0, 1, -20, -15], ["Haushaltsjahr", 2, 3, -20, -15],
                      [str(planjahr), 4, 5, -20, -15]] + ws
            out.append(ws)
        return out
    return w


def sonstige_finanzierung(pdf, anchors):
    """Gesamtfinanzplan 2021: Zeile 25/26 sind im Druck zweigeteilt (Kredite | darunter eigene Wertezeile
    „sonstige Ein-/Auszahlungen aus Finanzierungstätigkeit“). Der Parser übernimmt nur die erste Wertezeile;
    hier wird die zweite addiert, damit Zeile 25/26 dem Satzungsbetrag (§ 1 Nr. 2 e/f) entsprechen."""
    from hhlib import lines, is_num, to_num
    allw = words_mit_kopf(0)(pdf)
    for a in anchors:
        plan, ebene, budget, produkt, hj = a["ctx"]
        if not (plan == "Finanzplan" and ebene == "gesamt" and a["typ"] == "zeile" and a["nr"] in (25, 26)):
            continue
        art = "Einzahlungen" if a["nr"] == 25 else "Auszahlungen"
        lns = lines(allw[a["seite"] - 1])
        for i, (top, l) in enumerate(lns):
            t = line_text(l)
            if t.startswith(f"sonstige {art} aus") and l[0][1] < 80 and i + 1 < len(lns):
                nums = [w for w in lns[i + 1][1] if is_num(w[0])]
                if len(nums) == 6 and all(c in a["vals"] for c in range(1, 7)):
                    for c, w in enumerate(nums, start=1):
                        a["vals"][c] = round(a["vals"][c] + to_num(w[0]), 2)
                    a["label"] = re.sub(r"(,?\s*sonstige \w+ aus)+\s*$", "", a["label"]).strip() + \
                        f", sonstige {art} aus Finanzierungstätigkeit (Summe zweier Druckzeilen)"


# Einzelkorrekturen mit Begründung (Druckbild beschädigt); werden im Ergebnis als eigene Position kenntlich gemacht
KORREKTUREN = {
    # Gesamtfinanzplan 2021 S. 109, Zeile 27, Sp. 6 (2024): Ziffern „00“ von der Seitenzahl überdeckt („272.6“ + „0“).
    # Wert = Zeile 25 − Zeile 26 (3.972.600 − 3.700.000) = 272.600 (gerechnet, im Druck nur teilweise lesbar)
    ("HH2021_T1", "Finanzplan", 27, 6): 272600.0,
}


if __name__ == "__main__":
    pdf, dok, out, planjahr = sys.argv[1:5]
    ep.words = words_mit_kopf(int(planjahr))
    anchors = ep.parse(pdf, dok)
    sonstige_finanzierung(pdf, anchors)
    for a in anchors:
        plan, ebene, *_ = a["ctx"]
        if ebene == "gesamt" and a["typ"] == "zeile":
            for (d, p, z, c), v in KORREKTUREN.items():
                if d == dok and p == plan and z == a["nr"]:
                    a["vals"][c] = v
                    a["label"] = re.sub(r"\s*[\d.]+$", "", a["label"]) + \
                        f" Finanzierungstätigkeit [Sp. {c} korrigiert: Druck beschädigt, Wert = Zeile 25 − Zeile 26]"
    n = 0
    with open(out, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=ep.FIELDS)
        wr.writeheader()
        for r in ep.rows(anchors, dok):
            wr.writerow(r)
            n += 1
    print(f"{out}: {n} Werte aus {len(anchors)} Zeilen")
