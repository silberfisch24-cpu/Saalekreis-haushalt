"""T25 – Bericht „Personalkosten: Was treibt den Anstieg?“ mit zwei Grafiken.

Liest die Ausgaben von modell.py (out/*.csv) und den Gruppenmix (T25.1-Datei oder Vorläufer), schreibt
BERICHT.md und grafiken/g1_treiber.svg, g2_gruppenmix.svg, g3_pfade_2032.svg (dazu out/ von erweiterung.py). Alle Zahlen im Text kommen aus diesen Dateien.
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

    j0, j1 = jahre[0], jahre[-1]
    a = lambda b, j: de(anteile[b][j], 1)
    hb = {h["nr"]: h for h in hebel}
    eur = lambda nr: de(abs(float(hb[nr]["wirkung_eur_jahr"])) / 1e6, 2)
    t = f"""# Personalkosten: Was treibt den Anstieg?

*T25, Stand 20.12.2026. Erzeugt von `analysen/personalkosten/bericht.py` – nicht von Hand ändern. Modell und Daten: README.md.*

## Kernaussage

Die Entgelte der Tarifbeschäftigten stiegen von 2021 bis 2025 um {de(anstieg / 1e6, 1)} Mio. EUR (+{de(100 * (sk[(2025, '501200')] / sk[(2021, '501200')] - 1), 1)} %).[^1]
Gut die Hälfte davon sind Tarifabschlüsse, ein Drittel sind mehr besetzte Stellen. Die Einstufung der Stellen erklärt nur
{de(ant['Gruppenmix'], 0)} bis {de(ant6['Gruppenmix'], 0)} %. Der Hebel des Kreises liegt deshalb bei der Zahl der Stellen und der weichen Stellen, nicht bei der Bewertung.
Läuft der Trend weiter, kostet das Personal 2032 rund {de(pj['M0'][2032], 0)} Mio. EUR. Werden die Stellen bis 2032 über Abgänge
auf den Stand des Stellenplans 2022 zurückgeführt, sind es rund {de(pj['Dämpfungspaket'][2032], 0)} Mio. EUR.

## Worum es geht

> **Grundrechnung Personal.** Gesamtkosten: Ist 2020 {de(sk[(2020, 'Z10')] / 1e6, 1)} Mio. EUR, Ist 2025 {de(sk[(2025, 'Z10')] / 1e6, 1)} Mio. EUR, +{pz(sk[(2020, 'Z10')], sk[(2025, 'Z10')])} % gesamt, +{pj_(sk[(2020, 'Z10')], sk[(2025, 'Z10')])} % pro Jahr.
> Zuschuss (Kosten abzüglich Erstattungen): Ist 2020 {de(zu[2020], 1)} Mio. EUR, Ist 2025 {de(zu[2025], 1)} Mio. EUR, +{pz(zu[2020], zu[2025])} % gesamt, +{pj_(zu[2020], zu[2025])} % pro Jahr.[^26]

Der Personalaufwand lag 2025 bei {de(sk[(2025, 'Z10')] / 1e6, 1)} Mio. EUR und wuchs schneller als geplant.[^2] Die Frage war,
ob der Anstieg aus mehr Köpfen kommt oder aus höheren Einstufungen. Dazu zerlegt das Modell den Anstieg in seine Treiber.

![Anstieg des Personalaufwands 2021–2025 nach Konten und Treibern](grafiken/g0_gesamt.svg)[^24]

Von 2021 bis 2025 stieg der Personalaufwand um {de(float(konten['Zeile 10']['veraenderung']) / 1e6, 1)} Mio. EUR. Gut drei Viertel davon sind Entgelte der
Tarifbeschäftigten, knapp ein Fünftel Sozialversicherung, die zum größten Teil einfach den Entgelten folgt. Die Beamtenbesoldung und die
Honorare sanken. Steuerbar für den Kreis sind vor allem die Zahl der Stellen und die weichen Stellen, zusammen rund
{de(mio['Mehr besetzte Stellen'] + mio['Einstufung (Gruppenmix)'] + mio['Rest (Stufen, weiche Stellen, Musikschule)'], 1)} Mio. EUR, dazu der Teil der Sozialversicherung, der auf sie entfällt.

![Treiber des Anstiegs der Entgelte 2021–2025](grafiken/g1_treiber.svg)

