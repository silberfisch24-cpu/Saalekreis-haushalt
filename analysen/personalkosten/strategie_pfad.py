"""Jahrespfad der Personalstrategie 2027–2032 (T25) für die Abschlussrechnung T19.

Erzeugt
- analysen/personalkosten/out/personalstrategie_pfad.csv  (Bausteine je Jahr)
- analysen/szenarien/personal_t25.json                     (Eingabe für erzeuge_t19_*.py; Entlastung positiv)

Rechnung (Mio. EUR nominal, gegen den Trendpfad Teil 6 = T19 B1-a):
- Trend besetzte Stellen: Stand 30.06.2026 (HH2027_T1 S. 38) × (1 + g_m)^(J − 2027),
  g_m = besetzte Stellen 30.06.2020 → 30.06.2025 (Stellenplan Teil A + B, T25.1-Erfassung).
  Der Trendpfad M0 = Tarif × Stellen × Rest ist auf B1-a kalibriert (Rest g_r so, dass M0 = B1-a);
  die Wirkung zählt nur die Menge × Kosten je Stelle (DOKUPRAXIS B5: Ist 2025 × 1,035^(J − 2025)).
- realistisch: Netto-Stopp ab 01.04.2027 auf dem Stand 31.03.2027 (Stand 30.06.2026 + ¾ Jahr Trend),
  Altersabgänge (HH2027_T1 S. 41, 2027: 4 × ¾) ohne Fallsteuerung HzE zu 50 % nicht nachbesetzt.
- best: linearer Abbau vom Stand 31.03.2027 auf Stand 30.06.2026 − (Soll 2027 − Soll 2022) bis 2032.
- kleinere Schritte (wie Dämpfungspaket erweiterung.py): halbierte Strukturdrift + Altersabgänge 3 Monate später
  nachbesetzt (nur Renten, deren Stelle beim linearen Abbau nicht wegfällt).
- 2027 = 0: der Trend setzt 2027 auf den Ansatz.

Abgleich mit B1-a (T19 erzeuge_t19.py: Menge 0,95 %/J, Preis 4,92 %/J): Gesamtrate gleich (5,92 %/J), Aufteilung anders.
T19 liest die Ist-Besetzung aus der Vorberichtszeile „jeweils zum 30.06. des Vorjahres“ unter dem Planjahr
(HH2027_T1 S. 38: Spalte 2025 = 858,831 = Stand 30.06.2024) und misst so 30.06.2019 → 30.06.2024. T25 misst
30.06.2020 → 30.06.2025, zeitgleich mit dem Personalaufwand Ist 2020 → 2025 und mit der Kostenbasis je Stelle
(Ist 2025 / 879,862 = Stand 30.06.2025, wie T19 selbst). Daher bleibt g_m = 1,72 %. Empfindlichkeit
(out/personalstrategie_sensitivitaet.csv): Menge 0,95 % → 2032 realistisch −1,4 / Best −2,0 Mio.;
zusätzlich Preis 4,92 % für die Kosten je Stelle → −4,1 / −4,2 Mio.
"""
import csv, json, pathlib, sys

HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import erweiterung as e   # noqa: E402

OUT = HIER / "out"
JSON = e.ROOT / "analysen" / "szenarien" / "personal_t25.json"
START_MONATE = 9 / 12          # 30.06.2026 → 31.03.2027 (Netto-Stopp ab 01.04.2027)
RENTEN_ANTEIL = 0.5            # realistisch: Hälfte der Altersabgänge nicht nachbesetzt
RENTEN_2027 = 4                # HH2027_T1 S. 41 (Abgänge 2027), wirksam ab 01.04. → × ¾
JAHRE = range(2027, 2033)


