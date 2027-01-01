#!/usr/bin/env python3
"""T24 – Daten und Grafik für Abschnitt 3-02 „Kreisumlage: rechtliche Grenze und Belastbarkeit der Gemeinden“
(Einleitungsteil der Gesamtanalyse, Teil 3 Handlungsrahmen).

Rechnet die Belastungsgrenze nach § 99 Abs. 3 Satz 4–6 KVG LSA (Neunjahrestest) und die Gleichrang-Lage für
Hebesatzerhöhungen von 0, 5 und 10 Punkten ab 2028. Alle Eingangswerte kommen aus Originaldokumenten bzw. aus
der DB und gemergten Ausgaben (kein Abtippen):
  - Salden aus laufender Verwaltungstätigkeit 2019–2027 je Gemeinde: DB gemeinde_wert (HH2027_ANL3_ANH2 S. 1)
  - Plan 2025 der Gemeinden (Prüfung der Planungsgüte): raw/pdf/2026_Beschluss_Anl3-Anh2 (REG_2026_…_Anh2 S. 1)
  - Kreisumlage 2027 je Gemeinde: T7 zeitreihe_kreisumlage_gemeinden.csv (HH2027_ANL3 S. 3)
  - Einwohner 31.12.2025: T7 kreisumlage_je_einwohner.csv (HH2027_T1 S. 7)
  - Umlagegrundlagen 2027, Abschöpfungsquoten 2018–2025, Ergebnisplan Kreis: DB seite (HH2027_ANL3 S. 3, 4–5, 8)
  - Wert eines Hebesatzpunkts 2028–2032: Teil 6 Grundannahmen, daten/6-ZAHLEN.json, Szenario a (T19);
    solange 6-ZAHLEN.json nicht auf main liegt, gelten die Konstanten PUNKTWERT_6 (werden gegengeprüft)

Annahmen [A] und Modellrechnungen [M] stehen in daten/3-02.json unter "annahmen".
Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_3-03.py
Schreibt: gesamtanalyse/0_einleitung/3_handlungsrahmen/{daten/3-02.json, grafiken/3-02_1.svg}
"""
import csv
import json
import re
import sqlite3
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ZIEL = ROOT / "gesamtanalyse" / "0_einleitung" / "3_handlungsrahmen"
DB = ROOT / "db" / "haushalt.sqlite"
T7 = ROOT / "analysen" / "leuna_kreisumlage"
C01 = ROOT / "gesamtanalyse" / "C_risiken_szenarien" / "archiv" / "daten" / "C-01.json"   # archiviert 23.12.2026
C02 = C01.with_name("C-02.json")
ZAHLEN_6 = ROOT / "gesamtanalyse" / "0_einleitung" / "6_grundannahmen" / "daten" / "6-ZAHLEN.json"
# Mio. EUR je Hebesatzpunkt, Szenario a (Einnahmen wie bisher), aus 6-ZAHLEN.json (T19) übernommen
PUNKTWERT_6 = {2028: 2.56, 2029: 2.66, 2030: 3.02, 2031: 3.14, 2032: 3.26}
PDF_2026_ANH2 = ROOT / "raw" / "pdf" / "2026_Beschluss_Anl3-Anh2_Saldo-lfd-Verwaltungstaetigkeit.pdf"
SKRIPT = "gesamtanalyse/werkzeuge/erzeuge_3-03.py"

# Erhöhungspfade: Jahr → Punkte über dem Satz 2027 (gilt ab diesem Jahr, bis der nächste Eintrag greift)
PFADE = {
    "ohne Erhöhung": {},
    "+10 ab 2028": {2028: 10},
    "+5 ab 2028": {2028: 5},
    "+5 ab 2028, +10 ab 2030": {2028: 5, 2030: 10},
    "+10 ab 2029": {2029: 10},
    "+10 ab 2030": {2030: 10},
    "+4 ab 2028, +7 ab 2030, +10 ab 2032": {2028: 4, 2030: 7, 2032: 10},
}
JAHRE_TEST = list(range(2027, 2033))       # Festsetzungsjahre, Fenster = Jahr-8 … Jahr (§ 99 Abs. 3 Satz 6)
NAMEN = {"Mücheln (Geiseltal)": "Mücheln"}  # T7-Schreibweise → Schreibweise Anhang 2
FEHLER = []


