"""T4 Langfristreihe Stellen und Personalaufwand (Stufe 2, Nachtschicht 03./04.12.2026).

Jeder Eckwert steht mit Quelle in BELEGE und wird beim Lauf gegen den Quelltext geprüft (die gedruckte Zeichenkette muss auf
der genannten Seite bzw. in der genannten Zeile der Textfassung stehen). Textfassungen (raw/text, Upload Christian) sind als
"TXT…" gekennzeichnet; Beleg ist dort die Zeilennummer.

Erzeugt in ergebnis/:
  stellen_gesamt_lang.csv     Soll, Besetzung 30.06., befristete und Projektstellen 2017–2027
  stellen_revisionen.csv      gleiche Kennzahl, unterschiedliche Werte in verschiedenen Vorberichten
  personalbudget_lang.csv     Querbudget 99-1 Plan gegen Ergebnis 2019–2027 und Gesamtergebnisplan Zeile 10
  finanzplanung_wandernd.csv  Personalaufwand Zeile 10 je Zieljahr in den Plänen 2024–2027
  stellen_amt_lang.csv        Soll und Besetzung je Amt 2019–2027 (Produktzuordnung HH 2027), Ausschöpfung 2024/2025
  belegpruefung.txt           Ergebnis der Belegprüfung
Aufruf aus dem Repo-Root (nach teilstellenplaene.py und personalaufwand_2025.py):
  python3 -I analysen/personal/zeitreihe/langfrist.py
"""
import csv, re, sqlite3, sys
from collections import defaultdict
from pathlib import Path

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[2]
sys.path.insert(0, str(HIER))
from quellen import seite  # noqa: E402

E = HIER / "ergebnis"
TXT = {
    "TXT2020_HH": ROOT / "raw/text/2020_HH-Plan_Textfassung.txt",
    "TXT2021_ENTWURF": ROOT / "raw/text/2021_Entwurf_HH-Plan_Textfassung.txt",
    "TXT2022_VB": ROOT / "raw/text/2022_plan.txt",
    "TXT2023_VB": ROOT / "raw/text/2023_plan.txt",
}
_txtcache = {}


def quelltext(dok, s):
    if dok in TXT:
        if dok not in _txtcache:
            _txtcache[dok] = open(TXT[dok], encoding="utf-8", errors="replace").read().splitlines()
        lines = _txtcache[dok]
        return "\n".join(lines[s - 1:s + 1])  # Zeile und Folgezeile (Umbrüche der Textfassung)
    return seite(dok, s)


def z(s):
    return float(s.replace(".", "").replace(",", "."))


log = []


def pruefe(dok, s, *strings):
    t = re.sub(r"\s+", " ", quelltext(dok, s))
    fehlt = [x for x in strings if x not in t]
    log.append(f"{'ok ' if not fehlt else 'FEHLT'} {dok} {'Z.' if dok in TXT else 'S.'} {s}: {', '.join(strings)}"
               + (f"  -> fehlt: {fehlt}" if fehlt else ""))
    if fehlt:
        raise SystemExit(log[-1])


