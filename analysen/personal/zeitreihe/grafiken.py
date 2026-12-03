"""Statische SVG-Grafiken zur Stellen-Zeitreihe (für BERICHT_ZEITREIHE.md). Aufruf aus dem Repo-Root:
python3 -I analysen/personal/zeitreihe/grafiken.py"""
import csv
from pathlib import Path

HIER = Path(__file__).resolve().parent
E = HIER / "ergebnis"
G = HIER / "grafiken"
G.mkdir(exist_ok=True)
BLAU, ORANGE, GRAU, TEXT, TEXT2, GRID = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666", "#e6e6e6"
FONT = 'font-family="Helvetica, Arial, sans-serif"'


def de(x, nk=0):
    s = f"{x:,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def svg(w, h, body, titel, quelle):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONT}>'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>'
            f'<text x="16" y="26" font-size="16" font-weight="bold" fill="{TEXT}">{titel}</text>'
            + body +
            "".join(f'<text x="16" y="{h-10-14*(len(quelle.split("|"))-1-i)}" font-size="11" fill="{TEXT2}">{q.strip()}</text>' for i, q in enumerate(quelle.split("|"))) + '</svg>')


def linien():
    rows = list(csv.DictReader(open(E / "stellen_gesamt_lang.csv"), delimiter=";"))
    soll = [(int(r["jahr"]), float(r["dauerstellen"])) for r in rows if r.get("dauerstellen")]
    ist = [(int(r["jahr"]) - 1, float(r["ist_30_06_vj"])) for r in rows if r.get("ist_30_06_vj")]  # Stichtag 30.06. Vorjahr
    W, H, L, R, T, B = 720, 390, 60, 150, 60, 70
    x0, x1, y0, y1 = 2017, 2027, 790, 1040
    X = lambda j: L + (j - x0) / (x1 - x0) * (W - L - R)
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    b = ""
    for v in range(800, 1041, 40):
        b += f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/>'
        b += f'<text x="{L-8}" y="{Y(v)+4:.1f}" font-size="11" fill="{TEXT2}" text-anchor="end">{de(v)}</text>'
    for j in range(x0, x1 + 1):
        b += f'<text x="{X(j):.1f}" y="{H-B+18}" font-size="11" fill="{TEXT2}" text-anchor="middle">{j}</text>'
    for serie, farbe, name in ((soll, BLAU, "Soll Dauerstellen"), (ist, ORANGE, "Besetzt am 30.06.")):
        pts = " ".join(f"{X(j):.1f},{Y(v):.1f}" for j, v in serie)
        b += f'<polyline points="{pts}" fill="none" stroke="{farbe}" stroke-width="2"/>'
        for j, v in serie:
            b += f'<circle cx="{X(j):.1f}" cy="{Y(v):.1f}" r="4" fill="{farbe}" stroke="#fff" stroke-width="2"/>'
        j, v = serie[-1]
        b += f'<text x="{X(j)+10:.1f}" y="{Y(v)+4:.1f}" font-size="12" fill="{TEXT}">{name} {de(v,1)}</text>'
        j, v = serie[0]
        b += f'<text x="{X(j)+8:.1f}" y="{Y(v)-10:.1f}" font-size="11" fill="{TEXT2}">{de(v,1)}</text>'
    b += f'<text x="16" y="44" font-size="12" fill="{TEXT2}">Stellen (Vollzeitäquivalente), Kernverwaltung und Sondervermögen</text>'
    return svg(W, H, b, "Stellen im Stellenplan und besetzte Stellen",
               "Quelle: Vorberichte 2022 (Textfassung, bis 2021), HH2025_T1 S. 33, HH2026_T1 S. 34, HH2027_T1 S. 38.|Soll = Dauerstellen des Haushaltsjahres, besetzt = Ist-Besetzung am 30.06. desselben Jahres.")


