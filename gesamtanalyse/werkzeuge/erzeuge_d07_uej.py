"""Sonderkapitel Teil D „Übrige Jugendleistungen“ (TH 07 ohne Kita und Hilfen zur Erziehung): Daten und Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d07_uej.py

Liest
  - gesamtanalyse/D_einzelanalysen/grundlage/daten/produkte_zeitreihe.csv, konten_zeitreihe.csv (Kosten, Zuschuss,
    Personal und Konten je Produkt 2020–2030, Belege dort je Zeile). Vorher erzeuge_d_grundlage.py laufen lassen.
  - data/hh20xx/kennzahlen.csv (nur Spalte „Ergebnis“) und data/hh20xx/stellenplan.csv (besetzte Stellen am 30.06.)
  - TH07/daten/D07-HZE.json (Hilfen zur Erziehung, nur für den Überblick über den ganzen Jugendbereich)
  - unten als Konstanten mit Beleg: Unterhaltsvorschuss je Altersstufe, Zahlfälle je Altersstufe, Kinderprognose des Landes
Schreibt
  - gesamtanalyse/D_einzelanalysen/TH07/daten/D07-UEJ.json und grafiken/D07-UEJ_1.svg … _5.svg

Rechenregeln (Steuerungsseite 23.12.2026)
  - Zielpfad 3,5 % im Jahr ab Plan 2027. Jahrespfad je Produkt absolut und ohne Personal (Regel B0); Start der Abweichungen: 2028.
  - Unterhaltsvorschuss ab 2028 nicht nach Plan, sondern: Kinder je Altersstufe × gesetzlicher Betrag × Kreisanteil 30 %,
    Rückgriff nach der erreichten Quote. Grund: Der Plan 2027 enthält einen Rückgriff, den das Ist nicht deckt.
  - Trend (Regel B0, Teilhaushalt 07): eine Jahresrate aus Ist 2020 und Ist 2025 für die Summe der Gruppe, bereinigt um Einmaleffekte, mit der
    Inobhutnahme auch 2020 (damals bei 36341, im Kapitel Hilfen zur Erziehung herausgerechnet). Niveau ist der Plan 2027, danach
    fünf Jahre mit dieser Rate; bewertet wird nur die Gruppensumme. Raten einzelner Produkte stehen nur als Spanne für das Risikoband.
  - Alle Produkte ohne eigenen Beleg folgen diesem Trend.
  - Jugendsozialarbeit nach Finanzplanung bis 2030, danach Trend mit dem Abstand von 2030 (Schulsozialarbeit endet im Plan 2028; politisches Risiko, Teil C).
"""
import csv, json, math, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

ID = "D07-UEJ"
AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH07"
GRUND = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten"
GRUPPEN = {
    "UVG": ("Unterhaltsvorschuss", ("34111",)),
    "BSD": ("Beistandschaft und Sonderdienste", ("36351", "36352", "36353", "36354", "36363")),
    "WOH": ("Gemeinsame Wohnformen für Eltern und Kind", ("36321",)),
    "JSA": ("Jugendsozialarbeit", ("36311",)),
    "ION": ("Inobhutnahme", ("36342",)),
    "JUG": ("Jugendarbeit", ("36251", "36231")),
    "UMA": ("Unbegleitete minderjährige Flüchtlinge", ("36332",)),
    "ELG": ("Elterngeld", ("36371",)),
}
PRODUKTE = [p for _, ps in GRUPPEN.values() for p in ps]
ZIEL = PREIS = 0.035
START, ZIELJAHR = 2028, 2032
KREISANTEIL = 0.30                            # § 23 Abs. 2, § 24 Abs. 1 FamBeFöG LSA

# Zahlfälle (Monatszahlungen) je Altersstufe 0–5, 6–11, 12–17: HH2027_T1 S. 74
ZAHLFAELLE = {2023: (5049, 11348, 13452), 2024: (4885, 11399, 13439), 2025: (4490, 10978, 12912)}
# Mindestunterhalt je Altersstufe und Kindergeld für ein erstes Kind (EUR im Monat); Vorschuss = Differenz (§ 2 UhVorschG).
# 2025–2026: Mindestunterhaltsverordnung; 2027/2028: Achte Änderungsverordnung, BGBl. 2026 I Nr. 376. Kindergeld 259 EUR = geltendes Recht 23.12.2026.
MINDESTUNTERHALT = {2025: (482, 554, 649), 2026: (486, 558, 653), 2027: (497, 571, 669), 2028: (507, 582, 681)}
KINDERGELD = {2025: 255, 2026: 259, 2027: 259, 2028: 259}
KINDERGELD_ENTWURF = {**KINDERGELD, 2027: 267, 2028: 272}      # Entwurf Einkommensteuerreformgesetz 2027, noch nicht beschlossen
# Kinderprognose des Landes, Saalekreis, 31.12.: 0–6, 6–10, 10–16, 16–19 (StaLA 6A111 2022–2040, PDF S. 118–119)
PROGNOSE = {2025: (7944, 6888, 10370, 5213), 2026: (7699, 6735, 10488, 5249), 2027: (7468, 6492, 10643, 5193),
            2028: (7296, 6308, 10640, 5137), 2029: (7175, 6084, 10656, 5047), 2030: (7122, 5814, 10495, 5118),
            2031: (7052, 5595, 10328, 5136), 2032: (6967, 5466, 10008, 5268)}