# ---------- 1 Vorberichts-Tabellen Stellen ----------
# (Quelle, Seite/Zeile, Kennzahl, {Spaltenjahr: gedruckter Wert})
VB = [
    ("TXT2022_VB", 1099, "dauerstellen", {2022: "932,191", 2021: "906,141", 2020: "906,591", 2019: "910,766", 2018: "929,616"}),
    ("TXT2022_VB", 1101, "ist_30_06_vj", {2022: "824,299", 2021: "809,798", 2020: "818,981", 2019: "810,265", 2018: "828,076"}),
    ("TXT2022_VB", 1101, "quote_proz", {2022: "88,43", 2021: "89,37", 2020: "90,34", 2019: "88,97", 2018: "89,08"}),
    ("TXT2022_VB", 1101, "neue_dauerstellen", {2022: "26,050", 2021: "0,000", 2020: "0,000", 2019: "0,000", 2018: "29,500"}),
    ("TXT2022_VB", 1097, "beamte", {2022: "141,000", 2021: "141,000", 2020: "143,000", 2019: "147,150", 2018: "148,150"}),
    ("TXT2022_VB", 1097, "beamte_sv", {2022: "8,000", 2021: "8,000", 2020: "9,000", 2019: "8,850", 2018: "9,850"}),
    ("TXT2022_VB", 1097, "beschaeftigte", {2022: "783,191", 2021: "757,141", 2020: "754,591", 2019: "754,766", 2018: "770,616"}),
    ("HH2025_T1", 33, "dauerstellen", {2020: "906,591", 2021: "906,141", 2022: "932,191", 2023: "939,146", 2024: "964,996", 2025: "1002,497"}),
    ("HH2025_T1", 33, "ist_30_06_vj", {2020: "818,981", 2021: "809,798", 2022: "824,299", 2023: "832,611", 2024: "847,365", 2025: "858,831"}),
    ("HH2025_T1", 33, "quote_proz", {2020: "90,34", 2021: "89,37", 2022: "88,43", 2023: "89,32", 2024: "90,23", 2025: "89,00"}),
    ("HH2025_T1", 33, "neue_dauerstellen", {2022: "26,050", 2023: "4,000", 2024: "25,850", 2025: "37,501"}),
    ("HH2025_T1", 33, "beamte", {2020: "143,000", 2021: "141,000", 2022: "141,000", 2023: "135,000", 2024: "135,000", 2025: "133,000"}),
    ("HH2025_T1", 33, "beamte_sv", {2020: "9,000", 2021: "8,000", 2022: "8,000", 2023: "6,000", 2024: "6,000", 2025: "6,000"}),
    ("HH2025_T1", 33, "beschaeftigte", {2020: "754,591", 2021: "757,141", 2022: "783,191", 2023: "798,146", 2024: "823,996", 2025: "863,497"}),
    ("HH2026_T1", 34, "dauerstellen", {2021: "906,141", 2022: "932,191", 2023: "939,146", 2024: "964,996", 2025: "1002,497", 2026: "1021,599"}),
    ("HH2026_T1", 34, "ist_30_06_vj", {2021: "809,798", 2022: "824,299", 2023: "832,611", 2024: "847,365", 2025: "858,831", 2026: "879,862"}),
    ("HH2026_T1", 34, "quote_proz", {2021: "89,32", 2022: "90,97", 2023: "89,32", 2024: "90,23", 2025: "89,00", 2026: "87,77"}),
    ("HH2026_T1", 34, "neue_dauerstellen", {2022: "26,050", 2023: "4,000", 2024: "25,850", 2025: "37,501", 2026: "19,102"}),
    ("HH2027_T1", 38, "dauerstellen", {2022: "932,191", 2023: "939,146", 2024: "964,996", 2025: "1002,497", 2026: "1021,599", 2027: "1021,599"}),
    ("HH2027_T1", 38, "ist_30_06_vj", {2022: "824,299", 2023: "832,611", 2024: "847,365", 2025: "858,831", 2026: "879,862", 2027: "920,552"}),
    ("HH2027_T1", 38, "quote_proz", {2022: "90,97", 2023: "89,32", 2024: "90,23", 2025: "89,00", 2026: "87,77", 2027: "90,11"}),
    ("HH2027_T1", 38, "neue_dauerstellen", {2022: "26,050", 2023: "6,955", 2024: "25,850", 2025: "37,501", 2026: "19,102", 2027: "0,000"}),
    ("HH2027_T1", 38, "beamte", {2022: "141,000", 2023: "135,000", 2024: "135,000", 2025: "133,000", 2026: "132,000", 2027: "128,000"}),
    ("HH2027_T1", 38, "beamte_sv", {2022: "8,000", 2023: "6,000", 2024: "6,000", 2025: "6,000", 2026: "6,000", 2027: "6,000"}),
    ("HH2027_T1", 38, "beschaeftigte", {2022: "783,191", 2023: "798,146", 2024: "823,996", 2025: "863,497", 2026: "883,599", 2027: "887,599"}),
    # befristete Stellen und Projektstellen (informatorischer Teil)
    ("TXT2022_VB", 1119, "befristet_haushaltsfinanziert", {2022: "27,500", 2021: "38,800", 2020: "26,100", 2019: "27,500", 2018: "10,600"}),
    ("TXT2022_VB", 1121, "einarbeitung", {2022: "11,000", 2021: "16,000", 2020: "16,300", 2019: "8,000", 2018: "0,000"}),
    ("TXT2022_VB", 1129, "projektstellen", {2022: "24,150", 2021: "15,300", 2020: "16,800", 2019: "19,800", 2018: "17,800"}),
    ("HH2025_T1", 35, "befristet_haushaltsfinanziert", {2020: "26,100", 2021: "38,800", 2022: "27,500", 2023: "35,090", 2024: "32,590", 2025: "56,801"}),
    ("HH2025_T1", 35, "einarbeitung", {2020: "16,300", 2021: "16,000", 2022: "11,000", 2023: "9,300", 2024: "3,500", 2025: "7,000"}),
    ("HH2025_T1", 35, "projektstellen", {2020: "16,800", 2021: "15,300", 2022: "24,150", 2023: "21,200", 2024: "17,600", 2025: "19,800"}),
    ("HH2026_T1", 36, "befristet_haushaltsfinanziert", {2021: "38,800", 2022: "27,500", 2023: "35,090", 2024: "32,590", 2025: "56,801", 2026: "52,487"}),
    ("HH2026_T1", 36, "einarbeitung", {2021: "16,000", 2022: "11,000", 2023: "9,300", 2024: "3,500", 2025: "7,000", 2026: "4,000"}),
    ("HH2026_T1", 36, "projektstellen", {2021: "15,300", 2022: "24,150", 2023: "21,200", 2024: "17,600", 2025: "19,800", 2026: "21,800"}),
    ("HH2027_T1", 40, "befristet_haushaltsfinanziert", {2022: "27,500", 2023: "35,090", 2024: "32,590", 2025: "56,801", 2026: "52,487", 2027: "53,039"}),
    ("HH2027_T1", 40, "einarbeitung", {2022: "11,000", 2023: "9,300", 2024: "3,500", 2025: "7,000", 2026: "4,000", 2027: "2,000"}),
    ("HH2027_T1", 40, "projektstellen", {2022: "24,150", 2023: "21,200", 2024: "17,600", 2025: "19,800", 2026: "21,800", 2027: "15,800"}),
]
RANG = {"TXT2022_VB": 0, "HH2025_T1": 1, "HH2026_T1": 2, "HH2027_T1": 3}

