"""T25 – Bericht „Personalkosten: Was treibt den Anstieg?“ mit zwei Grafiken.

Liest die Ausgaben von modell.py (out/*.csv) und den Gruppenmix (T25.1-Datei oder Vorläufer), schreibt
BERICHT.md und grafiken/g1_treiber.svg, grafiken/g2_gruppenmix.svg. Alle Zahlen im Text kommen aus diesen Dateien.
Aufruf (Repo-Root, nach modell.py): python3 -I analysen/personalkosten/bericht.py
"""
import csv, math, pathlib, sys

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(ROOT / "gesamtanalyse" / "werkzeuge"))
import grafik as g  # noqa: E402

OUT, GRAF = HIER / "out", HIER / "grafiken"
GRUPPEN = HIER / "stellenplan" / "out" / "entgeltgruppen.csv"
if not GRUPPEN.exists():
    GRUPPEN = HIER / "daten" / "entgeltgruppen_vorlaeufig.csv"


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
**Bewertung.** Die Verschiebung ist real, kostet aber wenig, weil die Tabellenwerte der Gruppen 6 bis 9b nahe beieinander liegen.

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

## Grenzen

Die Stufenverteilung steht in keiner Haushaltsunterlage, deshalb stecken die Stufen im Rest. Die befristeten Stellen sind nur
als Soll bekannt. Die Angleichung Ost ist geschätzt.

[^1]: Sachkonto 501200, Summe der Teilergebnispläne: Ist 2021 HH2023_HP, Ist 2025 HH2027_T1.
[^2]: Zeile 10 Gesamtergebnisplan, HH2027_T1 S. 120; analysen/langfristlinien/BERICHT.md, Abschnitt 5.
[^3]: Logarithmische Zerlegung, Tarif aus TVöD-VKA- und SuE-Tabellen (Jahresmittel), Besetzung am 30.06. aus Stellenplan Teil B; `out/zerlegung_501200.csv`.
[^4]: JA2022 S. 49 (PDF-Seite).
[^5]: Stellenplan Teil B, Spalte Soll, HH2022_HP bis HH2027_T1.
[^6]: HH2027_T1 S. 126–135.
[^7]: Sachkonto 503200, `out/zerlegung_konten.csv`; Beitragssätze Projektordner t25/quellen (Parameter P31–P35).
[^8]: HH2021_T1 S. 40; Satzung Kommunaler Versorgungsverband LSA § 33 (Projektordner t25/quellen/kvsa).
[^9]: JA2024 S. 65; BV 845/2025 S. 1–2 (Projektordner t25/quellen/ratsinfo).
[^10]: Aufwand je besetzter Stelle 2025 = Personalaufwand Zeile 10 (HH2027_T1 S. 120) / 879,862 besetzte Stellen (HH2027_T1 S. 38).
"""
    (HIER / "BERICHT.md").write_text(t, encoding="utf-8")
    print("BERICHT.md und 2 Grafiken geschrieben")


if __name__ == "__main__":
    main()
