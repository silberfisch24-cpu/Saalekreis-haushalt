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
    kv = lambda j, sp: vf('Kompromiss', j, sp)
    pfad_zeilen = "\n".join(f"| {j} | {de(kv(j, 'befristet_projekt_kum') + kv(j, 'musikschule_kum'), 0)} | {de(kv(j, 'davon_sonstige_genutzt'), 0)} | "
                            f"{de(kv(j, 'davon_renten_genutzt'), 0)} | {de(kv(j, 'abbau_kum'), 0)} | {de(kv(j, 'ersparnis_mio'), 1)} |" for j in range(2028, 2033))
    zr_zeilen = "\n".join(f"| {j} | {'Ist' if j <= 2025 else ('Ansatz' if j <= 2027 else 'Finanzplanung')} | {de(z10[j], 1)} |" for j in sorted(z10) if j <= 2030)
    t = f"""---
id: Q-PERSONAL
teil: Querschnitt
titel: Personalkosten
rechtsbindung: Pflicht mit Spielraum
status: vorläufig abgeschlossen
---
# Personalkosten

*Was treibt den Anstieg, und wie kann er gedämpft werden?*

## Kernaussage

Das Personal kostete 2025 {de(z_(2025), 1)} Mio. EUR, ein Drittel mehr als 2020; getrieben haben das Tarifabschlüsse und {de(d_soll, 0)} neue Stellen bis 2026, kaum die Einstufung.
Steuern kann der Kreis nur die Zahl der Stellen: Werden {de(arf(2032, 'abbau_gleichmaessig_kum'), 0)} besetzte Stellen über Fristenden und Abgänge abgebaut, kostet das Personal 2032 rund {de(pj['Dämpfungspaket'][2032], 0)} statt {de(pj['M0'][2032], 0)} Mio. EUR.
Kündigungen braucht es dafür nicht, aber jede Verlängerung, Entfristung oder Nachbesetzung muss sich daran messen lassen.

::: grundrechnung Personal [^q1]
kosten: {de(z_(2020), 2)} | {de(z_(2025), 2)}
zuschuss: {de(zu[2020], 2)} | {de(zu[2025], 2)}
notiz: Zuschuss = Personalaufwand minus Erträge des Personalbudgets (Querbudget ohne eigene Zeile 25)
:::

## Befund

![Tarif und mehr Stellen erklären fast den ganzen Anstieg der Entgelte 2021–2025](grafiken/g1_treiber.svg)[^q2]

**Treiber.** Vom Anstieg der Entgelte kommen {de(ant['Tarif'], 0)} % aus den Tarifabschlüssen und {de(ant['Besetzte Beschäftigtenstellen am 30.06.'], 0)} % aus mehr besetzten Stellen.
Die Einstufung erklärt nur {de(ant['Gruppenmix'], 0)} bis {de(ant6['Gruppenmix'], 0)} %, der Rest sind vor allem mehr befristete, Projekt- und Musikschulstellen.[^1]
Den Tarif kann der Kreis nicht steuern, die Zahl der Stellen schon.

**Stellen.** Von 2020 bis 2026 wuchs der Stellenplan von {de(se_k['soll_2020'], 0)} auf {de(se_k['soll_2026'], 0)} Stellen, besetzt sind {de(d_bes, 0)} mehr.[^q3]
Rund zwei Drittel des Aufbaus liegen in Soziales, Jugend und Schulen. Allein bis Mitte 2026 wurden {de(d_bes26, 0)} Stellen mehr besetzt,
rund die Hälfte davon vorher freie Stellen; das kostet rund {de(d_bes26 * se_k['je_stelle'] / 1e6, 1)} Mio. EUR im Jahr mehr.[^2]

**Freie Stellen.** Im Mittel sind rund {de(se_k['frei_mittel'], 0)} Stellen frei, normal wären bei den tatsächlichen Abgängen rund {de(friktion, 0)}.[^q4]
{de(se_k['sockel_alle'], 0)} Stellen sind seit vier Jahren durchgehend frei. Eine Stelle, die so lange frei bleibt, ohne dass die Aufgabe liegen bleibt,
wird offenbar nicht gebraucht, sie kann aber jederzeit besetzt werden.

## Maßnahmen

**Ziel.** Bis 2032 sind {de(arf(2032, 'abbau_gleichmaessig_kum'), 0)} Stellen weniger besetzt als 2027, so viele, wie seit 2022 an Dauerstellen hinzukamen.
Frei werden bis 2032 rund {de(kv(2032, 'renten_kum'), 0)} Stellen durch Renten und, als *Annahme*, {de(kv(2028, 'sonstige_kum'), 0)} im Jahr durch sonstige Abgänge (2 % der besetzten Stellen).
Die Fallsteuerung in den Hilfen zur Erziehung wird immer nachbesetzt und zählt nicht mit.[^3]

| Schritt (Kompromiss) | wann | besetzte Stellen weniger |
|---|---|---:|
| 0 Durchgehend freie Stellen streichen | 2027 | 0 ({de(se_k['sockel_alle'], 0)} weniger im Plan) |
| 1 Hälfte der befristeten und Projektstellen auslaufen lassen | 2027–2031 | {de(kv(2032, 'befristet_projekt_kum'), 0)} |
| 2 Hälfte der Musikschulstellen auslaufen lassen | Ende 2027 | {de(kv(2032, 'musikschule_kum'), 0)} |
| 3 Sonstige Abgänge nur nach Prüfung nachbesetzen | 2028–2032 | {de(kv(2032, 'davon_sonstige_genutzt'), 0)} |
| 4 Renten: Reserve | ab 2029 | {de(kv(2032, 'davon_renten_genutzt'), 0)} |
| **zusammen** | **{v_erreicht('Kompromiss')} erreicht** | **{de(kv(2032, 'abbau_kum'), 0)}** |

**Wirkung 2032: {de(kv(2032, 'ersparnis_mio'), 1)} Mio. EUR · ab 2028, voll {v_erreicht('Kompromiss')} · zahlungswirksam**[^4]

Zwei Regeln gelten für jeden Schritt. Früher Abbau spart mehr als später: Jede befristete Stelle, die bei Fristende ausläuft, spart bis 2032
im Schnitt rund {de((v_summe('alle') - v_summe('keine')) / (vf('alle', 2032, 'befristet_projekt_kum') + vf('alle', 2032, 'musikschule_kum')), 2)} Mio. EUR mehr,
als wenn sie später durch einen anderen Abgang ausgeglichen wird. Und jeder Verbleib hat einen Gegeneffekt: Jede verlängerte oder entfristete Stelle
kostet einen anderen Abgang, dessen Stelle dann nicht nachbesetzt wird.

Die freien Stellen stehen vorn, obwohl dort heute nichts gespart wird. Ohne Streichung kann die Verwaltung sie jederzeit besetzen, wie 2026 geschehen,
und jeder Abbau an anderer Stelle würde wieder aufgefüllt.

![Ohne Abbau steigt der Personalaufwand bis 2032 auf rund {de(pj['M0'][2032], 0)} Mio. EUR](grafiken/g3_pfade_2032.svg)[^q5]

Der Plan 2027 rechnet bereits mit {de(pj['B0'][2032], 1)} Mio. EUR für 2032, nennt aber keinen Weg dorthin; über den Plan hinaus zählen deshalb nur {de(pj['B0'][2032] - pj['Dämpfungspaket'][2032], 1)} Mio. EUR (siehe Einleitung).

**Wichtigste Fragen an die Verwaltung**

1. Wie viele Beschäftigte gingen 2022 bis 2025 je Jahr, aus welchem Grund, und wie viele Stellen wurden nachbesetzt?
2. Warum sind die {de(se_k['sockel_alle'], 0)} durchgehend freien Stellen weiter nötig? Sonst Vermerk „künftig wegfallend“.
3. Wie viel Förderung hängt an den Projektstellen, und welche Aufgaben bleiben nach Förderende?

Zeitreihen, Rechenwege und Vertiefungen stehen im Anhang.

# Anhang Personalkosten

## 1 Zeitreihe mit Ansatz 2026 und Plan 2027

| Jahr | Art | Personalaufwand Mio. EUR |
|---|---|---:|
{zr_zeilen}

| Stand 30.06. | Stellen laut Plan | besetzt | frei |
|---|---:|---:|---:|
| 2020 | {de(se_k['soll_2020'], 1)} | {de(besetzt(2020), 1)} | {de(float(se_frei['2020']['frei']), 1)} |
| 2025 | {de(se_k['soll_2025'], 1)} | {de(besetzt(2025), 1)} | {de(float(se_frei['2025']['frei']), 1)} |
| 2026 | {de(se_k['soll_2026'], 1)} | {de(besetzt(2026), 1)} | {de(float(se_frei['2026']['frei']), 1)} |
| Plan 2027 | {de(se_k['soll_2027'], 1)} | | |

![Anstieg des Personalaufwands 2021–2025 nach Konten und Treibern](grafiken/g0_gesamt.svg)[^q6]

Von 2021 bis 2025 stieg der Personalaufwand um {de(float(konten['Zeile 10']['veraenderung']) / 1e6, 1)} Mio. EUR, drei Viertel davon Entgelte der Tarifbeschäftigten.
Die Erträge des Personalbudgets stiegen nur von {de(ERTRAEGE_PERSONAL[2021][0], 2)} auf {de(ERTRAEGE_PERSONAL[2025][0], 2)} Mio. EUR (Plan 2027 {de(ERTRAEGE_PERSONAL[2027][0], 2)}).[^q7]

## 2 Kennzahlen und Mengen

**Treiber der Entgelte 2021–2025:** Tarif {de(ant['Tarif'], 0)} %, besetzte Stellen {de(ant['Besetzte Beschäftigtenstellen am 30.06.'], 0)} %, Gruppenmix {de(ant['Gruppenmix'], 0)} %,
Angleichung Ost {de(ant['Arbeitszeit und Jahressonderzahlung Ost'], 0)} %, Rest {de(ant['Rest: Stufen netto'], 0)} %.

![Rund zwei Drittel der neuen Stellen entstanden in Soziales, Jugend und Schulen](grafiken/g4_stellen_th.svg)[^q3]

| Ebene | größter Aufbau 2020–2026 | größter Abbau 2020–2026 |
|---|---|---|
| Teilhaushalt | {topzelle('Teilhaushalt', 'Aufbau')} | {topzelle('Teilhaushalt', 'Abbau')} |
| Amt | {topzelle('Amt', 'Aufbau')} | {topzelle('Amt', 'Abbau')} |
| Produkt | {topzelle('Produkt', 'Aufbau')} | {topzelle('Produkt', 'Abbau')} |

¹ Mehrere Produktnummern zusammengefasst, weil Produkte neu nummeriert oder geteilt wurden (zusammen {de(se_k['umg_brutto'], 0)} Stellen, Vertiefung E).
Im Sozialamt wuchsen vor allem {tr_satz('06-1')}, im Jugendamt {tr_satz('07')}. Im Bildungsamt ist es fast nur die IT an Schulen, die 2027 ins IT-Amt wechselt.

**Freie Stellen.** An jedem Stichtag 2023 bis 2026 waren {de(min(frei_quote), 1)} bis {de(max(frei_quote), 1)} % der Stellen frei.[^5] Durchgehend frei je Produkt:

| Produkt | Soll 2026 | durchgehend frei | höchstens frei |
|---|---:|---:|---:|
{dauer_zeilen}

Würden die {de(se_k['sockel_alle'], 0)} durchgehend freien Stellen besetzt, kostete das rund {de(se_k['sockel_alle'] * se_k['je_stelle'] / 1e6, 1)} Mio. EUR im Jahr.
Teilzeit, Elternzeit oder Fachkräftemangel sehen in den Zahlen gleich aus; beim Personalmanagement liegen wahrscheinlich Ausbildungs- oder Poolstellen dahinter.

**Stellschrauben einzeln**[^4]

| Stellschraube | Drehung | Wirkung 2032 je Jahr | wer entscheidet |
|---|---|---:|---|
| Stellenzahl | 10 besetzte Stellen weniger | −{eur32('S5')} Mio. EUR | Kreistag |
| Befristete Stellen | 10 von 53 auslaufen lassen | −{eur32('S12')} Mio. EUR | Verwaltung, Kreistag |
| Wiederbesetzung | Altersabgänge 3 Monate später besetzen | −{eur32('S6')} Mio. EUR | Verwaltung |
| Höherbewertungen 2027 | nicht vollziehen | −{eur32('S8')} Mio. EUR | Verwaltung, Kreistag |
| zum Vergleich: Tarifabschluss | +1 Prozentpunkt | +{eur32('S1')} Mio. EUR | Tarifparteien |

## 3 Rechenweg mit Jahrespfad

Abbau im Kompromiss (die Hälfte der befristeten, Projekt- und Musikschulstellen läuft aus), besetzte Stellen weniger als 2027, kumuliert:[^3]

| Jahr | befristet, Projekt, Musikschule | sonstige Abgänge | Renten | zusammen | Ersparnis Mio. EUR |
|---|---:|---:|---:|---:|---:|
{pfad_zeilen}

Ersparnis = Stellen weniger × Kosten je besetzter Stelle ({de(se_k['je_stelle'] / 1e3, 1)} TEUR Ist 2025, × 1,035 je Jahr, 2032 {de(se_k['je_stelle'] * 1.035 ** 7 / 1e3, 1)} TEUR).[^4]

| Annahme für befristete, Projekt- und Musikschulstellen | Ziel erreicht | Abgänge nachbesetzbar bis 2032 | Ersparnis 2028–2032 |
|---|---|---:|---:|
| alle laufen aus | {v_erreicht('alle')} | {de(nach_b('alle', 2032), 0)} von {de(abg_kum('alle', 2032), 0)} | {de(v_summe('alle'), 1)} Mio. EUR |
| **Kompromiss: die Hälfte läuft aus** | **{v_erreicht('Kompromiss')}** | **{de(nach_b('Kompromiss', 2032), 0)} von {de(abg_kum('Kompromiss', 2032), 0)}** | **{de(v_summe('Kompromiss'), 1)} Mio. EUR** |
| keine läuft aus | {v_erreicht('keine')} | {de(nach_b('keine', 2032), 0)} von {de(abg_kum('keine', 2032), 0)} | {de(v_summe('keine'), 1)} Mio. EUR |

Ohne sonstige Abgänge würde das Ziel erst 2031 erreicht, und die meisten Renten dürften nicht nachbesetzt werden.
Die Annahme von 2 % ist vorsichtig: 2022 gingen 76 Beschäftigte, nur 26 davon in Rente.[^q4]

Läuft der Trend weiter, kostet das Personal 2032 {de(pj['M0'][2032], 1)} Mio. EUR. Mit dem Abbau, einer halbierten Strukturdrift und
drei Monaten späterer Wiederbesetzung sind es {de(pj['Dämpfungspaket'][2032], 1)} Mio. EUR.[^6]

## 4 Gegenprobe mit Ansatz 2026 und Plan 2027

| 2032 | Mio. EUR |
|---|---:|
| Trend | {de(pj['M0'][2032], 1)} |
| Plan 2027, fortgeschrieben ({de(wachs(pj['B0']), 1)} % im Jahr) | {de(pj['B0'][2032], 1)} |
| mit Abbau und Dämpfung | {de(pj['Dämpfungspaket'][2032], 1)} |
| zählt über den Plan hinaus | {de(pj['B0'][2032] - pj['Dämpfungspaket'][2032], 1)} |

Ergebnis: schon im Plan enthalten. Der Plan unterstellt fast die ganze Dämpfung, ohne einen Weg zu nennen.
Der Stellensprung 2026 ({de(d_bes26, 0)} besetzte Stellen mehr) steckt im Ansatz 2027; im Ist erscheint er erst mit dem Jahresabschluss 2026.

## 5 Fragen an die Verwaltung

1. Abgänge 2022 bis 2025 je Jahr und Grund (Rente, Altersteilzeit, Eigenkündigung, Aufhebung, Wechsel, Fristende) und Nachbesetzungen je Jahr.
2. Begründung je durchgehend freier Stelle oder Vermerk „künftig wegfallend“, zuerst Personalmanagement und Aufenthalt von Ausländern.
3. Förderung je Projektstelle und Aufgaben nach Förderende.
4. Verteilung der Beschäftigten auf die Erfahrungsstufen (nur für die Modellprüfung, nachrangig).

## 6 Quellen

Haushaltspläne 2020 bis 2027 (Gesamtergebnisplan Zeile 10, Querbudget Personal, Stellenplan Teil A und B, Teilstellenpläne),
Jahresabschlüsse 2022 bis 2024, Entgelt- und Besoldungstabellen, Satzung des Kommunalen Versorgungsverbands; Einzelbelege in den Fußnoten.

## Vertiefungen

Die Vertiefungen belegen, warum Einstufung, Beamte und Modellwahl die Aussagen nicht ändern.

### A Einstufung und Neubewertungen

![Die Gewichte verschieben sich zu EG 9, die Kosten kaum](grafiken/g2_gruppenmix.svg)[^q8]

Der Anteil von EG 1–8 an den Beschäftigtenstellen sank von {a('EG 1–8', j0)} % ({j0}) auf {a('EG 1–8', j1)} % ({j1}), EG 9a–9c stieg von {a('EG 9a–9c', j0)} % auf {a('EG 9a–9c', j1)} %.
Von 2021 bis 2026 wurden {de(hoch(2021, 2026), 0)} Stellen zu einem festen Termin höher bewertet, im Plan 2027 kommen {de(hoch(2027, 2027), 0)} dazu.
Das kostet zusammen {de(hoch(2021, 2027, 'eur_jahr_stufe_niedrig') / 1e6, 2)} bis {de(hoch(2021, 2027, 'eur_jahr_stufe_hoch') / 1e6, 2)} Mio. EUR im Jahr.[^q9] Die Stufenaufstiege allein kosteten 2022 rund 1,0 Mio. EUR.[^q10]
Die Verschiebung ist real, kostet aber wenig, weil die Tabellenwerte der Gruppen 6 bis 9b nahe beieinander liegen.

### B Beamte und Versorgung

Die Besoldung sank 2021–2025 um {de(-be['Veränderung Besoldung 501100'], 1)} %, obwohl die Tabelle um {de(be['Besoldungstabelle'], 1)} % stieg.
2024 arbeiteten im Mittel {de(float(bk[2024]['beamte_ja_koepfe']), 0)} Beamte beim Kreis, im Stellenplan waren {de(float(bk[2024]['planstellen_a_besetzt_30_06']), 0)} Planstellen besetzt:
Rund {de(float(bk[2024]['differenz']), 0)} Beamtenstellen sind mit Tarifbeschäftigten besetzt.[^q11] Die Versorgungsumlage stieg von {de(float(vs[2021]['umlage_502100_eur']) / 1e6, 2)} auf {de(float(vs[2025]['umlage_502100_eur']) / 1e6, 2)} Mio. EUR.
Sie wird auch für frühere Beamtenstellen erhoben, solange dafür Pensionen laufen. Stellen zu streichen oder umzuwandeln senkt sie deshalb nicht.[^q12]

### C Weiche Stellen

Der Plan 2027 hat {de(frei_vze, 1)} befristete Stellen, 15,5 Musikschulstellen und {de(sum(float(z['vze_soll']) for z in fz if z['art'] == 'Projektstellen'), 1)} Projektstellen.
Bei {de(frist('Befristete Stellen', 2027), 1)} befristeten Stellen und allen Musikschulstellen endet die Frist 2027, bei {de(frist('Projektstellen', 2027) + frist('Projektstellen', 2028), 1)} Projektstellen 2027 oder 2028.[^q13]
Bei Projektstellen endet oft die Förderung, die Aufgabe bleibt. Die Musikschulstellen ersetzen seit 2025 die Honorare,
sie kosten 2027 rund 1,15 Mio. EUR bei einer Landesförderung von rund 0,59 Mio. EUR (2025).[^q14]

### D Wie gut ist das Modell?

Das Modell wurde nur an 2021 angepasst und dann Jahr für Jahr vorwärts gerechnet.[^7]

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
Verschoben ist je Planjahr das Kleinere aus Abgängen und Zugängen innerhalb der Gruppe.[^q3]

[^1]: Logarithmische Zerlegung des Sachkontos Entgelte der Tarifbeschäftigten, Tarif aus den Tabellen (Jahresmittel, Stufe 3; mit Stufe 6 {de(ant6['Gruppenmix'], 0)} % Gruppenmix).
[^2]: Mehr besetzte Stellen 30.06.2025 → 30.06.2026 × Aufwand je besetzter Stelle 2025 ({de(se_k['je_stelle'] / 1e3, 1)} TEUR = Personalaufwand 2025 / 879,862 besetzte Stellen).
[^3]: Renten laut Haushaltsplan (2028 3, 2029 12, 2030 26, 2031 29, 2032 27); sonstige Abgänge *Annahme* 2 % der besetzten Stellen Mitte 2026; Fallsteuerung Hilfen zur Erziehung ({de(53.205, 1)} besetzte Stellen) ausgenommen, Renten anteilig ebenso; Nutzung in der Reihenfolge 1 bis 4; Ziel = Rückkehr auf das Soll 2022.
[^4]: Preisstand 2032: Wert Ist 2025 × 1,035^7 = × 1,27 (Tarif 3,5 % im Jahr); Jahrespfad Ist 2025 × 1,035^(Jahr − 2025).
[^5]: Frei = Soll minus besetzt am 30.06. (Teilzeit anteilig); durchgehend frei = kleinster Wert der vier Stichtage je Produkt.
[^6]: Trend wie Teil 6 der Einleitung ({pj_(sk[(2020, 'Z10')], sk[(2025, 'Z10')])} % im Jahr); Dämpfung ohne Doppelzählung: verzögert besetzt werden nur Altersabgänge, deren Stelle nicht wegfällt.
[^7]: Besetzung am 30.06., weiche Stellen am 01.10., Tariftabellen, Inflationsausgleichsgeld 2023/2024, Zulage Sozial- und Erziehungsdienst ab 07/2022, Jahressonderzahlung Ost.
[^q1]: HH2022_HP S. 112, 35; HH2027_T1 S. 120, 37
[^q2]: Sachkonto 501200: HH2023_HP, HH2027_T1; TVöD-VKA- und SuE-Tabellen
[^q3]: Teilstellenpläne HH 2020–2027 (HH2027_T1 S. 138–277); Ämter HH2027_T1 S. 15
[^q4]: JA2022 S. 49; JA2023 S. 54
[^q5]: Zeile 10 HH2022_HP–HH2027_T1; Szenarien Teil 6
[^q6]: Sachkonten HH2023_HP, HH2027_T1
[^q7]: HH2023_HP S. 31; HH2027_T1 S. 37
[^q8]: Stellenplan Teil B, HH2022_HP–HH2027_T1
[^q9]: Stellenplan-Vermerke HH 2020–2027
[^q10]: HH2022_HP S. 39
[^q11]: JA2024 S. 36; HH2025_T1 Stellenplan Teil A
[^q12]: HH2021_T1 S. 40; Satzung KVSA §§ 31, 33
[^q13]: HH2027_T1 Stellenplan
[^q14]: JA2024 S. 65; BV 845/2025 S. 1–2
"""
    (HIER / "BERICHT.md").write_text(t, encoding="utf-8")
    print("BERICHT.md und 5 Grafiken geschrieben")


if __name__ == "__main__":
    main()
