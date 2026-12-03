"""T4 – Stellenplan & Personal, Abschnitt 1: Auswertung aus dem Plan 2027 (BV 062/2026, Planstand Vorlage).

Liest ausschließlich db/haushalt.sqlite (geprüfte DB auf main) und schreibt nach analysen/personal/ergebnis_2027/:

  stellen_aenderungen_2027.csv   jede Stellenänderung Soll 2026 → Soll 2027 je Teilstellenplanzeile (Produkt), mit Amt,
                                 Laufbahn/EG, Ist 30.06.2026, Erläuterung (KU/KW) und Einstufung der Änderungsart
  stellen_gesamt_aenderungen.csv dieselben Änderungen auf Ebene Gesamtstellenplan (Kernverwaltung + Sondervermögen)
  stellen_laufbahn_2027.csv      Soll 2026, Soll 2027, Ist 30.06.2026 je Laufbahngruppe (Beamte) bzw. Entgeltgruppe (AN)
  amt_2027.csv                   je Amt (Berechtigungsbudget S. 15): Stellen, Besetzungsquote, Personalaufwand 2025–2030,
                                 Personalaufwand je Stelle, Musterprüfung E-011
  produkt_2027.csv               dasselbe je Produkt
  befristet_projekt_2027.csv     informatorischer Teil (Projektstellen, befristete Stellen, Nachwuchs, Sonstige)
  personalaufwand_gesamt.csv     Gesamtergebnisplan Zeile 10 und Teilhaushalte, 2025–2030
  pruefungen.txt                 Abstimmungen (Summen, Vorbericht ↔ Stellenplan ↔ Ergebnisplan)

Trennung (Projektauftrag, Grundsatz 4): Spalten ohne Präfix sind Fakten (Beleg dokument_id + seite).
Spalten mit Präfix `einst_` sind regelbasierte Einstufungen (Regel im Spaltennamen bzw. in METHODIK.md).
Bewertungen stehen nur im Bericht und sind dort gekennzeichnet.

Aufruf (Repo-Root): python3 -I analysen/personal/auswertung_2027.py
"""
import csv, collections, pathlib, re, sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DB = ROOT / "db" / "haushalt.sqlite"
OUT = ROOT / "analysen" / "personal" / "ergebnis_2027"
DOK = "HH2027_T1"
JAHRE = [2025, 2026, 2027, 2028, 2029, 2030]
# Relevanzschwelle E-011 (für Euro-Beträge): ≥ 50 TEUR und zugleich ≥ 5 %, oder ≥ 250 TEUR
SCHWELLE_ABS, SCHWELLE_PROZ, SCHWELLE_GROSS = 50_000, 5.0, 250_000
EPS = 1e-6

con = sqlite3.connect(DB)
q = lambda sql, *a: con.execute(sql, a).fetchall()
pruef = []


def relevant(delta, basis):
    if delta is None:
        return False
    if abs(delta) >= SCHWELLE_GROSS:
        return True
    if not basis:
        return abs(delta) >= SCHWELLE_ABS
    return abs(delta) >= SCHWELLE_ABS and abs(delta) / abs(basis) * 100 >= SCHWELLE_PROZ


def proz(neu, alt):
    return round((neu - alt) / alt * 100, 1) if alt else None


def r3(x):
    return None if x is None else round(x, 3)


def schreibe(name, kopf, zeilen):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(kopf)
        for z in zeilen:
            w.writerow(["" if v is None else v for v in z])


# ---------------------------------------------------------------- Ämter (Berechtigungsbudgets, S. 15)
amt_bez = {k: b for k, b in q("SELECT budget_kz, bezeichnung FROM budget WHERE art='Berechtigungsbudget'")}
amt_seite = q("SELECT DISTINCT seite FROM budget WHERE art='Berechtigungsbudget'")[0][0]
prod_aemter = collections.defaultdict(list)
for k, p in q("""SELECT bp.budget_kz, bp.produkt_nr FROM budget_produkt bp JOIN budget b
                 ON b.budget_kz=bp.budget_kz AND b.haushaltsjahr=bp.haushaltsjahr AND b.art='Berechtigungsbudget'
                 WHERE bp.haushaltsjahr=2027 ORDER BY bp.budget_kz"""):
    prod_aemter[p].append(k)


def amt_von(p):
    """Ein Amt je Produkt. 04-2 (Bildung – Bau) ist eine Teilmenge von 04-1 desselben Amtes → 04-1."""
    a = prod_aemter.get(p, [])
    if not a:
        return "ohne"
    if set(a) == {"04-1", "04-2"}:
        return "04-1"
    if len(a) > 1:
        raise SystemExit(f"Produkt {p} mehreren Ämtern zugeordnet: {a}")
    return a[0]


