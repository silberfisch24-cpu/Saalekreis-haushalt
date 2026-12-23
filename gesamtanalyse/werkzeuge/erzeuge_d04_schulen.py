"""Sonderkapitel Teil D „Schulen“ (TH 04 ohne Schülerbeförderung): Daten und Grafiken.

Die Gruppe „Schulen“ wird zusammen gerechnet. Volkshochschule, Schülerwohnheime und Ausbildungsförderung (WEITERE) haben eigene Pfade.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d04_schulen.py

Liest
  - grundlage/daten/konten_zeitreihe.csv und produkte_zeitreihe.csv: Ist 2020–2025, Ansatz 2026, Plan 2027, Finanzplanung 2028–2030;
    mengen.csv: Bruttogrundfläche je Produkt.
  - db/haushalt*.sqlite: Produkt 22114 (2022 geschlossen, fehlt in den Zeitreihen), frühere Ansätze und Finanzplanungen des
    Kontos 521102.
  - TH04/eingabe/schueler_amtlich.csv: Schüler an öffentlichen Schulen ohne Grundschulen (Statistisches Landesamt, 6B101, Tabelle 2.3.2).
  - TH04/eingabe/bevoelkerung.csv: Bevölkerung nach Alter (Statistisches Landesamt, 6A111).
  - TH04/eingabe/altersjahrgaenge.csv: Einwohner je Lebensjahr am 30.06.2025 (Unterlage Bildungsausschuss 23.02.2026).
Schreibt
  - TH04/daten/D04-SCHULEN.json, TH04/grafiken/D04-SCHULEN_1.svg (Zuschuss ohne Personal), _2.svg (Schüler), _3.svg (Einzelmaßnahmen)

Rechenregeln
  - Kostenblöcke nach Konten (BLOCK). Preise 3,5 % im Jahr (DOKUPRAXIS B5) für alles, was nicht gesondert geregelt ist.
  - Einzelmaßnahmen am Bau (521102): Jedes Jahr kommen neue nach, deshalb gilt das Niveau der Jahre 2024–2027 (Durchschnitt), ab 2028 mit
    3,5 % im Jahr. Keine Maßnahme ist herausgerechnet, auch nicht Container: Für keine ist belegt, dass nichts Vergleichbares nachkommt.
    Best Case = realistisch, weil keine Dämpfung belegt ist (DOKUPRAXIS B4).
  - Laufende Bauunterhaltung (521100, 522102): Plan 2027 mit 3,5 % im Jahr.
  - Abschreibung und Sonderposten: Finanzplanung bis 2030, danach mit dem mittleren Zuwachs 2027–2030.
  - Gastschulbeiträge (24321, Konten 545200 und 448200): entfallen ab 2028 (§ 70, § 86a SchulG LSA in der Fassung ab 15.07.2025).
  - Pfad nicht ohne Beleg unter dem Ist-Trend (DOKUPRAXIS B0): Trend 2020–2025 ab Ist 2025, bereinigt um belegte Einmaleffekte (EINMAL).
    Bereinigte Posten laufen auf ihrem Niveau mit 3,5 % weiter. Unter dem Trend liegt der Pfad nur um die gesetzlich entfallenen
    Gastschulbeiträge; der übrige Abstand wird als „trendzuschlag“ bis 2032 gleichmäßig aufgebaut (Produkt 24321).
  - Offen und in keinem Pfad: 10 % weniger Energie bis 2030, 10 % weniger Reinigung ab 2029. Es gibt Beispiele anderswo, aber keinen Beleg
    für den Saalekreis (DOKUPRAXIS B4); gerechnet wird nur, was eine Antwort der Verwaltung wert wäre.
  - Schul-IT: 2027 wechselt das Personal vom Medienzentrum (24322) zur zentralen IT (11161), die Sachkosten stehen überwiegend in 24321.
    Der Rückgang im Medienzentrum ist kein Sparbeitrag; der Pfad ohne Personal ändert sich dadurch kaum.
  - Personal steht nur im Querschnitt Personal, der Pfad enthält es nicht.
"""
import csv, functools, json, sqlite3, sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH04"
ZEIT = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten"
PREIS, START, ZIEL, MIO = 0.035, 2028, 2032, 1e6
IST, PLAN = range(2020, 2026), range(2026, 2031)
GESCHLOSSEN = "22114"
ZENTRAL, MEDIEN = "24321", "24322"
ENERGIE_OFFEN = {2028: 0.03, 2029: 0.07, 2030: 0.10, 2031: 0.10, 2032: 0.10}
REINIGUNG_OFFEN = {2028: 0.0, 2029: 0.10, 2030: 0.10, 2031: 0.10, 2032: 0.10}

BLOCK = {"521102": "bau_einzeln", "521100": "bau_laufend", "522102": "bau_laufend", "521101": "wartung", "523100": "miete",
         "524101": "heizung", "524104": "strom", "524102": "reinigung", "524111": "reinigung",
         "524103": "wasser_abfall_wache", "524105": "wasser_abfall_wache", "524106": "wasser_abfall_wache",
         "523107": "it", "523109": "it", "525209": "it", "525507": "it", "525509": "it", "529129": "it", "543104": "it", "543110": "it",
         "544103": "unfallkasse", "545200": "erstattung_gemeinden", "571100": "abschreibung", "453100": "sonderposten",
         "458200": "rueckstellung"}
