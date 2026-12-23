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
  - TH04/eingabe/bau_prioritaet.csv: im HH 2027 benannte Einzelmaßnahmen 2028–2030 mit Dringlichkeit 1 bis 3 (Einstufung nach der Bezeichnung).
Schreibt
  - TH04/daten/D04-SCHULEN.json, TH04/grafiken/D04-SCHULEN_1.svg (Zuschuss ohne Personal), _2.svg (Schüler), _3.svg (Einzelmaßnahmen)

Rechenregeln
  - Pfad (DOKUPRAXIS B0, TH 04 linear): Niveau Plan 2027, danach jedes Jahr die Ist-Steigung 2020–2025 je Kostengruppe. Stufen sind nur in Höhe
    des Sprungs (STUFEN) aus der Steigung herausgerechnet. Abweichungen zählen nur mit belegter Ursache.
  - Gastschulbeiträge (24321, Konten 545200 und 448200): entfallen ab 2028 (§ 70, § 86a SchulG LSA in der Fassung ab 15.07.2025), „entwicklung“.
  - Kostenarten (BLOCK) verteilen den Betrag jeder Gruppe nur innerhalb der Gruppe und auf die Produkte: Preise 3,5 % im Jahr (DOKUPRAXIS B5),
    Abschreibung und Sonderposten nach der Finanzplanung bis 2030, danach mit dem mittleren Zuwachs 2027–2030. Die Gruppensumme ändert das nicht.
  - Best Case: Energie bis 2030 um 10 % niedriger (dokumentierte Wirkung, brutto; Landesrechnungshof Schleswig-Holstein 2022: 10 bis 16 %), gerechnet auf
    die Energiekosten des Plans 2027 mit 3,5 % im Jahr („massnahme“).
  - „plan_niveau“ zeigt nur, wie weit der Plan 2027 über dem Ist-Trend 2027 liegt, und zählt nicht.
  - Einzelmaßnahmen am Bau (521102) stehen seit 23.12.2026 nicht mehr in der Fortschreibung: Der Kreis entscheidet selbst über sie. Ab 2028 gilt ein
    fester Rahmen, Durchschnitt der Ist-Jahre 2020–2024 (brutto), ab der Mitte des Zeitraums 2022 mit 3 % im Jahr. Der Trend nach B0 bleibt als
    Bezug stehen; der Abstand zum Rahmen zählt als „massnahme“ (Selbstbindung des Kreises), realistisch und im Best Case gleich.
  - Offen und in keinem Pfad: 10 % weniger Reinigung ab 2029, 3 % statt des Trends bei den übrigen Kosten, längere Nutzung der Schul-IT.
  - Schul-IT: 2027 wechselt das Personal vom Medienzentrum (24322) zur zentralen IT (11161), die Sachkosten stehen überwiegend in 24321.
    Der Rückgang im Medienzentrum ist kein Sparbeitrag; der Pfad ohne Personal ändert sich dadurch kaum.
  - Personal steht nur im Querschnitt Personal, der Pfad enthält es nicht.
