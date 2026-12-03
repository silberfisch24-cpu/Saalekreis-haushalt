"""Zeitreihen je Hilfeart: Fallzahl, Aufwand und Aufwand je Fall, mit Tabellen und Grafiken (T3).

Aufruf aus dem Repo-Root:  python3 -I analysen/jugendhilfe/zeitreihen.py
(wird auch am Ende von auswertung.py ausgeführt; braucht dessen Ausgabe out/hilfearten.csv)

Quellen der Hauptreihe (je Hilfeart und Jahr genau ein Wert):
  1. Produktblätter HH 2027 (Ergebnis 2025, Ansatz 2026/2027, Finanzplanung 2028–2030) aus out/hilfearten.csv
  2. Vorbericht HH 2027 für Ist 2023 und 2024 (S. 81 Hilfen, S. 74 Unterhaltsvorschuss, S. 76 Kita-Elternbeiträge)

  3. Vorjahre aus out/vorjahre_hilfearten.csv (erzeugt von vorjahre.py): Vorberichte HH 2020 bis HH 2026 (Ist ab 2016) und
     Produktblätter HH 2026 (Ist 2024, Ansätze 2025/2026, Finanzplanung 2027–2029); Freigabe E-007 und Nachtschicht 03.12.2026.
Jede Zeile trägt `planjahr_quelle`. Regel für die Hauptreihe: Ist/Ergebnis geht vor Plan; bei gleicher Art gilt der neueste Plan.
Ältere Planansätze bleiben als Zeilen mit `in_hauptreihe = nein` in der CSV (Planstandsvergleich, E-013).

Ausgaben (analysen/jugendhilfe/out/):
  zeitreihen_hilfearten.csv   alle Zeilen (lang), mit Beleg und Bewertung günstig/ungünstig
  zeitreihen_hilfearten.json  dasselbe je Hilfeart für den Haushaltsatlas (T2); zusätzlich als Schlüssel
                              „zeitreihen“ in jugendhilfe_atlas.json (additiv)
  grafiken/<kürzel>.svg       zwei Felder: Fälle und Aufwand je Fall
Außerdem werden in BERICHT.md die Blöcke zwischen <!-- ZEITREIHE:<kürzel> --> und <!-- /ZEITREIHE --> neu geschrieben.
"""
import csv
import json
import math
import re
import sqlite3
from pathlib import Path

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[1]
OUT = HIER / "out"
GRAF = OUT / "grafiken"
DB = ROOT / "db" / "haushalt.sqlite"

NEUTRAL_PCT = 1.0  # unter 1 % Änderung = neutral (wie Haushaltsatlas)