def hanteln():
    rows = [r for r in csv.DictReader(open(E / "stellen_amt_zeitreihe.csv"), delimiter=";")
            if r["einst_quote_2025_proz"] and r["einst_quote_2026_proz"] and float(r["soll_2025"] or 0) >= 5]
    rows.sort(key=lambda r: float(r["einst_quote_2026_proz"]))
    W, L, R, T, rowh = 720, 300, 40, 70, 24
    H = T + rowh * len(rows) + 64
    x0, x1 = 60, 100
    X = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R)
    b = ""
    for v in range(60, 101, 10):
        b += f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T-10}" y2="{H-59}" stroke="{GRID}"/>'
        b += f'<text x="{X(v):.1f}" y="{H-44}" font-size="11" fill="{TEXT2}" text-anchor="middle">{v} %</text>'
    for i, r in enumerate(rows):
        y = T + i * rowh + 8
        a, n = float(r["einst_quote_2025_proz"]), float(r["einst_quote_2026_proz"])
        name = r["amt_kz"] + " " + r["amt"]
        name = name if len(name) <= 44 else name[:43] + "…"
        b += f'<text x="{L-10}" y="{y+4}" font-size="11" fill="{TEXT}" text-anchor="end">{name}</text>'
        b += f'<line x1="{X(a):.1f}" x2="{X(n):.1f}" y1="{y}" y2="{y}" stroke="{GRAU}" stroke-width="2"/>'
        b += f'<circle cx="{X(a):.1f}" cy="{y}" r="4.5" fill="{GRAU}" stroke="#fff" stroke-width="2"/>'
        b += f'<circle cx="{X(n):.1f}" cy="{y}" r="5" fill="{BLAU}" stroke="#fff" stroke-width="2"/>'
    b += (f'<circle cx="24" cy="50" r="4.5" fill="{GRAU}"/><text x="34" y="54" font-size="12" fill="{TEXT}">30.06.2025</text>'
          f'<circle cx="124" cy="50" r="5" fill="{BLAU}"/><text x="134" y="54" font-size="12" fill="{TEXT}">30.06.2026</text>')
    return svg(W, H, b, "Besetzungsquote je Amt: besetzte Stellen zu Soll-Stellen",
               "Quelle: Teilstellenpläne HH2026_T1 S. 146–284 und HH2027_T1 S. 138–277; Ämter nach HH2027_T1 S. 15.|Nur Ämter ab 5 Stellen; Quote = Ist 30.06. zu Soll desselben Jahres; eigene Rechnung.")


def balken():
    rows = [r for r in csv.DictReader(open(E / "stellen_produkt_zeitreihe.csv"), delimiter=";")
            if r["einst_quote_2025_proz"] and r["einst_ausschoepfung_2025_proz"] and float(r["soll_2025"]) >= 3]
    gruppen = [("unter 80 %", 0, 80), ("80 bis 90 %", 80, 90), ("90 bis 95 %", 90, 95), ("95 bis 100 %", 95, 100.05), ("über 100 %", 100.05, 999)]
    daten = []
    for name, lo, hi in gruppen:
        g = [r for r in rows if lo <= float(r["einst_quote_2025_proz"]) < hi]
        A = sum(float(r["einst_pa_2025_ansatz_ohne_502100"]) for r in g)
        Eg = sum(float(r["einst_pa_2025_ergebnis_ohne_502100"]) for r in g)
        daten.append((name, len(g), 100 * Eg / A))
    W, H, L, R, T, B = 720, 375, 60, 30, 70, 85
    y0, y1 = 90, 110
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    bw = (W - L - R) / len(daten)
    b = f'<text x="16" y="44" font-size="12" fill="{TEXT2}">Ergebnis 2025 in % des Ansatzes 2025 (Linie = 100 %, darunter nicht verbraucht), nach Besetzungsquote am 30.06.2025</text>'
    for v in range(90, 111, 5):
        b += f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID if v != 100 else TEXT2}"/>'
        b += f'<text x="{L-8}" y="{Y(v)+4:.1f}" font-size="11" fill="{TEXT2}" text-anchor="end">{v} %</text>'
    for i, (name, n, v) in enumerate(daten):
        x = L + i * bw + bw * 0.2
        top, bot = min(Y(v), Y(100)), max(Y(v), Y(100))
        farbe = ORANGE if v < 100 else BLAU
        b += f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw*0.6:.1f}" height="{bot-top:.1f}" rx="2" fill="{farbe}"/>'
        ly = top - 6 if v >= 100 else bot + 15
        b += f'<text x="{x+bw*0.3:.1f}" y="{ly:.1f}" font-size="12" fill="{TEXT}" text-anchor="middle">{de(v,1)} %</text>'
        b += f'<text x="{x+bw*0.3:.1f}" y="{H-B+18}" font-size="11" fill="{TEXT}" text-anchor="middle">{name}</text>'
        b += f'<text x="{x+bw*0.3:.1f}" y="{H-B+32}" font-size="10" fill="{TEXT2}" text-anchor="middle">{n} Produkte</text>'
    return svg(W, H, b, "Ausschöpfung des Personalansatzes 2025 nach Besetzungsquote",
               "Quelle: HH2026_T1 (Ansatz 2025, Ist 30.06.2025), HH2027_T1 (Ergebnis 2025).|Ohne Sachkonto 502100; Produkte ab 3 Stellen; eigene Rechnung.")


