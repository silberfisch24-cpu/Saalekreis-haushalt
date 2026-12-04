"""Normierung und Plausibilität der Jugendhilfe (T3, Nachtschicht D3).

Aufruf aus dem Repo-Root:  python3 -I analysen/jugendhilfe/normierung.py
(wird von auswertung.py nach zeitreihen.py ausgeführt; braucht out/zeitreihen_hilfearten.csv und out/budget07.csv)

Auftrag (Christian 03.12. 21:46, über Ü): Werte wo möglich auf Fälle, Nutzer oder Einwohner normieren und die Ergebnisse einer
Plausibilitätsprüfung unterziehen.

Inhalt:
  1. Einwohnerzahl des Landkreises 2015–2027 aus der Tabelle „Entwicklung der Verschuldung“ der Vorberichte 2022 bis 2027
     (Zeile „Einwohner“), mit Abgleich zwischen den Plänen.
  2. Aufwand der zehn Hilfearten und Zuschussbedarf Teilbudget 07 je Einwohner.
  3. Kosten je Fall je Hilfeart 2016–2025: Prüfregeln P1–P5 (siehe PRUEFREGELN) mit Einstufung je Hilfeart.
  4. UMA-Sonderprüfung (HH 2026 S. 657, HH 2027 S. 649 und 651): Grundzahlen gegen Kennzahl.
Nicht möglich (Grund im Bericht): Einwohner unter 21 Jahren und externe Vergleichswerte (Statistisches Landesamt, Destatis);
beide liegen nicht im Repo und die Statistikseiten sind aus der Cloud nicht erreichbar.

Ausgaben (analysen/jugendhilfe/out/): einwohner.csv, je_einwohner.csv, plausibilitaet_je_fall.csv, uma_pruefung.csv;
TABELLEN_NORMIERUNG.md; Block <!-- NORMIERUNG --> in BERICHT.md.
"""
import csv
import re
import runpy
import sqlite3
from pathlib import Path

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[1]
OUT = HIER / "out"

VJ = runpy.run_path(str(HIER / "vorjahre.py"), run_name="vorjahre_lib")
DOK, SEITEN, seiten, de, pz, NAMEN, KERN = (VJ[k] for k in ("DOK", "SEITEN", "seiten", "de", "pz", "NAMEN", "KERN"))

# ------------------------------------------------------------------------------------------------ 1. Einwohner
# Plan -> (Seite, Spalten). Spalten wie gedruckt in „Entwicklung der Verschuldung“; Plan-Spalten = Prognose des Plans.
I, P = "Ist", "Plan"
EW_QUELLEN = {
    "HH2022": (34, [(2015, I), (2016, I), (2017, I), (2018, I), (2019, I), (2020, I), (2021, P), (2022, P)]),
    "HH2023": (31, [(2016, I), (2017, I), (2018, I), (2019, I), (2020, I), (2021, I), (2022, P), (2023, P)]),
    "HH2024K": (30, [(2017, I), (2018, I), (2019, I), (2020, I), (2021, I), (2022, I), (2023, P), (2024, P)]),
    "HH2025": (30, [(2018, I), (2019, I), (2020, I), (2021, I), (2022, I), (2023, I), (2024, P), (2025, P)]),
    "HH2026": (32, [(2019, I), (2020, I), (2021, I), (2022, I), (2023, I), (2024, I), (2025, P), (2026, P)]),
    "HH2027": (36, [(2021, I), (2022, I), (2023, I), (2024, I), (2025, I), (2026, P), (2027, P)]),
}


def seite_lesen(kurz, s):
    SEITEN[kurz] = range(s, s + 1)
    VJ["_CACHE"].pop(kurz, None)
    return seiten(kurz).get(s, "")


