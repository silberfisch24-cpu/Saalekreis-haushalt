"""Sonderkapitel Teil D „Verwaltung und Digitalisierung“ (TH 01, 02, 09 ohne Immobilien und Hochbau): Daten und Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d01_verw.py

Liest
  - grundlage/daten/konten_zeitreihe.csv und produkte_zeitreihe.csv: Ist 2020–2025, Ansatz 2026, Plan 2027, Finanzplanung 2028–2030.
  - TH01/eingabe/it_vertraege.csv und onlinedienste.csv: Angaben der Verwaltung im Ausschuss am 08.04.2026.
  - db/haushalt_2023 … haushalt.sqlite: Ansätze des Produkts 11161 aus dem jeweiligen Haushalt.
Schreibt
  - TH01/daten/D01-VERW.json, TH01/grafiken/D01-VERW_1.svg (Zuschuss ohne Personal), _2.svg (IT: Ansatz und Ist)

Rechenregeln
  - IT-Kosten ohne Personal = Zuschuss 11161 ohne Personal plus Miete und Wartung der Fachverfahren (FACHVERFAHREN) in allen anderen Produkten.
    Grund: Die Fachverfahren werden vollständig bei 11161 geplant, aber bei den Fachämtern gebucht. Nur die Summe ist zwischen Ansatz und Ist
    vergleichbar.
  - Vergleichbares Ist des Bereichs = Zuschuss ohne Personal plus die Fachverfahren der Produkte außerhalb des Bereichs.
  - Jahrespfad ab Plan 2027: laufende Kosten +3,5 % im Jahr (DOKUPRAXIS B5). EINMALIG: Mehrbetrag 2027 gegenüber der Finanzplanung 2028 fällt
    ab 2028 weg. Abschreibung und Sonderposten: Finanzplanung bis 2030, danach mittlerer Zuwachs 2027–2030. Erträge und Verrechnung bleiben gleich.
  - Best Case = realistisch: Für keine Dämpfung ist eine Höhe belegt (B4). Die 25 % auf die freiwilligen Produkte 11114 und 11183 zählen im
    Sparbündel der Szenarien und stehen nur nachrichtlich hier.
  - Plan über Ist (Minderausgabe der IT) ist ein Befund, keine Maßnahme (B4); gezeigt als Gegenprobe.
  - Abstand zum Ist-Trend (abweichung_trend, DOKUPRAXIS B0): Ist ohne Personal, Fachverfahren aller Ämter bei 11161 gezählt, linear aus Ist 2020 und
    Ist 2025, fortgeschrieben ab Ist 2025. Einmaleffekte im Ist sind nicht belegt.
    Posten „entwicklung“: Plan 2027 minus Trend 2027, ohne die Ausgaben, die der Pfad ab 2028 weglässt (EINMALIG); Beleg ist der Plan 2027.
    Posten „fortschreibung“: der Rest bis 2032 (Preise 3,5 % im Jahr, Abschreibung). Bei den 16 Produkten neben 11161 zählt nur die Summe, weil
    sie neu zugeschnitten sind und einzelne deshalb unter ihrem Trend liegen.
  - Personal steht nur im Querschnitt Personal, der Pfad enthält es nicht.
"""
import csv, math, sqlite3, sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH01"
ZEIT = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten"
PREIS, START, ZIEL, MIO = 0.035, 2028, 2032, 1e6
ZIELPFAD = 0.035                                                # höchstens 3,5 % im Jahr ab Plan 2027 (DOKUPRAXIS B0)
JAHRE, IST = range(2020, 2031), range(2020, 2026)
PRODUKTE = ("11111", "11112", "11114", "11115", "11121", "11122", "11131", "11132", "11141", "11142", "11151", "11161", "11162", "11163",
            "11164", "11182", "11183")
