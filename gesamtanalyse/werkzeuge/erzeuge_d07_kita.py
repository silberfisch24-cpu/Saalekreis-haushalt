"""Sonderkapitel Teil D „Kindertagesbetreuung“ (TH 07, Produkt 36111): Daten und Grafiken.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_d07_kita.py

Liest
  - db/haushalt*.sqlite: Produkt 36111, Ergebnisplan Zeilen 10, 11, 17, 25 und Konten.
  - TH07/eingabe/kita_kinder.csv: betreute Kinder am 1. März (Statistisches Landesamt, Bericht 6K504, Tabelle 10).
  - TH07/eingabe/kita_pauschalen.csv: Kreispauschalen § 12a KiFöG, Zahlungen, übernommene Elternbeiträge (Haushaltspläne).
  - TH07/eingabe/kita_prognose.csv: Bevölkerung nach Alter (Statistisches Landesamt, 6A111, 8. Prognose).
  - TH07/eingabe/kita_prognose_kreis.csv: Bevölkerung nach Alter laut Kita-Bedarfsplan 2027+ des Kreises, Tabelle 7 (Grundlage der Erwartung).
  - TH07/eingabe/kita_gemeinden.csv: Plätze, Belegung und Bedarf je Gemeinde (Kita-Bedarfsplan 2027+).
  - TH07/eingabe/kita_vergleich.csv: Elternbeiträge und Kreisanteil im Burgenlandkreis und in Mansfeld-Südharz (Planwerte 2026).
  - TH07/eingabe/kita_vergleich_kinder.csv und analysen/vergleichskreise/auswertung/ergebnis.csv: Zuschuss (Ansatz 2026) je Einwohner und je Kind
    in sechs Landkreisen. Nur Vergleich, geht nicht in die Rechnung ein.
  - analysen/szenarien/out/t19_bloecke.csv: Realszenario Jugend ohne Personal (Abgleich, keine Doppelzählung).
Schreibt
  - TH07/daten/D07-KITA.json und TH07/grafiken/D07-KITA_1.svg (Zuschuss bis 2032), D07-KITA_2.svg (Kinder und Pauschale)

Rechenregeln
  - Kreispauschale(t) = 12 × Satz(t) × Kinder am 1. März des Vorjahres (§ 12a KiFöG). Kinder ab 6 Jahren, die noch nicht zur
    Schule gehen, zählen zum höheren Satz; ihr Anteil an den 3- bis 6-Jährigen folgt aus den Zahlungen 2023–2025.
  - Kinder bis 2032: Stand 1. März 2026 × Entwicklung der Altersgruppe laut Prognose des Kreises (Kita-Bedarfsplan), Betreuungsquote unverändert.
  - Gegenprobe mit der Prognose des Landes: Ende 2025 lebten weniger Kinder unter 3 im Kreis als dort vorausberechnet; dieser Abstand wandert
    mit den Jahrgängen in die höheren Altersgruppen.
  - Satz: +3,5 % im Jahr (DOKUPRAXIS B5). Elternbeiträge je Kind: Anstieg 2022–2025 fort. Übriges: Tarif 3,5 %. Die Zuweisung
    § 13a endet laut Plan 2026.
  - Maßnahme ist nur, was belegt gestaltbar ist: Auszahlung nach aktuelleren Belegungszahlen (§ 12a Abs. 4 KiFöG), ab 2028, nur Best Case.
    Die Entlastung durch weniger Kinder ist Entwicklung, keine Maßnahme. Zielpfad: Plan 2027 × 1,035 je Jahr.
  - Personal wird mit dem Tarif fortgeschrieben, eine Einsparung daran steht nur im Querschnitt Personal.
"""
import csv, json, sqlite3, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

AUS = REPO / "gesamtanalyse" / "D_einzelanalysen" / "TH07"
TARIF, START, ZIEL = 0.035, 2028, 2032
ZIELPFAD = 0.035               # Steuerungsseite: höchstes Wachstum aller Teilhaushalte zusammen, gemessen ab Plan 2027
MIO = 1e6