amt_bez["ohne"] = "ohne Amtszuordnung (S. 15)"

produkte = {p: (b, s1, s2, vbe) for p, b, s1, s2, vbe in
            q("SELECT produkt_nr, bezeichnung, seite_von, seite_bis, personaleinsatz_vbe FROM produkt WHERE haushaltsjahr=2027")}

# ---------------------------------------------------------------- Teilstellenpläne (Detailzeilen je Produkt)
# Schlüssel einer gedruckten Zeile: Produkt, Stellenart, Laufbahngruppe, Funktion, EG, Seite, Reihenfolge
zeilen = collections.OrderedDict()
for sid, s, org, obez, art_st, gr, fkt, eg, jahr, art, anz, hw in q("""
        SELECT stelle_id, seite, organisation, organisation_bez, stellenart, gruppe, funktion, besoldung_eg, jahr, art,
               anzahl, hinweis FROM stelle
        WHERE dokument_id=? AND bereich='Teilplan' AND zeilentyp='Detail' ORDER BY stelle_id""", DOK):
    spalte = {(2027, "Soll"): "soll27", (2026, "Soll"): "soll26", (2026, "Ist-Besetzung"): "ist26"}[(jahr, art)]
    # die drei Kennzahlen einer Druckzeile folgen aufeinander (Soll 2027, Soll 2026, Ist) → neue Zeile bei soll27
    if spalte == "soll27":
        key = sid
        zeilen[key] = dict(seite=s, produkt=org, produkt_bez=obez, stellenart=art_st, gruppe=gr, funktion=fkt, eg=eg,
                           hinweis=hw, soll27=anz)
        last = key
    else:
        z = zeilen[last]
        assert (z["produkt"], z["funktion"], z["eg"]) == (org, fkt, eg), (sid, org, fkt, eg)
        z[spalte] = anz
tsp = list(zeilen.values())
for z in tsp:
    z["delta"] = round(z["soll27"] - z["soll26"], 3)
    z["amt"] = amt_von(z["produkt"])

# Einstufung der Änderungsart (regelbasiert)
#  Umbewertung        : gleiche Funktion im selben Produkt, Σ Δ über die EG = 0 (Hebung/Absenkung, KU-Vermerk)
#  Verlagerung        : gleiche Funktion + EG mit gegenläufigem Δ in anderem Produkt (Σ über Produkte = 0)
#  Mehrung / Minderung: übrige Änderungen (netto im Gesamtstellenplan)
geaendert = [z for z in tsp if abs(z["delta"]) > EPS]
fkt_prod = collections.defaultdict(float)
for z in geaendert:
    fkt_prod[(z["produkt"], z["stellenart"], z["funktion"])] += z["delta"]
fkt_eg = collections.defaultdict(float)
for z in geaendert:
    fkt_eg[(z["stellenart"], z["funktion"], z["eg"])] += z["delta"]
for z in geaendert:
    if abs(fkt_prod[(z["produkt"], z["stellenart"], z["funktion"])]) < EPS:
        z["einst_art"] = "Umbewertung (gleiche Funktion, andere Besoldungs-/Entgeltgruppe)"
    elif abs(fkt_eg[(z["stellenart"], z["funktion"], z["eg"])]) < EPS:
        z["einst_art"] = "Verlagerung zwischen Produkten (Σ über Produkte = 0)"
    elif z["delta"] > 0:
        z["einst_art"] = "Mehrung"
    else:
        z["einst_art"] = "Minderung"

schreibe("stellen_aenderungen_2027.csv",
         ["amt_kz", "amt", "produkt_nr", "produkt", "stellenart", "laufbahngruppe", "funktion", "besoldung_eg",
          "soll_2026", "soll_2027", "differenz", "ist_30_06_2026", "erlaeuterung_sp6", "einst_aenderungsart",
          "dokument_id", "seite"],
         [[z["amt"], amt_bez[z["amt"]], z["produkt"], z["produkt_bez"], z["stellenart"], z["gruppe"], z["funktion"],
           z["eg"], r3(z["soll26"]), r3(z["soll27"]), z["delta"], r3(z["ist26"]), z["hinweis"], z["einst_art"], DOK,
           z["seite"]] for z in sorted(geaendert, key=lambda z: (z["amt"], z["produkt"], z["seite"]))])

