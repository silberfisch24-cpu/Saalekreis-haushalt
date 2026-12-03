#!/usr/bin/env python3
"""T9 – A5 Treffsicherheit der Planung – Generator.

Plan gegen Ist beim Jahresergebnis 2019–2025, Liquiditätsprognosen der Pläne 2022–2027 gegen den tatsächlichen
Finanzmittelbestand, wandernde Finanzplanung für die Jahresergebnisse 2026–2028.
Liest nur (DBs, PDFs, Textfassungen); nutzt die Beleg-Funktionen aus erzeuge_a4_mittelabfluss.py.
Aufruf aus dem Repo-Root: python3 -I analysen/hauptbefunde/erzeuge_a5_treffsicherheit.py
"""
import csv
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import erzeuge_a4_mittelabfluss as a4  # noqa: E402

beleg, q, qs, pruefe, f1, mio, pz = a4.beleg, a4.q, a4.qs, a4.pruefe, a4.f1, a4.mio, a4.pz
ROOT, HIER, OUT = a4.ROOT, a4.HIER, a4.OUT


def zahl(s):
    return a4.zahl(s)


def mehrfach(key, kurz, regex):
    """Beleg mit mehreren Gruppen: liefert Liste der Werte."""
    import re
    beleg(key, kurz, regex)
    _, s, _ = a4.BELEGE[key]
    m = re.search(regex, a4.seiten(kurz)[s])
    return [zahl(g) for g in m.groups()]


def db_wert(db, zeile, jahr, art, plan="Ergebnisplan"):
    c = sqlite3.connect(f"file:{os.path.join(ROOT, db)}?mode=ro", uri=True)
    r = c.execute("select betrag_eur, seite from wert where ebene='gesamt' and plan=? and zeile_nr=? and jahr=? and art=?",
                  (plan, zeile, jahr, art)).fetchone()
    return r[0] / 1000, r[1]


# ---------------------------------------------------------------- Daten
def ergebnis():
    E = {}
    # Plan laut Haushaltssatzung (Vorbericht des übernächsten Plans, Rückblick)
    ertr = beleg("p2019", "HH2021E", r"Erträge und Aufwendungen in Höhe von ([\d.,]+) TEUR")
    E[("plan", 2019)] = 0.0  # Erträge = Aufwendungen
    pruefe("2019 ausgeglichen geplant (Erträge = Aufwendungen)", ertr > 0)
    E[("plan", 2020)] = -beleg("p2020", "HH2022", r"Haushaltsdefizit von ([\d.]+) EUR") / 1000
    E[("plan", 2021)] = -beleg("p2021", "HH2023", r"Haushaltsdefizit von ([\d.,]+) TEUR")
    E[("plan", 2022)] = -beleg("p2022", "HH2024K", r"Haushaltsdefizit von ([\d.,]+) TEUR")
    E[("plan", 2023)] = -beleg("p2023", "HH2025", r"Haushaltsdefizit von ([\d.,]+) TEUR")
    E[("plan", 2024)] = -beleg("p2024", "HH2026", r"Haushaltsdefizit von ([\d.,]+) TEUR")
    E[("plan", 2025)] = beleg("p2025", "HH2027", r"Haushaltsüberschuss von ([\d.,]+) TEUR")
    E[("nt", 2025)] = beleg("nt2025", "HH2027", r"Haushaltsüberschuss im Ergebnisplan um [\d.,]+ TEUR auf ([\d.,]+) TEUR")
    E[("plan", 2026)] = -beleg("p2026", "HH2027", r"Defizit im Ergebnis- ?haushalt in Höhe von ([\d.,]+) TEUR")
    E[("nt", 2026)] = -beleg("nt2026", "HH2027", r"Haushaltsdefizit im Ergebnisplan um [\d.,]+ TEUR auf ([\d.,]+) TEUR")
    E[("prog", 2026)] = beleg("prog2026", "HH2027", r"Ergebnisverbesserung von ca\. ([\d,]+) Mio") * 1000
    E[("plan", 2027)], E["s_p2027"] = db_wert("db/haushalt.sqlite", 22, 2027, "Ansatz")
    # Ist, bereinigt um gebundene Mittel (Aussage der Verwaltung im Vorbericht)
    E[("ber", 2019)] = beleg("b2019", "HH2021E", r"beläuft sich dieses auf voraussichtlich ([\d,]+) Mio") * 1000
    for j, kurz in ((2020, "HH2022"), (2021, "HH2023"), (2022, "HH2024K")):
        E[("ber", j)] = beleg(f"b{j}", kurz, r"Jahresergebnis \(abzüglich gebundener Mittel\) beträgt voraussichtlich ([\d,]+) Mio") * 1000
    E[("ber", 2023)] = -beleg("b2023", "HH2025", r"Jahresergebnis \(abzüglich gebundener Mittel\) beträgt minus ([\d,]+) Mio") * 1000
    E[("ber", 2024)] = beleg("b2024", "HH2026", r"Jahresergebnis \(abzüglich gebundener Mittel\) beträgt ([\d.,]+) TEUR")
    E[("ber", 2025)] = beleg("b2025", "HH2027", r"Jahresergebnis \(abzüglich gebundener Mittel\) beträgt ([\d.,]+) TEUR")
    # Ist laut Ergebnisrechnung (Jahresergebnis Z. 22)
    E[("ist", 2022)] = beleg("u2022", "HH2024K", r"22 = Jahresergebnis ([-\d.,]+) -17\.755\.200") / 1000
    E[("ist", 2023)] = beleg("u2023", "JA2023", r"Jahresergebnis -17\.755\.200 ([-\d.,]+)") / 1000
    E[("ist", 2024)] = beleg("u2024", "JA2024", r"Jahresergebnis -2\.111\.200 ([-\d.,]+)") / 1000
    E[("ist", 2025)], E["s_u2025"] = db_wert("db/haushalt.sqlite", 22, 2025, "Ergebnis")
    # Querprüfungen gegen spätere Pläne
    i24, s = db_wert("db/haushalt_2026.sqlite", 22, 2024, "Ergebnis")
    pruefe("Ist 2024 JA = HH 2026 Ergebnisspalte", abs(i24 - E[("ist", 2024)]) < 0.1, f"{i24:.1f} (HH2026_T1 S. {s})")
    n25, s = db_wert("db/haushalt_2026.sqlite", 22, 2025, "Ansatz")
    pruefe("Plan 2025 mit Nachtrag = HH 2026 Ansatzspalte", abs(n25 - E[("nt", 2025)]) < 0.1, f"{n25:.1f} (HH2026_T1 S. {s})")
    p26, s = db_wert("db/haushalt_2026.sqlite", 22, 2026, "Ansatz")
    pruefe("Plan 2026 Satzung = HH 2026", abs(p26 - E[("plan", 2026)]) < 0.1, f"{p26:.1f}")
    return E


