#!/usr/bin/env python3
"""T57: Datengrundlage der Kosten- und Leistungsrechnung für alle 147 Produkte.

Eingaben (von Hand gepflegt): eingabe/produkte.csv (Kostenansatz, Kennzahl), eingabe/vergleich.csv (Vergleich mit
anderen Landkreisen), eingabe/statistik_menge.csv (amtliche Statistik), eingabe/BERICHT.vorlage.md.
Daten aus dem Repo: db/haushalt*.sqlite, data/zeitreihe/, analysen/vergleichskreise/auswertung/ergebnis.csv.
Ausgaben: out/produkte_klr.csv, out/plan_ist.csv, BERICHT.md. Kein Eingriff in Modell oder Kapitel.

Aufruf: python3 -I analysen/kosten_leistungsrechnung/erzeuge_t57.py [--lesefassung <ordner>]
"""
import csv
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
JAHRE = range(2020, 2026)
ASYL = ("31311", "31321", "31331", "31341", "31351")
TYP = {"E": "Einrichtung", "F": "Leistung je Fall", "B": "Bearbeitung", "V": "Vorhalten oder Vertrag",
       "P": "Zuschuss oder Projekt", "I": "Innere Verwaltung", "X": "keine Leistung"}
ANSATZ = {"E": "Gesamtkosten, daneben Zuschuss", "F": "Leistung je Fall, vor und nach Erstattung", "B": "Personal- und Sachkosten, Gebühren gegenüber",
          "V": "Gesamtkosten, daneben Zuschuss", "P": "Zuschuss", "I": "Gesamtkosten, danach Umlage", "X": "nicht ansetzen"}
STUFE = {"1": "heute möglich", "2": "mit Nachrecherche", "3": "nur mit Abfrage bei den Kreisen", "4": "ausgeschlossen"}
REIHE = {}
KLASSEN = ("gut", "weniger gut", "heute nicht", "nicht sinnvoll")
# Jahr des Ist -> Datenbank des Plans, der es als Ergebnis druckt
IST_DB = {2020: "haushalt_2022", 2021: "haushalt_2023", 2022: "haushalt_2024", 2023: "haushalt_2025", 2024: "haushalt_2026", 2025: "haushalt"}


def lies(pfad):
    with pfad.open(encoding="utf-8-sig", newline="") as f:
        zeilen = list(csv.DictReader(f, delimiter=";"))
    if any(None in z or None in z.values() for z in zeilen):
        raise SystemExit(f"{pfad.name}: Spaltenzahl stimmt nicht")
    return zeilen


def de(x, nk=1):
    return f"{x:,.{nk}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def vz(x, nk=1):
    return ("+" if x > 0 else "") + de(x, nk).replace("-", "−")


def kosten():
    """Ergebnisplan je Produkt aus dem HH-Plan 2027: Ist 2025 und Plan 2027 mit Seite."""
    c = sqlite3.connect(f"file:{REPO / 'db' / 'haushalt.sqlite'}?mode=ro", uri=True)
    k = defaultdict(dict)
    for p, j, z, b, d, s in c.execute(
            "select produkt_nr,jahr,zeile_nr,betrag_eur,dokument_id,seite from wert where plan='Ergebnisplan' and ebene='produkt' "
            "and sachkonto is null and planjahr=2027 and jahr in (2025,2027) and zeile_nr in (9,10,16,17,24,25)"):
        if (j, z) in k[p]:
            raise SystemExit(f"doppelter Wert {p} {j} {z}")
        k[p][j, z] = b
        k[p].setdefault("beleg", set()).add(f"{d} S. {s}")
    namen = dict(c.execute("select produkt_nr,bezeichnung from produkt"))
    return k, namen


def kennzahljahre(prod):
    """Jahre, in denen die führende Kennzahl als Ist gedruckt ist, und der Wert 2025."""
    jahre, wert = defaultdict(list), {}
    for jahr, db in IST_DB.items():
        c = sqlite3.connect(f"file:{REPO / 'db' / (db + '.sqlite')}?mode=ro", uri=True)
        alle = defaultdict(list)
        for p, n, w, d, s in c.execute("select produkt_nr,kennzahl,wert,dokument_id,seite from kennzahl where jahr=? and art like 'Ergebnis%' and produkt_nr is not null", (jahr,)):
            alle[p].append((n, w, d, s))
        for z in prod:
            if z["muster"] and z["muster"] not in ("einw", "stellen", "fest", "bg", "schulen"):
                t = [x for x in alle[z["produkt"]] if x[1] >= 0 and re.search(z["muster"], x[0])]
                if t:
                    jahre[z["produkt"]].append(jahr)
                    if jahr == 2025:
                        wert[z["produkt"]] = t[0]
    return jahre, wert


