"""T15 Langfristlinien 2020–2027: Tabellen für den Bericht.

Liest out/ketten_gesamt_th.csv (sammle_ketten.py), data/ja/ja_eckwerte.csv und
analysen/personal/zeitreihe/ergebnis/stellen_gesamt_lang.csv. Schreibt out/TABELLEN.md und CSV je Tabelle.
Aufruf aus dem Repo-Root (nach sammle_ketten.py): python3 -I analysen/langfristlinien/erzeuge_t15.py
Beträge in Mio. EUR, gerundet auf 0,1. Ist je Teilhaushalt/Produkt = Spalte „Ergebnis“ im Plan zwei Jahre später.
"""
import csv, sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysen/langfristlinien/out"
TH = {"01": "Verwaltungssteuerung", "02": "Interner Service", "03": "Sicherheit/Ordnung", "04": "Schulen/Sport",
      "05": "Kultur", "06": "Soziales", "07": "Jugend", "08": "Gesundheit/Veterinär", "09": "Bauen/Umwelt",
      "10": "Zentrale Finanzleistungen"}
# ÖPNV (54711) wechselte mit dem Plan 2022 von TH 04 nach TH 06 (HH2022_HP S. 45). Ist ab 2020 (Pläne ab 2022) steht im
# neuen Zuschnitt, Ansätze/Finanzplanung der Pläne 2020/2021 und das Ist 2018/2019 im alten. Für TH 04/06 werden diese
# Werte nicht verglichen.

def f(v, d=1):
    return "–" if v is None else f"{v:.{d}f}".replace("-", "−").replace(".", ",")

def fs(v, d=1):
    return "–" if v is None else (("+" if v > 0 else "") + f"{v:.{d}f}").replace("-", "−").replace(".", ",")

def lade_ketten():
    V = {}
    for x in csv.DictReader(open(OUT / "ketten_gesamt_th.csv", encoding="utf-8"), delimiter=";"):
        if x["plan"] != "Ergebnisplan":
            continue
        k = (x["ebene"], x["schluessel"], int(x["zeile_nr"]), int(x["quelle_planjahr"]), int(x["jahr"]), x["art"])
        V[k] = (float(x["betrag_eur"]) / 1e6, x["dokument_id"], x["seite"])
    return V

def satz_ist(V, eb, key, z, j):
    a = V.get((eb, key, z, j, j, "Ansatz"))
    i = V.get((eb, key, z, j + 2, j, "Ergebnis"))
    return a, i

def prognose(V, eb, key, z, j, h):
    a = "Ansatz" if h == 0 else "Finanzplanung"
    return V.get((eb, key, z, j - h, j, a))

def schreibe_csv(name, kopf, zeilen):
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(kopf); w.writerows(zeilen)

