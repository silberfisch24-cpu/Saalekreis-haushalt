"""Liest den Haushalt 2026 des Landkreises Harz aus den PDFs und schreibt daten/*.csv (T43).

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/hrz/erfassen.py [--neu]
Danach: python3 -I analysen/vergleichskreise/baue_db.py hrz
Ohne Änderung (Exit 0), wenn ein PDF fehlt oder PDFs und Skripte seit dem letzten Lauf gleich sind (daten/.stand). --neu erzwingt.
Von Hand gelesene Angaben stehen in festlegungen.py, Eigenheiten der Quelle in README.md.
Regel für Nullen: Zeilen, die in allen Spalten 0 drucken, werden weggelassen; Summen und Salden bleiben erhalten.
"""
import csv, hashlib, pathlib, re, subprocess, sys
from collections import Counter, defaultdict

HIER = pathlib.Path(__file__).resolve().parent
DATEN = HIER / "daten"
HJ, FASSUNG = 2026, "Beschluss"
sys.path.insert(0, str(HIER))
from festlegungen import (AUFSICHT, DOKUMENTE, ERKLAERUNGEN, EW, FASSUNGEN, GESAMT, HKK, KENNZAHLEN, LUECKEN, ORDNER, SATZUNG, STP, THEMEN, TP1, TP2, TP3, TP4,
                          TP5, UNGEPRUEFT, VB, VERMERK_P, ZUORDNUNG)

N = r"-?\d{1,3}(?:\.\d{3})*,\d{2}"
NZ = re.compile(N)
WERTE = re.compile(rf"^(.*?)\s+((?:{N}\s+){{5,6}}{N})\s*$")
ZEILE = re.compile(r"^\s{0,4}(\d{1,2})\s+(?:(?:[-+=]|\+/-)\s+)?(\S.*)?$")
JAHRE = [(2024, "Ist"), (2025, "Ansatz"), (2026, "Ansatz"), (2027, "Finanzplanung"), (2028, "Finanzplanung"), (2029, "Finanzplanung")]
MIT_VE = JAHRE + [(2026, "VE")]                                                    # Verpflichtungsermächtigungen stehen in der letzten Spalte
SUMMEN = {"Ergebnisplan": {9, 17, 18, 21, 22, 25}, "Finanzplan": {8, 15, 16, 19, 22, 23, 24, 27, 28, 30}, "Investition": {8, 15, 16}}
MASSNAHME = re.compile(r"^\s{0,3}(\d{4}[A-Z][A-Z0-9]{4,6}|BREITBAND)(?=\s|$)")
POSITION = re.compile(r"^\s{0,6}(6\d|7\d) (?:\+ |- )?([A-ZÄÖÜ].*?)?(?:\s{2,}|$)")
POS_ZEILE = {61: 1, 62: 2, 64: 4, 71: 9, 72: 10, 73: 11, 74: 12, 75: 13}          # Kontengruppe der Einzelmaßnahme → Zeile im Teilfinanzplan B
PERSON = re.compile(r"\b(?:Frau|Herrn?|Hr\.|Fr\.)\s+(?:Prof\.\s+)?(?:Dr\.\s+)?(?:[A-ZÄÖÜ]\.\s+)?[A-ZÄÖÜ][\w-]+(?:\s+[A-ZÄÖÜ][\w-]+)*")

ZUORDNUNG_PLAN = ("Der Plan rechnet einzelne Beträge einem anderen Teilplan oder Amt zu als dem, in dem das Produkt gedruckt ist. "
                  "Über alle Teilpläne und Ämter heben sich die Differenzen auf 0 auf, die Summe aller Produkte stimmt mit dem Gesamtplan überein")


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def glatt(s):
    return re.sub(r"\s+", " ", s).strip()


def verbinde(s):
    """Silbentrennung und auseinandergezogene Buchstaben des Drucks in Bezeichnungen beheben; „Sach- und …“ bleibt."""
    s = re.sub(r"(?<=[a-zäöüß])- (?!(?:und|oder|u\.|bzw)\b|u\. )(?=[a-zäöü])", "", glatt(s))
    return s.replace("Investitionsf örd", "Investitionsförd").replace("maßn ahmen", "maßnahmen").replace("gegenstände n", "gegenständen")


def pfad(dok):
    return pathlib.Path(DOKUMENTE[dok].get("ordner", ORDNER)) / DOKUMENTE[dok]["datei"]


def text_seiten(dok):
    aus = subprocess.run(["pdftotext", "-layout", str(pfad(dok)), "-"], check=True, capture_output=True).stdout.decode("utf-8", "replace")
    return aus.split("\f")[:-1]


