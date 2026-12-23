"""Sonderkapitel Teil D „ÖPNV und Schülerbeförderung“ (Produkte 54711 und 24111): Daten und Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d06_oepnv.py

Liest
  - db/haushalt*.sqlite: Zeile 17 und 25 je Produkt, Ist 2018–2025, Ansatz 2026, Plan 2027, Finanzplanung 2028–2030;
    Konten der Verkehrsunternehmen, der Landesmittel und der Schülerbeförderung (HH2027_T1)
  - D_einzelanalysen/grundlage/eingabe/oepnv_zahlungen.csv und pnvg_guv.csv (Zahlungen, Kosten der PNVG)
  - D_einzelanalysen/TH06/daten/D06-OEPNV_eingaben.csv: Einzelwerte mit Beleg (F), Annahmen (A)
Schreibt
  - TH06/daten/D06-OEPNV.json und TH06/grafiken/D06-OEPNV_1.svg … _4.svg

Rechenweg (Mio. EUR des jeweiligen Jahres)
  Zuschuss ÖPNV = Zahlungen an OBS, PNVG, HAVAG − Landesmittel §§ 8, 9 ÖPNVG + übriger Zuschuss des Produkts.
  Regel B0: Ein Pfad liegt nur mit Beleg unter dem Ist-Trend. Die Finanzplanung des Kreises allein ist kein Beleg.
  Trendmethode TH 06: Jahresrate aus Ist 2020 und Ist 2025 ohne Personal, fortgeschrieben ab Plan 2027. Ausnahme von „Gruppe nur im selben
    Teilhaushalt“: ÖPNV (TH 06) und Schülerbeförderung (TH 04) werden zusammen gerechnet, weil das Deutschlandticket seit 2023 Kosten von
    der Schülerbeförderung zum ÖPNV verschiebt (JA 2023 S. 61, JA 2024 S. 65, 74; Richtung belegt, Höhe nicht).
    Stufen (StadtLand+ und S 11, mehr Vertragskilometer und weggefallene Landesmittel Linie 5, Linie 708) werden vor der Rate abgezogen.
    Einmalig im Ist 2025 steckt die Endabrechnung der OBS für 2024; sie wird ebenso abgezogen.
    Die Einzelraten beider Produkte stehen nur als Risiko daneben.
  Die Neuvergabe der Schülerbeförderung erklärt nur, warum der Plan 2027 über dem Trend aus dem Ist liegt (Posten plan_niveau, zählt nicht).
  Pfad = Trend − Maßnahme „Zahlung an die PNVG nach geprüftem Bedarf“: realistisch 9,5 Mio. in 2028 laut Wirtschaftsplan der PNVG, danach mit der
    Rate des Trends; Best Case 9,5 Mio. bis 2031.
  Rückverteilung auf die beiden Teilhaushalte nach dem Anteil am Plan 2027. Bewertet wird die Summe ohne Personal.
  Schwach genutzte Fahrten, freigestellter Verkehr, StadtLand+/S 11 und Linie 5 sind offen und nicht angesetzt (nur Größenordnung).
  Personal steigt in der Fassung mit Personal um 3,5 % im Jahr. Zielpfad = Plan 2027 mal 3,5 % im Jahr.
"""
import csv, math, sqlite3, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

TEIL_D = REPO / "gesamtanalyse" / "D_einzelanalysen"
AUS = TEIL_D / "TH06"
EIN = TEIL_D / "grundlage" / "eingabe"
PID = "D06-OEPNV"
WIRK = range(2028, 2033)


def r(x, n=2):
    return None if x is None else round(x + 0.0, n)


def lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def rate(a, b, n):
    return ((b / a) ** (1 / n) - 1) * 100


# ------------------------------------------------------------------ Datenbank
def zeitreihe(produkt):
    """{(zeile, jahr): (Mio., Beleg)}; Ist aus der Ergebnisspalte, ab 2026 Plan aus HH 2027."""
    aus = {}
    for db in sorted((REPO / "db").glob("haushalt*.sqlite")):
        c = sqlite3.connect(db)
        for j, art, z, b, d, s in c.execute(
                "select jahr, art, zeile_nr, betrag_eur, dokument_id, seite from wert where ebene='produkt' "
                "and plan='Ergebnisplan' and zeile_nr in (17,25) and produkt_nr=?", (produkt,)):
            if art == "Ergebnis" or d == "HH2027_T1":
                aus[z, j] = ((b if z == 17 else -b) / 1e6, f"{d} S. {s}")
        c.close()
    return aus


def personal(produkt, jahr):
    """(Mio., Beleg) Personalaufwendungen (Zeile 10): Plan 2027 aus HH 2027, sonst Ist."""
    for db in sorted((REPO / "db").glob("haushalt*.sqlite")):
        c = sqlite3.connect(db)
        z = c.execute("select betrag_eur, dokument_id, seite from wert where ebene='produkt' and plan='Ergebnisplan' and zeile_nr=10 "
                      "and produkt_nr=? and jahr=? and (art='Ergebnis' or (jahr=2027 and dokument_id='HH2027_T1'))", (produkt, jahr)).fetchone()
        c.close()
        if z:
            return z[0] / 1e6, f"{z[1]} S. {z[2]}"
    raise SystemExit(f"Personal {produkt} {jahr} fehlt")