# ---------------------------------------------------------------- Gesamtstellenplan (Kernverwaltung + Sondervermögen)
gzeilen = collections.OrderedDict()
for sid, s, ber, art_st, gr, fkt, eg, jahr, art, anz, hw in q("""
        SELECT stelle_id, seite, bereich, stellenart, gruppe, funktion, besoldung_eg, jahr, art, anzahl, hinweis FROM stelle
        WHERE dokument_id=? AND bereich IN ('Kernverwaltung','Sondervermögen') AND zeilentyp='Detail'
        ORDER BY stelle_id""", DOK):
    spalte = {(2027, "Soll"): "soll27", (2026, "Soll"): "soll26", (2026, "Ist-Besetzung"): "ist26"}[(jahr, art)]
    if spalte == "soll27":
        gzeilen[sid] = dict(seite=s, bereich=ber, stellenart=art_st, gruppe=gr, funktion=fkt, eg=eg, hinweis=hw, soll27=anz)
        last = sid
    else:
        gzeilen[last][spalte] = anz
gsp = list(gzeilen.values())
# Laufbahngruppe der Beamten steht in jeder Zeile; bei Arbeitnehmern gilt die Entgeltgruppe
for z in gsp:
    z["delta"] = round(z["soll27"] - z["soll26"], 3)
gg = [z for z in gsp if abs(z["delta"]) > EPS]
g_fkt = collections.defaultdict(float)
for z in gg:
    g_fkt[(z["bereich"], z["stellenart"], z["funktion"])] += z["delta"]
for z in gg:
    if abs(g_fkt[(z["bereich"], z["stellenart"], z["funktion"])]) < EPS:
        z["einst_art"] = "Umbewertung (gleiche Funktion, andere Besoldungs-/Entgeltgruppe)"
    elif re.search(r"\bKU\b", z["hinweis"] or "") and z["delta"] > 0:
        z["einst_art"] = "Mehrung mit KU-Vermerk (Gegenstück unter anderer Funktion/Laufbahn)"
    elif z["delta"] > 0:
        z["einst_art"] = "Mehrung"
    else:
        z["einst_art"] = "Minderung"
schreibe("stellen_gesamt_aenderungen.csv",
         ["bereich", "stellenart", "laufbahngruppe", "funktion", "besoldung_eg", "soll_2026", "soll_2027", "differenz",
          "ist_30_06_2026", "erlaeuterung_sp6", "einst_aenderungsart", "dokument_id", "seite"],
         [[z["bereich"], z["stellenart"], z["gruppe"], z["funktion"], z["eg"], r3(z["soll26"]), r3(z["soll27"]),
           z["delta"], r3(z["ist26"]), z["hinweis"], z["einst_art"], DOK, z["seite"]] for z in gg])

# ---------------------------------------------------------------- KU/KW-Vermerke (Sp. 6 Gesamtstellenplan)
def eg_rang(x):
    m = re.match(r"(?:EG\s*)?([AS]?)(\d+)([a-z]*)", x.strip())
    return (m.group(1), int(m.group(2)), m.group(3)) if m else None


ku_rows = []
for z in gsp:
    for m in re.finditer(r"(\d+,\d+)\*\s*(KU|KW)\s*(\S+)?\s*(\d{2}\.\d{2}\.\d{4})?\s*(?:von\s+(EG\s*\S+|[AS]\d+\S*)\s+zu\s+"
                         r"(EG\s*\S+|[AS]\d+\S*))?\s*(.*?)(?=\s*\d+,\d+\*|$)", (z["hinweis"] or "").replace("\n", " ")):
        anz = float(m.group(1).replace(",", "."))
        von, zu = m.group(5), m.group(6)
        richtung = ""
        if von and zu:
            a, b = eg_rang(von), eg_rang(zu)
            if a and b and a[0] == b[0]:
                richtung = "Hebung" if (b[1], b[2]) > (a[1], a[2]) else "Absenkung"
            else:
                richtung = "Wechsel Tarifbereich (SuE ↔ TVöD)"
        ku_rows.append([z["bereich"], z["stellenart"], z["funktion"], z["eg"], m.group(2), anz, m.group(4) or "",
                        von or "", zu or "", richtung, re.sub(r"\s+", " ", (m.group(7) or "")).strip().rstrip(",;"),
                        "neu im Plan 2027 (Stichtag 31.12.2026)" if m.group(4) == "31.12.2026" else
                        "Vermerk ohne Stichtag 2026 (älter, Herkunft ohne Vorjahrespläne nicht prüfbar)",
                        r3(z["soll26"]), r3(z["soll27"]), DOK, z["seite"]])
