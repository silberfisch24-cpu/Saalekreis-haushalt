#!/usr/bin/env python3
"""T53: Belegte Kostendämpfung für Pflichtleistungen – Rechnung, Rangliste, Übergabeliste, Bericht und Anhang.

Eingaben: eingabe/parameter.json (Quellen mit Seite), eingabe/BERICHT.vorlage.md, eingabe/ANHANG.vorlage.md,
gesamtanalyse/D_einzelanalysen/grundlage/daten/konten_zeitreihe.csv (Energie und Reinigung der Schulen).
Ausgaben: BERICHT.md, ANHANG.md, out/wirkung.json, out/UEBERGABE.csv, out/t53_wirkung.svg
Kein Eingriff in Modell oder Kapitel: Die Kapitel entscheiden selbst über die Übernahme.

Aufruf (Repo-Root):
  python3 -I analysen/kostendaempfung/erzeuge_t53.py
  python3 -I analysen/kostendaempfung/erzeuge_t53.py --pdf <zielordner>   zusätzlich Lesefassung (HTML und PDF)
"""
import csv
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
sys.path.insert(0, str(REPO / "gesamtanalyse" / "werkzeuge"))
import grafik as g  # noqa: E402

P = json.loads((HIER / "eingabe" / "parameter.json").read_text(encoding="utf-8"))
KONTEN = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten" / "konten_zeitreihe.csv"
JAHRE = [2028, 2029, 2030, 2031, 2032]
Q = 1 + P["preis"]["wert"]


def de(x, nk=2):
    return f"{x:.{nk}f}".replace(".", ",")


def konten(liste):
    """Summe der Konten über die Schulprodukte in Mio. EUR."""
    aus = {"ist_2020": 0.0, "ist_2023": 0.0, "ist_2025": 0.0, "plan_2027": 0.0}
    with KONTEN.open(encoding="utf-8-sig", newline="") as f:
        for z in csv.DictReader(f, delimiter=";"):
            if z["produkt"][:2] in P["produkte_schulen"] and z["konto"] in liste:
                for k in aus:
                    aus[k] += float(z[k] or 0) / 1e6
    return aus


def rechne():
    energie, reinigung = konten(P["konten_energie"]), konten(P["konten_reinigung"])
    block = lambda b, j: b["plan_2027"] * Q ** (j - 2027)
    pfad = lambda b, n: {j: block(b, j) * P[f"{n}_anteil"]["wert"] * P[f"{n}_anlauf"][str(j)] for j in JAHRE}
    m2, lohn, ino, kdu = P["reinigung_je_m2"], P["mindestlohn"], P["inobhutnahme"], P["unterkunft"]
    w = {
        "energie": energie, "reinigung": reinigung,
        "energie_2032": block(energie, 2032), "reinigung_2032": block(reinigung, 2032),
        "pfad_energie": pfad(energie, "energie"), "rechengroesse_reinigung": pfad(reinigung, "reinigung"),
        "ungeklaert_m2": 1 - m2["2023"] * lohn["2025"] / lohn["2023"] / m2["2025"],
        "kdu_kreis": kdu["kosten_2025"] * kdu["kreisanteil"],
    }
    w["ino_rechengroesse"] = ino["risikofall_2032"] - ino["pfad_2032"]     # vermeidbare Mehrkosten, senkt nicht den Pfad
    w["kdu_1_prozent"] = w["kdu_kreis"] * 0.01
    w["best_2032"] = w["pfad_energie"][2032]          # Reinigung nur Rechengröße (Prüfung P2, B4)
    w["best_kumuliert"] = sum(w["pfad_energie"].values())
    w["anteil_fehlbetrag"] = w["best_2032"] / P["fehlbetrag_2032"]["wert"]
    return w


def grafik_wirkung(w):
    svg = g.Svg("Nur das Energiemanagement lässt sich im günstigen Fall beziffern",
                "Balken je Maßnahme, Wirkung 2032 in Mio. EUR: blau nur im günstigen Fall, grau nicht angesetzte Rechengröße",
                h=188)
    zeilen = [("Energiemanagement Schulen", w["pfad_energie"][2032], g.GUT),
              ("Schulreinigung: 10 % weniger Kosten", w["rechengroesse_reinigung"][2032], g.IST),
              ("Inobhutnahme: Mehrkosten im Risikofall", w["ino_rechengroesse"], g.IST),
              ("Unterkunft: je 1 % weniger Kosten", w["kdu_1_prozent"], g.IST)]
    g.balken_h(svg, [dict(label=a, wert=b, farbe=c) for a, b, c in zeilen], oben=44, links=290)
    svg.rect(290, 14, 12, 12, g.GUT)
    svg.text(307, 24, "nur im günstigen Fall angesetzt", 11.5)
    svg.rect(500, 14, 12, 12, g.IST)
    svg.text(517, 24, "nicht angesetzt, nur Größenordnung", 11.5)
    svg.schreibe(HIER / "out" / "t53_wirkung.svg")


