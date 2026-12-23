"""Liest den Haushalt 2026 des Salzlandkreises aus den PDFs und schreibt daten/*.csv (T42).

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/slk/erfassen.py [--neu]
Danach: python3 -I analysen/vergleichskreise/baue_db.py slk
Ohne Änderung (Exit 0), wenn ein PDF fehlt oder PDFs und Skript seit dem letzten Lauf gleich sind (daten/.stand). --neu erzwingt.
Fassungen und Eigenheiten der Quelle: README.md in diesem Ordner. Leere Felder im Druck bleiben weg, sie sind nie eine 0.
"""
import csv, hashlib, pathlib, re, subprocess, sys
from collections import defaultdict

import pdfplumber

HIER = pathlib.Path(__file__).resolve().parent
DATEN = HIER / "daten"
HJ = 2026
sys.path.insert(0, str(HIER))
import festlegungen as F

PLAN, HKK, PM, STALA = "SLK_HH2026_PLAN", "SLK_HKK2026", "SLK_HH2026_LVWA_PM", "STALA_6A102_2024_12"
GILT, VOR = "Beschluss", "Beschluss vor Verteilung"
JAHRE = [(2024, "Ist"), (2025, "Ansatz"), (2026, "Ansatz"), (2027, "Finanzplanung"), (2028, "Finanzplanung"), (2029, "Finanzplanung"), (2026, "VE")]
ZAHL = re.compile(r"-?\d{1,3}(?:\.\d{3})*(?:,\d+)?")
Z = r"-?\d{1,3}(?:\.\d{3})*"
PERSON = re.compile(r"\b(?:Frau|Herrn?)\s+(?:Dr\.\s+)?[A-ZÄÖÜ][\w-]+")


def f(s):
    return float(s.replace(".", "").replace(",", "."))


def glatt(s):
    return re.sub(r"\s+", " ", s).strip()


def pfad(dok):
    return pathlib.Path(F.DOKUMENTE[dok]["datei"])


def text_seiten(dok):
    s = subprocess.run(["pdftotext", "-layout", str(pfad(dok)), "-"], check=True, capture_output=True).stdout.decode("utf-8", "replace").split("\f")
    return s[:-1] if not s[-1].strip() else s