schreibe("ku_kw_vermerke_2027.csv",
         ["bereich", "stellenart", "funktion", "besoldung_eg", "vermerk", "anzahl", "stichtag", "von", "zu",
          "einst_richtung", "erlaeuterung", "einst_herkunft", "soll_2026", "soll_2027", "dokument_id", "seite"], ku_rows)

# ---------------------------------------------------------------- je Laufbahngruppe / Entgeltgruppe


def eg_gruppe(z):
    if z["stellenart"] == "Beamte":
        return z["gruppe"]
    eg = z["eg"] or ""
    return ("SuE " if eg.startswith("S") else "TVöD EG ") + eg


lb = collections.defaultdict(lambda: dict(soll26=0.0, soll27=0.0, ist26=0.0, seiten=set()))
for z in gsp:
    k = (z["bereich"], z["stellenart"], eg_gruppe(z))
    for sp in ("soll26", "soll27", "ist26"):
        lb[k][sp] += z.get(sp) or 0
    lb[k]["seiten"].add(z["seite"])


def eg_sort(k):
    ber, art, g = k
    m = re.search(r"(\d+)", g or "")
    return (ber, art, -(int(m.group(1)) if m else 0), g)


schreibe("stellen_laufbahn_2027.csv",
         ["bereich", "stellenart", "laufbahn_bzw_entgeltgruppe", "soll_2026", "soll_2027", "differenz", "ist_30_06_2026",
          "besetzungsquote_ist_zu_soll2026_proz", "unbesetzt_soll2026_minus_ist", "dokument_id", "seiten"],
         [[k[0], k[1], k[2], r3(v["soll26"]), r3(v["soll27"]), r3(v["soll27"] - v["soll26"]), r3(v["ist26"]),
           round(v["ist26"] / v["soll26"] * 100, 1) if v["soll26"] else None, r3(v["soll26"] - v["ist26"]), DOK,
           ",".join(str(s) for s in sorted(v["seiten"]))] for k, v in sorted(lb.items(), key=lambda kv: eg_sort(kv[0]))])

# ---------------------------------------------------------------- Personalaufwand (Ergebnisplan Zeile 10)
pa_prod = collections.defaultdict(dict)
pa_seite = {}
for p, j, b, s in q("""SELECT produkt_nr, jahr, betrag_eur, seite FROM wert WHERE dokument_id=? AND plan='Ergebnisplan'
                       AND ebene='produkt' AND zeile_nr=10 AND planstand='Vorlage'""", DOK):
    pa_prod[p][j] = b
    pa_seite[p] = s
pa_ges = {j: (b, s) for j, b, s in q("""SELECT jahr, betrag_eur, seite FROM wert WHERE dokument_id=? AND plan='Ergebnisplan'
                                        AND ebene='gesamt' AND zeile_nr=10 AND planstand='Vorlage'""", DOK)}
pa_th = collections.defaultdict(dict)
for k, j, b, s in q("""SELECT budget_kz, jahr, betrag_eur, seite FROM wert WHERE dokument_id=? AND plan='Ergebnisplan'
                       AND ebene='budget' AND zeile_nr=10 AND planstand='Vorlage'""", DOK):
    pa_th[k][j] = (b, s)
th_bez = {k: b for k, b in q("SELECT budget_kz, bezeichnung FROM budget WHERE art='Fachbudget' AND haushaltsjahr=2027")}
reserve = {j: (b, s) for j, b, s in q("""SELECT jahr, betrag_eur, seite FROM wert WHERE dokument_id=? AND ebene='konto'
                                         AND sachkonto='501999' AND planstand='Vorlage'""", DOK)}
rows = [["gesamt", "Gesamtergebnisplan Zeile 10 Personalaufwendungen"] + [pa_ges[j][0] for j in JAHRE]
        + [proz(pa_ges[j][0], pa_ges[j - 1][0]) for j in JAHRE[1:]] + [DOK, pa_ges[2027][1]]]
for k in sorted(pa_th):
    v = pa_th[k]
    rows.append(["Teilhaushalt " + k, th_bez.get(k, "")] + [v[j][0] for j in JAHRE]
                + [proz(v[j][0], v[j - 1][0]) for j in JAHRE[1:]] + [DOK, v[2027][1]])
rows.append(["Konto 61211.501999", "Personaldeckungsreserve (in Teilhaushalt 10)"] + [reserve[j][0] for j in JAHRE]
            + [None] * 5 + [DOK, reserve[2027][1]])
schreibe("personalaufwand_gesamt.csv",
         ["ebene", "bezeichnung"] + [f"{j}_{'ergebnis' if j == 2025 else 'ansatz' if j <= 2027 else 'finanzplanung'}"
                                    for j in JAHRE]
         + [f"veraenderung_{j - 1}_{j}_proz" for j in JAHRE[1:]] + ["dokument_id", "seite"], rows)

