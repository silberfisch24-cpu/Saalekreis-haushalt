"""Sonderkapitel Teil D „Soziales“ (TH 06: Unterkunft, Sozialhilfe, Eingliederungshilfe, Wohngeld, Asyl): Daten, Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d06_soz.py

Liest
  - gesamtanalyse/D_einzelanalysen/grundlage/daten/produkte_zeitreihe.csv, konten_zeitreihe.csv (Kosten, Zuschuss,
    Personal und Konten je Produkt 2020–2030, Belege dort je Zeile). Vorher erzeuge_d_grundlage.py laufen lassen.
  - data/hh20xx/kennzahlen.csv (Fälle, Bedarfsgemeinschaften, Personen, Zahlfälle; nur Spalte „Ergebnis“) und
    data/hh20xx/stellenplan.csv (besetzte Stellen am 30.06., nur Summenzeilen)
  - amtliche Statistik (unten als Konstanten mit Bericht und Seite): StaLa Sachsen-Anhalt 6K101 (Sozialhilfe), 6K701 (Wohngeld)
Schreibt
  - gesamtanalyse/D_einzelanalysen/TH06/daten/D06-SOZ.json und grafiken/D06-SOZ_1.svg … _3.svg

Rechenregeln
  - Basis Ist 2025. Zielpfad: Zuschuss wächst höchstens 3,2 bis 4,2 % im Jahr (Vorgabe 23.12.2026). Reserve 2032 =
    Zuschuss auf dem Zielpfad minus erreichbarer Zuschuss; positiv = frei, negativ = verbraucht.
  - Realistisch: Plan 2027 wird erreicht, danach gleiche Menge und 3,5 % Preis im Jahr. Best Case: Menge 2025, 3,5 % im Jahr
    ab Ist 2025. Einzelannahmen (E1–E4) bei Unterkunft, Krankenhilfe und Asyl siehe ANNAHMEN.
"""
import csv, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH06"
GRUND = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten"
ASYL = ("31311", "31321", "31322", "31331", "31341", "31342", "31351")
LEISTUNGEN = {  # Reihenfolge der Darstellung: Anstieg des Zuschusses 2020–2025
    "KdU": ("Unterkunft und Heizung", ("31211",)),
    "HLU": ("Hilfe zum Lebensunterhalt", ("31111",)),
    "KH": ("Krankenhilfe", ("31141",)),
    "EGH": ("Eingliederungshilfe", ("31411",)),
    "WG": ("Wohngeld", ("34611",)),
    "ASYL": ("Asyl", ASYL),
}
NUR_PERSONAL = ("EGH", "WG")          # Zuschuss besteht fast nur aus Personal → Wirkung zählt im Querschnitt Personal
ZIEL = (0.032, 0.042)                 # Zielpfad, Wachstum des Zuschusses pro Jahr
PREIS = 0.035                         # DOKUPRAXIS B5
ANNAHMEN = {
    "E1_kdu_real": "Unterkunft realistisch: Plan 2027, danach Trend des Zuschusses 2020–2025",
    "E2_kdu_best": "Unterkunft Best Case: Kosten je Haushalt +3,5 %, Zahl der Haushalte −1,5 % im Jahr (Plan 2025–2027: −1,5 %)",
    "E3_kh_real": "Krankenhilfe realistisch: Plan 2027 (250 Fälle), danach +5 % im Jahr je Fall",
    "E4_asyl_best": "Asyl Best Case: Zuschuss bleibt auf dem Betrag 2025 (2020–2025 ist er gesunken)",
}
KH_PREIS, BG_RUECKGANG = 0.05, -0.015
START, ZIELJAHR = 2028, 2032

