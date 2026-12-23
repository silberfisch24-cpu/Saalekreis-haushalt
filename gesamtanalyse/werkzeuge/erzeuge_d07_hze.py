"""Sonderkapitel Teil D „Hilfen zur Erziehung“ (TH 07, Produkte 36331, 36343, 36341): Daten und Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d07_hze.py

Liest
  - db/haushalt*.sqlite: Ergebnisplan Zeile 17 (ordentliche Aufwendungen) und Zeile 25 (Zuschussbedarf nach
    interner Leistungsverrechnung) je Produkt, Ist 2018 (HH2020_HP), 2019 (HH2021_E), 2020 (HH2022_E), 2021 (HH2023_HP), 2022 (HH2024_HP), 2023 (HH2025_T1),
    2024 (HH2026_T1), 2025 sowie Ansatz 2026/2027 und Finanzplanung 2028–2030 (HH2027_T1); BEZ § 9 FAG (Konto 411104).
  - analysen/jugendhilfe/out/zeitreihen_hilfearten.csv (Hauptreihe): Fälle und Aufwand je Hilfeart 2016–2030
    aus den Vorberichten bzw. Produktkennzahlen, mit Beleg je Zeile.
Schreibt
  - gesamtanalyse/D_einzelanalysen/TH07/daten/D07-HZE.json  (alle Zahlen des Kapitels und Anhangs AH-D07)
  - gesamtanalyse/D_einzelanalysen/TH07/grafiken/D07-HZE_1.svg  Aufwand, Trend und Zielkorridor bis 2032
  - gesamtanalyse/D_einzelanalysen/TH07/grafiken/D07-HZE_2.svg  Fälle und Kosten je Fall je Produkt/Hilfeart
  - gesamtanalyse/D_einzelanalysen/TH07/grafiken/D07-HZE_3.svg  Zerlegung des Zuwachses (Fälle/Tarif/über Tarif)

Rechenregeln (DOKUPRAXIS B1–B5):
  - Basis Ist 2025 (HH 2027). Trend = jährliche Wachstumsrate der Hilfen 2020–2025 (Vorberichtsreihe, voll belegt).
  - Trendpfad ab Ist 2025; Hebel wirken ab 2028. Zielkorridor = Trendhebel: Kosten je Fall höchstens Tarif (3,5 %/J,
    B5) plus x Punkte bei gleicher Fallzahl; realistisch x = halbe bisherige Drift, Best Case x = 1.
  - Werkzeug-Maßnahmen: Prozenthebel = % × Blockwert 2032 (Trendpfad); Mengenhebel = Fälle × Stückkosten 2025 × 1,035^7;
    Trendhebel = Differenz der Pfade 2032. Sie sind Mittel zum Korridor und werden nicht addiert.
  - Ist 2019/2020 je Produkt = Ergebnisspalte der Entwürfe HH 2021/2022 (HH2021_E, HH2022_E): vorläufiges Ist (v),
    Vorgänger 36751 in 36331 eingerechnet (Zuschnitt 2027). Die frühere übertragene Rechnung (Hilfen laut Vorbericht ×
    Verhältnis Produkt/Hilfen, 2018–2021 interpoliert) bleibt als Gegenprobe und für die Grafikpunkte 2016/2017.
"""
import csv, json, math, re, sqlite3, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH07"
PRODUKTE = ("36331", "36343", "36341")
VORGAENGER = {"36751": "36331"}   # Zuschnitt 2027: 36751 ab 01.01.2021 in 36331 (data/zeitreihe/ueberleitung_produkte_2027.csv)
VORLAEUFIG = {"HH2021_E", "HH2022_E"}   # Ergebnisspalte aus Entwürfen vor Feststellung des JA: vorläufiges Ist
NAME = {"36331": "Hilfen zur Erziehung", "36343": "Eingliederungshilfe § 35a", "36341": "Junge Volljährige § 41"}
HILFEARTEN = {
    "HzE-stat": ("36331", "Heim", "stat"),
    "HzE-amb": ("36331", "ambulant", "amb"),
    "HzE-pfl": ("36331", "Pflegefamilie", "pfl"),
    "EGH-amb": ("36343", "ambulant/Schule", "schule"),
    "EGH-stat": ("36343", "stationär", "stat"),
    "JV-amb": ("36341", "ambulant", "amb"),
    "JV-stat": ("36341", "stationär", "stat"),
    "JV-pfl": ("36341", "Pflegefamilie", "pfl"),
}
TARIF_HIST = {2016: 90.9, 2017: 93.0, 2018: 95.7, 2019: 98.4, 2020: 100, 2021: 101.2, 2022: 102.9, 2023: 103.4,
              2024: 115.1, 2025: 118.6}   # Destatis Tarifindex (2016, 2020, 2024, 2025); Zwischenjahre aus TVöD-Schritten [M]
