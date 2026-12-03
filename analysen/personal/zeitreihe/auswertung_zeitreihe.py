"""T4 Zeitreihe Stellenplan und Personalaufwand (HH 2026 Beschluss + HH 2027 Vorlage).

Erzeugt in analysen/personal/zeitreihe/ergebnis/:
  stellen_gesamt_zeitreihe.csv  Vorbericht-Tabellen Stellen/Ist/Quote (HH2026 S. 34, HH2027 S. 38)
  stellen_produkt_zeitreihe.csv je Produkt (Teilplan) Soll 2025–2027, Ist 30.06.2025/2026, Personalaufwand 2024–2027
  stellen_amt_zeitreihe.csv     dasselbe je Amt (Zuordnung der Produkte nach HH 2027, S. 15)
  personalbudget_plan_ist.csv   Gesamtergebnisplan Zeile 10 und Personaldeckungsreserve, Plan gegen Ergebnis
  abstimmung.txt                Abstimmungen gegen Druck-Summen
Voraussetzung: teilstellenplaene.py ist gelaufen. Aufruf aus dem Repo-Root:
  python3 -I analysen/personal/zeitreihe/teilstellenplaene.py && python3 -I analysen/personal/zeitreihe/auswertung_zeitreihe.py
Spalten mit Präfix einst_ sind eigene Rechnungen/Einstufungen [R], keine Planwerte.
"""
import csv, re, sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HIER = Path(__file__).resolve().parent
OUT = HIER / "ergebnis"
DB26 = sqlite3.connect(ROOT / "db/haushalt_2026.sqlite")
DB27 = sqlite3.connect(ROOT / "db/haushalt.sqlite")
NUM = r"(\d{1,4}(?:\.\d{3})*,\d{3})"
log = []


def z(s):
    return float(s.replace(".", "").replace(",", "."))


def seitentext(con, dok, s):
    return con.execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()[0]


# ---------- 1 Vorbericht-Tabellen (Gesamtebene) ----------
def vorbericht(con, dok, seite):
    t = seitentext(con, dok, seite)
    jahre = [int(j) for j in re.search(r"Stellenart((?:\s+20\d\d){6})", t).group(1).split()]
    zeilen = {}
    for key, pat in [
        ("beamte", r"Planstellen Beamte" + r"\s+" + r"\s+".join([NUM] * 6)),
        ("beamte_sv", r"Planstellen Beamte Sondervermögen" + r"\s+" + r"\s+".join([NUM] * 6)),
        ("beschaeftigte", r"Stellen Beschäftigte" + r"\s+" + r"\s+".join([NUM] * 6)),
        ("dauerstellen", r"Dauerstellen gesamt" + r"\s+" + r"\s+".join([NUM] * 6)),
        ("neue_dauerstellen", r"neue Dauerstellen" + r"\s+" + r"\s+".join([NUM] * 6)),
        ("bem", r"BEM-Stellen" + r"\s+" + r"\s+".join([NUM] * 6)),
        ("ist_30_06_vj", r"Ist-Besetzung der Soll-Stellen\s+" + r"\s+".join([NUM] * 6)),
    ]:
        m = re.search(pat, t)
        zeilen[key] = [z(x) for x in m.groups()]
    q = re.search(r"anteilige Besetzung" + r"\s+" + r"\s+".join([r"(\d+,\d+)%"] * 6), t)
    zeilen["quote_proz"] = [float(x.replace(",", ".")) for x in q.groups()]
    return [dict(haushaltsjahr=j, **{k: v[i] for k, v in zeilen.items()}, dokument_id=dok, seite=seite)
            for i, j in enumerate(jahre)]