def konto(produkt, nr):
    """{jahr: Mio.} 2025–2030 aus HH 2027."""
    c = sqlite3.connect(REPO / "db" / "haushalt.sqlite")
    aus = {j: b / 1e6 for j, b in c.execute(
        "select jahr, sum(betrag_eur) from wert where dokument_id='HH2027_T1' and produkt_nr=? and sachkonto like ? "
        "and plan='Ergebnisplan' group by jahr", (produkt, nr + "%"))}
    c.close()
    if not aus:
        raise SystemExit(f"Konto {produkt}.{nr} nicht gefunden")
    return aus


def bez_fag():
    c = sqlite3.connect(REPO / "db" / "haushalt.sqlite")
    aus = {j: b / 1e6 for j, b in c.execute(
        "select jahr, betrag_eur from wert where dokument_id='HH2027_T1' and sachkonto like '411105%'")}
    c.close()
    return aus


# ------------------------------------------------------------------ Rechnung
def main():
    e = {x["schluessel"]: float(x["wert"]) for x in lies(AUS / "daten" / f"{PID}_eingaben.csv")}
    k = 1 + e["kosten_steigerung"] / 100
    zahl = {}
    for x in lies(EIN / "oepnv_zahlungen.csv"):
        kurz = x["unternehmen"].split(" ")[0]
        zahl[kurz, int(x["jahr"])] = (float(x["zahlung_teur"]) / 1e3, float(x["kreisanteil_teur"]) / 1e3)
    UN = ("OBS", "PNVG", "HAVAG")
    summe = lambda j, i: sum(zahl[u, j][i] for u in UN)
    oe, sb = zeitreihe("54711"), zeitreihe("24111")

    # ---- 1 Zerlegung 2021 → 2025
    km_effekt = (e["linie5_km_neu"] - e["linie5_km_alt"]) * zahl["HAVAG", 2024][0] / e["linie5_km_alt"]
    eigen = {"OBS": e["stadtland_obs"] / 1e3, "PNVG": (e["stadtland_pnvg"] + e["s11"]) / 1e3, "HAVAG": km_effekt}
    d_zahl = {u: zahl[u, 2025][0] - zahl[u, 2021][0] for u in UN}
    uebrig = {u: d_zahl[u] - eigen[u] for u in UN}
    land = {j: summe(j, 0) - summe(j, 1) for j in (2021, 2022, 2023, 2024, 2025, 2026, 2027)}
    guv = {x["posten"]: x for x in lies(EIN / "pnvg_guv.csv")}
    p21, p25 = float(guv["Personal"]["ist_2021"]), float(guv["Personal"]["ist_2025"])
    kopf21, kopf25 = p21 / e["mitarbeiter_2021"], p25 / e["mitarbeiter_2025"]
    ueberschuss = [float(guv["Jahresergebnis"][f"ist_{j}"]) for j in (2023, 2024, 2025)]
    zerlegung = dict(
        kreisanteil_2021=r(summe(2021, 1), 3), kreisanteil_2025=r(summe(2025, 1), 3), kreisanteil_2027=r(summe(2027, 1), 3),
        anstieg=r(summe(2025, 1) - summe(2021, 1), 3), zahlung_anstieg=r(sum(d_zahl.values()), 3),
        eigene_entscheidungen={u: r(v, 3) for u, v in eigen.items()}, eigene_summe=r(sum(eigen.values()), 3),
        eigene_stadtland_s11=r((e["stadtland_obs"] + e["stadtland_pnvg"] + e["s11"]) / 1e3, 3),
        weitergereicht={u: r(v, 3) for u, v in uebrig.items()}, weitergereicht_summe=r(sum(uebrig.values()), 3),
        weitergereicht_prozent={u: r(uebrig[u] / zahl[u, 2021][0] * 100, 0) for u in UN},
        zahlung_prozent={u: r(d_zahl[u] / zahl[u, 2021][0] * 100, 0) for u in UN},
        land_mehr=r(land[2025] - land[2021], 3), eigene_anteil_prozent=r(sum(eigen.values()) / sum(d_zahl.values()) * 100, 0),
        landesanteil_prozent={j: r(land[j] / summe(j, 0) * 100, 0) for j in land},
        kreis_wenn_landesanteil_gleich=r(summe(2025, 0) * (1 - land[2021] / summe(2021, 0)), 2),
        pnvg=dict(personal_je_kopf_2021_teur=r(kopf21, 1), personal_je_kopf_2025_teur=r(kopf25, 1),
                  personal_je_kopf_prozent=r((kopf25 / kopf21 - 1) * 100, 0),
                  personal_preis=r(e["mitarbeiter_2025"] * (kopf25 - kopf21) / 1e3, 2),
                  personal_menge=r((e["mitarbeiter_2025"] - e["mitarbeiter_2021"]) * kopf21 / 1e3, 2),
                  ueberschuesse_2023_2025=r(sum(ueberschuss) / 1e3, 2),
                  ergebnis_verbesserung=r((ueberschuss[2] - float(guv["Jahresergebnis"]["ist_2021"])) / 1e3, 2)),
        land_ueberplan_teur={j: e[f"par8_mehr_{j}"] for j in (2022, 2023, 2024)})
    if abs(sum(eigen.values()) + sum(uebrig.values()) - (land[2025] - land[2021]) - zerlegung["anstieg"]) > 0.002:
        raise SystemExit("Zerlegung geht nicht auf")

    # ---- 2 Erreichbarer Pfad ÖPNV
    ur = {j: oe[25, j][0] - summe(j, 1) for j in (2025, 2026, 2027)}
    l07, netz = konto("54711", "414107"), konto("54711", "531207")
    faktor = netz[2030] / netz[2027]
    landesnetz_2027 = e["landesnetz_2027"] / 1e3
    land_plus = (l07[2030] - l07[2027] - landesnetz_2027 * (faktor - 1)) / 3
    h_auf, h_land = konto("54711", "531602"), konto("54711", "414114")
    havag = {j: h_auf[j] - h_land.get(j, 0) for j in (2028, 2029, 2030)}
    linien_2025 = (e["stadtland_obs"] + e["stadtland_pnvg"] + e["s11"]) / 1e3
    v = e["vermeidbar"] / 100

    # Ist-Trend beider Produkte zusammen, ohne Personal (Regel B0: Jahresrate 2020–2025, Stufen vor der Rate abgezogen)
    REIHEN = {"54711": oe, "24111": sb}
    ohne = {p: {j: x[25, j][0] - personal(p, j)[0] for j in (*range(2020, 2026), 2027)} for p, x in REIHEN.items()}
    ges = {j: sum(ohne[p][j] for p in REIHEN) for j in ohne["54711"]}
    stufe_land5, stufe_708 = e["linie5_land_weg"] / 1e3, e["linie708_rest"] / (e["linie708_anteil"] / 100) / 1e3
    stufen = linien_2025 + km_effekt + stufe_land5 + stufe_708
    einmalig = e["obs_endabrechnung_2024"] / 1e3
    niveau = ges[2025] - einmalig
    q = ((niveau - stufen) / ges[2020]) ** (1 / 5)
    trend_ist = {j: niveau * q ** (j - 2025) for j in (2025, 2026, 2027)}
    trend = {j: ges[2027] * q ** (j - 2027) for j in range(2027, 2033)}

    # Nur Erklärung des Niveaus: Der Plan 2027 der Schülerbeförderung liegt nach der Neuvergabe über dem Wert, den der Trend aus dem Ist für sie enthält
    neuvergabe = ohne["24111"][2027] - ohne["24111"][2025] * q ** 2

    # Maßnahme: Zahlung an die PNVG nach dem Bedarf laut ihrem Wirtschaftsplan statt mit der Rate des Trends
    pnvg27, wp = zahl["PNVG", 2027][0], e["pnvg_wp_2028"] / 1e3
    pnvg_trend = {j: pnvg27 * q ** (j - 2027) for j in WIRK}
    pnvg = {"real": {j: wp * q ** (j - 2028) for j in WIRK}, "best": {j: wp * q ** max(0, j - 2031) for j in WIRK}}
    bedarf = {nm: {j: pnvg_trend[j] - w[j] for j in WIRK} for nm, w in pnvg.items()}
    pfad = {nm: {2027: ges[2027]} | {j: trend[j] - bedarf[nm][j] for j in WIRK} for nm in ("real", "best")}
    ziel = {j: ges[2027] * (1 + e["zielpfad"] / 100) ** (j - 2027) for j in range(2027, 2033)}

    # Unsicherheit (nur Risikoband): Einzelraten je Produkt, gleicher Betrag je Jahr und logarithmische Ausgleichsgerade
    je_niveau = {p: ohne[p][2025] - (einmalig if p == "54711" else 0) for p in REIHEN}
    je_rate = {p: ((je_niveau[p] - (stufen if p == "54711" else 0)) / ohne[p][2020]) ** (1 / 5) for p in REIHEN}
    je_trend = {p: {j: ohne[p][2027] * je_rate[p] ** (j - 2027) for j in range(2027, 2033)} for p in REIHEN}
    abzug = {j: (stufe_land5 if j >= 2022 else 0) + (stufe_708 if j >= 2024 else 0) for j in range(2020, 2025)} | {2025: stufen + einmalig}
    lg = {j: math.log(ges[j] - abzug[j]) for j in range(2020, 2026)}
    steigung = sum((j - 2022.5) * w for j, w in lg.items()) / sum((j - 2022.5) ** 2 for j in lg)
    unsicherheit = dict(
        rate_je_produkt_prozent={p: r((x - 1) * 100, 1) for p, x in je_rate.items()},
        trend_2032=dict(je_produkt=r(sum(w[2032] for w in je_trend.values())),
                        linear=r(ges[2027] + (niveau - stufen - ges[2020])),
                        ausgleichsgerade=r(ges[2027] * math.exp(steigung) ** 5)))
    summe_je = sum(w[2032] for w in je_trend.values())
    risiko_einzelraten = dict(
        rate_prozent={p: r((x - 1) * 100, 1) for p, x in je_rate.items()}, trend={p: {j: r(w, 3) for j, w in x.items()} for p, x in je_trend.items()},
        summe_2032=r(summe_je, 3), mehr_als_gruppentrend_2032=r(summe_je - trend[2032], 3),
        hinweis="nur Risikoband; die Höhe der Verschiebung durch das Deutschlandticket ist nicht belegt")
    nur_kosten = {j: summe(2027, 0) * k ** (j - 2027) - (land[2027] + land_plus * (j - 2027)) + ur[2027] * k ** (j - 2027) for j in WIRK}

    # ---- 3 Schülerbeförderung
    t25, t27 = (e["schueler_ticket"] * e[f"ticket_{j}"] / 1e6 for j in (2025, 2027))
    bk, pf = konto("24111", "542901"), konto("24111", "542902")
    schaetz = {}
    for monate in (10, 12):
        a, b = bk[2025] - t25 * monate, bk[2027] - t27 * monate
        schaetz[monate] = dict(ticket_2025=r(t25 * monate), ticket_2027=r(t27 * monate), frei_2025=r(a), frei_2027=r(b),
                               frei_anstieg=r(b - a), frei_anteil_am_anstieg_prozent=r((b - a) / (bk[2027] - bk[2025]) * 100, 0),
                               frei_anstieg_prozent=r((b / a - 1) * 100, 0))
    frei27 = sum(bk[2027] - t27 * m for m in (10, 12)) / 2

    # ---- 4 Kennzahlen je Produkt und zusammen (mit Personal, nur Ist und Plan)
    def kennzahlen(x):
        i20, i25, p27 = (x[25, j][0] for j in (2020, 2025, 2027))
        return dict(ist_2020=r(i20), ist_2025=r(i25), ansatz_2026=r(x[25, 2026][0]), plan_2027=r(p27),
                    trend_2020_2025_prozent=r(rate(i20, i25, 5), 1), plan_2025_2027_prozent=r(rate(i25, p27, 2), 1),
                    finanzplan={j: r(x[25, j][0]) for j in (2028, 2029, 2030)})
    zus = {f"{z}": {j: (oe[z, j][0] + sb[z, j][0], "") for j in (2020, 2025, 2026, 2027, 2028, 2029, 2030)} for z in (17, 25)}
    v_oe, v_sb, v_ges = kennzahlen(oe), kennzahlen(sb), kennzahlen({(25, j): x for j, x in zus["25"].items()})

    # ---- 5 Bindung im Verlauf (Zahlungen laut Plan 2027, ohne Kostensteigerung)
    bindung = {}
    for j in range(2027, 2033):
        lin = linien_2025 * k ** 2
        l_o, l_p = lin * e["stadtland_obs"] / (linien_2025 * 1e3), lin * (e["stadtland_pnvg"] + e["s11"]) / (linien_2025 * 1e3)
        alt = 1 if j < 2029 else (4 / 12 if j == 2029 else 0)
        nord, sued = zahl["OBS", 2027][0] - l_o, zahl["PNVG", 2027][0] - l_p
        bindung[j] = dict(linie5=r(zahl["HAVAG", 2027][0]), bus_sued_vertrag=r(sued * alt), bus_nord_haushaltsplan=r(nord * alt),
                          linien_entscheidbar=r(lin), bus_neu_ab_mai_2029=r((nord + sued) * (1 - alt)))

    # ---- 6 Linie 5
    h25 = zahl["HAVAG", 2025][0]
    bus25 = zahl["OBS", 2025][0] + zahl["PNVG", 2025][0]
    fg_bus = e["bus_regional_fahrgaeste"] + e["bus_stadt_fahrgaeste"]
    linie5 = dict(
        zahlung={j: r(zahl["HAVAG", j][0], 3) for j in range(2021, 2028)} | {j: r(x, 3) for j, x in havag.items()},
        kreisanteil={j: r(zahl["HAVAG", j][1], 3) for j in range(2021, 2028)},
        je_km_2024=r(zahl["HAVAG", 2024][0] * 1e6 / e["linie5_km_alt"]), je_km_2025=r(h25 * 1e6 / e["linie5_km_neu"]),
        km_mehr_prozent=r((e["linie5_km_neu"] / e["linie5_km_alt"] - 1) * 100, 1),
        anstieg_2025=r(h25 - zahl["HAVAG", 2024][0], 3), davon_km=r(km_effekt, 3), davon_preis=r(h25 - zahl["HAVAG", 2024][0] - km_effekt, 3),
        zahlung_2024_je_fahrgast=r(zahl["HAVAG", 2024][0] * 1e6 / e["linie5_fahrgaeste"]),
        bus_2024_je_fahrgast=r((zahl["OBS", 2024][0] + zahl["PNVG", 2024][0]) * 1e6 / fg_bus),
        fahrgaeste_je_km=r(e["linie5_fahrgaeste"] / e["linie5_km_alt"], 1),
        hoechstens_25_prozent=r(zahl["HAVAG", 2027][0] * k ** 5 * e["linie5_aenderung_max"] / 100 * v),
        zehn_prozent_2032=r(zahl["HAVAG", 2027][0] * k ** 5 * e["offen_linie5"] / 100 * v))

    # Geprüfter Vergleich ÖPNV und Schülerbeförderung zusammen (mit Personal), Eigenanteil Linie 5 zum Einordnen;
    # nur Vergleich, geht nicht in die Pfade ein
    with open(REPO / "analysen/vergleichskreise/auswertung/ergebnis.csv", encoding="utf-8", newline="") as f:
        summe_kreise = {z["kreis"]: float(z["eur_je_einwohner"]) for z in csv.DictReader(f, delimiter=";") if z["code"] == "OEPNV_SBEF"}
    linie5_je_ew = e["sk_linie5_kreis_2026"] * 1e3 / e["ew_saalekreis"]
    kreisvergleich = dict(
        zuschuss_je_einwohner_ansatz_2026=summe_kreise,
        saalekreis_linie5_je_einwohner=r(linie5_je_ew, 1), saalekreis_ohne_linie5=r(summe_kreise["sk"] - linie5_je_ew, 1))
    # ---- 7 Übergabe an die Abschlussrechnung (Format wie D06-SOZ): Wirkung der Maßnahmen getrennt von der Reserve zum Zielpfad
    produkte = {
        "54711": {f"wirkung_{nm}": {j: r(bedarf[nm][j], 3) for j in WIRK} for nm in ("real", "best")},
        "24111": {f"wirkung_{nm}": {j: 0.0 for j in WIRK} for nm in ("real", "best")}}

    # Pfade je Produkt: Pfad, Trend und Posten der Summe nach dem Anteil am Plan 2027 verteilt, nur zur Darstellung. Personal +3,5 % im Jahr,
    # zählt nur im Querschnitt; für die Abschlussrechnung gilt die Summe ohne Personal.
    rechnung = (f"Trend nur für ÖPNV und Schülerbeförderung zusammen: {g.de(trend[2032], 2)} = Plan 2027 {g.de(ges[2027], 2)} × (1 + {g.de((q - 1) * 100, 2)} %)^5; "
                f"Rate aus Ist 2020 (vorläufig) {g.de(ges[2020], 2)} und Ist 2025 {g.de(ges[2025], 2)} − einmalig {g.de(einmalig, 2)} − Stufen {g.de(stufen, 2)}, Mio. EUR ohne Personal. "
                "Ausnahme Gruppe über zwei Teilhaushalte wegen der Kostenverschiebung durch das Deutschlandticket; "
                "je Produkt der Anteil am Plan 2027")
    stufen_liste = [
        dict(typ="stufe", jahr=2025, mio=r(linien_2025, 3), beleg="HH2025_T1 S. 61; HH2025_NT1 S. 12", text="Übernahme der StadtLand+-Linien und der Zubringer S 11"),
        dict(typ="stufe", jahr=2025, mio=r(km_effekt, 3), beleg="HH2025_T1 S. 62", text="Linie 5: mehr Vertragskilometer seit 2025"),
        dict(typ="stufe", jahr=2022, mio=r(stufe_land5, 3), beleg="HH2022_HP S. 55; HH2023_HP S. 54", text="Linie 5: Landesmittel weggefallen"),
        dict(typ="stufe", jahr=2024, mio=r(stufe_708, 3), beleg="HH2023_HP S. 55", text="Linie 708: Anschubförderung beendet, gerechnet aus dem Restanteil 2023"),
        dict(typ="einmalig", jahr=2025, mio=r(einmalig, 3), beleg="HH2025_NT1 S. 12",
             text="Endabrechnung der OBS für 2024; Planwert, Ist-Buchung nicht einzeln belegt")]

    def posten(anteil):
        return [dict(art="plan_niveau", real_mio=r(neuvergabe * anteil, 3), best_mio=r(neuvergabe * anteil, 3), beleg="HH2027_T1 S. 51–52",
                     text="Schülerbeförderung: Neuvergabe ab Schuljahr 2026/27 und höherer Ticketpreis, erklärt nur den Plan 2027 über dem Trend, zählt nicht"),
                dict(art="massnahme", real_mio=r(-bedarf["real"][2032] * anteil, 3), best_mio=r(-bedarf["best"][2032] * anteil, 3), beleg="HH2027_T2WP S. 164",
                     text="Zahlung an die PNVG nach dem Bedarf laut ihrem Wirtschaftsplan (9,5 Mio. EUR; realistisch 2028, Best Case bis 2031)")]
    pfade = {}
    for p in REIHEN:
        anteil = ohne[p][2027] / ges[2027]
        pers, beleg = personal(p, 2027)
        o = {nm: {j: y * anteil for j, y in w.items()} for nm, w in pfad.items()}
        pfade[p] = dict(
            personal_2027=r(pers, 4), personal_beleg=beleg, anteil_plan_2027=r(anteil, 4),
            ohne_personal={nm: {j: r(y, 4) for j, y in w.items()} for nm, w in o.items()},
            mit_personal={nm: {j: r(y + pers * k ** (j - 2027), 4) for j, y in w.items()} for nm, w in o.items()},
            abweichung_trend=dict(trend_2032=r(trend[2032] * anteil, 3), trend_rechnung=rechnung,
                                  einmaleffekte=stufen_liste if p == "54711" else [], posten=posten(anteil)))
    ist_trend = dict(
        ist_2020=r(ges[2020], 3), ist_2025=r(ges[2025], 3), stufen=r(stufen, 3), einmalig=r(einmalig, 3), rate_prozent=r((q - 1) * 100, 2),
        trend_aus_ist={j: r(x, 3) for j, x in trend_ist.items()}, trend={j: r(x, 3) for j, x in trend.items()}, trend_2032=r(trend[2032], 3), posten=posten(1), unsicherheit=unsicherheit,
        risiko_einzelraten=risiko_einzelraten)
    reserve = {nm: {j: r(ziel[j] - pfad[nm][j]) for j in WIRK} for nm in pfad}
    erreichbar = {"OEPNV_SCHUELER": dict(
        name="ÖPNV und Schülerbeförderung", produkte=list(REIHEN), zaehlt_im_querschnitt_personal=False, basis="ohne Personal",
        zuschuss_2020=r(ges[2020], 3), zuschuss_2025=r(ges[2025], 3), plan_2027=r(ges[2027], 3),
        wachstum_2020_2025=r(rate(ges[2020], ges[2025], 5), 1), wachstum_2025_2027=r(rate(ges[2025], ges[2027], 2), 1),
        erreichbar_ab_2027={nm: r(rate(w[2027], w[2032], 5), 1) for nm, w in pfad.items()},
        zuschuss_jahr={nm: {j: r(y, 3) for j, y in w.items()} for nm, w in pfad.items()},
        zielpfad={j: r(y, 3) for j, y in ziel.items()}, zielpfad_2032=r(ziel[2032], 3),
        reserve_jahr=reserve, reserve_2032={nm: w[2032] for nm, w in reserve.items()})}
    bus_ohne_linien = (zahl["OBS", 2027][0] + zahl["PNVG", 2027][0] - linien_2025 * k ** 2) * k ** 5
    bez = bez_fag()
    daten = dict(
        titel="ÖPNV und Schülerbeförderung", status="vorläufig",
        eingaben=e,
        grundrechnung={p: dict(kosten_2020_v=r(x[17, 2020][0], 8), kosten_2025=r(x[17, 2025][0], 8),
                               zuschuss_2020_v=r(x[25, 2020][0], 8), zuschuss_2025=r(x[25, 2025][0], 8))
                       for p, x in (("54711", oe), ("24111", sb), ("zusammen", {(int(z), j): w for z in zus for j, w in zus[z].items()}))},
        zeitreihe={p: {f"zeile_{z}": {j: r(x[z, j][0]) for j in range(2018, 2031) if (z, j) in x} for z in (17, 25)}
                   | {"belege": {j: x[25, j][1] for j in range(2018, 2031) if (25, j) in x}} for p, x in (("54711", oe), ("24111", sb))},
        zahlungen={u: {j: dict(zahlung=r(zahl[u, j][0], 3), kreis=r(zahl[u, j][1], 3)) for j in range(2021, 2028)} for u in UN},
        landesmittel={j: r(x, 3) for j, x in land.items()}, landesmittel_plus_je_jahr=r(land_plus, 3),
        zerlegung=zerlegung, oepnv=v_oe, schuelerbefoerderung=v_sb, zusammen=v_ges,
        nur_kosten_3_5=dict(pfad={j: r(x) for j, x in nur_kosten.items()}, wachstum_ab_plan_2027=r(rate(oe[25, 2027][0], nur_kosten[2032], 5), 1)),
        pnvg_zahlung=dict(trend={j: r(x) for j, x in pnvg_trend.items()}) | {nm: {j: r(x) for j, x in w.items()} for nm, w in pnvg.items()},
        zahlung_nach_bedarf={nm: {j: r(x) for j, x in w.items()} for nm, w in bedarf.items()},
        schueler=dict(schaetzung=schaetz, frei_2027_mitte=r(frei27), konten={"542901": {j: r(x) for j, x in bk.items()}, "542902": {j: r(x) for j, x in pf.items()}},
                      bez_fag={j: r(x) for j, x in bez.items()}, eigenlast_2025=r(sb[25, 2025][0] - bez[2025]), eigenlast_2027=r(sb[25, 2027][0] - bez[2027]),
                      anteil_ticket_prozent=r(e["schueler_ticket"] / e["schueler_gesamt"] * 100, 0)),
        wirkung_bezug="Mio. EUR des jeweiligen Jahres gegen den Trend beider Produkte zusammen: Plan 2027, danach bereinigte Jahresrate 2020–2025 (Regel B0)",
        ist_trend=ist_trend, pfad_zuschussbedarf=pfade, produkte=produkte, erreichbares_wachstum=erreichbar,
        pnvg_je_km_ist_2025=r(zahl["PNVG", 2025][0] * 1e3 / e["pnvg_km_2025"]),
        kreisvergleich=kreisvergleich,
        offen_2032=dict(schwach_genutzte_fahrten=[r(bus_ohne_linien * e[f"netz_offen_{n}"] / 100 * v) for n in ("klein", "gross")],
                        freigestellter_verkehr=[r(frei27 * k ** 5 * e[f"frei_offen_{n}"] / 100) for n in ("klein", "gross")],
                        linien_25_prozent=r(linien_2025 * k ** 7 * e["offen_linien"] / 100), linien_gesamt=r(linien_2025 * k ** 7)),
        bindung=bindung, linie5=linie5)
    g.speichere(AUS, PID, daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d06_oepnv.py")
    grafik_pfade(oe, sb, ges, trend, pfad, ziel)
    grafik_zerlegung(zerlegung)
    grafik_bindung(bindung)
    grafik_linie5(linie5)


# ------------------------------------------------------------------ Grafiken
def grafik_pfade(oe, sb, ges, trend, pfad, ziel):
    svg = g.Svg("Beide Zuschüsse springen bis 2027, danach wachsen sie zusammen schneller als der Zielpfad",
                "Links Zuschuss je Produkt, Ist 2018–2025 und Plan 2026–2030; rechts beide zusammen ohne Personal, Ist, Plan 2027, "
                "Trend, erreichbarer Pfad 2028–2032 und Zielpfad 3,5 % ab Plan 2027", b=760, h=350)
    for i, name in enumerate(("Je Produkt", "Zusammen, ohne Personal")):
        li, re_ = 50 + i * 375, 300 + i * 375
        y = g.achse_y(svg, 0, 20 if i == 0 else 40, 5 if i == 0 else 10, 50, 290, li, re_, "" if i else "Mio. EUR")
        px = lambda j: li + 8 + (j - 2018) / 14 * (re_ - li - 16)
        svg.text(li, 18, name, 14, g.TEXT, w=600)
        if i == 0:
            for kurz, x, dy in (("ÖPNV", oe, -8), ("Schüler", sb, 16)):
                svg.pfad([(px(j), y(x[25, j][0])) for j in range(2018, 2026)], g.TEXT, 2.5)
                svg.pfad([(px(j), y(x[25, j][0])) for j in range(2025, 2031)], g.IST, 2.2, g.STRICH_PLAN)
                svg.text(px(2030) + 5, y(x[25, 2030][0]) + 4, f"{kurz} {g.de(x[25, 2030][0])}", 11, g.IST, w=600)
                svg.text(px(2025), y(x[25, 2025][0]) + dy, g.de(x[25, 2025][0]), 11, g.TEXT, "end" if dy < 0 else "start", 600)
        else:
            svg.pfad([(px(j), y(w)) for j, w in ziel.items()], "#6b4c9a", 2, "6 3")
            svg.pfad([(px(j), y(w)) for j, w in trend.items()], g.SCHLECHT, 2, "3 3")
            svg.pfad([(px(j), y(ges[j])) for j in range(2020, 2026)], g.TEXT, 2.5)
            svg.pfad([(px(j), y(ges[j])) for j in (2025, 2027)], g.IST, 2.2, g.STRICH_PLAN)
            for nm, d in (("real", None), ("best", "2 2")):
                svg.pfad([(px(j), y(w)) for j, w in pfad[nm].items()], g.GUT, 2.4, d)
            letzte = -99
            for w, t, f in sorted([(trend[2032], "Trend", g.SCHLECHT), (pfad["real"][2032], "real.", g.GUT),
                                   (pfad["best"][2032], "Best", g.GUT), (ziel[2032], "Ziel", "#6b4c9a")], reverse=True):
                letzte = max(y(w) + 4, letzte + 13)
                svg.text(re_ - 4, letzte, f"{t} {g.de(w)}", 11, f, w=600)
            svg.text(px(2025), y(ges[2025]) - 9, g.de(ges[2025]), 11, g.TEXT, "end", 600)
            svg.text(px(2027), y(ges[2027]) - 9, g.de(ges[2027]), 11, g.IST, "end", 600)
        for j in (2018, 2020, 2025, 2027, 2030, 2032):
            svg.text(px(j), 306, str(j), 10.5, g.TEXT, "middle")
    g.legende(svg, 20, 338, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"), ("Trend ab Plan 2027", g.SCHLECHT, "linie_plan"),
                             ("erreichbar", g.GUT, "linie"), ("Zielpfad 3,5 %", "#6b4c9a", "linie_plan")])
    svg.schreibe(AUS / "grafiken" / f"{PID}_1.svg")