def wandernd():
    """Jahresergebnis 2026–2028 in aufeinanderfolgenden Plänen."""
    W = {}
    v24 = mehrfach("fp24", "HH2024K", r"22 = Jahresergebnis 5\.438\.727,14 -17\.755\.200 -2\.111\.200 (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)")
    v25 = mehrfach("fp25", "HH2025", r"22 = Jahresergebnis -1\.232\.562,31 -2\.111\.200 ([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)")
    W["HH 2024"] = {2025: v24[0] / 1000, 2026: v24[1] / 1000, 2027: v24[2] / 1000}
    W["HH 2025"] = {2025: v25[0] / 1000, 2026: v25[1] / 1000, 2027: v25[2] / 1000, 2028: v25[3] / 1000}
    W["HH 2026"] = {j: db_wert("db/haushalt_2026.sqlite", 22, j, art)[0] for j, art in
                    ((2025, "Ansatz"), (2026, "Ansatz"), (2027, "Finanzplanung"), (2028, "Finanzplanung"), (2029, "Finanzplanung"))}
    W["HH 2027"] = {j: db_wert("db/haushalt.sqlite", 22, j, art)[0] for j, art in
                    ((2026, "Ansatz"), (2027, "Ansatz"), (2028, "Finanzplanung"), (2029, "Finanzplanung"), (2030, "Finanzplanung"))}
    W["s26"] = db_wert("db/haushalt_2026.sqlite", 22, 2027, "Finanzplanung")[1]
    W["s27"] = db_wert("db/haushalt.sqlite", 22, 2027, "Ansatz")[1]
    return W


def liquiditaet():
    """Finanzmittelbestand am Jahresende laut Vorbericht-Tabelle je Plan, dazu Ist."""
    rx = lambda n: r"Finanzmittelbestand " + " ".join([r"([-\d.,]+)"] * n)
    P = {}
    for plan, kurz, start, n in (("HH 2022", "HH2022", 2021, 5), ("HH 2023", "HH2023", 2021, 6), ("HH 2024", "HH2024K", 2022, 6),
                                 ("HH 2025", "HH2025", 2023, 6), ("HH 2026", "HH2026", 2024, 6), ("HH 2027", "HH2027", 2025, 6)):
        v = mehrfach(f"fmb_{plan[-4:]}", kurz, rx(n))
        P[plan] = {start + i: x for i, x in enumerate(v)}
    I = {}
    I[2021] = (P["HH 2023"][2021], q("fmb_2023") + " (vorläufig, erste Spalte)")
    I[2022] = (beleg("ja23_anf", "JA2023", r"Anfang des Haushaltsjahres 2023 beläuft sich auf ([\d.,]+) EUR") / 1000, q("ja23_anf"))
    I[2023] = (beleg("ja23_end", "JA2023", r"Finanzmittelbestand am Ende des Jahres ([\d.,]+) EUR") / 1000, q("ja23_end"))
    I[2024] = (beleg("ja24_end", "JA2024", r"Finanzmittelbestand am Ende des Jahres ([\d.,]+) EUR") / 1000, q("ja24_end"))
    v, s = db_wert("db/haushalt.sqlite", 30, 2025, "Ergebnis", "Finanzplan")
    I[2025] = (v, f"HH2027_T1 S. {s}")
    pruefe("Ist 2025 Z. 30 = Vorbericht-Tabelle HH 2027", abs(v - P["HH 2027"][2025]) < 0.1)
    pruefe("Ende 2022: HH 2024 ≈ JA 2023 (Anfangsbestand)", abs(P["HH 2024"][2022] - I[2022][0]) < 10, f"{P['HH 2024'][2022]} / {I[2022][0]:.1f}")
    return P, I