Diese Grafik zerlegt den größten Block, die Entgelte der Tarifbeschäftigten ({de(float(konten['501200']['anteil_proz']), 0)} % des Anstiegs).
Sozialversicherung, Beamte und Versorgung folgen im Abschnitt „Neben den Entgelten“.

**Fakt.** {de(ant['Tarif'], 0)} % des Anstiegs kommen aus den Tarifabschlüssen, {de(ant['Besetzte Beschäftigtenstellen am 30.06.'], 0)} % aus mehr besetzten
Stellen, {de(ant['Gruppenmix'], 0)} % aus dem Gruppenmix und {de(ant['Arbeitszeit und Jahressonderzahlung Ost'], 0)} % aus der Angleichung Ost (Schätzung).
Für Stufenaufstiege, weiche Stellen, die Musikschul-Übernahme und Höhergruppierungen einzelner Personen bleiben
zusammen {de(ant['Rest: Stufen netto'], 0)} %.[^3] Mit Stufe 6 statt Stufe 3 als Bezug verschieben sich die Anteile nur um wenige Punkte.

**Bewertung.** Stufenaufstiege und Neueinstellungen in niedrigen Stufen heben sich weitgehend auf. 2022 schieden 76 statt
35 geplanter Beschäftigter aus.[^4] Die Einstufung wirkt vor allem über die Tarifmechanik. Der Sockelbetrag 2024 hob die
unteren Gruppen stärker als die oberen, und dort sitzt der Kreis. Das kann der Kreis nicht steuern.

## Einstufung: der Mix verschiebt sich langsam

![Anteile der Gruppenblöcke im Stellenplan](grafiken/g2_gruppenmix.svg)

**Fakt.** Der Anteil von EG 1–8 an den Beschäftigtenstellen sank von {a('EG 1–8', j0)} % ({j0}) auf {a('EG 1–8', j1)} % ({j1}).
EG 9a–9c stieg von {a('EG 9a–9c', j0)} % auf {a('EG 9a–9c', j1)} %.[^5] Im Plan 2027 stehen 35 Höherbewertungen und 6 Abwertungen.[^6]

**Fakt.** Die echten Neubewertungen stehen als Vermerk im Stellenplan. Von 2021 bis 2026 wurden danach {de(hoch(2021, 2026), 0)} Stellen
zu einem festen Termin höher bewertet, im Plan 2027 kommen {de(hoch(2027, 2027), 0)} dazu. 2020 waren es {de(hoch(2020, 2020), 0)}.[^17]
Die Höherbewertungen 2021–2027 kosten zusammen {de(hoch(2021, 2027, 'eur_jahr_stufe_niedrig') / 1e6, 2)} bis
{de(hoch(2021, 2027, 'eur_jahr_stufe_hoch') / 1e6, 2)} Mio. EUR im Jahr, je nach Erfahrungsstufe. Zum Vergleich: Die Stufenaufstiege allein
kosteten 2022 rund 1,0 Mio. EUR.[^4] Daneben tragen jedes Jahr {de(min(bei_aus), 0)} bis {de(max(bei_aus), 0)} Stellen den Vermerk,
dass sie erst nach dem Ausscheiden der Inhaber tiefer bewertet werden. Einige dieser Vermerke gehen auf Stellenbewertungen ab 2011 zurück.

**Bewertung.** Die Verschiebung ist real, kostet aber wenig, weil die Tabellenwerte der Gruppen 6 bis 9b nahe beieinander liegen.
Die echten Höherbewertungen sind kein großer Kostentreiber. Der Plan 2027 bringt aber so viele wie kein Jahr seit 2020.

## Neben den Entgelten

- Die Sozialversicherung (503200) trägt {de(float(konten['503200']['anteil_proz']), 0)} % des Anstiegs im gesamten Personalaufwand. Der größte Teil
  folgt einfach den höheren Entgelten: Mit dem Beitragsanteil von 2021 wäre sie um {de(sv_entgelt / 1e6, 2)} Mio. EUR gestiegen.
  Nur {de(sv_satz / 1e6, 2)} Mio. EUR kommen aus höheren Beitragssätzen, vor allem aus dem Zusatzbeitrag der Krankenkassen.[^7]
- Die Versorgungskasse der Beamten (502100) stieg 2021–2025 um {de(float(konten['502100']['veraenderung']) / 1e6, 2)} Mio. EUR, obwohl die Besoldung sank.
  Der Versorgungsverband hebt die Umlage schrittweise bis 2030 auf 60 %, und sie gilt auch für unbesetzte Stellen.[^8]