werte = defaultdict(dict)   # (kennzahl, spaltenjahr) -> {quelle: wert}
for dok, s, k, d in VB:
    pruefe(dok, s, *d.values())
    for j, v in d.items():
        werte[(k, j)][dok] = (z(v), s)

gesamt, revisionen = defaultdict(dict), []
for (k, j), d in werte.items():
    beste = max(d, key=lambda q: RANG[q])
    gesamt[j][k] = d[beste][0]
    gesamt[j][f"beleg_{k}"] = f"{beste} {'Z.' if beste in TXT else 'S.'} {d[beste][1]}"
    if len({round(v[0], 3) for v in d.values()}) > 1:
        revisionen.append({"kennzahl": k, "spaltenjahr": j,
                           **{q: f"{v[0]:.3f}".replace(".", ",") for q, v in d.items()}})

# ---------- 2 Personalbudget 99-1 und Zeile 10 ----------
PB = [  # (Jahr, Art, Betrag gedruckt, Quelle, Seite/Zeile)
    (2019, "Ergebnis 99-1 Aufwand", "53.426.468,82", "TXT2021_ENTWURF", 1010),
    (2020, "Plan 99-1 Aufwand", "55.505.400", "TXT2021_ENTWURF", 1010),
    (2020, "Ergebnis 99-1 Aufwand", "55.368.089,53", "TXT2022_VB", 1085),
    (2021, "Plan 99-1 Aufwand", "59.041.300", "TXT2022_VB", 1085),
    (2021, "Ergebnis 99-1 Aufwand", "57.363.652,94", "TXT2023_VB", 1035),
    (2022, "Plan 99-1 Aufwand", "62.689.200", "TXT2023_VB", 1035),
    (2022, "Ergebnis 99-1 Aufwand", "60.374.949,73", "HH2024_KF", 32),
    (2023, "Plan 99-1 Aufwand", "65.385.900", "JA2023", 54),
    (2023, "Ergebnis 99-1 Aufwand", "62.754.124,90", "JA2023", 54),
    (2024, "Plan 99-1 Aufwand", "69.619.900", "JA2024", 57),
    (2024, "Ergebnis 99-1 Aufwand", "68.348.723,73", "JA2024", 57),
    (2025, "Plan 99-1 Aufwand", "74.322.900", "HH2025_T1", 32),
    (2025, "Ergebnis 99-1 Aufwand", "73.869.425,63", "HH2027_T1", 37),
    (2026, "Plan 99-1 Aufwand", "79.752.500", "HH2026_NT1", 8),
    (2026, "Plan 99-1 Aufwand nach Nachtrag", "78.752.500", "HH2026_NT1", 8),
    (2027, "Plan 99-1 Aufwand", "81.280.000", "HH2027_T1", 37),
    # Gesamtergebnisplan Zeile 10 Personalaufwendungen
    (2022, "Ergebnis Zeile 10", "60.737.608,00", "HH2024_KF", 116),
    (2023, "Ansatz Zeile 10", "66.290.100", "HH2024_KF", 116),
    (2024, "Ansatz Zeile 10", "70.619.900", "HH2024_KF", 116),
    (2023, "Ergebnis Zeile 10", "63.116.038,92", "HH2025_T1", 122),
    (2025, "Ansatz Zeile 10", "74.839.700", "HH2025_T1", 122),
    (2024, "Ergebnis Zeile 10", "68.393.437,40", "HH2026_T1", 128),
    (2026, "Ansatz Zeile 10", "80.315.300", "HH2026_T1", 128),
    (2025, "Ergebnis Zeile 10", "73.798.612,15", "HH2027_T1", 120),
    (2026, "Ansatz Zeile 10 nach Nachtrag", "79.315.300", "HH2027_T1", 120),
    (2027, "Ansatz Zeile 10", "81.837.200", "HH2027_T1", 120),
]
pb_rows = []
for j, art, v, dok, s in PB:
    pruefe(dok, s, v)
    pb_rows.append({"jahr": j, "art": art, "betrag_eur": z(v), "quelle": dok, "seite_oder_zeile": s,
                    "beleg_art": "Zeile der Textfassung" if dok in TXT else "Seite"})
