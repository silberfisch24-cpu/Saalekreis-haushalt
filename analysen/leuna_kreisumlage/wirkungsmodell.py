"""T7 – Wirkungsmodell Gewerbesteuer Leuna → Gewerbesteuerumlage → Kreisumlage → FAG (Sachsen-Anhalt).

1. Nachrechnung der Kreisumlage 2025/2026/2027 aus den Umlagegrundlagen (HH2027_ANL3, S. 3) mit den Hebesätzen
   (HH2027_T1, S. 9) – Abgleich mit den Ansätzen/Ergebnissen in der DB (Produkt 61111, Konto 418200).
2. Zerlegung der Veränderung 2026 → 2027 nach Umlagegrundlagen.
3. Rechenbeispiel ±10 Mio. EUR Gewerbesteuer-Istaufkommen Leuna (Marginalwirkung, Normen siehe Bericht).

Aufruf: python3 -I analysen/leuna_kreisumlage/wirkungsmodell.py   (aus dem Repo-Root)
Ausgabe: Konsole + analysen/leuna_kreisumlage/wirkungsmodell.json (für den Haushaltsatlas)
"""
import json, pathlib, sqlite3

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent / "wirkungsmodell.json"

# --- Fakten (Belege in belege.csv) -------------------------------------------------------------
HEBESATZ_KU = {"GrStA": .41, "GrStB": .41, "GewSt": .45, "ESt": .41, "USt": .41, "SZW": .39}  # HH2027_T1 S. 9, § 5
GRUNDLAGEN = {  # HH2027_ANL3 S. 3 (EUR); Schlüsselzuweisungen = Vorjahr, abzgl. Finanzausgleichsumlage (S. 4)
    2025: {"GrStA": 2524009, "GrStB": 21235398, "GewSt": 270303528, "ESt": 70403714, "USt": 14831790, "SZW": 27553426},
    2026: {"GrStA": 2451751, "GrStB": 21692686, "GewSt": 146410515, "ESt": 72678692, "USt": 14619354, "SZW": -3643109},
    2027: {"GrStA": 1663674, "GrStB": 17221443, "GewSt": 155871195, "ESt": 77920390, "USt": 15453271, "SZW": 19196419},
}
KU_GEMELDET = {2025: 177070329.00, 2026: 110155329, 2027: 123654730}  # 2025 Ergebnis (T1 S. 765); 2026/2027 Anl. 3 S. 3

# --- Normparameter -------------------------------------------------------------------------------
FAG_HEBESATZ_GEWST_KANG = 3.50   # § 14 Abs. 3 Nr. 4 FAG (kreisangehörige Gemeinden, 350 v. H.)
VERVIELFAELTIGER = 0.35          # § 6 Abs. 3 GemFinRefG: Bund 14,5 % + Land 20,5 %
ANTEIL_BUND = 14.5 / 35
FAU_SATZ = 0.25                  # § 12 Abs. 4 Satz 1 Nr. 1 FAG
LK_AUSGLEICH = 0.90              # § 12 Abs. 3 FAG
UKMZ_SATZ = 0.40                 # § 15 FAG


def kreisumlage(g):
    return sum(HEBESATZ_KU[k] * v for k, v in g.items())