# Statistische Berichte StaLa Sachsen-Anhalt. 6K101: Tab. 1.2 Nettoausgaben Hilfen zur Gesundheit einschl. Erstattungen an
# Krankenkassen (EUR); Empfänger nach Staatsangehörigkeit: Tab. HLU (Personen, 31.12.) und Tab. 4.3 Grundsicherung (4. Quartal).
STALA_6K101 = {  # jahr: (Seite Ausgaben, HzG EUR Saalekreis, HLU gesamt, HLU deutsch, Seite 4.3, Grusi gesamt, Grusi deutsch)
    2020: (6, 335677, 285, 275, 22, 1135, 1070),
    2021: (6, 81504, 310, 295, 22, 1160, 1100),
    2022: (7, 86762, 370, 290, 22, 1385, 1210),
    2023: (7, 594982, 400, 325, 22, 1445, 1235),
    2024: (7, 1136278, 430, 345, 22, 1570, 1305),
    2025: (7, 1376321, 455, 350, 22, 1640, 1315),
}
HZG_KREISE = {  # Nettoausgaben Hilfen zur Gesundheit (EUR) 2021 (S. 6), 2025 (S. 7), alle elf Landkreise
    "Altmarkkreis Salzwedel": (122985, 646851), "Anhalt-Bitterfeld": (165897, 889106), "Börde": (325248, 1299286),
    "Burgenlandkreis": (182367, 2431677), "Harz": (253956, 839806), "Jerichower Land": (211031, 1031032),
    "Mansfeld-Südharz": (253306, 932969), "Saalekreis": (81504, 1376321), "Salzlandkreis": (73733, 1392084),
    "Stendal": (153990, 989312), "Wittenberg": (425589, 793325)}
WOHNGELD_AMTLICH = {  # 6K701: Haushalte mit Wohngeld am 31.12., Saalekreis (mit den Fällen der Stadt Merseburg), Land; Tab. 7
    2020: (1425, 22880), 2021: (1385, 22390), 2022: (1450, 25175), 2023: (2270, 46355), 2024: (2430, 46550), 2025: (2790, 50275)}


def r(x, n=3):
    return None if x is None else round(x, n)


def zahl(s):
    return float(s) if s not in ("", None) else 0.0


def grunddaten():
    d = {}
    with (GRUND / "produkte_zeitreihe.csv").open(encoding="utf-8") as f:
        for z in csv.DictReader(f, delimiter=";"):
            for sp, v in z.items():
                if sp[:4] in ("ist_", "plan"):
                    d.setdefault((z["produkt"], z["groesse"]), {})[int(sp[-4:])] = zahl(v) / 1e6
    return d


def konten():
    d = {}
    with (GRUND / "konten_zeitreihe.csv").open(encoding="utf-8") as f:
        for z in csv.DictReader(f, delimiter=";"):
            d[(z["produkt"], z["konto"])] = {int(k[-4:]): zahl(v) / 1e6 for k, v in z.items() if k[:4] in ("ist_", "plan")}
    return d


def kennzahlen():
    """{(produkt, kennzahl): {jahr: (wert, beleg)}} – je Jahr die Ergebnisspalte, dazu Plan 2026/2027 aus HH 2027."""
    d = {}
    for hh in range(2020, 2028):
        with (REPO / "data" / f"hh{hh}" / "kennzahlen.csv").open(encoding="utf-8") as f:
            for z in csv.DictReader(f):
                if not z["wert"] or (z["art"] != "Ergebnis" and not (hh == 2027 and int(z["jahr"]) in (2026, 2027))):
                    continue
                d.setdefault((z["produkt_nr"], z["kennzahl"]), {}).setdefault(
                    int(z["jahr"]), (abs(float(z["wert"])), f'{z["dokument_id"]} S. {z["seite"]}'))
    return d


def besetzt(produkt):
    d = {}
    for hh in range(2020, 2028):
        with (REPO / "data" / f"hh{hh}" / "stellenplan.csv").open(encoding="utf-8") as f:
            for z in csv.DictReader(f):
                if z["produkt_nr"] == produkt and z["zeilentyp"] == "Summe":
                    j = int(z["stichtag_besetzt"][-4:])
                    d.setdefault(j, dict(besetzt=0.0, soll_folgejahr=0.0, beleg=f'{z["dokument_id"]} S. {z["seite"]}'))
                    d[j]["besetzt"] += float(z["besetzt"] or 0)
                    d[j]["soll_folgejahr"] += float(z["soll_planjahr"] or 0)
    return {j: dict(besetzt=r(v["besetzt"], 2), soll_folgejahr=r(v["soll_folgejahr"], 2), beleg=v["beleg"])
            for j, v in sorted(d.items())}