def grafik_zerlegung(z):
    svg = g.Svg("Fast vier Fünftel des Anstiegs sind weitergereichte Kosten der Betriebe, gut ein Fünftel eigene Entscheidungen",
                "Eigenanteil des Kreises an den Zahlungen für Bus und Straßenbahn 2021 und 2025, Veränderung nach Ursache", b=760, h=330)
    y = g.achse_y(svg, 0, 14, 2, 40, 270, 60, 740)
    w, eig = z["weitergereicht"], z["eigene_entscheidungen"]
    schritte = [("Kreis 2021", z["kreisanteil_2021"], None), ("Bus Nord", w["OBS"], g.SCHLECHT), ("Bus Süd", w["PNVG"], g.SCHLECHT),
                ("Linie 5", w["HAVAG"], g.SCHLECHT), ("Neue Linien", z["eigene_stadtland_s11"], "#6b4c9a"),
                ("Linie 5: mehr km", eig["HAVAG"], "#6b4c9a"), ("Land zahlt mehr", -z["land_mehr"], g.GUT), ("Kreis 2025", z["kreisanteil_2025"], None)]
    stand, bw = 0.0, 680 / len(schritte)
    for i, (n, v, f) in enumerate(schritte):
        x = 68 + i * bw
        if f is None:
            svg.rect(x, y(v), bw * 0.72, y(0) - y(v), g.IST)
            svg.text(x + bw * 0.36, y(v) - 6, g.de(v), 12, g.TEXT, "middle", 600)
            stand = v
        else:
            a, b = stand, stand + v
            svg.rect(x, y(max(a, b)), bw * 0.72, abs(y(a) - y(b)), f)
            svg.text(x + bw * 0.36, y(max(a, b)) - 6, g.de(v, vz=True), 12, g.TEXT, "middle", 600)
            stand = b
        svg.text(x + bw * 0.36, 288, n, 11, g.TEXT, "middle")
    g.legende(svg, 60, 320, [("weitergereichte Kosten der Betriebe", g.SCHLECHT, "flaeche"), ("eigene Entscheidung des Kreises", "#6b4c9a", "flaeche"),
                             ("höhere Landesmittel", g.GUT, "flaeche")])
    svg.schreibe(AUS / "grafiken" / f"{PID}_2.svg")


