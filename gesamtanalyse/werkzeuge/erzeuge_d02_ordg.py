"""Sonderkapitel Teil D „Ordnung und Gesundheit“ (17 Produkte aus TH 02, 03, 08 und 09): Daten und Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d02_ordg.py

Liest
  - grundlage/daten/konten_zeitreihe.csv und produkte_zeitreihe.csv: Ist 2020–2025, Ansatz 2026, Plan 2027, Finanzplanung 2028–2030.
  - Angaben zur gemeinsamen Leitstelle (LEITSTELLE): Niederschrift Finanzausschuss 03.03.2026 (raw/pdf/FinA_2026-03-03_Niederschrift.pdf), Vorlage BV 897/2026
    und Kostenvergleich 2023 (Projektordner t34/ordnung_gesundheit/, Prüfsummen in docs/threads/T52_STATUS.md).
Schreibt
  - TH02/daten/D02-ORDG.json, TH02/grafiken/D02-ORDG_1.svg (Zuschuss mit und ohne Personal), _2.svg (Kostenanteil Leitstelle Halle)

Rechenregeln (Pfad ohne Personal, DOKUPRAXIS B0, linear in EUR, weil viele Produkte ohne Personal unter null liegen)
  - Pfad = Plan 2027 + Jahre × mittlerer Jahresanstieg 2020–2025 + belegte Entwicklung. Realistisch und Best Case sind gleich, weil keine Maßnahme belegt ist.
  - Belegte Einmaleffekte sind aus dem Jahresanstieg herausgerechnet: Tierfortnahme 2025, Funktionalreform bis 2021, Landesgeld für Personal im
    Gesundheitsamt, Impfzentrum. Wahlen haben keinen Trend.
  - Belegte Entwicklung nach 2027: Rettungsdienst (Zuschuss 0, Ausgleich des Personalaufwands mit 3,5 % im Jahr); Katastrophenschutz (Abschreibung auf
    benannte Fahrzeuge und Geräte, höchstens Abstand der Finanzplanung zum Trend, ab 2030 gleich); Wahlen 2029 laut Finanzplanung.
  - Gegenrechnung je Konto (nur Kontrolle und Grundlage der ungünstigen Fälle): laufende Kosten Plan 2027 oder niedrigere Finanzplanung 2028, danach 3,5 %;
    Erträge, Verrechnung, Wertberichtigungen und zu 100 % geförderte Projekte nach Finanzplanung, ab 2030 gleich; Abschreibung abzüglich Sonderposten
    nach Finanzplanung, danach mittlerer Zuwachs; Leitstelle Halle ab 2030 +30 TEUR im Jahr; Tierfortnahme Durchschnitt 2020–2025.
  - Gemeinsame Leitstelle ab 2029: offen, in keinem Pfad („leitstelle_gemeinsam“). Die Unterlagen ergeben Entlastung oder Mehrkosten.
  - Personal steht nur im Querschnitt Personal, der Pfad enthält es nicht.
"""
import csv, sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH02"
ZEIT = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten"
PREIS, START, ZIEL, MIO = 0.035, 2028, 2032, 1e6
IST = range(2020, 2026)
ORDNUNG = "12121 12211 12212 12231 12232 12241 12251 12261 12271 12621 12622 12711 12811".split()
GESUNDHEIT = "41411 41431 41441 41442".split()
PRODUKTE = ORDNUNG + GESUNDHEIT
GRUPPEN = {
    "brandschutz_leitstelle": ["12621", "12622"], "rettungsdienst": ["12711"], "katastrophenschutz": ["12811"],
    "veterinaer_lebensmittel": ["12231", "12232", "12241"], "zulassung_fahrerlaubnis": ["12261"],
    "uebrige_ordnung": ["12121", "12211", "12212", "12251", "12271"], "gesundheitsamt": GESUNDHEIT}
