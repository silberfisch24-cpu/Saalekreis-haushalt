"""Sonderkapitel Teil D „Straßen, Immobilien, Bau und Umwelt“ (54211, 11171, 11172 und elf kleinere Produkte): Daten und Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d09_bau.py

Liest
  - db/haushalt*.sqlite: Zeilen 10, 16, 17, 25 je Produkt, Ist 2018–2025, Ansatz 2026, Plan 2027, Finanzplanung 2028–2030
  - D_einzelanalysen/grundlage/daten/konten_zeitreihe.csv: Konten je Produkt 2020–2030
  - D_einzelanalysen/TH09/daten/D09-BAU_eingaben.csv: Einzelwerte mit Beleg (F), Annahmen (A)
Schreibt
  - TH09/daten/D09-BAU.json und TH09/grafiken/D09-BAU_1.svg … _3.svg

Rechenweg (Mio. EUR des jeweiligen Jahres, ohne Personal, Start Plan 2027)
  Zuschuss = Erhalt + Abschreibungen abzüglich Sonderposten (netto) + Übriges.
  2028–2030 Finanzplanung HH 2027, mit einer Korrektur: der erhöhte Erhaltungsaufwand der Verwaltungsgebäude
  (521102) läuft im Plan aus; er wird ab 2029 auf dem Mittel 2024–2028 (Preisstand 2026) fortgeführt.
  2031 und 2032: Straßenunterhalt = Mittel der Finanzplanung 2028–2030 (Preisstand 2029), Abschreibungen netto wie 2030,
  Übriges +3,5 % im Jahr.
  Maßnahmen, nur Best Case: Energiemanagement 10 % von Strom und Wärme, je ein Drittel ab 2028; Mieten für Gebäude
  zurück auf den Stand 2020 ab 2030, Kosten der Umstufungsverfahren enden 2030.
  Hochbau und kleinere Produkte (KLEIN): Finanzplanung; 2031 und 2032 Kosten ohne Personal und Abschreibungen +3,5 % im Jahr,
  Erträge und Abschreibungen wie 2030. Abfallwirtschaft und duale Systeme (53710, 53711) gelten als haushaltsneutral.
  Erhalt wird in keinem Fall gekürzt. erhalt_ueber_plan weist den Betrag aus, den der Pfad über der Finanzplanung führt.
  Regel B0: Kein Produkt liegt ohne Beleg unter seinem linearen Ist-Trend 2020–2025 (ohne Personal, beide Eckjahre um die Einmaleffekte aus
  D09-BAU_einmaleffekte.csv bereinigt). Je Jahr ab 2028 gilt der höhere Wert aus Finanzplanung und Trend; der Aufschlag steht in
  trendzuschlag, bei den Kreisstraßen wird er dem Unterhalt zugerechnet. Belegte Abweichungen stehen in abweichung_trend.
"""
import csv, math, sqlite3, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

TEIL_D = REPO / "gesamtanalyse" / "D_einzelanalysen"
AUS = TEIL_D / "TH09"
PID = "D09-BAU"
WIRK = range(2028, 2033)
KLEIN = {"55211": "Gewässer", "55411": "Naturschutz", "56151": "Altlasten, Bodenschutz", "56141": "Immissionsschutz", "51111": "Räumliche Planung",
         "52311": "Denkmalschutz", "51151": "Grundstücksneuordnung", "55511": "Land- und Forstwirtschaft", "52211": "Wohnungsbauförderung", "52111": "Bauaufsicht"}
PRODUKTE = {"54211": "Kreisstraßen", "11171": "Immobilienmanagement", "11172": "Hochbaumanagement"} | KLEIN
LILA = "#6b4c9a"
STR = ("522100", "522110", "522120")  # Straßenunterhalt 54211: Unterhaltung, Begleitgrün, Umstufungsverfahren
SONDERPOSTEN = ("453100", "453400")
BETRIEB = {"mieten": "523100", "leasing": "523101", "waerme": "524101", "reinigung": "524102", "strom": "524104",
           "versicherungen": "524107", "fahrzeuge": "525100"}  # Konten 11171