def lies(name):
    with (AUS / "eingabe" / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def r(x, n=3):
    return round(x, n) + 0.0


def rund_(d, n=4):
    return {j: r(v, n) for j, v in d.items()}


def wachstum(a, b, n):
    return (b / a) ** (1 / n) - 1


def haushalt():
    """Zeilen und Konten des Produkts; Ist aus dem jeweils jüngsten Plan, Plan ab 2026 aus HH 2027."""
    zeilen, konten, belege = {}, {}, {}
    for db in sorted((REPO / "db").glob("haushalt*.sqlite")):
        with sqlite3.connect(db) as c:
            for jahr, art, z, konto, b, d, s in c.execute(
                    """SELECT jahr, art, zeile_nr, sachkonto, betrag_eur, dokument_id, seite FROM wert
                       WHERE produkt_nr='36111' AND plan='Ergebnisplan' AND (art='Ergebnis' OR dokument_id='HH2027_T1')"""):
                if konto:
                    konten[jahr, konto] = b
                else:
                    zeilen[jahr, z] = b
                    if z == 25:
                        belege[jahr] = f"{d} S. {s}"
    return zeilen, konten, belege


def main():
    zeilen, konten, belege = haushalt()
    zuschuss = {j: -zeilen[j, 25] / MIO for j in range(2020, 2031)}
    kosten = {j: zeilen[j, 17] / MIO for j in range(2020, 2031)}

    def k(j, *nummern):
        return sum(konten.get((j, n), 0.0) for n in nummern) / MIO

    # Weitergeleitete Pauschalen (Land und Kreis) abzüglich Landeszuweisung = eigener Anteil des Kreises
    def eigen(j):
        return k(j, "531207", "531700", "531809", "531118") - k(j, "414107")

    kinder = {int(x["jahr"]): x for x in lies("kita_kinder.csv")}
    K = {j: [int(x["unter_3"]), int(x["von_3_bis_6"]), int(x["von_6_bis_11"]) + int(x["von_11_bis_14"])] for j, x in kinder.items()}
    pausch = {int(x["jahr"]): x for x in lies("kita_pauschalen.csv")}
    satz = {j: [float(x["unter_3"]), float(x["von_3_bis_schule"]), float(x["hort"])] for j, x in pausch.items()}
    zahlung = {j: float(x["zahlung_kreis_eur"]) / MIO for j, x in pausch.items() if x["zahlung_kreis_eur"]}
    zahlung[2025] = eigen(2025)
    eltern = {j: float(x["elternbeitrag_eur"]) / MIO for j, x in pausch.items() if x["elternbeitrag_eur"]}
    ekinder = {j: int(x["kinder_elternbeitrag"]) for j, x in pausch.items() if x["kinder_elternbeitrag"]}

    # ------------------------------------------------ Modell Pauschale, Gegenprobe an den Zahlungen
    def pauschale(s, ki, anteil=0.0):
        return 12 * (sum(a * b for a, b in zip(s, ki)) + anteil * ki[1] * (s[1] - s[2])) / MIO

    def anteil_aus(j, ki):
        return (zahlung[j] - pauschale(satz[j], ki)) * MIO / 12 / (satz[j][1] - satz[j][2]) / ki[1]

    anteil = {j: anteil_aus(j, K[j - 1]) for j in range(2021, 2026)}
    noch_kita = sum(anteil[j] for j in (2023, 2024, 2025)) / 3
    probe = {j: pauschale(satz[j], K[j - 1], noch_kita) for j in range(2021, 2026)}

    # ------------------------------------------------ Ursachen 2020 → 2025
    s0 = [a * zahlung[2020] / pauschale(satz[2020], K[2019], noch_kita) for a in satz[2020]]   # Jahresdurchschnitt 2020
    s1 = [a * zahlung[2025] / pauschale(satz[2025], K[2024], noch_kita) for a in satz[2025]]
    menge = ((pauschale(s0, K[2024], noch_kita) - pauschale(s0, K[2019], noch_kita))
             + (pauschale(s1, K[2024], noch_kita) - pauschale(s1, K[2019], noch_kita))) / 2
    d_pausch = zahlung[2025] - zahlung[2020]
    personal = {j: (zeilen[j, 10] + zeilen.get((j, 11), 0.0)) / MIO for j in range(2020, 2031)}
    gast = {j: k(j, "545205") - k(j, "448203") for j in (2020, 2025, 2027)}
    p_netto = {j: personal[j] - k(j, "414105") for j in (2020, 2025, 2027)}
    zerl = {"pauschale_satz": d_pausch - menge, "pauschale_kinder": menge, "elternbeitraege": eltern[2025] - eltern[2020],
            "landeszuweisung_13a": k(2020, "414115") - k(2025, "414115"), "personal_netto": p_netto[2025] - p_netto[2020],
            "gastkinder_netto": gast[2025] - gast[2020]}
    zerl["uebriges"] = zuschuss[2025] - zuschuss[2020] - sum(zerl.values())

    # ------------------------------------------------ Kinder bis 2032
    prog = {int(x["stand_31_12"]): [int(x["unter_3"]), int(x["von_3_bis_6"]), int(x["von_6_bis_10"])] for x in lies("kita_prognose.csv")}
    quote = {j: float(kinder[j]["quote_unter_3"]) / 100 for j in kinder}
    abstand = (K[2026][0] / quote[2026]) / prog[2025][0]      # tatsächliche Kinder unter 3 Ende 2025 zu vorausberechneten

    def bevoelkerung(j, f):
        """Prognose, korrigiert um die schwächeren Jahrgänge ab Geburtsjahr 2023 (f = Abstand)."""
        teil36 = min(3, max(0, j - 2025)) / 3
        teil610 = min(4, max(0, j - 2028)) / 4
        return [prog[j][0] * f, prog[j][1] * (1 - teil36 + teil36 * f), prog[j][2] * (1 - teil610 + teil610 * f)]

    def kinderpfad(f=abstand, hort_plus=0.0, erholung=False):
        aus = {}
        basis = bevoelkerung(2025, abstand)
        for j in range(2026, ZIEL + 1):
            b = bevoelkerung(j - 1, f)
            if erholung and j > 2026:                          # Geburten ab 2026 wieder wie vorausberechnet
                n = min(3, j - 2026) / 3
                b[0] = prog[j - 1][0] * (n + (1 - n) * abstand)
            aus[j] = [K[2026][i] * b[i] / basis[i] for i in range(3)]
            aus[j][2] *= 1 + hort_plus * (j - 2026)
        return {**K, **aus}

    # Grundlage: Prognose des Kreises (Bedarfsplan 2027+). Der Plan stellt Kinder am 1. März der Bevölkerung vom 31.12. davor gegenüber.
    kreisprog = {int(x["jahr"]): [int(x["unter_3"]), int(x["von_3_bis_6"]), int(x["sechs"]) + int(x["von_7_bis_10"])] for x in lies("kita_prognose_kreis.csv")}
    ki_kreis = {**K, **{j: [K[2026][i] * kreisprog[j - 1][i] / kreisprog[2025][i] for i in range(3)] for j in range(2027, ZIEL + 1)}}

    # ------------------------------------------------ Zuschuss bis 2032
    je_kind = {j: eltern[j] * MIO / ekinder[j] for j in ekinder}
    g_eltern = wachstum(je_kind[2022], je_kind[2025], 3)
    e_anteil = ekinder[2025] / sum(K[2025])
    rest_andere = zuschuss[2025] - zahlung[2025] - eltern[2025] - p_netto[2025] - gast[2025] + k(2025, "414115")

    def pfad(ki, satz_plus=TARIF, eltern_ab=None, aktuelle_zahlen=False, eltern_sprung=0.0):
        aus, ek = {}, je_kind[2025]
        for j in range(2026, ZIEL + 1):
            s = satz[2026] if j == 2026 else [a * (1 + satz_plus) ** (j - 2026) for a in satz[2026]]
            stand = ki[j] if aktuelle_zahlen and j >= START else ki[j - 1]
            ek *= 1 + (eltern_ab if eltern_ab is not None and j >= START else g_eltern)
            ek *= 1 + (eltern_sprung if j == START else 0.0)     # neue Entgeltverträge heben die Elternbeiträge einmalig
            n = j - 2025
            teile = {"pauschale": pauschale(s, stand, noch_kita), "elternbeitraege": e_anteil * sum(ki[j]) * ek / MIO,
                     "uebriges": (p_netto[2025] + gast[2025] + rest_andere) * (1 + TARIF) ** n
                     - (k(2026, "414115") if j == 2026 else 0.0)}
            aus[j] = {**teile, "zuschuss": sum(teile.values())}
        return aus

    # Hortanteil nach der Planungsquote des Bedarfsplans (Tabellen 8 und 10): 42,1 % im Jahr 2026, 46 % ab 2031
    hortplan = {2027: 43.0, 2028: 43.75, 2029: 44.5, 2030: 45.25, 2031: 46.0, 2032: 46.0}

    def mehr_hort(k_):
        return {j: [v[0], v[1], v[2] * hortplan[j] / 42.1] if j in hortplan else v for j, v in k_.items()}

    ki, ki_land = ki_kreis, kinderpfad()
    ohne = pfad(ki)
    real = ohne                                                # keine belegte eigene Maßnahme
    best = pfad(ki, aktuelle_zahlen=True)                      # Satzung: nur Möglichkeit, zählt nicht als Wirkung
    ein_punkt = pfad(ki, eltern_ab=g_eltern - 0.01)            # Rechengröße: Elternbeiträge je Kind ab 2028 einen Punkt langsamer
    ungunst = {
        "prognose_des_landes": pfad(ki_land),
        "satz_4_prozent": pfad(ki, satz_plus=0.04),
        "hortanteil_laut_bedarfsplan": pfad(mehr_hort(ki)),
        "elternbeitraege_sprung_10_prozent": pfad(ki, eltern_sprung=0.10),
        "alle_drei": pfad(mehr_hort(ki), satz_plus=0.04, eltern_sprung=0.10),
        "kinderzahl_bleibt": pfad({**K, **{j: K[2026] for j in range(2027, ZIEL + 1)}}),
    }
    z = lambda p: {j: v["zuschuss"] for j, v in p.items()}
    trend_rate = wachstum(zuschuss[2020], zuschuss[2025], 5)
    zuschuss_op = {j: zuschuss[j] - personal[j] for j in personal}         # Ist und Plan ohne Personal
    personal_pfad = {j: personal[2025] * (1 + TARIF) ** (j - 2025) for j in range(2025, ZIEL + 1)}
    ohne_p = lambda p: {j: v - personal_pfad[j] for j, v in p.items()}   # gerechnete Pfade ohne Personal
    trend = {j: zuschuss[2025] * (1 + trend_rate) ** (j - 2025) for j in range(2025, ZIEL + 1)}

    # Reserve und Abstände ohne Personal (Regel B0); Personal zählt nur im Querschnitt
    ziel = {j: zuschuss_op[2027] * (1 + ZIELPFAD) ** (j - 2027) for j in range(2027, ZIEL + 1)}

    def einordnung(p):
        """Zuschuss 2032 ohne Personal, Wachstum je Jahr und Reserve gegenüber dem Zielpfad (ab Plan 2027 ohne Personal)."""
        w = p[ZIEL]
        return {"zuschuss_2032": r(w, 4),
                "wachstum_ab_ist_2025": r(wachstum(zuschuss_op[2025], w, 7) * 100, 1), "wachstum_ab_plan_2027": r(wachstum(zuschuss_op[2027], w, 5) * 100, 1),
                "reserve_2032": r(ziel[ZIEL] - w, 4)}

    # Abgleich mit dem Realszenario: dort wächst der Block „Jugend ohne Personal“ ab Plan 2027 mit einer gemeinsamen Rate
    szen = {(x["jahr"], x["teilhaushalt"], x["zeile"]): float(x["betrag_mio"]) for x in csv.DictReader(
        (REPO / "analysen/szenarien/out/t19_bloecke.csv").open(encoding="utf-8"), delimiter=";")}
    jugend = {j: -szen[str(j), "07", "18"] - szen[str(j), "07", "10"] for j in (2020, 2025, 2027)}
    kita_op = {j: zuschuss[j] - personal[j] for j in (2020, 2025, 2027)}
    rate_jugend = wachstum(jugend[2020], jugend[2025], 5)
    rate_rest = wachstum(jugend[2020] - kita_op[2020], jugend[2025] - kita_op[2025], 5)
    ohne_personal = {2027: kita_op[2027], **{j: ohne[j]["zuschuss"] - personal[2025] * (1 + TARIF) ** (j - 2025) for j in range(START, ZIEL + 1)}}
    mit_personal = {2027: zuschuss[2027], **{j: ohne[j]["zuschuss"] for j in range(START, ZIEL + 1)}}
    kita_op_2032 = ohne_personal[ZIEL]
    gemeinsam = jugend[2027] * (1 + rate_jugend) ** 5
    getrennt = (jugend[2027] - kita_op[2027]) * (1 + rate_rest) ** 5 + kita_op_2032
    szenario = dict(jugend_ohne_personal=rund_(jugend), kita_ohne_personal=rund_(kita_op), rate_jugend_prozent=r(rate_jugend * 100, 1),
                    rate_jugend_ohne_kita_prozent=r(rate_rest * 100, 1), kita_2032_mit_rate_jugend=r(kita_op[2027] * (1 + rate_jugend) ** 5, 2),
                    kita_2032_erwartet=r(kita_op_2032, 2), jugend_2032_gemeinsam=r(gemeinsam, 2), jugend_2032_getrennt=r(getrennt, 2),
                    entlastung_2032=r(gemeinsam - getrennt, 2))

    # Vergleich mit Nachbarkreisen, nur Planwerte 2026: übernommene Elternbeiträge und Kreisanteil je betreutem Kind
    vergleich = [dict(kreis=v["kreis"], jahr=int(v["jahr"]), art=v["art"], elternbeitrag_je_kind=r(float(v["elternbeitraege_eur"]) / int(v["kinder_1_maerz"]), 0),
                      kreisanteil_je_kind=r(float(v["kreisanteil_pauschale_eur"]) / int(v["kinder_1_maerz"]), 0)) for v in lies("kita_vergleich.csv")]
    vergleich.append(dict(kreis="Saalekreis", jahr=2026, art="Plan", elternbeitrag_je_kind=r(k(2026, "545200", "545800", "545801") * MIO / sum(K[2026]), 0),
                          kreisanteil_je_kind=r(eigen(2026) * MIO / sum(K[2026]), 0)))

    # Bedarfsplan je Gemeinde: Summen und Abgleich mit der amtlichen Statistik und dem angesetzten Anteil der Sechsjährigen
    zahl = lambda x, n: int(x[n])
    felder = ("plaetze", "belegung", "krippe", "kindergarten", "hort", "bedarf_2027", "bedarf_2031")
    gemeinden = [dict(gemeinde=x["gemeinde"], **{n: zahl(x, n) for n in felder}, auslastung_prozent=r(zahl(x, "belegung") / zahl(x, "plaetze") * 100, 0),
                      freie_plaetze_2031=zahl(x, "plaetze") - zahl(x, "bedarf_2031")) for x in lies("kita_gemeinden.csv")]
    summe = {n: sum(x[n] for x in gemeinden) for n in felder + ("freie_plaetze_2031",)}
    belegung = dict(statistik_2026=sum(K[2026]), bedarfsplan_2026=summe["belegung"], kindergarten_bedarfsplan=summe["kindergarten"],
                    kindergarten_gerechnet=round(K[2026][1] * (1 + noch_kita)))

    # Kreisvergleich, Ansatz 2026: Zuschuss vor Verrechnung je Einwohner und je betreutem Kind (nur Befund)
    with (REPO / "analysen/vergleichskreise/auswertung/ergebnis.csv").open(encoding="utf-8") as f:
        ansatz = {x["kreis"]: x for x in csv.DictReader(f, delimiter=";") if x["code"] == "KITA"}
    je_kreis = []
    for v in lies("kita_vergleich_kinder.csv"):
        a, n = ansatz[v["kreis"]], int(v["kinder_1_maerz_2026"])
        betrag, einw = float(a["betrag_eur"]), int(a["einwohner"])
        je_kreis.append(dict(kreis=v["name"], zuschuss_eur=betrag, einwohner=einw, kinder=n, je_einwohner=r(betrag / einw, 2), je_kind=r(betrag / n, 0),
                             kinder_je_1000_einwohner=r(n / einw * 1000, 1), beleg_haushalt=a["quelle"], beleg_kinder=v["beleg"]))
    andere = {n: sorted(x[n] for x in je_kreis if x["kreis"] != "Saalekreis") for n in ("je_einwohner", "je_kind", "kinder_je_1000_einwohner")}
    vergleich_zuschuss = dict(hinweis="Planwerte (Ansatz 2026), Zuschuss vor Verrechnung; nur Vergleich, nicht im Modell", kreise=je_kreis,
                              median_andere={n: w[len(w) // 2] for n, w in andere.items()})

    # Regel B0: Abstand des Pfads 2032 zum Trend (ohne Personal), zerlegt in belegte Entwicklung und Rest.
    # Niveau Plan 2027, danach fünf Jahre mit der bereinigten Ist-Rate 2020–2025. Was der Plan 2027 schon enthält, zählt nicht (plan_niveau).
    # Zuweisung § 13a: 2020 flossen die Beträge für 2019 und 2020 (HH 2021 Teil I S. 62); üblich ist der Betrag des Jahres 2021
    doppelt_13a = k(2020, "414115") - k(2021, "414115")
    rate_op = wachstum(kita_op[2020] + doppelt_13a, kita_op[2025], 5)
    trend_op = kita_op[2027] * (1 + rate_op) ** (ZIEL - 2027)
    gleich_viele = pfad({**K, **{j: K[2025] for j in range(2026, ZIEL + 1)}})
    weniger_kinder = ohne[ZIEL]["zuschuss"] - gleich_viele[ZIEL]["zuschuss"]
    # Aufteilung: Kinder, nach denen 2027 gezahlt wird (Pauschale: 1. März 2026, Elternbeiträge: 2027), als Zwischenstand
    stand_2027 = (pfad({**K, **{j: K[2026] for j in range(2027, ZIEL + 1)}})[ZIEL]["pauschale"]
                  + pfad({**ki, **{j: ki[2027] for j in range(2028, ZIEL + 1)}})[ZIEL]["elternbeitraege"])
    kinder_ab_2027 = ohne[ZIEL]["pauschale"] + ohne[ZIEL]["elternbeitraege"] - stand_2027
    kinder_bis_2027 = weniger_kinder - kinder_ab_2027
    # Probe, mit welcher Kinderzahl der Plan 2027 rechnet
    probe_plan = dict(pauschale_plan_2027=r(eigen(2027), 3), mit_kindern_1_maerz_2025=r(gleich_viele[2027]["pauschale"], 3),
                      mit_kindern_1_maerz_2026=r(ohne[2027]["pauschale"], 3), beleg="HH2027_T1 S. 76 (2026 gezahlte Beträge plus 3,5 %), S. 629–630",
                      text="Der Plan 2027 entspricht der Kinderzahl vom 1. März 2025. Der Rückgang danach steckt nicht im Planniveau.")
    ende_13a = k(2025, "414115")
    rest_trend = ohne_personal[ZIEL] - trend_op - weniger_kinder
    komma = lambda v, n=4: f"{v:.{n}f}".replace(".", ",")
    posten = [
        ("entwicklung", kinder_bis_2027, "StaLA_6K504_2026-A S. 24–25; HH2027_T1 S. 76, 629–630; KT_2026-10-28_BV015-2026_Anl_Kita-Bedarfsplan-2027plus S. 25–26",
         "Weniger betreute Kinder bis 2027 gegenüber dem 1. März 2025, überwiegend amtlich gezählt (1. März 2026). Im Plan 2027 nicht enthalten (planprobe_kinder), wirkt deshalb erst nach 2027."),
        ("entwicklung", kinder_ab_2027, "KT_2026-10-28_BV015-2026_Anl_Kita-Bedarfsplan-2027plus S. 25–26",
         "Weniger betreute Kinder 2027 bis 2032: eigene Rechnung mit der Bevölkerungsprognose des Kreises bei gleichem Anteil betreuter Kinder. "
         f"Steigt der Hortanteil wie im Bedarfsplan geplant, liegt der Pfad 2032 um {komma(pfad(mehr_hort(ki))[ZIEL]['zuschuss'] - ohne[ZIEL]['zuschuss'], 2)} Mio. EUR höher."),
        ("plan_niveau", ende_13a, "HH2027_T1 S. 629; KiFöG LSA § 13a", "Die Zuweisung des Landes nach § 13a endet 2026, Betrag des Jahres 2025. Im Plan 2027 schon mit null angesetzt, zählt deshalb nicht."),
        ("fortschreibung", rest_trend, "", "Rest: Sätze und Übriges mit 3,5 % im Jahr, Elternbeiträge je Kind wie 2022 bis 2025, statt des Trends aller Teile zusammen."),
    ]
    abweichung = dict(
        trend_2032=r(trend_op, 4),
        trend_rechnung=f"Plan 2027 ohne Personal {komma(kita_op[2027])} × (1 + {komma(rate_op * 100, 2)} %)^5; Rate aus Ist 2020 {komma(kita_op[2020])} + doppelt gezahlte Zuweisung {komma(doppelt_13a)} bis Ist 2025 {komma(kita_op[2025])}",
        einmaleffekte=[dict(jahr=2020, mio=r(-doppelt_13a, 4), typ="einmalig", beleg="HH2021_T1 S. 62; HH2022_E S. 595; HH2023_HP S. 607",
                            text="Zuweisung § 13a für zwei Jahre (2019 und 2020) in einem Jahr; minderte den Zuschuss 2020")],
        posten=[dict(art=a, real_mio=r(v, 4), best_mio=r(v, 4), beleg=b, text=t) for a, v, b, t in posten],
        planprobe_kinder=probe_plan)

    wirk = lambda p: {j: r(ohne[j]["zuschuss"] - p[j]["zuschuss"]) for j in range(START, ZIEL + 1)}
    rund = lambda p, n=4: {j: r(v, n) for j, v in p.items()}
    daten = dict(
        titel="Kindertagesbetreuung", status="vorläufig", basis="Plan 2027", start="Haushalt 2028",
        produkte={"36111": {w: {j: 0.0 for j in range(START, ZIEL + 1)} for w in ("wirkung_real", "wirkung_best")}},   # keine Maßnahme angesetzt
        wirkung_bezug="Eigene Maßnahmen gegenüber dem erwarteten Zuschuss, nicht gegenüber Trend oder Zielpfad; Reserven und Abstände ohne Personal",
        pfad_zuschussbedarf={"36111": dict(                     # Regel B0: Start Plan 2027, ab 2028 Erwartung; Best Case gleich, weil keine Maßnahme belegt ist
            personal_2027=r(personal[2027], 4), personal_beleg=belege[2027],
            ohne_personal={f: rund(ohne_personal) for f in ("real", "best")}, mit_personal={f: rund(mit_personal) for f in ("real", "best")},
            abweichung_trend=abweichung)},
        grundrechnung=dict(kosten_2020=r(kosten[2020], 4), kosten_2025=r(kosten[2025], 4), zuschuss_2020=r(zuschuss[2020], 4),
                           zuschuss_2025=r(zuschuss[2025], 4), art_2020="vorläufiges Ist",
                           kosten_prozent_je_jahr=r(wachstum(kosten[2020], kosten[2025], 5) * 100, 1),
                           zuschuss_steigerung_prozent=r((zuschuss[2025] / zuschuss[2020] - 1) * 100, 1),
                           zuschuss_prozent_je_jahr=r(trend_rate * 100, 1)),
        zuschuss=rund(zuschuss), kosten=rund(kosten), belege_zuschuss=belege,
        zusammensetzung_2025=dict(pauschale=r(zahlung[2025]), elternbeitraege=r(eltern[2025]), personal_netto=r(p_netto[2025]),
                                  gastkinder_netto=r(gast[2025]), landeszuweisung_13a=r(-k(2025, "414115")), uebriges=r(rest_andere),
                                  anteil_pauschale_prozent=r(zahlung[2025] / zuschuss[2025] * 100, 0),
                                  anteil_elternbeitraege_prozent=r(eltern[2025] / zuschuss[2025] * 100, 0),
                                  rueckzahlung_land_2025=r(k(2025, "531118"))),
        ursachen_2020_2025=rund(zerl), pauschale_zahlung=rund(zahlung), elternbeitraege=rund(eltern), elternbeitrag_je_kind=rund(je_kind, 0),
        elternbeitrag_kinder=ekinder, pauschalsaetze=satz,
        satz_wachstum_2020_2025_prozent=r(wachstum(sum(s0), sum(s1), 5) * 100, 1), satz_wachstum_2022_2026_prozent=r(wachstum(satz[2022][0], satz[2026][0], 4) * 100, 1),
        modell=dict(anteil_noch_nicht_schule=rund(anteil, 3), angesetzt=r(noch_kita), gegenprobe=rund(probe),
                    abweichung_prozent={j: r((probe[j] / zahlung[j] - 1) * 100, 1) for j in probe},
                    anteil_mit_zahlen_des_laufenden_jahres={j: r(anteil_aus(j, K[j])) for j in range(2021, 2026)},
                    abstand_geburten=r(abstand, 3), elternbeitrag_wachstum_2022_2025=r(g_eltern * 100, 1)),
        kinder={j: [round(v) for v in ki[j]] + [round(sum(ki[j]))] for j in sorted(ki)},
        kinder_prognose_land={j: [round(v) for v in ki_land[j]] + [round(sum(ki_land[j]))] for j in range(2026, ZIEL + 1)},
        pfad_prognose_land=rund(z(ungunst["prognose_des_landes"])),
        gemeinden=gemeinden, gemeinden_summe=summe, gegenprobe_belegung=belegung,
        kinder_rueckgang_2026_2031_prozent=r((sum(ki[2031]) / sum(ki[2026]) - 1) * 100, 0),
        pfade=dict(trend=rund(trend), realistisch=rund(z(real)), best=rund(z(best)),
                   teile_realistisch={j: rund(v) for j, v in real.items()}, teile_best={j: rund(v) for j, v in best.items()}),
        erreichbares_wachstum={"KITA": dict(                    # Reserve gegenüber dem Zielpfad, keine Wirkung
            name="Kindertagesbetreuung", produkte=["36111"], zaehlt_im_querschnitt_personal=False, zuschuss_2020=r(zuschuss[2020]), zuschuss_2025=r(zuschuss[2025]),
            plan_2027=r(zuschuss[2027]), plan_2030=r(zuschuss[2030]), anstieg_2020_2025=r(zuschuss[2025] - zuschuss[2020]),
            wachstum_2020_2025=r(trend_rate * 100, 1), wachstum_2025_2027=r(wachstum(zuschuss[2025], zuschuss[2027], 2) * 100, 1),
            finanzplan_2027_2030=r(wachstum(zuschuss[2027], zuschuss[2030], 3) * 100, 1), personal_2027=r(personal[2027]),
            erreichbar_ab_2027={f: einordnung(ohne_p(z(ohne)))["wachstum_ab_plan_2027"] for f in ("real", "best")},
            bezug="zuschuss_2032, zielpfad_2032 und Reserve ohne Personal", zuschuss_2032={f: r(ohne_personal[ZIEL]) for f in ("real", "best")}, zielpfad_2032=r(ziel[ZIEL]),
            reserve_jahr={f: {j: r(ziel[j] - ohne_personal[j], 2) for j in range(START, ZIEL + 1)} for f in ("real", "best")},
            reserve_2032={f: einordnung(ohne_p(z(ohne)))["reserve_2032"] for f in ("real", "best")})},
        zielpfad=dict(bezug="Zuschuss ohne Personal, Start Plan 2027; Trend ab Plan 2027 mit der um den Einmaleffekt 2020 bereinigten Ist-Rate", vorgabe_prozent=r(ZIELPFAD * 100, 1), pfad=rund(ziel), trend=einordnung({ZIEL: trend_op}),
                      realistisch=einordnung(ohne_p(z(real))), best=einordnung(ohne_p(z(best)))),
        gegenprobe_unguenstig={n: einordnung(ohne_p(z(p))) for n, p in ungunst.items()},
        hebel=dict(satzung_nicht_angesetzt=wirk(best), elternbeitraege_je_punkt=wirk(ein_punkt),
                   zahlungswirksam=True),
        realszenario=szenario, vergleich=vergleich, vergleich_zuschuss=vergleich_zuschuss,
        gegenprobe_plan={j: dict(plan=r(zuschuss_op[j], 4), erwartet=r(ohne_p(z(ohne))[j], 4), differenz=r(zuschuss_op[j] - ohne_p(z(ohne))[j], 4),
                                 pauschale_plan=r(eigen(j), 4), pauschale_erwartet=r(ohne[j]["pauschale"], 4)) for j in range(2026, 2031)},
        gegenprobe_plan_bezug="plan, erwartet und differenz ohne Personal",
    )
    g.speichere(AUS, "D07-KITA", daten, erzeugt_von="gesamtanalyse/werkzeuge/erzeuge_d07_kita.py")
    grafik_1(zuschuss_op, ziel, ohne_p(z(real)), ohne_p(z(ungunst["alle_drei"])))
    grafik_2(ki, ohne, zahlung)
    print(json.dumps({n: daten[n] for n in ("zusammensetzung_2025", "ursachen_2020_2025", "modell", "kinder", "pfade", "zielpfad", "gegenprobe_unguenstig",
                                            "hebel", "realszenario", "vergleich", "gegenprobe_plan", "satz_wachstum_2020_2025_prozent", "elternbeitrag_je_kind")}, ensure_ascii=False))


# ------------------------------------------------------------------ Grafiken
def grafik_1(zuschuss, ziel, real, ungunst):
    svg = g.Svg("Der Kita-Zuschuss ohne Personal bleibt bis 2032 fast gleich, weil weniger Kinder kommen",
                "Zuschussbedarf ohne Personal: Ist 2020–2025, Plan 2026–2030, Zielpfad und erreichbarer Pfad bis 2032", b=760, h=330)
    jahre = list(range(2020, ZIEL + 1))
    ist = {j: zuschuss[j] for j in range(2020, 2026)}
    x, y = g.linien(svg, [dict(name="", werte=ist, farbe=g.TEXT)], jahre, vmin=0, vmax=ziel[ZIEL] * 1.08, oben=30, unten=280, links=60, rechts=610)
    svg.pfad([(x(j), y(v)) for j, v in ziel.items()], "#0c6466", 2.2)
    svg.pfad([(x(j), y(zuschuss[j])) for j in range(2025, 2031)], g.IST, 2.2, g.STRICH_PLAN)
    svg.pfad([(x(2025), y(zuschuss[2025]))] + [(x(j), y(real[j])) for j in range(2026, ZIEL + 1)], g.GUT, 2.2)
    svg.pfad([(x(2025), y(zuschuss[2025]))] + [(x(j), y(ungunst[j])) for j in range(2026, ZIEL + 1)], g.SCHLECHT, 1.6, "3 3")
    svg.text(x(ZIEL) + 6, y(ungunst[ZIEL]) - 3, f"ungünstig {g.de(ungunst[ZIEL])}", 11.5, g.SCHLECHT, w=600)
    svg.text(x(ZIEL) + 6, y(ziel[ZIEL]) + 4, f"Zielpfad {g.de(ziel[ZIEL])}", 11.5, "#0c6466", w=600)
    svg.text(x(ZIEL) + 6, y(real[ZIEL]) + 5, f"erwartet {g.de(real[ZIEL])}", 11.5, g.GUT, w=600)
    svg.text(x(2029), y(zuschuss[2030]) - 7, f"Plan 2030: {g.de(zuschuss[2030])}", 11.5, g.IST, "end")
    svg.text(x(2020) + 6, y(ist[2020]) + 20, g.de(ist[2020]), 11.5, g.TEXT)
    svg.text(x(2025), y(ist[2025]) + 22, f"Ist 2025: {g.de(ist[2025])}", 11.5, g.TEXT, "middle", 600)
    g.legende(svg, 60, 322, [("Ist", g.TEXT, "linie"), ("Plan HH 2027", g.IST, "linie_plan"), ("Zielpfad 3,5 % ab Plan 2027", "#0c6466", "linie"),
                             ("erwartet", g.GUT, "linie"), ("ungünstig", g.SCHLECHT, "linie_plan")])
    svg.schreibe(AUS / "grafiken" / "D07-KITA_1.svg")


def grafik_2(ki, ohne, zahlung):
    svg = g.Svg("Bei den Jüngsten ist der Rückgang schon da, Kindergarten und Hort folgen",
                "Betreute Kinder am 1. März nach Alter, 2018–2026 gezählt, danach nach der Bevölkerungsprognose des Kreises", b=760, h=250)
    jahre = list(range(2018, ZIEL + 1))
    farben = (g.GUT, "#0c6466", g.IST)
    reihen = []
    for i, f in enumerate(farben):
        reihen.append(dict(name="", werte={j: ki[j][i] for j in jahre if j <= 2026}, farbe=f))
        reihen.append(dict(name="", werte={j: ki[j][i] for j in jahre if j >= 2026}, farbe=f, strich=g.STRICH_PLAN, hohl=True))
    x, y = g.linien(svg, reihen, jahre, vmin=0, vmax=7500, oben=30, unten=205, links=60, rechts=610, einheit="Kinder", nk=0)
    for i, (n, f) in enumerate(zip(("unter 3 Jahre", "3 bis 6 Jahre", "Schulkinder (Hort)"), farben)):
        svg.text(x(ZIEL) + 8, y(ki[ZIEL][i]) + 4, f"{n}: {g.de(ki[ZIEL][i], 0)}", 11.5, f, w=600)
        svg.text(x(2026), y(ki[2026][i]) - 10, g.de(ki[2026][i], 0), 11.5, f, "middle")
    g.legende(svg, 60, 243, [("gezählt am 1. März", g.TEXT, "linie"), ("Berechnung nach der Prognose", g.TEXT, "linie_plan")])
    svg.schreibe(AUS / "grafiken" / "D07-KITA_2.svg")


if __name__ == "__main__":
    main()