def txt_seite(kurz, s):
    """Textfassung/Teilextrakt: Abschnitt vor der Seitenzahl-Zeile s. Achsenbeschriftungen von Grafiken („0“) und die Zahl der
    Vorseite gelten nicht als Seitenende; der Abschnitt reicht von der Seitenzahl s − 1 (letztes Vorkommen davor) bis s."""
    zeilen = (ROOT / DOK[kurz][2]).read_text(encoding="utf-8", errors="replace").replace("\r", "").split("\n")
    for i, z in enumerate(zeilen):
        if z.strip() == str(s):
            vor = max((k for k in range(i) if zeilen[k].strip() == str(s - 1)), default=-1)
            t = VJ["norm"]("\n".join(zeilen[vor + 1:i]))
            if "Einwohner" in t:
                return t
    return ""


def lies_einwohner():
    werte = []
    for kurz, (s, spalten) in EW_QUELLEN.items():
        t = txt_seite(kurz, s) if DOK[kurz][1] == "txt" else seite_lesen(kurz, s)
        m = re.search(r"Einwohner ((?:\d{3}\.\d{3} ){%d}\d{3}\.\d{3})" % (len(spalten) - 1), t + " ")
        if not m or "Verschuldung" not in t:
            raise SystemExit(f"Einwohner nicht gefunden: {kurz} S. {s}")
        for (jahr, art), z in zip(spalten, m.group(1).split()):
            werte.append(dict(jahr=jahr, art=art, einwohner=int(z.replace(".", "")), kurz=kurz, dokument_id=DOK[kurz][0], seite=s))
    return werte


def ew_reihe(werte):
    """Ist aus dem jüngsten Plan; Plan 2026/2027 aus HH 2027 (Prognose)."""
    best = {}
    for w in werte:
        if w["art"] == I or (w["kurz"] == "HH2027" and w["jahr"] >= 2026):
            if w["jahr"] not in best or DOK[w["kurz"]][3] > DOK[best[w["jahr"]]["kurz"]][3]:
                best[w["jahr"]] = w
    return dict(sorted(best.items()))


# ------------------------------------------------------------------------------------------------ 2. Hilfen und Zuschuss
def lade_hauptreihe():
    r = {}
    for z in csv.DictReader(open(OUT / "zeitreihen_hilfearten.csv", encoding="utf-8")):
        if z["in_hauptreihe"] == "ja":
            r[(z["kuerzel"], int(z["jahr"]))] = z
    return r


def lade_budget07():
    ist, ans = {}, {}
    for z in csv.DictReader(open(OUT / "budget07.csv", encoding="utf-8")):
        j, pj = int(z["jahr"]), int(z["planjahr_quelle"])
        ziel = ist if z["art"] == "Ist" else ans if pj == j else None
        # HH 2020 liest nur den Saldo „Teilabschluss“ (andere Abgrenzung: Ist 2018 37,9 Mio. gegen Ist 2019 32,9 Mio. im HH 2021)
        if ziel is None or z["dokument_id"] == DOK["HH2020"][0]:
            continue
        # Ist: jüngster Plan; Ansatz: Plan des Jahres, ein Nachtrag geht dem Ursprungsansatz vor
        rang = (pj, z["art"] == "Nachtrag")
        if j not in ziel or rang > ziel[j][0]:
            ziel[j] = (rang, z)
    return {j: v[1] for j, v in ist.items()}, {j: v[1] for j, v in ans.items()}


# ------------------------------------------------------------------------------------------------ 3. Prüfregeln
PRUEFREGELN = [
    ("P1", "Kleinzahl", "Durchschnittlich weniger als 20 Fälle im Jahr: ein einzelner teurer Fall verschiebt den Wert je Fall stark; "
                        "der Wert je Fall wird nicht bewertet."),
    ("P2", "Gegenläufiger Sprung", "Kosten je Fall ändern sich in einem Jahr um mehr als 15 % und die Fallzahl gleichzeitig um mehr als "
                                   "10 % in die Gegenrichtung: Hinweis auf Nenner-Effekt (Fälle gezählt, Kosten aus Vorjahresfällen) "
                                   "oder geänderte Abgrenzung."),
    ("P3", "Rangfolge", "Ein Monat stationärer Hilfe (Unterbringung rund um die Uhr) muss mehr kosten als ein Monat Vollzeitpflege "
                        "und als ein Monat ambulanter Hilfe; gilt für HzE, junge Volljährige und Eingliederungshilfe. Pflege gegen "
                        "ambulant wird nur beobachtet: beide liegen in derselben Größenordnung, eine feste Rangfolge folgt nicht aus dem "
                        "Leistungsinhalt."),
    ("P4", "Stetigkeit", "Jahresveränderung der Kosten je Fall 2020–2025 im Mittel (geometrisch) gegen den Mittelwert aller zehn "
                         "Hilfearten; mehr als doppelt so hoch = auffällig."),
    ("P5", "Planbezug", "Ansatz 2027 je Fall gegen Ist 2025 je Fall; mehr als 15 % je Jahr = Planannahme begründungsbedürftig."),
]