def rechenbeispiel(delta_ist, hebesatz_leuna, fau_in_ukmz=True):
    """Marginalwirkung einer Änderung des Gewerbesteuer-Istaufkommens Leuna im Jahr t (EUR).

    Annahmen: Leuna bleibt abundant (Steuerkraftmesszahl > 110 % Bedarfsmesszahl → FAU greift);
    Saalekreis erhält Schlüsselzuweisungen (Umlagekraftmesszahl < Bedarfsmesszahl, wie 2026/2027);
    Normen und Sätze unverändert (FAG 2027 ff. nicht beschlossen); keine Grundbetrag-Rückwirkung.
    """
    h = hebesatz_leuna
    gewst_umlage = delta_ist / h * VERVIELFAELTIGER                          # Jahr t (Abschläge) / Feb. t+1
    d_skz = delta_ist / h * FAG_HEBESATZ_GEWST_KANG - gewst_umlage            # Steuerkraftzahl, wirkt in t+2
    ku_skz = HEBESATZ_KU["GewSt"] * d_skz                                     # t+2
    fau = FAU_SATZ * d_skz                                                    # t+2, als negative SZW festgesetzt
    ukmz = UKMZ_SATZ * (d_skz - fau if fau_in_ukmz else d_skz)               # t+2
    szw_lk = -LK_AUSGLEICH * ukmz                                             # t+2
    ku_szw = -HEBESATZ_KU["SZW"] * fau                                        # t+3 (SZW des Vorjahres)
    r = {
        "delta_ist": delta_ist, "hebesatz_leuna": h, "variante_fau_in_ukmz": fau_in_ukmz,
        "t": {"Leuna_GewSt": delta_ist, "Leuna_GewSt_Umlage": -gewst_umlage,
              "Bund": gewst_umlage * ANTEIL_BUND, "Land": gewst_umlage * (1 - ANTEIL_BUND)},
        "t+2": {"Steuerkraftzahl_GewSt": d_skz, "Kreis_Kreisumlage": ku_skz, "Leuna_Kreisumlage": -ku_skz,
                "Leuna_FAU": -fau, "Teilschluesselmasse_Gemeinden_LSA": fau, "Kreis_Schluesselzuweisung": szw_lk},
        "t+3": {"Kreis_Kreisumlage": ku_szw, "Leuna_Kreisumlage": -ku_szw},
    }
    r["netto_kreis"] = ku_skz + szw_lk + ku_szw
    r["netto_leuna"] = delta_ist - gewst_umlage - ku_skz - fau - ku_szw
    return r


def main():
    db = sqlite3.connect(ROOT / "db" / "haushalt.sqlite")
    ans = dict(db.execute("SELECT jahr, betrag_eur FROM wert WHERE produkt_nr='61111' AND sachkonto='418200' "
                          "AND planstand='Vorlage' AND plan='Ergebnisplan' AND ebene='konto' AND anlage_zeile_id IS NULL"))
    pruef = []
    for j, g in GRUNDLAGEN.items():
        ber = kreisumlage(g)
        pruef.append({"jahr": j, "berechnet": round(ber), "anl3_bzw_ergebnis": KU_GEMELDET[j], "db_418200": ans.get(j),
                      "abweichung": round(ber - KU_GEMELDET[j])})
        print(f"Kreisumlage {j}: berechnet {ber:,.0f} | gemeldet {KU_GEMELDET[j]:,.0f} | DB 418200 {ans.get(j):,.0f}")
    zerl = {k: HEBESATZ_KU[k] * (GRUNDLAGEN[2027][k] - GRUNDLAGEN[2026][k]) for k in HEBESATZ_KU}
    print("Zerlegung KU 2027 − 2026:", {k: round(v) for k, v in zerl.items()}, "Summe", round(sum(zerl.values())))
    bsp = []
    for h in (3.50, 4.70):
        for d in (10e6, -10e6):
            for v in (True, False):
                r = rechenbeispiel(d, h, v)
                bsp.append(r)
                print(f"H={h:.0%} Δ={d/1e6:+.0f} Mio FAU_in_UKMZ={v}: Kreis netto {r['netto_kreis']/1e6:+.2f} Mio, "
                      f"KU t+2 {r['t+2']['Kreis_Kreisumlage']/1e6:+.2f}, SZW {r['t+2']['Kreis_Schluesselzuweisung']/1e6:+.2f}, "
                      f"KU t+3 {r['t+3']['Kreis_Kreisumlage']/1e6:+.2f}; Leuna netto {r['netto_leuna']/1e6:+.2f}")
    OUT.write_text(json.dumps({"pruefung_kreisumlage": pruef, "zerlegung_2026_2027": zerl, "rechenbeispiel": bsp},
                              ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