def pfad(menge=None, preis=e.TARIF_AB_2028):
    """Entlastung je Jahr; menge/preis nur für die Empfindlichkeit (Standard: g_m beobachtet, B5-Preis)."""
    _, z10 = e.konten()
    bes_a, bes_b = e.stellen("A", "besetzt_30_06"), e.stellen("B", "besetzt_30_06")
    soll_a, soll_b = e.stellen("A", "soll"), e.stellen("B", "soll")
    bes = {j: sum(bes_a[j].values()) + sum(bes_b[j].values()) for j in bes_a if j in bes_b}
    soll = {j: sum(soll_a[j].values()) + sum(soll_b[j].values()) for j in soll_a if j in soll_b}
    t19 = {(z["szenario"], int(z["jahr"])): float(z["personal"]) for z in e.lies(e.T19)}
    g_m = e.cagr(bes[2020], bes[2025], 5) if menge is None else menge
    g_b1 = e.cagr(t19[("B1-a", 2027)], t19[("B1-a", 2032)], 5)
    g_r = (1 + g_b1) / ((1 + preis) * (1 + g_m)) - 1
    b0 = bes[2026]                                   # besetzt 30.06.2026 = Stand im Plan 2027
    je25 = z10[2025] / e.BESETZT_2025
    je = lambda j: je25 * (1 + preis) ** (j - 2025)
    trend = {j: b0 * (1 + g_m) ** (j - 2027) for j in JAHRE}
    stand = b0 * (1 + g_m) ** START_MONATE
    with open(e.TSP, encoding="utf-8") as fh:
        tsp = [z for z in csv.DictReader(fh, delimiter=";") if z["haushaltsjahr"] == "2027"]
    anteil = 1 - sum(float(z["ist_30_06_vj"]) for z in tsp if z["produkt_nr"] in e.AUSGENOMMEN) / b0
    renten = {2027: RENTEN_2027 * 0.75, **e.ABGAENGE_ALTER}
    rk = lambda j: RENTEN_ANTEIL * anteil * sum(renten[y] for y in range(2027, j + 1))
    ziel = b0 - (soll[2027] - soll[2022])
    real = {j: 0.0 if j == 2027 else (stand - rk(j) - trend[j]) * je(j) / 1e6 for j in JAHRE}
    best = {j: 0.0 if j == 2027 else (stand - (stand - ziel) * (j - 2027) / 5 - trend[j]) * je(j) / 1e6 for j in JAHRE}
    p27 = z10[2027] / 1e6
    k = lambda r: (1 + preis) * (1 + g_m) * (1 + r)
    drift = {j: p27 * (k(g_r / 2) ** (j - 2027) - k(g_r) ** (j - 2027)) for j in JAHRE}
    abbau_jahr = (soll[2027] - soll[2022]) / 5
    wieder = {j: 0.0 if j == 2027 else -max(0.0, e.ABGAENGE_ALTER[j] - abbau_jahr) * e.WIEDERBESETZUNG_MONATE / 12 * je(j) / 1e6
              for j in JAHRE}
    klein = {j: drift[j] + wieder[j] for j in JAHRE}
    return g_m, g_r, stand, ziel, trend, real, best, klein


def main():
    g_m, g_r, stand, ziel, trend, real, best, klein = pfad()
    zeilen = [{"jahr": j, "trend_besetzt": round(trend[j], 1), "realistisch_netto_stopp_mio": round(real[j], 2),
               "best_case_mio": round(best[j], 2), "kleinere_schritte_mio": round(klein[j], 2),
               "realistisch_gesamt_mio": round(real[j] + klein[j], 2), "best_case_gesamt_mio": round(best[j] + klein[j], 2)}
              for j in JAHRE]
    e.schreibe("personalstrategie_pfad.csv", zeilen)
    js = {"quelle": "T25 Personalstrategie (analysen/personalkosten/strategie_pfad.py): Netto-Stopp ab 01.04.2027 plus "
                    "kleinere Schritte; Entlastung gegen Trend B1-a, Mio. EUR nominal; 2027 = 0",
          "realistisch": {str(z["jahr"]): -z["realistisch_gesamt_mio"] for z in zeilen if z["jahr"] >= 2028},
          "best": {str(z["jahr"]): -z["best_case_gesamt_mio"] for z in zeilen if z["jahr"] >= 2028}}
    sens = []
    for name, menge, preis in (("T25 (Menge 1,72 %, Preis 3,5 %)", None, e.TARIF_AB_2028),
                               ("Menge wie B1-a 0,95 %", 0.0095, e.TARIF_AB_2028),
                               ("Menge 0,95 % und Preis 4,92 % wie B1-a", 0.0095, 0.0492)):
        _, _, _, _, _, r, b, kl = pfad(menge, preis)
        sens.append({"variante": name, "realistisch_2032": round(-(r[2032] + kl[2032]), 2),
                     "best_2032": round(-(b[2032] + kl[2032]), 2),
                     "realistisch_2028_32": round(-sum(r[j] + kl[j] for j in JAHRE), 2),
                     "best_2028_32": round(-sum(b[j] + kl[j] for j in JAHRE), 2)})
    e.schreibe("personalstrategie_sensitivitaet.csv", sens)
    JSON.write_text("{\n" + ",\n".join(f' {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}'
                                          for k, v in js.items()) + "\n}\n", encoding="utf-8")
    print(f"g_m {100 * g_m:.2f} %/J, g_r {100 * g_r:.2f} %/J, Stand 31.03.2027 {stand:.1f}, Ziel {ziel:.1f}")
    print("realistisch", js["realistisch"], "best", js["best"])


if __name__ == "__main__":
    main()
