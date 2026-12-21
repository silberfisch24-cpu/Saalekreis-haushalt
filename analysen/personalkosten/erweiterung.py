"""T25 – Erweiterung des Personalkostenmodells: Beamte und Versorgung, weiche Stellen, Wirkung bis 2032.

Rechnet (nach modell.py, liest dessen out/*.csv):
  1. Beamte: Zerlegung Besoldung (501100) 2021→2025 in Besoldungstabelle, Köpfe, Gruppenmix, Rest;
     Versorgungsumlage (502100) gegen die Bemessungsgrundlage der Planstellen (Endstufe, alle Planstellen);
     Gegenprobe mit den Beamten laut Jahresabschluss (Köpfe statt besetzter Planstellen).
  2. Weiche Stellen: befristete, Projekt- und Einarbeitungsstellen 2020–2027 (Soll, besetzt 01.10. Vorjahr);
     Fristende der Stellen im Plan 2027.
  3. Wirkung bis 2032: Modellpfad aus Tarif × Stellen × Rest ab Plan 2027 (Anschluss an T19 B0/B1-a),
     Stellschrauben einzeln und als Dämpfungspaket.
Ausgabe: out/beamte.csv, out/versorgung.csv, out/weiche_stellen.csv, out/fristende_2027.csv, out/projektion.csv,
         out/projektion_hebel.csv, Abschnitt in out/ERGEBNIS_ERWEITERUNG.md
Aufruf (Repo-Root, nach modell.py): python3 -I analysen/personalkosten/erweiterung.py
"""
import csv, math, pathlib

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
OUT = HIER / "out"
SP = HIER / "stellenplan" / "out"
BESOLDUNG = HIER / "daten" / "besoldung_lsa_A_jahresmittel_2020-2026.csv"
T19 = ROOT / "analysen" / "szenarien" / "out" / "t19_szenarien.csv"

STUFE_A, STUFE_A_ALT, ENDSTUFE = "6", "8", "8"    # Bezugsstufen Besoldung; Endstufe für die Umlage-Bemessung
TARIF_AB_2028 = 0.035       # [S] Preisstand nach DOKUPRAXIS §13: 3,5 % im Jahr ab Ist 2025 (Faktor 1,035^(Jahr−2025))
BESETZT_2025 = 879.862      # besetzte Stellen 30.06.2025 gesamt, HH2027_T1 S. 38 (wie modell.py)
ABGAENGE_ALTER = {2028: 3, 2029: 12, 2030: 26, 2031: 29, 2032: 27}   # HH2027_T1 S. 41
WIEDERBESETZUNG_MONATE = 3
WEGFALL_VARIANTEN = {"alle": 1.0, "Kompromiss": 0.5, "keine": 0.0}  # Anteil weicher Stellen, der bei Fristende wegfällt
SONSTIGE_ABGAENGE = 0.02    # [E] Einzelannahme (Christian 21.12.2026): sonstige Abgänge je Jahr in % der besetzten Stellen,
                            # zusätzlich zu den Altersabgängen; Ist 2022: 76 Abgänge, davon 26 Renten (JA2022 S. 49)
AUSGENOMMEN = ("36331", "36332", "36341", "36342", "36343", "36363")  # Fallsteuerung/ASD Hilfen zur Erziehung:
                            # frei werdende Stellen werden dort immer nachbesetzt (nicht einsparbar)
TSP = ROOT / "analysen/personal/zeitreihe/ergebnis/teilstellenplaene.csv"   # T4-Erfassung Teilstellenpläne
MUSIKSCHULE = "Musikschul"
# Durchschnittliche Zahl der Beamten (Köpfe) und davon in der Ruhephase der Altersteilzeit, Jahresabschluss Anhang 2.10
JA_BEAMTE = {2021: (93.00, 8.50, "JA2024 S. 36"), 2022: (89.00, 11.75, "JA2024 S. 36"), 2023: (83.50, 9.25, "JA2024 S. 36"),
             2024: (77.00, 5.00, "JA2024 S. 36")}


def lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader((z for z in f if not z.startswith("#")), delimiter=";"))


def schreibe(name, zeilen):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=";")
        w.writeheader()
        w.writerows(zeilen)


def de(x, nk=0):
    return f"{x:,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def cagr(a, b, n):
    return (b / a) ** (1 / n) - 1


def konten():
    k = {(int(z["jahr"]), z["sachkonto"]): float(z["betrag_eur"]) for z in lies(OUT / "sachkonten.csv")}
    z10 = {int(z["jahr"]): float(z["betrag_eur"]) for z in lies(OUT / "zeile10.csv")}
    return k, z10


def stellen(teil, art):
    """{jahr: {gruppe: vze}} aus der T25.1-Erfassung."""
    r = {}
    for z in lies(SP / "entgeltgruppen.csv"):
        if z["teil"] == teil and z["art"] == art:
            r.setdefault(int(z["jahr"]), {})[z["gruppe"]] = float(z["vze"])
    return r


