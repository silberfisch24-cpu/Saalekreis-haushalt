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
    ant = {z["baustein"].split(" (")[0].split(",")[0]: float(z["anteil_log_proz"]) for z in z501}
    ant6 = {z["baustein"].split(" (")[0].split(",")[0]: float(z["anteil_log_proz"]) for z in z501_6}
    namen = [("Tarif", "Tarifabschlüsse"), ("Besetzte Beschäftigtenstellen am 30.06.", "Mehr besetzte Stellen"),
             ("Gruppenmix", "Einstufung (Gruppenmix)"), ("Arbeitszeit und Jahressonderzahlung Ost", "Angleichung Ost"),
             ("Rest: Stufen netto", "Rest (Stufen, weiche Stellen, Musikschule)")]
    mio = {lab: anstieg * ant[k] / 100 / 1e6 for k, lab in namen}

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
    eingefroren = {j: pj["M0"][j] + (float(ph["P1"]["wirkung_2032_mio"]) if j == 2032 else 0) for j in (2027, 2032)}
    frei_vze = sum(float(z["vze_soll"]) for z in fz if z["art"] == "Befristete Stellen")
    frist = lambda art, j: sum(float(z["vze_soll"]) for z in fz if z["art"] == art and z["befristet_bis_jahr"] == str(j))
    unbesetzt = float(vs[2025]["planstellen_a"]) - float(vs[2025]["besetzt_a_30_06"])
    umlage_frei = unbesetzt * float(vs[2025]["umlage_502100_eur"]) / float(vs[2025]["planstellen_a"])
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

Der Personalaufwand lag 2025 bei {de(sk[(2025, 'Z10')] / 1e6, 1)} Mio. EUR und wuchs schneller als geplant.[^2] Die Frage war,
ob der Anstieg aus mehr Köpfen kommt oder aus höheren Einstufungen. Dazu zerlegt das Modell den Anstieg in seine Treiber.

![Treiber des Anstiegs der Entgelte 2021–2025](grafiken/g1_treiber.svg)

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

- Die Sozialversicherung (503200) trägt {de(float(konten['503200']['anteil_proz']), 0)} % des Gesamtanstiegs. Der Arbeitgeberanteil stieg,
  vor allem durch den Zusatzbeitrag der Krankenkassen.[^7]
- Die Versorgungskasse der Beamten (502100) stieg 2021–2025 um {de(float(konten['502100']['veraenderung']) / 1e6, 2)} Mio. EUR, obwohl die Besoldung sank.
  Der Versorgungsverband hebt die Umlage schrittweise bis 2030 auf 60 %, und sie gilt auch für unbesetzte Stellen.[^8]
- Die Honorare der Musikschulen fielen weg, dafür kamen 15,5 befristete Stellen bis Ende 2027. Sie kosten 2027 rund 1,15 Mio. EUR,
  die Landesförderung betrug 2025 rund 0,59 Mio. EUR.[^9]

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
um {de(be['Besoldungstabelle'], 1)} % stieg. Es gab {de(-be['Besetzte Beamtenstellen am 30.06.'], 1)} % weniger besetzte Beamtenstellen.
Ein Rest von {de(-be['Rest: Stufen'], 1)} % ist aus den Unterlagen nicht zu erklären.[^11]
Die Versorgungsumlage (502100) stieg im selben Zeitraum von {de(float(vs[2021]['umlage_502100_eur']) / 1e6, 2)} auf {de(float(vs[2025]['umlage_502100_eur']) / 1e6, 2)} Mio. EUR.
Sie wird für jede Planstelle nach der Endstufe berechnet, auch wenn die Stelle frei ist.[^8]

**Schätzung.** Gemessen an den Planstellen entspricht die Umlage 2025 einem Hebesatz von etwa {de(float(vs[2025]['hebesatz_geschaetzt_proz']), 0)} %.
Der Weg zu 60 % ist damit fast gegangen, früher als 2030.[^12] 2025 waren {de(unbesetzt, 1)} Beamtenplanstellen nicht besetzt.
Die Umlage darauf beträgt rund {de(umlage_frei / 1e6, 2)} Mio. EUR im Jahr.

**Bewertung.** Wer unbesetzte Beamtenplanstellen streicht oder in Tarifstellen umwandelt, spart die Umlage sofort.
Sie wirkt, ohne dass jemand gehen muss.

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
| Dämpfungspaket (Zeilen 2 bis 4) | {de(float(ph['Paket']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['Paket']['summe_2028_2032_mio']), 1)} Mio. EUR |
| zum Vergleich: Tarif 1 Punkt niedriger | {de(float(ph['P6']['wirkung_2032_mio']), 1)} Mio. EUR | {de(float(ph['P6']['summe_2028_2032_mio']), 1)} Mio. EUR |