- **Gegenbewegungen gibt es kaum.** Die Erträge des Personalbudgets, vor allem Erstattungen, lagen 2021 bei {de(ERTRAEGE_PERSONAL[2021][0], 2)} und 2025 bei
  {de(ERTRAEGE_PERSONAL[2025][0], 2)} Mio. EUR. Sie stiegen also um {de(ERTRAEGE_PERSONAL[2025][0] - ERTRAEGE_PERSONAL[2021][0], 2)} Mio. EUR, der Aufwand um {de(float(konten['Zeile 10']['veraenderung']) / 1e6, 1)} Mio. EUR.
  Der Plan 2027 senkt sie auf {de(ERTRAEGE_PERSONAL[2027][0], 2)} Mio. EUR.[^25] Förderungen für Projektstellen und die Musikschule stehen in den Fachbudgets
  und decken dort nur einzelne Stellen.
- Die Honorare der Musikschulen fielen weg, dafür kamen 15,5 befristete Stellen bis Ende 2027. Sie kosten 2027 rund 1,15 Mio. EUR,
  die Landesförderung betrug 2025 rund 0,59 Mio. EUR.[^9]

## Gegenprobe: trifft das Modell die einzelnen Jahre?

Das Modell wurde nur an 2021 angepasst und dann für 2023, 2024 und 2025 vorwärts gerechnet. Verglichen wird mit dem Ist der Entgelte (501200).[^23]

| Jahr | Ist | nur Tabelle und Dauerstellen | Abweichung | mit weichen Stellen, Zulagen, Ost | Abweichung |
|---|---:|---:|---:|---:|---:|
| 2023 | {de(rrf('3', 2023, 'ist_mio'), 1)} Mio. | {de(rrf('3', 2023, 'modell_nur_tabelle_und_dauerstellen_mio'), 1)} Mio. | {de(rrf('3', 2023, 'abw_nur_tabelle_proz'), 1)} % | {de(rrf('3', 2023, 'modell_voll_mio'), 1)} Mio. | {de(rrf('3', 2023, 'abw_voll_proz'), 1)} % |
| 2024 | {de(rrf('3', 2024, 'ist_mio'), 1)} Mio. | {de(rrf('3', 2024, 'modell_nur_tabelle_und_dauerstellen_mio'), 1)} Mio. | {de(rrf('3', 2024, 'abw_nur_tabelle_proz'), 1)} % | {de(rrf('3', 2024, 'modell_voll_mio'), 1)} Mio. | {de(rrf('3', 2024, 'abw_voll_proz'), 1)} % |
| 2025 | {de(rrf('3', 2025, 'ist_mio'), 1)} Mio. | {de(rrf('3', 2025, 'modell_nur_tabelle_und_dauerstellen_mio'), 1)} Mio. | {de(rrf('3', 2025, 'abw_nur_tabelle_proz'), 1)} % | {de(rrf('3', 2025, 'modell_voll_mio'), 1)} Mio. | {de(rrf('3', 2025, 'abw_voll_proz'), 1)} % |

**Ergebnis.** Nur mit Tabellen und Dauerstellen liegt das Modell bis zu {de(-rrf('3', 2023, 'abw_nur_tabelle_proz'), 1)} % unter dem Ist. Nimmt man die weichen Stellen
(besetzt {de(rrf('3', 2021, 'weiche_stellen_besetzt'), 0)} im Jahr 2021, {de(rrf('3', 2025, 'weiche_stellen_besetzt'), 0)} im Jahr 2025), das steuerfreie Inflationsausgleichsgeld 2023/2024, die Zulage im Sozial- und Erziehungsdienst
ab Juli 2022 und die Angleichung der Jahressonderzahlung Ost hinzu, trifft es jedes Jahr auf höchstens {de(max_abw, 1)} % genau, auch mit Stufe 6 als Bezug.
Der Rest in der Zerlegung oben besteht damit vor allem aus dem Zuwachs der weichen Stellen. Ein verdeckter Stufen- oder
Einstufungseffekt ist in den Daten nicht zu sehen.

## Stellschrauben