def besoldung():
    t = {}
    for z in lies(BESOLDUNG):
        t[(z["gruppe"], z["stufe"])] = {int(k[7:]): float(v) for k, v in z.items() if k.startswith("mittel_") and v}
    return t


# 1 Beamte und Versorgung -------------------------------------------------------------------------------------------
def summe(n, tab, stufe, jahr):
    """Monatliches Grundgehalt der Besetzung n zum Stand jahr; Gruppen ohne A-Tabelle (B-Besoldung) bleiben außen vor."""
    return sum(v * tab[(g, stufe)][jahr] for g, v in n.items() if (g, stufe) in tab)


def nur_a(n):
    return {g: v for g, v in n.items() if g.startswith("A")}


def zerlegung_501100(k, tab, besetzt, stufe, von=2021, bis=2025):
    n0, n1 = nur_a(besetzt[von]), nur_a(besetzt[bis])
    gesamt = k[(bis, "501100")] / k[(von, "501100")]
    f_tab = summe(n0, tab, stufe, bis) / summe(n0, tab, stufe, von)
    f_kopf = sum(n1.values()) / sum(n0.values())
    f_mix = (summe(n1, tab, stufe, bis) / sum(n1.values())) / (summe(n0, tab, stufe, bis) / sum(n0.values()))
    f_rest = gesamt / (f_tab * f_kopf * f_mix)
    reihen = [("Veränderung Besoldung 501100 (Ist)", gesamt, "F", f"DB wert; Ist {von} HH2023_HP, Ist {bis} HH2027_T1"),
              (f"Besoldungstabelle (Besetzung {von} fest, Stufe {stufe})", f_tab, "F/R", "daten/besoldung_lsa_A_jahresmittel_2020-2026.csv"),
              ("Besetzte Beamtenstellen am 30.06. (A-Besoldung)", f_kopf, "F", "Stellenplan Teil A, Spalte besetzt 30.06."),
              (f"Gruppenmix der Besetzung, Tabelle {bis}", f_mix, "R", f"Stellenplan Teil A × Tabelle {bis} Stufe {stufe}"),
              ("Rest: Stufen, Teilzeit, Abwesenheit, Zuschläge, Zeitpunkt der Besetzung", f_rest, "R", "Restgröße")]
    return [{"stufe": stufe, "baustein": b, "faktor": round(f, 4),
             "veraenderung_proz": round(100 * (f - 1), 1), "art": a, "beleg": q} for b, f, a, q in reihen]


def beamte_ja(k, tab, besetzt, stufe=STUFE_A, von=2021, bis=2024):
    """Gegenprobe: Köpfe aus dem Jahresabschluss statt besetzter Planstellen. Prüft die Hypothese, dass Planstellen
    für Beamte auch mit Tarifbeschäftigten besetzt sind (Stellenplan Teil A ≠ tatsächliche Beamte)."""
    zeilen = []
    for j in sorted(JA_BEAMTE):
        n = nur_a(besetzt[j])
        zeilen.append({"jahr": j, "beamte_ja_koepfe": JA_BEAMTE[j][0], "davon_atz_ruhephase": JA_BEAMTE[j][1],
                       "planstellen_a_besetzt_30_06": round(sum(n.values()), 3),
                       "differenz": round(sum(n.values()) - JA_BEAMTE[j][0], 2),
                       "besoldung_501100_eur": round(k[(j, "501100")]) if (j, "501100") in k else "",
                       "besoldung_je_kopf_eur": round(k[(j, "501100")] / JA_BEAMTE[j][0]) if (j, "501100") in k else "",
                       "beleg": JA_BEAMTE[j][2]})
    n0, n1 = nur_a(besetzt[von]), nur_a(besetzt[bis])
    gesamt = k[(bis, "501100")] / k[(von, "501100")]
    f_tab = summe(n0, tab, stufe, bis) / summe(n0, tab, stufe, von)
    f_kopf = JA_BEAMTE[bis][0] / JA_BEAMTE[von][0]
    f_mix = (summe(n1, tab, stufe, bis) / sum(n1.values())) / (summe(n0, tab, stufe, bis) / sum(n0.values()))
    f_kopf_sp = sum(n1.values()) / sum(n0.values())
    zerl = [{"rechnung": r, "von": von, "bis": bis, "gesamt": round(gesamt, 4), "tabelle": round(f_tab, 4), "koepfe": round(fk, 4),
             "mix": round(f_mix, 4), "rest": round(gesamt / (f_tab * fk * f_mix), 4)}
            for r, fk in (("Köpfe aus Stellenplan Teil A", f_kopf_sp), ("Köpfe aus Jahresabschluss", f_kopf))]
    return zeilen, zerl


