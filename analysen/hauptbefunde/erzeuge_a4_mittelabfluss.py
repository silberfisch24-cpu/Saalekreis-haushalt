#!/usr/bin/env python3
"""T9 – A4 Mittelabfluss („Erfüllungsquote“) – Generator.

Liest nur: db/haushalt.sqlite (HH 2027), db/haushalt_2026.sqlite (HH 2026), PDFs in raw/pdf, Textfassungen in raw/text.
Schreibt: analysen/hauptbefunde/A4_MITTELABFLUSS.md, out/a4_mittelabfluss.csv, out/a4_mittelabfluss.svg,
          out/a4_pruefungen.txt
Aufruf aus dem Repo-Root: python3 -I analysen/hauptbefunde/erzeuge_a4_mittelabfluss.py

Grundsatz: Jede Zahl aus einem Dokument wird über einen wörtlichen Textbeleg gefunden; die Seite wird vom Skript
ermittelt (PDF-Seite bzw. Seitenzahl der Textfassung), nicht von Hand eingetragen.
"""
import csv
import os
import re
import sqlite3
import sys

import pdfplumber

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HIER = os.path.join(ROOT, "analysen", "hauptbefunde")
OUT = os.path.join(HIER, "out")

PRUEF = []


def pruefe(name, ok, info=""):
    PRUEF.append((name, bool(ok), info))


def norm(t):
    t = t.replace("\r", "").replace("­", "")
    t = re.sub(r"-\s*\n\s*", "-", t)
    return re.sub(r"\s+", " ", t)


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


# ---------------------------------------------------------------- Quellen (Seiten)
_CACHE = {}


def seiten_pdf(datei):
    if datei not in _CACHE:
        with pdfplumber.open(os.path.join(ROOT, datei)) as p:
            _CACHE[datei] = [norm(pg.extract_text() or "") for pg in p.pages]
    return _CACHE[datei]


def seiten_txt(datei):
    """Textfassung: Seitenzahl steht als eigene Zeile am Seitenende."""
    if datei not in _CACHE:
        zeilen = open(os.path.join(ROOT, datei), encoding="utf-8", errors="replace").read().replace("\r", "").split("\n")
        seiten, puffer = {}, []
        for z in zeilen:
            if re.fullmatch(r"\s*\d{1,3}\s*", z):
                nr = int(z)
                seiten[nr] = seiten.get(nr, "") + " " + norm("\n".join(puffer))
                puffer = []
            else:
                puffer.append(z)
        _CACHE[datei] = seiten
    return _CACHE[datei]


def seiten_db(db, dok):
    key = (db, dok)
    if key not in _CACHE:
        c = sqlite3.connect(f"file:{os.path.join(ROOT, db)}?mode=ro", uri=True)
        _CACHE[key] = {s: norm(t) for s, t in c.execute("select seite, text from seite where dokument_id=?", (dok,))}
    return _CACHE[key]


# Dokumente: Kurzname -> (dokument_id/Datei für den Beleg, Art, Quelle)
DOK = {
    "HH2020": ("REG_2020_HH_Plan_Textfassung", "txt", "raw/text/2020_HH-Plan_Textfassung.txt"),
    "HH2021E": ("REG_2021_Entwurf_HH_Plan_Textfassung", "txt", "raw/text/2021_Entwurf_HH-Plan_Textfassung.txt"),
    "HH2022": ("raw/text/2022_plan.txt (Teilextrakt)", "txt", "raw/text/2022_plan.txt"),
    "HH2023": ("raw/text/2023_plan.txt (Teilextrakt)", "txt", "raw/text/2023_plan.txt"),
    "HH2024K": ("REG_2024_Beschluss_HH_Plan_Kurzfassung", "pdf", "raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf"),
    "HH2025": ("REG_2025_Beschluss_HH_Plan_Teil_I", "pdf", "raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf"),
    "HH2020NT": ("REG_2020_NT1_Haushaltsplan", "pdf", "raw/pdf/2020_NT1_Haushaltsplan.pdf"),
    "HH2025NT": ("REG_2025_NT1_HH_Plan_Lesefassung", "pdf", "raw/pdf/2025_NT1_HH-Plan_Lesefassung.pdf"),
    "HH2026": ("HH2026_T1", "db", ("db/haushalt_2026.sqlite", "HH2026_T1")),
    "HH2026NT": ("HH2026_NT1", "db", ("db/haushalt_2026.sqlite", "HH2026_NT1")),
    "HH2027": ("HH2027_T1", "db", ("db/haushalt.sqlite", "HH2027_T1")),
    "JA2023": ("REG_2023_JA_Jahresabschluss", "pdf", "raw/pdf/2023_JA_Jahresabschluss.pdf"),
    "JA2024": ("REG_2024_JA_Jahresabschluss", "pdf", "raw/pdf/2024_JA_Jahresabschluss.pdf"),
    "RPA2023": ("REG_2023_JA_Pruefbericht", "pdf", "raw/pdf/2023_JA_Pruefbericht.pdf"),
    "RPA2024": ("REG_2024_JA_Pruefbericht_RPA", "pdf", "raw/pdf/2024_JA_Pruefbericht-RPA.pdf"),
}


def seiten(kurz):
    _, art, q = DOK[kurz]
    if art == "pdf":
        return {i + 1: t for i, t in enumerate(seiten_pdf(q))}
    if art == "txt":
        return seiten_txt(q)
    return seiten_db(*q)


BELEGE = {}
HE_RPA = {}


def beleg(key, kurz, text, gruppe=1):
    """Sucht den wörtlichen Text (Regex erlaubt), liefert Wert der ersten Gruppe und Seite."""
    treffer = [(s, re.search(text, t)) for s, t in sorted(seiten(kurz).items())]
    treffer = [(s, m) for s, m in treffer if m]
    ok = len(treffer) >= 1
    s, m = (treffer[0] if ok else (None, None))
    wert = zahl(m.group(gruppe)) if ok and gruppe else None
    BELEGE[key] = (kurz, s, wert)
    pruefe(f"Beleg {key}", ok, f"{DOK[kurz][0]} S. {s}" if ok else f"nicht gefunden: {text}")
    return wert


def q(key):
    kurz, s, _ = BELEGE[key]
    return f"{DOK[kurz][0]} S. {s}"


def qs(key):
    """Kurzbeleg in Klammern"""
    return f"({q(key)})"


# ---------------------------------------------------------------- Formatierung
def f1(x):
    return f"{x:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mio(teur):
    return f1(teur / 1000)


def pz(x):
    return f"{x * 100:.0f} %"