IT, MEDIEN, FREIWILLIG, WAHLEN = "11161", "24322", ("11114", "11183"), "12111"
FACHVERFAHREN = ("523107", "523108", "525507", "525508")
PORTO, PAPIER = ("543103", "543116"), ("543101", "543114")
VERSORGUNG = "502100"
EINMALIG = (("11162", "529100"), ("11141", "526101"), ("11141", "527123"), ("11142", "543105"), ("11183", "527100"), ("11161", "529100"))
PLANSEITE = {"11111": 286, "11112": 289, "11114": 292, "11115": 307, "11121": 310, "11122": 296, "11131": 713, "11132": 313, "11141": 316,
             "11142": 319, "11151": 322, "11161": 325, "11162": 328, "11163": 330, "11164": 332, "11182": 721, "11183": 299}   # HH2027_T1, Zeile 25
STELLEN = {2025: 1002.497, 2026: 1021.599, 2027: 1021.599}      # Dauerstellen der Kreisverwaltung, HH2027_T1 S. 314
DB = {2023: "haushalt_2023", 2024: "haushalt_2024", 2025: "haushalt_2025", 2026: "haushalt_2026", 2027: "haushalt"}
IT_FARBE = "#0c6466"


def lies(pfad):
    with pfad.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def r(x, n=4):
    return round(x, n) + 0.0


def rund(d, n=4):
    return {j: r(v, n) for j, v in d.items()}


def rate(a, b, n):
    return r(((b / a) ** (1 / n) - 1) * 100, 1)


def jahre_aus(zeile):
    return {int(k[-4:]): float(v) / MIO for k, v in zeile.items() if k[:4] in ("ist_", "plan") and v}


def lade():
    """Konten als (produkt, zeile, konto) → {jahr: Mio. EUR} und Produktgrößen als (produkt, groesse) → {jahr: Mio. EUR}."""
    konten, groessen, namen = {}, {}, {}
    for k in lies(ZEIT / "konten_zeitreihe.csv"):
        d = konten.setdefault((k["produkt"], int(k["zeile"]), k["konto"]), defaultdict(float))
        for j, v in jahre_aus(k).items():
            d[j] += v
    for p in lies(ZEIT / "produkte_zeitreihe.csv"):
        groessen[p["produkt"], p["groesse"]] = defaultdict(float, jahre_aus(p))
        namen[p["produkt"]] = p["bezeichnung"]
    return konten, groessen, namen


def ansaetze_it():
    """Ansatz 11161 ohne Personal in Mio. EUR aus dem Haushalt des jeweiligen Jahres."""
    aus = {}
    for j, name in DB.items():
        with sqlite3.connect(f"file:{REPO / 'db' / name}.sqlite?mode=ro", uri=True) as c:
            z = dict(c.execute("SELECT zeile_nr, betrag_eur FROM wert WHERE produkt_nr=? AND jahr=? AND art='Ansatz' AND plan='Ergebnisplan' "
                               "AND ebene='produkt' AND sachkonto IS NULL AND zeile_nr IN (10, 11, 25) AND planstand IN ('Beschluss','Vorlage')",
                               (IT, j)))
        aus[j] = (-z[25] - z[10] - z[11]) / MIO
    return aus


