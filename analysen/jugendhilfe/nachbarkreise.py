"""Vergleich Nachbarkreise: Hilfen für junge Menschen je Einwohner und Steigerung zum Vorjahr (T3).

Aufruf aus dem Repo-Root:  python3 -I analysen/jugendhilfe/nachbarkreise.py
(wird von auswertung.py nach normierung.py ausgeführt; braucht pdftotext und die PDFs in raw/pdf und raw/pdf/vergleich)

Auftrag: Christian 04.12.2026 13:10 (über Koordinator): „Wir erweitern nur die Jugendhilfe mit einem zusätzlichen Punkt zur
Recherche bei den anderen LK. Hier kommen die Basiszahlen und (falls eruierbar) auch die Fallzahlen mit hinein. Dazu die jährliche
Steigerung in allen LK (in % zum Vorjahr) und die Umrechnung auf „Pro Kopf“.“

Abgrenzung (gleich für alle vier Kreise):
  Soziale Leistungen der Kontengruppe 533 in den Produkten „Hilfe zur Erziehung“ und „Hilfen für junge Volljährige,
  Inobhutnahme, Eingliederungshilfe (§ 35a)“. Nicht enthalten: Personal- und Sachaufwand, Zuschüsse an Beratungsstellen
  (Kontengruppe 531), Erstattungen an andere Jugendämter (Kontengruppe 54), Hilfen für unbegleitete minderjährige Ausländer.
  Alle Beträge werden zeilenweise aus den Teilergebnisplänen gelesen (pdftotext -layout, eine Seite je Aufruf).

Ausgaben (analysen/jugendhilfe/out/): nachbarkreise_posten.csv (jede gelesene Zeile mit Beleg), nachbarkreise.csv (Summen,
je Einwohner, Steigerung), Schlüssel „nachbarkreise“ in jugendhilfe_atlas.json (additiv), TABELLEN_NACHBARKREISE.md,
Block <!-- NACHBARKREISE --> in BERICHT.md, Grafiken out/grafiken/nachbarkreise_*.svg (nur für den Bericht).
"""
import csv
import json
import re
import subprocess
from pathlib import Path

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[1]
OUT = HIER / "out"
VGL = ROOT / "raw" / "pdf" / "vergleich"

# ------------------------------------------------------------------------------------------------ Quellen
# Einwohner: Blitzumfrage Landkreistag, Stand 27.03.2026, Tabelle „Kreisumlage“ (S. 1), Einwohner 31.12.2024.
EW_DOK = "MSH_FA-7-2026_Blitzumfrage-Landkreistag-2026.pdf"
EW = {"SK": 182451, "ABI": 153035, "BLK": 173684, "MSH": 129029}
NAME = {"SK": "Saalekreis", "ABI": "Anhalt-Bitterfeld", "BLK": "Burgenlandkreis", "MSH": "Mansfeld-Südharz"}
URL = {
    "SK": "ratsinfo.saalekreis.de, BV 062/2026 (HH 2027) bzw. BV 871/2025 (HH 2026)",
    "ABI": "ratsinfo.anhalt-bitterfeld.de, kvonr 5535, getfile 61316 (HH 2027, Entwurf)",
    "BLK": "ratsinfo-online.de/blk-bi, Vorlage 26/0186, VOLFDNR 3225 (HH 2026, Entwurf 21.01.2026)",
    "MSH": "session.mansfeldsuedharz.de, KT 184/2026, getfile 74411 (HH 2027, Entwurf 11.11.2026); KT 123/2026 (HH 2026)",
}

