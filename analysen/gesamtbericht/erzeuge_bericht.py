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
from decimal import Decimal, ROUND_HALF_UP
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
    # kaufmännisch runden (1,15 → 1,2), nicht binär; kein „−0,0“
    x = float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-nk), rounding=ROUND_HALF_UP)) + 0.0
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
        self.K_by_p = defaultdict(list)
        for key in self.K:
            self.K_by_p[key[0]].append(key)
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
    for q, (sx, zitat) in VERLAGERUNG_ZIEL.items():
        gefunden = norm(zitat) in norm(D.seiten.get((D.dok, sx), ""))
        ok &= gefunden
        out.append(f"{'OK ' if gefunden else 'FEHLT'} Sammelprodukt Werterhaltung {q} {D.dok} S. {sx}")
    for schl, (sx, pruef, _) in KONTEXT.items():
        gefunden = all(norm(x) in norm(D.seiten.get((D.dok, sx), "")) for x in pruef)
        ok &= gefunden
        out.append(f"{'OK ' if gefunden else 'FEHLT'} Kontext {'/'.join(schl)} {D.dok} S. {sx}")
    for sx, zitat in RECHT_BELEGE:
        gefunden = norm(zitat) in norm(D.seiten.get((D.dok, sx), ""))
        ok &= gefunden
        out.append(f"{'OK ' if gefunden else 'FEHLT'} Beleg Faktencheck Landesrecht {D.dok} S. {sx}")
    for p, (sx, zitat, _) in PRODUKT_AUSSAGEN.items():
        gefunden = norm(zitat) in norm(D.seiten.get((D.dok, sx), ""))
        ok &= gefunden
        out.append(f"{'OK ' if gefunden else 'FEHLT'} Faktencheck-Zitat Produkt {p} {D.dok} S. {sx}")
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
    """Regelbasierte Hinweise je Produkt/Konto. Kein Urteil; Belege je Zeile. `satz` = Hinweis als ganzer Satz."""
    Y_IST, Y_VJ, Y, Y_END = D.Y_IST, D.Y_VJ, D.Y, D.Y_END
    fipla = [j for j in D.jahre if j > Y]
    befunde = []

    def add(ebene, schl, th, muster, satz, betrag_, seite):
        p = schl.split(".")[0]
        befunde.append(dict(ebene=ebene, schluessel=schl, teilhaushalt=th, muster=muster,
                            text=f"{schl} {D.PM.get(p, {}).get('bez', '')}: {satz}", satz=satz,
                            betrag_eur=round(betrag_, 2), dokument_id=D.dok, seite=seite, jahr=D.Y))

    for pnr in D.PRODS:
        th = D.PM.get(pnr, {}).get("th")
        s = D.ps_(pnr)
        e = {j: D.p(pnr, 25, j) for j in D.jahre}
        # Vorzeichenwechsel des Ergebnisses
        if e[Y_VJ] and e[Y] and (e[Y_VJ] > 0) != (e[Y] > 0) and relevant(e[Y] - e[Y_VJ], e[Y_VJ]):
            add("produkt", pnr, th, "Vorzeichenwechsel",
                f"Das Ergebnis wechselt von einem {erg_wort(e[Y_VJ])} ({Y_VJ}) zu einem {erg_wort(e[Y])} ({Y}).",
                e[Y] - e[Y_VJ], s)
        # Einmaleffekt/Spitze im Planjahr
        if fipla:
            n = fipla[0]
            d1, d2 = e[Y] - e[Y_VJ], e[n] - e[Y]
            if relevant(d1, e[Y_VJ]) and relevant(d2, e[Y]) and (d1 > 0) != (d2 > 0):
                add("produkt", pnr, th, "Spitze im Planjahr",
                    f"Das Ergebnis {Y} liegt um {betrag(d1)} {'günstiger' if d1 > 0 else 'ungünstiger'} als {Y_VJ}, "
                    f"{n} aber wieder um {betrag(d2)} {'günstiger' if d2 > 0 else 'ungünstiger'}; die Veränderung betrifft "
                    f"nur das Planjahr.", d1, s)
        # Abstand Ist → Plan (Hinweis auf Planungsgenauigkeit; gegen das echte Plan-Ist geprüft in muster_vorjahr)
        if e[Y_IST] and relevant(e[Y] - e[Y_IST], e[Y_IST]) and relevant(e[Y_VJ] - e[Y_IST], e[Y_IST]) \
                and (e[Y] - e[Y_IST] > 0) == (e[Y_VJ] - e[Y_IST] > 0) \
                and abs(e[Y] - e[Y_IST]) >= SCHWELLE_GROSS:
            add("produkt", pnr, th, "Plan weit vom Ist",
                f"Beide Ansätze liegen deutlich {'ungünstiger' if e[Y] < e[Y_IST] else 'günstiger'} als das Ist {Y_IST}: "
                f"Das Ist ergab {erg_np(e[Y_IST], akk=True)}, geplant sind {Y_VJ} {erg_np(e[Y_VJ])} und {Y} "
                f"{erg_np(e[Y])}.", e[Y] - e[Y_IST], s)
        # schleichende Entwicklung: jedes Jahr ungünstiger, Ist→Ende relevant und > 15 %
        folge = [e[j] for j in D.jahre]
        if all(b < a for a, b in zip(folge, folge[1:])) and e[Y_IST] < 0 and \
                (e[Y_END] - e[Y_IST]) / abs(e[Y_IST]) <= -0.15 and abs(e[Y_END] - e[Y_IST]) >= SCHWELLE_GROSS:
            add("produkt", pnr, th, "schleichend",
                f"Der Zuschussbedarf steigt in jedem Jahr von {Y_IST} bis {Y_END}, insgesamt von {betrag(e[Y_IST])} auf "
                f"{betrag(e[Y_END])} (+{proz(-e[Y_END], -e[Y_IST])}).", e[Y_END] - e[Y_IST], s)
        # Delle im Vorjahresansatz: Personalansatz Vj relevant unter dem Ist, Planjahr wieder relevant höher
        pa = {j: D.p(pnr, 10, j) for j in (Y_IST, Y_VJ, Y)}
        if pa[Y_IST] > 0 and pa[Y_VJ] < pa[Y_IST] and relevant(pa[Y_VJ] - pa[Y_IST], pa[Y_IST]) \
                and pa[Y] > pa[Y_VJ] and relevant(pa[Y] - pa[Y_VJ], pa[Y_VJ]):
            add("produkt", pnr, th, "Delle im Vorjahresansatz",
                f"Der Personalansatz {Y_VJ} ({betrag(pa[Y_VJ])}) lag deutlich unter dem Ist {Y_IST} ({betrag(pa[Y_IST])}); "
                f"{Y} steigt er wieder auf {betrag(pa[Y])}.", -(pa[Y] - pa[Y_VJ]), D.ps_(pnr, 10) or s)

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
        lab = f"Konto {kto} „{label_konto(0, pos)}“ ({art})"
        if abs(v[Y_VJ]) < 1 and abs(v[Y]) >= SCHWELLE_GROSS:
            add("konto", f"{pnr}.{kto}", th, "neu", f"Das {lab} ist {Y} neu mit {betrag(v[Y])}; {Y_VJ} gab es keinen Ansatz.",
                v[Y], s)
        if abs(v[Y]) < 1 and abs(v[Y_VJ]) >= SCHWELLE_GROSS:
            add("konto", f"{pnr}.{kto}", th, "weggefallen",
                f"Das {lab} entfällt {Y}; {Y_VJ} waren {betrag(v[Y_VJ])} angesetzt.", -v[Y_VJ], s)
        if len(fipla) >= 2:
            fv = [v[j] for j in fipla]
            if abs(fv[0]) >= 1_000_000 and all(abs(x - fv[0]) < 1 for x in fv) and abs(v[Y] - fv[0]) >= 1 \
                    and relevant(fv[0] - v[Y], v[Y]):
                add("konto", f"{pnr}.{kto}", th, "Finanzplanung eingefroren",
                    f"Für das {lab} sind {fipla[0]} bis {fipla[-1]} jeweils gleich {betrag(fv[0])} angesetzt, nach "
                    f"{betrag(v[Y])} im Jahr {Y}.", fv[0] - v[Y], s)
    return befunde


# ---------------------------------------------------------------- Analysetexte (Vorgabe Christian, 03.12.2026)
# Je Ebene 3–5 Sätze: Kernaussage, Treiber, Gegenbewegung, Auffälligkeit. Zahlen stehen in ganzen Sätzen,
# keine Zahlenketten; Tabellen folgen darunter. Der Abgleich mit der Verwaltung steht getrennt im „Faktencheck“.
def betrag(eur):
    """Betrag ohne Vorzeichen, lesbar: ab ~1 Mio. in Mio. EUR, sonst ganze TEUR."""
    a = abs(eur)
    if a >= 995_000:
        return f"{de(a / 1e6, 1)} Mio. EUR"
    return f"{de(a / 1e3, 0)} TEUR"


def vzb(x):
    """Betrag mit Vorzeichen für Klammerangaben: +318 TEUR / −1,2 Mio. EUR."""
    return ("+" if x > 0 else "−") + betrag(x)


def proz(neu, alt):
    return f"{de(abs((neu - alt) / alt) * 100, 0)} %" if alt else ""


def seiten_text(seiten, max_n=3):
    ss = sorted({s for s in seiten if s})
    if not ss:
        return ""
    if len(ss) > max_n:
        return f"S. {ss[0]}–{ss[-1]}"
    return "S. " + ", ".join(str(s) for s in ss)


def pname(D, p):
    return f"{D.PM.get(p, {}).get('bez', p)} ({p})"


def erg_wort(v):
    """„Zuschussbedarf von 1,2 Mio. EUR“ bzw. „Überschuss von 300 TEUR“ (Ergebnis Z. 25, negativ = Zuschussbedarf)."""
    return f"{'Zuschussbedarf' if v <= 0 else 'Überschuss'} von {betrag(v)}"


def label_konto(z, pos):
    if z in (10, 11):
        return "Personal"
    if z == 16:
        return "Abschreibungen"
    if z in (23, 24):
        return "interne Leistungsverrechnung"
    pos = re.sub(r"^\d+\s*", "", pos or "").strip()
    pos = re.split(r"\s+(?:Produkt\s*:|HH-Vermerk)", pos)[0]
    return pos.rstrip(" ,-")


def konto_effekte(D, prods, j0, j1):
    """Ergebniswirkung je Kostenart (Personal zusammengefasst, sonst je Kontobezeichnung) für eine Produktmenge."""
    eff = {}
    for p in prods:
        for key in D.K_by_p.get(p, []):
            z, pos = D.K_meta[key]
            if z in ZEILEN_ERTRAG or z == 23:
                art = "Ertrag"
            elif z in ZEILEN_AUFWAND or z == 24:
                art = "Aufwand"
            else:
                continue
            d = D.k(key, j1) - D.k(key, j0)
            if abs(d) < 1:
                continue
            lab = label_konto(z, pos)
            e = eff.setdefault((lab, art), dict(lab=lab, art=art, roh=0.0, seiten=set()))
            e["roh"] += d
            e["seiten"].add(D.ks(key))
    for e in eff.values():
        e["wirkung"] = e["roh"] if e["art"] == "Ertrag" else -e["roh"]
    return sorted(eff.values(), key=lambda e: -abs(e["wirkung"]))


def phrase(e, mit_betrag=True):
    lab, roh = e["lab"], e["roh"]
    b = f" ({vzb(roh)})" if mit_betrag else ""
    if e["art"] == "Aufwand":
        if lab == "Personal":
            return f"{'mehr' if roh > 0 else 'weniger'} Personalaufwand{b}"
        if lab == "Abschreibungen":
            return f"{'höhere' if roh > 0 else 'niedrigere'} Abschreibungen{b}"
        if lab == "interne Leistungsverrechnung":
            return f"{'höhere' if roh > 0 else 'niedrigere'} interne Leistungsverrechnung{b}"
        return f"{'mehr' if roh > 0 else 'weniger'} Aufwand für „{lab}“{b}"
    if lab == "interne Leistungsverrechnung":
        return f"{'höhere' if roh > 0 else 'geringere'} Erträge aus interner Leistungsverrechnung{b}"
    return f"{'höhere' if roh > 0 else 'geringere'} Erträge aus „{lab}“{b}"


def phrase_s(e):
    """Wie phrase, Seite in der Klammer: „mehr Personalaufwand (+349 TEUR; S. 510)“."""
    st = seiten_text(e["seiten"])
    return phrase(e)[:-1] + (f"; {st})" if st else ")")


ZAHLWORT = {2: "zwei", 3: "drei", 4: "vier", 5: "fünf", 6: "sechs", 7: "sieben", 8: "acht", 9: "neun", 10: "zehn"}


def groesse(v):
    return ("Zuschussbedarf", -v) if v <= 0 else ("Überschuss", v)


def kern_satz(D, e, subjekt, seiten):
    """Kernaussage Vorjahr zu Planjahr in einem Satz."""
    Y = D.Y
    a, b = e[D.Y_VJ], e[Y]
    sub = f" {subjekt}" if subjekt else ""
    st = seiten_text(seiten)
    if (a <= 0) == (b <= 0) or abs(a) < 1:
        wort, n1 = groesse(b)
        n0 = -a if wort == "Zuschussbedarf" else a
        if not relevant(b - a, a) and (abs(n1 - n0) >= SCHWELLE_ABS or
                                       (abs(n1 - n0) >= 10_000 and abs(n0) >= 1 and abs(n1 - n0) >= SCHWELLE_PCT * abs(n0))):
            pz = proz(n1, n0)
            s = (f"Der {wort}{sub} {'steigt' if n1 > n0 else 'sinkt'} {Y} leicht um {betrag(n1 - n0)} auf {betrag(n1)} "
                 f"(Vorjahr {betrag(n0)}, {'+' if n1 > n0 else '−'}{pz}, unter der Relevanzschwelle")
        elif not relevant(b - a, a):
            s = f"Der {wort}{sub} bleibt {Y} mit {betrag(n1)} nahezu unverändert (Vorjahr {betrag(n0)}"
        else:
            pz = proz(n1, n0)
            s = (f"Der {wort}{sub} {'steigt' if n1 > n0 else 'sinkt'} {Y} um {betrag(n1 - n0)} auf {betrag(n1)} "
                 f"(Vorjahr {betrag(n0)}" + (f", {'+' if n1 > n0 else '−'}{pz}" if pz and abs(n0) >= 1 else ""))
        return s + (f"; {st})." if st else ").")
    w0, n0 = groesse(a)
    w1, n1 = groesse(b)
    s = f"Das Ergebnis{sub} dreht {Y}: Aus einem {w0} von {betrag(n0)} im Vorjahr wird ein {w1} von {betrag(n1)}"
    return s + (f" ({st})." if st else ".")


def fipla_satz(D, e, treiber=None):
    Y, Y_END = D.Y, D.Y_END
    c, z = e[Y], e[Y_END]
    if (c <= 0) != (z <= 0) and abs(c) >= 1:
        return (f"Bis {Y_END} dreht das Ergebnis laut Finanzplanung zu einem {erg_wort(z)}"
                + (f", vor allem durch {treiber}" if treiber else "") + ".")
    wort, nz = groesse(z)
    nc = -c if wort == "Zuschussbedarf" else c
    if not relevant(z - c, c):
        return f"Bis {Y_END} sieht die Finanzplanung kaum Veränderung vor ({Y_END}: {betrag(nz)})."
    pz = proz(nz, nc)
    s = (f"Bis {Y_END} {'steigt' if nz > nc else 'sinkt'} der {wort} laut Finanzplanung auf {betrag(nz)}"
         + (f" ({'+' if nz > nc else '−'}{pz})" if pz and abs(nc) >= 1 else ""))
    return s + (f", vor allem durch {treiber}" if treiber else "") + "."


MUSTER_RANG = {"Delle im Vorjahresansatz": 0, "Plan weit vom Ist": 1, "Spitze im Planjahr": 2, "Vorzeichenwechsel": 3,
               "schleichend": 4, "neu": 5, "weggefallen": 6, "Finanzplanung eingefroren": 7, "Plan-Ist-Abweichung": 8,
               "Planverschiebung": 9, "Menge pauschal geplant": 10, "Mengenplanung weicht vom Ist ab": 11,
               "Sprung je Einheit": 12, "Menge und Zuschuss gegenläufig": 13}
MUSTER_VJ = ("Plan-Ist-Abweichung", "Planverschiebung")
MUSTER_MENGE = ("Menge pauschal geplant", "Mengenplanung weicht vom Ist ab", "Sprung je Einheit",
                "Menge und Zuschuss gegenläufig")   # aus dem Vorjahresplan; im Text als eigener Satz


# Werterhaltung und Wartung (521100, 521101) werden ab dem Planjahr gebündelt geplant (Anlage 2 Erhaltungsaufwand Hochbau,
# S. 97–98): Kultureinrichtungen in 11171, Schulen in 24321. Entfällt das Konto in einem Produkt, ist das eine
# Verlagerung, keine Einsparung. Prüftexte werden gegen den Seitentext geprüft.
VERLAGERUNG_KONTEN = ("521100", "521101")
VERLAGERUNG_ZIEL = {"11171": (97, "11171 - Verwaltungsgebäude / Kultureinichtungen"),
                    "24321": (98, "24321 - zentrale schulbezogene Leistungen")}