pb = {(r["jahr"], r["art"]): r["betrag_eur"] for r in pb_rows}
for j in range(2019, 2026):
    p, e = pb.get((j, "Plan 99-1 Aufwand")), pb.get((j, "Ergebnis 99-1 Aufwand"))
    if p and e:
        pb_rows.append({"jahr": j, "art": "einst_ausschoepfung_99-1_proz", "betrag_eur": round(100 * e / p, 1),
                        "quelle": "[R]", "seite_oder_zeile": "", "beleg_art": ""})
        pb_rows.append({"jahr": j, "art": "einst_unterschreitung_99-1_eur", "betrag_eur": round(e - p, 2),
                        "quelle": "[R]", "seite_oder_zeile": "", "beleg_art": ""})

# ---------- 3 Wandernde Finanzplanung Zeile 10 ----------
FP = [  # (Plan, Seite, {Zieljahr: gedruckter Wert})
    ("HH2024_KF", 116, {2024: "70.619.900", 2025: "71.959.100", 2026: "73.369.100", 2027: "74.777.100"}),
    ("HH2025_T1", 122, {2025: "74.839.700", 2026: "77.055.700", 2027: "78.619.400", 2028: "80.764.500"}),
    ("HH2026_T1", 128, {2026: "80.315.300", 2027: "82.879.600", 2028: "85.820.000", 2029: "88.757.900"}),
    ("HH2027_T1", 120, {2027: "81.837.200", 2028: "83.775.700", 2029: "85.500.900", 2030: "87.185.500"}),
]
fp_rows = []
for dok, s, d in FP:
    pruefe(dok, s, *d.values())
    for j, v in d.items():
        fp_rows.append({"plan": dok, "seite": s, "zieljahr": j, "personalaufwand_zeile10": z(v)})


