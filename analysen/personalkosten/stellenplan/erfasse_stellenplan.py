"""T25.1 – Stellenplan nach Funktion und Entgelt-/Besoldungsgruppe 2020–2027.

Erfasst aus den Original-PDFs (Wortpositionen, siehe stellenplan_parser.py):
  1. Gesamtstellenplan Teil A (Beamte) und Teil B (Arbeitnehmer) 2021–2027, Kernverwaltung und Sondervermögen:
     Soll Haushaltsjahr, Soll Vorjahr, besetzt am 30.06. des Vorjahres, Erläuterung.
  2. HH 2020: Gesamtstellenplan ist Scan ohne Textebene (HH2020_HP S. 110–119). Ersatz: Anlagen je Teilplan
     (S. 122–246) für Soll 2020 und Besetzung 30.06.2019; Soll 2020 je Gruppe zusätzlich aus der Vorjahresspalte
     des Gesamtstellenplans 2021 (HH2021_T1), die mit dem Vorbericht übereinstimmt.
  3. KU-/KW-Vermerke aus Spalte 6 (Teil A und B, 2021–2027; 2020 aus den Anlagen).
  4. Informatorischer Teil (Projekt-, Einarbeitungs-, befristete Stellen, Nachwuchs) 2020–2027.

Seitenangaben = PDF-Seite = Spalte seite der DB-Tabelle seite.
Aufruf aus dem Repo-Root: python3 -I analysen/personalkosten/stellenplan/erfasse_stellenplan.py
Ausgabe: analysen/personalkosten/stellenplan/out/
"""
import csv
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[2]
sys.path.insert(0, str(HIER))
from stellenplan_parser import parse_info, parse_info_text, parse_seiten, vermerke  # noqa: E402

OUT = HIER / "out"

# planjahr: dokument_id, Datei, Seiten Gesamtstellenplan (von, bis), erste Seite Sondervermögen, Seiten informatorischer Teil
PLAENE = {
    2021: ("HH2021_T1", "raw/pdf/2021_Beschluss_HH-Plan_Teil-I.pdf", (114, 126), 125, (254, 258)),
    2022: ("HH2022_HP", "raw/pdf/2022_Beschluss_HH-Plan.pdf", (118, 129), 128, (258, 261)),
    2023: ("HH2023_HP", "raw/pdf/2023_Beschluss_HH-Plan.pdf", (112, 123), 122, (256, 260)),
    2024: ("HH2024_KF", "raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf", (122, 135), 132, (269, 273)),
    2025: ("HH2025_T1", "raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf", (128, 139), 138, (279, 283)),
    2026: ("HH2026_T1", "raw/pdf/2026_Beschluss_HH-Plan_Teil-I.pdf", (134, 145), 144, (285, 289)),
    2027: ("HH2027_T1", "raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf", (126, 137), 136, (278, 281)),
}
HH2020 = ("HH2020_HP", "raw/pdf/2020_Beschluss_HH-Plan.pdf", (122, 246), (247, 249))
# HH2020_HP S. 151 trägt keinen Teilplan-Kopf; der Kopf „Anlage zum Teilplan 12621 Brandschutz“ steht erst auf S. 152
# (dort nur die Summenzeile Teil B). Inhalt (Leitstelle, FTZ, Brandschutzprüfer) = Teilplan 12621.
TEILPLAN_KORREKTUR = {("HH2020_HP", 151): "12621"}