STARK_SCHWANKEND = {"41411", "41441", "12121"}
ENTWICKLUNG = {
    "12711": ("HH2027_T1 S. 49–50, 361–363; RettDG LSA § 39 Abs. 7",
              "Zuschuss 0, weil die Kostenträger zahlen; der Wert gleicht nur den Personalaufwand aus und ist keine Ersparnis"),
    "12811": ("HH2027_T1 S. 114 (Investitionen 2027–2030, u. a. Gerätewagen Dekontamination 2028, Technik 2028, Fahrzeug 2030) und Teilergebnisplan 12811, Konto 571100",
              "Abschreibung auf benannte Fahrzeuge und Geräte; höchstens Abstand der Finanzplanung 2030 zum Trend 2030, danach gleich")}
AFA, SOPO = {"571100"}, {"453100", "453400"}
WIE_ERTRAG = {"547300", "547301", "531809"}
LEITSTELLE_HALLE, TIERFORTNAHME, FUNKTIONALREFORM, PAKT = ("12621", "545200"), ("12241", "529125"), ("12241", "448103"), "414105"

# Gemeinsame Leitstelle mit Halle, EUR im Jahr. FinA = Niederschrift Finanzausschuss 03.03.2026 S. 6 und 8; BV = Vorlage BV 897/2026 S. 3–4;
# KV = Kostenvergleich vom 02.08.2023 zur BV 541/2023. Bauanteil auf 30 Jahre verteilt wie FinA S. 8.
LEITSTELLE = dict(
    fina_nord=570_600, fina_nord_personal=463_500, fina_sued_technik=665_000, fina_sued_personal=1_300_000, sued_anteil_brandschutz=0.5,
    fina_kuenftig=1_290_000, fina_betrieb=336_000, fina_bau=150_000, fina_personal=804_000,
    bv_betrieb=336_027, bv_bau_anteil=4_612_349, bau_jahre=30, bv_personal=1_281_786, bv_personal_heutiger_schluessel=941_612,
    kv_heute=1_468_344, kv_gemeinsam=1_452_907, kv_eigene_erneuert=1_818_344,
    stellen_heute_halle=55, stellen_heute_saalekreis=18, stellen_kuenftig=75, beginn=2029)