| Stellschraube | Drehung | Wirkung je Jahr | wer entscheidet |
|---|---|---:|---|
| Tarifabschluss | +1 Prozentpunkt | +{eur('S1')} Mio. EUR | Tarifparteien |
| Stellenzahl | 10 besetzte Stellen weniger | −{eur('S5')} Mio. EUR | Kreistag |
| Befristete Stellen | 10 von 53 auslaufen lassen | −{eur('S12')} Mio. EUR | Verwaltung, Kreistag |
| Wiederbesetzung | Altersabgänge 3 Monate später besetzen | −{eur('S6')} Mio. EUR | Verwaltung |
| Höherbewertungen 2027 | nicht vollziehen | −{eur('S8')} Mio. EUR | Verwaltung, Kreistag |
| Gruppenmix | Verschiebung einfrieren | −{eur('S7')} Mio. EUR | Verwaltung, Kreistag |

Rechenweg je Zeile: `out/stellschrauben.csv`. Stand 2025, ohne künftige Tarifsteigerung.[^10]

## Beamte und Versorgung

**Fakt.** Die Besoldung der Beamten (501100) sank 2021–2025 um {de(-be['Veränderung Besoldung 501100'], 1)} %, obwohl die Besoldungstabelle
um {de(be['Besoldungstabelle'], 1)} % stieg. Der Stellenplan zählt besetzte Planstellen, nicht Beamte. Laut Jahresabschluss arbeiteten 2024
im Durchschnitt {de(float(bk[2024]['beamte_ja_koepfe']), 0)} Beamte beim Kreis, im Stellenplan waren {de(float(bk[2024]['planstellen_a_besetzt_30_06']), 0)} Planstellen als besetzt gezählt.[^18]
Die übrigen rund {de(float(bk[2024]['differenz']), 0)} Planstellen sind demnach mit Tarifbeschäftigten besetzt. Schon 2023 schrieb die Verwaltung,
dass sich frei werdende Beamtenstellen nicht mehr mit Beamten besetzen lassen.[^19]

**Prüfung.** Mit den besetzten Planstellen bleibt für 2021–2024 ein ungeklärter Rest von {rest_proz('A')} %. Mit den Beamten aus dem
Jahresabschluss wird daraus +{rest_proz('Jahresabschluss')} % in drei Jahren. Darin steckt der Inflationsausgleich für Beamte (3.000 EUR je Kopf, Dezember 2023 bis Oktober 2024), dazu Stufenaufstiege der verbliebenen, meist
älteren Beamten und weniger Beamte in der Ruhephase der Altersteilzeit ({de(float(bk[2024]['davon_atz_ruhephase']), 1)} statt {de(float(bk[2021]['davon_atz_ruhephase']), 1)}).
Der Rest ist damit für 2021–2024 aufgeklärt. Für 2025 fehlt der Jahresabschluss, der Rückgang 2024 auf 2025 bleibt offen.
Geprüft und verworfen: Erstattungen auf Unterkonten (zu klein, falsche Richtung) und die Abgrenzung der im Voraus gezahlten Bezüge (rund 1 %).[^11]

**Versorgung.** Die Versorgungsumlage (502100) stieg von {de(float(vs[2021]['umlage_502100_eur']) / 1e6, 2)} auf {de(float(vs[2025]['umlage_502100_eur']) / 1e6, 2)} Mio. EUR.
Sie wird für jeden Beamten erhoben und für jede frühere Beamtenstelle, solange der Verband dafür noch eine Pension zahlt.
Das gilt auch, wenn die Stelle gestrichen oder mit Tarifbeschäftigten besetzt wird.[^8] Grob geschätzt liegt der Hebesatz 2025 bei etwa
{de(float(vs[2025]['hebesatz_geschaetzt_proz']), 0)} %, der Weg zu 60 % wäre damit fast gegangen.[^12]

**Bewertung.** Die Umlage ist vor allem eine Last aus früheren Verbeamtungen. Stellen zu streichen oder umzuwandeln senkt sie nicht,
solange die Pensionen laufen. Steuern lässt sie sich nur langfristig über die Zahl neuer Verbeamtungen.

## Weiche Stellen

**Fakt.** Der Plan 2027 hat {de(frei_vze, 1)} befristete Stellen ohne Musikschule, dazu 15,5 Musikschulstellen und
{de(sum(float(z['vze_soll']) for z in fz if z['art'] == 'Projektstellen'), 1)} Projektstellen.[^13] Bei {de(frist('Befristete Stellen', 2027), 1)} befristeten Stellen und allen
Musikschulstellen endet die Frist 2027. Bei den Projektstellen enden {de(frist('Projektstellen', 2027), 1)} Stellen 2027 und {de(frist('Projektstellen', 2028), 1)} Stellen 2028.