REFORM_ANTEIL = 265 / 3270                    # Gesetzentwurf 18.11.2026: 265 Mio. EUR weniger bei 3,27 Mrd. EUR Ausgaben, ab 2029
# Aufwand für Inobhutnahmen in Einrichtungen (Mio. EUR), bis 2022 bei 36341 gebucht: HH2025_T1 S. 72 (2020–2023), HH2026_T1 S. 663, HH2027_T1 S. 655
INOBHUTNAHME_KOSTEN = {2020: 0.3334, 2021: 0.2294, 2022: 0.1500, 2023: 0.3658, 2024: 0.4760, 2025: 0.7266}
INOBHUTNAHME_TAGE = {2020: (117, 13.66, "HH2022_HP S. 66"), 2021: (63, 12.04, "HH2024 Kurzfassung S. 71"),
                     2022: (47, 11.11, "HH2024 Kurzfassung S. 71"), 2024: (48, 23, "HH2026_T1 S. 78"), 2025: (68, 41, "HH2026_T1 S. 78, Stand 30.09.2025")}


def r(x, n=3):
    return None if x is None else round(x, n)


def zahl(s):
    return float(s) if s not in ("", None) else 0.0


def lies(datei, schluessel):
    d = {}
    with (GRUND / datei).open(encoding="utf-8") as f:
        for z in csv.DictReader(f, delimiter=";"):
            d[(z["produkt"], z[schluessel])] = {int(k[-4:]): zahl(v) / 1e6 for k, v in z.items() if k[:4] in ("ist_", "plan")}
    return d


def kennzahlen():
    """{(produkt, kennzahl): {jahr: (wert, beleg)}} – je Jahr die Spalte „Ergebnis“ des jeweiligen Plans."""
    d = {}
    for hh in range(2020, 2028):
        with (REPO / "data" / f"hh{hh}" / "kennzahlen.csv").open(encoding="utf-8") as f:
            for z in csv.DictReader(f):
                if z["produkt_nr"] in PRODUKTE and z["wert"] and z["art"] == "Ergebnis":
                    d.setdefault((z["produkt_nr"], z["kennzahl"]), {})[int(z["jahr"])] = (
                        abs(float(z["wert"])), f'{z["dokument_id"]} S. {z["seite"]}')
    return d


def stellen():
    d = {p: {} for p in PRODUKTE}
    for hh in range(2020, 2028):
        with (REPO / "data" / f"hh{hh}" / "stellenplan.csv").open(encoding="utf-8") as f:
            for z in csv.DictReader(f):
                if z["produkt_nr"] in d and z["zeilentyp"] == "Summe":
                    j = int(z["stichtag_besetzt"][-4:])
                    a = d[z["produkt_nr"]].setdefault(j, dict(besetzt=0.0, soll_folgejahr=0.0, beleg=f'{z["dokument_id"]} S. {z["seite"]}'))
                    a["besetzt"] += float(z["besetzt"] or 0)
                    a["soll_folgejahr"] += float(z["soll_planjahr"] or 0)
    return {p: {j: dict(besetzt=r(v["besetzt"], 2), soll_folgejahr=r(v["soll_folgejahr"], 2), beleg=v["beleg"])
                for j, v in sorted(x.items())} for p, x in d.items()}


def ausgleichsgerade(reihe):
    """Logarithmische Ausgleichsgerade über 2020–2025: (Wert auf der Geraden 2025, Wachstumsrate)."""
    xs, ys = list(reihe), [math.log(v) for v in reihe.values()]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return math.exp(my + b * (2025 - mx)), math.exp(b) - 1


def rate(a, b, n):
    return (b / a) ** (1 / n) - 1


def altersstufen(j):
    """Bevölkerung 0–5, 6–11, 12–17: innerhalb der Gruppen 10–15 und 16–18 gleichmäßig verteilt."""
    a, b, c, d = PROGNOSE[j]
    return a, b + c * 2 / 6, c * 4 / 6 + d * 2 / 3