# Vorbericht-Werte (Eckwerte Stellenplan) zum Abgleich: (dokument_id, seite, Zeilenanfang) -> {jahr: wert}
VORBERICHT = [
    ("HH2025_T1", 33, "Planstellen Beamte ", range(2020, 2026)),
    ("HH2025_T1", 33, "Planstellen Beamte Sondervermögen", range(2020, 2026)),
    ("HH2025_T1", 33, "Stellen Beschäftigte ", range(2020, 2026)),
    ("HH2027_T1", 38, "Planstellen Beamte ", range(2022, 2028)),
    ("HH2027_T1", 38, "Planstellen Beamte Sondervermögen", range(2022, 2028)),
    ("HH2027_T1", 38, "Stellen Beschäftigte ", range(2022, 2028)),
    ("HH2025_T1", 33, "Ist-Besetzung", range(2020, 2026)),
    ("HH2027_T1", 38, "Ist-Besetzung", range(2022, 2028)),
    ("HH2025_T1", 35, "befristete Stellen - haushaltsfinanziert", range(2020, 2026)),
    ("HH2025_T1", 35, "Einarbeitungsstellen (inkl. ATZ)", range(2020, 2026)),
    ("HH2025_T1", 35, "(teil-)refinanzierte Projektstellen", range(2020, 2026)),
    ("HH2027_T1", 40, "befristete Stellen - haushaltsfinanziert", range(2022, 2028)),
    ("HH2027_T1", 40, "Einarbeitungsstellen (inkl. ATZ)", range(2022, 2028)),
    ("HH2027_T1", 40, "(teil-)refinanzierte Projektstellen", range(2022, 2028)),
]
DB = {"HH2025_T1": "db/haushalt_2025.sqlite", "HH2027_T1": "db/haushalt.sqlite"}


def m(x):
    """VZE in Tausendstel (ganzzahlig), damit Summen exakt sind."""
    return round(x * 1000)


def v(x):
    return f"{x / 1000:.3f}"


def modell_gruppe(g, teil):
    """Gruppenschlüssel der Schnittstelle zu T25: E1…E15, E9a–c, S2…S18, Beamte A6…A16 (Einstiegsämter
    A9mD/A13hD zusammengefasst mit A9/A13), Landrat B."""
    if teil == "A":
        if g.startswith("B"):
            return "B"
        return re.sub(r"(hD|gD|mD|eD)$", "", g)
    return g


def schreibe(name, rows, felder):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def vorbericht_werte():
    out = {}
    for dok, seite, anfang, jahre in VORBERICHT:
        t = sqlite3.connect(ROOT / DB[dok]).execute(
            "select text from seite where dokument_id=? and seite=?", (dok, seite)).fetchone()[0]
        zl = t.split("\n")
        for i, line in enumerate(zl):
            if line.startswith(anfang) and not (anfang == "Planstellen Beamte " and "Sonderverm" in line):
                nums = re.findall(r"\d{1,4},\d{3}", line) or re.findall(r"\d{1,4},\d{3}", zl[i + 1])
                for j, n in zip(jahre, nums):
                    out[(anfang.strip(), j, dok)] = (m(float(n.replace(",", "."))), f"{dok} S. {seite}")
                break
        else:
            raise SystemExit(f"Vorbericht-Zeile nicht gefunden: {dok} S. {seite} {anfang}")
    return out


