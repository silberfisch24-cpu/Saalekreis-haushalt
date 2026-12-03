#!/usr/bin/env python3
"""T8 – Textbericht zum Haushaltsplan, von oben nach unten (Gesamt → Teilhaushalte → Ämter → Produkte).

Aufruf aus dem Repo-Root:  python3 -I analysen/gesamtbericht/erzeuge_bericht.py [--planjahr 2027] [--planstand Vorlage]

Erzeugt aus db/haushalt.sqlite (nur lesend):
  analysen/gesamtbericht/BERICHT_HH<jahr>.md          Textbericht (Fakten mit Seitenbeleg, Rechnungen gekennzeichnet)
  analysen/gesamtbericht/out/auffaelligkeiten.csv     alle Musterbefunde (E-011) mit Beleg
  analysen/gesamtbericht/out/produkte.csv             alle Produkte: Ergebnis je Spalte, Relevanz, Muster
  analysen/gesamtbericht/out/bericht_atlas.json       Textbausteine je Ebene/Schlüssel für den Haushaltsatlas (T2)
  analysen/gesamtbericht/out/pruefungen.txt           Abstimmungen (Summen, Textbelege)

Grundsätze (CLAUDE.md, 00_PROJEKTAUFTRAG): Jede Zahl stammt aus der DB und trägt dokument_id + Seite.
Kennzeichnung im Text: ohne Zusatz = Fakt aus dem Plan · [R] = Rechnung aus Planzahlen · [E] = Einstufung T5 (aufgabenart)
· [Muster] = regelbasierter Hinweis nach E-011 (kein Urteil) · [KI] = KI-Einschätzung (nur Abschnitt 6, nicht Teil der Datenbasis).
Die Texte sind Bausteine mit festen Regeln, damit sie nach dem Beschluss und mit Vorjahren neu erzeugt werden können.
"""
import argparse
import csv
import hashlib
import json
import pathlib
import re
import sqlite3
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
HIER = pathlib.Path(__file__).resolve().parent
OUT = HIER / "out"

# Relevanzschwelle E-011 (Grundeinstellung): ≥ 50 TEUR und ≥ 5 % oder ≥ 250 TEUR
SCHWELLE_ABS = 50_000
SCHWELLE_PCT = 0.05
SCHWELLE_GROSS = 250_000
KENNZAHL_PCT = 0.20        # Ausreißer bei Kennzahlen der Produktblätter
MAX_PRODUKTE_JE_TH = 5     # Produkte je Teilhaushalt im Bericht (vollständig in out/produkte.csv)
MAX_MUSTER_JE_TH = 4

TH_VERWEIS = {  # Vertiefung in anderen Threads (nur Verweis, keine Zahlenübernahme)
    "02": "Personal/Querbudget 99-1: [`analysen/personal/BERICHT.md`](../personal/BERICHT.md) (T4)",
    "04": "Einstufung Schulträgerschaft: [`analysen/aufgabenart/BERICHT.md`](../aufgabenart/BERICHT.md) (T5)",
    "05": "Freiwillige Leistungen: [`analysen/aufgabenart/BERICHT.md`](../aufgabenart/BERICHT.md) (T5)",
    "06": "Freiwillige Leistungen/Zuschüsse: [`analysen/aufgabenart/BERICHT.md`](../aufgabenart/BERICHT.md) (T5)",
    "07": "Jugendhilfe im Detail: [`analysen/jugendhilfe/BERICHT.md`](../jugendhilfe/BERICHT.md) (T3)",
    "10": "Kreisumlage/FAG/Leuna: [`analysen/leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md`]"
          "(../leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md) (T7)",
}

ZEILEN_ERTRAG = range(1, 9)
ZEILEN_AUFWAND = range(10, 17)


# ---------------------------------------------------------------- Format-Helfer
def de(x, nk=1):
    x = round(x, nk) + 0.0  # kein „−0,0“
    s = f"{x:,.{nk}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".").replace("-", "−")


def teur(eur, nk=1, vz=False):
    if eur is None:
        return "–"
    s = de(eur / 1000, nk)
    if vz and eur > 0:
        s = "+" + s
    return s


def mio(eur, nk=1, vz=False):
    s = de(eur / 1e6, nk)
    if vz and eur > 0:
        s = "+" + s
    return s


def pct(neu, alt, vz=True):
    if not alt:
        return "neu" if neu else "±0"
    p = (neu - alt) / abs(alt) * 100
    s = de(p, 1) + " %"
    return ("+" + s) if (vz and p > 0) else s


def relevant(delta, basis):
    d = abs(delta)
    if d >= SCHWELLE_GROSS:
        return True
    if d >= SCHWELLE_ABS:
        return (not basis) or d / abs(basis) >= SCHWELLE_PCT
    return False


def saldo_wort(v):
    return "Überschuss" if v > 0 else "Zuschussbedarf"


def bewegung(neu, alt):
    """Richtung aus Sicht des Kreishaushalts: Ergebnis (Z. 25) steigt = Verbesserung."""
    if neu > alt:
        return "verbessert sich"
    if neu < alt:
        return "verschlechtert sich"
    return "bleibt gleich"


def S(seite, dok=None, doc_default="HH2027_T1"):
    if seite is None:
        return ""
    if dok and dok != doc_default:
        return f"{dok} S. {seite}"
    return f"S. {seite}"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------- Daten laden