# ---------------------------------------------------------------- Grafiken
def je_einwohner(E):
    """D6 (Christian 03.12.2026 22:46): Jahresergebnis, Zuschussbedarf und Kreisumlage je Einwohner über die Jahre."""
    EW = {}
    v27 = mehrfach("ew27", "HH2027", r"Einwohner ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) EUR/EW")
    v26 = mehrfach("ew26", "HH2026", r"Einwohner ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) EUR/EW")
    for j, v in zip(range(2019, 2027), v26):
        EW[j] = (v, "ew26")
    for j, v in zip(range(2021, 2028), v27):
        EW[j] = (v, "ew27")
    pruefe("Einwohner 2021–2024: HH 2026 = HH 2027", all(v26[j - 2019] == v27[j - 2021] for j in range(2021, 2025)))
    pruefe("Einwohner 31.12.2025 = Überblick HH 2027", beleg("ew25_ueb", "HH2027", r"Einwohner: ([\d.]+) \(Stand 31\.12\.2025\)")
           == EW[2025][0])
    # Kreisumlage (Konto 418200) und Zuschussbedarf der Teilhaushalte 01–09 (Z. 25) aus den Vergleichsspalten
    quellen = {2023: ("db/haushalt_2025.sqlite", "HH2025_T1", "Ergebnis"), 2024: ("db/haushalt_2026.sqlite", "HH2026_T1", "Ergebnis"),
               2025: ("db/haushalt.sqlite", "HH2027_T1", "Ergebnis"), 2026: ("db/haushalt.sqlite", "HH2027_T1", "Ansatz"),
               2027: ("db/haushalt.sqlite", "HH2027_T1", "Ansatz")}
    KU, TH = {}, {}
    for j, (db, dok, art) in quellen.items():
        c = sqlite3.connect(f"file:{os.path.join(ROOT, db)}?mode=ro", uri=True)
        ku, sk = c.execute("select sum(betrag_eur), min(seite) from wert where dokument_id=? and ebene='konto' and "
                           "sachkonto='418200' and plan='Ergebnisplan' and jahr=? and art=?", (dok, j, art)).fetchone()
        rows = c.execute("select budget_kz, betrag_eur, seite from wert where dokument_id=? and ebene='budget' and "
                         "plan='Ergebnisplan' and zeile_nr=25 and jahr=? and art=?", (dok, j, art)).fetchall()
        ges = c.execute("select betrag_eur from wert where dokument_id=? and ebene='gesamt' and plan='Ergebnisplan' and "
                        "zeile_nr=22 and jahr=? and art=?", (dok, j, art)).fetchone()[0]
        pruefe(f"Teilhaushalte {j} = Jahresergebnis ({dok})", abs(sum(r[1] for r in rows) - ges) < 1)
        KU[j] = (ku / 1000, f"{dok} S. {sk}")
        TH[j] = (sum(r[1] for r in rows if r[0] != "10") / 1000,
                 f"{dok} S. " + ", ".join(str(r[2]) for r in rows if r[0] != "10"))
    return EW, KU, TH


