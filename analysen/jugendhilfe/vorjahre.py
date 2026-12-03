"""Vorjahre der Jugendhilfe: Hilfearten 2016–2025, Teilbudget 07 2018–2027, Plan-Ist und Planstände (T3, Nachtschicht H10/B8/C2).

Aufruf aus dem Repo-Root:  python3 -I analysen/jugendhilfe/vorjahre.py
(wird von auswertung.py vor zeitreihen.py ausgeführt)

Quellen (nur Bestand im Repo):
  Vorbericht-Tabellen „Entwicklung der Aufwendungen/Fallzahlen“ der Pläne 2020 bis 2026 (je Plan rund vier Ist-Jahre und zwei
  Planjahre), Produktblätter HH 2026 (db/haushalt_2026.sqlite) und die Tabelle „Teilbudget 07 – Jugendamt“ der Vorberichte
  2020 bis 2027 einschließlich der Nachträge 2025 und 2026.
Grundsatz: Jede Zahl wird per regulärem Ausdruck aus dem Seitentext gelesen; die Seite ermittelt das Skript. Ohne Treffer bricht
das Skript ab. Textfassungen und Teilextrakte sind als solche gekennzeichnet (Spalte `fassung`).

Ausgaben (analysen/jugendhilfe/out/):
  vorjahre_hilfearten.csv     alle gelesenen Werte (lang): Hilfeart, Jahr, Art, Fälle, Aufwand, Plan, Planstand, Beleg
  vorjahre_abweichungen.csv   gleiche Hilfeart und gleiches Ist-Jahr, verschiedene Pläne mit abweichendem Wert
  budget07.csv                Teilbudget 07 (Erträge, Aufwendungen, Zuschuss) je Jahr und Plan
  plan_ist_hilfearten.csv     Ansatz im Plan des Jahres gegen Ist (Aufwand und Fälle)
  zerlegung_langfrist.csv     Mengen- und Preiseffekt je Hilfeart über Zeiträume (Ist)
  TABELLEN_VORJAHRE.md        die Tabellen mit Belegen
"""
import csv
import os
import re
import sqlite3
from pathlib import Path

import pdfplumber

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[1]
OUT = HIER / "out"

NUM = r"-?\d[\d.]*(?:,\d+)?"


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def norm(t):
    t = t.replace("\r", "").replace("­", "")
    t = re.sub(r"-\s*\n\s*", "-", t)
    return re.sub(r"\s+", " ", t)


# ------------------------------------------------------------------------------------------------ Quellen
# kurz -> dokument_id, Art, Pfad, Planjahr, Planstand, Fassung
DOK = {
    "HH2020": ("REG_2020_HH_Plan_Textfassung", "txt", "raw/text/2020_HH-Plan_Textfassung.txt", 2020,
               "Stand ungeklärt (Register: Entwurf, Manifest: Beschluss)", "Textfassung; Seite = Teil I"),
    "HH2021E": ("REG_2021_Entwurf_HH_Plan_Textfassung", "txt", "raw/text/2021_Entwurf_HH-Plan_Textfassung.txt", 2021, "Entwurf", "Textfassung"),
    "HH2022": ("raw/text/2022_plan.txt (Teilextrakt)", "txt", "raw/text/2022_plan.txt", 2022, "Stand nicht angegeben", "Teilextrakt"),
    "HH2023": ("raw/text/2023_plan.txt (Teilextrakt)", "txt", "raw/text/2023_plan.txt", 2023, "Stand nicht angegeben", "Teilextrakt"),
    "HH2024K": ("REG_2024_Beschluss_HH_Plan_Kurzfassung", "pdf", "raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf", 2024, "Beschluss", "PDF (Kurzfassung)"),
    "HH2025": ("REG_2025_Beschluss_HH_Plan_Teil_I", "pdf", "raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf", 2025, "Beschluss", "PDF"),
    "HH2025NT": ("REG_2025_NT1_HH_Plan_Lesefassung", "pdf", "raw/pdf/2025_NT1_HH-Plan_Lesefassung.pdf", 2025, "Nachtrag 1", "PDF"),
    "HH2026": ("HH2026_T1", "db", ("db/haushalt_2026.sqlite", "HH2026_T1"), 2026, "Beschluss", "PDF (DB)"),
    "HH2026NT": ("HH2026_NT1", "db", ("db/haushalt_2026.sqlite", "HH2026_NT1"), 2026, "Nachtrag 1", "PDF (DB)"),
    "HH2027": ("HH2027_T1", "db", ("db/haushalt.sqlite", "HH2027_T1"), 2027, "Vorlage", "PDF (DB)"),
}
# nur diese Seiten werden gelesen (PDF-Seite bzw. gedruckte Seitenzahl der Textfassung)
SEITEN = {"HH2020": range(50, 62), "HH2021E": range(58, 70), "HH2022": range(57, 70), "HH2023": range(56, 68),
          "HH2024K": range(61, 73), "HH2025": range(63, 76), "HH2025NT": range(10, 15), "HH2026": range(67, 80),
          "HH2026NT": range(10, 15), "HH2027": range(72, 82)}

_CACHE = {}


def seiten(kurz):
    if kurz in _CACHE:
        return _CACHE[kurz]
    _, art, q, *_ = DOK[kurz]
    want = set(SEITEN[kurz])
    s = {}
    if art == "pdf":
        with pdfplumber.open(ROOT / q) as p:
            for nr in want:
                if nr <= len(p.pages):
                    s[nr] = norm(p.pages[nr - 1].extract_text() or "")
    elif art == "txt":
        # Textfassung: die Seitenzahl steht als eigene Zeile am Seitenende. HH 2020: Teil I und Teil II zählen je ab 1;
        # gelesen wird das erste nicht leere Vorkommen einer Seitenzahl (Teil I, Vorbericht).
        zeilen = (ROOT / q).read_text(encoding="utf-8", errors="replace").replace("\r", "").split("\n")
        puffer = []
        for z in zeilen:
            if re.fullmatch(r"\s*\d{1,3}\s*", z):
                nr = int(z)
                if nr in want and len(s.get(nr, "")) < 50:
                    s[nr] = norm("\n".join(puffer))
                puffer = []
            else:
                puffer.append(z)
    else:
        db, dok = q
        con = sqlite3.connect(f"file:{ROOT / db}?mode=ro", uri=True)
        s = {nr: norm(t) for nr, t in con.execute("SELECT seite, text FROM seite WHERE dokument_id = ?", (dok,)) if nr in want}
    _CACHE[kurz] = s
    return s