# kürzel -> (Name im Bericht, Einheit „je Fall“, Divisor auf diese Einheit, Vorbericht-Kennzahl Fälle, Vorbericht-Kennzahl Aufwand)
S81 = "Hilfen zur Erziehung - minderjährige (36321, 36331) – "
JV = "Hilfen für junge Volljährige (36341) – "
EGH = "Eingliederungshilfen (36343) – "
IO = "Inobhutnahmen (36342) – "
HILFEN = {
    "HzE-amb": ("Ambulante Hilfen zur Erziehung", "Monat", 12, (81, S81 + "ambulante Hilfen: Fallbestand (Durchschnitt)", S81 + "ambulante Hilfen: Aufwendungen")),
    "HzE-stat": ("Stationäre Hilfen zur Erziehung (§ 34 SGB VIII)", "Monat", 12, (81, S81 + "stationäre Hilfe: Fallbestand (Durchschnitt)", S81 + "stationäre Hilfe: Aufwendungen")),
    "HzE-pfl": ("Vollzeitpflege Minderjährige (§ 33 SGB VIII)", "Monat", 12, (81, S81 + "Pflegekinder: Fallbestand (Durchschnitt)", S81 + "Pflegekinder: Aufwendungen")),
    "EGH-amb": ("Eingliederungshilfe ambulant (§ 35a SGB VIII)", "Monat", 12, (81, EGH + "ambulante Hilfen: Fallbestand (Durchschnitt)", EGH + "ambulante Hilfen: Aufwendungen")),
    "EGH-stat": ("Eingliederungshilfe stationär (§ 35a SGB VIII)", "Monat", 12, (81, EGH + "stationäre Hilfe: Fallbestand (Durchschnitt)", EGH + "stationäre Hilfe: Aufwendungen")),
    "JV-amb": ("Junge Volljährige ambulant (§ 41 SGB VIII)", "Monat", 12, (81, JV + "ambulante Hilfen: Fallbestand (Durchschnitt)", JV + "ambulante Hilfen: Aufwendungen")),
    "JV-stat": ("Junge Volljährige stationär (§ 41 SGB VIII)", "Monat", 12, (81, JV + "stationäre Hilfe: Fallbestand (Durchschnitt)", JV + "stationäre Hilfe: Aufwendungen")),
    "JV-pfl": ("Junge Volljährige in Vollzeitpflege", "Monat", 12, (81, JV + "Pflegekinder: Fallbestand (Durchschnitt)", JV + "Pflegekinder: Aufwendungen")),
    "IO-einr": ("Inobhutnahmen in Einrichtungen (§ 42 SGB VIII)", "Inobhutnahme", 1, (81, IO + "im Heim: Fallbestand (kumuliert)", IO + "im Heim: Aufwendungen")),
    "IO-pfl": ("Inobhutnahmen in Pflegefamilien (§ 42 SGB VIII)", "Inobhutnahme", 1, (81, IO + "in Pflegefamilien: Fallbestand (kumuliert)", IO + "in Pflegefamilien: Aufwendungen")),
    "UMA-hilfe": ("Hilfen für unbegleitete minderjährige Ausländer (UMA)", "Monat", 12, None),
    "UMA-io": ("Inobhutnahmen UMA", "Inobhutnahme", 1, None),
    "UVG": ("Unterhaltsvorschuss", "Jahr", 1, (74, "Zahlfälle insgesamt", "Aufwendungen für Unterhaltsvorschuss- leistungen insgesamt in EUR")),
    "Kita-EB": ("Kita: Erstattung von Elternbeiträgen", "Jahr", 1, (76, "Anzahl der Kinder im Jahresdurchschnitt für die eine Erstattung von Elternbeiträgen erfolgt", "Aufwendungen in EUR")),
}
HINWEISE = {
    "Kita-EB": "Für 2029 und 2030 nennt das Produktblatt 1.400 Kinder, der Vorbericht 1.350 bei gleichem Betrag (S. 628, 76; Prüfbefund).",
    "UVG": "Fälle im Monatsdurchschnitt = Zahlfälle ÷ 12; Aufwand je Fall wie im Plan je Jahr (S. 74).",
    "UMA-hilfe": "Die gedruckte Kennzahl bleibt bei 66 statt 55 Fällen gleich; der Aufwand passt dazu nicht (S. 649; Prüfbefund).",
    "IO-einr": "Inobhutnahmen werden im Jahr kumuliert gezählt; Aufwand je Fall gilt je Inobhutnahme.",
    "IO-pfl": "Inobhutnahmen werden im Jahr kumuliert gezählt; Aufwand je Fall gilt je Inobhutnahme.",
    "UMA-io": "Inobhutnahmen werden im Jahr kumuliert gezählt; Aufwand je Fall gilt je Inobhutnahme.",
}
FALL_TEXT = {"Monat": "Fälle im Jahresdurchschnitt", "Jahr": "Fälle im Jahresdurchschnitt", "Inobhutnahme": "Inobhutnahmen im Jahr (kumuliert)"}
FALL_TEXT_KITA = "Kinder im Jahresdurchschnitt"
FALL_TEXT_UVG = "Fälle im Monatsdurchschnitt"
JE_TEXT = {"Monat": "EUR je Fall und Monat", "Jahr": "EUR je Fall und Jahr", "Inobhutnahme": "EUR je Inobhutnahme"}