class Daten:
    def __init__(self, con, planjahr, planstand):
        self.con = con
        self.pj = planjahr
        self.ps = planstand
        self.jahre = [r[0] for r in con.execute(
            "SELECT DISTINCT jahr FROM wert WHERE planjahr=? AND planstand=? AND plan='Ergebnisplan' AND ebene='gesamt' "
            "ORDER BY jahr", (planjahr, planstand))]
        self.Y_IST, self.Y_VJ, self.Y, self.Y_END = planjahr - 2, planjahr - 1, planjahr, max(self.jahre)
        self.dok = con.execute("SELECT DISTINCT dokument_id FROM wert WHERE planjahr=? AND planstand=? AND ebene='gesamt'",
                               (planjahr, planstand)).fetchone()[0]
        self._lade()

    def _q(self, sql, *a):
        return self.con.execute(sql, a).fetchall()

    def _lade(self):
        pj, ps = self.pj, self.ps
        # Gesamt
        self.G = defaultdict(dict)
        self.G_pos = {}
        for z, pos, j, b, s in self._q(
                "SELECT zeile_nr,position,jahr,betrag_eur,seite FROM wert WHERE planjahr=? AND planstand=? "
                "AND plan='Ergebnisplan' AND ebene='gesamt'", pj, ps):
            self.G[z][j] = (b, s)
            self.G_pos[z] = pos
        self.F = defaultdict(dict)
        self.F_pos = {}
        for ber, z, pos, j, b, s in self._q(
                "SELECT bereich,zeile_nr,position,jahr,betrag_eur,seite FROM wert WHERE planjahr=? AND planstand=? "
                "AND plan='Finanzplan' AND ebene='gesamt'", pj, ps):
            self.F[z][j] = (b, s)
            self.F_pos[z] = pos
        # Teilhaushalte
        self.TH = {}
        for kz, bez in self._q("SELECT budget_kz,bezeichnung FROM budget WHERE haushaltsjahr=? AND art='Fachbudget' "
                               "ORDER BY budget_kz", pj):
            self.TH[kz] = bez
        self.B = defaultdict(lambda: defaultdict(dict))
        for kz, z, j, b, s in self._q(
                "SELECT budget_kz,zeile_nr,jahr,betrag_eur,seite FROM wert WHERE planjahr=? AND planstand=? "
                "AND plan='Ergebnisplan' AND ebene='budget'", pj, ps):
            self.B[kz][z][j] = (b, s)
        self.BF = defaultdict(lambda: defaultdict(dict))
        for kz, ber, z, j, b, s in self._q(
                "SELECT budget_kz,bereich,zeile_nr,jahr,betrag_eur,seite FROM wert WHERE planjahr=? AND planstand=? "
                "AND plan='Finanzplan' AND ebene='budget'", pj, ps):
            self.BF[kz][(ber, z)][j] = (b, s)
        # Ämter (Berechtigungsbudgets)
        self.AMT = {kz: bez for kz, bez in self._q(
            "SELECT budget_kz,bezeichnung FROM budget WHERE haushaltsjahr=? AND art='Berechtigungsbudget' ORDER BY budget_kz", pj)}
        self.AMT_SEITE = {kz: s for kz, s in self._q(
            "SELECT budget_kz,seite FROM budget WHERE haushaltsjahr=? AND art='Berechtigungsbudget'", pj)}
        self.AMT_PROD = defaultdict(list)
        self.PROD_AMT = defaultdict(list)
        for kz, p in self._q("SELECT budget_kz,produkt_nr FROM budget_produkt WHERE haushaltsjahr=? ORDER BY 1,2", pj):
            if kz in self.AMT:
                self.AMT_PROD[kz].append(p)
                self.PROD_AMT[p].append(kz)
        # Produkte
        self.PM = {}
        for p, bez, kz, s1, s2, rb in self._q(
                "SELECT produkt_nr,bezeichnung,budget_kz,seite_von,seite_bis,rechtsbindungsgrad FROM produkt "
                "WHERE haushaltsjahr=?", pj):
            self.PM[p] = dict(bez=bez, th=kz, s1=s1, s2=s2, rb=rb)
        self.P = defaultdict(lambda: defaultdict(dict))
        for p, z, j, b, s in self._q(
                "SELECT produkt_nr,zeile_nr,jahr,betrag_eur,seite FROM wert WHERE planjahr=? AND planstand=? "
                "AND plan='Ergebnisplan' AND ebene='produkt'", pj, ps):
            self.P[p][z][j] = (b, s)
        self.PRODS = sorted(self.P)
        # Konten
        self.K = defaultdict(dict)
        self.K_meta = {}
        for p, k, z, pos, j, b, s in self._q(
                "SELECT produkt_nr,sachkonto,zeile_nr,position,jahr,betrag_eur,seite FROM wert WHERE planjahr=? "
                "AND planstand=? AND plan='Ergebnisplan' AND ebene='konto'", pj, ps):
            self.K[(p, k)][j] = (b, s)
            self.K_meta[(p, k)] = (z, pos)
        # Einstufung T5
        self.AA = {s: (kat, kz) for s, kat, kz in self._q(
            "SELECT schluessel,kategorie,kennzeichnung FROM aufgabenart WHERE ebene='produkt'")}
        # Kennzahlen der Produktblätter
        self.KZ = defaultdict(dict)
        for p, kn, j, w, e, s in self._q(
                "SELECT produkt_nr,kennzahl,jahr,wert,einheit,seite FROM kennzahl WHERE planjahr=? AND planstand=? "
                "AND tabelle='Kennzahlen' AND produkt_nr IS NOT NULL", pj, ps):
            self.KZ[(p, kn)][j] = (w, e, s)
        self.GZ = defaultdict(dict)
        for p, kn, j, w, e, s in self._q(
                "SELECT produkt_nr,kennzahl,jahr,wert,einheit,seite FROM kennzahl WHERE planjahr=? AND planstand=? "
                "AND tabelle='Grundzahlen' AND produkt_nr IS NOT NULL", pj, ps):
            self.GZ[(p, kn)][j] = (w, e, s)
        # Seitentexte (für Vorberichtsaussagen und Textbelege)
        self.seiten = {(d, s): t for d, s, t in self._q(
            "SELECT dokument_id,seite,text FROM seite WHERE verfahren='pdfplumber' AND dokument_id=?", self.dok)}

    # Zugriffe
    def g(self, z, j):
        return self.G[z].get(j, (0.0, None))[0]

    def gs(self, z):
        return next((s for b, s in self.G[z].values() if s), None)

    def f(self, z, j):
        return self.F[z].get(j, (0.0, None))[0]

    def fs(self, z):
        return next((s for b, s in self.F[z].values() if s), None)

    def b(self, kz, z, j):
        return self.B[kz][z].get(j, (0.0, None))[0]

    def bs(self, kz, z=25):
        return next((s for b, s in self.B[kz][z].values() if s), None)

    def p(self, pnr, z, j):
        return self.P.get(pnr, {}).get(z, {}).get(j, (0.0, None))[0]

    def ps_(self, pnr, z=25):
        return next((s for b, s in self.P.get(pnr, {}).get(z, {}).values() if s), None)

    def k(self, key, j):
        return self.K[key].get(j, (0.0, None))[0]

    def ks(self, key):
        return next((s for b, s in self.K[key].values() if s), None)


# ---------------------------------------------------------------- Prüfungen
def pruefungen(D):
    out = []
    ok = True
    for j in D.jahre:
        sb = sum(D.b(kz, 25, j) for kz in D.TH)
        sg = D.g(22, j)
        stimmt = abs(sb - sg) < 1
        ok &= stimmt
        out.append(f"{'OK ' if stimmt else 'ABW'} Summe Teilhaushalte Z.25 = Gesamt Z.22, {j}: {sb:,.2f} / {sg:,.2f}")
        sp = sum(D.p(p, 25, j) for p in D.PRODS)
        stimmt = abs(sp - sg) < 1
        ok &= stimmt
        out.append(f"{'OK ' if stimmt else 'ABW'} Summe Produkte Z.25 = Gesamt Z.22, {j}: {sp:,.2f}")
    for kz in D.TH:
        for j in (D.Y_VJ, D.Y):
            sp = sum(D.p(p, 25, j) for p in D.PRODS if D.PM.get(p, {}).get("th") == kz)
            stimmt = abs(sp - D.b(kz, 25, j)) < 1
            ok &= stimmt
            if not stimmt:
                out.append(f"ABW Teilhaushalt {kz} {j}: Produkte {sp:,.2f} ≠ Budget {D.b(kz, 25, j):,.2f}")
    out.append(f"{'OK ' if ok else 'ABW'} Produkte je Teilhaushalt = Teilergebnisplan Z.25 ({D.Y_VJ}, {D.Y})")
    # Konten nur aus dem Ergebnisplan: Summe der Konten je Produkt = Produktzeilen Z.9/Z.17 (schützt vor Doppelzählung
    # mit Konten der Anlagen Erhaltung/Investition, die dieselben Sachkonten tragen; Befund P zu PR #26)
    abw = []
    for pnr in D.PRODS:
        for j in D.jahre:
            for zeilen, zsum in ((ZEILEN_ERTRAG, 9), (ZEILEN_AUFWAND, 17)):
                sk = sum(D.k(key, j) for key in D.K if key[0] == pnr and D.K_meta[key][0] in zeilen)
                if abs(sk - D.p(pnr, zsum, j)) >= 1:
                    abw.append(f"{pnr} {j} Z.{zsum}: Konten {sk:,.2f} ≠ Produkt {D.p(pnr, zsum, j):,.2f}")
    ok &= not abw
    out.extend("ABW " + a for a in abw[:20])
    out.append(f"{'OK ' if not abw else 'ABW'} Kontensumme je Produkt = Produktzeilen Z.9/Z.17, alle Jahre "
               f"({len(D.PRODS)} Produkte, nur plan='Ergebnisplan')")
    # Textbelege
    tb = {}
    for r in csv.DictReader(open(HIER / "textbelege.csv", encoding="utf-8"), delimiter=";"):
        t = D.seiten.get((r["dokument_id"], int(r["seite"])), "")
        gefunden = norm(r["zitat"]) in norm(t)
        ok &= gefunden
        out.append(f"{'OK ' if gefunden else 'FEHLT'} Textbeleg {r['id']} {r['dokument_id']} S. {r['seite']}")
        tb[r["id"]] = r
    return ok, out, tb


# ---------------------------------------------------------------- Vorberichtsaussagen je Amt
RE_VB = re.compile(r"(?:Der|Das) (Zuschuss|Überschuss|Budget) im Budget ([0-9]{2}(?:-[0-9])?) "
                   r"(erhöht|verringert) sich (?:zum|gegenüber dem) Vorjahr um ([0-9.]+,[0-9]) TEUR|"
                   r"Das Budget ([0-9]{2}(?:-[0-9])?) hat zum Vorjahr einen (Mehrbedarf|Minderbedarf) von ([0-9.]+,[0-9]) TEUR|"
                   r"Der (Zuschuss|Überschuss) im Budget ([0-9]{2}(?:-[0-9])?) (erhöht|verringert) sich um ([0-9.]+,[0-9]) TEUR")


def vorbericht_aussagen(D):
    """Kernsatz der Verwaltung je Berechtigungsbudget (Vorbericht, Budget ohne Querbudgets)."""
    res = {}
    for (dok, s), t in sorted(D.seiten.items(), key=lambda x: x[0][1]):
        if s > 125:
            continue
        for m in RE_VB.finditer(norm(t)):
            kz = m.group(2) or m.group(5) or m.group(9)
            if kz and kz not in res:
                res[kz] = (norm(m.group(0)), s)
    return res