def svg_ergebnis(E):
    W, H, L, R, O, U = 760, 360, 56, 16, 58, 44
    jahre = list(range(2019, 2028))
    vmin, vmax = -40000, 30000
    bw = (W - L - R) / len(jahre)
    sy = lambda v: O + (H - O - U) * (vmax - v) / (vmax - vmin)
    c_plan, c_ist = "#257de0", "#00b894"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<text x="16" y="22" font-size="15" font-weight="600" fill="#191919">Jahresergebnis: Plan gegen Ist (Mio. EUR)</text>',
         '<text x="16" y="40" fill="#666666">Plan = Haushaltssatzung; Ist = bereinigtes Jahresergebnis laut Vorbericht (ab 2022 dazu Ergebnisrechnung als Punkt)</text>']
    for v in range(vmin, vmax + 1, 10000):
        y = sy(v)
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{"#9c9c9c" if v == 0 else "#e6e6e6"}" stroke-width="1"/>')
        o.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end" fill="#666666">{v // 1000}</text>')
    for i, j in enumerate(jahre):
        x0 = L + i * bw + bw * 0.16
        w = bw * 0.32
        p = E[("plan", j)]
        y0, y1 = sy(0), sy(p)
        o.append(f'<rect x="{x0:.1f}" y="{min(y0, y1):.1f}" width="{w:.1f}" height="{abs(y1 - y0):.1f}" fill="{c_plan}" rx="3"/>')
        if ("ber", j) in E:
            b = E[("ber", j)]
            y2 = sy(b)
            x1 = x0 + w + 3
            o.append(f'<rect x="{x1:.1f}" y="{min(y0, y2):.1f}" width="{w:.1f}" height="{max(1, abs(y2 - y0)):.1f}" fill="{c_ist}" rx="3"/>')
            if ("ist", j) in E:
                o.append(f'<circle cx="{x1 + w / 2:.1f}" cy="{sy(E[("ist", j)]):.1f}" r="4.5" fill="#191919" stroke="#ffffff" stroke-width="2"/>')
            d = b - p
            o.append(f'<text x="{x0 + w + 1.5:.1f}" y="{min(y0, y1, y2) - 6:.1f}" text-anchor="middle" fill="#191919" font-weight="600">+{f1(d / 1000)}</text>')
        o.append(f'<text x="{L + i * bw + bw / 2:.1f}" y="{H - U + 18:.1f}" text-anchor="middle" fill="#191919">{j}</text>')
    o.append(f'<rect x="{L}" y="{H - 16}" width="12" height="12" rx="2" fill="{c_plan}"/><text x="{L + 17}" y="{H - 6}" fill="#191919">Plan (Satzung)</text>')
    o.append(f'<rect x="{L + 130}" y="{H - 16}" width="12" height="12" rx="2" fill="{c_ist}"/><text x="{L + 147}" y="{H - 6}" fill="#191919">Ist bereinigt</text>')
    o.append(f'<circle cx="{L + 266}" cy="{H - 10}" r="4.5" fill="#191919"/><text x="{L + 276}" y="{H - 6}" fill="#191919">Ist laut Ergebnisrechnung</text>')
    o.append(f'<text x="{W - R}" y="{H - 6}" text-anchor="end" fill="#666666">Zahl über dem Balken: Ist minus Plan</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_liqui(P, I):
    W, H, L, R, O, U = 760, 380, 56, 120, 58, 40
    jahre = list(range(2021, 2031))
    vmin, vmax = -140000, 120000
    sx = lambda j: L + (W - L - R) * (j - 2021) / (2030 - 2021)
    sy = lambda v: O + (H - O - U) * (vmax - v) / (vmax - vmin)
    ramp = {"HH 2022": "#c6d9f2", "HH 2023": "#a3c3ec", "HH 2024": "#7eaae3", "HH 2025": "#5590dc", "HH 2026": "#2f73cc", "HH 2027": "#1d4f94"}
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<text x="16" y="22" font-size="15" font-weight="600" fill="#191919">Finanzmittelbestand zum Jahresende: Prognosen der Pläne gegen Ist (Mio. EUR)</text>',
         '<text x="16" y="40" fill="#666666">Blau = Vorschau im Vorbericht des jeweiligen Plans (heller = älter); grün = Ist</text>']
    for v in range(vmin, vmax + 1, 20000):
        y = sy(v)
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{"#9c9c9c" if v == 0 else "#e6e6e6"}" stroke-width="1"/>')
        o.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end" fill="#666666">{v // 1000}</text>')
    for j in jahre:
        o.append(f'<text x="{sx(j):.1f}" y="{H - U + 18:.1f}" text-anchor="middle" fill="#191919">{j}</text>')
    for plan, werte in P.items():
        pts = " ".join(f"{sx(j):.1f},{sy(v):.1f}" for j, v in sorted(werte.items()))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{ramp[plan]}" stroke-width="2"/>')
        jl = max(werte)
        o.append(f'<text x="{sx(jl) + 6:.1f}" y="{sy(werte[jl]) + 4:.1f}" fill="#191919">{plan}</text>')
    pts = " ".join(f"{sx(j):.1f},{sy(v[0]):.1f}" for j, v in sorted(I.items()))
    o.append(f'<polyline points="{pts}" fill="none" stroke="#00b894" stroke-width="3"/>')
    for j, v in sorted(I.items()):
        o.append(f'<circle cx="{sx(j):.1f}" cy="{sy(v[0]):.1f}" r="4.5" fill="#00b894" stroke="#ffffff" stroke-width="2"/>')
    o.append(f'<text x="{sx(2025) + 8:.1f}" y="{sy(I[2025][0]) + 4:.1f}" fill="#191919" font-weight="600">Ist {f1(I[2025][0] / 1000)}</text>')
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- Bericht
def je_ew_text(E, EW, KU, TH, w):
    eur = lambda teur, j: f"{teur * 1000 / EW[j][0]:,.0f}".replace(",", ".")
    w("## 4. Je Einwohner\n")
    w("Jahresergebnis, Zuschussbedarf der Fachbereiche (Teilhaushalte 01–09, Ergebnis Z. 25) und Kreisumlage, je Einwohner "
      "gerechnet [R]. Einwohnerzahl wie in den Verschuldungstabellen der Pläne. EUR je Einwohner, gerundet.\n")
    w("| Jahr | Einwohner | Jahresergebnis Plan | Jahresergebnis Ist | Zuschussbedarf TH 01–09 | Kreisumlage |")
    w("|---|---:|---:|---:|---:|---:|")
    for j in range(2019, 2028):
        ist = E.get(("ist", j), E.get(("ber", j)))
        mark = "" if ("ist", j) in E else " ¹" if ist is not None else ""
        plan = E.get(("nt", j), E.get(("plan", j)))
        w(f"| {j}{' (Plan)' if j >= 2026 else ''} | {f'{EW[j][0]:,.0f}'.replace(',', '.')} | "
          f"{eur(plan, j) if plan is not None else '–'} | {(eur(ist, j) + mark) if ist is not None and j <= 2025 else '–'} | "
          f"{eur(TH[j][0], j) if j in TH else '–'} | {eur(KU[j][0], j) if j in KU else '–'} |")
    w("")
    w(f"¹ bereinigtes Ergebnis laut Vorbericht (Abschnitt 1). Spalte Jahresergebnis Plan: Satzung, 2025 und 2026 nach Nachtrag. Spalten Zuschussbedarf und Kreisumlage: 2026 Ansatz der Satzung ohne Nachtrag. Belege Einwohner: "
      f"2019–2020 {q('ew26')}, 2021–2027 {q('ew27')}. Zuschussbedarf (Teilhaushalte 01–09): 2023 {TH[2023][1]}; 2024 "
      f"{TH[2024][1]}; 2025–2027 {TH[2025][1]}. Kreisumlage (Konto 418200): 2023 {KU[2023][1]}, 2024 {KU[2024][1]}, 2025–2027 "
      f"{KU[2025][1]}. 2023 und 2024 Ist laut Ergebnisspalte des Folgeplans, 2025 vorläufig.\n")
    a, b = TH[2023][0] * 1000 / EW[2023][0], TH[2027][0] * 1000 / EW[2027][0]
    w(f"- **Zuschussbedarf:** Je Einwohner steigt er von {eur(-TH[2023][0], 2023)} EUR (Ist 2023) auf {eur(-TH[2027][0], 2027)} EUR "
      f"(Plan 2027), um {pz(b / a - 1)} [R]. Absolut sind es {pz(TH[2027][0] / TH[2023][0] - 1)}; der Unterschied kommt von der "
      f"sinkenden Einwohnerzahl ({f'{EW[2023][0]:,.0f}'.replace(',', '.')} auf {f'{EW[2027][0]:,.0f}'.replace(',', '.')}) [R].")
    w(f"- **Kreisumlage:** {eur(KU[2023][0], 2023)} EUR je Einwohner 2023, {eur(KU[2024][0], 2024)} EUR 2024, "
      f"{eur(KU[2025][0], 2025)} EUR 2025 und {eur(KU[2027][0], 2027)} EUR im Plan 2027 [R]. Der Sprung 2025 ist ein Ausreißer: "
      f"Die Kreisumlage 2025 betrug {mio(KU[2025][0])} Mio. EUR ({KU[2025][1]}) gegenüber {mio(KU[2024][0])} Mio. EUR 2024. [KI] Er "
      "passt zur stark gestiegenen Steuerkraft einzelner Gemeinden, vor allem Leunas (Analyse T7); er ist kein Dauerzustand, "
      "wie der niedrigere Ansatz 2027 zeigt.")
    w(f"- **Plausibilität:** Die Einwohnerzahl 2022 und 2023 ist in allen Plänen gleich ({f'{EW[2022][0]:,.0f}'.replace(',', '.')}); "
      "die Pläne haben 2023 offenbar keinen neuen Stand eingesetzt [E]. Für 2026 und 2027 nutzt der Plan Prognosen. Der "
      "Vergleich mit anderen Landkreisen Sachsen-Anhalts (Statistisches Landesamt, Jahresrechnungsstatistik) war heute Nacht "
      "nicht möglich, weil die Quelle aus der Arbeitsumgebung nicht erreichbar ist; er ist als offener Punkt vermerkt.\n")