# ---------- 4 Stellen je Amt ----------
amt = {}
for r in csv.DictReader(open(ROOT / "analysen/personal/ergebnis_2027/produkt_2027.csv"), delimiter=";"):
    amt[r["produkt_nr"]] = (r["amt_kz"], r["amt"])
# Produkte, die es 2027 nicht mehr gibt (Zuordnung nach Fachbezug, [E])
amt.setdefault("21623", ("04-1", "Amt für Bildung und Ausbildungsförderung"))
amt.setdefault("31332", ("06-2", "Ausländeramt"))
amt.setdefault("31352", ("06-2", "Ausländeramt"))
for p_, a_ in {"11113": ("01-2", "Personalrat, Gleichstellungs- u. Seniorenbeauftragung, RPA"),
               "11181": ("01-1", "Stabsstelle Landrat / Beteiligungen"),
               "21614": ("04-1", "Amt für Bildung und Ausbildungsförderung"),
               "21618": ("04-1", "Amt für Bildung und Ausbildungsförderung"),
               "22114": ("04-1", "Amt für Bildung und Ausbildungsförderung"),
               "31131": ("06-1", "Sozialamt"), "36751": ("07", "Jugendamt")}.items():
    amt.setdefault(p_, a_)

tsp = defaultdict(dict)
for r in csv.DictReader(open(E / "teilstellenplaene.csv"), delimiter=";"):
    tsp[int(r["haushaltsjahr"])][r["produkt_nr"]] = r
# Soll eines Jahres: aus dem eigenen Plan (Spalte Haushaltsjahr), sonst Vorjahresspalte des Folgeplans
# Besetzung 30.06. eines Jahres: Vorjahresspalte des Folgeplans
SOLL_QUELLE = {2019: (2020, "soll_vj"), 2020: (2020, "soll_hj"), 2021: (2021, "soll_hj"), 2023: (2024, "soll_vj"),
               2024: (2024, "soll_hj"), 2025: (2025, "soll_hj"), 2026: (2026, "soll_hj"), 2027: (2027, "soll_hj")}
IST_QUELLE = {2019: 2020, 2020: 2021, 2023: 2024, 2024: 2025, 2025: 2026, 2026: 2027}
amt_rows = {}
ohne_amt = set()
for jahr, (plan, sp) in SOLL_QUELLE.items():
    for p, r in tsp[plan].items():
        a = amt.get(p)
        if not a:
            ohne_amt.add((plan, p, r["bezeichnung"]))
            a = ("ohne", "ohne Zuordnung zu einem Amt 2027")
        row = amt_rows.setdefault(a[0], {"amt_kz": a[0], "amt": a[1]})
        row[f"soll_{jahr}"] = row.get(f"soll_{jahr}", 0.0) + float(r[sp])
for jahr, plan in IST_QUELLE.items():
    for p, r in tsp[plan].items():
        a = amt.get(p, ("ohne", "ohne Zuordnung zu einem Amt 2027"))
        row = amt_rows.setdefault(a[0], {"amt_kz": a[0], "amt": a[1]})
        row[f"ist_{jahr}"] = row.get(f"ist_{jahr}", 0.0) + float(r["ist_30_06_vj"])
        # Bezugs-Soll für die Quote: Vorjahresspalte desselben Plans (wie im Plan gedruckt neben der Besetzung)
        row[f"soll_bezug_{jahr}"] = row.get(f"soll_bezug_{jahr}", 0.0) + float(r["soll_vj"])

# Personalaufwand je Produkt: Ansatz 2024 (HH2025), Ergebnis 2024 (HH2026), Ansatz 2025 (HH2026), Ergebnis 2025 (HH2027)
pa25 = {r["produkt_nr"]: r for r in csv.DictReader(open(E / "personalaufwand_hh2025.csv"), delimiter=";")}
db26 = sqlite3.connect(ROOT / "db/haushalt_2026.sqlite")
erg24, k24 = defaultdict(float), defaultdict(float)
for p, b in db26.execute("select produkt_nr, sum(betrag_eur) from wert where plan='Ergebnisplan' and ebene='produkt' and zeile_nr=10 and jahr=2024 and art='Ergebnis' group by 1"):
    erg24[p] = b