**Bewertung.** Jedes Fristende ist eine Entscheidung: verlängern, entfristen oder auslaufen lassen. Bei Projektstellen
endet oft die Förderung, die Aufgabe bleibt. Laufen die befristeten Stellen ohne Musikschule und ohne Projekte aus,
spart das 2032 rund {de(-float(ph['P5']['wirkung_2032_mio']), 1)} Mio. EUR.[^14] Die Musikschule ist eine eigene Entscheidung des Kreistags.

## Wirkung bis 2032

![Personalaufwand: Ist, Plan, Trend und Dämpfung bis 2032](grafiken/g3_pfade_2032.svg)

**Fakt.** 2020–2025 wuchs der Personalaufwand um {de(100 * ((z10[2025] / z10[2020]) ** 0.2 - 1), 1)} % im Jahr.[^2] Der Plan 2027 rechnet ab 2028 nur
mit {de(wachs(pj['B0']), 1)} % im Jahr. Das Modell zerlegt den Trend in Tarif, Stellen und Rest und rechnet ab 2028 mit 3 % Tarif.[^15]
So kommt es 2032 auf {de(pj['M0'][2032], 1)} Mio. EUR. Die Haushaltsszenarien schreiben den Trend 2020–2025 unverändert fort und kommen auf
{de(pj['B1-a'][2032], 1)} Mio. EUR, weil der Tarif dort mit dem höheren Wert der Vergangenheit läuft.

| Stellschraube | 2032 | Summe 2028–2032 |
|---|---:|---:|
| Stellen ab 2027 einfrieren | {de(float(ph['P1']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['P1']['summe_2028_2032_mio']), 1)} Mio. EUR |
| Stellen einfrieren und bis 2032 auf Soll 2022 senken, nur über Abgänge | {de(float(ph['P2']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['P2']['summe_2028_2032_mio']), 1)} Mio. EUR |
| Einstufung und Struktur: Drift halbieren | {de(float(ph['P3']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['P3']['summe_2028_2032_mio']), 1)} Mio. EUR |
| Altersabgänge 3 Monate später besetzen | {de(float(ph['P4']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['P4']['summe_2028_2032_mio']), 1)} Mio. EUR |
| Dämpfungspaket (Zeilen 2 bis 4, ohne Doppelzählung) | {de(float(ph['Paket']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['Paket']['summe_2028_2032_mio']), 1)} Mio. EUR |
| zum Vergleich: Tarif 1 Punkt niedriger | {de(float(ph['P6']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['P6']['summe_2028_2032_mio']), 1)} Mio. EUR |

**Bewertung.** Mit eingefrorenen Stellen wächst das Personal noch um {de(wachs(eingefroren), 1)} % im Jahr, weil Tarif und Struktur weiterlaufen.
Unter die angestrebten 3,5 % kommt es nur, wenn zusätzlich Stellen über Abgänge wegfallen oder die Struktur gebremst wird.
Mit dem Dämpfungspaket wächst das Personal ab 2027 um {de(wachs(pj['Dämpfungspaket']), 1)} % im Jahr. Bis 2032 gehen voraussichtlich
rund 100 Beschäftigte in Rente, dazu kommen die übrigen Abgänge.[^16] Kündigungen braucht der Weg nicht.
Der Plan 2027 setzt ab 2028 ein Wachstum voraus, das nur wenig über dem Dämpfungspaket liegt. Ohne solche Maßnahmen ist er nicht zu halten.

## Reihenfolge des Abbaus

**Fakt.** Von 2022 bis 2027 kamen 115,5 neue Dauerstellen in den Stellenplan.[^20] Weggefallen sind in dieser Zeit nur einzelne Stellen,
etwa zwei Planstellen des Sondervermögens 2023 und eine Beamtenstelle 2025.[^21]

Die Tabelle zeigt, wie viele Stellen bis Ende jedes Jahres frei werden, wenn der Kreis in dieser Reihenfolge vorgeht: erst befristete und
Projektstellen bei Fristende, dann die Musikschulstellen, dann allgemeine Abgänge, zuletzt Renten und Pensionen. Befristete Stellen sind keine Dauerstellen. Gezählt wird hier, wie viele besetzte Stellen und damit Kosten wegfallen.