def verlagerungen(D, prods):
    """Werterhaltung/Wartung, die im Planjahr in den Produkten der Menge entfällt und im Sammelprodukt geplant ist [R]."""
    Y_VJ, Y = D.Y_VJ, D.Y
    ziel = {}
    for p in prods:
        q = "24321" if D.PM.get(p, {}).get("th") == "04" else "11171"
        if p == q or q in prods:
            continue
        for kto in VERLAGERUNG_KONTEN:
            key = (p, kto)
            if key in D.K and D.k(key, Y_VJ) >= 1 and abs(D.k(key, Y)) < 1 \
                    and D.k((q, kto), Y) > D.k((q, kto), Y_VJ):
                zz = ziel.setdefault(q, dict(betrag=0.0, konten=set(), quellen=set(), seiten={D.ks((q, kto))}))
                zz["betrag"] += D.k(key, Y_VJ)
                zz["konten"].add(kto)
                zz["quellen"].add(p)
    return {q: v for q, v in ziel.items() if v["betrag"] >= SCHWELLE_ABS}


def verlagerung_satz(D, prods, mit_vergleich=True):
    """Satz zur Verlagerung und Vergleichsrechnung; Rückgabe (Satz, verlagerter Betrag)."""
    vl = verlagerungen(D, prods)
    if not vl:
        return None, 0.0
    teile, summe = [], 0.0
    for q, v in sorted(vl.items(), key=lambda kv: -kv[1]["betrag"]):
        summe += v["betrag"]
        quellen = sorted(v["quellen"])
        wo = (f"in {ZAHLWORT.get(len(quellen), len(quellen))} Produkten" if len(quellen) > 1 else "hier")
        teile.append(f"Werterhaltung und Wartung von {betrag(v['betrag'])}, die {D.Y_VJ} {wo} geplant waren, stehen {D.Y} "
                     f"gebündelt im Produkt {pname(D, q)} ({seiten_text(v['seiten'])}; Anlage 2 S. {VERLAGERUNG_ZIEL[q][0]})")
    satz = "Ein Teil der Entlastung ist nur verlagert [R]: " + "; ".join(teile) + "."
    return satz, summe


# Zusatzinformation aus anderen Planteilen (wörtlich, gegen den Seitentext geprüft): Produkte -> (Seite, Prüftexte, Satz)
KONTEXT = {
    ("26311", "26312", "26313"): (279, ("Übernahme Honorarkräfte,", "Musikschullehrer/ in 09c 15,500 13,365 bis 31.12.2027",
                                         "Kreistagsbeschluss"),
                                  "Der Stellenplan weist dazu 15,5 befristete Stellen Musikschullehrer/in bis 31.12.2027 aus, "
                                  "erläutert mit „Übernahme Honorarkräfte“ vorbehaltlich Kreistagsbeschluss; am 01.10.2026 waren "
                                  "13,365 davon besetzt (S. 279)."),
}


def kontext_satz(prods):
    for schl, (sx, _, satz) in KONTEXT.items():
        if set(schl) & set(prods):
            return satz
    return None


# ---------------------------------------------------------------- Vorjahrespläne HH 2025 und HH 2026 (E-007, Nachtschicht B1)
# HH 2026 (Beschluss, HH2026_T1): Ergebnis 2024, Ansatz 2025 (fortgeschrieben), Finanzplanung 2027–2029.
# HH 2025 (Beschluss, HH2025_T1): Ergebnis 2023, Ansatz 2024, Finanzplanung 2026–2028.
# Verglichen wird nur Plan mit Plan bzw. Planspalte „Ergebnis“ mit Planspalte „Ergebnis“; Jahresabschlüsse fließen nicht ein.
# Aus dem HH 2025 nur Ergebnispläne und Konten (Vorgabe P: Stellen, Anlagen, Kennzahlen, Gemeinden, Vorbericht ungeprüft).
DB_VJ = ROOT / "db/haushalt_2026.sqlite"
DB_VVJ = ROOT / "db/haushalt_2025.sqlite"


def vj_beleg(D, seiten, Vx=None):
    Vx = Vx or D.V
    st = seiten_text(seiten)
    return f"{Vx.dok} {st}" if st else Vx.dok


def hist_werte(D, prods=None, kz=None, gesamt=False):
    """Ergebnis aus den Vorjahresplänen: Gesamt Z. 22 oder Summe der Produkte Z. 25 in der Zuordnung des Planjahrs.
    Rückgabe (h, Seiten) für HH Vorjahr und (h2, Seiten2) für HH Vorvorjahr (h2 = None, wenn nicht geladen)."""
    V, V2 = D.V, getattr(D, "V2", None)
    if gesamt:
        return ({j: V.g(22, j) for j in V.jahre}, [V.gs(22)],
                ({j: V2.g(22, j) for j in V2.jahre} if V2 else None), ([V2.gs(22)] if V2 else []))
    if kz:   # über die Produkte in der Zuordnung des HH-Planjahrs, damit Umgliederungen den Vergleich nicht verzerren
        prods = [p for p in D.PRODS if D.PM.get(p, {}).get("th") == kz]
    h = {j: sum(V.p(p, 25, j) for p in prods) for j in V.jahre}
    hs = [V.ps_(p) for p in prods if p in V.P]
    if not V2 or not any(p in V2.P for p in prods):
        return h, hs, None, []
    return (h, hs, {j: sum(V2.p(p, 25, j) for p in prods) for j in V2.jahre}, [V2.ps_(p) for p in prods if p in V2.P])


def umgliederung_satz(D, kz):
    """Produkte, die zwischen den Plänen den Teilhaushalt gewechselt haben oder weggefallen sind (für Teilhaushalt kz)."""
    saetze = []
    gruppen = defaultdict(list)   # (Produkte, alt, neu) -> Pläne
    for Vx in [x for x in (getattr(D, "V2", None), D.V) if x]:
        wechsel = [p for p in D.PRODS if p in Vx.PM and Vx.PM[p]["th"] != D.PM.get(p, {}).get("th")
                   and kz in (Vx.PM[p]["th"], D.PM.get(p, {}).get("th"))]
        if wechsel:
            gruppen[(tuple(wechsel), tuple(sorted({Vx.PM[p]["th"] for p in wechsel})),
                     tuple(sorted({D.PM[p]["th"] for p in wechsel})))].append(Vx)
    for (wechsel, alt, neu), plaene in gruppen.items():
        saetze.append(f"Umgliederung: Die Produkte {', '.join(wechsel)} gehörten im HH {' und '.join(str(x.pj) for x in plaene)} "
                      f"zum Teilhaushalt {', '.join(alt)}, im HH {D.Y} zum Teilhaushalt {', '.join(neu)} "
                      f"({'; '.join(vj_beleg(D, [x.ps_(p) for p in wechsel], x) for x in plaene)}; "
                      f"{seiten_text([D.ps_(p) for p in wechsel])}).")
    for Vx in [x for x in (getattr(D, "V2", None), D.V) if x]:
        weg = [p for p in Vx.PRODS if p not in D.P and Vx.PM.get(p, {}).get("th") == kz
               and abs(Vx.p(p, 25, Vx.Y_IST)) >= SCHWELLE_ABS]
        for p in weg:
            v = Vx.p(p, 25, Vx.Y_IST)
            saetze.append(f"Nicht enthalten ist das Produkt {p} „{Vx.PM[p]['bez']}“, das es im HH {D.Y} nicht mehr gibt "
                          f"(Ergebnis {Vx.Y_IST}: {erg_wort(v)}; {vj_beleg(D, [Vx.ps_(p)], Vx)}).")
    if not saetze:
        return None
    return " ".join(saetze) + f" Die Vorjahreswerte sind nach der Zuordnung {D.Y} gerechnet [R]."


def erg_np(v, akk=False, art=True):
    """Ergebnis als Nominalgruppe; Beträge unter 500 EUR gelten als ausgeglichen (sonst „Zuschussbedarf von 0 TEUR“)."""
    if abs(v) < 500:
        return "ein ausgeglichenes Ergebnis" if art else "ausgeglichen"
    return (("einen " if akk else "ein ") if art else "") + erg_wort(v)


def guenstig(neu, alt):
    return "günstiger" if neu > alt else "ungünstiger"


def hist_saetze(D, e, h, hs, h2=None, hs2=None, kurz_vj=False):
    """Sätze zur längeren Entwicklung (Ergebnis 2023/2024 bis Ansatz Planjahr), zur Treffsicherheit (Plan-Ist 2024 und 2025),
    zur wandernden Finanzplanung (FP Planjahr in HH 2025/2026 gegen Ansatz) und zur Vergleichsbasis Vorjahr.
    Plan-Ist, FP und Basis nur bei Relevanz (E-011)."""
    V, V2 = D.V, getattr(D, "V2", None)
    J0, Y_IST, Y_VJ, Y = V.Y_IST, D.Y_IST, D.Y_VJ, D.Y
    st = vj_beleg(D, hs)
    st2 = vj_beleg(D, hs2, V2) if V2 and h2 is not None else ""
    out = []
    # Reihe der Ergebnisse
    reihe = []
    if h2 is not None:
        reihe.append((V2.Y_IST, h2.get(V2.Y_IST, 0.0), st2))
    reihe += [(J0, h.get(J0, 0.0), st), (Y_IST, e[Y_IST], None)]
    a = e[Y]
    alle_null = max(abs(v) for _, v, _ in reihe) < 500 and abs(a) < 500
    j_erst = reihe[0][0]
    while len(reihe) > 1 and abs(reihe[0][1]) < 500:   # Reihe beginnt mit dem ersten Jahr, in dem es ein Ergebnis gibt
        reihe.pop(0)
    jb, vb, _ = reihe[0]
    werte = [v for _, v, _ in reihe] + [a]
    if alle_null:
        out.append(f"Das Ergebnis ist wie {j_erst}–{Y_IST} ausgeglichen ({st2 + '; ' if st2 else ''}{st}).")
    elif all(v <= 0 for v in werte) or all(v > 0 for v in werte):
        wort = "Zuschussbedarf" if a <= 0 else "Überschuss"
        n = lambda v: -v if wort == "Zuschussbedarf" else v
        teile = [f"{j} {betrag(n(v))}" + (f" ({b})" if b else "") for j, v, b in reihe]
        if len(reihe) == 1:
            out.append(f"Ein Ergebnis gibt es erst ab {jb} ({betrag(n(vb))}); der Ansatz {Y} liegt "
                       + (f"um {betrag(n(a) - n(vb))} {'darüber' if n(a) > n(vb) else 'darunter'} [R]." if relevant(a - vb, vb)
                          else "etwa auf diesem Niveau."))
        elif relevant(a - vb, vb):
            out.append(f"Über die Jahre {'wächst' if n(a) > n(vb) else 'sinkt'} der {wort}: Im Ergebnis betrug er "
                       + ", ".join(teile[:-1]) + f" und {teile[-1]}; der Ansatz {Y} liegt um {betrag(n(a) - n(vb))} "
                       f"{'über' if n(a) > n(vb) else 'unter'} dem Wert von {jb} ({'+' if n(a) > n(vb) else '−'}"
                       f"{proz(n(a), n(vb))}) [R].")
        else:
            out.append(f"Über die Jahre bleibt der {wort} etwa auf dem Niveau des Ergebnisses {jb} (Ergebnis "
                       + ", ".join(teile[:-1]) + f" und {teile[-1]}; Ansatz {Y}: {betrag(n(a))}).")
    else:
        out.append("Über die Jahre: " + "; ".join(f"Ergebnis {j} {erg_np(v, art=False)}" + (f" ({b})" if b else "")
                                                  for j, v, b in reihe) + f"; geplant ist {Y} {erg_np(a)}.")
    # Treffsicherheit: Plan-Ist der beiden letzten Ergebnisjahre
    pi = []
    if h2 is not None:
        a24, i24 = h2.get(J0, 0.0), h.get(J0, 0.0)
        if relevant(i24 - a24, a24):
            pi.append((J0, i24 - a24, f"der HH {V2.pj} hatte {erg_np(a24, akk=True)} angesetzt ({st2}), das Ergebnis laut "
                                       f"HH {V.pj} ist {erg_np(i24)}"))
    a25, i25 = h.get(Y_IST, 0.0), e[Y_IST]
    if relevant(i25 - a25, a25):
        pi.append((Y_IST, i25 - a25, f"der HH {V.pj} hatte {erg_np(a25, akk=True)} angesetzt ({st}), das Ergebnis laut "
                                     f"HH {Y} ist {erg_np(i25)}"))
    if pi:
        s = "Treffsicherheit der Planung [R]: " + " ".join(
            f"{j} fiel das Ergebnis um {betrag(d)} {'günstiger' if d > 0 else 'ungünstiger'} aus als geplant; {t}."
            for j, d, t in pi)
        if len(pi) == 2 and (pi[0][1] > 0) == (pi[1][1] > 0):
            s += f" In beiden Jahren war das Ergebnis {'günstiger' if pi[0][1] > 0 else 'ungünstiger'} als geplant."
        out.append(s)
    # Wandernde Finanzplanung für das Planjahr
    f27 = h.get(Y, 0.0)
    f27b = h2.get(Y) if h2 is not None else None
    if relevant(a - f27, f27) or (f27b is not None and relevant(a - f27b, f27b)):
        s = f"Planverschiebung [R]: Für {Y} sah die Finanzplanung "
        if f27b is not None:
            s += f"im HH {V2.pj} {erg_np(f27b, akk=True)} vor ({st2}), im HH {V.pj} {erg_np(f27, akk=True)} ({st})"
        else:
            s += f"im HH {V.pj} {erg_np(f27, akk=True)} vor ({st})"
        s += f"; der Ansatz {Y} fällt um {betrag(a - f27)} {guenstig(a, f27)} aus als zuletzt geplant."
        out.append(s)
    a26 = h.get(Y_VJ, 0.0)
    if not kurz_vj and relevant(e[Y_VJ] - a26, a26):
        out.append(f"Vergleichsbasis: Der Ansatz {Y_VJ} lautet im HH {Y} auf {erg_np(e[Y_VJ], akk=True)}; beschlossen war im "
                   f"HH {V.pj} {erg_np(a26)} ({st}).")
    return out


def muster_vorjahr(D, MP):
    """Plan-Ist 2025 und Planverschiebung 2027 je Produkt als Muster (≥ 250 TEUR); prüft „Plan weit vom Ist“ gegen das echte Plan-Ist."""
    V = D.V
    Y_IST, Y = D.Y_IST, D.Y
    for m in MP:
        if m["muster"] != "Plan weit vom Ist":
            continue
        p = m["schluessel"]
        a25, i25 = V.p(p, 25, Y_IST), D.p(p, 25, Y_IST)
        a27 = D.p(p, 25, Y)
        st = vj_beleg(D, [V.ps_(p)])
        # eigene Seite (HH Planjahr) an den Grundsatz hängen, bevor Vorjahresbelege folgen (sonst steht sie hinter HH2025_T1 …)
        m["satz"] = m["satz"][:-1] + f" (S. {m['seite']})."
        m["beleg_im_satz"] = True
        if relevant(i25 - a25, a25) and (a25 < i25) == (a27 < i25) and abs(i25 - a25) >= 0.2 * abs(i25 - a27):
            m["planist"] = "wiederholt"
            V2, J0 = D.V2, V.Y_IST
            a24, i24 = V2.p(p, 25, J0), V.p(p, 25, J0)
            auch24 = relevant(i24 - a24, a24) and (a24 < i24) == (a25 < i25)
            m["planist24"] = auch24
            m["satz"] = (m["satz"] + f" Der Plan-Ist-Vergleich {Y_IST} zeigt dasselbe: Schon der Ansatz {Y_IST} lag um "
                         f"{betrag(i25 - a25)} {guenstig(a25, i25)} als das Ergebnis ({st})"
                         + (f", {J0} um {betrag(i24 - a24)} ({vj_beleg(D, [V2.ps_(p)], V2)})" if auch24 else "") + " [R].")
        else:
            m["planist"] = "neu"
            m["satz"] = (m["satz"] + f" Der Ansatz {Y_IST} lag dagegen "
                         + (f"nahe am Ergebnis ({erg_np(a25, art=False)}; {st}); " if not relevant(i25 - a25, a25) else
                            f"um {betrag(i25 - a25)} {guenstig(a25, i25)} als das Ergebnis ({st}); ")
                         + f"der Abstand entsteht erst mit den Ansätzen ab {D.Y_VJ} [R].")
    neu = []
    V2, J0 = D.V2, V.Y_IST
    for p in D.PRODS:
        if p not in V.P:
            continue
        th = D.PM.get(p, {}).get("th")
        st = vj_beleg(D, [V.ps_(p)])
        if p in V2.P:
            a24, i24 = V2.p(p, 25, J0), V.p(p, 25, J0)
            if relevant(i24 - a24, a24) and abs(i24 - a24) >= SCHWELLE_GROSS:
                neu.append(dict(ebene="produkt", schluessel=p, teilhaushalt=th, muster="Plan-Ist-Abweichung",
                                text="", satz=(f"Das Ergebnis {J0} fiel um {betrag(i24 - a24)} {guenstig(i24, a24)} aus als im "
                                               f"HH {V2.pj} angesetzt ({erg_np(a24, art=False)} geplant, "
                                               f"{erg_np(i24, art=False)} erreicht; {vj_beleg(D, [V2.ps_(p)], V2)}; {st})."),
                                betrag_eur=round(i24 - a24, 2), dokument_id=V2.dok, seite=V2.ps_(p), jahr=J0))
        a25, i25 = V.p(p, 25, Y_IST), D.p(p, 25, Y_IST)
        if relevant(i25 - a25, a25) and abs(i25 - a25) >= SCHWELLE_GROSS:
            neu.append(dict(ebene="produkt", schluessel=p, teilhaushalt=th, muster="Plan-Ist-Abweichung",
                            text="", satz=(f"Das Ergebnis {Y_IST} fiel um {betrag(i25 - a25)} {guenstig(i25, a25)} aus als im "
                                           f"HH {V.pj} angesetzt ({erg_np(a25, art=False)} geplant, {erg_np(i25, art=False)} erreicht; {st})."),
                            betrag_eur=round(i25 - a25, 2), dokument_id=V.dok, seite=V.ps_(p), jahr=Y_IST))
        f27, a27 = V.p(p, 25, Y), D.p(p, 25, Y)
        if relevant(a27 - f27, f27) and abs(a27 - f27) >= SCHWELLE_GROSS:
            neu.append(dict(ebene="produkt", schluessel=p, teilhaushalt=th, muster="Planverschiebung",
                            text="", satz=(f"Der Ansatz {Y} fällt um {betrag(a27 - f27)} {guenstig(a27, f27)} aus als die "
                                           f"Finanzplanung im HH {V.pj} ({erg_np(f27, art=False)}; {st})."),
                            betrag_eur=round(a27 - f27, 2), dokument_id=V.dok, seite=V.ps_(p), jahr=Y))
    for p in D.PRODS:
        for name, satz in menge_saetze(D, p)[1]:
            neu.append(dict(ebene="produkt", schluessel=p, teilhaushalt=D.PM.get(p, {}).get("th"), muster=name, text="",
                            satz=satz, betrag_eur=round(D.p(p, 25, Y) - D.p(p, 25, D.Y_IST), 2), dokument_id=D.dok,
                            seite=D.ps_(p), jahr=Y))
    for m in neu:
        m["text"] = f"{m['schluessel']} {D.PM.get(m['schluessel'], {}).get('bez', '')}: {m['satz']}"
    MP.extend(neu)
    return MP