for p, b in db26.execute("select produkt_nr, sum(betrag_eur) from wert where plan='Ergebnisplan' and ebene='konto' and sachkonto='502100' and jahr=2024 and art='Ergebnis' group by 1"):
    k24[p] = b
prod25 = {r["produkt_nr"]: r for r in csv.DictReader(open(E / "stellen_produkt_zeitreihe.csv"), delimiter=";")}
for p in set(pa25) | set(erg24) | set(prod25):
    a = amt.get(p, ("ohne", "ohne Zuordnung zu einem Amt 2027"))
    if a[0] == "10":
        continue
    row = amt_rows.setdefault(a[0], {"amt_kz": a[0], "amt": a[1]})
    if p in pa25:
        row["pa_2024_ansatz_ohne_502100"] = row.get("pa_2024_ansatz_ohne_502100", 0.0) + float(pa25[p]["pa_2024_ansatz"]) - float(pa25[p]["k502100_2024_ansatz"])
        row["pa_2023_ergebnis_ohne_502100"] = row.get("pa_2023_ergebnis_ohne_502100", 0.0) + float(pa25[p]["pa_2023_ergebnis"]) - float(pa25[p]["k502100_2023_ergebnis"])
    row["pa_2024_ergebnis_ohne_502100"] = row.get("pa_2024_ergebnis_ohne_502100", 0.0) + erg24.get(p, 0.0) - k24.get(p, 0.0)
    if p in prod25:
        for k in ("einst_pa_2025_ansatz_ohne_502100", "einst_pa_2025_ergebnis_ohne_502100"):
            if prod25[p][k]:
                kk = k.replace("einst_", "")
                row[kk] = row.get(kk, 0.0) + float(prod25[p][k])
# Ansatz 2026 (Beschluss HH2026_T1) und Ansatz 2027 (HH2027_T1) je Produkt ohne 502100, für den Aufwand je Stelle (Auftrag Ü, D5)
db27 = sqlite3.connect(ROOT / "db/haushalt.sqlite")
for jahr, db, dok in ((2026, db26, "HH2026_T1"), (2027, db27, "HH2027_T1")):
    pa, kk = defaultdict(float), defaultdict(float)
    for p, b in db.execute("select produkt_nr, sum(betrag_eur) from wert where dokument_id=? and plan='Ergebnisplan' and ebene='produkt' "
                           "and zeile_nr=10 and jahr=? and art='Ansatz' group by 1", (dok, jahr)):
        pa[p] = b
    for p, b in db.execute("select produkt_nr, sum(betrag_eur) from wert where dokument_id=? and plan='Ergebnisplan' and ebene='konto' "
                           "and sachkonto='502100' and jahr=? and art='Ansatz' group by 1", (dok, jahr)):
        kk[p] = b
    for p in pa:
        a = amt.get(p, ("ohne", "ohne Zuordnung zu einem Amt 2027"))
        if a[0] == "10":
            continue
        row = amt_rows.setdefault(a[0], {"amt_kz": a[0], "amt": a[1]})
        row[f"pa_{jahr}_ansatz_ohne_502100"] = row.get(f"pa_{jahr}_ansatz_ohne_502100", 0.0) + pa[p] - kk.get(p, 0.0)

# Summenzeile über alle Ämter (ohne Amt 10 mit der Personaldeckungsreserve)
summe_aemter = {"amt_kz": "gesamt", "amt": "alle Ämter (ohne 10)"}
for r_ in amt_rows.values():
    for k, v in r_.items():
        if isinstance(v, float):
            summe_aemter[k] = summe_aemter.get(k, 0.0) + v