REST_TEXT = {"11171": "Preisanstieg des erhöhten Gebäudeerhalts mit 3,5 % im Jahr (allgemeine Annahme, die Finanzplanung zeigt ihn nicht) abzüglich "
                      "kleiner Abweichungen der Finanzplanung vom Trend"}


def r(x, n=2):
    return None if x is None else round(x + 0.0, n)


def lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def rate(a, b, n):
    return ((b / a) ** (1 / n) - 1) * 100


def zeitreihe(produkt):
    """{(zeile, jahr): (Mio., Beleg)}; Ist aus der Ergebnisspalte, ab 2026 Plan aus HH 2027. Zeile 25 als Zuschuss (positiv)."""
    aus = {}
    for db in sorted((REPO / "db").glob("haushalt*.sqlite")):
        c = sqlite3.connect(db)
        for j, art, z, b, d, s in c.execute(
                "select jahr, art, zeile_nr, betrag_eur, dokument_id, seite from wert where ebene='produkt' "
                "and plan='Ergebnisplan' and zeile_nr in (10,16,17,25) and produkt_nr=?", (produkt,)):
            if art == "Ergebnis" or d == "HH2027_T1":
                aus[z, j] = ((-b if z == 25 else b) / 1e6, f"{d} S. {s}")
        c.close()
    return aus


def konten():
    """{(produkt, konto): {jahr: Mio.}} aus der Datengrundlage Teil D."""
    zeilen = lies(TEIL_D / "grundlage" / "daten" / "konten_zeitreihe.csv")
    aus = {}
    for x in zeilen:
        w = {}
        for sp, v in x.items():
            jahr = "".join(ch for ch in sp if ch.isdigit())[:4]
            if len(jahr) == 4 and jahr.startswith("20") and v not in ("", None):
                w[int(jahr)] = float(v) / 1e6
        ziel = aus.setdefault((x["produkt"], x["konto"]), {})
        for j, v in w.items():
            ziel[j] = ziel.get(j, 0.0) + v
    return aus


def ist_trend(p, ohne, einmal):
    """Linearer Ist-Trend 2020–2025 ohne Personal, um belegte Einmaleffekte bereinigt; Werte bis 2032 und Rechnung.
    mio der Einmaleffekte = Betrag, um den das Ist des Jahres dadurch höher (+) oder niedriger (−) liegt. typ „stufe“ zählt nicht in die
    Steigung, bleibt aber im Niveau: fortgeschrieben wird ab dem Ist 2025 einschließlich Stufe."""
    liste = [dict(typ=x["typ"], jahr=int(x["jahr"]), mio=r(float(x["mio"]), 4), beleg=f"{x['dokument']} S. {x['seite']}", text=x["text"]) for x in einmal if x["produkt"] == p]
    rein = {j: ohne[j] - sum(x["mio"] for x in liste if x["jahr"] == j) for j in range(2020, 2026)}
    a, b = rein[2020], rein[2025]
    stufe = sum(x["mio"] for x in liste if x["typ"] == "stufe")
    werte = {j: linear(a, b, j) + stufe for j in WIRK}
    rechnung = f"linear 2020–2025 ohne Personal, bereinigt: {g.de(b, 2)} + 7 × ({g.de(b, 2)} − {g.de(a, 2)}) / 5".replace("− −", "+ ")
    rechnung += (f" + {g.de(stufe, 2)} (Stufe, bleibt im Niveau)" if stufe else "") + f" = {g.de(werte[2032], 2)}"
    aus = dict(ist_2020=a, ist_2025=b, stufe=stufe, werte=werte, rechnung=rechnung, einmal=liste)
    if not stufe and min(rein.values()) > 0.5:                                      # zur Unsicherheit: Ausgleichsgerade (logarithmisch) derselben Reihe
        lg = {j: math.log(x) for j, x in rein.items()}
        m = sum(lg.values()) / 6
        steigung = sum((j - 2022.5) * (x - m) for j, x in lg.items()) / 17.5
        aus["ausgleich_2032"] = math.exp(m + steigung * 9.5)
    return aus


def linear(a, b, j):
    return b + (b - a) / 5 * (j - 2025)


