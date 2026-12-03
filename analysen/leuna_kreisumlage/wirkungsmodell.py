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


VORL = "vorläufig (Scan, Prüfung P offen)"
ZEITREIHEN = [  # nur belegte Werte; Vorjahre vor 2027 nur soweit im HH 2027 abgedruckt (E-007)
    {"id": "kreisumlage_kreis", "label": "Kreisumlage (Ertrag Landkreis)", "einheit": "EUR", "sicht_kreis": 1, "werte": [
        {"jahr": 2025, "wert": 177070329.00, "art": "Ergebnis", "beleg": "B17", "vorlaeufig": False},
        {"jahr": 2026, "wert": 110155329, "art": "Festsetzung", "beleg": "B13", "vorlaeufig": False},
        {"jahr": 2027, "wert": 123654730, "art": "Planung", "beleg": "B14", "vorlaeufig": False}]},
    {"id": "schluesselzuweisung_kreis", "label": "Schlüsselzuweisung an den Landkreis (§ 12 Abs. 3 FAG)", "einheit": "EUR",
     "sicht_kreis": 1, "werte": [
        {"jahr": 2024, "wert": 21877009, "art": "Festsetzung", "beleg": "B19", "vorlaeufig": False},
        {"jahr": 2025, "wert": 0, "art": "Festsetzung", "beleg": "B18", "vorlaeufig": False},
        {"jahr": 2026, "wert": 20657665, "art": "Festsetzung", "beleg": "B20", "vorlaeufig": False},
        {"jahr": 2027, "wert": 21038700, "art": "Planung", "beleg": "B21", "vorlaeufig": False}]},
    {"id": "gewst_umlage_leuna", "label": "Gewerbesteuerumlage Leuna (an Bund/Land)", "einheit": "EUR", "sicht_kreis": 0,
     "werte": [{"jahr": j, "wert": w, "art": "lt. Stadt Leuna", "beleg": b, "vorlaeufig": True, "kennzeichen": VORL}
               for j, w, b in ((2023, 15708112.33, "B27"), (2024, 14075166.85, "B28"), (2025, 6591991.00, "B29"))]},
    {"id": "finanzausgleichsumlage_leuna", "label": "Finanzausgleichsumlage Leuna (lt. Leuna „Finanzkraftumlage“)",
     "einheit": "EUR", "sicht_kreis": 0,
     "werte": [{"jahr": j, "wert": w, "art": "lt. Stadt Leuna", "beleg": b, "vorlaeufig": True, "kennzeichen": VORL}
               for j, w, b in ((2023, 49176187.00, "B30"), (2024, 25899968.00, "B31"), (2025, 46259915.00, "B32"))]},
]
ZERL_LABEL = {"GrStA": ("Steuerkraftzahl Grundsteuer A × 41 %", ["B43", "B44", "B02"]),
              "GrStB": ("Steuerkraftzahl Grundsteuer B × 41 %", ["B45", "B46", "B02"]),
              "GewSt": ("Steuerkraftzahl Gewerbesteuer × 45 %", ["B05", "B06", "B01"]),
              "ESt": ("Gemeindeanteil Einkommensteuer × 41 %", ["B47", "B48", "B02"]),
              "USt": ("Gemeindeanteil Umsatzsteuer × 41 %", ["B49", "B50", "B02"]),
              "SZW": ("Schlüsselzuweisungen Vorjahr (abzgl. FAU) × 39 %", ["B08", "B09", "B03"])}
BSP_LABELS = {"Leuna_GewSt": "Gewerbesteuer Leuna", "Leuna_GewSt_Umlage": "Gewerbesteuerumlage Leuna",
              "Bund": "Anteil Bund an der Gewerbesteuerumlage", "Land": "Anteil Land an der Gewerbesteuerumlage",
              "Steuerkraftzahl_GewSt": "Steuerkraftzahl Gewerbesteuer (Bemessungsgröße)",
              "Kreis_Kreisumlage": "Kreisumlage (Ertrag Landkreis)", "Leuna_Kreisumlage": "Kreisumlage (Zahlung Leuna)",
              "Leuna_FAU": "Finanzausgleichsumlage Leuna",
              "Teilschluesselmasse_Gemeinden_LSA": "Zufluss Teilschlüsselmasse kreisangehörige Gemeinden LSA",
              "Kreis_Schluesselzuweisung": "Schlüsselzuweisung an den Landkreis",
              "netto_kreis": "Saldo Landkreis (t+2 und t+3)", "netto_leuna": "Saldo Leuna"}
