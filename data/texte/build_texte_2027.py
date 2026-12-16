"""Verwaltungstexte HH 2027 systematisch erfassen -> data/texte/texte_2027.jsonl

Quellen (alle HH2027_T1 = raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf, Seitentext aus db/haushalt.sqlite, Tabelle seite):
  - Budgetierungsrichtlinie S. 11-14
  - Vorbericht S. 19-94 (zerlegt nach Gliederung, je Abschnitt und Seite eine Zeile)
  - Einleitungsseiten der Teilhaushalte (Budget 1-10, Produktgruppen-/Produktlisten)
  - Produkttexte: Export data/hh2027/produktinfo.jsonl (= DB textabschnitt 'Produktinfo'),
    ergänzt um 'Erläuterung(en)'-Blöcke auf Produktseiten, die dort fehlen.
Schema identisch für alle Jahre (siehe data/texte/README_2027.md). Text wörtlich (nur Seitenzahl-Kopfzeile entfernt).

Aufruf: python3 -I data/texte/build_texte_2027.py   (aus dem Repo-Root)
"""
import csv, json, pathlib, re, sqlite3
import pdfplumber

ROOT = pathlib.Path(__file__).resolve().parents[2]
JAHR = 2027
DOK = "HH2027_T1"
PDF = "2027_Vorlage_HH-Plan_Teil-I.pdf"
DOKART = "Entwurf"   # Beschlussvorlage BV 062/2026, Vorbericht "zum Haushaltsplanentwurf"
OUT = ROOT / "data" / "texte" / "texte_2027.jsonl"

db = sqlite3.connect(ROOT / "db" / "haushalt.sqlite")
SEITE = {s: t for s, t in db.execute("select seite, text from seite where dokument_id=? and verfahren='pdfplumber'", (DOK,))}
if not SEITE:
    SEITE = {s: t for s, t in db.execute("select seite, text from seite where dokument_id=?", (DOK,))}

AMT = {}   # Berechtigungsbudget -> Bezeichnung (S. 15)
for r in csv.DictReader(open(ROOT / "data/hh2027/aemter.csv", encoding="utf-8")):
    AMT[r["budget_kz"]] = r["bezeichnung"]
PROD = {}  # produkt_nr -> (bezeichnung, th)
for nr, bez, th in db.execute("select produkt_nr, bezeichnung, budget_kz from produkt where haushaltsjahr=?", (JAHR,)):
    PROD[nr] = (bez, th)
PROD_AMT = {}  # produkt_nr -> [Berechtigungsbudgets]
for r in csv.DictReader(open(ROOT / "data/hh2027/amt_produkt.csv", encoding="utf-8")):
    PROD_AMT.setdefault(r["produkt_nr"], [])
    if r["budget_kz"] not in PROD_AMT[r["produkt_nr"]]:
        PROD_AMT[r["produkt_nr"]].append(r["budget_kz"])

rows = []


def row(seite, ebene, abschnitt, ueberschrift, text, th=None, budget=None, amt=None, produkt_nr=None):
    text = text.strip("\n")
    if not text.strip():
        return
    rows.append({"jahr": JAHR, "dokument": DOKART, "quelle_pdf": PDF, "seite": seite, "ebene": ebene,
                 "th": th, "budget": budget, "amt": amt, "produkt_nr": produkt_nr,
                 "produkt_name": PROD.get(produkt_nr, (None,))[0] if produkt_nr else None,
                 "abschnitt": abschnitt, "ueberschrift": ueberschrift, "text": text})


def zeilen(s):
    """Seitentext ohne führende Seitenzahl-Zeile."""
    L = SEITE[s].split("\n")
    if L and L[0].strip() == str(s):
        L = L[1:]
    return L


# ---------- 1. Budgetierungsrichtlinie S. 11-14 ----------
for s in range(11, 15):
    row(s, "Vorbericht", "Sonstiges", "Budgetierungsrichtlinie", "\n".join(zeilen(s)))


# ---------- Tabellen im Vorbericht (pdfplumber) ----------
PDFOBJ = pdfplumber.open(ROOT / "raw" / "pdf" / PDF)
TABMARK = "\x00TAB"
TABELLEN = {}   # (seite, i) -> (titel, markdown)


def norm(x):
    """wie scripts/hhlib.norm (so ist auch der Seitentext in der DB normalisiert)."""
    return x.replace("\u00ad", "-").replace("\u2013", "-").replace("\u2212", "-").replace("\u00a0", " ")