def reihen():
    r = {}
    for art in ("ist", "ansatz"):
        for z in lies(REPO / "data" / "zeitreihe" / f"{art}_produkt_2027.csv"):
            if z["ord_ergebnis_z18"]:
                r[art, z["produkt_2027"], int(z["jahr"])] = float(z["ord_ergebnis_z18"]) / 1e6
    REIHE.update(r)
    return r


def plan_ist(r, prod, namen):
    """Abweichung = Ist minus Ansatz beim ordentlichen Ergebnis; plus heißt besser als geplant."""
    gruppen = [(z["produkt"], (z["produkt"],)) for z in prod if z["produkt"] not in ASYL and z["typ"] != "X"] + [("313", ASYL)]
    out = []
    for nr, teile in gruppen:
        da = [j for j in JAHRE if all((a, t, j) in r for a in ("ist", "ansatz") for t in teile) or
              (nr == "313" and any(("ist", t, j) in r for t in teile))]
        s = lambda a, j: sum(r.get((a, t, j), 0) for t in teile)
        if not da:
            continue
        abw = {j: s("ist", j) - s("ansatz", j) for j in da}
        mittel, letzte = sum(abw.values()) / len(abw), [abw[j] for j in da if j >= 2023]
        m3 = sum(letzte) / len(letzte)
        umfang = sum(abs(s("ansatz", j)) for j in da) / len(da)
        besser = sum(v > 0 for v in abw.values())
        z = dict(produkt=nr, name="Asylbewerberleistungen (fünf Produkte)" if nr == "313" else namen[nr], abw=abw, mittel=mittel, m3=m3,
                 umfang=umfang, besser=besser, jahre=len(da), ist25=-s("ist", 2025), ist24=-s("ist", 2024), plan27=-s("ansatz", 2027))
        gross = abs(mittel) >= 0.1 and abs(mittel) >= 0.05 * umfang
        z["muster"] = ("regelmäßig besser" if gross and besser >= len(da) - 1 and mittel > 0 else
                       "regelmäßig schlechter" if gross and besser <= 1 and mittel < 0 else
                       "zuletzt schlechter" if len(letzte) == 3 and max(letzte) < 0 and m3 <= -0.1 and abs(m3) >= 0.05 * umfang else
                       "zuletzt besser" if len(letzte) == 3 and min(letzte) > 0 and m3 >= 0.1 and m3 >= 0.05 * umfang else
                       "schwankend" if gross else "nahe am Plan")
        out.append(z)
    return sorted(out, key=lambda z: -abs(z["mittel"]))


def klasse(z):
    if z["status"] == "entfällt":
        return "nicht sinnvoll"
    if z["status"] == "fehlt":
        return "heute nicht"
    return "gut" if z["status"] == "vorhanden" and z["kosten_stand"] != "3" and not z["zweifel"] else "weniger gut"