# ---------------------------------------------------------------- Stellen je Produkt (Teilstellenplan)
st_prod = collections.defaultdict(lambda: dict(soll26=0.0, soll27=0.0, ist26=0.0, b26=0.0, b27=0.0, seite=None))
for z in tsp:
    d = st_prod[z["produkt"]]
    for sp in ("soll26", "soll27", "ist26"):
        d[sp] += z.get(sp) or 0
    if z["stellenart"] == "Beamte":
        d["b26"] += z["soll26"]
        d["b27"] += z["soll27"]
    d["seite"] = d["seite"] or z["seite"]
# Seite des Teilstellenplans auch für Produkte ohne Detailzeilen (nur „Insgesamt 0,000“)
for org, s in q("SELECT organisation, MIN(seite) FROM stelle WHERE bereich='Teilplan' GROUP BY organisation"):
    st_prod[org]["seite"] = st_prod[org]["seite"] or s


# Sachkonto 502100 „Beiträge zu Versorgungskassen für Beamte“ wird 2027 weitgehend bei Produkt 11141 veranschlagt
# (Umschichtung, siehe Bericht). Für die Musterprüfung wird der Personalaufwand daher zusätzlich OHNE 502100 betrachtet.
UMSCHICHT_KONTO = "502100"
pa_502 = collections.defaultdict(dict)
for p, j, b in q("""SELECT produkt_nr, jahr, betrag_eur FROM wert WHERE dokument_id=? AND plan='Ergebnisplan'
                    AND ebene='konto' AND sachkonto=? AND planstand='Vorlage'""", DOK, UMSCHICHT_KONTO):
    pa_502[p][j] = pa_502[p].get(j, 0) + b
_pa_ohne_res = sum(pa_prod[p].get(2027, 0) for p in pa_prod if p != "61211")
_st_ges = sum(st_prod[p]["soll27"] for p in st_prod)
PA_JE_STELLE_2027 = _pa_ohne_res / _st_ges            # Durchschnitt (ohne Personaldeckungsreserve)


def bereinigt(pa, p502):
    return {j: pa[j] - p502.get(j, 0) for j in pa}


def muster(st, pa, p502, reserve=False):
    """Regelbasierte Einstufung nach E-011 (Stellenplan: jede Änderung; Euro: Relevanzschwelle).
    P1/P2/P4 auf Personalaufwand ohne Sachkonto 502100 (Umschichtung Versorgungskasse Beamte)."""
    if reserve:
        return ["Personaldeckungsreserve (globaler Minderansatz, keine Stellen) – nicht geprüft"]
    m = []
    ds = st["soll27"] - st["soll26"]
    pb = bereinigt(pa, p502)
    p26, p27, p25 = pb.get(2026), pb.get(2027), pb.get(2025)
    dpa = (p27 - p26) if p26 is not None and p27 is not None else None
    if dpa is not None and ds <= EPS and dpa > 0 and relevant(dpa, p26):
        m.append("P1 Personalaufwand steigt relevant ohne Stellenzuwachs")
    if dpa is not None and ds >= -EPS and dpa < 0 and relevant(dpa, p26):
        m.append("P2 Personalaufwand sinkt relevant ohne Stellenabbau")
    if ds > EPS and dpa is not None and dpa <= 0:
        m.append("P3 Stellenzuwachs ohne höheren Personalaufwand")
    if ds < -EPS and dpa is not None and dpa > 0:
        m.append("P4 Stellenabbau, Personalaufwand steigt dennoch")
    if (st["soll27"] > EPS) != bool(pa.get(2027)):
        m.append("P5 Stellen und Personalaufwand passen nicht zusammen (eines ist 0)")
    if ds > EPS and st["soll26"] - st["ist26"] > EPS:
        m.append("P6 Stellenmehrung bei unbesetzten Stellen (Ist 30.06.2026 < Soll 2026)")
    if pa.get(2025) is not None and pa.get(2026) is not None and pa[2026] > pa[2025] and \
            relevant(pa[2026] - pa[2025], pa[2025]):
        m.append("P7 Ansatz 2026 relevant über Ergebnis 2025")
    if pa.get(2025) is not None and pa.get(2026) is not None and pa.get(2027) is not None and \
            pa[2026] < pa[2025] and relevant(pa[2026] - pa[2025], pa[2025]) and pa[2027] > pa[2026]:
        m.append("P9 Ansatz 2026 relevant unter Ergebnis 2025, Ansatz 2027 wieder höher")
    if st["soll27"] >= 1 and pa.get(2027) and pa[2027] / st["soll27"] < 0.5 * PA_JE_STELLE_2027:
        m.append("P8 Personalaufwand je Soll-Stelle 2027 unter 50 % des Durchschnitts")
    return m