def rate(a, b, n):
    return (b / a) ** (1 / n) - 1


def main():
    p, k, kz = grunddaten(), konten(), kennzahlen()
    summe = lambda ks, feld, j: sum(p.get((x, feld), {}).get(j, 0.0) for x in ks)
    jahre = range(2020, 2031)
    reihe = {kurz: {feld: {j: summe(ks, feld, j) for j in jahre} for feld in ("kosten", "zuschuss", "personal")}
             for kurz, (_, ks) in LEISTUNGEN.items()}

    # ---- Unterkunft
    kdu, bund = k[("31211", "546100")], {j: k[("31211", "419100")][j] + k[("31211", "419103")][j] for j in range(2020, 2031)}
    bg = {j: v[0] for j, v in kz[("31211", "Bedarfsgemeinschaft (BG)")].items()}
    netto = {j: kdu[j] - bund[j] for j in range(2020, 2031)}
    je_bg = {j: kdu[j] * 1e6 / bg[j] for j in range(2020, 2026)}
    menge = (bg[2025] - bg[2020]) * je_bg[2020] / 1e6
    unterkunft = dict(
        kosten={j: r(kdu[j]) for j in kdu}, bund={j: r(bund[j]) for j in bund}, netto={j: r(netto[j]) for j in netto},
        bundesanteil={j: r(bund[j] / kdu[j] * 100, 1) for j in kdu}, haushalte={j: r(bg[j], 0) for j in sorted(bg)},
        je_haushalt_monat={j: r(je_bg[j] / 12, 0) for j in je_bg},
        verwaltung_jobcenter={j: r(v) for j, v in k[("31211", "545500")].items()},
        wachstum=dict(kosten=r(rate(kdu[2020], kdu[2025], 5) * 100, 1), netto=r(rate(netto[2020], netto[2025], 5) * 100, 1),
                      haushalte=r(rate(bg[2020], bg[2025], 5) * 100, 1), je_haushalt=r(rate(je_bg[2020], je_bg[2025], 5) * 100, 1),
                      zuschuss=r(rate(reihe["KdU"]["zuschuss"][2020], reihe["KdU"]["zuschuss"][2025], 5) * 100, 1)),
        zerlegung_2020_2025=dict(weniger_haushalte=r(menge, 2), hoehere_kosten=r(kdu[2025] - kdu[2020] - menge, 2)),
        kreisanteil_je_100_haushalte=r(100 * je_bg[2025] / 1e6 * netto[2025] / kdu[2025], 3),
        kreisanteil_je_prozent_kosten=r(0.01 * netto[2025], 3))

    # ---- Krankenhilfe
    faelle = {j: v[0] for j, v in kz[("31141", "Fälle")].items()}
    leist = {j: k[("31141", "545400")][j] + k[("31141", "533902")][j] for j in range(2020, 2031)}
    je_fall = {j: leist[j] * 1e6 / faelle[j] for j in range(2020, 2026)}
    nd = {j: (v[2] - v[3]) + (v[5] - v[6]) for j, v in STALA_6K101.items()}
    de_ = {j: v[3] + v[6] for j, v in STALA_6K101.items()}
    mehr = faelle[2025] - faelle[2021]
    quote_vorher = faelle[2021] / (nd[2021] + de_[2021])
    deutsche_mehr = (de_[2025] - de_[2021]) * quote_vorher
    preis_seit_23 = leist[2025] - leist[2023] - (faelle[2025] - faelle[2023]) * je_fall[2023] / 1e6
    kreise = {n: dict(eur_2021=a, eur_2025=b, faktor=r(b / a, 1)) for n, (a, b) in HZG_KREISE.items()}
    andere = [v for n, v in HZG_KREISE.items() if n != "Saalekreis"]
    krankenhilfe = dict(
        faelle={j: r(faelle[j], 0) for j in sorted(faelle)}, leistung={j: r(leist[j]) for j in leist},
        je_fall_jahr={j: r(je_fall[j], 0) for j in je_fall},
        empfaenger_nichtdeutsch=nd, empfaenger_deutsch=de_,
        zuwachs_faelle_2021_2025=r(mehr, 0), davon_ohne_auslaendische_empfaenger_erklaerbar=r(deutsche_mehr, 0),
        anteil_auslaendisch_am_zuwachs=r((1 - deutsche_mehr / mehr) * 100, 0),
        zerlegung_2021_2023=dict(gesamt=r(leist[2023] - leist[2021]), faelle=r((faelle[2023] - faelle[2021]) * je_fall[2021] / 1e6),
                                 kosten_je_fall=r(faelle[2023] * (je_fall[2023] - je_fall[2021]) / 1e6)),
        zerlegung_2023_2025=dict(gesamt=r(leist[2025] - leist[2023]), faelle=r((faelle[2025] - faelle[2023]) * je_fall[2023] / 1e6),
                                 kosten_je_fall=r(preis_seit_23), anteil_kosten_je_fall=r(preis_seit_23 / (leist[2025] - leist[2023]) * 100, 0)),
        zuwachs_faelle_zu_kosten_2025=r(mehr * je_fall[2025] / 1e6, 2), kosten_je_10_faelle=r(10 * je_fall[2025] / 1e6),
        kreisvergleich=kreise, andere_kreise=dict(eur_2021=sum(a for a, _ in andere), eur_2025=sum(b for _, b in andere),
                                                  faktor=r(sum(b for _, b in andere) / sum(a for a, _ in andere), 1)))

    # ---- Wohngeld, Eingliederungshilfe
    st_wg, st_eg = besetzt("34611"), besetzt("31411")
    zf = {j: v[0] for j, v in kz[("34611", "Zahlfälle")].items()}
    pers = {j: v[0] for j, v in kz[("31411", "Anzahl der Personen")].items()}
    wohngeld = dict(
        zahlfaelle={j: r(zf[j], 0) for j in sorted(zf)}, stellen=st_wg,
        faelle_je_stelle={j: r(zf[j] / st_wg[j]["besetzt"], 0) for j in range(2019, 2027)},
        personal={j: r(v) for j, v in reihe["WG"]["personal"].items()},
        haushalte_amtlich={j: v[0] for j, v in WOHNGELD_AMTLICH.items()}, haushalte_land={j: v[1] for j, v in WOHNGELD_AMTLICH.items()},
        personal_je_stelle_plan27=r(reihe["WG"]["personal"][2027] / st_wg[2026]["soll_folgejahr"], 4),
        stellen_bei_quote_2025=r(zf[2027] / (zf[2025] / st_wg[2025]["besetzt"]), 1))
    eingliederung = dict(
        personen={j: r(pers[j], 0) for j in sorted(pers)}, stellen=st_eg,
        personen_je_stelle={j: r(pers[j] / st_eg[j]["besetzt"], 0) for j in range(2020, 2026)},
        personalanteil_2025=r(reihe["EGH"]["personal"][2025] / reihe["EGH"]["kosten"][2025] * 100, 0))

    # ---- Erreichbares Wachstum
    zus = {kurz: reihe[kurz]["zuschuss"] for kurz in LEISTUNGEN}
    trend_kdu = rate(zus["KdU"][2020], zus["KdU"][2025], 5)
    rest = zus["KdU"][2025] - netto[2025]

    def pfad(kurz, fall, j):
        z = zus[kurz]
        if fall == "real":
            if j <= 2027:
                return z[j]
            satz = {"KdU": trend_kdu, "KH": KH_PREIS}.get(kurz, PREIS)
            return z[2027] * (1 + satz) ** (j - 2027)
        n = j - 2025
        if kurz == "KdU":
            return netto[2025] * ((1 + PREIS) * (1 + BG_RUECKGANG)) ** n + rest * (1 + PREIS) ** n
        return z[2025] * (1 if kurz == "ASYL" else (1 + PREIS) ** n)

    wachstum = {}
    for kurz, (name, ks) in list(LEISTUNGEN.items()):
        a = zus[kurz][2025]
        w = {f: pfad(kurz, f, ZIELJAHR) for f in ("real", "best")}
        wachstum[kurz] = dict(
            name=name, produkte=list(ks), zuschuss_2020=r(zus[kurz][2020]), zuschuss_2025=r(a), plan_2027=r(zus[kurz][2027]),
            wachstum_2020_2025=r(rate(zus[kurz][2020], a, 5) * 100, 1),
            zuschuss_2032=dict(real=r(w["real"]), best=r(w["best"])),
            wachstum_2025_2032=dict(real=r(rate(a, w["real"], 7) * 100, 1), best=r(rate(a, w["best"], 7) * 100, 1)),
            reserve_2032={f: dict(ziel_3_2=r(a * (1 + ZIEL[0]) ** 7 - w[f], 2), ziel_4_2=r(a * (1 + ZIEL[1]) ** 7 - w[f], 2))
                          for f in w},
            zaehlt_im_querschnitt_personal=kurz in NUR_PERSONAL,
            abstand_real_best={j: r((pfad(kurz, "real", j) - pfad(kurz, "best", j)) * (j - 2027) / 5, 2)
                               for j in range(START, ZIELJAHR + 1)})
    ges = {j: sum(zus[x][j] for x in zus) for j in jahre}

    def gruppe(namen):
        a = sum(zus[x][2025] for x in namen)
        w = {f: sum(pfad(x, f, ZIELJAHR) for x in namen) for f in ("real", "best")}
        return dict(zuschuss_2020=r(sum(zus[x][2020] for x in namen)), zuschuss_2025=r(a), plan_2027=r(sum(zus[x][2027] for x in namen)),
                    wachstum_2020_2025=r(rate(sum(zus[x][2020] for x in namen), a, 5) * 100, 1),
                    zuschuss_2032={f: r(v) for f, v in w.items()},
                    wachstum_2025_2032={f: r(rate(a, v, 7) * 100, 1) for f, v in w.items()},
                    reserve_2032={f: dict(ziel_3_2=r(a * (1 + ZIEL[0]) ** 7 - w[f], 2), ziel_4_2=r(a * (1 + ZIEL[1]) ** 7 - w[f], 2))
                                  for f in w},
                    abstand_real_best={j: r(sum(wachstum[x]["abstand_real_best"][j] for x in namen), 2)
                                       for j in range(START, ZIELJAHR + 1)})
    alle = list(LEISTUNGEN)
    daten = dict(
        status="vorläufig", einheit="Mio. EUR, falls nicht anders benannt", basisjahr=2025, zielpfad_prozent=[3.2, 4.2],
        preis_prozent=3.5, einzelannahmen=ANNAHMEN,
        grundrechnung=dict(kosten_2020=r(sum(reihe[x]["kosten"][2020] for x in alle), 4), kosten_2025=r(sum(reihe[x]["kosten"][2025] for x in alle), 4),
                           zuschuss_2020=r(ges[2020], 4), zuschuss_2025=r(ges[2025], 4)),
        erreichbares_wachstum=wachstum, summe=gruppe(alle), summe_ohne_personalprodukte=gruppe([x for x in alle if x not in NUR_PERSONAL]),
        summe_ohne_unterkunft=gruppe([x for x in alle if x != "KdU"]),
        zeitreihe={x: {f: {j: r(v) for j, v in reihe[x][f].items()} for f in reihe[x]} for x in alle},
        unterkunft=unterkunft, krankenhilfe=krankenhilfe, wohngeld=wohngeld, eingliederungshilfe=eingliederung,
        belege_kennzahlen={f"{a} {b}": {j: v[1] for j, v in sorted(kz[(a, b)].items())} for a, b in (
            ("31211", "Bedarfsgemeinschaft (BG)"), ("31141", "Fälle"), ("34611", "Zahlfälle"), ("31411", "Anzahl der Personen"))},
        amtliche_statistik=dict(bericht_6k101={j: dict(zip(("seite_ausgaben", "hilfen_zur_gesundheit_eur", "hlu_gesamt", "hlu_deutsch",
                                "seite_grundsicherung", "grundsicherung_gesamt", "grundsicherung_deutsch"), v)) for j, v in STALA_6K101.items()}))
    g.speichere(AUS, "D06-SOZ", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d06_soz.py")
    grafik_1(daten)
    grafik_2(krankenhilfe)
    grafik_3(wohngeld)
    grafik_4(unterkunft)
    print("D06-SOZ:", json.dumps(dict(summe=daten["summe"], je={x: (w["wachstum_2025_2032"], w["reserve_2032"]) for x, w in wachstum.items()}),
                                 ensure_ascii=False))


# ------------------------------------------------------------------ Grafiken
def grafik_1(d):
    """Spanne erreichbares Wachstum je Leistung gegen den Zielpfad."""
    svg = g.Svg("Nur die Unterkunft bleibt sicher unter dem Zielpfad; zusammen halten ihn die sechs Leistungen ein",
                "Erreichbares Wachstum des Zuschusses 2025–2032 je Jahr, Best Case bis realistisch, je Leistung; "
                "graues Band = Zielpfad 3,2 bis 4,2 %", b=760, h=300)
    zeilen = [(w["name"], w) for w in d["erreichbares_wachstum"].values()] + [("Zusammen", d["summe"])]
    links, rechts, oben, dy = 190, 640, 34, 32
    x = lambda v: links + v / 8 * (rechts - links)
    unten = oben + dy * len(zeilen)
    svg.rect(x(3.2), oben - 8, x(4.2) - x(3.2), unten - oben + 8, g.IST_HELL, rx=0)
    svg.text(x(3.7), oben - 14, "Zielpfad", 11.5, g.GEDAEMPFT, "middle", 600)
    for t in range(0, 9, 2):
        svg.linie(x(t), oben - 8, x(t), unten, g.RASTER)
        svg.text(x(t), unten + 16, f"{t} %", 11, g.GEDAEMPFT, "middle")
    for i, (name, w) in enumerate(zeilen):
        yy = oben + i * dy + 12
        a, b = w["wachstum_2025_2032"]["best"], w["wachstum_2025_2032"]["real"]
        letzte = i == len(zeilen) - 1
        if letzte:
            svg.linie(20, yy - 16, rechts, yy - 16, g.GEDAEMPFT)
        svg.text(links - 12, yy + 4, name, 12.5, g.TEXT, "end", 600 if letzte else None)
        svg.linie(x(a), yy, x(b), yy, g.GUT_ZUSATZ, 6)
        svg.punkt(x(a), yy, g.GUT, 5, hohl=True)
        svg.punkt(x(b), yy, g.GUT if b <= 4.2 else g.SCHLECHT, 5.5)
        svg.text(rechts + 14, yy + 4, f"{g.de(a)} bis {g.de(b)} %", 12, g.TEXT, w=600)
    yy = unten + 38
    svg.punkt(links + 6, yy - 4, g.GUT, 5, hohl=True)
    svg.text(links + 16, yy, "Best Case", 11.5)
    svg.punkt(links + 96, yy - 4, g.GUT, 5.5)
    svg.punkt(links + 109, yy - 4, g.SCHLECHT, 5.5)
    svg.text(links + 120, yy, "realistisch, innerhalb / über dem Zielpfad", 11.5)
    svg.schreibe(AUS / "grafiken" / "D06-SOZ_1.svg")


def zwei_felder(svg, links_, rechts_):
    for (titel, einheit, reihen, jahre, l, r_) in ((*links_, 60, 330), (*rechts_, 440, 690)):
        svg.text(l - 40, 18, titel, 13, g.TEXT, w=600)
        hoch = max(v for q in reihen for v in q["werte"].values()) * 1.05
        g.linien(svg, reihen, jahre, vmin=0, vmax=hoch, oben=58, unten=230, links=l, rechts=r_, einheit=einheit, nk=0)


def grafik_2(kh):
    svg = g.Svg("Die Fälle sprangen 2022/2023, seither verdoppelten sich die Kosten je Fall",
                "Links: Fälle der Krankenhilfe und ausländische Empfänger von Sozialhilfe und Grundsicherung, rechts: Kosten je Fall und Jahr, "
                "Ist 2020–2025", b=760, h=290)
    js = list(range(2020, 2026))
    zwei_felder(svg, ("Fälle und Empfänger", "Personen", [
        dict(name="", werte={j: kh["empfaenger_nichtdeutsch"][j] for j in js}, farbe=g.IST),
        dict(name="", werte={j: kh["faelle"][j] for j in js}, farbe=g.SCHLECHT)], js),
        ("Kosten je Fall und Jahr", "EUR", [dict(name="", werte={j: kh["je_fall_jahr"][j] for j in js if j > 2020}, farbe=g.SCHLECHT)], js[1:]))
    svg.text(338, 82, str(kh["empfaenger_nichtdeutsch"][2025]), 11.5, g.IST, w=600)
    g.legende(svg, 20, 276, [("Fälle Krankenhilfe", g.SCHLECHT, "linie"),
                             ("ausländische Empfänger von Sozialhilfe und Grundsicherung", g.IST, "linie")])
    svg.schreibe(AUS / "grafiken" / "D06-SOZ_2.svg")


def grafik_3(wg):
    svg = g.Svg("Bis 2025 folgte das Personal den Fällen; der Sprung 2026 geht darüber hinaus",
                "Links: Zahlfälle Wohngeld (2026 Plan), rechts: besetzte Stellen am 30.06., 2019–2026", b=760, h=290)
    js = list(range(2019, 2027))
    ist = {j: wg["zahlfaelle"][j] for j in js if j <= 2025}
    zwei_felder(svg, ("Zahlfälle im Jahr", "Fälle", [
        dict(name="", werte=ist, farbe=g.TEXT),
        dict(name="", werte={j: wg["zahlfaelle"][j] for j in (2025, 2026)}, farbe=g.IST, strich=g.STRICH_PLAN, hohl=True)], js),
        ("Besetzte Stellen am 30.06.", "Stellen", [dict(name="", werte={j: wg["stellen"][j]["besetzt"] for j in js}, farbe=g.SCHLECHT)], js))
    g.legende(svg, 20, 276, [("Zahlfälle Ist", g.TEXT, "linie"), ("Zahlfälle Plan 2026", g.IST, "linie_plan"),
                             ("besetzte Stellen", g.SCHLECHT, "linie")])
    svg.schreibe(AUS / "grafiken" / "D06-SOZ_3.svg")


def grafik_4(ku):
    svg = g.Svg("Weniger Haushalte, aber deutlich höhere Kosten je Haushalt",
                "Links: Bedarfsgemeinschaften, rechts: Kosten der Unterkunft je Bedarfsgemeinschaft und Monat, Ist 2020–2025", b=760, h=270)
    js = list(range(2020, 2026))
    zwei_felder(svg, ("Haushalte mit Unterkunftskosten", "Anzahl", [dict(name="", werte={j: ku["haushalte"][j] for j in js}, farbe=g.TEXT)], js),
                ("Kosten je Haushalt und Monat", "EUR", [dict(name="", werte={j: ku["je_haushalt_monat"][j] for j in js}, farbe=g.SCHLECHT)], js))
    svg.schreibe(AUS / "grafiken" / "D06-SOZ_4.svg")


if __name__ == "__main__":
    main()
