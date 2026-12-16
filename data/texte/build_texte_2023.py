"""Erfasst die beschreibenden Verwaltungstexte des Haushaltsplans 2023 wörtlich.

Ausgabe: data/texte/texte_2023.jsonl (Schema siehe data/texte/README_2023.md)
Quelle:  raw/pdf/2023_Beschluss_HH-Plan.pdf (732 S., Beschluss Kreistag 01.03.2023)

- Vorbericht S. 19-74: pdfplumber, Gliederung über fette Überschriften (Schrift >= 10 pt)
- Teilhaushalte S. 261-729: Budget-Deckblätter und Produkt-Textseiten (alle Seiten ohne
  Teilergebnis-/Teilfinanzplantabelle), Text mit pdftotext (poppler), Grund-/Kennzahlen
  mit pdftotext -layout. Zuordnungen wie im Original 2023 (keine Überleitung).

Aufruf: python3 -I data/texte/build_texte_2023.py  (aus dem Repo-Root)
"""
import json
import re
import subprocess
from collections import Counter

import pdfplumber

PDF = "raw/pdf/2023_Beschluss_HH-Plan.pdf"
QUELLE = "2023_Beschluss_HH-Plan.pdf"
OUT = "data/texte/texte_2023.jsonl"
JAHR = 2023
VB_VON, VB_BIS = 19, 74
TH_VON, TH_BIS = 261, 729

rows = []


def rec(seite, ebene, abschnitt, ueberschrift, text, th=None, budget=None, amt=None,
        nr=None, name=None):
    text = text.strip()
    if not text:
        return
    rows.append({"jahr": JAHR, "dokument": "Plan", "quelle_pdf": QUELLE, "seite": seite,
                 "ebene": ebene, "th": th, "budget": budget, "amt": amt, "produkt_nr": nr,
                 "produkt_name": name, "abschnitt": abschnitt, "ueberschrift": ueberschrift,
                 "text": text})


def md_zelle(z):
    return re.sub(r"\s+", " ", (z or "")).replace("|", "/").strip()