def main():
    konten, gr, namen = lade()
    summe_konten = lambda wahl: {j: sum(d[j] for (p, z, k), d in konten.items() if wahl(p, z, k)) for j in JAHRE}
    bereich = lambda groesse: {j: sum(gr[p, groesse][j] for p in PRODUKTE) for j in JAHRE}
    kosten, zuschuss, personal = bereich("kosten"), bereich("zuschuss"), bereich("personal")
    op_p = {p: {j: gr[p, "zuschuss"][j] - gr[p, "personal"][j] for j in JAHRE} for p in PRODUKTE}
    op = {j: sum(op_p[p][j] for p in PRODUKTE) for j in JAHRE}
    for p in PRODUKTE:                                          # Kontensumme = gedruckter Zuschuss
        for j in JAHRE:
            s = sum((-1 if z < 10 or z == 23 else 1) * d[j] for (q, z, _), d in konten.items() if q == p)
            assert abs(s - gr[p, "zuschuss"][j]) < 0.001, (p, j, s, gr[p, "zuschuss"][j])

    # ------------------------------------------------ IT: zentral geplant, dezentral gebucht
    fach = lambda p, z, k: k in FACHVERFAHREN and p != IT
    fach_alle = summe_konten(fach)
    fach_innen = summe_konten(lambda p, z, k: fach(p, z, k) and p in PRODUKTE)
    it = {j: op_p[IT][j] + fach_alle[j] for j in JAHRE}
    grund = op_p[IT]
    vergleichbar = {j: op[j] + fach_alle[j] - fach_innen[j] for j in JAHRE}
    ohne_it = {j: vergleichbar[j] - it[j] for j in JAHRE}
    ansatz = ansaetze_it()
    assert abs(ansatz[2027] - op_p[IT][2027]) < 0.001
    anteil = {j: it[j] / ansatz[j] for j in (2023, 2024, 2025)}
    anteil_mittel = sum(it[j] for j in anteil) / sum(ansatz[j] for j in anteil)
    unter_ansatz = {j: ansatz[j] - it[j] for j in anteil}
    amt = {p: {j: sum(d[j] for (q, z, k), d in konten.items() if q == p and fach(q, z, k)) for j in IST} for p in {q for q, z, k in konten if fach(q, z, k)}}
    groesste = dict(sorted(amt.items(), key=lambda t: -t[1][2025])[:6])

    # ------------------------------------------------ Versorgungsaufwand Beamte: Sprung 11141
    vers = {"11141": summe_konten(lambda p, z, k: k == VERSORGUNG and p == "11141"), "uebrige_produkte": summe_konten(lambda p, z, k: k == VERSORGUNG and p != "11141")}
    vers["summe"] = {j: vers["11141"][j] + vers["uebrige_produkte"][j] for j in JAHRE}

    # ------------------------------------------------ Sprung Ist 2025 → Plan 2027: Verlagerungen und echte Mehrkosten
    vers_bereich = summe_konten(lambda p, z, k: k == VERSORGUNG and p in PRODUKTE)
    medien = summe_konten(lambda p, z, k: p == MEDIEN and z in (10, 11))
    sprung = {"verlagerung_versorgung_beamte": vers_bereich[2027] - vers_bereich[2026], "verlagerung_personal_schul_it": medien[2026] - medien[2027],
              "verlagerung_fachverfahren": fach_alle[2025] - fach_innen[2025] - fach_alle[2027] + fach_innen[2027], "it_ohne_personal": it[2027] - it[2025],
              "uebrige_sachkosten_netto": ohne_it[2027] - ohne_it[2025]}
    gesamt = zuschuss[2027] - zuschuss[2025]
    sprung["uebriges_personal"] = gesamt - sum(sprung.values())
    sprung["summe"] = gesamt

    # ------------------------------------------------ Jahrespfad ohne Personal
    n_ = range(START, ZIEL + 1)

    def pfad(teuer=PREIS, teuer_it=None, it_anteil=1.0):
        aus, teile = {}, defaultdict(lambda: defaultdict(float))
        for p in PRODUKTE:
            afa = gr.get((p, "afa"), defaultdict(float))
            ertrag = gr.get((p, "ertraege"), defaultdict(float))[2027]
            verrechnung = gr[p, "zuschuss"][2027] - gr[p, "kosten"][2027] + ertrag
            sopo = defaultdict(float)
            for (q, z, k), d in konten.items():
                if q == p and k.startswith("453"):
                    for j in JAHRE:
                        sopo[j] += d[j]
            fest = sopo[2027] - ertrag + verrechnung            # Erträge ohne Sonderposten und interne Verrechnung
            einmal = sum(konten[q, z, k][2027] - konten[q, z, k][2028] for (q, z, k) in konten if (q, k) in EINMALIG and q == p)
            laufend = op_p[p][2027] - (afa[2027] - sopo[2027]) - fest - einmal
            satz = teuer_it if p == IT and teuer_it is not None else teuer
            netto = lambda j: afa[min(j, 2030)] - sopo[min(j, 2030)] + max(0, j - 2030) * (afa[2030] - sopo[2030] - afa[2027] + sopo[2027]) / 3
            aus[p] = {2027: op_p[p][2027]}
            for j in n_:
                lauf = laufend * (1 + satz) ** (j - 2027) * (it_anteil if p == IT else 1.0)
                aus[p][j] = lauf + fest + netto(j)
                teile["it_laufend" if p == IT else "uebrige_laufend"][j] += lauf
                teile["abschreibung_minus_sonderposten"][j] += netto(j)
                teile["ertraege_und_verrechnung"][j] += fest
            teile["einmalig_2027"][2027] += einmal
        return aus, {n: rund(d) for n, d in teile.items()}

    je_produkt, teile = pfad()
    summe = lambda a: {j: sum(a[p][j] for p in PRODUKTE) for j in range(2027, ZIEL + 1)}
    real = summe(je_produkt)
    gegen = {"it_im_ueblichen_ist_anteil": summe(pfad(it_anteil=anteil_mittel)[0]), "preise_steigen_5_prozent": summe(pfad(teuer=0.05)[0]),
             "it_steigt_8_prozent": summe(pfad(teuer_it=0.08)[0]), "preise_5_und_it_8_prozent": summe(pfad(teuer=0.05, teuer_it=0.08)[0])}
    pfade = {p: dict(personal_2027=r(gr[p, "personal"][2027]), personal_beleg="HH2027_T1, Teilergebnisplan des Produkts, Zeilen 10 und 11",
                     ohne_personal=dict(real=rund(je_produkt[p]), best=rund(je_produkt[p]))) for p in PRODUKTE}
    for p in FREIWILLIG:
        pfade[p]["wirkung_bezug"] = "25 % weniger freiwillige Leistungen im Sparbündel der Szenarien, hier nicht enthalten"

    vertraege = {int(x["jahr"]): (float(x["plan_eur"]) / MIO, float(x["ergebnis_eur"]) / MIO) for x in lies(AUS / "eingabe" / "it_vertraege.csv")}
    online = {x["merkmal"]: int(x["wert"]) for x in lies(AUS / "eingabe" / "onlinedienste.csv")}
    basis = {p: {j: it[j] if p == IT else op_p[p][j] - sum(d[j] for (q, z, k), d in konten.items() if q == p and fach(q, z, k)) for j in (2020, 2025)}
             for p in PRODUKTE}
    steig = {p: (b[2025] - b[2020]) / 5 for p, b in basis.items()}
    trend = {p: {j: basis[p][2025] + steig[p] * (j - 2025) for j in (2027, ZIEL)} for p in PRODUKTE}
    einmal = {p: sum(d[2027] - d[2028] for (q, z, k), d in konten.items() if q == p and (q, k) in EINMALIG) for p in PRODUKTE}
    entwicklung = {p: op_p[p][2027] - trend[p][2027] - einmal[p] for p in PRODUKTE}
    for p in PRODUKTE:
        t32, entw = r(trend[p][ZIEL]), r(entwicklung[p])
        rest = r(r(je_produkt[p][ZIEL]) - t32 - entw)
        woher = ("einschließlich Miete und Wartung der Fachverfahren, die im Ist bei den Fachämtern gebucht sind" if p == IT else
                 "ohne Fachverfahren, die ab Plan 2026 bei 11161 stehen; bewertet wird nur die Summe der 16 übrigen Produkte")
        pfade[p]["abweichung_trend"] = dict(
            trend_2032=t32, trend_rechnung=f"Ist 2025 {g.de(basis[p][2025], 3)} + 7 × {g.de(steig[p], 4)} Mio. EUR ohne Personal, linear aus Ist 2020 und Ist 2025; {woher}",
            einmaleffekte=[],
            posten=[dict(art="entwicklung", real_mio=entw, best_mio=entw, beleg=f"HH2027_T1 S. {PLANSEITE[p]}",
                         text="Höhere Kosten laut Plan 2027 gegenüber dem Trend 2027, ohne die Ausgaben, die ab 2028 wegfallen"),
                    dict(art="fortschreibung", real_mio=rest, best_mio=rest, beleg="Rechenregeln des Kapitels (3,5 % im Jahr, Finanzplanung für Abschreibung)",
                         text="Verlauf 2027 bis 2032 gegenüber dem Trend")])
    abstand = {n: dict(trend_2032=r(sum(trend[p][ZIEL] for p in ps)), pfad_2032=r(sum(je_produkt[p][ZIEL] for p in ps)),
                       steigung_je_jahr=r(sum(steig[p] for p in ps)), sprung_plan_2027=r(sum(op_p[p][2027] - trend[p][2027] for p in ps)),
                       einmalig_2027=r(sum(einmal[p] for p in ps)), entwicklung=r(sum(entwicklung[p] for p in ps)),
                       fortschreibung=r(sum(je_produkt[p][ZIEL] - trend[p][ZIEL] - entwicklung[p] for p in ps)))
               for n, ps in (("it", [IT]), ("uebrige", [p for p in PRODUKTE if p != IT]), ("zusammen", PRODUKTE))}
    # Nur Unsicherheit (B0): Das Ist 2025 der IT fällt gegen 2024. Ausgleichsgerade der Logarithmen über alle sechs Jahre statt nur Anfang und Ende.
    log = {j: math.log(it[j]) for j in IST}
    steigung = sum((j - 2022.5) * v for j, v in log.items()) / sum((j - 2022.5) ** 2 for j in IST)
    gerade = lambda j: math.exp(sum(log.values()) / len(log) + steigung * (j - 2022.5))
    abstand["it"]["ausgleichsgerade"] = dict(wachstum_prozent=r((math.exp(steigung) - 1) * 100, 1), wert_2025=r(gerade(2025)), trend_2032=r(gerade(ZIEL)))
    ziel_2032 = real[2027] * (1 + ZIELPFAD) ** (ZIEL - 2027)
    ohne_wahl = lambda konto_liste: summe_konten(lambda p, z, k: k in konto_liste and p != WAHLEN)
    porto, papier = ohne_wahl(PORTO), ohne_wahl(PAPIER)
    pk = lambda p, k: {j: r(sum(d[j] for (q, z, kk), d in konten.items() if q == p and kk == k)) for j in JAHRE}
    daten = dict(
        titel="Verwaltung und Digitalisierung", status="vorläufig", basis="Plan 2027", start="Haushalt 2028", produkte_gruppe=list(PRODUKTE),
        nicht_enthalten={"11171": "Immobilien, Kapitel Straßen und Immobilien", "11172": "Hochbau, ebenso", "57311": "Beteiligungen, eigenes Kapitel"},
        grundrechnung=dict(kosten_2020=r(kosten[2020]), kosten_2025=r(kosten[2025]), zuschuss_2020=r(zuschuss[2020]), zuschuss_2025=r(zuschuss[2025]),
                           art_2020="vorläufiges Ist", zuschuss_steigerung_prozent=r((zuschuss[2025] / zuschuss[2020] - 1) * 100, 0),
                           zuschuss_prozent_je_jahr=rate(zuschuss[2020], zuschuss[2025], 5)),
        kosten=rund(kosten), zuschuss=rund(zuschuss), personal=rund(personal), zuschuss_ohne_personal=rund(op),
        vergleichbar_ohne_personal=rund(vergleichbar), uebrige_ohne_it=rund(ohne_it),
        produkte={p: dict(name=namen[p], zuschuss=rund(gr[p, "zuschuss"]), ohne_personal=rund(op_p[p])) for p in PRODUKTE},
        versorgung_beamte={n: rund(d) for n, d in vers.items()},
        sprung_2025_2027=rund(sprung),
        it=dict(insgesamt=rund(it), grundbetrieb_11161=rund(grund), fachverfahren_in_aemtern=rund(fach_alle), davon_im_bereich=rund(fach_innen),
                ansatz=rund(ansatz), unter_ansatz=rund(unter_ansatz), unter_ansatz_mittel=r(sum(unter_ansatz.values()) / 3),
                ist_anteil=rund({j: v * 100 for j, v in anteil.items()}, 0), ist_anteil_mittel=r(anteil_mittel * 100, 1),
                wachstum_insgesamt=rate(it[2020], it[2025], 5), wachstum_grundbetrieb=rate(grund[2020], grund[2025], 5),
                wachstum_fachverfahren=rate(fach_alle[2020], fach_alle[2025], 5),
                zuwachs_prozent=dict(insgesamt=r((it[2025] / it[2020] - 1) * 100, 0), grundbetrieb=r((grund[2025] / grund[2020] - 1) * 100, 0),
                                     fachverfahren=r((fach_alle[2025] / fach_alle[2020] - 1) * 100, 0)),
                groesste_aemter={p: dict(name=namen[p], werte=rund(d)) for p, d in groesste.items()},
                je_dauerstelle_eur={j: r(it[j] * MIO / s, 0) for j, s in STELLEN.items()},
                konten_11161={k: pk(IT, k) for k in ("523101", "525500", "543104", "529100", "571100")}),
        it_vertraege_laut_verwaltung=dict(plan={j: r(v[0]) for j, v in vertraege.items()}, ergebnis={j: r(v[1]) for j, v in vertraege.items()},
                                          summe_plan_minus_ergebnis=r(sum(a - b for a, b in vertraege.values())),
                                          zuwachs_ergebnis_prozent=r((vertraege[2025][1] / vertraege[2020][1] - 1) * 100, 0)),
        onlinedienste=dict(online, anteil_online_prozent=r(online["online_antraege"] / online["leistungen"] * 100, 0)),
        porto_ohne_wahlen=rund(porto), papier_ohne_wahlen=rund(papier),
        porto_papier_zuwachs_prozent=dict(porto=r((porto[2025] / porto[2020] - 1) * 100, 0), papier=r((papier[2025] / papier[2020] - 1) * 100, 0)),
        einmalig_2027={f"{p}.{k}": r(sum(d[2027] - d[2028] for (q, z, kk), d in konten.items() if (q, kk) == (p, k))) for p, k in EINMALIG},
        fortbildung=pk("11141", "526101"),
        pfad_zuschussbedarf=pfade,
        pfad_summe=dict(personal_2027=r(personal[2027]), real=rund(real), best=rund(real), finanzplanung={j: r(op[j]) for j in range(2027, 2031)}, teile_real=teile,
                        wachstum_real_ab_plan_2027=rate(real[2027], real[ZIEL], 5), wachstum_real_2028_2032=rate(real[2028], real[ZIEL], 4),
                        wachstum_real_ab_ist_2025_vergleichbar=rate(vergleichbar[2025], real[ZIEL], 7),
                        wachstum_ist_2020_2025_vergleichbar=rate(vergleichbar[2020], vergleichbar[2025], 5)),
        zielpfad=dict(wert_2032=r(ziel_2032), reserve_2032_real=r(ziel_2032 - real[ZIEL]), reserve_2032_best=r(ziel_2032 - real[ZIEL])),
        abstand_ist_trend=abstand,
        gegenprobe={n: dict(pfad=rund(v), wachstum_ab_plan_2027=rate(v[2027], v[ZIEL], 5), abstand_2032=r(v[ZIEL] - real[ZIEL])) for n, v in gegen.items()},
        nachrichtlich_freiwillig_25_prozent_2032=r(0.25 * sum(je_produkt[p][ZIEL] for p in FREIWILLIG)))
    g.speichere(AUS, "D01-VERW", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d01_verw.py")
    grafik_1(vergleichbar, it, real)
    grafik_2(ansatz, it)


# ------------------------------------------------------------------ Grafiken
def grafik_1(op, it, real):
    svg = g.Svg("Die IT treibt den Zuschuss: Der große Sprung liegt zwischen Ist 2025 und Plan 2026",
                "Zuschuss ohne Personal in Mio. EUR, Ist 2020–2025, Plan 2026–2030, erwarteter Pfad bis 2032", b=760, h=330)
    jahre = list(range(2020, ZIEL + 1))
    x, y = g.linien(svg, [dict(name="", werte={j: op[j] for j in IST}, farbe=g.TEXT)], jahre, vmin=0, vmax=10, oben=30, unten=280, links=60, rechts=610)
    svg.pfad([(x(j), y(op[j])) for j in range(2025, 2031)], g.IST, 2.2, g.STRICH_PLAN)
    svg.pfad([(x(j), y(it[j])) for j in IST], IT_FARBE, 2.2)
    svg.pfad([(x(j), y(it[j])) for j in range(2025, 2031)], IT_FARBE, 2.2, g.STRICH_PLAN)
    svg.pfad([(x(j), y(v)) for j, v in real.items()], g.GUT, 2.2)
    svg.text(x(ZIEL) + 6, y(real[ZIEL]) + 4, f"erwartet {g.de(real[ZIEL])}", 11.5, g.TEXT, w=600)
    svg.text(x(2030) + 6, y(op[2030]) + 14, f"Finanzplan 2030: {g.de(op[2030])}", 11.5, g.TEXT)
    svg.text(x(2030) + 6, y(it[2030]) + 14, f"davon IT: {g.de(it[2030])}", 11.5, g.TEXT)
    svg.text(x(2027), y(op[2027]) - 10, f"Plan 2027: {g.de(op[2027])}", 11.5, g.TEXT, "middle", 600)
    svg.text(x(2025) + 8, y(5.6), f"Ist 2025: {g.de(op[2025])}", 11.5, g.TEXT, "end")
    svg.text(x(2025), y(it[2025]) + 18, f"IT: {g.de(it[2025])}", 11.5, g.TEXT, "middle")
    svg.text(x(2020) + 4, y(op[2020]) - 10, g.de(op[2020]), 11.5, g.TEXT)
    svg.text(x(2020) + 4, y(it[2020]) + 18, g.de(it[2020]), 11.5, g.TEXT)
    g.legende(svg, 60, 322, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"), ("davon IT ohne Personal", IT_FARBE, "linie"), ("erwartet", g.GUT, "linie")])
    svg.schreibe(AUS / "grafiken" / "D01-VERW_1.svg")


def grafik_2(ansatz, it):
    svg = g.Svg("Die IT gab jedes Jahr deutlich weniger aus als geplant", "IT-Kosten ohne Personal in Mio. EUR: Ansatz 2023–2027 und Ist 2023–2025", b=760, h=205)
    oben, unten, links = 30, 155, 60
    g.achse_y(svg, 0, 6, 2, oben, unten, links, 740)
    y = lambda v: unten - v / 6 * (unten - oben)
    for i, j in enumerate(range(2023, 2028)):
        m = links + 75 + i * 132
        svg.rect(m - 42, y(ansatz[j]), 40, unten - y(ansatz[j]), g.IST_HELL, g.IST, "4 3")
        svg.text(m - 22, y(ansatz[j]) - 6, g.de(ansatz[j]), 11.5, g.TEXT, "middle", None if j < 2026 else 600)
        if j < 2026:
            svg.rect(m + 2, y(it[j]), 40, unten - y(it[j]), IT_FARBE)
            svg.text(m + 22, y(it[j]) - 6, g.de(it[j]), 11.5, g.TEXT, "middle", 600)
        svg.text(m if j < 2026 else m - 22, unten + 17, str(j), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 198, [("Ansatz im jeweiligen Haushalt", g.IST_HELL, "flaeche"), ("Ist, einschließlich Buchungen in den Fachämtern", IT_FARBE, "flaeche")])
    svg.schreibe(AUS / "grafiken" / "D01-VERW_2.svg")


if __name__ == "__main__":
    main()
