"""Sonderkapitel Teil D „Soziales“ (TH 06: Unterkunft, Sozialhilfe, Eingliederungshilfe, Wohngeld, Asyl): Daten, Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d06_soz.py

Liest
  - gesamtanalyse/D_einzelanalysen/grundlage/daten/produkte_zeitreihe.csv, konten_zeitreihe.csv (Kosten, Zuschuss,
    Personal und Konten je Produkt 2020–2030, Belege dort je Zeile). Vorher erzeuge_d_grundlage.py laufen lassen.
  - data/hh20xx/kennzahlen.csv (Fälle, Bedarfsgemeinschaften, Personen, Zahlfälle; nur Spalte „Ergebnis“) und
    data/hh20xx/stellenplan.csv (besetzte Stellen am 30.06., nur Summenzeilen)
  - amtliche Statistik (unten als Konstanten mit Bericht und Seite): StaLa Sachsen-Anhalt 6K101 (Sozialhilfe), 6K701 (Wohngeld);
    Wohnkosten der Jobcenter BT-Drs. 21/8477; Angaben der Verwaltung im Sozial- und Gesundheitsausschuss
Schreibt
  - gesamtanalyse/D_einzelanalysen/TH06/daten/D06-SOZ.json und grafiken/D06-SOZ_1.svg … _4.svg

Rechenregeln (Steuerungsseite 23.12.2026)
  - Zielpfad: Zuschuss wächst ab dem Haushalt 2028 höchstens 3,5 % im Jahr, gemessen ab Plan 2027.
    Reserve 2032 = Plan 2027 auf dem Zielpfad minus erreichbarer Zuschuss; positiv = frei, negativ = verbraucht.
  - Alle Raten und Reserven ab 2027 ohne Personal (Regel B4); der Zuschuss der Zeitreihe enthält es.
  - Ist-Trend (Regel B0): Jahresrate aus Ist 2020 und Ist 2025 ohne Personal, belegte Stufen vom Ist 2025 abgezogen, fortgeschrieben
    ab dem vollen Ist 2025. Gerechnet für die Summe der sechs Leistungen, wie das Realszenario auf Blockebene; bewertet wird nur die Summe.
    Raten je Leistung stehen als Spanne daneben (spanne_rate_je_leistung): kleine Startwerte 2020 machen sie unbrauchbar.
  - Kein Pfad liegt 2032 ohne Beleg unter diesem Trend. Unterkunft: eigene Rate; Lebensunterhalt und Krankenhilfe tragen den Rest des
    Trends mit gleicher Rate; Eingliederungshilfe, Wohngeld und Asyl: 3,5 % Preis im Jahr. Einzelannahmen: einzelannahmen.
  - Es gibt keine bezifferte Maßnahme: Für keine Stellschraube sind Spielraum UND Höhe belegt. Stückwerte (100 Haushalte,
    1 % Unterkunftskosten, 10 Fälle Krankenhilfe) zeigen nur die Größenordnung in Preisen des Ist 2025.
  - Eingliederungshilfe, Wohngeld und Asyl belasten den Kreis fast nur mit Personal: Dämpfung zählt allein im Querschnitt Personal.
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
NUR_PERSONAL = ("EGH", "WG", "ASYL")  # Zuschuss besteht fast nur aus Personal → Wirkung zählt im Querschnitt Personal
ZIEL = 0.035                          # Zielpfad: höchstes Wachstum des Zuschusses pro Jahr ab Plan 2027
PREIS = 0.035                         # DOKUPRAXIS B5
BG_RUECKGANG = -0.015
ANNAHMEN = {
    "E1_unterkunft_real": "ab Plan 2027 Trend des Zuschusses 2020–2025",
    "E2_unterkunft_best": "Kosten je Haushalt +3,5 %, Zahl der Haushalte −1,5 % im Jahr (Plan 2025–2027: −1,5 %), mindestens aber der Ist-Trend",
    "E3_lebensunterhalt_krankenhilfe": "beide wachsen ab Plan 2027 mit derselben Rate, sodass die Summe der sechs Leistungen 2032 den Ist-Trend erreicht",
    "E4_uebrige": "Eingliederungshilfe, Wohngeld und Asyl ohne Personal: +3,5 % im Jahr (Beträge nahe null)",
}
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
HZG_KREISE = {  # Nettoausgaben Hilfen zur Gesundheit (EUR) 2025 (S. 7), alle elf Landkreise; nur ein Jahr, keine Trends anderer Kreise (Regel B9)
    "Altmarkkreis Salzwedel": 646851, "Anhalt-Bitterfeld": 889106, "Börde": 1299286,
    "Burgenlandkreis": 2431677, "Harz": 839806, "Jerichower Land": 1031032,
    "Mansfeld-Südharz": 932969, "Saalekreis": 1376321, "Salzlandkreis": 1392084,
    "Stendal": 989312, "Wittenberg": 793325}
EMPFAENGER_2025 = {  # 6K101 2025: HLU am 31.12. (S. 11) gesamt, deutsch; Grundsicherung 4. Quartal (S. 22) gesamt, deutsch
    "Altmarkkreis Salzwedel": (290, 250, 710, 590), "Anhalt-Bitterfeld": (315, 265, 1310, 1085), "Börde": (475, 415, 1280, 1055),
    "Burgenlandkreis": (470, 365, 1720, 1265), "Harz": (670, 605, 1890, 1655), "Jerichower Land": (315, 260, 665, 550),
    "Mansfeld-Südharz": (485, 435, 1355, 1200), "Saalekreis": (455, 350, 1640, 1315), "Salzlandkreis": (590, 505, 2025, 1715),
    "Stendal": (395, 300, 885, 755), "Wittenberg": (345, 290, 1125, 980)}
KDU_JOBCENTER = {  # BT-Drs. 21/8477 (Datenstand August 2026), Jahresdurchschnitt 2025, Haushalte zur Miete, nur die elf Landkreise:
    # Tab. 1 S. 9–10 (Mieterhaushalte, anerkannte Kosten je Monat EUR, darunter mit anerkannten Kosten, mit ungedeckter Differenz), Tab. 7 S. 67–68 Alleinstehende,
    # Tab. 9 S. 85–86 Familien (je Mieterhaushalte, anerkannte Kosten). Kreisfreie Städte bewusst nicht erfasst (andere Ebene).
    "Altmarkkreis Salzwedel": (2766, 420.63, 2634, 455, 1720, 348.05, 748, 556.73), "Anhalt-Bitterfeld": (5903, 458.13, 5647, 1052, 3648, 378.63, 1680, 609.44),
    "Börde": (3931, 425.85, 3786, 902, 2449, 354.20, 1090, 568.97), "Burgenlandkreis": (7051, 445.73, 6816, 890, 4265, 368.03, 2041, 589.79),
    "Harz": (7019, 441.43, 6872, 1244, 4500, 376.89, 1804, 579.59), "Jerichower Land": (2646, 437.54, 2590, 662, 1622, 367.20, 763, 571.23),
    "Mansfeld-Südharz": (5388, 482.51, 5291, 579, 3224, 394.30, 1611, 647.47), "Saalekreis": (5793, 484.70, 5639, 370, 3352, 395.38, 1847, 635.99),
    "Salzlandkreis": (8067, 421.22, 8066, 833, 5172, 360.61, 2130, 557.15), "Stendal": (4845, 432.56, 4738, 1394, 2863, 357.15, 1483, 565.66),
    "Wittenberg": (3658, 439.91, 3593, 404, 2180, 360.92, 1144, 579.76)}
AUSSCHUSS = dict(  # Sozial- und Gesundheitsausschuss, Angaben der Verwaltung (Datum der Sitzung, Seite)
    krankenhilfe_ukraine={"2023-08": dict(faelle=180, davon_ukraine=154, beleg="Niederschrift 25.09.2023 S. 4"),
                          "2024-09": dict(personen_rund=200, anteil_ukraine_prozent_rund=90, beleg="Niederschrift 23.09.2024 S. 3")},
    krankenhilfe_meldung=dict(personen={"2022-06 bis 12": 130, "2023": 184, "2024-01 bis 06": 195}, beleg="Schreiben an den Landkreistag 12.08.2024 S. 2"),
    krankenhilfe_abrechnung_2024=dict(januar=210513.57, maerz=474881.65, jahr=1170086.17, beleg="Jahresübersicht 2024, 10.02.2025 S. 2"),
    wohngeld=dict(arbeitsmenge={"2022-07": 1544, "2023-07": 2904, "2024-07": 3002, "beleg": "Wohngeldbearbeitung 23.09.2024 S. 1"},
                  zahlfaelle_gerundet={"2022-12": 1100, "2023-08": 1965, "beleg": "Fallzahlen 25.09.2023 S. 1"},
                  offene_erstantraege={"2022-12": 400, "2023-08": 680, "beleg": "Fallzahlen 25.09.2023 S. 1"},
                  bearbeitungsdauer_monate={"2025-01": 9, "2025-08": 5, "beleg": "Wohngeldstatistik 22.09.2025 S. 1, aus Grafik abgelesen"},
                  bedarf_stellen_laut_verwaltung=dict(wert=19, beleg="Niederschrift 22.09.2025 S. 2")))
WOHNGELD_AMTLICH = {  # 6K701 Tab. 7, S. 12: Haushalte mit Wohngeld am 31.12., Saalekreis (mit den Fällen der Stadt Merseburg), Land
    2020: (1425, 22880), 2021: (1385, 22390), 2022: (1450, 25175), 2023: (2270, 46355), 2024: (2430, 46550), 2025: (2790, 50275)}


def r(x, n=3):
    return None if x is None else round(x, n) + 0  # + 0: aus -0.0 wird 0.0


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
                name = z["kennzahl"].split(" (Jahres")[0].replace("Anzahl der Personen", "Personen")  # Zusatz „(Jahresdurchschnitt)“ ab HH 2024
                d.setdefault((z["produkt_nr"], name), {}).setdefault(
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

    def uebrige(menge_, wert):
        zeilen = [v for n, v in KDU_JOBCENTER.items() if n != "Saalekreis"]
        return sum(v[menge_] * v[wert] for v in zeilen) / sum(v[menge_] for v in zeilen)
    sk = KDU_JOBCENTER["Saalekreis"]
    abstand = sk[1] - uebrige(0, 1)
    andere_jc = [v for n, v in KDU_JOBCENTER.items() if n != "Saalekreis"]
    unterkunft["vergleich_landkreise_2025"] = dict(
        einheit="anerkannte Kosten je Mieterhaushalt und Monat, EUR", saalekreis=sk[1], uebrige_zehn=r(uebrige(0, 1), 2),
        abstand=r(abstand, 2), abstand_prozent=r(abstand / uebrige(0, 1) * 100, 1),
        alleinstehende=dict(saalekreis=sk[5], uebrige_zehn=r(uebrige(4, 5), 2)), familien=dict(saalekreis=sk[7], uebrige_zehn=r(uebrige(6, 7), 2)),
        anteil_mit_ungedeckter_miete=dict(saalekreis=r(sk[3] / sk[2] * 100, 1), uebrige_zehn=r(
            sum(v[3] for v in andere_jc) / sum(v[2] for v in andere_jc) * 100, 1)),
        groessenordnung_mio=r(abstand * sk[0] * 12 / 1e6, 2), davon_kreis_mio=r(abstand * sk[0] * 12 / 1e6 * netto[2025] / kdu[2025], 2),
        hinweis="Größenordnung, kein Einsparbetrag: Mietniveau und Grenzwerte sind nicht getrennt",
        je_landkreis={n: v[1] for n, v in KDU_JOBCENTER.items()}, beleg="BT-Drs. 21/8477 Tab. 1, 7, 9, S. 9–10, 67–68, 85–86")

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
    kreise = {}
    for n, b in HZG_KREISE.items():
        h, hd, u, ud = EMPFAENGER_2025[n]
        kreise[n] = dict(eur_2025=b, empfaenger=h + u, auslaendisch=h - hd + u - ud,
                         auslaendisch_prozent=r((h - hd + u - ud) / (h + u) * 100, 0), eur_je_empfaenger=r(b / (h + u), 0))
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
        faelle_ohne_ukraine_geschaetzt={2020: r(faelle[2020], 0), 2021: r(faelle[2021], 0), 2023: r(faelle[2023] * (1 - 154 / 180), 0),
                                        2024: r(faelle[2024] * (1 - 0.9), 0)},  # Anteile aus AUSSCHUSS["krankenhilfe_ukraine"]
        je_fall_mittel_2023_2025=r(sum(leist[j] for j in (2023, 2024, 2025)) * 1e6 / sum(faelle[j] for j in (2023, 2024, 2025)), 0),
        zerlegung_je_jahr={j: dict(gesamt=r(leist[j] - leist[j - 1]), faelle=r((faelle[j] - faelle[j - 1]) * je_fall[j - 1] / 1e6),
                                   kosten_je_fall=r(faelle[j] * (je_fall[j] - je_fall[j - 1]) / 1e6)) for j in (2024, 2025)},
        zuwachs_faelle_zu_kosten_2025=r(mehr * je_fall[2025] / 1e6, 2), kosten_je_10_faelle=r(10 * je_fall[2025] / 1e6),
        kreisvergleich_status="ungeprüft: Bezugsgröße ist eine eigene Rechnung (Empfänger am 31.12. plus Grundsicherung im 4. Quartal)",
        kreisvergleich=kreise, andere_kreise=dict(eur_2025=sum(andere), eur_je_empfaenger=r(sum(andere) / sum(v["empfaenger"] for n, v in kreise.items() if n != "Saalekreis"), 0)))

    # ---- Wohngeld, Eingliederungshilfe
    st_wg, st_eg = besetzt("34611"), besetzt("31411")
    zf = {j: v[0] for j, v in kz[("34611", "Zahlfälle")].items()}
    pers = {j: v[0] for j, v in kz[("31411", "Personen")].items()}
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

    # ---- Erreichbares Wachstum ab Plan 2027
    zus = {kurz: reihe[kurz]["zuschuss"] for kurz in LEISTUNGEN}
    trend_kdu = rate(zus["KdU"][2020], zus["KdU"][2025], 5)
    rest27 = zus["KdU"][2027] - netto[2027]

    # Ist-Trend ohne Personal (Regel B0): Jahresrate 2020–2025, bereinigt um belegte Stufen, fortgeschrieben ab dem vollen Ist 2025.
    # Stufe = Betrag im Ist des Jahres, in dem sie auftritt; sie bleibt im Niveau, wird aber nicht als Anstieg fortgeschrieben.
    ohne = {x: {j: zus[x][j] - reihe[x]["personal"][j] for j in jahre} for x in LEISTUNGEN}
    hlu_neu = (STALA_6K101[2022][2] - STALA_6K101[2022][3]) - (STALA_6K101[2021][2] - STALA_6K101[2021][3])
    stufen = {
        "HLU": [dict(jahr=2022, typ="stufe", mio=r(hlu_neu * ohne["HLU"][2022] / STALA_6K101[2022][2], 3), beleg="HH2023_HP S. 46; StaLA 6K101 2021 S. 10, 2022 S. 11",
                     text=f"Wechsel Geflüchteter aus der Ukraine in die Sozialhilfe: {hlu_neu} ausländische Empfänger mehr als 2021, mal Zuschuss je Empfänger 2022; Annahme: Zuwachs Nichtdeutsche = Ukraine")],
        "KH": [dict(jahr=2023, typ="stufe", mio=r(AUSSCHUSS["krankenhilfe_ukraine"]["2023-08"]["davon_ukraine"] * je_fall[2023] / 1e6, 3),
                    beleg="Sozial- und Gesundheitsausschuss 25.09.2023, Niederschrift S. 4; HH2025_T1 S. 555",
                    text="154 Fälle aus der Ukraine (Stichtag August 2023) mal Ausgaben je Fall 2023 (brutto, Jahresdurchschnitt)")]}
    stufe = {x: sum(s["mio"] for s in stufen.get(x, [])) for x in LEISTUNGEN}
    ist = {j: sum(ohne[x][j] for x in LEISTUNGEN) for j in (2020, 2025)}
    trend_rate = rate(ist[2020], ist[2025] - sum(stufe.values()), 5)
    trend_gesamt = ist[2025] * (1 + trend_rate) ** 7
    raten_je = {x: rate(ohne[x][2020], ohne[x][2025] - stufe[x], 5) for x in ("KdU", "HLU", "KH")}
    trend_je = {x: ohne[x][2025] * (1 + q) ** 7 for x, q in raten_je.items()}
    kleine_2032 = sum(ohne[x][2027] for x in NUR_PERSONAL) * (1 + PREIS) ** 5
    rate_rest = rate(ohne["HLU"][2027] + ohne["KH"][2027], trend_gesamt - trend_je["KdU"] - kleine_2032, 5)

    def pfad_roh(kurz, fall, j):
        z27, n = zus[kurz][2027], j - 2027
        if kurz == "KdU":
            return z27 * (1 + trend_kdu) ** n if fall == "real" else \
                netto[2027] * ((1 + PREIS) * (1 + BG_RUECKGANG)) ** n + rest27 * (1 + PREIS) ** n
        return z27 * (1 + PREIS) ** n

    def pfad(kurz, fall, j):
        """Pfad mit Personal; Untergrenze der Summe ist der Ist-Trend (Regel B0)."""
        personal = lambda t: reihe[kurz]["personal"][2027] * (1 + PREIS) ** (t - 2027)
        if kurz in ("HLU", "KH"):
            return ohne[kurz][2027] * (1 + rate_rest) ** (j - 2027) + personal(j)
        if kurz == "KdU" and pfad_roh(kurz, fall, ZIELJAHR) - personal(ZIELJAHR) < trend_je[kurz]:
            return ohne[kurz][2027] * (trend_je[kurz] / ohne[kurz][2027]) ** ((j - 2027) / (ZIELJAHR - 2027)) + personal(j)
        return pfad_roh(kurz, fall, j)

    # Gegenprobe Unterkunft: Haushalte bleiben gleich, Kosten je Haushalt steigen weiter wie 2020–2025
    teuer = rate(je_bg[2020], je_bg[2025], 5)
    risiko = netto[2027] * (1 + teuer) ** 5 + rest27 * (1 + PREIS) ** 5
    pers_kdu = reihe["KdU"]["personal"][2027]
    unterkunft["risiko_2032"] = dict(annahme="Haushalte gleich, Kosten je Haushalt weiter wie 2020–2025", zuschuss=r(risiko),
                                     wachstum=r(rate(zus["KdU"][2027] - pers_kdu, risiko - pers_kdu * (1 + PREIS) ** 5, 5) * 100, 1),
                                     reserve=r(zus["KdU"][2027] * (1 + ZIEL) ** 5 - risiko, 2))

    def ergebnis(namen):
        s_ = lambda j: sum(zus[x][j] for x in namen)
        ps = lambda j: sum(reihe[x]["personal"][j] for x in namen)
        # Erreichbares Wachstum ohne Personal (Regel B4); Personal wächst mit PREIS und wird abgezogen.
        start = s_(2027) - ps(2027)
        w = {f: {j: sum(pfad(x, f, j) for x in namen) - ps(2027) * (1 + PREIS) ** (j - 2027) for j in range(2027, ZIELJAHR + 1)}
             for f in ("real", "best")}
        ziel = {j: start * (1 + ZIEL) ** (j - 2027) for j in range(2027, ZIELJAHR + 1)}
        return dict(
            zuschuss_2020=r(s_(2020)), zuschuss_2025=r(s_(2025)), plan_2027=r(s_(2027)), plan_2030=r(s_(2030)),
            anstieg_2020_2025=r(s_(2025) - s_(2020)),
            wachstum_2020_2025=r(rate(s_(2020), s_(2025), 5) * 100, 1), wachstum_2025_2027=r(rate(s_(2025), s_(2027), 2) * 100, 1),
            finanzplan_2027_2030=r(rate(s_(2027), s_(2030), 3) * 100, 1), personal_2027=r(ps(2027)),
            plan_2027_ohne_personal=r(start), erreichbar_ab_2027={f: r(rate(start, w[f][ZIELJAHR], 5) * 100, 1) if start > 0.05 else None for f in w},  # Rate nahe null sinnlos
            ohne_personal_2032={f: r(w[f][ZIELJAHR]) for f in w}, zielpfad_2032=r(ziel[ZIELJAHR]),
            reserve_jahr={f: {j: r(ziel[j] - w[f][j], 2) for j in range(START, ZIELJAHR + 1)} for f in w},
            reserve_2032={f: r(ziel[ZIELJAHR] - w[f][ZIELJAHR], 2) for f in w})

    # Übergabe an Datengrundlage und Szenarien (Regel B0): absoluter Jahrespfad je Produkt, Personal herausgerechnet.
    # Personal wächst hier mit PREIS; seine Dämpfung zählt allein im Querschnitt. Asyl: die Produkte der Gruppe wachsen gleich.
    def jahrespfad(nr, kurz, fall, ohne_personal):
        anteil = summe((nr,), "zuschuss", 2027)
        faktor = {j: pfad(kurz, fall, j) / zus[kurz][2027] for j in range(2027, ZIELJAHR + 1)}
        personal = summe((nr,), "personal", 2027) if ohne_personal else 0.0
        return {j: r(anteil * faktor[j] - personal * (1 + PREIS) ** (j - 2027), 4) for j in faktor}
    pfad_zuschussbedarf = {
        nr: dict(personal_2027=r(summe((nr,), "personal", 2027), 4),
                 ohne_personal={f: jahrespfad(nr, kurz, f, True) for f in ("real", "best")},
                 mit_personal={f: jahrespfad(nr, kurz, f, False) for f in ("real", "best")})
        for kurz, (_, ks) in LEISTUNGEN.items() for nr in ks}

    # Schlüssel abweichung_trend (Regel B0): Der Trend gilt für die Summe der sechs Leistungen. Je Produkt steht der Anteil am Trend;
    # der ganze Abstand steht bei 31211 und ist als höhere Kosten im Plan 2027 belegt.
    ende = {f: sum(p["ohne_personal"][f][ZIELJAHR] for p in pfad_zuschussbedarf.values()) for f in ("real", "best")}
    abstand = {f: ende[f] - trend_gesamt for f in ende}
    sprung = ohne["KdU"][2027] - ohne["KdU"][2025] * (1 + raten_je["KdU"]) ** 2
    belegt = {f: max(0.0, min(sprung, abstand[f])) for f in abstand}
    rechnung = (f"Trend nur für die Summe der sechs Leistungen: {g.de(trend_gesamt, 3)} = Ist 2025 {g.de(ist[2025], 3)} × (1 + {g.de(trend_rate * 100, 2)} %)^7; "
                f"Rate aus Ist 2020 (vorläufig) {g.de(ist[2020], 3)} und Ist 2025 − Stufen {g.de(sum(stufe.values()), 3)}, Mio. EUR ohne Personal. "
                "Je Produkt nur der Anteil; bewertet wird die Summe, der Abstand steht bei 31211")
    for kurz, (_, ks) in LEISTUNGEN.items():
        for nr in ks:
            pf = pfad_zuschussbedarf[nr]["ohne_personal"]["real"][ZIELJAHR]
            haupt = nr == "31211"
            pfad_zuschussbedarf[nr]["abweichung_trend"] = dict(
                trend_2032=r(pf - abstand["real"] if haupt else pf), trend_rechnung=rechnung, einmaleffekte=stufen.get(kurz, []),
                posten=[dict(art="entwicklung", real_mio=r(belegt["real"]), best_mio=r(belegt["best"]), beleg="HH2027_T1 S. 72–73",
                             text="Plan 2027 über dem Trend: höhere Angemessenheitswerte ab 01.01.2027 und steigende Heizkosten"),
                        dict(art="fortschreibung", real_mio=r(abstand["real"] - belegt["real"]), best_mio=r(abstand["best"] - belegt["best"]), beleg="",
                             text="Pfad entspricht sonst dem Trend")] if haupt else [])
    ist_trend = dict(
        methode="Jahresrate Ist 2020–2025 ohne Personal für die Summe der sechs Leistungen, Stufen abgezogen, ab vollem Ist 2025 (Regel B0)",
        ist_2020=r(ist[2020]), ist_2025=r(ist[2025]), stufen=r(sum(stufe.values())), rate_prozent=r(trend_rate * 100, 2), trend_2032=r(trend_gesamt),
        rate_lebensunterhalt_krankenhilfe_ab_2027=r(rate_rest * 100, 1),
        ohne_stufen_2032=r(ist[2025] * (ist[2025] / ist[2020]) ** (7 / 5)),
        spanne_rate_je_leistung=dict(
            rate_prozent={x: r(q * 100, 1) for x, q in raten_je.items()}, trend_2032={x: r(v) for x, v in trend_je.items()},
            uebrige_2032=r(kleine_2032), summe_2032=r(sum(trend_je.values()) + kleine_2032),
            reserve_2032=r(sum(ohne[x][2027] for x in LEISTUNGEN) * (1 + ZIEL) ** 5 - sum(trend_je.values()) - kleine_2032, 2)))

    alle = list(LEISTUNGEN)
    wachstum = {x: dict(name=LEISTUNGEN[x][0], produkte=list(LEISTUNGEN[x][1]),
                        zaehlt_im_querschnitt_personal=x in NUR_PERSONAL, **ergebnis([x])) for x in alle}
    ges = {j: sum(zus[x][j] for x in zus) for j in jahre}
    daten = dict(
        status="vorläufig", einheit="Mio. EUR, falls nicht anders benannt", basis="Plan 2027", start="Haushalt 2028",
        zielpfad_prozent=3.5, preis_prozent=3.5, einzelannahmen=ANNAHMEN, massnahmen_beziffert=0,
        grundrechnung=dict(kosten_2020=r(sum(reihe[x]["kosten"][2020] for x in alle), 4), kosten_2025=r(sum(reihe[x]["kosten"][2025] for x in alle), 4),
                           zuschuss_2020=r(ges[2020], 4), zuschuss_2025=r(ges[2025], 4)),
        ist_trend=ist_trend, pfad_zuschussbedarf=pfad_zuschussbedarf,
        wirkung_bezug="Wirkung bezifferter Maßnahmen (keine beziffert, deshalb 0); reserve_jahr und reserve_2032 dagegen: "
                      "Abstand zum Zielpfad 3,5 % im Jahr ab Plan 2027, ohne Personal",
        # Wirkung bezifferter Maßnahmen, Mio. EUR des Jahres. Die Reserve gegenüber dem
        # Zielpfad (reserve_jahr) ist keine Wirkung; Maßnahmen sind nicht beziffert, deshalb überall 0.
        produkte={x: {f"wirkung_{f}": {j: 0.0 for j in range(START, ZIELJAHR + 1)} for f in ("real", "best")}
                  for _, ks in LEISTUNGEN.values() for x in ks},
        erreichbares_wachstum=wachstum, summe=ergebnis(alle), summe_ohne_personalprodukte=ergebnis([x for x in alle if x not in NUR_PERSONAL]),
        zeitreihe={x: {f: {j: r(v) for j, v in reihe[x][f].items()} for f in reihe[x]} for x in alle},
        unterkunft=unterkunft, krankenhilfe=krankenhilfe, wohngeld=wohngeld, eingliederungshilfe=eingliederung,
        belege_kennzahlen={f"{a} {b}": {j: v[1] for j, v in sorted(kz[(a, b)].items())} for a, b in (
            ("31211", "Bedarfsgemeinschaft (BG)"), ("31141", "Fälle"), ("34611", "Zahlfälle"), ("31411", "Personen"))},
        ausschuss=AUSSCHUSS,
        amtliche_statistik=dict(bericht_6k101={j: dict(zip(("seite_ausgaben", "hilfen_zur_gesundheit_eur", "hlu_gesamt", "hlu_deutsch",
                                "seite_grundsicherung", "grundsicherung_gesamt", "grundsicherung_deutsch"), v)) for j, v in STALA_6K101.items()}))
    g.speichere(AUS, "D06-SOZ", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d06_soz.py")
    grafik_1(daten)
    grafik_2(krankenhilfe)
    grafik_3(wohngeld)
    grafik_4(unterkunft)
    print("D06-SOZ:", json.dumps(dict(summe=daten["summe"], je={x: (w["erreichbar_ab_2027"], w["reserve_2032"]) for x, w in wachstum.items()}),
                                 ensure_ascii=False))


# ------------------------------------------------------------------ Grafiken
def grafik_1(d):
    """Spanne erreichbares Wachstum je Leistung gegen den Zielpfad."""
    svg = g.Svg("Zusammen liegt Soziales etwa auf dem Zielpfad, Lebensunterhalt und Krankenhilfe darüber",
                "Erreichbares Wachstum des Zuschusses ohne Personal je Jahr ab Plan 2027 bis 2032, Best Case bis realistisch, je Leistung; "
                "senkrechte Linie = Zielpfad 3,5 %", b=760, h=174)
    zeilen = [(w["name"], w) for w in d["erreichbares_wachstum"].values() if not w["zaehlt_im_querschnitt_personal"]] + [("Zusammen", d["summe"])]
    links, rechts, oben, dy = 190, 640, 34, 24
    x = lambda v: links + v / 8 * (rechts - links)
    unten = oben + dy * len(zeilen)
    for t in range(0, 9):
        svg.linie(x(t), oben - 8, x(t), unten, g.RASTER)
        svg.text(x(t), unten + 16, f"{t} %", 11, g.GEDAEMPFT, "middle")
    svg.linie(x(3.5), oben - 8, x(3.5), unten, g.TEXT, 2)
    svg.text(x(3.5), oben - 14, "Zielpfad 3,5 %", 11.5, g.TEXT, "middle", 600)
    for i, (name, w) in enumerate(zeilen):
        yy = oben + i * dy + 8
        a, b = w["erreichbar_ab_2027"]["best"], w["erreichbar_ab_2027"]["real"]
        letzte = i == len(zeilen) - 1
        if letzte:
            svg.linie(20, yy - 12, rechts, yy - 12, g.GEDAEMPFT)
        svg.text(links - 12, yy + 4, name, 12.5, g.TEXT, "end", 600 if letzte else None)
        svg.linie(x(a), yy, x(b), yy, g.GUT_ZUSATZ, 6)
        svg.punkt(x(a), yy, g.GUT, 5, hohl=True)
        svg.punkt(x(b), yy, g.GUT if b <= 3.5 else g.SCHLECHT, 5.5)
        svg.text(rechts + 14, yy + 4, f"{g.de(a)} bis {g.de(b)} %" if a != b else f"{g.de(b)} %", 12, g.TEXT, w=600)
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
        g.linien(svg, reihen, jahre, vmin=0, vmax=hoch, oben=50, unten=145, links=l, rechts=r_, einheit=einheit, nk=0)


def grafik_2(kh):
    """Fälle × Kosten je Fall = Ausgaben: drei Felder mit denselben Jahren und Werten an jeder Säule."""
    svg = g.Svg("2024 stiegen die Kosten je Fall, 2025 die Zahl der Fälle",
                "Drei Felder, Ist 2020–2025: Fälle im Jahr (2023 und 2024 mit Anteil Ukraine nach Angabe der Verwaltung), Ausgaben in Mio. EUR, "
                "Ausgaben je Fall in EUR; helle Säulen 2022–2024: durch verspätete Abrechnung verzerrt", b=760, h=196)
    js, unten, hoch = list(range(2020, 2026)), 128, 78
    for nr, (titel, werte, nk) in enumerate((("Fälle", kh["faelle"], 0), ("Ausgaben, Mio. EUR", kh["leistung"], 2),
                                             ("Ausgaben je Fall, EUR", kh["je_fall_jahr"], 0))):
        links, breite = 10 + nr * 254, 38
        svg.text(links, 16, titel, 13, g.TEXT, w=600)
        for i, j in enumerate(js):
            h = werte[j] / max(werte[x] for x in js) * hoch
            hell = nr > 0 and j in (2022, 2023, 2024)
            x0, b = links + i * breite, breite - 8
            if nr == 0 and j in kh["faelle_ohne_ukraine_geschaetzt"]:  # 2020/2021 vor dem Krieg: alle Fälle ohne Ukraine
                ohne_ukr = kh["faelle_ohne_ukraine_geschaetzt"][j] / werte[j] * h
                svg.rect(x0, unten - h, b, h - ohne_ukr, g.SCHLECHT)
                svg.rect(x0, unten - ohne_ukr, b, ohne_ukr, g.IST)
            elif nr == 0:
                svg.rect(x0, unten - h, b, h, g.WEISS, g.SCHLECHT)
            else:
                svg.rect(x0, unten - h, b, h, g.SCHLECHT_HELL if hell else g.SCHLECHT)
            svg.text(links + i * breite + 15, unten - h - 5, g.de(werte[j], nk), 10.5, g.TEXT, "middle")
            svg.text(links + i * breite + 15, unten + 15, str(j), 11, g.GEDAEMPFT, "middle")
        svg.linie(links, unten, links + 6 * breite - 8, unten, g.GEDAEMPFT)
    for x0, text, fuell, rand in ((10, "Fälle ohne Ukraine", g.IST, None), (150, "Fälle Ukraine (geschätzt)", g.SCHLECHT, None),
                                  (322, "Fälle, Anteil Ukraine nicht bekannt", g.WEISS, g.SCHLECHT)):
        svg.rect(x0, 156, 11, 11, fuell, rand)
        svg.text(x0 + 17, 166, text, 11.5)
    svg.rect(10, 176, 11, 11, g.SCHLECHT_HELL)
    svg.text(27, 186, "Ausgaben vermutlich durch verspätete Rechnungen verzerrt: 2022 und 2023 zu niedrig, 2024 zu hoch", 11.5)
    svg.schreibe(AUS / "grafiken" / "D06-SOZ_2.svg")


def grafik_3(wg):
    svg = g.Svg("Bis 2025 folgte das Personal den Fällen; der Sprung 2026 soll Rückstände abbauen",
                "Links: Zahlfälle Wohngeld (2026 Plan), rechts: besetzte Stellen am 30.06., 2019–2026", b=760, h=192)
    js = list(range(2019, 2027))
    ist = {j: wg["zahlfaelle"][j] for j in js if j <= 2025}
    zwei_felder(svg, ("Zahlfälle im Jahr", "Fälle", [
        dict(name="", werte=ist, farbe=g.TEXT),
        dict(name="", werte={j: wg["zahlfaelle"][j] for j in (2025, 2026)}, farbe=g.IST, strich=g.STRICH_PLAN, hohl=True)], js),
        ("Besetzte Stellen am 30.06.", "Stellen", [dict(name="", werte={j: wg["stellen"][j]["besetzt"] for j in js}, farbe=g.SCHLECHT)], js))
    g.legende(svg, 20, 184, [("Zahlfälle Ist", g.TEXT, "linie"), ("Zahlfälle Plan 2026", g.IST, "linie_plan"),
                             ("besetzte Stellen", g.SCHLECHT, "linie")])
    svg.schreibe(AUS / "grafiken" / "D06-SOZ_3.svg")


def grafik_4(ku):
    svg = g.Svg("Weniger Haushalte, aber deutlich höhere Kosten je Haushalt",
                "Links: Bedarfsgemeinschaften, rechts: Kosten der Unterkunft je Bedarfsgemeinschaft und Monat, Ist 2020–2025", b=760, h=168)
    js = list(range(2020, 2026))
    zwei_felder(svg, ("Haushalte mit Unterkunftskosten", "Anzahl", [dict(name="", werte={j: ku["haushalte"][j] for j in js}, farbe=g.TEXT)], js),
                ("Kosten je Haushalt und Monat", "EUR", [dict(name="", werte={j: ku["je_haushalt_monat"][j] for j in js}, farbe=g.SCHLECHT)], js))
    svg.schreibe(AUS / "grafiken" / "D06-SOZ_4.svg")


if __name__ == "__main__":
    main()