def versorgung(k, tab, soll, besetzt):
    """Umlage 502100 je Jahr gegen die Bemessungsgrundlage: 12 × Endstufe × Planstellen A (Satzung KVSA §§ 30, 33)."""
    zeilen = []
    for j in (2021, 2023, 2024, 2025):
        if (j, "502100") not in k or j not in soll:
            continue
        bg = 12 * summe(nur_a(soll[j]), tab, ENDSTUFE, j)
        zeilen.append({"jahr": j, "umlage_502100_eur": round(k[(j, "502100")]),
                       "planstellen_a": round(sum(nur_a(soll[j]).values()), 3),
                       "besetzt_a_30_06": round(sum(nur_a(besetzt[j]).values()), 3),
                       "bemessung_naeherung_eur": round(bg), "quote_proz": round(100 * k[(j, "502100")] / bg, 1),
                       "besoldung_501100_eur": round(k[(j, "501100")]),
                       "umlage_je_besoldung_proz": round(100 * k[(j, "502100")] / k[(j, "501100")], 1)})
    # Kalibrierung an 2021 (Hebesatz 48 %, HH2021_T1 S. 40): Satz ≈ Quote × 48 / Quote 2021  [S]
    q21 = zeilen[0]["quote_proz"]
    for z in zeilen:
        z["hebesatz_geschaetzt_proz"] = round(z["quote_proz"] * 48 / q21, 1)
    return zeilen


# 2 Weiche Stellen --------------------------------------------------------------------------------------------------
def weiche_stellen():
    r = {}
    for z in lies(SP / "befristete_entgeltgruppen.csv"):
        e = r.setdefault((int(z["jahr"]), z["kategorie"]), [0.0, 0.0, z["dokument_id"]])
        e[0] += float(z["vze_soll"])
        e[1] += float(z["vze_besetzt_01_10_vj"] or 0)
    zeilen = [{"jahr": j, "kategorie": kat, "vze_soll": round(s, 3), "vze_besetzt_01_10_vj": round(b, 3), "dokument_id": d}
              for (j, kat), (s, b, d) in sorted(r.items())]
    frist = {}
    for z in lies(SP / "befristete_zeilen.csv"):
        if z["planjahr"] != "2027" or z["kategorie"] not in ("Befristete Stellen", "Projektstellen"):
            continue
        art = "Musikschule" if z["funktion"].startswith(MUSIKSCHULE) else z["kategorie"]
        bis = z["befristet_bis"][:4] or "ohne Angabe"
        e = frist.setdefault((art, bis), [0.0, 0.0, set()])
        e[0] += float(z["soll"] or 0)
        e[1] += float(z["besetzt_0110_vj"] or 0)
        e[2].add(z["seite"])
    fz = [{"art": a, "befristet_bis_jahr": b, "vze_soll": round(s, 3), "vze_besetzt_01_10_2026": round(bes, 3),
           "beleg": f"HH2027_T1 S. {min(se)}–{max(se)}"} for (a, b), (s, bes, se) in sorted(frist.items())]
    return zeilen, fz


# 2a Dokumentierte Neubewertungen (KU-Vermerke im Stellenplan) ------------------------------------------------------
def _gruppe(teil, g):
    g = g.strip().replace(" ", "")
    if not g:
        return None
    if g[0] in "SAE":
        return g
    return ("A" if teil == "A" else "E") + g.lstrip("0")


def neubewertungen():
    """KU-Vermerke höher/tiefer je Planjahr; Wert je Jahr = Anzahl × Tabellenabstand 2025 (Tarif: × 12,75 × (1 + AG-Anteil),
    Beamte: × 12). Gegenrechnung Stufe 3 und Stufe 6 (stufengleiche Höhergruppierung, TVöD seit 2017)."""
    tarif = {(z["gruppe"], z["stufe"]): float(z["mittel_2025"]) for z in lies(HIER / "daten" / "tarif_jahresmittel_2020-2026.csv")
             if z["mittel_2025"]}
    beso = {(z["gruppe"], z["stufe"]): float(z["mittel_2025"]) for z in lies(BESOLDUNG) if z["mittel_2025"]}
    k = {(int(z["jahr"]), z["sachkonto"]): float(z["betrag_eur"]) for z in lies(OUT / "sachkonten.csv")}
    ag = (k[(2025, "503200")] + k[(2025, "502200")]) / k[(2025, "501200")]
    monate = next(float(z["wert"]) for z in lies(HIER / "parameter.csv") if z["parameter"] == "jahresfaktor_monate")
    agg, ohne = {}, 0
    for z in lies(SP / "ku_kw_vermerke.csv"):
        if z["art"] != "KU" or z["richtung"] not in ("höher", "tiefer"):
            continue
        teil = z["teil"]
        von, zu = _gruppe(teil, z["von"]), _gruppe(teil, z["zu"])
        werte = []
        for st_t, st_a in (("3", "6"), ("6", "8")):
            t = beso if teil == "A" else tarif
            st = st_a if teil == "A" else st_t
            if (von, st) not in t or (zu, st) not in t:
                werte = None
                break
            f = 12 if teil == "A" else monate * (1 + ag)
            werte.append(float(z["anzahl"]) * (t[(zu, st)] - t[(von, st)]) * f)
        if werte is None:
            ohne += 1
            continue
        typ = "zum Termin" if z["typ"].startswith("zum") else "bei Ausscheiden"
        e = agg.setdefault((int(z["planjahr"]), typ, z["richtung"]), [0.0, 0.0, 0.0, set()])
        e[0] += float(z["anzahl"])
        e[1] += werte[0]
        e[2] += werte[1]
        e[3].add(f'{z["dokument_id"]} S. {z["seite"]}')
    zeilen = [{"planjahr": j, "vermerk": typ, "richtung": r, "stellen": round(a, 2), "eur_jahr_stufe_niedrig": round(w3),
               "eur_jahr_stufe_hoch": round(w6), "beleg": "; ".join(sorted(b)[:3]) + (" …" if len(b) > 3 else "")}
              for (j, typ, r), (a, w3, w6, b) in sorted(agg.items())]
    return zeilen, ohne