def zahl(s):
    """'1.234,5' / '-97.099,1' → float (TEUR)."""
    return float(s.replace(".", "").replace(",", "."))


def seite(con, dok, s):
    return con.execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()[0]


# ------------------------------------------------------------------ Eingangsdaten
def lies_salden(con):
    sal = {}
    for gem, jahr, wert in con.execute(
            "select gemeinde, jahr, wert from gemeinde_wert where dokument_id='HH2027_ANL3_ANH2' "
            "and merkmal='Saldo laufende Verwaltungstätigkeit'"):
        sal.setdefault(gem, {})[jahr] = wert
    if len(sal) != 20 or any(len(v) != 9 for v in sal.values()):
        FEHLER.append("Anhang 2: nicht 20 Gemeinden × 9 Jahre")
    return sal


def lies_plan_2025():
    """Plan 2025 der Gemeinden aus dem Abwägungsanhang zum HH 2026 (für den Plan-Ist-Vergleich)."""
    import pdfplumber
    with pdfplumber.open(PDF_2026_ANH2) as pdf:
        text = pdf.pages[0].extract_text()
    plan = {}
    for zeile in text.splitlines()[2:]:
        m = re.match(r"^(.+?)\s+((?:-?[\d.]+,\d|keine Planung)(?:\s+(?:-?[\d.]+,\d|keine Planung)){8})$", zeile)
        if not m:
            continue
        werte = re.findall(r"-?[\d.]+,\d|keine Planung", m.group(2))
        plan[m.group(1).strip()] = None if werte[7] == "keine Planung" else zahl(werte[7])
    if len(plan) != 20:
        FEHLER.append(f"Plan 2025 (Anhang 2 zum HH 2026): {len(plan)} statt 20 Gemeinden gelesen")
    return plan