def md_tabelle(zeilen):
    """Zeilen (Listen von Zellen) als Markdown-Tabelle. pdfplumber liefert bei verbundenen
    Zellen Hilfsspalten; benachbarte Spalten, die nie gleichzeitig belegt sind, werden
    zusammengelegt, leere Spalten entfallen."""
    roh = []
    for r in zeilen:
        # Mehrzeilige Zellen (z. B. Erträge/Aufwendungen/Zuschuss in einer Zelle) in Zeilen aufteilen:
        # n = Zeilenzahl der Zahlenzellen; längere Textzellen tragen vorn eine Titelzeile.
        teile = [(z or "").split("\n") if z else [] for z in r]
        zahl = [len(t) for t in teile if t and all(re.fullmatch(r"-?[\d.]+(,\d+)?", x.strip()) for x in t)]
        n = Counter(zahl).most_common(1)[0][0] if zahl else 1
        if n < 2:
            roh.append(r)
            continue
        titel = [""] * len(r)
        neu = [[""] * len(r) for _ in range(n)]
        for j, t in enumerate(teile):
            if len(t) == n:
                for i in range(n):
                    neu[i][j] = t[i]
            elif len(t) > n:
                titel[j] = " ".join(t[: len(t) - n])
                for i in range(n):
                    neu[i][j] = t[len(t) - n + i]
            elif t:
                neu[0][j] = " ".join(t)
        roh += ([titel] if any(titel) else []) + neu
    zeilen = [[md_zelle(z) for z in r] for r in roh]
    breite = max(len(r) for r in zeilen)
    zeilen = [r + [""] * (breite - len(r)) for r in zeilen]
    gruppen = []  # je Gruppe: Liste Spaltenwerte
    for i in range(breite):
        spalte = [r[i] for r in zeilen]
        if not any(spalte):
            continue
        if gruppen and all(not (a and b) for a, b in zip(gruppen[-1], spalte)):
            gruppen[-1] = [a or b for a, b in zip(gruppen[-1], spalte)]
        else:
            gruppen.append(spalte)
    zeilen = [list(z) for z in zip(*gruppen)] if gruppen else []
    zeilen = [r for r in zeilen if any(r)]
    if len(gruppen) < 2 or len(zeilen) < 2:
        return None
    kopf, rest = zeilen[0], zeilen[1:]
    out = ["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)]
    out += ["| " + " | ".join(r) + " |" for r in rest]
    return "\n".join(out)


# ---------------------------------------------------------------- Produktübersicht
def pdftotext(f, l, layout=False):
    args = ["pdftotext", "-f", str(f), "-l", str(l)] + (["-layout"] if layout else []) + [PDF, "-"]
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout.split("\f")


uebersicht = {}
for p in pdftotext(103, 104, layout=True):
    for m in re.finditer(r"^\s*(?:\d+\s+)?(\d{5})\s+(B\d\d) (.+)$", p, re.M):
        uebersicht[m.group(1)] = (m.group(2), m.group(3).strip())

# ---------------------------------------------------------------- Vorbericht
VB_ABSCHNITT = [
    (r"Investition|Hochbau|Tiefbau|Anlagevermögen|Verpflichtungserm", "Investitionen"),
    (r"Personal|Stellen", "Personal"),
]


def vb_abschnitt(titel):
    for pat, a in VB_ABSCHNITT:
        if re.search(pat, titel):
            return a
    return "Erlaeuterung"


KEIN_KOPF = re.compile(r"^(um [\d,]+ Mio|Gesamt \+|Stand der Rücklage|Hinweis:|Der |Die |Diese |Seit )")


def heading_size(line):
    """Schriftgröße, wenn die Zeile eine fette Gliederungsüberschrift ist, sonst None.
    Fett gesetzte Sätze, Tabellen-/Summenzeilen und Calibri-Grafiktitel gelten als Text."""
    ch = [c for c in line["chars"] if c["text"].isalnum()]
    t = clean(line["text"])
    if not ch or not t:
        return None
    if sum("Bold" in c["fontname"] for c in ch) / len(ch) < 0.8:
        return None
    if any("Calibri" in c["fontname"] for c in ch):
        return None
    sz = min(c["size"] for c in ch)
    if sz < 9.9 or t.endswith((".", "!")) or KEIN_KOPF.match(t):
        return None
    return sz


def clean(t):
    return re.sub(r"^[^\wÄÖÜäöü(]+", "", t).strip()  # Aufzählungszeichen entfernen


def set_ctx(ctx, t, sz):
    m = re.match(r"Teilbudget (\d+)\s*[–-]\s*(.+)", t)
    if m:
        return {"th": m.group(1).zfill(2), "budget": t, "nr": None, "name": None}
    m = re.match(r"Produkte?\s+(\d{5})\s*[–-]\s*(.+)", t)
    if m:
        return dict(ctx, nr=m.group(1), name=m.group(2).strip())
    if sz >= 11.9 or t.startswith(("Querbudget", "Unterhaltung der Grund")):
        b = t if t.startswith("Querbudget") else None
        return {"th": None, "budget": b, "nr": None, "name": None}
    return dict(ctx, nr=None, name=None)


ctx = {"th": None, "budget": None, "nr": None, "name": None}
cur = None  # [seite, ueberschrift, [zeilen], ctx, schriftgröße]
KOEPFE = []  # [seite, y, ctx, überschrift] je Überschrift, für die Zuordnung von Tabellen


def flush():
    if cur and any(z.strip() for z in cur[2]):
        c = cur[3]
        rec(cur[0], "Vorbericht", vb_abschnitt(cur[1]), cur[1], "\n".join(cur[2]),
            th=c["th"], budget=c["budget"], nr=c["nr"], name=c["name"])


with pdfplumber.open(PDF) as pdf:
    for pn in range(VB_VON, VB_BIS + 1):
        lines = pdf.pages[pn - 1].extract_text_lines(return_chars=True)
        # Tabellen werden als abschnitt "Tabelle" erfasst (s. u.), ihre Zeilen nicht doppelt als Text
        tab_boxen = [t.bbox for t in pdf.pages[pn - 1].find_tables() if md_tabelle(t.extract())]
        lines = [l for l in lines if not any(b[1] - 1 <= (l["top"] + l["bottom"]) / 2 <= b[3] + 1
                                             and b[0] - 1 <= l["x0"] <= b[2] for b in tab_boxen)]
        if lines and lines[0]["text"].strip() == str(pn):  # Seitenzahl
            lines = lines[1:]
        prev_head = False
        for ln in lines:
            t = clean(ln["text"])
            sz = heading_size(ln)
            if sz:
                if prev_head and cur and not any(z.strip() for z in cur[2]) and not t.startswith("Produkt"):
                    sep = "" if cur[1].endswith("-") and t[:1].islower() else " "
                    cur[1] = (cur[1][:-1] if sep == "" else cur[1]) + sep + t
                    ctx = set_ctx(ctx_vor, cur[1], cur[4])
                else:
                    flush()
                    ctx_vor = ctx
                    ctx = set_ctx(ctx, t, sz)
                    cur = [pn, t, [], None, sz]
                    KOEPFE.append([pn, ln["top"], None, None])
                cur[3] = dict(ctx)
                KOEPFE[-1][2:] = [dict(ctx), cur[1]]
                prev_head = True
            else:
                if cur is None:
                    cur = [pn, "Vorbericht", [], dict(ctx), 0]
                cur[2].append(ln["text"].strip())  # wörtlich, inkl. Aufzählungszeichen
                prev_head = False
        # Abschnitte seitenweise schließen: jede Zeile trägt so ihre eigene Seite
        if cur and any(z.strip() for z in cur[2]):
            flush()
            titel = cur[1] if cur[1].endswith("(Forts.)") else cur[1] + " (Forts.)"
            cur = [pn + 1, titel, [], cur[3], cur[4]]
        elif cur:
            cur[0] = pn + 1 if cur[0] < pn else cur[0]
    flush()

# ---------------------------------------------------------------- Teilhaushalte
_PDF = pdfplumber.open(PDF)


def kz_tabellen(pn):
    """Grund-/Kennzahlentabellen eines Produktblatts (gerahmte Tabellen) als Markdown.
    Der Rahmen endet vor der letzten Spalte (Plan des 3. Folgejahres); deshalb werden die
    Spaltengrenzen aus den Zellen genommen und um eine Spalte gleicher Breite nach rechts ergänzt."""
    page = _PDF.pages[pn - 1]
    teile = []
    for t in page.find_tables():
        xs = sorted({round(c[0], 1) for c in t.cells} | {round(c[2], 1) for c in t.cells})
        if len(xs) < 5:
            continue
        roh = t.extract()
        if any(r[-1] for r in roh[1:]):  # letzte Spalte vorhanden: Tabelle wie erkannt
            md = md_tabelle(roh)
            if md:
                teile.append(md)
            continue
        xs.append(min(page.width - 1, xs[-1] + (xs[-1] - xs[-2])))
        bereich = page.crop((0, t.bbox[1] - 0.5, page.width, t.bbox[3] + 0.5))
        tab = bereich.extract_table({"vertical_strategy": "explicit", "explicit_vertical_lines": xs,
                                     "horizontal_strategy": "lines"})
        md = md_tabelle(tab) if tab else None
        if md:
            teile.append(md)
    return "\n\n".join(teile)


def kz_woerter(pn):
    """Grund-/Kennzahlen ohne Tabellenrahmen: Spalten über Wortpositionen. Zahlenspalten =
    Häufungen der rechten Kanten der Werte (rechtsbündig), Bezeichnung links von „Einheit“."""
    page = _PDF.pages[pn - 1]
    ws = page.extract_words()
    starts = [w for w in ws if w["text"] in ("Grundzahlen", "Kennzahlen") and w["x0"] < 80]
    if not starts:
        return ""
    teile = []
    for b, kopfw in enumerate(starts):
        unten = starts[b + 1]["top"] - 8 if b + 1 < len(starts) else page.height
        bw = [w for w in ws if kopfw["top"] - 8 <= w["top"] < unten
              and not any(m in w["text"] for m in ("rhein", "saskia", "aiksas", "trm."))]
        einheit = [w for w in bw if w["text"] == "Einheit" and abs(w["top"] - kopfw["top"]) < 6]
        if not einheit:
            continue
        ex = einheit[0]["x0"]
        zahl = re.compile(r"-?[\d.]*\d(,\d+)?")
        rk = sorted(w["x1"] for w in bw if zahl.fullmatch(w["text"]) and w["x0"] > ex + 20
                    and w["top"] > kopfw["top"] + 10)  # Jahreszahlen im Kopf nicht mitzählen
        cl = []
        for x in rk:
            if cl and x - cl[-1][-1] < 4:
                cl[-1].append(x)
            else:
                cl.append([x])
        spalten = [sum(c) / len(c) for c in cl if len(c) >= 2]
        if len(spalten) < 3:  # einzeilige Tabelle: jede Kante ist eine Spalte
            spalten = [sum(c) / len(c) for c in cl]
        if len(spalten) < 3:
            continue
        breite = 2 + len(spalten)
        zeilen = []
        for w in sorted(bw, key=lambda w: (round(w["top"]), w["x0"])):
            if zeilen and abs(zeilen[-1][0]["top"] - w["top"]) < 3:
                zeilen[-1].append(w)
            else:
                zeilen.append([w])
        rows = []
        for z in zeilen:
            row = [""] * breite
            for w in sorted(z, key=lambda w: w["x0"]):
                if w["x1"] < ex - 2:
                    j = 0
                elif w["x0"] < ex + 25 and not zahl.fullmatch(w["text"]):
                    j = 1
                else:
                    mitte_w = w["x1"] if zahl.fullmatch(w["text"]) else w["x1"]
                    j = 2 + min(range(len(spalten)), key=lambda i: abs(spalten[i] - mitte_w))
                row[j] = (row[j] + " " + w["text"]).strip()
            rows.append(row)
        # Kopf (Ergebnis/2021 auf zwei Zeilen) zu einer Kopfzeile zusammenführen
        kopf = [""] * breite
        while rows and not any(zahl.fullmatch(x) for x in rows[0][2:]) and not rows[0][1].startswith(("€", "Anzahl")) \
                and (rows[0][0] in ("", "Grundzahlen", "Kennzahlen") or "Einheit" in rows[0][1]):
            kopf = [(a + " " + c).strip() for a, c in zip(kopf, rows.pop(0))]
        jahre = re.findall(r"(Ergebnis|Plan|Ansatz|Ist) ?(20\d\d)", re.sub(r"\s+", " ", " ".join(kopf[2:])))
        if len(jahre) != len(spalten):  # Jahresköpfe stehen gestaffelt: aus allen Kopfwörtern lesen
            t = " ".join(x for x in kopf)
            woerter = re.findall(r"Ergebnis|Plan|Ansatz|Ist", t)
            zahlen = re.findall(r"20\d\d", t)
            jahre = list(zip(woerter, zahlen)) if len(woerter) == len(zahlen) == len(spalten) else []
        if jahre:
            kopf = [kopf[0] or kopfw["text"], "Einheit"] + [f"{a} {b}" for a, b in jahre]
        md = md_tabelle([kopf] + rows)
        if md:
            teile.append(md)
    return "\n\n".join(teile)


BETRAG = re.compile(r"\(?-?[\d.]*\d(,\d+)?\)?")


def mehrfachbetraege(md):
    """Zellen mit mehr als einem Betrag (Prüfregel „ein Betrag je Zelle“)."""
    n = 0
    for z in md.split("\n"):
        if z.startswith("|"):
            for c in z.strip("|").split("|"):
                t = c.split()
                k = sum(1 for w in t if BETRAG.fullmatch(w))
                n += len(t) > 1 and k >= 2 and k >= len(t) - 1
    return n


def kz_beste(pn):
    """Gerahmte Tabelle (pdfplumber) oder Wortpositionen – die Fassung mit weniger
    Mehrfachbeträgen je Zelle; bei Gleichstand die gerahmte."""
    kand = [m for m in (kz_tabellen(pn), kz_woerter(pn)) if m]
    return min(kand, key=mehrfachbetraege) if kand else ""


def kz_md(text):
    """Grund-/Kennzahlenblock (Layout-Text) als Markdown; jede Teiltabelle (Grundzahlen,
    Kennzahlen) mit eigener Kopfzeile, Spalten über die Zeichenpositionen der Jahreskopfzeile."""
    bloecke, cur = [], []
    for z in text.split("\n"):
        if z.strip().startswith(("Grundzahlen", "Kennzahlen")) and cur:
            bloecke.append(cur)
            cur = []
        cur.append(z)
    bloecke.append(cur)
    teile = []
    for b in bloecke:
        b = [z for z in b if z.strip()]
        # Jahreszeile (Ergebnis 2021 / Plan 2022 …) kann auf zwei Zeilen verteilt sein: Spalten aus der
        # Zeile mit den meisten Zahlen bestimmen
        zell = [[(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+(?: \S+)*", z)] for z in b]
        ref = max(range(len(zell)), key=lambda i: sum(bool(re.fullmatch(r"-?[\d.]+(,\d+)?", c[2])) for c in zell[i]))
        ends = [c[1] for c in zell[ref]]
        rows = []
        for zs in zell:
            row = [""] * len(ends)
            for a, e, t in zs:
                j = min(range(len(ends)), key=lambda i: abs(ends[i] - e))
                if len(zell[ref]) > 1 and a < zell[ref][1][0] - 2:
                    j = 0  # Bezeichnung (linksbündig)
                row[j] = (row[j] + " " + t).strip()
            rows.append([md_zelle(x) for x in row])
        md = md_tabelle(rows)
        teile.append(md or "\n".join(b))
    return "\n\n".join(teile)



HEAD = [
    (r"Produktverantwortung", "Sonstiges"),
    (r"Personaleinsatz", "Personal"),
    (r"Produktbeschreibung.*", "Beschreibung"),
    (r"Auftragsgrundlage", "Auftragsgrundlage"),
    (r"Rechtsbindungsgrad", "Rechtsbindung"),
    (r"Zielgruppe", "Beschreibung"),
    (r"Ziele", "Ziele"),
    (r"Erläuterungen?", "Erlaeuterung"),
]
FIX = {"Teilergebnisplan", "Haushaltsjahr 2023", "Teilhaushalt", "Produkt"}
TABELLE = ("Aufwandsarten", "Auszahlungsarten")

plain = pdftotext(TH_VON, TH_BIS)
lay = pdftotext(TH_VON, TH_BIS, layout=True)
budget_titel = {}
budget_cur = None
stat = Counter()

for k, txt in enumerate(plain[: TH_BIS - TH_VON + 1]):
    pn = TH_VON + k
    if any(w in txt for w in TABELLE) or not txt.strip() or txt.strip() == str(pn):
        stat["tabelle_oder_leer"] += 1
        continue
    mb = re.search(r"^\s*Budget (\d+)\s*\n?\s*(.+)$", txt[:400], re.M)
    mprod = re.search(r"^(\d\d)­?-?(\d{5})$", txt, re.M) or re.search(r"(\d\d)­(\d{5})", txt)
    if mb and not mprod:
        nr = int(mb.group(1))
        titel = re.sub(r"\s{2,}", " ", mb.group(2)).strip()
        if titel.startswith("Budget"):
            titel = titel.split(" ", 2)[-1]
        budget_cur = f"Budget {nr} {titel}"
        budget_titel[nr] = budget_cur
        body = "\n".join(l.rstrip() for l in lay[k].split("\n")[1:] if l.strip())
        rec(pn, "Budget", "Beschreibung", f"Budget {nr} – Produktgruppen und Produkte",
            re.sub(r"^ {0,8}", "", body, flags=re.M), th=f"{nr:02d}", budget=budget_cur)
        stat["budget_seiten"] += 1
        continue
    if not mprod:
        if budget_cur:  # Fortsetzung Budget-Deckblatt (Produktgruppenliste)
            body = "\n".join(l.rstrip() for l in lay[k].split("\n") if l.strip())
            rec(pn, "Budget", "Beschreibung", f"{budget_cur.split(' ', 2)[0]} {budget_cur.split(' ', 2)[1]} – Produktgruppen und Produkte (Forts.)",
                body, th=budget_cur.split(" ")[1].zfill(2), budget=budget_cur)
            stat["budget_seiten"] += 1
        continue
    th, nr = mprod.group(1), mprod.group(2)
    bkz, name = uebersicht.get(nr, (f"B{th}", None))
    lines = txt.split("\n")
    # TH-Bezeichnung = Zeile nach "01\n01-11111" bzw. vor "B0x ..."
    th_name = None
    for i, l in enumerate(lines):
        if l.strip().startswith(bkz + " ") and i > 0:
            j = i - 1
            while j >= 0 and not lines[j].strip():
                j -= 1
            th_name = lines[j].strip()
            break
    name_full = f"{bkz} {name}" if name else ""
    hdr = set(FIX) | {str(pn), th, mprod.group(0).strip()}
    if th_name:
        hdr.add(th_name)
    body = []
    for l in lines:
        s = l.strip()
        if s in hdr or s.startswith("\\\\rhein\\") or re.fullmatch(rf"{th}­?-?{nr}", s):
            continue
        if name_full and s and s in name_full and len(body) < 12 and not re.match(r"^[-–]", s):
            continue
        body.append(l.rstrip())
    # Grund-/Kennzahlen abtrennen (Layout-Fassung)
    kz_text = None
    for i, l in enumerate(body):
        if l.strip() in ("Grundzahlen", "Kennzahlen"):
            lay_lines = lay[k].split("\n")
            idx = next((n for n, x in enumerate(lay_lines)
                        if x.strip().startswith(("Grundzahlen", "Kennzahlen"))), None)
            if idx is not None:
                kz = [x for x in lay_lines[idx:] if x.strip() and "\\\\rhein\\" not in x]
                ind = min(len(x) - len(x.lstrip()) for x in kz)
                kz_text = "\n".join(x[ind:].rstrip() for x in kz)
            body = body[:i]
            break
    budget = budget_titel.get(int(th), budget_cur)
    thv = f"{th} {th_name}" if th_name else th
    abschnitt, ueb, buf = None, None, []
    fortsetzung = True

    def emit():
        if buf and any(x.strip() for x in buf):
            rec(pn, "Produkt", abschnitt or "Beschreibung",
                ueb or "Produktbeschreibung (Forts. von Vorseite)",
                "\n".join(buf).strip(), th=thv, budget=budget, nr=nr, name=name)

    for l in body:
        s = l.strip()
        hit = next((a for pat, a in HEAD if re.fullmatch(pat, s)), None)
        if hit:
            emit()
            abschnitt, ueb, buf = hit, s, []
        else:
            buf.append(s)
    emit()
    if kz_text:
        rec(pn, "Produkt", "Tabelle", "Grund- und Kennzahlen", kz_beste(pn) or kz_md(kz_text), th=thv,
            budget=budget, nr=nr, name=name)
    stat["produkt_textseiten"] += 1

# ---------------------------------------------------------------- Tabellen und Abbildungen
# (Folgeauftrag 16.12.: Metainformationen aus Tabellen/Grafiken im Textteil)


def layout_tabelle(zeilen):
    """Layout-Text (pdftotext -layout) als Markdown: Spalten aus der Kopfzeile (Zeile mit den
    meisten Zellen unter den ersten 6), jede Zelle zur Kopfspalte mit der nächsten Mitte."""
    zellen = [[(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+(?: \S+)*", z)] for z in zeilen]
    k = max(range(min(6, len(zellen))), key=lambda i: len(zellen[i]))
    mitten = [(a + b) / 2 for a, b, _ in zellen[k]]
    out_rows = []
    for zs in zellen:
        row = [""] * len(mitten)
        for a, b, t in zs:
            j = min(range(len(mitten)), key=lambda i: abs(mitten[i] - (a + b) / 2))
            row[j] = (row[j] + " " + t).strip()
        out_rows.append([md_zelle(x) for x in row])
    kopf = out_rows[k]
    vor = [" ".join(x for x in r if x) for r in out_rows[:k]]
    out = [f"Titel: {v}" for v in vor if v]
    out += ["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)]
    out += ["| " + " | ".join(r) + " |" for r in out_rows[k + 1:]]
    return "\n".join(out)


def bbox_woerter(pn, gedreht=True):
    html = subprocess.run(["pdftotext", "-bbox", "-f", str(pn), "-l", str(pn), PDF, "-"],
                          capture_output=True, text=True, check=True).stdout
    w = []
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', html):
        x0, y0, x1, y1, t = float(m[1]), float(m[2]), float(m[3]), float(m[4]), m[5]
        t = t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
        # Querformat (Seite gedreht): Zeile = x, Leserichtung = fallendes y
        if gedreht:
            w.append({"v": x0, "h0": -y1, "h1": -y0, "t": t})
        else:
            w.append({"v": y0, "h0": x0, "h1": x1, "t": t})
    w.sort(key=lambda d: (d["v"], d["h0"]))
    zeilen = []
    for d in w:
        if zeilen and abs(zeilen[-1][0]["v"] - d["v"]) < 2.5:
            zeilen[-1].append(d)
        else:
            zeilen.append([d])
    return [sorted(z, key=lambda d: d["h0"]) for z in zeilen]


ZAHL = re.compile(r"^-?[\d.]+(,\d+)?$")


GEOM = {}
ANL_SEITE = [0]


def anlage_tabelle(pn, anlage):
    """Anlagen: jede Zelle genau einer Spalte (über Wortpositionen). Ausrichtung je Seite
    (Querformat gedreht oder nicht) über die Jahreskopfzeile; Seiten ohne Kopf nutzen die
    Spalten der vorigen Seite derselben Anlage."""
    yi = None
    for gedreht in (True, False):
        zeilen = [z for z in bbox_woerter(pn, gedreht) if " ".join(d["t"] for d in z) != str(pn)]
        yi = next((i for i, z in enumerate(zeilen[:10])
                   if sum(bool(re.fullmatch(r"20\d\d", d["t"])) for d in z) >= 3
                   and not any("," in d["t"] or "=" in d["t"] for d in z)), None)
        if yi is not None:
            break
    if yi is None:
        # Seite ohne Kopfzeile: Zahlenspalten der Seite selbst bestimmen (häufigste Mitten der
        # Zahlenwerte) und die Spaltenfolge der vorigen Kopfzeile darauf verschieben
        g0 = GEOM[anlage]
        n_j = len(g0["mitte"])
        best = None
        for gd in (g0["gedreht"], not g0["gedreht"]):  # Ausrichtung der Kopfseite bevorzugen
            if best is not None:
                break
            zs = [z for z in bbox_woerter(pn, gd) if " ".join(d["t"] for d in z) != str(pn)]
            ms = sorted(d["h1"] for z in zs for d in z if ZAHL.match(d["t"]) and "," in d["t"])  # rechtsbündig
            cl = []
            for m in ms:
                if cl and m - cl[-1][-1] < 4:
                    cl[-1].append(m)
                else:
                    cl.append([m])
            gross = max((len(c) for c in cl), default=0)
            top = [c for c in cl if len(c) >= 0.3 * gross]
            score = sum(len(c) for c in top)
            if len(top) >= 2 and (best is None or score > best[0]):
                best = (score, zs, [sum(c) / len(c) for c in top])
        _, zeilen, rechtsk = best
        mitte = [r - 9 for r in rechtsk]  # Mitte eines typischen Werts (z. B. „10,0“)
        delta = (rechtsk[0] - g0["r0"]) if "r0" in g0 else mitte[0] - g0["mitte"][0]
        starts = [x + delta for x in g0["starts"]] if len(mitte) == n_j else [-1e9]
        g = {"gedreht": g0["gedreht"], "mitte": mitte, "halb": (mitte[1] - mitte[0]) / 2, "starts": starts}
        return anlage_body(zeilen, g, [], 0)
    jahre = [d for d in zeilen[yi] if re.fullmatch(r"20\d\d", d["t"])]
    mitte = [(d["h0"] + d["h1"]) / 2 for d in jahre]
    halb = (mitte[1] - mitte[0]) / 2
    links = mitte[0] - halb
    kopf_idx = [i for i in range(max(1, yi - 3), yi + 1) if zeilen[yi][0]["v"] - zeilen[i][0]["v"] < 28
                and "TEUR)" not in " ".join(d["t"] for d in zeilen[i])]
    kopf_idx = [i for i in kopf_idx if i >= max(kopf_idx) - 3 and i > 0] or [yi]
    kopfw = [d for i in kopf_idx for d in zeilen[i]]
    lw = sorted([d for d in kopfw if (d["h0"] + d["h1"]) / 2 < links
                 and d["t"] not in ("Plan", "Ergebnis", "Finanzplan", "Ansatz", "Ist")], key=lambda d: d["h0"])
    starts = []
    for d in lw:
        if not starts or d["h0"] - starts[-1][1] > 4:
            starts.append([d["h0"], d["h1"]])
        else:
            starts[-1][1] = max(starts[-1][1], d["h1"])
    g = {"gedreht": gedreht, "mitte": mitte, "halb": halb, "starts": [x[0] for x in starts] or [-1e9]}
    GEOM[anlage] = g
    return anlage_body(zeilen[max(kopf_idx) + 1:], g, [zeilen[i] for i in kopf_idx],
                       min(kopf_idx), titel_zeilen=zeilen[:min(kopf_idx)])


def ve_zusammen(row, n_l, n_j):
    """VE-Vermerke „(VE 550,0)“: der Betrag steht im PDF unter „(VE“ und landet sonst
    in der Bemerkungsspalte; er wird der Spalte mit „(VE“ zugeordnet (ein Betrag je Zelle)."""
    offen = [j for j in range(n_l, n_l + n_j) if row[j] == "(VE"]
    if offen:
        rest = row[-1].split()
        k, amts, extra = 0, [], 0
        while k < len(rest) and (rest[k] == "(VE" or re.fullmatch(r"[\d.]+,\d+\)", rest[k])):
            if rest[k] == "(VE":
                extra += 1
            else:
                amts.append(rest[k])
            k += 1
        leer = [j for j in range(max(offen) + 1, n_l + n_j) if not row[j]][:extra]
        ziele = offen + leer
        if len(amts) == len(ziele):
            for j, a in zip(ziele, amts):
                row[j] = "(VE " + a
            row[-1] = " ".join(rest[k:])
    for j in range(n_l):  # „071100 VE (204,6)“: VE-Vermerk gehört in die erste Zahlenspalte
        m = re.fullmatch(r"(.*?)\s*(VE \([\d.]+,\d+\))", row[j])
        if m and not row[n_l]:
            row[j], row[n_l] = m.group(1), m.group(2)
    return row


def anlage_body(body_zeilen, g, kopf_zeilen, _n, titel_zeilen=()):
    mitte, halb, starts = g["mitte"], g["halb"], g["starts"]
    links, rechts = mitte[0] - halb, mitte[-1] + halb
    n_l, n_j = len(starts), len(mitte)
    breite = n_l + n_j + 1

    r0 = sorted([d["h1"] for z in body_zeilen for d in z if ZAHL.match(d["t"]) and "," in d["t"]
                 and abs((d["h0"] + d["h1"]) / 2 - mitte[0]) < halb] or [None])
    if "r0" not in g and r0[0] is not None:
        g["r0"] = r0[len(r0) // 2]  # rechte Kante der ersten Zahlenspalte (für Folgeseiten ohne Kopf)
    rks = sorted(d["h1"] for z in body_zeilen for d in z if ZAHL.match(d["t"])
                 and ("," in d["t"] or "." in d["t"] or d["t"] == "0")
                 and abs((d["h0"] + d["h1"]) / 2 - mitte[-1]) < halb)
    rk = rks[len(rks) // 2] + 3 if rks else mitte[-1] + halb  # rechte Kante der letzten Zahlenspalte

    kopf_modus = [False]

    def spalte(d):
        c = (d["h0"] + d["h1"]) / 2
        if d["h0"] > rk + 1 and not kopf_modus[0]:
            return breite - 1  # beginnt rechts der letzten Zahlenspalte: Text
        if c < links:
            return max([i for i, s in enumerate(starts) if s <= d["h0"] + 3] or [0])
        if ZAHL.match(d["t"]) and c <= rechts or c <= rechts - halb:
            return n_l + min(range(n_j), key=lambda i: abs(mitte[i] - c))
        return breite - 1

    def zeile_zellen(z, kopf=False):
        kopf_modus[0] = kopf
        row = [""] * breite
        vor, vj = None, None
        for d in z:
            j = spalte(d)
            if kopf and d["t"] in ("Plan", "Ergebnis", "Finanzplan", "Ansatz", "Ist"):
                j = n_l + min(range(n_j), key=lambda i: abs(mitte[i] - (d["h0"] + d["h1"]) / 2))
            # Text, der aus einer Textspalte in den Zahlenbereich hineinläuft, bleibt in seiner Zelle
            if (n_l <= j < n_l + n_j and not ZAHL.match(d["t"]) and vor is not None
                    and d["h0"] - vor["h1"] < 6 and (vj < n_l or vj == breite - 1)):
                j = vj
            # Klammerzusätze wie „(VE 550,0)“ bleiben zusammen
            if (vor is not None and not kopf and d["h0"] - vor["h1"] < 6 and not ZAHL.match(vor["t"])
                    and n_l <= vj < n_l + n_j and not ZAHL.match(d["t"])):
                j = vj
            # zweiter Wert in derselben Zahlenspalte ist Beginn des Bemerkungstexts (z. B. „0,0 2. BA“)
            if n_l <= j < n_l + n_j and row[j] and vj == j and not kopf:
                j = breite - 1
            row[j] = (row[j] + " " + d["t"]).strip()
            vor, vj = d, j
        return row

    out = [f"Titel: {' '.join(d['t'] for d in z)}" for z in titel_zeilen]
    if kopf_zeilen:
        kopf = [""] * breite
        for z in kopf_zeilen:
            for j, x in enumerate(zeile_zellen(z, kopf=True)):
                kopf[j] = (kopf[j] + " " + x).strip()
    else:
        kopf = ["(Spalten wie Vorseite)"] + [""] * (breite - 1)
    body = [ve_zusammen(zeile_zellen(z), n_l, n_j) for z in body_zeilen]
    kollision = [x for r in body for x in r[n_l:n_l + n_j]
                 if len(x.split()) > 1 and all(ZAHL.match(t) for t in x.split())]
    if kollision:
        print("Kollision", ANL_SEITE[0], kollision[:4])
    kollision = len(kollision)
    out += ["| " + " | ".join(md_zelle(x) for x in kopf) + " |", "|" + "---|" * breite]
    out += ["| " + " | ".join(md_zelle(x) for x in r) + " |" for r in body]
    return "\n".join(out), kollision


def kopf_vor(pn, y):
    """Kontext der letzten Vorbericht-Überschrift vor Position (Seite, y)."""
    best = None
    for k in KOEPFE:
        if (k[0], k[1]) <= (pn, y):
            best = k
    return best


def titel_ueber(page, top):
    """Kursive/kleine Tabellenüberschrift direkt über der Tabelle (max. 30 pt)."""
    zeilen = [l for l in page.extract_text_lines()
              if top - 30 < l["bottom"] <= top + 1 and l["text"].strip()]
    return zeilen[-1]["text"].strip() if zeilen else None


tab_stat = Counter()
with pdfplumber.open(PDF) as pdf:
    for pn in range(VB_VON, VB_BIS + 1):
        page = pdf.pages[pn - 1]
        for t in page.find_tables():
            md = md_tabelle(t.extract())
            if not md:
                tab_stat["vb_verworfen_1spaltig"] += 1
                continue
            k = kopf_vor(pn, t.bbox[1])
            c = k[2] if k else {"th": None, "budget": None, "nr": None, "name": None}
            titel = titel_ueber(page, t.bbox[1])
            ueb = (k[3] if k else "Vorbericht") + (f" – {titel}" if titel else "")
            rec(pn, "Vorbericht", "Tabelle", ueb, md, th=c["th"], budget=c["budget"],
                nr=c["nr"], name=c["name"])
            tab_stat["vb_tabellen"] += 1

# Anlagen 1-4 zum Vorbericht (S. 75-102): Querformat; Zellen über Wortpositionen (pdftotext -bbox) je Spalte
ANLAGEN = [(75, 91, "Anlage 1 – Erhaltungsaufwand 2022 bis 2026 - Hoch- und Tiefbau"),
           (92, 98, "Anlage 2 – Investitionsprogramm 2022 bis 2026 - Hoch- und Tiefbau inkl. Zuwendungen an Dritte"),
           (99, 101, "Anlage 3 – Investitionen bewegliches Anlagevermögen"),
           (102, 102, "Anlage 4 – Zuweisungen und Zuschüsse an Vereine und Verbände einschließlich Projektförderung")]
for von, bis, name in ANLAGEN:
    for pn in range(von, bis + 1):
        ANL_SEITE[0] = pn
        md, koll = anlage_tabelle(pn, von)
        tab_stat["anlagen_kollisionen"] += koll
        rec(pn, "Vorbericht", "Tabelle", f"{name} – Seite {pn - von + 1}/{bis - von + 1}", md)
        tab_stat["anlagen_seiten"] += 1

# Bildtabellen und Grafiken: von Hand aus dem Seitenbild gelesen (Seitenrender geprüft, 16.12.2026)
ABBILDUNGEN = [
    (21, None, "Abbildung", "Entwicklung Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad EöB–2021 [aus Grafik abgelesen]",
     "Liniendiagramm, y-Achse „Prozent“ (0–80), x-Achse EöB, 2010–2021. Reihen: Eigenkapitalquote I (steigt von ca. 55 auf ca. 78), "
     "Fremdkapitalquote (fällt von ca. 43 auf ca. 21), Verschuldungsgrad (fällt von ca. 78 auf ca. 26). Werte 2014–2021 exakt in der Tabelle „Bilanzkennzahlen“ derselben Seite."),
    (22, None, "Abbildung", "Struktur der Erträge 2023 (Kreisdiagramm, ohne Werte)",
     "Kreisdiagramm ohne Zahlenangaben. Segmente: Zuwendungen und allgemeine Umlagen (größter Anteil), Privatrechtl. Leistungsentgelte, Kostenerstattungen und -umlagen, "
     "Öffentlich-rechtliche Leistungsentgelte, Sonstige Transfererträge, Sonstige ordentliche Erträge, Finanzerträge, Steuern und ähnliche Abgaben. Werte in der Tabelle derselben Seite."),
    (23, None, "Abbildung", "Struktur der Aufwendungen 2023 (Kreisdiagramm, ohne Werte)",
     "Kreisdiagramm ohne Zahlenangaben. Segmente: Transferaufwendungen (größter Anteil), Sonstige ordentliche Aufwendungen, Personalaufwendungen, Aufwendungen für Sach- und Dienstleistungen, "
     "Bilanzielle Abschreibungen, Zinsen und sonstige Finanzaufwendungen. Werte in der Tabelle derselben Seite."),
    (30, None, "Abbildung", "Verschuldung 2016–Plan 2023 (Flächendiagramm) [aus Grafik abgelesen]",
     "Flächendiagramm „Verschuldung“ in TEUR, x-Achse 2016–2021, Plan 2022, Plan 2023: Rückgang von ca. 59.000 (2016) auf ca. 48.000 (2019), danach etwa gleichbleibend bei ca. 48.000–48.600. "
     "Exakte Werte in der Tabelle „Entwicklung der Verschuldung“ derselben Seite."),
    (30, None, "Abbildung", "Schuldendienst Tilgung und Zinsen 2016–Plan 2023 (Säulendiagramm)",
     "Gestapelte Säulen Tilgung und Zinsen in TEUR, 2016–2021, Plan 2022, Plan 2023. Werte wie Tabelle „Entwicklung des Schuldendienstes (ordentliche Tilgung)“ derselben Seite."),
    (33, None, "Tabelle", "Abbildung 2 – Planstellen und Stellen 2023 gesamt [Bildtabelle, abgeschrieben]",
     "| Stellenart | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |\n|---|---|---|---|---|---|---|\n"
     "| Planstellen Beamte | 148,150 | 147,150 | 143,000 | 141,000 | 141,000 | 135,000 |\n"
     "| Planstellen Beamte Sondervermögen | 9,850 | 8,850 | 9,000 | 8,000 | 8,000 | 6,000 |\n"
     "| Stellen Beschäftigte | 770,616 | 754,766 | 754,591 | 757,141 | 783,191 | 798,146 |\n"
     "| Stellen Beschäftigte Sondervermögen | 1,000 | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 |\n"
     "| Dauerstellen gesamt | 929,616 | 910,766 | 906,591 | 906,141 | 932,191 | 939,146 |\n"
     "| davon - Zeitausgleichsanteile (40h auf 39h) | x | x | x | x | x | 3,955 |\n"
     "| davon - neue Dauerstellen | 29,500 | 0,000 | 0,000 | 0,000 | 26,050 | 4,000 |\n"
     "| davon - Stellenpool (Auslernerstellen) | 6,700 | 5,500 | 5,000 | 10,000 | 10,000 | 10,000 |\n"
     "| davon - BEM-Stellen | 0,000 | 0,000 | 6,000 | 6,000 | 6,000 | 7,000 |\n"
     "| nachrichtlich: Ist-Besetzung der Soll-Stellen (jeweils zum 30.06. des Vorjahres) | 828,076 | 810,265 | 818,981 | 809,798 | 824,299 | 832,611 |\n"
     "| anteilige Besetzung | 89,08% | 88,97% | 90,34% | 89,37% | 88,43% | 89,32% |"),
    (36, None, "Tabelle", "Abbildung 3 - Entwicklung der befristeten Stellen und Projektstellen (Stand 07/2022) [Bildtabelle, abgeschrieben]",
     "| Stellenart | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |\n|---|---|---|---|---|---|---|\n"
     "| befristete Stellen – haushaltsfinanziert | 10,600 | 27,500 | 26,100 | 38,800 | 27,500 | 34,090 |\n"
     "| Einarbeitungsstellen (inkl. ATZ) | 0,000 | 8,000 | 16,300 | 16,000 | 11,000 | 9,300 |\n"
     "| befristete Stellen | 10,600 | 35,500 | 42,400 | 54,800 | 38,500 | 43,390 |\n"
     "| (teil-)refinanzierte Projektstellen | 17,800 | 19,800 | 16,800 | 15,300 | 24,150 | 21,200 |"),
    (37, None, "Abbildung", "Abbildung 4 - verfügbare Personalkapazitäten in Arbeitstagen",
     "Kreisdiagramm „Personalkapazitäten in Arbeitstagen“ mit Datenbeschriftung: abzüglich unbesetzte Zeitanteile 25.578; abzüglich Krankentage (Wert 2021) 24.748; "
     "abzüglich Urlaubstage (Jahresdurchschnitt) 28.818; Verfügbare Personalkapazitäten (Netto) 155.248 [Beschriftung bei geringer Auflösung gelesen]."),
    (37, None, "Abbildung", "Abbildung 5 - altersbedingte Personalabgänge",
     "Säulendiagramm „Personalabgang durch Erreichen der Regelaltersgrenze“, y-Achse Anzahl der ausscheidenden Mitarbeiter, mit Datentabelle und Trendlinie. "
     "Ausscheidende Mitarbeiter: 2022: 6; 2023: 14; 2024: 15; 2025: 26; 2026: 18; 2027: 24; 2028: 21; 2029: 26; 2030: 36."),
    (46, "06", "Abbildung", "soziale Leistungen je Fall (Säulendiagramm) [aus Grafik abgelesen]",
     "Säulendiagramm, Ergebnis 2021, Plan 2022, Plan 2023. Reihen: Durchschnittl. Aufwendungen je Fall § 67 SGB XII (ca. 4.200 / 3.300 / 3.550), "
     "Durchschnittl. Aufwendungen je Bestattungsfall (ca. 1.750 / 1.250 / 2.000). Exakte Werte in der Tabelle „Grund- und Kennzahlen“ derselben Seite."),
    (47, "06", "Abbildung", "31161 – Jährliche soziale Leistungen (Säulendiagramm)",
     "Gestapelte Säulen Erg. 2020, Erg. 2021, Plan 2022, Plan 2023: Jährl. Soziale Leistungen bei Erwerbsminderung und Jährl. Soziale Leistungen im Alter. "
     "Werte wie Tabelle „Grund- und Kennzahlen“ derselben Seite (z. B. Plan 2023: 6.688.700 und 2.478.000 EUR)."),
    (47, "06", "Abbildung", "31161 – soziale Leistungen je Bedarfsgemeinschaft (Liniendiagramm)",
     "Linien Erg. 2020 – Plan 2023: Durchschnittl. soz. Leistungen je BG bei EM pro Monat (561,71 / 571,15 / 578,50 / 592,97) und je BG im Alter pro Monat "
     "(403,28 / 416,85 / 385,92 / 413,00), Werte wie Tabelle derselben Seite."),
    (49, "06", "Abbildung", "Transferaufwendungen Asyl (Säulendiagramm) [aus Grafik abgelesen]",
     "Säulen in TEUR: Ist 2019 ca. 6.600, Ist 2020 ca. 7.400, Ist 2021 ca. 7.400, Plan 2022 ca. 8.500, Plan 2023 ca. 15.400. "
     "Exakte Werte in der Tabelle „Entwicklung der Transferaufwendungen“ derselben Seite."),
    (59, "07", "Abbildung", "Entwicklung der Höhe des Unterhaltsvorschusses",
     "Liniendiagramm mit Datenbeschriftung (EUR je Monat), Stichtage ab Juli 2017, ab Jan. 2018, ab Jan. 2019, ab Juli 2019, ab Jan. 2020, ab Jan. 2021, ab Jan. 2022. "
     "Kinder von 0 bis 5 Jahren: 150, 154, 160, 150, 165, 174, 177. Kinder von 6 bis 11 Jahren: 201, 205, 212, 202, 228, 232, 236. "
     "Kinder von 12 bis 17 Jahren: 268, 273, 282, 272, 293, 309, 314."),
    (70, "09", "Abbildung", "Abfallmengen 2014–2021 in t (Liniendiagramm) [aus Grafik abgelesen]",
     "Liniendiagramm, y-Achse t, 2014–2021. Restabfall: 2016 ca. 24.300, 2017 ca. 21.400, 2018–2019 ca. 21.100, 2020 ca. 21.900, 2021 ca. 22.200. "
     "Baum- und Strauchschnitt: 2015 ca. 17.000, 2016 ca. 15.600, 2017 ca. 14.800, 2018 ca. 13.300, 2019 ca. 14.300, 2020 ca. 15.500, 2021 ca. 18.100. "
     "Sperrmüll: von ca. 8.700 (2014) auf ca. 11.400 (2020/2021). Papier, Pappe, Kartonagen: ca. 10.100–10.500. „gelbe Tonne“: ca. 9.000–9.800. "
     "Bioabfall: ca. 2.700–3.800 (steigend). Flurberäumung (Siedlungsabfälle): ca. 300–400."),
]
for pn, th, abschnitt, ueb, text in ABBILDUNGEN:
    k = kopf_vor(pn, 10_000)
    c = k[2] if k else {"th": None, "budget": None, "nr": None, "name": None}
    rec(pn, "Vorbericht", abschnitt, ueb, text, th=c["th"], budget=c["budget"], nr=c["nr"], name=c["name"])
    tab_stat["abbildungen_bildtabellen"] += 1
print(dict(tab_stat))

# TH-Bezeichnung auf Seiten, deren Kopf sie nicht lesbar trennt, aus den übrigen Seiten ergänzen
th_voll = {}
for r in rows:
    if r["ebene"] == "Produkt" and r["th"] and " " in r["th"]:
        th_voll.setdefault(r["th"][:2], Counter())[r["th"]] += 1
for r in rows:
    if r["ebene"] == "Produkt" and r["th"] in th_voll:
        r["th"] = th_voll[r["th"]].most_common(1)[0][0]

# Einheitliche Feldauslegung (/mnt/project-files/texte/SCHEMA_EINHEITLICH.md, Referenz PR #229):
# ebene = Fundort, th = zweistellige Nummer, budget = Kennziffer
for r in rows:
    if r["ebene"] == "Budget":
        r["ebene"] = "Teilhaushalt"
    if r["th"]:
        r["th"] = r["th"][:2]
    b = r["budget"] or ""
    m = re.search(r"Querbudget (\d\d-\d+)", b + " " + r["ueberschrift"])
    if m:
        r["budget"] = m.group(1)
    elif r["th"]:
        r["budget"] = r["th"]
    else:
        r["budget"] = None
    if r["produkt_nr"] and r["ebene"] == "Vorbericht":
        weitere = re.findall(r"\b(\d{5})\b", r["produkt_name"] or "")
        if weitere:
            r["produkt_nr"] = "; ".join([r["produkt_nr"]] + weitere)

with open(OUT, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

prods = {r["produkt_nr"] for r in rows if r["ebene"] == "Produkt"}
print(f"{len(rows)} Zeilen, {len(prods)} Produkte mit Text, Übersicht {len(uebersicht)} Produkte")
print(dict(stat), Counter(r["ebene"] for r in rows))
print("ohne Text:", sorted(set(uebersicht) - prods))