def pruefungen_vj(D):
    """Vorjahrespläne in sich stimmig: Summe Teilhaushalte = Summe Produkte = Gesamt Z. 22, alle Jahre; Produktabdeckung."""
    out, ok = [], True
    for V in (D.V2, D.V):
        for j in V.jahre:
            sg = V.g(22, j)
            sb = sum(V.b(kz, 25, j) for kz in V.TH)
            sp = sum(V.p(p, 25, j) for p in V.PRODS)
            stimmt = abs(sb - sg) < 1 and abs(sp - sg) < 1
            ok &= stimmt
            out.append(f"{'OK ' if stimmt else 'ABW'} {V.dok} Summe Teilhaushalte/Produkte Z.25 = Gesamt Z.22, {j}: "
                       f"{sb:,.2f} / {sp:,.2f} / {sg:,.2f}")
        fehlt = [p for p in D.PRODS if p not in V.P]
        neu_ok = all(abs(D.V.p(p, 25, D.V.Y_IST)) < 1 for p in fehlt)   # fehlende Produkte müssen im Ergebnis 2024 leer sein
        ok &= neu_ok
        out.append(f"{'OK ' if neu_ok else 'ABW'} Produkte HH {D.Y} im HH {V.pj} vorhanden: {len(D.PRODS) - len(fehlt)} von "
                   f"{len(D.PRODS)}" + (f" (fehlen, erst ab {V.pj + 1} geplant: {', '.join(fehlt)})" if fehlt else ""))
        weg = [p for p in V.PRODS if p not in D.P]
        if V is D.V:   # einmal: Zuschuss je Nutzer gegen T5-Normierung (analysen/aufgabenart/freiwillig/normierung.csv)
            nf = ROOT / "analysen/aufgabenart/freiwillig/normierung.csv"
            if nf.exists():
                abw_n, n_n = [], 0
                for row in csv.DictReader(open(nf, encoding="utf-8"), delimiter=";"):
                    r_, md_ = menge_reihe(D, row["produkt"])
                    if not md_ or row["einheit"].lower()[:6] not in md_[1].lower():   # gleiche Mengenart (T5 hat teils zwei)
                        continue
                    sp = f"{row['jahr']} {'Ist' if row['wertart'] == 'Ergebnis' else 'Plan'}" \
                        if row["wertart"] == "Ergebnis" or int(row["jahr"]) < D.Y_VJ else row["jahr"]
                    if not r_ or sp not in r_:
                        continue
                    n_n += 1
                    if abs(float(row["menge"]) - r_[sp][0]) > 0.5:
                        abw_n.append(f"{row['produkt']} {sp}: T5 {row['menge']} / T8 {r_[sp][0]}")
                ok &= not abw_n
                out.extend("ABW Menge " + x for x in abw_n)
                out.append(f"{'OK ' if not abw_n else 'ABW'} Mengen je Produkt = T5-Normierung (normierung.csv), {n_n} Werte")
        if weg:
            out.append(f"HINWEIS Produkte nur im HH {V.pj}: " + ", ".join(
                f"{p} (Ergebnis {V.Y_IST}: {V.p(p, 25, V.Y_IST):,.2f})" for p in weg))
    return ok, out


# ---------------------------------------------------------------- Zuschuss je Mengeneinheit (Vorgabe Christian 03.12., Checkliste D4)
# Mengengröße = Grundzahl des Produktblatts (Anzahl). Jahre: Ist 2024 und Plan 2025 aus dem HH 2026, Ist 2025 bis 2030 aus dem
# HH 2027. Kennzahlen des HH 2025 sind ungeprüft (Vorgabe P) und werden nicht verwendet. Zuschuss = −Ergebnis Z. 25, also mit
# Personal, Abschreibungen und interner Leistungsverrechnung. Mehrere gleichartige Mengen werden nur dort addiert, wo sie
# dieselbe Einheit zählen (kuratiert in MENGE_SUMME); uneinheitliche Mengen bleiben ohne Kennzahl.
RE_MENGE = re.compile(r"besucher|schülerzahl|schüleranzahl|^schüler$|fälle|nutzer|kursteilnehmer|bedarfsgemeinschaft|"
                      r"leistungsberechtigte|^anträge$|^personen|kinder, für die|beistandschaften|amtsvormundschaften|"
                      r"geförderte projekte|wohnform", re.I)
MENGE_WAHL = {   # Produkt -> (Grundzahlen, die addiert werden, Einheit im Singular)
    "24111": (("Schüleranzahl - Insgesamt",), "Schüler"),
    "31161": (("Bedarfsgemeinschaften (BG) - bei Erwersminderung (Jahresdurchschnitt)",
               "Bedarfsgemeinschaft (BG) - im Alter (Jahresdurchscnitt)"), "Bedarfsgemeinschaft"),
    "31211": (("Bedarfsgemeinschaft (BG)",), "Bedarfsgemeinschaft"),
    "34511": (("Anzahl der bearbeiteten Fälle",), "Fall"),
    "36331": (("Ambulante Hilfen zur Erziehung", "Sationäre Hilfen zur Erziehung", "Pflegkinder - minderjährig"), "Hilfefall"),
    "36332": (("Hilfen UMA - gesamt",), "Hilfefall"),
    "36341": (("Ambulante Hilfen für junge Volljährige", "Stationäre Hilfen für junge Volljährige", "Pflegkinder - volljährig"),
              "Hilfefall"),
    "36342": (("Inobhutnahmen in Einrichtungen", "Inobhutnahmen in Pflegefamilien"), "Inobhutnahme"),
    "36343": (("Ambulante Eingliederungshilfen", "Sationäre Eingliederungshilfen"), "Hilfefall"),
}
MENGE_OHNE = {"31151", "41431"}   # uneinheitliche Fallarten (Bestattung/Blindenhilfe/§ 67; Psychiatrie/KJPD/Sucht)


def menge_einheit(name):
    n = name.lower()
    for key, wort in (("besucher", "Besucher"), ("schüler", "Schüler"), ("kursteilnehmer", "Kursteilnehmer"),
                      ("bedarfsgemeinschaft", "Bedarfsgemeinschaft"), ("leistungsberechtigte", "Leistungsberechtigten"),
                      ("anträge", "Antrag"), ("personen", "Person"), ("kinder", "Kind"), ("beistandschaft", "Beistandschaft"),
                      ("vormundschaft", "Vormundschaft"), ("projekte", "Projekt"), ("wohnform", "Fall"), ("fälle", "Fall"),
                      ("nutzer", "Nutzer")):
        if key in n:
            return wort
    return "Einheit"


def menge_def(D, p):
    """(Liste Grundzahlen, Einheit) oder None."""
    if p in MENGE_OHNE:
        return None
    if p in MENGE_WAHL:
        namen, einheit = MENGE_WAHL[p]
        return (list(namen), einheit) if all((p, n) in D.GZ for n in namen) else None
    kand = [kn for (pp, kn) in D.GZ if pp == p and RE_MENGE.search(kn)
            and (next(iter(D.GZ[(pp, kn)].values()))[1] in ("Anzahl", "BG", None))]
    if len(kand) != 1:
        return None
    return [kand[0]], menge_einheit(kand[0])


def menge_reihe(D, p):
    """Mengen je Spalte: Ist J0 und Plan Y_IST aus HH Vorjahr, sonst HH Planjahr. Rückgabe dict Spalte -> (Menge, Seite, Dok)."""
    md = menge_def(D, p)
    if not md:
        return None, None
    namen, einheit = md
    V, J0 = D.V, D.V.Y_IST
    def summe(Dx, j):
        werte = [Dx.GZ.get((p, n), {}).get(j) for n in namen]
        if any(w is None or w[0] is None for w in werte):
            return None
        return sum(w[0] for w in werte), werte[0][2], Dx.dok
    r = {}
    V2 = getattr(D, "V2", None)
    pdf_v2 = {}
    if V2 and len(namen) == 1 and (p, namen[0]) not in V2.GZ and p in V2.PM:
        # Grundzahl im HH 2025 nicht in der DB: Zeile „<Name> Anzahl n1 n2 …“ direkt aus dem Seitentext des Produkts (wie T5)
        rx = re.compile(r"^" + re.escape(namen[0]) + r" Anzahl ((?:[0-9.]+ ?){2,6})$", re.M)
        for sx in range(V2.PM[p]["s1"] or 0, (V2.PM[p]["s2"] or 0) + 1):
            m_ = rx.search(V2.seiten.get((V2.dok, sx), ""))
            if m_:
                zz = [float(z.replace(".", "")) for z in m_.group(1).split()]
                pdf_v2 = {V2.Y_IST: (zz[0], sx, V2.dok), J0: (zz[1], sx, V2.dok)}
                break
    if V2:   # HH 2025: Kennzahlen ungeprüft (P) -> nur, wenn jede Zahl wörtlich auf der PDF-Seite steht (Abgleich T5-Pilot)
        for sp, j in ((f"{V2.Y_IST} Ist", V2.Y_IST), (f"{J0} Plan", J0)):
            if j in pdf_v2:
                r[sp] = pdf_v2[j]
                continue
            x = summe(V2, j)
            if x and x[0] and x[0] > 0:
                txt = norm(V2.seiten.get((V2.dok, x[1]), ""))
                belegt = all(any(f" {t} " in f" {txt} " for t in (de(w[0], 0), str(int(w[0]))))
                             for w in [V2.GZ[(p, n)][j] for n in namen] if w[0] == int(w[0]))
                if belegt:
                    r[sp] = x
    for sp, Dx, j in ((f"{J0} Ist", V, J0), (f"{D.Y_IST} Plan", V, D.Y_IST), (f"{D.Y_IST} Ist", D, D.Y_IST),
                      (str(D.Y_VJ), D, D.Y_VJ), (str(D.Y), D, D.Y), (str(D.Y_END), D, D.Y_END)):
        x = summe(Dx, j)
        if x and x[0] and x[0] > 0:
            r[sp] = x
    return (r, (namen, einheit)) if len(r) >= 3 else (None, None)


def je_wert(eur, menge):
    return f"{de(eur / menge, 2)} EUR"   # wie T5-Pilot (NORMIERUNG.md): zwei Nachkommastellen


def menge_saetze(D, p):
    """Satz „Zuschuss je <Einheit>“ über die Jahre [R] und Plausibilitätshinweise [Muster]. Rückgabe (Sätze, Musterliste, Tabellenzeilen)."""
    r, md = menge_reihe(D, p)
    if not r:
        return [], [], []
    namen, einheit = md
    V, J0, Y_IST, Y_VJ, Y, Y_END = D.V, D.V.Y_IST, D.Y_IST, D.Y_VJ, D.Y, D.Y_END
    V2 = D.V2
    zu = {f"{V2.Y_IST} Ist": -V2.p(p, 25, V2.Y_IST), f"{J0} Plan": -V2.p(p, 25, J0), f"{J0} Ist": -V.p(p, 25, J0), f"{Y_IST} Plan": -V.p(p, 25, Y_IST), f"{Y_IST} Ist": -D.p(p, 25, Y_IST),
          str(Y_VJ): -D.p(p, 25, Y_VJ), str(Y): -D.p(p, 25, Y), str(Y_END): -D.p(p, 25, Y_END)}
    if zu.get(str(Y), 0) <= 0:
        return [], [], []          # Überschuss: keine Zuschusskennzahl
    je = {sp: zu[sp] / r[sp][0] for sp in r if zu.get(sp, 0) > 0}
    mname = namen[0] if len(namen) == 1 else " + ".join(namen)
    bel = "; ".join(sorted({f"{d_} S. {s}" if d_ != D.dok else f"S. {s}" for _, s, d_ in r.values()}))
    reihe = [sp for sp in (f"{V2.Y_IST} Ist", f"{J0} Ist", f"{Y_IST} Ist", str(Y), str(Y_END)) if sp in je]
    txt = [f"{je_wert(zu[sp], r[sp][0])} im {'Ist ' + sp.split()[0] if 'Ist' in sp else 'Plan ' + sp}" for sp in reihe]
    saetze = [f"Je {einheit} beträgt der Zuschussbedarf " + (", ".join(txt[:-1]) + " und " + txt[-1] if len(txt) > 1 else txt[0])
              + f" [R]; Mengengröße „{mname}“ laut Produktblatt ({bel})."]
    muster = []
    # 1 pauschale Mengenplanung: gleiche Planmenge in allen Planjahren, Ist weicht relevant ab
    plan_jahre = [j for j in range(Y_VJ, Y_END + 1)]
    pm = [sum(D.GZ.get((p, n), {}).get(j, (None,))[0] or 0 for n in namen) for j in plan_jahre]
    ist = r.get(f"{Y_IST} Ist", (None,))[0]
    if len(set(pm)) == 1 and ist and abs(pm[0] - ist) / ist >= 0.05:
        muster.append(("Menge pauschal geplant",
                       f"Die Planmenge ist von {Y_VJ} bis {Y_END} gleich {de(pm[0], 0)} und liegt damit {proz(pm[0], ist)} "
                       f"{'über' if pm[0] > ist else 'unter'} dem Ist {Y_IST} ({de(ist, 0)}); der Zuschuss je {einheit} im Plan "
                       f"hängt an dieser Annahme."))
    # 2 Planmenge gegen Ist (Treffsicherheit der Mengenplanung), 2024 und 2025
    teile = []
    for jj, Vx in ((J0, V2), (Y_IST, V)):
        pl, iw = r.get(f"{jj} Plan", (None,))[0], r.get(f"{jj} Ist", (None,))[0]
        if pl and iw and abs(pl - iw) / iw >= 0.10:
            t = (f"für {jj} waren {de(pl, 0)} geplant ({vj_beleg(D, [r[f'{jj} Plan'][1]], Vx)}), erreicht wurden "
                 f"{de(iw, 0)} ({r[f'{jj} Ist'][2]} S. {r[f'{jj} Ist'][1]}; {'+' if iw > pl else '−'}{proz(iw, pl)})")
            if len(namen) > 1:   # Summe mehrerer Grundzahlzeilen: Bestandteile getrennt nennen (Hinweis P zu 36342)
                Di = {Dx_.dok: Dx_ for Dx_ in (D, D.V, V2)}[r[f"{jj} Ist"][2]]
                komp = [f"{n} {de(Vx.GZ[(p, n)][jj][0], 0)} geplant, {de(Di.GZ[(p, n)][jj][0], 0)} erreicht"
                        for n in namen if (p, n) in Vx.GZ and (p, n) in Di.GZ]
                if len(komp) == len(namen):
                    t += " – beides Summen [R]: " + "; ".join(komp)
            teile.append(t)
    if teile:
        muster.append(("Mengenplanung weicht vom Ist ab", "Mengenplanung: " + "; ".join(teile) + "."))
    # 3 Sprung des Zuschusses je Einheit vom Ist zum Plan
    if f"{Y_IST} Ist" in je and str(Y) in je:
        a, b = je[f"{Y_IST} Ist"], je[str(Y)]
        if abs(b - a) / a >= 0.20 and relevant(zu[str(Y)] - zu[f"{Y_IST} Ist"], zu[f"{Y_IST} Ist"]):
            dm = (r[str(Y)][0] - ist) / ist if ist else 0
            muster.append(("Sprung je Einheit",
                           f"Der Zuschuss je {einheit} steigt vom Ist {Y_IST} zum Plan {Y} um {proz(b, a)}" if b > a else
                           f"Der Zuschuss je {einheit} sinkt vom Ist {Y_IST} zum Plan {Y} um {proz(b, a)}")
                           )
            m = muster[-1]
            zusatz = (f", die Menge {'steigt' if dm > 0 else 'sinkt'} dabei um {de(abs(dm) * 100, 0)} %" if abs(dm) >= 0.02
                      else ", bei nahezu gleicher Menge")
            muster[-1] = (m[0], m[1] + zusatz + ".")
    # 3b Sprung je Einheit in der Finanzplanung (Planjahr -> Endjahr)
    if str(Y) in je and str(Y_END) in je:
        a, b = je[str(Y)], je[str(Y_END)]
        if abs(b - a) / a >= 0.20 and relevant(zu[str(Y_END)] - zu[str(Y)], zu[str(Y)]):
            muster.append(("Sprung je Einheit",
                           f"Bis {Y_END} {'steigt' if b > a else 'sinkt'} der Zuschuss je {einheit} laut Finanzplanung auf "
                           f"{je_wert(zu[str(Y_END)], r[str(Y_END)][0])} ({'+' if b > a else '−'}{proz(b, a)} gegenüber {Y})"
                           + (", bei gleicher Planmenge." if abs(r[str(Y_END)][0] - r[str(Y)][0]) < 1 else ".")))
    # 4 Gegenläufig: Menge sinkt, Zuschuss steigt (oder umgekehrt) zwischen Ist und Plan
    if ist and str(Y) in r:
        dm = r[str(Y)][0] - ist
        dz = zu[str(Y)] - zu[f"{Y_IST} Ist"]
        if abs(dm) / ist >= 0.05 and relevant(dz, zu[f"{Y_IST} Ist"]) and (dm > 0) != (dz > 0):
            muster.append(("Menge und Zuschuss gegenläufig",
                           f"Vom Ist {Y_IST} zum Plan {Y} {'sinkt' if dm < 0 else 'steigt'} die Menge um {proz(r[str(Y)][0], ist)}, "
                           f"der Zuschussbedarf {'steigt' if dz > 0 else 'sinkt'} um {betrag(dz)}."))
    if muster:
        saetze.append("Plausibilität [Muster]: " + " ".join(m[1] for m in muster))
    spalten = (f"{V2.Y_IST} Ist", f"{J0} Plan", f"{J0} Ist", f"{Y_IST} Plan", f"{Y_IST} Ist", str(Y_VJ), str(Y), str(Y_END))
    zeilen = [f"| {mname[:40]} | " + " | ".join(de(r[sp][0], 0) if sp in r else "–" for sp in spalten) + " |",
              f"| Zuschuss je {einheit} (EUR) | " + " | ".join(de(je[sp], 2) if sp in je else "–" for sp in spalten) + " |"]
    return saetze, muster, zeilen