def cagr(a, b, n):
    return ((b / a) ** (1 / n) - 1) * 100 if a and b and n else None


def je_fall_monat(z):
    f, a = float(z["fallzahl"]), float(z["aufwand_eur"])
    return a / f / 12 if z["einheit_je_fall"] == "Monat" else a / f


def pruefe(hr):
    jahre = range(2016, 2026)
    zeilen, rang_fehler, mittel = [], [], []
    for k in KERN:
        R = {j: hr[(k, j)] for j in jahre if (k, j) in hr}
        if len(R) < 10:
            raise SystemExit(f"Hauptreihe unvollständig: {k}")
        m = {j: je_fall_monat(z) for j, z in R.items()}
        f = {j: float(z["fallzahl"]) for j, z in R.items()}
        mittel.append(cagr(m[2020], m[2025], 5))
        zeilen.append(dict(k=k, m=m, f=f, R=R))
    mw = sum(mittel) / len(mittel)
    for j in jahre:
        mm = {z["k"]: z["m"][j] for z in zeilen}
        for a, b in (("HzE-stat", "HzE-pfl"), ("HzE-stat", "HzE-amb"), ("JV-stat", "JV-pfl"), ("JV-stat", "JV-amb"), ("EGH-stat", "EGH-amb")):
            if not mm[a] > mm[b]:
                rang_fehler.append(f"{j}: {NAMEN[a]} {de(mm[a])} € ≤ {NAMEN[b]} {de(mm[b])} €")
        if mm["HzE-pfl"] < mm["HzE-amb"]:
            KREUZ.append(j)
    erg = []
    for z in zeilen:
        k, m, f = z["k"], z["m"], z["f"]
        befunde = []
        klein = sum(f.values()) / len(f) < 20
        if klein:
            befunde.append("P1 Kleinzahl")
        spr = []
        for j in range(2017, 2026):
            dm, df = (m[j] / m[j - 1] - 1) * 100, (f[j] / f[j - 1] - 1) * 100
            if abs(dm) > 15 and abs(df) > 10 and dm * df < 0:
                spr.append(f"{j} ({pz(dm)} je Fall, {pz(df)} Fälle)")
        if spr:
            befunde.append("P2 " + "; ".join(spr))
        if any(NAMEN[k] in x for x in rang_fehler):
            befunde.append("P3 Rangfolge verletzt")
        c1, c2 = cagr(m[2016], m[2020], 4), cagr(m[2020], m[2025], 5)
        if not klein and c2 > 2 * mw:
            befunde.append(f"P4 {pz(c2)} je Jahr (Mittel {pz(mw)})")
        a27 = None
        z27 = HR.get((k, 2027))
        if z27:
            a27 = je_fall_monat(z27)
            c27 = cagr(m[2025], a27, 2)
            if not klein and c27 > 15:
                befunde.append(f"P5 Ansatz 2027 {pz(c27)} je Jahr")
        stufe = "nicht belastbar (Kleinzahl)" if klein else ("auffällig" if any(b[:2] in ("P2", "P3", "P4", "P5") for b in befunde)
                                                            else "plausibel")
        erg.append(dict(kuerzel=k, hilfeart=NAMEN[k], einheit=z["R"][2025]["einheit_je_fall"], faelle_2016=f[2016], faelle_2020=f[2020],
                        faelle_2025=f[2025], je_fall_2016=m[2016], je_fall_2020=m[2020], je_fall_2025=m[2025], je_fall_jahr_2025=m[2025] * (
                            12 if z["R"][2025]["einheit_je_fall"] == "Monat" else 1), ansatz_je_fall_2027=a27,
                        cagr_2016_2020=c1, cagr_2020_2025=c2, befunde="; ".join(befunde), einstufung=stufe,
                        beleg_2016=f"{z['R'][2016]['dokument_id']} S. {z['R'][2016]['seite']}",
                        beleg_2020=f"{z['R'][2020]['dokument_id']} S. {z['R'][2020]['seite']}",
                        beleg_2025=f"{z['R'][2025]['dokument_id']} S. {z['R'][2025]['seite']}"))
    return erg, rang_fehler, mw