BSP_SICHT = {"Leuna_GewSt": 0, "Leuna_GewSt_Umlage": 0, "Bund": 0, "Land": 0, "Steuerkraftzahl_GewSt": 0,
             "Kreis_Kreisumlage": 1, "Leuna_Kreisumlage": 0, "Leuna_FAU": 0, "Teilschluesselmasse_Gemeinden_LSA": 0,
             "Kreis_Schluesselzuweisung": 1, "netto_kreis": 1, "netto_leuna": 0}
BSP_ANNAHMEN = [
    "Rechenbeispiel (Auswertung T7), kein Planwert; Marginalwirkung einer Änderung des GewSt-Istaufkommens Leuna im Jahr t.",
    "Umlagesätze Kreisumlage 45 v. H. (GewSt) und 39 v. H. (Schlüsselzuweisungen) lt. Satzungsentwurf (B01, B03).",
    "Normsätze FAG-Fassung 2024–2026 unverändert: 350 v. H. Normhebesatz (§ 14), FAU 25 % (§ 12 Abs. 4), 90 % Ausgleich und 40 % Umlagekraft (§§ 12 Abs. 3, 15); FAG 2027 nicht beschlossen: Stand 03.12.2026 gilt die Fassung mit letzter Änderung vom 25.02.2025, Beträge nur bis 2026 (B69).",
    "Vervielfältiger Gewerbesteuerumlage 35 % = Bund 14,5 + Land 20,5 (§ 6 GemFinRefG).",
    "Hebesatz Gewerbesteuer Leuna 2026 und 2027: 350 v. H. lt. Haushaltssatzung 2026/2027 § 5 (B58); Pressewert 470 v. H. damit nicht bestätigt, Variante entfällt.",
    "Leuna bleibt abundant (FAU greift; Finanzkraftumlage jedes Jahr 2018–2025, B30–B32); Kreis erhält Schlüsselzuweisungen (B20, B21).",
    "Variante A: FAU mindert die Umlagekraftmesszahl (§ 15 i. V. m. § 12 Abs. 4 Satz 2 FAG); Variante B: nicht. Rechenweise StaLa nicht öffentlich (Berechnungsgrundlagen nur im geschützten Bereich des StaLa-Infoportals, B70; P-T7-02).",
    "Ohne Grundbetrag-Rückwirkung und ohne Rückfluss der FAU über die Schlüsselzuweisungen anderer Gemeinden.",
]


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
    for h in (3.50,):
        for d in (10e6, -10e6):
            for v in (True, False):
                r = rechenbeispiel(d, h, v)
                bsp.append(r)
                print(f"H={h:.0%} Δ={d/1e6:+.0f} Mio FAU_in_UKMZ={v}: Kreis netto {r['netto_kreis']/1e6:+.2f} Mio, "
                      f"KU t+2 {r['t+2']['Kreis_Kreisumlage']/1e6:+.2f}, SZW {r['t+2']['Kreis_Schluesselzuweisung']/1e6:+.2f}, "
                      f"KU t+3 {r['t+3']['Kreis_Kreisumlage']/1e6:+.2f}; Leuna netto {r['netto_leuna']/1e6:+.2f}")
    posten = [{"key": k, "label": ZERL_LABEL[k][0], "wert": round(v), "belege": ZERL_LABEL[k][1]} for k, v in zerl.items()]
    delta = KU_GEMELDET[2027] - KU_GEMELDET[2026]
    zerlegung = {"von": 2026, "bis": 2027, "posten": posten, "summe": delta, "summe_beleg": ["B13", "B14"],
                 "rundungsdifferenz": sum(p["wert"] for p in posten) - delta,
                 "hinweis": "Satz × Veränderung der Umlagegrundlage; Rundungsdifferenz aus Rundung je Gemeinde im Dokument"}
    OUT.write_text(json.dumps({
        "quelle": "Auswertung T7, analysen/leuna_kreisumlage (Belege: belege.csv)",
        "zeitreihen": ZEITREIHEN, "pruefung_kreisumlage": pruef, "zerlegung_2026_2027": zerlegung,
        "rechenbeispiel": {"art": "Rechenbeispiel (Auswertung T7), kein Planwert", "labels": BSP_LABELS,
                           "sicht_kreis": BSP_SICHT, "annahmen": BSP_ANNAHMEN, "faelle": bsp}},
        ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