# Plan: Datei, Kurzname, Spalten (jahr, art), Seitenversatz (PDF-Seite = gedruckte Seite - versatz), Posten
# Posten: (gedruckte Seite, Produkt, Zeilenmuster). Muster trifft die Zeile, deren letzte Zahlen die Spaltenwerte sind.
E, A, F = "Ergebnis", "Ansatz", "Finanzplanung"
PLAENE = [
    dict(kreis="SK", datei=ROOT / "raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf", dok="HH2027_T1", versatz=0,
         spalten=[(2025, E), (2026, A), (2027, A), (2028, F), (2029, F), (2030, F)],
         posten=[(647, "36331 Hilfen zur Erziehung", r"^\s*533[12]00 -"),
                 (654, "36341 Junge Volljährige", r"^\s*533[12]00 -"),
                 (657, "36342 Inobhutnahme", r"^\s*533[12]00 -"),
                 (660, "36343 Eingliederungshilfe § 35a", r"^\s*533[12]00 -")]),
    dict(kreis="SK", datei=ROOT / "raw/pdf/2026_Beschluss_HH-Plan_Teil-I.pdf", dok="HH2026_T1", versatz=0,
         spalten=[(2024, E), (2025, A), (2026, A), (2027, F), (2028, F), (2029, F)],
         posten=[(655, "36331 Hilfen zur Erziehung", r"^\s*533[12]00 -"),
                 (662, "36341 Junge Volljährige", r"^\s*533[12]00 -"),
                 (664, "36342 Inobhutnahme", r"^\s*533[12]00 -"),
                 (665, "36342 Inobhutnahme", r"^\s*533[12]00 -"),
                 (668, "36343 Eingliederungshilfe § 35a", r"^\s*533[12]00 -")]),
    dict(kreis="MSH", datei=VGL / "MSH_HH2027_Entwurf_Teil-I_Stand-2026-11-11.pdf", dok="MSH_HH2027_Entwurf_Teil-I", versatz=0,
         spalten=[(2025, E), (2026, A), (2027, A), (2028, F), (2029, F), (2030, F)],
         posten=[(657, "36.3.3.01 Hilfe zur Erziehung", r"^\s*533[12]00\s"),
                 (662, "36.3.4.01 Junge Volljährige, Inobhutnahme, Eingliederungshilfe", r"^\s*533[12]00\s")]),
    dict(kreis="MSH", datei=VGL / "MSH_HH2026_Beschluss-KT-2026-02-11_Teil-I_Stand-2026-01-14.pdf", dok="MSH_HH2026_Teil-I",
         versatz=0, spalten=[(2024, E), (2025, A), (2026, A), (2027, F), (2028, F), (2029, F)],
         posten=[(656, "36.3.3.01 Hilfe zur Erziehung", r"^\s*533[12]00\s"),
                 (662, "36.3.4.01 Junge Volljährige, Inobhutnahme, Eingliederungshilfe", r"^\s*533[12]00\s")]),
    dict(kreis="ABI", datei=VGL / "ABI_HH2027_HH-Plan_Teil-3-von-3_S1853-2778.pdf", dok="ABI_HH2027_Teil-3", versatz=1852,
         spalten=[(2025, E), (2026, A), (2027, A)],
         posten=[(2296, "3.6.3.3.01 Hilfe zur Erziehung", r"^\s*533\d{3}\s"),
                 (2297, "3.6.3.3.01 Hilfe zur Erziehung", r"^\s*533\d{3}\s"),
                 (2308, "3.6.3.4.01 Junge Volljährige, Inobhutnahme, Eingliederungshilfe", r"^\s*533\d{3}\s"),
                 (2309, "3.6.3.4.01 Junge Volljährige, Inobhutnahme, Eingliederungshilfe", r"^\s*533\d{3}\s")]),
    dict(kreis="BLK", datei=VGL / "BLK_HH2026_HH-Planentwurf-2026-01-21.pdf", dok="BLK_HH2026_Entwurf", versatz=0,
         spalten=[(2024, E), (2025, A), (2026, A), (2027, F), (2028, F), (2029, F)],
         posten=[(518, "3.6.3.30 Hilfe zur Erziehung", r"^\s*•\s*533\d{3}\s"),
                 (524, "3.6.3.40 Junge Volljährige, Inobhutnahme, Eingliederungshilfe", r"^\s*•\s*533\d{3}\s"),
                 (525, "3.6.3.40 Junge Volljährige, Inobhutnahme, Eingliederungshilfe", r"^\s*•\s*533\d{3}\s")]),
]

# Kontrollsummen: gedruckte Zeile 13 „Transferaufwendungen“ (bzw. Summe der Konten) aus dem Plan, zum Abgleich der Lesung.
KONTROLLE = {
    ("MSH", 2027): 38446900 + 16762500,  # S. 657, 662 Zeile 13
    ("BLK", 2026): 32056400 - 487500 + 9304600,  # S. 518 Zeile 13 ohne 531890; S. 524 Zeile 13
    ("SK", 2027): 11312000 + 23300000 + 455000 + 1565000 + 50000 + 900000 + 4200000 + 3575000,
}

# Heimerziehung § 34 SGB VIII, Ansatz 2027 (BLK: Ansatz 2026). (Kreis, Betrag, Fundstelle, Text, der auf der Seite stehen muss)
HEIM = [
    ("SK", 24500000, ROOT / "raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf", 645, 0, "HH2027_T1",
     "Grundzahlen „Aufwendungen - Stationäre Hilfen zur Erziehung“, Plan 2027 (Kennzahlentabelle; Konto 533200 in 36331 "
     "auf S. 647: 23,3 Mio. €, das wären 128 € je Einwohner)", "-24.500.000"),
    ("ABI", 20650000, VGL / "ABI_HH2027_HH-Plan_Teil-3-von-3_S1853-2778.pdf", 2297, 1852, "ABI_HH2027_Teil-3",
     "Konto 533217 „Unterbringungs- und Betreuungsaufwendungen in Einrichtungen gemäß § 34 SGB VIII“", "20.650.000"),
    ("BLK", 20600000, VGL / "BLK_HH2026_HH-Planentwurf-2026-01-21.pdf", 518, 0, "BLK_HH2026_Entwurf",
     "Konto 533223 „Heimkinder“, Ansatz 2026", "20.600.000"),
    ("MSH", 24333000, VGL / "MSH_HH2027_Entwurf_Teil-I_Stand-2026-11-11.pdf", 659, 0, "MSH_HH2027_Entwurf_Teil-I",
     "Erläuterung Konto 533200 „für Heimerziehung gem. § 34 SGB VIII“", "24.333.000 EUR für Heimerziehung"),
]