# Quellen der Hauptreihe; Vorjahrespläne später hier ergänzen (planjahr, Art der Quelle)
QUELLEN = [
    dict(planjahr=2027, planstand="Vorlage", typ="Produktblatt"),
    dict(planjahr=2027, planstand="Vorlage", typ="Vorbericht", jahre=(2023, 2024)),
]
ART_RANG = {"Ist": 0, "Ergebnis": 0, "Ansatz": 1, "Finanzplanung": 2}
KURZ_ART = {"Ist": "Ist", "Ergebnis": "Ist", "Ansatz": "Plan", "Finanzplanung": "FP"}

C = dict(gut="#0072b2", schlecht="#c84f00", neutral="#7a8784", gut_d="#56b4e9", schlecht_d="#f08a3c", neutral_d="#97a8a3")


def de(x, nk=0):
    if x is None:
        return ""
    s = f"{x:,.{nk}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def de_fall(x):
    return de(x, 0) if x is None or abs(x - round(x)) < 1e-9 or x >= 1000 else de(x, 2)


def pct(a, b):
    return None if a in (None, 0) or b is None else (b - a) / a * 100


def bewertung(p):
    """Sicht des Kreishaushalts: weniger Fälle bzw. weniger Aufwand je Fall = günstig. Kein Urteil über den Hilfebedarf."""
    if p is None:
        return ""
    if abs(p) < NEUTRAL_PCT:
        return "neutral"
    return "ungünstig" if p > 0 else "günstig"