def zeile(st, pa, p502, reserve=False):
    ds = st["soll27"] - st["soll26"]
    pa_je = lambda j, s: round(pa[j] / s) if pa.get(j) and s > EPS else None
    pb = bereinigt(pa, p502)
    return ([r3(st["soll26"]), r3(st["soll27"]), r3(ds), r3(st["ist26"]),
             round(st["ist26"] / st["soll26"] * 100, 1) if st["soll26"] > EPS else None,
             r3(st["soll26"] - st["ist26"])]
            + [pa.get(j) for j in JAHRE]
            + [(pa[2027] - pa[2026]) if 2026 in pa and 2027 in pa else None,
               proz(pa.get(2027), pa.get(2026)) if pa.get(2026) else None,
               proz(st["soll27"], st["soll26"]) if st["soll26"] > EPS else None,
               p502.get(2026, 0), p502.get(2027, 0),
               (pb[2027] - pb[2026]) if 2026 in pb and 2027 in pb else None,
               proz(pb.get(2027), pb.get(2026)) if pb.get(2026) else None,
               pa_je(2026, st["soll26"]), pa_je(2027, st["soll27"]),
               relevant((pa.get(2027) or 0) - (pa.get(2026) or 0), pa.get(2026)) and "ja" or "nein",
               " | ".join(muster(st, pa, p502, reserve))])


KOPF_W = ["stellen_soll_2026", "stellen_soll_2027", "stellen_differenz", "stellen_ist_30_06_2026",
          "besetzungsquote_ist_zu_soll2026_proz", "unbesetzt_soll2026_minus_ist"] + \
         ["personalaufwand_2025_ergebnis", "personalaufwand_2026_ansatz", "personalaufwand_2027_ansatz",
          "personalaufwand_2028_fp", "personalaufwand_2029_fp", "personalaufwand_2030_fp",
          "personalaufwand_diff_2026_2027", "personalaufwand_diff_proz", "stellen_diff_proz",
          "konto502100_2026", "konto502100_2027", "einst_personalaufwand_ohne_502100_diff",
          "einst_personalaufwand_ohne_502100_diff_proz",
          "einst_pa_je_sollstelle_2026", "einst_pa_je_sollstelle_2027", "einst_relevant_E011_personalaufwand",
          "einst_muster_E011"]

prodliste = sorted(set(pa_prod) | set(st_prod))
prod_rows = []
for p in prodliste:
    st = st_prod[p]
    pa = pa_prod.get(p, {})
    bez, s1, s2, vbe = produkte.get(p, ("", None, None, None))
    a = amt_von(p)
    prod_rows.append([a, amt_bez[a], p, bez] + zeile(st, pa, pa_502.get(p, {}), p == "61211")
                     + [vbe, DOK, st["seite"], pa_seite.get(p), s1])
schreibe("produkt_2027.csv", ["amt_kz", "amt", "produkt_nr", "produkt"] + KOPF_W
         + ["vbe_produktblatt", "dokument_id", "seite_teilstellenplan", "seite_teilergebnisplan", "seite_produktblatt"],
         prod_rows)

# ---------------------------------------------------------------- je Amt
st_amt = collections.defaultdict(lambda: dict(soll26=0.0, soll27=0.0, ist26=0.0, b26=0.0, b27=0.0))
pa_amt = collections.defaultdict(lambda: collections.defaultdict(float))
p502_amt = collections.defaultdict(lambda: collections.defaultdict(float))
seiten_amt = collections.defaultdict(set)
for p in prodliste:
    a = amt_von(p)
    for k in ("soll26", "soll27", "ist26", "b26", "b27"):
        st_amt[a][k] += st_prod[p][k]
    for j, b in pa_prod.get(p, {}).items():
        pa_amt[a][j] += b
    for j, b in pa_502.get(p, {}).items():
        p502_amt[a][j] += b
    if pa_seite.get(p):
        seiten_amt[a].add(pa_seite[p])
amt_rows = []
for a in sorted(st_amt, key=lambda k: (k == "ohne", k)):
    st = st_amt[a]
    pa = dict(pa_amt[a])
    amt_rows.append([a, amt_bez[a], ", ".join(p for p in prodliste if amt_von(p) == a)]
                    + [r3(st["b26"]), r3(st["b27"])] + zeile(st, pa, dict(p502_amt[a]), a == "10")
                    + [DOK, amt_seite, "Teilstellenpläne S. 138–277; Teilergebnispläne je Produkt, siehe produkt_2027.csv"])