def ist_tabelle(daten):
    """echte Tabelle: >= 2 Zeilen, >= 2 belegte Spalten, nicht überwiegend leer (sonst Grafik/Kasten)."""
    if len(daten) < 2 or spalten_zahl(daten) < 2:
        return False
    zellen = [c for r in daten for c in r]
    return sum(1 for c in zellen if (c or "").strip()) / len(zellen) >= 0.3


def spalten_zahl(daten):
    return sum(1 for j in range(max(len(r) for r in daten)) if any(j < len(r) and (r[j] or "").strip() for r in daten))


def md_tabelle(daten):
    """pdfplumber-Zellen -> Markdown, wörtlich; Zeilenumbrüche in Zellen als <br>."""
    zeilen_ = [[norm(c or "").strip().replace("\n", "<br>") for c in r] for r in daten]
    # verbundene Zellen: wenn nach Entfernen leerer Zellen alle Zeilen gleich lang sind, so ausgeben
    dicht = [[c for c in r if c] for r in zeilen_]
    if len({len(r) for r in dicht}) == 1:
        zeilen_ = dicht
    breite = max(len(r) for r in zeilen_)
    zeilen_ = [r + [""] * (breite - len(r)) for r in zeilen_]
    spalten = [j for j in range(breite) if any(r[j] for r in zeilen_)]
    zeilen_ = [[r[j].replace("|", "/") for j in spalten] for r in zeilen_ if any(r[j] for j in spalten)]
    if not zeilen_:
        return ""
    out = ["| " + " | ".join(zeilen_[0]) + " |", "|" + "---|" * len(spalten)]
    out += ["| " + " | ".join(r) + " |" for r in zeilen_[1:]]
    return "\n".join(out)


def seitenstrom(s):
    """Zeilen der Seite in Lesereihenfolge; Tabellen durch Marker ersetzt (nicht doppelt als Fließtext)."""
    pg = PDFOBJ.pages[s - 1]
    tabs = [t for t in pg.find_tables() if ist_tabelle(t.extract())]
    tabs.sort(key=lambda t: t.bbox[1])
    out, oben = [], 0
    for i, t in enumerate(tabs):
        x0, top, x1, bottom = t.bbox
        if top > oben:
            band = pg.crop((0, oben, pg.width, top)).extract_text() or ""
            out += band.split("\n")
        # Titel: kurze Zeile direkt darüber, sonst "Abbildung …"-Zeile direkt darunter
        ueber = (pg.crop((0, max(0, top - 22), pg.width, top)).extract_text() or "").strip().split("\n")[-1]
        unter = (pg.crop((0, bottom, pg.width, min(pg.height, bottom + 14))).extract_text() or "").strip().split("\n")[0]
        if unter.startswith("Abbildung"):
            titel = unter
        elif 0 < len(ueber) < 75 and not ueber.rstrip().endswith((".", ",", ":")) and not re.fullmatch(r"-?T?EUR-?", ueber.strip()):
            titel = ueber
        else:
            titel = ""
        TABELLEN[(s, i)] = (norm(titel), md_tabelle(t.extract()))
        out.append(f"{TABMARK}{i}")
        oben = bottom
        if titel and titel == unter:
            oben = min(pg.height, bottom + 14)
    band = pg.crop((0, oben, pg.width, pg.height)).extract_text() or ""
    out += band.split("\n")
    out = [norm(x) for x in out if x.strip()]
    if out and out[0].strip() == str(s):
        out = out[1:]
    return out


# ---------- 2. Vorbericht S. 19-94 ----------
ROEM = re.compile(r"^(?:I|II|III|IV|V|VI|VII)\.\s+[A-ZÄÖÜ]")
NUM2 = re.compile(r"^\d\.\s+[A-ZÄÖÜ][a-zäöüß]+.{3,70}$")
TEILB = re.compile(r"^Teilbudget\s+(\d{1,2})\s+-\s+(.+)$")
QUERB = re.compile(r"^Querbudget\s+(99-\d+)\s+(.+)$")
KENN = re.compile(r"^(\d{2}(?:-\d)?)\s*-?\s+(\D.*)$")
BULLET = ""
PRODH = re.compile(r"^Produkt\s+(\d{5})")

st = {"roem": None, "sub": None, "th": None, "budget": None, "amt": None, "bul": None, "prod": None}


def ueberschrift():
    parts = ["Vorbericht", st["roem"], st["sub"]]
    if st["budget"]:
        parts.append(f"Budget {st['budget']}" + (f" {st['amt']}" if st["amt"] else ""))
    parts.append(st["bul"])
    return " > ".join(p for p in parts if p)


def abschnitt_vb():
    u = ueberschrift()
    if st["budget"] == "99-1":
        return "Personal"
    if re.search(r"Investition|Hochbau \(|Tiefbau \(|Anlagevermögen|Verpflichtungserm", u):
        return "Investitionen"
    return "Erlaeuterung"