amt_rows["gesamt"] = summe_aemter
out_amt = []
for a in sorted(amt_rows.values(), key=lambda x: x["amt_kz"]):
    for k in list(a):
        if isinstance(a[k], float):
            a[k] = round(a[k], 3)
    for j in IST_QUELLE:
        s, i = a.get(f"soll_bezug_{j}"), a.get(f"ist_{j}")
        a[f"einst_quote_{j}_proz"] = round(100 * i / s, 1) if s and i is not None else ""
    for j in (2024, 2025):
        p_, e_ = a.get(f"pa_{j}_ansatz_ohne_502100"), a.get(f"pa_{j}_ergebnis_ohne_502100")
        a[f"einst_ausschoepfung_{j}_proz"] = round(100 * e_ / p_, 1) if p_ and e_ is not None else ""
    # [R] Aufwand je Stelle: Ergebnis je besetzter Stelle am 30.06. desselben Jahres; Ansatz je Soll-Stelle desselben Jahres
    for j in (2023, 2024, 2025):
        e_, i_ = a.get(f"pa_{j}_ergebnis_ohne_502100"), a.get(f"ist_{j}")
        a[f"einst_ergebnis_je_besetzte_stelle_{j}"] = round(e_ / i_) if e_ and i_ else ""
    for j in (2024, 2025, 2026, 2027):
        p_, s_ = a.get(f"pa_{j}_ansatz_ohne_502100"), a.get(f"soll_{j}")
        if isinstance(s_, str):
            s_ = float(s_) if s_ else None
        a[f"einst_ansatz_je_soll_stelle_{j}"] = round(p_ / s_) if p_ and s_ else ""
    out_amt.append(a)


def schreibe(name, rows):
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(E / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, delimiter=";")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in keys})


schreibe("stellen_gesamt_lang.csv", [{"jahr": j, **gesamt[j]} for j in sorted(gesamt)])
schreibe("stellen_revisionen.csv", revisionen)
schreibe("personalbudget_lang.csv", pb_rows)
schreibe("finanzplanung_wandernd.csv", fp_rows)
schreibe("stellen_amt_lang.csv", out_amt)
log.append("Produkte ohne Amt 2027: " + "; ".join(f"{p} {b} (Plan {pl})" for pl, p, b in sorted(ohne_amt)))
(E / "belegpruefung.txt").write_text("\n".join(log) + "\n")
print(f"{sum(1 for l in log if l.startswith('ok'))} Belege geprüft, alle gefunden; {len(revisionen)} Revisionen")
print(log[-1])


# [R] Deckungsgrad des Soll (Auftrag Ü, D5): Ansatz je Soll-Stelle zu Ergebnis je besetzter Stelle, Gesamtergebnisplan Zeile 10
# Ansatz/Ergebnis: HH2025_T1 S. 122 (Ansatz 2023 aus HH2024_KF S. 116), HH2026_T1 S. 128, HH2027_T1 S. 120; Stellen HH2027_T1 S. 38, 40
DECKUNG = {2023: (66290100, 63116038.92), 2024: (70619900, 68393437.40), 2025: (74839700, 73798612.15)}
deck = []
for j, (ans, erg) in DECKUNG.items():
    g_ = {int(r["jahr"]): r for r in csv.DictReader(open(E / "stellen_gesamt_lang.csv"), delimiter=";")}
    soll, ist = float(g_[j]["dauerstellen"]), float(g_[j + 1]["ist_30_06_vj"])
    bef = sum(float(g_[j][k]) for k in ("befristet_haushaltsfinanziert", "einarbeitung", "projektstellen"))
    deck.append({"jahr": j, "ansatz_zeile10": ans, "ergebnis_zeile10": erg, "soll": soll, "besetzt_30_06": ist, "befristet_einarb_projekt": bef,
                 "einst_ansatz_je_soll": round(ans / soll), "einst_ergebnis_je_besetzt": round(erg / ist),
                 "einst_deckung_soll_proz": round(100 * (ans / soll) / (erg / ist), 1),
                 "einst_deckung_mit_befristeten_proz": round(100 * (ans / (soll + bef)) / (erg / (ist + bef)), 1)})
schreibe("deckung_soll.csv", deck)
print("Deckung Soll:", [(d_["jahr"], d_["einst_deckung_soll_proz"], d_["einst_deckung_mit_befristeten_proz"]) for d_ in deck])
