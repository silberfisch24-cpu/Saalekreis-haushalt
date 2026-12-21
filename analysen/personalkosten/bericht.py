"""T25 – Bericht „Personalkosten: Was treibt den Anstieg?“ mit zwei Grafiken.

Liest die Ausgaben von modell.py (out/*.csv) und den Gruppenmix (T25.1-Datei oder Vorläufer), schreibt
BERICHT.md und grafiken/g0_gesamt.svg bis g4_stellen_th.svg (dazu out/ von erweiterung.py und stellenentwicklung.py). Alle Zahlen im Text kommen aus diesen Dateien.
Aufruf (Repo-Root, nach modell.py): python3 -I analysen/personalkosten/bericht.py
"""
import csv, math, pathlib, sys

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(ROOT / "gesamtanalyse" / "werkzeuge"))
import grafik as g  # noqa: E402

OUT, GRAF = HIER / "out", HIER / "grafiken"
GRUPPEN = HIER / "stellenplan" / "out" / "entgeltgruppen.csv"   # T25.1
# Erträge Querbudget 99-1 Personal, Ergebnis (Ist) laut Vorbericht zwei Jahre später; 2027 Plan
ERTRAEGE_PERSONAL = {2019: (1.049, "HH2021_T1 S. 34"), 2020: (0.907, "HH2022_HP S. 35"), 2021: (2.371, "HH2023_HP S. 31"),
                     2022: (3.348, "HH2024_KF S. 32"), 2023: (2.265, "HH2025_T1 S. 32"), 2024: (2.543, "HH2026_T1 S. 33"),
                     2025: (2.711, "HH2027_T1 S. 37"), 2027: (1.795, "HH2027_T1 S. 37")}


def lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader((z for z in f if not z.startswith("#")), delimiter=";"))


def de(x, nk=1):
    return g.de(x, nk)


def block(gr):
    if gr.startswith("S"):
        return "Sozial- und Erziehungsdienst"
    if gr.startswith("E9"):
        return "EG 9a–9c"
    if gr in ("E10", "E11", "E12", "E13", "E14", "E15"):
        return "EG 10–15"
    return "EG 1–8"