# Fallzahlen: nur soweit öffentlich; jeweils mit Zählweise. (Kreis, Angabe, Fundstelle, Prüftext)
FAELLE = [
    ("SK", "Stationäre Hilfen zur Erziehung: 247 Fälle (Ergebnis 2025), 268 (Plan 2027); Jahresdurchschnitt laut Kennzahlentabelle",
     ROOT / "raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf", 645, 0, "HH2027_T1", "Sationäre Hilfen zur"),
    ("ABI", "Stationäre Hilfen: 463 (2024), 522 (2025); gezählt sind junge Menschen im Jahr, einschließlich junger Volljähriger",
     VGL / "ABI_2026_Jugendhilfebericht-2024-2025.pdf", 28, 0, "ABI_2026_Jugendhilfebericht", "stationäre Hilfen"),
    ("MSH", "Keine Fallzahl; nur Kennzahl 00363026: Anteil der 0- bis 18-Jährigen in stationärer HzE 2,09 (Ist 2025), "
            "Plan 2026 bis 2030 jeweils 1,00",
     VGL / "MSH_HH2027_Entwurf_Teil-I_Stand-2026-11-11.pdf", 280, 0, "MSH_HH2027_Entwurf_Teil-I", "00363026"),
    ("BLK", "Keine Fallzahlen; der Kreis verzichtet im Haushaltsplan ausdrücklich auf Kennzahlen",
     VGL / "BLK_HH2026_HH-Planentwurf-2026-01-21.pdf", 25, 0, "BLK_HH2026_Entwurf", "Kennzahlen wurde im Haushaltsplan"),
]

# Amtliche Statistik als Gegenprobe: StaLA 6K501, Tab. 6.4 „Einzel- und Gruppenhilfen“, TEUR (2024-A S. 68; 2023 Korrektur S. 68)
STALA = {"SK": (38345, 41760), "ABI": (35716, 39504), "BLK": (41648, 47188), "MSH": (38987, 50959)}
STALA_UEBRIGE_2024 = {"SAW": 14980, "BK": 47866, "HZ": 55971, "JL": 25421, "SLK": 61041, "SDL": 38091, "WB": 34527}
STALA_LK_2024 = sum(b for _, b in STALA.values()) + sum(STALA_UEBRIGE_2024.values())  # 11 Landkreise, TEUR [R]
STALA_EW_LK = 1589099  # Einwohner der 11 Landkreise laut Blitzumfrage (Spalte „Ges.“)


# ------------------------------------------------------------------------------------------------ Lesen
_cache = {}


def seite(pdf, s):
    k = (str(pdf), s)
    if k not in _cache:
        _cache[k] = subprocess.run(["pdftotext", "-layout", "-f", str(s), "-l", str(s), str(pdf), "-"],
                                   capture_output=True, text=True, check=True).stdout
    return _cache[k]


ZAHL = re.compile(r"-?\d{1,3}(?:\.\d{3})*(?:,\d{2})?(?=\s|$)")


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def lies_posten():
    zeilen = []
    for p in PLAENE:
        n = len(p["spalten"])
        for gs, produkt, muster in p["posten"]:
            for z in seite(p["datei"], gs - p["versatz"]).splitlines():
                if not re.match(muster, z):
                    continue
                werte = ZAHL.findall(z)[-n:]
                if len(werte) != n:
                    raise SystemExit(f"Spalten passen nicht: {p['dok']} S. {gs}: {z!r}")
                konto = re.search(r"533\d{3}", z).group(0)
                text = re.sub(r"\s+", " ", z.split(konto, 1)[1]).strip(" -•")
                text = text[: text.find(werte[0])].strip() if werte[0] in text else text
                for (jahr, art), w in zip(p["spalten"], werte):
                    zeilen.append(dict(kreis=p["kreis"], jahr=jahr, art=art, produkt=produkt, konto=konto, text=text,
                                       betrag=round(zahl(w), 2), dokument=p["dok"], datei=p["datei"].name, seite=gs))
    return zeilen