def main():
    p, k, kz, st = lies("produkte_zeitreihe.csv", "groesse"), lies("konten_zeitreihe.csv", "konto"), kennzahlen(), stellen()
    hze = json.loads((AUS / "daten" / "D07-HZE.json").read_text(encoding="utf-8"))
    jahre = range(2020, 2031)
    s = lambda ps, feld, j: sum(p.get((x, feld), {}).get(j, 0.0) for x in ps)
    netto = lambda ps, j: s(ps, "zuschuss", j) - s(ps, "personal", j)
    reihe = {x: {f: {j: s(ps, f, j) for j in jahre} for f in ("kosten", "zuschuss", "personal")} for x, (_, ps) in GRUPPEN.items()}

    # ---- Überblick über den ganzen Jugendbereich (Hilfen zur Erziehung und Kita nur gelesen)
    hz = lambda z, j: abs(hze["produktwerte"][f"{j}_{z}"]["mio"])      # 2020 vorläufiges Ist einschließlich 36751
    bereich = {}
    for name, ko, zu in (("Hilfen zur Erziehung", lambda j: hz(17, j), lambda j: hz(25, j)),
                         ("Kindertagesbetreuung", lambda j: s(("36111",), "kosten", j), lambda j: s(("36111",), "zuschuss", j)),
                         ("Übrige Jugendleistungen", lambda j: s(PRODUKTE, "kosten", j), lambda j: s(PRODUKTE, "zuschuss", j))):
        bereich[name] = dict(kosten={j: r(ko(j)) for j in jahre}, zuschuss={j: r(zu(j)) for j in jahre})
    kita = json.loads((AUS / "daten" / "D07-KITA.json").read_text(encoding="utf-8"))["pfad_zuschussbedarf"]["36111"]["mit_personal"]["real"]["2032"]
    ges = {f: {j: r(sum(b[f][j] for b in bereich.values())) for j in jahre} for f in ("kosten", "zuschuss")}
    ueberblick = dict(bereiche=bereich, gesamt=ges, wachstum={
        n: {f: r(rate(b[f][2020], b[f][2025], 5) * 100, 1) for f in ("kosten", "zuschuss")} for n, b in {**bereich, "gesamt": ges}.items()},
        anteil_am_anstieg={n: r((b["zuschuss"][2025] - b["zuschuss"][2020]) / (ges["zuschuss"][2025] - ges["zuschuss"][2020]) * 100, 0)
                           for n, b in bereich.items()},
        kita_zuschuss_2032=r(kita), nicht_enthalten="36711/36712 (Einrichtungen, 2025 zusammen unter 0,6 Mio. EUR)",
        hinweis="Inobhutnahme bis 2022 bei den Hilfen zur Erziehung (36341), ab 2023 bei den übrigen Leistungen")

    # ---- Woher der Anstieg 2020–2025 kommt
    diff = lambda ps, f: s(ps, f, 2025) - s(ps, f, 2020)
    ohne_ion = [x for x in PRODUKTE if x != "36342"]
    elg = k[("36371", "448103")][2020] - k[("36371", "448103")][2025]
    uma_einmal = k[("36332", "458300")][2020] - k[("36332", "458300")][2025]
    anstieg = diff(PRODUKTE, "zuschuss")
    teile = {
        "personal": diff(ohne_ion, "personal"),
        "umbuchung_inobhutnahme": diff(("36342",), "zuschuss"),
        "elterngeld_erstattung": elg,
        "uma_einmaliger_ertrag_2020": uma_einmal,
        "unterhaltsvorschuss_ohne_personal": diff(("34111",), "zuschuss") - diff(("34111",), "personal"),
    }
    teile["uebriges"] = anstieg - sum(teile.values())
    zerlegung = dict(anstieg=r(anstieg), teile={a: r(b) for a, b in teile.items()},
                     nur_umgebucht_oder_einmalig=r(teile["umbuchung_inobhutnahme"] + elg + uma_einmal),
                     personal_je_gruppe={x: r(diff(ps, "personal")) for x, (_, ps) in GRUPPEN.items()})

    # ---- Unterhaltsvorschuss
    u = lambda konto: k.get(("34111", konto), {})
    leist, land = u("533900"), u("545100")
    zf = {j: v[0] for j, v in kz[("34111", "Zahlfälle")].items()}
    zf[2023] = sum(ZAHLFAELLE[2023])
    zf[2022] = round(leist[2022] * 1e6 / 234.59)      # HH2024 S. 637 druckt für 2022 keine Zahlfälle, nur Leistung, Einzahlungen und Kosten je Zahlfall
    assert all(sum(ZAHLFAELLE[j]) == zf[j] for j in (2024, 2025))
    quote = {j: v[0] for j, v in kz[("34111", "Rückholquote")].items()}
    konten_rueck = (("421299", 1), ("459101", 1), ("458300", 1), ("458200", 1), ("547300", -1), ("547301", -1), ("547305", -1))
    brutto = {j: sum(v * u(c)[j] for c, v in konten_rueck) for j in jahre}      # nach Wertberichtigung, vor Abführung an das Land
    bleibt = {j: brutto[j] - land[j] for j in jahre}
    eingang = {j: land[j] / (1 - KREISANTEIL) for j in range(2020, 2026)}
    satz = lambda j, kg: tuple(m - kg[j] for m in MINDESTUNTERHALT[j])
    basis_satz, basis_alter = satz(2025, KINDERGELD), altersstufen(2025)

    def leistung(j, kg=KINDERGELD, kinder_fest=False):
        saetze = satz(min(j, 2028), kg)
        preis = (1 + PREIS) ** max(0, j - 2028)
        alter = basis_alter if kinder_fest else altersstufen(j)
        neu = sum(z * a / b * sz * preis for z, a, b, sz in zip(ZAHLFAELLE[2025], alter, basis_alter, saetze))
        return leist[2025] * neu / sum(z * sz for z, sz in zip(ZAHLFAELLE[2025], basis_satz))

    kreis_lt = lambda l, q: KREISANTEIL * l * (1 - q / 100)
    rest_uvg = netto(("34111",), 2025) - kreis_lt(leist[2025], quote[2025])     # Rückzahlungen, andere Jugendämter, Sachkosten

    def uvg(j, **kw):                                                            # Quote wie 2025: keine Dämpfung belegt
        return kreis_lt(leistung(j, **kw), quote[2025]) + rest_uvg
    pj = range(START, ZIELJAHR + 1)
    uvg_real = {j: uvg(j) for j in pj}
    st_uvg = st["34111"]
    je_stelle = p[("34111", "personal")][2025] / st_uvg[2025]["besetzt"]
    unterhalt = dict(
        leistungen={j: r(leist[j]) for j in jahre}, zahlfaelle={j: r(zf[j], 0) for j in sorted(zf)},
        kinder_je_monat={j: r(zf[j] / 12, 0) for j in range(2020, 2026)},
        kosten_je_kind_jahr={j: r(leist[j] * 1e6 / zf[j] * 12, 0) for j in range(2020, 2026)},
        zerlegung_2020_2025=dict(kinder=r((zf[2025] - zf[2020]) * leist[2020] / zf[2020], 2),
                                 betrag=r(leist[2025] - leist[2020] - (zf[2025] - zf[2020]) * leist[2020] / zf[2020], 2)),
        rueckholquote=quote, eingang_laut_quote={j: r(quote[j] / 100 * leist[j]) for j in range(2020, 2026)}, gebucht_konto_421299={j: r(u("421299")[j]) for j in jahre},
        pauschale_wertberichtigung_547305={j: r(u("547305")[j]) for j in jahre},
        nach_wertberichtigung={j: r(brutto[j]) for j in jahre}, abgefuehrt_an_land={j: r(land[j]) for j in jahre},
        eingang_abgeleitet={j: r(eingang[j]) for j in eingang}, bleibt_beim_kreis={j: r(bleibt[j]) for j in jahre},
        plan_2027_ueber_ist_2025=r(bleibt[2027] - bleibt[2025]),
        satz={j: list(satz(j, KINDERGELD)) for j in MINDESTUNTERHALT}, satz_kindergeld_entwurf={j: list(satz(j, KINDERGELD_ENTWURF)) for j in (2027, 2028)},
        satz_gewichtet_2025=r(sum(z * x for z, x in zip(ZAHLFAELLE[2025], basis_satz)) / zf[2025], 1),
        leistung_erwartet={j: r(leistung(j)) for j in range(2026, ZIELJAHR + 1)}, restposten=r(rest_uvg),
        ein_punkt_quote=dict(brutto=r(leist[2025] / 100), kreis=r(leist[2025] / 100 * KREISANTEIL)),
        kinder_je_stelle={j: r(zf[j] / 12 / st_uvg[j]["besetzt"], 0) for j in range(2020, 2026)},
        personal_je_stelle_2025=r(je_stelle, 4), eine_stelle_braucht_rueckgriff=r(je_stelle / KREISANTEIL, 2),
        eine_stelle_braucht_punkte=r(je_stelle / KREISANTEIL / leist[2025] * 100, 1),
        varianten_2032=dict(realistisch=r(uvg_real[2032]), kindergeld_laut_entwurf=r(uvg(2032, kg=KINDERGELD_ENTWURF)),
                            kinderzahl_wie_2025=r(uvg(2032, kinder_fest=True)),
                            einkommensgrenze_ab_2029=r(uvg_real[2032] - KREISANTEIL * leistung(2032) * (1 - quote[2025] / 100) * REFORM_ANTEIL)),
        reform_entlastung={j: r(KREISANTEIL * leistung(j) * (1 - quote[2025] / 100) * REFORM_ANTEIL) for j in range(2029, ZIELJAHR + 1)})

    # ---- Unbegleitete minderjährige Flüchtlinge
    m = lambda konto, j: k.get(("36332", konto), {}).get(j, 0.0)
    kost = {j: m("533100", j) + m("533200", j) + m("542900", j) for j in jahre}
    erst = {j: m("448100", j) for j in jahre}
    fluechtlinge = dict(kosten={j: r(kost[j]) for j in jahre}, erstattung={j: r(erst[j]) for j in jahre},
                        luecke={j: r(kost[j] - erst[j]) for j in range(2020, 2026)},
                        luecke_summe=r(sum(kost[j] - erst[j] for j in range(2020, 2026))),
                        luecke_prozent=r(sum(kost[j] - erst[j] for j in range(2020, 2026)) / sum(kost[j] for j in range(2020, 2026)) * 100, 1),
                        verwaltungspauschale={j: r(m("448107", j)) for j in jahre},
                        zuschuss_ohne_personal={j: r(netto(("36332",), j)) for j in jahre},
                        mittel_ohne_personal_2022_2025=r(sum(netto(("36332",), j) for j in range(2022, 2026)) / 4),
                        personal={j: r(s(("36332",), "personal", j)) for j in jahre})

    # ---- Fälle je Stelle (nur Rechenvergleich, Wirkung zählt im Querschnitt Personal)
    w = lambda pr, name, j: kz[(pr, name)][j][0]
    sonderdienste = dict(
        beistandschaften={2020: w("36351", "Anzahl Beistandschaften", 2020), 2021: w("36351", "Anzahl Beistandschaften", 2021),
                          2024: w("36351", "Beistandschaften", 2024), 2025: w("36351", "Beistandschaften", 2025)},
        vormundschaften={2020: w("36351", "Anzahl Amtsvormundschaften", 2020), **{j: w("36354", "Amtsvormundschaften", j) for j in range(2021, 2026)}},
        stellen_gruppe={j: r(sum(st[x].get(j, {}).get("besetzt", 0.0) for x in GRUPPEN["BSD"][1]), 1) for j in range(2020, 2027)},
        beistandschaften_je_stelle_2025=r(w("36351", "Beistandschaften", 2025) / st["36351"][2025]["besetzt"], 0),
        vormundschaften_je_stelle_2025=r(w("36354", "Amtsvormundschaften", 2025) / st["36354"][2025]["besetzt"], 0),
        obergrenze_je_vollzeitkraft=50, elterngeld_antraege={j: v[0] for j, v in kz[("36371", "Anträge")].items() if j >= 2020},
        elterngeld_stellen={j: v["besetzt"] for j, v in st["36371"].items()})
    wohn = dict(faelle={2020: 23, 2021: 25.33, 2022: 22.92, 2023: 25.25, 2024: 19, 2025: 16},
                je_fall_monat={2024: 4108, 2025: 4872, "Plan 2027": 6250, "Plan 2028": 7143},
                beleg="HH2022_E S. 606 bis HH2027_T1 S. 641")
    inob = dict(kosten_einrichtungen=INOBHUTNAHME_KOSTEN, tage={j: dict(faelle=v[0], tage=v[1], beleg=v[2]) for j, v in INOBHUTNAHME_TAGE.items()},
                nur_tarif_2032=r(netto(("36342",), 2025) * (1 + PREIS) ** (ZIELJAHR - 2025)),
                zehn_prozent_kuerzer=r(netto(("36342",), 2025) * 0.1, 2))

    # ---- Ist-Rate der Gruppe 2020–2025, fortgeschrieben ab Plan 2027, ohne Personal, bereinigt um Einmaleffekte (Regel B0)
    assert all(abs(kz[("36342", "Aufwendungen - Inobhutnahmen in Einrichtungen")][j][0] / 1e6 - INOBHUTNAHME_KOSTEN[j]) < 1e-4 for j in (2024, 2025))
    rueckst = {j: k[("36311", "458202")][j] for j in (2024, 2025)}             # Auflösung der Rückstellung für Schulsozialarbeit
    einmal = {
        "36311": [dict(jahr=j, mio=r(-v, 4), typ="einmalig", beleg="HH2027_T1 S. 639, HH2026_T1 S. 647, Konto 458202: Auflösung einer Rückstellung, läuft 2027 aus") for j, v in rueckst.items()],
        "36332": [dict(jahr=2020, mio=r(-uma_einmal, 4), typ="einmalig", beleg="HH2022_E S. 614, Konto 458300: Auflösung zweifelhafter Forderungen (vorläufiges Ist)")],
        "36342": [dict(jahr=2020, mio=-INOBHUTNAHME_KOSTEN[2020], typ="einmalig", beleg="HH2025_T1 S. 72: Aufwand für Inobhutnahmen in Einrichtungen 2020",
                       text="Umbuchung: bis 2022 bei 36341 gebucht, fehlt hier im Ist 2020; gegengleich bei 36341, im Teilhaushalt neutral")],
        "36371": [dict(jahr=2022, mio=r(elg, 4), typ="stufe", beleg="HH2023_HP S. 24, 643: Erstattung seit 2022 in der allgemeinen Zuweisung")]}

    effekt = lambda nr, jahr, typ: sum(e["mio"] for e in einmal.get(nr, []) if e["jahr"] in jahr and e["typ"] == typ)
    spaeter = range(2021, 2026)
    start = {nr: netto((nr,), 2025) - effekt(nr, (2025,), "einmalig") for nr in PRODUKTE}      # Ist 2025 ohne einmalige Beträge
    basis_2020 = netto(PRODUKTE, 2020) - sum(effekt(nr, (2020,), "einmalig") for nr in PRODUKTE)
    basis_2025 = sum(start.values()) - sum(effekt(nr, spaeter, "stufe") for nr in PRODUKTE)
    gruppenrate = rate(basis_2020, basis_2025, 5)
    trend = lambda nr, j: netto((nr,), 2027) * (1 + gruppenrate) ** (j - 2027)

    # ---- Jahrespfad je Produkt, ohne Personal, absolut (Regel B0): Gruppentrend, wo keine Abweichung belegt ist
    def pfad(nr, fall, j):
        if j == 2027:
            return netto((nr,), 2027)
        if nr == "34111":
            return uvg(j)
        if nr == "36311":
            return netto((nr,), j) if j <= 2030 else trend(nr, j) + netto((nr,), 2030) - trend(nr, 2030)      # Abstand des letzten Planjahrs (B0)
        return trend(nr, j)

    # ---- Raten einzelner Produkte: nur Spanne für das Risikoband
    ion_ist = netto(("36342",), 2025)
    einzelreihen = {"36342": {j: v * ion_ist / INOBHUTNAHME_KOSTEN[2025] for j, v in INOBHUTNAHME_KOSTEN.items()},
                    "36251": {j: netto(("36251",), j) for j in range(2020, 2026)}}

    def spanne(nr):
        w = einzelreihen[nr]
        gr = ausgleichsgerade(w)[1]
        eigen = rate(w[2020], w[2025], 5)
        werte = [netto((nr,), 2027) * (1 + x) ** 5 for x in (gruppenrate, PREIS, eigen, gr)]
        return dict(spanne_2032=dict(niedrig=r(min(werte)), eigene_rate=r(werte[2]), hoch=r(max(werte))),
                    spanne_raten_prozent=dict(eigene_rate=r(eigen * 100, 1), ausgleichsgerade=r(gr * 100, 1)),
                    spanne_text="Nur für das Risikoband, jeweils Plan 2027 mit fünf Jahren Wachstum. Eigene Rate: Ist 2020 und Ist 2025 des Produkts; hoch und niedrig: kleinster und größter Wert aus "
                                "Gruppentrend, 3,5 % im Jahr, eigener Rate und Ausgleichsgerade 2020–2025")

    rueckgriff_fehlt = (uvg(2027) - netto(("34111",), 2027)) * uvg(ZIELJAHR) / uvg(2027)       # Niveaulücke des Plans 2027, im Wert von 2032

    def abweichung(nr):
        t32, real, best = trend(nr, ZIELJAHR), pfad(nr, "real", ZIELJAHR), pfad(nr, "best", ZIELJAHR)
        posten = {
            "34111": [dict(art="entwicklung", real_mio=rueckgriff_fehlt, best_mio=rueckgriff_fehlt, beleg="HH2027_T1 S. 74–75, 625–627; HH2026_T1 S. 70–71",
                           text="Der Plan 2027 liegt unter dem erwartbaren Wert, weil er mehr Rückgriff bucht, als das Ist deckt; der Betrag fehlt auch nach 2027 in jedem Jahr"),
                      dict(art="entwicklung", real_mio=real - t32 - rueckgriff_fehlt, best_mio=best - t32 - rueckgriff_fehlt,
                           text="Schwächeres Wachstum nach 2027: weniger Kinder je Altersstufe, gesetzlich festgelegte Beträge",
                           beleg="StaLA 6A111 PDF S. 118–119; Mindestunterhaltsverordnung, Achte Änderungsverordnung (BGBl. 2026 I Nr. 376)")],
            "36311": [dict(art="entwicklung", real_mio=real - t32, best_mio=best - t32, beleg="HH2027_T1 S. 78–79, 639",
                           text="Eigenanteil für die Schulsozialarbeit entfällt mit dem Ende der Förderung im Juli 2028; eine Weiterführung ist Risiko in Teil C")]}.get(nr, [])
        assert abs(sum(x["real_mio"] for x in posten) - (real - t32)) < 1e-6 and abs(sum(x["best_mio"] for x in posten) - (best - t32)) < 1e-6, nr
        rechnung = f"Plan 2027 × (1 {gruppenrate * 100:+.2f} %)^5; Rate der Gruppe, siehe trend_gruppe. Kontrollwert, nur als Gruppensumme bewerten".replace(".", ",", 1)
        return dict(trend_2032=r(t32, 4), **(spanne(nr) if nr in einzelreihen else {}), trend_rechnung=rechnung, einmaleffekte=einmal.get(nr, []),
                    posten=[{**x, "real_mio": r(x["real_mio"], 4), "best_mio": r(x["best_mio"], 4)} for x in posten])
    ion_spanne = spanne("36342")["spanne_2032"]
    summe_2032 = sum(pfad(x, "real", ZIELJAHR) for x in PRODUKTE)
    trend_gruppe = dict(
        rate_prozent=r(gruppenrate * 100, 2), trend_2032=r(sum(trend(x, ZIELJAHR) for x in PRODUKTE), 4), niveau_plan_2027=r(netto(PRODUKTE, 2027), 4), ist_2025_ohne_einmaliges=r(sum(start.values()), 4),
        basis_2020=r(basis_2020, 4), basis_2025=r(basis_2025, 4), ist_2020=r(netto(PRODUKTE, 2020), 4), ist_2025=r(netto(PRODUKTE, 2025), 4),
        inobhutnahme_2020_bei_36341=INOBHUTNAHME_KOSTEN[2020],
        abgrenzung="Inobhutnahme 2020 zugerechnet, weil sie bis 2022 bei 36341 stand; das Kapitel Hilfen zur Erziehung rechnet sie dort heraus. In einmaleffekte bei 36342 geführt, im Teilhaushalt neutral",
        unbereinigt=dict(rate_prozent=r(rate(netto(PRODUKTE, 2020) + INOBHUTNAHME_KOSTEN[2020], netto(PRODUKTE, 2025), 5) * 100, 2),
                         trend_2032=r(netto(PRODUKTE, 2027) * (netto(PRODUKTE, 2025) / (netto(PRODUKTE, 2020) + INOBHUTNAHME_KOSTEN[2020])))),
        risiko_inobhutnahme={j: r(sum(pfad(x, "real", j) for x in PRODUKTE) - trend("36342", j)
                                  + netto(("36342",), 2027) * (1 + rate(INOBHUTNAHME_KOSTEN[2020], INOBHUTNAHME_KOSTEN[2025], 5)) ** (j - 2027))
                             for j in range(START, ZIELJAHR + 1)},
        pfad_2032=r(summe_2032), pfad_2032_mit_inobhutnahme=dict(
            eigene_rate=r(summe_2032 + ion_spanne["eigene_rate"] - trend("36342", ZIELJAHR)), hoch=r(summe_2032 + ion_spanne["hoch"] - trend("36342", ZIELJAHR))))
    alle_j = range(2027, ZIELJAHR + 1)
    pers = lambda nr, j: s((nr,), "personal", 2027) * (1 + PREIS) ** (j - 2027)
    pfad_zuschussbedarf = {nr: dict(
        personal_2027=r(s((nr,), "personal", 2027), 4),
        ohne_personal={f: {j: r(pfad(nr, f, j), 4) for j in alle_j} for f in ("real", "best")},
        mit_personal={f: {j: r(pfad(nr, f, j) + pers(nr, j), 4) for j in alle_j} for f in ("real", "best")},
        abweichung_trend=abweichung(nr)) for nr in PRODUKTE}

    def ergebnis(ps):
        a = lambda j: netto(ps, j)
        e = {f: {j: sum(pfad(x, f, j) for x in ps) for j in alle_j} for f in ("real", "best")}
        z = {j: a(2027) * (1 + ZIEL) ** (j - 2027) for j in alle_j}
        wr = lambda x, y, n: r(rate(x, y, n) * 100, 1) if x > 0.05 and y > 0.05 else None
        return dict(ist_2020=r(a(2020)), ist_2025=r(a(2025)), plan_2027=r(a(2027)), plan={j: r(a(j)) for j in range(2026, 2031)},
                    pfad={f: {j: r(v) for j, v in e[f].items()} for f in e}, zielpfad={j: r(v) for j, v in z.items()},
                    wachstum_ab_plan_2027={f: wr(a(2027), e[f][ZIELJAHR], 5) for f in e},
                    wachstum_ab_ist_2025={f: wr(a(2025), e[f][ZIELJAHR], 7) for f in e},
                    abstand={f: {j: r(z[j] - e[f][j], 2) for j in range(START, ZIELJAHR + 1)} for f in e})

    gesamt = {f: {j: s(PRODUKTE, f, j) for j in jahre} for f in ("kosten", "zuschuss", "personal")}
    daten = dict(
        titel="Übrige Jugendleistungen", status="vorläufig", einheit="Mio. EUR, falls nicht anders benannt", basis="Plan 2027", start="Haushalt 2028",
        zielpfad_prozent=3.5, preis_prozent=3.5, produktliste=PRODUKTE,
        grundrechnung=dict(kosten_2020=r(gesamt["kosten"][2020], 4), kosten_2025=r(gesamt["kosten"][2025], 4),
                           zuschuss_2020=r(gesamt["zuschuss"][2020], 4), zuschuss_2025=r(gesamt["zuschuss"][2025], 4), art_2020="vorläufiges Ist"),
        pfad_zuschussbedarf=pfad_zuschussbedarf, trend_gruppe=trend_gruppe,
        wirkung_bezug="Keine Maßnahme beziffert, alle offen; realistisch und Best Case sind deshalb gleich. "
                      "Der Abstand zum Zielpfad ist keine Wirkung.",
        produkte={nr: {"wirkung_real": {j: 0.0 for j in pj},
                       "wirkung_best": {j: 0.0 for j in pj}} for nr in PRODUKTE},
        ueberblick_jugend=ueberblick, zerlegung=zerlegung, ergebnis={x: dict(name=GRUPPEN[x][0], **ergebnis(GRUPPEN[x][1])) for x in GRUPPEN},
        summe=ergebnis(PRODUKTE), zeitreihe={x: {f: {j: r(v) for j, v in reihe[x][f].items()} for f in reihe[x]} for x in reihe},
        zeitreihe_gesamt={f: {j: r(v) for j, v in gesamt[f].items()} for f in gesamt},
        unterhaltsvorschuss=unterhalt, fluechtlinge=fluechtlinge, sonderdienste=sonderdienste, wohnformen=wohn, inobhutnahme=inob, stellen=st)
    g.speichere(AUS, ID, daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d07_uej.py")
    grafik_1(ueberblick)
    grafik_2(zerlegung)
    grafik_3(unterhalt)
    grafik_4(unterhalt)
    grafik_5(daten)
    print(ID, json.dumps(dict(summe=daten["summe"], zerlegung=zerlegung), ensure_ascii=False))


# ------------------------------------------------------------------ Grafiken
def grafik_1(d):
    svg = g.Svg("Die Hilfen zur Erziehung treiben den Zuschuss für die Jugend",
                "Zuschuss des Kreises je Bereich, Ist 2020–2025 (2020 vorläufig) und Plan 2026–2027, Mio. EUR", b=760, h=200)
    js = list(range(2020, 2028))
    farben = {"Hilfen zur Erziehung": g.SCHLECHT, "Kindertagesbetreuung": g.IST, "Übrige Jugendleistungen": g.GUT}
    reihen = []
    for n, b in d["bereiche"].items():
        reihen.append(dict(name="", werte={j: b["zuschuss"][j] for j in js if j <= 2025}, farbe=farben[n]))
        reihen.append(dict(name=n, werte={j: b["zuschuss"][j] for j in js if j >= 2025}, farbe=farben[n], strich=g.STRICH_PLAN, hohl=True,
                           beschriftung="letzter"))
    g.linien(svg, reihen, js, vmin=0, vmax=50, schritt=10, oben=34, unten=150, links=50, rechts=520)
    g.legende(svg, 50, 190, [("Ist", g.TEXT, "linie"), ("Plan", g.TEXT, "linie_plan")])
    svg.schreibe(AUS / "grafiken" / f"{ID}_1.svg")


def grafik_2(z):
    svg = g.Svg("Die Hälfte des Anstiegs ist Personal, zwei Fünftel sind umgebucht oder einmalig",
                "Anstieg des Zuschusses 2020–2025 nach Ursachen, Mio. EUR", b=760, h=196)
    t = z["teile"]
    zeilen = [("Personal", t["personal"], g.SCHLECHT), ("Inobhutnahme: vorher anderswo gebucht", t["umbuchung_inobhutnahme"], g.IST),
              ("Flüchtlinge: einmaliger Ertrag 2020", t["uma_einmaliger_ertrag_2020"], g.IST),
              ("Elterngeld: Erstattung nicht mehr hier gebucht", t["elterngeld_erstattung"], g.IST),
              ("Unterhaltsvorschuss ohne Personal", t["unterhaltsvorschuss_ohne_personal"], g.SCHLECHT),
              ("Übriges", t["uebriges"], g.SCHLECHT if t["uebriges"] > 0 else g.GUT)]
    null, je = 350, 145
    for i, (n, v, f) in enumerate(zeilen):
        y = 12 + i * 26
        svg.text(300, y + 13, n, 12.5, g.TEXT, "end")
        svg.rect(null + min(v, 0) * je, y, max(abs(v) * je, 1), 18, f)
        svg.text(null + max(v, 0) * je + 8, y + 13, g.de(v, 1, vz=True), 12.5, g.TEXT, w=600)
    svg.linie(null, 6, null, 12 + 26 * len(zeilen), g.GEDAEMPFT)
    g.legende(svg, 60, 188, [("Mehrbelastung", g.SCHLECHT, "flaeche"), ("umgebucht oder einmalig", g.IST, "flaeche"), ("Entlastung", g.GUT, "flaeche")])
    svg.schreibe(AUS / "grafiken" / f"{ID}_2.svg")


def feld(svg, titel, einheit, reihen, jahre, links, rechts, vmax, schritt, nk=0):
    svg.text(links - 40, 18, titel, 13, g.TEXT, w=600)
    return g.linien(svg, reihen, jahre, vmin=0, vmax=vmax, schritt=schritt, oben=50, unten=150, links=links, rechts=rechts, einheit=einheit, nk=nk)


def grafik_3(u):
    svg = g.Svg("Weniger Kinder, aber deutlich höhere Beträge je Kind",
                "Links: Kinder mit Unterhaltsvorschuss im Monatsdurchschnitt, rechts: Ausgaben je Kind und Jahr, Ist 2020–2025", b=760, h=178)
    js = list(range(2020, 2026))
    for titel, einheit, w, farbe, l, re, vm, sc in (("Kinder je Monat", "Anzahl", u["kinder_je_monat"], g.TEXT, 60, 320, 3000, 1000),
                                                    ("Ausgaben je Kind und Jahr", "EUR", u["kosten_je_kind_jahr"], g.SCHLECHT, 440, 700, 5000, 1000)):
        x, y = feld(svg, titel, einheit, [dict(name="", werte={j: w[j] for j in js}, farbe=farbe)], js, l, re, vm, sc)
        for j in (2020, 2025):
            svg.text(x(j) + (6 if j == 2020 else 0), y(w[j]) + 18, g.de(w[j], 0), 11.5, farbe, "start" if j == 2020 else "middle", 600)
    svg.schreibe(AUS / "grafiken" / f"{ID}_3.svg")


def grafik_4(u):
    svg = g.Svg("Der Rückgriff ist nicht eingebrochen, nur seine Buchung",
                "Links: gebuchte Erträge aus dem Rückgriff und tatsächlicher Eingang (aus der Abführung an das Land abgeleitet), Mio. EUR; "
                "rechts: Rückholquote laut Haushaltsplan, Prozent, Plan 2026–2027", b=760, h=208)
    js = list(range(2020, 2026))
    x, y = feld(svg, "Rückgriff im Jahr", "Mio. EUR", [
        dict(name="", werte={j: u["gebucht_konto_421299"][j] for j in js}, farbe=g.IST),
        dict(name="", werte={j: u["eingang_abgeleitet"][j] for j in js}, farbe=g.GUT)], js, 60, 320, 4, 1)
    q = {j: u["rueckholquote"][j] for j in range(2018, 2026)}
    jq = list(range(2018, 2028))
    x, y = feld(svg, "Rückholquote", "%", [dict(name="", werte=q, farbe=g.GUT),
                                          dict(name="", werte={2025: q[2025], 2026: 12.5, 2027: 12.5}, farbe=g.GUT, strich=g.STRICH_PLAN, hohl=True)],
                jq, 440, 720, 20, 5)
    g.legende(svg, 20, 200, [("gebuchter Ertrag", g.IST, "linie"), ("tatsächlicher Eingang / Quote", g.GUT, "linie"), ("Plan", g.GUT, "linie_plan")])
    svg.schreibe(AUS / "grafiken" / f"{ID}_4.svg")


def grafik_5(d):
    svg = g.Svg("Der Zuschuss ohne Personal liegt über dem Zielpfad, bei weiter steigender Inobhutnahme deutlich",
                "Zuschuss ohne Personal, Ist 2020–2025, Plan 2026–2030, erwarteter Pfad (realistisch und Best Case gleich), Risiko bei weiter steigender Inobhutnahme, Zielpfad 3,5 % ab Plan 2027, Mio. EUR", b=760, h=200)
    e, js = d["summe"], list(range(2020, 2033))
    z = d["zeitreihe_gesamt"]
    ohne = {j: z["zuschuss"][j] - z["personal"][j] for j in range(2020, 2031)}
    ab = range(2027, 2033)
    g.linien(svg, [
        dict(name="", werte={j: ohne[j] for j in range(2020, 2026)}, farbe=g.TEXT),
        dict(name="Plan", werte={j: ohne[j] for j in range(2025, 2031)}, farbe=g.TEXT, strich=g.STRICH_PLAN, hohl=True),
        dict(name="Risiko", werte={2027: e["pfad"]["real"][2027], **d["trend_gruppe"]["risiko_inobhutnahme"]}, farbe=g.SCHLECHT, beschriftung="letzter"),
        dict(name="erwartet", werte={j: e["pfad"]["real"][j] for j in ab}, farbe=g.IST, beschriftung="letzter"),
        dict(name="Zielpfad", werte={j: e["zielpfad"][j] for j in ab}, farbe=g.GUT, beschriftung="letzter")],
        js, vmin=0, vmax=8, schritt=2, oben=34, unten=150, links=50, rechts=620)
    g.legende(svg, 50, 190, [("Ist", g.TEXT, "linie"), ("Plan", g.TEXT, "linie_plan"), ("Zielpfad", g.GUT, "linie"),
                             ("erwartet", g.IST, "linie"), ("Risiko: Inobhutnahme steigt wie bisher", g.SCHLECHT, "linie")])
    svg.schreibe(AUS / "grafiken" / f"{ID}_5.svg")


if __name__ == "__main__":
    main()
