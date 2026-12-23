"""Liest den Haushalt 2026 des Landkreises Mansfeld-Südharz aus den PDFs und schreibt daten/*.csv (T39).

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/msh/erfassen.py [--neu]
Danach: python3 -I analysen/vergleichskreise/baue_db.py msh
Ohne Änderung (Exit 0), wenn ein PDF fehlt oder PDFs und Skript seit dem letzten Lauf gleich sind (daten/.stand). --neu erzwingt.
Der Aufbau der Fassungen und alle Eigenheiten der Quelle stehen in README.md in diesem Ordner.
Regel für Nullen: Zeilen, die in allen Spalten 0 drucken, werden weggelassen; Summen und Salden bleiben immer erhalten.
"""
import csv, hashlib, pathlib, re, subprocess, sys
from collections import Counter, defaultdict

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[2]
DATEN = HIER / "daten"
HJ = 2026
sys.path.insert(0, str(HIER))
from festlegungen import (ABWEICHUNG_ERKLAERT, AENDERUNGEN, AUFSICHT, BEZUG, DOKUMENTE, ERKLAERUNGEN, FASSUNGEN, GEDRUCKT_NEU, KENNZAHL_NORM, LUECKEN, NACHTRAG_ORDNER,
                          SATZUNG, THEMEN, UNTERTITEL, VB_KENNZAHLEN, ZUORDNUNG)

HKK, HKK_A = "MSH_HKK2026", "MSH_HKK2026_ANLAGEN"
PLAN, STELLEN, VB, VERF = "MSH_HH2026_T1", "MSH_HH2026_T2", "MSH_HH2026_VB_BEITRITT", "MSH_HH2026_LVWA"
N = r"-?\d{1,3}(?:\.\d{3})*(?:,\d{2})?"
SPALTEN = {n: re.compile(r"^(.*?)\s+(" + r"\s+".join([N] * n) + r")\s*$") for n in (6, 7)}
NUR_ZAHLEN = re.compile(r"^\s*(" + r"\s+".join([N] * 6) + r")\s*$")
PROD = re.compile(r"\b(\d\d\.\d\.\d\.\d\d)\s*$")
ZEILE = re.compile(r"^\s{0,12}(\d\d)\s+(?:(?:[-+=]|\+/-)\s+)?(\S.*)?$")
KONTO = re.compile(r"^\s*(\d{6})\s+(\S.*)$")
JAHRE = [(2024, "Ist"), (2025, "Ansatz"), (2026, "Ansatz"), (2027, "Finanzplanung"), (2028, "Finanzplanung"), (2029, "Finanzplanung"), (2026, "VE")]
SUMMEN = {"Ergebnisplan": {9, 17, 18, 21, 22, 25}, "Finanzplan": {8, 15, 16, 19, 22, 23, 24, 27, 28, 30}, "Investition": {8, 15, 16}}
PERSON = re.compile(r"\b(?:Frau|Herrn?)\s+(?:Dr\.\s+)?[A-ZÄÖÜ][\w-]+(?:\s+[A-ZÄÖÜ][\w-]+)*")


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def nr(druck):
    return druck.replace(".", "")


def glatt(s):
    return re.sub(r"\s+", " ", s).strip()


def pfad(dok):
    d = DOKUMENTE[dok]
    return (pathlib.Path(d["ordner"]) if d["ordner"] == NACHTRAG_ORDNER else ROOT / d["ordner"]) / d["datei"]


def text_seiten(dok):
    aus = subprocess.run(["pdftotext", "-layout", str(pfad(dok)), "-"], check=True, capture_output=True).stdout.decode("utf-8", "replace")
    s = aus.split("\f")
    return s[:-1] if not s[-1].strip() else s