def grafik_bindung(b):
    svg = g.Svg("Bis April 2029 ist wenig frei, danach wird der ganze Busverkehr neu entschieden",
                "Zahlungen an die drei Unternehmen 2027–2032 nach Bindung, in Beträgen des Plans 2027", b=760, h=270)
    y = g.achse_y(svg, 0, 30, 5, 28, 202, 60, 740)
    felder = [("linie5", "Linie 5: Vertrag bis 2039", g.IST), ("bus_sued_vertrag", "Bus Süd: Vertrag bis 04/2029", g.RASTER),
              ("bus_nord_haushaltsplan", "Bus Nord: Höchstbetrag im Haushaltsplan", g.GUT_ZUSATZ), ("linien_entscheidbar", "neue Linien: Beschluss mit Haushalt 2028", "#6b4c9a"),
              ("bus_neu_ab_mai_2029", "Bus: ab 05/2029 neu zu regeln", g.GUT)]
    bw = 680 / len(b)
    for i, (j, w) in enumerate(b.items()):
        x, unten = 75 + i * bw, 0.0
        for f, _, farbe in felder:
            if w[f] > 0:
                svg.rect(x, y(unten + w[f]), bw * 0.66, y(unten) - y(unten + w[f]), farbe, rx=0)
                if w[f] > 1.2:
                    svg.text(x + bw * 0.33, y(unten + w[f] / 2) + 4, g.de(w[f]), 11, g.TEXT if farbe in (g.RASTER, g.GUT_ZUSATZ) else g.WEISS, "middle")
                unten += w[f]
        svg.text(x + bw * 0.33, y(unten) - 6, g.de(unten), 12, g.TEXT, "middle", 600)
        svg.text(x + bw * 0.33, 220, str(j), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 243, [(n, f, "flaeche") for _, n, f in felder[:3]])
    g.legende(svg, 60, 262, [(n, f, "flaeche") for _, n, f in felder[3:]])
    svg.schreibe(AUS / "grafiken" / f"{PID}_3.svg")