def uebergabe(w):
    kopf = ["rang", "massnahme", "kapitel", "produkte", "beleggrad_vorlaeufig", "wirkung_2032_real_mio", "wirkung_2032_best_mio",
            *[f"best_{j}" for j in JAHRE], "erstes_jahr", "volles_jahr", "zahlungswirksam", "messart", "beleg", "frage"]
    schul = "21*, 22*, 23*, 24*, 42* (Schulen und Sporthallen des Kreises)"
    leer = [""] * 5
    zeilen = [
        [1, "Energiemanagement mit festem Personal und jährlichem Bericht", "D04-SCHULEN", schul, 2, "offen", de(w["pfad_energie"][2032]),
         *[de(v) for v in w["pfad_energie"].values()], 2028, 2030, "ja", "Einzelannahme 10 %; Kosten-Nutzen-Analysen, durch Prüfungen bestätigt; brutto, ohne Abzug der Kosten des Energiemanagements",
         "Landesrechnungshof Schleswig-Holstein, Gebäude- und Energiemanagement, 30.09.2022, S. 5, 13, 36-39",
         "Wie hat sich der Verbrauch je Schule seit 2020 entwickelt, und was hat das Energiemanagement erreicht?"],
        [2, "Schulreinigung neu ausschreiben, Häufigkeit senken", "D04-SCHULEN", schul, 2, "offen", "offen", *leer, "", "", "ja",
         f"ein umgesetzter Fall, von der Stadt errechnet; Rechengröße 10 % = {de(w['rechengroesse_reinigung'][2032])}, nicht angesetzt",
         "Rechnungshof Rheinland-Pfalz, Kommunalbericht 2026, S. 95, 98",
         "Wann enden die Reinigungsverträge, und wie oft wird welche Fläche gereinigt?"],
        [3, "Inobhutnahme schneller klären", "D07-UEJ", "36342", 3, "offen", "offen", *leer, "", "", "ja", f"keine Messung vorher/nachher; vermeidet Mehrkosten bis {de(w['ino_rechengroesse'], 1)} im Risikofall, senkt nicht den Pfad",
         "GISS 2008, S. 30, 50, 301-302; Universität Siegen, Chance Bereitschaftspflege, S. 115",
         "Warum stieg die Dauer von 11 auf 41 Tage: fehlende Plätze, Gerichtsverfahren oder die Klärung der Anschlusshilfe?"],
        [4, "Vermittlung im Jobcenter verstärken", "D06-SOZ", "31211", 2, "offen", "offen", *leer, "", "", "Vorzeichen offen",
         "Wirkungsanalyse mit Vergleichsgruppe", "IAB-Forschungsbericht 6/2015, S. 58-59, 65-72",
         "Wie viele Leistungsbeziehende gelten als marktnah, und wie viele betreut eine Vermittlungskraft?"],
        [5, "Straßenbetrieb: Preis und Standard neu verhandeln", "D09-BAU", "54211", 3, "offen", "offen", *leer, "", "", "ja",
         "Vergleich zweier Gruppen, keine Messung", "Landesrechnungshof Niedersachsen, Kommunalbericht 2013, S. 36-38",
         "Liegt die Kalkulation je Leistung und Kilometer vor, und wird bis 31.05.2027 ein neuer Preis für 2028 verlangt?"],
        [6, "Nachweise der Unterkunftskosten prüfen", "D06-SOZ", "31211", 3, "offen", "offen", *leer, "", "", "ja", "Fehlerquote ohne Betrag",
         "Bundesrechnungshof 13.09.2024, S. 19", "Wie hoch ist die Fehlerquote im eigenen Jobcenter, und wie viel Geld betrifft sie?"],
        ["-", "Unterhaltsvorschuss: Rückgriff verbessern", "D07-UEJ", "34111", 3, "offen", "offen", *leer, "", "", "ja", "nur Vergleich der Quoten",
         "Rechnungshof Rheinland-Pfalz, Kommunalbericht 2025, S. 76-90", "Wie viele Fälle bearbeitet eine Kraft, und wer vollstreckt?"],
        ["-", "Pflegefamilie statt Heim", "D07-HZE", "363*", "", "im Zielkorridor enthalten", "im Zielkorridor enthalten", *leer, "", "", "ja",
         "Durchschnittskosten, laut Prüfung fiktiv", "Rechnungsprüfungsamt Kreis Düren, S. 16-18, 26", ""],
        ["-", "Zusammenarbeit mit Nachbarkreisen", "Querschnitt Personal", "", "", "0", "0", *leer, "", "", "ja", "von den Kreisen berichtet, vor allem Personal",
         "Landesrechnungshof Schleswig-Holstein, Kommunalbericht 2013, S. 99-108", ""],
    ]
    with (HIER / "out" / "UEBERGABE.csv").open("w", encoding="utf-8", newline="") as f:
        s = csv.writer(f, delimiter=";", lineterminator="\n")
        s.writerow(kopf)
        s.writerows(zeilen)