def schreibe(name, zeilen):
    felder = list(dict.fromkeys(k for z in zeilen for k in z))
    if any(re.search(r"\b(Frau|Herrn?) [A-ZÄÖÜ]", str(v)) for z in zeilen for v in z.values()):
        sys.exit(f"{name}: Personenname gefunden, das Repo ist öffentlich")
    with open(DATEN / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, felder, delimiter=";", restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(f"  {name}: {len(zeilen)}")


# ---------------------------------------------------------------- Pläne

def kopf(zeilen):
    t = " ".join(zeilen[:4])
    m = re.search(r"(Teilergebnisplan|Teilfinanzplan|Ergebnisplan|Finanzplan) 2026", t)
    if not m or "B. Planung" in t:                     # Teil B (Einzelmaßnahmen) siehe luecke
        return None
    return m.group(1), next((PROD.search(l).group(1) for l in zeilen[:5] if PROD.search(l)), "")


def lies_plaene(seiten):
    """→ Planzeilen [Seite, Plan, Produkt, Zeile, Konto, Text, gedruckte Werte] und Erläuterungen [Seite, Plan, Produkt, Konto, Kontotext, Text]."""
    werte, erl, fremd = [], [], []
    zeile_akt, investition = {}, set()
    for s, seite in enumerate(seiten, 1):
        L = [l for l in seite.split("\n") if l.strip()]
        k = kopf(L)
        if not k:
            continue
        if re.fullmatch(r"\s*\d{1,4}\s*", L[-1]):
            L = L[:-1]
        start = next((i for i, l in enumerate(L) if re.fullmatch(r"\s*1\s+2\s+3\s+4\s+5\s+6(\s+7)?\s*", l)), None)
        im_text = start is None                        # Folgeseite nur mit Erläuterungen
        if im_text:
            start = next(i for i, l in enumerate(L) if re.match(r"\s*Produkt:?\s", l))
        letzte = konto = None
        for i, l in enumerate(L[start + 1:], start + 1):
            if re.match(r"\s*Erläuterungen zu den Positionen", l):
                im_text, konto = True, None
                continue
            if im_text:
                m = KONTO.match(l)
                if l.strip() == "Sachkonto":
                    continue
                if m and len(l) - len(l.lstrip()) < 6:
                    konto = m.group(1)
                    erl.append([s, k[0], k[1], konto, m.group(2).strip(), ""])
                elif erl and erl[-1][2] == k[1] and erl[-1][1] == k[0]:
                    erl[-1][5] += ("\n" if erl[-1][5] else "") + glatt(l)
                else:
                    erl.append([s, k[0], k[1], "", "", glatt(l)])
                continue
            m = SPALTEN[7 if k[0] == "Teilfinanzplan" else 6].match(l)
            if not m and NUR_ZAHLEN.match(l) and k == ("Teilergebnisplan", "57.3.1.03"):
                m = SPALTEN[6].match("19 außerordentliche Erträge " + l)      # S. 747: Zeilenkopf fehlt im Druck
            if m:
                mk, mz, v = KONTO.match(m.group(1)), ZEILE.match(m.group(1)), m.group(2).split()
                plan = {"Teilergebnisplan": "Ergebnisplan", "Teilfinanzplan": "Investition" if k in investition else "Finanzplan"}.get(k[0], k[0])
                if mz and not mk:
                    zeile_akt[k] = int(mz.group(1))
                    letzte = [s, plan, k[1], zeile_akt[k], "", (mz.group(2) or "").strip(), v]
                    if k[0] == "Teilfinanzplan" and zeile_akt[k] == 16:
                        investition.add(k)             # nach Zeile 16 beginnt der Investitionsteil mit eigener Zählung
                elif mk:
                    letzte = [s, plan, k[1], zeile_akt.get(k), mk.group(1), mk.group(2).strip(), v]
                else:
                    letzte = None
                    if any(zahl(x) for x in v) and not re.match(r"\s*[12]\s?\. ", l):
                        fremd.append((s, glatt(l)))
                    continue
                werte.append(letzte)
            elif letzte and not re.search(r"\d[\d.]{4,}", l) and glatt(l) not in ("Auszahlungen", "Einzahlungen") and "Nachrichtlich" not in l:
                letzte[5] += " " + glatt(l)
            else:
                letzte = None
    return werte, erl, fremd


def wert_zeilen(werte):
    aus = []
    for s, plan, p, z, konto, text, v in werte:
        if not any(zahl(x) for x in v) and (konto or z not in SUMMEN[plan]):
            continue
        text = re.sub(r" (Nachrichtlich|\+/- Entnahme).*", "", text)
        for (jahr, art), d in zip(JAHRE, v):
            if art == "VE" and not zahl(d):
                continue
            aus.append(dict(haushaltsjahr=HJ, fassung="Planband", plan=plan, ebene="produkt" if p else "gesamt", schluessel=nr(p) or "gesamt",
                            zeile_nr=z, sachkonto=konto, bezeichnung=text, jahr=jahr, wertart=art, betrag_eur=f"{zahl(d):.2f}".removesuffix(".00"),
                            betrag_druck=d, vorlaeufig=1 if art == "Ist" else 0, herkunft="gedruckt", dokument_id=PLAN, pdf_seite=s))
    for plan, z, konto, text, betrag, druck, seite in GEDRUCKT_NEU:
        aus.append(dict(haushaltsjahr=HJ, fassung="Neufassung", plan=plan, ebene="gesamt", schluessel="gesamt", zeile_nr=z, sachkonto=konto,
                        bezeichnung=text, jahr=2026, wertart="Ansatz", betrag_eur=betrag, betrag_druck=druck or "nicht gedruckt", vorlaeufig=0,
                        herkunft="gedruckt" if druck else "berechnet", dokument_id=VB, pdf_seite=seite))
    return aus


def eigene_pruefungen(werte, vb):
    """Produkte → Gesamtplan (dazwischen ist kein Teilhaushalt gedruckt) und Personalaufwand je Produktbereich gegen Vorbericht S. 38."""
    aus, gesamt, summe, bereich = [], {}, defaultdict(float), defaultdict(float)
    inv = {17: (1, 5, 6, 7), 18: (2, 3, 4), 20: (10, 11, 12, 13, 14), 21: (9,)}      # Finanzplan-Zeile ← Zeilen des Investitionsteils
    for s, plan, p, z, konto, _, v in werte:
        if konto:
            continue
        for (jahr, art), d in zip(JAHRE[:6], v):
            if not p:
                gesamt[(plan, z, jahr)] = (zahl(d), s)
                continue
            if plan == "Investition":
                for ziel, teile in inv.items():
                    if z in teile:
                        summe[("Finanzplan", ziel, jahr)] += zahl(d)
            else:
                summe[(plan, z, jahr)] += zahl(d)
            if plan == "Ergebnisplan" and z == 10 and jahr == 2026:
                bereich[p[:2]] += zahl(d)
    n = Counter()

    def melde(art, bezug, g, b, dok, seite):
        d = round(g - b, 2)
        n[(art, abs(d) < 0.005)] += 1
        if abs(d) >= 0.005:
            aus.append(dict(pruef_art=art, bezug=bezug, gedruckt=g, berechnet=round(b, 2), differenz=d, ergebnis="abweichung", dokument_id=dok, pdf_seite=seite))

    for (plan, z, jahr), (g, s) in gesamt.items():
        if (plan, z, jahr) in summe:
            melde("Produkte → Gesamtplan", f"Planband {plan} Z. {z} {jahr}", g, summe[(plan, z, jahr)], PLAN, s)
    for l in vb[37].split("\n"):
        m = re.match(r"^\s*(\d\d) \D.*?((?:\s+-?[\d.]+){7})\s*$", l)
        if m:
            melde("Personalaufwand je Produktbereich", f"Bereich {m.group(1)} 2026", zahl(m.group(2).split()[5]), bereich[m.group(1)], VB, 38)
    for (art, ok), k in sorted(n.items()):
        if ok:
            aus.append(dict(pruef_art=art, bezug=f"{k} Prüfungen ohne Abweichung", ergebnis="ok"))
    return aus


# ---------------------------------------------------------------- Produktbuch und Kennzahlen

FELDER = {"verantwortlich": "zustaendig", "Beschreibung": "beschreibung", "Auftragsgrundlage": "auftragsgrundlage", "Zielgruppe": "zielgruppe",
          "Ziele": "ziele", "Leistung": "leistungen", "Erläuterungen und Hinweise": "erlaeuterung"}


def ohne_person(t, seite):
    if PERSON.search(t):
        t = PERSON.sub("[Name entfernt]", t)
        print(f"  Personenname entfernt, S. {seite}")
    return t


def lies_produktbuch(seiten):
    prod, kenn, luecken, zeile = {}, [], [], re.compile(r"^(\d{8})\s+(.*?)\s+((?:(?:-|[\d.]+(?:,\d+)?)\s+){5}(?:-|[\d.]+(?:,\d+)?))\s*$")
    for s in range(117, 341):
        L = [l for l in seiten[s - 1].split("\n") if l.strip()]
        kopf_i = next((i for i, l in enumerate(L[:9]) if re.match(r"\s*Produkt\s+\d\d\.\d\.\d\.\d\d\s+\S", l)), None)
        if kopf_i is None:
            continue
        if re.fullmatch(r"\s*\d{1,4}\s*", L[-1]):
            L = L[:-1]
        druck, name = re.match(r"\s*Produkt\s+(\S+)\s+(\S.*)", L[kopf_i]).groups()
        p = prod.get(druck)
        if p is None:
            p = prod[druck] = dict(druck=druck, name=glatt(name), seite=s, texte=defaultdict(list))
            feld = "name"
        p["bis"] = s
        neu = "seite" in p and p["seite"] == s
        feld = "name" if neu else p.get("feld")
        for l in L[kopf_i + 1:]:
            t = glatt(l)
            if t in FELDER:
                feld = FELDER[t]
            elif re.match(r"Art der Aufgabe:", t):
                p["art"], feld = t.split(":", 1)[1].strip(), None
            elif re.match(r"(Produktart|Aufgabenschlüssel):", t):
                feld = None
            elif re.match(r"Kennzahl\s+Bezeichnung", t):
                feld = "kennzahl"
            elif feld == "kennzahl":
                m = zeile.match(l)
                if m:
                    kenn.append(dict(p=druck, s=s, nr=m.group(1), name=m.group(2), v=m.group(3).split()))
                elif re.match(r"\d{8}\s", l):
                    kenn.append(dict(p=druck, s=s, nr=l[:8], name=glatt(re.sub(r"\*+", "", l[8:])), v=[]))
                elif not re.fullmatch(r"[\s\d*]+", l):
                    kenn[-1]["name"] += " " + t
            elif feld == "name":
                if s == p["seite"]:
                    p["name"] += " " + t
            elif feld:
                p["texte"][feld].append(ohne_person(t, s) if feld != "zustaendig" else t)
        p["feld"] = feld
    produkte = []
    for d, p in prod.items():
        tx = {f: "\n".join(z) for f, z in p["texte"].items()}
        amt = re.split(r",?\s*(?:Frau|Herrn?)\s", glatt(tx.pop("zustaendig", "")))[0]
        amt = re.sub(r"^(?:kommissarische?r?\s+|stellv\w*\.?\s+|amt\.?\s+)?Leiter(?:in)?\s+", "", amt.split(",", 1)[1].strip()) if "," in amt else ""
        produkte.append(dict(haushaltsjahr=HJ, produkt_nr=nr(d), produkt_nr_druck=d, bezeichnung=re.sub(r"- (?=[a-zä])", "", p["name"]), th_nr=d[:2],
                             thema=thema(d), zustaendig=amt, rechtsbindung_druck=p.get("art", ""), **{f: tx.get(f, "") for f in list(FELDER.values())[1:]},
                             dokument_id=PLAN, pdf_seite=p["seite"], pdf_seite_bis=p["bis"]))
    zeilen = []
    for k in kenn:
        name = re.sub(r"(?<=[a-zä])- (?=[a-zä])", "", glatt(k["name"]))
        if not k["v"]:
            luecken.append(dict(haushaltsjahr=HJ, bereich="kennzahl", bezug=f"{nr(k['p'])} Kennzahl {k['nr']}", art="nicht lesbar",
                                text=f"{name}: Werte im Druck durch Sternchen ersetzt", dokument_id=PLAN, pdf_seite=k["s"]))
            continue
        for (jahr, art), d in zip(JAHRE[:6], k["v"]):
            if d == "-":
                continue                               # im Druck ausdrücklich ohne Wert
            zeilen.append(kennzahl(nr(k["p"]), f"{k['nr']} {name}", "", einheit(name), jahr, "Ist" if art == "Ist" else "Plan", zahl(d), d,
                                   KENNZAHL_NORM.get(k["nr"], ""), "Produktblatt", *bezug(name), PLAN, k["s"]))
    return produkte, zeilen, luecken


def einheit(name):
    if re.search(r"in %|[Pp]rozent|[Qq]uote|^Anteil", name):
        return "%"
    if re.search(r"Zinssatz", name):
        return "%"
    if re.search(r"Kalendertagen", name):
        return "Tage"
    if re.search(r"^(Kosten|Aufwendungen|Bewirtschaftungskosten|Durchschnittliche monatliche)", name):
        return "EUR/Monat" if "monatliche" in name else "EUR"
    return "Anzahl" if re.search(r"^(Offene |Erteilte |sonstige )?(Anzahl|gerichtsanhängige|Anzeigen|Neu- und)|^Schülerbelegung", name) else "im Plan nicht angegeben"


def bezug(name):
    """Bezugsgröße laut Bezeichnung. Der Plan nennt zu keiner Produktkennzahl Definition oder Stichtag, daher bleiben alle gesperrt."""
    b = ("Einwohner 0–18" if "Bevölkerung von 0-18" in name else "Einwohner gesamt" if "Einwohner" in name else "Einwohner, Altersgruppe im Plan nicht genannt"
         if re.search(r"[Dd]ichte", name) else "Kinder 0 Jahre bis Versetzung in 7. Schuljahr" if "7. Schuljahr" in name else "keine")
    return b, "", "gesperrt", "Plan nennt weder Definition noch Stichtag der Kennzahl; vor einem Vergleich beim Kreis klären"


def kennzahl(p, name, definition, einh, jahr, art, wert, druck, norm, fundort, bez, stichtag, status, grund, dok, seite):
    if jahr != 2026:
        status, grund = "gesperrt", "Nur 2026 ist Vergleichsjahr (Regel 3)"
    return dict(haushaltsjahr=HJ, fassung="Neufassung" if dok == VB else "Planband", produkt_nr=p, name_druck=name, definition_druck=definition,
                einheit=einh, jahr=jahr, wertart=art, wert=wert, wert_druck=druck, kennzahl_norm=norm, fundort=fundort, kommunale_ebene="Kreis",
                bezugsgroesse=bez, bezug_stichtag=stichtag, vergleichsstatus=status, vergleich_begruendung=grund, dokument_id=dok, pdf_seite=seite)


def thema(druck):
    return next((t for vorn, t in THEMEN if druck.startswith(vorn)), "SONST")


# ---------------------------------------------------------------- Stellenplan

def lies_stellen(seiten):
    Z = r"\d+(?:,\d+)?"
    summe = re.compile(rf"^\s{{30,}}({Z})\s+({Z})\s+({Z})\s*$")
    detail = re.compile(rf"^\s*(\S.*?)\s{{2,}}((?:[ABSE]\s?)?\d{{1,2}}\s?[a-c]?(?:\s?[mg]\.?D\.?)?)\s+({Z})\s+({Z})\s+({Z})(?:\s.*)?$")
    ohne_name = re.compile(rf"^\s*((?:[ABSE]\s?)?\d{{1,2}}\s?[a-c]?\s+)?({Z})\s+({Z})\s+({Z})(?:\s.*)?$")
    f = lambda x: float(x.replace(",", "."))
    zeilen, pruef = [], []

    def dazu(ebene, schl, gruppe, funktion, bew, werte, typ, seite, hinweis=""):
        for (jahr, art, tag), a in zip(((2026, "Soll", ""), (2025, "Soll", ""), (2025, "Ist besetzt", "2025-06-30")), werte):
            zeilen.append(dict(haushaltsjahr=HJ, fassung="Planband", ebene=ebene, schluessel=schl, gruppe=gruppe, funktion=funktion, bewertung=bew, jahr=jahr,
                               stellenart=art, stichtag=tag, anzahl=round(a, 4), zeilentyp=typ, hinweis=hinweis, dokument_id=STELLEN, pdf_seite=seite))

    # Stellenübersicht je Produkt: Einzelstellen zusammengezählt nach Funktion und Bewertung, dazu die gedruckte Produktsumme
    akt, offen, vorher, gesamt = None, defaultdict(lambda: [0.0, 0.0, 0.0, 0, 0]), "", [0.0] * 3
    for s in range(19, 61):
        for l in seiten[s - 1].split("\n"):
            m = re.match(r"^\s{0,4}(\d\d\.\d\.\d\.\d\d)(?:\.\d\d)?\s+\S", l)
            if m:
                akt, vorher = nr(m.group(1)), ""
                continue
            if "Summe Landkreis" in l:
                v = [f(x) for x in re.findall(r"\d+,\d+", l)]
                dazu("gesamt", "gesamt", "zusammen", "", "", v, "Summe gedruckt", s, "ohne 1,0 Stelle im Sondervermögen Eigenbetrieb Abfallwirtschaft")
                pruef.append(("Stellen: Produkte → Gesamt", "Summe Landkreis Soll 2026", v[0], gesamt[0], s))
                continue
            m, mz = detail.match(l), summe.match(l)
            einzeln = mz and s == 59 and akt == "561101" and [f(x) for x in mz.groups()] == [1, 1, 1]        # SB Haushalt: Zahlen eine Zeile zu hoch
            if mz and not einzeln:
                v = [f(x) for x in mz.groups()]
                teile = [sum(o[i] for o in offen.values()) for i in range(3)]
                for (fu, be), o in offen.items():
                    dazu("produkt", akt, "Beamte" if be[:1] in "AB" and be else "Arbeitnehmer" if be else "Sonstige", fu, be, o[:3], "Detail", o[3],
                         f"Summe aus {o[4]} Einzelzeilen im Druck (gleiche Funktion und Bewertung)" if o[4] > 1 else "")
                dazu("produkt", akt, "zusammen", "", "", v, "Summe gedruckt", s)
                for i, was in enumerate(("Soll 2026", "Soll 2025", "besetzt 30.06.2025")):
                    pruef.append(("Stellen: Einzelstellen → Produkt", f"{akt} {was}", v[i], round(teile[i], 4), s))
                gesamt = [a + b for a, b in zip(gesamt, v)]
                offen.clear()
                continue
            mo = None if m else ohne_name.match(l)
            if m:
                fu, be, v = glatt(m.group(1)), m.group(2).replace(" ", ""), m.groups()[2:5]
            elif (mo or einzeln) and akt:
                fu, be = "Funktion im Druck versetzt", (mo.group(1) or "").replace(" ", "") if mo else ""
                v = mo.groups()[1:4] if mo else mz.groups()
            else:
                continue
            o = offen[(fu, be)]
            for i in range(3):
                o[i] += f(v[i])
            o[3] = o[3] or s
            o[4] += 1
    # Teil B Arbeitnehmer nach Funktion und Teil A Beamte nach Amt
    summen = {"Beamte": [0.0] * 3, "Arbeitnehmer": [0.0] * 3}
    for s in range(10, 19):
        for l in seiten[s - 1].split("\n"):
            m = detail.match(l)
            if m:
                v = [f(x) for x in m.groups()[2:5]]
                dazu("gesamt", "gesamt", "Arbeitnehmer", glatt(m.group(1)), m.group(2).replace(" ", ""), v, "Detail", s)
                summen["Arbeitnehmer"] = [a + b for a, b in zip(summen["Arbeitnehmer"], v)]
            m = re.match(rf"^\s*Summe\s+({Z})\s+({Z})\s+({Z})\s*$", l)
            if m:
                v = [f(x) for x in m.groups()]
                dazu("gesamt", "gesamt", "Arbeitnehmer", "", "", v, "Summe gedruckt", s)
                pruef += [("Stellen: Funktionen → Arbeitnehmer", w, v[i], round(summen["Arbeitnehmer"][i], 4), s) for i, w in enumerate(("Soll 2026", "Soll 2025", "besetzt 30.06.2025"))]
    for s in (7, 8, 9):
        for l in seiten[s - 1].split("\nII.")[0].split("\n"):
            m = re.match(rf"^\s*\d+\s+(\S.*?)\s{{2,}}([AB]\s?\d+)\s+({Z})\s+(?:0\s+)?({Z})\s+({Z})(?:\s.*)?$", l)
            if m:
                v = [f(x) for x in m.groups()[2:5]]
                dazu("gesamt", "gesamt", "Beamte", glatt(m.group(1)), m.group(2).replace(" ", ""), v, "Detail", s)
                summen["Beamte"] = [a + b for a, b in zip(summen["Beamte"], v)]
    dazu("gesamt", "gesamt", "Beamte", "", "", [143, 143, 135.1], "Summe gedruckt", 9, "Kernverwaltung; dazu 1,0 im Sondervermögen Eigenbetrieb Abfallwirtschaft")
    pruef += [("Stellen: Ämter → Beamte", w, [143, 143, 135.1][i], round(summen["Beamte"][i], 4), 9) for i, w in enumerate(("Soll 2026", "Soll 2025", "besetzt 30.06.2025"))]
    return zeilen, pruef


# ---------------------------------------------------------------- Vorbericht und Verfügung

def lies_vorbericht(seiten):
    """Abschnitte nach Gliederung; darunter Zwischentitel, denen im Druck der Ansatz 2026 folgt."""
    haupt = re.compile(r"^\s{0,12}((?:[IVX]+\.|\d(?:\.\d)*\.?))\s+([A-ZÄÖÜ][^.]{3,90}(?:ff\.)?)$")
    ab, akt, romisch = [], None, ""
    for s in range(2, len(seiten) + 1):
        L = [l for l in seiten[s - 1].split("\n") if l.strip()]
        for i, l in enumerate(L):
            t = glatt(l)
            if t == "Vorbericht zum Haushaltsplan 2026" or re.fullmatch(r"Seite \d+ von 74", t):
                continue
            m, folge = haupt.match(l), L[i + 1] if i + 1 < len(L) else ""
            titel = None
            if t == "Präambel":
                titel = ("", t)
            elif m and not re.search(r"\d{2}\.\d{3}|Schulstandorte", l) and (m.group(1), glatt(m.group(2))) in UNTERTITEL["haupt"]:
                g = m.group(1)
                if g[0] in "IVX":
                    romisch = g
                titel = (g if g[0] in "IVX" else f"{romisch}{g}", glatt(m.group(2)))
            elif re.match(r"\s*(Haushaltsansatz|Ansatz) 2026\b", folge) and not re.search(r"\d{3}", t):
                titel = (akt["gliederung"], t)
            elif t in UNTERTITEL["zwischen"]:
                titel = (akt["gliederung"], t)
            if titel:
                akt = dict(gliederung=titel[0], titel=titel[1], z=[], von=s)
                ab.append(akt)
            if akt:
                akt["z"].append(re.sub(r"\s{3,}", "  ", l.strip()))
                akt["bis"] = s
    return [dict(quelle="Vorbericht", gliederung=a["gliederung"], titel=a["titel"], text=ohne_person("\n".join(a["z"]), a["von"]), dokument_id=VB,
                 pdf_seite=a["von"], pdf_seite_bis=a["bis"]) for a in ab if len(a["z"]) > 1]


def lies_verfuegung(seiten):
    ab, akt = [], None
    for s in range(2, 15):
        for l in seiten[s - 1].split("\n"):
            t = glatt(l)
            if not t or re.fullmatch(r"Seite \d+/14", t):
                continue
            if t == "Im Auftrag":
                akt = None
            for start, titel in UNTERTITEL["verfuegung"]:
                if (s, t) == start:
                    akt = dict(titel=titel, z=[], von=s)
                    ab.append(akt)
            if akt:
                akt["z"].append(t)
                akt["bis"] = s
    return [dict(quelle="Genehmigung", gliederung="", titel=a["titel"], text="\n".join(a["z"]), dokument_id=VERF, pdf_seite=a["von"], pdf_seite_bis=a["bis"]) for a in ab]


def lies_konzept(seiten, anlagen):
    """Konsolidierungskonzept: Text nach Gliederung, Anlagen seitenweise (je Seite eine Maßnahme). „Verantwortliche Person“ entfällt."""
    ab, zeile = [], lambda l: re.sub(r"\s{3,}", "  ", l.strip())
    for s in range(3, len(seiten) + 1):                # S. 1–2: Titel und Inhalt
        for l in seiten[s - 1].split("\n"):
            t = glatt(l)
            if not t or re.fullmatch(r"(Seite )?\d+( von \d+)?", t):
                continue
            if t in UNTERTITEL["hkk"] and t not in {a["druck"] for a in ab}:
                g, titel = t.split(" ", 1)
                ab.append(dict(druck=t, gliederung=g, titel=titel, z=[], von=s, dok=HKK))
            if ab:
                ab[-1]["z"].append(zeile(l))
                ab[-1]["bis"] = s
    fehlt = set(UNTERTITEL["hkk"]) - {a["druck"] for a in ab}
    if fehlt:
        sys.exit(f"Konsolidierungskonzept: Überschrift nicht gefunden: {fehlt}")
    for s in range(3, len(anlagen) + 1):               # S. 1–2: Rechnung bis 2034, siehe luecke
        L = [l for l in anlagen[s - 1].split("\n") if l.strip() and "Verantwortliche Person" not in l]
        if not L:
            continue
        nummer = next((m.group(1).replace(" ", "") for l in L for m in [re.search(r"Einzelmaßnahme des Konsolidierungskonzeptes - (\d+/ ?\d+)", l)] if m), "")
        name = next((glatt(l.split(":", 1)[1]) for l in L if l.startswith("Bezeichnung der Maßnahme:")), "")
        titel = f"Einzelmaßnahme {nummer}: {name}" if nummer else "Übersicht über die geplanten Maßnahmen" if s == 3 else "Maßnahmen mit indirektem Haushaltsbezug"
        ab.append(dict(gliederung=f"Anlage {1 if s == 3 else 2 if nummer else 3}", titel=titel, z=[zeile(l) for l in L], von=s, bis=s, dok=HKK_A))
    return [dict(quelle="Konsolidierungskonzept", gliederung=a["gliederung"], titel=a["titel"], text=ohne_person("\n".join(a["z"]), a["von"]), dokument_id=a["dok"],
                 pdf_seite=a["von"], pdf_seite_bis=a["bis"]) for a in ab if len(a["z"]) > 1]


# ---------------------------------------------------------------- Ablauf

def main():
    if any(not pfad(d).exists() for d in DOKUMENTE):
        print("msh: PDF fehlt, daten/ bleibt unverändert")
        return
    sha = {d: hashlib.sha256(pfad(d).read_bytes()).hexdigest() for d in DOKUMENTE}
    skript = b"".join((HIER / n).read_bytes() for n in ("erfassen.py", "festlegungen.py"))
    stand = hashlib.sha256(("".join(sha.values())).encode() + skript).hexdigest()
    if "--neu" not in sys.argv and (DATEN / ".stand").exists() and (DATEN / ".stand").read_text().strip() == stand:
        print("msh: PDFs und Skript unverändert")
        return
    DATEN.mkdir(exist_ok=True)
    s1, s2, vb, vf = (text_seiten(d) for d in (PLAN, STELLEN, VB, VERF))
    anzahl = {PLAN: len(s1), STELLEN: len(s2), VB: len(vb), VERF: len(vf)}
    schreibe("dokument", [dict(dokument_id=d, haushaltsjahr=HJ, datei=(e["ordner"] + "/" + e["datei"]), sha256=sha[d],
                               seiten=anzahl.get(d) or len(text_seiten(d)), **{k: v for k, v in e.items() if k not in ("ordner", "datei")}) for d, e in DOKUMENTE.items()])
    schreibe("fassung", [dict(haushaltsjahr=HJ, **f) for f in FASSUNGEN])
    schreibe("satzung", [dict(zip(("haushaltsjahr", "fassung", "merkmal", "wert", "einheit", "wert_text", "dokument_id", "pdf_seite"), (HJ, *z))) for z in SATZUNG])
    schreibe("aufsicht", [dict(zip(("haushaltsjahr", "fassung", "art", "text", "betrag_eur", "frist", "datum", "dokument_id", "pdf_seite"), (HJ, *z))) for z in AUFSICHT])
    schreibe("einwohner", [dict(jahr=2024, stichtag="2024-12-31", anzahl=129029, basis="Zensus 2022", dokument_id="STALA_6A102_2024_12", pdf_seite=9)])

    werte, erl, fremd = lies_plaene(s1)
    if fremd:
        sys.exit(f"Planzeilen ohne Kennung: {fremd[:10]}")
    produkte, kennz, luecken = lies_produktbuch(s1)
    im_buch = {p["produkt_nr_druck"] for p in produkte}
    for d in sorted({w[2] for w in werte if w[2]} - im_buch):
        s, name = next((i, m.group(1)) for i, t in enumerate(s1, 1) for m in [re.search(rf"^\s*Produkt:?\s+{re.escape(d)}\s+(\S.*)$", t, re.M)] if m)
        produkte.append(dict(haushaltsjahr=HJ, produkt_nr=nr(d), produkt_nr_druck=d, bezeichnung=glatt(name), th_nr=d[:2], thema=thema(d), dokument_id=PLAN, pdf_seite=s, pdf_seite_bis=s))
        luecken.append(dict(haushaltsjahr=HJ, bereich="produkt", bezug=nr(d), art="nicht im Dokument", text="Produkt hat Planwerte, aber kein Produktblatt", dokument_id=PLAN, pdf_seite=s))
    for d in sorted(im_buch - {w[2] for w in werte}):
        luecken.append(dict(haushaltsjahr=HJ, bereich="wert", bezug=nr(d), art="nicht im Dokument", text="Produktblatt ohne Teilergebnis- und Teilfinanzplan", dokument_id=PLAN,
                            pdf_seite=next(p["pdf_seite"] for p in produkte if p["produkt_nr_druck"] == d)))
    produkte.sort(key=lambda p: p["produkt_nr"])
    bereiche = {}
    for p in produkte:
        t = s1[p["pdf_seite"] - 1]
        bereiche.setdefault(p["th_nr"], (glatt(re.search(r"Produktbereich:?\s+\d\d\s+(\S.*)", t).group(1)), p["pdf_seite"]))
    schreibe("teilhaushalt", [dict(haushaltsjahr=HJ, th_nr=k, bezeichnung=f"Produktbereich {v[0]}", dokument_id=PLAN, pdf_seite=v[1]) for k, v in sorted(bereiche.items())])
    schreibe("produkt", produkte)
    schreibe("wert", wert_zeilen(werte))
    schreibe("aenderung", [dict(zip(("haushaltsjahr", "fassung", "plan", "produkt_nr", "zeile_nr", "sachkonto", "bezeichnung", "massnahme_nr", "jahr", "wertart", "alt_eur",
                                     "differenz_eur", "neu_eur", "begruendung", "dokument_id", "pdf_seite"),
                                    (HJ, "Neufassung", a[0], a[1], a[2], a[3], a[4], "", 2026, "Ansatz", a[5], a[6] - (a[5] or 0), a[6], a[7], VB, a[8]))) for a in AENDERUNGEN])
    zl = {(w[1], w[2], w[4]): w[3] for w in werte if w[4]}
    eintraege = []
    for s, plan, p, konto, ktext, text in erl:
        arten = {"Teilergebnisplan": ("Ergebnisplan",), "Teilfinanzplan": ("Investition", "Finanzplan")}.get(plan, (plan,))
        if ktext or text:
            eintraege.append(dict(haushaltsjahr=HJ, fassung="Planband", ebene="produkt" if p else "gesamt", schluessel=nr(p) or "gesamt",
                                  zeile_nr=next((zl[(a, p, konto)] for a in arten if (a, p, konto) in zl), ""), jahr=2026,
                                  text=ohne_person(f"{plan} {konto} {ktext}".strip() + "\n" + text, s), dokument_id=PLAN, pdf_seite=s))
    schreibe("erlaeuterung", eintraege)
    for z in VB_KENNZAHLEN:
        kennz.append(kennzahl("", *z[:-1], VB, z[-1]))
    schreibe("kennzahl", kennz)
    stellen, sp = lies_stellen(s2)
    schreibe("stelle", stellen)
    texte = lies_vorbericht(vb) + lies_verfuegung(vf) + lies_konzept(text_seiten(HKK), text_seiten(HKK_A))
    schreibe("textabschnitt", [dict(abschnitt_id=i, haushaltsjahr=HJ, fassung="Neufassung", **t) for i, t in enumerate(texte, 1)])
    schreibe("textbezug", [dict(abschnitt_id=i, produkt_nr="", thema=th) for i, t in enumerate(texte, 1) for muster, th in UNTERTITEL["themen"] if re.search(muster, t["titel"])])
    zu = []
    for p in produkte:
        eintrag = ZUORDNUNG.get(p["produkt_nr"])
        for sk, abgr, status, grund, *vermerk in eintrag or [("", "ungeprüft", "gesperrt", "Abgrenzung zum Saalekreis noch nicht geprüft (kein Vorrangthema)")]:
            zu.append(dict(haushaltsjahr=HJ, produkt_nr=p["produkt_nr"], sk_produkt_nr=sk, abgrenzung=abgr, kommunale_ebene="Kreis", bezugsgroesse=BEZUG.get(p["produkt_nr"], "Einwohner gesamt"),
                           bezug_stichtag="2024-12-31", vergleichsstatus=status, begruendung=grund, ausnahme_pruefung=vermerk[0] if vermerk else ""))
    schreibe("zuordnung", zu)
    schreibe("luecke", luecken + [dict(zip(("haushaltsjahr", "bereich", "bezug", "art", "text", "dokument_id", "pdf_seite"), (HJ, *z))) for z in LUECKEN])
    pr, n = eigene_pruefungen(werte, vb), Counter()
    for art, bez, g, b, s in sp:
        d = round(g - b, 4)
        n[(art, abs(d) < 0.006)] += 1
        if abs(d) >= 0.006:
            pr.append(dict(pruef_art=art, bezug=bez, gedruckt=g, berechnet=b, differenz=d, ergebnis="abweichung", dokument_id=STELLEN, pdf_seite=s))
    pr += [dict(pruef_art=a, bezug=f"{k} Prüfungen ohne Abweichung", ergebnis="ok") for (a, ok), k in sorted(n.items()) if ok]
    for z in pr:
        grund = next((g for art, muster, g in ABWEICHUNG_ERKLAERT if art == z["pruef_art"] and re.search(muster, z["bezug"])), None)
        if z["ergebnis"] == "abweichung" and grund:
            z.update(ergebnis="erklärt", erklaerung=grund)
    schreibe("pruefung", pr)
    schreibe("erklaerungen", [dict(zip(("pruef_art", "bezug", "erklaerung"), z)) for z in ERKLAERUNGEN])
    offen = [z for z in pr if z["ergebnis"] == "abweichung"]
    for z in offen:
        print("   !!", z["pruef_art"], z["bezug"], z["gedruckt"], z["berechnet"])
    if offen:
        sys.exit(1)
    (DATEN / ".stand").write_text(stand + "\n")


if __name__ == "__main__":
    main()