def bericht(E, W, P, I, X):
    jahre = range(2019, 2026)
    diff = {j: E[("ber", j)] - E[("plan", j)] for j in jahre}
    mittel = sum(diff.values()) / len(diff)
    pruefe("alle Jahre 2019–2025 Ist bereinigt besser als Plan", all(d > 0 for d in diff.values()))
    d_nt25 = E[("ber", 2025)] - E[("nt", 2025)]
    p27 = E[("plan", 2027)]
    L = []
    w = L.append
    w("# A5 – Treffsicherheit der Planung: Wie gut treffen Plan und Prognose das Ist?\n")
    w("*T9 · Stand 03.12.2026 · erzeugt von `erzeuge_a5_treffsicherheit.py` · Mio. EUR · Belege als dokument_id und Seite "
      "(PDF-Seite; Textfassungen mit Seitenzahl der Fassung, Pläne 2020–2023 nur als Textfassung, Seiten ungeprüft). "
      "Kennzeichnung: ohne Zusatz = Fakt, [R] = eigene Rechnung, [KI] = Einschätzung.*\n")
    w("## Kernaussage\n")
    w(f"**Der Kreis hat sein Jahresergebnis seit 2019 in jedem Jahr zu schlecht geplant.** Das bereinigte Ist lag 2019–2025 jedes "
      f"Jahr über der Haushaltssatzung, um {f1(min(diff.values()) / 1000)} bis {f1(max(diff.values()) / 1000)} Mio. EUR, im Mittel um "
      f"{f1(mittel / 1000)} Mio. EUR [R]. **Noch deutlicher verfehlen die Liquiditätsprognosen:** Die Pläne 2022 und 2023 sagten für "
      f"Ende 2025 einen negativen Finanzmittelbestand voraus ({f1(P['HH 2022'][2025] / 1000)} und {f1(P['HH 2023'][2025] / 1000)} "
      f"Mio. EUR). Tatsächlich lagen Ende 2025 {f1(I[2025][0] / 1000)} Mio. EUR auf den Konten ({I[2025][1]}).\n")
    w(f"Für das geplante Defizit 2027 von {f1(-p27 / 1000)} Mio. EUR heißt das [KI]: Setzt sich das Muster fort, fällt das Ist um "
      f"rund {f1(mittel / 1000)} Mio. EUR besser aus. Ein großer Teil der Verbesserung ist aber kein Sparen, sondern nicht "
      "ausgegebenes Geld (unbesetzte Stellen, nicht abgeflossene Mittel, A4). Er verschiebt Ausgaben, statt sie zu streichen.\n")
    w("## 1. Jahresergebnis: Plan gegen Ist 2019–2025\n")
    w("![Jahresergebnis Plan gegen Ist](out/a5_ergebnis.svg)\n")
    w("| Jahr | Plan (Satzung) | Plan nach Nachtrag | Ist bereinigt (Vorbericht) | Ist laut Ergebnisrechnung | Ist bereinigt minus Plan [R] |")
    w("|---|---:|---:|---:|---:|---:|")
    for j in jahre:
        nt = mio(E[("nt", j)]) if ("nt", j) in E else "–"
        ist = (mio(E[("ist", j)]) + (" (vorläufig) ²" if j == 2025 else "")) if ("ist", j) in E else "–"
        w(f"| {j} | {mio(E[('plan', j)])} | {nt} | {mio(E[('ber', j)])} | {ist} | {'+' if diff[j] > 0 else ''}{mio(diff[j])} |")
    w(f"| 2026 | {mio(E[('plan', 2026)])} | {mio(E[('nt', 2026)])} | Prognose der Verwaltung: rund {mio(E[('prog', 2026)])} besser | – | – |")
    w(f"| 2027 | {mio(p27)} | – | – | – | – |")
    w("")
    w("Belege Plan: " + "; ".join(f"{j} {q('p' + str(j))}" for j in range(2019, 2027)) + f"; 2027 HH2027_T1 S. {E['s_p2027']}. "
      f"Nachträge: 2025 {q('nt2025')}, 2026 {q('nt2026')}. Ist bereinigt: " + "; ".join(f"{j} {q('b' + str(j))}" for j in jahre)
      + f". Ergebnisrechnung: 2022 {q('u2022')}, 2023 {q('u2023')}, 2024 {q('u2024')}, 2025 HH2027_T1 S. {E['s_u2025']}. "
      "² 2022–2024 aus dem Jahresabschluss bzw. dessen Ergebnis laut Folgeplan; 2025 vorläufig laut Ergebnisspalte des "
      "HH 2027, der Jahresabschluss 2025 liegt noch nicht vor. "
      f"Prognose 2026: {q('prog2026')}. 2019 war ausgeglichen geplant (Erträge gleich Aufwendungen, {q('p2019')}).\n")
    w("**Treiber.** Die Vorberichte nennen jedes Jahr dieselben Quellen der Verbesserung: das Personalbudget (unbesetzte Stellen), "
      "Bildung/Schulen, SGB II, Bauordnung und zentrale Finanzleistungen (HH2026_T1 S. 19; HH2027_T1 S. 19/20). Hinzu kommen nicht "
      "verbrauchte Mittel, die als Übertrag ins Folgejahr gehen (A4 Abschnitt 4).\n")
    w(f"**Gegenbewegung.** Die Verwaltung rechnet die Verbesserung inzwischen selbst ein: Für 2026 erwartet sie rund "
      f"{mio(E[('prog', 2026)])} Mio. EUR Verbesserung und zählt sie für den Ausgleich 2027 mit ({q('prog2026')}). Das entspricht "
      f"dem Muster der Vorjahre [R]. Je mehr davon schon eingeplant ist, desto weniger Puffer bleibt.\n")
    w(f"**Auffälligkeit.** 2025 ist das einzige Jahr mit geplantem Überschuss ({mio(E[('plan', 2025)])} Mio. EUR). Der Nachtrag senkte "
      f"ihn auf {mio(E[('nt', 2025)])} Mio. EUR, das bereinigte Ist lag dann {mio(d_nt25)} Mio. EUR darüber [R]. Gebundene Mittel machen "
      f"2025 den Unterschied zwischen Ergebnisrechnung ({mio(E[('ist', 2025)])}) und bereinigtem Ergebnis "
      f"({mio(E[('ber', 2025)])}) aus [R].\n")
    w("## 2. Liquidität: Prognosen der Pläne gegen den tatsächlichen Bestand\n")
    w("![Finanzmittelbestand Prognosen gegen Ist](out/a5_liquiditaet.svg)\n")
    alle = sorted({j for v in P.values() for j in v})
    w("| Plan | " + " | ".join(str(j) for j in alle) + " | Beleg |")
    w("|---|" + "---:|" * len(alle) + "---|")
    for plan, werte in P.items():
        w(f"| {plan} | " + " | ".join(mio(werte[j]) if j in werte else "" for j in alle) + f" | {q('fmb_' + plan[-4:])} |")
    w("| **Ist** | " + " | ".join(f"**{mio(I[j][0])}**" if j in I else "" for j in alle) + " | siehe unten |")
    w("")
    w("Ist: " + "; ".join(f"{j} {v[1]}" for j, v in sorted(I.items())) + ". Die erste Spalte jedes Plans ist das Ist oder eine "
      "Schätzung des Vor- bzw. Vorvorjahres.\n")
    w(f"- **Fakt:** Jeder Plan seit 2022 sagt ein Abschmelzen des Bestands voraus, die Pläne 2022 bis 2025 einen negativen Bestand "
      f"in ihrem letzten Jahr. Eingetreten ist das Gegenteil: Der Bestand stieg von {mio(I[2021][0])} (2021) auf {mio(I[2025][0])} "
      f"Mio. EUR (2025).")
    w(f"- **Größte Fehlprognose [R]:** Für Ende 2025 erwarteten HH 2025 {mio(P['HH 2025'][2025])} und HH 2026 "
      f"{mio(P['HH 2026'][2025])} Mio. EUR; das Ist lag {mio(I[2025][0] - P['HH 2026'][2025])} Mio. EUR über der jüngsten Prognose.")
    w(f"- **Ursachen [R, KI]:** Einen großen Teil erklärt der Investitionsübertrag nach 2026 von 51,3 Mio. EUR "
      "(2024 nach 2025: 24,1 Mio. EUR, A4), den übrigen das bessere Jahresergebnis; eine genaue Aufteilung gibt der Plan nicht her. Das Geld ist größtenteils gebunden (A2: rund 80 % Ende 2025) und wird später fällig.")
    w(f"- **Zwei Quellen, zwei Werte:** Für Ende 2023 nennt HH 2025 {mio(P['HH 2025'][2023])} Mio. EUR, der Jahresabschluss "
      f"{mio(I[2023][0])} Mio. EUR ({I[2023][1]}). Für Ende 2024 nennt HH 2026 {mio(P['HH 2026'][2024])}, der Jahresabschluss "
      f"{mio(I[2024][0])} Mio. EUR ({I[2024][1]}; Unterschied {f1(abs(I[2024][0] - P['HH 2026'][2024]))} TEUR). Der Plan erklärt die Abweichung 2023 von {mio(I[2023][0] - P['HH 2025'][2023])} Mio. EUR nicht "
      "→ Frage an die Kämmerei.\n")
    w("## 3. Wandernde Finanzplanung: dasselbe Jahr in aufeinanderfolgenden Plänen\n")
    ziel = [2025, 2026, 2027, 2028]
    w("| Jahresergebnis für | " + " | ".join(str(j) for j in ziel) + " |")
    w("|---|" + "---:|" * len(ziel))
    for plan in ("HH 2024", "HH 2025", "HH 2026", "HH 2027"):
        w(f"| laut {plan} | " + " | ".join(mio(W[plan][j]) if j in W[plan] else "" for j in ziel) + " |")
    w(f"| Ist / Stand | {mio(E[('ist', 2025)])} (Ist) | {mio(E[('nt', 2026)])} (Nachtrag) | | |")
    w("")
    w(f"Belege: HH 2024 {q('fp24')}, HH 2025 {q('fp25')}, HH 2026 HH2026_T1 S. {W['s26']}, HH 2027 HH2027_T1 S. {W['s27']}.\n")
    w(f"- Für 2027 wurde das Defizit zunächst mit rund {mio(-W['HH 2024'][2027])} Mio. EUR erwartet (HH 2024 und 2025), dann mit "
      f"{mio(-W['HH 2026'][2027])} (HH 2026), jetzt mit {mio(-W['HH 2027'][2027])} Mio. EUR [R]. Der Sprung kam mit dem Plan 2026.")
    w(f"- Für 2028 verbesserte sich die Erwartung von {mio(W['HH 2026'][2028])} (HH 2026) auf {mio(W['HH 2027'][2028])} Mio. EUR "
      "(HH 2027) [R].")
    w("- [KI] Die mittelfristige Planung ist eine Fortschreibung mit Sicherheitsabschlag, keine Prognose. Für Entscheidungen ist "
      "der Abstand zwischen Plan und Ist der Vorjahre aussagekräftiger als die Finanzplanungsjahre selbst.\n")
    je_ew_text(E, *X, w)
    w("## 5. Faktencheck\n")
    w("| Aussage | Quelle | Zahlen | Bewertung |")
    w("|---|---|---|---|")
    w(f"| „In Abhängigkeit des Mittelabflusses ist davon auszugehen, dass der Landkreis ab dem HHJ 2028/2029 Liquiditätskredite in "
      f"Anspruch nehmen muss.“ | {q('liq2027')} | Vorgängerpläne erwarteten negative Bestände ab 2024 (HH 2022), 2025 (HH 2023) "
      f"und 2026 (HH 2026, {mio(P['HH 2026'][2026])}); eingetreten ist keiner | **nicht widerlegt, aber bisher jedes Jahr zu früh "
      "erwartet.** Die Verwaltung knüpft die Aussage selbst an den Mittelabfluss; der ist seit Jahren gering (A4). |")
    w(f"| Rückblick jedes Vorberichts: Die Jahresrechnung weist „gegenüber der Planung ein besseres Ergebnis aus“ | "
      f"{q('b2024')}, {q('b2025')} | 7 von 7 Jahren besser, im Mittel +{mio(mittel)} Mio. EUR [R] | **bestätigt.** |")
    w(f"| Für 2026 „voraussichtliche Ergebnisverbesserung von ca. 10,0 Mio. EUR“ | {q('prog2026')} | Mittel der Vorjahre "
      f"+{mio(mittel)} Mio. EUR [R] | **plausibel.** Sie liegt im Rahmen der Vorjahre, ist aber schon für den Ausgleich 2027 verplant (A1). |")
    w("")
    w("## 6. Einordnung\n")
    w("1. **[KI] Die Planung ist vorsichtig, nicht falsch.** Ansätze sind Obergrenzen; Vakanzen, Verzögerungen und Mehrerträge "
      "fallen fast immer zugunsten des Ist aus. Das Haushaltsrecht verlangt diese Vorsicht.")
    w("2. **[KI] Für die Bewertung des Defizits 2027 heißt das:** Das Ist dürfte besser ausfallen als −35,0 Mio. EUR. Für die Frage, "
      "ob die Rücklage reicht (A1), ist aber nur ein Teil dieser Verbesserung nachhaltig. Belastbar wird das erst mit dem "
      "Jahresabschluss 2025 und dem Controlling 2026.")
    w("3. **[KI] Bei der Liquidität** ist der Abstand am größten, weil sich zwei vorsichtige Annahmen addieren: volle Ansätze im "
      "Ergebnis und voller Abfluss der Investitionen.\n")
    w("## Offene Punkte\n")
    w("- Ist 2019–2021 nur als vorläufiges, bereinigtes Ergebnis aus den Vorberichten; Jahresabschlüsse 2019–2022 liegen nicht im Repo.")
    w("- Differenz Finanzmittelbestand Ende 2023 zwischen HH 2025 und Jahresabschluss 2023 (Frage an die Kämmerei).")
    w("- Plan-Ist je Produkt 2024 und 2025: A3 Abschnitt 2.")
    w("- Vergleich je Einwohner mit anderen Landkreisen Sachsen-Anhalts (Statistisches Landesamt, Jahresrechnungsstatistik "
      "6L202): Quelle aus der Arbeitsumgebung nicht erreichbar; nachholen, sobald zugänglich (z. B. über Christians PC).")
    return "\n".join(L) + "\n"