NAMEN = {"bau_einzeln": "Einzelmaßnahmen am Bau", "bau_laufend": "Laufende Bauunterhaltung", "wartung": "Wartung", "miete": "Mieten (Container)",
         "heizung": "Heizung", "strom": "Strom", "reinigung": "Reinigung", "wasser_abfall_wache": "Wasser, Abfall, Bewachung", "it": "IT und Telefon",
         "unfallkasse": "Unfallkasse", "erstattung_gemeinden": "Erstattungen an Gemeinden", "abschreibung": "Abschreibung",
         "sonderposten": "Auflösung Sonderposten", "rueckstellung": "Auflösung Rückstellungen Bau", "personal": "Personal",
         "sach_uebrig": "Übrige Sachkosten", "ertrag_uebrig": "Übrige Erträge", "verrechnung": "Interne Verrechnung"}


BAU_BELEG = "Ist 521102: HH2025_T1 S. 375–507, HH2026_T1 S. 383–510, HH2027_T1 S. 375–492; Einzelmaßnahmen 2027: HH2027_T1 S. 98–102"
# Alle vier sind Stufen (typ „stufe“): Der Betrag bleibt im Niveau, wird aber nicht als Wachstumsrate fortgeschrieben. mio = Ist 2025.
EINMAL = [("bau", "Einzelmaßnahmen am Bau: Anlauf von 0,2 (2023) auf 5,4 (2025) ist kein Dauerwachstum; angesetzt ist das Niveau 2024–2027, "
           "Auflösung von Rückstellungen entfällt (HH2027_T1 S. 55)", BAU_BELEG),
          ("unterhalt", "Laufende Unterhaltung und Wartung: Stufe 2024 (1,6 auf 2,7 Mio. EUR), laut Verwaltung rund 2,60 Mio. EUR "
           "fortlaufend", "Bildungsausschuss 23.02.2026, Unterlage Sanierungsmaßnahmen an Schulen, PDF S. 18; Niederschrift, PDF S. 2"),
          ("energie", "Heizung und Strom: Stufen 2022 und 2024 (2023 auf 2024: 1,8 auf 2,2 Mio. EUR), 2025 nur 2 % mehr", "HH2023_HP S. 43; HH2025_T1 S. 44"),
          ("schul_it", "Schul-IT im Medienzentrum: neue Aufgabe, Sachkosten 2020 noch null", "Kreistag 2021, Folgekosten DigitalPakt; HH2027_T1 S. 463")]
WEITERE = ("24211", "27111", "36711", "36712")


def weitere_produkte():
    """Kleinere Produkte des Teilhaushalts: Zeitreihe und Pfad ohne Personal in Mio. EUR.

    Laufende Kosten steigen ab 2027 mit 3,5 % im Jahr. Erträge, Abschreibung, Zuweisungen und Einzelmaßnahmen am Bau folgen der
    Finanzplanung bis 2030 und bleiben danach gleich. Best Case = realistisch, weil keine Dämpfung belegt ist."""
    roh = defaultdict(dict)
    for x in lies(ZEIT / "produkte_zeitreihe.csv"):
        if x["produkt"] in WEITERE:
            roh[x["produkt"]][x["groesse"]] = {int(k[-4:]): float(v) / MIO for k, v in x.items() if k[:4] in ("ist_", "plan") and v}
            roh[x["produkt"]]["name"] = x["bezeichnung"]
    einzel = {(k["produkt"], j): float(k[f"plan_{j}"] or 0) / MIO for k in lies(ZEIT / "konten_zeitreihe.csv")
              if k["produkt"] in WEITERE and k["konto"] == "521102" for j in range(2027, 2031)}
    dienst = {j: sum(float(k[f"ist_{j}"] or 0) for k in lies(ZEIT / "konten_zeitreihe.csv") if k["produkt"] == "36711" and k["konto"] == "529100") / MIO
              for j in (2020, 2025)}
    aus = {}
    for p in WEITERE:
        d = roh[p]
        w = lambda g_, j: d.get(g_, {}).get(j, 0.0)
        fest = lambda j: w("afa", j) + w("transfer", j) + einzel.get((p, j), 0.0) - w("ertraege", j)
        op27 = w("zuschuss", 2027) - w("personal", 2027)
        laufend = op27 - fest(2027)
        pfad = {j: laufend * (1 + PREIS) ** (j - 2027) + fest(min(j, 2030)) for j in range(2027, ZIEL + 1)}
        op = {j: w("zuschuss", j) - w("personal", j) for j in (2020, 2025)}
        if p == "36711":                                        # sehr kleine Basis: Kosten und Erträge getrennt, neuer Dienstleister seit 2023 auf Niveau
            neu = dienst[2025]
            k = {j: op[j] + w("ertraege", j) - dienst[j] for j in op}
            trend = k[2025] * (k[2025] / k[2020]) ** 1.4 + neu * (1 + PREIS) ** 7 - w("ertraege", 2025) * (w("ertraege", 2025) / w("ertraege", 2020)) ** 1.4
            pfad = {j: v + max(0.0, trend - pfad[ZIEL]) * (j - 2027) / (ZIEL - 2027) for j, v in pfad.items()}
            einmal = [dict(jahr=2025, mio=r(neu), typ="stufe", beleg="HH2027_T1 S. 470, Konto 529100")]
            rechnung = "Kosten ohne Personal und Erträge getrennt mit ihrer Rate 2020–2025 ab Ist 2025; neue Dienstleistung mit 3,5 % im Jahr"
        else:
            trend = op[2025] * (op[2025] / op[2020]) ** 1.4 if p != "24211" else 0.0
            einmal, rechnung = [], "Zuschuss ohne Personal mit der Rate 2020–2025 ab Ist 2025" if p != "24211" else "nur Personal, Zuschuss ohne Personal null"
        rest = pfad[ZIEL] - trend
        abw = dict(trend_2032=r(trend), trend_rechnung=rechnung, einmaleffekte=einmal,
                   posten=[dict(art="fortschreibung", real_mio=r(rest), best_mio=r(rest), beleg="", text="Pfad liegt über dem Trend, keine Entlastung")]
                   if rest > 0.0005 else [])
        aus[p] = dict(name=d["name"], abweichung_trend=abw, kosten=rund(d["kosten"]), zuschuss=rund(d["zuschuss"]), personal=rund(d["personal"]), ohne_personal=rund(pfad))
    return aus