# ------------------------------------------------------------------------------------------------ Hilfearten (Vorbericht)
# Spalten je Plan: (Jahr, Art, gedruckter Spaltenkopf). „Plan“ des Vorjahres = Ansatz, wie ihn der Folgeplan ausweist.
I, A = "Ist", "Ansatz"
SPALTEN = {
    "HH2020": [(2016, I, "Ist 2016"), (2017, I, "Ist 2017"), (2018, I, "Ist 2018"), (2019, A, "Plan 2019"), (2020, A, "Plan 2020")],
    "HH2021E": [(2017, I, "Ist 2017"), (2018, I, "Ist 2018"), (2019, I, "Ist 2019"), (2020, A, "Nachtrag 2020"), (2021, A, "Plan 2021")],
    "HH2022": [(2017, I, "Ergebnis 2017"), (2018, I, "Ergebnis 2018"), (2019, I, "Ergebnis 2019"), (2020, I, "Ergebnis 2020"),
               (2021, A, "Plan 2021"), (2022, A, "Plan 2022")],
    "HH2023": [(2018, I, "Ergebnis 2018"), (2019, I, "Ergebnis 2019"), (2020, I, "Ergebnis 2020"), (2021, I, "Ergebnis 2021"),
               (2022, A, "Plan 2022"), (2023, A, "Plan 2023")],
    "HH2024K": [(2019, I, "Ergebnis 2019"), (2020, I, "Ergebnis 2020"), (2021, I, "Ergebnis 2021"), (2022, I, "Ergebnis 2022"),
                (2023, A, "Plan 2023"), (2024, A, "Plan 2024")],
    "HH2025": [(2020, I, "Ergebnis 2020"), (2021, I, "Ergebnis 2021"), (2022, I, "Ergebnis 2022"), (2023, I, "Ergebnis 2023"),
               (2024, A, "Plan 2024"), (2025, A, "Plan 2025")],
}
GRUPPEN = {"HzE": "Erziehung", "JV": "Volljährige", "IO": "Inobhutnahme", "EGH": "Eingliederungshilfe"}
ZEILEN = {  # Gruppe -> [(Kürzel, Zeilenname Aufwand, Zeilenname Fallbestand)]
    "HzE": [("HzE-amb", "ambulante Hilfen", "ambulante Hilfen"), ("HzE-stat", "stationäre Hilfe", "stationäre Hilfen"),
            ("HzE-pfl", "Pflegekinder", "Pflegekinder")],
    "JV": [("JV-amb", "ambulante Hilfen", "ambulante Hilfen"), ("JV-stat", "stationäre Hilfe", "stationäre Hilfen"),
           ("JV-pfl", "Pflegekinder", "Pflegekinder")],
    "IO": [("IO-einr", "im Heim", "im Heim"), ("IO-pfl", "in Pflegefamilien", "in Pflegefamilien")],
    "EGH": [("EGH-amb", "ambulante Hilfen", "ambulante Hilfen"), ("EGH-stat", "stationäre Hilfe", "stationäre Hilfen")],
}
NAMEN = {"HzE-amb": "HzE ambulant", "HzE-stat": "HzE stationär", "HzE-pfl": "Vollzeitpflege Minderjährige", "JV-amb": "Junge Volljährige ambulant",
         "JV-stat": "Junge Volljährige stationär", "JV-pfl": "Junge Volljährige Vollzeitpflege", "IO-einr": "Inobhutnahmen Einrichtung",
         "IO-pfl": "Inobhutnahmen Pflegefamilie", "EGH-amb": "Eingliederungshilfe ambulant", "EGH-stat": "Eingliederungshilfe stationär",
         "UMA-hilfe": "UMA Hilfen", "UMA-io": "UMA Inobhutnahmen", "UVG": "Unterhaltsvorschuss", "Kita-EB": "Kita-Elternbeiträge"}
KERN = list(NAMEN)[:10]  # Hilfearten mit Vorbericht-Tabelle 2016 ff.


def tabellen(kurz):
    """Zerlegt die Seiten in Tabellen: Abschnitt ab „TEUR“ bis zum nächsten „TEUR“; Gruppe = nächstgelegenes Stichwort davor."""
    for s, t in sorted(seiten(kurz).items()):
        starts = [m.start() for m in re.finditer(r"TEUR", t) if re.match(r"TEUR.{0,120}?(ambulante Hilfen|im Heim) " + NUM, t[m.start():], re.S)]
        for i, st in enumerate(starts):
            vor = t[max(0, st - 160):st]
            pos = {g: vor.rfind(w) for g, w in GRUPPEN.items()}
            g = max(pos, key=pos.get)
            if pos[g] < 0:
                raise SystemExit(f"{kurz} S. {s}: Tabellengruppe nicht erkennbar")
            yield s, g, t[st:starts[i + 1] if i + 1 < len(starts) else len(t)]


def lies_vorberichte():
    werte = []
    for kurz, sp in SPALTEN.items():
        n = len(sp)
        gefunden = set()
        for s, g, seg in tabellen(kurz):
            for k, la, lf in ZEILEN[g]:
                m = re.search(rf"{la} ((?:{NUM} ){{{n - 1}}}{NUM}) Fallbestand {lf} ((?:{NUM} ?){{{n}}})", seg)
                if not m:
                    continue
                a, f = m.group(1).split(), m.group(2).split()
                gefunden.add(k)
                for (j, art, kopf), av, fv in zip(sp, a, f):
                    werte.append(dict(kuerzel=k, jahr=j, art=art, spalte=kopf, fallzahl=zahl(fv), aufwand_eur=round(zahl(av) * 1000, 2),
                                      quelle="Vorbericht", kurz=kurz, seite=s, roh=f"{av} TEUR / {fv} Fälle"))
        fehlt = set(KERN) - gefunden
        if fehlt:
            raise SystemExit(f"{kurz}: Hilfearten nicht gefunden: {sorted(fehlt)}")
    # HH 2026: nur Hilfen zur Erziehung im Vorbericht (S. 78), Beträge in EUR
    sp = [(2023, I, "Ist 2023"), (2024, I, "Ist 2024"), (2025, A, "Planansatz 2025"), (2026, A, "Planansatz 2026")]
    for s, t in seiten("HH2026").items():
        i = t.find("Hilfen zur Erziehung - minderjährige")
        if i < 0:
            continue
        for k, la in (("HzE-amb", "ambulante Hilfen"), ("HzE-stat", "stationäre Hilfe"), ("HzE-pfl", "Pflegekinder")):
            m = re.search(rf"{la} Erträge (?:{NUM} € ){{4}}Aufwendungen ((?:{NUM} € ){{4}})Fallbestand ø ((?:{NUM} ?){{4}})", t[i:])
            if not m:
                raise SystemExit(f"HH2026 S. {s}: {k} nicht gefunden")
            a = [x for x in m.group(1).split() if x != "€"]
            for (j, art, kopf), av, fv in zip(sp, a, m.group(2).split()):
                werte.append(dict(kuerzel=k, jahr=j, art=art, spalte=kopf, fallzahl=zahl(fv), aufwand_eur=zahl(av), quelle="Vorbericht",
                                  kurz="HH2026", seite=s, roh=f"{av} € / {fv} Fälle"))
    return werte


# Produktblätter HH 2026 (gleiche Kennzahlnamen wie HH 2027, vgl. auswertung.py HILFEARTEN)
PB = {
    "HzE-amb": ("36331", "Ambulante Hilfen zur Erziehung", "Aufwendungen - Ambulante Hilfen zur Erziehung"),
    "HzE-stat": ("36331", "Sationäre Hilfen zur Erziehung", "Aufwendungen - Stationäre Hilfen zur Erziehung"),
    "HzE-pfl": ("36331", "Pflegkinder - minderjährig", "Aufwendungen - Pflegekinder - minderjährig"),
    "JV-amb": ("36341", "Ambulante Hilfen für junge Volljährige", "Aufwendungen - Ambulante Hilfen für junge Volljährige"),
    "JV-stat": ("36341", "Sationäre Hilfen für junge Volljährige", "Aufwendungen - Stationäre Hilfen für junge Volljährige"),
    "JV-pfl": ("36341", "Pflegkinder - volljährig", "Aufwendungen - Pflegekinder - volljährig"),
    "IO-einr": ("36342", "Inobhutnahmen in Einrichtungen", "Aufwendungen - Inobhutnahmen in Einrichtungen"),
    "IO-pfl": ("36342", "Inobhutnahmen in Pflegefamilien", "Aufwendungen - Inobhutnahmen in Pflegefamilien"),
    "EGH-amb": ("36343", "Ambulante Eingliederungshilfen", "Aufwendungen - Ambulante Eingliederungshilfe"),
    "EGH-stat": ("36343", "Sationäre Eingliederungshilfen", "Aufwendungen - Stationäre Eingliederungshilfen"),
    "UMA-hilfe": ("36332", "Hilfen UMA - gesamt", "Aufwendungen - Hilfen UMA - gesamt"),
    "UMA-io": ("36332", "Inobhutnahmen UMA", "Aufwendungen - Inobhutnahmen UMA"),
    "UVG": ("34111", "Zahlfälle", "Aufwendungen für Unter- haltsvorschussleistungen"),
    "Kita-EB": ("36111", "Kinder, für die eine Erstattung von Elternbeiträgen erfolgt (Jahresdurchschnitt)", "Summe Erstattung Elternbeitrag"),
}