def main():
    E = ergebnis()
    W = wandernd()
    P, I = liquiditaet()
    beleg("liq2027", "HH2027", r"In Abhängigkeit des Mittelabflusses ist davon auszugehen, dass der Landkreis ab dem HHJ 2028/2029", None)
    X = je_einwohner(E)
    md = bericht(E, W, P, I, X)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(HIER, "A5_TREFFSICHERHEIT.md"), "w", encoding="utf-8").write(md)
    open(os.path.join(OUT, "a5_ergebnis.svg"), "w", encoding="utf-8").write(svg_ergebnis(E))
    open(os.path.join(OUT, "a5_liquiditaet.svg"), "w", encoding="utf-8").write(svg_liqui(P, I))
    with open(os.path.join(OUT, "a5_reihen.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["reihe", "quelle", "jahr", "wert_teur"])
        for (art, j), v in sorted((k, v) for k, v in E.items() if isinstance(k, tuple)):
            wr.writerow([f"jahresergebnis_{art}", "", j, f"{v:.1f}"])
        for plan, werte in P.items():
            for j, v in sorted(werte.items()):
                wr.writerow(["finanzmittelbestand_prognose", plan, j, f"{v:.1f}"])
        for j, (v, b) in sorted(I.items()):
            wr.writerow(["finanzmittelbestand_ist", b, j, f"{v:.1f}"])
        for plan in ("HH 2024", "HH 2025", "HH 2026", "HH 2027"):
            for j, v in sorted(W[plan].items()):
                wr.writerow(["jahresergebnis_wandernd", plan, j, f"{v:.1f}"])
    fehler = [p for p in a4.PRUEF if not p[1]]
    with open(os.path.join(OUT, "a5_pruefungen.txt"), "w", encoding="utf-8") as f:
        f.write(f"A5 Prüfungen: {len(a4.PRUEF) - len(fehler)}/{len(a4.PRUEF)} OK\n")
        for n, ok, i in a4.PRUEF:
            f.write(f"{'OK  ' if ok else 'FEHL'} {n} {i}\n")
    print(f"A5 Prüfungen: {len(a4.PRUEF) - len(fehler)}/{len(a4.PRUEF)} OK")
    for n, ok, i in fehler:
        print("FEHL", n, i)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