def produkt_text(D, p, MP):
    """Analysetext für ein Produkt (2–5 Sätze) und Kerntabelle darunter."""
    Y_IST, Y_VJ, Y, Y_END = D.Y_IST, D.Y_VJ, D.Y, D.Y_END
    e = {j: D.p(p, 25, j) for j in D.jahre}
    s = D.ps_(p)
    d = e[Y] - e[Y_VJ]
    saetze = [kern_satz(D, e, "", [s])]
    rel = relevant(d, e[Y_VJ])
    if rel:
        eff = konto_effekte(D, [p], Y_VJ, Y)
        gleich = [x for x in eff if (x["wirkung"] > 0) == (d > 0) and abs(x["wirkung"]) >= max(25_000, 0.15 * abs(d))][:2]
        gegen = [x for x in eff if (x["wirkung"] > 0) != (d > 0) and abs(x["wirkung"]) >= max(50_000, 0.25 * abs(d))][:1]
        if gleich:
            saetze.append("Ausschlaggebend " + ("sind" if len(gleich) > 1 or gleich[0]["lab"] == "Abschreibungen" else "ist")
                          + " vor allem " + " und ".join(phrase_s(x) for x in gleich) + ".")
        if gegen:
            saetze.append(f"Gegenläufig wirken {phrase_s(gegen[0])}.")
    vs, vb = verlagerung_satz(D, [p])
    if vs:
        saetze.append(vs)
    eff_end = konto_effekte(D, [p], Y, Y_END)
    dz = e[Y_END] - e[Y]
    tr = next((phrase_s(x) for x in eff_end if (x["wirkung"] > 0) == (dz > 0) and abs(x["wirkung"]) >= 0.4 * abs(dz)), None)
    saetze.append(fipla_satz(D, e, tr if relevant(dz, e[Y]) else None))
    H = hist_werte(D, [p])
    saetze += hist_saetze(D, e, *H)
    m_saetze, _, m_zeilen = menge_saetze(D, p)
    saetze += m_saetze
    ms_alle = [m for m in MP if m["schluessel"] == p or m["schluessel"].startswith(p + ".")]
    ms = [m for m in ms_alle if m["muster"] not in MUSTER_VJ + MUSTER_MENGE]   # stehen schon als eigener Satz im Text
    if ms:
        m = sorted(ms, key=lambda m: (MUSTER_RANG.get(m["muster"], 9), -abs(m["betrag_eur"])))[0]
        weitere = sorted({x["muster"] for x in ms} - {m["muster"]})
        saetze.append(f"Auffällig [Muster]: {m['satz']}" + (f" Weitere Hinweise: {', '.join(weitere)}." if weitere else ""))
    aa = D.AA.get(p)
    if aa:
        saetze.append(f"Einstufung T5: {aa[1]} [E].")
    V, V2, J0 = D.V, D.V2, D.V.Y_IST
    tab = [f"| TEUR | {V2.Y_IST} Ist | {J0} Plan | {J0} Ist | {Y_IST} Plan | {Y_IST} Ist | {Y_VJ} | {Y} | {Y_END} |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for z, n in ((9, "Erträge (Z. 9)"), (17, "Aufwendungen (Z. 17)"), (25, "Ergebnis (Z. 25)")):
        tab.append(f"| {n} | {teur(V2.p(p, z, V2.Y_IST))} | {teur(V2.p(p, z, J0))} | {teur(V.p(p, z, J0))} | "
                   f"{teur(V.p(p, z, Y_IST))} | " + " | ".join(teur(D.p(p, z, j)) for j in (Y_IST, Y_VJ, Y, Y_END)) + " |")
    tab += m_zeilen
    tab.append(f"\nBeleg: Teilergebnisplan {S(s)}; {J0} Ist und {Y_IST} Plan aus dem HH {V.pj} ({vj_beleg(D, H[1])}); "
               f"{V2.Y_IST} Ist und {J0} Plan aus dem HH {V2.pj} ({vj_beleg(D, H[3], V2)}).")
    return " ".join(saetze), "\n".join(tab), rel, [m["muster"] for m in ms_alle if m["ebene"] == "produkt"]


def mengen_text(D, prods, subjekt, seiten_kern, MP, hist=None):
    """Analysetext für eine Produktmenge (Amt oder Teilhaushalt)."""
    Y_IST, Y_VJ, Y, Y_END = D.Y_IST, D.Y_VJ, D.Y, D.Y_END
    e = {j: sum(D.p(p, 25, j) for p in prods) for j in D.jahre}
    d = e[Y] - e[Y_VJ]
    zuschuss = e[Y] <= 0
    sgn = (lambda x: -x) if zuschuss else (lambda x: x)   # Darstellung in Richtung der Kerngröße
    saetze = [kern_satz(D, e, subjekt, seiten_kern)]
    pd = sorted(((D.p(p, 25, Y) - D.p(p, 25, Y_VJ), p) for p in prods), key=lambda x: -abs(x[0]))
    brutto = sum(abs(dp) for dp, _ in pd)

    def top_grund(p, j0, j1, dp):
        return next((x for x in konto_effekte(D, [p], j0, j1) if (x["wirkung"] > 0) == (dp > 0)), None)

    if relevant(d, e[Y_VJ]):
        gleich = [(dp, p) for dp, p in pd if (dp > 0) == (d > 0) and abs(dp) >= max(25_000, 0.15 * abs(d))][:3]
        if gleich:
            gruende = [top_grund(p, Y_VJ, Y, dp) for dp, p in gleich]
            liste = [f"{pname(D, p)} ({vzb(sgn(dp))})" for dp, p in gleich]
            wort = "Den Anstieg" if sgn(d) > 0 else "Den Rückgang"
            satz = f"{wort} tragen vor allem " + (", ".join(liste[:-1]) + " und " + liste[-1] if len(liste) > 1 else liste[0])
            labs = {g["lab"] for g in gruende if g}
            if len(gleich) > 1 and len(labs) == 1 and all(gruende):
                satz += f", jeweils vor allem durch {phrase(gruende[0], mit_betrag=False)}"
            elif gruende[0]:
                satz += f"; bei {D.PM[gleich[0][1]]['bez']} vor allem {phrase(gruende[0])}"
            saetze.append(satz + f" ({seiten_text([D.ps_(p) for _, p in gleich])}).")
        gegen = [(dp, p) for dp, p in pd if (dp > 0) != (d > 0) and abs(dp) >= max(50_000, 0.25 * abs(d))][:1]
        if gegen:
            dp, p = gegen[0]
            g = top_grund(p, Y_VJ, Y, dp)
            saetze.append(f"Gegenläufig entwickelt sich {pname(D, p)} ({vzb(sgn(dp))})"
                          + (f", vor allem durch {phrase(g)}" if g else "") + f" ({S(D.ps_(p))}).")
        if brutto >= SCHWELLE_GROSS and brutto >= 3 * abs(d):
            saetze.append(f"Netto verdeckt das größere Verschiebungen: Die Produkte bewegen sich zusammen um {betrag(brutto)} [R].")
    elif brutto >= SCHWELLE_GROSS and len(pd) > 1:
        (d1, p1) = pd[0]
        (d2, p2) = next(((x, q) for x, q in pd[1:] if (x > 0) != (d1 > 0)), pd[1])
        saetze.append(f"Dahinter verschieben sich Beträge zwischen Produkten [R]: {pname(D, p1)} ({vzb(sgn(d1))}) und "
                      f"{pname(D, p2)} ({vzb(sgn(d2))}) ({seiten_text([D.ps_(p1), D.ps_(p2)])}).")
    vs, vb = verlagerung_satz(D, prods)
    if vs:
        if zuschuss:
            n0, n1 = -e[Y_VJ], -e[Y] + vb
            vs += (f" Vergleichbar gerechnet {'steigt' if n1 > n0 else 'sinkt'} der Zuschussbedarf damit um "
                   f"{betrag(n1 - n0)} statt um {betrag(-e[Y] - n0)} [R].")
        saetze.append(vs)
    # Finanzplanung
    dz = e[Y_END] - e[Y]
    tr = None
    if relevant(dz, e[Y]):
        pz = sorted(((D.p(p, 25, Y_END) - D.p(p, 25, Y), p) for p in prods), key=lambda x: -abs(x[0]))
        dp, p = next(((x, q) for x, q in pz if (x > 0) == (dz > 0)), (0, None))
        if p and abs(dp) >= 0.25 * abs(dz):
            g = top_grund(p, Y, Y_END, dp)
            tr = (f"{pname(D, p)} ({vzb(sgn(dp))}"
                  + (f", {phrase(g, mit_betrag=False)}" if g and abs(g['wirkung']) >= 0.5 * abs(dp) else "")
                  + f", {S(D.ps_(p))})")
    saetze.append(fipla_satz(D, e, tr))
    if hist:
        saetze += hist_saetze(D, e, *hist)
    # Auffälligkeit
    ms = [m for m in MP if m["schluessel"].split(".")[0] in prods and m["muster"] not in MUSTER_VJ + MUSTER_MENGE]
    if ms:
        delle = [m for m in ms if m["muster"] == "Delle im Vorjahresansatz"]
        if len(delle) >= 2:
            saetze.append(f"Auffällig [Muster]: Bei {ZAHLWORT.get(len(delle), len(delle))} Produkten lag der Personalansatz {Y_VJ} deutlich unter dem "
                          f"Ist {Y_IST} und steigt {Y} wieder ({', '.join(m['schluessel'] for m in delle)}; "
                          f"{seiten_text([m['seite'] for m in delle])}). Der Anstieg {Y} ist deshalb zum Teil eine Rückkehr "
                          f"auf das Niveau des Ist [R]." + (f" {kontext_satz(prods)}" if kontext_satz(prods) else ""))
        else:
            m = sorted(ms, key=lambda m: (MUSTER_RANG.get(m["muster"], 9), -abs(m["betrag_eur"])))[0]
            sz = m["satz"][:-1]
            rz = " [R]" if sz.endswith(" [R]") else ""
            bel = "" if m.get("beleg_im_satz") else f" (S. {m['seite']})"
            saetze.append(f"Auffällig [Muster] bei {pname(D, m['schluessel'].split('.')[0])}: {sz[:len(sz) - len(rz)]}"
                          f"{bel}{rz}.")
    return " ".join(saetze), e


def produkt_tabelle(D, prods, MP, nur_relevant=False, max_n=None):
    Y_VJ, Y, Y_END, J0 = D.Y_VJ, D.Y, D.Y_END, D.V.Y_IST
    J00 = D.V2.Y_IST
    zeilen = [f"| Produkt | {J00} Ist | {J0} Ist | {Y_VJ} | {Y} | Veränderung | {Y_END} | Hinweis | Beleg |",
              "|---|---:|---:|---:|---:|---:|---:|---|---|"]
    n = 0
    for p in sorted(prods, key=lambda p: -abs(D.p(p, 25, Y) - D.p(p, 25, Y_VJ))):
        a0, a1 = D.p(p, 25, Y_VJ), D.p(p, 25, Y)
        rel = relevant(a1 - a0, a0)
        if nur_relevant and not rel:
            continue
        n += 1
        if max_n and n > max_n:
            break
        ms = sorted({m["muster"] for m in MP if m["ebene"] == "produkt" and m["schluessel"] == p}, key=lambda x: MUSTER_RANG.get(x, 9))
        name = pname(D, p)
        zeilen.append(f"| {'**' + name + '**' if rel else name} | {teur(D.V2.p(p, 25, J00))} | {teur(D.V.p(p, 25, J0))} | {teur(a0)} | {teur(a1)} | {teur(a1 - a0, vz=True)} | "
                      f"{teur(D.p(p, 25, Y_END))} | {', '.join(ms) if ms else ('relevant' if rel else '')} | {S(D.ps_(p))} |")
    if len(zeilen) == 2:
        return ""
    return (f"Ergebnis Z. 25 in TEUR (negativ = Zuschussbedarf); fett = Veränderung relevant nach E-011; {J00} Ist aus dem "
            f"HH {D.V2.pj} ({D.V2.dok}), {J0} Ist aus dem HH {D.V.pj} ({D.V.dok}).\n\n" + "\n".join(zeilen))


# ---------------------------------------------------------------- Faktencheck: Aussagen der Verwaltung gegen die Planzahlen
# Querbudgets, deren Abgrenzung sich aus Sachkonten nachvollziehen lässt (S. 15). Damit lässt sich das Budget „ohne
# Querbudgets“ des Vorberichts aus den Produktkonten nachrechnen. 99-4/99-7: Kontenabgrenzung von T8 aus den
# Vorberichtstabellen S. 42 abgeleitet (Summen 2027 stimmen exakt).
QB1_ERTRAG = ("414005", "414101", "414105", "448101", "448111", "448201", "448401", "448501", "448804")
QB1_EXTRA = ("501903", "541105", "545501", "545502")
QB1_OHNE = ("501900", "501901", "501902", "501904", "501907", "501908", "503902", "503903", "503904")
QB4_PROD = ("11171", "25211", "25212", "25213", "26312")


def querbudget_konto(p, k):
    if k in QB1_OHNE:
        return None
    if k.startswith(("50", "51")) or k in QB1_EXTRA or k in QB1_ERTRAG:
        return "99-1"
    if k.startswith(("4531", "4534", "4571", "4581", "5711", "5471")):
        return "99-2"
    if k in ("481100", "581100", "581102"):
        return "99-3"
    if p in QB4_PROD and k in ("521100", "521101", "521102"):
        return "99-4"
    if p == "54211" and k in ("522100", "522110", "522120"):
        return "99-7"
    return None


def ohne_querbudgets(D, prods, j):
    """Ergebnis der Produkte ohne die aus Sachkonten abgrenzbaren Querbudgets 99-1/2/3/4/7 [R]."""
    tot = sum(D.p(p, 25, j) for p in prods)
    for p in prods:
        for key in D.K_by_p.get(p, []):
            if querbudget_konto(*key):
                z = D.K_meta[key][0]
                tot -= (1 if (z in ZEILEN_ERTRAG or z == 23) else -1) * D.k(key, j)
    return tot


RE_VB_TAB = re.compile(r"in EUR Ergebnis (\d{4}) Plan (\d{4}) Plan (\d{4})\n(.{0,160}?)Erträge (-?[0-9.,]+) (-?[0-9.,]+) (-?[0-9.,]+)\n"
                       r"Aufwendungen (-?[0-9.,]+) (-?[0-9.,]+) (-?[0-9.,]+)\nBudget - Zuschuss/Überschuss "
                       r"(-?[0-9.,]+) (-?[0-9.,]+) (-?[0-9.,]+)", re.S)
RE_VB_ZEILE = re.compile(r"^(\d{5}) (-?[0-9.]+,[0-9]+) (-?[0-9.]+) (-?[0-9.]+) (-?[0-9.]+)$", re.M)
RE_VB_SATZ = re.compile(r"(?:Der|Das) (Zuschuss|Überschuss|Budget)\b[^.]{0,80}?(erhöht|verringert) sich[^.]{0,40}? um "
                        r"([0-9.]+,[0-9]) TEUR|(erhöht|verringert) sich der (Zuschuss|Überschuss) um ([0-9.]+,[0-9]) TEUR|"
                        r"Das Budget [0-9-]+ hat zum Vorjahr einen (Mehrbedarf|Minderbedarf) von ([0-9.]+,[0-9]) TEUR")
# Einzelaussagen der Verwaltung zu Produkten ohne eigene Tabelle (wörtlich, gegen den Seitentext geprüft)
PRODUKT_AUSSAGEN = {
    "12711": (49, "Der Rettungsdienst ist in Erträgen und Aufwendungen vollständig ausgeglichen.", "ausgeglichen"),
    "36332": (81, "Die Planansätze für 2027 wurden trotz sinkender Fallzahlen nicht verändert.", "unverändert"),
    "42111": (57, "Der Zuschuss für die Sportförderung verringert sich um 25,0 TEUR auf 100,0 TEUR. Eine Erhöhung auf "
                  "125,0 TEUR wurde vom Kreistag einmalig nur für das HHJ 2026 beschlossen.", "betrag"),
    "53711": (89, "Der Überschuss im BgA Duale Systeme verringert sich zum Vorjahr um 73,5 TEUR.", "betrag"),
    "54711": (69, "Im Vergleich zum Vorjahr erhöht sich der Zuschuss um 814,3 TEUR.", "betrag"),
}


def zahl_de(x):
    return float(x.replace(".", "").replace(",", "."))


def vb_tabellen(D):
    """Tabellen „Ergebnis Vj-2 / Plan Vj / Plan Pj“ des Vorberichts je Amt bzw. Produkt (ohne Querbudgets)."""
    res = {}
    for (dok, s), t in sorted(D.seiten.items(), key=lambda x: x[0][1]):
        if s > 125:
            continue
        nt = t
        for m in RE_VB_TAB.finditer(nt):
            if tuple(int(m.group(i)) for i in (1, 2, 3)) != (D.Y_IST, D.Y_VJ, D.Y):
                continue
            kopf = m.group(4).strip()
            k = re.match(r"(\d{5}|\d{2}(?:-\d)?)\b", kopf)
            key = k.group(1) if k else None
            if not key:
                tb = re.search(r"Teilbudget (\d{2}) - [^\n]*\n?$", nt[:m.start()])
                key = tb.group(1) if tb else None
            if not key or key in res:
                continue
            w = [zahl_de(m.group(i)) for i in range(5, 14)]
            rest = norm(nt[m.end():m.end() + 500])
            satz = None
            ms = RE_VB_SATZ.search(rest)
            if ms and ms.start() < 250:
                a = rest.rfind(". ", 0, ms.start())
                b = rest.find(".", ms.end())
                satz = rest[a + 2 if a >= 0 else 0:b + 1 if b >= 0 else None].strip()
                satz = re.sub(r"^\d{2,3} ", "", satz)  # Seitenzahl nach Umbruch
            res[key] = dict(seite=s, ertrag=w[0:3], aufwand=w[3:6], saldo=w[6:9], satz=satz)
        for m in RE_VB_ZEILE.finditer(t):
            key = m.group(1)
            if key in D.PM and key not in res and "Vergleich" in t:
                w = [zahl_de(m.group(i)) for i in (2, 3, 4)]
                res[key] = dict(seite=s, ertrag=None, aufwand=None, saldo=w, satz=None,
                                tabelle_vergleich=zahl_de(m.group(5)))
    return res


def aussage_richtung(satz):
    """+1 = Verbesserung für den Haushalt (Zuschuss sinkt/Überschuss steigt), −1 = Verschlechterung; Betrag in EUR."""
    m = RE_VB_SATZ.search(satz or "")
    if not m:
        return None, None
    if m.group(1):
        art, rich, wert = m.group(1), m.group(2), m.group(3)
    elif m.group(4):
        art, rich, wert = m.group(5), m.group(4), m.group(6)
    else:
        art, rich, wert = "Budget", m.group(7), m.group(8)
    besser = (art == "Überschuss" and rich == "erhöht") or (art in ("Zuschuss", "Budget") and rich == "verringert") \
        or rich == "Minderbedarf"
    return (1 if besser else -1), zahl_de(wert) * 1000


def saldo_satz(D, a, b, seite):
    """„Laut Tabelle des Vorberichts sinkt der Zuschuss von 957,1 TEUR auf 733,8 TEUR, also um 223,3 TEUR (S. 57).“"""
    if (a <= 0) == (b <= 0):
        wort = "Zuschuss" if b <= 0 else "Überschuss"
        n0, n1 = (-a, -b) if b <= 0 else (a, b)
        return (f"Laut Tabelle des Vorberichts {'steigt' if n1 > n0 else 'sinkt'} der {wort} von {teur(n0)} TEUR ({D.Y_VJ}) "
                f"auf {teur(n1)} TEUR ({D.Y}), also um {teur(abs(n1 - n0))} TEUR (S. {seite}).")
    return (f"Laut Tabelle des Vorberichts dreht das Budget von {teur(a)} TEUR ({D.Y_VJ}) auf {teur(b)} TEUR ({D.Y}) "
            f"(S. {seite}).")


# ---------------------------------------------------------------- Faktencheck Landesrecht (Auftrag nach PR #67, R)
# Normtext aus docs/06_RECHTSGRUNDLAGEN.md (R-Q22 ÖPNVG LSA, R-Q26 AufnG); Planwerte aus dem Haushalt, Zitate geprüft.
RECHT_BELEGE = [  # (Seite, wörtlicher Prüftext)
    (69, "Gem. § 9 ÖPNVG LSA wird der Landkreis im Jahr 2027 3.441,0 TEUR erhalten."),
    (70, "Anteil aus Mitteln § 9 ÖPNVG 2.007.479,40 € 2.007.479,40 € 2.007.479,40 €"),
    (70, "Anteil aus Mitteln § 9 ÖPNVG 1.433.520,60 € 1.433.520,60 € 1.433.520,60 €"),
    (63, "Personen 1.909 1.355 1.200 1.300"),
    (63, "Transferaufwendungen 15.674,9 15.979,8 18.008,9 19.148,7"),
    (64, "Derzeit beträgt die Fallpauschale 13.500,00 EUR pro Leistungsempfänger und Jahr."),
    (64, "mit 14.652,85 EUR über dieser Fallpauschale. Die Fallpauschale ist somit nicht auskömmlich."),
    (64, "Planmäßig geht der Landkreis jedoch nicht davon aus"),
    (64, "Für das HHJ 2027 werden - analog zum Vorjahr - 100,0 TEUR eingeplant"),
]
OEPNVG9_GESAMT, OEPNVG9_ANTEIL = 31_000_000, 0.1110          # § 9 Abs. 1 ÖPNVG LSA (docs/06, R-Q22)
ASYL_PRODUKTE = ("31311", "31321", "31331", "31341", "31351")


def recht_check(D, key):
    """Zusätzlicher Faktencheck gegen Landesrecht für die betroffenen Einheiten; None, wenn nicht betroffen."""
    Y = D.Y
    if key in ("54711", "06-3"):
        soll = OEPNVG9_GESAMT * OEPNVG9_ANTEIL
        k = ("54711", "414107")
        return ("**Faktencheck Landesrecht** (§ 9 ÖPNVG LSA, Ausbildungsverkehr)\n\n"
                f"- *Rechtsgrundlage:* Das Land zahlt jährlich 31 Mio. EUR für Rabatte im Ausbildungsverkehr, davon entfallen "
                f"11,10 % auf den Saalekreis (§ 9 Abs. 1 ÖPNVG LSA; `docs/06_RECHTSGRUNDLAGEN.md`, R-Q22).\n"
                f"- *Aussage der Verwaltung:* „Gem. § 9 ÖPNVG LSA wird der Landkreis im Jahr {Y} 3.441,0 TEUR erhalten.“ (S. 69).\n"
                f"- *Zahlen:* 31 Mio. EUR mal 11,10 % ergeben {teur(soll)} TEUR [R]. Der Kreis leitet den Betrag an die OBS "
                f"(2.007,5 TEUR) und die PNVG (1.433,5 TEUR) weiter, zusammen 3.441,0 TEUR (S. 70) [R]. Im Teilergebnisplan steckt "
                f"er im Konto 414107 „Zuweisungen für laufende Zwecke vom Land“ mit {teur(D.k(k, Y))} TEUR ({S(D.ks(k))}), das "
                f"auch die Mittel nach § 8 ÖPNVG enthält; eine eigene Zeile gibt es nicht.\n"
                f"- *Bewertung:* **bestätigt**. Planansatz, Gesetz und Weiterleitung stimmen überein; für den Kreis ist der Betrag "
                f"ein durchlaufender Posten.")
    if key == "24111":
        return ("**Faktencheck Landesrecht** (§ 9 ÖPNVG LSA)\n\n"
                f"- *Hinweis:* Die Landesmittel für den Ausbildungsverkehr nach § 9 ÖPNVG LSA (für den Saalekreis 3.441,0 TEUR, "
                f"S. 69) fließen über das Produkt ÖPNV (54711) an die Verkehrsunternehmen (S. 70). Die Schülerbeförderung selbst "
                f"plant {Y} keine Erträge ({S(D.ps_('24111', 9))}); sie entlasten dieses Produkt also nicht unmittelbar [R].")
    if key in ("06-2", "31311", "31321"):
        pausch, pers, transfer, agh = 13_500, 1_300, 19_148_700, 100_000
        land = {kto: sum(D.k((p, kto), Y) for p in ASYL_PRODUKTE if (p, kto) in D.K)
                for kto in ("448100", "448106", "448105")}
        summe = sum(land.values())
        seiten = sorted({D.ks((p, k)) for p in ASYL_PRODUKTE for k in land if (p, k) in D.K and D.k((p, k), Y)})
        return ("**Faktencheck Landesrecht** (§ 2 AufnG, Kostenerstattung Asyl)\n\n"
                f"- *Rechtsgrundlage:* Für AsylbLG-Berechtigte erstattet das Land eine vierteljährliche Pauschale je Person, ohne "
                f"Personalkosten der Verwaltung; Krankheits- und Pflegekosten über 10.000 EUR je Person und Jahr werden gesondert "
                f"erstattet (§ 2 Abs. 2 AufnG; `docs/06_RECHTSGRUNDLAGEN.md`, R-Q26).\n"
                f"- *Aussage der Verwaltung:* „Derzeit beträgt die Fallpauschale 13.500,00 EUR pro Leistungsempfänger und Jahr.“ "
                f"Die Kosten je Person liegen {Y} „mit 14.652,85 EUR über dieser Fallpauschale“; einen Eigenanteil plant der Kreis "
                f"nicht, weil es eine Aufgabe im übertragenen Wirkungskreis ist (S. 64).\n"
                f"- *Zahlen:* Geplant sind {Y} 1.300 Leistungsberechtigte und Transferaufwendungen von 19.148,7 TEUR (S. 63). Ohne die "
                f"Arbeitsgelegenheiten (100,0 TEUR, freiwillig, nicht erstattet, S. 64) ergeben sich "
                f"{de((transfer - agh) / pers, 2)} EUR je Person; die Angabe der Verwaltung ist rechnerisch stimmig [R]. "
                f"Die Pauschale ergibt bei 1.300 Personen {teur(pausch * pers)} TEUR [R]. Geplant sind dagegen Erstattungen des "
                f"Landes von {teur(summe)} TEUR (Konto 448100 {teur(land['448100'])}, 448106 {teur(land['448106'])}, "
                f"448105 Krankenkosten über 10.000 EUR {teur(land['448105'])} TEUR; {seiten_text(seiten)}), also "
                f"{teur(summe - pausch * pers)} TEUR mehr [R].\n"
                f"- *Bewertung:* **teilweise**. Die Kostenangabe ist stimmig. Die geplanten Erstattungen setzen aber mehr voraus, "
                f"als die Pauschale bei 1.300 Personen ergibt; ob das Land die Mehrkosten übernimmt, ist laut Verwaltung offen "
                f"(S. 64).")
    return None


def faktencheck(D, key, prods, VBT, VBA, mehrfach=False):
    """Abgleich der Aussage der Verwaltung mit den Planzahlen. Rückgabe: (Markdown, Bewertung, Seite)."""
    Y_VJ, Y = D.Y_VJ, D.Y
    tab = VBT.get(key)
    satz, seite = None, None
    art = None
    if key in PRODUKT_AUSSAGEN:
        seite, satz, art = PRODUKT_AUSSAGEN[key]
    elif tab and tab.get("satz"):
        satz, seite = tab["satz"], tab["seite"]
    elif key in VBA:
        satz, seite = VBA[key]
    if tab:
        seite = seite or tab["seite"]
    if not satz and not tab:
        return ("**Faktencheck:** Zu dieser Einheit ist keine bezifferte Aussage des Vorberichts erfasst.", "keine Aussage", None)
    voll = {j: sum(D.p(p, 25, j) for p in prods) for j in D.jahre}
    dv = voll[Y] - voll[Y_VJ]
    pers = -sum(D.p(p, 10, Y) - D.p(p, 10, Y_VJ) for p in prods)   # Wirkung: + = entlastet
    zeilen, bew, grund = [], None, ""
    zeilen.append(f"- *Aussage der Verwaltung:* „{satz}“ (S. {seite})." if satz else
                  f"- *Aussage der Verwaltung:* Tabelle zum Budget im Vorbericht (S. {tab['seite']}).")
    zahlen = []
    # Sonderaussagen
    if art in ("ausgeglichen", "unverändert"):
        if art == "ausgeglichen":
            ok = abs(voll[Y]) < 1
            d917 = D.p(key, 9, Y) - D.p(key, 17, Y)
            zahlen.append(f"Das Ergebnis {Y} beträgt nach interner Leistungsverrechnung {teur(voll[Y])} TEUR ({S(D.ps_(key))})."
                          + (f" Vor der Leistungsverrechnung liegen die Erträge um {teur(abs(d917))} TEUR "
                             f"{'über' if d917 > 0 else 'unter'} den Aufwendungen [R]." if abs(d917) >= 1 else ""))
            bew = "bestätigt" if ok else "widersprüchlich"
            grund = ("Erträge und Aufwendungen gleichen sich im Ergebnis aus." if ok else
                     "Erträge und Aufwendungen gleichen sich nicht aus.")
        else:
            ok = not relevant(dv, voll[Y_VJ])
            zahlen.append(f"Das Ergebnis ändert sich von {teur(voll[Y_VJ])} TEUR ({Y_VJ}) auf {teur(voll[Y])} TEUR ({Y}) "
                          f"({S(D.ps_(key))}).")
            bew = "bestätigt" if ok else "teilweise"
            grund = ("Die Ansätze bleiben im Wesentlichen gleich." if ok else
                     "Das Ergebnis ändert sich dennoch relevant nach E-011.")
    else:
        rv, bt = aussage_richtung(satz)
        if tab:
            a, b = tab["saldo"][1], tab["saldo"][2]
            dt = b - a
            zahlen.append(saldo_satz(D, a, b, tab["seite"]))
            stimmig = rv is None or (rv == (1 if dt > 0 else -1) and abs(abs(dt) - bt) <= 100)
            if rv is not None:
                zahlen[-1] = zahlen[-1][:-1] + ("; die Aussage ist rechnerisch stimmig [R]." if stimmig else
                                                "; die Aussage passt nicht zur eigenen Tabelle [R].")
            # Nachrechnung aus den Produktkonten ohne Querbudgets
            if prods and not mehrfach:
                r = {j: ohne_querbudgets(D, prods, j) for j in (Y_VJ, Y)}
                abw = max(abs(r[Y] - b), abs(r[Y_VJ] - a))
                if abw <= max(1_000, 0.005 * abs(b)):
                    zahlen.append("Die Tabelle lässt sich aus den Sachkonten der Produkte ohne Personal, Abschreibungen, "
                                  "interne Leistungen und Bauunterhaltung nachrechnen [R].")
                else:
                    zahlen.append(f"Aus den Sachkonten der Produkte ohne Personal, Abschreibungen, interne Leistungen und "
                                  f"Bauunterhaltung lässt sich die Tabelle nur bis auf {teur(abw)} TEUR nachrechnen; die "
                                  f"Differenz ist nicht aufgeklärt (etwa weitere Querbudgets wie IT oder Qualifizierung) [R].")
            elif mehrfach:
                zahlen.append("Eine Nachrechnung aus den Produktkonten ist nicht möglich, weil die Produkte mehreren Ämtern "
                              "zugeordnet sind.")
            if not stimmig:
                bew, grund = "widersprüchlich", "Aussage und Tabelle des Vorberichts passen nicht zusammen."
        elif bt is not None:
            dt = rv * bt
        else:
            dt = None
        # Vollkosten
        if prods and dt is not None:
            w = "Zuschussbedarf" if voll[Y] <= 0 else "Überschuss"
            n0, n1 = (-voll[Y_VJ], -voll[Y]) if w == "Zuschussbedarf" else (voll[Y_VJ], voll[Y])
            satz_v = (f"Mit Personal, Abschreibungen und interner Leistungsverrechnung {'steigt' if n1 > n0 else 'sinkt'} der "
                      f"{w} {'des Produkts' if len(prods) == 1 else 'der Produkte'} von {teur(n0)} TEUR auf {teur(n1)} TEUR, also um {teur(abs(n1 - n0))} TEUR [R]")
            if relevant(pers, D.p(prods[0], 10, Y_VJ) if len(prods) == 1 else sum(D.p(p, 10, Y_VJ) for p in prods)) \
                    and abs(pers) >= 50_000:
                satz_v += f"; allein der Personalaufwand {'sinkt' if pers > 0 else 'steigt'} um {teur(abs(pers))} TEUR"
            zahlen.append(satz_v + f" ({seiten_text([D.ps_(p) for p in prods])}).")
            vl = verlagerungen(D, prods) if voll[Y] <= 0 else {}
            if vl:
                vb_ = sum(v["betrag"] for v in vl.values())
                ziele = ", ".join(sorted(vl))
                dv -= vb_
                zahlen.append(f"Rechnet man die {D.Y} nach {ziele} verlagerte Werterhaltung und Wartung von {teur(vb_)} TEUR "
                              f"mit (Anlage 2 S. {', '.join(str(VERLAGERUNG_ZIEL[q][0]) for q in sorted(vl))}), "
                              f"{'steigt' if dv < 0 else 'sinkt'} der Zuschussbedarf vergleichbar um {teur(abs(dv))} TEUR [R].")
            if bew is None:
                gleich = (dv > 0) == (dt > 0) or (not relevant(dv, voll[Y_VJ]) and not relevant(dt, a if tab else voll[Y_VJ]))
                if gleich and not tab:
                    bew = "bestätigt"
                    abw = abs(abs(dv) - abs(dt))
                    grund = ("Richtung und Betrag stimmen mit dem Teilergebnisplan überein." if abw <= max(1_000, 0.05 * abs(dt))
                             else f"Die Richtung stimmt; der Betrag weicht um {teur(abw)} TEUR ab; der Vorbericht rechnet ohne "
                                  f"Querbudgets, die Ursache ist nicht einzeln geprüft [R].")
                elif gleich:
                    bew = "bestätigt"
                    grund = "Budget ohne Querbudgets und Vollkosten entwickeln sich in dieselbe Richtung."
                elif not relevant(dv, voll[Y_VJ]):
                    bew = "teilweise"
                    grund = ("Für das Budget ohne Querbudgets zutreffend; mit allen Kosten entwickelt sich das Ergebnis "
                             "leicht gegenläufig (unter der Relevanzschwelle nach E-011).")
                else:
                    bew = "teilweise"
                    grund = ("Für das Budget ohne Querbudgets zutreffend; mit allen Kosten entwickelt sich das Ergebnis "
                             "gegenläufig.")
        elif bew is None:
            bew = "nicht belegt"
            grund = "Die Aussage lässt sich aus den Planzahlen nicht nachvollziehen."
    zeilen.append("- *Zahlen:* " + " ".join(zahlen))
    zeilen.append(f"- *Bewertung:* **{bew}**. {grund}")
    return "**Faktencheck** (Abgleich mit dem Vorbericht)\n\n" + "\n".join(zeilen), bew, seite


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
        teile = [f"Das Querbudget {kz} {bez} umfasst laut Übersicht der Berechtigungsbudgets {norm(zuo or '')} (S. {s15})."]
        prods = D._q("SELECT produkt_nr FROM budget_produkt WHERE haushaltsjahr=? AND budget_kz=?", D.pj, kz)
        if prods:
            teile.append("Zugeordnet sind " + ", ".join(f"{D.PM.get(p, {}).get('bez', '')} ({p}, {S(D.ps_(p))})"
                                                       for (p,) in prods) + ".")
        # Vorbericht: Abschnitt „Querbudget 99-n“ mit Zeile „Budget - Zuschuss/Überschuss Ist Vj-1, Plan Vj, Plan Pj“
        def qb_vorbericht(Dx):
            for (dok, sx), t in sorted(Dx.seiten.items(), key=lambda x: x[0][1]):
                if sx > 125:
                    continue
                nt = norm(t)
                j = nt.find("Querbudget " + kz)
                if j < 0:
                    continue
                m = RE_QB_BETRAG.search(nt, j)
                if m:
                    return (sx, [zahl(m.group(k)) for k in (1, 2, 3)], nt[m.end():m.end() + 400])
            return None
        fund = qb_vorbericht(D)
        fund_vj = qb_vorbericht(D.V) if getattr(D, "V", None) else None
        if fund:
            sx, (a, b, c), rest = fund
            wort = "Zuschuss" if c <= 0 else "Überschuss"
            teile.append(f"Laut Vorbericht {'steigt' if abs(c) > abs(b) else 'sinkt'} der {wort} von {teur(abs(b))} TEUR "
                         f"({D.Y_VJ}) auf **{teur(abs(c))} TEUR** ({D.Y}), um {proz(abs(c), abs(b))}; im Ist {D.Y_IST} "
                         f"waren es {teur(abs(a))} TEUR (S. {sx}).")
            satz = re.match(r"\s*((?:Der|Das|Die) [^.]*?(?:Querbudget|Budget)[^.]*?[0-9],[0-9] TEUR)", rest)
            if satz:
                teile.append(f"Vorbericht: „{satz.group(1)}“ (S. {sx}).")
            if fund_vj:
                sv, (a0, b0, c0), _ = fund_vj
                st = f"{D.V.dok} S. {sv}"
                teile.append(f"Über die Jahre: Der Vorbericht des HH {D.V.pj} nennt für das Ist {D.V.Y_IST} {teur(abs(a0))} TEUR ({st}); "
                             f"bis zum Ansatz {D.Y} sind das {teur(abs(c) - abs(a0), vz=True)} TEUR ({'+' if abs(c) > abs(a0) else '−'}"
                             f"{proz(abs(c), abs(a0))}) [R].")
                if relevant(abs(a) - abs(b0), b0):
                    teile.append(f"Treffsicherheit der Planung [R]: Für {D.Y_IST} waren im HH {D.V.pj} {teur(abs(b0))} TEUR "
                                 f"angesetzt ({st}), das Ist lag mit {teur(abs(a))} TEUR um {teur(abs(abs(a) - abs(b0)))} TEUR "
                                 f"{'darüber' if abs(a) > abs(b0) else 'darunter'}.")
                if abs(c0 - b) >= 1 and relevant(abs(b) - abs(c0), c0):
                    teile.append(f"Den Ansatz {D.Y_VJ} nennt der Vorbericht des HH {D.V.pj} mit {teur(abs(c0))} TEUR ({st}), "
                                 f"der des HH {D.Y} mit {teur(abs(b))} TEUR.")
        elif kz in QB_KONTEN:
            ert, aufw = QB_KONTEN[kz]
            def summe(Dx, praef, j):
                return sum(Dx.k(key, j) for key in Dx.K
                           if (key[1] == praef if len(praef) == 6 else key[1].startswith(praef)))
            e = {j: sum(summe(D, x, j) for x in ert) - sum(summe(D, x, j) for x in aufw) for j in D.jahre}
            vol = {j: sum(summe(D, x, j) for x in aufw) for j in D.jahre}
            teile.append(f"Aus den Sachkonten der Teilergebnispläne nachgerechnet [R] ergibt sich {D.Y} ein Saldo aus Erträgen "
                         f"und Aufwendungen von **{teur(e[D.Y])} TEUR** (Vorjahr {teur(e[D.Y_VJ])} TEUR, {D.Y_END} "
                         f"{teur(e[D.Y_END])} TEUR). Die Aufwendungen betragen {D.Y} {teur(vol[D.Y])} TEUR.")
            if getattr(D, "V", None):
                V = D.V
                ev = {j: sum(summe(V, x, j) for x in ert) - sum(summe(V, x, j) for x in aufw) for j in V.jahre}
                volv = {j: sum(summe(V, x, j) for x in aufw) for j in V.jahre}
                st = f"{V.dok}, Sachkonten der Teilergebnispläne"
                teile.append(f"Über die Jahre [R]: Im Ergebnis {V.Y_IST} betrugen die Aufwendungen {teur(volv[V.Y_IST])} TEUR "
                             f"({st}), im Ergebnis {D.Y_IST} {teur(vol[D.Y_IST])} TEUR; bis zum Ansatz {D.Y} sind das "
                             f"{teur(vol[D.Y] - volv[V.Y_IST], vz=True)} TEUR gegenüber {V.Y_IST}.")
                if relevant(vol[D.Y_IST] - volv[D.Y_IST], volv[D.Y_IST]):
                    teile.append(f"Treffsicherheit der Planung [R]: Für {D.Y_IST} waren im HH {V.pj} Aufwendungen von "
                                 f"{teur(volv[D.Y_IST])} TEUR angesetzt, das Ergebnis lag mit {teur(vol[D.Y_IST])} TEUR um "
                                 f"{teur(abs(vol[D.Y_IST] - volv[D.Y_IST]))} TEUR "
                                 f"{'darüber' if vol[D.Y_IST] > volv[D.Y_IST] else 'darunter'}.")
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
    V, J0 = D.V, D.V.Y_IST
    L = []
    w = L.append
    sp = f"{Y_IST} Ergebnis · {Y_VJ} Ansatz · {Y} Ansatz · {Y + 1}–{Y_END} Finanzplanung"
    dbhash = hashlib.sha256((ROOT / "db/haushalt.sqlite").read_bytes()).hexdigest()[:12]

    w(f"# Haushalt {Y} von oben nach unten – Textbericht")
    w("")
    w(f"> **Thread T8** · maschinell erzeugt mit `python3 -I analysen/gesamtbericht/erzeuge_bericht.py` aus "
      f"`db/haushalt.sqlite` (SHA-256 {dbhash}…). Planjahr {Y}, Planstand **{D.ps}** (BV 062/2026, Kreistag 09.12.2026). "
      f"Vergleichsspalten des Plans: {sp}. Vorjahrespläne (E-007): HH {V.pj} (Planstand {V.ps}, `{V.dok}`) und HH {D.V2.pj} "
      f"(Planstand {D.V2.ps}, `{D.V2.dok}`, nur Ergebnispläne) für die Ergebnisse {D.V2.Y_IST} und {J0}, Plan-Ist {J0} und "
      f"{Y_IST} sowie die wandernde Finanzplanung.")
    w(">")
    w(f"> **Belege:** „S.“ = PDF-Seite in `{D.dok}` (Haushaltsplan Teil I); „{V.dok} S.“ bzw. „{D.V2.dok} S.“ = PDF-Seite im HH {V.pj} bzw. {D.V2.pj}. Beträge in TEUR, wenn nicht anders angegeben. "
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
    ew = lambda v: f"{'Überschuss' if v > 0 else 'Fehlbetrag'} von {mio(abs(v))} Mio. EUR"
    w(f"1. **Defizit in allen Planjahren.** Nach einem {ew(D.V2.g(22, D.V2.Y_IST))} im Ist {D.V2.Y_IST} "
      f"({vj_beleg(D, [D.V2.gs(22)], D.V2)}), einem {ew(V.g(22, J0))} im Ist {J0} ({vj_beleg(D, [V.gs(22)])}) und einem "
      f"{ew(erg[Y_IST])} im Ist {Y_IST} plant der Kreis {Y_VJ} einen "
      f"{ew(erg[Y_VJ])}, {Y} einen **{ew(erg[Y])}** und {Y_END} einen {ew(erg[Y_END])} ({S(s_eg)}). "
      f"Von {Y + 1} bis {Y_END} summieren sich die Fehlbeträge auf {mio(abs(kum))} Mio. EUR [R].")
    if "TB04" in tb and "TB05" in tb:
        w(f"2. **Die Rücklage reicht nach Plan nicht für {Y}.** Die ordentliche Rücklage liegt voraussichtlich bei 19.666,1 TEUR "
          f"zum 31.12.{Y_VJ}; nur mit einer erhofften Ergebnisverbesserung {Y_VJ} von ca. 10 Mio. EUR stünden ca. 30 Mio. EUR "
          f"zur Verfügung (S. {tb['TB04']['seite']}). Gegenüber dem Defizit {Y} von {teur(-erg[Y])} TEUR fehlen damit "
          f"{teur(-erg[Y] - 19_666_100)} TEUR ohne bzw. rund {teur(-erg[Y] - 30_000_000, 0)} TEUR mit dieser Annahme [R]. "
          f"Die Verwaltung schreibt selbst, der Ausgleich „wäre … zunächst nicht vollständig gesichert“ (S. {tb['TB02']['seite']}).")
    w(f"3. **Liquidität kippt {erstes_neg}.** Der Finanzmittelbestand am Jahresende sinkt von {mio(fmb[Y])} Mio. EUR ({Y}) "
      f"auf {mio(fmb[erstes_neg])} Mio. EUR ({erstes_neg}) und erreicht {Y_END} **{mio(fmb[Y_END])} Mio. EUR** ({S(s_fmb)}). "
      f"Der Höchstbetrag der Liquiditätskredite in der Satzung {Y} beträgt 20,0 Mio. EUR (S. {tb['TB10']['seite']}).")
    zt = [x for x in sorted(th_delta) if x[0] < 0][:3]
    zp = [x for x in sorted(th_delta, reverse=True) if x[0] > 0][:2]
    kurz = lambda kz: D.TH[kz].split(",")[0]
    w(f"4. **Teilhaushalte** [R]: Gegenüber {Y_VJ} braucht der Kreis {Y} vor allem in " + ", ".join(
        f"{kz} {kurz(kz)} ({vzb(-d)})" for d, kz in zt) + " mehr Zuschuss. Besser fallen vor allem " + " und ".join(
        f"{kz} {kurz(kz)} ({vzb(d)})" for d, kz in zp) + " aus (Ergebnis Z. 25, Abschnitt 2).")
    if ku_key:
        w(f"5. **Kreisumlage schwankt stark.** Sie betrug {Y_IST} im Ist {mio(D.k(ku_key, Y_IST))} Mio. EUR, ist {Y_VJ} mit "
          f"{mio(D.k(ku_key, Y_VJ))} Mio. EUR angesetzt und {Y} mit **{mio(D.k(ku_key, Y))} Mio. EUR**, bei unveränderten "
          f"Hebesätzen (S. {D.ks(ku_key)}, S. {tb['TB13']['seite']}). Für {Y + 1} und {Y + 2} plant der Kreis je "
          f"{mio(D.k(ku_key, Y + 1))} Mio. EUR, für {Y_END} {mio(D.k(ku_key, Y_END))} Mio. EUR. "
          f"Die Schwankung geht auf den Leuna-Effekt zurück (S. {tb['TB14']['seite']}; Vertiefung T7).")
    inv_a = D.f(22, Y)
    w(f"6. **Investitionen steigen deutlich.** Die Auszahlungen steigen von {mio(D.f(22, Y_VJ))} Mio. EUR ({Y_VJ}) auf "
      f"**{mio(inv_a)} Mio. EUR** ({Y}) und {Y + 1} auf {mio(D.f(22, Y + 1))} Mio. EUR. {Y} nimmt der Kreis "
      f"{mio(D.f(25, Y))} Mio. EUR Kredit auf und tilgt {mio(D.f(26, Y))} Mio. EUR ({S(D.fs(22))}).")
    V2 = D.V2
    a24v, i24v, a25v = V2.g(22, J0), V.g(22, J0), V.g(22, Y_IST)
    w(f"7. **Ergebnisse besser als geplant, Finanzplanung wandert.** {J0} plante der HH {V2.pj} einen {ew(a24v)} "
      f"({vj_beleg(D, [V2.gs(22)], V2)}), erreicht wurde ein {ew(i24v)} ({vj_beleg(D, [V.gs(22)])}). {Y_IST} plante der "
      f"HH {V.pj} einen {ew(a25v)}, der HH {Y} weist ein Ergebnis mit {ew(erg[Y_IST])} aus ({S(s_eg)}), "
      f"{mio(abs(erg[Y_IST] - a25v))} Mio. EUR {'mehr' if erg[Y_IST] > a25v else 'weniger'} [R]. Für {Y} sah die Finanzplanung "
      f"im HH {V2.pj} einen {ew(V2.g(22, Y))} vor, im HH {V.pj} einen {ew(V.g(22, Y))}; angesetzt ist jetzt ein {ew(erg[Y])}. "
      f"Für {Y + 1} sank der geplante Fehlbetrag von {mio(-V.g(22, Y + 1))} (HH {V.pj}) auf {mio(-erg[Y + 1])} Mio. EUR, "
      f"für {Y + 2} von {mio(-V.g(22, Y + 2))} auf {mio(-erg[Y + 2])} Mio. EUR [R]. Den Ansatz {Y_VJ} hat der 1. Nachtrag von "
      f"{mio(-V.g(22, Y_VJ))} auf {mio(-erg[Y_VJ])} Mio. EUR Fehlbetrag erhöht (S. 22). Einzelheiten Abschnitt 1.4.")
    L.append("@@KERN_MUSTER@@")
    w("")

    # ---------------- 1 Gesamthaushalt
    w("## 1 Gesamthaushalt")
    w("")
    w(f"### 1.1 Ergebnisplan ({S(D.gs(9))})")
    w("")
    w(f"| Mio. EUR | {D.V2.Y_IST} Ist¹ | {J0} Ist¹ | {Y_IST} Ist | {Y_VJ} | **{Y}** | {Y_END} | Δ {Y_VJ} zu {Y} | Δ {Y} zu {Y_END} |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for z in (2, 5, 9, 10, 12, 13, 14, 16, 17, 22):
        name = D.G_pos.get(z, "")
        name = {22: "Jahresergebnis", 2: "Zuwendungen und allgemeine Umlagen", 5: "privatrechtl. Entgelte, Kostenerstattungen"}.get(z, name)
        fett = z in (9, 17, 22)
        f_ = (lambda s: f"**{s}**") if fett else (lambda s: s)
        w(f"| {f_(f'Z. {z} {name}')} | {mio(D.V2.g(z, D.V2.Y_IST))} | {mio(V.g(z, J0))} | {mio(D.g(z, Y_IST))} | {mio(D.g(z, Y_VJ))} | {f_(mio(D.g(z, Y)))} | {mio(D.g(z, Y_END))} | "
          f"{mio(D.g(z, Y) - D.g(z, Y_VJ), vz=True)} ({pct(D.g(z, Y), D.g(z, Y_VJ))}) | "
          f"{mio(D.g(z, Y_END) - D.g(z, Y), vz=True)} ({pct(D.g(z, Y_END), D.g(z, Y))}) |")
    w("")
    w(f"¹ Ergebnis {D.V2.Y_IST} laut HH {D.V2.pj} ({vj_beleg(D, [D.V2.gs(9), D.V2.gs(22)], D.V2)}), Ergebnis {J0} laut HH "
      f"{V.pj} ({vj_beleg(D, [V.gs(9), V.gs(22)])}); alle anderen Spalten laut HH {Y}.")
    w("")
    # Kennzahlen Gesamt
    a17, a9 = D.g(17, Y), D.g(9, Y)
    w(f"**Strukturkennzahlen {Y}** [R]: Personalaufwand {de(D.g(10, Y) / a17 * 100)} % der ordentlichen Aufwendungen "
      f"({Y_IST}: {de(D.g(10, Y_IST) / D.g(17, Y_IST) * 100)} %, {Y_END}: {de(D.g(10, Y_END) / D.g(17, Y_END) * 100)} %); "
      f"Transferaufwand {de(D.g(13, Y) / a17 * 100)} %; Aufwandsdeckung durch Erträge {de(a9 / a17 * 100)} % "
      f"({Y_END}: {de(D.g(9, Y_END) / D.g(17, Y_END) * 100)} %)"
      + (f"; Kreisumlage {de(D.k(ku_key, Y) / a9 * 100)} % der ordentlichen Erträge" if ku_key else "") + ".")
    w("")
    w(f"Von {Y} bis {Y_END} wachsen die Aufwendungen um {mio(D.g(17, Y_END) - a17)} Mio. EUR, die Erträge nur um "
      f"{mio(D.g(9, Y_END) - a9)} Mio. EUR [R]. Größte Treiber sind der Transferaufwand mit "
      f"{mio(D.g(13, Y_END) - D.g(13, Y), vz=True)} Mio. EUR, die Abschreibungen mit {mio(D.g(16, Y_END) - D.g(16, Y), vz=True)} "
      f"Mio. EUR und das Personal mit {mio(D.g(10, Y_END) - D.g(10, Y), vz=True)} Mio. EUR ({S(D.gs(13))}).")
    w("")

    # Treiber nach Sachkonto
    w(f"### 1.2 Was das Ergebnis von {Y_VJ} zu {Y} bewegt – nach Sachkonten über alle Produkte [R]")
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
    w(f"| Sachkonto | Bezeichnung | Wirkung {Y_VJ} zu {Y} | Wirkung {Y} zu {Y_END} | Belege |")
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

    # ---------------- 1.4 Plan und Ergebnis im Zeitvergleich (Vorjahrespläne)
    V2, J00 = D.V2, D.V2.Y_IST
    w(f"### 1.4 Planung im Zeitvergleich: Plan-Ist {J0}/{Y_IST} und wandernde Finanzplanung [R]")
    w("")
    w(f"Verglichen werden die Planspalten dreier Haushalte: HH {V2.pj} ({V2.ps}, {V2.dok}), HH {V.pj} ({V.ps}, {V.dok}) und "
      f"HH {Y} ({D.ps}, {D.dok}). Das Ergebnis eines Jahres ist die Spalte „Ergebnis des Vorvorjahres“ im zwei Jahre späteren "
      f"Plan; Jahresabschlüsse sind nicht eingerechnet. Plan-Ist = Ergebnis minus Ansatz, + = günstiger für den Kreishaushalt.")
    w("")
    w(f"**Jahresergebnis (Z. 22) in Mio. EUR je Haushaltsplan** – erste Zahl je Zeile = Ergebnis (Ist), danach Ansätze und "
      f"Finanzplanung:")
    w("")
    jahre_all = list(range(J00, D.Y_END + 1))
    w("| Plan | " + " | ".join(str(j) for j in jahre_all) + " | Beleg |")
    w("|---|" + "---:|" * len(jahre_all) + "---|")
    for Dx, beleg in ((V2, vj_beleg(D, [V2.gs(22)], V2)), (V, vj_beleg(D, [V.gs(22)])), (D, f"{D.dok} {S(D.gs(22))}")):
        zellen = []
        for j in jahre_all:
            if j not in Dx.jahre:
                zellen.append("")
            else:
                v = mio(Dx.g(22, j))
                zellen.append(f"*{v}*" if j == Dx.Y_IST else (f"**{v}**" if j == Dx.Y else v))
        w(f"| HH {Dx.pj} ({Dx.ps}) | " + " | ".join(zellen) + f" | {beleg} |")
    w("")
    w(f"*kursiv* = Ergebnis, **fett** = Ansatz des Planjahrs. Den Ansatz {Y_VJ} im HH {Y} hat der 1. Nachtrag {Y_VJ} gegenüber "
      f"dem Beschluss um {mio(V.g(22, Y_VJ) - D.g(22, Y_VJ))} Mio. EUR erhöht (S. 22). Den Ansatz {Y_IST} führt der HH {V.pj} "
      f"mit {mio(V.g(22, Y_IST))} Mio. EUR, beschlossen waren im HH {V2.pj} {mio(V2.g(22, Y_IST))} Mio. EUR.")
    w("")
    w(f"| Mio. EUR | {J0} Ansatz (HH {V2.pj}) | {J0} Ergebnis (HH {V.pj}) | Plan-Ist {J0} | {Y_IST} Ansatz (HH {V2.pj}) | "
      f"{Y_IST} Ansatz (HH {V.pj}) | {Y_IST} Ergebnis (HH {Y}) | Plan-Ist {Y_IST}¹ |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|")
    for z, name in ((9, "Erträge (Z. 9)"), (17, "Aufwendungen (Z. 17)"), (22, "Jahresergebnis (Z. 22)")):
        sg = -1 if z == 17 else 1
        w(f"| {name} | {mio(V2.g(z, J0))} | {mio(V.g(z, J0))} | {mio((V.g(z, J0) - V2.g(z, J0)) * sg, vz=True)} | "
          f"{mio(V2.g(z, Y_IST))} | {mio(V.g(z, Y_IST))} | {mio(D.g(z, Y_IST))} | "
          f"{mio((D.g(z, Y_IST) - V.g(z, Y_IST)) * sg, vz=True)} |")
    w("")
    w(f"¹ gegen den Ansatz laut HH {V.pj}. Bei Aufwendungen bedeutet + weniger Aufwand als geplant. Belege: "
      f"{vj_beleg(D, [V2.gs(9), V2.gs(22)], V2)}; {vj_beleg(D, [V.gs(9), V.gs(22)])}; {D.dok} {S(D.gs(22))}.")
    w("")
    d24 = V.g(22, J0) - V2.g(22, J0)
    d25 = D.g(22, Y_IST) - V.g(22, Y_IST)
    de9, de17 = D.g(9, Y_IST) - V.g(9, Y_IST), D.g(17, Y_IST) - V.g(17, Y_IST)
    w(f"Beide Ergebnisjahre fielen {'günstiger' if d24 > 0 and d25 > 0 else 'anders'} aus als geplant: {J0} um "
      f"{mio(abs(d24))} Mio. EUR, {Y_IST} um {mio(abs(d25))} Mio. EUR. {Y_IST} lagen die Erträge um {mio(abs(de9))} Mio. EUR "
      f"{'über' if de9 > 0 else 'unter'} und die Aufwendungen um {mio(abs(de17))} Mio. EUR {'über' if de17 > 0 else 'unter'} "
      f"dem Ansatz [R]. Die Finanzplanung für {Y} hat sich dagegen von Plan zu Plan verschlechtert und dann leicht verbessert: "
      f"HH {V2.pj} {mio(V2.g(22, Y))}, HH {V.pj} {mio(V.g(22, Y))}, Ansatz {mio(D.g(22, Y))} Mio. EUR [R]."
      if V2.g(22, Y) > V.g(22, Y) < D.g(22, Y) else
      f"Beide Ergebnisjahre im Vergleich zum Plan: {J0} {mio(d24, vz=True)} Mio. EUR, {Y_IST} {mio(d25, vz=True)} Mio. EUR [R].")
    w("")
    # je Teilhaushalt
    th_pi = []
    for kz in D.TH:
        h, hs, h2, hs2 = hist_werte(D, kz=kz)
        th_pi.append((kz, h, hs, h2, hs2, h[J0] - h2[J0], D.b(kz, 25, Y_IST) - h[Y_IST], D.b(kz, 25, Y) - h[Y]))
    top = sorted(th_pi, key=lambda x: -abs(x[5] + x[6]))[:3]
    w(f"Je Teilhaushalt weichen zusammen über beide Jahre am stärksten " + ", ".join(
        f"{x[0]} {D.TH[x[0]].split(',')[0]} ({vzb(x[5] + x[6])})" for x in top) + " ab [R].")
    w("")
    w(f"| TH | {J00} Ergebnis | Plan-Ist {J0} | Plan-Ist {Y_IST} | {Y} FP HH {V2.pj} | {Y} FP HH {V.pj} | {Y} Ansatz | "
      f"Verschiebung {Y}² | Beleg |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---|")
    b1 = lambda x: f"**{teur(x, vz=True)}**" if abs(x) >= SCHWELLE_GROSS else teur(x, vz=True)
    for kz, h, hs, h2, hs2, dpi24, dpi25, dfp in th_pi:
        w(f"| {kz} {D.TH[kz].split(',')[0][:30]} | {teur(h2[J00])} | {b1(dpi24)} | {b1(dpi25)} | {teur(h2[Y])} | {teur(h[Y])} | "
          f"{teur(D.b(kz, 25, Y))} | {b1(dfp)} | {V2.dok} {seiten_text(hs2)}; {V.dok} {seiten_text(hs)} |")
    w("")
    umg = defaultdict(list)
    for Vx in (V2, V):
        for p in D.PRODS:
            if p in Vx.PM and Vx.PM[p]["th"] != D.PM[p]["th"]:
                umg[(Vx.PM[p]["th"], D.PM[p]["th"])].append(p)
    umg_fuss = "".join(f"; {', '.join(sorted(set(ps)))} wechseln von {a_} zu {b_}" for (a_, b_), ps in umg.items())
    weg = [(Vx, p) for Vx in (V2, V) for p in Vx.PRODS if p not in D.P and abs(Vx.p(p, 25, Vx.Y_IST)) >= SCHWELLE_ABS]
    umg_fuss += "".join(f"; nicht enthalten: {p} (TH {Vx.PM[p]['th']}, Ergebnis {Vx.Y_IST} {teur(Vx.p(p, 25, Vx.Y_IST))} TEUR, "
                        f"{vj_beleg(D, [Vx.ps_(p)], Vx)}), im HH {Y} nicht mehr geführt" for Vx, p in weg)
    w(f"TEUR, Ergebnis Z. 25; fett = Abweichung ≥ 250 TEUR. ² Ansatz {Y} gegen FP im HH {V.pj}. Werte der Vorjahrespläne als "
      f"Summe der Produkte in der Zuordnung des HH {Y}{umg_fuss}. Die Produkte mit den größten Abweichungen stehen in "
      f"Abschnitt 3 (Muster „Plan-Ist-Abweichung“ und „Planverschiebung“).")
    w("")

    # ---------------- 2 Teilhaushalte
    VB = vorbericht_aussagen(D)
    w("## 2 Teilhaushalte")
    w("")
    w(f"| TH | Bezeichnung | {D.V2.Y_IST} Ist | {J0} Ist | {Y_IST} Ist | {Y_VJ} | **{Y}** | {Y_END} | Δ {Y_VJ} zu {Y} | Δ {Y} zu {Y_END} | Inv.-Saldo {Y} | Beleg |")
    w("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for kz, bez in D.TH.items():
        e = {j: D.b(kz, 25, j) for j in D.jahre}
        inv = D.BF[kz].get(("inv", 16), {}).get(Y, (0, None))[0]
        w(f"| {kz} | {bez[:45]} | {teur(hist_werte(D, kz=kz)[2][D.V2.Y_IST])} | {teur(hist_werte(D, kz=kz)[0][J0])} | {teur(e[Y_IST])} | {teur(e[Y_VJ])} | **{teur(e[Y])}** | {teur(e[Y_END])} | "
          f"{teur(e[Y] - e[Y_VJ], vz=True)} ({pct(e[Y], e[Y_VJ])}) | {teur(e[Y_END] - e[Y], vz=True)} | {teur(inv)} | "
          f"{S(D.bs(kz))}; {vj_beleg(D, hist_werte(D, kz=kz)[1])}; {vj_beleg(D, hist_werte(D, kz=kz)[3], D.V2)} |")
    w("")
    w(f"Summe der Teilhaushalte = Jahresergebnis des Gesamtergebnisplans in allen Spalten [R, `out/pruefungen.txt`]. "
      f"Δ-Vorzeichen: + = Verbesserung für den Kreishaushalt. Inv.-Saldo = Saldo Investitionstätigkeit des Teilfinanzplans.")
    w("")
    w("**Lesehilfe:** Je Teilhaushalt folgen ein Analysetext (Kernaussage, Treiber, Gegenbewegung, Finanzplanung, "
      "Auffälligkeit), der **Faktencheck** und die Tabellen. Amtssumme = Summe der Ergebnisse (Z. 25) der zugeordneten Produkte, "
      "also mit Personal, Abschreibungen und interner Leistungsverrechnung [R]. Der Faktencheck stellt die Aussage des Vorberichts "
      "neben die Planzahlen. Der Vorbericht rechnet je Amt ohne Querbudgets (ohne Personal, Abschreibungen, interne Leistungen, "
      "Bauunterhaltung 99-4/99-7); diese Abgrenzung wird aus den Sachkonten nachgerechnet [R]. Bewertung: **bestätigt** = "
      "Aussage rechnerisch stimmig und Vollkosten in derselben Richtung; **teilweise** = für das Budget ohne Querbudgets "
      "zutreffend, mit allen Kosten aber gegenläufig; **widersprüchlich** = Aussage passt nicht zu Tabelle oder Planzahlen; "
      "**nicht belegt** = aus den Planzahlen nicht nachvollziehbar. Ausführlich je Amt erscheinen hier nur die Fälle, die nicht "
      "bestätigt sind; alle Faktenchecks stehen im Haushaltsatlas.")
    w("")

    MP = muster_vorjahr(D, muster_produkte(D))
    mp_th = defaultdict(list)
    for m in MP:
        mp_th[m["teilhaushalt"]].append(m)

    atlas = {"meta": dict(planjahr=Y, planstand=D.ps, dokument_id=D.dok, db_sha256=dbhash,
                          kennzeichnung="Fakt ohne Zusatz; [R] Rechnung aus Planzahlen; [E] Einstufung T5 (begründete Annahme); [Muster] regelbasierter Hinweis nach E-011, kein Urteil; KI-Einschätzung nur im Feld gesamt.ki_einschaetzung",
                          belege="S. n = PDF-Seite in dokument_id; abweichende Dokumente werden als '<dokument_id> S. n' ausgewiesen"),
             "gesamt": {}, "teilhaushalt": {}, "amt": {}, "produkt": {}}

    VBT = vb_tabellen(D)
    FC = {}   # Bewertung je Amt/Produkt für Übersicht
    for kz, bez in D.TH.items():
        s = D.bs(kz)
        prods_th = [p for p in D.PRODS if D.PM.get(p, {}).get("th") == kz]
        T = [f"### 2.{int(kz)} Teilhaushalt {kz} – {bez}", ""]
        txt_th, _ = mengen_text(D, prods_th, "im Teilhaushalt", [s], MP, hist=hist_werte(D, kz=kz))
        if umgliederung_satz(D, kz):
            txt_th += " " + umgliederung_satz(D, kz)
        T.append(txt_th)
        amter = [a for a in D.AMT if (a == kz) or a.startswith(kz + "-")]
        # Ämter: Analysetext + Faktencheck
        amt_bl, fc_th = [], []
        for a in amter:
            prods = D.AMT_PROD.get(a, [])
            if not prods:
                continue
            mehrfach = any(len(D.PROD_AMT[p]) > 1 for p in prods)
            txt_a, ea = mengen_text(D, prods, "des Amts", [D.ps_(p) for p in prods], MP, hist=hist_werte(D, prods))
            fc_md, bew, fs = faktencheck(D, a, prods, VBT, VB, mehrfach=mehrfach)
            rc = recht_check(D, a)
            if rc:
                fc_md += "\n\n" + rc
            FC[a] = bew
            fc_th.append((a, bew, fs))
            amt_bl.append((a, prods, ea, txt_a, fc_md, bew, mehrfach))
            hinweis = ("Amtssumme = alle zugeordneten Produkte mit Personal, Abschreibungen und interner Leistungsverrechnung "
                       f"[R]; Zuordnung lt. Übersicht Berechtigungsbudgets S. {D.AMT_SEITE.get(a)}."
                       + (" Produkte sind auch anderen Ämtern zugeordnet; Amtssummen nicht addieren." if mehrfach else ""))
            atlas["amt"][a] = dict(
                bezeichnung=D.AMT[a], teilhaushalt=kz, produkte=prods,
                text=f"{txt_a}\n\n{fc_md}\n\n{produkt_tabelle(D, prods, MP)}\n\n{hinweis}",
                faktencheck=dict(bewertung=bew, seite=fs),
                vorbericht=dict(text=VB[a][0], seite=VB[a][1]) if a in VB else None)
        # Faktencheck Teilhaushalt = Übersicht der Ämter
        if fc_th:
            fc_txt = ("**Faktencheck** (Abgleich mit dem Vorbericht, je Amt; Einzelheiten beim Amt)\n\n"
                      + "\n".join(f"- {a} {D.AMT[a]}: **{bew}**" + (f" (S. {fs})" if fs else "") for a, bew, fs in fc_th))
        else:
            fc_txt = "**Faktencheck:** Zu diesem Teilhaushalt ist keine bezifferte Aussage des Vorberichts erfasst."
        T += ["", fc_txt]
        if amt_bl:
            T += ["", f"| Amt | Produkte | {D.V2.Y_IST} Ist | {J0} Ist | {Y_VJ} | **{Y}** | Veränderung | {Y_END} | Faktencheck |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
            for a, prods, ea, _, _, bew, mf in amt_bl:
                T.append(f"| {a} {D.AMT[a][:48]}{' ¹' if mf else ''} | {len(prods)} | {teur(hist_werte(D, prods)[2][D.V2.Y_IST])} | {teur(hist_werte(D, prods)[0][J0])} | {teur(ea[Y_VJ])} | **{teur(ea[Y])}** | "
                         f"{teur(ea[Y] - ea[Y_VJ], vz=True)} | {teur(ea[Y_END])} | {bew} |")
            if any(x[6] for x in amt_bl):
                T += ["", "¹ Produkte sind mehreren Ämtern zugeordnet (z. B. Schulen: Bildung und Bildung – Bau); "
                          "Amtssummen nicht addieren."]
        atlas["teilhaushalt"][kz] = dict(
            bezeichnung=bez,
            text="\n".join(T[2:]) + "\n\n" + produkt_tabelle(D, prods_th, MP)
            + (f"\n\nVertiefung: {TH_VERWEIS[kz]}" if kz in TH_VERWEIS else ""))
        # Bericht: Ämter mit eigenem Absatz, wenn mehr als ein Amt
        if len(amt_bl) > 1:
            for a, prods, ea, txt_a, fc_md, bew, mf in amt_bl:
                T += ["", f"**Amt {a} {D.AMT[a]}.** {txt_a}"]
        else:
            for a, prods, ea, txt_a, fc_md, bew, mf in amt_bl:
                pass
        for a, prods, ea, txt_a, fc_md, bew, mf in amt_bl:
            if bew in ("teilweise", "widersprüchlich", "nicht belegt") or "Faktencheck Landesrecht" in fc_md:
                T += ["", f"*Faktencheck Amt {a}:*", "", fc_md.split("\n\n", 1)[1]]
        tab = produkt_tabelle(D, prods_th, MP, nur_relevant=True, max_n=MAX_PRODUKTE_JE_TH)
        if tab:
            n_rel = sum(1 for p in prods_th if relevant(D.p(p, 25, Y) - D.p(p, 25, Y_VJ), D.p(p, 25, Y_VJ)))
            T += ["", f"**Produkte mit relevanter Veränderung** ({n_rel} von {len(prods_th)}; größte "
                      f"{min(n_rel, MAX_PRODUKTE_JE_TH)}, alle im Atlas und in `out/produkte.csv`):", "", tab]
        mm = sorted(mp_th.get(kz, []), key=lambda m: (MUSTER_RANG.get(m["muster"], 9), -abs(m["betrag_eur"])))
        if mm:
            je = {}
            for m in mm:
                je.setdefault(m["schluessel"], []).append(m)
            T += ["", f"**Auffälligkeiten** [Muster] ({len(mm)} Hinweise zu {len(je)} Produkten/Konten, die wichtigsten "
                      f"{min(len(je), MAX_MUSTER_JE_TH)}; alle in `out/auffaelligkeiten.csv`):", ""]
            for schl, lst in list(je.items())[:MAX_MUSTER_JE_TH]:
                m = lst[0]
                dok_m = m.get("dokument_id") or D.dok
                if m.get("beleg_im_satz"):
                    bel_m = ""
                elif dok_m == D.dok:
                    bel_m = f" (S. {m['seite']})"
                else:   # Vorjahresmuster: Seite gehört zum Vorjahresplan; nur anhängen, wenn der Satz sie nicht schon nennt
                    bel_m = "" if f"{dok_m} S. {m['seite']}" in m["satz"] else f" ({dok_m} S. {m['seite']})"
                T.append(f"- *{m['muster']}* bei {pname(D, schl.split('.')[0])}: {m['satz'][:-1]}{bel_m}.")
        if kz in TH_VERWEIS:
            T += ["", f"Vertiefung: {TH_VERWEIS[kz]}"]
        T.append("")
        L.extend(T)

    atlas["amt"].update(querbudget_texte(D, tb))

    # Produkte für Atlas/CSV
    prod_rows = []
    for p in D.PRODS:
        e = {j: D.p(p, 25, j) for j in D.jahre}
        aa = D.AA.get(p)
        txt, ktab, rel, ms = produkt_text(D, p, MP)
        fc_md, bew, fs = faktencheck(D, p, [p], VBT, {})
        rc = recht_check(D, p)
        if rc:
            fc_md += "\n\n" + rc
        FC[p] = bew
        atlas["produkt"][p] = dict(teilhaushalt=D.PM.get(p, {}).get("th"), aemter=D.PROD_AMT.get(p, []),
                                   text=f"{txt}\n\n{fc_md}\n\n{ktab}", relevant=rel, muster=ms,
                                   faktencheck=dict(bewertung=bew, seite=fs))
        prod_rows.append(dict(produkt_nr=p, bezeichnung=D.PM.get(p, {}).get("bez", ""), teilhaushalt=D.PM.get(p, {}).get("th"),
                              aemter=" ".join(D.PROD_AMT.get(p, [])),
                              **{f"ergebnis_{j}": round(e[j], 2) for j in D.jahre},
                              delta_vj=round(e[Y] - e[Y_VJ], 2), relevant_e011="ja" if rel else "nein",
                              einstufung_t5=aa[1] if aa else "", muster="; ".join(ms), faktencheck=bew,
                              dokument_id=D.dok, seite=D.ps_(p)))
    D.FC = FC

    # ---------------- 3 Muster gesamt
    zaehl = defaultdict(lambda: [0, 0.0])
    for m in MP:
        zaehl[m["muster"]][0] += 1
        zaehl[m["muster"]][1] += abs(m["betrag_eur"])
    w("## 3 Muster und Auffälligkeiten (E-011) im Überblick")
    w("")
    w(f"Regeln: die ersten acht innerhalb des Plans {Y}; „Plan-Ist-Abweichung“ und „Planverschiebung“ vergleichen mit den "
      f"HH {D.V2.pj} und {V.pj} (E-007/E-009 Abschnitt 2).")
    w("")
    regeln = {
        "Plan weit vom Ist": f"Produktergebnis: beide Ansätze {Y_VJ} und {Y} weichen relevant und in gleicher Richtung vom Ist {Y_IST} ab, "
                             f"Abstand ≥ 250 TEUR – Hinweis auf Planungsgenauigkeit (Schwerpunkt Planungsfehler)",
        "Spitze im Planjahr": f"Produktergebnis {Y} weicht relevant von {Y_VJ} und von {Y + 1} in gleicher Richtung ab (Einmaleffekt?)",
        "schleichend": f"Zuschussbedarf steigt in jedem Jahr {Y_IST}–{Y_END}, insgesamt ≥ 15 % und ≥ 250 TEUR",
        "Delle im Vorjahresansatz": f"Personalaufwand (Z. 10): Ansatz {Y_VJ} relevant unter dem Ist {Y_IST}, Ansatz {Y} wieder "
                                    f"relevant darüber – Hinweis auf einen zu niedrigen Vorjahresansatz",
        "Vorzeichenwechsel": f"Produktergebnis wechselt von {Y_VJ} zu {Y} zwischen Überschuss und Zuschussbedarf",
        "neu": f"Sachkonto ohne Ansatz {Y_VJ}, mit ≥ 250 TEUR in {Y}",
        "weggefallen": f"Sachkonto mit ≥ 250 TEUR in {Y_VJ}, ohne Ansatz {Y}",
        "Finanzplanung eingefroren": f"Sachkonto ≥ 1 Mio. EUR mit identischem Betrag in allen Finanzplanungsjahren, relevant abweichend von {Y}",
        "Plan-Ist-Abweichung": f"Produktergebnis {J0} bzw. {Y_IST}: Ansatz im HH {D.V2.pj} bzw. {V.pj} weicht relevant und um "
                               f"≥ 250 TEUR vom Ergebnis laut HH {V.pj} bzw. {Y} ab (Treffsicherheit der Planung; je Jahr ein Befund)",
        "Planverschiebung": f"Produktergebnis {Y}: Finanzplanung im HH {V.pj} weicht relevant und um ≥ 250 TEUR vom Ansatz {Y} ab "
                            f"(wandernde Finanzplanung)",
        "Menge pauschal geplant": f"Mengengröße des Produktblatts {Y_VJ}–{Y_END} unverändert, Ist {Y_IST} weicht um ≥ 5 % ab",
        "Mengenplanung weicht vom Ist ab": f"Planmenge {Y_IST} (HH {V.pj}) weicht um ≥ 10 % vom Ist {Y_IST} ab",
        "Sprung je Einheit": f"Zuschuss je Mengeneinheit ändert sich vom Ist {Y_IST} zum Plan {Y} oder von {Y} bis {Y_END} um ≥ 20 %, "
                             f"Zuschussänderung relevant",
        "Menge und Zuschuss gegenläufig": f"Ist {Y_IST} zu Plan {Y}: Menge ändert sich um ≥ 5 %, Zuschuss relevant in die "
                                          f"Gegenrichtung",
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
    pw = [m for m in MP if m["muster"] == "Plan weit vom Ist"]
    if pw:
        nw = sum(1 for m in pw if m.get("planist") == "wiederholt")
        w(f"**„Plan weit vom Ist“ gegen das echte Plan-Ist {Y_IST} geprüft** [R]: Bei {nw} von {len(pw)} Produkten lag schon der "
          f"Ansatz {Y_IST} im HH {V.pj} in derselben Richtung neben dem Ergebnis; der Abstand wiederholt sich also. Bei "
          f"{len(pw) - nw} Produkten traf der Ansatz {Y_IST} das Ergebnis besser; der Abstand entsteht erst mit den Ansätzen ab "
          f"{Y_VJ}. Von den wiederholten Fällen lag bei {sum(1 for m in pw if m.get('planist24'))} auch der Ansatz {J0} "
          f"(HH {D.V2.pj}) in derselben Richtung relevant neben dem Ergebnis. Einzelfälle: " + "; ".join(f"{m['schluessel']} ({'wiederholt' if m.get('planist') == 'wiederholt' else 'neu'})"
                                               for m in pw) + ".")
        w("")
    for name in MUSTER_VJ:
        lst = sorted((m for m in MP if m["muster"] == name), key=lambda m: -abs(m["betrag_eur"]))
        if not lst:
            continue
        pos = sum(1 for m in lst if m["betrag_eur"] > 0)
        if name == "Plan-Ist-Abweichung":
            je = {j: [m for m in lst if m.get("jahr") == j] for j in (J0, Y_IST)}
            beide = {m["schluessel"] for m in je[J0]} & {m["schluessel"] for m in je[Y_IST]}
            gl = [p for p in beide if (next(m for m in je[J0] if m["schluessel"] == p)["betrag_eur"] > 0)
                  == (next(m for m in je[Y_IST] if m["schluessel"] == p)["betrag_eur"] > 0)]
            w(f"**{name}** ({len(lst)} Befunde: {J0} {len(je[J0])}, davon {sum(1 for m in je[J0] if m['betrag_eur'] > 0)} "
              f"günstiger als geplant; {Y_IST} {len(je[Y_IST])}, davon {sum(1 for m in je[Y_IST] if m['betrag_eur'] > 0)} "
              f"günstiger). In beiden Jahren und in derselben Richtung weichen {len(gl)} Produkte ab"
              + (f": {', '.join(sorted(gl))}" if gl else "") + " [R]. Die größten Abweichungen:")
        else:
            w(f"**{name}** ({len(lst)} Produkte; {pos} günstiger, {len(lst) - pos} ungünstiger als die Finanzplanung des "
              f"HH {V.pj}). Die größten:")
        w("")
        for m in lst[:6]:
            w(f"- {pname(D, m['schluessel'])}: {m['satz']}")
        w("")
    # Zuschuss je Mengeneinheit: Überblick und Vergleich gleichartiger Produkte (Schulen)
    mr = {p: menge_reihe(D, p) for p in D.PRODS}
    mit = [p for p, (r_, md_) in mr.items() if r_ and D.p(p, 25, Y) < 0]
    w(f"**Zuschuss je Mengeneinheit** [R] (Vorgabe Christian 03.12.): Für {len(mit)} Produkte nennt das Produktblatt eine "
      f"Mengengröße (Besucher, Schüler, Fälle, Bedarfsgemeinschaften, Leistungsberechtigte u. a.); der Zuschuss je Einheit "
      f"steht im Produkttext des Atlas mit Plausibilitätsprüfung. Regeln und Zahl der Hinweise: Tabelle oben (letzte vier Muster).")
    w("")
    schulen = sorted(((-D.p(p, 25, Y) / mr[p][0][str(Y)][0], p) for p in mit
                      if mr[p][1][1] == "Schüler" and str(Y) in mr[p][0] and p.startswith("21")), reverse=True)
    if len(schulen) >= 5:
        werte = sorted(x for x, _ in schulen)
        med = werte[len(werte) // 2]
        hoch = [(x, p) for x, p in schulen if x >= 1.5 * med]
        w(f"Sekundarschulen und Gymnasien im Vergleich ({len(schulen)} Produkte 21xxx mit Schülerzahl, Plan {Y}): Der Zuschuss je Schüler liegt zwischen "
          f"{de(werte[0], 0)} und {de(werte[-1], 0)} EUR, der Median bei {de(med, 0)} EUR [R]. Mindestens das 1,5-Fache des "
          f"Medians [Muster]: " + ("; ".join(f"{pname(D, p)} {de(x, 0)} EUR ({S(D.ps_(p))})" for x, p in hoch) if hoch else "keine")
          + ".")
        sp_ = [p for _, p in hoch if any(m["schluessel"] == p and m["muster"] == "Spitze im Planjahr" for m in MP)]
        if hoch:
            w(f"Davon mit Muster „Spitze im Planjahr“ (Zuschuss {Y} höher als {Y_VJ} und {Y + 1}): "
              + f"{len(sp_)} von {len(hoch)}" + (f" ({', '.join(sp_)})" if sp_ else "") + ".")
        w("")
    kern_muster = (f"8. **Musterprüfung** [Muster]: {len(MP)} regelbasierte Hinweise, u. a. "
                   + ", ".join(f"{zaehl[n][0]} × {n}" for n in regeln if zaehl.get(n, [0])[0]) +
                   " (Abschnitt 3, `out/auffaelligkeiten.csv`).")

    # ---------------- 4 Kennzahlen
    kza, kopien, nachr = kennzahl_ausreisser(D)
    w(f"## 4 Kennzahlen der Produktblätter – Ausreißer {Y_VJ} zu {Y}")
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
    w(f"- Vergleiche beziehen sich auf die Spalten des Plans {Y}. Zusätzlich aus dem HH {V.pj} ({V.ps}, {V.dok}) und dem "
      f"HH {D.V2.pj} ({D.V2.ps}, {D.V2.dok}): Ergebnisse {D.V2.Y_IST} und {J0}, Plan-Ist {J0} (Ansatz HH {D.V2.pj} gegen "
      f"Ergebnis HH {V.pj}) und {Y_IST} (Ansatz HH {V.pj} gegen Ergebnis HH {Y}), wandernde Finanzplanung. Aus dem HH {D.V2.pj} "
      f"nur Ergebnispläne (Vorgabe P: Stellen, Anlagen, Kennzahlen, Gemeinden und Vorbericht noch ungeprüft). Ämter und "
      f"Teilhaushalte werden in allen Jahren über dieselben Produkte (Zuordnung HH {Y}) summiert. Jahresabschlüsse sind "
      f"nicht eingerechnet; Ergebnisspalten späterer Pläne können davon abweichen.")
    w("- Faktencheck: Aussagen und Tabellen des Vorberichts (S. 37–93) werden maschinell gelesen. Zwei Produktaussagen ohne "
      "Tabelle (12711 S. 49, 36332 S. 81) sind im Skript wörtlich hinterlegt. Die Kontenabgrenzung der Querbudgets 99-4 "
      "(Konten 521100–521102 der fünf Produkte) und 99-7 (522100, 522110, 522120 in 54211) hat T8 aus den Tabellen S. 42 "
      "abgeleitet; die Summen 2027 stimmen exakt [R]. Die Bewertung ist eine Einstufung nach diesen Regeln, kein Urteil über die Verwaltung.")
    w(f"- Zuschuss je Mengeneinheit: Ergebnis Z. 25 (mit Personal, Abschreibungen, interner Leistungsverrechnung) geteilt durch die "
      f"Mengengröße der Grundzahlen des Produktblatts; Ist {D.V.Y_IST} und Plan {Y_IST} aus dem HH {D.V.pj}, sonst HH {Y}. "
      f"Kennzahlen des HH {D.V2.pj} sind noch ungeprüft und nicht verwendet. Mehrere Mengen werden nur addiert, wo sie dieselbe "
      f"Einheit zählen (z. B. Hilfen zur Erziehung ambulant + stationär + Pflegekinder); uneinheitliche Fallarten (31151, 41431) "
      f"bleiben ohne Kennzahl.")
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
    con_vj = sqlite3.connect(f"file:{DB_VJ}?mode=ro", uri=True)
    D.V = Daten(con_vj, a.planjahr - 1, "Beschluss")
    D.V2 = Daten(sqlite3.connect(f"file:{DB_VVJ}?mode=ro", uri=True), a.planjahr - 2, "Beschluss")
    ok, prot, tb = pruefungen(D)
    ok_vj, prot_vj = pruefungen_vj(D)
    ok &= ok_vj
    prot += prot_vj
    md, MP, prod_rows, atlas = bericht(D, tb, ok)
    # Seitenangaben ohne Dokumentkennung gelten für den Plan selbst: keine darf hinter dessen letzter Seite liegen (Hinweis P, 61211)
    s_max = max(sx for d_, sx in D.seiten if d_ == D.dok)
    ohne = re.sub(r"HH20\d\d_T\d+ S\. [0-9–, ]+", "", md)
    zu_gross = sorted({int(z) for g in re.findall(r"S\. ([0-9][0-9–, ]*)", ohne) for z in re.findall(r"\b\d{1,4}\b", g)
                       if int(z) > s_max})
    prot.append(("OK " if not zu_gross else "FEHLER ") + f"Seitenangaben ohne Dokumentkennung ≤ {s_max} ({D.dok})"
                + (f": {zu_gross}" if zu_gross else ""))
    OUT.mkdir(exist_ok=True)
    (HIER / f"BERICHT_HH{a.planjahr}.md").write_text(md + "\n", encoding="utf-8")
    with open(OUT / "auffaelligkeiten.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["ebene", "schluessel", "teilhaushalt", "muster", "jahr", "text", "satz", "betrag_eur",
                                           "dokument_id", "seite"], extrasaction="ignore")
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