def lies_produktblaetter_2026():
    con = sqlite3.connect(f"file:{ROOT / 'db/haushalt_2026.sqlite'}?mode=ro", uri=True)
    werte = []
    for k, (nr, kf, ka) in PB.items():
        q = "SELECT jahr, art, wert, seite FROM kennzahl WHERE dokument_id = 'HH2026_T1' AND produkt_nr = ? AND kennzahl = ?"
        F = {j: (w, s, a) for j, a, w, s in con.execute(q, (nr, kf))}
        Aw = {j: (w, s, a) for j, a, w, s in con.execute(q, (nr, ka))}
        if not F or not Aw:
            raise SystemExit(f"HH2026 Produktblatt {k}: Kennzahl fehlt")
        for j in sorted(set(F) & set(Aw)):
            f, a = F[j][0], abs(Aw[j][0])
            if k == "UVG":
                f = f / 12  # Zahlfälle insgesamt ÷ 12 = Monatsdurchschnitt (wie zeitreihen.py)
            art = "Ist" if F[j][2] == "Ergebnis" else ("Ansatz" if j <= 2026 else "Finanzplanung")
            werte.append(dict(kuerzel=k, jahr=j, art=art, spalte=f"{F[j][2]} {j}", fallzahl=f, aufwand_eur=a, quelle="Produktblatt",
                              kurz="HH2026", seite="/".join(sorted({str(F[j][1]), str(Aw[j][1])})), roh=""))
    return werte


# ------------------------------------------------------------------------------------------------ Teilbudget 07
BUDGET = [  # (Plan, Spalten (Jahr, Art, Kopf))
    ("HH2020", [(2018, I, "Ergebnis 2018"), (2019, A, "Plan 2019"), (2020, A, "Plan 2020")]),
    ("HH2021E", [(2019, I, "Ergebnis 2019"), (2020, "Nachtrag", "Nachtrag 2020"), (2021, A, "Plan 2021")]),
    ("HH2022", [(2020, I, "Ergebnis 2020"), (2021, A, "Plan 2021"), (2022, A, "Plan 2022")]),
    ("HH2023", [(2021, I, "Ergebnis 2021"), (2022, A, "Plan 2022"), (2023, A, "Plan 2023")]),
    ("HH2024K", [(2022, I, "Ergebnis 2022"), (2023, A, "Plan 2023"), (2024, A, "Plan 2024")]),
    ("HH2025", [(2023, I, "Ergebnis 2023"), (2024, A, "Plan 2024"), (2025, A, "Plan 2025")]),
    ("HH2025NT", [(2025, A, "Plan 2025"), (2025, "Nachtrag", "Nachtrag 2025"), (None, None, "Veränderung")]),
    ("HH2026", [(2024, I, "Ergebnis 2024"), (2025, A, "Plan 2025"), (2026, A, "Plan 2026")]),
    ("HH2026NT", [(2026, A, "Plan 2026"), (2026, "Nachtrag", "Plan neu 2026"), (None, None, "Nachtrag")]),
    ("HH2027", [(2025, I, "Ergebnis 2025"), (2026, A, "Plan 2026"), (2027, A, "Plan 2027")]),
]


def lies_budget07():
    werte = []
    for kurz, sp in BUDGET:
        n = len(sp)
        treffer = None
        for s, t in sorted(seiten(kurz).items()):
            if kurz == "HH2020":  # HH 2020 druckt nur den Saldo („Teilabschluss“)
                m = re.search(rf"Teilbudget 7 – Jugend EUR .{{0,60}}?Teilabschluss ((?:{NUM} ){{{n - 1}}}{NUM})", t)
                if m:
                    treffer = (s, None, None, m.group(1).split())
            else:
                m = re.search(rf"[Bb]udget 0?7 [-–] Jugend.{{0,120}}?Erträge ((?:{NUM} ){{{n}}})Aufwendungen ((?:{NUM} ){{{n}}})"
                              rf"Budget - Zuschuss/Überschuss ((?:{NUM} ?){{{n}}})", t)
                if m:
                    treffer = (s, m.group(1).split(), m.group(2).split(), m.group(3).split())
            if treffer:
                break
        if not treffer:
            raise SystemExit(f"Teilbudget 07 in {kurz} nicht gefunden")
        s, e, a, z = treffer
        for i, (j, art, kopf) in enumerate(sp):
            if kurz in ("HH2025NT", "HH2026NT") and i != 1:
                continue  # Spalte „Plan“ wiederholt nur den Beschluss, die dritte ist die Veränderung
            werte.append(dict(jahr=j, art=art, spalte=kopf, ertraege=zahl(e[i]) if e else None, aufwendungen=zahl(a[i]) if a else None,
                              zuschuss=-zahl(z[i]), kurz=kurz, seite=s))
    return werte


# ------------------------------------------------------------------------------------------------ Kita: Landkreiszuweisung § 12a KiFöG
KIFOEG = [  # (Plan, Regex, Spalten)
    ("HH2022", r"Landkreiszuweisung KiFöG § 12 ((?:{N} ){{7}})prozentuale",
     [(2017, I), (2018, I), (2019, I), (2020, I), (2021, A), (2021, "Stand 31.05."), (2022, A)]),
    ("HH2023", r"Landkreiszuweisung 12 KiFöG § ((?:{N} ){{7}})Landeszuweisung",
     [(2018, I), (2019, I), (2020, I), (2021, I), (2022, A), (2023, A), (2024, A)]),
    ("HH2025", r"Landkreiszuweisung § 12a KiFöG ((?:{N} ){{8}})in EUR",
     [(2021, I), (2022, I), (2023, I), (2024, "Stand 30.10."), (2025, A), (2026, "Finanzplanung"), (2027, "Finanzplanung"), (2028, "Finanzplanung")]),
    ("HH2026", r"Landkreiszuweisung § 12a KiFöG ((?:{N} ){{5}})in EUR", [(2022, I), (2023, I), (2024, I), (2025, A), (2026, A)]),
]
KITA_KONTEN = ("531207", "531700", "531809")  # Zuweisungen/Zuschüsse an Träger der Kitas (Land und Kreis zusammen)


def lies_kifoeg():
    werte = []
    for kurz, rx, sp in KIFOEG:
        rx = rx.format(N=NUM)
        tr = [(s, re.search(rx, t)) for s, t in sorted(seiten(kurz).items())]
        tr = [(s, m) for s, m in tr if m]
        if not tr:
            raise SystemExit(f"Landkreiszuweisung § 12a KiFöG in {kurz} nicht gefunden")
        s, m = tr[0]
        for (j, art), v in zip(sp, m.group(1).split()):
            werte.append(dict(jahr=j, art=art, betrag=zahl(v), kurz=kurz, seite=s))
    # Ansätze aus den Konten [R]: Auszahlungen an die Träger (531207, 531700, 531809) minus Landeszuweisung (414107)
    for kurz, db, pj in (("HH2026", "db/haushalt_2026.sqlite", 2026), ("HH2027", "db/haushalt.sqlite", 2027)):
        con = sqlite3.connect(f"file:{ROOT / db}?mode=ro", uri=True)
        d = {}
        for k, j, art, b, s in con.execute("SELECT sachkonto, jahr, art, betrag_eur, seite FROM wert WHERE produkt_nr = '36111' AND planjahr = ? "
                                           "AND sachkonto IN ('414107', '531207', '531700', '531809')", (pj,)):
            d.setdefault((j, art), {})[k] = (b, s)
        for (j, art), x in sorted(d.items()):
            if art == "Ergebnis" or len(x) < 4:
                continue
            b = sum(x[k][0] for k in KITA_KONTEN) - x["414107"][0]
            werte.append(dict(jahr=j, art=art + " [R] Konten", betrag=round(b, 2), kurz=kurz,
                              seite="/".join(sorted({str(v[1]) for v in x.values()}))))
    return werte