schreibe("amt_2027.csv", ["amt_kz", "amt", "produkte", "davon_beamte_soll_2026", "davon_beamte_soll_2027"] + KOPF_W
         + ["dokument_id", "seite_amtszuordnung", "belege"], amt_rows)

# ---------------------------------------------------------------- Abstimmungen
def chk(name, a, b, tol=0.0015):
    ok = abs(a - b) <= tol
    pruef.append(f"{'ok ' if ok else 'ABWEICHUNG'} {name}: {a:,.3f} / {b:,.3f}")
    return ok



# ---------------------------------------------------------------- Sachkonten des Personalaufwands (Zeile 10)
kt = collections.defaultdict(lambda: collections.defaultdict(float))
ktbez, ktprod = {}, collections.defaultdict(set)
for k, pos, p, j, b in q("""SELECT sachkonto, position, produkt_nr, jahr, betrag_eur FROM wert WHERE dokument_id=?
                            AND plan='Ergebnisplan' AND ebene='konto' AND zeile_nr=10 AND planstand='Vorlage'""", DOK):
    kt[k][j] += b
    ktbez.setdefault(k, pos)
    ktprod[k].add(p)
schreibe("personalaufwand_sachkonten.csv",
         ["sachkonto", "bezeichnung", "produkte"] + [str(j) for j in JAHRE] + ["diff_2026_2027", "diff_proz",
                                                                              "dokument_id", "seiten"],
         [[k, ktbez[k], len(ktprod[k])] + [round(kt[k][j], 2) for j in JAHRE]
          + [round(kt[k][2027] - kt[k][2026], 2), proz(kt[k][2027], kt[k][2026]), DOK, "Teilergebnispläne S. 285–767"]
          for k in sorted(kt, key=lambda k: -abs(kt[k][2027]))])
schreibe("umschichtung_502100.csv",
         ["amt_kz", "produkt_nr", "produkt", "konto502100_2025", "konto502100_2026", "konto502100_2027",
          "diff_2026_2027", "dokument_id", "seite_teilergebnisplan"],
         [[amt_von(p), p, produkte.get(p, ("",))[0], v.get(2025), v.get(2026), v.get(2027),
           round(v.get(2027, 0) - v.get(2026, 0), 2), DOK, pa_seite.get(p)]
          for p, v in sorted(pa_502.items(), key=lambda kv: kv[1].get(2027, 0) - kv[1].get(2026, 0), reverse=True)
          if abs(v.get(2027, 0) - v.get(2026, 0)) > EPS])
chk("Σ Sachkonten Zeile 10 = Gesamtergebnisplan Z. 10 (2027)", sum(kt[k][2027] for k in kt), pa_ges[2027][0], tol=1)