# ------------------------------------------------------------------------------------------------ 4. UMA
def uma_pruefung():
    """Produktblatt 36332: Grundzahlen (Fälle, Aufwand) gegen gedruckte Kennzahl „Aufwendungen je UMA im Monat“."""
    out = []
    for db, dok, s, kurz in (("db/haushalt_2026.sqlite", "HH2026_T1", 657, "HH 2026"), ("db/haushalt.sqlite", "HH2027_T1", 649, "HH 2027")):
        con = sqlite3.connect(f"file:{ROOT / db}?mode=ro", uri=True)
        t = VJ["norm"](con.execute("SELECT text FROM seite WHERE dokument_id=? AND seite=?", (dok, s)).fetchone()[0])
        n6 = r" (-?[\d.]+)" * 6
        kopf = re.search(r"Grundzahlen Einheit Plan (\d{4}) .*? (\d{4}) Hilfen UMA", t)
        hf = re.search(r"Hilfen UMA -gesamt Anzahl" + n6, t)
        ha = re.search(r"Aufwendungen -Hilfen €" + n6, t)
        io = re.search(r"Inobhutnahmen UMA Anzahl" + n6, t)
        ia = re.search(r"Aufwendungen - ?€" + n6, t)
        kz = re.search(r"Kennzahlen Einheit Plan (\d{4}) .*? (\d{4}) durchschn\. Aufwendungen €" + n6, t)
        if not all((kopf, hf, ha, io, ia, kz)):
            raise SystemExit(f"UMA-Seite nicht lesbar: {dok} S. {s}")
        j0 = int(kopf.group(2))
        zahl = lambda x: float(x.replace(".", ""))
        for i in range(6):
            fa, au = zahl(hf.group(i + 1)), -zahl(ha.group(i + 1))
            iof, ioa = zahl(io.group(i + 1)), -zahl(ia.group(i + 1))
            kzw = -zahl(kz.group(i + 3))
            out.append(dict(plan=kurz, dokument_id=dok, seite=s, jahr=j0 + i, art="Ergebnis" if i == 0 else "Plan", hilfen=fa,
                            aufwand_hilfen=au, je_monat_gerechnet=au / fa / 12, kennzahl_gedruckt=kzw, kennzahl_jahr=int(kz.group(2)) + i,
                            inobhutnahmen=iof, aufwand_io=ioa, je_io_gerechnet=ioa / iof))
    return out


# ------------------------------------------------------------------------------------------------ Ausgabe
def schreibe_csv(name, zeilen):
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(zeilen[0]))
        w.writeheader()
        w.writerows(zeilen)