def reihen(posten):
    """Je Kreis und Jahr die Summe; bei mehreren Plänen gilt der jüngste (2026 als Ansatz laut Plan 2027)."""
    rang = {"HH2027_T1": 2, "HH2026_T1": 1, "MSH_HH2027_Entwurf_Teil-I": 2, "MSH_HH2026_Teil-I": 1,
            "ABI_HH2027_Teil-3": 2, "BLK_HH2026_Entwurf": 1}
    best = {}
    for z in posten:
        k = (z["kreis"], z["jahr"])
        if k not in best or rang[z["dokument"]] > rang[best[k]]:
            best[k] = z["dokument"]
    out = {}
    for (kr, j), dok in best.items():
        ps = [z for z in posten if z["kreis"] == kr and z["jahr"] == j and z["dokument"] == dok]
        seiten = sorted({z["seite"] for z in ps})
        out[(kr, j)] = dict(kreis=kr, jahr=j, art=ps[0]["art"], betrag=round(sum(z["betrag"] for z in ps), 2),
                            dokument=dok, seiten=seiten, n_konten=len(ps))
    return out


def de(x, d=0):
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def mio(x):
    return de(x / 1e6, 1) + " Mio. €"


def pz(x):
    if round(abs(x)) == 0:
        return "±0 %"
    return ("+" if x > 0 else "−") + de(abs(x), 0) + " %"


def seitenliste(s):
    return ", ".join(str(x) for x in s)