puffer, pseite = [], None


def flush():
    global puffer
    if puffer:
        row(pseite, "Vorbericht", abschnitt_vb(), ueberschrift(), "\n".join(puffer),
            th=st["th"], budget=st["budget"], amt=st["amt"], produkt_nr=st["prod"])
    puffer = []


for s in range(19, 95):
    L = seitenstrom(s)
    flush()
    pseite = s
    for i, l in enumerate(L):
        nxt = L[i + 1] if i + 1 < len(L) else ""
        if l.startswith(TABMARK):
            flush()
            titel, md = TABELLEN[(s, int(l[len(TABMARK):]))]
            # Budgettabelle (Erträge/Aufwendungen/Zuschuss): Kennziffer aus erster Spalte -> neuer Budgetabschnitt
            kz = None
            for zeile in md.split("\n")[2:]:
                erste = zeile.strip("| ").split(" | ")[0].split("<br>")[0].strip()
                km = KENN.match(erste)
                if km and st["th"] and km.group(1).startswith(st["th"]):
                    kz = km.group(1)
                    break
            if not kz and st["th"] and not st["budget"] and st["th"] in AMT and "Zuschuss" in md:
                kz = st["th"]
            if kz and kz != st["budget"]:
                st.update(budget=kz, amt=AMT.get(kz), bul=None, prod=None)
            pfad = ueberschrift()
            row(s, "Vorbericht", "Tabelle", pfad + (f" > {titel}" if titel else ""), md,
                th=st["th"], budget=st["budget"], amt=st["amt"], produkt_nr=st["prod"])
            continue
        if ROEM.match(l) and len(l) < 80:
            flush(); st.update(roem=l.strip(), sub=None, th=None, budget=None, amt=None, bul=None, prod=None)
        elif l.startswith("Erläuterungen zu den Budgets"):
            flush(); st.update(sub=l.strip(), th=None, budget=None, amt=None, bul=None, prod=None)
        elif (m := QUERB.match(l)):
            flush(); st.update(sub=None, th=None, budget=m.group(1), amt=None, bul=None, prod=None)
            st["sub"] = l.strip()
        elif (m := TEILB.match(l)):
            flush(); st.update(sub=l.strip(), th=m.group(1).zfill(2), budget=None, amt=None, bul=None, prod=None)
        elif l.startswith("in EUR Ergebnis") and st["th"]:
            km = KENN.match(nxt)
            kz = km.group(1) if km and km.group(1).startswith(st["th"]) else (st["th"] if st["th"] in AMT else None)
            if kz and kz != st["budget"]:
                flush(); st.update(budget=kz, amt=AMT.get(kz), bul=None, prod=None)
            puffer.append(l)
        elif (l.startswith(BULLET) and len(l) < 90 and "TEUR" not in l and not re.search(r"\d,\d", l)
              and not l.rstrip().endswith((".", ","))):
            flush()
            h = l.lstrip(BULLET).strip()
            st["bul"] = h
            pm = PRODH.match(h)
            st["prod"] = pm.group(1) if pm else None
        elif NUM2.match(l) and st["roem"] and not st["budget"] and not l.rstrip().endswith("."):
            flush(); st.update(sub=l.strip(), bul=None, prod=None)
        else:
            puffer.append(l)
flush()

# Querbudget-Abschnitte: ueberschrift ohne doppeltes "Budget 99-x"
for r in rows:
    if r["budget"] and r["budget"].startswith("99-"):
        r["ueberschrift"] = r["ueberschrift"].replace(f" > Budget {r['budget']}", "")

# ---------- 3. Einleitungsseiten der Teilhaushalte ----------
th_akt = None
for s in range(281, 768):
    t = SEITE[s]
    if "Teilergebnisplan" in t[:400] or "Teilfinanzplan" in t[:400]:
        continue
    L = zeilen(s)
    if not any(x.strip() for x in L):
        continue
    m = re.match(r"^Budget\s+(\d{1,2})\s+(.*)$", L[0])
    if m:
        th_akt = (m.group(1).zfill(2), L[0].strip())
    row(s, "Teilhaushalt", "Beschreibung", th_akt[1] + " – Einleitung (Produktgruppen und Produkte)",
        "\n".join(L), th=th_akt[0])

# ---------- 4. Produkttexte ----------
MAP = {"Produktbeschreibung": "Beschreibung", "Ziele": "Ziele", "Auftragsgrundlage": "Auftragsgrundlage",
       "Rechtsbindungsgrad": "Rechtsbindung", "Personaleinsatz": "Personal", "Produktverantwortung": "Personal",
       "Zielgruppe": "Beschreibung", "Erläuterungen": "Erlaeuterung"}