def main():
    zeilen, summen, info, info_summen = [], [], [], []
    pruef = []

    # 1. Gesamtstellenplan 2021–2027
    for jahr, (dok, datei, (a, b), sv_ab, (ia, ib)) in PLAENE.items():
        kern, s1 = parse_seiten(ROOT / datei, range(a, sv_ab))
        sv, s2 = parse_seiten(ROOT / datei, range(sv_ab, b + 1))
        for kreis, rows, sm in (("Kern", kern, s1), ("Sondervermögen", sv, s2)):
            for r in rows:
                zeilen.append({**r, "planjahr": jahr, "dokument_id": dok, "kreis": kreis, "quelle": "Gesamtstellenplan"})
            for s in sm:
                summen.append({**s, "planjahr": jahr, "dokument_id": dok, "kreis": kreis})
        ir, isum = parse_info(ROOT / datei, range(ia, ib + 1), oben_buendig=(jahr == 2021))
        info += [{**r, "planjahr": jahr, "dokument_id": dok} for r in ir]
        info_summen += [{**s, "planjahr": jahr, "dokument_id": dok} for s in isum]

    # 2. HH 2020 aus den Anlagen je Teilplan
    dok20, datei20, (a, b), (ia, ib) = HH2020
    anl, anl_s = parse_seiten(ROOT / datei20, range(a, b + 1))
    for r in anl:
        tp = TEILPLAN_KORREKTUR.get((dok20, r["seite"]))
        if tp:
            r["teilplan"] = tp
    for s in anl_s:
        tp = TEILPLAN_KORREKTUR.get((dok20, s["seite"]))
        if tp:
            s["teilplan"] = tp
    anl = [{**r, "planjahr": 2020, "dokument_id": dok20, "kreis": "", "quelle": "Anlage je Teilplan"} for r in anl]
    ir, isum = parse_info_text(ROOT / datei20, ia, ib)
    info += [{**r, "planjahr": 2020, "dokument_id": dok20} for r in ir]
    info_summen += [{**s, "planjahr": 2020, "dokument_id": dok20} for s in isum]

    unvollst = [s for s in summen + anl_s if s.get("soll") is None]
    if unvollst:
        raise SystemExit(f"Zeilen mit unvollständigen Zahlen: {unvollst}")

    # ---- Prüfung 1: Zeilensumme = Summenzeile je Plan/Teil/Kreis (Gesamtstellenplan)
    for jahr, (dok, *_r) in PLAENE.items():
        for kreis in ("Kern", "Sondervermögen"):
            for teil in ("A", "B"):
                r = [x for x in zeilen if x["planjahr"] == jahr and x["kreis"] == kreis and x["teil"] == teil]
                s = [x for x in summen if x["planjahr"] == jahr and x["kreis"] == kreis and x["teil"] == teil
                     and x["text"].lower().startswith("insgesamt")]
                if not s:
                    continue
                s = max(s, key=lambda x: x["soll"])  # Leerseiten tragen eine Summenzeile 0,000
                for k in ("soll", "soll_vj", "besetzt_vj"):
                    ist, soll = sum(m(x[k]) for x in r), m(s[k])
                    pruef.append(("Zeilen=Summenzeile", jahr, f"{kreis} Teil {teil} {k}", v(ist), v(soll),
                                  f"{dok} S. {s['seite']}", "ok" if ist == soll else
                                  ("Rundung Quelle ±0,001" if abs(ist - soll) == 1 else f"Abweichung {v(ist - soll)}")))
    # ---- Prüfung 2: Anlagen 2020 je Teilplan = Insgesamt-Zeile des Teilplans
    abw = 0
    for s in anl_s:
        r = [x for x in anl if x["teilplan"] == s["teilplan"] and x["teil"] == s["teil"]]
        if sum(m(x["soll"]) for x in r) != m(s["soll"]) or sum(m(x["besetzt_vj"]) for x in r) != m(s["besetzt_vj"]):
            abw += 1
            pruef.append(("Anlage 2020 Teilplan", 2020, f"TP {s['teilplan']} Teil {s['teil']}",
                          v(sum(m(x['soll']) for x in r)), v(m(s["soll"])), f"{dok20} S. {s['seite']}", "Abweichung"))
    pruef.append(("Anlage 2020 Teilplan", 2020, "Teilpläne mit Abweichung Zeilen/Insgesamt", str(abw), "0", dok20,
                  "ok" if abw == 0 else "prüfen"))
    # ---- Prüfung 3: informatorischer Teil Zeilensumme = Summenzeile
    for s in info_summen:
        r = [x for x in info if x["planjahr"] == s["planjahr"] and x["kategorie"] == s["kategorie"]]
        for k, ks in (("soll", "soll"), ("besetzt_0110_vj", "besetzt")):
            ist, soll = sum(m(x[k] or 0) for x in r), m(s[ks] or 0)
            d = ist - soll
            pruef.append(("Info Zeilen=Summe", s["planjahr"], f"{s['kategorie']} {k}", v(ist), v(soll),
                          f"{s['dokument_id']} S. {s['seite']}",
                          "ok" if d == 0 else ("Rundung Quelle ±0,001" if abs(d) == 1 else f"Abweichung {v(d)}")))

    # ---- Prüfung 4: Abgleich mit Vorbericht
    vb = vorbericht_werte()

    def plan(jahr, kreis, teil, k):
        return sum(m(x[k]) for x in zeilen if x["planjahr"] == jahr and x["kreis"] == kreis and x["teil"] == teil)

    for (label, jahr, dok), (wert, beleg) in sorted(vb.items(), key=lambda x: (x[0][0], x[0][1])):
        ist = None
        if label == "Planstellen Beamte" and jahr in PLAENE:
            ist = plan(jahr, "Kern", "A", "soll")
        elif label == "Planstellen Beamte Sondervermögen" and jahr in PLAENE:
            ist = plan(jahr, "Sondervermögen", "A", "soll")
        elif label == "Stellen Beschäftigte" and jahr in PLAENE:
            ist = plan(jahr, "Kern", "B", "soll") + plan(jahr, "Sondervermögen", "B", "soll")
        elif label == "Stellen Beschäftigte" and jahr == 2020:
            ist = plan(2021, "Kern", "B", "soll_vj")
        elif label == "Planstellen Beamte" and jahr == 2020:
            ist = plan(2021, "Kern", "A", "soll_vj")
        elif label == "Planstellen Beamte Sondervermögen" and jahr == 2020:
            ist = plan(2021, "Sondervermögen", "A", "soll_vj")
        elif label == "Ist-Besetzung" and jahr in PLAENE:
            ist = sum(plan(jahr, kr, t, "besetzt_vj") for kr in ("Kern", "Sondervermögen") for t in "AB")
        elif label == "Ist-Besetzung" and jahr == 2020:
            ist = sum(m(x["besetzt_vj"]) for x in anl)
        else:
            kat = {"befristete Stellen - haushaltsfinanziert": "Befristete Stellen",
                   "Einarbeitungsstellen (inkl. ATZ)": "Einarbeitungsstellen",
                   "(teil-)refinanzierte Projektstellen": "Projektstellen"}[label]
            ist = sum(m(x["soll"]) for x in info if x["planjahr"] == jahr and x["kategorie"] == kat)
        d = ist - wert
        pruef.append(("Vorbericht", jahr, label, v(ist), v(wert), beleg,
                      "ok" if d == 0 else ("Rundung ±0,001" if abs(d) == 1 else f"Abweichung {v(d)}")))
    # Soll 2020: Anlagen je Teilplan gegen Vorjahresspalte HH 2021
    for teil in "AB":
        a20 = sum(m(x["soll"]) for x in anl if x["teil"] == teil)
        g21 = sum(m(x["soll_vj"]) for x in zeilen if x["planjahr"] == 2021 and x["teil"] == teil)
        pruef.append(("Soll 2020 Anlagen vs. HH2021 Vorjahr", 2020, f"Teil {teil} (inkl. SV)", v(a20), v(g21),
                      f"{dok20} S. {a}–{b} / HH2021_T1", "ok" if a20 == g21 else f"Abweichung {v(a20 - g21)}"))

    # ---- Ausgabe Zeilen
    alle = zeilen + anl
    for r in alle:
        r["besetzt_30_06_vj"] = r["besetzt_vj"]
    schreibe("stellen_zeilen.csv", alle,
             ["planjahr", "dokument_id", "seite", "quelle", "kreis", "teilplan", "teil", "abschnitt", "funktion",
              "gruppe", "gruppe_orig", "soll", "soll_vj", "besetzt_30_06_vj", "erlaeuterung"])
    schreibe("befristete_zeilen.csv", info,
             ["planjahr", "dokument_id", "seite", "kategorie", "funktion", "entgelt_orig", "gruppe", "soll",
              "besetzt_0110_vj", "befristet_bis", "erlaeuterung"])

    # ---- KU/KW-Vermerke
    rang = lambda g: (int(re.sub(r"\D", "", g) or 0), g[-1] if g[-1] in "abc" else "")  # noqa: E731
    ver = []
    for r in alle:
        for x in vermerke(r["erlaeuterung"]):
            richtung = ""
            if x["art"] == "KU" and x["von"] and x["zu"]:
                vg = re.sub(r"^(EG|A)", "", x["von"]).lstrip("0")
                zg = re.sub(r"^(EG|A)", "", x["zu"]).lstrip("0")
                if vg.startswith("S") == zg.startswith("S"):
                    richtung = "höher" if rang(zg) > rang(vg) else ("tiefer" if rang(zg) < rang(vg) else "gleich")
                else:
                    richtung = "Wechsel S/E"
            ver.append({"planjahr": r["planjahr"], "dokument_id": r["dokument_id"], "seite": r["seite"],
                        "quelle": r["quelle"], "kreis": r["kreis"], "teilplan": r.get("teilplan", ""), "teil": r["teil"],
                        "funktion": r["funktion"], "gruppe": r["gruppe"], **x, "richtung": richtung})
    schreibe("ku_kw_vermerke.csv", ver, ["planjahr", "dokument_id", "seite", "quelle", "kreis", "teilplan", "teil",
                                         "funktion", "gruppe", "anzahl", "art", "typ", "datum", "von", "zu", "richtung", "text"])

    # ---- Schnittstelle T25: entgeltgruppen.csv (Gesamtstellenplan, Kern + Sondervermögen)
    agg = defaultdict(lambda: [0, set(), ""])

    def add(jahr, art, teil, gruppe, wert, dok, seite):
        a = agg[(jahr, art, teil, modell_gruppe(gruppe, teil))]
        a[0] += wert
        a[1].add(seite)
        a[2] = dok

    for r in zeilen:
        j, d, s = r["planjahr"], r["dokument_id"], r["seite"]
        add(j, "soll", r["teil"], r["gruppe"], m(r["soll"]), d, s)
        add(j - 1, "soll_lt_folgeplan", r["teil"], r["gruppe"], m(r["soll_vj"]), d, s)
        add(j - 1, "besetzt_30_06", r["teil"], r["gruppe"], m(r["besetzt_vj"]), d, s)
    for r in anl:  # nur Besetzung 30.06.2019 (Soll 2020 kommt aus der Vorjahresspalte HH 2021)
        add(2019, "besetzt_30_06", r["teil"], r["gruppe"], m(r["besetzt_vj"]), r["dokument_id"], r["seite"])
    eg = []
    for (jahr, art, teil, gruppe), (wert, seiten, dok) in sorted(agg.items()):
        eg.append({"jahr": jahr, "art": art, "teil": teil, "gruppe": gruppe, "vze": v(wert), "dokument_id": dok,
                   "seiten": f"{min(seiten)}–{max(seiten)}" if len(seiten) > 1 else str(min(seiten))})
    schreibe("entgeltgruppen.csv", eg, ["jahr", "art", "teil", "gruppe", "vze", "dokument_id", "seiten"])

    # Befristete/Projekt/Einarbeitung je Gruppe
    bagg = defaultdict(lambda: [0, 0, set(), ""])
    for r in info:
        if r["kategorie"] not in ("Projektstellen", "Einarbeitungsstellen", "Befristete Stellen"):
            continue
        a = bagg[(r["planjahr"], r["kategorie"], r["gruppe"] or r["entgelt_orig"])]
        a[0] += m(r["soll"])
        a[1] += m(r["besetzt_0110_vj"] or 0)
        a[2].add(r["seite"])
        a[3] = r["dokument_id"]
    schreibe("befristete_entgeltgruppen.csv",
             [{"jahr": j, "kategorie": k, "gruppe": g, "vze_soll": v(a[0]), "vze_besetzt_01_10_vj": v(a[1]),
               "dokument_id": a[3], "seiten": f"{min(a[2])}–{max(a[2])}" if len(a[2]) > 1 else str(min(a[2]))}
              for (j, k, g), a in sorted(bagg.items())],
             ["jahr", "kategorie", "gruppe", "vze_soll", "vze_besetzt_01_10_vj", "dokument_id", "seiten"])

    # ---- Prüfprotokoll
    with open(OUT / "abgleich.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["pruefung", "jahr", "gegenstand", "erfasst", "vergleich", "beleg", "ergebnis"])
        w.writerows(pruef)
    n_ok = sum(1 for p in pruef if p[-1] == "ok")
    print(f"Zeilen Gesamtstellenplan: {len(zeilen)}, Anlagen 2020: {len(anl)}, informatorisch: {len(info)}, "
          f"Vermerke: {len(ver)}")
    print(f"Prüfungen: {len(pruef)}, ok: {n_ok}")
    for p in pruef:
        if p[-1] != "ok":
            print("  ", p)


if __name__ == "__main__":
    main()