# ---------------------------------------------------------------- Muster nach E-011 (nur Plan-interne Hinweise)
def muster_produkte(D):
    """Regelbasierte Hinweise je Produkt/Konto. Kein Urteil; Belege je Zeile."""
    Y_IST, Y_VJ, Y, Y_END = D.Y_IST, D.Y_VJ, D.Y, D.Y_END
    fipla = [j for j in D.jahre if j > Y]
    befunde = []

    def add(ebene, schl, th, muster, text, betrag, seite):
        befunde.append(dict(ebene=ebene, schluessel=schl, teilhaushalt=th, muster=muster, text=text,
                            betrag_eur=round(betrag, 2), dokument_id=D.dok, seite=seite))

    for pnr in D.PRODS:
        th = D.PM.get(pnr, {}).get("th")
        s = D.ps_(pnr)
        e = {j: D.p(pnr, 25, j) for j in D.jahre}
        bez = D.PM.get(pnr, {}).get("bez", "")
        # Vorzeichenwechsel des Ergebnisses
        if e[Y_VJ] and e[Y] and (e[Y_VJ] > 0) != (e[Y] > 0) and relevant(e[Y] - e[Y_VJ], e[Y_VJ]):
            add("produkt", pnr, th, "Vorzeichenwechsel",
                f"{pnr} {bez}: Ergebnis wechselt von {teur(e[Y_VJ])} ({Y_VJ}) zu {teur(e[Y])} TEUR ({Y})", e[Y] - e[Y_VJ], s)
        # Einmaleffekt/Spitze im Planjahr
        if fipla:
            n = fipla[0]
            d1, d2 = e[Y] - e[Y_VJ], e[n] - e[Y]
            if relevant(d1, e[Y_VJ]) and relevant(d2, e[Y]) and (d1 > 0) != (d2 > 0):
                add("produkt", pnr, th, "Spitze im Planjahr",
                    f"{pnr} {bez}: {Y} weicht vom Vorjahr ({teur(d1, vz=True)}) und vom Folgejahr ({teur(-d2, vz=True)}) "
                    f"in gleicher Richtung ab (Ergebnis {teur(e[Y_VJ])} → {teur(e[Y])} → {teur(e[n])} TEUR)", d1, s)
        # Abstand Ist → Plan (Hinweis auf Planungsgenauigkeit; Planungsfehler erst mit Vorjahresplänen prüfbar)
        if e[Y_IST] and relevant(e[Y] - e[Y_IST], e[Y_IST]) and relevant(e[Y_VJ] - e[Y_IST], e[Y_IST]) \
                and (e[Y] - e[Y_IST] > 0) == (e[Y_VJ] - e[Y_IST] > 0) \
                and abs(e[Y] - e[Y_IST]) >= SCHWELLE_GROSS:
            add("produkt", pnr, th, "Plan weit vom Ist",
                f"{pnr} {bez}: Ist {Y_IST} {teur(e[Y_IST])}, Ansätze {Y_VJ}/{Y} {teur(e[Y_VJ])}/{teur(e[Y])} TEUR – "
                f"beide Ansätze planen {'ungünstiger' if e[Y] < e[Y_IST] else 'günstiger'} als das letzte Ist "
                f"({Y}: {teur(e[Y] - e[Y_IST], vz=True)} TEUR)", e[Y] - e[Y_IST], s)
        # schleichende Entwicklung: jedes Jahr ungünstiger, Ist→Ende relevant und > 15 %
        folge = [e[j] for j in D.jahre]
        if all(b < a for a, b in zip(folge, folge[1:])) and e[Y_IST] < 0 and \
                (e[Y_END] - e[Y_IST]) / abs(e[Y_IST]) <= -0.15 and abs(e[Y_END] - e[Y_IST]) >= SCHWELLE_GROSS:
            add("produkt", pnr, th, "schleichend",
                f"{pnr} {bez}: Zuschussbedarf steigt in jedem Jahr {Y_IST}–{Y_END}, von {teur(-e[Y_IST])} auf "
                f"{teur(-e[Y_END])} TEUR ({pct(-e[Y_END], -e[Y_IST])})", e[Y_END] - e[Y_IST], s)

    # Konto-Ebene: neu / weggefallen; eingefrorene oder pauschale Finanzplanung
    for key in sorted(D.K):
        z, pos = D.K_meta[key]
        if z not in ZEILEN_ERTRAG and z not in ZEILEN_AUFWAND:
            continue
        pnr, kto = key
        th = D.PM.get(pnr, {}).get("th")
        v = {j: D.k(key, j) for j in D.jahre}
        s = D.ks(key)
        art = "Ertrag" if z in ZEILEN_ERTRAG else "Aufwand"
        if abs(v[Y_VJ]) < 1 and abs(v[Y]) >= SCHWELLE_GROSS:
            add("konto", f"{pnr}.{kto}", th, "neu",
                f"{pnr}.{kto} {pos} ({art}): neu mit {teur(v[Y])} TEUR in {Y} (Vorjahr 0)", v[Y], s)
        if abs(v[Y]) < 1 and abs(v[Y_VJ]) >= SCHWELLE_GROSS:
            add("konto", f"{pnr}.{kto}", th, "weggefallen",
                f"{pnr}.{kto} {pos} ({art}): {teur(v[Y_VJ])} TEUR in {Y_VJ}, {Y} kein Ansatz", -v[Y_VJ], s)
        if len(fipla) >= 2:
            fv = [v[j] for j in fipla]
            if abs(fv[0]) >= 1_000_000 and all(abs(x - fv[0]) < 1 for x in fv) and abs(v[Y] - fv[0]) >= 1 \
                    and relevant(fv[0] - v[Y], v[Y]):
                add("konto", f"{pnr}.{kto}", th, "Finanzplanung eingefroren",
                    f"{pnr}.{kto} {pos} ({art}): {fipla[0]}–{fipla[-1]} jeweils {teur(fv[0])} TEUR "
                    f"nach {teur(v[Y])} TEUR in {Y}", fv[0] - v[Y], s)
    return befunde


def amt_produktliste(D, prods, MP):
    """Alle Produkte des Amts, sortiert nach Veränderung; relevante (E-011) fett, unauffällige kurz."""
    Y_VJ, Y, Y_END = D.Y_VJ, D.Y, D.Y_END
    zeilen = []
    for p in sorted(prods, key=lambda p: -abs(D.p(p, 25, Y) - D.p(p, 25, Y_VJ))):
        a0, a1 = D.p(p, 25, Y_VJ), D.p(p, 25, Y)
        rel = relevant(a1 - a0, a0)
        ms = sorted({m["muster"] for m in MP if m["ebene"] == "produkt" and m["schluessel"] == p})
        name = f"{p} {D.PM.get(p, {}).get('bez', '')}"
        zeilen.append(f"- {'**' + name + '**' if rel else name}: {teur(a0)} → {teur(a1)} TEUR ({teur(a1 - a0, vz=True)}"
                      + (f", {pct(a1, a0)}" if rel else "") + f"); {Y_END}: {teur(D.p(p, 25, Y_END))} ({S(D.ps_(p))})"
                      + (f" · [Muster] {', '.join(ms)}" if ms else "") + ("" if rel else " · unauffällig"))
    return ("\n\nProdukte (Ergebnis Z. 25 " + f"{Y_VJ} → {Y}; fett = relevant nach E-011):\n\n" + "\n".join(zeilen)) if zeilen else ""


QB_KONTEN = {  # Querbudgets, deren Abgrenzung lt. S. 15 nur aus Sachkonto-Präfixen besteht → aus Konten nachrechenbar
    "99-2": (("4531", "4534", "4571", "4581"), ("5711", "5471")),
    "99-3": (("481100",), ("581100", "581102")),  # exakt lt. S. 15 (ohne 481101/581101)
}
RE_QB_BETRAG = re.compile(r"Budget - Zuschuss/Überschuss (-?[0-9.]+(?:,[0-9]+)?) (-?[0-9.]+(?:,[0-9]+)?) (-?[0-9.]+(?:,[0-9]+)?)")