def abweichung_trend(p, t, pfad, posten):
    """Posten, die den Abstand des Pfads 2032 zum bereinigten Ist-Trend erklären (Mio. EUR, minus = Pfad liegt darunter)."""
    trend = t["werte"][2032]
    rest = {nm: pfad[nm] - trend - sum(x[f"{nm}_mio"] for x in posten) for nm in ("real", "best")}
    if max(abs(x) for x in rest.values()) >= 0.0005:
        posten = posten + [dict(art="fortschreibung", real_mio=rest["real"], best_mio=rest["best"], beleg="", text=REST_TEXT.get(p, "Finanzplanung HH 2027 liegt über dem Trend; nicht einzeln belegt"))]
    return dict(
        trend_2032=r(trend, 3), **({"trend_2032_ausgleichsgerade": r(t["ausgleich_2032"], 3)} if "ausgleich_2032" in t else {}), ist_2020_bereinigt=r(t["ist_2020"], 3), ist_2025_bereinigt=r(t["ist_2025"], 3), trend_rechnung=t["rechnung"],
        vorzeichen="einmaleffekte: Betrag im Ist des Jahres (+ erhöht den Zuschuss); posten: Pfad 2032 minus Trend 2032 (− Pfad liegt niedriger)",
        einmaleffekte=t["einmal"], abstand={nm: r(pfad[nm] - trend, 3) for nm in rest},
        posten=[x | {k: r(x[k], 3) for k in ("real_mio", "best_mio")} for x in posten])