TARIF = 0.035          # B5: künftiger Tarif 3,5 % pro Jahr
F32 = 1.035 ** 7       # B5: Preisstand 2032
JAHRE_IST = range(2016, 2026)
HEBEL_AB = 2028
ZIELJAHR = 2032
GRUNDLAGE = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten" / "produkte_zeitreihe.csv"
# Inobhutnahme in Einrichtungen, bis 2022 bei 36341 gebucht, seit 2023 bei 36342 (zählt im Kapitel Übrige Jugendleistungen):
# Aufwand Mio. EUR laut HH2025_T1 S. 72. Wird aus 36341 herausgerechnet (Verschiebung bereinigt, B2).
INOBHUTNAHME_36341 = {2020: 0.3334, 2021: 0.2294, 2022: 0.1500}
# Belegte Werkzeuge nach B4 (Spielraum und Kennzahl oder Beispiel mit Höhe): nur M8 (eigene Pflegequote 2016).
# Unbelegt: M3 (nur Annahme), M7 (Satz ohne Beleg), M9 (Beispiel betrifft nur junge Volljährige, Satz 3/6 % ohne Quelle),
# M11 (Pool laut Northeim teurer).
BELEGT = {"M8": "M8 eigene Kennzahl: Pflegeanteil Minderjährige 2016 56 %, 2025 48 % (Vorberichte HH 2018–2027, Fälle je Hilfeart; "
                "Anhang D07 Abschnitt 2); Risiko: im Kreis Düren war die Einsparung laut Rechnungsprüfung nur errechnet, im Haushalt nicht ablesbar"}


def r(x, n=3):
    return None if x is None else round(x, n)


# ------------------------------------------------------------------ Datenbank
def produktwerte():
    """{(jahr, zeile): (summe Mio., art, [(produkt, dokument, seite)])} über die drei Produkte."""
    aus = {}
    for db in sorted((REPO / "db").glob("haushalt*.sqlite")):
        c = sqlite3.connect(db)
        q = f"""select jahr, art, zeile_nr, produkt_nr, betrag_eur, dokument_id, seite from wert
                where ebene='produkt' and plan='Ergebnisplan' and zeile_nr in (17,25)
                and produkt_nr in ({','.join('?' * (len(PRODUKTE) + len(VORGAENGER)))})"""
        zeilen = list(c.execute(q, PRODUKTE + tuple(VORGAENGER)))
        for jahr, art, z, p, b, d, s in sorted(zeilen, key=lambda x: x[3] in VORGAENGER):
            if art == "Ergebnis" or d == "HH2027_T1":
                je = aus.setdefault((jahr, z, art), {})
                if p in VORGAENGER:      # Vorgänger in das Nachfolgeprodukt einrechnen (Zuschnitt 2027)
                    n = VORGAENGER[p]
                    if n in je:
                        je[n] = (je[n][0] + b, je[n][1], f"{je[n][2]}, {s} ({p})")
                else:
                    je[p] = (b, d, s)
    werte = {}
    for (jahr, z, art), je in aus.items():
        if set(je) != set(PRODUKTE):
            continue
        if (jahr, z) in werte and art != "Ergebnis":
            continue
        werte[(jahr, z)] = (sum(v[0] for v in je.values()) / 1e6, art,
                            [(p, je[p][1], je[p][2]) for p in PRODUKTE])
    return werte


def bez_fag():
    c = sqlite3.connect(REPO / "db" / "haushalt.sqlite")
    return {j: (b / 1e6, s) for j, b, s in c.execute(
        "select jahr, betrag_eur, seite from wert where dokument_id='HH2027_T1' and sachkonto like '411104%'")}


# ------------------------------------------------------------------ Hilfearten
def hilfearten():
    pfad = REPO / "analysen" / "jugendhilfe" / "out" / "zeitreihen_hilfearten.csv"
    d = {}
    for x in csv.DictReader(pfad.open(encoding="utf-8")):
        if x["kuerzel"] in HILFEARTEN and x["in_hauptreihe"] == "ja" and x["aufwand_eur"]:
            art = "Ist" if x["art"] in ("Ist", "Ergebnis") else "Plan"
            d.setdefault(x["kuerzel"], {})[int(x["jahr"])] = dict(
                faelle=float(x["fallzahl"]), aufwand=float(x["aufwand_eur"]) / 1e6, art=art,
                beleg=f'{x["dokument_id"]} S. {x["seite"]}')
    return d


def summe(d, jahr, ks=HILFEARTEN, feld="aufwand"):
    try:
        return sum(d[k][jahr][feld] for k in ks)
    except KeyError:
        return None