# 2b Rückrechnung Jahr für Jahr (Gegenprobe des Modells) -----------------------------------------------------------
IAP = {2023: 1240 + 7 * 220, 2024: 2 * 220}   # [W] Inflationsausgleichsgeld TVöD je Vollzeit, TE 22.04.2023 (T25.R P04)
# [F] SuE-Zulage ab 01.07.2022 (T25.R P09, dbb): 130 EUR/Monat S 2–S 11a, 180 EUR S 11b–S 15 (S 15 nur Fg. 6: obere Grenze)
SUE_ZULAGE = {"S2": 130, "S3": 130, "S4": 130, "S7": 130, "S8a": 130, "S8b": 130, "S9": 130, "S10": 130, "S11a": 130,
              "S11b": 180, "S12": 180, "S14": 180, "S15": 180}
SUE_MONATE = {2021: 0, 2022: 6, 2023: 12, 2024: 12, 2025: 12}
JSZ_OST = {2021: 1.0, 2022: 1.0035, 2023: 1.0035, 2024: 1.0035, 2025: 1.0035}   # [S] Jahressonderzahlung Ost 94→100 % (HH2021_T1 S. 39)


def rueckrechnung():
    """501200 je Jahr = Kalibrierfaktor 2021 × Σ besetzte Dauerstellen Teil B × Tabelle (Stufe) × 12,75
    × (Dauer- + weiche Stellen) / Dauerstellen × Jahressonderzahlung Ost + Inflationsausgleichsgeld je Kopf + SuE-Zulage.
    Kalibriert nur an 2021; 2023–2025 sind echte Vorhersagen gegen das Ist."""
    tab = {(z["gruppe"], z["stufe"]): {int(c[7:]): float(v) for c, v in z.items() if c.startswith("mittel_") and v}
           for z in lies(HIER / "daten" / "tarif_jahresmittel_2020-2026.csv")}
    k = {(int(z["jahr"]), z["sachkonto"]): float(z["betrag_eur"]) for z in lies(OUT / "sachkonten.csv") if z["art"] == "Ist"}
    monate = next(float(z["wert"]) for z in lies(HIER / "parameter.csv") if z["parameter"] == "jahresfaktor_monate")
    bes = stellen("B", "besetzt_30_06")
    weich = {}
    for z in lies(SP / "befristete_entgeltgruppen.csv"):      # Stichtag 01.10. des Vorjahres → Jahr des Stichtags
        weich[int(z["jahr"]) - 1] = weich.get(int(z["jahr"]) - 1, 0.0) + float(z["vze_besetzt_01_10_vj"] or 0)
    zeilen = []
    for st in ("3", "6"):
        def basis(j, mit_weich=True):
            m = sum(v * tab[(g, st)][j] * monate for g, v in bes[j].items())
            n = sum(bes[j].values())
            return m * ((n + weich[j]) / n if mit_weich else 1.0) * JSZ_OST[j]
        f = k[(2021, "501200")] / basis(2021)
        f_ohne = k[(2021, "501200")] / (sum(v * tab[(g, st)][2021] * monate for g, v in bes[2021].items()))
        for j in (2021, 2023, 2024, 2025):
            n = sum(bes[j].values()) + weich[j]
            sue = sum(v * SUE_ZULAGE.get(g, 0) * SUE_MONATE[j] for g, v in bes[j].items())
            voll = f * basis(j) + IAP.get(j, 0) * n + sue
            nur_tab = f_ohne * sum(v * tab[(g, st)][j] * monate for g, v in bes[j].items())
            ist = k[(j, "501200")]
            zeilen.append({"stufe": st, "jahr": j, "ist_mio": round(ist / 1e6, 2),
                           "modell_nur_tabelle_und_dauerstellen_mio": round(nur_tab / 1e6, 2),
                           "abw_nur_tabelle_proz": round(100 * (nur_tab / ist - 1), 1),
                           "modell_voll_mio": round(voll / 1e6, 2), "abw_voll_proz": round(100 * (voll / ist - 1), 1),
                           "weiche_stellen_besetzt": round(weich[j], 1)})
    return zeilen