# ------------------------------------------------------------------------------------------------ Grafik Plan und Ist
FARBE = dict(gut="#0072b2", schlecht="#c84f00", gut_d="#56b4e9", schlecht_d="#f08a3c")


def svg_feld(titel, ist, ansatz, x0, w, h, jahre):
    """ist/ansatz: {jahr: (wert, tooltip)}. Linie = Ist, hohle Punkte = Ansatz im Plan des Jahres, Verbindung gefärbt."""
    import math
    pl, pr, pt, pb = 8, 8, 34, 30
    pw, ph = w - pl - pr, h - pt - pb
    roh = max(v for v, _ in list(ist.values()) + list(ansatz.values()))
    e = 10 ** math.floor(math.log10(roh / 2))
    step = next(m * e for m in (1, 2, 2.5, 5, 10) if m * e >= roh / 2.5)
    ticks = [step * i for i in range(1, int(roh / step) + 1)]
    vmax = max(roh * 1.15, ticks[-1] * 1.05)
    X = lambda j: x0 + pl + (jahre.index(j) + 0.5) * pw / len(jahre)
    Y = lambda v: pt + ph - v / vmax * ph
    o = [f'<text class="t" x="{x0 + pl}" y="16">{titel}</text>']
    for tv in ticks:
        o.append(f'<line class="g" x1="{x0 + pl}" x2="{x0 + pl + pw}" y1="{Y(tv):.1f}" y2="{Y(tv):.1f}"/>')
        o.append(f'<text class="s" x="{x0 + pl + pw}" y="{Y(tv) - 3:.1f}" text-anchor="end">{de(tv, 0)}</text>')
    o.append(f'<line class="b" x1="{x0 + pl}" x2="{x0 + pl + pw}" y1="{pt + ph}" y2="{pt + ph}"/>')
    for j in jahre:
        if j in ist and j in ansatz:
            cls = "schlecht" if ist[j][0] > ansatz[j][0] else "gut"
            o.append(f'<line class="v {cls}" x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(ansatz[j][0]):.1f}" y2="{Y(ist[j][0]):.1f}"/>')
    js = sorted(ist)
    o.append('<polyline class="li" points="' + " ".join(f"{X(j):.1f},{Y(ist[j][0]):.1f}" for j in js) + '"/>')
    for j, (v, tip) in sorted(ansatz.items()):
        o.append(f'<circle class="pp" cx="{X(j):.1f}" cy="{Y(v):.1f}" r="4"><title>{tip}</title></circle>')
    for j, (v, tip) in sorted(ist.items()):
        o.append(f'<circle class="pi" cx="{X(j):.1f}" cy="{Y(v):.1f}" r="3.5"><title>{tip}</title></circle>')
    for j in (js[0], js[-1]):
        o.append(f'<text class="v" x="{X(j):.1f}" y="{Y(ist[j][0]) - 9:.1f}" text-anchor="middle">{de(ist[j][0], 1)}</text>')
    j = max(ansatz)
    o.append(f'<text class="v" x="{X(j):.1f}" y="{Y(ansatz[j][0]) - 9:.1f}" text-anchor="middle">{de(ansatz[j][0], 1)}</text>')
    for j in jahre:
        o.append(f'<text class="s" x="{X(j):.1f}" y="{pt + ph + 15}" text-anchor="middle">{str(j)[2:] if len(jahre) > 10 else j}</text>')
    return "\n".join(o)