def fliesstext(zeilen):
    """Bereinigt Druckartefakte: Seitenfuß, Leerraum, abgetrenntes „w“ der Schrift, Silbentrennung am Zeilenende."""
    aus = []
    for l in zeilen:
        t = re.sub(r"\s{3,}", "  ", l.strip())
        if not t or re.fullmatch(r"Seite \| \d+|\d{1,2}|[IVXL]+", t):
            continue
        t = re.sub(r"(?<!\bbz)(?<!\bus)w (?=[a-zäöüß])", "w", t).replace("zw .", "zw.")
        t = t.replace("m alig", "malig").replace("anm eldung", "anmeldung").replace("esam t", "esamt").replace("Sum m e", "Summe")
        if aus and re.search(r"[a-zäöüß]-$", aus[-1]) and re.match(r"[a-zäöüß]", t) and not re.match(r"(und|oder|bzw|sowie)\b", t):
            aus[-1] = aus[-1][:-1] + t
        else:
            aus.append(t)
    return "\n".join(aus)


def schreibe(name, zeilen):
    felder = list(dict.fromkeys(k for z in zeilen for k in z))
    if any(PERSON.search(str(v)) for z in zeilen for v in z.values()):
        sys.exit(f"{name}: Personenname gefunden, das Repo ist öffentlich")
    with open(DATEN / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, felder, delimiter=";", restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(f"  {name}: {len(zeilen)}")


def druckseite(seite):
    m = re.search(r"Seite (\d+) von 708", seite)
    return m.group(1) if m else ""


def thema(nr):
    return next((t for vorn, t in THEMEN if nr.startswith(vorn)), "SONST")


# ---------------------------------------------------------------- Pläne

def kopfzeilen(seite):
    L = [glatt(l) for l in seite.split("\n") if l.strip()][:9]
    return [k for k in L if not re.match(r"(Landkreis Harz|Muster|\(zu)", k)]


def lies_plaene(texte):
    """→ Planzeilen (Dokument, Seite, Druckseite, Plan, Ebene, Schlüssel, Zeile, Text, gedruckte Werte), Teilpläne {Nr: (Name, Dokument, Seite)}, Vermerke unter der Tabelle."""
    werte, vermerke, teilplaene, fremd, investition = [], [], {}, [], set()
    for dok, seiten in texte.items():
        for s, seite in enumerate(seiten, 1):
            k = kopfzeilen(seite)
            m = re.match(r"(Teil|Gesamt)(ergebnis|finanz)(plan|haushalt)", k[0])
            if not m or "B. Planung" in k[0]:
                continue
            if dok == GESAMT:
                ebene, schl = "gesamt", "gesamt"
            elif k[1].startswith("Teilplan "):
                ebene, schl = "teilhaushalt", k[1].split()[1]
                teilplaene.setdefault(schl, (k[1].split(" - ", 1)[1], dok, s))
            elif k[1].startswith("Produkt "):
                ebene, schl = "produkt", k[1].split()[1]
            else:
                ebene, schl = "amt", k[1].split(" - ")[0]
            plan = "Ergebnisplan" if m.group(2) == "ergebnis" else "Finanzplan"
            letzte = vermerk = None
            for l in seite.split("\n"):
                if re.match(r"\s*Erläuterungen\b", l):
                    letzte, vermerk = None, [dok, s, plan, ebene, schl, []]
                    vermerke.append(vermerk)
                    continue
                if vermerk and l.strip() and "Druckdatum" not in l:
                    vermerk[5].append(l)
                    continue
                if re.match(r"\s*2\.\s+Investitionst", l):
                    investition.add((plan, ebene, schl))
                mw = WERTE.match(l)
                if mw:
                    mz, v = ZEILE.match(mw.group(1)), mw.group(2).split()
                    if not mz:
                        letzte = None
                        if any(zahl(x) for x in v) and (dok, s) != (GESAMT, 1):    # S. 1 unten: Nachrichtlich, siehe luecke
                            fremd.append((dok, s, glatt(l)))
                        continue
                    p = "Investition" if (plan, ebene, schl) in investition else plan
                    letzte = [dok, s, druckseite(seite), p, ebene, schl, int(mz.group(1)), glatt(mz.group(2) or ""), v]
                    werte.append(letzte)
                elif letzte and l.strip() and not re.search(r"\d,\d\d|^\s*\d\.|Druckdatum|Nachrichtlich|^\s*Auszahlungen\s*$", l) and not ZEILE.match(l):
                    letzte[7] = verbinde(letzte[7] + " " + l)
                elif l.strip():
                    letzte = None
    if fremd:
        sys.exit(f"Planzeilen ohne Zeilennummer: {fremd[:10]}")
    return werte, teilplaene, vermerke


def lies_massnahmen(texte):
    """Teilfinanzplan B: Einzelmaßnahmen je Produkt mit Positionen, Netto-Zeile und Erläuterung."""
    M, alt, akt, pos, teil = {}, None, None, None, None
    for dok, seiten in texte.items():
        for s, seite in enumerate(seiten, 1):
            L = seite.split("\n")
            if not any("B. Planung" in l for l in L[:6]):
                continue
            m = next((x for x in (re.match(r"\s*Produkt (\d{6}) - ", l) for l in L[:9]) if x), None)
            if not m:
                continue
            p = m.group(1)
            if p != alt:
                akt = teil = None
            alt = p
            i0 = next(i for i, l in enumerate(L) if re.fullmatch(r"\s*1\s+2\s+3\s+4\s+5\s+6\s+7\s+8\s*", l))
            xs = [x.start() + 6 for x in re.finditer(r"\d", L[i0])]
            for l in L[i0 + 1:]:
                if not l.strip() or "Druckdatum" in l:
                    continue
                w = {min(range(8), key=lambda i: abs(xs[i] - z.end())): z.group() for z in NZ.finditer(l)}
                rest = NZ.sub("", l).strip()
                mi, mp = MASSNAHME.match(l), POSITION.match(l)
                if mi:
                    akt = M.setdefault((p, mi.group(1)), dict(name=NZ.sub("", l[mi.end():]).strip(), netto=w, pos={}, text=[], dok=dok, s=s, ds=druckseite(seite)))
                    teil = "name"
                elif re.match(r"\s*(Gesamtsumme|Summe)\b", l):
                    teil = "ende" if "Gesamtsumme" in l else "summe"
                elif mp and teil not in ("ende", None):
                    pos = int(mp.group(1))
                    akt["pos"][pos] = [NZ.sub("", l[mp.end(1):]).strip(" +-"), w, s, druckseite(seite)]
                    teil = "pos"
                elif l.strip() == "Erläuterungen:":
                    teil = "text"
                elif teil == "name":
                    akt["name"] += " " + rest
                elif teil == "pos":
                    akt["pos"][pos][0] += " " + rest
                elif teil == "text":
                    akt["text"].append(l)
    for m in M.values():
        m["name"] = verbinde(m["name"])
    return M


def wert_zeilen(werte, massnahmen):
    aus = []

    def dazu(dok, s, ds, plan, ebene, schl, z, text, paare):
        for (jahr, art), d in paare:
            if d is None or art == "VE" and not zahl(d):
                continue
            aus.append(dict(haushaltsjahr=HJ, fassung=FASSUNG, plan=plan, ebene=ebene, schluessel=schl, zeile_nr=z, bezeichnung=text, jahr=jahr, wertart=art,
                            betrag_eur=f"{zahl(d):.2f}".removesuffix(".00"), betrag_druck=d, vorlaeufig=0, herkunft="gedruckt", dokument_id=dok, pdf_seite=s, druck_seite=ds))

    for dok, s, ds, plan, ebene, schl, z, text, v in werte:
        if ebene != "amt" and (any(zahl(x) for x in v) or z in SUMMEN[plan]):
            dazu(dok, s, ds, plan, ebene, schl, z, text, zip(MIT_VE if len(v) == 7 else JAHRE, v))
    for (p, nr), m in massnahmen.items():
        for pos, (text, w, s, ds) in m["pos"].items():
            v = [w.get(i) for i in range(7)]                          # leer gedruckte Felder bleiben weg
            if any(zahl(x) for x in v if x):
                dazu(m["dok"], s, ds, "Investition", "massnahme", f"{p}/{nr}", POS_ZEILE[pos], f"{m['name']}: {pos} {verbinde(text)}", zip(MIT_VE, v))
    return aus


def eigene_pruefungen(werte, massnahmen):
    """→ (Prüfungen, Erklärungen): Produkte → Gesamtplan, Teilplan und Amt (Amt steht nicht im Schema), Positionen → Saldo und Summe der Maßnahmen → Teilfinanzplan."""
    n, aus = Counter(), []

    def melde(art, bezug, g, b, dok, s, erklaerung=""):
        d = round(g - b, 2)
        if abs(d) < 0.005:
            n[art] += 1
        else:
            aus.append(dict(pruef_art=art, bezug=bezug, gedruckt=g, berechnet=round(b, 2), differenz=d, ergebnis="erklärt" if erklaerung else "abweichung",
                            erklaerung=erklaerung, dokument_id=dok, pdf_seite=s))

    # Der Plan rechnet einzelne Konten eines Produkts einem anderen Amt oder Teilplan zu, als dem, in dem das Produkt gedruckt ist.
    # Zulässig ist das nur, wenn sich die Differenzen über alle Ämter und über alle Teilpläne je Zeile und Jahr auf 0 aufheben.
    ort, summe, druck, gesamt, erkl = {}, defaultdict(float), {}, {}, []
    for dok, s, _, plan, ebene, schl, z, _, v in werte:
        if ebene in ("teilhaushalt", "amt"):
            ort[ebene] = schl
            if ebene == "teilhaushalt":
                ort.pop("amt", None)
        for i, d in enumerate(v):
            if ebene == "produkt":
                for e in ("teilhaushalt", "amt"):
                    summe[(e, ort.get(e, "ohne Amt"), plan, z, i)] += zahl(d)
                summe[("gesamt", "gesamt", plan, z, i)] += zahl(d)
            elif ebene == "gesamt":
                gesamt[(plan, z, i)] = (zahl(d), dok, s)
            else:
                druck[(ebene, schl, plan, z, i)] = zahl(d)
    for (plan, z, i), (g, dok, s) in gesamt.items():
        if ("gesamt", "gesamt", plan, z, i) in summe:
            melde("Produkte → Gesamtplan", f"{plan} Z. {z} {JAHRE[i][0]}", g, summe[("gesamt", "gesamt", plan, z, i)], dok, s)
    for e, art in (("amt", "Produkte → Amt"), ("teilhaushalt", "Produkte → Teilhaushalt")):
        rest, abw = defaultdict(float), []
        for (e2, schl, plan, z, i), g in druck.items():
            if e2 == e:
                d = round(g - summe[(e, schl, plan, z, i)], 2)
                rest[(plan, z, i)] += d
                if d:
                    abw.append((schl, plan, z, i))
                elif e == "amt":
                    n[art] += 1
        for (_, schl, plan, z, i), g in summe.items():             # Produkte ohne Amt darüber zählen mit
            if _ == e and (e, schl, plan, z, i) not in druck:
                rest[(plan, z, i)] -= g
        offen = {k: round(d, 2) for k, d in rest.items() if abs(d) > 0.005}
        if e == "amt":
            aus.append(dict(pruef_art=art, bezug=f"{len(abw)} Werte mit Abweichung", ergebnis="abweichung" if offen else "erklärt", differenz=round(sum(offen.values()), 2),
                            erklaerung=f"{ZUORDNUNG_PLAN} {len(offen)} Zeilen mit Rest" if offen else ZUORDNUNG_PLAN, dokument_id=TP1, pdf_seite=5))
        else:
            erkl = [(art, f"{FASSUNG} {plan} {schl} Z. {z} {JAHRE[i][0]}", ZUORDNUNG_PLAN) for schl, plan, z, i in abw if i < 6 and (plan, z, i) not in offen]
    inv = defaultdict(lambda: [0.0] * 7)
    for (p, nr), m in massnahmen.items():
        for i in range(7):
            saldo = sum(zahl(v[1].get(i, "0,00")) * (1 if pos >= 70 else -1) for pos, v in m["pos"].items())
            melde("Maßnahme: Positionen → Saldo", f"{p}/{nr} Spalte {i + 1}", zahl(m["netto"].get(i, "0,00")), saldo, m["dok"], m["s"])
            for pos, v in m["pos"].items():
                inv[(p, POS_ZEILE[pos])][i] += zahl(v[1].get(i, "0,00"))
    for dok, s, _, plan, ebene, p, z, _, v in werte:
        if ebene == "produkt" and plan == "Investition" and z not in SUMMEN["Investition"]:
            for i, d in enumerate(v):
                grund = ("Ergebnis 2024 im Plan nicht vollständig nach Maßnahmen aufgeteilt" if i == 0 else
                         "Durchlaufende Mittel für Frauenhäuser, im Plan nicht als Einzelmaßnahme gedruckt" if p == "315600" else "")
                melde("Maßnahmen → Teilfinanzplan", f"{p} Z. {z} {MIT_VE[i][0]} {MIT_VE[i][1]}", zahl(d), inv[(p, z)][i], dok, s, grund)
    return aus + [dict(pruef_art=a, bezug=f"{k} Prüfungen ohne Abweichung", ergebnis="ok") for a, k in sorted(n.items())], erkl


# ---------------------------------------------------------------- Produktbeschreibungen

FELDER = [("verantwortliche", "zustaendig"), ("Organisationseinheit", None), ("Produktverantwortliche", "weg"), ("Aufgabenart", "rechtsbindung_druck"), ("Kurzbeschreibung", "beschreibung"),
          ("Leistungen", "leistungen"), ("Wesentliche", "auftragsgrundlage"), ("Auftragsgrundlagen", None), ("Produktbereich", "weg"), ("Produktgruppe", "weg"), ("Produkt", "bezeichnung"),
          ("Zielgruppe", "zielgruppe"), ("Ziele", "ziele")]


def lies_produkte(texte, teilplan_je_dok):
    P = {}
    for dok, seiten in texte.items():
        for s, seite in enumerate(seiten, 1):
            if "Produktbeschreibung" not in kopfzeilen(seite)[:1]:
                continue
            nr = re.search(r"Produkt: (\d{6})", seite).group(1)
            p = P.setdefault(nr, dict(s=s, dok=dok, t=defaultdict(list)))
            p["bis"], feld = s, "weg" if p["s"] == s else p.get("feld", "weg")
            start = False
            for l in seite.split("\n"):
                if re.match(r"\s*Produkt: \d{6}", l):
                    start = True
                    continue
                if not start or not l.strip() or "Druckdatum" in l:
                    continue
                links, rest = l[:29].strip(), l[29:]
                if links and len(l) - len(l.lstrip()) < 5:
                    treffer = next(((k, f) for k, f in FELDER if links.startswith(k)), None)
                    if treffer is None:
                        sys.exit(f"Produktbeschreibung {dok} S. {s}: unbekanntes Feld {links!r}")
                    feld = treffer[1] or feld
                else:
                    rest = l
                if feld == "bezeichnung":
                    rest = re.sub(r"^\s*\d{6}\s+", "", rest)
                if rest.strip():
                    p["t"][feld].append(glatt(rest))
            p["feld"] = feld
    aus = []
    for nr, p in sorted(P.items()):
        t = {k: "\n".join(v) for k, v in p["t"].items() if k != "weg"}
        t = {k: PERSON.sub("[Name entfernt]", v) for k, v in t.items()}
        aus.append(dict(haushaltsjahr=HJ, produkt_nr=nr, produkt_nr_druck=nr, bezeichnung=verbinde(t["bezeichnung"]), th_nr=teilplan_je_dok[p["dok"]],
                        thema=thema(nr), zustaendig=glatt(t.get("zustaendig", "")), rechtsbindung_druck=glatt(t.get("rechtsbindung_druck", "")),
                        **{f: t.get(f, "") for f in ("beschreibung", "auftragsgrundlage", "zielgruppe", "ziele", "leistungen")}, dokument_id=p["dok"], pdf_seite=p["s"], pdf_seite_bis=p["bis"]))
    return aus


# ---------------------------------------------------------------- Stellenplan

UMBRUCH = {("23", "3,000"): "Amt für Gebäudemanagement und Zentrale Dienste", ("52", "6,000"): "Amt für Beratungen und ergänzende Jugend-/Sozialleistungen",
           ("", "1,000 1,000"): "davon: Gleichstellungs- und Behindertenbeauftragte"}


def lies_stellen(seiten):
    aus, pruef, f = [], [], lambda x: float(x.replace(",", "."))

    def dazu(ebene, schl, gruppe, jahr, art, anzahl, typ, seite, funktion="", bew="", hinweis=""):
        aus.append(dict(haushaltsjahr=HJ, fassung=FASSUNG, ebene=ebene, schluessel=schl, gruppe=gruppe, funktion=funktion, bewertung=bew, jahr=jahr, stellenart=art,
                        stichtag="2025-06-30" if art == "Ist besetzt" else "", anzahl=anzahl, zeilentyp=typ, hinweis=hinweis, dokument_id=STP, pdf_seite=seite))

    spalten = [("Beamte", 2025), ("Arbeitnehmer", 2025), ("Beamte", 2026), ("Arbeitnehmer", 2026)]
    haupt, schulen, art = [0.0] * 4, [0.0] * 4, "amt"
    for s in (9, 10, 11):
        xs = None
        for l in seiten[s - 1].split("\n"):
            if xs is None:
                if re.search(r"Beamte\s+Beschäftigte\s+Beamte\s+Beschäftigte", l):
                    xs = [m.end() for m in re.finditer(r"Beamte|Beschäftigte", l)]
                continue
            z = [m for m in re.finditer(r"\d+,\d{3}(?! vbe)", l) if m.start() < xs[3] + 6]
            if not z:
                continue
            text = l[:z[0].start()]
            m = re.match(r"\s*(E3\.\d\d|\d\d)?\s*(.*)", text)
            nr, name = m.group(1) or "", glatt(m.group(2))
            v = {min(range(4), key=lambda i: abs(xs[i] - x.end())): f(x.group()) for x in z}
            if not name:
                name = next(n for (a, b), n in UMBRUCH.items() if a == nr and " ".join(x.group() for x in z).startswith(b))
            if name == "Gesamt":
                for j, x in zip((2025, 2026), z):
                    dazu("gesamt", "gesamt", "zusammen", j, "Soll", f(x.group()), "Summe gedruckt", s)
                continue
            if name in ("Verwaltung gesamt", "Schulen gesamt"):
                ist = haupt if name.startswith("Verw") else schulen
                pruef += [(f"Stellen: Ämter → {name}", f"{spalten[i][0]} {spalten[i][1]}", x, round(ist[i], 3), s) for i, x in v.items()]
                art = "schule"
            elif name == "Landkreis gesamt":
                pruef += [("Stellen: Verwaltung und Schulen → Landkreis", f"{spalten[i][0]} {spalten[i][1]}", x, round(haupt[i] + schulen[i], 3), s) for i, x in v.items()]
                for i, x in v.items():
                    if spalten[i][0] == "Arbeitnehmer":
                        dazu("gesamt", "gesamt", "Arbeitnehmer", spalten[i][1], "Soll", x, "Summe gedruckt", s)
                continue
            elif art == "amt" and not name.startswith("davon"):
                for i, x in v.items():
                    haupt[i] += x
            elif art == "schule" and (nr or name == "Gemeinschaftsschulen"):
                for i, x in v.items():
                    schulen[i] += x
            schl = glatt(f"{nr} {name}")
            if name.startswith("davon"):
                schl = f"{ober}, {name}"
            elif art == "amt":
                ober = schl
            for i, x in v.items():
                dazu("bereich", schl, spalten[i][0], spalten[i][1], "Soll", x, "Summe gedruckt" if "gesamt" in name or nr.startswith("E3") else "Detail", s)
    # Teil A Beamte; S. 13 sind Beamte bei Eigenbetrieben und nicht in den 129 Stellen enthalten
    jahre = [(2026, "Soll"), (2025, "Soll"), (2025, "Ist besetzt")]
    for s, eb in ((12, ""), (13, "Beamte bei Eigenbetrieben, nicht in der Gesamtzahl des Stellenplans enthalten")):
        teil = [0.0] * 3
        for l in seiten[s - 1].split("\n"):
            m = re.match(r"^\s*(\S.*?)\s+([AB]\d{1,2})\s+(\d+,\d{3})\s+(\d+,\d{3})\s+(\d+,\d{3})", l)
            su = re.match(r"^\s*insgesamt\s+(\d+,\d{3})\s+(\d+,\d{3})\s+(\d+,\d{3})", l)
            ebene, schl = ("bereich", "Eigenbetriebe") if eb else ("gesamt", "gesamt")
            if m:
                for (j, a), x in zip(jahre, m.groups()[2:]):
                    dazu(ebene, schl, "Beamte", j, a, f(x), "Detail", s, glatt(m.group(1)), m.group(2), eb)
                teil = [a + f(b) for a, b in zip(teil, m.groups()[2:])]
            if su:
                for i, ((j, a), x) in enumerate(zip(jahre, su.groups())):
                    dazu(ebene, schl, "Beamte", j, a, f(x), "Summe gedruckt", s, hinweis=eb)
                    pruef.append(("Stellen: Amtsbezeichnungen → Beamte", f"S. {s} {a} {j}", f(x), round(teil[i], 3), s))
    dazu("gesamt", "gesamt", "Arbeitnehmer", 2025, "Ist besetzt", 735.591, "Summe gedruckt", 23, hinweis="Scan, am Bild gelesen")
    summe, anzahl = 0.0, 0
    for s in (24, 25, 26):
        for l in seiten[s - 1].split("\n"):
            m = re.match(r"^\s*\d{1,3}\s+(\d{6})\s+.*?\s(\d+,\d{3})(?:\s|$)", l)
            if re.match(r"^\s*86\s+363400\s", l):                  # Name und Zahl stehen zwei Zeilen tiefer
                continue
            if "Volljährige, Inobhutnahme" in l:
                m = re.match(r"^.*?()(\d+,\d{3})", l)
            if m:
                w = f(m.group(2))
                dazu("produkt", m.group(1) or "363400", "zusammen", 2026, "Soll", w, "Summe gedruckt", s)
                summe, anzahl = summe + w, anzahl + 1
            elif re.match(r"^\s*\d{1,3}\s+\d{6}\s", l):
                sys.exit(f"Stellen je Produkt nicht lesbar: S. {s} {glatt(l)}")
            elif re.match(r"^\s*Gesamt\s+911,939", l):
                pruef.append(("Stellen: Produkte → Gesamt", f"{anzahl} Produkte 2026", 911.939, round(summe, 3), s))
    return aus, pruef


# ---------------------------------------------------------------- Texte

def abschnitte(seiten, von, bis, muster, quelle, dok, halt=None):
    """Teilt den Text an Überschriften; muster(Zeile) → (Gliederung, Titel) oder None. halt(Seite, Zeile) schaltet Text ab, bis die nächste Überschrift kommt."""
    ab, akt, kapitel = [], None, ""
    for s in range(von, bis + 1):
        L = seiten[s - 1].split("\n")
        for i, l in enumerate(L):
            t = muster(l)
            if t:
                kapitel = t[0] or kapitel
                folge = L[i + 1].strip() if i + 1 < len(L) else ""
                titel = t[1] + (" " + folge if re.search(r"-$|\b(des|der)$", t[1]) or t[1].count("(") > t[1].count(")") or folge.startswith("und Hilfe in anderen") else "")
                akt = dict(gliederung=kapitel, titel=verbinde(titel), z=[], von=s)
                ab.append(akt)
            elif halt and halt(s, l):
                akt = None
            if akt:
                akt["z"].append(l)
                akt["bis"] = s
    aus = []
    for a in ab:
        text = PERSON.sub("[Name entfernt]", fliesstext(a["z"]))
        if text.count("\n"):
            aus.append(dict(quelle=quelle, gliederung=a["gliederung"], titel=a["titel"].rstrip(":"), text=text, dokument_id=dok, pdf_seite=a["von"], pdf_seite_bis=a["bis"]))
    return aus


def lies_texte(vb, hkk, stp, produkte):
    def m_vb(l):
        m = re.match(r"^\s{0,8}((?:I|II|III|IV|V|VI)\.(?:\d\.?)?)\s+([A-ZÄÖÜ][^.]{3,}.*)$", l)
        if m and len(l.strip()) < 90:
            return m.group(1).rstrip("."), m.group(2)
        m = re.match(r"^\s*•\s+(Produkte? \d{6}.*)$", l)
        return ("", m.group(1)) if m else None

    def m_num(l):
        m = re.match(r"^\s{0,6}(\d(?:\.\d)*)\.?\s+([A-ZÄÖÜ][^\d]{4,95})$", l)
        return (m.group(1), m.group(2)) if m else None

    def m_mass(l):
        m = re.match(r"^\s*Konsolidierungsmaßnahme Nr\.:\s+(\S+)", l)
        return (m.group(1), "Maßnahme " + m.group(1)) if m else None

    aus = abschnitte(vb, 4, 83, m_vb, "Vorbericht", VB, lambda s, l: s in (15, 16, 17, 18) or "Amslei" in l)
    aus += abschnitte(stp, 2, 6, m_num, "Vorbericht Stellenplan", STP)
    aus += abschnitte(hkk, 3, 28, m_num, "Konsolidierungskonzept", HKK)
    for a in abschnitte(hkk, 31, 66, m_mass, "Konsolidierungskonzept", HKK, lambda s, l: "Finanzielle Auswirkungen in Euro" in l or "Einzelmaßnahme des Konsolidierungskonzeptes" in l):
        a["text"] = "\n".join(z for z in a["text"].split("\n") if not re.match(r"Verantwortliche Person|\[Name", z))
        m = re.search(r"Bezeichnung der Maßnahme:\s+(.+)", a["text"])
        a["titel"] += ": " + m.group(1) if m else ""
        aus.append(a)
    erste = iter([("Anlage 2", "Anlage 2: Finanzielle Auswirkungen aller Maßnahmen")])
    kopf = lambda l: next(erste, None) if re.match(r"\s*Finanzielle Auswirkungen in Euro", l) else None
    aus += abschnitte(hkk, 67, 71, kopf, "Konsolidierungskonzept", HKK)
    bezug = []
    for i, a in enumerate(aus, 1):
        nummern = []
        if a["quelle"] == "Vorbericht" and a["titel"].startswith("Produkt"):
            nummern = re.findall(r"\b\d{6}\b", a["titel"].replace("336100", "366100"))        # Druckfehler im Vorbericht S. 53
            if "bis" in a["titel"]:
                nummern = [str(n) for n in range(int(nummern[0]), int(nummern[1]) + 1, 100)]
        elif a["titel"].startswith("Maßnahme"):
            zeile = next((z for z in a["text"].split("\n") if z.startswith("Produktbereich")), "")
            nummern = re.findall(r"\b\d{6}\b", zeile)
        nummern = [x for x in nummern if x in produkte]
        for nr in dict.fromkeys(nummern):
            bezug.append((i, nr, thema(nr)))
        kapitel = {"IV.6": "LIQ", "V": "LIQ", "VI": "INV"}.get(a["gliederung"]) or ("INV" if a["gliederung"].startswith("VI.") else "")
        fest = {"Konsolidierungskonzept": "HKK", "Vorbericht Stellenplan": "PERS"}.get(a["quelle"], kapitel if not nummern else "")
        if fest:
            bezug.append((i, "", fest))
    return aus, bezug


# ---------------------------------------------------------------- Ablauf

def main():
    if any(not pfad(d).exists() for d in DOKUMENTE):
        print("hrz: PDF fehlt, daten/ bleibt unverändert")
        return
    sha = {d: hashlib.sha256(pfad(d).read_bytes()).hexdigest() for d in DOKUMENTE}
    skript = b"".join((HIER / n).read_bytes() for n in ("erfassen.py", "festlegungen.py"))
    stand = hashlib.sha256("".join(sha.values()).encode() + skript).hexdigest()
    if "--neu" not in sys.argv and (DATEN / ".stand").exists() and (DATEN / ".stand").read_text().strip() == stand:
        print("hrz: PDFs und Skripte unverändert")
        return
    DATEN.mkdir(exist_ok=True)
    texte = {d: text_seiten(d) for d in DOKUMENTE}
    plan = {d: texte[d] for d in (GESAMT, TP1, TP2, TP3, TP4, TP5)}
    schreibe("dokument", [dict(dokument_id=d, haushaltsjahr=HJ, datei=str(pfad(d)), sha256=sha[d], seiten=len(texte[d]), vollstaendig=1,
                               **{k: v for k, v in e.items() if k not in ("ordner", "datei")}) for d, e in DOKUMENTE.items()])
    schreibe("fassung", [dict(haushaltsjahr=HJ, **f) for f in FASSUNGEN])
    schreibe("satzung", [dict(zip(("haushaltsjahr", "fassung", "merkmal", "wert", "einheit", "wert_text", "dokument_id", "pdf_seite"), (HJ, *z))) for z in SATZUNG])
    schreibe("aufsicht", [dict(zip(("haushaltsjahr", "fassung", "art", "text", "betrag_eur", "frist", "datum", "dokument_id", "pdf_seite"), (HJ, *z))) for z in AUFSICHT])
    schreibe("einwohner", [dict(jahr=2024, stichtag="2024-12-31", anzahl=205484, basis="Zensus 2022", dokument_id=EW, pdf_seite=9)])
    werte, teilplaene, vermerke = lies_plaene(plan)
    schreibe("teilhaushalt", [dict(haushaltsjahr=HJ, th_nr=k, bezeichnung=f"Teilplan {k} {n}", dokument_id=d, pdf_seite=s) for k, (n, d, s) in teilplaene.items()])
    produkte = lies_produkte(plan, {d: k for k, (_, d, _) in teilplaene.items()})
    if {p["produkt_nr"] for p in produkte} != {w[5] for w in werte if w[4] == "produkt"}:
        sys.exit("Produktbeschreibungen und Teilpläne passen nicht zusammen")
    schreibe("produkt", produkte)
    massnahmen = lies_massnahmen(plan)
    schreibe("wert", wert_zeilen(werte, massnahmen))
    schreibe("erlaeuterung", [dict(haushaltsjahr=HJ, fassung=FASSUNG, ebene="massnahme", schluessel=f"{p}/{nr}", jahr=2026, text=f"{m['name']}\n{fliesstext(m['text'])}",
                                   dokument_id=m["dok"], pdf_seite=m["s"]) for (p, nr), m in massnahmen.items() if m["text"]]
             + [dict(haushaltsjahr=HJ, fassung=FASSUNG, ebene=e, schluessel=k, jahr=2026, text=f"Vermerk zum {plan}\n{fliesstext(z)}", dokument_id=d, pdf_seite=s)
                for d, s, plan, e, k, z in vermerke if e != "amt"])
    kenn = []
    for dok, s, ort, p, name, defi, einh, jahr, tag, art, druck, norm, bez, btag, status, grund in KENNZAHLEN:
        if not (dok == STP and s == 22) and re.sub(r"\s+", "", druck) not in re.sub(r"\s+", "", texte[dok][s - 1]):
            sys.exit(f"Kennzahl nicht auf der Seite: {name} {jahr} {druck} ({dok} S. {s})")
        m = re.search(r"\d[\d.]*(?:,\d+)?", druck)
        wert = "" if " bis " in druck else 4 if druck.startswith("vier") else zahl(m.group())
        kenn.append(dict(haushaltsjahr=HJ, fassung=FASSUNG, produkt_nr=p, name_druck=name, definition_druck=defi, einheit=einh, jahr=jahr, stichtag=tag, wertart=art, wert=wert,
                         wert_druck=druck, kennzahl_norm=norm, fundort=ort, kommunale_ebene="Kreis", bezugsgroesse=bez, bezug_stichtag=btag, vergleichsstatus=status,
                         vergleich_begruendung=grund, dokument_id=dok, pdf_seite=s))
    schreibe("kennzahl", kenn)
    stellen, sp = lies_stellen(texte[STP])
    schreibe("stelle", stellen)
    abschn, bezug = lies_texte(texte[VB], texte[HKK], texte[STP], {p["produkt_nr"] for p in produkte})
    schreibe("textabschnitt", [dict(abschnitt_id=i, haushaltsjahr=HJ, fassung=FASSUNG, **a) for i, a in enumerate(abschn, 1)])
    schreibe("textbezug", [dict(abschnitt_id=i, produkt_nr=p, thema=t) for i, p, t in bezug])
    schreibe("zuordnung", [dict(haushaltsjahr=HJ, produkt_nr=p["produkt_nr"], sk_produkt_nr=sk, abgrenzung=a, kommunale_ebene="Kreis", bezugsgroesse="Einwohner gesamt",
                                bezug_stichtag="2024-12-31", vergleichsstatus=st, begruendung=g,
                                ausnahme_pruefung=VERMERK_P if st == "Ausnahme geprüft" else "") for p in produkte for sk, a, st, g in ZUORDNUNG.get(p["produkt_nr"], UNGEPRUEFT)])
    schreibe("luecke", [dict(zip(("haushaltsjahr", "bereich", "bezug", "art", "text", "dokument_id", "pdf_seite"), (HJ, *z))) for z in LUECKEN])
    (pr, erkl), n = eigene_pruefungen(werte, massnahmen), Counter()
    for art, bez, g, b, s in sp:
        if abs(g - b) < 0.0006:
            n[art] += 1
        else:
            pr.append(dict(pruef_art=art, bezug=bez, gedruckt=g, berechnet=b, differenz=round(g - b, 3), ergebnis="Rundung" if abs(g - b) < 0.0025 else "abweichung", dokument_id=STP, pdf_seite=s))
    pr += [dict(pruef_art=a, bezug=f"{k} Prüfungen ohne Abweichung", ergebnis="ok") for a, k in n.items()]
    schreibe("pruefung", pr)
    schreibe("erklaerungen", [dict(zip(("pruef_art", "bezug", "erklaerung"), z)) for z in ERKLAERUNGEN + erkl])
    (DATEN / ".stand").write_text(stand + "\n")


if __name__ == "__main__":
    main()