def grafik_linie5(l):
    svg = g.Svg("Die Zahlung für die Linie 5 hat sich seit 2021 um die Hälfte erhöht und steigt bis 2029 weiter",
                "Zahlung an die HAVAG 2021–2030, Ist und Plan", b=760, h=280)
    werte = {int(j): v for j, v in l["zahlung"].items()}
    y = g.achse_y(svg, 0, 5, 1, 40, 230, 60, 740)
    bw = 680 / len(werte)
    for i, (j, v) in enumerate(werte.items()):
        x, ist = 70 + i * bw, j <= 2025
        svg.rect(x, y(v), bw * 0.7, y(0) - y(v), g.IST if ist else g.IST_HELL, None if ist else g.IST, None if ist else "3 2")
        svg.text(x + bw * 0.35, y(v) - 6, g.de(v), 12, g.TEXT, "middle", 600)
        svg.text(x + bw * 0.35, 248, str(j), 11.5, g.TEXT, "middle")
    svg.rect(60, 262, 12, 10, g.IST)
    svg.text(78, 271, "Ist", 11.5)
    svg.rect(110, 262, 12, 10, g.IST_HELL, g.IST, "3 2")
    svg.text(128, 271, "Plan und Finanzplanung HH 2027", 11.5)
    svg.schreibe(AUS / "grafiken" / f"{PID}_4.svg")


if __name__ == "__main__":
    main()