def main():
    e = {}
    for x in lies(AUS / "daten" / f"{PID}_eingaben.csv"):
        e[x["schluessel"]] = float(x["wert"])
    k = 1 + e["kosten_steigerung"] / 100
    zr = {p: zeitreihe(p) for p in PRODUKTE}
    kt = konten()
    kw = lambda p, nrn, j: sum(kt.get((p, n), {}).get(j, 0.0) for n in nrn)
    ohne = {p: {j: zr[p][25, j][0] - zr[p].get((10, j), (0.0, ""))[0] for j in range(2018, 2031) if (25, j) in zr[p]} for p in PRODUKTE}
    su = lambda z, j: sum(zr[p][z, j][0] for p in PRODUKTE)

    # ---- 1 Was den Zuschuss 2020 → 2025 erhöht hat
    str_ist = {j: kw("54211", STR, j) for j in range(2020, 2031)}
    d = lambda p, nrn: kw(p, nrn, 2025) - kw(p, nrn, 2020)
    gruppen = dict(
        strassen_einmalig=str_ist[2025] - str_ist[2024],
        strassen_bis_2024=str_ist[2024] - str_ist[2020],
        gebaeude_erhalt=d("11171", ("521100", "521101", "521102")),
        personal=su(10, 2025) - su(10, 2020),
        gebaeude_betrieb=sum(d("11171", (n,)) for n in BETRIEB.values()),
        umbuchung_land=-d("56151", ("448100",)) - d("55411", ("448100",)) - d("56141", ("448103",)))
    anstieg = su(25, 2025) - su(25, 2020)
    gruppen["uebriges"] = anstieg - sum(gruppen.values())
    bereinigt = anstieg - gruppen["strassen_einmalig"] - gruppen["umbuchung_land"]

    # ---- 2 Pfad ohne Personal
    afa_netto = {j: zr["54211"][16, j][0] - kw("54211", SONDERPOSTEN, j) for j in range(2027, 2031)}
    str_rest = {j: ohne["54211"][j] - str_ist[j] - afa_netto[j] for j in range(2027, 2031)}
    mittel_plan = sum(str_ist[j] for j in (2028, 2029, 2030)) / 3
    str_unterhalt = {j: str_ist[j] if j <= 2030 else mittel_plan * k ** (j - 2029) for j in range(2027, 2033)}
    pf = {p: {} for p in PRODUKTE}
    for j in range(2027, 2033):
        pf["54211"][j] = str_unterhalt[j] + afa_netto[min(j, 2030)] + str_rest[min(j, 2030)] * k ** max(0, j - 2030)
    e102 = {j: kw("11171", ("521102",), j) for j in range(2024, 2031)}
    basis_102 = sum(e102[j] for j in range(2024, 2029)) / 5
    gebaeude = {j: e102[j] if j <= 2028 else basis_102 * k ** (j - 2026) for j in range(2027, 2033)}
    afa_g = {j: zr["11171"][16, j][0] for j in range(2027, 2031)}
    rest_g = {j: ohne["11171"][j] - e102[j] - afa_g[j] for j in range(2027, 2031)}
    for j in range(2027, 2033):
        pf["11171"][j] = gebaeude[j] + afa_g[min(j, 2030)] + rest_g[min(j, 2030)] * k ** max(0, j - 2030)
    for p in ("11172", *KLEIN):
        kosten_30 = sum(zr[p][z, 2030][0] * f for z, f in ((17, 1), (10, -1), (16, -1)))
        for j in range(2027, 2033):
            pf[p][j] = ohne[p][min(j, 2030)] + kosten_30 * (k ** max(0, j - 2030) - 1)

    # Regel B0: ohne Beleg nicht unter dem bereinigten Ist-Trend. Jedes Jahr gilt der höhere Wert aus Finanzplanung und Trend samt belegter Entwicklung.
    einmal = lies(AUS / "daten" / f"{PID}_einmaleffekte.csv")
    # Gebäudeerhalt 521102: einmaliger Sprung 2024 (Stufe). Der Trend hält ihn auf dem Betrag von 2025, der Pfad führt ihn mit Preisanstieg fort.
    trend = {p: ist_trend(p, ohne[p], einmal) for p in PRODUKTE}
    afa_mehr = {j: afa_g[min(j, 2030)] - linear(zr["11171"][16, 2020][0], zr["11171"][16, 2025][0], j) for j in WIRK}
    zuschlag = {p: {j: max(0.0, trend[p]["werte"][j] + (afa_mehr[j] if p == "11171" else 0.0) - pf[p][j]) for j in WIRK} for p in PRODUKTE}
    for p in PRODUKTE:
        for j in WIRK:
            pf[p][j] += zuschlag[p][j]
    str_pfad = {j: str_unterhalt[j] + zuschlag["54211"].get(j, 0.0) for j in str_unterhalt}

    energie = {j: kw("11171", (BETRIEB["strom"], BETRIEB["waerme"]), min(j, 2030)) * k ** max(0, j - 2030) for j in range(2025, 2033)}
    stufe = {2028: 1 / 3, 2029: 2 / 3}
    miete = lambda j: kw("11171", ("523100",), min(j, 2030)) * k ** max(0, j - 2030)
    miete_mehr = kw("11171", ("523100",), 2025) - kw("11171", ("523100",), 2020)
    schritte = {
        "real": {"energie": {j: energie[j] * e["energie_real"] / 100 * stufe.get(j, 1) for j in WIRK},
                 "miete": {j: 0.0 for j in WIRK}, "umstufung": {j: 0.0 for j in WIRK}},
        "best": {"energie": {j: energie[j] * e["energie_best"] / 100 * stufe.get(j, 1) for j in WIRK},
                 "miete": {j: 0.0 if j < e["miete_ab"] else miete_mehr * k ** max(0, j - 2030) for j in WIRK},
                 "umstufung": {j: 0.0 if j <= e["umstufung_ende"] else
                               sum(kw("54211", ("522120",), i) for i in (2028, 2029, 2030)) / 3 * k ** (j - 2029) for j in WIRK}}}
    pfad = {}
    for nm, s in schritte.items():
        pfad[nm] = {p: dict(w) for p, w in pf.items()}
        for j in WIRK:
            pfad[nm]["11171"][j] -= s["energie"][j] + s["miete"][j]
            pfad[nm]["54211"][j] -= s["umstufung"][j]

    afa_plan = afa_g[2027] - linear(zr["11171"][16, 2020][0], zr["11171"][16, 2025][0], 2027)   # schon im Plan 2027 enthalten

    # ---- 3 Posten gegen den bereinigten Ist-Trend (B0)
    massnahme = lambda s, beleg, text: dict(art="massnahme", real_mio=-schritte["real"][s][2032], best_mio=-schritte["best"][s][2032], beleg=beleg, text=text)
    entw = lambda w, beleg, text: dict(art="entwicklung", real_mio=w[2032], best_mio=w[2032], beleg=beleg, text=text)
    posten = {
        "54211": [massnahme("umstufung", "HH2027_T1 S. 103", "Umstufungen abschließen, Kosten der Vorbereitung enden")],
        "11171": [massnahme("energie", "Landesrechnungshof Schleswig-Holstein, Gebäude- und Energiemanagement in den Kommunen, 30.09.2022 S. 5, 13", "Energie steuern"),
                  massnahme("miete", "Landkreis Harz, Konsolidierungskonzept 2026–2034 S. 16–18", "Gemietete Büros zurückgeben"),
                  entw({2032: afa_mehr[2032] - afa_plan}, "HH2027_T1 S. 106, 113, 717",
                       "Abschreibungen steigen nach 2027 stärker als im Trend: Investitionsprogramm der Verwaltungsgebäude (Amtsvorschloss, Domstraße 4, Domplatz 2, "
                       "Blösien). Brutto: höhere Auflösung von Sonderposten ist nicht gegengerechnet"),
                  dict(art="plan_niveau", real_mio=afa_plan, best_mio=afa_plan, beleg="HH2027_T1 S. 717",
                       text="Abschreibungen: Plan 2027 liegt schon über dem Trend 2027; zählt nicht als Abweichung")]}

    pfade = {}
    for p in PRODUKTE:
        pers, beleg = zr[p][10, 2027]
        o = {nm: pfad[nm][p] for nm in ("real", "best")}
        pfade[p] = dict(
            personal_2027=r(pers, 4), personal_beleg=beleg,
            ohne_personal={nm: {j: r(y, 4) for j, y in w.items()} for nm, w in o.items()},
            mit_personal={nm: {j: r(y + pers * k ** (j - 2027), 4) for j, y in w.items()} for nm, w in o.items()},
            wachstum_ohne_personal={nm: r(rate(w[2027], w[2032], 5), 1) if w[2027] > 0.1 else None for nm, w in o.items()},
            abweichung_trend=abweichung_trend(p, trend[p], {nm: w[2032] for nm, w in o.items()}, posten.get(p, [])))

    def wachstum(name, nummern):
        s = {nm: {j: sum(pfad[nm][p][j] for p in nummern) for j in range(2027, 2033)} for nm in ("real", "best")}
        st = s["real"][2027]
        ziel = {j: st * (1 + e["zielpfad"] / 100) ** (j - 2027) for j in range(2027, 2033)}
        reserve = {nm: {j: r(ziel[j] - s[nm][j]) for j in WIRK} for nm in s}
        o = {j: sum(ohne[p][j] for p in nummern) for j in range(2020, 2031)}
        return dict(name=name, produkte=nummern, zaehlt_im_querschnitt_personal=False, bezug="ohne Personal, Start Plan 2027",
                    zuschuss_2020=r(o[2020], 3), zuschuss_2025=r(o[2025], 3), ansatz_2026=r(o[2026], 3), plan_2027=r(st, 3), plan_2030=r(o[2030], 3),
                    wachstum_2020_2025=r(rate(o[2020], o[2025], 5), 1), finanzplan_2027_2030=r(rate(st, o[2030], 3), 1),
                    erreichbar_ab_2027={nm: r(rate(st, w[2032], 5), 1) for nm, w in s.items()},
                    wachstum_ab_ansatz_2026={nm: r(rate(o[2026], w[2032], 6), 1) for nm, w in s.items()},
                    pfad={nm: {j: r(y, 3) for j, y in w.items()} for nm, w in s.items()},
                    zuschuss_2032={nm: r(w[2032], 3) for nm, w in s.items()}, zielpfad={j: r(y, 3) for j, y in ziel.items()}, zielpfad_2032=r(ziel[2032], 3),
                    reserve_jahr=reserve, reserve_2032={nm: w[2032] for nm, w in reserve.items()})
    erreichbar = {"STRASSEN": wachstum("Kreisstraßen", ["54211"]), "IMMOBILIEN": wachstum("Immobilien, Hochbau", ["11171", "11172"]),
                  "ZUSAMMEN": wachstum("Kreisstraßen, Immobilien und Hochbau", ["54211", "11171", "11172"])}
    # Bau und Umwelt: Gebühren übersteigen die Kosten ohne Personal, deshalb nur Beträge, kein Wachstum in Prozent
    klein = {j: r(sum(pf[p][j] for p in KLEIN), 3) for j in range(2027, 2033)}
    aus_s = lambda s: {n: {j: r(x, 3) for j, x in w.items()} for n, w in s.items()}
    daten = dict(
        titel="Straßen, Immobilien, Bau und Umwelt", status="vorläufig", eingaben=e,
        grundrechnung=dict(kosten_2020_v=r(su(17, 2020), 6), kosten_2025=r(su(17, 2025), 6), zuschuss_2020_v=r(su(25, 2020), 6), zuschuss_2025=r(su(25, 2025), 6)),
        zeitreihe={p: {f"zeile_{z}": {j: r(zr[p][z, j][0], 3) for j in range(2018, 2031) if (z, j) in zr[p]} for z in (10, 16, 17, 25)}
                   | {"belege": {j: zr[p][25, j][1] for j in range(2018, 2031) if (25, j) in zr[p]}} for p in PRODUKTE},
        zerlegung=dict(anstieg=r(anstieg, 3), bereinigt=r(bereinigt, 3), gruppen={n: r(x, 3) for n, x in gruppen.items()},
                       gebaeude_betrieb={n: dict(ist_2020=r(kw("11171", (c,), 2020), 3), ist_2025=r(kw("11171", (c,), 2025), 3), plan_2027=r(kw("11171", (c,), 2027), 3)) for n, c in BETRIEB.items()}),
        strassenunterhalt=dict(ist_plan={j: r(x, 3) for j, x in str_ist.items()}, pfad={j: r(x, 3) for j, x in str_pfad.items()}, ohne_trendzuschlag={j: r(x, 3) for j, x in str_unterhalt.items()},
                               mittel_2020_2024=r(sum(str_ist[j] for j in range(2020, 2025)) / 5, 3), mittel_2020_2025=r(sum(str_ist[j] for j in range(2020, 2026)) / 6, 3),
                               mittel_2020_2025_preis_2029=r(sum(str_ist[j] * k ** (2029 - j) for j in range(2020, 2026)) / 6, 3), mittel_2028_2030=r(mittel_plan, 3),
                               je_km_eur={j: r(x * 1e6 / e["netz_km"], 0) for j, x in str_ist.items()},
                               vertrag_je_km_2027=r(e["vertrag_2027"] * 1e3 / e["netz_km"], 0), vertrag_anteil_2027=r(e["vertrag_2027"] / 1e3 / str_ist[2027] * 100, 0),
                               vertrag_wachstum_2017_2027=r(rate(e["vertrag_2017"], e["vertrag_2027"], 10), 1),
                               vertrag_wachstum_2022_2027=r(rate(e["vertrag_2022"], e["vertrag_2027"], 5), 1),
                               vertrag_wachstum_2027_2030=r(rate(e["vertrag_2027"], e["vertrag_2030"], 3), 1),
                               zehn_km_vertrag_2032=r(e["vertrag_2030"] / 1e3 * k ** 2 / e["netz_km"] * 10, 3)),
        gebaeudeerhalt=dict(ist_plan_521102={j: r(x, 3) for j, x in e102.items()}, pfad={j: r(x, 3) for j, x in gebaeude.items()}, mittel_2024_2028=r(basis_102, 3),
                            mehr_als_plan={j: r(gebaeude[j] - e102[j], 3) for j in (2029, 2030)}),
        energie={j: r(x, 3) for j, x in energie.items()}, miete_mehr_2020_2025=r(miete_mehr, 3), miete={j: r(miete(j), 3) for j in range(2025, 2033)},
        landesmittel_kreisstrassen_2020_2025=[r(e["landesmittel_2020"] / 1e3, 3), r(e["landesmittel_2025"] / 1e3, 3)],
        ohne_massnahmen={p: {j: r(x, 4) for j, x in w.items()} for p, w in pf.items()},
        schritte_real=aus_s(schritte["real"]), schritte_best=aus_s(schritte["best"]),
        wirkung_bezug="Mio. EUR des jeweiligen Jahres gegen den Pfad ohne Maßnahmen (Finanzplanung HH 2027 mit fortgeführtem Gebäudeerhalt, mindestens bereinigter Ist-Trend)",
        produkte={"54211": {f"wirkung_{nm}": {j: r(s["umstufung"][j], 3) for j in WIRK} for nm, s in schritte.items()},
                  "11171": {f"wirkung_{nm}": {j: r(s["energie"][j] + s["miete"][j], 3) for j in WIRK} for nm, s in schritte.items()}},
        trendzuschlag={p: {j: r(x, 3) for j, x in w.items()} for p, w in zuschlag.items() if max(w.values()) >= 0.0005},
        pfad_zuschussbedarf=pfade, erreichbares_wachstum=erreichbar,
        bau_umwelt_ohne_personal=klein,
        erhalt_ueber_plan={j: r(gebaeude[j] - (e102[j] if j <= 2030 else e102[2030] * k ** (j - 2030)), 3) for j in range(2028, 2033)})
    g.speichere(AUS, PID, daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d09_bau.py")
    grafik_pfade(erreichbar, {"STRASSEN": ohne["54211"], "IMMOBILIEN": {j: ohne["11171"][j] + ohne["11172"][j] for j in range(2018, 2031)}})
    grafik_zerlegung(su(25, 2020), su(25, 2025), gruppen)
    grafik_unterhalt(str_pfad, str_ist)


# ------------------------------------------------------------------ Grafiken
def grafik_pfade(er, ohne):
    svg = g.Svg("Beide Bereiche starten 2027 niedrig; wer die Substanz erhält, liegt bei den Straßen über dem Zielpfad",
                "Zuschuss ohne Personal, Ist 2018–2025, Plan 2026–2030, erreichbarer Pfad 2028–2032 und Zielpfad 3,5 % ab Plan 2027", b=760, h=350)
    for i, (s, name) in enumerate((("STRASSEN", "Kreisstraßen"), ("IMMOBILIEN", "Immobilien und Hochbau"))):
        v, x = er[s], ohne[s]
        li, re_ = 50 + i * 375, 300 + i * 375
        y = g.achse_y(svg, 0, 14, 2, 50, 290, li, re_, "" if i else "Mio. EUR")
        px = lambda j: li + 8 + (j - 2018) / 14 * (re_ - li - 16)
        svg.text(li, 18, name, 14, g.TEXT, w=600)
        svg.pfad([(px(j), y(v["zielpfad"][j])) for j in range(2027, 2033)], LILA, 2, "6 3")
        svg.pfad([(px(j), y(x[j])) for j in range(2018, 2026)], g.TEXT, 2.5)
        svg.pfad([(px(j), y(x[j])) for j in range(2025, 2031)], g.IST, 2.2, g.STRICH_PLAN)
        for q, d in (("real", None), ("best", "2 2")):
            svg.pfad([(px(j), y(v["pfad"][q][j])) for j in range(2027, 2033)], g.GUT, 2.4, d)
        letzte = -99
        for w, t, f in sorted([(v["pfad"]["real"][2032], f"real. {g.de(v['pfad']['real'][2032])}", g.GUT), (v["pfad"]["best"][2032], f"Best {g.de(v['pfad']['best'][2032])}", g.GUT),
                               (v["zielpfad"][2032], f"Ziel {g.de(v['zielpfad'][2032])}", LILA)], reverse=True):
            letzte = max(y(w) + 4, letzte + 13)
            svg.text(re_ - 4, letzte, t, 11, f, w=600)
        svg.text(px(2025), y(x[2025]) + (18 if i else -9), g.de(x[2025]), 11, g.TEXT, "end", 600)
        svg.text(px(2027), y(x[2027]) + 18, g.de(x[2027]), 11, g.IST, "middle", 600)
        for j in (2018, 2020, 2025, 2027, 2030, 2032):
            svg.text(px(j), 306, str(j), 10.5, g.TEXT, "middle")
    g.legende(svg, 20, 338, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"), ("erreichbar: realistisch, gepunktet Best Case", g.GUT, "linie"), ("Zielpfad 3,5 %", LILA, "linie_plan")])
    svg.schreibe(AUS / "grafiken" / f"{PID}_1.svg")


def grafik_zerlegung(a, b, z):
    svg = g.Svg("Knapp die Hälfte des Anstiegs seit 2020 ist die Spitze 2025: 16 Straßendecken und mehr Verkehrssicherung in einem Jahr",
                "Zuschuss der 13 Produkte ohne Abfallwirtschaft 2020 und 2025, Veränderung nach Ursache", b=760, h=330)
    y = g.achse_y(svg, 0, 28, 4, 40, 270, 60, 740)
    schritte = [("Zuschuss", "2020 (v)", a, None), ("Straßen:", "Spitze 2025", z["strassen_einmalig"], g.IST_HELL), ("Straßen:", "bis 2024", z["strassen_bis_2024"], g.SCHLECHT),
                ("Personal", "", z["personal"], LILA), ("Erhalt", "Gebäude", z["gebaeude_erhalt"], g.SCHLECHT), ("Betrieb", "Gebäude", z["gebaeude_betrieb"], g.SCHLECHT),
                ("Land:", "Umbuchung", z["umbuchung_land"], g.IST_HELL), ("Übriges", "", z["uebriges"], g.RASTER), ("Zuschuss", "2025", b, None)]
    stand, bw = 0.0, 680 / len(schritte)
    for i, (n, m, v, f) in enumerate(schritte):
        x = 66 + i * bw
        von, bis = (0.0, v) if f is None else (stand, stand + v)
        svg.rect(x, y(max(von, bis)), bw * 0.72, abs(y(von) - y(bis)), f or g.IST)
        svg.text(x + bw * 0.36, y(max(von, bis)) - 6, g.de(v, vz=f is not None), 12, g.TEXT, "middle", 600)
        stand = bis
        svg.text(x + bw * 0.36, 288, n, 11, g.TEXT, "middle")
        svg.text(x + bw * 0.36, 301, m, 11, g.TEXT, "middle")
    g.legende(svg, 60, 322, [("einmalig oder Umbuchung", g.IST_HELL, "flaeche"), ("höheres Niveau", g.SCHLECHT, "flaeche"), ("Personal (Querschnitt)", LILA, "flaeche")])
    svg.schreibe(AUS / "grafiken" / f"{PID}_2.svg")


def grafik_unterhalt(pfad, ist):
    svg = g.Svg("Nach dem Nachholen 2025 fällt der Straßenunterhalt 2027 unter das übliche Maß; danach rechnet der Pfad mit dem Trend",
                "Unterhaltung der Kreisstraßen 2020–2032: Ist, Plan, Fortschreibung", b=760, h=280)
    werte = {j: ist[j] for j in range(2020, 2028)} | {j: pfad[j] for j in range(2028, 2033)}
    y = g.achse_y(svg, 0, 12, 2, 40, 230, 60, 740)
    bw = 680 / len(werte)
    for i, (j, v) in enumerate(werte.items()):
        x = 68 + i * bw
        if j <= 2025:
            svg.rect(x, y(v), bw * 0.7, y(0) - y(v), g.IST)
        else:
            plan = ist.get(j, 0.0)
            svg.rect(x, y(plan), bw * 0.7, y(0) - y(plan), g.IST_HELL, g.IST, "3 2") if plan else None
            svg.rect(x, y(v), bw * 0.7, y(plan) - y(v), g.GUT_ZUSATZ, g.GUT, "3 2") if v - plan > 0.005 else None
        svg.text(x + bw * 0.35, y(v) - 6, g.de(v), 12, g.TEXT, "middle", 600)
        svg.text(x + bw * 0.35, 248, str(j), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 270, [("Ist", g.IST, "flaeche"), ("Plan HH 2027", g.IST_HELL, "flaeche"), ("im Pfad des Kapitels: mindestens Trend 2020–2025", g.GUT_ZUSATZ, "flaeche")])
    svg.schreibe(AUS / "grafiken" / f"{PID}_3.svg")


if __name__ == "__main__":
    main()