vb26 = vorbericht(DB26, "HH2026_T1", 34)
vb27 = vorbericht(DB27, "HH2027_T1", 38)
gesamt = {r["haushaltsjahr"]: r for r in vb26}
for r in vb27:
    alt = gesamt.get(r["haushaltsjahr"])
    if alt:
        for k in ("beamte", "beschaeftigte", "dauerstellen", "ist_30_06_vj", "neue_dauerstellen"):
            if abs(alt[k] - r[k]) > 0.0005:
                log.append(f"Vorbericht {r['haushaltsjahr']} {k}: HH2026 S. 34 = {alt[k]:.3f}, HH2027 S. 38 = {r[k]:.3f}")
    gesamt[r["haushaltsjahr"]] = r  # jüngerer Plan hat Vorrang, Abweichungen im Log
for r in gesamt.values():
    r["einst_ist_neu_berechnet_proz"] = round(100 * r["ist_30_06_vj"] / gesamt[r["haushaltsjahr"] - 1]["dauerstellen"], 2) \
        if r["haushaltsjahr"] - 1 in gesamt else ""
    r["einst_unbesetzt_vj"] = round(gesamt[r["haushaltsjahr"] - 1]["dauerstellen"] - r["ist_30_06_vj"], 3) \
        if r["haushaltsjahr"] - 1 in gesamt else ""

# Druck-Summen Gesamtstellenplan 2026 (S. 134, 143, 144) gegen Vorbericht
t134, t143, t144 = (seitentext(DB26, "HH2026_T1", s) for s in (134, 143, 144))
b = [z(x) for x in re.search(r"insgesamt\s+" + NUM + r"\s+" + NUM + r"\s+" + NUM, t134).groups()]
an = [z(x) for x in re.search(r"insgesamt Beschäftigte:\s+" + NUM + r"\s+" + NUM + r"\s+" + NUM, t143).groups()]
sv = [z(x) for x in re.search(r"insgesamt\s+" + NUM + r"\s+" + NUM + r"\s+" + NUM, t144).groups()]
ist25 = round(b[2] + an[2] + sv[2], 3)
log.append(f"Gesamtstellenplan 2026: Beamte {b} (S. 134), Arbeitnehmer {an} (S. 143), Sondervermögen Beamte {sv} (S. 144)")
log.append(f"  Soll 2026 = {b[0]+an[0]+sv[0]:.3f}, Soll 2025 = {b[1]+an[1]+sv[1]:.3f}, Ist 30.06.2025 = {ist25:.3f}; "
           f"Vorbericht S. 34 nennt Ist {gesamt[2026]['ist_30_06_vj']:.3f} (Differenz {ist25-gesamt[2026]['ist_30_06_vj']:+.3f})")

# ---------- 2 Teilstellenpläne je Produkt ----------
tsp = defaultdict(dict)
for r in csv.DictReader(open(OUT / "teilstellenplaene.csv"), delimiter=";"):
    tsp[int(r["haushaltsjahr"])][r["produkt_nr"]] = r
for j, soll in ((2026, b[0] + an[0] + sv[0]), (2027, None)):
    s = sum(float(r["soll_hj"]) for r in tsp[j].values())
    log.append(f"Summe Teilstellenpläne HH{j}: Soll HJ {s:.3f}, Soll VJ {sum(float(r['soll_vj']) for r in tsp[j].values()):.3f}, "
               f"Ist VJ {sum(float(r['ist_30_06_vj']) for r in tsp[j].values()):.3f}" + (f"; Gesamtstellenplan {soll:.3f}" if soll else ""))

# Personalaufwand Zeile 10 je Produkt und Sachkonto 502100
def pa(con, jahr_art):
    out = defaultdict(dict)
    for p, j, art, betr in con.execute(
        "select produkt_nr, jahr, art, sum(betrag_eur) from wert where plan='Ergebnisplan' and zeile_nr=10 "
        "and ebene='produkt' group by 1,2,3"):
        out[p][(j, art)] = betr
    k = defaultdict(dict)
    for p, j, art, betr in con.execute(
        "select produkt_nr, jahr, art, sum(betrag_eur) from wert where plan='Ergebnisplan' and ebene='konto' "
        "and sachkonto='502100' group by 1,2,3"):
        k[p][(j, art)] = betr
    seiten = dict(con.execute("select produkt_nr, min(seite) from wert where plan='Ergebnisplan' and zeile_nr=10 and ebene='produkt' group by 1"))
    return out, k, seiten