def gehoert(p):
    return p[:2] in ("21", "22", "23") or p in (ZENTRAL, MEDIEN) or p[:3] == "424"


def block(zeile, konto):
    if zeile in (23, 24):
        return "verrechnung"
    if zeile in (10, 11):
        return "personal"
    return BLOCK.get(konto) or ("ertrag_uebrig" if zeile < 10 else "sach_uebrig")


def vorzeichen(zeile):
    return -1 if zeile < 10 or zeile == 23 else 1


def lies(pfad):
    with pfad.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def r(x, n=4):
    return round(x, n) + 0.0


def rund(d, n=4):
    return {j: r(v, n) for j, v in d.items()}


def rate(a, b, n):
    return r(((b / a) ** (1 / n) - 1) * 100, 1)


def mittel(d, jahre):
    jahre = list(jahre)
    return sum(d[j] for j in jahre) / len(jahre)


def db(name):
    return sqlite3.connect(f"file:{REPO / 'db' / name}.sqlite?mode=ro", uri=True)


def lade():
    """Zuschusswirkung in EUR je (Produkt, Block, Jahr); Aufwand +, Ertrag −."""
    w, kosten, zuschuss = defaultdict(float), defaultdict(float), defaultdict(float)
    gast = defaultdict(float)
    for k in lies(ZEIT / "konten_zeitreihe.csv"):
        if gehoert(k["produkt"]):
            z = int(k["zeile"])
            for sp, v in k.items():
                if sp[:4] in ("ist_", "plan") and v:
                    j = int(sp[-4:])
                    w[k["produkt"], block(z, k["konto"]), j] += vorzeichen(z) * float(v)
                    if k["produkt"] == ZENTRAL and k["konto"] in ("545200", "448200"):
                        gast[k["konto"], j] += float(v)
    for p in lies(ZEIT / "produkte_zeitreihe.csv"):
        if gehoert(p["produkt"]) and p["groesse"] in ("kosten", "zuschuss"):
            ziel = kosten if p["groesse"] == "kosten" else zuschuss
            for sp, v in p.items():
                if sp[:4] in ("ist_", "plan") and v:
                    ziel[int(sp[-4:])] += float(v)
    # Anne-Frank-Schule (Förderschule, bis 2022): in den Zeitreihen ohne Nachfolger, hier ergänzt
    for name, j in (("haushalt_2022", 2020), ("haushalt_2023", 2021), ("haushalt_2024", 2022)):
        with db(name) as c:
            for z, konto, b in c.execute("SELECT zeile_nr, sachkonto, betrag_eur FROM wert WHERE produkt_nr=? AND jahr=? AND art='Ergebnis' "
                                         "AND plan='Ergebnisplan'", (GESCHLOSSEN, j)):
                if konto:
                    w[GESCHLOSSEN, block(z, konto), j] += vorzeichen(z) * b
                elif z == 17:
                    kosten[j] += b
                elif z == 25:
                    zuschuss[j] -= b
    return w, kosten, zuschuss, gast


def fruehere_planung():
    """Konto 521102: was frühere Haushalte für ein Jahr vorsahen, neben Ist bzw. letztem Ansatz."""
    aus = defaultdict(dict)
    for name, hh in (("haushalt_2023", 2023), ("haushalt_2024", 2024), ("haushalt_2025", 2025), ("haushalt_2026", 2026), ("haushalt", 2027)):
        with db(name) as c:
            for p, j, b in c.execute("SELECT produkt_nr, jahr, betrag_eur FROM wert WHERE plan='Ergebnisplan' AND sachkonto='521102' AND ebene='konto' "
                                     "AND art IN ('Ansatz','Finanzplanung') AND planstand IN ('Beschluss','Vorlage')"):
                if gehoert(p) and j >= hh:
                    aus[hh][j] = aus[hh].get(j, 0.0) + b / MIO
    return {hh: rund(dict(sorted(v.items())), 3) for hh, v in aus.items()}


def flaeche():
    """Bruttogrundfläche in m² je Produkt, Ist 2023 und 2025 (grundlage/daten/mengen.csv). Zwei Lücken sind aus anderen Jahren gefüllt."""
    aus = {2023: {}, 2025: {}}
    for x in lies(ZEIT / "mengen.csv"):
        if gehoert(x["produkt"]) and x["kennzahl"] == "Bruttogrundfläche":
            for j in aus:
                if float(x[f"ist_{j}"] or 0) > 0:
                    aus[j][x["produkt"]] = float(x[f"ist_{j}"])
    aus[2025].setdefault("21713", 5778.8)                       # HH2027_T1 S. 415, in mengen.csv nicht erfasst
    aus[2023].setdefault("21914", 3843.0)                       # HH2025_T1 S. 438 druckt 0; Wert 2024 laut HH2026_T1 S. 442
    assert aus[2023].keys() == aus[2025].keys()
    return aus