def schreibe(name, zeilen):
    for z in zeilen:
        if any(PERSON.search(str(v)) for v in z.values()):
            sys.exit(f"{name}: Personenname gefunden, das Repo ist öffentlich: {z}")
    felder = list(dict.fromkeys(k for z in zeilen for k in z))
    with open(DATEN / f"{name}.csv", "w", encoding="utf-8", newline="") as d:
        w = csv.DictWriter(d, felder, delimiter=";", restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(f"  {name}: {len(zeilen)}")


class Pruefer:
    """Eigene Gegenproben; baue_db.py prüft zusätzlich Zeilen, Produkte, Teilhaushalte und Satzung."""
    def __init__(self):
        self.zeilen, self.ok = [], defaultdict(int)

    def __call__(self, art, bezug, gedruckt, berechnet, dok, seite, toleranz=0.0):
        d = round(gedruckt - berechnet, 3)
        if abs(d) < 0.0005:
            self.ok[art] += 1
            return
        grund = F.ERKLAERT.get((art, bezug))
        self.zeilen.append(dict(pruef_art=art, bezug=bezug, gedruckt=gedruckt, berechnet=round(berechnet, 3), differenz=d,
                                ergebnis="Rundung" if abs(d) <= toleranz else "erklärt" if grund else "abweichung",
                                erklaerung=grund if abs(d) > toleranz and grund else "", dokument_id=dok, pdf_seite=seite))

    def liste(self):
        return self.zeilen + [dict(pruef_art=a, bezug=f"{n} Prüfungen ohne Abweichung", ergebnis="ok") for a, n in sorted(self.ok.items())]


# ---------------------------------------------------------------- Ergebnis- und Finanzpläne

def planzeilen(pdf, s):
    """Eine Seite mit gedruckten Zeilennummern 001 ff. → [(Nummer, Text, {Spalte: Druck})].
    Spalten nach dem rechten Rand; breite Zahlen rutschen im Druck eine halbe Zeile tiefer und gehören zur Zeile darüber."""
    raender = [303, 381, 458, 536, 613, 691, 764]
    woerter = pdf.pages[s - 1].extract_words()
    nr = sorted((w["top"], w["text"]) for w in woerter if re.fullmatch(r"\d{3}", w["text"]) and w["x0"] < 40)
    aus = []
    for i, (oben, n) in enumerate(nr):
        unten = nr[i + 1][0] - 3 if i + 1 < len(nr) else oben + 12
        text, werte = [], {}
        for w in woerter:
            if not oben - 3 <= w["top"] < unten:
                continue
            if w["x1"] < 235 and w["x0"] > 45:
                if abs(w["top"] - oben) < 3:
                    text.append((w["x0"], w["text"]))
            elif ZAHL.fullmatch(w["text"]) and w["x0"] > 200:
                sp = min(range(7), key=lambda k: abs(raender[k] - w["x1"]))
                if abs(raender[sp] - w["x1"]) > 8 or sp in werte:
                    sys.exit(f"S. {s} Zeile {n}: Zahl {w['text']} ohne eindeutige Spalte")
                werte[sp] = w["text"]
        aus.append((int(n), re.sub(r"^[-+=]\s*", "", glatt(" ".join(t for _, t in sorted(text)))), werte))
    return aus


def lies_plaene(pdf, pruefe):
    werte = []

    def dazu(fassung, plan, ebene, schl, zeile, konto, text, druck, s):
        for sp, d in druck.items():
            jahr, art = JAHRE[sp]
            werte.append(dict(haushaltsjahr=HJ, fassung=fassung, plan=plan, ebene=ebene, schluessel=schl, th_nr="", zeile_nr=zeile, sachkonto=konto, bezeichnung=text,
                              jahr=jahr, wertart=art, betrag_eur=f(d), betrag_druck=d, vorlaeufig=int(art == "Ist"), herkunft="gedruckt", dokument_id=PLAN, pdf_seite=s))

    for fassung, plan, ebene, schl, seiten in F.PLANSEITEN:
        gesehen = {}
        for s in seiten:
            for n, text, druck in planzeilen(pdf, s):
                konto = ""
                if plan == "Investition":
                    if n >= 20:                      # Zeilen 020–036 wiederholen die Zeilen 003–019
                        vorher = gesehen.get(n - 17, {})
                        pruefe("Teilfinanzplan A: wiederholte Zeilen", f"THH{schl} Zeile {n:03d}", sum(map(f, druck.values())), sum(map(f, vorher.values())), PLAN, s)
                        continue
                    gesehen[n] = druck
                    if n in (1, 2, 11):
                        continue
                    n = n - 2 if n <= 10 else n - 3
                elif plan == "Finanzplan":
                    if n in (25, 26):
                        konto = "Investition"
                    elif n in (27, 28):
                        n, konto = n - 2, "Liquidität"
                    elif n > 28:
                        n -= 2
                    if konto:
                        for sp, d in druck.items():
                            gesehen.setdefault((n, sp), []).append(f(d))
                dazu(fassung, plan, ebene, schl, n, konto, text, druck, s)
        if plan == "Finanzplan":                     # Kreditzeilen für Investitionen und Liquidität zusammen = Musterzeile 25/26
            for (n, sp), teile in gesehen.items():
                jahr, art = JAHRE[sp]
                werte.append(dict(haushaltsjahr=HJ, fassung=fassung, plan=plan, ebene=ebene, schluessel=schl, th_nr="", zeile_nr=n, sachkonto="",
                                  bezeichnung="Einzahlungen aus Kreditaufnahme" if n == 25 else "Auszahlungen für Tilgung", jahr=jahr, wertart=art, betrag_eur=round(sum(teile), 2),
                                  betrag_druck="", vorlaeufig=int(art == "Ist"), herkunft="berechnet", dokument_id=PLAN, pdf_seite=seiten[-1]))
    return werte


# ---------------------------------------------------------------- Produkte und Leistungen (S. 80–93)

def leistungsmuster(n):
    """Muster für Leistungs- und Summenzeilen mit genau n Zahlenspalten; Zahlen im Namen („§ 28“) bleiben so beim Namen."""
    zahlen = rf"((?:{Z}\s+){{{n - 1}}}{Z})\s*$"
    return re.compile(r"^\s*P1\.(\d{5})((?:\.\d+)*)\s+(.*)\s+" + zahlen), re.compile(r"^\s*(\*+)\s*(.*)\s+" + zahlen)


def lies_leistungen(seiten, von, bis, pruefe, gedruckt, fehlend=None):
    """→ {(Nr. mit Punkten, THH): (Name, Fachdienst, Seite, [Spaltenwerte wie gedruckt])}; prüft jede gedruckte Zwischensumme.
    fehlend: {Fachdienst: [(Nr., Name, Druckwerte 2025/2026)]} für Leistungen, die nur in der anderen Übersicht stehen;
    ihr Ergebnis 2027–2029 ist dann der Rest zwischen gedruckter Summe des Fachdienstes und den gedruckten Leistungen."""
    spalten = 8                                          # S. 88–93 folgen noch vier Spalten Abweichung, sie bleiben weg
    leistung, summe_z = leistungsmuster(gedruckt)
    aus, fd_puffer, unter_puffer, th_puffer, alle = {}, [], [], [], []
    addiere = lambda reihen: [sum(f(r[i]) for r in reihen) for i in range(spalten)]
    for s in range(von, bis + 1):
        for l in seiten[s - 1].split("\n"):
            m = leistung.match(l)
            if m:
                w = m.group(4).split()[:spalten]
                fd_puffer.append((m.group(1) + m.group(2), glatt(m.group(3)), s, w))
                continue
            m = summe_z.match(l)
            if m:
                stern, name, w = m.group(1), glatt(m.group(2)), m.group(3).split()[:spalten]
                if stern == "*":                     # Untergruppe innerhalb eines Fachdienstes
                    teile = fd_puffer[len(unter_puffer):]
                    unter_puffer = list(fd_puffer)
                elif stern == "**":
                    for nr, bez, bekannt in (fehlend or {}).get(name, []):
                        summe = addiere([t[3] for t in fd_puffer])
                        rest = [round(f(x) - summe[i]) if any(map(f, bekannt[1:])) else 0 for i, x in enumerate(w)][len(bekannt):]
                        fd_puffer.append((nr, bez, s, bekannt + [f"{x:,}".replace(",", ".") for x in rest]))
                    teile = fd_puffer
                    th_puffer += [(*t, name) for t in fd_puffer]
                elif stern == "***":
                    teile = th_puffer
                else:
                    teile = alle
                for i, soll in enumerate(addiere([t[3] for t in teile])):
                    pruefe("Leistungen → gedruckte Summe", f"S. {s} {name} Spalte {i + 1}", f(w[i]), soll, PLAN, s, toleranz=0.5 * (len(teile) + 1))
                if stern == "**":
                    fd_puffer, unter_puffer = [], []
                elif stern == "***":
                    th = re.match(r"THH(\d)", name).group(1)
                    for nr, bez, seite, werte, fd in th_puffer:
                        if (nr, th) in aus:
                            sys.exit(f"Leistung {nr} in THH{th} doppelt")
                        aus[(nr, th)] = (bez, fd, seite, werte)
                    alle += th_puffer
                    th_puffer = []
            elif re.match(r"\s*(P1\.|\*)", l):
                sys.exit(f"S. {s}: Zeile nicht lesbar: {l.strip()}")
    if fd_puffer or th_puffer:
        sys.exit("Leistungen ohne Summe")
    return aus


def produkte_und_leistungen(seiten, pruefe):
    b = lies_leistungen(seiten, 88, 93, pruefe, 12)      # Ertrag/Aufw./PK/Erg. 2025, Ertrag/Aufw./PK/Erg. 2026
    fehlend = defaultdict(list)
    for nr, th in F.NUR_ZWEITE_UEBERSICHT:
        bez, fd, _, w = b[(nr, th)]
        fehlend[fd].append((nr, bez, w[3:]))
    a = lies_leistungen(seiten, 80, 87, pruefe, 8, fehlend)     # Erg. 2025, Ertrag/Aufw./PK/Erg. 2026, Erg. 2027–2029
    if set(a) != set(b):
        sys.exit(f"Leistungen nur in einer Übersicht: {sorted(set(a) ^ set(b))}")
    for k in a:
        for i, j in ((0, 3), (1, 4), (2, 5), (3, 6), (4, 7)):
            pruefe("Leistungen: Übersicht S. 80–87 = S. 88–93", f"{k[0]} THH{k[1]} Spalte {i + 1}", f(a[k][3][i]), f(b[k][3][j]), PLAN, b[k][2])
    text = {9: "Ertrag", 17: "Aufwand", 10: "Personalkosten (PK)", 25: "Ergebnis",
            22: "Ergebnis vor Verteilung, gleich Zeile 25 (Teilhaushalt 5 ohne Verteilung)"}
    werte, gruppen = [], defaultdict(list)
    orte = defaultdict(set)
    for (nr, th) in a:
        gruppen[(nr[:5], th)].append(nr)
        orte[nr[:5]].add(th)

    def dazu(ebene, schl, th, zeile, jahr, druck, betrag, s):
        werte.append(dict(haushaltsjahr=HJ, fassung=GILT, plan="Ergebnisplan", ebene=ebene, schluessel=schl, th_nr=th, zeile_nr=zeile, sachkonto="", bezeichnung=text[zeile], jahr=jahr,
                          wertart="Ansatz" if jahr < 2027 else "Finanzplanung", betrag_eur=betrag, betrag_druck=druck, vorlaeufig=0,
                          herkunft="gedruckt" if druck else "berechnet", dokument_id=PLAN, pdf_seite=s))

    produkte = []
    for (p, th), nrn in sorted(gruppen.items()):
        t = th if len(orte[p]) > 1 else ""
        reihen = []                                      # je Leistung: {(Zeile, Jahr): (Druck, Seite)}
        for nr in nrn:
            wa, wb, sa, sb = a[(nr, th)][3], b[(nr, th)][3], a[(nr, th)][2], b[(nr, th)][2]
            s26 = sb if (nr, th) in F.NUR_ZWEITE_UEBERSICHT else sa
            r = {(9, 2025): (wb[0], sb), (17, 2025): (wb[1], sb), (10, 2025): (wb[2], sb), (25, 2025): (wb[3], sb), (9, 2026): (wa[1], s26), (17, 2026): (wa[2], s26),
                 (10, 2026): (wa[3], s26), (25, 2026): (wa[4], s26), (25, 2027): (wa[5], sa), (25, 2028): (wa[6], sa), (25, 2029): (wa[7], sa)}
            reihen.append(r)
            if nr != p:
                for (z, j), (d, s) in r.items():
                    rest = j > 2026 and (nr, th) in F.NUR_ZWEITE_UEBERSICHT
                    dazu("leistung", nr, "", z, j, "" if rest else d, f(d), s)
        for k in reihen[0]:
            einzeln = len(nrn) == 1
            dazu("produkt", p, t, k[0], k[1], reihen[0][k][0] if einzeln else "", sum(f(r[k][0]) for r in reihen), reihen[0][k][1])
            if k[0] == 25 and p in F.OHNE_VERTEILUNG:
                dazu("produkt", p, t, 22, k[1], "", sum(f(r[k][0]) for r in reihen), reihen[0][k][1])
        sa = [a[(n, th)][2] for n in nrn]
        produkte.append(dict(haushaltsjahr=HJ, produkt_nr=p, produkt_nr_druck=f"P1.{p}" if len(nrn) > 1 else f"P1.{nrn[0]}", bezeichnung=F.PRODUKTNAMEN.get(p) or a[(nrn[0], th)][0], th_nr=th,
                             thema=F.thema(p), zustaendig=" | ".join(dict.fromkeys(a[(n, th)][1] for n in nrn)), rechtsbindung_druck=F.rechtsbindung(p),
                             leistungen=" | ".join(f"{n} {a[(n, th)][0]}" for n in nrn) if nrn != [p] else "", dokument_id=PLAN, pdf_seite=min(sa), pdf_seite_bis=max(sa)))
    return produkte, werte


# ---------------------------------------------------------------- Investitionsprogramm und Verpflichtungsermächtigungen

def lies_investitionen(seiten, werte, pruefe):
    zeile_muster = re.compile(rf"^\s*(I1\.[\d.]+)\s+(.*?)\s+({Z}(?:\s+{Z}){{4}})\s*$")
    summe_muster = re.compile(rf"^\s*Teilplan (\d) .*?\s+({Z}(?:\s+{Z}){{4}})\s*$")
    aus, letzte, je_th, th = [], None, defaultdict(float), ""
    for s in range(95, 103):
        for l in seiten[s - 1].split("\n"):
            m = re.match(r"\s*(?:noch )?Teilplan (\d)", l)
            if m and not summe_muster.match(l):
                th = m.group(1)
            m = summe_muster.match(l)
            if m:
                for i, d in enumerate(m.group(2).split()):
                    saldo = sum(v for (t, z, j), v in je_th.items() if t == m.group(1) and j == 2025 + i)
                    pruefe("Investitionsprogramm → Teilplan", f"THH{m.group(1)} {2025 + i}", f(d), -saldo, PLAN, s)
                letzte = None
                continue
            m = zeile_muster.match(l)
            if m:
                nr, name, zahlen = m.group(1), glatt(m.group(2)), m.group(3).split()
                z = F.investitionszeile(nr, name, zahlen)
                letzte = []
                for i, d in enumerate(zahlen):
                    betrag = f(d) if z >= 9 else -f(d) + 0.0
                    je_th[(th, z, 2025 + i)] += betrag if z < 9 else -betrag
                    if f(d):
                        e = dict(haushaltsjahr=HJ, fassung=GILT, plan="Investition", ebene="massnahme", schluessel=nr, th_nr="", zeile_nr=z, sachkonto="", bezeichnung=name, jahr=2025 + i,
                                 wertart="Ansatz" if i < 2 else "Finanzplanung", betrag_eur=betrag, betrag_druck=d, vorlaeufig=0, herkunft="gedruckt", dokument_id=PLAN, pdf_seite=s)
                        letzte.append(e)
                        aus.append(e)
            elif letzte is not None and re.match(r"\s{20,}\S", l) and not re.search(r"\b2025\s+2026\b", l):
                for e in letzte:                         # Name läuft in der nächsten Zeile weiter
                    e["bezeichnung"] = glatt(e["bezeichnung"] + " " + l)
                letzte = None
            elif l.strip():
                letzte = None
    gedruckt = {(w["schluessel"], w["zeile_nr"], w["jahr"]): w for w in werte if w["plan"] == "Investition" and w["wertart"] != "VE" and w["zeile_nr"] not in (8, 15, 16)}
    for th in "124":
        for z in range(1, 15):
            for j in range(2025, 2030):
                w = gedruckt.get((th, z, j))
                soll = abs(je_th.get((th, z, j), 0.0))
                if w or soll:
                    pruefe("Investitionsprogramm → Teilfinanzplan A", f"THH{th} Zeile {z} {j}", w["betrag_eur"] if w else 0.0, soll, PLAN, w["pdf_seite"] if w else 95)
    # Verpflichtungsermächtigungen je Maßnahme: fällige Auszahlungen 2027–2029
    summen, ve, namen = defaultdict(float), [], {}
    for s in (275, 276):
        for l in seiten[s - 1].split("\n"):
            m = re.match(rf"^.*?\b\d[a-z]\s+(I1\.\d+)\s+(.*?)\s+({Z}(?:\s+{Z}){{2,3}})\s*$", l)
            if m:
                d = m.group(3).split()
                for i, x in enumerate(d[1:]):
                    summen[2027 + i] += f(x)
                    if f(x):
                        ve.append(dict(haushaltsjahr=HJ, fassung=GILT, plan="Investition", ebene="massnahme", schluessel=m.group(1) + ".500", th_nr="", zeile_nr=13, sachkonto="", bezeichnung=glatt(m.group(2)),
                                       jahr=2027 + i, wertart="VE", betrag_eur=f(x), betrag_druck=x, vorlaeufig=0, herkunft="gedruckt", dokument_id=PLAN, pdf_seite=s))
            m = re.match(rf"^\s*Summe\s+({Z})\s+({Z})\s+({Z})\s+({Z})\s*$", l)
            if m:
                for i in range(3):
                    pruefe("Verpflichtungsermächtigungen → Summe", str(2027 + i), f(m.group(i + 2)), summen[2027 + i], PLAN, s)
    namen = {e["schluessel"]: e["bezeichnung"] for e in aus}
    for e in ve:
        if e["schluessel"] not in namen:
            sys.exit(f"VE ohne Maßnahme: {e['schluessel']}")
        e["bezeichnung"] = namen[e["schluessel"]]
    pruefe("Verpflichtungsermächtigungen → Satzung § 3", "2026", 31030300.0, sum(summen.values()), PLAN, 6)
    pruefe("Verpflichtungsermächtigungen Teilfinanzpläne A → Satzung § 3", "2026", 31030300.0, sum(w["betrag_eur"] for w in werte if w["wertart"] == "VE" and w["zeile_nr"] == 15), PLAN, 6)
    return aus + ve


# ---------------------------------------------------------------- Stellenplan

GRAD = r"(?:[AB]\d+(?:\s?M\.D\.)?|E\d+[A-CÜ]?|S\d+[A-Z]?|AUSBEG-\d|(?!ATZ)[A-ZÄÖÜ]{3,}[\w-]*)"
DREI = r"\d{1,3}(?:\.\d{3})?,\d{3}"


BEREICH = re.compile(r"^\s{0,8}(\d\d(?:\.\d+)?|LR|PR|VD|I{1,3}|Freiräume|ATZ)(?=\s|$)")


def stellen_eintraege(seiten, von, bis, n, mit_bereich):
    """→ [(Art, Bereich, Name, Bewertung, Vermerk, Werte, Seite)]; im Druck steht der Text eine Zeile über den Zahlen.
    In den Teilplänen steht links der Bereich, bei zweizeiligen Namen erst in der zweiten Zeile."""
    zahlen = re.compile(r"^(.*?)\s*(" + r"\s+".join([DREI] * n) + r")\s*$")
    aus = []
    for s in range(von, bis + 1):
        puffer, daten, einheit = [], False, ""
        for l in seiten[s - 1].split("\n"):
            if not daten:
                daten = bool(re.match(r"\s*1\s+2\s+3\s+4(\s+5)?\s*$", l))
                continue
            if not l.strip() or re.fullmatch(r"\s*\d{1,2}\s*", l):
                continue
            if mit_bereich and (b := BEREICH.match(l)):
                einheit, l = b.group(1), " " * b.end() + l[b.end():]
            m = zahlen.match(l)
            if not m:
                puffer.append(l)
                continue
            voll, rest = "   ".join(p.strip() for p in puffer), m.group(1).strip()
            werte = [f(x) for x in m.group(2).split()]
            if re.search(r"\bGesamtsumme\b", voll + rest):
                aus.append(("Gesamt", "", "", "", "", werte, s))
            elif re.search(r"\bSumme\b", voll + rest):
                aus.append(("Summe", "", "", "", "", werte, s))
            else:
                g = re.search(rf"(?:\s{{2,}}|^)({GRAD})(?=\s{{2,}}|$)", voll)
                if not g:
                    sys.exit(f"S. {s}: Stelle ohne Bewertung: {voll!r} / {rest!r}")
                name = glatt(voll[:g.start()] + " " + (rest if not voll[:g.start()].strip().endswith("Bea") else ""))
                aus.append(("Detail", einheit, name, glatt(g.group(1)), glatt(voll[g.end():]), werte, s))
            puffer, einheit = [], ""
    return aus


def vermerk(text):
    """Nur kw-/ku-Vermerke; Stellennummern und Hinweise auf einzelne Personalfälle bleiben weg."""
    return ", ".join(re.findall(r"\bk[wu]\b(?: \d\d/\d{4})?", text))


def lies_stellen(seiten, pruefe):
    aus = []
    spalten = [(2026, "Soll", ""), (2025, "Soll", ""), (2025, "Ist besetzt", "2025-06-30")]
    nachwuchs = [(2026, "Soll", ""), (2025, "Ist besetzt", "2025-10-01")]

    def dazu(ebene, schl, gruppe, funktion, bewertung, werte, typ, s, hinweis="", sp=spalten):
        for (j, art, tag), v in zip(sp, werte):
            aus.append(dict(haushaltsjahr=HJ, fassung=GILT, ebene=ebene, schluessel=schl, gruppe=gruppe, funktion=funktion, bewertung=bewertung, jahr=j, stellenart=art, stichtag=tag, anzahl=v,
                            zeilentyp=typ, hinweis=hinweis, dokument_id=PLAN, pdf_seite=s))

    summe_th = [0.0] * 3                                 # Beamte in Eigenbetrieben stehen in keinem Teilplan und kommen deshalb hinzu
    for titel, von, bis, ebene, schl, gruppe, nur_summe in F.STELLENTEILE:
        sp = nachwuchs if gruppe == "Nachwuchs" else spalten
        block, gesamt, einheit, n, blocks = [0.0] * len(sp), [0.0] * len(sp), "", 0, 0
        for art, bereich, name, bew, text, w, s in stellen_eintraege(seiten, von, bis, len(sp), ebene == "teilhaushalt"):
            if art == "Detail":
                block, n = [x + y for x, y in zip(block, w)], n + 1
                if nur_summe:
                    continue
                if ebene == "teilhaushalt":
                    if not bereich:
                        sys.exit(f"S. {s}: Stelle ohne Bereich: {name}")
                    einheit = bereich
                    dazu("bereich", einheit, "Beamte" if bew[0] in "AB" else "Arbeitnehmer", name, bew, w, "Detail", s, vermerk(text))
                else:
                    dazu("gesamt", "gesamt", gruppe, name, bew, w, "Detail", s, vermerk(text), sp)
            elif art == "Summe":
                for i, v in enumerate(w):
                    pruefe("Stellen: Einzelstellen → Summe", f"{titel} S. {s} {einheit} Spalte {i + 1}", v, round(block[i], 3), PLAN, s, 0.0025 * (n + 1))
                gesamt = [x + y for x, y in zip(gesamt, w)]
                if ebene == "teilhaushalt":
                    dazu("bereich", einheit, "zusammen", "", "", w, "Summe gedruckt", s, "Summe des Blocks im Teilplan " + schl)
                block, n, blocks = [0.0] * len(sp), 0, blocks + 1
            else:
                ist = gesamt if any(gesamt) else block
                for i, v in enumerate(w):
                    pruefe("Stellen: Summen → Gesamtsumme", f"{titel} Spalte {i + 1}", v, round(ist[i], 3), PLAN, s, 0.0025 * (blocks + n + 1))
                if ebene == "teilhaushalt" or titel == "darunter Beamte in Eigenbetrieben":
                    summe_th = [x + y for x, y in zip(summe_th, w)]
                if nur_summe:
                    dazu(ebene, schl, gruppe, titel, "", w, "Summe gedruckt", s, "In der Summe enthalten" if titel.startswith("darunter") else "Zusätzlich zur Summe des Teilplans")
                else:
                    dazu(ebene, schl, "zusammen" if ebene == "teilhaushalt" else gruppe, "", "", w, "Summe gedruckt", s, "", sp)
    kopf = {(z["gruppe"], z["jahr"], z["stellenart"]): z["anzahl"] for z in aus if z["ebene"] == "gesamt" and z["zeilentyp"] == "Summe gedruckt" and not z["funktion"]}
    for i, (j, art, _) in enumerate(spalten):
        pruefe("Stellen: Teilpläne und Eigenbetriebe → Beamte und Beschäftigte", f"{art} {j}", round(kopf[("Beamte", j, art)] + kopf[("Arbeitnehmer", j, art)], 3), round(summe_th[i], 3), PLAN, 223, 0.005)
    # Stellenentwicklung je Organisationseinheit 2019–2026 (S. 184–185)
    summe, gedruckt = [0.0] * 8, None
    for s in (184, 185):
        for l in seiten[s - 1].split("\n"):
            m = re.match(r"^\s*(.*?)\s+((?:\d+\.\d{3}\s+){7}\d+\.\d{3})\s*$", l)
            if not m:
                continue
            w = [float(x) for x in m.group(2).split()]
            if m.group(1).startswith("Summe"):
                gedruckt = w
                for i, v in enumerate(w):
                    dazu("gesamt", "gesamt", "zusammen", "", "", [v], "Summe gedruckt", s, "Stellenentwicklung", [(2019 + i, "Soll", "")])
                continue
            k = re.match(r"^(PG E-A|ATZ Besch|ATZ Bea|Beamte JC|Beamte KWB|\S+)\s+(.*)$", m.group(1))
            summe = [x + y for x, y in zip(summe, w)]
            for i, v in enumerate(w):
                if v:
                    dazu("bereich", k.group(1) + " gesamt", "zusammen", "", "", [v], "Summe gedruckt", s, "Stellenentwicklung: " + glatt(k.group(2)), [(2019 + i, "Soll", "")])
    for i, v in enumerate(gedruckt):
        pruefe("Stellen: Organisationseinheiten → Summe", str(2019 + i), v, round(summe[i], 3), PLAN, 185, 0.005)
    pruefe("Stellen: Stellenentwicklung → Stellenplan", "2026", gedruckt[-1], round(kopf[("Beamte", 2026, "Soll")] + kopf[("Arbeitnehmer", 2026, "Soll")], 3), PLAN, 185, 0.005)
    return aus


# ---------------------------------------------------------------- Kennzahlen

def kennzahl(produkt, name, definition, einheit, jahr, wertart, druck, norm, fundort, dok, seite, stichtag="", bezug="keine", leistung="", wert=None):
    status, grund = F.freigabe(name, definition, jahr)
    return dict(haushaltsjahr=HJ, fassung=GILT, produkt_nr=produkt, leistung_nr=leistung, name_druck=name, definition_druck=definition, einheit=einheit, jahr=jahr, stichtag=stichtag, wertart=wertart,
                wert=f(druck) if wert is None else wert, wert_druck=druck, kennzahl_norm=norm, fundort=fundort, kommunale_ebene="Kreis", bezugsgroesse=bezug,
                bezug_stichtag="2024-12-31" if status == "verwendbar" and bezug != "keine" else "", vergleichsstatus=status, vergleich_begruendung=grund, dokument_id=dok, pdf_seite=seite)


def lies_vorbericht_tabellen(seiten, pruefe):
    """Tabellen des Vorberichts mit sechs Jahresspalten (vorl. Ergebnis 2024 bis Plan 2029). Leere Felder im Druck: Zeile wird nur bei voller Spaltenzahl übernommen."""
    spalten = [(2024, "Ist"), (2025, "Plan"), (2026, "Plan"), (2027, "Prognose"), (2028, "Prognose"), (2029, "Prognose")]
    muster = re.compile(rf"^\s*(.*?\S)\s+({Z}(?:\s+{Z}){{5}})\s*$")
    aus, ausgelassen = [], []
    for s, abschnitte in F.TABELLEN.items():
        titel, an = "", False
        for l in seiten[s - 1].split("\n"):
            t = glatt(l)
            neu = next((n for anfang, n in abschnitte if t.startswith(anfang)), None)
            if neu is not None and not muster.match(l):
                titel, an = neu, bool(neu)
                continue
            if an and re.fullmatch(rf"{Z}(?:\s+{Z}){{5}}", t):
                l = "Gesamt " + t                        # Summenzeile ohne gedruckte Bezeichnung
            m = muster.match(l)
            if not an or not m:
                if an and re.match(r"[A-ZÖ]", t) and not t.startswith("Durch die") and len(re.findall(rf"(?<![\d.,]){Z}(?![\d.,]|\s?%)", l)) >= 3 and not re.search(r"Plan 20|^\s*20\d\d", l):
                    ausgelassen.append((s, t))
                continue
            name = glatt(m.group(1))
            produkt, name = F.tabellenzeile(titel, name)
            for (j, art), d in zip(spalten, m.group(2).split()):
                aus.append(kennzahl(produkt, name, titel, "EUR", j, art, d, "", "Vorbericht", PLAN, s, bezug="Einwohner gesamt"))
    unbekannt = [x for x in ausgelassen if x not in F.UNVOLLSTAENDIG]
    if unbekannt:
        sys.exit("Vorbericht: Zeilen mit fehlenden Spalten nicht zugeordnet:\n" + "\n".join(map(str, unbekannt)))
    for (s, titel, name), (j, d) in F.UNVOLLSTAENDIG_WERTE.items():
        for jahr, druck in zip(j, d):
            aus.append(kennzahl(F.tabellenzeile(titel, name)[0], name, titel, "EUR", jahr, dict(spalten)[jahr], druck, "", "Vorbericht", PLAN, s, bezug="Einwohner gesamt"))
    wert = {(k["definition_druck"], k["name_druck"], k["jahr"]): k["wert"] for k in aus}
    for titel, gesamt, teile in F.TABELLENSUMMEN:
        for j, _ in spalten:
            pruefe("Vorbericht: Teile → Gesamt", f"{titel} {j}", wert[(titel, gesamt, j)], sum(wert.get((titel, n, j), 0.0) for n in teile), PLAN,
                   next(k["pdf_seite"] for k in aus if k["definition_druck"] == titel), 3.0)
    return aus


def pruefe_ausgewaehlte(seiten, werte, pruefe):
    """Vorbericht S. 55–67, „Ergebnisse ausgewählter Produkte nach Verteilung“, gegen die Übersicht der Leistungen."""
    summen = defaultdict(float)
    aufgeteilt = {w["schluessel"][:5] for w in werte if w["ebene"] == "leistung"}
    for w in werte:
        if w["ebene"] == "leistung" or w["schluessel"] not in aufgeteilt:
            summen[(w["schluessel"], w["zeile_nr"], w["jahr"])] += w["betrag_eur"]
    for s, gruppen in F.AUSGEWAEHLT.items():
        i = -1
        for l in seiten[s - 1].split("\n"):
            m = re.match(rf"^(.*?)\s(2025|2026)((?:\s+{Z}){{3,5}})\s*$", l)
            if not m or m.group(1).strip().startswith(("Vorl", "Plan")):
                continue
            jahr, d = int(m.group(2)), m.group(3).split()
            i += jahr == 2025
            if i >= len(gruppen) or gruppen[i] is None or len(d) < 4:
                continue
            for zeile, soll in zip((9, 17, 10, 25), d):
                treffer = [v for (nr, z, j), v in summen.items() if z == zeile and j == jahr and nr.startswith(tuple(gruppen[i]))]
                pruefe("Vorbericht: ausgewählte Produkte → Leistungen", f"S. {s} {'+'.join(gruppen[i])} Zeile {zeile} {jahr}", f(soll), sum(treffer), PLAN, s, 0.5 * (len(treffer) + 1))


def lies_schueler(seiten, pruefe):
    aus, art, summe = [], None, [0, 0]
    for s in (17, 18):
        for l in seiten[s - 1].split("\n"):
            m = re.match(r"^\s*(\d)\.\s+(\S.*?)\s*$", l)
            if m and m.group(2) in F.SCHULARTEN:
                art, summe = m.group(2), [0, 0]
                continue
            m = re.match(r"^\s*(.*?)\s+(\d{1,3}(?:\.\d{3})?)\s+(\d{1,3}(?:\.\d{3})?)\s*$", l)
            if not art or not m:
                continue
            w = [m.group(2), m.group(3)]
            name = glatt(m.group(1))
            if name:
                summe = [a + f(b) for a, b in zip(summe, w)]
            else:
                for i in range(2):
                    pruefe("Schülerzahlen → Summe Schulart", f"{art} {2024 + i}/{25 + i}", f(w[i]), summe[i], PLAN, s)
                name = f"Summe {art}"
            for i in range(2):
                aus.append(kennzahl(F.SCHULARTEN[art], name, f"Anzahl der Schüler je Schule, {art}, Schuljahr {2024 + i}/{25 + i}", "Schüler", 2024 + i, "Ist", w[i], "", "Vorbericht", PLAN, s))
    return aus


# ---------------------------------------------------------------- Texte

def lies_texte(seiten, gliederung, quelle, dok, fuss):
    """Zerlegt den Text an den Überschriften aus festlegungen.py; jede muss auf ihrer Seite stehen."""
    offen, aus, akt = list(gliederung), [], None
    for s in range(gliederung[0][0], gliederung[-1][3] + 1):
        for l in seiten[s - 1].split("\n"):
            t = glatt(l)
            if not t or re.fullmatch(fuss, t):
                continue
            if offen and offen[0][0] == s and re.sub(r"\W", "", t).startswith(re.sub(r"\W", "", offen[0][1] + offen[0][2])[:45]):
                g = offen.pop(0)
                akt = dict(gliederung=g[1], titel=g[2], z=[], von=s, bis=s)
                aus.append(akt)
                continue
            if akt:
                akt["z"].append(re.sub(r"\s{3,}", "  ", l.strip()))
                akt["bis"] = s
    if offen:
        sys.exit(f"{quelle}: Überschrift nicht gefunden: {offen[0]}")
    return [dict(quelle=quelle, gliederung=a["gliederung"], titel=a["titel"], text="\n".join(a["z"]), dokument_id=dok, pdf_seite=a["von"], pdf_seite_bis=a["bis"]) for a in aus if a["z"]]


def lies_erlaeuterungen(seiten):
    """Spiegelstriche des Vorberichts, die Änderungen begründen, mit Produktbezug nach Stichwort."""
    aus = []
    for s in F.ERLAEUTERUNGSSEITEN:
        akt = None
        for l in seiten[s - 1].split("\n"):
            t = glatt(l)
            if re.match(r"^- \S", t):
                akt = [t[2:]]
                aus.append((s, akt))
            elif akt is not None:
                if not t or re.fullmatch(r"Seite \d+ von 70|.*(in EUR|EUR|Transferleistungen in)", t) or re.match(r"\s{30,}", l):
                    akt = None
                else:
                    akt.append(t)
    zeilen = []
    for s, teile in aus:
        text = re.sub(r"(?<=\w)- (?=[a-zäöü])(?!und |oder |bzw)", "", " ".join(teile))
        ziele = next((z for muster, z in F.ERLAEUTERUNGSZIELE if re.search(muster, text)), None)
        for schl in ziele or [""]:
            zeilen.append(dict(haushaltsjahr=HJ, fassung=GILT, ebene="produkt" if schl else "gesamt", schluessel=schl or "gesamt", jahr=2026, text=text, dokument_id=PLAN, pdf_seite=s))
    return zeilen


# ---------------------------------------------------------------- Ablauf

def main():
    if any(not pfad(d).exists() for d in F.DOKUMENTE):
        print("slk: PDF fehlt, daten/ bleibt unverändert")
        return
    sha = {d: hashlib.sha256(pfad(d).read_bytes()).hexdigest() for d in F.DOKUMENTE}
    stand = hashlib.sha256("".join(sha.values()).encode() + b"".join((HIER / n).read_bytes() for n in ("erfassen.py", "festlegungen.py"))).hexdigest()
    if "--neu" not in sys.argv and (DATEN / ".stand").exists() and (DATEN / ".stand").read_text().strip() == stand:
        print("slk: PDFs und Skript unverändert")
        return
    DATEN.mkdir(exist_ok=True)
    pruefe = Pruefer()
    text = {d: text_seiten(d) for d in F.DOKUMENTE}
    s1 = text[PLAN]
    schreibe("dokument", [dict(dokument_id=d, haushaltsjahr=HJ, sha256=sha[d], seiten=len(text[d]), **e) for d, e in F.DOKUMENTE.items()])
    tabelle = lambda felder, zeilen: [dict(zip(("haushaltsjahr", *felder), (HJ, *z))) for z in zeilen]
    schreibe("fassung", [dict(haushaltsjahr=HJ, **z) for z in F.FASSUNGEN])
    schreibe("satzung", tabelle(("fassung", "merkmal", "wert", "einheit", "wert_text", "dokument_id", "pdf_seite"),
                                [(fa, *z) for z in F.SATZUNG for fa in ((GILT, VOR) if z[0].startswith("Gesamtbetrag") else (GILT,))]))
    schreibe("aufsicht", tabelle(("fassung", "art", "text", "betrag_eur", "frist", "datum", "dokument_id", "pdf_seite"), F.AUFSICHT))
    schreibe("einwohner", F.EINWOHNER)
    schreibe("teilhaushalt", tabelle(("th_nr", "bezeichnung", "dokument_id", "pdf_seite"), F.TEILHAUSHALTE))
    with pdfplumber.open(pfad(PLAN)) as pdf:
        werte = lies_plaene(pdf, pruefe)
    produkte, pw = produkte_und_leistungen(s1, pruefe)
    werte += pw
    pruefe_ausgewaehlte(s1, pw, pruefe)
    werte += lies_investitionen(s1, werte, pruefe)
    schreibe("produkt", produkte)
    for w in werte:                                      # betrag_druck ist ein Pflichtfeld
        w["betrag_druck"] = w["betrag_druck"] or "nicht gedruckt"
    schreibe("wert", werte)
    schreibe("erlaeuterung", lies_erlaeuterungen(s1) + tabelle(("fassung", "ebene", "schluessel", "zeile_nr", "jahr", "betrag_eur", "text", "dokument_id", "pdf_seite"), F.ERLAEUTERUNGEN))
    kz = lies_vorbericht_tabellen(s1, pruefe) + lies_schueler(s1, pruefe)
    for z in F.KENNZAHLEN:
        kz.append(kennzahl(*z[:11], **(z[11] if len(z) > 11 else {})))
    for z in kz:                                         # jede von Hand notierte Zahl muss auf ihrer Seite gedruckt sein
        if re.sub(r"\s", "", z["wert_druck"]) not in re.sub(r"\s", "", text[z["dokument_id"]][z["pdf_seite"] - 1]):
            sys.exit(f"Kennzahl nicht auf der Seite gefunden: {z}")
    schreibe("kennzahl", kz)
    schreibe("stelle", lies_stellen(s1, pruefe))
    texte = (lies_texte(s1, F.VORBERICHT, "Vorbericht", PLAN, r"Seite \d+ von 70") + lies_texte(s1, F.STELLENBEDARF, "Vorbericht Stellenplan", PLAN, r"1 von 1")
             + lies_texte(text[HKK], F.KONZEPT, "Konsolidierungskonzept", HKK, r"Seite \d+ von 75") + F.genehmigung(text[PM], PM))
    schreibe("textabschnitt", [dict(abschnitt_id=i, haushaltsjahr=HJ, fassung=GILT, **t) for i, t in enumerate(texte, 1)])
    schreibe("textbezug", [dict(abschnitt_id=i, produkt_nr=p, thema=th) for i, t in enumerate(texte, 1) for muster, p, th in F.TEXTBEZUG if re.search(muster, t["titel"])])
    schreibe("zuordnung", F.zuordnung(sorted({p["produkt_nr"] for p in produkte}), {p["produkt_nr"]: p["thema"] for p in produkte}))
    schreibe("luecke", tabelle(("bereich", "bezug", "art", "text", "dokument_id", "pdf_seite"), F.LUECKEN))
    schreibe("pruefung", pruefe.liste())
    if F.ERKLAERUNGEN:
        schreibe("erklaerungen", [dict(zip(("pruef_art", "bezug", "erklaerung"), z)) for z in F.ERKLAERUNGEN])
    offen = [z for z in pruefe.zeilen if z["ergebnis"] == "abweichung"]
    for z in offen:
        print("   !!", z["pruef_art"], "|", z["bezug"], z["gedruckt"], z["berechnet"], z["pdf_seite"])
    if offen:
        sys.exit(1)
    (DATEN / ".stand").write_text(stand + "\n")


if __name__ == "__main__":
    main()