def lies_t7():
    ku, ew = {}, {}
    with open(T7 / "zeitreihe_kreisumlage_gemeinden.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["jahr"] == "2027":
                ku[NAMEN.get(r["gemeinde"], r["gemeinde"])] = float(r["kreisumlage_eur"]) / 1000  # TEUR
    with open(T7 / "kreisumlage_je_einwohner.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["jahr"] == "2027":
                ew[NAMEN.get(r["gemeinde"], r["gemeinde"])] = int(r["einwohner"])
    return ku, ew


def lies_anl3(con):
    s3 = seite(con, "HH2027_ANL3", 3)
    m = re.search(r"Schlüsselzuweisungen\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\s*\n([\d.]+)\s+([\d.]+)\s+([\d.]+)", s3)
    grundlagen_2027 = int(m.group(3).replace(".", "")) / 1000  # TEUR
    m = re.search(r"gesamt\s+([\d.]+)\s+([\d.]+)", s3)
    ku_2027 = int(m.group(1).replace(".", "")) / 1000
    s8 = seite(con, "HH2027_ANL3", 8)
    m = re.search(r"2024 2025\s*\n([-\d.,]+) ([-\d.,]+) ([-\d.,]+) ([-\d.,]+) ([-\d.,]+) ([-\d.,]+) ([-\d.,]+)", s8)
    kreis = dict(zip([2024, 2025, 2026, 2027, 2028, 2029, 2030], [zahl(x) for x in m.groups()]))
    s45 = seite(con, "HH2027_ANL3", 4) + "\n" + seite(con, "HH2027_ANL3", 5)
    quote = {}
    for name, q in re.findall(r"^([A-ZÄÖÜa-zäöü][^\n\d]*?)\s+[\d.]+\s+[\d.]+\s+(\d{2},\d{2})$", s45, re.M):
        quote[name.strip()] = zahl(q)
    m = re.search(r"^([\d.]+) ([\d.]+) (\d{2},\d{2})$", s45, re.M)
    quote_gesamt = zahl(m.group(3))
    return grundlagen_2027, ku_2027, kreis, quote, quote_gesamt


# ------------------------------------------------------------------ Rechnung
def punkte_im_jahr(pfad, jahr):
    return max([p for j, p in pfad.items() if j <= jahr], default=0)


def neunjahrestest(salden, festsetzungsjahr, fortschreibung, anteil, pfad):
    """Gemeinden mit weniger als 3 bzw. 0 ausgeglichenen Salden (> 0) im Fenster festsetzungsjahr-8 … festsetzungsjahr.
    fortschreibung[g] = angenommener Saldo ab 2028 ohne Erhöhung (TEUR); anteil[g] = Anteil an der Kreisumlage;
    Mehrbelastung = Punkte × Punktwert des Jahres (Mio. EUR) × 1000 × Anteil (TEUR)."""
    unter3, null = [], 0
    for gem, reihe in salden.items():
        pos = 0
        for j in range(festsetzungsjahr - 8, festsetzungsjahr + 1):
            v = reihe[j] if j <= 2027 else fortschreibung[gem]
            pk = punkte_im_jahr(pfad, j)
            if pk:
                v -= pk * PUNKTWERT_6[min(j, 2032)] * 1000 * anteil[gem]
            pos += v > 0
        if pos < 3:
            unter3.append(gem)
        null += pos == 0
    return sorted(unter3), null


def main():
    con = sqlite3.connect(DB)
    salden = lies_salden(con)
    plan25 = lies_plan_2025()
    ku, ew = lies_t7()
    grundlagen, ku_gesamt, kreis, quote, quote_gesamt = lies_anl3(con)
    c01 = json.loads(C01.read_text(encoding="utf-8"))
    if ZAHLEN_6.exists():
        z6 = json.loads(ZAHLEN_6.read_text(encoding="utf-8"))["szenarien"]["a"]["mio_je_hebesatzpunkt"]
        for j, v in PUNKTWERT_6.items():
            if abs(float(z6[str(j)]) - v) > 0.005:
                FEHLER.append(f"Punktwert {j}: Konstante {v} ≠ 6-ZAHLEN.json {z6[str(j)]}")
    punkt = {2027: grundlagen / 100 / 1000, **PUNKTWERT_6}                                     # Mio. EUR
    for j in (2028, 2032):  # Gegenprobe Teil C (gerundet)
        if abs(c01["hebesatzpunkt_mio"][str(j)] - PUNKTWERT_6[j]) > 0.06:
            FEHLER.append(f"Punktwert {j}: C-01 {c01['hebesatzpunkt_mio'][str(j)]} ≠ Teil 6 {PUNKTWERT_6[j]}")
    if set(ku) != set(salden):
        FEHLER.append(f"Gemeindenamen T7 ≠ Anhang 2: {sorted(set(ku) ^ set(salden))}")
    if abs(sum(ku.values()) - ku_gesamt) > 1:
        FEHLER.append(f"Summe KU je Gemeinde {sum(ku.values()):.1f} ≠ gesamt {ku_gesamt:.1f} TEUR")

    anteil = {gm: ku[gm] / ku_gesamt for gm in ku}
    # Mehrbelastung 2028 je Gemeinde in TEUR je Hebesatzpunkt [M] (für Gleichrang 2028)
    last = {gm: punkt[2028] * 1000 * anteil[gm] for gm in ku}
    # Empfindlichkeit [M]: Anteile 2028, wenn Leuna nur noch 12,6 von 110,1 Mio. EUR trägt (C-02)
    c02 = json.loads(C02.read_text(encoding="utf-8"))
    leuna28, ges28 = c02["leuna_kreisumlage_mio"]["2028_angabe_verwaltung"], c02["kreisumlage_mio"]["2028_angabe_verwaltung"]
    f_leuna = (leuna28 / ges28) / anteil["Leuna"]
    f_rest = (1 - leuna28 / ges28) / (1 - anteil["Leuna"])
    anteil_2028 = {gm: anteil[gm] * (f_leuna if gm == "Leuna" else f_rest) for gm in ku}
    fort = {
        "ist_median": {gm: statistics.median(salden[gm][j] for j in range(2019, 2026)) for gm in salden},
        "plan_2027": {gm: salden[gm][2027] for gm in salden},
    }
    rechnungen = {"ist_median": (fort["ist_median"], anteil), "plan_2027": (fort["plan_2027"], anteil),
                  "ist_median_anteile_2028": (fort["ist_median"], anteil_2028)}
    test = {}
    for variante, (fs, lj) in rechnungen.items():
        test[variante] = {}
        basis = {j: set(neunjahrestest(salden, j, fs, lj, {})[0]) for j in JAHRE_TEST}
        for name, pfad in PFADE.items():
            zeilen = []
            for j in JAHRE_TEST:
                liste, null = neunjahrestest(salden, j, fs, lj, pfad)
                zeilen.append({"jahr": j, "unter_3": len(liste), "davon_durch_erhoehung": len(set(liste) - basis[j]),
                               "ohne_ausgleich": null, "gemeinden": liste})
            test[variante][name] = zeilen

    # Gleichrang 2028/2030: Gemeinden mit negativem Saldo (Fortschreibung minus Erhöhung) vs. Kreis (Ergebnisplan)
    gleichrang = {}
    for variante in ("ist_median", "plan_2027"):
        fs = fort[variante]
        gleichrang[variante] = {str(pk): sum((fs[gm] - pk * last[gm]) < 0 for gm in salden) for pk in (0, 5, 10)}
    kreis_2028 = {str(pk): round(kreis[2028] / 1000 + pk * punkt[2028], 1) for pk in (0, 5, 10)}

    # Planungsgüte der Gemeinden 2025: Plan (Abwägung HH 2026) gegen Ist (Abwägung HH 2027)
    paare = [(plan25[gm], salden[gm][2025]) for gm in salden if plan25.get(gm) is not None]
    guete = {"gemeinden_mit_plan": len(paare),
             "plan_positiv": sum(p > 0 for p, _ in paare), "ist_positiv": sum(i > 0 for _, i in paare),
             "plan_besser_als_ist": sum(p > i for p, i in paare)}

    einwohner = sum(ew.values())
    zehn_mio_2028 = 10 * punkt[2028]
    belastung = {
        "einwohner_31_12_2025": einwohner,
        "zehn_punkte_mio_2028": round(zehn_mio_2028, 1),
        "zehn_punkte_eur_je_ew_2028": round(zehn_mio_2028 * 1e6 / einwohner),
        "zehn_punkte_anteil_ku_2027_pct": round(10 * punkt[2027] / (ku_gesamt / 1000) * 100, 1),
        "abschoepfung_2018_2025_pct": quote_gesamt,
        "abschoepfung_mit_10_punkten_pct": round(quote_gesamt * (43 + 10) / 43, 1),
        "abschoepfung_leuna_pct": quote.get("Leuna, Stadt"),
        "abschoepfung_leuna_mit_10_punkten_pct": round(quote.get("Leuna, Stadt", 0) * (45 + 10) / 45, 1),
        "je_gemeinde_10_punkte_teur": {gm: round(10 * last[gm]) for gm in sorted(ku, key=lambda x: -ku[x])},
    }
    pruefe_gegen = {"ku_2027_teur": ku_gesamt, "grundlagen_2027_teur": grundlagen}
    if abs(ku_gesamt - 123654.73) > 0.01:
        FEHLER.append("KU 2027 weicht von HH2027_ANL3 S. 3 ab")
    if abs(kreis[2027] + 35019.9) > 0.01 or abs(kreis[2028] + 40510.1) > 0.01:
        FEHLER.append("Ergebnisplan Kreis weicht von HH2027_ANL3 S. 8 ab")
    if quote_gesamt != 40.76:
        FEHLER.append("Abschöpfungsquote gesamt ≠ 40,76 (HH2027_ANL3 S. 5)")

    daten = {
        "titel": "Kreisumlage: rechtliche Grenze und Belastbarkeit der Gemeinden",
        "punktwert_mio": {str(k): round(v, 2) for k, v in punkt.items()},
        "punktwert_beleg": {"2027": "[R] 1 % der Umlagegrundlagen 2027 (HH2027_ANL3 S. 3)", "2028_2032": "[M] Teil 6 Grundannahmen (Modellrechnung)"},
        "kreisumlage_2027_mio": round(ku_gesamt / 1000, 1),
        "umlagegrundlagen_2027_mio": round(grundlagen / 1000, 1),
        "kreis_ergebnisplan_mio": {str(k): round(v / 1000, 1) for k, v in kreis.items()},
        "kreis_ergebnisplan_beleg": "HH2027_ANL3 S. 8",
        "kreis_2028_mit_erhoehung_mio": kreis_2028,
        "neunjahrestest": test,
        "neunjahrestest_grenze": {"unter_3_hoechstens": len(salden) // 4, "ohne_ausgleich_hoechstens": 0,
                                   "beleg": "§ 99 Abs. 3 Satz 5 Nr. 1 und 2 KVG LSA"},
        "gleichrang_2028_gemeinden_negativ": gleichrang,
        "planungsguete_2025": guete,
        "planungsguete_beleg": "Plan 2025: REG_2026_Beschluss_Anl3_Anh2_Saldo_lfd_Verwaltungstaetigkeit S. 1; Ist 2025: HH2027_ANL3_ANH2 S. 1",
        "belastung": belastung,
        "salden_beleg": "HH2027_ANL3_ANH2 S. 1 (Ist 2019–2025, Plan 2026–2027, TEUR)",
        "annahmen": [
            "[A] Erhöhung frühestens ab 2028 (Sätze 2027 unverändert beschlossen, HH2027_ANL3 S. 21).",
            "[A] Fortschreibung der Gemeindesalden ab 2028: Variante plan_2027 = Plan 2027 jeder Gemeinde (ungünstig); "
            "Variante ist_median = Median der Ist-Salden 2019–2025 (Planungsgüte siehe planungsguete_2025).",
            "[M] Mehrbelastung je Gemeinde und Jahr = Punkte × Punktwert des Jahres (Teil 6, 2028: 2,56 Mio. EUR) × Anteil der Gemeinde an der "
            "Kreisumlage 2027; Näherung, weil die Umlagegrundlagen je Gemeinde nicht veröffentlicht sind und die "
            "Sätze (39/41/45) je Grundlage verschieden sind.",
            "[M] Abschöpfungsquote mit 10 Punkten = Quote 2018–2025 × (43 + 10) / 43 (gewogener Satz 43 v. H., "
            "HH2027_ANL3 S. 4); Leuna mit Satz 45.",
            "[E] Ausgeglichen = Saldo aus laufender Verwaltungstätigkeit > 0 (Wortlaut § 99 Abs. 3 Satz 5).",
        ],
    }

    # ------------------------------------------------------------------ Grafik
    svg = g.Svg("Je später die Erhöhung kommt, desto mehr Spielraum lässt das Gesetz",
                "Linien: Zahl der Gemeinden mit weniger als drei ausgeglichenen Salden im Neunjahresfenster je "
                "Festsetzungsjahr 2027–2032 bei Fortschreibung auf Ist-Niveau, für drei Erhöhungspfade; "
                "waagerechte Linie: zulässig sind höchstens 5 von 20 Gemeinden.", b=760, h=400)
    jahre = JAHRE_TEST
    linien = [("ohne Erhöhung", g.IST, None), ("+10 ab 2028", g.SCHLECHT, None),
              ("+4 ab 2028, +7 ab 2030, +10 ab 2032", g.GUT, g.STRICH_PLAN)]
    oben, unten, links, rechts = 40, 320, 70, 560
    vmax = 10
    x = lambda i: links + (rechts - links) * i / (len(jahre) - 1)
    y = lambda v: unten - (unten - oben) * v / vmax
    for t in range(0, vmax + 1, 2):
        svg.linie(links, y(t), rechts, y(t), g.RASTER)
        svg.text(links - 8, y(t) + 4, str(t), 11, g.GEDAEMPFT, "end")
    svg.text(links - 30, oben - 14, "Gemeinden mit weniger als 3 ausgeglichenen Jahren im Neunjahresfenster", 11, g.GEDAEMPFT, w=600)
    for i, j in enumerate(jahre):
        svg.text(x(i), unten + 18, str(j), 11, g.GEDAEMPFT, "middle")
    svg.text((links + rechts) / 2, unten + 36, "Festsetzungsjahr (Fenster: die neun Jahre bis dahin)", 11, g.GEDAEMPFT,
             "middle")
    grenze = len(salden) // 4
    svg.linie(links, y(grenze), rechts, y(grenze), g.TEXT, 1.5, "2 3")
    svg.text(links + 4, y(grenze) - 6, f"gesetzliche Grenze: höchstens {grenze} von {len(salden)}", 11, g.TEXT)
    grafikwerte = {}
    belegt = []
    for name, farbe, strich in linien:
        werte = [e["unter_3"] for e in test["ist_median"][name]]
        grafikwerte[name] = dict(zip([str(j) for j in jahre], werte))
        pkt = [(x(i), y(v)) for i, v in enumerate(werte)]
        svg.add('<polyline fill="none" stroke="{}" stroke-width="2.5"{} points="{}"/>'.format(
            farbe, f' stroke-dasharray="{strich}"' if strich else "", " ".join(f"{a:.1f},{b:.1f}" for a, b in pkt)))
        ty = pkt[-1][1] + 4
        while any(abs(ty - t) < 13 for t in belegt):
            ty += 13
        belegt.append(ty)
        kurz = {"+4 ab 2028, +7 ab 2030, +10 ab 2032": "Stufen +4/+7/+10"}.get(name, name)
        if name in PFADE and len(PFADE[name]) > 1:   # Stufen an der Linie beschriften
            for jj, pp in PFADE[name].items():
                i = jahre.index(jj)
                svg.text(pkt[i][0], pkt[i][1] + 18, f"+{pp}", 11, farbe, "middle", 600)
        svg.text(pkt[-1][0] + 8, ty, f"{kurz}: {werte[-1]}", 11.5, farbe, w=600)
    svg.quelle("Quelle: HH2027_ANL3_ANH2 S. 1 (Salden); HH2027_ANL3 S. 3 (Anteile); ab 2028 Median Ist 2019–2025 [M]")
    daten["grafik_1"] = {"variante": "ist_median", "reihen": grafikwerte}

    if FEHLER:
        print("FEHLER:\n  " + "\n  ".join(FEHLER))
        sys.exit(1)
    g.speichere(ZIEL, "3-02", daten, svg, erzeugt_von=SKRIPT)
    print(json.dumps({"test": {v: {p: [(e["jahr"], e["unter_3"], e["ohne_ausgleich"]) for e in r]
                                   for p, r in t.items()} for v, t in test.items()},
                      "gleichrang": gleichrang, "kreis_2028": kreis_2028, "guete": guete,
                      "belastung": {k: v for k, v in belastung.items() if k != "je_gemeinde_10_punkte_teur"},
                      "punkt": punkt, "pruefe": pruefe_gegen}, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