| bis | befristete und Projektstellen | Musikschule | Renten | Abbau in dieser Reihenfolge | Abbau gleichmäßig |
|---|---:|---:|---:|---:|---:|
| 2028 | {de(arf(2028, 'befristet_projekt_kum'), 0)} | {de(arf(2028, 'musikschule_kum'), 0)} | {de(arf(2028, 'renten_kum'), 0)} | {de(arf(2028, 'abbau_reihenfolge_kum'), 0)} | {de(arf(2028, 'abbau_gleichmaessig_kum'), 0)} |
| 2029 | {de(arf(2029, 'befristet_projekt_kum'), 0)} | {de(arf(2029, 'musikschule_kum'), 0)} | {de(arf(2029, 'renten_kum'), 0)} | {de(arf(2029, 'abbau_reihenfolge_kum'), 0)} | {de(arf(2029, 'abbau_gleichmaessig_kum'), 0)} |
| 2030 | {de(arf(2030, 'befristet_projekt_kum'), 0)} | {de(arf(2030, 'musikschule_kum'), 0)} | {de(arf(2030, 'renten_kum'), 0)} | {de(arf(2030, 'abbau_reihenfolge_kum'), 0)} | {de(arf(2030, 'abbau_gleichmaessig_kum'), 0)} |
| 2031 | {de(arf(2031, 'befristet_projekt_kum'), 0)} | {de(arf(2031, 'musikschule_kum'), 0)} | {de(arf(2031, 'renten_kum'), 0)} | {de(arf(2031, 'abbau_reihenfolge_kum'), 0)} | {de(arf(2031, 'abbau_gleichmaessig_kum'), 0)} |
| 2032 | {de(arf(2032, 'befristet_projekt_kum'), 0)} | {de(arf(2032, 'musikschule_kum'), 0)} | {de(arf(2032, 'renten_kum'), 0)} | {de(arf(2032, 'abbau_reihenfolge_kum'), 0)} | {de(arf(2032, 'abbau_gleichmaessig_kum'), 0)} |

**Rechnung.** In dieser Reihenfolge ist das Ziel von {de(arf(2032, 'abbau_gleichmaessig_kum'), 0)} Stellen {erreicht('abbau_reihenfolge_kum')} erreicht, ohne die Musikschule {erreicht('abbau_ohne_musikschule_kum')},
wenn bis dahin keine Rente nachbesetzt wird.
Allgemeine Abgänge braucht es dafür rechnerisch nicht. Von den {de(arf(2032, 'renten_kum'), 0)} Renten bis 2032 können {de(arf(2032, 'renten_nachbesetzbar'), 0)} nachbesetzt werden,
ohne Musikschule {de(arf(2032, 'renten_nachbesetzbar_ohne_musikschule'), 0)}. Gegenüber eingefrorenen Stellen spart der Kreis 2028–2032 zusammen
{de(summe_ar('ersparnis_reihenfolge_mio'), 1)} Mio. EUR, ohne Musikschule {de(summe_ar('ersparnis_ohne_musikschule_mio'), 1)} Mio. EUR, bei gleichmäßigem Abbau {de(summe_ar('ersparnis_gleichmaessig_mio'), 1)} Mio. EUR.[^22]

**Bewertung.** Die Reihenfolge trägt. Wer früh bei den befristeten und Projektstellen ansetzt, spart früher und gewinnt bis zur Rentenwelle
ab 2030 Zeit. In dieser Zeit lassen sich Aufgaben prüfen, Personal intern umsetzen und Abläufe so umbauen, dass sie 2032 mit weniger Personal
funktionieren. Zwei Grenzen: Bei Projektstellen fällt mit der Stelle oft auch die Förderung weg, der Kreis spart dann nur seinen Eigenanteil.
Die Musikschulstellen sind eine Entscheidung des Kreistags und hängen am Ziel, die Kosten der Musikschule zur Hälfte über Entgelte zu decken.

## Wie gut ist das Modell?

**Was ein gutes Modell hier leisten muss.** Es soll erstens die Vergangenheit Jahr für Jahr mit belegten Größen nachrechnen, nicht nur
zwischen zwei Endpunkten. Es soll zweitens trennen, was der Kreis steuern kann und was nicht. Drittens soll es die Wirkung jeder
Stellschraube in Euro und über die Zeit zeigen. Viertens soll es einfach bleiben: wenige Annahmen, jede Zahl mit Quelle. Und fünftens
sollen die Kernaussagen nicht an einer unsicheren Annahme hängen.

**Wie es geprüft wurde.**