def svg_plan_ist(links, rechts):
    w, h, gap = 400, 200, 24
    W, H = 2 * w + gap, h + 46
    leg = (f'<g transform="translate(8,{h + 14})"><line class="li" x1="0" x2="22" y1="0" y2="0"/><circle class="pi" cx="11" cy="0" r="3.5"/>'
           f'<text class="s" x="27" y="4">Ist</text><circle class="pp" cx="70" cy="0" r="4"/><text class="s" x="78" y="4">Ansatz im Plan des Jahres</text>'
           f'<line class="v schlecht" x1="230" x2="230" y1="-6" y2="6"/><text class="s" x="236" y="4">Ist über Ansatz (ungünstig)</text>'
           f'<line class="v gut" x1="400" x2="400" y1="-6" y2="6"/><text class="s" x="406" y="4">Ist unter Ansatz (günstig)</text>'
           f'<text class="s" x="0" y="20">Mio. EUR; Jahre als zweistellige Zahl. Sicht des Kreishaushalts, kein Urteil über den Hilfebedarf.</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Jugendhilfe: Ansatz und Ist">
<title>Jugendhilfe: Ansatz im Plan des Jahres und Ist</title>
<style>
svg{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}}
.bg{{fill:#ffffff}} .t{{font-size:13px;font-weight:600;fill:#17211f}} .v{{font-size:11px;fill:#17211f}} .s{{font-size:10.5px;fill:#5b6b67}}
.g{{stroke:#e3e9e7;stroke-width:1}} .b{{stroke:#b9c4c1;stroke-width:1}} .li{{fill:none;stroke:#17211f;stroke-width:2}}
line.v{{stroke-width:3}} .gut{{stroke:{FARBE["gut"]}}} .schlecht{{stroke:{FARBE["schlecht"]};stroke-dasharray:4 2}}
.pi{{fill:#17211f;stroke:#ffffff;stroke-width:1.5}} .pp{{fill:#ffffff;stroke:#17211f;stroke-width:1.6}}
@media (prefers-color-scheme: dark){{
.bg{{fill:#18211f}} .t,.v{{fill:#e4ece9}} .s{{fill:#97a8a3}} .g{{stroke:#2c3a37}} .b{{stroke:#3d4c48}} .li{{stroke:#e4ece9}}
.gut{{stroke:{FARBE["gut_d"]}}} .schlecht{{stroke:{FARBE["schlecht_d"]}}} .pi{{fill:#e4ece9;stroke:#18211f}} .pp{{fill:#18211f;stroke:#e4ece9}}}}
</style>
<rect class="bg" width="{W}" height="{H}" rx="6"/>
{svg_feld(*links[:3], 0, w, h, links[3])}
{svg_feld(*rechts[:3], w + gap, w, h, rechts[3])}
{leg}
</svg>
'''


def schreibe_bloecke(bloecke):
    """Ersetzt in BERICHT.md die Blöcke zwischen <!-- VORJAHRE:<name> --> und <!-- /VORJAHRE -->."""
    p = HIER / "BERICHT.md"
    t = p.read_text(encoding="utf-8")

    def ers(m):
        if m.group(1) not in bloecke:
            raise SystemExit(f"BERICHT.md: unbekannter Block {m.group(1)}")
        return f"<!-- VORJAHRE:{m.group(1)} -->\n{bloecke[m.group(1)]}\n<!-- /VORJAHRE -->"

    t2 = re.sub(r"<!-- VORJAHRE:([\w-]+) -->.*?<!-- /VORJAHRE -->", ers, t, flags=re.S)
    if t2 != t:
        p.write_text(t2, encoding="utf-8")


# ------------------------------------------------------------------------------------------------ Auswertung
def de(x, nk=0):
    if x is None:
        return ""
    s = f"{abs(x):,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" if x < 0 and s.strip("0,.") else "") + s


def pz(p):
    if p is None:
        return ""
    return ("±" if round(abs(p)) == 0 else "+" if p > 0 else "−") + de(abs(p), 0) + " %"


def beleg(z):
    return f"{DOK[z['kurz']][0]} S. {z['seite']}"


def ist_reihe(werte):
    """Ist je Hilfeart und Jahr: aus dem jüngsten Plan, der das Jahr als Ist ausweist (wie zeitreihen.py)."""
    best = {}
    for z in werte:
        if z["art"] != "Ist":
            continue
        key = (z["kuerzel"], z["jahr"])
        rang = (-DOK[z["kurz"]][3], 0 if z["quelle"] == "Produktblatt" else 1)
        if key not in best or rang < best[key][0]:
            best[key] = (rang, z)
    return {k: v[1] for k, v in best.items()}


def ist_2027():
    """Ist 2023/2024 (Vorbericht S. 74, 76, 81) und Ergebnis 2025 (Produktblätter) aus HH 2027, gelesen wie in zeitreihen.py."""
    import runpy
    zr = runpy.run_path(str(HIER / "zeitreihen.py"), run_name="zeitreihen_lib")
    con = sqlite3.connect(f"file:{ROOT / 'db/haushalt.sqlite'}?mode=ro", uri=True)
    werte = []
    for r in zr["lade_zeilen"](con):
        if r["planjahr_quelle"] == 2027 and r["art"] in ("Ist", "Ergebnis") and r["kuerzel"] in NAMEN:
            werte.append(dict(kuerzel=r["kuerzel"], jahr=r["jahr"], art="Ist", spalte=f"{r['art']} {r['jahr']}", fallzahl=r["fallzahl"],
                              aufwand_eur=r["aufwand_eur"], quelle=r["quelle"], kurz="HH2027", seite=r["seite"], roh=""))
    return werte


def ansatz_2027():
    """Ansatz 2026/2027 aus HH 2027 (Produktblätter) für den Planstandsvergleich."""
    p = OUT / "hilfearten.csv"
    werte = []
    for r in csv.DictReader(open(p, encoding="utf-8")):
        if r["art"] == "Ansatz" and r["kuerzel"] in NAMEN:
            f = float(r["fallzahl"])
            werte.append(dict(kuerzel=r["kuerzel"], jahr=int(r["jahr"]), art="Ansatz", spalte=f"Ansatz {r['jahr']}",
                              fallzahl=f / 12 if r["kuerzel"] == "UVG" else f, aufwand_eur=float(r["aufwand_eur"]),
                              quelle="Produktblatt", kurz="HH2027", seite=r["seiten"], roh=""))
    return werte


def zerlege(f0, a0, f1, a1):
    k0, k1 = a0 / f0, a1 / f1
    menge = (f1 - f0) * (k0 + k1) / 2
    preis = (k1 - k0) * (f0 + f1) / 2
    return menge, preis


def main():
    vb = lies_vorberichte()
    pb = lies_produktblaetter_2026()
    b07 = lies_budget07()
    kif = lies_kifoeg()
    hh27 = ist_2027()
    an27 = ansatz_2027()
    alle = vb + pb
    ist = ist_reihe(alle + hh27)

    # --- CSV Rohwerte
    kopf = ["kuerzel", "hilfeart", "jahr", "art", "spalte", "fallzahl", "aufwand_eur", "aufwand_je_fall_eur", "einheit_je_fall", "planjahr_quelle",
            "planstand", "fassung", "quelle", "dokument_id", "seite", "gedruckt"]
    jahr_div = lambda k: 1 if k in ("IO-einr", "IO-pfl", "UMA-io", "UVG", "Kita-EB") else 12
    with open(OUT / "vorjahre_hilfearten.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kopf)
        for z in sorted(alle, key=lambda z: (list(NAMEN).index(z["kuerzel"]), z["jahr"], DOK[z["kurz"]][3], z["quelle"])):
            d = DOK[z["kurz"]]
            jf = z["aufwand_eur"] / z["fallzahl"] / jahr_div(z["kuerzel"]) if z["fallzahl"] else None
            w.writerow([z["kuerzel"], NAMEN[z["kuerzel"]], z["jahr"], z["art"], z["spalte"], round(z["fallzahl"], 4), z["aufwand_eur"],
                        None if jf is None else round(jf, 2), "Inobhutnahme" if z["kuerzel"] in ("IO-einr", "IO-pfl", "UMA-io") else
                        ("Jahr" if z["kuerzel"] in ("UVG", "Kita-EB") else "Monat"), d[3], d[4], d[5], z["quelle"], d[0], z["seite"], z["roh"]])

    # --- Abweichungen gleicher Ist-Jahre zwischen Plänen
    abw = []
    gruppen = {}
    for z in alle + hh27:
        if z["art"] == "Ist":
            gruppen.setdefault((z["kuerzel"], z["jahr"]), []).append(z)
    for (k, j), L in sorted(gruppen.items(), key=lambda x: (list(NAMEN).index(x[0][0]), x[0][1])):
        haupt = ist[(k, j)]
        for z in L:
            if z is haupt:
                continue
            da = (z["aufwand_eur"] - haupt["aufwand_eur"]) / haupt["aufwand_eur"] * 100 if haupt["aufwand_eur"] else 0
            df = (z["fallzahl"] - haupt["fallzahl"]) / haupt["fallzahl"] * 100 if haupt["fallzahl"] else 0
            if abs(da) >= 0.1 or abs(df) >= 0.1:
                abw.append(dict(kuerzel=k, jahr=j, haupt=haupt, z=z, da=da, df=df))
    with open(OUT / "vorjahre_abweichungen.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kuerzel", "jahr", "aufwand_hauptreihe_eur", "fallzahl_hauptreihe", "beleg_hauptreihe", "aufwand_andere_eur",
                    "fallzahl_andere", "beleg_andere", "abw_aufwand_prozent", "abw_fallzahl_prozent"])
        for x in abw:
            w.writerow([x["kuerzel"], x["jahr"], x["haupt"]["aufwand_eur"], x["haupt"]["fallzahl"], beleg(x["haupt"]), x["z"]["aufwand_eur"],
                        x["z"]["fallzahl"], beleg(x["z"]), round(x["da"], 1), round(x["df"], 1)])

    # --- Teilbudget 07
    with open(OUT / "budget07.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["jahr", "art", "spalte", "ertraege_eur", "aufwendungen_eur", "zuschuss_eur", "planjahr_quelle", "planstand", "fassung",
                    "dokument_id", "seite"])
        for z in sorted(b07, key=lambda z: (z["jahr"], DOK[z["kurz"]][3], z["art"] != "Ansatz")):
            d = DOK[z["kurz"]]
            w.writerow([z["jahr"], z["art"], z["spalte"], z["ertraege"], z["aufwendungen"], z["zuschuss"], d[3], d[4], d[5], d[0], z["seite"]])

    with open(OUT / "kita_landkreiszuweisung.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["jahr", "art", "betrag_eur", "planjahr_quelle", "planstand", "fassung", "dokument_id", "seite"])
        for z in sorted(kif, key=lambda z: (z["jahr"], DOK[z["kurz"]][3])):
            d = DOK[z["kurz"]]
            w.writerow([z["jahr"], z["art"], z["betrag"], d[3], d[4], d[5], d[0], z["seite"]])

    # --- Plan-Ist je Hilfeart: Ansatz aus dem Plan des Jahres
    eigen = {}
    for z in alle + an27:
        if z["art"] == "Ansatz" and DOK[z["kurz"]][3] == z["jahr"]:
            if (z["kuerzel"], z["jahr"]) not in eigen or z["quelle"] == "Vorbericht":
                eigen[(z["kuerzel"], z["jahr"])] = z
    # Ansatz 2019 nur aus dem Folgeplan HH 2020 („Plan 2019“)
    for z in vb:
        if z["kurz"] == "HH2020" and z["jahr"] == 2019:
            eigen.setdefault((z["kuerzel"], 2019), z)
    plan_ist = []
    for (k, j), p in sorted(eigen.items(), key=lambda x: (list(NAMEN).index(x[0][0]), x[0][1])):
        if (k, j) in ist:
            i_ = ist[(k, j)]
            plan_ist.append(dict(kuerzel=k, jahr=j, p=p, i=i_, da=(i_["aufwand_eur"] - p["aufwand_eur"]) / p["aufwand_eur"] * 100,
                                 df=(i_["fallzahl"] - p["fallzahl"]) / p["fallzahl"] * 100))
    with open(OUT / "plan_ist_hilfearten.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kuerzel", "jahr", "ansatz_aufwand_eur", "ansatz_fallzahl", "beleg_ansatz", "planstand_ansatz", "ist_aufwand_eur",
                    "ist_fallzahl", "beleg_ist", "abw_aufwand_prozent", "abw_fallzahl_prozent"])
        for x in plan_ist:
            w.writerow([x["kuerzel"], x["jahr"], x["p"]["aufwand_eur"], round(x["p"]["fallzahl"], 4), beleg(x["p"]) + f" ({x['p']['spalte']})",
                        DOK[x["p"]["kurz"]][4], x["i"]["aufwand_eur"], round(x["i"]["fallzahl"], 4), beleg(x["i"]), round(x["da"], 1),
                        round(x["df"], 1)])

    # --- Langfristige Zerlegung (Ist)
    zeitraeume = [(2016, 2020), (2020, 2025), (2016, 2025)]
    zer = []
    for k in KERN:
        for a, b in zeitraeume:
            if (k, a) in ist and (k, b) in ist:
                z0, z1 = ist[(k, a)], ist[(k, b)]
                m, p = zerlege(z0["fallzahl"], z0["aufwand_eur"], z1["fallzahl"], z1["aufwand_eur"])
                zer.append(dict(kuerzel=k, von=a, bis=b, z0=z0, z1=z1, menge=m, preis=p))
    with open(OUT / "zerlegung_langfrist.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kuerzel", "von", "bis", "fallzahl_von", "fallzahl_bis", "aufwand_von_eur", "aufwand_bis_eur", "aenderung_eur",
                    "mengeneffekt_eur", "preiseffekt_eur", "beleg_von", "beleg_bis"])
        for x in zer:
            w.writerow([x["kuerzel"], x["von"], x["bis"], x["z0"]["fallzahl"], x["z1"]["fallzahl"], x["z0"]["aufwand_eur"], x["z1"]["aufwand_eur"],
                        round(x["z1"]["aufwand_eur"] - x["z0"]["aufwand_eur"], 2), round(x["menge"], 2), round(x["preis"], 2),
                        beleg(x["z0"]), beleg(x["z1"])])

    # --- Markdown
    summe_pi, spur, vb_pb = [], [], []
    md = ["# Jugendhilfe – Vorjahre, Plan-Ist und Planstände (Tabellen)", "",
          "> Erzeugt von `vorjahre.py` (T3). Nicht von Hand ändern. Beträge in TEUR, wenn nicht anders angegeben. „S.“ = PDF-Seite, bei",
          "> Textfassungen und Teilextrakten die gedruckte Seitenzahl. Textfassungen sind nicht gegen ein PDF geprüft.", ""]
    md += ["## V1 Quellen", "", "| Plan | dokument_id | Planstand | Fassung |", "|---|---|---|---|"]
    for kurz, d in DOK.items():
        md.append(f"| {kurz} | `{d[0]}` | {d[4]} | {d[5]} |")
    md += ["", "## V2 Ist je Hilfeart 2016–2025 (Hauptreihe: jüngster Plan, der das Jahr als Ist ausweist)", "",
           "| Hilfeart | " + " | ".join(str(j) for j in range(2016, 2026)) + " |", "|---|" + "---:|" * 10]
    for k in NAMEN:
        if not any((k, j) in ist for j in range(2016, 2026)):
            continue
        md.append(f"| {NAMEN[k]}: Fälle | " + " | ".join(de(ist[(k, j)]["fallzahl"], 0 if ist[(k, j)]["fallzahl"] >= 100 else 1)
                                                        if (k, j) in ist else "" for j in range(2016, 2026)) + " |")
        md.append(f"| {NAMEN[k]}: Aufwand | " + " | ".join(de(ist[(k, j)]["aufwand_eur"] / 1000, 0) if (k, j) in ist else ""
                                                          for j in range(2016, 2026)) + " |")
    bel = {}
    for (k, j), z in ist.items():
        bel.setdefault(beleg(z), set()).add(j)
    md += ["", "Belege: " + "; ".join(f"{b} ({', '.join(str(j) for j in sorted(js))})" for b, js in sorted(bel.items(), key=lambda x: min(x[1]))) + ".", ""]
    md += ["## V3 Abweichungen zwischen Plänen beim gleichen Ist-Jahr (ab 0,1 %)", "",
           "| Hilfeart | Jahr | Hauptreihe Aufwand / Fälle | Beleg | anderer Plan Aufwand / Fälle | Beleg | Abw. Aufwand | Abw. Fälle |",
           "|---|---:|---:|---|---:|---|---:|---:|"]
    for x in abw:
        h, z = x["haupt"], x["z"]
        md.append(f"| {NAMEN[x['kuerzel']]} | {x['jahr']} | {de(h['aufwand_eur'] / 1000, 1)} / {de(h['fallzahl'], 2)} | {beleg(h)} | "
                  f"{de(z['aufwand_eur'] / 1000, 1)} / {de(z['fallzahl'], 2)} | {beleg(z)} | {pz(x['da'])} | {pz(x['df'])} |")
    md += ["", "## V4 Teilbudget 07 Jugendamt: Zuschussbedarf je Jahr und Plan (ohne Querbudgets)", "",
           "| Jahr | Art | Spalte | Erträge | Aufwendungen | Zuschuss | Beleg |", "|---:|---|---|---:|---:|---:|---|"]
    for z in sorted(b07, key=lambda z: (z["jahr"], DOK[z["kurz"]][3], z["art"] != "Ansatz")):
        md.append(f"| {z['jahr']} | {z['art']} | {z['spalte']} | {de((z['ertraege'] or 0) / 1000, 0) if z['ertraege'] else ''} | "
                  f"{de(z['aufwendungen'] / 1000, 0) if z['aufwendungen'] else ''} | {de(z['zuschuss'] / 1000, 0)} | {DOK[z['kurz']][0]} S. {z['seite']} |")
    md += ["", "HH 2020 weist nur den Saldo als „Teilabschluss“ aus; ob die Abgrenzung der späteren Tabellen gleich ist, zeigt der Plan nicht.", ""]
    md += ["## V5 Plan-Ist je Hilfeart: Ansatz im Plan des Jahres gegen Ist", "",
           "| Hilfeart | Jahr | Ansatz Aufwand | Ist Aufwand | Abw. | Ansatz Fälle | Ist Fälle | Abw. | Beleg Ansatz | Beleg Ist |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---|---|"]
    for x in plan_ist:
        p, i_ = x["p"], x["i"]
        md.append(f"| {NAMEN[x['kuerzel']]} | {x['jahr']} | {de(p['aufwand_eur'] / 1000, 0)} | {de(i_['aufwand_eur'] / 1000, 0)} | {pz(x['da'])} | "
                  f"{de(p['fallzahl'], 1)} | {de(i_['fallzahl'], 1)} | {pz(x['df'])} | {beleg(p)} ({p['spalte']}, {DOK[p['kurz']][4]}) | {beleg(i_)} |")
    jahre_pi = sorted({x["jahr"] for x in plan_ist})
    md += ["", "**Summe der zehn Hilfearten je Jahr** (nur Jahre, in denen alle zehn einen Ansatz im Plan des Jahres haben) [R]:", "",
           "| Jahr | Ansatz | Ist | Abweichung | Planstand des Ansatzes |", "|---:|---:|---:|---:|---|"]
    for j in jahre_pi:
        L = [x for x in plan_ist if x["jahr"] == j and x["kuerzel"] in KERN]
        if len(L) < len(KERN):
            continue
        sa, si = sum(x["p"]["aufwand_eur"] for x in L), sum(x["i"]["aufwand_eur"] for x in L)
        md.append(f"| {j} | {de(sa / 1000, 0)} | {de(si / 1000, 0)} | {pz((si - sa) / sa * 100)} | {DOK[L[0]['p']['kurz']][4]} |")
        summe_pi.append(dict(jahr=j, ansatz=sa, ist=si, planstand=DOK[L[0]["p"]["kurz"]][4], kurz=L[0]["p"]["kurz"]))
    md += ["", "## V7 Entscheidungsspur 2024–2027: derselbe Jahreswert in aufeinanderfolgenden Plänen", "",
           "Zehn Hilfearten (Summe Aufwand, TEUR) und Zuschussbedarf Teilbudget 07 (TEUR). Ist = Rechnungsergebnis laut späterem Plan.", "",
           "| Plan (Planstand) | Größe | 2024 | 2025 | 2026 | 2027 | Beleg |", "|---|---|---:|---:|---:|---:|---|"]
    spur_quellen = [("HH2024K", "Vorbericht"), ("HH2025", "Vorbericht"), ("HH2026", "Produktblatt"), ("HH2027", None)]
    for kurz, ql in spur_quellen:
        zellen = []
        bel = set()
        for j in range(2024, 2028):
            if kurz == "HH2027":
                L = [z for z in hh27 + an27 if z["jahr"] == j and z["kuerzel"] in KERN]
            else:
                L = [z for z in alle if z["kurz"] == kurz and z["quelle"] == ql and z["jahr"] == j and z["kuerzel"] in KERN]
            if len({z["kuerzel"] for z in L}) == len(KERN):
                arten = {z["art"] for z in L}
                zellen.append(de(sum(z["aufwand_eur"] for z in L) / 1000, 0) + (" (Ist)" if arten == {"Ist"} else " (FP)" if arten == {"Finanzplanung"} else ""))
                bel |= {f"S. {z['seite']}" for z in L}
            else:
                zellen.append("")
        spur.append((kurz, zellen))
        md.append(f"| {kurz[:6]} ({DOK[kurz][4]}) | Hilfen | " + " | ".join(zellen) + f" | {DOK[kurz][0]} {', '.join(sorted(bel))} |")
    for kurz in ("HH2024K", "HH2025", "HH2025NT", "HH2026", "HH2026NT", "HH2027"):
        zellen = []
        for j in range(2024, 2028):
            L = [z for z in b07 if z["kurz"] == kurz and z["jahr"] == j]
            zellen.append(" / ".join(de(z["zuschuss"] / 1000, 0) + (" (Ist)" if z["art"] == "Ist" else "") for z in L))
        s = sorted({z["seite"] for z in b07 if z["kurz"] == kurz})
        md.append(f"| {kurz[:6]} ({DOK[kurz][4]}) | Zuschuss Teilbudget 07 | " + " | ".join(zellen) + f" | {DOK[kurz][0]} S. {', '.join(map(str, s))} |")
    md += ["", "## V8 Vorbericht und Produktblatt im selben Plan (HH 2026, ab 0,1 %)", "",
           "| Hilfeart | Jahr | Art | Vorbericht Aufwand / Fälle | Produktblatt Aufwand / Fälle | Belege |", "|---|---:|---|---:|---:|---|"]
    vbx = {(z["kuerzel"], z["jahr"]): z for z in vb if z["kurz"] == "HH2026"}
    for z in pb:
        v = vbx.get((z["kuerzel"], z["jahr"]))
        if not v:
            continue
        if abs(v["aufwand_eur"] - z["aufwand_eur"]) / z["aufwand_eur"] >= 0.001 or abs(v["fallzahl"] - z["fallzahl"]) / z["fallzahl"] >= 0.001:
            vb_pb.append((v, z))
            md.append(f"| {NAMEN[z['kuerzel']]} | {z['jahr']} | {z['art']} | {de(v['aufwand_eur'] / 1000, 0)} / {de(v['fallzahl'], 2)} | "
                      f"{de(z['aufwand_eur'] / 1000, 0)} / {de(z['fallzahl'], 2)} | HH2026_T1 S. {v['seite']}, {z['seite']} |")
    md += ["", "## V9 Kita: Landkreiszuweisung nach § 12a KiFöG (EUR)", "",
           "Ansätze „[R] Konten“: Summe der Konten 531207, 531700 und 531809 im Produkt 36111 abzüglich der Landeszuweisung 414107. "
           "Für 2025 und 2026 trifft diese Rechnung die Tabelle des Vorberichts HH 2026 (S. 72) auf den Euro.", "",
           "| Jahr | Art | Betrag | Beleg |", "|---:|---|---:|---|"]
    for z in sorted(kif, key=lambda z: (z["jahr"], DOK[z["kurz"]][3])):
        md.append(f"| {z['jahr']} | {z['art']} | {de(z['betrag'], 0)} | {DOK[z['kurz']][0]} S. {z['seite']} |")
    md += ["", "## V6 Mengen- und Preiseffekt über längere Zeiträume (Ist)", "",
           "| Hilfeart | Zeitraum | Fälle von → bis | Aufwand von → bis | Änderung | Mengeneffekt | Preiseffekt |", "|---|---|---:|---:|---:|---:|---:|"]
    for x in zer:
        md.append(f"| {NAMEN[x['kuerzel']]} | {x['von']}–{x['bis']} | {de(x['z0']['fallzahl'], 1)} → {de(x['z1']['fallzahl'], 1)} | "
                  f"{de(x['z0']['aufwand_eur'] / 1000, 0)} → {de(x['z1']['aufwand_eur'] / 1000, 0)} | "
                  f"{de((x['z1']['aufwand_eur'] - x['z0']['aufwand_eur']) / 1000, 0)} | {de(x['menge'] / 1000, 0)} | {de(x['preis'] / 1000, 0)} |")
    for a, b in zeitraeume:
        L = [x for x in zer if (x["von"], x["bis"]) == (a, b)]
        md.append(f"| **Summe {len(L)} Hilfearten** | {a}–{b} | | {de(sum(x['z0']['aufwand_eur'] for x in L) / 1000, 0)} → "
                  f"{de(sum(x['z1']['aufwand_eur'] for x in L) / 1000, 0)} | {de(sum(x['z1']['aufwand_eur'] - x['z0']['aufwand_eur'] for x in L) / 1000, 0)} | "
                  f"{de(sum(x['menge'] for x in L) / 1000, 0)} | {de(sum(x['preis'] for x in L) / 1000, 0)} |")
    md += ["", "Mengeneffekt = Änderung der Fälle × mittlerer Aufwand je Fall; Preiseffekt = Änderung des Aufwands je Fall × mittlere Fallzahl [R].",
           "Seit 2021 zählen die Fälle die im Monat laufenden Hilfen statt des Stichtags am Monatsende (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70);",
           "der Zeitraum 2020–2025 enthält diesen Methodenwechsel.", ""]
    (HIER / "TABELLEN_VORJAHRE.md").write_text("\n".join(md), encoding="utf-8")
    # Grafik: Teilbudget 07 und zehn Hilfearten, Ansatz im Plan des Jahres gegen Ist
    b_ist = {z["jahr"]: (z["zuschuss"] / 1e6, f"{z['jahr']} Ist: {de(z['zuschuss'] / 1e6, 1)} Mio. EUR – {beleg(z)}")
             for z in b07 if z["art"] == "Ist" and z["jahr"] >= 2019}
    b_an = {}
    for z in b07:
        if z["art"] == "Ansatz" and DOK[z["kurz"]][3] == z["jahr"] and z["jahr"] >= 2021 and z["kurz"] not in ("HH2025NT", "HH2026NT"):
            b_an.setdefault(z["jahr"], (z["zuschuss"] / 1e6, f"{z['jahr']} Ansatz ({DOK[z['kurz']][4]}): {de(z['zuschuss'] / 1e6, 1)} Mio. EUR – {beleg(z)}"))
    h_ist = {j: (sum(ist[(k, j)]["aufwand_eur"] for k in KERN) / 1e6, f"{j} Ist: {de(sum(ist[(k, j)]['aufwand_eur'] for k in KERN) / 1e6, 1)} Mio. EUR")
             for j in range(2016, 2026) if all((k, j) in ist for k in KERN)}
    h_an = {x["jahr"]: (x["ansatz"] / 1e6, f"{x['jahr']} Ansatz ({x['planstand']}): {de(x['ansatz'] / 1e6, 1)} Mio. EUR – {DOK[x['kurz']][0]}")
            for x in summe_pi}
    for j, kurz, L in ((2026, "HH2026", [z for z in pb if z["jahr"] == 2026 and z["kuerzel"] in KERN]),
                       (2027, "HH2027", [z for z in an27 if z["jahr"] == 2027 and z["kuerzel"] in KERN])):
        if len(L) == len(KERN):
            s_ = sum(z["aufwand_eur"] for z in L) / 1e6
            h_an[j] = (s_, f"{j} Ansatz ({DOK[kurz][4]}): {de(s_, 1)} Mio. EUR – {DOK[kurz][0]} Produktblätter")
    (OUT / "grafiken").mkdir(exist_ok=True)
    (OUT / "grafiken" / "plan_ist_jugendhilfe.svg").write_text(svg_plan_ist(
        ("Zuschuss Teilbudget 07 (ohne Querbudgets)", b_ist, b_an, list(range(2019, 2028))),
        ("Aufwand der zehn Hilfearten", h_ist, h_an, list(range(2016, 2028)))), encoding="utf-8")
    # --- Blöcke für BERICHT.md
    bl = {}
    b_ist_d = {z["jahr"]: z for z in b07 if z["art"] == "Ist"}
    b_an_d = {}
    for z in b07:
        if z["art"] == "Ansatz" and DOK[z["kurz"]][3] == z["jahr"] and z["kurz"] not in ("HH2025NT", "HH2026NT"):
            b_an_d.setdefault(z["jahr"], z)
    sp_d = {x["jahr"]: x for x in summe_pi}
    zeilen_ = ["| Jahr | Ansatz Hilfen | Ist Hilfen | Abweichung | Ansatz Zuschuss TB 07 | Ist Zuschuss TB 07 | Abweichung |",
               "|---:|---:|---:|---:|---:|---:|---:|"]
    for j in range(2019, 2028):
        h = sp_d.get(j)
        ha = h["ansatz"] if h else (h_an[j][0] * 1e6 if j in h_an else None)
        hi = h["ist"] if h else None
        ba = b_an_d[j]["zuschuss"] if j in b_an_d and j >= 2021 else None
        bi = b_ist_d[j]["zuschuss"] if j in b_ist_d else None
        f = lambda x: "–" if x is None else de(x / 1e6, 1)
        ab = lambda a, i: "" if a is None or i is None else pz((i - a) / a * 100)
        zeilen_.append(f"| {j} | {f(ha)} | {f(hi)} | {ab(ha, hi)} | {f(ba)} | {f(bi)} | {ab(ba, bi)} |")
    bel_h = sorted({DOK[x["kurz"]][0] for x in summe_pi})
    bl["planist"] = "\n".join([
        "![Jugendhilfe: Ansatz im Plan des Jahres und Ist](out/grafiken/plan_ist_jugendhilfe.svg)", "",
        "Mio. EUR. Ansatz = Ansatz im Haushaltsplan des jeweiligen Jahres (Planstand in TABELLEN_VORJAHRE V1), Ist = Rechnungsergebnis laut",
        "späterem Plan. Hilfen = Summe der zehn Hilfearten (HzE ambulant, stationär, Pflege; junge Volljährige ambulant, stationär,",
        "Pflege; Inobhutnahmen in Einrichtungen und Pflegefamilien; Eingliederungshilfe ambulant und stationär) [R].", "",
        *zeilen_, "",
        "Belege: Ansätze Hilfen " + ", ".join(bel_h) + " und für 2026/2027 die Produktblätter HH2026_T1 S. 653–666 und HH2027_T1 S. 645–658; "
        "Ist Hilfen wie TABELLEN_VORJAHRE V2. Zuschuss Teilbudget 07: "
        + "; ".join(f"{j}: Ansatz {DOK[b_an_d[j]['kurz']][0]} S. {b_an_d[j]['seite']}" for j in range(2021, 2028) if j in b_an_d)
        + "; Ist " + "; ".join(f"{j}: {DOK[b_ist_d[j]['kurz']][0]} S. {b_ist_d[j]['seite']}" for j in range(2019, 2026) if j in b_ist_d)
        + ". Der Zuschuss 2019/2020 hat keinen vergleichbaren Ansatz, weil HH 2020 nur den „Teilabschluss“ ausweist (V4)."])
    # Entscheidungsspur (aus V7)
    i0 = md.index("## V7 Entscheidungsspur 2024–2027: derselbe Jahreswert in aufeinanderfolgenden Plänen")
    i1 = md.index("## V8 Vorbericht und Produktblatt im selben Plan (HH 2026, ab 0,1 %)")
    bl["spur"] = "\n".join(x for x in md[i0 + 2:i1] if x != "").replace("Zehn Hilfearten (Summe Aufwand, TEUR) und Zuschussbedarf Teilbudget 07 (TEUR). Ist = Rechnungsergebnis laut späterem Plan.",
                                                                    "TEUR; Hilfen = Summe der zehn Hilfearten, HH 2026 nach Produktblättern; Ist = Rechnungsergebnis laut späterem Plan.\n")
    # Kita: Landkreiszuweisung
    k_ist, k_an = {}, {}
    for z in sorted(kif, key=lambda z: DOK[z["kurz"]][3]):
        if z["art"] == "Ist":
            k_ist[z["jahr"]] = z
        if z["art"].startswith("Ansatz") and DOK[z["kurz"]][3] == z["jahr"]:
            k_an.setdefault(z["jahr"], z)
    js = list(range(2018, 2028))
    f = lambda z: de(z["betrag"] / 1e6, 2) if z else ""
    bl["kita"] = "\n".join([
        "| Mio. EUR | " + " | ".join(str(j) for j in js) + " |", "|---|" + "---:|" * len(js),
        "| Ansatz im Plan des Jahres | " + " | ".join(f(k_an.get(j)) for j in js) + " |",
        "| Ist | " + " | ".join(f(k_ist.get(j)) for j in js) + " |", "",
        "Belege: Ist " + "; ".join(f"{j}: {DOK[k_ist[j]['kurz']][0]} S. {k_ist[j]['seite']}" for j in js if j in k_ist)
        + ". Ansatz " + "; ".join(f"{j}: {DOK[k_an[j]['kurz']][0]} S. {k_an[j]['seite']}" + (" [R]" if "[R]" in k_an[j]["art"] else "")
                                for j in js if j in k_an) + "."])
    schreibe_bloecke(bl)
    print(f"ok: {len(vb)} Vorberichtswerte, {len(pb)} Produktblattwerte HH 2026, {len(b07)} Budgetwerte, {len(abw)} Abweichungen, "
          f"{len(plan_ist)} Plan-Ist-Paare, {len(zer)} Zerlegungen")
    return dict(vb=vb, pb=pb, b07=b07, ist=ist, abw=abw, plan_ist=plan_ist, zer=zer, summe_pi=summe_pi, spur=spur, vb_pb=vb_pb, kif=kif)


if __name__ == "__main__":
    main()