# 3 Wirkung bis 2032 ------------------------------------------------------------------------------------------------
def projektion(k, z10, fz):
    ti = {int(z["jahr"]): float(z["index_jahresmittel"]) for z in lies(OUT / "tarifindex.csv")}
    bes_a, bes_b = stellen("A", "besetzt_30_06"), stellen("B", "besetzt_30_06")
    soll_a, soll_b = stellen("A", "soll"), stellen("B", "soll")
    bes = {j: sum(bes_a[j].values()) + sum(bes_b[j].values()) for j in bes_a if j in bes_b}
    soll = {j: sum(soll_a[j].values()) + sum(soll_b[j].values()) for j in soll_a if j in soll_b}
    # Vergangenheit 2020→2025: Personalaufwand = Tarif × besetzte Stellen × Rest
    g_p = cagr(z10[2020], z10[2025], 5)
    g_t = cagr(ti[2020], ti[2025], 5)
    g_m = cagr(bes[2020], bes[2025], 5)
    g_r_hist = (1 + g_p) / ((1 + g_t) * (1 + g_m)) - 1
    t19 = {(z["szenario"], int(z["jahr"])): float(z["personal"]) for z in lies(T19)}
    p27, b27 = z10[2027], bes[2026]      # Plan 2027; besetzt 30.06.2026 = Stand im Plan 2027
    je27 = p27 / b27
    je25 = z10[2025] / BESETZT_2025      # §13: Stückkosten Ist 2025, nominal mit 1,035^(Jahr−2025) fortgeschrieben
    # Trendpfad = Teil 6 (T19 B1-a, Trend 2020–2025 mit Stellenentwicklung); Rest so, dass Tarif × Stellen × Rest = Trend
    g_b1 = cagr(t19[("B1-a", 2027)], t19[("B1-a", 2032)], 5)
    g_r = (1 + g_b1) / ((1 + TARIF_AB_2028) * (1 + g_m)) - 1
    jahre = range(2027, 2033)
    abbau_ziel = soll[2027] - soll[2022]

    def pfad(m=g_m, r=g_r, t=TARIF_AB_2028):
        return {j: p27 * ((1 + t) * (1 + m) * (1 + r)) ** (j - 2027) for j in jahre}

    def je_stelle(j, t=TARIF_AB_2028):
        return je25 * (1 + t) ** (j - 2025)

    m0 = pfad()
    frei = pfad(m=0.0)
    # frei werdende Stellen je Jahr (Christian 21.12.2026): Altersabgänge (S. 41) + sonstige Abgänge [E]; Fallsteuerung/ASD ausgenommen
    with open(TSP, encoding="utf-8") as fh:
        tsp = [z for z in csv.DictReader(fh, delimiter=";") if z["haushaltsjahr"] == "2027"]
    b_ausg = sum(float(z["ist_30_06_vj"]) for z in tsp if z["produkt_nr"] in AUSGENOMMEN)
    anteil_einsparbar = 1 - b_ausg / b27
    renten_e = {j: ABGAENGE_ALTER.get(j, 0) * anteil_einsparbar for j in jahre}
    sonst_e = {j: (SONSTIGE_ABGAENGE * (b27 - b_ausg) if j >= 2028 else 0.0) for j in jahre}
    optionen_kum = {j: sum(renten_e[i] + sonst_e[i] for i in jahre if i <= j) for j in jahre}
    abbau = {j: min(abbau_ziel * (j - 2027) / 5, optionen_kum[j]) for j in jahre}
    l_stellen = {j: frei[j] - abbau[j] * je_stelle(j) for j in jahre}
    l_mix = pfad(r=g_r / 2)
    wieder = {}
    for j in jahre:
        wieder[j] = ABGAENGE_ALTER.get(j, 0) * WIEDERBESETZUNG_MONATE / 12 * je_stelle(j)
    befr = {}
    for j in jahre:   # befristete Stellen (ohne Musikschule, ohne Projekte) laufen im Folgejahr des Fristendes aus
        befr[j] = sum(float(z["vze_besetzt_01_10_2026"]) for z in fz if z["art"] == "Befristete Stellen"
                      and z["befristet_bis_jahr"].isdigit() and int(z["befristet_bis_jahr"]) < j) * je_stelle(j)
    # im Paket nur Altersabgänge verzögert nachbesetzen, deren Stelle nicht für den Abbau wegfällt (keine Doppelzählung)
    wieder_paket = {j: max(0.0, ABGAENGE_ALTER.get(j, 0) - (abbau[j] - abbau.get(j - 1, 0.0))) * WIEDERBESETZUNG_MONATE / 12
                    * je_stelle(j) for j in jahre}
    paket = {j: (l_stellen[j] - m0[j]) + (l_mix[j] - m0[j]) - wieder_paket[j] + m0[j] for j in jahre}
    tarif_minus = pfad(t=TARIF_AB_2028 - 0.01)
    pfade = [("B0 Plan HH 2027, ab 2031 fortgeschrieben (T19)", {j: t19[("B0", j)] * 1e6 for j in jahre}),
             ("B1-a Trend 2020–2025 (T19)", {j: t19[("B1-a", j)] * 1e6 for j in jahre}),
             ("M0 Modellpfad Tarif × Stellen × Rest", m0),
             ("Dämpfungspaket (Stellen auf Soll 2022, Mix halbiert, Wiederbesetzung +3 Monate)", paket)]
    zeilen = [{"pfad": n, "jahr": j, "personalaufwand_mio": round(v[j] / 1e6, 2)} for n, v in pfade for j in jahre]
    hebel = []

    def h(nr, name, werte, regel):
        d = {j: werte[j] - m0[j] for j in jahre}
        hebel.append({"nr": nr, "stellschraube": name, "wirkung_2032_mio": round(d[2032] / 1e6, 2),
                      "summe_2028_2032_mio": round(sum(d[j] for j in jahre if j >= 2028) / 1e6, 1), "regel": regel})

    h("P1", "Stellenzahl ab 2027 einfrieren", frei, f"besetzte Stellen bleiben bei {de(b27, 1)} (30.06.2026)")
    h("P2", "Stellen einfrieren und bis 2032 auf Soll 2022 senken (über Abgänge)", l_stellen,
      f"−{de(abbau_ziel, 1)} Stellen (Soll 2027 {de(soll[2027], 1)} → Soll 2022 {de(soll[2022], 1)}) gleichmäßig, höchstens so viele wie frei werden (Altersabgänge + {de(100 * SONSTIGE_ABGAENGE)} % sonstige [E], ohne Fallsteuerung/ASD); keine Kündigungen")
    h("P3", "Einstufung/Struktur: Drift halbiert", l_mix, f"Rest {de(100 * g_r, 2)} %/J → {de(50 * g_r, 2)} %/J")
    h("P4", f"Altersabgänge {WIEDERBESETZUNG_MONATE} Monate später besetzen", {j: m0[j] - wieder[j] for j in jahre},
      "Abgänge HH2027_T1 S. 41 je Jahr")
    h("P5", "Befristete Stellen bei Fristende nicht verlängern (ohne Musikschule, ohne Projekte)",
      {j: m0[j] - befr[j] for j in jahre}, "besetzte befristete Stellen Plan 2027 nach Fristende (HH2027_T1 Stellenplan)")
    h("P6", "Tarif 1 Punkt niedriger (nicht steuerbar)", tarif_minus, f"{de(100 * TARIF_AB_2028, 1)} % → {de(100 * TARIF_AB_2028 - 1, 1)} %")
    h("Paket", "Dämpfungspaket P2 + P3 + P4 (P5 steckt in P2)", paket, "Summe; befristete Abgänge zählen zum Stellenziel; verzögert besetzt werden nur Altersabgänge, deren Stelle nicht wegfällt")
    # Abbau in Christians Reihenfolge (20.12.2026): 1 befristete und Projektstellen nach Fristende, 2 Musikschule (Frist 2027),
    # 3 allgemeine Abgänge, 4 Altersabgänge; Ziel −abbau_ziel besetzte Stellen bis 2032, so früh wie die Quellen es zulassen
    quelle = {j: {"befristet_projekt": 0.0, "musikschule": 0.0, "sonstige": sonst_e[j], "renten": renten_e[j]} for j in jahre}
    for z in fz:
        if z["befristet_bis_jahr"].isdigit() and int(z["befristet_bis_jahr"]) + 1 in quelle:
            sp = "musikschule" if z["art"] == "Musikschule" else "befristet_projekt"
            quelle[int(z["befristet_bis_jahr"]) + 1][sp] += float(z["vze_besetzt_01_10_2026"])
    pfad_r, kum, cum = [], {"befristet_projekt": 0.0, "musikschule": 0.0, "sonstige": 0.0, "renten": 0.0}, 0.0
    for j in jahre:
        if j == 2027:
            continue
        for q in kum:
            kum[q] += quelle[j][q]
        rest_ziel_linear = abbau[j]
        vorn = kum["befristet_projekt"] + kum["musikschule"] + kum["sonstige"]
        cum = min(abbau_ziel, vorn + kum["renten"])
        renten_noetig = max(0.0, min(kum["renten"], cum - vorn))
        vorn_oms = kum["befristet_projekt"] + kum["sonstige"]
        cum_oms = min(abbau_ziel, vorn_oms + kum["renten"])
        renten_oms = max(0.0, min(kum["renten"], cum_oms - vorn_oms))
        pfad_r.append({"jahr": j, "befristet_projekt_kum": round(kum["befristet_projekt"], 1), "musikschule_kum": round(kum["musikschule"], 1),
                       "sonstige_kum": round(kum["sonstige"], 1), "renten_kum": round(kum["renten"], 1), "abbau_reihenfolge_kum": round(cum, 1),
                       "abbau_gleichmaessig_kum": round(rest_ziel_linear, 1), "davon_renten_genutzt": round(renten_noetig, 1),
                       "renten_nachbesetzbar": round(kum["renten"] - renten_noetig, 1),
                       "abbau_ohne_musikschule_kum": round(cum_oms, 1), "renten_nachbesetzbar_ohne_musikschule": round(kum["renten"] - renten_oms, 1),
                       "ersparnis_reihenfolge_mio": round(cum * je_stelle(j) / 1e6, 2),
                       "ersparnis_ohne_musikschule_mio": round(cum_oms * je_stelle(j) / 1e6, 2),
                       "ersparnis_gleichmaessig_mio": round(rest_ziel_linear * je_stelle(j) / 1e6, 2)})
    # Varianten (Christian 20.12.2026 19:05): Anteil der befristeten, Projekt- und Musikschulstellen, der bei Fristende wegfällt.
    # Was nicht wegfällt (Entfristung, Verlängerung), muss über Renten ausgeglichen werden.
    pfad_v = []
    for variante, anteil in WEGFALL_VARIANTEN.items():
        kv = {"befristet_projekt": 0.0, "musikschule": 0.0, "sonstige": 0.0, "renten": 0.0}
        for j in jahre:
            if j == 2027:
                continue
            for q in kv:
                kv[q] += quelle[j][q] * (anteil if q in ("befristet_projekt", "musikschule") else 1.0)
            vorn_v = kv["befristet_projekt"] + kv["musikschule"]
            cum_v = min(abbau_ziel, vorn_v + kv["sonstige"] + kv["renten"])
            s_v = max(0.0, min(kv["sonstige"], cum_v - vorn_v))          # 3 sonstige Abgänge vor 4 Renten
            r_v = max(0.0, min(kv["renten"], cum_v - vorn_v - s_v))
            pfad_v.append({"variante": variante, "anteil_wegfall": anteil, "jahr": j,
                           "befristet_projekt_kum": round(kv["befristet_projekt"], 1), "musikschule_kum": round(kv["musikschule"], 1),
                           "sonstige_kum": round(kv["sonstige"], 1), "davon_sonstige_genutzt": round(s_v, 1),
                           "renten_kum": round(kv["renten"], 1), "davon_renten_genutzt": round(r_v, 1),
                           "renten_nachbesetzbar": round(kv["renten"] - r_v, 1), "abbau_kum": round(cum_v, 1),
                           "ersparnis_mio": round(cum_v * je_stelle(j) / 1e6, 2)})
    schreibe("abbaupfad_varianten.csv", pfad_v)
    kenn = {"g_p": g_p, "g_t": g_t, "g_m": g_m, "g_r": g_r, "g_r_hist": g_r_hist, "je25": je25, "je32": je_stelle(2032), "je27": je27, "b27": b27, "abbau_ziel": abbau_ziel,
            "bes2020": bes[2020], "bes2025": bes[2025], "g_m0": cagr(m0[2027], m0[2032], 5),
            "g_paket": cagr(paket[2027], paket[2032], 5), "g_frei": cagr(frei[2027], frei[2032], 5),
            "b_ausgenommen": b_ausg, "anteil_einsparbar": anteil_einsparbar, "sonstige_je_jahr": sonst_e[2028],
            "g_frei_mix": (1 + TARIF_AB_2028) * (1 + g_r / 2) - 1, "g_b1": cagr(t19[("B1-a", 2027)], t19[("B1-a", 2032)], 5)}
    return zeilen, hebel, kenn, pfad_r