def lade_zeilen(con):
    zeilen = []
    # 1. Produktblätter (aus auswertung.py)
    with open(OUT / "hilfearten.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = r["kuerzel"]
            if k not in HILFEN:
                continue
            zeilen.append(dict(kuerzel=k, jahr=int(r["jahr"]), art=r["art"], fallzahl=float(r["fallzahl"]) if r["fallzahl"] else None,
                               aufwand_eur=float(r["aufwand_eur"]) if r["aufwand_eur"] else None, planjahr_quelle=2027,
                               planstand="Vorlage", quelle="Produktblatt", dokument_id=r["dokument_id"], seite=r["seiten"]))
    # 2. Vorbericht (Ist 2023/2024)
    q = con.execute("SELECT kennzahl, jahr, wert, seite, dokument_id, planjahr, planstand FROM kennzahl "
                    "WHERE tabelle = 'Vorbericht Jugendhilfe' AND planstand = 'Vorlage' AND planjahr = 2027").fetchall()
    vb = {(kz, s, j): (w, dok) for kz, j, w, s, dok, pj, ps in q}
    for qu in QUELLEN:
        if qu["typ"] != "Vorbericht":
            continue
        for k, (_, _, _, src) in HILFEN.items():
            if not src:
                continue
            s, kf, ka = src
            for j in qu["jahre"]:
                f, a = vb.get((kf, s, j)), vb.get((ka, s, j))
                if not f or not a:
                    raise SystemExit(f"Vorbericht S. {s}: Kennzahl für {k} {j} fehlt")
                fz = f[0] / 12 if k == "UVG" else f[0]  # UVG: Zahlfälle ÷ 12 wie in den Planjahren (S. 74)
                zeilen.append(dict(kuerzel=k, jahr=j, art="Ist", fallzahl=fz, aufwand_eur=abs(a[0]), planjahr_quelle=qu["planjahr"],
                                   planstand=qu["planstand"], quelle="Vorbericht", dokument_id=f[1], seite=str(s)))
    # 3. Vorjahre (vorjahre.py)
    p = OUT / "vorjahre_hilfearten.csv"
    if p.exists():
        with open(p, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["kuerzel"] not in HILFEN:
                    continue
                zeilen.append(dict(kuerzel=r["kuerzel"], jahr=int(r["jahr"]), art=r["art"], fallzahl=float(r["fallzahl"]),
                                   aufwand_eur=float(r["aufwand_eur"]), planjahr_quelle=int(r["planjahr_quelle"]),
                                   planstand=r["planstand"], quelle=r["quelle"], dokument_id=r["dokument_id"], seite=r["seite"]))
    return zeilen


def hauptreihe(zeilen):
    """Je Hilfeart und Jahr ein Wert: Ist vor Plan, dann neuester Plan."""
    best = {}
    for z in zeilen:
        key = (z["kuerzel"], z["jahr"])
        rang = (ART_RANG.get(z["art"], 9), -z["planjahr_quelle"], 0 if z["quelle"] == "Produktblatt" else 1)
        if key not in best or rang < best[key][0]:
            best[key] = (rang, z)
    for z in zeilen:
        z["in_hauptreihe"] = "ja" if best[(z["kuerzel"], z["jahr"])][1] is z else "nein"
    reihen = {}
    for (k, j), (_, z) in sorted(best.items(), key=lambda x: (list(HILFEN).index(x[0][0]), x[0][1])):
        reihen.setdefault(k, []).append(z)
    for k, R in reihen.items():
        div = HILFEN[k][2]
        vorher = None
        for z in R:
            z["je_fall"] = z["aufwand_eur"] / z["fallzahl"] / div if z["fallzahl"] and z["aufwand_eur"] is not None else None
            z["pf"] = pct(vorher["fallzahl"], z["fallzahl"]) if vorher else None
            z["pk"] = pct(vorher["je_fall"], z["je_fall"]) if vorher else None
            z["bew_f"], z["bew_k"] = bewertung(z["pf"]), bewertung(z["pk"])
            vorher = z
    return reihen


# ---------------------------------------------------------------------------------------------- SVG
def svg_feld(R, wert, titel, x0, w, h, fmt):
    """Ein Feld: Linie über die Jahre, Abschnitte nach Bewertung gefärbt (günstig durchgezogen, ungünstig gestrichelt)."""
    pad_l, pad_r, pad_t, pad_b = 8, 8, 34, 30
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    jahre = [z["jahr"] for z in R]
    vals = [z[wert] for z in R]
    roh = max(v for v in vals if v is not None)
    e = 10 ** math.floor(math.log10(roh / 2))
    step = next(m * e for m in (1, 2, 2.5, 5, 10) if m * e >= roh / 2.5)
    ticks = [step * i for i in range(1, int(roh / step) + 1)]
    vmax = max(roh * 1.18, ticks[-1] * 1.05)
    X = lambda i: x0 + pad_l + (i + 0.5) * pw / len(jahre)
    Y = lambda v: pad_t + ph - (v / vmax) * ph
    o = [f'<text class="t" x="{x0 + pad_l}" y="16">{titel}</text>']
    # Finanzplanung hinterlegen
    fp = [i for i, z in enumerate(R) if z["art"] == "Finanzplanung"]
    if fp:
        xa = X(fp[0]) - pw / len(jahre) / 2
        o.append(f'<rect class="fp" x="{xa:.1f}" y="{pad_t - 8}" width="{x0 + pad_l + pw - xa:.1f}" height="{ph + 8}"/>')
        o.append(f'<text class="s" x="{xa + 4:.1f}" y="{pad_t + ph - 5}">Finanzplanung</text>')
    for tv in ticks:
        gy = Y(tv)
        o.append(f'<line class="g" x1="{x0 + pad_l}" x2="{x0 + pad_l + pw}" y1="{gy:.1f}" y2="{gy:.1f}"/>')
        o.append(f'<text class="s" x="{x0 + pad_l + pw}" y="{gy - 3:.1f}" text-anchor="end">{fmt(tv)}</text>')
    o.append(f'<text class="s" x="{x0 + pad_l + pw}" y="{pad_t + ph - 3}" text-anchor="end">0</text>')
    o.append(f'<line class="b" x1="{x0 + pad_l}" x2="{x0 + pad_l + pw}" y1="{pad_t + ph}" y2="{pad_t + ph}"/>')
    bew = "bew_f" if wert == "fallzahl" else "bew_k"
    for i in range(1, len(R)):
        if vals[i] is None or vals[i - 1] is None:
            continue
        b = R[i][bew]
        cls = {"günstig": "gut", "ungünstig": "schlecht"}.get(b, "neutral")
        o.append(f'<line class="l {cls}" x1="{X(i - 1):.1f}" y1="{Y(vals[i - 1]):.1f}" x2="{X(i):.1f}" y2="{Y(vals[i]):.1f}"/>')
    lab = {0, len(R) - 1} | {i for i, z in enumerate(R) if z["jahr"] == 2027}
    for i, z in enumerate(R):
        v = vals[i]
        if v is None:
            continue
        ist = z["art"] in ("Ist", "Ergebnis")
        p = z["pf"] if wert == "fallzahl" else z["pk"]
        tip = f'{z["jahr"]} {z["art"]}: {fmt(v)}' + (f' ({"+" if p > 0 else ""}{de(p, 1)} % zum Vorjahr, {z[bew]})' if p is not None else "") \
            + f' – {z["dokument_id"]} S. {z["seite"]}'
        o.append(f'<circle class="{"pi" if ist else "pp"}" cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4"><title>{tip}</title></circle>')
        if i in lab:
            o.append(f'<text class="v" x="{X(i):.1f}" y="{Y(v) - 9:.1f}" text-anchor="middle">{fmt(v)}</text>')
        o.append(f'<text class="s" x="{X(i):.1f}" y="{pad_t + ph + 15}" text-anchor="middle">{z["jahr"]}</text>')
    return "\n".join(o)


def svg(k, R):
    name, einheit = HILFEN[k][0], HILFEN[k][1]
    w, h, gap = max(360, 28 * len(R) + 16), 190, 24
    ft = FALL_TEXT_KITA if k == "Kita-EB" else FALL_TEXT_UVG if k == "UVG" else FALL_TEXT[einheit]
    fall = svg_feld(R, "fallzahl", ft, 0, w, h, de_fall)
    kost = svg_feld(R, "je_fall", f"Aufwand {JE_TEXT[einheit]}", w + gap, w, h, lambda v: de(v, 0))
    ly = h + 14
    leg = (f'<g transform="translate(8,{ly})">'
           f'<line class="l gut" x1="0" x2="22" y1="0" y2="0"/><text class="s" x="27" y="4">sinkt (günstig)</text>'
           f'<line class="l schlecht" x1="120" x2="142" y1="0" y2="0"/><text class="s" x="147" y="4">steigt (ungünstig)</text>'
           f'<line class="l neutral" x1="258" x2="280" y1="0" y2="0"/><text class="s" x="285" y="4">unter 1 % (neutral)</text>'
           f'<circle class="pi" cx="408" cy="0" r="4"/><text class="s" x="416" y="4">Ist</text>'
           f'<circle class="pp" cx="448" cy="0" r="4"/><text class="s" x="456" y="4">Plan</text>'
           f'<text class="s" x="0" y="20">Bewertung aus Sicht des Kreishaushalts je Schritt zum Vorjahr; kein Urteil über den Hilfebedarf.</text></g>')
    W, H = 2 * w + gap, h + 46
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{name}: Fälle und Aufwand je Fall">
<title>{name}: Fälle und Aufwand je Fall</title>
<style>
svg{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}}
.bg{{fill:#ffffff}} .t{{font-size:13px;font-weight:600;fill:#17211f}} .v{{font-size:11px;fill:#17211f}} .s{{font-size:10.5px;fill:#5b6b67}}
.g{{stroke:#e3e9e7;stroke-width:1}} .b{{stroke:#b9c4c1;stroke-width:1}} .fp{{fill:#f1f4f3}}
.l{{stroke-width:2.2;stroke-linecap:round}} .gut{{stroke:{C["gut"]}}} .schlecht{{stroke:{C["schlecht"]};stroke-dasharray:5 3}} .neutral{{stroke:{C["neutral"]}}}
.pi{{fill:#17211f;stroke:#ffffff;stroke-width:1.5}} .pp{{fill:#ffffff;stroke:#17211f;stroke-width:1.6}}
@media (prefers-color-scheme: dark){{
.bg{{fill:#18211f}} .t,.v{{fill:#e4ece9}} .s{{fill:#97a8a3}} .g{{stroke:#2c3a37}} .b{{stroke:#3d4c48}} .fp{{fill:#1f2a28}}
.gut{{stroke:{C["gut_d"]}}} .schlecht{{stroke:{C["schlecht_d"]}}} .neutral{{stroke:{C["neutral_d"]}}}
.pi{{fill:#e4ece9;stroke:#18211f}} .pp{{fill:#18211f;stroke:#e4ece9}}}}
</style>
<rect class="bg" width="{W}" height="{H}" rx="6"/>
{fall}
{kost}
{leg}
</svg>
'''


# ---------------------------------------------------------------------------------------------- Markdown
def md_block(k, R):
    name, einheit = HILFEN[k][0], HILFEN[k][1]
    ft = FALL_TEXT_KITA if k == "Kita-EB" else FALL_TEXT_UVG if k == "UVG" else FALL_TEXT[einheit]
    kopf = "| | " + " | ".join(f"{z['jahr']} {KURZ_ART[z['art']]}" for z in R) + " |"
    sep = "|---|" + "---:|" * len(R)
    pz = lambda p: "" if p is None else ("+" if p > 0 else "−" if p < 0 else "±") + de(abs(p), 0) + " %"
    zeilen = [
        f"| {ft} | " + " | ".join(de_fall(z["fallzahl"]) for z in R) + " |",
        "| Veränderung zum Vorjahr | " + " | ".join(pz(z["pf"]) for z in R) + " |",
        "| Aufwand in TEUR | " + " | ".join(de(z["aufwand_eur"] / 1000, 0) for z in R) + " |",
        f"| Aufwand {JE_TEXT[einheit]} [R] | " + " | ".join(de(z["je_fall"], 0) for z in R) + " |",
        "| Veränderung zum Vorjahr | " + " | ".join(pz(z["pk"]) for z in R) + " |",
    ]
    belege = {}
    for z in R:
        belege.setdefault((z["dokument_id"], z["seite"]), []).append(z["jahr"])
    bel = "; ".join((f"{min(j)}–{max(j)}" if len(j) > 1 else f"{j[0]}") + f": {d} S. {s}" for (d, s), j in belege.items())
    bruch = (" Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen "
             "(REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70)." if R[0]["jahr"] <= 2020 and HILFEN[k][1] == "Monat" else "")
    return "\n".join([
        f"![{name}: Fälle und Aufwand je Fall](out/grafiken/{k}.svg)", "",
        kopf, sep, *zeilen, "",
        f"*{name}.* Belege: {bel}. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]."
        + bruch + " "
        "Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt)."
        + (f" {HINWEISE[k]}" if k in HINWEISE else ""),
    ])


def schreibe_bericht(reihen):
    p = HIER / "BERICHT.md"
    if not p.exists():
        return 0
    t = p.read_text(encoding="utf-8")
    n = 0

    def ersetze(m):
        nonlocal n
        k = m.group(1)
        if k not in reihen:
            raise SystemExit(f"BERICHT.md: unbekannte Zeitreihe {k}")
        n += 1
        return f"<!-- ZEITREIHE:{k} -->\n{md_block(k, reihen[k])}\n<!-- /ZEITREIHE -->"

    t2 = re.sub(r"<!-- ZEITREIHE:([\w-]+) -->.*?<!-- /ZEITREIHE -->", ersetze, t, flags=re.S)
    if t2 != t:
        p.write_text(t2, encoding="utf-8")
    return n


def main():
    con = sqlite3.connect(DB)
    zeilen = lade_zeilen(con)
    reihen = hauptreihe(zeilen)
    GRAF.mkdir(parents=True, exist_ok=True)
    kopf = ["kuerzel", "hilfeart", "produkt_nr", "jahr", "art", "fallzahl", "aufwand_eur", "einheit_je_fall", "aufwand_je_fall_eur",
            "veraenderung_fall_prozent", "veraenderung_je_fall_prozent", "bewertung_fall", "bewertung_je_fall",
            "in_hauptreihe", "planjahr_quelle", "planstand", "quelle", "dokument_id", "seite"]
    nr = {}
    with open(OUT / "hilfearten.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            nr[r["kuerzel"]] = r["produkt_nr"]
    rund = lambda x, n=2: None if x is None else round(x, n)
    with open(OUT / "zeitreihen_hilfearten.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kopf)
        for z in sorted(zeilen, key=lambda z: (list(HILFEN).index(z["kuerzel"]), z["jahr"], z["in_hauptreihe"] == "nein")):
            haupt = z["in_hauptreihe"] == "ja"
            w.writerow([z["kuerzel"], HILFEN[z["kuerzel"]][0], nr.get(z["kuerzel"], ""), z["jahr"], z["art"], z["fallzahl"], z["aufwand_eur"],
                        HILFEN[z["kuerzel"]][1], rund(z.get("je_fall")) if haupt else "", rund(z.get("pf"), 1) if haupt else "",
                        rund(z.get("pk"), 1) if haupt else "", z.get("bew_f", "") if haupt else "", z.get("bew_k", "") if haupt else "",
                        z["in_hauptreihe"], z["planjahr_quelle"], z["planstand"], z["quelle"], z["dokument_id"], z["seite"]])
    paket = dict(
        titel="Jugendhilfe: Fälle und Aufwand je Fall je Hilfeart (Hauptreihe)",
        regel_hauptreihe="je Hilfeart und Jahr ein Wert: Ist vor Plan, bei gleicher Art der neueste Haushaltsplan",
        regel_bewertung=f"Veränderung zum Vorjahr; steigt = ungünstig, sinkt = günstig, unter {de(NEUTRAL_PCT, 0)} % neutral "
                        "(Sicht des Kreishaushalts, kein Urteil über den Hilfebedarf)",
        farben=dict(guenstig=C["gut"], unguenstig=C["schlecht"], neutral=C["neutral"]),
        hilfearten=[dict(kurz=k, name=HILFEN[k][0], produkt=nr.get(k, ""), einheit_je_fall=HILFEN[k][1],
                         grafik=f"analysen/jugendhilfe/out/grafiken/{k}.svg",
                         punkte=[dict(jahr=z["jahr"], art=z["art"], f=z["fallzahl"], a=z["aufwand_eur"], k=rund(z["je_fall"]),
                                      pf=rund(z["pf"], 1), pk=rund(z["pk"], 1), bew_f=z["bew_f"], bew_k=z["bew_k"],
                                      planjahr=z["planjahr_quelle"], quelle=z["quelle"], dok=z["dokument_id"], seite=z["seite"])
                                 for z in R]) for k, R in reihen.items()])
    (OUT / "zeitreihen_hilfearten.json").write_text(json.dumps(paket, ensure_ascii=False, indent=1), encoding="utf-8")
    ap = OUT / "jugendhilfe_atlas.json"
    if ap.exists():
        atlas = json.loads(ap.read_text(encoding="utf-8"))
        atlas["zeitreihen"] = paket
        ap.write_text(json.dumps(atlas, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, R in reihen.items():
        (GRAF / f"{k}.svg").write_text(svg(k, R), encoding="utf-8")
    n = schreibe_bericht(reihen)
    print(f"ok: {len(reihen)} Zeitreihen, {len(zeilen)} Zeilen, {len(reihen)} Grafiken, {n} Blöcke in BERICHT.md")


if __name__ == "__main__":
    main()