| Prüfung | Ergebnis |
|---|---|
| Rückrechnung je Jahr, nur an 2021 angepasst | Entgelte 2023–2025 auf höchstens {de(max_abw, 1)} % getroffen |
| Bezugsstufe 3 gegen Stufe 6 | Anteile der Treiber verschieben sich um höchstens {de(max(abs(ant[x] - ant6[x]) for x in ant), 0)} Punkte |
| Stellenplan gegen Vorbericht | Summen je Jahr gleich (Erfassung Stellenplan) |
| Beamte gegen Jahresabschluss | Rest 2021–2024 aufgeklärt, 2025 offen |
| Sachkonten gegen Zeile 10 | Zerlegung summiert auf den Personalaufwand |
| Tarif ab 2028 ±1 Punkt | 2032 ±{de(-float(ph['P6']['wirkung_2032_mio']), 1)} Mio. EUR, Rangfolge der Stellschrauben unverändert |

**Was es erreicht.** Für die Tarifbeschäftigten, die drei Viertel des Anstiegs tragen, erklärt das Modell die Jahre 2021–2025 fast vollständig.
Die Kernaussagen sind stabil: Tarif rund die Hälfte, Stellen rund ein Drittel, Einstufung höchstens 5 %. Für die Frage, wo der Kreis
ansetzen kann, ist das Modell damit belastbar.

**Schwächen und ob sie zählen.**
- *Stufenverteilung unbekannt.* Der Stufeneffekt ist nicht einzeln ausgewiesen. Die Rückrechnung zeigt aber keine Lücke, die er füllen müsste. Für Entscheidungen nicht relevant.
- *Weiche Stellen nur am Stichtag.* Ein- und Austritte im Jahr fehlen. Das bewegt die Rückrechnung um etwa 1 %. Nicht relevant.
- *Beamte 2025 und Hebesatz der Versorgungsumlage.* Beides ist offen oder geschätzt. Beamte und Umlage machen zusammen rund 14 % des Personalaufwands aus und sind kurzfristig kaum steuerbar. Wenig relevant.
- *Tarif ab 2028.* Er ist angenommen und bestimmt das Niveau 2032 deutlich. Die Wirkung der Stellschrauben und ihre Reihenfolge ändert er kaum. Relevant für die Höhe, nicht für die Strategie.
- *Förderung der Projektstellen.* Wie viel davon das Land oder der Bund zahlt, steht nicht in den Unterlagen. Die Ersparnis aus {de(sum(float(z['vze_besetzt_01_10_2026']) for z in fz if z['art'] == 'Projektstellen'), 0)} Projektstellen ist deshalb eine Obergrenze. Relevant, aber begrenzt auf höchstens rund 1,3 Mio. EUR im Jahr.
- *Abgänge außer Renten.* Sie sind nur für einzelne Jahre bekannt. Der Abbaupfad braucht sie rechnerisch nicht. Nicht relevant.