def main():
    global HR
    HR = lade_hauptreihe()
    ew_alle = lies_einwohner()
    ew = ew_reihe(ew_alle)
    abw = []
    for j, w in ew.items():
        for x in ew_alle:
            if x["jahr"] == j and x["art"] == w["art"] and x["einwohner"] != w["einwohner"]:
                abw.append((j, x, w))
    schreibe_csv("einwohner.csv", [dict(jahr=w["jahr"], art=w["art"], einwohner=w["einwohner"], dokument_id=w["dokument_id"],
                                        seite=w["seite"], in_hauptreihe="ja" if ew.get(w["jahr"]) is w else "nein") for w in ew_alle])
    b_ist, b_ans = lade_budget07()
    je_ew = []
    for j in range(2016, 2028):
        e = ew.get(j)
        hilf = None
        if all((k, j) in HR for k in KERN):
            hilf = sum(float(HR[(k, j)]["aufwand_eur"]) for k in KERN)
            hart = "Ist" if j <= 2025 else "Ansatz"
        b = b_ist.get(j) or b_ans.get(j)
        je_ew.append(dict(jahr=j, einwohner=e["einwohner"] if e else None, einwohner_art=e["art"] if e else "",
                          einwohner_beleg=f"{e['dokument_id']} S. {e['seite']}" if e else "",
                          hilfen_eur=hilf, hilfen_art=hart if hilf else "", hilfen_je_ew=hilf / e["einwohner"] if hilf and e else None,
                          zuschuss07_eur=float(b["zuschuss_eur"]) if b else None, zuschuss07_art=(b["art"] if b else ""),
                          zuschuss07_beleg=f"{b['dokument_id']} S. {b['seite']}" if b else "",
                          zuschuss07_je_ew=float(b["zuschuss_eur"]) / e["einwohner"] if b and e else None))
    schreibe_csv("je_einwohner.csv", je_ew)
    erg, rang_fehler, mw = pruefe(HR)
    schreibe_csv("plausibilitaet_je_fall.csv", erg)
    uma = uma_pruefung()
    schreibe_csv("uma_pruefung.csv", uma)

    # ---------------- Markdown
    md = ["# Jugendhilfe: Normierung und Plausibilität (T3, Nachtschicht D3)", "",
          "Erzeugt von `normierung.py`. Fakt = gedruckte Zahl mit Beleg; [R] = eigene Rechnung; Einstufung nach Prüfregeln P1–P5.",
          "Teilextrakte 2022/2023 sind als solche zitiert. Ist 2025 = Ergebnis laut HH 2027 (Vorlage), Jahresabschluss 2025 liegt noch nicht vor.",
          "", "## N1 Einwohner des Landkreises (Zeile „Einwohner“ der Tabelle „Entwicklung der Verschuldung“)", "",
          "| Jahr | Einwohner | Art | Beleg |", "|---|---:|---|---|"]
    for j, w in ew.items():
        md.append(f"| {j} | {de(w['einwohner'])} | {'Ist' if w['art'] == I else 'Prognose (Plan)'} | {w['dokument_id']} S. {w['seite']} |")
    md += ["", "Abgleich: Alle Ist-Werte stimmen in allen Plänen, die sie ausweisen, überein." if not abw else
           "Abweichungen zwischen Plänen: " + "; ".join(f"{j}: {x['dokument_id']} {de(x['einwohner'])} gegen {de(w['einwohner'])}"
                                                       for j, x, w in abw),
           "Auffälligkeit: Ist 2022 und Ist 2023 sind in allen Plänen ab HH 2025 gleich (183.974); HH 2025 nennt diesen Wert auf dem "
           "Deckblatt mit „Stand 31.12.2022“ (REG_2025_Beschluss_HH_Plan_Teil_I S. 5). Für 2023 ist also vermutlich der "
           "Vorjahreswert fortgeschrieben. Die Prognosen der Pläne lagen regelmäßig unter dem späteren Ist (z. B. Plan 2024 im HH 2025: "
           "178.748; Ist 2024: 182.451).", "",
           "## N2 Jugendhilfe je Einwohner [R]", "",
           "| Jahr | Einwohner | Zehn Hilfearten, Aufwand | je Einwohner | Zuschuss Teilbudget 07 (ohne Querbudgets) | je Einwohner |", "|---|---:|---:|---:|---:|---:|"]
    for x in je_ew:
        if not x["einwohner"]:
            continue
        md.append(f"| {x['jahr']}{'' if x['jahr'] <= 2025 else ' Plan'} | {de(x['einwohner'])} | "
                  f"{de(x['hilfen_eur'] / 1e6, 1) + ' Mio. €' if x['hilfen_eur'] else '–'} | {de(x['hilfen_je_ew']) + ' €' if x['hilfen_je_ew'] else '–'} | "
                  f"{de(x['zuschuss07_eur'] / 1e6, 1) + ' Mio. € (' + x['zuschuss07_art'] + ')' if x['zuschuss07_eur'] else '–'} | "
                  f"{de(x['zuschuss07_je_ew']) + ' €' if x['zuschuss07_je_ew'] else '–'} |")
    md += ["", "Belege: Einwohner wie N1; Hilfearten wie TABELLEN_VORJAHRE.md V2 (Vorberichte 2020–2025, HH2027_T1 S. 645–658); "
           "Teilbudget 07 wie TABELLEN_VORJAHRE.md V4. Plan 2026 = Nachtrag 1 (HH2026_NT1 S. 12).",
           "Nicht möglich: Zuschuss je Einwohner unter 21 Jahren. Die Pläne nennen nur die Gesamteinwohnerzahl; die Altersgliederung "
           "(Statistisches Landesamt Sachsen-Anhalt, Bevölkerung nach Altersjahren je Kreis) liegt nicht im Repo und ist aus der Cloud "
           "nicht abrufbar.", "",
           "## N3 Kosten je Fall: Prüfregeln", "", "| Regel | Prüfung |", "|---|---|"]
    md += [f"| {a} {b} | {c} |" for a, b, c in PRUEFREGELN]
    md += ["", f"## N4 Kosten je Fall je Hilfeart 2016–2025 mit Einstufung [R]", "",
           "Je Fall = Aufwand ÷ Fallzahl (Monat: ÷ 12; Inobhutnahme: je Inobhutnahme). Ab 2021 zählt der Kreis die im Monat laufenden "
           "Hilfen statt eines Stichtags (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70).", "",
           "| Hilfeart | Fälle 2016 → 2020 → 2025 | je Fall 2016 → 2020 → 2025 | je Jahr 2016–20 | je Jahr 2020–25 | Ansatz 2027 je Fall | Einstufung | Befunde |",
           "|---|---|---|---:|---:|---:|---|---|"]
    for x in erg:
        md.append(f"| {x['hilfeart']} ({x['einheit']}) | {de(x['faelle_2016'])} → {de(x['faelle_2020'])} → {de(x['faelle_2025'])} | "
                  f"{de(x['je_fall_2016'])} → {de(x['je_fall_2020'])} → {de(x['je_fall_2025'])} € | {pz(x['cagr_2016_2020'])} | "
                  f"{pz(x['cagr_2020_2025'])} | {de(x['ansatz_je_fall_2027']) + ' €' if x['ansatz_je_fall_2027'] else '–'} | "
                  f"{x['einstufung']} | {x['befunde'] or '–'} |")
    md += ["", f"Mittel aller zehn Hilfearten 2020–2025: {pz(mw)} je Jahr (geometrisch, ungewichtet) [R]. "
           "Belege je Zeile in out/plausibilitaet_je_fall.csv (2016: REG_2020_HH_Plan_Textfassung S. 57–60; 2020: "
           "REG_2025_Beschluss_HH_Plan_Teil_I S. 72–73; 2025: HH2027_T1 S. 645–658).",
           "P3 Rangfolge: " + ("in allen Jahren eingehalten." if not rang_fehler else "verletzt in " + "; ".join(rang_fehler) + "."),
           "Beobachtung Pflege gegen ambulant (HzE): ein Monat ambulanter Hilfe kostet " + (
               "seit " + str(min(KREUZ)) + " mehr als ein Monat Vollzeitpflege (" + ", ".join(map(str, KREUZ)) + "), vorher weniger. "
               "Der Wechsel fällt mit der neuen Zählweise ab 2021 zusammen; zugleich sanken die ambulanten Fälle (2021: 333, 2025: 265). "
               "Ob weniger, aber intensivere ambulante Hilfen oder die Zählweise den Wert treiben, lässt der Plan offen (Frage)."
               if KREUZ else "in keinem Jahr mehr als ein Monat Vollzeitpflege."), "",
           "## N5 UMA: Grundzahlen gegen gedruckte Kennzahl (Produkt 36332)", "",
           "| Plan | Jahr | Hilfen | Aufwand Hilfen | je Hilfe/Monat [R] | Kennzahl gedruckt (Spalte) | Inobhutnahmen | Aufwand IO | je IO [R] |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for u in uma:
        md.append(f"| {u['plan']} S. {u['seite']} | {u['art']} {u['jahr']} | {de(u['hilfen'])} | {de(u['aufwand_hilfen'])} € | "
                  f"{de(u['je_monat_gerechnet'])} € | {de(u['kennzahl_gedruckt'])} € ({u['kennzahl_jahr']}) | {de(u['inobhutnahmen'])} | "
                  f"{de(u['aufwand_io'])} € | {de(u['je_io_gerechnet'])} € |")
    md += ["", "Ergebnis 2025 Produkt 36332: Erträge 4.846.973,77 €, davon Kostenerstattung des Landes 4.809.851,70 €; Ergebnis "
           "−313.965,27 € (HH2027_T1 S. 650–651).", "",
           "## N6 Externe Vergleichswerte", "",
           "Nicht eingearbeitet. Gesucht: Ausgaben und Fälle je Hilfeart für Sachsen-Anhalt und die Landkreise (Statistisches Landesamt "
           "Sachsen-Anhalt, Statistischer Bericht „Kinder- und Jugendhilfe – Erzieherische Hilfen … Ausgaben“ 2023, Kennung 6K501; "
           "Destatis, Kinder- und Jugendhilfestatistik). Die Hosts statistischebibliothek.de, statistik.sachsen-anhalt.de, destatis.de und "
           "regionalstatistik.de sind aus der Cloud gesperrt (Test 03.12.2026). Weg: Download über Christians Rechner in raw/pdf, dann "
           "Abgleich je Hilfeart (Ausgaben ÷ Hilfen) mit Seitenbeleg.", ""]
    (HIER / "TABELLEN_NORMIERUNG.md").write_text("\n".join(md), encoding="utf-8")

    # ---------------- Block im Bericht
    e = {x["jahr"]: x for x in je_ew}
    bl = ["| Jahr | Einwohner | Zehn Hilfearten je Einwohner | Zuschuss Teilbudget 07 (ohne Querbudgets) je Einwohner |", "|---|---:|---:|---:|"]
    for j in (2016, 2019, 2020, 2023, 2024, 2025, 2026, 2027):
        x = e[j]
        bl.append(f"| {j}{'' if j <= 2025 else ' Plan'} | {de(x['einwohner'])} | {de(x['hilfen_je_ew']) + ' €' if x['hilfen_je_ew'] else '–'} | "
                  f"{de(x['zuschuss07_je_ew']) + ' €' if x['zuschuss07_je_ew'] else '–'} |")
    bl += ["", "| Hilfeart | je Fall 2016 → 2025 | je Jahr 2020–25 | Einstufung |", "|---|---|---:|---|"]
    for x in erg:
        bl.append(f"| {x['hilfeart']} | {de(x['je_fall_2016'])} → {de(x['je_fall_2025'])} € je {x['einheit'] if x['einheit'] == 'Monat' else 'Fall'} | "
                  f"{pz(x['cagr_2020_2025'])} | {x['einstufung']}{' – ' + x['befunde'] if x['befunde'] and x['einstufung'] != 'plausibel' else ''} |")
    bl.append("\n2025 = Ergebnis laut HH 2027 (Vorlage), Jahresabschluss 2025 liegt noch nicht vor. "
              "Tabellen, Prüfregeln und Belege: [TABELLEN_NORMIERUNG.md](TABELLEN_NORMIERUNG.md) N1–N6 [R].")
    p = HIER / "BERICHT.md"
    t = p.read_text(encoding="utf-8")
    t2 = re.sub(r"<!-- NORMIERUNG -->.*?<!-- /NORMIERUNG -->", lambda m: "<!-- NORMIERUNG -->\n" + "\n".join(bl) + "\n<!-- /NORMIERUNG -->",
                t, flags=re.S)
    if t2 != t:
        p.write_text(t2, encoding="utf-8")
    print(f"ok: {len(ew_alle)} Einwohnerwerte ({len(abw)} Abweichungen), {len(erg)} Hilfearten geprüft, {len(rang_fehler)} Rangfehler, "
          f"{len(uma)} UMA-Zeilen")


HR = {}
KREUZ = []
if __name__ == "__main__":
    main()
