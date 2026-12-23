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
  2025 Ist, 2026 und 2027 Plan. Ab 2028 realistisch / Best Case:
    OBS    +3,5 % / Steigerung der Finanzplanung (Konto 531700); Deckel über den Haushaltsplan
    PNVG   9,5 Mio. in 2028, danach +3,5 % / 9,5 Mio. bis 2031 laut eigenem Wirtschaftsplan, 2032 +3,5 %
    HAVAG  Finanzplanung bis 2030, danach +3,5 %
    Land   Anstieg je Jahr laut Finanzplanung ohne durchgeleitete Landesnetz-Linien
    Schritt: schwach genutzte Buskilometer im neuen Netz ab Mai 2029, siehe Eingaben
    Linien aus StadtLand+/S 11 und Kilometer der Linie 5 sind offen und nicht angesetzt (nur Größenordnung).
  Zielpfad = Plan 2027 mal 3,5 % im Jahr. Alle Schritte beginnen ab dem Haushalt 2028.
  Zuschuss Schülerbeförderung = Plan 2027, danach +3,5 %, abzüglich Schritt im freigestellten Verkehr.
  Trend = linear aus Ist 2020 (vorläufig) und Ist 2025.
"""
import csv, sqlite3, sys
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


def personal_plan_2027(produkt):
    """(Mio., Beleg) Personalaufwendungen (Zeile 10), Plan 2027 aus HH 2027."""
    c = sqlite3.connect(REPO / "db" / "haushalt.sqlite")
    (b, d, s), = c.execute("select betrag_eur, dokument_id, seite from wert where dokument_id='HH2027_T1' and ebene='produkt' "
                           "and plan='Ergebnisplan' and zeile_nr=10 and jahr=2027 and produkt_nr=?", (produkt,)).fetchall()
    c.close()
    return b / 1e6, f"{d} S. {s}"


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
    o_fp = konto("54711", "531700")
    obs_fp = (o_fp[2030] / o_fp[2027]) ** (1 / 3)
    linien_2025 = (e["stadtland_obs"] + e["stadtland_pnvg"] + e["s11"]) / 1e3
    v = e["vermeidbar"] / 100

    def pfad(best):
        z = {u: {2027: zahl[u, 2027][0]} for u in UN}
        for j in WIRK:
            z["OBS"][j] = z["OBS"][j - 1] * (obs_fp if best else k)
            z["PNVG"][j] = e["pnvg_wp_2028"] / 1e3 if j == 2028 or (best and j <= 2031) else z["PNVG"][j - 1] * k
            z["HAVAG"][j] = havag[j] if j in havag else z["HAVAG"][j - 1] * k
        a_netz = e["netz_real"]
        schritt = {"netz": {}}
        zuschuss = {}
        for j in WIRK:
            anteil_jahr = 0 if j < 2029 else (8 / 12 if j == 2029 else 1)
            rest = z["OBS"][j] + z["PNVG"][j] - linien_2025 * k ** (j - 2025)
            schritt["netz"][j] = rest * a_netz / 100 * v * anteil_jahr
            zuschuss[j] = (sum(z[u][j] for u in UN) - (land[2027] + land_plus * (j - 2027)) + ur[2027] * k ** (j - 2027)
                           - sum(s[j] for s in schritt.values()))
        return z, schritt, zuschuss
    z_real, s_real, real = pfad(False)
    z_best, s_best, best = pfad(True)
    z_ohne = {(u, j): zahl[u, 2027][0] * k ** (j - 2027) for u in UN for j in WIRK}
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
    voll = {2028: 1 / 3, 2029: 2 / 3}

    def pfad_s(anteil):
        s = {j: frei27 * k ** (j - 2027) * anteil / 100 * voll.get(j, 1) for j in WIRK}
        return s, {j: sb[25, 2027][0] * k ** (j - 2027) - s[j] for j in WIRK}
    ss_real, sreal = pfad_s(e["frei_real"])
    ss_best, sbest = pfad_s(e["frei_best"])

    # ---- 4 Vergleich mit Zielpfad und Trend
    def vergleich(ist, re, be):
        i25, p27 = ist[25, 2025][0], ist[25, 2027][0]
        tr = {j: i25 + (i25 - ist[25, 2020][0]) / 5 * (j - 2025) for j in range(2025, 2033)}
        aus = dict(ist_2020=r(ist[25, 2020][0]), ist_2025=r(i25), ansatz_2026=r(ist[25, 2026][0]), plan_2027=r(p27),
                   trend={j: r(x, 4) for j, x in tr.items()}, trend_2020_2025_prozent=r(rate(ist[25, 2020][0], i25, 5), 1),
                   finanzplan={j: r(ist[25, j][0]) for j in (2028, 2029, 2030)},
                   real={j: r(x, 4) for j, x in re.items()}, best={j: r(x, 4) for j, x in be.items()},
                   plan_2025_2027_prozent=r(rate(i25, p27, 2), 1))
        for name, w in (("real", re[2032]), ("best", be[2032])):
            aus[f"wachstum_{name}_ab_ist_2025"] = r(rate(i25, w, 7), 1)
            aus[f"wachstum_{name}_ab_plan_2027"] = r(rate(p27, w, 5), 1)
        aus["zielpfad"] = {j: r(p27 * (1 + e["zielpfad"] / 100) ** (j - 2027), 4) for j in range(2027, 2033)}
        aus["abstand_zum_zielpfad"] = {nm: {j: r(w[j] - p27 * (1 + e["zielpfad"] / 100) ** (j - 2027)) for j in WIRK} for nm, w in (("real", re), ("best", be))}
        aus["wirkung_gegen_trend"] = {nm: {j: r(tr[j] - w[j]) for j in WIRK} for nm, w in (("real", re), ("best", be))}
        return aus
    v_oe, v_sb = vergleich(oe, real, best), vergleich(sb, sreal, sbest)
    zus = {f"{z}": {j: (oe[z, j][0] + sb[z, j][0], "") for j in (2020, 2025, 2026, 2027, 2028, 2029, 2030)} for z in (17, 25)}
    v_ges = vergleich({(25, j): x for j, x in zus["25"].items()}, {j: real[j] + sreal[j] for j in WIRK}, {j: best[j] + sbest[j] for j in WIRK})

    # ---- 5 Bindung im Verlauf (Zahlung an die Unternehmen, realistischer Pfad vor Schritten)
    bindung = {}
    for j in range(2027, 2033):
        lin = linien_2025 * k ** (j - 2025)
        l_o, l_p = lin * e["stadtland_obs"] / (linien_2025 * 1e3), lin * (e["stadtland_pnvg"] + e["s11"]) / (linien_2025 * 1e3)
        alt = 1 if j < 2029 else (4 / 12 if j == 2029 else 0)
        nord, sued = z_real["OBS"][j] - l_o, z_real["PNVG"][j] - l_p
        bindung[j] = dict(linie5=r(z_real["HAVAG"][j]), bus_sued_vertrag=r(sued * alt), bus_nord_haushaltsplan=r(nord * alt),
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
        hoechstens_25_prozent=r(havag[2030] * k ** 2 * e["linie5_aenderung_max"] / 100 * v),
        zehn_prozent_2032=r(z_real["HAVAG"][2032] * e["offen_linie5"] / 100 * v))

    # Zuschuss ohne Personal je Einwohner, Ansatz 2026 gegen Ansatz 2026 (Beschluss ohne Nachtrag); nur Vergleich, geht nicht in die Pfade ein
    ohne_pers = {(kreis, n): (e[f"{kreis}_{n}_2026"] - e[f"{kreis}_{n}_personal_2026"]) * 1e3 / ew
                 for kreis, ew in (("sk", e["ew_saalekreis"]), ("msh", e["msh_ew"])) for n in ("oepnv", "schueler")}
    kreisvergleich = dict(
        zuschuss_ohne_personal_je_einwohner_ansatz_2026={n: dict(saalekreis=r(ohne_pers["sk", n], 1), mansfeld_suedharz=r(ohne_pers["msh", n], 1)) for n in ("oepnv", "schueler")}
        | {"zusammen": {name: r(ohne_pers[kr, "oepnv"] + ohne_pers[kr, "schueler"], 1) for kr, name in (("sk", "saalekreis"), ("msh", "mansfeld_suedharz"))}},
        saalekreis_oepnv_mit_nachtrag=r((e["sk_oepnv_2026_nachtrag"] - e["sk_oepnv_personal_2026"]) * 1e3 / e["ew_saalekreis"], 1))
    # ---- 7 Übergabe an die Abschlussrechnung (Format wie D06-SOZ): Wirkung der Maßnahmen getrennt von der Reserve zum Zielpfad
    bedarf = {nm: {j: sum(z_ohne[u, j] - z[u][j] for u in ("OBS", "PNVG")) for j in WIRK} for nm, z in (("real", z_real), ("best", z_best))}
    produkte = {
        "54711": {f"wirkung_{nm}": {j: r(bedarf[nm][j] + st["netz"][j], 3) for j in WIRK} for nm, st in (("real", s_real), ("best", s_best))},
        "24111": {f"wirkung_{nm}": {j: r(st[j], 3) for j in WIRK} for nm, st in (("real", ss_real), ("best", ss_best))}}

    # Absolute Pfade ab Plan 2027. Das Personal steigt in den Pfaden mit 3,5 % im Jahr und zählt nur im Querschnitt,
    # deshalb gilt für die Abschlussrechnung die Fassung ohne Personal.
    pfade = {}
    for p, x, re, be in (("54711", oe, real, best), ("24111", sb, sreal, sbest)):
        pers, beleg = personal_plan_2027(p)
        ab = {nm: {2027: x[25, 2027][0]} | w for nm, w in (("real", re), ("best", be))}
        ohne = {nm: {j: y - pers * k ** (j - 2027) for j, y in w.items()} for nm, w in ab.items()}
        pfade[p] = dict(
            personal_2027=r(pers, 4), personal_beleg=beleg,
            ohne_personal={nm: {j: r(y, 4) for j, y in w.items()} for nm, w in ohne.items()},
            mit_personal={nm: {j: r(y, 4) for j, y in w.items()} for nm, w in ab.items()},
            wachstum_ohne_personal={nm: r(rate(w[2027], w[2032], 5), 1) for nm, w in ohne.items()})

    def wachstum(name, nummern, x, v):
        reserve = {nm: {j: r(v["zielpfad"][j] - v[nm][j]) for j in WIRK} for nm in ("real", "best")}
        return dict(
            name=name, produkte=nummern, zaehlt_im_querschnitt_personal=False,
            zuschuss_2020=r(x[25, 2020][0], 3), zuschuss_2025=r(x[25, 2025][0], 3), plan_2027=r(x[25, 2027][0], 3), plan_2030=r(x[25, 2030][0], 3),
            anstieg_2020_2025=r(x[25, 2025][0] - x[25, 2020][0], 3), wachstum_2020_2025=v["trend_2020_2025_prozent"],
            wachstum_2025_2027=v["plan_2025_2027_prozent"], finanzplan_2027_2030=r(rate(x[25, 2027][0], x[25, 2030][0], 3), 1),
            personal_2027=r(sum(pfade[p]["personal_2027"] for p in nummern), 3),
            erreichbar_ab_2027={nm: v[f"wachstum_{nm}_ab_plan_2027"] for nm in ("real", "best")},
            zuschuss_2032={nm: r(v[nm][2032], 3) for nm in ("real", "best")}, zielpfad_2032=r(v["zielpfad"][2032], 3),
            reserve_jahr=reserve, reserve_2032={nm: w[2032] for nm, w in reserve.items()})
    erreichbar = {"OEPNV": wachstum("ÖPNV", ["54711"], oe, v_oe), "SCHUELER": wachstum("Schülerbeförderung", ["24111"], sb, v_sb)}
    bez = bez_fag()
    aus_s = lambda s: {n: {j: r(x) for j, x in w.items()} for n, w in s.items()}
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
        zahlungspfad_real={u: {j: r(x) for j, x in w.items()} for u, w in z_real.items()},
        zahlungspfad_best={u: {j: r(x) for j, x in w.items()} for u, w in z_best.items()},
        obs_finanzplan_prozent=r((obs_fp - 1) * 100, 1),
        schritte_real=aus_s(s_real) | {"freigestellt": {j: r(x) for j, x in ss_real.items()}},
        schritte_best=aus_s(s_best) | {"freigestellt": {j: r(x) for j, x in ss_best.items()}},
        zahlung_nach_bedarf={nm: {j: r(sum(z_ohne[u, j] - w[u][j] for u in ("OBS", "PNVG"))) for j in WIRK} for nm, w in (("real", z_real), ("best", z_best))},
        linie5_finanzplanung={j: r(z_ohne["HAVAG", j] - z_real["HAVAG"][j]) for j in WIRK},
        schueler=dict(schaetzung=schaetz, frei_2027_mitte=r(frei27), konten={"542901": {j: r(x) for j, x in bk.items()}, "542902": {j: r(x) for j, x in pf.items()}},
                      bez_fag={j: r(x) for j, x in bez.items()}, eigenlast_2025=r(sb[25, 2025][0] - bez[2025]), eigenlast_2027=r(sb[25, 2027][0] - bez[2027]),
                      anteil_ticket_prozent=r(e["schueler_ticket"] / e["schueler_gesamt"] * 100, 0)),
        wirkung_bezug="Mio. EUR des jeweiligen Jahres gegen die Fortschreibung ohne Maßnahmen (Plan 2027, Kosten +3,5 % im Jahr), nicht gegen den Trend 2020–2025",
        pfad_zuschussbedarf=pfade, produkte=produkte, erreichbares_wachstum=erreichbar,
        pnvg_je_km_ist_2025=r(zahl["PNVG", 2025][0] * 1e3 / e["pnvg_km_2025"]),
        kreisvergleich=kreisvergleich,
        offen_2032=dict(netz_10_prozent={nm: r(st["netz"][2032] / e["netz_real"] * e["netz_offen"]) for nm, st in (("real", s_real), ("best", s_best))},
                        linien_25_prozent=r(linien_2025 * k ** 7 * e["offen_linien"] / 100), linien_gesamt=r(linien_2025 * k ** 7)),
        bindung=bindung, linie5=linie5)
    g.speichere(AUS, PID, daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d06_oepnv.py")
    grafik_pfade(oe, sb, v_oe, v_sb)
    grafik_zerlegung(zerlegung)
    grafik_bindung(bindung)
    grafik_linie5(linie5)


# ------------------------------------------------------------------ Grafiken
def grafik_pfade(oe, sb, v_oe, v_sb):
    svg = g.Svg("Beide Zuschüsse springen bis 2027, danach lässt sich der Anstieg bremsen",
                "Zuschuss je Produkt, Ist 2018–2025, Plan 2026–2030, erreichbarer Pfad 2028–2032 und Zielpfad 3,5 % ab Plan 2027", b=760, h=350)
    for i, (name, x, v) in enumerate((("ÖPNV", oe, v_oe), ("Schülerbeförderung", sb, v_sb))):
        li, re_ = 50 + i * 375, 300 + i * 375
        y = g.achse_y(svg, 0, 24, 4, 50, 290, li, re_, "" if i else "Mio. EUR")
        px = lambda j: li + 8 + (j - 2018) / 14 * (re_ - li - 16)
        svg.text(li, 18, name, 14, g.TEXT, w=600)
        svg.pfad([(px(j), y(v["zielpfad"][j])) for j in range(2027, 2033)], "#6b4c9a", 2, "6 3")
        svg.pfad([(px(j), y(v["trend"][j])) for j in range(2025, 2033)], g.SCHLECHT, 2, "3 3")
        svg.pfad([(px(j), y(x[25, j][0])) for j in range(2018, 2026)], g.TEXT, 2.5)
        svg.pfad([(px(j), y(x[25, j][0])) for j in range(2025, 2031)], g.IST, 2.2, g.STRICH_PLAN)
        for q, d in (("real", None), ("best", "2 2")):
            svg.pfad([(px(2027), y(v["plan_2027"]))] + [(px(j), y(v[q][j])) for j in WIRK], g.GUT, 2.4, d)
        ends = sorted([(v["trend"][2032], f"Trend {g.de(v['trend'][2032])}", g.SCHLECHT), (v["real"][2032], f"real. {g.de(v['real'][2032])}", g.GUT),
                       (v["best"][2032], f"Best {g.de(v['best'][2032])}", g.GUT), (v["zielpfad"][2032], f"Ziel {g.de(v['zielpfad'][2032])}", "#6b4c9a")], reverse=True)
        letzte = -99
        for w, t, f in ends:
            yy = max(y(w) + 4, letzte + 13)
            letzte = yy
            svg.text(re_ - 4, yy, t, 11, f, w=600)
        svg.text(px(2025), y(x[25, 2025][0]) - 9, g.de(x[25, 2025][0]), 11, g.TEXT, "end", 600)
        svg.text(px(2027), y(x[25, 2027][0]) - 9, g.de(x[25, 2027][0]), 11, g.IST, "end", 600)
        for j in (2018, 2020, 2025, 2027, 2030, 2032):
            svg.text(px(j), 306, str(j), 10.5, g.TEXT, "middle")
    g.legende(svg, 20, 338, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"), ("Trend 2020–2025", g.SCHLECHT, "linie_plan"),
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
                "Zahlungen an die drei Unternehmen 2027–2032 nach Bindung, realistischer Pfad vor den Schritten", b=760, h=270)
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