# ------------------------------------------------------------------------------------------------ Grafiken (nur Bericht)
def svg_balken(werte, titel):
    W, zeile, links = 640, 30, 150
    H = 40 + zeile * len(werte) + 30
    vmax = max(v for _, v, _ in werte) * 1.15
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{titel}">',
         f"<title>{titel}</title>", "<style>svg{font-family:system-ui,-apple-system,\"Segoe UI\",sans-serif}"
         ".bg{fill:#fff}.t{font-size:13px;font-weight:600;fill:#17211f}.v{font-size:12px;fill:#17211f}.s{font-size:10.5px;fill:#5b6b67}"
         ".a{fill:#0072b2}.n{fill:#9aa7a4}@media (prefers-color-scheme: dark){.bg{fill:#18211f}.t,.v{fill:#e4ece9}.s{fill:#97a8a3}"
         ".a{fill:#56b4e9}.n{fill:#5f6e6a}}</style>", f'<rect class="bg" width="{W}" height="{H}" rx="6"/>',
         f'<text class="t" x="12" y="22">{titel}</text>']
    for i, (name, v, akzent) in enumerate(werte):
        y = 40 + i * zeile
        w = (W - links - 70) * v / vmax
        o.append(f'<text class="v" x="{links - 8}" y="{y + 15}" text-anchor="end">{name}</text>')
        o.append(f'<rect class="{"a" if akzent else "n"}" x="{links}" y="{y + 3}" width="{w:.1f}" height="18" rx="2"/>')
        o.append(f'<text class="v" x="{links + w + 6:.1f}" y="{y + 16}">{de(v)} €</text>')
    o.append(f'<text class="s" x="12" y="{H - 10}">Quelle: Haushaltspläne der Kreise (Belege im Bericht); Einwohner 31.12.2024 laut Landkreistag.</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def svg_steigerung(daten, jahre, titel):
    """daten: [(name, {jahr: proz}, akzent)]"""
    W, H, pl, pr, pt, pb = 640, 260, 40, 12, 36, 52
    pw, ph = W - pl - pr, H - pt - pb
    alle = [v for _, d, _ in daten for v in d.values()]
    vmax, vmin = max(alle + [0]) * 1.2, min(alle + [0]) * 1.2
    Y = lambda v: pt + ph * (vmax - v) / (vmax - vmin)
    gw = pw / len(jahre)
    bw = (gw - 16) / len(daten)
    klassen = ["a", "n1", "n2", "n3"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{titel}">',
         f"<title>{titel}</title>", "<style>svg{font-family:system-ui,-apple-system,\"Segoe UI\",sans-serif}"
         ".bg{fill:#fff}.t{font-size:13px;font-weight:600;fill:#17211f}.v{font-size:10px;fill:#17211f}.s{font-size:10.5px;fill:#5b6b67}"
         ".b{stroke:#b9c4c1}.a{fill:#0072b2}.n1{fill:#c9d1cf}.n2{fill:#9aa7a4}.n3{fill:#6b7a76}"
         "@media (prefers-color-scheme: dark){.bg{fill:#18211f}.t,.v{fill:#e4ece9}.s{fill:#97a8a3}.b{stroke:#3d4c48}.a{fill:#56b4e9}"
         ".n1{fill:#3a4845}.n2{fill:#5f6e6a}.n3{fill:#8a9a96}}</style>", f'<rect class="bg" width="{W}" height="{H}" rx="6"/>',
         f'<text class="t" x="12" y="22">{titel}</text>']
    o.append(f'<line class="b" x1="{pl}" x2="{W - pr}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>')
    for gi, j in enumerate(jahre):
        x0 = pl + gi * gw + 8
        o.append(f'<text class="s" x="{x0 + (gw - 16) / 2:.1f}" y="{pt + ph + 14}" text-anchor="middle">{j}</text>')
        for di, (name, d, _) in enumerate(daten):
            if j not in d:
                continue
            v = d[j]
            x = x0 + di * bw
            y1, y2 = sorted((Y(0), Y(v)))
            o.append(f'<rect class="{klassen[di]}" x="{x:.1f}" y="{y1:.1f}" width="{bw - 2:.1f}" height="{max(y2 - y1, 1):.1f}">'
                     f"<title>{name} {j}: {pz(v)}</title></rect>")
            o.append(f'<text class="v" x="{x + (bw - 2) / 2:.1f}" y="{(Y(v) - 3) if v >= 0 else (Y(v) + 11):.1f}" '
                     f'text-anchor="middle">{"0" if round(v) == 0 else de(v).replace("-", "−")}</text>')
    lx = 12
    for di, (name, _, _) in enumerate(daten):
        o.append(f'<rect class="{klassen[di]}" x="{lx}" y="{H - 24}" width="10" height="10"/>'
                 f'<text class="s" x="{lx + 14}" y="{H - 15}">{name}</text>')
        lx += 14 + 7 * len(name) + 16
    o.append(f'<text class="s" x="12" y="{H - 2}">% zum Vorjahr; Ist bzw. Ansatz wie im jeweiligen Plan. Burgenlandkreis 2025 Ansatz, 2027 Finanzplanung; Anhalt-Bitterfeld 2025 fehlt (kein Ergebnis 2024 veröffentlicht).</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


# ------------------------------------------------------------------------------------------------ Hauptteil
def main():
    posten = lies_posten()
    R = reihen(posten)
    for (kr, j), soll in KONTROLLE.items():
        ist = R[(kr, j)]["betrag"]
        if abs(ist - soll) > 1:
            raise SystemExit(f"Kontrollsumme {kr} {j}: gelesen {ist}, erwartet {soll}")
    for kr, betrag, pdf, gs, vs, dok, txt, pruef in HEIM:
        if pruef not in seite(pdf, gs - vs):
            raise SystemExit(f"Heimerziehung {kr}: „{pruef}“ nicht auf {dok} S. {gs}")
    for kr, txt, pdf, gs, vs, dok, pruef in FAELLE:
        if pruef not in seite(pdf, gs - vs):
            raise SystemExit(f"Fallzahl {kr}: „{pruef}“ nicht auf {dok} S. {gs}")

    kreise = ["SK", "ABI", "BLK", "MSH"]
    jahre = sorted({j for _, j in R})
    tab = []
    for kr in kreise:
        for j in jahre:
            if (kr, j) not in R:
                continue
            z = dict(R[(kr, j)])
            z["einwohner"] = EW[kr]
            z["je_einwohner"] = round(z["betrag"] / EW[kr], 2)
            vj = R.get((kr, j - 1))
            z["steigerung_proz"] = round((z["betrag"] / vj["betrag"] - 1) * 100, 1) if vj else None
            z["basis"] = f"{vj['art']} {j - 1} → {z['art']} {j}" if vj else ""
            tab.append(z)
    T = {(z["kreis"], z["jahr"]): z for z in tab}

    OUT.mkdir(exist_ok=True)
    with open(OUT / "nachbarkreise_posten.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kreis", "jahr", "art", "produkt", "konto", "text", "betrag", "dokument", "datei", "seite"])
        w.writeheader()
        w.writerows(posten)
    with open(OUT / "nachbarkreise.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kreis", "jahr", "art", "betrag_eur", "einwohner", "je_einwohner_eur", "steigerung_proz_vorjahr", "basis",
                    "dokument", "seiten", "n_konten"])
        for z in tab:
            w.writerow([z["kreis"], z["jahr"], z["art"], z["betrag"], z["einwohner"], z["je_einwohner"],
                        "" if z["steigerung_proz"] is None else z["steigerung_proz"], z["basis"], z["dokument"],
                        seitenliste(z["seiten"]), z["n_konten"]])

    # Kennwerte für Text
    j27 = {kr: T[(kr, 2027)] for kr in kreise}
    ist = {"SK": T[("SK", 2025)], "ABI": T[("ABI", 2025)], "MSH": T[("MSH", 2025)], "BLK": T[("BLK", 2024)]}
    anstieg = {kr: (j27[kr]["betrag"] / ist[kr]["betrag"] - 1) * 100 for kr in kreise}
    pk = {kr: round(j27[kr]["je_einwohner"]) for kr in kreise}

    abgrenzung = ("Soziale Leistungen (Kontengruppe 533) in den Produkten „Hilfe zur Erziehung“ und „Hilfen für junge Volljährige, "
                  "Inobhutnahme, Eingliederungshilfe (§ 35a)“; ohne Personal- und Sachaufwand, ohne Zuschüsse an Beratungsstellen, "
                  "ohne Erstattungen an andere Jugendämter, ohne Hilfen für unbegleitete minderjährige Ausländer.")
    produkte = {"SK": "36331, 36341, 36342, 36343", "ABI": "3.6.3.3.01, 3.6.3.4.01", "BLK": "3.6.3.30, 3.6.3.40",
                "MSH": "36.3.3.01, 36.3.4.01"}

    def beleg(z):
        return f"{z['dokument']} S. {seitenliste(z['seiten'])}"

    aussage = (f"Je Einwohner plant der Saalekreis 2027 für Hilfen an junge Menschen {pk['SK']} Euro ein, so viel wie "
               f"Anhalt-Bitterfeld ({pk['ABI']} €) und weit weniger als Mansfeld-Südharz ({pk['MSH']} €). "
               f"Vom Ergebnis 2025 zum Ansatz 2027 steigt er um {de(anstieg['SK'])} %, stärker als in Anhalt-Bitterfeld "
               f"(+{de(anstieg['ABI'])} %), schwächer als in Mansfeld-Südharz (+{de(anstieg['MSH'])} %).")
    einfuehrung = ("Wie steht der Saalekreis bei den Hilfen zur Erziehung, der Hilfe für junge Volljährige, der Inobhutnahme und der "
                   "Eingliederungshilfe für seelisch behinderte Kinder im Vergleich zu den Nachbarkreisen da? Grundlage sind die "
                   "öffentlichen Haushaltspläne der Kreise, gleich abgegrenzt und auf die Einwohnerzahl umgerechnet.")
    hinweise = [
        "Abgrenzung: " + abgrenzung,
        "Einwohner: Blitzumfrage Landkreistag Sachsen-Anhalt, Stand 27.03.2026 (Einwohner 31.12.2024), "
        f"{EW_DOK} S. 1; für alle Jahre dieselbe Zahl.",
        "Burgenlandkreis: Ein Haushaltsentwurf 2027 ist noch nicht veröffentlicht (T1, Stand 04.12.2026). 2027 ist die "
        "Finanzplanung des Haushalts 2026; 2025 ist dort nur als Ansatz enthalten.",
        "Anhalt-Bitterfeld: Der Haushalt 2027 zeigt Konten nur für 2025 bis 2027; ein Ergebnis 2024 liegt öffentlich nicht vor. "
        "Der Ansatz 2026 (mit 1. Nachtrag) liegt unter dem Ergebnis 2025.",
        "Steigerung zum Vorjahr: Ergebnis und Ansatz werden so verglichen, wie sie im jeweiligen Plan stehen; der Schritt vom "
        "letzten Ergebnis zum ersten Ansatz enthält auch Planungsreserven.",
        "Fallzahlen: Nur der Saalekreis veröffentlicht sie im Haushaltsplan. Kosten je Fall sind zwischen den Kreisen deshalb "
        "nicht vergleichbar.",
        "Je Einwohner, nicht je junger Mensch: Die Einwohner unter 21 Jahren je Kreis liegen öffentlich nicht vor; "
        "Unterschiede in der Altersstruktur bleiben unberücksichtigt.",
        "Abschnitt 1.2 rechnet für den Saalekreis anders (zehn Hilfearten, Einwohner des jeweiligen Jahres); die Werte "
        "je Einwohner weichen deshalb leicht ab.",
        "Halle (Saale) ist nicht enthalten: kreisfreie Stadt mit anderer Aufgabenstruktur; eine gleiche Abgrenzung ist nicht geprüft.",
    ]
    paket = dict(
        titel="Vergleich Nachbarkreise",
        einfuehrung=einfuehrung,
        aussage=aussage,
        abgrenzung=abgrenzung,
        je_einwohner_2027=[dict(kreis=NAME[kr], kuerzel=kr, betrag_eur=j27[kr]["betrag"], art=j27[kr]["art"],
                                einwohner=EW[kr], stichtag_einwohner="31.12.2024", je_einwohner_eur=j27[kr]["je_einwohner"],
                                produkte=produkte[kr], abgrenzung="Konten 533, ohne Personal, ohne UMA",
                                beleg=beleg(j27[kr]), quelle=URL[kr], einwohner_beleg=f"{EW_DOK} S. 1")
                           for kr in kreise],
        reihen=[dict(kreis=NAME[z["kreis"]], kuerzel=z["kreis"], jahr=z["jahr"], art=z["art"], betrag_eur=z["betrag"],
                     je_einwohner_eur=z["je_einwohner"], beleg=beleg(z)) for z in tab],
        steigerung=[dict(kreis=NAME[z["kreis"]], kuerzel=z["kreis"], jahr=z["jahr"], proz=z["steigerung_proz"], basis=z["basis"],
                         beleg=f"{beleg(T[(z['kreis'], z['jahr'] - 1)])}; {beleg(z)}")
                    for z in tab if z["steigerung_proz"] is not None],
        heimerziehung_2027=[dict(kreis=NAME[kr], kuerzel=kr, betrag_eur=b, je_einwohner_eur=round(b / EW[kr], 2),
                                 posten=txt, beleg=f"{dok} S. {gs}") for kr, b, pdf, gs, vs, dok, txt, pr in HEIM],
        fallzahlen=[dict(kreis=NAME[kr], kuerzel=kr, angabe=txt, beleg=f"{dok} S. {gs}") for kr, txt, pdf, gs, vs, dok, pr in FAELLE],
        amtliche_statistik_2024=[dict(kreis=NAME[kr], kuerzel=kr, teur_2023=a, teur_2024=b,
                                      je_einwohner_2024_eur=round(b * 1000 / EW[kr], 2), steigerung_proz=round((b / a - 1) * 100, 1),
                                      beleg="StaLA_6K501_2024-A.pdf S. 68 (Tab. 6.4); StaLA_6K501_2023_Korrektur.pdf S. 68")
                                 for kr, (a, b) in STALA.items()],
        hinweise=hinweise,
        stand="04.12.2026",
    )
    ap = OUT / "jugendhilfe_atlas.json"
    if ap.exists():
        atlas = json.loads(ap.read_text(encoding="utf-8"))
        atlas["nachbarkreise"] = paket
        ap.write_text(json.dumps(atlas, ensure_ascii=False, indent=1), encoding="utf-8")

    # Grafiken (Bericht)
    g = OUT / "grafiken"
    g.mkdir(exist_ok=True)
    reihenf = sorted(kreise, key=lambda k: -j27[k]["je_einwohner"])
    (g / "nachbarkreise_je_einwohner.svg").write_text(svg_balken(
        [(NAME[k] + (" ¹" if k == "BLK" else ""), j27[k]["je_einwohner"], k == "SK") for k in reihenf],
        "Hilfen für junge Menschen je Einwohner, Ansatz 2027"), encoding="utf-8")
    st_jahre = [2025, 2026, 2027]
    (g / "nachbarkreise_steigerung.svg").write_text(svg_steigerung(
        [(NAME[k], {j: T[(k, j)]["steigerung_proz"] for j in st_jahre if (k, j) in T and T[(k, j)]["steigerung_proz"] is not None},
          k == "SK") for k in kreise], st_jahre, "Steigerung zum Vorjahr in %"), encoding="utf-8")

    # Tabellen
    L = ["# Vergleich Nachbarkreise – Tabellen (T3)", "",
         "Erzeugt mit `nachbarkreise.py`. Jede Zahl ist zeilenweise aus dem Teilergebnisplan gelesen; alle Einzelposten mit Seite in "
         "[`out/nachbarkreise_posten.csv`](out/nachbarkreise_posten.csv). [R] = eigene Rechnung.", "",
         "**Abgrenzung:** " + abgrenzung, "",
         "**Quellen (öffentlich):** " + "; ".join(f"{NAME[k]}: {URL[k]}" for k in kreise) + ".", "",
         "## V1 Aufwand, je Einwohner und Steigerung zum Vorjahr", "",
         "| Kreis | Jahr | Art | Aufwand | je Einwohner [R] | zum Vorjahr [R] | Beleg |", "|---|---|---|---:|---:|---:|---|"]
    for z in tab:
        L.append(f"| {NAME[z['kreis']]} | {z['jahr']} | {z['art']} | {de(z['betrag'])} € | {de(z['je_einwohner'])} € | "
                 f"{'' if z['steigerung_proz'] is None else pz(z['steigerung_proz'])} | {beleg(z)} |")
    L += ["", f"Einwohner (31.12.2024; {EW_DOK} S. 1): " + ", ".join(f"{NAME[k]} {de(EW[k])}" for k in kreise) + ".", "",
          "## V2 Heimerziehung (§ 34 SGB VIII), Ansatz 2027", "",
          "| Kreis | Ansatz | je Einwohner [R] | Posten | Beleg |", "|---|---:|---:|---|---|"]
    for kr, b, pdf, gs, vs, dok, txt, pr in HEIM:
        L.append(f"| {NAME[kr]} | {de(b)} € | {de(b / EW[kr])} € | {txt} | {dok} S. {gs} |")
    L += ["", "## V3 Fallzahlen (soweit öffentlich)", "", "| Kreis | Angabe | Beleg |", "|---|---|---|"]
    for kr, txt, pdf, gs, vs, dok, pr in FAELLE:
        L.append(f"| {NAME[kr]} | {txt} | {dok} S. {gs} |")
    L += ["", "## V4 Gegenprobe: amtliche Statistik 2024 (Einzel- und Gruppenhilfen, weiter abgegrenzt)", "",
          "| Kreis | 2023 | 2024 | zum Vorjahr [R] | je Einwohner 2024 [R] |", "|---|---:|---:|---:|---:|"]
    for kr, (a, b) in STALA.items():
        L.append(f"| {NAME[kr]} | {de(a)} TEUR | {de(b)} TEUR | {pz((b / a - 1) * 100)} | {de(b * 1000 / EW[kr])} € |")
    L.append(f"| 11 Landkreise | | {de(STALA_LK_2024)} TEUR | | {de(STALA_LK_2024 * 1000 / STALA_EW_LK)} € |")
    L += ["", "Quelle: StaLA_6K501_2024-A.pdf S. 68 und StaLA_6K501_2023_Korrektur.pdf S. 68 (Tab. 6.4). Enthält auch "
          "Jugendarbeit, Jugendsozialarbeit und Einzelhilfen der Kindertagesbetreuung; Hilfe zur Erziehung nur für Minderjährige.", "",
          "## Hinweise", ""] + [f"- {h}" for h in hinweise]
    (HIER / "TABELLEN_NACHBARKREISE.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # Bericht-Block
    st = {k: {j: T[(k, j)]["steigerung_proz"] for j in (2025, 2026, 2027) if (k, j) in T and T[(k, j)]["steigerung_proz"] is not None}
          for k in kreise}
    B = ["*Worum es geht:* " + einfuehrung, "", "**Kernaussage:** " + aussage + " [R]", "",
         "![Hilfen für junge Menschen je Einwohner, Ansatz 2027](out/grafiken/nachbarkreise_je_einwohner.svg)", "",
         "![Steigerung zum Vorjahr in %](out/grafiken/nachbarkreise_steigerung.svg)", "",
         "<details><summary>Weitere Details</summary>", "",
         "| Kreis | Ist | Ansatz 2026 | Ansatz 2027 | je Einwohner 2027 | zum Vorjahr 2025 / 2026 / 2027 |", "|---|---:|---:|---:|---:|---|"]
    for k in kreise:
        i = ist[k]
        B.append(f"| {NAME[k]} | {i['jahr']}: {mio(i['betrag'])} | {mio(T[(k, 2026)]['betrag'])} | {mio(j27[k]['betrag'])}"
                 f"{' ¹' if k == 'BLK' else ''} | {de(j27[k]['je_einwohner'])} € | "
                 + " / ".join(pz(st[k][j]) if j in st[k] else "–" for j in (2025, 2026, 2027)) + " |")
    B += ["", "¹ Finanzplanung aus dem Haushalt 2026; ein Entwurf 2027 ist nicht veröffentlicht.", "",
          "Heimerziehung (§ 34) je Einwohner, Ansatz 2027 [R]: " + ", ".join(
              f"{NAME[kr]} {de(b / EW[kr])} € ({dok} S. {gs})" for kr, b, pdf, gs, vs, dok, txt, pr in HEIM) +
          ". Burgenlandkreis: Ansatz 2026.", "",
          "Fallzahlen: Nur der Saalekreis nennt sie im Haushalt (247 stationäre Fälle 2025, 268 im Plan 2027; S. 645). "
          "Mansfeld-Südharz nennt nur einen Anteil an den 0- bis 18-Jährigen (2,09 % Ist 2025, Plan 1,00 %; "
          "MSH_HH2027_Entwurf_Teil-I S. 280), Anhalt-Bitterfeld zählt im Jugendhilfebericht junge Menschen im Jahr "
          "(522 stationäre Hilfen 2025; ABI_2026_Jugendhilfebericht S. 28), der Burgenlandkreis verzichtet auf Kennzahlen "
          "(BLK_HH2026_Entwurf S. 25). Ein Vergleich der Kosten je Fall ist deshalb nicht belastbar.", "",
          f"Gegenprobe amtliche Statistik 2024 (Einzel- und Gruppenhilfen, weiter abgegrenzt; StaLA 6K501 Tab. 6.4 S. 68) je "
          "Einwohner [R]: " + ", ".join(f"{NAME[kr]} {de(b * 1000 / EW[kr])} €" for kr, (a, b) in STALA.items()) +
          f", Mittel der 11 Landkreise {de(STALA_LK_2024 * 1000 / STALA_EW_LK)} €. Auch dort liegt Mansfeld-Südharz weit vorn und der "
          "Saalekreis am unteren Ende.", "",
          "Abgrenzung, Einwohner, Belege je Konto und alle Jahre: [TABELLEN_NACHBARKREISE.md](TABELLEN_NACHBARKREISE.md).", "",
          "</details>"]
    p = HIER / "BERICHT.md"
    t = p.read_text(encoding="utf-8")
    block = "<!-- NACHBARKREISE -->\n" + "\n".join(B) + "\n<!-- /NACHBARKREISE -->"
    if "<!-- NACHBARKREISE -->" in t:
        t = re.sub(r"<!-- NACHBARKREISE -->.*?<!-- /NACHBARKREISE -->", lambda m: block, t, flags=re.S)
    else:
        kopf = "## 1.3 Vergleich Nachbarkreise\n\n"
        t = t.replace("## 2 Hilfen zur Erziehung (36331)", kopf + block + "\n\n## 2 Hilfen zur Erziehung (36331)", 1)
    p.write_text(t, encoding="utf-8")
    print(f"ok: {len(posten)} Posten, {len(tab)} Jahreswerte; 2027 je EW: " +
          ", ".join(f"{k} {de(j27[k]['je_einwohner'])}" for k in kreise))


if __name__ == "__main__":
    main()