# ---------------------------------------------------------------- informatorischer Teil (S. 278–280)
inf = collections.OrderedDict()
for sid, s, art_st, fkt, eg, jahr, art, anz, bis, hw in q("""
        SELECT stelle_id, seite, stellenart, funktion, besoldung_eg, jahr, art, anzahl, befristet_bis, hinweis FROM stelle
        WHERE dokument_id=? AND bereich='Nachwuchs' AND zeilentyp='Detail' ORDER BY stelle_id""", DOK):
    if art == "Soll":
        # Erläuterung steht in der DB bei einzeiligen Einträgen doppelt („X X“, Befund an T2) → einfach ausgeben
        if hw:
            h = hw.split(" ")
            if len(h) % 2 == 0 and h[:len(h) // 2] == h[len(h) // 2:]:
                hw = " ".join(h[:len(h) // 2])
        inf[sid] = dict(seite=s, art=art_st, funktion=fkt, eg=eg, soll27=anz, bis=bis, hinweis=hw)
        last = sid
    else:
        inf[last]["ist"] = anz
inf_rows = []
for z in inf.values():
    bis = z["bis"] or ""
    m = re.search(r"(\d{4})", bis)
    ende = int(m.group(1)) if m else None
    e = []
    if z["art"] in ("Befristete Stellen", "Projektstellen") and ende and ende >= 2028:
        e.append("Befristung reicht über 2027 hinaus")
    if z["art"] in ("Befristete Stellen", "Projektstellen") and (z.get("ist") or 0) > EPS and \
            re.search(r"vorübergehend|zusätzlich|Mehrbedarf", z["hinweis"] or ""):
        e.append("besetzt am 01.10.2026 und 2027 weiter ausgebracht (Mehrbedarf) – Fortschreibung prüfen (E-013)")
    if z["art"] in ("Befristete Stellen", "Projektstellen") and (z.get("ist") or 0) < EPS:
        e.append("am 01.10.2026 unbesetzt")
    inf_rows.append([z["art"], z["funktion"], z["eg"], r3(z["soll27"]), r3(z.get("ist")), bis, z["hinweis"],
                     " | ".join(e), DOK, z["seite"]])
schreibe("befristet_projekt_2027.csv",
         ["kategorie", "funktion", "entgelt", "soll_2027", "ist_01_10_2026", "befristet_bis", "erlaeuterung",
          "einst_hinweis", "dokument_id", "seite"], inf_rows)

ges = lambda ber, art, jahr, sart: q("""SELECT SUM(anzahl) FROM stelle WHERE bereich=? AND art=? AND jahr=?
                                       AND stellenart=? AND zeilentyp='Detail'""", ber, art, jahr, sart)[0][0] or 0
kz = lambda name, j: q("SELECT wert FROM kennzahl WHERE tabelle='Vorbericht Stellenübersicht' AND kennzahl=? AND jahr=?",
                       name, j)[0][0]
for j, art in ((2027, "Soll"), (2026, "Soll"), (2026, "Ist-Besetzung")):
    t = sum(st_prod[p][{(2027, 'Soll'): 'soll27', (2026, 'Soll'): 'soll26', (2026, 'Ist-Besetzung'): 'ist26'}[(j, art)]]
            for p in st_prod)
    g = sum(ges(b, art, j, s) for b in ("Kernverwaltung", "Sondervermögen") for s in ("Beamte", "Arbeitnehmer"))
    chk(f"Σ Teilstellenpläne = Σ Gesamtstellenplan (Kern + SV), {art} {j} (Rundung der Stellenanteile je Produkt)", t, g, tol=0.01)
for j in (2026, 2027):
    g = sum(ges(b, "Soll", j, s) for b in ("Kernverwaltung", "Sondervermögen") for s in ("Beamte", "Arbeitnehmer"))
    chk(f"Vorbericht S. 38 Dauerstellen gesamt {j} = Stellenplan Soll {j}", kz("Dauerstellen gesamt", j), g)
ist = sum(ges(b, "Ist-Besetzung", 2026, s) for b in ("Kernverwaltung", "Sondervermögen") for s in ("Beamte", "Arbeitnehmer"))
chk("Vorbericht S. 38 Ist-Besetzung (Spalte 2027) = Stellenplan Ist 30.06.2026", kz(
    "Ist-Besetzung der Soll-Stellen (jeweils zum 30.06. des Vorjahres)", 2027), ist, tol=0.01)
chk("Σ Amtszeilen Stellen Soll 2027 = Σ Teilstellenpläne", sum(v["soll27"] for v in st_amt.values()),
    sum(v["soll27"] for v in st_prod.values()))
for j in JAHRE:
    chk(f"Σ Produkte Personalaufwand {j} = Gesamtergebnisplan Z. 10", sum(pa_prod[p].get(j, 0) for p in pa_prod),
        pa_ges[j][0], tol=1)
    chk(f"Σ Ämter Personalaufwand {j} = Gesamtergebnisplan Z. 10", sum(v.get(j, 0) for v in pa_amt.values()),
        pa_ges[j][0], tol=1)
chk("Σ Δ Stellen (Teilpläne) = Δ Dauerstellen Vorbericht", sum(z["delta"] for z in tsp),
    kz("Dauerstellen gesamt", 2027) - kz("Dauerstellen gesamt", 2026))
chk("Σ Befristete Stellen Soll 2027 (S. 278–280) = Vorbericht S. 40 haushaltsfinanziert",
    sum(z["soll27"] for z in inf.values() if z["art"] == "Befristete Stellen"),
    kz("befristete Stellen - haushaltsfinanziert", 2027))
chk("Σ Projektstellen Soll 2027 (S. 278) = Vorbericht S. 40", sum(z["soll27"] for z in inf.values()
                                                                 if z["art"] == "Projektstellen"),
    kz("(teil-)refinanzierte Projektstellen", 2027))
(OUT / "pruefungen.txt").write_text("\n".join(pruef) + "\n", encoding="utf-8")
print("\n".join(pruef))
print(f"{len(geaendert)} geänderte Teilstellenplanzeilen, {len(gg)} geänderte Zeilen im Gesamtstellenplan")
if any(p.startswith("ABWEICHUNG") for p in pruef):
    raise SystemExit(1)