def main():
    V = lade_ketten()
    md = ["# T15 – Tabellen Langfristlinien 2020–2027", "",
          "> Erzeugt von `erzeuge_t15.py`. Nicht von Hand ändern. Mio. EUR. Ist je Teilhaushalt = Spalte „Ergebnis“ im Plan "
          "zwei Jahre später (vorläufig, vor Jahresabschluss); Ist gesamt 2019–2024 aus den Jahresabschlüssen. "
          "Belege je Wert in den CSV-Dateien.", ""]

    # L1 Jahresergebnis Plan/Ist laut Jahresabschluss
    ja = defaultdict(dict)
    for x in csv.DictReader(open(ROOT / "data/ja/ja_eckwerte.csv", encoding="utf-8"), delimiter=";"):
        if x["rechenwerk"] == "Ergebnisrechnung" and x["abschnitt"] == "Ordentliches Ergebnis" and x["position"] in ("Erträge", "Aufwendungen") \
           or x["rechenwerk"] == "Ergebnisrechnung" and x["position"] == "Jahresergebnis":
            art = x["spalte"].split()[0]
            ja[int(x["ja_jahr"])][(x["position"], art)] = (float(x["betrag_eur"]) / 1e6, x["dokument_id"], x["seite"])
    md += ["## L1 Jahresergebnis: Plan und Ergebnis laut Jahresabschluss", "",
           "| Jahr | Plan | Ergebnis | Abweichung | davon Erträge | davon Aufwand (− = weniger ausgegeben) | Beleg |",
           "|---|---:|---:|---:|---:|---:|---|"]
    rows = []
    for j in sorted(ja):
        p, e = ja[j][("Jahresergebnis", "Plan")], ja[j][("Jahresergebnis", "Ergebnis")]
        de = ja[j][("Erträge", "Abweichung")][0]; da = ja[j][("Aufwendungen", "Abweichung")][0]
        md.append(f"| {j} | {f(p[0])} | {f(e[0])} | {fs(e[0]-p[0])} | {fs(de)} | {fs(da)} | {e[1]} S. {e[2]} |")
        rows.append([j, round(p[0], 3), round(e[0], 3), round(de, 3), round(da, 3), e[1], e[2]])
    a25, i25 = satz_ist(V, "gesamt", "gesamt", 18, 2025)
    ae25, ie25 = satz_ist(V, "gesamt", "gesamt", 9, 2025); aa25, ia25 = satz_ist(V, "gesamt", "gesamt", 17, 2025)
    md.append(f"| 2025 | {f(a25[0])} | {f(i25[0])} | {fs(i25[0]-a25[0])} | {fs(ie25[0]-ae25[0])} | {fs(ia25[0]-aa25[0])} | "
              f"Plan {a25[1]} S. {a25[2]}, Ist {i25[1]} S. {i25[2]} (vorläufig, vor JA) |")
    md += ["", "Plan 2019–2024 = Planspalte des Jahresabschlusses (fortgeschriebener Plan, 2020 mit Nachtrag). "
           "2025: Satzung; der Nachtrag 2025 senkte den Überschuss auf 11,5 (HH2027_T1 S. 19).", ""]
    schreibe_csv("l1_jahresergebnis.csv", ["jahr", "plan", "ergebnis", "abw_ertraege", "abw_aufwand", "dokument_id", "seite"], rows)

    # L2 Prognosefehler nach Vorlauf
    zeilen = [("gesamt", "gesamt", 9, "Ordentliche Erträge"), ("gesamt", "gesamt", 2, "davon Zuwendungen/allg. Umlagen"),
              ("gesamt", "gesamt", 17, "Ordentliche Aufwendungen"), ("gesamt", "gesamt", 10, "davon Personal"),
              ("gesamt", "gesamt", 12, "davon Sach- und Dienstleistungen"), ("gesamt", "gesamt", 13, "davon Transfer"),
              ("gesamt", "gesamt", 18, "Ordentliches Ergebnis")] + \
             [("budget", k, 18, f"TH {k} {TH[k]} (Zuschuss)") for k in ["02", "04", "06", "07", "09", "10"]]
    md += ["## L2 Treffsicherheit nach Vorlauf: Ist minus Planwert", "",
           "Vorlauf 0 = Ansatz im Plan des Jahres; 1–3 = Finanzplanung im Plan 1–3 Jahre davor. Positiv = Ist höher als geplant "
           "(bei Aufwand: mehr ausgegeben; bei Ergebnis/Zuschuss: besser). Mittel über die Jahre mit Wert.", "",
           "| Zeile | Vorlauf 0 | Vorlauf 1 | Vorlauf 2 | Vorlauf 3 | Einzelwerte Vorlauf 3 (Zieljahr: Abw.) |",
           "|---|---:|---:|---:|---:|---|"]
    rows = []
    for eb, key, z, name in zeilen:
        mittel = []; einzel3 = []
        for h in range(4):
            d = []
            for j in range(2020, 2026):
                if eb == "budget" and key in ("04", "06") and (j - h) <= 2021:
                    continue  # Ansatz/Finanzplanung aus Plänen bis 2021 im alten Zuschnitt (ohne/mit ÖPNV)
                p = prognose(V, eb, key, z, j, h); i = V.get((eb, key, z, j + 2, j, "Ergebnis"))
                if p and i:
                    d.append((j, i[0] - p[0])); rows.append([eb, key, z, name, j, h, round(p[0], 3), p[1], p[2], round(i[0], 3), i[1], i[2]])
            mittel.append(sum(v for _, v in d) / len(d) if d else None)
            if h == 3: einzel3 = d
        md.append(f"| {name} | " + " | ".join(fs(m) for m in mittel) + " | " + ", ".join(f"{j}: {fs(v)}" for j, v in einzel3) + " |")
    md += ["", "TH 04/06: Planwerte aus den Plänen 2020 und 2021 ausgelassen (alter Zuschnitt vor der ÖPNV-Umsetzung, HH2022_HP S. 45). TH 10: Plan 2024 (Kurzfassung) ohne Teilhaushalt 10.", ""]
    schreibe_csv("l2_prognosefehler.csv", ["ebene", "schluessel", "zeile_nr", "zeile", "zieljahr", "vorlauf", "planwert", "dok_plan", "seite_plan",
                                           "ist", "dok_ist", "seite_ist"], rows)

    # L3 Teilhaushalte: Ist-Zuschuss 2018–2025 und Plan-Ist
    md += ["## L3 Teilhaushalte: Ist-Zuschuss 2018–2025 und Abweichung vom Ansatz", "",
           "| TH | Ist 2018 | Ist 2020 | Ist 2022 | Ist 2024 | Ist 2025 | Änderung 2020–2025 | Ist − Ansatz 2022 | 2023 | 2024 | 2025 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    rows = []
    for k in TH:
        ist = {j: V.get(("budget", k, 18, j + 2, j, "Ergebnis")) for j in range(2018, 2026)}
        pi = {}
        for j in range(2022, 2026):
            a, i = satz_ist(V, "budget", k, 18, j)
            pi[j] = (i[0] - a[0]) if a and i else None
        g = lambda j: ist[j][0] if ist[j] else None
        md.append(f"| {k} {TH[k]} | {f(g(2018))} | {f(g(2020))} | {f(g(2022))} | {f(g(2024))} | {f(g(2025))} | "
                  f"{fs(g(2025)-g(2020)) if g(2025) is not None and g(2020) is not None else '–'} | " + " | ".join(fs(pi[j]) for j in range(2022, 2026)) + " |")
        for j in range(2018, 2026):
            if ist[j]: rows.append([k, j, round(ist[j][0], 3), ist[j][1], ist[j][2]])
    md += ["", "Ist 2022 TH 10 fehlt (HH2024_KF ohne Teilhaushalt 10). Positiv bei Ist − Ansatz = besser als geplant. "
           "Ist 2018 TH 04/06 im alten Zuschnitt (ÖPNV noch in TH 04), daher Änderung ab 2020.", ""]
    schreibe_csv("l3_th_ist.csv", ["th", "jahr", "ist_zuschuss", "dokument_id", "seite"], rows)

    # L4 Produkte mit dem größten Zuwachs des Zuschusses 2018–2025
    src = {2018: ("db/haushalt_2020.sqlite", "HH2020_HP"), 2021: ("db/haushalt_2023.sqlite", "HH2023_HP"),
           2023: ("db/haushalt_2025.sqlite", "HH2025_T1"), 2025: ("db/haushalt.sqlite", "HH2027_T1")}
    I = defaultdict(dict); N = {}; B = {}
    for j, (db, d) in src.items():
        c = sqlite3.connect(ROOT / db)
        for p, v, s, bud in c.execute("select schluessel, betrag_eur, seite, budget_kz from wert where dokument_id=? and ebene='produkt' "
                                      "and art='Ergebnis' and jahr=? and plan='Ergebnisplan' and zeile_nr=18", (d, j)):
            I[p][j] = (v / 1e6, d, s); B[p] = bud
        for p, n in c.execute("select produkt_nr, bezeichnung from produkt"):
            N[p] = n
    liste = sorted(((s[2025][0] - s[2018][0], p) for p, s in I.items() if 2018 in s and 2025 in s))
    md += ["## L4 Produkte: größte Veränderung des Ist-Zuschusses 2018–2025", "",
           "| Produkt | TH (2025) | 2018 | 2021 | 2023 | 2025 | Änderung | Beleg 2018 / 2025 |", "|---|---|---:|---:|---:|---:|---:|---|"]
    rows = []
    for d, p in liste[:12] + liste[-3:]:
        s = I[p]; g = lambda j: s[j][0] if j in s else None
        md.append(f"| {p} {N.get(p, '')[:48]} | {B.get(p)} | {f(g(2018))} | {f(g(2021))} | {f(g(2023))} | {f(g(2025))} | {fs(d)} | "
                  f"{s[2018][1]} S. {s[2018][2]} / {s[2025][1]} S. {s[2025][2]} |")
    for p, s in I.items():
        for j, v in s.items(): rows.append([p, N.get(p, ""), j, round(v[0], 4), v[1], v[2]])
    md += ["", "Zuschuss negativ = Bedarf. 36343 (Eingliederungshilfe § 35a) und 31411 gibt es 2018 noch nicht als eigenes Produkt (Wert 0).", ""]
    schreibe_csv("l4_produkte_ist.csv", ["produkt", "bezeichnung", "jahr", "ist_zuschuss", "dokument_id", "seite"], rows)

    # L5 Wachstum Ist gegen Fortschreibung der Finanzplanung
    md += ["## L5 Wachstum je Jahr: Ist 2020–2025 gegen die Fortschreibung in der Finanzplanung", "",
           "| Größe | Ist 2020 | Ist 2025 | Ist-Wachstum je Jahr | FP-Wachstum je Jahr im Plan 2023 | im Plan 2025 | im Plan 2027 |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for eb, key, z, name in [("gesamt", "gesamt", 10, "Personalaufwand"), ("gesamt", "gesamt", 13, "Transferaufwand"),
                             ("budget", "07", 18, "TH 07 Jugend, Zuschuss"), ("budget", "06", 18, "TH 06 Soziales, Zuschuss")]:
        i0 = V[(eb, key, z, 2022, 2020, "Ergebnis")][0]; i1 = V[(eb, key, z, 2027, 2025, "Ergebnis")][0]
        cagr = (i1 / i0) ** (1 / 5) - 1
        fp = []
        for pj in (2023, 2025, 2027):
            a = V[(eb, key, z, pj, pj, "Ansatz")][0]; e = V[(eb, key, z, pj, pj + 3, "Finanzplanung")][0]
            fp.append((e / a) ** (1 / 3) - 1)
        note = " (TH 06: 2020 neuer Zuschnitt im Ist)" if key == "06" else ""
        md.append(f"| {name}{note} | {f(i0)} | {f(i1)} | {fs(cagr*100)} % | " + " | ".join(fs(x*100) + " %" for x in fp) + " |")
    md += ["", "Wachstum je Jahr = geometrisches Mittel [R]. FP-Wachstum = vom Ansatz des Planjahres bis zum dritten Finanzplanungsjahr. "
           "Belege: Ist 2020 Plan 2022, Ist 2025 Plan 2027, Ansätze und Finanzplanung im jeweiligen Plan (siehe l2_prognosefehler.csv / ketten_gesamt_th.csv).", ""]

    # L6 Stellen
    st = {int(x["jahr"]): x for x in csv.DictReader(open(ROOT / "analysen/personal/zeitreihe/ergebnis/stellen_gesamt_lang.csv", encoding="utf-8"), delimiter=";")}
    md += ["## L6 Stellenplan (Vollzeitäquivalente, aus T4)", "", "| Jahr | Dauerstellen | Ist 30.06. Vorjahr | befristet haushaltsfinanziert | Beleg |", "|---|---:|---:|---:|---|"]
    for j in sorted(st):
        x = st[j]
        md.append(f"| {j} | {f(float(x['dauerstellen']))} | {f(float(x['ist_30_06_vj']))} | {f(float(x['befristet_haushaltsfinanziert']))} | "
                  f"{x['beleg_dauerstellen']}; befristet {x['beleg_befristet_haushaltsfinanziert']} |")
    md.append("")
    (OUT / "TABELLEN.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("geschrieben:", OUT / "TABELLEN.md")

if __name__ == "__main__":
    main()
