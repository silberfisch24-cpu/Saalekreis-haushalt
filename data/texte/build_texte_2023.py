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


def flush():
    if cur and any(z.strip() for z in cur[2]):
        c = cur[3]
        rec(cur[0], "Vorbericht", vb_abschnitt(cur[1]), cur[1], "\n".join(cur[2]),
            th=c["th"], budget=c["budget"], nr=c["nr"], name=c["name"])


with pdfplumber.open(PDF) as pdf:
    for pn in range(VB_VON, VB_BIS + 1):
        lines = pdf.pages[pn - 1].extract_text_lines(return_chars=True)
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
                cur[3] = dict(ctx)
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
        rec(pn, "Produkt", "Kennzahlen", "Grund- und Kennzahlen", kz_text, th=thv,
            budget=budget, nr=nr, name=name)
    stat["produkt_textseiten"] += 1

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