"""
import csv, json, sqlite3, sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH04"
ZEIT = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten"
PREIS, START, ZIEL, MIO = 0.035, 2028, 2032, 1e6
ZIELPFAD = 0.035                                                   # höchstens je Jahr ab Plan 2027 (DOKUPRAXIS B0)
IST, PLAN = range(2020, 2026), range(2026, 2031)
GESCHLOSSEN = "22114"
ZENTRAL, MEDIEN = "24321", "24322"
BAU_JAHRE, BAU_MITTE, BAU_RATE = range(2020, 2025), 2022, 0.03         # Rahmen für Einzelmaßnahmen: Durchschnitt der Jahre, höchstens 3 % im Jahr
# Schul-IT, Investitionen in TEUR (HH2027_T1 S. 116, Konten 012109, 082109, 082209 bei 24321) und geförderte Beschaffung 2026/2027 (082100, 80 %)
IT_INVEST, IT_GEFOERDERT, IT_JAHRE = {2028: 203 + 341, 2029: 13 + 173 + 341, 2030: 173 + 341}, 900 + 900, 5
ENERGIE_BEST = {2028: 0.03, 2029: 0.07, 2030: 0.10, 2031: 0.10, 2032: 0.10}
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


BAU_BELEG = "Ist 521102: HH2024_T1 PDF S. 366–500, HH2025_T1 S. 375–507, HH2026_T1 S. 383–510, HH2027_T1 S. 375–492; Einzelmaßnahmen 2027: HH2027_T1 S. 98–102"
# Stufen: Der Betrag bleibt im Niveau, der Sprung gilt nicht als jährliches Wachstum. mio = Nettoänderung gegen das Niveau vor dem Sprung:
# Bau und Unterhaltung 2022 auf 2024 (2023 war ein Tiefpunkt), Schul-IT insgesamt 2020 auf 2025, Energie 2021 auf 2024 (Rückgang 2023 abgezogen).
STUFEN = [("bau", "Einzelmaßnahmen am Bau, netto nach Auflösung von Rückstellungen: Sprung 2024 auf 3,17 gegen 1,01 Mio. EUR 2022 (2023 nur 0,10); Stufe mit weiterem Anstieg "
           "(2025 4,73 = 5,38 − 0,65; Plan 2027 6,89)", BAU_BELEG),
          ("unterhalt", "Laufende Unterhaltung und Wartung: Sprung 2024 auf 2,67 gegen 1,75 Mio. EUR 2022 (2023 nur 1,56); Stufe mit weiterem Anstieg (2025 "
           "+8,6 %, Plan 2027 3,51)",
           "Bildungsausschuss 23.02.2026, Unterlage Sanierungsmaßnahmen an Schulen, PDF S. 18; Niederschrift, PDF S. 2; HH2024_T1 PDF S. 366–500; HH2027_T1 S. 375–492"),
          ("energie", "Heizung und Strom: Stufen 2022 (1,57 auf 1,91) und 2024 (1,79 auf 2,20 Mio. EUR), Rückgang 2023 abgezogen, 2025 nur 2 % mehr",
           "Ist der Konten 524101 und 524104: HH2023_HP PDF S. 354–485, HH2024_T1 PDF S. 366–500, HH2025_T1 S. 375–507, HH2026_T1 S. 383–510, HH2027_T1 S. 375–492"),
          ("schul_it", "Schul-IT nach dem DigitalPakt: Sachkosten 0,55 im Medienzentrum (2020 null), abzüglich 0,14 weniger auf den IT-Konten der Schulen und von 24321", "Kreistag 21.04.2021, BV 092/2020/1, Anlage 5 „Übersicht zu den Folgekosten“, S. 1; HH2027_T1 S. 463")]
ENERGIE_BELEG = "Landesrechnungshof Schleswig-Holstein, Kommunalbericht Gebäude- und Energiemanagement, 30.09.2022, S. 13"
WEITERE = ("24211", "27111", "36711", "36712")
PLAN_WEITERE = {"27111": "HH2027_T1 S. 467–468", "36711": "HH2027_T1 S. 471", "36712": "HH2027_T1 S. 474"}


def weitere_produkte():
    """Kleinere Produkte des Teilhaushalts: Zeitreihe und Pfad ohne Personal in Mio. EUR.

    Laufende Kosten steigen ab 2027 mit 3,5 % im Jahr. Erträge, Abschreibung, Zuweisungen und Einzelmaßnahmen am Bau folgen der
    Finanzplanung bis 2030 und bleiben danach gleich. Best Case = realistisch, weil keine Dämpfung belegt ist."""
    roh = defaultdict(dict)
    for x in lies(ZEIT / "produkte_zeitreihe.csv"):
        if x["produkt"] in WEITERE:
            roh[x["produkt"]][x["groesse"]] = {int(k[-4:]): float(v) / MIO for k, v in x.items() if k[:4] in ("ist_", "plan") and v}
            roh[x["produkt"]]["name"] = x["bezeichnung"]
    dienst = {j: sum(float(k[f"ist_{j}"] or 0) for k in lies(ZEIT / "konten_zeitreihe.csv") if k["produkt"] == "36711" and k["konto"] == "529100") / MIO
              for j in (2020, 2025)}
    aus = {}
    for p in WEITERE:
        d = roh[p]
        w = lambda g_, j: d.get(g_, {}).get(j, 0.0)
        op27 = w("zuschuss", 2027) - w("personal", 2027)
        op = {j: w("zuschuss", j) - w("personal", j) for j in (2020, 2025)}
        stufe = dienst[2025] - dienst[2020] if p == "36711" else 0.0        # neuer Dienstleister seit 2023
        steigung = (op[2025] - op[2020] - stufe) / 5
        pfad = {j: op27 + steigung * (j - 2027) if p != "24211" else 0.0 for j in range(2027, ZIEL + 1)}
        einmal = [dict(jahr=2025, mio=r(stufe), typ="stufe", beleg="HH2027_T1 S. 470, Konto 529100", text="Neue Dienstleistung seit 2023")] if stufe else []
        rechnung = "Plan 2027 ohne Personal, danach linear mit der bereinigten Ist-Steigung 2020–2025" if p != "24211" else "nur Personal, Zuschuss ohne Personal null"
        plan_ueber = op27 - op[2025] - steigung * 2
        posten = [dict(art="plan_niveau", real_mio=r(plan_ueber), best_mio=r(plan_ueber), beleg=PLAN_WEITERE.get(p, ""), text="Plan 2027 gegen Ist-Trend 2027, zählt nicht")]
        abw = dict(trend_2032=r(pfad[ZIEL]), trend_rechnung=rechnung, einmaleffekte=einmal, posten=[x for x in posten if x["real_mio"] and p != "24211"])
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

    # ------------------------------------------------ Kostenarten, nur zur Verteilung innerhalb der Gruppen
    n_ = range(START, ZIEL + 1)
    gast_aus, gast_ein = gast["545200", 2027] / MIO, gast["448200", 2027] / MIO

    def kostenarten():
        preis = lambda basis, ab: {j: basis * (1 + PREIS) ** (2027 - ab) * (1 + PREIS) ** (j - 2027) for j in n_}
        t = {n: preis(b[n][2027], 2027) for n in ("wartung", "miete", "heizung", "strom", "reinigung", "wasser_abfall_wache", "it", "unfallkasse", "sach_uebrig")}
        t["bau_einzeln"] = preis(einzel[2027], 2027)
        t["bau_laufend"] = preis(b["bau_laufend"][2027], 2027)
        for n in ("abschreibung", "sonderposten"):
            zu = (b[n][2030] - b[n][2027]) / 3
            t[n] = {j: b[n][j] if j <= 2030 else b[n][2030] + zu * (j - 2030) for j in n_}
        t["erstattung_gemeinden"] = preis(b["erstattung_gemeinden"][2027] - gast_aus, 2027)
        t["ertrag_uebrig"] = {j: b["ertrag_uebrig"][2027] + gast_ein for j in n_}      # Erträge sind negativ, die Gastschulbeiträge entfallen
        t["verrechnung"] = {j: b["verrechnung"][2027] for j in n_}
        t["rueckstellung"] = {j: 0.0 for j in n_}
        return t

    summe = lambda t: {2027: ohne_personal[2027], **{j: sum(v[j] for v in t.values()) for j in n_}}
    # ------------------------------------------------ Jahrespfad ohne Personal: Plan 2027 und bereinigte Ist-Steigung je Kostengruppe, linear (B0)
    roh_t = kostenarten()
    netto = {"bau": ("bau_einzeln", "rueckstellung"), "unterhalt": ("bau_laufend", "wartung"), "energie": ("heizung", "strom"),
             "abschreibung": ("abschreibung", "sonderposten")}
    niveau = {k: {j: sum(b[n][j] for n in v) for j in (2020, 2025)} for k, v in netto.items()}
    niveau["gast"] = {j: (gast["545200", j] - gast["448200", j]) / MIO for j in (2020, 2025)}
    niveau["uebrige_mit_schul_it"] = {j: ohne_personal[j] - sum(v[j] for v in niveau.values()) for j in (2020, 2025)}
    reihe = lambda k, j: sum(b[n][j] for n in netto[k])
    # Sprung = Nettoänderung gegen das Niveau davor; der Tiefpunkt 2023 ist nicht das Niveau vor dem Sprung
    sprung = {"bau": reihe("bau", 2024) - reihe("bau", 2022), "unterhalt": reihe("unterhalt", 2024) - reihe("unterhalt", 2022),
              "energie": reihe("energie", 2024) - reihe("energie", 2021)}      # Stufen 2022 und 2024 abzüglich des Rückgangs 2023
    # Schul-IT insgesamt: Medienzentrum und die IT-Konten der Schulen und von 24321, die 2020 schon liefen und seither fast entfallen sind
    schul_it = {j: medien[j]["sach"] + b["it"][j] - w.get((MEDIEN, "it", j), 0.0) / MIO for j in jahre}
    sprung["schul_it"] = schul_it[2025] - schul_it[2020]
    in_gruppe = {n: k for k, v in netto.items() for n in v}
    gast_netto = gast_aus - gast_ein
    plan27 = {k: sum(b[n][2027] for n in v) for k, v in netto.items()} | {"gast": gast_netto}
    plan27["uebrige_mit_schul_it"] = ohne_personal[2027] - sum(plan27.values())
    steigung = {k: (v[2025] - v[2020] - (sprung["schul_it"] if k == "uebrige_mit_schul_it" else sprung.get(k, 0.0))) / 5 for k, v in niveau.items()}
    trend_teile = {k: plan27[k] + steigung[k] * (ZIEL - 2027) for k in niveau}
    trend_2032 = sum(trend_teile.values())
    unbereinigt = ohne_personal[2027] + (ohne_personal[2025] - ohne_personal[2020]) / 5 * (ZIEL - 2027)
    assert abs(unbereinigt - sum(sprung.values()) - trend_2032) < 1e-6
    verlauf = {k: {j: plan27[k] + steigung[k] * (j - 2027) for j in n_} for k in niveau}
    bau_trend = verlauf["bau"]
    bau_mittel = mittel(einzel, BAU_JAHRE)
    verlauf["bau"] = {j: bau_mittel * (1 + BAU_RATE) ** (j - BAU_MITTE) for j in n_}      # fester Rahmen statt Fortschreibung
    bau_wirkung = {j: verlauf["bau"][j] - bau_trend[j] for j in n_}      # „gast“ steht nicht im Pfad, die Beiträge entfallen ab 2028
    gruppe = lambda n: in_gruppe.get(n, "uebrige_mit_schul_it")
    roh_summe = {k: {j: sum(v[j] for n, v in roh_t.items() if gruppe(n) == k) for j in n_} for k in verlauf if k != "gast"}
    real_t = {n: {j: v[j] * verlauf[gruppe(n)][j] / roh_summe[gruppe(n)][j] for j in n_} for n, v in roh_t.items()}
    best_t = {n: {j: v[j] - (roh_t[n][j] * ENERGIE_BEST.get(j, 0.0) if n in ("heizung", "strom") else 0.0) for j in n_} for n, v in real_t.items()}
    # plan_niveau: Plan 2027 gegen Ist-Trend 2027 (nur Hinweis)
    gruppenwerte = {k: dict(pfad_2032=verlauf[k][ZIEL], trend_2032=trend_teile[k], plan_2027=plan27[k], plan_niveau=plan27[k] - niveau[k][2025] - 2 * steigung[k]) for k in roh_summe}
    energie_best = {j: sum(real_t[n][j] - best_t[n][j] for n in ("heizung", "strom")) for j in n_}
    ueberleitung = [["Plan 2027", r(ohne_personal[2027])], ["Ist-Steigung 2020–2025, fünf Jahre", r(unbereinigt - ohne_personal[2027])], *[[k, r(-v)] for k, v in sprung.items()],
                    ["bereinigter Trend", r(trend_2032)], ["Gastschulbeiträge entfallen", r(-trend_teile["gast"])],
                    ["Rahmen Einzelmaßnahmen am Bau", r(bau_wirkung[ZIEL])],
                    ["Pfad realistisch", r(sum(v[ZIEL] for v in real_t.values()))], ["Energie", r(-energie_best[ZIEL])], ["Pfad Best Case", r(sum(v[ZIEL] for v in best_t.values()))]]
    assert abs(trend_2032 - trend_teile["gast"] + bau_wirkung[ZIEL] - sum(v[ZIEL] for v in real_t.values())) < 1e-6
    real, best = summe(real_t), summe(best_t)
    # Übrige Kosten ohne Bau, Unterhaltung, Energie, Schul-IT und Gastschulbeiträge (mit Abschreibung): ungünstig mit ihrer Rate 2023–2025
    schnell = {j: ohne_personal[j] - sum(b[n][j] for k in ("bau", "unterhalt", "energie") for n in netto[k]) - medien[j]["sach"]
               - (gast["545200", j] - gast["448200", j]) / MIO for j in IST}
    raten = {j: rate(schnell[j], schnell[2025], 2025 - j) for j in (2020, 2021, 2022, 2023)}
    mehr = (schnell[2025] * (schnell[2025] / schnell[2023]) ** 3.5 + medien[2025]["sach"] * (1 + PREIS) ** (ZIEL - 2025)
            - trend_teile["uebrige_mit_schul_it"] - trend_teile["abschreibung"])
    unterhalt = {j: sum(b[n][j] for n in netto["unterhalt"]) for j in (2024, 2025, 2027)}
    unterhalt_mehr = unterhalt[2027] * (unterhalt[2025] / unterhalt[2024]) ** 5 - trend_teile["unterhalt"]
    preis_j = lambda j: (1 + PREIS) ** (j - 2027)
    # Abweichungen vom realistischen Pfad, je Jahr
    dazu = {"bau_bleibt_wie_2024_bis_2027": {j: einzel_mittel * preis_j(j) - verlauf["bau"][j] for j in n_},
            "gastschulbeitraege_bleiben": verlauf["gast"],
            "uebrige_kosten_wachsen_wie_2023_bis_2025": {j: mehr * (j - 2027) / (ZIEL - 2027) for j in n_}}
    plus = lambda *namen: {2027: real[2027], **{j: real[j] + sum(dazu[n][j] for n in namen) for j in n_}}
    unguenstig = {**{n: plus(n) for n in dazu}, "alle": plus(*dazu), "bau_folgt_dem_trend": {2027: real[2027], **{j: real[j] - bau_wirkung[j] for j in n_}}}
    einzelwirkung = {
        "rahmen_einzelmassnahmen": {j: r(-v) for j, v in bau_wirkung.items()},
        **{f"offen_drei_prozent_{k}": {j: r(verlauf[k][j] - plan27[k] * (1 + BAU_RATE) ** (j - 2027)) for j in n_}
           for k in ("unterhalt", "energie", "abschreibung", "uebrige_mit_schul_it")},
        "best_energie_10_prozent": {j: r(v) for j, v in energie_best.items()},
        "offen_reinigung_10_prozent": {j: r(roh_t["reinigung"][j] * REINIGUNG_OFFEN.get(j, 0.0)) for j in n_},
        "real_gastschulbeitraege": {j: r(verlauf["gast"][j]) for j in n_}}

    # Prioritäten der benannten Einzelmaßnahmen 2028–2030 gegen den Rahmen
    prio = lies(AUS / "eingabe" / "bau_prioritaet.csv")
    je_stufe = {s: {j: sum(float(x[f"teur_{j}"]) for x in prio if x["stufe"] == s) / 1000 for j in (2028, 2029, 2030)} for s in "123"}
    for j in (2028, 2029, 2030):                                # Liste vollständig: Summe = Konto 521102 der Gruppe
        assert abs(sum(v[j] for v in je_stufe.values()) - einzel[j]) < 0.001, (j, einzel[j])
    dringend = {j: je_stufe["1"][j] + je_stufe["2"][j] for j in (2028, 2029, 2030)}
    rahmen_summe = sum(verlauf["bau"].values())
    prioplan = dict(je_stufe={s: rund(v) for s, v in je_stufe.items()}, dringend=rund(dringend), rahmen=rund(verlauf["bau"]),
                    frei_nach_dringend={j: r(verlauf["bau"][j] - dringend[j]) for j in dringend}, rahmen_2028_2030=r(sum(verlauf["bau"][j] for j in dringend)),
                    benannt_2028_2030=r(sum(einzel[j] for j in dringend)), rahmen_2028_2032=r(rahmen_summe),
                    frei_2028_2032=r(rahmen_summe - sum(einzel[j] for j in dringend)))
    it_eigen = mittel(IT_INVEST, IT_INVEST) / 1000
    it_ersatz = it_eigen + IT_GEFOERDERT / 1000 / IT_JAHRE       # geförderte Geräte ohne neue Förderung ersetzt
    it_nutzung = dict(invest_je_jahr_plan=r(it_eigen), ersatz_je_jahr_mit_gefoerderten=r(it_ersatz), nutzung_jahre_heute=IT_JAHRE,
                      weniger_beschaffung={n: [r(it_eigen * (1 - IT_JAHRE / n)), r(it_ersatz * (1 - IT_JAHRE / n))] for n in (6, 7)})

    # Verteilung auf Produkte: Anteil 2027 je Block, Abschreibung und Sonderposten nach der Finanzplanung, Einzelmaßnahmen und lfd. Bau zentral
    def je_produkt(t):
        aus = {p: {2027: sum(w.get((p, n, 2027), 0.0) for n in NAMEN if n != "personal") / MIO} for p in produkte}
        for j in n_:
            for p in produkte:
                s = 0.0
                for n, v in t.items():
                    if n in ("bau_einzeln", "bau_laufend"):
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

    # Trend und Posten je Produkt: Anteil des Produkts am Pfad 2032 je Kostengruppe; bewertet wird nur die Gruppensumme
    gruppen = {k: tuple(n for n in real_t if gruppe(n) == k) for k in gruppenwerte}
    teile_p = {k: je_produkt({n: real_t[n] for n in v}) for k, v in gruppen.items()}
    ist_p = {p: {j: sum(w.get((p, n, j), 0.0) for n in NAMEN if n != "personal") / MIO for j in (2020, 2025)} for p in produkte}
    belege = {"bau": "HH2027_T1 S. 55, 98–102, 375–492", "unterhalt": "HH2027_T1 S. 375–492, Konten 521100 und 522102", "energie": "HH2027_T1 S. 375–492, Heizung und Strom",
              "abschreibung": "HH2027_T1 S. 375–492", "uebrige_mit_schul_it": "HH2027_T1 S. 375–492"}
    texte = {"bau": "Einzelmaßnahmen am Bau", "unterhalt": "Laufende Unterhaltung und Wartung", "energie": "Heizung und Strom",
             "abschreibung": "Abschreibung minus Sonderposten", "uebrige_mit_schul_it": "Übrige Kosten mit Schul-IT"}
    for p, x in pfade.items():
        zentral = p == ZENTRAL
        anteil = {k: teile_p[k][p][ZIEL] / gruppenwerte[k]["pfad_2032"] for k in gruppenwerte}
        tt = {k: r(anteil[k] * trend_teile[k]) for k in gruppenwerte} | ({"gast": r(trend_teile["gast"])} if zentral else {})
        posten = []
        for k, a in gruppenwerte.items():
            m = r(anteil[k] * a["plan_niveau"])
            if m:
                posten.append(dict(art="plan_niveau", real_mio=m, best_mio=m, beleg=belege[k], text=f"{texte[k]}: Plan 2027 gegen Ist-Trend 2027, zählt nicht"))
        if zentral:
            posten.append(dict(art="entwicklung", real_mio=r(-trend_teile["gast"]), best_mio=r(-trend_teile["gast"]),
                               beleg="SchulG LSA §§ 70, 86a (Änderung in Kraft seit 15.07.2025)", text="Gastschulbeiträge zwischen Kreisen entfallen"))
            posten.append(dict(art="massnahme", real_mio=r(bau_wirkung[ZIEL]), best_mio=r(bau_wirkung[ZIEL]), beleg="Ist 521102 2020–2024: HH2022_HP S. 360–487; " + BAU_BELEG,
                               text="Fester Rahmen für Einzelmaßnahmen am Bau: Durchschnitt 2020–2024 mit 3 % im Jahr statt Trend, Selbstbindung des Kreises"))
        energie = r(pb[p][ZIEL] - pr[p][ZIEL])
        if energie:
            posten.append(dict(art="massnahme", real_mio=0.0, best_mio=energie, beleg=ENERGIE_BELEG,
                               text="Energiemanagement, 10 % weniger Energiekosten bis 2030; dokumentierte Wirkung aus anderen Kommunen, nur Best Case, brutto"))
        x["abweichung_trend"] = dict(
            trend_2032=r(sum(tt.values())),
            trend_rechnung="Plan 2027 der Schulgruppe, danach fünf Jahre linear mit der Ist-Steigung 2020–2025 ohne Sprünge, je Kostengruppe nach dem Anteil am "
                           "Pfad verteilt; Summe aus trend_teile. Nur als Gruppensumme bewerten, weil Unterhaltung 2027 von den Schulen zu 24321 wechselt",
            trend_teile=tt, ist_ohne_personal=rund(ist_p[p]),
            einmaleffekte=[dict(jahr=2025, mio=r(sprung[k]), typ="stufe", beleg=q, text=text) for k, text, q in STUFEN] if zentral else [], posten=posten)
        for v, ziel in (("real_mio", pr), ("best_mio", pb)):
            assert abs(x["abweichung_trend"]["trend_2032"] + sum(q[v] for q in posten if q["art"] != "plan_niveau") - ziel[p][ZIEL]) < 0.001, (p, v)
    assert abs(sum(x["abweichung_trend"]["trend_2032"] for x in pfade.values()) - trend_2032) < 0.005
    ziel_2032 = real[2027] * (1 + ZIELPFAD) ** (ZIEL - 2027)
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
        namen=NAMEN, ursachen_2020_2025=rund(ursachen, 2), schul_it=it | dict(laengere_nutzung=it_nutzung, sachkosten_gesamt=rund(schul_it)),
        einzelmassnahmen=dict(niveau_2024_2027=r(einzel_mittel), mittel_2020_2027=r(einzel_lang), mittel_2020_2024=r(bau_mittel), prioplan=prioplan,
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
        trend_gruppe=dict(trend_2032=r(trend_2032), unbereinigt_2032=r(unbereinigt), methode="linear", teile=rund(trend_teile), sprung=rund(sprung),
                          gruppen={k: rund(v) for k, v in gruppenwerte.items()}, jahrespfad={k: rund(v) for k, v in verlauf.items() if k != "gast"}, ueberleitung_2032=ueberleitung,
                          bau_trend=rund(bau_trend), uebrige_kosten_ist=rund(schnell), rate_uebrige_ab_startjahr=raten,
                          unterhalt_mit_rate_2024_2025=dict(rate=rate(unterhalt[2024], unterhalt[2025], 1), mehr_2032=r(unterhalt_mehr))),
        gegenprobe_unguenstig={n: dict(pfad=rund(v), wachstum_ab_plan_2027=rate(v[2027], v[ZIEL], 5)) for n, v in unguenstig.items()},
        zielpfad_2032=dict(rate_prozent=r(ZIELPFAD * 100, 1), wert=r(ziel_2032), abstand_real=r(real[ZIEL] - ziel_2032), abstand_best=r(best[ZIEL] - ziel_2032)),
        einzelwirkung=einzelwirkung)
    g.speichere(AUS, "D04-SCHULEN", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d04_schulen.py")
    grafik_1(ohne_personal, einzel, b["rueckstellung"], real, verlauf["bau"])
    grafik_2(amtlich, schueler)
    grafik_3(einzel, verlauf["bau"])


# ------------------------------------------------------------------ Grafiken
def grafik_1(op, einzel, rueck, real, rahmen):
    svg = g.Svg("Ohne Einzelmaßnahmen am Bau wächst der Zuschuss stetig, die Spitzen kommen vom Bau",
                "Zuschuss ohne Personal in Mio. EUR, Ist 2020–2025, Plan 2026 und 2027, erwarteter Pfad bis 2032", b=760, h=330)
    jahre = list(range(2020, ZIEL + 1))
    x, y = g.linien(svg, [dict(name="", werte={j: op[j] for j in IST}, farbe=g.TEXT)], jahre, vmin=0, vmax=30, oben=30, unten=280, links=60, rechts=600)
    svg.pfad([(x(j), y(op[j])) for j in range(2025, 2028)], g.IST, 2.2, g.STRICH_PLAN)
    ohne = {j: op[j] - einzel[j] - rueck[j] for j in range(2020, 2028)} | {j: real[j] - rahmen[j] for j in range(START, ZIEL + 1)}
    svg.pfad([(x(j), y(ohne[j])) for j in range(2020, 2026)], "#0c6466", 2.2)
    svg.pfad([(x(j), y(ohne[j])) for j in range(2025, ZIEL + 1)], "#0c6466", 2.2, g.STRICH_PLAN)
    svg.pfad([(x(j), y(real[j])) for j in range(2027, ZIEL + 1)], g.GUT, 2.2)
    svg.text(x(ZIEL) + 6, y(real[ZIEL]) - 2, f"erwartet {g.de(real[ZIEL])}", 11.5, g.TEXT, w=600)
    svg.text(x(ZIEL) + 6, y(ohne[ZIEL]) + 12, f"ohne Bau {g.de(ohne[ZIEL])}", 11.5, g.TEXT)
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


def grafik_3(einzel, rahmen):
    svg = g.Svg("Der Rahmen ab 2028 knüpft an 2020 bis 2024 an, nicht an die Spitze 2027",
                "Einzelmaßnahmen am Bau in Mio. EUR, Ist 2020–2025, Ansatz 2026 und 2027, Rahmen 2028–2032", b=760, h=215)
    oben, unten, links = 30, 165, 60
    g.achse_y(svg, 0, 8, 2, oben, unten, links, 740)
    y = lambda v: unten - v / 8 * (unten - oben)
    for i, j in enumerate(range(2020, ZIEL + 1)):
        v = einzel[j] if j < START else rahmen[j]
        m = links + 28 + i * 52
        farbe = (g.IST,) if j <= 2025 else (g.IST_HELL, g.IST, "4 3") if j < START else (g.GUT,)
        svg.rect(m - 17, y(v), 34, unten - y(v), *farbe)
        svg.text(m, y(v) - 6, g.de(v), 11.5, g.TEXT, "middle", 600)
        svg.text(m, unten + 17, str(j), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 208, [("Ist", g.IST, "flaeche"), ("Ansatz", g.IST_HELL, "flaeche"), ("Rahmen (Durchschnitt 2020–2024, 3 % im Jahr)", g.GUT, "flaeche")])
    svg.schreibe(AUS / "grafiken" / "D04-SCHULEN_3.svg")


if __name__ == "__main__":
    main()