def main():
    pw = produktwerte()
    ha = hilfearten()
    fag = bez_fag()
    jahre_alle = range(2016, 2031)

    hilfen = {j: summe(ha, j) for j in jahre_alle}
    faelle = {j: summe(ha, j, feld="faelle") for j in jahre_alle}

    # ---- Grundrechnung: Ist 2020 übertragen (ü)
    def quote(jahr, z):
        return pw[(jahr, z)][0] * (1 if z == 17 else -1) / hilfen[jahr]
    ue = {}
    for z in (17, 25):
        q18, q21 = quote(2018, z), quote(2021, z)
        q20 = q18 + (q21 - q18) * 2 / 3
        ue[z] = dict(quote_2018=r(q18, 4), quote_2021=r(q21, 4), quote_2020=r(q20, 4), wert=hilfen[2020] * q20)
    kosten25, zuschuss25 = pw[(2025, 17)][0], -pw[(2025, 25)][0]
    # B3 Reihenfolge: Ergebnisspalte eines späteren Plans vor übertragener Rechnung; Entwurf = vorläufiges Ist
    ist20 = (2020, 17) in pw and pw[(2020, 17)][1] == "Ergebnis" and (2020, 25) in pw
    k20 = pw[(2020, 17)][0] if ist20 else ue[17]["wert"]
    z20 = -pw[(2020, 25)][0] if ist20 else ue[25]["wert"]
    grund = dict(kosten_2020=r(k20, 4), kosten_2025=r(kosten25, 4),
                 zuschuss_2020=r(z20, 4), zuschuss_2025=r(zuschuss25, 4),
                 art_2020=("vorläufiges Ist" if ist20 and pw[(2020, 17)][2][0][1] in VORLAEUFIG else
                           ("Ist" if ist20 else "übertragen")),
                 uebertragung=ue,
                 hilfen_2020=r(hilfen[2020], 4), hilfen_2025=r(hilfen[2025], 4))
    for k in ("kosten", "zuschuss"):
        a, b = grund[f"{k}_2020"], grund[f"{k}_2025"]
        grund[f"{k}_steigerung_prozent"] = r((b / a - 1) * 100, 1)
        grund[f"{k}_prozent_je_jahr"] = r(((b / a) ** 0.2 - 1) * 100, 1)

    # ---- Trend, Drift, Korridor
    g_trend = (hilfen[2025] / hilfen[2020]) ** 0.2 - 1
    g_faelle = (faelle[2025] / faelle[2020]) ** 0.2 - 1
    # Kosten je Fall bei gleicher Mischung (verketteter Index, Fälle des laufenden Jahres)
    idx = {2016: 100.0}
    for j in range(2017, 2026):
        num = sum(ha[k][j]["aufwand"] for k in HILFEARTEN)
        den = sum(ha[k][j]["faelle"] * ha[k][j - 1]["aufwand"] / ha[k][j - 1]["faelle"] for k in HILFEARTEN)
        idx[j] = idx[j - 1] * num / den
    g_fall_16 = (idx[2025] / 100) ** (1 / 9) - 1
    g_fall_20 = (idx[2025] / idx[2020]) ** 0.2 - 1
    g_tarif_16 = (TARIF_HIST[2025] / TARIF_HIST[2016]) ** (1 / 9) - 1
    g_tarif_20 = (TARIF_HIST[2025] / TARIF_HIST[2020]) ** 0.2 - 1
    drift = g_fall_16 - g_tarif_16
    k_real, k_best = TARIF + drift / 2, TARIF + 0.01

    jahre_pfad = range(2025, 2033)
    trend = {j: kosten25 * (1 + g_trend) ** (j - 2025) for j in jahre_pfad}

    def korridor(k):
        return {j: (trend[j] if j < HEBEL_AB else trend[HEBEL_AB - 1] * (1 + k) ** (j - HEBEL_AB + 1)) for j in jahre_pfad}
    kor_real, kor_best = korridor(k_real), korridor(k_best)
    pfad_real = {j: r(trend[j] - kor_real[j], 2) for j in range(HEBEL_AB, 2033)}
    pfad_best = {j: r(trend[j] - kor_best[j], 2) for j in range(HEBEL_AB, 2033)}

    # ---- Zerlegung des Zuwachses je Jahr (Fälle / Tarif / über Tarif)
    zerl = {}
    for j in range(2017, 2026):
        m = t = u = 0.0
        for k in HILFEARTEN:
            f0, a0 = ha[k][j - 1]["faelle"], ha[k][j - 1]["aufwand"]
            f1, a1 = ha[k][j]["faelle"], ha[k][j]["aufwand"]
            menge = (f1 - f0) * a0 / f0
            tarif = f1 * a0 / f0 * (TARIF_HIST[j] / TARIF_HIST[j - 1] - 1)
            m += menge; t += tarif; u += a1 - a0 - menge - tarif
        zerl[j] = dict(faelle=r(m, 3), tarif=r(t, 3), ueber_tarif=r(u, 3))
    zs = lambda von, feld: r(sum(zerl[j][feld] for j in range(von, 2026)), 2)
    zerlegung = dict(jahre=zerl, summe_2017_2025={f: zs(2017, f) for f in ("faelle", "tarif", "ueber_tarif")},
                     summe_2021_2025={f: zs(2021, f) for f in ("faelle", "tarif", "ueber_tarif")})

    # ---- Blöcke 2025 und Werkzeug-Maßnahmen (Wirkung 2032 nominal)
    blk = {}
    for k, (_, _, b) in HILFEARTEN.items():
        blk[b] = blk.get(b, 0) + ha[k][2025]["aufwand"]
    blk32 = {b: v * (1 + g_trend) ** 7 for b, v in blk.items()}
    stat27 = blk["stat"] * (1 + g_trend) ** 2
    heim = ha["HzE-stat"][2025]; pfl = ha["HzE-pfl"][2025]
    heim_fall, pfl_fall = heim["aufwand"] / heim["faelle"], pfl["aufwand"] / pfl["faelle"]
    anteil = lambda j: ha["HzE-pfl"][j]["faelle"] / (ha["HzE-pfl"][j]["faelle"] + ha["HzE-stat"][j]["faelle"])
    fremd25 = heim["faelle"] + pfl["faelle"]
    ziel_best = anteil(2016)
    ziel_real = (anteil(2025) + ziel_best) / 2
    verschiebe = lambda ziel: (ziel - anteil(2025)) * fremd25
    mass = {
        "M3": dict(titel="Entgelte prüfen und nachverhandeln", art="Trendhebel", block="stationär",
                   real=stat27 * ((1 + g_trend) ** 5 - (1 + g_trend - 0.01) ** 5),
                   best=stat27 * ((1 + g_trend) ** 5 - (1 + g_trend - 0.02) ** 5),
                   annahme="Kosten je stationärem Fall ab 2028 1 (Best 2) Punkte langsamer"),
        "M7": dict(titel="Richtwerte und Kontingente ambulant", art="Prozenthebel", block="ambulant",
                   real=0.05 * blk32["amb"], best=0.15 * blk32["amb"], annahme="5 % (Best 15 %) des ambulanten Aufwands 2032"),
        "M8": dict(titel="Pflegefamilie statt Heim", art="Mengenhebel", block="Heim/Pflege",
                   real=verschiebe(ziel_real) * (heim_fall - pfl_fall) * F32,
                   best=verschiebe(ziel_best) * (heim_fall - pfl_fall) * F32,
                   annahme=f"Pflegeanteil von {anteil(2025)*100:.0f} % auf {ziel_real*100:.0f} % (Best {ziel_best*100:.0f} %, Stand 2016)",
                   faelle_real=r(verschiebe(ziel_real), 1), faelle_best=r(verschiebe(ziel_best), 1)),
        "M9": dict(titel="Unabhängige Revision der Heimfälle", art="Prozenthebel", block="stationär",
                   real=0.03 * blk32["stat"], best=0.06 * blk32["stat"], annahme="3 % (Best 6 %) des stationären Aufwands 2032"),
        "M11": dict(titel="Schulbegleitung: Vorrang Schule, Pool", art="Prozenthebel", block="§ 35a ambulant",
                    real=0.10 * blk32["schule"], best=0.25 * blk32["schule"], annahme="10 % (Best 25 %) des Aufwands 2032"),
    }
    for m in mass.values():
        m["real"], m["best"] = r(m["real"], 2), r(m["best"], 2)
    werkzeuge = dict(real=r(sum(m["real"] for m in mass.values()), 2), best=r(sum(m["best"] for m in mass.values()), 2))

    # ---- Gegenprobe Plan (B1)
    plan = {j: pw[(j, 17)][0] for j in range(2026, 2031)}
    gegen = {j: dict(plan=r(plan[j], 2), trend=r(trend[j], 2), differenz=r(plan[j] - trend[j], 2)) for j in plan}
    g_plan_27_30 = (plan[2030] / plan[2027]) ** (1 / 3) - 1

    # ---- Kennzahlen je Produkt und Hilfeart
    kenn = {}
    for k, (p, n, b) in HILFEARTEN.items():
        kenn[k] = dict(produkt=p, name=n, reihe={j: dict(faelle=r(v["faelle"], 1), aufwand=r(v["aufwand"], 3),
                                                       je_fall_monat=r(v["aufwand"] * 1e6 / v["faelle"] / 12, 0), art=v["art"],
                                                       beleg=v["beleg"]) for j, v in sorted(ha[k].items())})
    prod = {}
    for p in PRODUKTE:
        ks = [k for k in HILFEARTEN if HILFEARTEN[k][0] == p]
        prod[p] = {j: dict(faelle=r(summe(ha, j, ks, "faelle"), 0), aufwand=r(summe(ha, j, ks), 2),
                           je_fall_monat=r(summe(ha, j, ks) * 1e6 / summe(ha, j, ks, "faelle") / 12, 0))
                   for j in (2016, 2020, 2025, 2027)}

    daten = dict(
        titel="Hilfen zur Erziehung, Eingliederungshilfe § 35a und junge Volljährige",
        produkte=PRODUKTE,
        grundrechnung=grund,
        produktwerte={f"{j}_{z}": dict(mio=r(v[0], 4), art=v[1], belege=[f"{p}: {d} S. {s}" for p, d, s in v[2]])
                      for (j, z), v in sorted(pw.items())},
        hilfen_summe={j: r(v, 3) for j, v in hilfen.items()},
        faelle_summe={j: r(v, 1) for j, v in faelle.items()},
        trend=dict(wachstum_hilfen_2020_2025=r(g_trend * 100, 2), faelle_2020_2025=r(g_faelle * 100, 2),
                   je_fall_2016_2025=r(g_fall_16 * 100, 2), je_fall_2020_2025=r(g_fall_20 * 100, 2),
                   tarif_2016_2025=r(g_tarif_16 * 100, 2), tarif_2020_2025=r(g_tarif_20 * 100, 2),
                   drift_punkte=r(drift * 100, 2), index_je_fall={j: r(v, 1) for j, v in idx.items()}),
        korridor=dict(tarif_kuenftig=TARIF * 100, real_prozent=r(k_real * 100, 2), best_prozent=r(k_best * 100, 2),
                      trendpfad={j: r(v, 2) for j, v in trend.items()},
                      pfad_real={j: r(v, 2) for j, v in kor_real.items()},
                      pfad_best={j: r(v, 2) for j, v in kor_best.items()},
                      wirkung_real=pfad_real, wirkung_best=pfad_best,
                      wirkung_2032_real=pfad_real[2032], wirkung_2032_best=pfad_best[2032]),
        zerlegung=zerlegung,
        bloecke_2025={b: r(v, 3) for b, v in blk.items()},
        bloecke_2032={b: r(v, 3) for b, v in blk32.items()},
        massnahmen=mass, werkzeuge_summe=werkzeuge,
        stueckkosten_2025=dict(heim_jahr=r(heim_fall, 4), pflege_jahr=r(pfl_fall, 4)),
        pflegeanteil={j: r(anteil(j) * 100, 1) for j in sorted(ha["HzE-pfl"]) if j in ha["HzE-stat"]},
        gegenprobe=gegen, plan_wachstum_2027_2030=r(g_plan_27_30 * 100, 2),
        plan_wachstum_2025_2027=r(((plan[2027] / kosten25) ** 0.5 - 1) * 100, 2),
        bez_fag={j: dict(mio=r(v[0], 3), seite=v[1]) for j, v in sorted(fag.items())},
        eigenanteil_2025=r(zuschuss25 - fag[2025][0], 2),
        kennzahlen_hilfearten=kenn, kennzahlen_produkte=prod,
        kennzahlen_gesamt={j: dict(faelle=r(faelle[j], 0), hilfen=r(hilfen[j], 2),
                                   je_fall_monat=r(hilfen[j] * 1e6 / faelle[j] / 12, 0),
                                   tarif_2016_100=r(TARIF_HIST[j] / TARIF_HIST[2016] * 100, 1) if j in TARIF_HIST else None)
                           for j in (2016, 2020, 2025, 2027)},
        plan_zuschuss={j: r(-pw[(j, 25)][0], 2) for j in range(2026, 2031)},
        eigenanteil_plus10=r(0.1 * kosten25 / (zuschuss25 - fag[2025][0]) * 100, 1),
    )
    daten["pfad_zuschussbedarf"] = kapitelpfad(k_real, k_best, mass)
    g.speichere(AUS, "D07-HZE", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d07_hze.py")
    grafik_1(pw, hilfen, trend, kor_real, kor_best, plan, ue)
    grafik_2(ha)
    grafik_3(zerl)
    print(json.dumps(dict(grundrechnung=grund, trend=daten["trend"], korridor={k: v for k, v in daten["korridor"].items()
                     if not isinstance(v, dict)}, werkzeuge=werkzeuge, gegenprobe=gegen,
                     plan_27_30=daten["plan_wachstum_2027_2030"], plan_25_27=daten["plan_wachstum_2025_2027"],
                     eigenanteil=daten["eigenanteil_2025"], m={k: (v["real"], v["best"]) for k, v in mass.items()},
                     zerlegung=zerlegung["summe_2017_2025"], z20=zerlegung["summe_2021_2025"], prod=prod),
                     ensure_ascii=False, indent=0))


# ------------------------------------------------------------------ Grafiken
def kapitelpfad(k_real, k_best, mass):
    """Regel B0: Zuschussbedarf ohne Personal je Produkt, Start Plan 2027, real und Best Case, mit abweichung_trend.
    Trend = Endpunkt-Rate 2020–2025 der Gruppe (drei Produkte zusammen, Absprache mit dem Szenariomodell); Pfad ab Plan 2027
    mit der Korridorrate. Belegte Werkzeuge stehen als Maßnahme, der Rest des Abstands ist unbelegte Fortschreibung."""
    reihe = {}
    with GRUNDLAGE.open(encoding="utf-8") as f:
        for z in csv.DictReader(f, delimiter=";"):
            if z["produkt"] in PRODUKTE and z["groesse"] in ("zuschuss", "personal"):
                reihe[(z["produkt"], z["groesse"])] = {int(k[-4:]): float(v) / 1e6 for k, v in z.items()
                                                       if k[:4] in ("ist_", "plan") and v}
    netto = lambda p, j: (reihe[(p, "zuschuss")][j] - reihe[(p, "personal")][j]
                          - (INOBHUTNAHME_36341.get(j, 0.0) if p == "36341" else 0.0))
    gruppe = lambda j: sum(netto(p, j) for p in PRODUKTE)
    rate = (gruppe(2025) / gruppe(2020)) ** 0.2 - 1
    gerade_x = list(range(2020, 2026))
    ys = [math.log(gruppe(x)) for x in gerade_x]
    mx, my = sum(gerade_x) / 6, sum(ys) / 6
    b = sum((x - mx) * (y - my) for x, y in zip(gerade_x, ys)) / sum((x - mx) ** 2 for x in gerade_x)
    belegt = {f: -sum(mass[m][f] for m in BELEGT) for f in ("real", "best")}
    aus, jahre = {}, range(2027, ZIELJAHR + 1)
    for p in PRODUKTE:
        pfad = {f: {j: netto(p, 2027) * (1 + k) ** (j - 2027) for j in jahre} for f, k in (("real", k_real), ("best", k_best))}
        t32 = netto(p, 2027) * (1 + rate) ** 5          # B0-Konvention: Niveau Plan 2027, fünf Jahre Ist-Rate
        abst = {f: pfad[f][ZIELJAHR] - t32 for f in pfad}
        posten = []
        if p == "36331":                       # Gruppenwerkzeuge hier gebucht; bewertet wird nur die Summe der Gruppe
            posten.append(dict(art="massnahme", real_mio=r(belegt["real"], 4), best_mio=r(belegt["best"], 4),
                               text="Pflegefamilie statt Heim (M8), für die Gruppe der drei Produkte",
                               beleg="; ".join(BELEGT.values())))
        rest = {f: abst[f] - (belegt[f] if p == "36331" else 0.0) for f in abst}
        posten.append(dict(art="fortschreibung", real_mio=r(rest["real"], 4), best_mio=r(rest["best"], 4),
                           beleg="ohne Beleg nach B4: Zielkorridor als Steuerungsziel, Entgelte (M3), ambulante Richtwerte (M7), Revision der Heimfälle (M9), Schulbegleitung (M11)",
                           text="Start Plan 2027, danach Kosten je Fall Tarif plus 2,6 (Best Case 1) Punkte; unbelegter Rest des Abstands"))
        pers27 = reihe[(p, "personal")][2027]
        aus[p] = dict(
            personal_2027=r(pers27, 4),
            ohne_personal={f: {j: r(v, 4) for j, v in pfad[f].items()} for f in pfad},
            mit_personal={f: {j: r(v + pers27 * (1 + TARIF) ** (j - 2027), 4) for j, v in pfad[f].items()} for f in pfad},
            abweichung_trend=dict(
                trend_2032=r(t32, 4),
                trend_2032_ab_ist2025=r(netto(p, 2025) * (1 + rate) ** 7, 4),
                trend_rechnung=(f"Plan 2027 × (1 + {rate * 100:.2f} %)^5; Rate: Zuschuss ohne Personal der Gruppe 36331, 36343, 36341, "
                                f"Endpunkte 2020 (vorläufig) und 2025; Inobhutnahme bis 2022 aus 36341 herausgerechnet; "
                                f"Hinweis: Ausgleichsgerade 2020–2025 {(math.exp(b) - 1) * 100:.1f} % im Jahr").replace(".", ","),
                einmaleffekte=([dict(jahr=j, mio=r(v, 4), typ="einmalig",
                                     beleg="Buchung: Inobhutnahme in Einrichtungen bis 2022 bei 36341, seit 2023 bei 36342 (HH2025_T1 S. 72)")
                                for j, v in INOBHUTNAHME_36341.items() if j == 2020] if p == "36341" else []),
                posten=posten))
        assert abs(sum(x["real_mio"] for x in posten) - abst["real"]) < 1e-3 and abs(sum(x["best_mio"] for x in posten) - abst["best"]) < 1e-3
    return aus


def grafik_1(pw, hilfen, trend, kor_real, kor_best, plan, ue):
    svg = g.Svg("Ohne Steuerung steigen die Kosten bis 2032 auf das Doppelte; der Zielkorridor halbiert den Anstieg",
                "Aufwand der drei Produkte 2016–2025 (Ist; nicht belegte Jahre übertragen), Plan 2026–2030, "
                "Trend und Zielkorridor bis 2032", b=760, h=330)
    jahre = list(range(2016, 2033))
    ist = {}
    for j in range(2016, 2026):
        if (j, 17) in pw and pw[(j, 17)][1] == "Ergebnis":
            ist[j] = (pw[(j, 17)][0], False)
        else:
            q = ue[17]["quote_2018"] if j <= 2018 else (ue[17]["quote_2021"] if j >= 2021 else ue[17]["quote_2020"])
            if j == 2019:
                q = ue[17]["quote_2018"] + (ue[17]["quote_2021"] - ue[17]["quote_2018"]) / 3
            ist[j] = (hilfen[j] * q, True)
    alle = [v for v, _ in ist.values()] + list(plan.values()) + list(trend.values())
    x, y = g.linien(svg, [dict(name="", werte={j: v for j, (v, _) in ist.items()}, farbe=g.TEXT)], jahre,
                    vmin=0, vmax=max(alle) * 1.05, oben=30, unten=280, links=60, rechts=640)
    for j, (v, u) in ist.items():
        if u:
            svg.punkt(x(j), y(v), g.TEXT, 3.5, hohl=True)
    # Korridor als Fläche
    oben_ = [(x(j), y(kor_real[j])) for j in range(2027, 2033)]
    unten_ = [(x(j), y(kor_best[j])) for j in range(2032, 2026, -1)]
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in oben_ + unten_)
    svg.add(f'<polygon points="{pts}" fill="{g.GUT_HELL}" stroke="none"/>')
    svg.pfad([(x(j), y(plan[j])) for j in range(2026, 2031)], g.IST, 2.2, g.STRICH_PLAN)
    svg.pfad([(x(2025), y(ist[2025][0])), (x(2026), y(plan[2026]))], g.IST, 2.2, g.STRICH_PLAN)
    svg.pfad([(x(j), y(trend[j])) for j in range(2025, 2033)], g.SCHLECHT, 2.5, "3 3")
    svg.pfad([(x(j), y(kor_real[j])) for j in range(2027, 2033)], g.GUT, 2)
    svg.pfad([(x(j), y(kor_best[j])) for j in range(2027, 2033)], g.GUT, 2)
    svg.text(x(2032) + 6, y(trend[2032]) + 4, f"Trend {g.de(trend[2032])}", 11.5, g.SCHLECHT, w=600)
    svg.text(x(2032) + 6, y(kor_real[2032]) + 4, f"Korridor {g.de(kor_real[2032])}", 11.5, g.GUT, w=600)
    svg.text(x(2032) + 6, y(kor_best[2032]) + 12, f"bis {g.de(kor_best[2032])}", 11.5, g.GUT, w=600)
    svg.text(x(2030), y(plan[2030]) - 12, f"Plan 2030: {g.de(plan[2030])}", 11.5, g.IST, "middle")
    svg.text(x(2025), y(ist[2025][0]) - 10, f"Ist 2025: {g.de(ist[2025][0])}", 11.5, g.TEXT, "end", 600)
    svg.text(x(2016), y(ist[2016][0]) - 10, g.de(ist[2016][0]), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 322, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"),
                             ("Trend 2020–2025 fortgeschrieben", g.SCHLECHT, "linie_plan"),
                             ("Zielkorridor ab 2028", g.GUT, "flaeche")])
    svg.schreibe(AUS / "grafiken" / "D07-HZE_1.svg")