def tabelle(kopf, zeilen):
    return "\n".join(["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)] + ["| " + " | ".join(map(str, z)) + " |" for z in zeilen])


def rechne():
    prod = lies(HIER / "eingabe" / "produkte.csv")
    vgl = {z["produkt"]: z for z in lies(HIER / "eingabe" / "vergleich.csv")}
    k, namen = kosten()
    inventar = [z["produkt_nr"] for z in lies(REPO / "analysen" / "kennzahlen" / "produkte_inventar.csv")]
    if [z["produkt"] for z in prod] != inventar or set(vgl) != set(inventar) or len(inventar) != 147:
        raise SystemExit("Produktliste ist nicht vollständig")
    kj, kw = kennzahljahre(prod)
    r = reihen()
    # Umlage: Zuschuss der inneren Verwaltung (PG 111) je EUR Personalkosten der übrigen Produkte, Ist 2025
    wert = lambda p, j, zeile: k[p].get((j, zeile), 0.0)
    innen = [z["produkt"] for z in prod if z["produkt"].startswith("111")]
    umlage = -sum(wert(p, 2025, 25) for p in innen) / sum(wert(z["produkt"], 2025, 10) for z in prod if z["produkt"] not in innen)
    for z in prod:
        p = z["produkt"]
        z.update(name=namen[p], klasse=klasse(z), v=vgl[p], kosten25=wert(p, 2025, 17), zus25=-wert(p, 2025, 25), personal25=wert(p, 2025, 10),
                 kosten27=wert(p, 2027, 17), zus27=-wert(p, 2027, 25), ilv25=wert(p, 2025, 24), beleg=" / ".join(sorted(k[p].get("beleg", []))),
                 ist_jahre=[j for j in JAHRE if ("ist", p, j) in r], plan_jahre=[j for j in range(2020, 2028) if ("ansatz", p, j) in r],
                 kz_jahre=kj.get(p, []), menge=kw.get(p))
    return prod, umlage, plan_ist(r, prod, namen), innen


def jahrtext(js, soll):
    fehlt = [j for j in soll if j not in js]
    return "durchgehend" if not fehlt else "fehlt: " + ", ".join(map(str, fehlt))


KOPF = ["Produkt", "Bezeichnung", "Art", "Kosten ansetzen als", "Hinweis zu den Kosten", "Kosten ansetzbar", "Kosten Ist 2025 (EUR)", "Zuschuss Ist 2025 (EUR)",
        "Kosten Plan 2027 (EUR)", "Zuschuss Plan 2027 (EUR)", "Beleg Kosten", "Beste Kennzahl", "Status der Kennzahl", "Vorhanden", "Menge Ist 2025",
        "Beleg Menge", "Kosten je Einheit Ist 2025 (EUR)", "Kennzahl fehlt", "Kritisch", "Zweifel an der Zahl", "Bewertbarkeit", "Ist je Produkt 2020–2025",
        "Ansatz je Produkt 2020–2027", "Ist-Jahre der Kennzahl", "Bruch in der Reihe", "Vergleich mit anderen Landkreisen", "Grundlage des Vergleichs", "Nachrecherche"]


def listenzeile(z):
    m = z["menge"]
    je = z["kosten25"] / m[1] if m and m[1] > 0 and z["je_einheit"] == "ja" else ""
    return [z["produkt"], z["name"], TYP[z["typ"]], ANSATZ[z["typ"]], z["kosten_hinweis"], {"1": "ja", "2": "ja, nach Bereinigung", "3": "nein, Aufteilung fehlt"}[z["kosten_stand"]],
            round(z["kosten25"]), round(z["zus25"]), round(z["kosten27"]), round(z["zus27"]), z["beleg"], z["beste_kennzahl"],
            {"ersatz": "nur Ersatz oder teilweise"}.get(z["status"], z["status"]), z["vorhanden"], m[1] if m else "", f"{m[0]}, {m[2]} S. {m[3]}" if m else "",
            round(je) if je != "" else "", z["fehlt"], z["kritisch"], z["zweifel"], z["klasse"], jahrtext(z["ist_jahre"], JAHRE), jahrtext(z["plan_jahre"], range(2020, 2028)),
            ", ".join(map(str, z["kz_jahre"])), z["bruch"], STUFE[z["v"]["stufe"]], z["v"]["basis"], z["v"]["nachrecherche"]]


PI_KOPF = ["Produkt", "Bezeichnung", *[f"Abweichung {j} (Mio. EUR)" for j in JAHRE], "Mittel", "Mittel 2023–2025", "Muster", "Zuschussbedarf Ist 2024", "Zuschussbedarf Ist 2025", "Zuschussbedarf Plan 2027"]


def pi_zeile(z):
    return [z["produkt"], z["name"], *[round(z["abw"][j], 3) if j in z["abw"] else "" for j in JAHRE], round(z["mittel"], 3), round(z["m3"], 3), z["muster"],
            round(z["ist24"], 3), round(z["ist25"], 3), round(z["plan27"], 3)]


def statistik():
    menge = {(z["code"], z["kreis"]): z for z in lies(HIER / "eingabe" / "statistik_menge.csv")}
    erg = {(z["code"], z["kreis"]): z for z in lies(REPO / "analysen" / "vergleichskreise" / "auswertung" / "ergebnis.csv")}
    return {c: {k: (float(erg[c, k]["eur_je_einwohner"]), float(erg[c, k]["betrag_eur"]) / float(m["menge"])) for (cc, k), m in menge.items() if cc == c}
            for c in dict.fromkeys(c for c, _ in menge)}


def main():
    prod, umlage, pi, innen = rechne()
    st = statistik()
    aus = HIER / "out"
    aus.mkdir(exist_ok=True)
    for name, kopf, zeilen in (("produkte_klr.csv", KOPF, map(listenzeile, prod)), ("plan_ist.csv", PI_KOPF, map(pi_zeile, pi))):
        with (aus / name).open("w", encoding="utf-8", newline="") as f:
            s = csv.writer(f, delimiter=";", lineterminator="\n")
            s.writerow(kopf)
            s.writerows(zeilen)
    ohne = [z for z in prod if z["typ"] != "X"]
    n = lambda f, q=prod: sum(1 for z in q if f(z))
    zus = lambda f: sum(z["zus27"] for z in ohne if f(z)) / 1e6
    gesamt = zus(lambda z: True)
    w = {"umlage": de(umlage * 100, 0), "innen25": de(-sum(-z["zus25"] for z in prod if z["produkt"] in innen) / 1e6), "ilv": n(lambda z: z["ilv25"] > 0),
         "zus": de(gesamt), "n_ist": n(lambda z: len(z["ist_jahre"]) == 6), "n_luecke": n(lambda z: len(z["ist_jahre"]) < 6 or len(z["plan_jahre"]) < 8),
         "n_voll": n(lambda z: len(z["ist_jahre"]) == 6 and len(z["plan_jahre"]) == 8), "kz6": n(lambda z: len(z["kz_jahre"]) == 6), "kz_alle": n(lambda z: z["kz_jahre"]),
         "ueber250": n(lambda z: z["zus27"] >= 250000, ohne), "ueber250_gut": n(lambda z: z["zus27"] >= 250000 and z["klasse"] == "gut", ohne),
         "ueber250_wg": n(lambda z: z["zus27"] >= 250000 and z["klasse"] == "weniger gut", ohne), "ueber250_n": n(lambda z: z["zus27"] >= 250000 and z["klasse"] == "heute nicht", ohne)}
    for i, kl in enumerate(KLASSEN):
        w[f"k{i}_n"], w[f"k{i}_z"] = n(lambda z: z["klasse"] == kl), de(zus(lambda z: z["klasse"] == kl))
        w[f"k{i}_p"] = de(zus(lambda z: z["klasse"] == kl) / gesamt * 100, 0)
    for i in "123":
        w[f"kost{i}"] = n(lambda z: z["kosten_stand"] == i, ohne)
    for i in STUFE:
        w[f"v{i}_n"], w[f"v{i}_z"] = n(lambda z: z["v"]["stufe"] == i), de(zus(lambda z: z["v"]["stufe"] == i))
    w["tab_typ"] = tabelle(["Art", "Produkte", "Zuschuss 2027", "Was anzusetzen ist"],
                           [[TYP[t], n(lambda z: z["typ"] == t), de(zus(lambda z: z["typ"] == t)) if t != "X" else "–", ANSATZ[t]] for t in TYP])
    for kl, schl in zip(KLASSEN, ("gut", "weniger", "nicht")):
        w["tab_" + schl] = tabelle(["Produkt", "Zuschuss 2027", "Kennzahl", "Was noch fehlt"],
                                   [[f"{z['name']} ({z['produkt']})", de(z["zus27"] / 1e6), z["beste_kennzahl"], z["fehlt"] or z["zweifel"] or "–"]
                                    for z in sorted(ohne, key=lambda z: -z["zus27"]) if z["klasse"] == kl][:12])
    w["tab_kritisch"] = tabelle(["Produkt", "Zuschuss 2027", "Ohne diese Zahl geht es nicht"],
                                [[f"{z['name']} ({z['produkt']})", de(z["zus27"] / 1e6), z["fehlt"]] for z in sorted(prod, key=lambda z: -z["zus27"]) if z["kritisch"] == "ja"])
    w["tab_pi"] = tabelle(["Produkt", "Abweichung im Jahr, Mittel 2020–2025", "Mittel 2023–2025", "Muster", "Ist 2025", "HH-Plan 2027"],
                          [[f"{z['name']} ({z['produkt']})", vz(z["mittel"]), vz(z["m3"]), z["muster"], de(z["ist25"]), de(z["plan27"])] for z in pi
                           if z["muster"] not in ("nahe am Plan", "schwankend") and (abs(z["mittel"]) >= 0.25 or abs(z["m3"]) >= 0.25)])
    for m in ("regelmäßig besser", "regelmäßig schlechter", "zuletzt besser", "zuletzt schlechter"):
        q = [z for z in pi if z["muster"] == m]
        w["pi_" + m.replace(" ", "_").replace("ä", "ae").replace("ß", "ss")] = f"{len(q)}"
    summe = {j: sum(v for (a, p, y), v in REIHE.items() if a == "ist" and y == j) - sum(v for (a, p, y), v in REIHE.items() if a == "ansatz" and y == j) for j in JAHRE}
    w["tab_summe"] = tabelle(["", *map(str, JAHRE), "Mittel"], [["Ist besser als geplant, Mio. EUR", *[de(v) for v in summe.values()], de(sum(summe.values()) / 6)]])
    w["pi_besser_m3"] = de(sum(z["m3"] for z in pi if z["muster"] == "regelmäßig besser"))
    w["pi_schlecht_m3"] = de(-sum(z["m3"] for z in pi if "schlechter" in z["muster"]))
    w["n_p"], w["kz_teil"] = n(lambda z: z["typ"] == "P"), w["kz_alle"] - w["kz6"]
    w["krit_z"] = de(zus(lambda z: z["kritisch"] == "ja"))
    w["ueber250_schulen"] = n(lambda z: z["zus27"] >= 250000 and z["klasse"] == "gut" and z["produkt"][:3] in ("216", "217", "219", "221"), ohne)
    w["v1_gut"] = n(lambda z: z["v"]["stufe"] == "1" and z["klasse"] == "gut")
    w["tab_vergleich"] = tabelle(["Stufe", "Produkte", "Zuschuss 2027, Mio. EUR"], [[STUFE[i], w[f"v{i}_n"], w[f"v{i}_z"]] for i in STUFE])
    w["tab_stat"] = tabelle(["Landkreis", "Kita: EUR je Einwohner", "Kita: EUR je Kind", "Lebensunterhalt: EUR je Einwohner", "Lebensunterhalt: EUR je Person"],
                            [[nm, de(st["KITA"][k][0], 0), de(st["KITA"][k][1], 0), de(st["HLU"][k][0], 0), de(st["HLU"][k][1], 0)]
                             for k, nm in (("sk", "**Saalekreis**"), ("blk", "Burgenlandkreis"), ("msh", "Mansfeld-Südharz"), ("abi", "Anhalt-Bitterfeld"), ("hrz", "Harz"), ("wb", "Wittenberg"))])
    w["tab_luecke"] = tabelle(["Produkt", "Ist 2020–2025", "Ansatz 2020–2027", "Grund"],
                              [[f"{z['name']} ({z['produkt']})", jahrtext(z["ist_jahre"], JAHRE), jahrtext(z["plan_jahre"], range(2020, 2028)), z["bruch"] or "neu gebildet"]
                               for z in prod if len(z["ist_jahre"]) < 6 or len(z["plan_jahre"]) < 8])
    t = (HIER / "eingabe" / "BERICHT.vorlage.md").read_text(encoding="utf-8") if (HIER / "eingabe" / "BERICHT.vorlage.md").exists() else "\n".join(f"{a}: {{{{{a}}}}}" for a in w)
    (HIER / "BERICHT.md").write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: str(w[m.group(1)]), t), encoding="utf-8")
    print(f"T57: {len(prod)} Produkte; " + ", ".join(f"{kl} {w[f'k{i}_n']} ({w[f'k{i}_z']})" for i, kl in enumerate(KLASSEN)))
    if "--lesefassung" in sys.argv:
        lesefassung(Path(sys.argv[sys.argv.index("--lesefassung") + 1]).resolve(), prod, pi)