def prodfelder(nr):
    bud = PROD_AMT.get(nr, [])
    return dict(th=PROD.get(nr, (None, None))[1], budget="; ".join(bud) or None,
                amt="; ".join(AMT[b] for b in bud if b in AMT) or None, produkt_nr=nr)


vorhanden = {}
for j in map(json.loads, open(ROOT / "data/hh2027/produktinfo.jsonl", encoding="utf-8")):
    nr = j["produkt_nr"]
    row(j["seite_von"], "Produkt", MAP[j["abschnitt"]], j["abschnitt"], j["text"], **prodfelder(nr))
    vorhanden.setdefault(nr, []).append(re.sub(r"\s+", "", j["text"]))

# Ergänzung: "Erläuterung(en)"-Blöcke auf Produktseiten, die im Export fehlen
STOP = re.compile(r"^(Ergebnis\b|Grundzahlen|Kennzahlen|Teilergebnisplan|Teilfinanzplan|Produktverantwortung|"
                  r"Produktbeschreibung|Auftragsgrundlage|Rechtsbindungsgrad|Zielgruppe|Ziele$|Plan\s+Plan|1202\.)")
ergaenzt = 0
for s in range(284, 768):
    L = zeilen(s)
    pm = next((re.match(r"^Produkt\s+\d{2}-(\d{5})", x) for x in L[:12] if re.match(r"^Produkt\s+\d{2}-\d{5}", x)), None)
    if not pm:
        continue
    nr = pm.group(1)
    for i, l in enumerate(L):
        if l.strip() in ("Erläuterung", "Erläuterungen"):
            blk = []
            for x in L[i + 1:]:
                if STOP.match(x.strip()):
                    break
                blk.append(x)
            txt = "\n".join(blk).strip()
            if not txt:
                continue
            key = re.sub(r"\s+", "", txt)[:80]
            if any(key in v for v in vorhanden.get(nr, [])):
                continue
            row(s, "Produkt", "Erlaeuterung", l.strip() + " (Ergänzung aus Seitentext)", txt, **prodfelder(nr))
            vorhanden.setdefault(nr, []).append(re.sub(r"\s+", "", txt))
            ergaenzt += 1

# ---------- 5. Kennzahlentabellen der Produktblätter (aus data/hh2027/kennzahlen.csv, Druckwerte 'roh') ----------
KZ = {}
for r in csv.DictReader(open(ROOT / "data/hh2027/kennzahlen.csv", encoding="utf-8")):
    KZ.setdefault((r["produkt_nr"], int(r["seite"]), r["tabelle"]), []).append(r)
for (nr, seite, tab), zs in KZ.items():
    spalten = sorted({(int(z["spalte"]), z["art"], z["jahr"]) for z in zs})
    namen = []
    for z in zs:
        if (z["kennzahl"], z["einheit"]) not in namen:
            namen.append((z["kennzahl"], z["einheit"]))
    wert = {(z["kennzahl"], z["einheit"], int(z["spalte"])): z["roh"] for z in zs}
    md = ["| " + tab + " | Einheit | " + " | ".join(f"{a} {j}" for _, a, j in spalten) + " |",
          "|" + "---|" * (len(spalten) + 2)]
    for k, e in namen:
        md.append(f"| {k} | {e} | " + " | ".join(wert.get((k, e, sp), "") for sp, _, _ in spalten) + " |")
    row(seite, "Produkt", "Kennzahlen", tab, "\n".join(md), **prodfelder(nr))

# ---------- 6. Abbildungen und Bildtabellen (vom Seitenbild erfasst, data/texte/abbildungen_2027.json) ----------
for a in json.load(open(ROOT / "data/texte/abbildungen_2027.json", encoding="utf-8")):
    felder = prodfelder(a["produkt_nr"]) if a.get("produkt_nr") else {}
    for k in ("th", "budget", "amt"):
        if a.get(k) is not None:
            felder[k] = a[k]
    if "amt" not in felder and felder.get("budget") in AMT:
        felder["amt"] = AMT[felder["budget"]]
    row(a["seite"], "Vorbericht", a["abschnitt"], a["ueberschrift"], a["text"], **felder)

rows.sort(key=lambda r: ({"Vorbericht": 0, "Teilhaushalt": 1, "Produkt": 2}[r["ebene"]], r["seite"]))

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    for r in rows:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"{len(rows)} Zeilen -> {OUT.relative_to(ROOT)} (davon {ergaenzt} ergänzte Erläuterungen)")