def querbudget_texte(D, tb):
    """Kurztexte je Querbudget 99-n: Zweck/Abgrenzung (S. 15), Beträge lt. Vorbericht oder [R] aus Sachkonten."""
    zahl = lambda x: float(x.replace(".", "").replace(",", "."))
    res = {}
    qb = D._q("SELECT budget_kz,bezeichnung,zuordnung_roh,seite FROM budget WHERE haushaltsjahr=? AND art='Querbudget' "
              "ORDER BY budget_kz", D.pj)
    for kz, bez, zuo, s15 in qb:
        teile = [f"Querbudget {kz} {bez}. Abgrenzung lt. Übersicht Berechtigungsbudgets (S. {s15}): {norm(zuo or '')}."]
        prods = D._q("SELECT produkt_nr FROM budget_produkt WHERE haushaltsjahr=? AND budget_kz=?", D.pj, kz)
        if prods:
            teile.append("Zugeordnete Produkte: " + ", ".join(f"{p} {D.PM.get(p, {}).get('bez', '')} ({S(D.ps_(p))})"
                                                              for (p,) in prods) + ".")
        # Vorbericht: Abschnitt „Querbudget 99-n“ mit Zeile „Budget - Zuschuss/Überschuss Ist Vj-1, Plan Vj, Plan Pj“
        fund = None
        for (dok, sx), t in sorted(D.seiten.items(), key=lambda x: x[0][1]):
            if sx > 125:
                continue
            nt = norm(t)
            i = nt.find(f"{kz} ")
            j = nt.find("Querbudget " + kz)
            if j < 0:
                continue
            m = RE_QB_BETRAG.search(nt, j)
            if m:
                fund = (sx, [zahl(m.group(k)) for k in (1, 2, 3)], nt[m.end():m.end() + 400])
                break
        if fund:
            sx, (a, b, c), rest = fund
            teile.append(f"Vorbericht (Querbudget, Ergebnis {D.Y_IST} · Plan {D.Y_VJ} · Plan {D.Y}): {teur(a)} · {teur(b)} · "
                         f"**{teur(c)} TEUR**, {D.Y_VJ}→{D.Y} {teur(c - b, vz=True)} TEUR ({pct(c, b)}) (S. {sx}).")
            satz = re.match(r"\s*((?:Der|Das|Die) [^.]*?(?:Querbudget|Budget)[^.]*?[0-9],[0-9] TEUR)", rest)
            if satz:
                teile.append(f"Vorbericht: „{satz.group(1)}“ (S. {sx}).")
        elif kz in QB_KONTEN:
            ert, aufw = QB_KONTEN[kz]
            def summe(praef, j):
                return sum(D.k(key, j) for key in D.K
                           if (key[1] == praef if len(praef) == 6 else key[1].startswith(praef)))
            e = {j: sum(summe(x, j) for x in ert) - sum(summe(x, j) for x in aufw) for j in D.jahre}
            vol = {j: sum(summe(x, j) for x in aufw) for j in D.jahre}
            teile.append(f"Nachgerechnet aus den Sachkonten der Teilergebnispläne [R]: "
                         f"Erträge − Aufwendungen {teur(e[D.Y_IST])} ({D.Y_IST}) · {teur(e[D.Y_VJ])} ({D.Y_VJ}) · "
                         f"**{teur(e[D.Y])} TEUR** ({D.Y}) · {teur(e[D.Y_END])} ({D.Y_END}); Aufwendungen {D.Y} "
                         f"{teur(vol[D.Y])} TEUR.")
            if kz == "99-2" and "TB21" in tb:
                teile.append(f"Der Vorbericht nennt dieselben Werte als „Nettoabschreibungen inkl. Wertveränderungen“ "
                             f"(S. {tb['TB21']['seite']}).")
            if kz == "99-3":
                teile.append("Interne Leistungen gleichen sich im Gesamthaushalt aus (Erträge = Aufwendungen), sie verschieben "
                             "nur Kosten zwischen Produkten.")
        elif kz == "99-5" and "TB19" in tb:
            teile.append(f"Investives Querbudget, keine Ergebnisplanzeile. Der Vorbericht nennt für {D.Y} „{tb['TB19']['zitat']}“ "
                         f"und „{tb['TB20']['zitat']}“ (S. {tb['TB19']['seite']}).")
        if kz == "99-1":
            n = sum(1 for p in D.PRODS if D.p(p, 10, D.Y))
            teile.append(f"Betrifft {n} Produkte mit Personalaufwand im Ansatz {D.Y} [R]. Vertiefung: Bericht T4 Personal.")
        res[kz] = dict(bezeichnung=bez, teilhaushalt=None, produkte=[p for (p,) in prods], text=" ".join(teile),
                       vorbericht=dict(seite=fund[0]) if fund else None, art="Querbudget")
    return res


def umschichtung(D, kz):
    """Brutto-Bewegung der Produkte im Teilhaushalt vs. Nettoveränderung (Hinweis auf Umschichtung)."""
    prods = [p for p in D.PRODS if D.PM.get(p, {}).get("th") == kz]
    brutto = sum(abs(D.p(p, 25, D.Y) - D.p(p, 25, D.Y_VJ)) for p in prods)
    netto = D.b(kz, 25, D.Y) - D.b(kz, 25, D.Y_VJ)
    plus = sum(max(0, D.p(p, 25, D.Y) - D.p(p, 25, D.Y_VJ)) for p in prods)
    minus = sum(min(0, D.p(p, 25, D.Y) - D.p(p, 25, D.Y_VJ)) for p in prods)
    return brutto, netto, plus, minus


def kennzahl_ausreisser(D):
    res = []
    for (pnr, kn), werte in D.KZ.items():
        if D.Y_VJ not in werte or D.Y not in werte:
            continue
        a, e, s = werte[D.Y_VJ]
        n = werte[D.Y][0]
        if a and abs(n - a) / abs(a) >= KENNZAHL_PCT:
            res.append(dict(produkt=pnr, kennzahl=kn, alt=a, neu=n, einheit=e, seite=s,
                            th=D.PM.get(pnr, {}).get("th"), rel=(n - a) / abs(a)))
    # identische Werte in mehreren Produkten (Hinweis auf übernommene Planwerte)
    gleich = defaultdict(list)
    for (pnr, kn), werte in D.KZ.items():
        if D.Y_VJ in werte and werte[D.Y_VJ][0] not in (0, None):
            gleich[(norm(kn).replace("kostene ", "kosten "), werte[D.Y_VJ][0])].append((pnr, werte[D.Y_VJ][2]))
    kopien = [(k, v) for k, v in gleich.items() if len(v) >= 3]
    return sorted(res, key=lambda r: -abs(r["rel"])), kopien, kennzahl_nachrechnung(D)


def kennzahl_nachrechnung(D):
    """Kennzahl = Grundzahl A ÷ Grundzahl B? Wenn das in mindestens 3 Jahren aufgeht, werden die übrigen Jahre geprüft."""
    gz_p = defaultdict(list)
    for (p, kn) in D.GZ:
        gz_p[p].append(kn)
    res = []
    for (p, kn), kw in D.KZ.items():
        best = None
        for a in gz_p[p]:
            for b in gz_p[p]:
                if a == b:
                    continue
                passt, abw = [], []
                for j, (k, _, s) in kw.items():
                    if j < D.Y_VJ:  # Ist-Spalte: Kennzahlen teils anders abgegrenzt (Schuljahr), nur Planjahre prüfen
                        continue
                    if j not in D.GZ[(p, a)] or j not in D.GZ[(p, b)] or not D.GZ[(p, b)][j][0] or not k:
                        continue
                    r = D.GZ[(p, a)][j][0] / D.GZ[(p, b)][j][0]
                    (passt if abs(r - k) <= 0.005 * abs(k) + 0.01 else abw).append((j, k, r, s))
                if len(passt) >= 3 and (best is None or len(passt) > len(best[2])):
                    best = (a, b, passt, abw)
        if best and best[3]:
            a, b, passt, abw = best
            for j, k, r, s in abw:
                if abs(r - k) < 0.05 * abs(k):
                    continue
                res.append(dict(produkt=p, kennzahl=kn, jahr=j, gedruckt=k, nachgerechnet=r, zaehler=a, nenner=b,
                                passt_jahre=len(passt), seite=s, th=D.PM.get(p, {}).get("th")))
    return sorted(res, key=lambda r: -abs(r["gedruckt"] - r["nachgerechnet"]) / (abs(r["nachgerechnet"]) or 1))