def lesefassung(ordner, prod, pi):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    ordner.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    for blatt, kopf, zeilen in (("Alle Produkte", KOPF, [listenzeile(z) for z in prod]), ("Plan gegen Ist", PI_KOPF, [pi_zeile(z) for z in pi])):
        ws = wb.active if blatt == "Alle Produkte" else wb.create_sheet()
        ws.title = blatt
        ws.append(kopf)
        for z in zeilen:
            ws.append(z)
        for i, name in enumerate(kopf, 1):
            werte = [str(z[i - 1]) for z in zeilen]
            ws.column_dimensions[get_column_letter(i)].width = min(44, max(12, max(map(len, werte)) + 2))
            ws.cell(1, i).font, ws.cell(1, i).fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F3A5F")
        for reihe in ws.iter_rows():
            for c in reihe:
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(c.value, (int, float)):
                    c.number_format = "#,##0" if blatt == "Alle Produkte" else "+#,##0.00;-#,##0.00;0.00" if c.column < 11 else "#,##0.00"
        ws.freeze_panes, ws.auto_filter.ref = "C2", ws.dimensions
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = "1:1"
    wb.save(ordner / "KLR_Datengrundlage_147_Produkte.xlsx")
    sys.path.insert(0, str(REPO / "gesamtanalyse" / "werkzeuge"))
    import erzeuge_pdf as d
    d.AUSGABE = ordner
    h = ordner / "KLR_Datengrundlage.html"
    h.write_text(d.dokument([f'<section class="seite lesen">{d.dokument_lesen(HIER / "BERICHT.md", band="Kosten- und Leistungsrechnung")[1]}</section>'], "Kosten- und Leistungsrechnung"), encoding="utf-8")
    d.drucke(h, h.with_suffix(".pdf"))


if __name__ == "__main__":
    main()