FARBEN = [g.TEXT, g.GUT, "#0c6466"]


def grafik_2(ha):
    svg = g.Svg("Die Fälle sind seit 2020 kaum gestiegen, die Kosten je Fall in allen Hilfearten kräftig",
                "Fälle (oben) und Kosten je Fall und Monat (unten) je Hilfeart der drei Produkte, Ist 2016–2025, "
                "Plan bis 2030", b=1020, h=560)
    jahre = list(range(2016, 2031))
    zeige = {"2016", "2020", "2025", "2030"}
    for i, p in enumerate(PRODUKTE):
        ks = [k for k in HILFEARTEN if HILFEARTEN[k][0] == p]
        links = 55 + i * 340
        rechts = links + 175
        svg.text(links - 45, 18, f"{p} {NAME[p]}", 14, g.TEXT, w=600)
        for zeile, (feld, einheit) in enumerate((("faelle", "Fälle"), ("je", "EUR je Fall und Monat"))):
            o = 55 + zeile * 255
            reihen = []
            for n, k in enumerate(ks):
                werte = {j: (v["faelle"] if feld == "faelle" else v["aufwand"] * 1e6 / v["faelle"] / 12)
                         for j, v in ha[k].items()}
                ist = {j: w for j, w in werte.items() if ha[k][j]["art"] == "Ist"}
                pl = {j: w for j, w in werte.items() if ha[k][j]["art"] == "Plan" or j == 2025}
                reihen.append(dict(name=HILFEARTEN[k][1], werte=ist, farbe=FARBEN[n]))
                reihen.append(dict(name="", werte=pl, farbe=FARBEN[n], strich=g.STRICH_PLAN, hohl=True))
            alle = [v for rr in reihen for v in rr["werte"].values()]
            sub = g.Svg("", "")
            x, y = g.linien(sub, reihen, jahre, vmin=0, vmax=max(alle) * 1.08, oben=o, unten=o + 180,
                            links=links, rechts=rechts, einheit=einheit, nk=0)
            for teil in sub.teile[4:]:
                m = re.search(r'text-anchor="middle">(\d{4})</text>', teil)
                if m and m.group(1) not in zeige:
                    continue
                svg.add(teil)
            belegt = []
            for rr in sorted(reihen[::2], key=lambda rr: -rr["werte"][2025]):
                v = rr["werte"][2025]
                yy = max(y(v) + 4, belegt[-1] + 14 if belegt else -1e9)
                belegt.append(yy)
                svg.text(rechts + 8, yy, rr["name"], 12, rr["farbe"], w=600)
                svg.text(rechts + 8, yy + 0.1, "", 1)
    svg.text(10, 552, "Ist durchgezogen, Plan HH 2027 gestrichelt", 12, g.GEDAEMPFT)
    svg.schreibe(AUS / "grafiken" / "D07-HZE_2.svg")