def main():
    z501 = [z for z in lies(OUT / "zerlegung_501200.csv") if z["stufe"] == "3"]
    z501_6 = [z for z in lies(OUT / "zerlegung_501200.csv") if z["stufe"] == "6"]
    konten = {z["sachkonto"]: z for z in lies(OUT / "zerlegung_konten.csv")}
    hebel = lies(OUT / "stellschrauben.csv")
    sk = {(int(z["jahr"]), z["sachkonto"]): float(z["betrag_eur"]) for z in lies(OUT / "sachkonten.csv") if z["art"] == "Ist"}
    sk.update({(int(z["jahr"]), "Z10"): float(z["betrag_eur"]) for z in lies(OUT / "zeile10.csv") if z["art"] == "Ist"})
    anstieg = sk[(2025, "501200")] - sk[(2021, "501200")]
    sv_quote21 = sk[(2021, "503200")] / sk[(2021, "501200")]
    sv_entgelt = sv_quote21 * sk[(2025, "501200")] - sk[(2021, "503200")]
    sv_satz = sk[(2025, "503200")] - sv_quote21 * sk[(2025, "501200")]
    ant = {z["baustein"].split(" (")[0].split(",")[0]: float(z["anteil_log_proz"]) for z in z501}
    ant6 = {z["baustein"].split(" (")[0].split(",")[0]: float(z["anteil_log_proz"]) for z in z501_6}
    namen = [("Tarif", "Tarifabschlüsse"), ("Besetzte Beschäftigtenstellen am 30.06.", "Mehr besetzte Stellen"),
             ("Gruppenmix", "Einstufung (Gruppenmix)"), ("Arbeitszeit und Jahressonderzahlung Ost", "Angleichung Ost"),
             ("Rest: Stufen netto", "Rest (Stufen, weiche Stellen, Musikschule)")]
    zu = {j: sk[(j, "Z10")] / 1e6 - ERTRAEGE_PERSONAL[j][0] for j in (2020, 2025)}
    pz = lambda a, b: de(100 * (b / a - 1), 1)
    pj_ = lambda a, b: de(100 * ((b / a) ** 0.2 - 1), 1)
    mio = {lab: anstieg * ant[k] / 100 / 1e6 for k, lab in namen}

    # Grafik 0 (Einstieg): Anstieg des gesamten Personalaufwands 2021–2025 nach Konten, unterteilt nach Treibern
    kv = {k: float(z["veraenderung"]) / 1e6 for k, z in konten.items()}
    sv_e, sv_s = sv_entgelt / 1e6, sv_satz / 1e6
    uebrige = kv["502200"] + kv["501201"] + kv["504101"] + kv["501907"] + kv["übrige"]
    steuer, fest, folgt = g.SCHLECHT, g.IST, g.SCHLECHT_HELL
    zeilen0 = [("Entgelte Beschäftigte", [(mio["Tarifabschlüsse"], fest, "Tarif"), (mio["Angleichung Ost"], fest, ""),
                                          (mio["Mehr besetzte Stellen"], steuer, "Stellen"), (mio["Einstufung (Gruppenmix)"], steuer, ""),
                                          (mio["Rest (Stufen, weiche Stellen, Musikschule)"], steuer, "weich")]),
               ("Sozialversicherung", [(sv_s, fest, ""), (sv_e, folgt, "folgt Entgelten")]),
               ("Versorgungsumlage Beamte", [(kv["502100"], fest, "")]),
               ("Zusatzversorgung, Leistungsentgelt, Übrige", [(uebrige, folgt, "")]),
               ("Besoldung Beamte", [(kv["501100"], g.GUT, "")]),
               ("Honorare", [(kv["501900"], g.GUT, "")])]
    s0 = g.Svg("Gut drei Viertel des Anstiegs sind Entgelte, und dort wirken Tarif und Stellenzahl",
               "Waagerechte gestapelte Balken: Veränderung des Personalaufwands 2021–2025 nach Konten in Mio. EUR, "
               "unterteilt in nicht steuerbare Teile (Tarif, Ost, Beitragssätze, Versorgung), steuerbare Teile (Stellen, Einstufung, "
               "weiche Stellen) und Teile, die den Entgelten folgen", h=300)
    L, R, oben0, zh = 300, 690, 50, 32
    vmin0, vmax0 = -2.0, 14.0
    xx = lambda v: L + (v - vmin0) / (vmax0 - vmin0) * (R - L)
    for t in range(-2, 15, 2):
        s0.linie(xx(t), oben0 - 4, xx(t), oben0 + zh * len(zeilen0), g.TEXT if t == 0 else g.RASTER)
        s0.text(xx(t), oben0 + zh * len(zeilen0) + 14, g.de(t, 0), 11, g.GEDAEMPFT, "middle")
    s0.text(L - 22, oben0 + zh * len(zeilen0) + 14, "Mio. EUR", 11, g.GEDAEMPFT, "end")
    for i, (lab, teile) in enumerate(zeilen0):
        yy = oben0 + i * zh
        s0.text(L - 8, yy + 19, lab, 12, g.TEXT, "end")
        pos = 0.0
        for wert, farbe, kurz in teile:
            a, b = (pos, pos + wert) if wert >= 0 else (pos + wert, pos)
            s0.rect(xx(a), yy + 5, xx(b) - xx(a), zh - 10, farbe, rx=0)
            if pos:
                s0.linie(xx(pos), yy + 5, xx(pos), yy + zh - 5, g.WEISS, 1.5)
            if kurz and xx(b) - xx(a) > 7 * len(kurz) + 6:
                s0.text((xx(a) + xx(b)) / 2, yy + 20, kurz, 11, g.WEISS if farbe in (steuer, fest) else g.TEXT, "middle", 600)
            pos += wert
        summe = sum(w for w, _, _ in teile)
        s0.text(xx(max(pos, 0)) + 5 if summe >= 0 else xx(0) + 5, yy + 20, g.de(summe, 1, vz=True), 12, g.TEXT, "start", 600)
    g.legende(s0, 20, 28, [("nicht steuerbar (Tarif, Ost, Beitragssätze, Versorgung)", fest, "flaeche"),
                           ("vom Kreis steuerbar (Stellen, Einstufung, weiche Stellen)", steuer, "flaeche")])
    g.legende(s0, 20, oben0 + zh * len(zeilen0) + 34, [("folgt den Entgelten", folgt, "flaeche"), ("Rückgang", g.GUT, "flaeche")])
    s0.quelle("Sachkonten Ist 2021 (HH2023_HP) und 2025 (HH2027_T1); Zerlegung analysen/personalkosten/modell.py")
    GRAF.mkdir(exist_ok=True)
    s0.schreibe(GRAF / "g0_gesamt.svg")

    # Grafik 1: Treiber des Anstiegs 501200 in Mio. EUR
    GRAF.mkdir(exist_ok=True)
    s1 = g.Svg("Der Tarif und mehr Stellen treiben die Entgelte, die Einstufung kaum",
               "Waagerechte Balken: Anteil der Treiber am Anstieg der Entgelte für Beschäftigte 2021–2025 in Mio. EUR", h=190)
    g.balken_h(s1, [{"label": lab, "wert": round(v, 2), "farbe": g.SCHLECHT if v >= 2 else g.IST} for lab, v in mio.items()],
               oben=20, links=290, nk=1)
    s1.quelle("Sachkonto 501200 Ist 2021 (HH2023_HP) und 2025 (HH2027_T1); Zerlegung analysen/personalkosten/modell.py")
    s1.schreibe(GRAF / "g1_treiber.svg")

    # Grafik 2: Anteile der Gruppenblöcke am Soll der Beschäftigtenstellen 2021–2027
    soll = [z for z in lies(GRUPPEN) if z["art"] == "soll" and z.get("teil", "B") == "B"]
    jahre = sorted({int(z["jahr"]) for z in soll})
    anteile = {}
    for j in jahre:
        summe = sum(float(z["vze"]) for z in soll if int(z["jahr"]) == j)
        for z in soll:
            if int(z["jahr"]) == j:
                b = block(z["gruppe"])
                anteile.setdefault(b, {}).setdefault(j, 0.0)
                anteile[b][j] += 100 * float(z["vze"]) / summe
    s2 = g.Svg("Der Mix verschiebt sich von EG 1–8 zu EG 9, aber langsam",
               "Linien: Anteil der Gruppenblöcke an den Beschäftigtenstellen im Stellenplan (Soll) in Prozent", h=360)
    farben = {"EG 1–8": g.GUT, "EG 9a–9c": g.SCHLECHT, "EG 10–15": g.TEXT, "Sozial- und Erziehungsdienst": g.IST}
    g.linien(s2, [{"name": b, "werte": {j: round(anteile[b][j], 1) for j in jahre if j in anteile[b]}, "farbe": farben[b],
                   "beschriftung": "letzter"} for b in farben], jahre,
             vmin=0, vmax=50, schritt=10, einheit="%", oben=50, unten=300, rechts=560)
    g.legende(s2, 70, 30, [(b, farben[b], "linie") for b in farben])
    s2.quelle("Stellenplan Teil B 2021–2027 (HH2022_HP bis HH2027_T1)")
    s2.schreibe(GRAF / "g2_gruppenmix.svg")

    # Erweiterung: Beamte, weiche Stellen, Wirkung bis 2032 (erweiterung.py)
    be = {z["baustein"].split(" (")[0].split(",")[0]: float(z["veraenderung_proz"]) for z in lies(OUT / "beamte.csv") if z["stufe"] == "6"}
    vs = {int(z["jahr"]): z for z in lies(OUT / "versorgung.csv")}
    fz = lies(OUT / "fristende_2027.csv")
    ph = {z["nr"]: z for z in lies(OUT / "projektion_hebel.csv")}
    pj = {}
    for z in lies(OUT / "projektion.csv"):
        pj.setdefault(z["pfad"].split(" ")[0], {})[int(z["jahr"])] = float(z["personalaufwand_mio"])
    z10 = {int(z["jahr"]): float(z["betrag_eur"]) / 1e6 for z in lies(OUT / "zeile10.csv")}
    nb = lies(OUT / "neubewertungen.csv")
    hoch = lambda von, bis, sp="stellen": sum(float(z[sp]) for z in nb if z["vermerk"] == "zum Termin" and z["richtung"] == "höher"
                                             and von <= int(z["planjahr"]) <= bis)
    bei_aus = [float(z["stellen"]) for z in nb if z["vermerk"] == "bei Ausscheiden" and z["richtung"] == "tiefer"
               and int(z["planjahr"]) >= 2021]
    ar = {int(z["jahr"]): z for z in lies(OUT / "abbaupfad_reihenfolge.csv")}
    av = {(z["variante"], int(z["jahr"])): z for z in lies(OUT / "abbaupfad_varianten.csv")}
    vf = lambda v_, j, sp: float(av[(v_, j)][sp])
    v_summe = lambda v_: sum(float(z["ersparnis_mio"]) for (vv, _), z in av.items() if vv == v_)
    v_erreicht = lambda v_: min(j for (vv, j) in av if vv == v_ and vf(v_, j, "abbau_kum") >= vf(v_, 2032, "abbau_kum") - 0.6)
    arf = lambda j, sp: float(ar[j][sp])
    summe_ar = lambda sp: sum(float(z[sp]) for z in ar.values())
    erreicht = lambda sp: min(j for j in ar if float(ar[j][sp]) >= float(ar[2032]["abbau_gleichmaessig_kum"]) - 0.6)
    rr = {(z["stufe"], int(z["jahr"])): z for z in lies(OUT / "rueckrechnung.csv")}
    rrf = lambda st, j, sp: float(rr[(st, j)][sp])
    max_abw = max(abs(rrf(st, j, "abw_voll_proz")) for st in ("3", "6") for j in (2023, 2024, 2025))
    eingefroren = {j: pj["M0"][j] + (float(ph["P1"]["wirkung_2032_mio"]) if j == 2032 else 0) for j in (2027, 2032)}
    frei_vze = sum(float(z["vze_soll"]) for z in fz if z["art"] == "Befristete Stellen")
    frist = lambda art, j: sum(float(z["vze_soll"]) for z in fz if z["art"] == art and z["befristet_bis_jahr"] == str(j))
    bk = {int(z["jahr"]): z for z in lies(OUT / "beamte_koepfe.csv")}
    bg = {z["rechnung"].split()[-1]: z for z in lies(OUT / "beamte_gegenprobe.csv")}
    rest_proz = lambda r: de(100 * (float(bg[r]["rest"]) - 1), 1)
    wachs = lambda r: 100 * ((r[2032] / r[2027]) ** (1 / 5) - 1)
    jj = list(range(2020, 2033))
    s3 = g.Svg("Ohne Steuerung wächst das Personal bis 2032 auf über 100 Mio. EUR",
               "Linien: Personalaufwand in Mio. EUR; Ist bis 2025, Plan 2026/2027, danach Pfade", h=360)
    ist = {j: z10[j] for j in range(2020, 2026)}
    plan = {j: pj["B0"].get(j, z10.get(j)) for j in range(2025, 2033)}
    plan[2025], plan[2026] = z10[2025], z10[2026]
    trend = {j: pj["M0"][j] for j in range(2027, 2033)}
    paket = {j: pj["Dämpfungspaket"][j] for j in range(2027, 2033)}
    g.linien(s3, [dict(name="Ist", werte=ist, farbe=g.TEXT),
                  dict(name="Trend", werte=trend, farbe=g.SCHLECHT, strich="6 4", beschriftung="letzter"),
                  dict(name="Plan", werte=plan, farbe=g.IST, strich="6 4", beschriftung="letzter"),
                  dict(name="Dämpfung", werte=paket, farbe=g.GUT, beschriftung="letzter")], jj,
             vmin=50, vmax=110, schritt=10, oben=50, unten=300, rechts=560)
    g.legende(s3, 70, 30, [("Ist", g.TEXT, "linie"), ("Trend (Modell)", g.SCHLECHT, "linie"),
                           ("Plan HH 2027", g.IST, "linie"), ("Dämpfungspaket", g.GUT, "linie")])
    s3.quelle("Zeile 10 Gesamtergebnisplan (HH2022_HP bis HH2027_T1); Pfade analysen/personalkosten/erweiterung.py und analysen/szenarien")
    s3.schreibe(GRAF / "g3_pfade_2032.svg")

    # Stellenplan-Entwicklung (stellenentwicklung.py)
    se_top = lies(OUT / "stellen_top3.csv")
    se_umg = lies(OUT / "stellen_umgliederungen.csv")
    se_frei = {z["stichtag"][-4:]: z for z in lies(OUT / "stellen_frei_stichtage.csv")}
    se_dauer = lies(OUT / "stellen_dauerhaft_frei.csv")
    se_k = {z["kennwert"]: float(z["wert"]) for z in lies(OUT / "stellen_kennwerte.csv")}
    se_eb = lies(OUT / "stellen_ebenen.csv")
    th_rows = sorted([z for z in se_eb if z["ebene"] == "Teilhaushalt" and (float(z["soll_2020"]) or float(z["soll_2026"]))],
                     key=lambda z: -float(z["diff"]))
    TH_KURZ = {"01": "Verwaltungssteuerung", "02": "Interner Service, Ordnung", "03": "Sicherheit, Verkehr",
               "04": "Schulen und Sport", "05": "Kultur", "06": "Soziales", "07": "Jugend",
               "08": "Gesundheit, Veterinäramt", "09": "Planen, Bauen, Umwelt", "10": "Finanzleistungen"}
    AMT_KURZ = {"01-2": "Rechnungsprüfung, Personalrat", "04-1": "Bildungsamt", "06-4": "SGB II",
                "03-2": "Straßenverkehrsamt", "06-1": "Sozialamt", "07": "Jugendamt"}
    PROD_KURZ = {"24322": "IT an Schulen (Medienzentrum)", "11122": "Rechnungsprüfung",
                 "31211": "Unterkunft und Heizung SGB II", "27111": "Kreisvolkshochschule"}

    import sqlite3
    _con = sqlite3.connect(ROOT / "db" / "haushalt.sqlite")
    PROD_NAME = {p_: n_ for p_, n_ in _con.execute("select produkt_nr, bezeichnung from produkt where haushaltsjahr=2027")}
    _con.close()

    def kurzname(z):
        e = z["einheit"]
        if z["ebene"] == "Teilhaushalt":
            return TH_KURZ.get(e, e)
        if z["ebene"] == "Amt":
            return AMT_KURZ.get(e, z["name"].split(" ", 1)[1])
        if e.startswith("U:"):
            return e[2:] + "¹"
        return PROD_KURZ.get(e, PROD_NAME.get(e, z["name"].split(" ", 1)[1]))

    def topzelle(ebene, richtung):
        zz = [z for z in se_top if z["ebene"] == ebene and z["richtung"] == richtung]
        if not zz:
            return "–"
        return "; ".join(f"{kurzname(z)} {de(float(z['diff']), 1).replace('-', '−') if float(z['diff']) < 0 else '+' + de(float(z['diff']), 1)}" for z in zz)

    d_soll = se_k["soll_2026"] - se_k["soll_2020"]
    top3_th = sum(float(z["diff"]) for z in th_rows[:3])
    umg_2020 = [z for z in se_umg if z["zeitraum"] != "2027"]
    umg_2027 = [z for z in se_umg if z["zeitraum"] == "2027"][0]
    frei_quote = [float(z["frei_proz"]) for j, z in se_frei.items() if j in ("2023", "2024", "2025", "2026")]
    besetzt = lambda j: float(se_frei[str(j)]["besetzt"])
    abg_ist = {2022: 76, 2023: 92}     # Abgänge insgesamt: JA2022 S. 49, JA2023 S. 54
    friktion = sum(abg_ist.values()) / len(abg_ist) * 6 / 12
    nach_b = lambda v_, j: (vf(v_, j, "sonstige_kum") - vf(v_, j, "davon_sonstige_genutzt")) + vf(v_, j, "renten_nachbesetzbar")
    abg_kum = lambda v_, j: vf(v_, j, "sonstige_kum") + vf(v_, j, "renten_kum")
    treib = lies(OUT / "stellen_treiber_aemter.csv")
    tr_name = lambda z: (PROD_KURZ.get(z["einheit"]) or (z["einheit"][2:] if z["einheit"].startswith("U:") else PROD_NAME.get(z["einheit"], z["name"])))
    tr_satz = lambda a_: " und ".join(f"{tr_name(z)} {'+' if float(z['diff']) >= 0 else '−'}{de(abs(float(z['diff'])), 1)}" for z in treib if z["amt_kz"] == a_)
    d_bes = besetzt(2026) - besetzt(2020)
    d_bes26 = besetzt(2026) - besetzt(2025)
    d_soll26 = se_k["soll_2026"] - se_k["soll_2025"]
    frei_ab26 = float(se_frei["2025"]["frei"]) - float(se_frei["2026"]["frei"])

    # Grafik 4: Veränderung der Soll-Stellen 2020–2025 je Teilhaushalt
    s4 = g.Svg("Rund zwei Drittel der neuen Stellen entstanden in Soziales, Jugend und Schulen",
               "Waagerechte Balken: Veränderung der Stellen laut Teilstellenplänen (Soll) 2020 bis 2026 je Teilhaushalt", h=330)
    L4, R4, oben4, zh4 = 210, 640, 30, 26
    vmin4, vmax4 = -10.0, 40.0
    x4 = lambda v: L4 + (v - vmin4) / (vmax4 - vmin4) * (R4 - L4)
    for t_ in range(-10, 41, 10):
        s4.linie(x4(t_), oben4 - 4, x4(t_), oben4 + zh4 * len(th_rows), g.TEXT if t_ == 0 else g.RASTER)
        s4.text(x4(t_), oben4 + zh4 * len(th_rows) + 14, g.de(t_, 0), 11, g.GEDAEMPFT, "middle")
    s4.text(L4 - 22, oben4 + zh4 * len(th_rows) + 14, "Stellen", 11, g.GEDAEMPFT, "end")
    for i, z in enumerate(th_rows):
        v = float(z["diff"])
        yy = oben4 + i * zh4
        s4.text(L4 - 8, yy + 17, TH_KURZ.get(z["einheit"], z["einheit"]), 12, g.TEXT, "end")
        a_, b_ = (0, v) if v >= 0 else (v, 0)
        s4.rect(x4(a_), yy + 5, x4(b_) - x4(a_), zh4 - 10, g.SCHLECHT if v > 0 else g.GUT, rx=0)
        s4.text(x4(max(v, 0)) + 5, yy + 17, g.de(v, 1, vz=True), 12, g.TEXT, "start", 600)
    s4.quelle("Teilstellenpläne HH 2020 und HH 2026; analysen/personalkosten/stellenentwicklung.py")
    s4.schreibe(GRAF / "g4_stellen_th.svg")

    j0, j1 = jahre[0], jahre[-1]
    a = lambda b, j: de(anteile[b][j], 1)
    hb = {h["nr"]: h for h in hebel}
    eur = lambda nr: de(abs(float(hb[nr]["wirkung_eur_jahr"])) / 1e6, 2)
    PREIS_2032 = 1.035 ** 7   # DOKUPRAXIS §13: Wirkung 2032 = Wert Ist 2025 × 1,035^7
    eur32 = lambda nr: de(abs(float(hb[nr]["wirkung_eur_jahr"])) / 1e6 * PREIS_2032, 2)
    z_ = lambda j: sk[(j, "Z10")] / 1e6
    umg_zeilen = "\n".join(f"| {u['einheit']} | {de(float(u['verschoben_brutto']), 1)} | "
                           f"{'+' if float(u['netto']) >= 0 else '−'}{de(abs(float(u['netto'])), 1)} |" for u in umg_2020)
    dauer_zeilen = "\n".join(f"| {PROD_KURZ.get(z['produkt_nr'], PROD_NAME.get(z['produkt_nr'], z['produkt']))} | {de(float(z['soll_2026']), 1)} | "
                             f"{de(float(z['sockel_frei']), 1)} | {de(max(float(z[k]) for k in ('frei_2023', 'frei_2024', 'frei_2025', 'frei_2026')), 1)} |"
                             for z in se_dauer[:5])
    t = f"""# Personalkosten: Was treibt den Anstieg?

*T25, Stand 20.12.2026. Erzeugt von `analysen/personalkosten/bericht.py` – nicht von Hand ändern. Modell und Daten: README.md.*

## Kernaussage

Das Personal kostete 2025 {de(z_(2025), 1)} Mio. EUR, ein Drittel mehr als 2020. Gut die Hälfte des Anstiegs bei den Entgelten
sind Tarifabschlüsse, ein Drittel mehr besetzte Stellen. Die Einstufung erklärt nur {de(ant['Gruppenmix'], 0)} bis {de(ant6['Gruppenmix'], 0)} %.
Von 2020 bis 2026 kamen {de(d_soll, 0)} Stellen hinzu, rund zwei Drittel davon in Soziales, Jugend und Schulen. Abgebaut wurde kaum.
Allein im Jahr bis Mitte 2026 wurden {de(d_bes26, 0)} Stellen mehr besetzt.
Der Hebel des Kreises ist deshalb die Zahl der Stellen. Läuft der Trend weiter, kostet das Personal 2032 rund {de(pj['M0'][2032], 0)} Mio. EUR,
mit einem Abbau über Abgänge rund {de(pj['Dämpfungspaket'][2032], 0)} Mio. EUR.

## 1 Wie stark sind die Kosten gestiegen?

::: grundrechnung Personal [^1]
kosten: {de(z_(2020), 2)} | {de(z_(2025), 2)}
zuschuss: {de(zu[2020], 2)} | {de(zu[2025], 2)}
:::

![Anstieg des Personalaufwands 2021–2025 nach Konten und Treibern](grafiken/g0_gesamt.svg)[^2]

Von 2021 bis 2025 stieg der Personalaufwand um {de(float(konten['Zeile 10']['veraenderung']) / 1e6, 1)} Mio. EUR. Drei Viertel davon sind Entgelte der
Tarifbeschäftigten, knapp ein Fünftel Sozialversicherung, die den Entgelten folgt. Gegenbewegungen gibt es kaum: Die Erträge des
Personalbudgets stiegen nur von {de(ERTRAEGE_PERSONAL[2021][0], 2)} auf {de(ERTRAEGE_PERSONAL[2025][0], 2)} Mio. EUR.[^3]

## 2 Was treibt die Entgelte?

![Treiber des Anstiegs der Entgelte 2021–2025](grafiken/g1_treiber.svg)[^4]

**Fakt.** {de(ant['Tarif'], 0)} % des Anstiegs der Entgelte kommen aus den Tarifabschlüssen, {de(ant['Besetzte Beschäftigtenstellen am 30.06.'], 0)} % aus mehr besetzten
Stellen, {de(ant['Gruppenmix'], 0)} % aus dem Gruppenmix und {de(ant['Arbeitszeit und Jahressonderzahlung Ost'], 0)} % aus der Angleichung Ost. Der Rest von {de(ant['Rest: Stufen netto'], 0)} % sind vor allem
mehr weiche Stellen (befristete, Projekt- und Musikschulstellen).

**Bewertung.** Den Tarif kann der Kreis nicht steuern. Die Einstufung ist kein großer Kostentreiber, auch nicht die echten
Höherbewertungen (Vertiefung A). Steuerbar ist vor allem, wie viele Stellen es gibt und wie viele davon besetzt werden.

## 3 Wo sind die Stellen entstanden?

| Stand | Stellen laut Plan | besetzt am 30.06. | frei |
|---|---:|---:|---:|
| 2020 | {de(se_k['soll_2020'], 1)} | {de(besetzt(2020), 1)} | {de(float(se_frei['2020']['frei']), 1)} |
| 2025 | {de(se_k['soll_2025'], 1)} | {de(besetzt(2025), 1)} | {de(float(se_frei['2025']['frei']), 1)} |
| 2026 | {de(se_k['soll_2026'], 1)} | {de(besetzt(2026), 1)} | {de(float(se_frei['2026']['frei']), 1)} |

**Fakt.** Von 2020 bis 2026 kamen {de(d_soll, 1)} Stellen in den Stellenplan, besetzt sind {de(d_bes, 0)} mehr.[^5]
Der Sprung im letzten Jahr ist besonders groß: Bis zum 30.06.2026 kamen {de(d_soll26, 1)} Stellen dazu, besetzt wurden {de(d_bes26, 0)} mehr,
rund die Hälfte davon auf Stellen, die vorher frei waren. Das kostet rechnerisch rund {de(d_bes26 * se_k['je_stelle'] / 1e6, 1)} Mio. EUR im Jahr mehr.
Es steckt im Plan 2027, im Ist erscheint es erst mit dem Jahresabschluss 2026.[^6]

![Veränderung der Stellen 2020–2026 je Teilhaushalt](grafiken/g4_stellen_th.svg)

| Ebene | größter Aufbau 2020–2026 | größter Abbau 2020–2026 |
|---|---|---|
| Teilhaushalt | {topzelle('Teilhaushalt', 'Aufbau')} | {topzelle('Teilhaushalt', 'Abbau')} |
| Amt | {topzelle('Amt', 'Aufbau')} | {topzelle('Amt', 'Abbau')} |
| Produkt | {topzelle('Produkt', 'Aufbau')} | {topzelle('Produkt', 'Abbau')} |

¹ Mehrere Produktnummern zusammengefasst, weil Produkte neu nummeriert oder geteilt wurden. So zählt keine bloße Umbuchung als Aufbau oder Abbau
(zusammen {de(se_k['umg_brutto'], 0)} Stellen, Vertiefung E).

**Was dahinter steht.** Im Sozialamt wuchsen vor allem {tr_satz('06-1')}. Im Jugendamt waren es {tr_satz('07')}.
Im Bildungsamt ist es fast nur die IT an Schulen, eine neue Aufgabe seit 2021, die 2027 ins IT-Amt wechselt.
Abgebaut wurden in einzelnen Produkten höchstens 4 Stellen.

**Bewertung.** Der Aufbau sitzt in wenigen Bereichen, und er geht weiter. 2026 kamen fast doppelt so viele besetzte Stellen dazu wie 2025.
Dass dabei auch freie Stellen besetzt wurden, zeigt: Freie Stellen im Plan sind keine sichere Einsparung (Abschnitt 4).

## 4 Werden alle Stellen gebraucht?

**Fakt.** An jedem Stichtag waren 2023 bis 2026 zwischen {de(min(frei_quote), 1)} und {de(max(frei_quote), 1)} % der Stellen frei, im Mittel {de(se_k['frei_mittel'], 0)} Stellen.[^7]
In {de(se_k['dauer_n'], 0)} Produkten war an allen vier Stichtagen mindestens eine ganze Stelle frei, zusammen mindestens {de(se_k['dauer_sockel'], 1)} Stellen.
Über alle Produkte gerechnet sind {de(se_k['sockel_alle'], 1)} Stellen seit vier Jahren durchgehend frei.

| Produkt | Soll 2026 | durchgehend frei | höchstens frei |
|---|---:|---:|---:|
{dauer_zeilen}

**Rechnung.** 2022 und 2023 verließen {abg_ist[2022]} und {abg_ist[2023]} Beschäftigte die Verwaltung.[^8] Bei sechs Monaten bis zur Wiederbesetzung wären rund {de(friktion, 0)} Stellen frei. Tatsächlich sind es
rund {de(se_k['frei_mittel'], 0)}. Würden die {de(se_k['sockel_alle'], 0)} durchgehend freien Stellen besetzt, kostete das rund
{de(se_k['sockel_alle'] * se_k['je_stelle'] / 1e6, 1)} Mio. EUR im Jahr.[^8]

**Bewertung.** Die Auswertung ergibt Sinn, aber nicht als Sparbetrag im Plan: Freie Stellen sind dort schon nur zum Teil veranschlagt.[^9]
Ihr Wert liegt woanders. Eine Stelle, die vier Jahre frei bleibt, ohne dass die Aufgabe liegen bleibt, wird offenbar nicht gebraucht.
Sie ist zugleich eine Reserve, die jederzeit besetzt werden kann. Für jede solche Stelle sollte die Verwaltung den Bedarf begründen
oder sie mit dem Vermerk „künftig wegfallend“ versehen. Unsicher bleibt der Grund im Einzelfall: Teilzeit, Elternzeit oder Fachkräftemangel
sehen in den Zahlen gleich aus. Beim Personalmanagement liegen wahrscheinlich Ausbildungs- oder Poolstellen dahinter, das ist zu klären.

## 5 Was kann der Kreis steuern?

| Stellschraube | Drehung | Wirkung 2032 je Jahr | wer entscheidet |
|---|---|---:|---|
| Stellenzahl | 10 besetzte Stellen weniger | −{eur32('S5')} Mio. EUR | Kreistag |
| Befristete Stellen | 10 von 53 auslaufen lassen | −{eur32('S12')} Mio. EUR | Verwaltung, Kreistag |
| Wiederbesetzung | Altersabgänge 3 Monate später besetzen | −{eur32('S6')} Mio. EUR | Verwaltung |
| Höherbewertungen 2027 | nicht vollziehen | −{eur32('S8')} Mio. EUR | Verwaltung, Kreistag |
| zum Vergleich: Tarifabschluss | +1 Prozentpunkt | +{eur32('S1')} Mio. EUR | Tarifparteien |

Wirkung im Preisstand 2032, Basis Ist 2025.[^10]

## 6 Wie kann die Stellenzahl bis 2032 sinken?

![Personalaufwand: Ist, Plan, Trend und Dämpfung bis 2032](grafiken/g3_pfade_2032.svg)[^11]

**Ziel.** Bis 2032 sind {de(arf(2032, 'abbau_gleichmaessig_kum'), 0)} Stellen weniger besetzt als 2027. Das sind so viele, wie seit 2022 an Dauerstellen hinzukamen.
Kündigungen braucht es dafür nicht, der Abbau läuft über Fristenden und Abgänge. Der Weg unten ist ein Kompromiss:
Die Hälfte der befristeten, Projekt- und Musikschulstellen läuft aus, die andere Hälfte wird verlängert oder entfristet.

**Was frei wird.** Die Renten sind recht sicher bekannt: bis 2032 {de(vf('Kompromiss', 2032, 'renten_kum'), 0)} Stellen ohne Fallsteuerung.
Dazu kommen sonstige Abgänge wie Kündigungen und Wechsel. *Annahme: 2 % der besetzten Stellen im Jahr*, also rund
{de(vf('Kompromiss', 2028, 'sonstige_kum'), 0)} Stellen im Jahr. Stellen der Fallsteuerung in den Hilfen zur Erziehung werden immer nachbesetzt und zählen nicht mit.[^12]

| Schritt | wann | besetzte Stellen weniger |
|---|---|---:|
| 0 Durchgehend freie Stellen streichen | 2027 | 0 (aber {de(se_k['sockel_alle'], 0)} Stellen weniger im Plan) |
| 1 Hälfte der befristeten und Projektstellen bei Fristende auslaufen lassen | 2027–2031 | {de(vf('Kompromiss', 2032, 'befristet_projekt_kum'), 0)} |
| 2 Hälfte der Musikschulstellen auslaufen lassen | Ende 2027 | {de(vf('Kompromiss', 2032, 'musikschule_kum'), 0)} |
| 3 Sonstige Abgänge nur nach Prüfung nachbesetzen | 2028–2032 | {de(vf('Kompromiss', 2032, 'davon_sonstige_genutzt'), 0)} von {de(vf('Kompromiss', 2032, 'sonstige_kum'), 0)} |
| 4 Renten nur bei Bedarf nicht nachbesetzen (Reserve) | 2028–2032 | {de(vf('Kompromiss', 2032, 'davon_renten_genutzt'), 0)} von {de(vf('Kompromiss', 2032, 'renten_kum'), 0)} |
| **zusammen** | **{v_erreicht('Kompromiss')} erreicht** | **{de(vf('Kompromiss', 2032, 'abbau_kum'), 0)}** |

**Zwei Regeln.**
1. *Früher Abbau spart mehr als später.* Jede befristete Stelle, die bei Fristende ausläuft, statt später durch einen anderen Abgang ausgeglichen zu werden,
   spart bis 2032 im Schnitt rund
   {de((v_summe('alle') - v_summe('keine')) / (vf('alle', 2032, 'befristet_projekt_kum') + vf('alle', 2032, 'musikschule_kum')), 2)} Mio. EUR mehr.
2. *Jeder Verbleib hat einen Gegeneffekt.* Jede verlängerte oder entfristete Stelle muss durch einen anderen Abgang ausgeglichen werden,
   dessen Stelle dann nicht nachbesetzt wird.

| Annahme für befristete, Projekt- und Musikschulstellen | Ziel erreicht | Abgänge nachbesetzbar bis 2032 | Ersparnis 2028–2032 |
|---|---|---:|---:|
| alle laufen aus | {v_erreicht('alle')} | {de(nach_b('alle', 2032), 0)} von {de(abg_kum('alle', 2032), 0)} | {de(v_summe('alle'), 1)} Mio. EUR |
| **Kompromiss: die Hälfte läuft aus** | **{v_erreicht('Kompromiss')}** | **{de(nach_b('Kompromiss', 2032), 0)} von {de(abg_kum('Kompromiss', 2032), 0)}** | **{de(v_summe('Kompromiss'), 1)} Mio. EUR** |
| keine läuft aus | {v_erreicht('keine')} | {de(nach_b('keine', 2032), 0)} von {de(abg_kum('keine', 2032), 0)} | {de(v_summe('keine'), 1)} Mio. EUR |

Ohne sonstige Abgänge (Annahme 0 %) würde das Ziel erst 2031 erreicht, und die meisten Renten dürften nicht nachbesetzt werden.

**Warum diese Reihenfolge.** Befristete Stellen enden ohnehin, niemand verliert eine Dauerstelle. Sonstige Abgänge gibt es jedes Jahr, sie sind der laufende Hebel:
Jede Nachbesetzung wird geprüft. Die Annahme von 2 % ist vorsichtig, 2022 gingen 76 Beschäftigte, nur 26 davon in Rente.
Die Renten kommen erst ab 2029 in großer Zahl. Sie bleiben Reserve, falls weniger Beschäftigte gehen als angenommen,
und geben Zeit, Aufgaben zu prüfen, Personal umzusetzen und Abläufe umzubauen.

**Warum die freien Stellen davor stehen.** Sie zählen nicht zu den {de(arf(2032, 'abbau_gleichmaessig_kum'), 0)}, weil dort niemand arbeitet und heute nichts gespart wird.
Ohne Streichung kann die Verwaltung sie aber jederzeit besetzen, wie 2026 geschehen. Dann würde jeder Abbau an anderer Stelle wieder aufgefüllt.

**Wirkung.** Gegenüber eingefrorenen Stellen spart der Kompromiss 2028–2032 zusammen {de(v_summe('Kompromiss'), 1)} Mio. EUR, 2032 allein {de(vf('Kompromiss', 2032, 'ersparnis_mio'), 1)} Mio. EUR.[^12]
Läuft der Trend weiter, kostet das Personal 2032 {de(pj['M0'][2032], 1)} Mio. EUR. Mit dem Abbau, einer halbierten Strukturdrift und späterer
Wiederbesetzung sind es {de(pj['Dämpfungspaket'][2032], 1)} Mio. EUR. Der Plan 2027 rechnet ab 2028 nur mit {de(wachs(pj['B0']), 1)} % Wachstum im Jahr.
Ohne diesen Weg ist er nicht zu halten.

## 7 Was folgt daraus?

1. **Stellen statt Einstufung.** Der Kreis steuert die Personalkosten über die Zahl der Stellen. Die Einstufung ist ein Nebenschauplatz.
   Der Aufbau hat sich 2026 noch beschleunigt.
2. **Fristenden als Entscheidungen nutzen.** Bis 2028 enden die Fristen der meisten befristeten, Projekt- und Musikschulstellen.
   Jede Verlängerung oder Entfristung braucht eine Begründung und kostet einen anderen Abgang, der nicht nachbesetzt wird.
3. **Durchgehend freie Stellen prüfen.** Die rund {de(se_k['sockel_alle'], 0)} Stellen, die seit vier Jahren frei sind, begründen oder mit „künftig wegfallend“ versehen.
4. **Neue Stellen nur mit Gegenrechnung.** Seit 2020 kamen fast nur Stellen hinzu. Neue Stellen in Querschnittsaufgaben sollten mit dem
   Wegfall anderer Stellen oder einer belegten Entlastung verbunden sein.

## Vertiefungen

### A Einstufung und Neubewertungen

![Anteile der Gruppenblöcke im Stellenplan](grafiken/g2_gruppenmix.svg)[^13]

Der Anteil von EG 1–8 an den Beschäftigtenstellen sank von {a('EG 1–8', j0)} % ({j0}) auf {a('EG 1–8', j1)} % ({j1}), EG 9a–9c stieg von {a('EG 9a–9c', j0)} % auf {a('EG 9a–9c', j1)} %.
Von 2021 bis 2026 wurden {de(hoch(2021, 2026), 0)} Stellen zu einem festen Termin höher bewertet, im Plan 2027 kommen {de(hoch(2027, 2027), 0)} dazu.
Das kostet zusammen {de(hoch(2021, 2027, 'eur_jahr_stufe_niedrig') / 1e6, 2)} bis {de(hoch(2021, 2027, 'eur_jahr_stufe_hoch') / 1e6, 2)} Mio. EUR im Jahr.[^14] Die Stufenaufstiege allein kosteten 2022 rund 1,0 Mio. EUR.[^15]
Die Verschiebung ist real, kostet aber wenig, weil die Tabellenwerte der Gruppen 6 bis 9b nahe beieinander liegen.

### B Beamte und Versorgung

Die Besoldung (501100) sank 2021–2025 um {de(-be['Veränderung Besoldung 501100'], 1)} %, obwohl die Tabelle um {de(be['Besoldungstabelle'], 1)} % stieg.
Der Grund: 2024 arbeiteten im Mittel {de(float(bk[2024]['beamte_ja_koepfe']), 0)} Beamte beim Kreis, im Stellenplan waren {de(float(bk[2024]['planstellen_a_besetzt_30_06']), 0)} Planstellen besetzt.
Rund {de(float(bk[2024]['differenz']), 0)} Beamtenstellen sind mit Tarifbeschäftigten besetzt.[^16] Mit den Köpfen aus dem Jahresabschluss ist der Rest 2021–2024 aufgeklärt
(Inflationsausgleich, Stufen, weniger Altersteilzeit). Die Versorgungsumlage (502100) stieg von {de(float(vs[2021]['umlage_502100_eur']) / 1e6, 2)} auf {de(float(vs[2025]['umlage_502100_eur']) / 1e6, 2)} Mio. EUR.
Sie wird auch für frühere Beamtenstellen erhoben, solange dafür Pensionen laufen. Stellen zu streichen oder umzuwandeln senkt sie deshalb nicht.[^17]

### C Weiche Stellen

Der Plan 2027 hat {de(frei_vze, 1)} befristete Stellen, 15,5 Musikschulstellen und {de(sum(float(z['vze_soll']) for z in fz if z['art'] == 'Projektstellen'), 1)} Projektstellen.
Bei {de(frist('Befristete Stellen', 2027), 1)} befristeten Stellen und allen Musikschulstellen endet die Frist 2027, bei {de(frist('Projektstellen', 2027) + frist('Projektstellen', 2028), 1)} Projektstellen 2027 oder 2028.[^18]
Bei Projektstellen endet oft die Förderung, die Aufgabe bleibt. Die Musikschulstellen ersetzen seit 2025 die Honorare,
sie kosten 2027 rund 1,15 Mio. EUR bei einer Landesförderung von rund 0,59 Mio. EUR (2025).[^19]

### D Wie gut ist das Modell?

Das Modell wurde nur an 2021 angepasst und dann Jahr für Jahr vorwärts gerechnet.[^20]

| Jahr | Ist Entgelte | Modell | Abweichung |
|---|---:|---:|---:|
| 2023 | {de(rrf('3', 2023, 'ist_mio'), 1)} Mio. | {de(rrf('3', 2023, 'modell_voll_mio'), 1)} Mio. | {de(rrf('3', 2023, 'abw_voll_proz'), 1)} % |
| 2024 | {de(rrf('3', 2024, 'ist_mio'), 1)} Mio. | {de(rrf('3', 2024, 'modell_voll_mio'), 1)} Mio. | {de(rrf('3', 2024, 'abw_voll_proz'), 1)} % |
| 2025 | {de(rrf('3', 2025, 'ist_mio'), 1)} Mio. | {de(rrf('3', 2025, 'modell_voll_mio'), 1)} Mio. | {de(rrf('3', 2025, 'abw_voll_proz'), 1)} % |

Es trifft jedes Jahr auf höchstens {de(max_abw, 1)} % genau, auch mit Stufe 6 statt Stufe 3. Die Anteile der Treiber verschieben sich mit der Bezugsstufe
um höchstens {de(max(abs(ant[x] - ant6[x]) for x in ant), 0)} Punkte. Ein verdeckter Einstufungseffekt ist nicht zu sehen.

Schwächen: Die Stufenverteilung der Beschäftigten ist unbekannt, die Rückrechnung zeigt aber keine Lücke, die sie füllen müsste.
Der Tarif ab 2028 ist angenommen. Er bestimmt die Höhe 2032 (±{de(-float(ph['P6']['wirkung_2032_mio']), 1)} Mio. EUR je Punkt), nicht die Reihenfolge der Stellschrauben.
Wie viel Förderung an den Projektstellen hängt, steht nicht in den Unterlagen, die Ersparnis dort ist eine Obergrenze.
Für die Beamten fehlt der Jahresabschluss 2025.

### E Umgliederungen zwischen Produkten

| Umgliederung | verschoben | echte Veränderung 2020–2026 |
|---|---:|---:|
{umg_zeilen}

Erkennung: Eine Produktnummer entsteht oder entfällt, und im selben Planjahr sinkt ein fachlich gleiches Produkt um etwa denselben Wert.
Verschoben ist je Planjahr das Kleinere aus Abgängen und Zugängen innerhalb der Gruppe.[^21]

[^1]: Gesamtkosten = Personalaufwand Zeile 10 Gesamtergebnisplan, Ist 2020 HH2022_HP S. 112, Ist 2025 HH2027_T1 S. 120; Zuschuss = Gesamtkosten abzüglich Erträge des Personalbudgets (HH2022_HP S. 35, HH2027_T1 S. 37).
[^2]: Sachkonten Ist 2021 (HH2023_HP) und 2025 (HH2027_T1), Summe der Teilergebnispläne; Entgelte zerlegt wie in Abschnitt 2, Sozialversicherung mit der Quote 503200/501200 von 2021 aufgeteilt; `out/zerlegung_konten.csv`.
[^3]: Querbudget 99-1 Personal, Erträge (Ergebnis): HH2023_HP S. 31 (2021), HH2027_T1 S. 37 (2025); Plan 2027 {de(ERTRAEGE_PERSONAL[2027][0], 2)} Mio. EUR (HH2027_T1 S. 37).
[^4]: Sachkonto 501200, Ist 2021 HH2023_HP, Ist 2025 HH2027_T1; logarithmische Zerlegung, Tarif aus TVöD-VKA- und SuE-Tabellen (Jahresmittel, Stufe 3), Besetzung am 30.06. aus Stellenplan Teil B; `out/zerlegung_501200.csv`.
[^5]: Teilstellenpläne (Anlagen zu den Teilplänen), Soll: HH 2020 (Textfassung), HH 2025 (HH2025_T1 S. 140–278), HH 2026 (HH2026_T1 S. 146–284), Plan 2027 (HH2027_T1 S. 138–277); besetzt am 30.06. aus der Vorjahresspalte des Folgeplans; Ämter nach HH2027_T1 S. 15; `out/stellen_ebenen.csv`, `out/stellen_top3.csv`. Die Summen der Teilstellenpläne weichen 2020 leicht vom Gesamtstellenplan ab (906,6 Stellen, 808,9 besetzt, Vorjahresspalte HH2021_T1); für die Aufteilung nach Teilhaushalt, Amt und Produkt gibt es nur die Teilstellenpläne.
[^6]: Mehr besetzte Stellen 30.06.2025 → 30.06.2026 × Aufwand je besetzter Stelle 2025 (Fußnote 8); Plan 2027 HH2027_T1 S. 120.
[^7]: Frei = Soll minus besetzt am 30.06., jeweils aus der Vorjahresspalte der Teilstellenpläne 2024–2027 (Stellenanteile, Teilzeit zählt anteilig); durchgehend frei = kleinster Wert der vier Stichtage je Produkt; `out/stellen_frei_stichtage.csv`, `out/stellen_dauerhaft_frei.csv`.
[^8]: Aufwand je besetzter Stelle 2025 = Personalaufwand Zeile 10 (HH2027_T1 S. 120) / 879,862 besetzte Stellen (HH2027_T1 S. 38) = {de(se_k['je_stelle'] / 1e3, 1)} TEUR. Abgänge insgesamt: 2022 76, davon 26 Renten (JA2022 S. 49); 2023 92 (JA2023 S. 54).
[^9]: Der Ansatz 2025 deckte das Soll nur zu 89 %, gemessen an den Kosten je besetzter Stelle (analysen/personal/zeitreihe/BERICHT_ZEITREIHE.md).
[^10]: Wert Ist 2025 (Aufwand je besetzter Stelle wie Fußnote 8, Rechenweg je Zeile `out/stellschrauben.csv`) × 1,035^7 = Preisstand 2032 (Tarifsteigerung 3,5 % im Jahr); 10 Stellen: 0,84 Mio. EUR × 1,27.
[^11]: Zeile 10 Gesamtergebnisplan (HH2022_HP bis HH2027_T1); Trend ab Plan 2027 wie Teil 6 (Fortschreibung 2020–2025 mit Stellenentwicklung, {pj_(sk[(2020, 'Z10')], sk[(2025, 'Z10')])} % im Jahr); Preisstand nach einheitlicher Regel: Tarif 3,5 % im Jahr, Kosten je Stelle = Ist 2025 × 1,035^(Jahr−2025), 2032 {de(se_k['je_stelle'] * 1.035 ** 7 / 1e3, 1)} TEUR. Der Plan 2027 liegt je besetzter Stelle {de(abs(100 * (z10[2027] * 1e6 / besetzt(2026) / (se_k['je_stelle'] * 1.035 ** 2) - 1)), 1)} % {'unter' if z10[2027] * 1e6 / besetzt(2026) < se_k['je_stelle'] * 1.035 ** 2 else 'über'} diesem Pfad. Dämpfungspaket ohne Doppelzählung; `out/projektion.csv`, `out/projektion_hebel.csv`.
[^12]: Besetzte befristete und Projektstellen am 01.10.2026 nach Fristende (Kompromiss: die Hälfte), Musikschule 13,4 besetzte Stellen ab 2028 (Kompromiss: 6,7), Renten HH2027_T1 S. 41 (2028 3, 2029 12, 2030 26, 2031 29, 2032 27); sonstige Abgänge [Annahme] 2 % der besetzten Stellen 30.06.2026 ohne Fallsteuerung/ASD Hilfen zur Erziehung (Produkte 36331, 36332, 36341, 36342, 36343, 36363: 53,2 besetzte Stellen, Teilstellenpläne Plan 2027), Renten ebenso anteilig ohne diese Stellen; Ist 2022: 76 Abgänge, davon 26 Renten (JA2022 S. 49); Reihenfolge der Nutzung 1–4; Ziel = Rückführung auf Soll 2022; `out/abbaupfad_reihenfolge.csv`.
[^13]: Stellenplan Teil B, Spalte Soll, HH2022_HP bis HH2027_T1.
[^14]: Vermerke im Stellenplan HH 2020–2027; Wert je Jahr = Zahl der Stellen × Abstand der Tabellenwerte 2025 (Tarif Stufe 3 bis 6) × 12,75 Monate × Arbeitgeberanteil; `out/neubewertungen.csv`.
[^15]: HH2022_HP S. 39.
[^16]: JA2024 S. 36 (durchschnittliche Zahl der Beamten); Stellenplan Teil A, besetzt am 30.06.2024 (HH2025_T1); Inflationsausgleich § 59b LBesG LSA; `out/beamte_koepfe.csv`.
[^17]: HH2021_T1 S. 40; Satzung Kommunaler Versorgungsverband LSA §§ 31, 33; `out/versorgung.csv`.
[^18]: Stellenplan 2027, befristete Stellen und Projektstellen mit Frist (HH2027_T1); `out/fristende_2027.csv`.
[^19]: JA2024 S. 65; BV 845/2025 S. 1–2.
[^21]: Teilstellenpläne wie Fußnote 5; `out/stellen_umgliederungen.csv`.
[^20]: Besetzung am 30.06. aus Stellenplan Teil B, weiche Stellen am 01.10., TVöD- und SuE-Tabellen, Inflationsausgleichsgeld 2023/2024, SuE-Zulage ab 07/2022, Jahressonderzahlung Ost (HH2021_T1 S. 39); `out/rueckrechnung.csv`.
"""
    (HIER / "BERICHT.md").write_text(t, encoding="utf-8")
    print("BERICHT.md und 5 Grafiken geschrieben")


if __name__ == "__main__":
    main()