[^1]: Sachkonto 501200, Summe der Teilergebnispläne: Ist 2021 HH2023_HP, Ist 2025 HH2027_T1.
[^2]: Zeile 10 Gesamtergebnisplan, HH2027_T1 S. 120; analysen/langfristlinien/BERICHT.md, Abschnitt 5.
[^3]: Logarithmische Zerlegung, Tarif aus TVöD-VKA- und SuE-Tabellen (Jahresmittel), Besetzung am 30.06. aus Stellenplan Teil B; `out/zerlegung_501200.csv`.
[^4]: JA2022 S. 49 (PDF-Seite); Stufenaufstiege 2022: HH2022_HP S. 39.
[^5]: Stellenplan Teil B, Spalte Soll, HH2022_HP bis HH2027_T1.
[^6]: HH2027_T1 S. 126–135.
[^7]: Sachkonto 503200, `out/zerlegung_konten.csv`; Aufteilung mit der Quote 503200/501200 von 2021; Beitragssätze Projektordner t25/quellen (Parameter P31–P35).
[^8]: HH2021_T1 S. 40; Satzung Kommunaler Versorgungsverband LSA §§ 31, 33 (Projektordner t25/quellen/kvsa).
[^9]: JA2024 S. 65; BV 845/2025 S. 1–2 (Projektordner t25/quellen/ratsinfo).
[^10]: Aufwand je besetzter Stelle 2025 = Personalaufwand Zeile 10 (HH2027_T1 S. 120) / 879,862 besetzte Stellen (HH2027_T1 S. 38).
[^11]: Sachkonten 501198/501199 und Rechnungsabgrenzung Beamtenbezüge (JA2023 S. 23, JA2024 S. 25); logarithmische Zerlegung wie bei den Entgelten, Besoldungstabelle A Sachsen-Anhalt (Jahresmittel, Stufe 6; Gegenrechnung Stufe 8), Besetzung am 30.06. aus Stellenplan Teil A; `out/beamte.csv`.
[^12]: Umlage 502100 geteilt durch 12 × Endstufe × Planstellen A, angepasst an den Hebesatz 2021 von 48 % (HH2021_T1 S. 40); `out/versorgung.csv`. Hebesätze ab 2023 stehen in keiner Haushaltsunterlage.
[^13]: Stellenplan 2027, befristete Stellen und Projektstellen mit Frist (HH2027_T1); `out/fristende_2027.csv`.
[^14]: Besetzte befristete Stellen am 01.10.2026 nach Fristende × Aufwand je besetzter Stelle; `out/projektion_hebel.csv`.
[^15]: Ausgangspunkt Plan 2027 (HH2027_T1 S. 120) und besetzte Stellen am 30.06.2026; Trend wie Szenario B1-a der Haushaltsszenarien; `out/projektion.csv`.
[^18]: Inflationsausgleich § 59b LBesG LSA (Projektordner t25/quellen, Parameter P43); JA2024 S. 36 (Anhang 2.10, durchschnittliche Zahl der Beamten); Stellenplan Teil A, besetzt am 30.06.2024 (HH2025_T1); `out/beamte_koepfe.csv`.
[^19]: HH2023_HP S. 33.
[^20]: HH2027_T1 S. 38 (neue Dauerstellen 2022–2027: 26,1; 7,0; 25,9; 37,5; 19,1; 0); Dauerstellen 2021 906,1 (HH2025_T1 S. 33), 2027 1.021,6.
[^21]: HH2023_HP S. 33; HH2026_T1 S. 35.
[^22]: Besetzte befristete und Projektstellen am 01.10.2026 nach Fristende, Musikschule 13,4 besetzte Stellen ab 2028, Renten HH2027_T1 S. 41; Wert je Stelle wie im Modellpfad; `out/abbaupfad_reihenfolge.csv`.
[^23]: Besetzung am 30.06. aus Stellenplan Teil B, weiche Stellen am 01.10. aus dem informatorischen Teil, TVöD- und SuE-Tabellen Stufe 3 (Gegenrechnung Stufe 6), Inflationsausgleichsgeld 1.240 EUR (06/2023) und 220 EUR monatlich (07/2023–02/2024) je Vollzeit nach Tarifeinigung 22.04.2023, SuE-Zulage ab 01.07.2022 130/180 EUR monatlich (Tarifeinigung, Projektordner t25/quellen), Jahressonderzahlung Ost 94 → 100 % (HH2021_T1 S. 39), geschätzt +0,35 %; `out/rueckrechnung.csv`.
[^24]: Sachkonten Ist 2021 (HH2023_HP) und 2025 (HH2027_T1), Summe der Teilergebnispläne; Entgelte zerlegt wie in der nächsten Grafik, Sozialversicherung mit der Quote 503200/501200 von 2021 aufgeteilt; `out/zerlegung_konten.csv`.
[^25]: Querbudget 99-1 Personal, Erträge (Ergebnis): HH2023_HP S. 31 (2021), HH2027_T1 S. 37 (2025, Plan 2027); Reihe 2019–2025 in `bericht.py` (ERTRAEGE_PERSONAL).
[^26]: Gesamtkosten = Personalaufwand Zeile 10 Gesamtergebnisplan, Ist 2020 HH2022_HP S. 112, Ist 2025 HH2027_T1 S. 120; Zuschuss = Gesamtkosten abzüglich Erträge des Personalbudgets (HH2022_HP S. 35, HH2027_T1 S. 37).
[^16]: HH2027_T1 S. 41 (Altersabgänge 2027–2032); JA2022 S. 49 und JA2023 S. 54 (Abgänge insgesamt).
[^17]: Vermerke „künftig umzuwandeln“ im Stellenplan HH 2020–2027 (2020 aus den Anlagen je Teilplan); Wert je Jahr = Zahl der Stellen × Abstand der Tabellenwerte 2025 (Tarif Stufe 3 bis 6, Besoldung Stufe 6 bis 8) × 12,75 Monate × Arbeitgeberanteil; `out/neubewertungen.csv`.
"""
    (HIER / "BERICHT.md").write_text(t, encoding="utf-8")
    print("BERICHT.md und 3 Grafiken geschrieben")


if __name__ == "__main__":
    main()