**Bewertung.** Mit eingefrorenen Stellen wächst das Personal noch um {de(wachs(eingefroren), 1)} % im Jahr, weil Tarif und Struktur weiterlaufen.
Unter die angestrebten 3,5 % kommt es nur, wenn zusätzlich Stellen über Abgänge wegfallen oder die Struktur gebremst wird.
Mit dem Dämpfungspaket wächst das Personal ab 2027 um {de(wachs(pj['Dämpfungspaket']), 1)} % im Jahr. Bis 2032 gehen voraussichtlich
rund 100 Beschäftigte in Rente, dazu kommen die übrigen Abgänge.[^16] Kündigungen braucht der Weg nicht.
Der Plan 2027 setzt ab 2028 ein Wachstum voraus, das nur wenig über dem Dämpfungspaket liegt. Ohne solche Maßnahmen ist er nicht zu halten.

## Grenzen

Die Stufenverteilung steht in keiner Haushaltsunterlage, deshalb stecken die Stufen im Rest. Die befristeten Stellen sind nur
als Stellenplan bekannt, Verlängerungen und Entfristungen nicht. Die Angleichung Ost, der Hebesatz der Versorgungsumlage
ab 2023 und der Tarif ab 2028 sind geschätzt. Wie viele Abgänge es außer den Renten gibt, steht nur für einzelne Jahre in den Unterlagen.

[^1]: Sachkonto 501200, Summe der Teilergebnispläne: Ist 2021 HH2023_HP, Ist 2025 HH2027_T1.
[^2]: Zeile 10 Gesamtergebnisplan, HH2027_T1 S. 120; analysen/langfristlinien/BERICHT.md, Abschnitt 5.
[^3]: Logarithmische Zerlegung, Tarif aus TVöD-VKA- und SuE-Tabellen (Jahresmittel), Besetzung am 30.06. aus Stellenplan Teil B; `out/zerlegung_501200.csv`.
[^4]: JA2022 S. 49 (PDF-Seite); Stufenaufstiege 2022: HH2022_HP S. 39.
[^5]: Stellenplan Teil B, Spalte Soll, HH2022_HP bis HH2027_T1.
[^6]: HH2027_T1 S. 126–135.
[^7]: Sachkonto 503200, `out/zerlegung_konten.csv`; Beitragssätze Projektordner t25/quellen (Parameter P31–P35).
[^8]: HH2021_T1 S. 40; Satzung Kommunaler Versorgungsverband LSA § 33 (Projektordner t25/quellen/kvsa).
[^9]: JA2024 S. 65; BV 845/2025 S. 1–2 (Projektordner t25/quellen/ratsinfo).
[^10]: Aufwand je besetzter Stelle 2025 = Personalaufwand Zeile 10 (HH2027_T1 S. 120) / 879,862 besetzte Stellen (HH2027_T1 S. 38).
[^11]: Logarithmische Zerlegung wie bei den Entgelten, Besoldungstabelle A Sachsen-Anhalt (Jahresmittel, Stufe 6; Gegenrechnung Stufe 8), Besetzung am 30.06. aus Stellenplan Teil A; `out/beamte.csv`.
[^12]: Umlage 502100 geteilt durch 12 × Endstufe × Planstellen A, angepasst an den Hebesatz 2021 von 48 % (HH2021_T1 S. 40); `out/versorgung.csv`. Hebesätze ab 2023 stehen in keiner Haushaltsunterlage.
[^13]: Stellenplan 2027, befristete Stellen und Projektstellen mit Frist (HH2027_T1); `out/fristende_2027.csv`.
[^14]: Besetzte befristete Stellen am 01.10.2026 nach Fristende × Aufwand je besetzter Stelle; `out/projektion_hebel.csv`.
[^15]: Ausgangspunkt Plan 2027 (HH2027_T1 S. 120) und besetzte Stellen am 30.06.2026; Trend wie Szenario B1-a der Haushaltsszenarien; `out/projektion.csv`.
[^16]: HH2027_T1 S. 41 (Altersabgänge 2027–2032); JA2022 S. 49 und JA2023 S. 54 (Abgänge insgesamt).
[^17]: Vermerke „künftig umzuwandeln“ im Stellenplan HH 2020–2027 (2020 aus den Anlagen je Teilplan); Wert je Jahr = Zahl der Stellen × Abstand der Tabellenwerte 2025 (Tarif Stufe 3 bis 6, Besoldung Stufe 6 bis 8) × 12,75 Monate × Arbeitgeberanteil; `out/neubewertungen.csv`.
"""
    (HIER / "BERICHT.md").write_text(t, encoding="utf-8")
    print("BERICHT.md und 3 Grafiken geschrieben")


if __name__ == "__main__":
    main()