def grafik_3(zerl):
    svg = g.Svg("Seit 2021 kommt fast der ganze Zuwachs aus den Kosten je Fall, mehr als die Hälfte davon über Tarif",
                "Jährlicher Zuwachs der Hilfen, zerlegt in Fälle, Tarif und Anstieg über Tarif, 2017–2025", b=760, h=380)
    jahre = list(range(2017, 2026))
    lo = min(min(0, zerl[j]["faelle"]) for j in jahre) * 1.2
    hi = max(sum(max(0, zerl[j][f]) for f in ("faelle", "tarif", "ueber_tarif")) for j in jahre) * 1.1
    schritt = g.schritt_fuer(lo, hi)
    lo, hi = g.runde_bereich(lo, hi, schritt)
    y = g.achse_y(svg, lo, hi, schritt, 30, 320, 60, 740)
    bw = 680 / len(jahre)
    farben = {"faelle": g.IST, "tarif": g.IST_HELL, "ueber_tarif": g.SCHLECHT}
    for i, j in enumerate(jahre):
        xx = 70 + i * bw
        pos, neg = 0.0, 0.0
        for f in ("faelle", "tarif", "ueber_tarif"):
            v = zerl[j][f]
            if v >= 0:
                svg.rect(xx, y(pos + v), bw * 0.7, y(pos) - y(pos + v), farben[f], g.IST if f == "tarif" else None, rx=0)
                pos += v
            else:
                svg.rect(xx, y(neg), bw * 0.7, y(neg + v) - y(neg), farben[f], rx=0)
                neg += v
        svg.text(xx + bw * 0.35, 338, str(j), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 370, [("mehr oder weniger Fälle", g.IST, "flaeche"), ("Tarif", g.IST_HELL, "flaeche"),
                             ("Anstieg über Tarif", g.SCHLECHT, "flaeche")])
    svg.schreibe(AUS / "grafiken" / "D07-HZE_3.svg")


if __name__ == "__main__":
    main()