def main():
    k, z10 = konten()
    tab = besoldung()
    bes_a, soll_a = stellen("A", "besetzt_30_06"), stellen("A", "soll")
    b6 = zerlegung_501100(k, tab, bes_a, STUFE_A)
    b8 = zerlegung_501100(k, tab, bes_a, STUFE_A_ALT)
    vs = versorgung(k, tab, soll_a, bes_a)
    bja, bja_z = beamte_ja(k, tab, bes_a)
    schreibe("beamte_koepfe.csv", bja)
    schreibe("beamte_gegenprobe.csv", bja_z)
    ws, fz = weiche_stellen()
    rr = rueckrechnung()
    schreibe("rueckrechnung.csv", rr)
    nb, nb_ohne = neubewertungen()
    schreibe("neubewertungen.csv", nb)
    pz, hb, kenn, pr = projektion(k, z10, fz)
    schreibe("abbaupfad_reihenfolge.csv", pr)
    schreibe("beamte.csv", b6 + b8)
    schreibe("versorgung.csv", vs)
    schreibe("weiche_stellen.csv", ws)
    schreibe("fristende_2027.csv", fz)
    schreibe("projektion.csv", pz)
    schreibe("projektion_hebel.csv", hb)
    with open(OUT / "ERGEBNIS_ERWEITERUNG.md", "w", encoding="utf-8") as f:
        f.write("# T25 – Erweiterung: Beamte, weiche Stellen, Wirkung bis 2032 (automatisch erzeugt)\n\n")
        f.write(f"## Besoldung 501100 2021 → 2025\n\n| Baustein | Faktor | Veränderung | Stufe {STUFE_A_ALT}: Faktor |\n|---|---:|---:|---:|\n")
        for a, b in zip(b6, b8):
            f.write(f"| {a['baustein']} | {de(a['faktor'], 3)} | {de(a['veraenderung_proz'], 1)} % | {de(b['faktor'], 3)} |\n")
        f.write("\n### Gegenprobe mit den Köpfen aus dem Jahresabschluss\n\n| Jahr | Beamte (JA) | davon ATZ-Ruhephase | Planstellen A besetzt | Differenz | Besoldung je Kopf |\n|---|---:|---:|---:|---:|---:|\n")
        for z in bja:
            f.write(f"| {z['jahr']} | {de(z['beamte_ja_koepfe'], 2)} | {de(z['davon_atz_ruhephase'], 2)} | {de(z['planstellen_a_besetzt_30_06'], 1)} | "
                    f"{de(z['differenz'], 1)} | {de(z['besoldung_je_kopf_eur']) if z['besoldung_je_kopf_eur'] != '' else '–'} |\n")
        f.write("\n| Rechnung | Zeitraum | gesamt | Tabelle | Köpfe | Mix | Rest |\n|---|---|---:|---:|---:|---:|---:|\n")
        for z in bja_z:
            f.write(f"| {z['rechnung']} | {z['von']}–{z['bis']} | {de(z['gesamt'], 3)} | {de(z['tabelle'], 3)} | {de(z['koepfe'], 3)} | {de(z['mix'], 3)} | {de(z['rest'], 3)} |\n")
        f.write("\n## Versorgungsumlage 502100\n\n| Jahr | Umlage EUR | Planstellen A | besetzt A | Quote an Näherung | Hebesatz geschätzt |\n|---|---:|---:|---:|---:|---:|\n")
        for z in vs:
            f.write(f"| {z['jahr']} | {de(z['umlage_502100_eur'])} | {de(z['planstellen_a'], 1)} | {de(z['besetzt_a_30_06'], 1)} | "
                    f"{de(z['quote_proz'], 1)} % | {de(z['hebesatz_geschaetzt_proz'], 1)} % |\n")
        f.write("\n## Fristende der befristeten und Projektstellen im Plan 2027\n\n| Art | Frist bis | Soll | besetzt 01.10.2026 |\n|---|---|---:|---:|\n")
        for z in fz:
            f.write(f"| {z['art']} | {z['befristet_bis_jahr']} | {de(z['vze_soll'], 1)} | {de(z['vze_besetzt_01_10_2026'], 1)} |\n")
        f.write("\n## Rückrechnung 501200 Jahr für Jahr (kalibriert nur 2021)\n\n| Stufe | Jahr | Ist Mio. | nur Tabelle | Abw. | voll | Abw. | weiche Stellen |\n|---|---|---:|---:|---:|---:|---:|---:|\n")
        for z in rr:
            f.write(f"| {z['stufe']} | {z['jahr']} | {de(z['ist_mio'], 2)} | {de(z['modell_nur_tabelle_und_dauerstellen_mio'], 2)} | {de(z['abw_nur_tabelle_proz'], 1)} % | "
                    f"{de(z['modell_voll_mio'], 2)} | {de(z['abw_voll_proz'], 1)} % | {de(z['weiche_stellen_besetzt'], 1)} |\n")
        f.write("\n## Dokumentierte Neubewertungen (KU-Vermerke)\n\nStufe niedrig = Tarif Stufe 3 / Besoldung Stufe 6, hoch = Tarif Stufe 6 / Besoldung Stufe 8; "
                f"Wert je Jahr zu Tabellen 2025. {nb_ohne} Vermerke ohne Tabellenwert (Laufbahnwechsel).\n\n"
                "| Planjahr | Vermerk | Richtung | Stellen | EUR/Jahr niedrig | EUR/Jahr hoch |\n|---|---|---|---:|---:|---:|\n")
        for z in nb:
            f.write(f"| {z['planjahr']} | {z['vermerk']} | {z['richtung']} | {de(z['stellen'], 1)} | {de(z['eur_jahr_stufe_niedrig'])} | {de(z['eur_jahr_stufe_hoch'])} |\n")
        f.write(f"\n## Wirkung bis 2032\n\nVergangenheit 2020–2025: Personalaufwand {de(100 * kenn['g_p'], 2)} %/J = Tarif {de(100 * kenn['g_t'], 2)} % × "
                f"besetzte Stellen {de(100 * kenn['g_m'], 2)} % × Rest {de(100 * kenn['g_r_hist'], 2)} %.\n"
                f"Wachstum 2027–2032: B1-a {de(100 * kenn['g_b1'], 2)} %/J, M0 {de(100 * kenn['g_m0'], 2)} %/J, Paket {de(100 * kenn['g_paket'], 2)} %/J; "  # Trendrest ab 2027 siehe g_r
                f"nur Stellen eingefroren {de(100 * kenn['g_frei'], 2)} %/J, dazu Drift halbiert {de(100 * kenn['g_frei_mix'], 2)} %/J.\n\n"
                "| Nr. | Stellschraube | 2032 Mio. EUR | Summe 2028–2032 | Regel |\n|---|---|---:|---:|---|\n")
        for z in hb:
            f.write(f"| {z['nr']} | {z['stellschraube']} | {de(z['wirkung_2032_mio'], 2)} | {de(z['summe_2028_2032_mio'], 1)} | {z['regel']} |\n")
    for z in hb:
        print(f"{z['nr']:6s} {z['stellschraube'][:60]:60s} {z['wirkung_2032_mio']:8.2f} {z['summe_2028_2032_mio']:8.1f}")
    print({a: round(b, 4) for a, b in kenn.items()})


if __name__ == "__main__":
    main()