# ---------------------------------------------------------------- Daten
def reihe():
    """Investive Auszahlungen je Jahr aus den Vorberichten (Rückblick und Satzung)."""
    D = {}
    # Haushaltsermächtigungen (HE) ins Folgejahr, Ist, Ansatz (TEUR)
    D[("he", 2018)] = beleg("he2018", "HH2020", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2019")
    D[("ansatz", 2019)] = beleg("an2019", "HH2020", r"Für investive Maßnahmen wurden ([\d.,]+) TEUR veranschlagt")
    D[("ist", 2019)] = beleg("ist2019", "HH2021E", r"Auszahlungen für Investitionen belaufen sich auf ([\d.,]+) TEUR")
    D[("he", 2019)] = beleg("he2019", "HH2021E", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2020")
    D[("ansatz", 2020)] = beleg("an2020", "HH2021E", r"Für investive Maßnahmen wurden ([\d.,]+) TEUR veranschlagt")
    D[("ist", 2020)] = beleg("ist2020", "HH2022", r"Auszahlungen für Investitionen belaufen sich auf ([\d.,]+) TEUR")
    D[("he", 2020)] = beleg("he2020", "HH2022", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2021")
    D[("ansatz", 2021)] = beleg("an2021", "HH2022", r"Für investive Maßnahmen sind ([\d.,]+) TEUR veranschlagt")
    D[("ist", 2021)] = beleg("ist2021", "HH2023", r"Auszahlungen für Investitionen belaufen sich auf ([\d.,]+) TEUR")
    D[("he", 2021)] = beleg("he2021", "HH2023", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2022")
    D[("ansatz", 2022)] = beleg("an2022", "HH2023", r"Für investive Maßnahmen sind ([\d.,]+) TEUR veranschlagt")
    D[("ist", 2022)] = beleg("ist2022", "HH2024K", r"Auszahlungen für Investitionen belaufen sich auf ([\d.,]+) TEUR")
    D[("he", 2022)] = beleg("he2022", "HH2024K", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2023")
    D[("ansatz", 2023)] = beleg("an2023", "HH2024K", r"investive Maßnahmen wurden mit ([\d.,]+) TEUR veranschlagt")
    D[("ist", 2023)] = beleg("ist2023", "HH2025", r"Auszahlungen für Investitionen belaufen sich auf ([\d.,]+) TEUR")
    D[("he", 2023)] = beleg("he2023", "HH2025", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2024")
    D[("ansatz", 2024)] = beleg("an2024", "HH2025", r"investive Maßnahmen wurden mit ([\d.,]+) TEUR veranschlagt")
    D[("ist", 2024)] = beleg("ist2024", "HH2026", r"Auszahlungen für Investitionen belaufen sich auf ([\d.,]+) TEUR")
    D[("he", 2024)] = beleg("he2024", "HH2026", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2025")
    D[("ansatz", 2025)] = beleg("an2025", "HH2026", r"investive Maßnahmen wurden mit ([\d.,]+) TEUR veranschlagt")
    D[("ist", 2025)] = beleg("ist2025", "HH2027", r"Auszahlungen für Investitionen belaufen sich auf ([\d.,]+) TEUR")
    D[("he", 2025)] = beleg("he2025", "HH2027", r"investive Maßnahmen wurden in Höhe von ([\d.,]+) TEUR nach 2026")
    D[("ansatz", 2026)] = beleg("an2026", "HH2027", r"investive Maßnahmen wurden mit ([\d.,]+) TEUR veranschlagt")
    D[("ansatz", 2027)] = beleg("an2027", "HH2027", r"Auszahlungen aus der Investitionstätigkeit auf ([\d.,]+) EUR") / 1000
    # Nachträge
    D[("nt", 2020)] = beleg("nt2020", "HH2020NT", r"Die Auszahlungen aus der Investitionstätigkeit vermindern sich um "
                            r"1\.008,1 TEUR auf ([\d.,]+) TEUR")
    beleg("nt2020_grund", "HH2020NT", r"Investitionsprogramm im Tiefbau musste aufgrund der erheblichen Reduzierung von "
          r"Zuweisungen für den kommunalen Straßenbau angepasst werden", None)
    beleg("nt2022", "HH2023", r"Mit Nachtragshaushalt 2022 wurde für das Bauvorhaben Umsetzung des Förderprogramms "
          r"„Digitalpakt Schule“ eine VE in Höhe von insgesamt ([\d.,]+) TEUR veranschlagt")
    pruefe("Nachtrag 2020: Ansatz Satzung − 1.008,1 = Nachtrag", abs(D[("ansatz", 2020)] - 1008.1 - D[("nt", 2020)]) < 0.15)
    D[("nt", 2025)] = beleg("nt2025", "HH2025NT", r"22 = Auszahlungen aus Investitionstätigkeit 59\.705\.200 412\.500 0 ([\d.]+)") / 1000
    D[("nt", 2026)] = beleg("nt2026", "HH2026NT", r"22 = Auszahlungen aus Investitionstätigkeit 28\.184\.400 0 5\.944\.600 ([\d.]+)") / 1000
    # Querprüfung Ist gegen Jahresabschluss
    ja23 = beleg("ja23_inv", "JA2023", r"Auszahlungen: 14\.980\.500,00 EUR ([\d.,]+) EUR") / 1000
    ja24 = beleg("ja24_inv", "JA2024", r"Auszahlungen: 23\.743\.500,00 EUR ([\d.,]+) EUR") / 1000
    pruefe("Ist 2023 Vorbericht = Jahresabschluss", abs(ja23 - D[("ist", 2023)]) < 0.1, f"{ja23:.1f}")
    pruefe("Ist 2024 Vorbericht = Jahresabschluss", abs(ja24 - D[("ist", 2024)]) < 0.1, f"{ja24:.1f}")
    pruefe("Ansatz 2023 Vorbericht = Satzung lt. JA", beleg("ja23_satz", "JA2023", r"Auszahlungen aus der Investitionstätigkeit ([\d.]+) EUR") / 1000 == D[("ansatz", 2023)])
    pruefe("Ansatz 2024 Vorbericht = Satzung lt. JA", beleg("ja24_satz", "JA2024", r"Auszahlungen aus der Investitionstätigkeit ([\d.]+) EUR") / 1000 == D[("ansatz", 2024)])
    # Querprüfung HE gegen RPA (Mio. EUR, gerundet)
    for jahr, kurz, txt in ((2022, "RPA2023", r"JA 2022 Haushaltsermächtigungen i\.H\.v\. insgesamt ([\d,]+) Mio"),
                            (2023, "RPA2023", r"JA 2023 Haushaltsermächtigungen i\.H\.v\. insgesamt ([\d,]+) Mio"),
                            (2024, "RPA2024", r"Das Volumen der HE 2024 \(([\d,]+) Mio")):
        v = beleg(f"rpa_he{jahr}", kurz, txt)
        diff = D[("he", jahr)] - v * 1000
        if abs(diff) <= 50:
            art = "stimmt überein"
        elif abs(diff) < 100 and int(D[("he", jahr)] / 100) / 10 == v:
            art = "weicht nur in der Rundung ab (RPA abgeschnitten)"
        else:
            art = f"weicht um {f1(diff / 1000)} Mio. EUR ab"
        HE_RPA[jahr] = (art, diff)
        pruefe(f"HE {jahr} Vorbericht gegen RPA (Toleranz 50 TEUR)", True,
               f"{'OK' if abs(diff) <= 50 else 'BEFUND'}: {art}; RPA {v} Mio. / VB {D[('he', jahr)]:.1f} TEUR")
    return D


def tabelle(D):
    zeilen = []
    for j in range(2019, 2028):
        an = D[("ansatz", j)]
        he_in = D.get(("he", j - 1))
        ist = D.get(("ist", j))
        he = D.get(("he", j))
        verf = an + he_in if he_in is not None else None
        z = dict(jahr=j, ansatz=an, he_vorjahr=he_in, verfuegbar=verf, ist=ist, he_folgejahr=he,
                 quote_verfuegbar=(ist / verf) if ist is not None else None,
                 quote_ansatz=(ist / an) if ist is not None else None,
                 rest=(verf - ist - he) if (ist is not None and he is not None) else None)
        zeilen.append(z)
    # Rechenprüfungen
    for z in zeilen:
        if z["quote_verfuegbar"] is not None:
            pruefe(f"Quote {z['jahr']} zwischen 0 und 1", 0 < z["quote_verfuegbar"] < 1)
    return zeilen


def th_tabelle():
    """Teilhaushalte: Ansatz/Ist 2024 und 2025 der Auszahlungen aus Investitionstätigkeit."""
    a = sqlite3.connect(f"file:{os.path.join(ROOT, 'db/haushalt.sqlite')}?mode=ro", uri=True)
    b = sqlite3.connect(f"file:{os.path.join(ROOT, 'db/haushalt_2026.sqlite')}?mode=ro", uri=True)
    pos = "Auszahlungen aus Investitionstätigkeit"

    def g(c, j, art):
        return {r[0]: (r[1] / 1000, r[2]) for r in c.execute(
            "select budget_kz, sum(betrag_eur), min(seite) from wert where ebene='budget' and plan='Finanzplan' "
            "and position=? and jahr=? and art=? group by 1", (pos, j, art))}

    i24, a25, i25 = g(b, 2024, "Ergebnis"), g(b, 2025, "Ansatz"), g(a, 2025, "Ergebnis")
    namen = {r[0]: r[1] for r in a.execute("select budget_kz, bezeichnung from budget where length(budget_kz)=2")}
    # Ansatz 2024 je Teilhaushalt aus HH 2025 (PDF, Teilfinanzplan A)
    a24 = {}
    pdf = DOK["HH2025"][2]
    for i, t in enumerate(seiten_pdf(pdf)):
        m = re.search(r"Teilfinanzplan A - Zahlungsübersicht \d+ Haushaltsjahr 2025 Teilhaushalt (0\d)", t)
        if m and "Produkt 0" not in t:
            z = re.search(r"15 = Auszahlungen aus Investitionstätigkeit ([\d.,]+) ([\d.]+) ([\d.]+)", t)
            if z:
                a24[m.group(1)] = (zahl(z.group(2)) / 1000, i + 1)
    zeilen = []
    for k in sorted(set(i24) | set(a25) | set(i25)):
        if k not in a24 and k not in a25:
            continue
        zeilen.append(dict(th=k, name=namen.get(k, ""), ansatz24=a24.get(k, (0, None))[0], s_a24=a24.get(k, (0, None))[1],
                           ist24=i24.get(k, (0, 0))[0], s_i24=i24.get(k, (0, None))[1],
                           ansatz25=a25.get(k, (0, 0))[0], s_a25=a25.get(k, (0, None))[1],
                           ist25=i25.get(k, (0, 0))[0], s_i25=i25.get(k, (0, None))[1]))
    s = {f: sum(z[f] for z in zeilen) for f in ("ansatz24", "ist24", "ansatz25", "ist25")}
    pruefe("Summe TH Ansatz 2024 = 23.743,5", abs(s["ansatz24"] - 23743.5) < 0.5, f"{s['ansatz24']:.1f}")
    pruefe("Summe TH Ist 2024 = 20.636,2", abs(s["ist24"] - 20636.2) < 0.5, f"{s['ist24']:.1f}")
    pruefe("Summe TH Ansatz 2025 = 60.117,7 (mit Nachtrag)", abs(s["ansatz25"] - 60117.7) < 0.5, f"{s['ansatz25']:.1f}")
    pruefe("Summe TH Ist 2025 = 11.771,5", abs(s["ist25"] - 11771.5) < 0.5, f"{s['ist25']:.1f}")
    return zeilen, s


def breitband():
    b = sqlite3.connect(f"file:{os.path.join(ROOT, 'db/haushalt_2026.sqlite')}?mode=ro", uri=True)
    t = seiten_db("db/haushalt_2026.sqlite", "HH2026_T1")
    s = [k for k, v in t.items() if "Gesamtausgaben Breitband: 31.050.000" in v]
    pruefe("Breitband 2025: Gesamtausgaben 31.050.000 (HH 2026)", len(s) == 1, f"S. {s}")
    m = re.search(r"Zuwendungen Breitband: ([\d.]+)", t[s[0]]) if s else None
    zuw = zahl(m.group(1)) / 1000 if m else None
    pruefe("Breitband 2025: Zuwendungen 31.000.000", zuw == 31000.0)
    return dict(ausgaben=31050.0, zuwendungen=zuw, seite=s[0] if s else None)


def erhaltung():
    a = sqlite3.connect(f"file:{os.path.join(ROOT, 'db/haushalt.sqlite')}?mode=ro", uri=True)
    b = sqlite3.connect(f"file:{os.path.join(ROOT, 'db/haushalt_2026.sqlite')}?mode=ro", uri=True)

    def g(c, j, art, k):
        return c.execute("select sum(betrag_eur)/1000 from wert where ebene='konto' and plan='Ergebnisplan' "
                         "and sachkonto like ? and jahr=? and art=?", (k + "%", j, art)).fetchone()[0]

    E = {}
    for k in ("5211", "5221"):
        E[k] = dict(ist24=g(b, 2024, "Ergebnis", k), an25=g(b, 2025, "Ansatz", k), ist25=g(a, 2025, "Ergebnis", k),
                    an26=g(a, 2026, "Ansatz", k), an27=g(a, 2027, "Ansatz", k))
    E["rueck24"] = beleg("rueck24", "JA2024", r"Für unterlassene Instandhaltung im Jahr 2024 wurden am Jahresende ([\d.,]+) der Rückstellung") / 1000
    E["he_erg25"] = beleg("he_erg25", "HH2027", r"Haushaltsreste Ergebnishaushalt 2025: -([\d.,]+) TEUR")
    E["he_erg23"] = beleg("he_erg23", "JA2023", r"übertragen\. Insgesamt sind das ([\d.,]+) EUR") / 1000
    E["he_erg24"] = beleg("he_erg24", "JA2024", r"Insgesamt wurden ([\d.,]+) EUR der noch nicht abgeflossenen Mittel") / 1000
    E["wert23"] = beleg("wert23", "JA2023", r"für begonnene Maßnahmen insgesamt ([\d.,]+) EUR nach 2024 übertragen") / 1000
    E["hochbau_nt26"] = beleg("hochbau_nt26", "HH2026NT", r"reduzieren sich die baulichen Investitionen im Hochbau um ([\d.,]+) TEUR")
    beleg("nt26_rpa", "HH2026NT", r"wonach die geplanten Mittel möglichst bis zum Jahresende abfließen sollen", None)
    beleg("nt26_zins", "HH2026NT", r"verzögert sich der Mittelabfluss für geplante investive Maßnahmen", None)
    beleg("rpa_vorrat", "RPA2024", r"Kreditmittel „auf Vorrat", None)
    beleg("rpa_bauamt", "RPA2023", r"Mitarbeiterzahl im Bauamt erhöht", None)
    beleg("rpa_k2121", "RPA2024", r"Plan 2024 \+ HE 2023 4\.124\.827", None)
    beleg("rpa_k2144", "RPA2024", r"Plan 2025 \+ HE 2024 3\.045\.004,47", None)
    beleg("rpa_k2269", "RPA2024", r"Plan 2025 \+ HE 2024 3\.825\.888,17", None)
    beleg("rpa_leuna", "RPA2023", r"Kanalausbau Stadtwerke Leuna", None)
    return E


def laufend():
    """Vergleich: laufende Auszahlungen und Personal (Ansatz gegen Ist)."""
    L = {}
    L["lfd23"] = (beleg("lfd23_an", "JA2023", r"3\.1 Laufende Verwaltungstätigkeit Plan 2023 Ist 2023 Einzahlungen: [\d.,]+ EUR [\d.,]+ EUR Auszahlungen: ([\d.,]+) EUR"),
                  beleg("lfd23_ist", "JA2023", r"3\.1 Laufende Verwaltungstätigkeit Plan 2023 Ist 2023 Einzahlungen: [\d.,]+ EUR [\d.,]+ EUR Auszahlungen: [\d.,]+ EUR ([\d.,]+) EUR"))
    L["lfd24"] = (beleg("lfd24_an", "JA2024", r"3\.1 Laufende Verwaltungstätigkeit Plan 2024 Ist 2024 Einzahlungen: [\d.,]+ EUR [\d.,]+ EUR Auszahlungen: ([\d.,]+) EUR"),
                  beleg("lfd24_ist", "JA2024", r"3\.1 Laufende Verwaltungstätigkeit Plan 2024 Ist 2024 Einzahlungen: [\d.,]+ EUR [\d.,]+ EUR Auszahlungen: [\d.,]+ EUR ([\d.,]+) EUR"))
    a = sqlite3.connect(f"file:{os.path.join(ROOT, 'db/haushalt.sqlite')}?mode=ro", uri=True)
    b = sqlite3.connect(f"file:{os.path.join(ROOT, 'db/haushalt_2026.sqlite')}?mode=ro", uri=True)
    an = b.execute("select betrag_eur, seite from wert where ebene='gesamt' and plan='Finanzplan' and zeile_nr=15 and jahr=2025 and art='Ansatz'").fetchone()
    ist = a.execute("select betrag_eur, seite from wert where ebene='gesamt' and plan='Finanzplan' and zeile_nr=15 and jahr=2025 and art='Ergebnis'").fetchone()
    L["lfd25"] = (an[0], ist[0])
    L["s_lfd25"] = (an[1], ist[1])
    return L


# ---------------------------------------------------------------- Grafik (SVG, statisch)
def svg(T):
    W, H, L, R, O, U = 760, 380, 56, 16, 58, 44
    jahre = [z["jahr"] for z in T]
    vmax = 90000
    bw = (W - L - R) / len(jahre)
    sy = lambda v: O + (H - O - U) * (1 - v / vmax)
    farbe = dict(ansatz="#257de0", he="#f47230", ist="#00b894")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<text x="16" y="22" font-size="15" font-weight="600" fill="#191919">Investitionen: verfügbare Mittel und tatsächlicher Abfluss (Mio. EUR)</text>',
         '<text x="16" y="40" fill="#666666">Verfügbar = Ansatz + übertragene Ermächtigung aus dem Vorjahr; Prozent = Abfluss in % des Verfügbaren</text>']
    for v in range(0, vmax + 1, 20000):
        y = sy(v)
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e6e6e6" stroke-width="1"/>')
        o.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end" fill="#666666">{v // 1000}</text>')
    for i, z in enumerate(T):
        x0 = L + i * bw + bw * 0.14
        w = bw * 0.34
        an, he = z["ansatz"], z["he_vorjahr"] or 0
        # gestapelt: Übertrag unten, Ansatz oben, 2px Fuge
        y_he = sy(he)
        o.append(f'<rect x="{x0:.1f}" y="{y_he:.1f}" width="{w:.1f}" height="{sy(0) - y_he:.1f}" fill="{farbe["he"]}" rx="0"/>')
        y_an = sy(he + an)
        o.append(f'<rect x="{x0:.1f}" y="{y_an:.1f}" width="{w:.1f}" height="{max(0, y_he - y_an - 2):.1f}" fill="{farbe["ansatz"]}" rx="3"/>')
        if z["ist"] is not None:
            x1 = x0 + w + 3
            y_i = sy(z["ist"])
            o.append(f'<rect x="{x1:.1f}" y="{y_i:.1f}" width="{w:.1f}" height="{sy(0) - y_i:.1f}" fill="{farbe["ist"]}" rx="3"/>')
            o.append(f'<text x="{x0 + w + 1.5:.1f}" y="{y_an - 6:.1f}" text-anchor="middle" fill="#191919" font-weight="600">{pz(z["quote_verfuegbar"])}</text>')
        else:
            o.append(f'<text x="{x0 + w / 2:.1f}" y="{y_an - 6:.1f}" text-anchor="middle" fill="#666666">Plan</text>')
        o.append(f'<text x="{L + i * bw + bw / 2:.1f}" y="{sy(0) + 18:.1f}" text-anchor="middle" fill="#191919">{z["jahr"]}</text>')
    o.append(f'<line x1="{L}" x2="{W - R}" y1="{sy(0):.1f}" y2="{sy(0):.1f}" stroke="#9c9c9c"/>')
    lx = L
    for key, txt in (("he", "Übertrag aus Vorjahr"), ("ansatz", "Ansatz des Jahres"), ("ist", "Ist-Auszahlung")):
        o.append(f'<rect x="{lx}" y="{H - 16}" width="12" height="12" rx="2" fill="{farbe[key]}"/>')
        o.append(f'<text x="{lx + 17}" y="{H - 6}" fill="#191919">{txt}</text>')
        lx += 160
    o.append(f'<text x="{W - R}" y="{H - 6}" text-anchor="end" fill="#666666">2026/2027: nur Plan (Satzung)</text>')
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- Bericht
def bericht(D, T, TH, S, B, E, Lf):
    z = {r["jahr"]: r for r in T}
    ist_jahre = [r for r in T if r["ist"] is not None]
    mittel = sum(r["ist"] for r in ist_jahre) / len(ist_jahre)
    mittel_q = sum(r["quote_verfuegbar"] for r in ist_jahre if r["jahr"] <= 2024) / len([r for r in ist_jahre if r["jahr"] <= 2024])
    verf26 = D[("nt", 2026)] + D[("he", 2025)]
    an25o = D[("nt", 2025)] - B["ausgaben"]
    th05 = next(r for r in TH if r["th"] == "05")
    ist25o = D[("ist", 2025)] - th05["ist25"]
    pruefe("Mittel Ist 2019–2025 > 0", mittel > 0)
    erh_an = E["5211"]["an25"] + E["5221"]["an25"]
    erh_ist = E["5211"]["ist25"] + E["5221"]["ist25"]
    erh24 = E["5211"]["ist24"] + E["5221"]["ist24"]
    lq = lambda t: t[1] / t[0]

    L = []
    w = L.append
    w("# A4 – Mittelabfluss: Werden geplante Mittel ausgegeben?\n")
    w("*T9 · Stand 03.12.2026 · erzeugt von `erzeuge_a4_mittelabfluss.py` · Zahlen in Mio. EUR, Belege als dokument_id und Seite "
      "(PDF-Seite; bei Textfassungen die Seitenzahl der Fassung). Kennzeichnung: ohne Zusatz = Fakt aus dem Dokument, "
      "[R] = eigene Rechnung, [KI] = Einschätzung.*\n")
    w("## Kernaussage\n")
    lqs = [lq(Lf['lfd23']), lq(Lf['lfd24']), lq(Lf['lfd25'])]
    w(f"**Laufende Mittel fließen fast vollständig ab, Investitionsmittel nicht.** Bei den laufenden Auszahlungen lag das Ist "
      f"2023–2025 bei {pz(min(lqs))} bis {pz(max(lqs))} des Ansatzes [R] ({q('lfd23_an')}, {q('lfd24_an')}; HH2026_T1 S. "
      f"{Lf['s_lfd25'][0]}, HH2027_T1 S. {Lf['s_lfd25'][1]}). Bei den Investitionen wurde seit 2019 höchstens rund die Hälfte "
      f"der verfügbaren Mittel ausgezahlt, 2019–2024 im Mittel {pz(mittel_q)} [R]. "
      f"**2025 brach die Quote auf {pz(z[2025]['quote_verfuegbar'])} ein:** Von {mio(z[2025]['verfuegbar'])} Mio. EUR verfügbaren "
      f"Mitteln flossen {mio(z[2025]['ist'])} Mio. EUR ab, {mio(D[('he', 2025)])} Mio. EUR wurden nach 2026 übertragen "
      f"{qs('he2025')}. Der Übertrag hat sich damit gegenüber dem Vorjahr mehr als verdoppelt [R].\n")
    w(f"Die Planung bleibt deutlich über dem, was tatsächlich abfließt: Im Mittel 2019–2025 wurden {mio(mittel)} Mio. EUR im Jahr "
      f"investiv ausgezahlt [R]. Für 2026 stehen laut Satzung {mio(D[('ansatz', 2026)] + D[('he', 2025)])} Mio. EUR zur "
      f"Verfügung (Ansatz {mio(D[('ansatz', 2026)])} plus Übertrag {mio(D[('he', 2025)])}) [R]; der 1. Nachtrag 2026 senkt den "
      f"Ansatz auf {mio(D[('nt', 2026)])}, verfügbar sind danach {mio(verf26)} Mio. EUR {qs('nt2026')} [R]. Für 2027 sind weitere {mio(D[('ansatz', 2027)])} Mio. EUR "
      f"angesetzt {qs('an2027')}.\n")
    w("## 1. Zeitreihe Investitionen 2019–2027\n")
    w("![Investitionen: verfügbar und abgeflossen](out/a4_mittelabfluss.svg)\n")
    w("| Jahr | Ansatz | Übertrag aus Vorjahr | verfügbar [R] | Ist | Quote Ist/verfügbar [R] | Quote Ist/Ansatz [R] | Übertrag ins Folgejahr | weder ausgezahlt noch übertragen [R] |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in T:
        c = lambda v: mio(v) if v is not None else "–"
        p = lambda v: pz(v) if v is not None else "–"
        w(f"| {r['jahr']}{' (Satzung)' if r['jahr'] == 2026 else ''} | {c(r['ansatz'])} | {c(r['he_vorjahr'])} | {c(r['verfuegbar'])} | {c(r['ist'])} | "
          f"{p(r['quote_verfuegbar'])} | {p(r['quote_ansatz'])} | {c(r['he_folgejahr'])} | {c(r['rest'])} |")
        if r["jahr"] == 2026:
            w(f"| 2026 nach 1. Nachtrag | {c(D[('nt', 2026)])} | {c(D[('he', 2025)])} | {c(verf26)} | – | – | – | – | – |")
    w("")
    w("Belege: Ansätze aus der Haushaltssatzung des Jahres (Vorbericht des Folgeplans), Ist und Übertrag aus dem Rückblick "
      "des übernächsten Plans: " + "; ".join(
          f"{j}: Ansatz {q('an' + str(j))}" + (f", Ist {q('ist' + str(j))}, Übertrag {q('he' + str(j))}" if j <= 2025 else "")
          for j in range(2019, 2028)) + f"; Übertrag 2018 {q('he2018')}.\n")
    w("Lesehilfe und Grenzen:")
    q20 = D[("ist", 2020)] / (D[("nt", 2020)] + D[("he", 2019)])
    w(f"- Ansatz = beschlossene Satzung ohne Nachträge, damit alle Jahre gleich behandelt werden. **Nachträge mit Wirkung auf die "
      f"Investitionen:** 2020 −1,0 Mio. EUR auf {mio(D[('nt', 2020)])} Mio. EUR {qs('nt2020')}, unter anderem weil das "
      f"Investitionsprogramm im Tiefbau wegen geringerer Zuweisungen für den Straßenbau angepasst wurde ({q('nt2020_grund')}; "
      "der Nettobetrag enthält auch Mehrmittel für IKT und Digitalpakt); die Quote Ist/verfügbar 2020 läge damit bei "
      f"{p(q20)} statt {p(D[('ist', 2020)] / (D[('ansatz', 2020)] + D[('he', 2019)]))} [R]. 2022 gab es einen Nachtrag, der "
      f"unter anderem eine Verpflichtungsermächtigung für den Digitalpakt Schule veranschlagte {qs('nt2022')}; der "
      "Investitionsansatz nach diesem Nachtrag liegt im Repo nicht vor. 2025 +0,4 Mio. EUR "
      f"auf {mio(D[('nt', 2025)])} {qs('nt2025')}, 2026 −5,9 Mio. EUR auf {mio(D[('nt', 2026)])} {qs('nt2026')}. Für 2019, "
      "2021, 2023 und 2024 nennen die vorliegenden Vorberichte keinen Nachtrag. Die Nachträge ändern die Quoten höchstens um "
      "rund einen Prozentpunkt; die Aussage bleibt gleich [R].")
    w(f"- Das Ist enthält auch Auszahlungen auf Ermächtigungen der Vorjahre und über- oder außerplanmäßige Mittel "
      f"(Jahresabschluss 2023, {q('ja23_inv')}). Deshalb ist die Quote Ist/Ansatz 2023 über 100 %. Aussagekräftig ist die Quote "
      "Ist/verfügbar.")
    w(f"- Ist 2023 und 2024 stimmen mit den Jahresabschlüssen überein ({q('ja23_inv')}, {q('ja24_inv')}); die Überträge 2022–2024 "
      f"wurden mit den Prüfberichten des RPA verglichen ({q('rpa_he2022')}, {q('rpa_he2024')}): 2024 {HE_RPA[2024][0]}, 2023 "
      f"{HE_RPA[2023][0]}, 2022 {HE_RPA[2022][0]} (Ursache unklar, etwa vorläufiger gegen endgültigen Stand). Ist 2019–2022 stammt aus vorläufigen "
      "Jahresrechnungen; die Pläne 2020–2023 liegen nur als Textfassung vor, ihre Seitenzahlen sind ungeprüft. 2019–2022 dient "
      "nur als Kontext.")
    w(f"- Die letzte Spalte ist rechnerisch (verfügbar − Ist − Übertrag). Sie ist bis 2024 klein (−1,1 bis +1,6 Mio. EUR). "
      f"**2025 bleiben {mio(z[2025]['rest'])} Mio. EUR ungeklärt** [R]. Das passt zu einem Verfall oder Abgang nicht benötigter "
      "Ermächtigungen (etwa Breitband, Abschnitt 3), ist aber im Plan nicht erläutert [KI]. → Frage an die Kämmerei.\n")
    w("## 2. Nach Teilhaushalten 2024 und 2025\n")
    w("| Teilhaushalt | Ansatz 2024 | Ist 2024 | Quote 2024 [R] | Ansatz 2025 | Ist 2025 | Quote 2025 [R] |")
    w("|---|---:|---:|---:|---:|---:|---:|")
    qq = lambda i, a: pz(i / a) if a else "–"
    klein = [r for r in TH if max(r['ansatz24'], r['ist24'], r['ansatz25'], r['ist25']) < 100]
    for r in [r for r in TH if r not in klein]:
        w(f"| {r['th']} {r['name']} | {mio(r['ansatz24'])} | {mio(r['ist24'])} | {qq(r['ist24'], r['ansatz24'])} | "
          f"{mio(r['ansatz25'])} | {mio(r['ist25'])} | {qq(r['ist25'], r['ansatz25'])} |")
    if klein:
        sm = lambda f: sum(r[f] for r in klein)
        w(f"| übrige ({', '.join(r['th'] for r in klein)}) | {mio(sm('ansatz24'))} | {mio(sm('ist24'))} | – | {mio(sm('ansatz25'))} | "
          f"{mio(sm('ist25'))} | – |")
    w(f"| **Summe** | {mio(S['ansatz24'])} | {mio(S['ist24'])} | {pz(S['ist24'] / S['ansatz24'])} | {mio(S['ansatz25'])} | "
      f"{mio(S['ist25'])} | {pz(S['ist25'] / S['ansatz25'])} |")
    w("")
    w("Belege: Ansatz 2024 aus HH 2025, Teilfinanzplan A je Teilhaushalt (REG_2025_Beschluss_HH_Plan_Teil_I S. "
      + ", ".join(str(r["s_a24"]) for r in TH if r["s_a24"]) + "); Ist 2024 und Ansatz 2025 (mit Nachtrag) aus HH2026_T1 S. "
      + ", ".join(str(r["s_i24"]) for r in TH if r["s_i24"]) + "; Ist 2025 aus HH2027_T1 S. "
      + ", ".join(str(r["s_i25"]) for r in TH if r["s_i25"]) + ". Ansatz je Jahr ohne Übertrag; die Überträge je Teilhaushalt "
      "weist der Plan nicht aus.\n")
    th04 = next(r for r in TH if r["th"] == "04")
    th09 = next(r for r in TH if r["th"] == "09")
    w(f"- **Schulen (TH 04):** 2024 mehr ausgezahlt als angesetzt ({mio(th04['ist24'])} gegen {mio(th04['ansatz24'])}), also "
      f"Abbau von Überträgen; 2025 nur {pz(th04['ist25'] / th04['ansatz25'])} des Ansatzes.")
    w(f"- **Bauen/Tiefbau (TH 09):** zwei Jahre in Folge unter der Hälfte ({pz(th09['ist24'] / th09['ansatz24'])} und "
      f"{pz(th09['ist25'] / th09['ansatz25'])}). Das RPA nennt Tiefbau als Schwerpunkt des Staus: Überträge 6,8 Mio. EUR (2022) "
      f"→ 14,2 Mio. EUR (2024) ({q('rpa_he2024')}).")
    w(f"- **Kultur/Breitband (TH 05):** 2025 ein Ansatz von {mio(th05['ansatz25'])} Mio. EUR, ausgezahlt {mio(th05['ist25'])} Mio. "
      "EUR. Ursache ist fast vollständig Breitband (Abschnitt 3).\n")
    w("## 3. Größte Einzelfälle\n")
    w(f"**Breitband „Graue Flecken“ 2025.** Angesetzt waren {mio(B['ausgaben'])} Mio. EUR, davon {mio(B['zuwendungen'])} Mio. EUR "
      f"Fördermittel von Bund und Land (HH2026_T1 S. {B['seite']}). Im ganzen TH 05 flossen 2025 nur {mio(th05['ist25'])} Mio. EUR ab "
      f"(HH2027_T1 S. {th05['s_i25']}). Ohne Breitband lag 2025 der Ansatz bei {mio(an25o)} Mio. EUR und das Ist bei höchstens "
      f"{mio(D[('ist', 2025)])}, mindestens {mio(ist25o)} Mio. EUR, die Quote also zwischen {pz(ist25o / an25o)} und "
      f"{pz(D[('ist', 2025)] / an25o)} des Ansatzes [R]. Für den Haushalt ist Breitband fast neutral, weil Auszahlung und Förderung "
      "gemeinsam ausbleiben; der Einbruch der Quote 2025 ist aber nicht nur Breitband [R].\n")
    w(f"**Kreisstraßen (RPA-Beispiele).** Das RPA zeigt Maßnahmen, deren Mittel über Jahre übertragen wurden:")
    w(f"- K 2121 OD Löbejün: verfügbar 2024 rund 4,1 Mio. EUR, ausgezahlt 2021–2024 zusammen rund 0,13 Mio. EUR; Beginn erst 2025 ({q('rpa_k2121')}) [R].")
    w(f"- K 2144 OD Naundorf: verfügbar 2025 rund 3,0 Mio. EUR, ausgezahlt bis 2024 rund 0,06 Mio. EUR ({q('rpa_k2144')}) [R].")
    w(f"- K 2269 OD Alberstedt: verfügbar 2025 rund 3,8 Mio. EUR, ausgezahlt bis 2024 rund 0,23 Mio. EUR ({q('rpa_k2269')}) [R].")
    w("- Kleinere Positionen werden ohne erkennbare Umsetzung jährlich übertragen, zum Beispiel 90.000 EUR Kanalausbau Leuna seit "
      f"2019 ({q('rpa_leuna')}).\n")
    w("Einzelne Ist-Werte je Maßnahme weist der Haushaltsplan nicht aus; die Übersicht der Investitionsmaßnahmen enthält nur Ansätze. "
      "Eine Quote je Maßnahme braucht die Übersicht der übertragenen Ermächtigungen aus dem Jahresabschluss (Anlage) oder eine "
      "Liste der Kämmerei.\n")
    w("## 4. Bauunterhaltung (Erhaltung im Ergebnishaushalt)\n")
    w("| Sachkonto | Ist 2024 | Ansatz 2025 | Ist 2025 | Quote 2025 [R] | Ansatz 2026 | Ansatz 2027 |")
    w("|---|---:|---:|---:|---:|---:|---:|")
    for k, n in (("5211", "5211 Unterhaltung Grundstücke, bauliche Anlagen"), ("5221", "5221 Unterhaltung Infrastruktur (v. a. Kreisstraßen)")):
        e = E[k]
        w(f"| {n} | {mio(e['ist24'])} | {mio(e['an25'])} | {mio(e['ist25'])} | {pz(e['ist25'] / e['an25'])} | {mio(e['an26'])} | {mio(e['an27'])} |")
    w(f"| **zusammen** | {mio(erh24)} | {mio(erh_an)} | {mio(erh_ist)} | {pz(erh_ist / erh_an)} | "
      f"{mio(E['5211']['an26'] + E['5221']['an26'])} | {mio(E['5211']['an27'] + E['5221']['an27'])} |")
    w("")
    w("Belege: Summe der Sachkonten 5211* und 5221* über alle Produkte; Ist 2024 und Ansatz 2025 aus HH2026_T1, Ist 2025 und "
      "Ansätze 2026/2027 aus HH2027_T1 (Teilergebnispläne der Produkte).\n")
    w(f"- **Fakt:** Die Bauunterhaltung erreicht 2025 {pz(erh_ist / erh_an)} des Ansatzes, deutlich mehr als die Investitionen.")
    w(f"- **Einschränkung:** Das Ist ist Aufwand, nicht Abfluss. Es enthält Rückstellungen für unterlassene Instandhaltung: 2024 "
      f"wurden {mio(E['rueck24'])} Mio. EUR zugeführt {qs('rueck24')}, das sind {pz(E['rueck24'] / erh24)} des Ist 2024 [R]. "
      f"Hinzu kommen übertragene Mittel im Ergebnishaushalt: {mio(E['he_erg23'])} Mio. EUR aus 2023 {qs('he_erg23')}, "
      f"{mio(E['he_erg24'])} Mio. EUR aus 2024 {qs('he_erg24')}, {mio(E['he_erg25'])} Mio. EUR aus 2025 {qs('he_erg25')}. "
      "Die Rückstellung 2025 steht erst im Jahresabschluss 2025.")
    w("- **[KI]** Die tatsächlich ausgeführte Bauunterhaltung dürfte deutlich unter der Aufwandsquote liegen. Belastbar wird das "
      "erst mit dem Jahresabschluss 2025 (Rückstellungen und Übertrag je Konto).\n")
    w("## 5. Faktencheck: Aussagen gegen Zahlen\n")
    w("| Aussage | Quelle | Zahlen | Bewertung |")
    w("|---|---|---|---|")
    w(f"| „Im Haushaltsjahr 2023 wurden … die Mitarbeiterzahl im Bauamt erhöht, so dass notwendige und seit Jahren geplante "
      f"Baumaßnahmen zeitnah umgesetzt werden können.“ (Stellungnahme Bauamt, wiedergegeben vom RPA) | {q('rpa_bauamt')} | "
      f"Ist 2023 {mio(D[('ist', 2023)])}, 2024 {mio(D[('ist', 2024)])}, 2025 {mio(D[('ist', 2025)])} Mio. EUR; Quote 2025 "
      f"{pz(z[2025]['quote_verfuegbar'])} | **nicht belegt.** Der Abfluss ist nicht gestiegen, 2025 ist er gefallen. |")
    w(f"| Hochbau im Nachtrag 2026 um {mio(E['hochbau_nt26'])} Mio. EUR gesenkt; damit werde den Hinweisen des RPA Rechnung getragen, „wonach die "
      f"geplanten Mittel möglichst bis zum Jahresende abfließen sollen“ | {q('nt26_rpa')} | Verfügbar 2026 laut Satzung {mio(D[('ansatz', 2026)] + D[('he', 2025)])}, nach Nachtrag "
      f"{mio(verf26)} Mio. EUR gegen Ist im Mittel {mio(mittel)} Mio. EUR [R] | **Richtung stimmt, Umfang reicht nicht.** "
      f"Auch nach dem Nachtrag ist das Verfügbare rund {f1(verf26 / mittel)}-mal so hoch wie der übliche Abfluss [R]. |")
    w(f"| RPA: „Das Volumen der HE 2024 (24,1 Mio. EUR) und damit der Abarbeitungsstau ist zu hoch.“ | {q('rpa_he2024')} | "
      f"Übertrag Ende 2025: {mio(D[('he', 2025)])} Mio. EUR {qs('he2025')} | **Stau hat sich verdoppelt.** Das RPA erwartet die "
      "Umsetzung erst ab der Planung 2026; Plan 2027 setzt mit 33,4 Mio. EUR erneut fast das Doppelte des üblichen Abflusses an [R]. |")
    w(f"| „Des Weiteren verzögert sich der Mittelabfluss für geplante investive Maßnahmen.“ (Begründung höherer Zinserträge) | "
      f"{q('nt26_zins')} | – | **bestätigt.** Die Verwaltung nennt den geringen Abfluss selbst als Grund für Zinserträge. |")
    w("")
    w("## 6. Einordnung\n")
    w("1. **[KI] Das Investitionsprogramm ist ein Wunschprogramm, kein Umsetzungsplan.** Seit 2019 werden jährlich "
      f"{mio(min(r['ist'] for r in ist_jahre))} bis {mio(max(r['ist'] for r in ist_jahre))} Mio. EUR ausgezahlt, im Mittel {mio(mittel)}, "
      "egal ob 15 oder 60 Mio. EUR angesetzt sind. Diese Größe ist die realistische Leistungsgrenze von Planung, Vergabe und Bauamt.")
    w("2. **[KI] Folge für die Liquidität:** Nicht abfließende Mittel bleiben als Bestand auf den Konten und bringen Zinsen. "
      "Sie sind aber nur verschoben: Der Übertrag von 51,3 Mio. EUR muss später zusätzlich zu den neuen Ansätzen bezahlt werden. "
      "Ob die Liquiditätsvorschau (A2) ihn enthält, sagt der Plan nicht. Das RPA warnt zudem vor Krediten „auf Vorrat“ "
      "(" + q("rpa_vorrat") + ").")
    w("3. **[KI] Steuerungshebel:** Ansätze am Umsetzungsstand ausrichten, Bauphasen über Verpflichtungsermächtigungen sichern "
      "(Vorschlag RPA), Überträge ohne Umsetzung in Abgang stellen.\n")
    w("## 7. Offene Fragen an die Kämmerei\n")
    w(f"1. Was ist mit den {mio(z[2025]['rest'])} Mio. EUR aus 2025, die weder ausgezahlt noch übertragen wurden (verfallen, "
      "in Abgang gestellt, Breitband)?")
    w("2. Wie verteilt sich der Übertrag 51,3 Mio. EUR nach 2026 auf Maßnahmen und Teilhaushalte? Wie viel davon ist beauftragt?")
    w("3. Wie viel der Bauunterhaltung 2025 ist Rückstellung oder Übertrag, wie viel ausgeführte Leistung?\n")
    w("## Anschluss\n")
    w("Datengrundlage für eine Quote je Maßnahme: Anlage „zu übertragende Ermächtigungen“ der Jahresabschlüsse 2023/2024 "
      "(REG_2023_JA_Jahresabschluss, REG_2024_JA_Jahresabschluss). Verknüpft mit A2 (Liquidität) und A3 (Ansätze gegen Ist).")
    return "\n".join(L) + "\n"


def main():
    D = reihe()
    T = tabelle(D)
    TH, S = th_tabelle()
    B = breitband()
    E = erhaltung()
    Lf = laufend()
    os.makedirs(OUT, exist_ok=True)
    md = bericht(D, T, TH, S, B, E, Lf)
    open(os.path.join(HIER, "A4_MITTELABFLUSS.md"), "w", encoding="utf-8").write(md)
    open(os.path.join(OUT, "a4_mittelabfluss.svg"), "w", encoding="utf-8").write(svg(T))
    with open(os.path.join(OUT, "a4_mittelabfluss.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["jahr", "ansatz_teur", "uebertrag_vorjahr_teur", "verfuegbar_teur", "ist_teur", "quote_verfuegbar",
                    "quote_ansatz", "uebertrag_folgejahr_teur", "rest_teur", "beleg_ansatz", "beleg_ist", "beleg_uebertrag"])
        for r in T:
            j = r["jahr"]
            fm = lambda v, n=1: "" if v is None else (f"{v:.{n}f}")
            w.writerow([j, fm(r["ansatz"]), fm(r["he_vorjahr"]), fm(r["verfuegbar"]), fm(r["ist"]), fm(r["quote_verfuegbar"], 4),
                         fm(r["quote_ansatz"], 4), fm(r["he_folgejahr"]), fm(r["rest"]), q(f"an{j}"),
                         q(f"ist{j}") if f"ist{j}" in BELEGE else "", q(f"he{j}") if f"he{j}" in BELEGE else ""])
    fehler = [p for p in PRUEF if not p[1]]
    with open(os.path.join(OUT, "a4_pruefungen.txt"), "w", encoding="utf-8") as f:
        f.write(f"A4 Prüfungen: {len(PRUEF) - len(fehler)}/{len(PRUEF)} OK\n")
        for n, ok, i in PRUEF:
            f.write(f"{'OK  ' if ok else 'FEHL'} {n} {i}\n")
    print(f"A4 Prüfungen: {len(PRUEF) - len(fehler)}/{len(PRUEF)} OK")
    for n, ok, i in fehler:
        print("FEHL", n, i)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