pa26, k26, s26 = pa(DB26, None)
pa27, k27, s27 = pa(DB27, None)

amt = {}
for r in csv.DictReader(open(ROOT / "analysen/personal/ergebnis_2027/produkt_2027.csv"), delimiter=";"):
    amt[r["produkt_nr"]] = (r["amt_kz"], r["amt"], r["produkt"])

produkte = sorted(set(tsp[2026]) | set(tsp[2027]) | set(pa27))
prod_rows = []
for p in produkte:
    a, b26 = tsp[2026].get(p, {}), tsp[2027].get(p, {})
    g = lambda d, k: float(d[k]) if d.get(k) not in (None, "") else None
    def ohne(paw, kw, j, art):
        v = paw.get(p, {}).get((j, art))
        return None if v is None else v - kw.get(p, {}).get((j, art), 0.0)
    row = {
        "amt_kz": amt.get(p, ("", "", ""))[0], "amt": amt.get(p, ("", "", ""))[1], "produkt_nr": p,
        "produkt": amt.get(p, ("", "", b26.get("bezeichnung") or a.get("bezeichnung")))[2],
        "soll_2025": g(a, "soll_vj"), "soll_2026_hh2026": g(a, "soll_hj"), "soll_2026_hh2027": g(b26, "soll_vj"),
        "soll_2027": g(b26, "soll_hj"), "ist_30_06_2025": g(a, "ist_30_06_vj"), "ist_30_06_2026": g(b26, "ist_30_06_vj"),
        "pa_2024_ergebnis": pa26.get(p, {}).get((2024, "Ergebnis")),
        "pa_2025_ansatz": pa26.get(p, {}).get((2025, "Ansatz")),
        "pa_2025_ergebnis": pa27.get(p, {}).get((2025, "Ergebnis")),
        "pa_2026_ansatz_hh2026": pa26.get(p, {}).get((2026, "Ansatz")),
        "pa_2026_ansatz_hh2027": pa27.get(p, {}).get((2026, "Ansatz")),
        "pa_2027_ansatz": pa27.get(p, {}).get((2027, "Ansatz")),
        "k502100_2025_ansatz": k26.get(p, {}).get((2025, "Ansatz")),
        "k502100_2025_ergebnis": k27.get(p, {}).get((2025, "Ergebnis")),
        "k502100_2026_ansatz_hh2027": k27.get(p, {}).get((2026, "Ansatz")),
        "k502100_2027_ansatz": k27.get(p, {}).get((2027, "Ansatz")),
        "dokument_id_2026": "HH2026_T1", "seite_tsp_2026": a.get("seite_von", ""), "seite_tep_2026": s26.get(p, ""),
        "dokument_id_2027": "HH2027_T1", "seite_tsp_2027": b26.get("seite_von", ""), "seite_tep_2027": s27.get(p, ""),
    }
    row["einst_pa_2025_ansatz_ohne_502100"] = ohne(pa26, k26, 2025, "Ansatz")
    row["einst_pa_2025_ergebnis_ohne_502100"] = ohne(pa27, k27, 2025, "Ergebnis")
    row["einst_pa_2026_ansatz_ohne_502100"] = ohne(pa27, k27, 2026, "Ansatz")
    row["einst_pa_2027_ansatz_ohne_502100"] = ohne(pa27, k27, 2027, "Ansatz")
    prod_rows.append(row)