def fuelle(w):
    """Platzhalter {{name}} der Vorlagen ersetzen; unbekannte Namen sind ein Fehler."""
    e, r = w["energie"], w["reinigung"]
    zeile = lambda pf: " | ".join(de(v) for v in pf.values())
    werte = {
        "best": de(w["best_2032"], 1), "best2": de(w["best_2032"]), "best_kum": de(w["best_kumuliert"]),
        "fehlbetrag": de(P["fehlbetrag_2032"]["wert"], 1), "anteil": de(w["anteil_fehlbetrag"] * 100, 1),
        "energie_2032": de(w["energie_2032"]), "reinigung_2032": de(w["reinigung_2032"]),
        "energie_best": de(w["pfad_energie"][2032]), "reinigung_best": de(w["rechengroesse_reinigung"][2032]),
        "energie_oben": de(w["energie_2032"] * 0.16),
        "e20": de(e["ist_2020"]), "e25": de(e["ist_2025"]), "e27": de(e["plan_2027"]),
        "r20": de(r["ist_2020"]), "r25": de(r["ist_2025"]), "r27": de(r["plan_2027"]),
        "zeile_energie": zeile(w["pfad_energie"]), "zeile_reinigung": zeile(w["rechengroesse_reinigung"]),
        "ungeklaert": de(w["ungeklaert_m2"] * 100, 1),
        "ino": de(w["ino_rechengroesse"], 1), "ino_risiko": de(P["inobhutnahme"]["risikofall_2032"]), "ino_pfad": de(P["inobhutnahme"]["pfad_2032"]),
        "kdu_kreis": de(w["kdu_kreis"], 1), "kdu1": de(w["kdu_1_prozent"]),
    }
    for vorlage, ziel in (("BERICHT.vorlage.md", "BERICHT.md"), ("ANHANG.vorlage.md", "ANHANG.md")):
        t = (HIER / "eingabe" / vorlage).read_text(encoding="utf-8")
        (HIER / ziel).write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: werte[m.group(1)], t), encoding="utf-8")


def pdf(ordner):
    import erzeuge_pdf as d
    ordner = Path(ordner).resolve()
    ordner.mkdir(parents=True, exist_ok=True)
    d.AUSGABE = ordner                       # Schriftpfade relativ zum Zielordner
    seiten = [f'<section class="seite lesen">{d.dokument_lesen(HIER / n, band=b)[1]}</section>'
              for n, b in (("BERICHT.md", "Kostendämpfung bei Pflichtleistungen"), ("ANHANG.md", "Anhang"))]
    h = ordner / "Kostendaempfung_Pflichtleistungen.html"
    h.write_text(d.dokument(seiten, "Kostendämpfung bei Pflichtleistungen"), encoding="utf-8")
    d.drucke(h, h.with_suffix(".pdf"))
    print("PDF:", h.with_suffix(".pdf"))


def main():
    w = rechne()
    (HIER / "out").mkdir(exist_ok=True)
    runde = lambda x: {k: runde(v) for k, v in x.items()} if isinstance(x, dict) else round(x, 4)
    (HIER / "out" / "wirkung.json").write_text(
        json.dumps({"einheit": "Mio. EUR", "status": "Vorschlag, nicht im Modell", **runde(w)}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    grafik_wirkung(w)
    uebergabe(w)
    fuelle(w)
    print(f"T53: Best Case 2032 {de(w['best_2032'])} Mio. EUR, realistisch offen")
    if "--pdf" in sys.argv:
        pdf(sys.argv[sys.argv.index("--pdf") + 1])


if __name__ == "__main__":
    main()