def ausschoepfung_jahre():
    rows = [r for r in csv.DictReader(open(E / "personalbudget_lang.csv"), delimiter=";") if r["art"] == "einst_ausschoepfung_99-1_proz"]
    daten = [(r["jahr"], float(r["betrag_eur"])) for r in rows]
    W, H, L, R, T, B = 720, 360, 60, 30, 70, 70
    y0, y1 = 94, 101
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    bw = (W - L - R) / len(daten)
    b = f'<text x="16" y="44" font-size="12" fill="{TEXT2}">Ergebnis in % des Plans, Querbudget 99-1 Personal (Aufwendungen); Linie = 100 %</text>'
    for v in range(94, 102, 2):
        b += f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/>'
        b += f'<text x="{L-8}" y="{Y(v)+4:.1f}" font-size="11" fill="{TEXT2}" text-anchor="end">{v} %</text>'
    b += f'<line x1="{L}" x2="{W-R}" y1="{Y(100):.1f}" y2="{Y(100):.1f}" stroke="{TEXT2}"/>'
    for i, (j, v) in enumerate(daten):
        x = L + i * bw + bw * 0.2
        top, bot = Y(100), Y(v)
        b += f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw*0.6:.1f}" height="{bot-top:.1f}" rx="2" fill="{ORANGE}"/>'
        b += f'<text x="{x+bw*0.3:.1f}" y="{bot+15:.1f}" font-size="12" fill="{TEXT}" text-anchor="middle">{de(v,1)} %</text>'
        b += f'<text x="{x+bw*0.3:.1f}" y="{H-B+18}" font-size="11" fill="{TEXT}" text-anchor="middle">{j}</text>'
    return svg(W, H, b, "Personalbudget: Ergebnis unter Plan in jedem Jahr seit 2020",
               "Quelle: Vorberichte 2021–2023 (Textfassungen), HH2024_KF S. 32, JA2023 S. 54, JA2024 S. 57, HH2025_T1 S. 32, HH2027_T1 S. 37.|Eigene Rechnung.")


def fp_wandernd():
    rows = list(csv.DictReader(open(E / "finanzplanung_wandernd.csv"), delimiter=";"))
    pb = [r for r in csv.DictReader(open(E / "personalbudget_lang.csv"), delimiter=";") if r["art"] == "Ergebnis Zeile 10"]
    W, H, L, R, T, B = 720, 400, 60, 130, 60, 70
    x0, x1, y0, y1 = 2022, 2030, 58, 90
    X = lambda j: L + (j - x0) / (x1 - x0) * (W - L - R)
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    b = f'<text x="16" y="44" font-size="12" fill="{TEXT2}">Personalaufwendungen (Gesamtergebnisplan Zeile 10) in Mio. EUR, je Planjahrgang</text>'
    for v in range(60, 91, 5):
        b += f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/>'
        b += f'<text x="{L-8}" y="{Y(v)+4:.1f}" font-size="11" fill="{TEXT2}" text-anchor="end">{v}</text>'
    for j in range(x0, x1 + 1):
        b += f'<text x="{X(j):.1f}" y="{H-B+18}" font-size="11" fill="{TEXT2}" text-anchor="middle">{j}</text>'
    farben = {"HH2024_KF": "#9c9c9c", "HH2025_T1": "#00b894", "HH2026_T1": BLAU, "HH2027_T1": ORANGE}
    namen = {"HH2024_KF": "Plan 2024", "HH2025_T1": "Plan 2025", "HH2026_T1": "Plan 2026", "HH2027_T1": "Plan 2027"}
    for plan, farbe in farben.items():
        ser = [(int(r["zieljahr"]), float(r["personalaufwand_zeile10"]) / 1e6) for r in rows if r["plan"] == plan]
        pts = " ".join(f"{X(j):.1f},{Y(v):.1f}" for j, v in ser)
        b += f'<polyline points="{pts}" fill="none" stroke="{farbe}" stroke-width="2"/>'
        for j, v in ser:
            b += f'<circle cx="{X(j):.1f}" cy="{Y(v):.1f}" r="4" fill="{farbe}" stroke="#fff" stroke-width="2"/>'
        j, v = ser[-1]
        b += f'<text x="{X(j)+10:.1f}" y="{Y(v)+4:.1f}" font-size="12" fill="{TEXT}">{namen[plan]}</text>'
    erg = sorted((int(r["jahr"]), float(r["betrag_eur"]) / 1e6) for r in pb)
    pts = " ".join(f"{X(j):.1f},{Y(v):.1f}" for j, v in erg)
    b += f'<polyline points="{pts}" fill="none" stroke="{TEXT}" stroke-width="2" stroke-dasharray="5 4"/>'
    for j, v in erg:
        b += f'<rect x="{X(j)-4:.1f}" y="{Y(v)-4:.1f}" width="8" height="8" fill="{TEXT}"/>'
    j, v = erg[-1]
    b += f'<text x="{X(j)+10:.1f}" y="{Y(v)+16:.1f}" font-size="12" fill="{TEXT}">Ergebnis</text>'
    return svg(W, H, b, "Wandernde Finanzplanung beim Personalaufwand",
               "Quelle: Gesamtergebnispläne HH2024_KF S. 116, HH2025_T1 S. 122, HH2026_T1 S. 128, HH2027_T1 S. 120.|Ergebnis 2022–2025 aus denselben Seiten.")


(G / "stellen_soll_ist.svg").write_text(linien())
(G / "ausschoepfung_personalbudget.svg").write_text(ausschoepfung_jahre())
(G / "finanzplanung_wandernd.svg").write_text(fp_wandernd())
(G / "besetzung_aemter.svg").write_text(hanteln())
(G / "ausschoepfung_nach_besetzung.svg").write_text(balken())
print("ok")