# ---------------------------------------------------------------- Bericht
def bericht(D, tb, pruef_ok):
    Y_IST, Y_VJ, Y, Y_END = D.Y_IST, D.Y_VJ, D.Y, D.Y_END
    L = []
    w = L.append
    sp = f"{Y_IST} Ergebnis · {Y_VJ} Ansatz · {Y} Ansatz · {Y + 1}–{Y_END} Finanzplanung"
    dbhash = hashlib.sha256((ROOT / "db/haushalt.sqlite").read_bytes()).hexdigest()[:12]

    w(f"# Haushalt {Y} von oben nach unten – Textbericht")
    w("")
    w(f"> **Thread T8** · maschinell erzeugt mit `python3 -I analysen/gesamtbericht/erzeuge_bericht.py` aus "
      f"`db/haushalt.sqlite` (SHA-256 {dbhash}…). Planjahr {Y}, Planstand **{D.ps}** (BV 062/2026, Kreistag 09.12.2026). "
      f"Vergleichsspalten des Plans: {sp}. Keine Vorjahrespläne (E-007).")
    w(">")
    w(f"> **Belege:** „S.“ = PDF-Seite in `{D.dok}` (Haushaltsplan Teil I). Beträge in TEUR, wenn nicht anders angegeben. "
      "Ergebnis = Zeile 25 des Teilergebnisplans (nach interner Leistungsverrechnung); negativ = Zuschussbedarf.")
    w(">")
    w("> **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[E]** = Einstufung T5 "
      "(begründete Annahme) · **[Muster]** = regelbasierter Hinweis nach E-011, kein Urteil · **[KI]** = KI-Einschätzung, nur in "
      "Abschnitt 6, nicht Teil der Datenbasis. Die politische Bewertung bleibt Christian vorbehalten.")
    w(">")
    w(f"> **Relevanz (E-011):** Veränderung ≥ 50 TEUR und ≥ 5 % oder ≥ 250 TEUR. Abstimmungen: "
      f"{'alle grün' if pruef_ok else '**nicht alle grün**'} (`out/pruefungen.txt`).")
    w("")

    # ---------------- Kernaussagen
    erg = {j: D.g(22, j) for j in D.jahre}
    s_eg = D.gs(22)
    kum = sum(erg[j] for j in D.jahre if j > Y)
    fmb = {j: D.f(30, j) for j in D.jahre}
    s_fmb = D.fs(30)
    erstes_neg = next((j for j in D.jahre if fmb[j] < 0), None)
    th_delta = sorted(((D.b(kz, 25, Y) - D.b(kz, 25, Y_VJ), kz) for kz in D.TH))
    ku_key = next((k for k in D.K if k[1] == "418200"), None)

    w("## Auf einen Blick")
    w("")
    w(f"1. **Defizit in allen Planjahren.** Jahresergebnis {Y_IST} {mio(erg[Y_IST], vz=True)} Mio. EUR (Ist), "
      f"{Y_VJ} {mio(erg[Y_VJ])}, **{Y} {mio(erg[Y])}**, {Y_END} {mio(erg[Y_END])} Mio. EUR ({S(s_eg)}). "
      f"Die Fehlbeträge {Y + 1}–{Y_END} summieren sich auf {mio(kum)} Mio. EUR [R].")
    if "TB04" in tb and "TB05" in tb:
        w(f"2. **Die Rücklage reicht nach Plan nicht für {Y}.** Die ordentliche Rücklage liegt voraussichtlich bei 19.666,1 TEUR "
          f"zum 31.12.{Y_VJ}; nur mit einer erhofften Ergebnisverbesserung {Y_VJ} von ca. 10 Mio. EUR stünden ca. 30 Mio. EUR "
          f"zur Verfügung (S. {tb['TB04']['seite']}). Gegenüber dem Defizit {Y} von {teur(-erg[Y])} TEUR fehlen damit "
          f"{teur(-erg[Y] - 19_666_100)} TEUR ohne bzw. rund {teur(-erg[Y] - 30_000_000, 0)} TEUR mit dieser Annahme [R]. "
          f"Die Verwaltung schreibt selbst, der Ausgleich „wäre … zunächst nicht vollständig gesichert“ (S. {tb['TB02']['seite']}).")
    w(f"3. **Liquidität kippt {erstes_neg}.** Finanzmittelbestand am Jahresende {Y} {mio(fmb[Y])} Mio. EUR, "
      f"{erstes_neg} {mio(fmb[erstes_neg])}, {Y_END} **{mio(fmb[Y_END])} Mio. EUR** ({S(s_fmb)}). "
      f"Der Höchstbetrag der Liquiditätskredite in der Satzung {Y} beträgt 20,0 Mio. EUR (S. {tb['TB10']['seite']}).")
    zt = [x for x in sorted(th_delta) if x[0] < 0][:3]
    zp = [x for x in sorted(th_delta, reverse=True) if x[0] > 0][:2]
    kurz = lambda kz: D.TH[kz].split(",")[0]
    w(f"4. **Teilhaushalte {Y_VJ}→{Y}** [R]: Mehrbedarf vor allem in " + ", ".join(
        f"{kz} {kurz(kz)} ({teur(d, vz=True)})" for d, kz in zt) + "; Verbesserung vor allem in " + ", ".join(
        f"{kz} {kurz(kz)} ({teur(d, vz=True)})" for d, kz in zp) + " TEUR (Ergebnis Z. 25, Abschnitt 2).")
    if ku_key:
        w(f"5. **Kreisumlage:** {mio(D.k(ku_key, Y_IST))} Mio. EUR ({Y_IST}, Ist) → {mio(D.k(ku_key, Y_VJ))} ({Y_VJ}) → "
          f"**{mio(D.k(ku_key, Y))}** ({Y}) bei unveränderten Hebesätzen (S. {D.ks(ku_key)}, S. {tb['TB13']['seite']}); "
          f"Finanzplanung {Y + 1}/{Y + 2} je {mio(D.k(ku_key, Y + 1))}, {Y_END} {mio(D.k(ku_key, Y_END))} Mio. EUR. "
          f"Die Schwankung geht auf den Leuna-Effekt zurück (S. {tb['TB14']['seite']}; Vertiefung T7).")
    inv_a = D.f(22, Y)
    w(f"6. **Investitionen steigen deutlich:** Auszahlungen {mio(D.f(22, Y_VJ))} ({Y_VJ}) → **{mio(inv_a)} Mio. EUR** ({Y}) → "
      f"{mio(D.f(22, Y + 1))} ({Y + 1}); Kreditaufnahme {Y} {mio(D.f(25, Y))} Mio. EUR, Tilgung {mio(D.f(26, Y))} ({S(D.fs(22))}).")
    L.append("@@KERN_MUSTER@@")
    w("")

    # ---------------- 1 Gesamthaushalt
    w("## 1 Gesamthaushalt")
    w("")
    w(f"### 1.1 Ergebnisplan ({S(D.gs(9))})")
    w("")
    w(f"| Mio. EUR | {Y_IST} Ist | {Y_VJ} | **{Y}** | {Y_END} | Δ {Y_VJ}→{Y} | Δ {Y}→{Y_END} |")
    w("|---|---:|---:|---:|---:|---:|---:|")
    for z in (2, 5, 9, 10, 12, 13, 14, 16, 17, 22):
        name = D.G_pos.get(z, "")
        name = {22: "Jahresergebnis", 2: "Zuwendungen und allgemeine Umlagen", 5: "privatrechtl. Entgelte, Kostenerstattungen"}.get(z, name)
        fett = z in (9, 17, 22)
        f_ = (lambda s: f"**{s}**") if fett else (lambda s: s)
        w(f"| {f_(f'Z. {z} {name}')} | {mio(D.g(z, Y_IST))} | {mio(D.g(z, Y_VJ))} | {f_(mio(D.g(z, Y)))} | {mio(D.g(z, Y_END))} | "
          f"{mio(D.g(z, Y) - D.g(z, Y_VJ), vz=True)} ({pct(D.g(z, Y), D.g(z, Y_VJ))}) | "
          f"{mio(D.g(z, Y_END) - D.g(z, Y), vz=True)} ({pct(D.g(z, Y_END), D.g(z, Y))}) |")
    w("")
    # Kennzahlen Gesamt
    a17, a9 = D.g(17, Y), D.g(9, Y)
    w(f"**Strukturkennzahlen {Y}** [R]: Personalaufwand {de(D.g(10, Y) / a17 * 100)} % der ordentlichen Aufwendungen "
      f"({Y_IST}: {de(D.g(10, Y_IST) / D.g(17, Y_IST) * 100)} %, {Y_END}: {de(D.g(10, Y_END) / D.g(17, Y_END) * 100)} %); "
      f"Transferaufwand {de(D.g(13, Y) / a17 * 100)} %; Aufwandsdeckung durch Erträge {de(a9 / a17 * 100)} % "
      f"({Y_END}: {de(D.g(9, Y_END) / D.g(17, Y_END) * 100)} %)"
      + (f"; Kreisumlage {de(D.k(ku_key, Y) / a9 * 100)} % der ordentlichen Erträge" if ku_key else "") + ".")
    w("")
    w(f"Aufwand wächst {Y}→{Y_END} um {mio(D.g(17, Y_END) - a17, vz=True)} Mio. EUR, Erträge um "
      f"{mio(D.g(9, Y_END) - a9, vz=True)} Mio. EUR [R]. Größte Aufwandstreiber bis {Y_END}: Transferaufwand "
      f"{mio(D.g(13, Y_END) - D.g(13, Y), vz=True)}, Abschreibungen {mio(D.g(16, Y_END) - D.g(16, Y), vz=True)}, "
      f"Personal {mio(D.g(10, Y_END) - D.g(10, Y), vz=True)} Mio. EUR ({S(D.gs(13))}).")
    w("")

    # Treiber nach Sachkonto
    w(f"### 1.2 Was das Ergebnis {Y_VJ}→{Y} bewegt – nach Sachkonten über alle Produkte [R]")
    w("")
    agg = defaultdict(lambda: [0.0, 0.0, "", set(), 0])
    for key, werte in D.K.items():
        z, pos = D.K_meta[key]
        if z not in ZEILEN_ERTRAG and z not in ZEILEN_AUFWAND:
            continue
        vz = 1 if z in ZEILEN_ERTRAG else -1
        a = agg[key[1]]
        a[0] += vz * (D.k(key, Y) - D.k(key, Y_VJ))
        a[1] += vz * (D.k(key, Y_END) - D.k(key, Y))
        a[2] = pos
        a[3].add(D.ks(key))
        a[4] = z
    top = sorted(agg.items(), key=lambda kv: -abs(kv[1][0]))[:10]
    w(f"Ergebniswirkung (+ = entlastet den Haushalt, − = belastet). Summe über alle Produkte; Belege = Seiten der Teilergebnispläne.")
    w("")
    w(f"| Sachkonto | Bezeichnung | Wirkung {Y_VJ}→{Y} | Wirkung {Y}→{Y_END} | Belege |")
    w("|---|---|---:|---:|---|")
    for kto, (d1, d2, pos, seiten, z) in top:
        ss = sorted(s for s in seiten if s)
        beleg = ", ".join(f"S. {s}" for s in ss[:3]) + (f" u. a. ({len(ss)} S.)" if len(ss) > 3 else "")
        w(f"| {kto} | {pos[:60]} | {teur(d1, vz=True)} | {teur(d2, vz=True)} | {beleg} |")
    w("")

    # Finanzplan
    w(f"### 1.3 Finanzplan, Investitionen, Liquidität ({S(D.fs(16))}, Bestand {S(s_fmb)})")
    w("")
    w(f"| Mio. EUR | {Y_IST} Ist | {Y_VJ} | **{Y}** | {Y + 1} | {Y + 2} | {Y_END} |")
    w("|---|---:|---:|---:|---:|---:|---:|")
    for z, name in ((16, "Saldo laufende Verwaltungstätigkeit"), (19, "Einzahlungen Investitionen"),
                    (22, "Auszahlungen Investitionen"), (23, "Saldo Investitionstätigkeit"),
                    (25, "Kreditaufnahme"), (26, "Tilgung"), (28, "Änderung Finanzmittelbestand"),
                    (30, "Finanzmittelbestand Jahresende")):
        w(f"| Z. {z} {name} | " + " | ".join(
            (f"**{mio(D.f(z, j))}**" if j == Y else mio(D.f(z, j))) for j in D.jahre) + " |")
    w("")
    if "TB08" in tb and "TB09" in tb:
        w(f"- **Stimmigkeit Vorbericht** [Muster]: Der Text auf S. {tb['TB08']['seite']} nennt für {Y_END} einen Finanzmittelbestand "
          f"von „minus 85.098,6 TEUR“, die Tabelle derselben Seite und der Finanzplan ({S(s_fmb)}) "
          f"{teur(fmb[Y_END])} TEUR (Differenz {teur(fmb[Y_END] + 85_098_600, vz=True)} TEUR) [R].")
    w(f"- Liquiditätskredite sind ab dem Betrag von einem Fünftel der laufenden Einzahlungen genehmigungspflichtig "
      f"(§ 110 Abs. 3 KVG LSA, `docs/06_RECHTSGRUNDLAGEN.md` A.7). {Y_END}: ein Fünftel von {mio(D.f(8, Y_END))} Mio. EUR = "
      f"{mio(D.f(8, Y_END) / 5)} Mio. EUR, Fehlbestand {mio(-fmb[Y_END])} Mio. EUR [R].")
    w(f"- Ist der Haushalt nicht ausgeglichen, verlangt § 100 Abs. 3 KVG LSA ein Haushaltskonsolidierungskonzept (06, A.4). "
      f"Der Vorbericht: „{tb['TB06']['zitat']}“ (S. {tb['TB06']['seite']}); im Jahr {Y} keine allgemeine Deckungsreserve "
      f"(S. {tb['TB16']['seite']}).")
    w("")

    # ---------------- 2 Teilhaushalte
    VB = vorbericht_aussagen(D)
    w("## 2 Teilhaushalte")
    w("")
    w(f"| TH | Bezeichnung | {Y_IST} Ist | {Y_VJ} | **{Y}** | {Y_END} | Δ {Y_VJ}→{Y} | Δ {Y}→{Y_END} | Inv.-Saldo {Y} | Beleg |")
    w("|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for kz, bez in D.TH.items():
        e = {j: D.b(kz, 25, j) for j in D.jahre}
        inv = D.BF[kz].get(("inv", 16), {}).get(Y, (0, None))[0]
        w(f"| {kz} | {bez[:45]} | {teur(e[Y_IST])} | {teur(e[Y_VJ])} | **{teur(e[Y])}** | {teur(e[Y_END])} | "
          f"{teur(e[Y] - e[Y_VJ], vz=True)} ({pct(e[Y], e[Y_VJ])}) | {teur(e[Y_END] - e[Y], vz=True)} | {teur(inv)} | "
          f"{S(D.bs(kz))} |")
    w("")
    w(f"Summe der Teilhaushalte = Jahresergebnis des Gesamtergebnisplans in allen Spalten [R, `out/pruefungen.txt`]. "
      f"Δ-Vorzeichen: + = Verbesserung für den Kreishaushalt. Inv.-Saldo = Saldo Investitionstätigkeit des Teilfinanzplans.")
    w("")
    w("**Lesehilfe Ämter:** Amtssumme = Summe der Ergebnisse (Z. 25) der zugeordneten Produkte, also mit Personal, Abschreibungen "
      "und interner Leistungsverrechnung [R]. Die zitierten Sätze des Vorberichts beziehen sich auf das Berechtigungsbudget ohne "
      "Querbudgets und weichen deshalb in der Höhe ab. Je Teilhaushalt folgen die Produkte mit relevanter Veränderung und die "
      "größten regelbasierten Auffälligkeiten.")
    w("")

    MP = muster_produkte(D)
    mp_th = defaultdict(list)
    for m in MP:
        mp_th[m["teilhaushalt"]].append(m)

    atlas = {"meta": dict(planjahr=Y, planstand=D.ps, dokument_id=D.dok, db_sha256=dbhash,
                          kennzeichnung="Fakt ohne Zusatz; [R] Rechnung aus Planzahlen; [E] Einstufung T5 (begründete Annahme); [Muster] regelbasierter Hinweis nach E-011, kein Urteil; KI-Einschätzung nur im Feld gesamt.ki_einschaetzung",
                          belege="S. n = PDF-Seite in dokument_id; abweichende Dokumente werden als '<dokument_id> S. n' ausgewiesen"),
             "gesamt": {}, "teilhaushalt": {}, "amt": {}, "produkt": {}}

    for kz, bez in D.TH.items():
        e = {j: D.b(kz, 25, j) for j in D.jahre}
        s = D.bs(kz)
        d = e[Y] - e[Y_VJ]
        T = []
        T.append(f"### 2.{int(kz)} Teilhaushalt {kz} – {bez}")
        T.append("")
        satz = (f"Der {saldo_wort(e[Y])} {'steigt' if (e[Y] < e[Y_VJ]) == (e[Y] < 0) else 'sinkt'} von {teur(abs(e[Y_VJ]))} "
                f"({Y_VJ}) auf **{teur(abs(e[Y]))} TEUR** ({Y}), {teur(d, vz=True)} TEUR bzw. {pct(e[Y], e[Y_VJ])} "
                f"für den Haushalt; Ist {Y_IST}: {teur(e[Y_IST])}, Finanzplanung {Y_END}: {teur(e[Y_END])} TEUR ({S(s)}).")
        if (e[Y_VJ] < 0) != (e[Y] < 0):
            satz = (f"Das Ergebnis wechselt von {teur(e[Y_VJ])} ({Y_VJ}) auf **{teur(e[Y])} TEUR** ({Y}); "
                    f"Ist {Y_IST}: {teur(e[Y_IST])}, {Y_END}: {teur(e[Y_END])} TEUR ({S(s)}).")
        T.append(satz)
        # Treiber nach Planzeilen
        tr = []
        for z in list(ZEILEN_ERTRAG) + list(ZEILEN_AUFWAND) + [23, 24]:
            v0, v1 = D.b(kz, z, Y_VJ), D.b(kz, z, Y)
            if relevant(v1 - v0, v0):
                wirk = (v1 - v0) if (z in ZEILEN_ERTRAG or z == 23) else -(v1 - v0)
                tr.append((abs(v1 - v0), z, v0, v1, wirk))
        tr.sort(reverse=True)
        if tr:
            T.append("")
            T.append("- **Planzeilen mit relevanter Veränderung:** " + "; ".join(
                f"Z. {z} {D.G_pos.get(z, '') if z < 23 else ('Erträge ILV' if z == 23 else 'Aufwendungen ILV')} "
                f"{teur(v0)} → {teur(v1)} ({pct(v1, v0)}, Wirkung {teur(wirk, vz=True)})"
                for _, z, v0, v1, wirk in tr[:3]) + f" ({S(s)}).")
        # Finanzplanung-Verlauf
        fp = [e[j] for j in D.jahre if j >= Y]
        if len(fp) >= 3:
            sprung = e[Y + 1] - e[Y]
            T.append(f"- **Finanzplanung:** {' → '.join(teur(x) for x in fp)} TEUR ({Y}–{Y_END})"
                     + (f"; Sprung {Y}→{Y + 1} {teur(sprung, vz=True)} TEUR" if relevant(sprung, e[Y]) else "") + ".")
        # Umschichtung
        brutto, netto, plus, minus = umschichtung(D, kz)
        if brutto >= SCHWELLE_GROSS and abs(netto) < 0.5 * brutto:
            T.append(f"- **Umschichtung** [Muster, R]: Die Produkte bewegen sich brutto um {teur(brutto)} TEUR "
                     f"(Verbesserungen {teur(plus, vz=True)}, Verschlechterungen {teur(minus)}), netto nur {teur(netto, vz=True)} TEUR.")
        # Ämter
        amter = [a for a in D.AMT if (a == kz) or a.startswith(kz + "-")]
        if amter:
            T.append("")
            T.append(f"| Amt (Berechtigungsbudget) | Produkte | {Y_VJ} | **{Y}** | Δ | {Y_END} | Aussage Vorbericht |")
            T.append("|---|---:|---:|---:|---:|---:|---|")
            for a in amter:
                prods = D.AMT_PROD.get(a, [])
                ea = {j: sum(D.p(p, 25, j) for p in prods) for j in D.jahre}
                geteilt = [p for p in prods if len(D.PROD_AMT[p]) > 1]
                vb = VB.get(a)
                vbt = f"„{vb[0]}“ (S. {vb[1]})" if vb else "–"
                T.append(f"| {a} {D.AMT[a][:48]}{' ¹' if geteilt else ''} | {len(prods)} | {teur(ea[Y_VJ])} | **{teur(ea[Y])}** | "
                         f"{teur(ea[Y] - ea[Y_VJ], vz=True)} | {teur(ea[Y_END])} | {vbt} |")
                atlas["amt"][a] = dict(
                    bezeichnung=D.AMT[a], teilhaushalt=kz, produkte=prods,
                    text=(f"{D.AMT[a]}: Summe der {len(prods)} zugeordneten Produkte {teur(ea[Y_VJ])} ({Y_VJ}) → "
                          f"{teur(ea[Y])} TEUR ({Y}), {teur(ea[Y] - ea[Y_VJ], vz=True)} TEUR; {Y_END}: {teur(ea[Y_END])} TEUR "
                          f"[R, Produktseiten]. Zuordnung lt. Übersicht Berechtigungsbudgets S. {D.AMT_SEITE.get(a)}."
                          + (f" Vorbericht (Budget ohne Querbudgets): „{vb[0]}“ (S. {vb[1]})." if vb else "")
                          + amt_produktliste(D, prods, MP)),
                    vorbericht=dict(text=vb[0], seite=vb[1]) if vb else None)
            if any(len(D.PROD_AMT[p]) > 1 for a in amter for p in D.AMT_PROD.get(a, [])):
                T.append("")
                T.append("¹ Produkte sind mehreren Ämtern zugeordnet (z. B. Schulen: Bildung und Bildung – Bau); Amtssummen nicht addieren.")
        # Produkte
        prods = [p for p in D.PRODS if D.PM.get(p, {}).get("th") == kz]
        rel = []
        for p in prods:
            a0, a1 = D.p(p, 25, Y_VJ), D.p(p, 25, Y)
            if relevant(a1 - a0, a0):
                rel.append((abs(a1 - a0), p, a0, a1))
        rel.sort(reverse=True)
        if rel:
            T.append("")
            T.append(f"**Produkte mit relevanter Veränderung {Y_VJ}→{Y}** ({len(rel)} von {len(prods)}; größte {min(len(rel), MAX_PRODUKTE_JE_TH)}):")
            T.append("")
            for _, p, a0, a1 in rel[:MAX_PRODUKTE_JE_TH]:
                aa = D.AA.get(p)
                T.append(f"- {p} {D.PM[p]['bez']}: {teur(a0)} → **{teur(a1)}** TEUR ({teur(a1 - a0, vz=True)}, {pct(a1, a0)}); "
                         f"{Y_END}: {teur(D.p(p, 25, Y_END))} ({S(D.ps_(p))})" + (f" · [E] {aa[1]}" if aa else ""))
        # Muster
        mm = sorted(mp_th.get(kz, []), key=lambda m: -abs(m["betrag_eur"]))
        if mm:
            # je Schlüssel nur der größte Befund, weitere Muster desselben Schlüssels als Zusatz
            je = {}
            for m in mm:
                je.setdefault(m["schluessel"], []).append(m)
            T.append("")
            T.append(f"**Auffälligkeiten** [Muster] ({len(mm)} Hinweise zu {len(je)} Produkten/Konten, größte "
                     f"{min(len(je), MAX_MUSTER_JE_TH)}; alle in `out/auffaelligkeiten.csv`):")
            T.append("")
            for schl, lst in list(je.items())[:MAX_MUSTER_JE_TH]:
                m = lst[0]
                weitere = sorted({x["muster"] for x in lst[1:]} - {m["muster"]})
                T.append(f"- *{m['muster']}*: {m['text']} (S. {m['seite']})"
                         + (f"; außerdem: {', '.join(weitere)}" if weitere else ""))
        if kz in TH_VERWEIS:
            T.append("")
            T.append(f"Vertiefung: {TH_VERWEIS[kz]}")
        T.append("")
        L.extend(T)
        atlas["teilhaushalt"][kz] = dict(bezeichnung=bez, text="\n".join(T[2:]))

    atlas["amt"].update(querbudget_texte(D, tb))

    # Produkte für Atlas/CSV
    prod_rows = []
    for p in D.PRODS:
        e = {j: D.p(p, 25, j) for j in D.jahre}
        aa = D.AA.get(p)
        ms = [m["muster"] for m in MP if m["ebene"] == "produkt" and m["schluessel"] == p]
        rel = relevant(e[Y] - e[Y_VJ], e[Y_VJ])
        txt = (f"{p} {D.PM.get(p, {}).get('bez', '')}: Ergebnis {teur(e[Y_IST])} (Ist {Y_IST}) · {teur(e[Y_VJ])} ({Y_VJ}) · "
               f"{teur(e[Y])} ({Y}) · {teur(e[Y_END])} TEUR ({Y_END}); {Y_VJ}→{Y} {teur(e[Y] - e[Y_VJ], vz=True)} TEUR "
               f"({pct(e[Y], e[Y_VJ])}){' – relevant nach E-011' if rel else ''} ({S(D.ps_(p))})."
               + (f" [E] {aa[1]}." if aa else "") + (f" [Muster] {', '.join(ms)}." if ms else ""))
        atlas["produkt"][p] = dict(teilhaushalt=D.PM.get(p, {}).get("th"), aemter=D.PROD_AMT.get(p, []), text=txt,
                                   relevant=rel, muster=ms)
        prod_rows.append(dict(produkt_nr=p, bezeichnung=D.PM.get(p, {}).get("bez", ""), teilhaushalt=D.PM.get(p, {}).get("th"),
                              aemter=" ".join(D.PROD_AMT.get(p, [])),
                              **{f"ergebnis_{j}": round(e[j], 2) for j in D.jahre},
                              delta_vj=round(e[Y] - e[Y_VJ], 2), relevant_e011="ja" if rel else "nein",
                              einstufung_t5=aa[1] if aa else "", muster="; ".join(ms), dokument_id=D.dok, seite=D.ps_(p)))

    # ---------------- 3 Muster gesamt
    zaehl = defaultdict(lambda: [0, 0.0])
    for m in MP:
        zaehl[m["muster"]][0] += 1
        zaehl[m["muster"]][1] += abs(m["betrag_eur"])
    w("## 3 Muster und Auffälligkeiten (E-011) im Überblick")
    w("")
    w("Regeln (nur innerhalb des Plans " + str(Y) + " prüfbar; „wandernde Finanzplanung“ und echte Planungsfehler brauchen die "
      "Vorjahrespläne, E-007/E-009 Abschnitt 2):")
    w("")
    regeln = {
        "Plan weit vom Ist": f"Produktergebnis: beide Ansätze {Y_VJ} und {Y} weichen relevant und in gleicher Richtung vom Ist {Y_IST} ab, "
                             f"Abstand ≥ 250 TEUR – Hinweis auf Planungsgenauigkeit (Schwerpunkt Planungsfehler)",
        "Spitze im Planjahr": f"Produktergebnis {Y} weicht relevant von {Y_VJ} und von {Y + 1} in gleicher Richtung ab (Einmaleffekt?)",
        "schleichend": f"Zuschussbedarf steigt in jedem Jahr {Y_IST}–{Y_END}, insgesamt ≥ 15 % und ≥ 250 TEUR",
        "Vorzeichenwechsel": f"Produktergebnis wechselt {Y_VJ}→{Y} zwischen Überschuss und Zuschussbedarf",
        "neu": f"Sachkonto ohne Ansatz {Y_VJ}, mit ≥ 250 TEUR in {Y}",
        "weggefallen": f"Sachkonto mit ≥ 250 TEUR in {Y_VJ}, ohne Ansatz {Y}",
        "Finanzplanung eingefroren": f"Sachkonto ≥ 1 Mio. EUR mit identischem Betrag in allen Finanzplanungsjahren, relevant abweichend von {Y}",
    }
    w("| Muster | Regel | Anzahl | Volumen TEUR |")
    w("|---|---|---:|---:|")
    for name, regel in regeln.items():
        n, v = zaehl.get(name, [0, 0.0])
        w(f"| {name} | {regel} | {n} | {teur(v)} |")
    w("")
    w("Volumen = Summe der Beträge je Befund (Veränderung bzw. Ansatz), nicht additiv mit anderen Mustern [R]. "
      "Umschichtungen innerhalb eines Teilhaushalts stehen in Abschnitt 2.")
    w("")
    kern_muster = (f"7. **Musterprüfung** [Muster]: {len(MP)} regelbasierte Hinweise, u. a. "
                   + ", ".join(f"{zaehl[n][0]} × {n}" for n in regeln if zaehl.get(n, [0])[0]) +
                   " (Abschnitt 3, `out/auffaelligkeiten.csv`).")

    # ---------------- 4 Kennzahlen
    kza, kopien, nachr = kennzahl_ausreisser(D)
    w(f"## 4 Kennzahlen der Produktblätter – Ausreißer {Y_VJ}→{Y}")
    w("")
    w(f"Kennzahlen (nicht Grundzahlen) mit Veränderung ≥ {int(KENNZAHL_PCT * 100)} % gegenüber dem Vorjahresansatz: "
      f"{len(kza)}. Die zehn größten:")
    w("")
    w(f"| Produkt | Kennzahl | {Y_VJ} | {Y} | Veränderung | Beleg |")
    w("|---|---|---:|---:|---:|---|")
    for r in kza[:10]:
        w(f"| {r['produkt']} {D.PM.get(r['produkt'], {}).get('bez', '')[:35]} | {r['kennzahl']} ({r['einheit'] or ''}) | "
          f"{de(r['alt'], 2)} | {de(r['neu'], 2)} | {pct(r['neu'], r['alt'])} | S. {r['seite']} |")
    w("")
    if nachr:
        w(f"**Nachgerechnet** [R]: Die Kennzahl ergibt sich in den übrigen Jahren als Quotient zweier Grundzahlen desselben "
          f"Produktblatts, im genannten Jahr nicht ({len(nachr)} Fälle, größte Abweichungen; alle in `out/kennzahlen_nachrechnung.csv`):")
        w("")
        for r in nachr[:8]:
            w(f"- {r['produkt']} {D.PM.get(r['produkt'], {}).get('bez', '')[:40]}, „{r['kennzahl']}“ {r['jahr']}: gedruckt "
              f"{de(r['gedruckt'], 2)}, „{r['zaehler']}“ ÷ „{r['nenner']}“ = {de(r['nachgerechnet'], 2)} "
              f"(passt in {r['passt_jahre']} weiteren Planjahren) (S. {r['seite']})")
        w("")
    if kopien:
        w(f"**Gleiche Werte in mehreren Produkten** [Muster] (Ansatz {Y_VJ}, Hinweis auf übernommene statt eigens geplante Werte):")
        w("")
        for (kn, wert), lst in sorted(kopien, key=lambda x: -len(x[1]))[:6]:
            w(f"- „{kn}“ = {de(wert, 2)} in {len(lst)} Produkten: " +
              ", ".join(f"{p} (S. {s})" for p, s in sorted(lst)))
        w("")

    # ---------------- 5 Verweise auf Vertiefungen
    w("## 5 Vertiefungen in anderen Auswertungen")
    w("")
    w("- Jugendhilfe (Teilhaushalt 07): Fallzahl × Kosten je Fall, Erstattungen – `analysen/jugendhilfe/BERICHT.md` (T3)")
    w("- Stellenplan und Personal: `analysen/personal/BERICHT.md` (T4)")
    w("- Pflicht/freiwillig, gestaltbarer Umfang: `analysen/aufgabenart/BERICHT.md` und `ergebnis_2027/UEBERSICHT.md` (T5)")
    w("- Kreisumlage, FAG, Leuna: `analysen/leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md` (T7)")
    w("- Prüfung der Datenbasis: `docs/pruefung/PRUEFBERICHT_HH2027.md` (P); Rechtsgrundlagen: `docs/06_RECHTSGRUNDLAGEN.md` (R)")
    w("")

    # ---------------- 6 KI-Einschätzung
    ki = HIER / "KI_EINSCHAETZUNG.md"
    w("## 6 KI-Einschätzung **[KI – nicht Teil der Datenbasis, keine Bewertung im Namen Christians]**")
    w("")
    if ki.exists():
        txt = ki.read_text(encoding="utf-8")
        m = re.search(r"db_sha256:\s*([0-9a-f]+)", txt)
        if m and m.group(1) != dbhash:
            w(f"> ⚠ Die Einschätzung wurde zu DB-Stand {m.group(1)} geschrieben, die DB ist jetzt {dbhash}. Zahlen prüfen.")
            w("")
        ki_text = re.sub(r"<!--.*?-->", "", txt, flags=re.S).strip()
        w(ki_text)
        atlas["gesamt"]["ki_einschaetzung"] = ki_text
        atlas["gesamt"]["ki_db_sha256"] = m.group(1) if m else None
    else:
        w("(keine Einschätzung hinterlegt)")
    w("")

    # ---------------- 7 Methode / Grenzen
    w("## 7 Methode und Grenzen")
    w("")
    w(f"- Datenbasis: Tabelle `wert` (Ergebnisplan gesamt/Teilhaushalt/Produkt/Konto, Finanzplan), `budget_produkt`, `kennzahl`, "
      f"`aufgabenart`, Seitentexte `seite`. Keine Zahlen aus anderen Berichten; Verweise dienen nur der Vertiefung.")
    w(f"- Vergleiche beziehen sich auf die Spalten des Plans {Y}. Ein Plan-Ist-Vergleich desselben Jahres (Ansatz {Y_IST} vs. Ergebnis "
      f"{Y_IST}) und die Prüfung „wandernde Finanzplanung“ folgen, sobald die Vorjahrespläne freigegeben sind (E-007).")
    w("- Muster sind Hinweise nach festen Regeln, keine Feststellung von Fehlern. Zitate der Verwaltung sind wörtlich und gegen den "
      "Seitentext geprüft (`textbelege.csv`).")
    w("- Ämter: Summe der zugeordneten Produkte; Mehrfachzuordnungen (¹) nicht addieren. Produkte ohne Amt laut S. 15 fehlen in den Amtssummen.")
    w("")

    D.nachrechnung = nachr
    md = "\n".join(L).replace("@@KERN_MUSTER@@", kern_muster)
    atlas["gesamt"]["text"] = md.split("## 1 Gesamthaushalt")[0].split("## Auf einen Blick")[1].strip()
    return md, MP, prod_rows, atlas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--planjahr", type=int, default=2027)
    ap.add_argument("--planstand", default="Vorlage")
    a = ap.parse_args()
    con = sqlite3.connect(f"file:{ROOT / 'db/haushalt.sqlite'}?mode=ro", uri=True)
    D = Daten(con, a.planjahr, a.planstand)
    ok, prot, tb = pruefungen(D)
    md, MP, prod_rows, atlas = bericht(D, tb, ok)
    OUT.mkdir(exist_ok=True)
    (HIER / f"BERICHT_HH{a.planjahr}.md").write_text(md + "\n", encoding="utf-8")
    with open(OUT / "auffaelligkeiten.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(MP[0].keys()) if MP else ["muster"])
        wr.writeheader()
        wr.writerows(sorted(MP, key=lambda m: (m["teilhaushalt"] or "", m["muster"], -abs(m["betrag_eur"]))))
    with open(OUT / "produkte.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(prod_rows[0].keys()))
        wr.writeheader()
        wr.writerows(prod_rows)
    nr = getattr(D, "nachrechnung", [])
    with open(OUT / "kennzahlen_nachrechnung.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["produkt", "kennzahl", "jahr", "gedruckt", "nachgerechnet", "zaehler", "nenner",
                                           "passt_jahre", "seite", "th"])
        wr.writeheader()
        wr.writerows(nr)
    (OUT / "bericht_atlas.json").write_text(json.dumps(atlas, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "pruefungen.txt").write_text("\n".join(prot) + "\n", encoding="utf-8")
    print("\n".join(l for l in prot if not l.startswith("OK ")) or "Alle Prüfungen OK")
    print(f"Bericht: {len(md.splitlines())} Zeilen, {len(MP)} Musterbefunde, {len(prod_rows)} Produkte")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