def kennzahlen(r):
    q = lambda x, y: round(100 * x / y, 1) if x is not None and y else ""
    d = lambda x, y: round(x / y) if x is not None and y else ""
    r["einst_quote_2025_proz"] = q(r["ist_30_06_2025"], r["soll_2025"])
    r["einst_quote_2026_proz"] = q(r["ist_30_06_2026"], r["soll_2026_hh2027"])
    r["einst_ausschoepfung_2025_proz"] = q(r["einst_pa_2025_ergebnis_ohne_502100"], r["einst_pa_2025_ansatz_ohne_502100"])
    r["einst_pa_ansatz_2025_je_soll"] = d(r["einst_pa_2025_ansatz_ohne_502100"], r["soll_2025"])
    r["einst_pa_ansatz_2026_je_soll"] = d(r["einst_pa_2026_ansatz_ohne_502100"], r["soll_2026_hh2027"])
    r["einst_pa_ansatz_2027_je_soll"] = d(r["einst_pa_2027_ansatz_ohne_502100"], r["soll_2027"])
    r["einst_pa_ergebnis_2025_je_ist"] = d(r["einst_pa_2025_ergebnis_ohne_502100"], r["ist_30_06_2025"])
    return r


prod_rows = [kennzahlen(r) for r in prod_rows]
# Je Amt summieren
SUM = [k for k in prod_rows[0] if k.startswith(("soll_", "ist_", "pa_", "k502100", "einst_pa_20"))]
amt_rows = {}
for r in prod_rows:
    key = r["amt_kz"] or "ohne"
    a = amt_rows.setdefault(key, {"amt_kz": key, "amt": r["amt"], "produkte": [], **{k: None for k in SUM}})
    a["produkte"].append(r["produkt_nr"])
    for k in SUM:
        if r[k] is not None:
            a[k] = (a[k] or 0.0) + r[k]
amt_list = []
for a in sorted(amt_rows.values(), key=lambda x: x["amt_kz"]):
    a["produkte"] = ", ".join(a["produkte"])
    for k in SUM:
        if a[k] is not None:
            a[k] = round(a[k], 3)
    amt_list.append(kennzahlen(a))

# ---------- 3 Personalaufwand gesamt Plan gegen Ergebnis ----------
pb = []
for con, dok in ((DB26, "HH2026_T1"), (DB27, "HH2027_T1")):
    for j, art, betr, s in con.execute(
        "select jahr, art, betrag_eur, seite from wert where plan='Ergebnisplan' and ebene='gesamt' and zeile_nr=10 order by jahr"):
        pb.append({"quelle": dok, "seite": s, "jahr": j, "art": art, "personalaufwand_zeile10": betr})
for j, art, betr, s in DB27.execute(
    "select jahr, art, betrag_eur, seite from wert where plan='Ergebnisplan' and ebene='konto' and produkt_nr='61211' and sachkonto='501999'"):
    pb.append({"quelle": "HH2027_T1", "seite": s, "jahr": j, "art": art, "personaldeckungsreserve_501999": betr})


def schreibe(name, rows):
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, delimiter=";")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if v is None else v) for k, v in r.items()})


schreibe("stellen_gesamt_zeitreihe.csv", [gesamt[j] for j in sorted(gesamt)])
schreibe("stellen_produkt_zeitreihe.csv", prod_rows)
schreibe("stellen_amt_zeitreihe.csv", amt_list)
schreibe("personalbudget_plan_ist.csv", pb)

# Abstimmungen
s25 = sum(r["soll_2025"] or 0 for r in prod_rows)
log.append(f"Σ Produkte Soll 2025 {s25:.3f} gegen Vorbericht HH2026 S. 34 Dauerstellen 2025 {gesamt[2025]['dauerstellen']:.3f}")
log.append(f"Σ Produkte Soll 2027 {sum(r['soll_2027'] or 0 for r in prod_rows):.3f} gegen Vorbericht HH2027 S. 38 {gesamt[2027]['dauerstellen']:.3f}")
(OUT / "abstimmung.txt").write_text("\n".join(log) + "\n")
print("\n".join(log))