def lies(name):
    with (ZEIT / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def r(x, n=4):
    return round(x, n) + 0.0


def rund(d, n=4):
    return {j: r(v, n) for j, v in d.items()}


def jahreswerte(zeile):
    return {int(k[-4:]): float(v or 0) / MIO for k, v in zeile.items() if k[:4] in ("ist_", "plan")}


def leitstelle():
    """Gemeinsame Leitstelle: Wirkung auf den Kreishaushalt einschließlich Personal, Mio. EUR im Jahr (+ = teurer). Die Unterlagen widersprechen sich."""
    x = LEITSTELLE
    heute = x["fina_nord"] + (x["fina_sued_technik"] + x["fina_sued_personal"]) * x["sued_anteil_brandschutz"]
    assert heute == 1_553_100 and x["fina_betrieb"] + x["fina_bau"] + x["fina_personal"] == x["fina_kuenftig"]
    nach_vorlage = x["bv_betrieb"] + x["bv_bau_anteil"] / x["bau_jahre"] + x["bv_personal"]
    reihe = lambda v: {j: r(v / MIO) if j >= x["beginn"] else 0.0 for j in range(2027, ZIEL + 1)}
    return dict(angaben=x, heute_eur=heute, kuenftig_finanzausschuss_eur=x["fina_kuenftig"], kuenftig_nach_vorlage_eur=r(nach_vorlage, 0),
                wirkung_finanzausschuss=reihe(x["fina_kuenftig"] - heute), wirkung_nach_vorlage=reihe(nach_vorlage - heute),
                wirkung_kostenvergleich_2023_eur=x["kv_gemeinsam"] - x["kv_heute"],
                gegen_erneuerte_eigene_leitstelle_2023_eur=x["kv_gemeinsam"] - x["kv_eigene_erneuert"],
                ergebnis="offen", hinweis="Einschließlich Personal, in keinem Pfad enthalten, ohne Preisfortschreibung")


def trendabstand(p, plan_2027, steigung, basis_2025, entwicklung, einmal, gerade):
    """Schlüssel abweichung_trend nach Regel B0: Plan 2027 plus fünf Jahre Trend, dazu Einmaleffekte und belegte Posten 2032."""
    trend = plan_2027 + (ZIEL - 2027) * steigung
    grund = {"12121": "; kein Trend, Kosten nur in Wahljahren, 2032 zahlt der Kreis keine Wahl", "41442": "; kein Trend, seit 2024 geschlossen"}.get(p, "")
    niveau = r(plan_2027 - basis_2025 - 2 * steigung)
    posten = [dict(art="plan_niveau", real_mio=niveau, best_mio=niveau, beleg="HH2027_T1, Teilergebnisplan des Produkts, Plan 2027",
                   text="Plan 2027 gegen bereinigten Trend 2027, nur Hinweis, zählt nicht und geht nicht in die Summe ein")]
    if p in ENTWICKLUNG:
        beleg, text = ENTWICKLUNG[p]
        posten.append(dict(art="entwicklung", real_mio=r(entwicklung), best_mio=r(entwicklung), beleg=beleg, text=text))
    aus = dict(trend_2032=r(trend), trend_rechnung=f"Plan 2027 {g.de(plan_2027, 3)} + 5 × {g.de(steigung, 4)} Mio. EUR ohne Personal, "
               f"Steigung aus Ist 2020 (vorläufig) und Ist 2025, bereinigt um die Einmaleffekte{grund}", einmaleffekte=einmal, posten=posten)
    if p in STARK_SCHWANKEND:
        aus["trend_spanne_2032"] = sorted([r(trend), r(plan_2027 + (ZIEL - 2027) * gerade)])
        aus["trend_spanne_text"] = "Werte schwanken stark; zweiter Wert = Steigung der Ausgleichsgeraden durch alle Jahre 2020–2025 statt nur Anfang und Ende"
    return aus


def main():
    zeilen, produkt = lies("konten_zeitreihe.csv"), defaultdict(dict)
    for x in lies("produkte_zeitreihe.csv"):
        if x["produkt"] in PRODUKTE:
            produkt[x["produkt"]][x["groesse"]] = jahreswerte(x)
            produkt[x["produkt"]]["name"] = x["bezeichnung"]
    assert set(produkt) == set(PRODUKTE)
    jahre = list(range(2020, 2031))
    null = {j: 0.0 for j in jahre}
    w = lambda p, n: produkt[p].get(n) or null
    summe = lambda n, ps=PRODUKTE: {j: sum(w(p, n)[j] for p in ps) for j in jahre}

    konten = []                                                # (Produkt, Konto, Vorzeichen, Werte), ohne Personal
    for k in zeilen:
        if k["produkt"] in PRODUKTE and int(k["zeile"]) not in (10, 11):
            z = int(k["zeile"])
            konten.append((k["produkt"], k["konto"], -1 if z < 10 or z == 23 else 1, jahreswerte(k), z))
    for p in PRODUKTE:                                         # Gegenprobe: Konten ergeben den gedruckten Zuschuss
        for j in jahre:
            k = sum(v * d[j] for q, _, v, d, _ in konten if q == p) + w(p, "personal")[j]
            assert abs(k - w(p, "zuschuss")[j]) < 0.001, (p, j, k, w(p, "zuschuss")[j])
    konto = lambda p, nr: next(d for q, n, _, d, _ in konten if q == p and n == nr)

    # ------------------------------------------------ Jahrespfad ohne Personal
    n_ = range(START, ZIEL + 1)
    preis = lambda basis, j, rate: basis * (1 + rate) ** (j - 2027)

    def kontenrechnung(p, teuer=PREIS, leitstelle_plus=None):
        ohne = {j: w(p, "zuschuss")[j] - w(p, "personal")[j] for j in jahre}
        aus = {2027: ohne[2027]}
        if p == "12711":
            return {j: -preis(w(p, "personal")[2027], j, PREIS) if j > 2027 else ohne[2027] for j in range(2027, ZIEL + 1)}
        netto = {j: sum(v * d[j] for q, nr, v, d, _ in konten if q == p and nr in AFA | SOPO) for j in jahre}
        zu = max((netto[2030] - netto[2027]) / 3, 0.0)
        for j in n_:
            s = netto[min(j, 2030)] + zu * max(j - 2030, 0)
            for q, nr, v, d, z in konten:
                if q != p or nr in AFA | SOPO:
                    continue
                if v < 0 or z == 24 or nr in WIE_ERTRAG:
                    s += v * d[min(j, 2030)]
                elif p == "12121":
                    s += d[j] if j <= 2030 else d[2027]
                elif (p, nr) == LEITSTELLE_HALLE:
                    s += preis(d[2027], j, leitstelle_plus) if leitstelle_plus else d[min(j, 2030)] + 0.03 * max(j - 2030, 0)
                elif (p, nr) == TIERFORTNAHME:
                    s += preis(sum(d[i] for i in IST) / len(IST), j, teuer)
                else:
                    s += preis(min(d[2027], d[2028]), j, teuer)
            aus[j] = s
        return aus

    # ------------------------------------------------ Pfad: Plan 2027 + Trend + belegte Entwicklung (Regel B0)
    ohne = {p: {j: w(p, "zuschuss")[j] - w(p, "personal")[j] for j in jahre} for p in PRODUKTE}
    tier, reform = konto(*TIERFORTNAHME), konto(*FUNKTIONALREFORM)
    pakt_je = {p: next((d for q, nr, _, d, _ in konten if q == p and nr == PAKT), null) for p in PRODUKTE}
    bereinigt = {p: {j: ohne[p][j] + pakt_je[p][j] for j in IST} for p in PRODUKTE}          # ohne Landesgeld für Personal
    bereinigt["12241"] = {j: ohne["12241"][j] - tier[j] + reform[j] for j in IST}
    bereinigt["12121"] = bereinigt["41442"] = {j: 0.0 for j in IST}
    steigung = {p: (y[2025] - y[2020]) / 5 for p, y in bereinigt.items()}
    gerade = {p: sum((j - 2022.5) * ohne_pakt for j, ohne_pakt in ((j, ohne[p][j] + pakt_je[p][j]) for j in IST)) / 17.5 for p in STARK_SCHWANKEND}
    trend = {p: {j: ohne[p][2027] + steigung[p] * (j - 2027) for j in range(2027, ZIEL + 1)} for p in PRODUKTE}

    afa = {j: sum(v * d[j] for q, nr, v, d, _ in konten if q == "12811" and nr in AFA | SOPO) for j in jahre}
    entwicklung = {p: {j: 0.0 for j in range(2027, ZIEL + 1)} for p in PRODUKTE}
    for j in n_:
        entwicklung["12711"][j] = -preis(w("12711", "personal")[2027], j, PREIS) - trend["12711"][j]
        k = min(j, 2030)
        abstand = min(ohne["12811"][k] - trend["12811"][k], afa[k] - afa[2027] - (afa[2025] - afa[2020]) / 5 * (k - 2027))
        entwicklung["12811"][j] = max(abstand, 0.0)
    entwicklung["12121"][2029] = ohne["12121"][2029] - trend["12121"][2029]
    real = {p: {j: trend[p][j] + entwicklung[p][j] for j in trend[p]} for p in PRODUKTE}
    best = real                                                                             # keine Maßnahme belegt

    quelle = "Landesgeld für Personal aus dem Pakt für den öffentlichen Gesundheitsdienst (HH2027_T1 S. 37, 86, 689–703, Konto 414105)"
    einmal = defaultdict(list)
    einmal["41442"] = [dict(typ="einmalig", jahr=2020, mio=r(ohne["41442"][2020]), beleg="Impfzentrum, seit 2024 ohne Kosten (HH2022_E und HH2027_T1, Teilergebnisplan 41442)")]
    einmal["12241"] = [dict(typ="einmalig", jahr=2025, mio=r(tier[2025]), beleg="Einzelfall: Tierfortnahme aus 2024 (HH2027_T1 S. 86)"),
                       dict(typ="stufe", jahr=2020, mio=r(-reform[2020]), beleg="Mittel nach dem 2. Funktionalreformgesetz, ab 2022 in der Auftragskostenpauschale (HH2022 S. 28)")]
    for p in GESUNDHEIT:
        for typ, betrag, teil in (("einmalig", pakt_je[p][2025] - pakt_je[p][2027], "Teil, der nach 2026 wegfällt"), ("stufe", pakt_je[p][2027], "Teil, der laut Plan 2027 bleibt")):
            if betrag > 1e-6:
                einmal[p].append(dict(typ=typ, jahr=2025, mio=r(-betrag), beleg=f"{quelle}: {teil}"))
    abweichung = {p: trendabstand(p, ohne[p][2027], steigung[p], bereinigt[p][2025] - pakt_je[p][2027], entwicklung[p][ZIEL], einmal[p], gerade.get(p, 0.0))
                  for p in PRODUKTE}
    ges = lambda t, ps=PRODUKTE: {j: sum(t[p][j] for p in ps) for j in range(2027, ZIEL + 1)}
    manv = 0.65 / 10                                           # drei Fahrzeuge 2029/2030, HH2027_T1 S. 114; Nutzung 10 Jahre = Annahme
    konten_basis = {p: kontenrechnung(p) for p in PRODUKTE}
    mehr = lambda **fall: {p: {j: real[p][j] + kontenrechnung(p, **fall)[j] - konten_basis[p][j] for j in real[p]} for p in PRODUKTE}
    ung_l, ung_p, alle = mehr(leitstelle_plus=0.10), mehr(teuer=0.05), mehr(teuer=0.05, leitstelle_plus=0.10)
    mit_manv = lambda t: {j: v + (manv if j > 2030 else manv * 0.15 / 0.65 if j == 2030 else 0) for j, v in ges(t).items()}
    ohne_personal = {j: summe("zuschuss")[j] - summe("personal")[j] for j in jahre}
    assert abs(ges(real)[2027] - ohne_personal[2027]) < 1e-6

    ursachen = {n: {a: r(summe(a, ps)[2025] - summe(a, ps)[2020], 3) for a in ("zuschuss", "personal")} for n, ps in GRUPPEN.items()}
    reihe = lambda p, nr: rund(konto(p, nr), 6)
    pakt = {j: sum(d[j] for q, nr, _, d, _ in konten if q in GESUNDHEIT and nr == PAKT) for j in jahre}
    zusatz = {
        "leitstelle_halle_kostenanteil": reihe(*LEITSTELLE_HALLE), "abschreibung_brandschutz": reihe("12621", "571100"),
        "abschreibung_katastrophenschutz": reihe("12811", "571100"), "rettungsdienst_entgelte": reihe("12711", "446100"),
        "rettungsdienst_erstattung_gemeinden": reihe("12711", "545200"),
        "tierfortnahme": reihe(*TIERFORTNAHME), "gebuehren_zulassung": reihe("12261", "431100"), "suchtberatung": reihe("41431", "531800"),
        "suchtberatung_land": reihe("41431", "414100"), "landesgeld_personal_gesundheitsamt": rund(pakt, 6)}
    zu, fusion = summe("zuschuss"), leitstelle()
    teurer = fusion["wirkung_nach_vorlage"]
    pfade = {p: dict(bezeichnung=produkt[p]["name"], personal_2027=r(w(p, "personal")[2027]),
                     personal_beleg="HH2027_T1, Teilergebnisplan des Produkts, Zeilen 10 und 11",
                     ohne_personal=dict(real=rund(real[p]), best=rund(best[p])), abweichung_trend=abweichung[p]) for p in PRODUKTE}
    pfade["12711"]["hinweis"] = "Zuschuss 0; der Wert gleicht den Personalaufwand aus und wächst mit ihm"
    daten = dict(
        titel="Ordnung und Gesundheit", status="vorläufig", basis="Plan 2027", start="Haushalt 2028", produkte_gruppe=PRODUKTE,
        grundrechnung=dict(
            kosten_2020=r(summe("kosten")[2020]), kosten_2025=r(summe("kosten")[2025]), zuschuss_2020=r(zu[2020]), zuschuss_2025=r(zu[2025]),
            art_2020="vorläufiges Ist", zuschuss_steigerung_prozent=r((zu[2025] / zu[2020] - 1) * 100, 0),
            zuschuss_prozent_je_jahr=r(((zu[2025] / zu[2020]) ** 0.2 - 1) * 100, 1)),
        kosten=rund(summe("kosten")), zuschuss=rund(zu), personal=rund(summe("personal")), zuschuss_ohne_personal=rund(ohne_personal),
        zuschuss_ordnung=rund(summe("zuschuss", ORDNUNG)), zuschuss_gesundheit=rund(summe("zuschuss", GESUNDHEIT)),
        gruppen={n: dict(produkte=ps, kosten=rund(summe("kosten", ps)), zuschuss=rund(summe("zuschuss", ps)), personal=rund(summe("personal", ps)),
                         ohne_personal_real=rund(ges(real, ps)), ohne_personal_best=rund(ges(best, ps))) for n, ps in GRUPPEN.items()},
        ursachen_2020_2025=ursachen, produkte={p: dict(name=produkt[p]["name"], kosten=rund(w(p, "kosten")), zuschuss=rund(w(p, "zuschuss")),
                                                       personal=rund(w(p, "personal"))) for p in PRODUKTE},
        zusatz=zusatz, pfad_zuschussbedarf=pfade,
        pfad_summe=dict(real=rund(ges(real)), best=rund(ges(best)), finanzplanung={j: r(ohne_personal[j]) for j in range(2027, 2031)},
                        zuwachs_2027_2032_real=r(ges(real)[ZIEL] - ges(real)[2027]), zuwachs_2027_2032_best=r(ges(best)[ZIEL] - ges(best)[2027]),
                        hinweis="Negativ, weil Gebühren, Entgelte und Erstattungen auch Personal decken. Prozentwerte sind deshalb nicht aussagekräftig."),
        trend_summe=dict(trend_2032=r(sum(t[ZIEL] for t in trend.values())), steigung_je_jahr=r(sum(steigung.values())),
                         steigung_unbereinigt=r(sum((x[2025] - x[2020]) / 5 for x in ohne.values())), entwicklung_2032=r(sum(e[ZIEL] for e in entwicklung.values()))),
        gegenrechnung_je_konto=rund(ges(konten_basis)),
        leitstelle_gemeinsam=fusion,
        gegenprobe_unguenstig=dict(leitstelle_10_prozent=rund(ges(ung_l)), preise_5_prozent=rund(ges(ung_p)),
                                   fahrzeuge_massenanfall_zahlt_kreis=rund(mit_manv(real)), gemeinsame_leitstelle_nach_vorlage=rund({j: v + teurer[j] for j, v in ges(real).items()}),
                                   alle_vier=rund({j: v + teurer[j] for j, v in mit_manv(alle).items()})))
    g.speichere(AUS, "D02-ORDG", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d02_ordg.py")
    grafik_1(zu, ohne_personal, ges(real), ges(best))
    grafik_2(konto(*LEITSTELLE_HALLE))


# ------------------------------------------------------------------ Grafiken
def grafik_1(zu, op, real, best):
    svg = g.Svg("Der Zuschuss besteht nur aus Personal, die übrigen Kosten sind durch Einnahmen gedeckt",
                "Zuschuss mit und ohne Personal in Mio. EUR, Ist 2020–2025, Plan 2026–2030, erwarteter Pfad ohne Personal bis 2032", b=760, h=310)
    jahre = list(range(2020, ZIEL + 1))
    x, y = g.linien(svg, [dict(name="", werte={j: zu[j] for j in IST}, farbe=g.TEXT)], jahre, vmin=-4, vmax=16, oben=30, unten=260, links=60, rechts=610)
    svg.pfad([(x(j), y(zu[j])) for j in range(2025, 2031)], g.IST, 2.2, g.STRICH_PLAN)
    svg.pfad([(x(j), y(op[j])) for j in IST], "#0c6466", 2.2)
    svg.pfad([(x(j), y(op[j])) for j in range(2025, 2028)], "#0c6466", 2.2, g.STRICH_PLAN)
    svg.pfad([(x(j), y(real[j])) for j in range(2027, ZIEL + 1)], g.GUT, 2.2)
    for j, v, t in ((2020, zu[2020], "start"), (2025, zu[2025], "middle"), (2027, zu[2027], "middle"), (2030, zu[2030], "middle")):
        svg.punkt(x(j), y(v), g.TEXT if j <= 2025 else g.IST)
        svg.text(x(j), y(v) - 10, g.de(v), 11.5, g.TEXT, t, 600)
    svg.text(x(2022), y(zu[2022]) + 26, "Zuschuss mit Personal", 11.5, g.TEXT, "middle")
    svg.text(x(2022), y(1.2), "Zuschuss ohne Personal", 11.5, g.TEXT, "middle")
    svg.text(x(2020), y(op[2020]) + 18, g.de(op[2020]), 11.5, g.TEXT)
    svg.text(x(2027), y(op[2027]) + 18, g.de(op[2027]), 11.5, g.TEXT, "middle", 600)
    assert real == best
    svg.text(x(ZIEL) + 6, y(real[ZIEL]) + 4, f"erwartet {g.de(real[ZIEL])}", 11.5, g.TEXT, w=600)
    g.legende(svg, 60, 303, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"), ("ohne Personal", "#0c6466", "linie"), ("erwartet ohne Personal", g.GUT, "linie")])
    svg.schreibe(AUS / "grafiken" / "D02-ORDG_1.svg")


def grafik_2(halle):
    svg = g.Svg("Der Kostenanteil an der Leitstelle Halle hat sich seit 2020 verdoppelt",
                "Erstattung des Kreises an die Stadt Halle in TEUR, Ist 2020–2025, Plan 2026–2030", b=760, h=220)
    oben, unten, links, rechts = 30, 175, 60, 740
    y = g.achse_y(svg, 0, 800, 200, oben, unten, links, rechts, einheit="TEUR")
    breite = (rechts - links) / len(halle)
    for i, (j, v) in enumerate(sorted(halle.items())):
        t, x = v * 1000, links + breite * i + breite * 0.2
        svg.rect(x, y(t), breite * 0.6, unten - y(t), g.IST if j <= 2025 else g.IST_HELL, None if j <= 2025 else g.IST, None if j <= 2025 else "4 3")
        svg.text(x + breite * 0.3, y(t) - 6, g.de(t, 0), 11.5, g.TEXT, "middle", 600 if j in (2020, 2025, 2030) else None)
        svg.text(x + breite * 0.3, unten + 17, str(j), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 213, [("Ist", g.IST, "flaeche"), ("Plan HH 2027", g.IST_HELL, "flaeche")])
    svg.schreibe(AUS / "grafiken" / "D02-ORDG_2.svg")


if __name__ == "__main__":
    main()