def main():
    w, kosten_e, zuschuss_e, gast = lade()
    jahre = list(range(2020, 2031))
    produkte = sorted({p for p, _, _ in w if p != GESCHLOSSEN})
    b = {n: {j: sum(w.get((p, n, j), 0.0) for p in produkte + [GESCHLOSSEN]) / MIO for j in jahre} for n in NAMEN}
    zuschuss = {j: zuschuss_e[j] / MIO for j in jahre}
    kosten = {j: kosten_e[j] / MIO for j in jahre}
    for j in jahre:                                             # Kontensumme = gedruckter Zuschuss
        d = sum(b[n][j] for n in NAMEN) - zuschuss[j]
        assert abs(d) < 0.001, (j, d)
    ohne_personal = {j: zuschuss[j] - b["personal"][j] for j in jahre}

    # ------------------------------------------------ Ursachen 2020 → 2025, Schul-IT im Medienzentrum getrennt
    delta = {n: b[n][2025] - b[n][2020] for n in NAMEN}
    medien = {j: {"personal": w.get((MEDIEN, "personal", j), 0.0) / MIO,
                  "sach": sum(w.get((MEDIEN, n, j), 0.0) for n in NAMEN if n != "personal") / MIO} for j in jahre}
    einzel = b["bau_einzeln"]
    einzel_mittel, einzel_lang = mittel(einzel, range(2024, 2028)), mittel(einzel, range(2020, 2028))
    ursachen = {
        "einzelmassnahmen": delta["bau_einzeln"] + delta["rueckstellung"], "personal_ohne_schul_it": delta["personal"] - (medien[2025]["personal"] - medien[2020]["personal"]),
        "schul_it_personal_und_sachkosten": medien[2025]["personal"] - medien[2020]["personal"] + medien[2025]["sach"] - medien[2020]["sach"],
        "laufende_unterhaltung_wartung": delta["bau_laufend"] + delta["wartung"],
        "energie": delta["heizung"] + delta["strom"], "reinigung": delta["reinigung"],
        "abschreibung_netto": delta["abschreibung"] + delta["sonderposten"], "container_mieten": delta["miete"]}
    ursachen["uebriges"] = zuschuss[2025] - zuschuss[2020] - sum(ursachen.values())

    # Schul-IT: Wechsel 2027 von 24322 zu 11161
    p11161 = {x["groesse"]: x for x in lies(ZEIT / "produkte_zeitreihe.csv") if x["produkt"] == "11161"}
    it = dict(medienzentrum={j: rund(medien[j]) for j in jahre},
              zentrale_it_personal={j: r(float(p11161["personal"][("ist_" if j < 2026 else "plan_") + str(j)]) / MIO) for j in jahre},
              personal_medienzentrum_minus_2026_2027=r(medien[2026]["personal"] - medien[2027]["personal"]),
              sach_medienzentrum_minus_2026_2027=r(medien[2026]["sach"] - medien[2027]["sach"]),
              it_konten_24321={j: r(w.get((ZENTRAL, "it", j), 0.0) / MIO) for j in jahre})
    it["personal_zentrale_it_plus_2026_2027"] = r(it["zentrale_it_personal"][2027] - it["zentrale_it_personal"][2026])

    # ------------------------------------------------ Schüler
    amtlich = {}
    for x in lies(AUS / "eingabe" / "schueler_amtlich.csv"):
        amtlich[int(x["schuljahr"][:4])] = sum(int(x[k]) for k in ("sekundarschule", "gemeinschaftsschule", "gymnasium", "foerderschule"))
    bev = {int(x["stand_31_12"]): (int(x["von_10_bis_16"]), int(x["von_16_bis_19"])) for x in lies(AUS / "eingabe" / "bevoelkerung.csv")}
    sek2 = 864 / 10695                                          # Schüler der Klassen 11–12 an allen weiterführenden Schulen 2025/26 (6B101, S. 42 und 36)
    schueler = {**amtlich, **{j: amtlich[2025] * ((1 - sek2) * v[0] / bev[2025][0] + sek2 * v[1] / bev[2025][1]) for j, v in bev.items() if j > 2025}}
    alter = {int(x["alter"]): int(x["einwohner_30_06_2025"]) for x in lies(AUS / "eingabe" / "altersjahrgaenge.csv")}
    # Kohorten: Wer 2025 zehn bis fünfzehn ist, besucht die Klassen 5 bis 10; ohne Zu- und Wegzug
    kohorte = {2025 + n: sum(alter[a - n] for a in range(10, 16)) for n in range(0, 11)}

    # ------------------------------------------------ Kennzahlen (allgemeinbildende Schulen, Schuljahr beginnt im Vorjahr)
    bbs = lambda n, j: w.get(("23111", n, j), 0.0) / MIO
    kenn = {}
    bewirt = ("heizung", "strom", "reinigung", "wasser_abfall_wache")
    for j in IST:
        s = amtlich[j - 1]
        kenn[j] = dict(schueler=s, bewirtschaftung_je_schueler=r(sum(b[n][j] - bbs(n, j) for n in bewirt) * MIO / s, 0),
                       energie_je_schueler=r(sum(b[n][j] - bbs(n, j) for n in ("heizung", "strom")) * MIO / s, 0),
                       reinigung_je_schueler=r((b["reinigung"][j] - bbs("reinigung", j)) * MIO / s, 0),
                       zuschuss_ohne_personal_und_einzelmassnahmen_je_schueler=r(
                           (ohne_personal[j] - einzel[j] - b["rueckstellung"][j] - sum(bbs(n, j) for n in NAMEN if n not in ("personal", "bau_einzeln", "rueckstellung")))
                           * MIO / s, 0))
    fl = flaeche()
    qm = {j: sum(f.values()) for j, f in fl.items()}
    je_qm = {j: {n: r(sum(w.get((p, x, j), 0.0) for p in fl[j] for x in t) / qm[j], 2)
                 for n, t in (("reinigung", ("reinigung",)), ("energie", ("heizung", "strom")), ("bauunterhaltung_laufend", ("bau_laufend", "wartung")))} for j in qm}
    menge_reinigung = (amtlich[2024] / amtlich[2019] - 1) * 100

    # ------------------------------------------------ Jahrespfad ohne Personal
    n_ = range(START, ZIEL + 1)
    gast_aus, gast_ein = gast["545200", 2027] / MIO, gast["448200", 2027] / MIO

    def pfad(einzel_basis, energie=None, reinigung=None, gast_bleibt=False, zuschlag=0.0):
        preis = lambda basis, ab: {j: basis * (1 + PREIS) ** (2027 - ab) * (1 + PREIS) ** (j - 2027) for j in n_}
        t = {n: preis(b[n][2027], 2027) for n in ("wartung", "miete", "heizung", "strom", "reinigung", "wasser_abfall_wache", "it", "unfallkasse", "sach_uebrig")}
        t["bau_einzeln"] = preis(einzel_basis, 2027)
        t["bau_laufend"] = preis(b["bau_laufend"][2027], 2027)
        for n in ("abschreibung", "sonderposten"):
            zu = (b[n][2030] - b[n][2027]) / 3
            t[n] = {j: b[n][j] if j <= 2030 else b[n][2030] + zu * (j - 2030) for j in n_}
        t["erstattung_gemeinden"] = preis(b["erstattung_gemeinden"][2027] - gast_aus, 2027)
        t["ertrag_uebrig"] = {j: b["ertrag_uebrig"][2027] + gast_ein for j in n_}      # Erträge sind negativ, die Gastschulbeiträge entfallen
        if gast_bleibt:
            t["erstattung_gemeinden"] = {j: v + gast_aus for j, v in t["erstattung_gemeinden"].items()}
            t["ertrag_uebrig"] = {j: v - gast_ein for j, v in t["ertrag_uebrig"].items()}
        t["verrechnung"] = {j: b["verrechnung"][2027] for j in n_}
        t["rueckstellung"] = {j: 0.0 for j in n_}
        t["trendzuschlag"] = {j: zuschlag * (j - 2027) / (ZIEL - 2027) for j in n_}
        for n in ("heizung", "strom"):
            t[n] = {j: v * (1 - (energie or {}).get(j, 0.0)) for j, v in t[n].items()}
        t["reinigung"] = {j: v * (1 - (reinigung or {}).get(j, 0.0)) for j, v in t["reinigung"].items()}
        return t

    summe = lambda t: {2027: ohne_personal[2027], **{j: sum(v[j] for v in t.values()) for j in n_}}
    # Bereinigter Ist-Trend 2032 der Gruppe und Zuschlag (B0)
    netto = {"bau": ("bau_einzeln", "rueckstellung"), "unterhalt": ("bau_laufend", "wartung"), "energie": ("heizung", "strom")}
    niveau = {k: {j: sum(b[n][j] for n in v) for j in (2020, 2025)} for k, v in netto.items()}
    niveau["schul_it"] = {j: medien[j]["sach"] for j in (2020, 2025)}
    niveau["gast"] = {j: (gast["545200", j] - gast["448200", j]) / MIO for j in (2020, 2025)}
    uebrig = {j: ohne_personal[j] - sum(v[j] for v in niveau.values()) for j in (2020, 2025)}
    auf = (1 + PREIS) ** (ZIEL - 2025)
    trend_teile = {"uebrige_kosten": uebrig[2025] * (uebrig[2025] / uebrig[2020]) ** 1.4, "bau": einzel_mittel * (1 + PREIS) ** (ZIEL - 2027),
                   "unterhalt": sum(b[n][2027] for n in netto["unterhalt"]) * (1 + PREIS) ** (ZIEL - 2027),
                   "energie": sum(b[n][2027] for n in netto["energie"]) * (1 + PREIS) ** (ZIEL - 2027), "schul_it": niveau["schul_it"][2025] * auf,
                   "gast": gast_aus - gast_ein}
    trend_2032 = sum(trend_teile.values())
    # Überleitung vom unbereinigten Trend: Teile nacheinander herausgenommen, jeweils Rest mit seiner Rate 2020–2025
    hoch = lambda x: x[2025] * (x[2025] / x[2020]) ** 1.4
    rest, ueberleitung = {j: ohne_personal[j] for j in (2020, 2025)}, [["unbereinigter Trend", r(hoch(ohne_personal))]]
    for k in ("bau", "unterhalt", "energie", "schul_it", "gast"):
        neu = {j: rest[j] - niveau[k][j] for j in rest}
        ueberleitung.append([k, r(hoch(neu) + trend_teile[k] - hoch(rest))])
        rest = neu
    ueberleitung += [["bereinigter Trend", r(trend_2032)], ["Gastschulbeiträge entfallen", r(-trend_teile["gast"])]]
    assert abs(sum(x[1] for x in ueberleitung[:6]) - trend_2032) < 0.005
    zuschlag = max(0.0, trend_2032 - trend_teile["gast"] - summe(pfad(einzel_mittel))[ZIEL])
    pfad = functools.partial(pfad, zuschlag=zuschlag)
    real_t = best_t = pfad(einzel_mittel)
    weniger_bau = pfad(einzel_lang)
    real, best = summe(real_t), summe(best_t)
    offen_t = pfad(einzel_mittel, ENERGIE_OFFEN, REINIGUNG_OFFEN)
    schnell = {j: ohne_personal[j] - sum(b[n][j] for v in netto.values() for n in v) - medien[j]["sach"]
               - (gast["545200", j] - gast["448200", j]) / MIO for j in (2020, 2021, 2022, 2023, 2024, 2025)}
    raten = {j: rate(schnell[j], schnell[2025], 2025 - j) for j in (2020, 2021, 2022, 2023)}
    mehr = uebrig[2025] * ((schnell[2025] / schnell[2023]) ** 3.5 - (uebrig[2025] / uebrig[2020]) ** 1.4)
    unterhalt = {j: sum(b[n][j] for n in netto["unterhalt"]) for j in (2024, 2025, 2027)}
    unterhalt_mehr = unterhalt[2027] * ((unterhalt[2025] / unterhalt[2024]) ** 5 - (1 + PREIS) ** 5)
    voll = einzel[2027]
    unguenstig = {"einzelmassnahmen_wie_plan_2027": summe(pfad(voll)), "gastschulbeitraege_bleiben": summe(pfad(einzel_mittel, gast_bleibt=True)),
                  "uebrige_kosten_wachsen_wie_2023_bis_2025": summe(pfad(einzel_mittel, zuschlag=zuschlag + mehr)),
                  "alle_drei": summe(pfad(voll, gast_bleibt=True, zuschlag=zuschlag + mehr))}
    einzelwirkung = {
        "offen_einzelmassnahmen_wie_2020_bis_2027": {j: r(real_t["bau_einzeln"][j] - weniger_bau["bau_einzeln"][j]) for j in n_},
        "offen_energie_10_prozent": {j: r(sum(real_t[n][j] - offen_t[n][j] for n in ("heizung", "strom"))) for j in n_},
        "offen_reinigung_10_prozent": {j: r(real_t["reinigung"][j] - offen_t["reinigung"][j]) for j in n_},
        "real_gastschulbeitraege": {j: r(gast_aus - gast_ein) for j in n_}}

    # Verteilung auf Produkte: Anteil 2027 je Block, Abschreibung und Sonderposten nach der Finanzplanung, Einzelmaßnahmen und lfd. Bau zentral
    def je_produkt(t):
        aus = {p: {2027: sum(w.get((p, n, 2027), 0.0) for n in NAMEN if n != "personal") / MIO} for p in produkte}
        for j in n_:
            for p in produkte:
                s = 0.0
                for n, v in t.items():
                    if n in ("bau_einzeln", "bau_laufend", "trendzuschlag"):
                        s += v[j] if p == ZENTRAL else 0.0
                    elif n in ("erstattung_gemeinden", "ertrag_uebrig"):
                        fest = {"erstattung_gemeinden": gast_aus, "ertrag_uebrig": -gast_ein}[n] if p == ZENTRAL else 0.0
                        grund = b[n][2027] - {"erstattung_gemeinden": gast_aus, "ertrag_uebrig": -gast_ein}[n]
                        s += v[j] * (w.get((p, n, 2027), 0.0) / MIO - fest) / grund
                    else:
                        bj = min(j, 2030) if n in ("abschreibung", "sonderposten") else 2027
                        s += v[j] * w.get((p, n, bj), 0.0) / MIO / b[n][bj] if b[n][bj] else 0.0
                aus[p][j] = s
        return aus

    pr, pb = je_produkt(real_t), je_produkt(best_t)
    for j in range(2027, ZIEL + 1):
        assert abs(sum(v[j] for v in pr.values()) - real[j]) < 0.001 and abs(sum(v[j] for v in pb.values()) - best[j]) < 0.001, j
    pfade = {p: dict(personal_2027=r(w.get((p, "personal", 2027), 0.0) / MIO), personal_beleg="HH2027_T1, Teilergebnisplan des Produkts, Zeilen 10 und 11",
                     ohne_personal=dict(real=rund(pr[p]), best=rund(pb[p]))) for p in produkte}

    # Bereinigter Trend je Produkt nach Teilen (gleiche Verteilung wie der Pfad)
    gruppen = {"bau": ("bau_einzeln",), "unterhalt": netto["unterhalt"], "energie": netto["energie"]}
    gruppen["uebrige_kosten_und_schul_it"] = tuple(n for n in real_t if n not in sum(gruppen.values(), ()))
    teile_p = {k: je_produkt({n: real_t[n] for n in v}) for k, v in gruppen.items()}
    ist_p = {p: {j: sum(w.get((p, n, j), 0.0) for n in NAMEN if n != "personal") / MIO for j in (2020, 2025)} for p in produkte}
    for p, x in pfade.items():
        zentral = p == ZENTRAL
        gastwirkung = r(-trend_teile["gast"]) if zentral else 0.0
        x["abweichung_trend"] = dict(
            trend_2032=r(pr[p][ZIEL] - gastwirkung),
            trend_rechnung=("Summe aus trend_teile. Trend der Schulgruppe, verteilt wie der Pfad: Anteil am Plan 2027 je Kostenart, Bau und laufende "
                            "Unterhaltung bei 24321, weil sie 2027 dorthin wechseln. Nur als Gruppensumme bewerten"),
            trend_teile={**{k: r(v[p][ZIEL]) for k, v in teile_p.items()}, **({"gast": r(trend_teile["gast"])} if zentral else {})},
            ist_ohne_personal=rund(ist_p[p]),
            einmaleffekte=[dict(jahr=2025, mio=r(niveau[k][2025]), typ="stufe", beleg=q, text=text) for k, text, q in EINMAL] if zentral else [],
            posten=[dict(art="entwicklung", real_mio=gastwirkung, best_mio=gastwirkung, beleg="SchulG LSA §§ 70, 86a (Änderung in Kraft seit 15.07.2025)",
                         text="Gastschulbeiträge zwischen Kreisen entfallen"),
                    dict(art="fortschreibung", real_mio=0.0, best_mio=0.0, beleg="",
                         text=f"Unterhaltung ({trend_teile['unterhalt']:.2f}) und Energie der Gruppe ({trend_teile['energie']:.2f} Mio. EUR 2032) sind Plan 2027 mit "
                              "3,5 % im Jahr, eine Annahme ohne eigenen Beleg; sie steckt im Trend und im Pfad, daher kein Abstand")] if zentral else [])
        assert abs(sum(x["abweichung_trend"]["trend_teile"].values()) - x["abweichung_trend"]["trend_2032"]) < 0.001, p
    assert abs(sum(x["abweichung_trend"]["trend_2032"] for x in pfade.values()) - trend_2032) < 0.005
    weitere = weitere_produkte()
    for p, x in weitere.items():
        pfade[p] = dict(personal_2027=x["personal"][2027], personal_beleg="HH2027_T1, Teilergebnisplan des Produkts, Zeilen 10 und 11",
                        ohne_personal=dict(real=x["ohne_personal"], best=x["ohne_personal"]), abweichung_trend=x["abweichung_trend"])
    pfade["27111"]["wirkung_bezug"] = "Entgelte KVHS im Sparbündel T19, hier nicht enthalten"

    trend_op = rate(ohne_personal[2020], ohne_personal[2025], 5)
    planung = fruehere_planung()
    daten = dict(
        titel="Schulen", status="vorläufig", basis="Plan 2027", start="Haushalt 2028",
        produkte_gruppe=produkte, nicht_enthalten={"24111": "Schülerbeförderung, eigenes Kapitel"}, weitere_produkte=weitere,
        grundrechnung=dict(kosten_2020=r(kosten[2020]), kosten_2025=r(kosten[2025]), zuschuss_2020=r(zuschuss[2020]), zuschuss_2025=r(zuschuss[2025]),
                           art_2020="vorläufiges Ist", zuschuss_steigerung_prozent=r((zuschuss[2025] / zuschuss[2020] - 1) * 100, 0),
                           zuschuss_prozent_je_jahr=rate(zuschuss[2020], zuschuss[2025], 5)),
        kosten=rund(kosten), zuschuss=rund(zuschuss), zuschuss_ohne_personal=rund(ohne_personal), bloecke={n: rund(v) for n, v in b.items()},
        namen=NAMEN, ursachen_2020_2025=rund(ursachen, 2), schul_it=it,
        einzelmassnahmen=dict(niveau_2024_2027=r(einzel_mittel), mittel_2020_2027=r(einzel_lang),
                              fruehere_planung=planung),
        schueler=dict(amtlich=amtlich, erwartet={j: round(v) for j, v in schueler.items() if j > 2025}, kohorte_10_bis_15=kohorte,
                      zuwachs_2019_2025_prozent=r((amtlich[2025] / amtlich[2019] - 1) * 100, 0),
                      veraenderung_2025_2032_prozent=r((schueler[2032] / amtlich[2025] - 1) * 100, 1),
                      veraenderung_2025_2035_prozent=r((schueler[2035] / amtlich[2025] - 1) * 100, 0),
                      kohorte_2025_2032_prozent=r((kohorte[2032] / kohorte[2025] - 1) * 100, 1), kohorte_2025_2035_prozent=r((kohorte[2035] / kohorte[2025] - 1) * 100, 0)),
        kennzahlen=kenn, flaeche_qm={j: r(v, 0) for j, v in qm.items()}, kosten_je_qm=je_qm, schueler_zuwachs_2019_2024_prozent=r(menge_reinigung, 0),
        gastschulbeitraege=dict(ausgaben={j: r(gast["545200", j] / MIO) for j in jahre}, einnahmen={j: r(gast["448200", j] / MIO) for j in jahre}),
        pfad_zuschussbedarf=pfade,
        pfad_summe_mit_weiteren={v: {j: r(sum(x["ohne_personal"][v][j] for x in pfade.values()), 3) for j in range(2027, ZIEL + 1)} for v in ("real", "best")},
        pfad_summe=dict(personal_2027=r(b["personal"][2027]), real=rund(real), best=rund(best), finanzplanung={j: r(ohne_personal[j]) for j in range(2027, 2031)},
                        teile_real={n: rund(v) for n, v in real_t.items()}, teile_best={n: rund(v) for n, v in best_t.items()},
                        wachstum_real_ab_plan_2027=rate(real[2027], real[ZIEL], 5), wachstum_best_ab_plan_2027=rate(best[2027], best[ZIEL], 5),
                        wachstum_real_ab_ist_2025=rate(ohne_personal[2025], real[ZIEL], 7), wachstum_best_ab_ist_2025=rate(ohne_personal[2025], best[ZIEL], 7),
                        wachstum_real_2028_2032=rate(real[2028], real[ZIEL], 4), wachstum_best_2028_2032=rate(best[2028], best[ZIEL], 4),
                        wachstum_ist_2020_2025=trend_op,
                        kosten_ohne_personal_2027=r(kosten[2027] - b["personal"][2027])),
        trend_gruppe=dict(trend_2032=r(trend_2032), teile=rund(trend_teile), uebrige_kosten=rund(uebrig), rate_uebrige_prozent=rate(uebrig[2020], uebrig[2025], 5),
                          uebrige_kosten_ist=rund(schnell), rate_uebrige_ab_startjahr=raten, ueberleitung_2032=ueberleitung, unbereinigt_2032=r(ohne_personal[2025] * (ohne_personal[2025] / ohne_personal[2020]) ** 1.4), zuschlag_2032=r(zuschlag),
                          unterhalt_mit_rate_2024_2025=dict(rate=rate(unterhalt[2024], unterhalt[2025], 1), mehr_2032=r(unterhalt_mehr))),
        gegenprobe_unguenstig={n: dict(pfad=rund(v), wachstum_ab_plan_2027=rate(v[2027], v[ZIEL], 5)) for n, v in unguenstig.items()},
        einzelwirkung=einzelwirkung)
    g.speichere(AUS, "D04-SCHULEN", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d04_schulen.py")
    grafik_1(ohne_personal, einzel, b["rueckstellung"], real)
    grafik_2(amtlich, schueler)
    grafik_3(einzel, planung)


# ------------------------------------------------------------------ Grafiken
def grafik_1(op, einzel, rueck, real):
    svg = g.Svg("Ohne Einzelmaßnahmen am Bau wächst der Zuschuss stetig, die Spitzen kommen vom Bau",
                "Zuschuss ohne Personal in Mio. EUR, Ist 2020–2025, Plan 2026–2030, erwarteter Pfad bis 2032", b=760, h=330)
    jahre = list(range(2020, ZIEL + 1))
    x, y = g.linien(svg, [dict(name="", werte={j: op[j] for j in IST}, farbe=g.TEXT)], jahre, vmin=0, vmax=30, oben=30, unten=280, links=60, rechts=610)
    svg.pfad([(x(j), y(op[j])) for j in range(2025, 2031)], g.IST, 2.2, g.STRICH_PLAN)
    ohne = {j: op[j] - einzel[j] - rueck[j] for j in range(2020, 2028)}
    svg.pfad([(x(j), y(ohne[j])) for j in range(2020, 2026)], "#0c6466", 2.2)
    svg.pfad([(x(j), y(ohne[j])) for j in range(2025, 2028)], "#0c6466", 2.2, g.STRICH_PLAN)
    svg.pfad([(x(j), y(real[j])) for j in range(2027, ZIEL + 1)], g.GUT, 2.2)
    svg.text(x(ZIEL) + 6, y(real[ZIEL]) + 4, f"erwartet {g.de(real[ZIEL])}", 11.5, g.TEXT, w=600)
    svg.text(x(2030) + 6, y(op[2030]) + 14, f"Finanzplan 2030: {g.de(op[2030])}", 11.5, g.TEXT)
    svg.text(x(2027), y(op[2027]) - 10, f"Plan 2027: {g.de(op[2027])}", 11.5, g.TEXT, "middle", 600)
    svg.text(x(2025) - 6, y(op[2025]) - 10, f"Ist 2025: {g.de(op[2025])}", 11.5, g.TEXT, "end")
    svg.text(x(2020) + 4, y(op[2020]) - 10, g.de(op[2020]), 11.5, g.TEXT)
    svg.text(x(2023), y(ohne[2022]) + 30, "ohne Einzelmaßnahmen am Bau", 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 322, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"), ("ohne Einzelmaßnahmen", "#0c6466", "linie"), ("erwartet", g.GUT, "linie")])
    svg.schreibe(AUS / "grafiken" / "D04-SCHULEN_1.svg")


def grafik_2(amtlich, schueler):
    svg = g.Svg("Die Schülerzahl bleibt bis 2030 hoch und sinkt danach deutlich",
                "Schüler an weiterführenden öffentlichen Schulen ohne Berufsschulen, amtlich 2019–2025, danach nach der Bevölkerungsprognose", b=760, h=250)
    jahre = list(range(2019, 2041))
    erw = {j: v for j, v in schueler.items() if j >= 2025}
    x, y = g.linien(svg, [dict(name="", werte=amtlich, farbe=g.TEXT)], jahre, vmin=0, vmax=12000, oben=30, unten=200, links=60, rechts=700, einheit="Schüler", nk=0)
    svg.pfad([(x(j), y(v)) for j, v in sorted(erw.items())], g.IST, 2.2, g.STRICH_PLAN)
    for j, v in ((2019, amtlich[2019]), (2025, amtlich[2025]), (2032, schueler[2032]), (2035, schueler[2035]), (2040, schueler[2040])):
        svg.punkt(x(j), y(v), g.TEXT if j <= 2025 else g.IST)
        svg.text(x(j) + (6 if j == 2019 else 0), y(v) - (22 if j == 2019 else 10), g.de(v, 0), 11.5, g.TEXT, "start" if j == 2019 else "middle", 600)
    g.legende(svg, 60, 243, [("amtliche Schulstatistik", g.TEXT, "linie"), ("Rechnung nach der Prognose des Landes", g.IST, "linie_plan")])
    svg.schreibe(AUS / "grafiken" / "D04-SCHULEN_2.svg")


def grafik_3(einzel, planung):
    svg = g.Svg("Für 2027 waren 1,6 Mio. EUR vorgesehen, jetzt sind es 6,9",
                "Einzelmaßnahmen am Bau: erste Finanzplanung gegen Ist oder Ansatz, 2024 bis 2027", b=760, h=250)
    jahre = (2024, 2025, 2026, 2027)
    oben, unten, links = 30, 200, 60
    g.achse_y(svg, 0, 8, 2, oben, unten, links, 740)
    y = lambda v: unten - v / 8 * (unten - oben)
    for i, j in enumerate(jahre):
        frueh = min(h for h, v in planung.items() if j in v)
        a, e = planung[frueh][j], einzel[j]
        m = links + 90 + i * 165
        svg.rect(m - 42, y(a), 40, unten - y(a), g.IST_HELL, g.IST, "4 3")
        svg.rect(m + 2, y(e), 40, unten - y(e), g.IST)
        svg.text(m - 22, y(a) - 6, g.de(a), 11.5, g.TEXT, "middle")
        svg.text(m + 22, y(e) - 6, g.de(e), 11.5, g.TEXT, "middle", 600)
        svg.text(m, unten + 17, f"{j} (Plan aus HH {frueh})", 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 243, [("erste Finanzplanung", g.IST_HELL, "flaeche"), ("Ist 2024 und 2025, Ansatz 2026 und 2027", g.IST, "flaeche")])
    svg.schreibe(AUS / "grafiken" / "D04-SCHULEN_3.svg")


if __name__ == "__main__":
    main()
