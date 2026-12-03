"""Ergebnis- und Finanzpläne aus dem Haushaltsplan Teil I (SASKIA-Druck) → CSV.

Erfasst je Seite:
  - Gesamtergebnisplan, Gesamtfinanzplan                      (ebene 'gesamt')
  - Teilergebnisplan / Teilfinanzplan A je Teilhaushalt        (ebene 'budget')
  - Teilergebnisplan je Produkt inkl. Sachkonten               (ebene 'produkt' / 'konto')
  - Verpflichtungsermächtigungen (Spalte 7 im Teilfinanzplan, inkl. Zeile „VE-Vert“)

Spalten werden aus der Kopfzeile „1 2 3 4 5 6“ erkannt, Jahre aus „Haushaltsjahr JJJJ“:
  Sp. 1 = Ergebnis JJJJ-2 · Sp. 2 = Ansatz JJJJ-1 · Sp. 3 = Ansatz JJJJ · Sp. 4–6 = Finanzplanung JJJJ+1…+3
  Sp. 7 (nur Finanzplan) = Verpflichtungsermächtigung JJJJ; Zeile „VE-Vert“ = Fälligkeit der VE in JJJJ+1…+3

Aufruf: python3 -I scripts/extract_plaene.py <pdf> <dokument_id> <out.csv>
"""
import csv, re, sys, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, is_num, to_num, line_text

FIELDS = ["dokument_id", "seite", "plan", "ebene", "budget_kz", "produkt_nr", "sachkonto", "bereich",
          "zeile_nr", "position", "jahr", "art", "betrag_eur"]

SECTION_WORDS = {
    "Laufende Verwaltungstätigkeit": "lfd", "Investitiontstätigkeit": "inv", "Investitionstätigkeit": "inv",
    "Finanzierungstätigkeit": "fin",
}


def page_kind(ws):
    t = line_text(ws[:60])
    if re.search(r"\bTeilergebnisplan\b", t):
        return "Ergebnisplan", True
    if re.search(r"\bTeilfinanzplan\b", t):
        return "Finanzplan", True
    if re.search(r"(^|\s)Ergebnisplan Haushaltsjahr", t):
        return "Ergebnisplan", False
    if re.search(r"(^|\s)Finanzplan Haushaltsjahr", t):
        return "Finanzplan", False
    return None, None


def header_columns(lns):
    """Sucht die Kopfzeile mit den Spaltennummern 1..6 (x>150). Liefert (top, [x1 je Spalte])."""
    for top, ws in lns:
        digs = [w for w in ws if re.fullmatch(r"[1-7]", w[0]) and w[1] > 150]
        if len(digs) >= 6 and [w[0] for w in digs[:6]] == list("123456"):
            return top, [w[2] for w in digs[:6]]
    return None, None


def column_edges(lns, head_top, head_x1):
    """Rechte Kanten der Wertespalten (rechtsbündig) aus den Zahlen der Seite bestimmen."""
    xs = [w[2] for top, ws in lns if top > head_top + 2 for w in ws if is_num(w[0]) and w[2] > head_x1[0] - 5]
    edges = []
    for hx in head_x1:
        cand = [round(x) for x in xs if hx - 2 <= x <= hx + 40]
        edges.append(collections.Counter(cand).most_common(1)[0][0] if cand else hx + 24)
    step = edges[5] - edges[4]
    ve = [round(x) for x in xs if x > edges[5] + step / 2]
    ve_edge = collections.Counter(ve).most_common(1)[0][0] if ve else edges[5] + step
    return edges, ve_edge


def assign(x1, edges, ve_edge):
    allx = edges + [ve_edge]
    d = [abs(x1 - e) for e in allx]
    i = d.index(min(d))
    return i + 1 if d[i] <= 12 else None


def parse(pdf, dok):
    allw = words(pdf)
    out = []
    state = {}  # über Seitenumbrüche: plan, budget, produkt, zeile, bereich
    for pno, ws in enumerate(allw, start=1):
        if not ws:
            continue
        plan, teil = page_kind(ws)
        if not plan:
            state = {}
            continue
        txt = line_text(ws[:80])
        m = re.search(r"Haushaltsjahr (\d{4})", txt)
        hj = int(m.group(1))
        mb = re.search(r"Teilhaushalt (\d{2}(?:-\d)?)", txt)
        mp = re.search(r"Produkt (\d{2})-(\d{5})", txt)
        budget = mb.group(1) if mb else None
        produkt = mp.group(2) if mp else None
        ebene = "produkt" if produkt else ("budget" if budget else "gesamt")
        lns = lines(ws)
        head_top, head_x1 = header_columns(lns)
        if head_top is None:
            continue  # Beschreibungs- oder Kennzahlenseite
        edges, ve_edge = column_edges(lns, head_top, head_x1)
        key = (plan, budget, produkt)
        if state.get("key") != key:
            state = {"key": key, "zeile": None, "konto": None, "bereich": "lfd" if plan == "Finanzplan" else None}
        label_x0 = min((w[1] for top, l in lns if top > head_top for w in l[:1]
                        if re.fullmatch(r"\d{1,2}", w[0]) and w[1] < head_x1[0] - 60), default=None)
        cur = None  # aktueller Zeilenanker (dict)
        for top, l in lns:
            if top <= head_top + 2:
                continue
            t = line_text(l)
            if t.startswith("C:\\") or t.startswith("aktive Optionen") or "SASKIA" in t:
                continue
            if t.startswith("Nachrichtlich"):
                cur = None
                state["stop"] = True
                break
            vals = [(assign(w[2], edges, ve_edge), w) for w in l if is_num(w[0]) and w[1] > head_x1[0] - 70]
            vals = [(c, w) for c, w in vals if c]
            lab = [w for w in l if w not in [v[1] for v in vals]]
            labt = line_text(lab).strip()
            first = lab[0] if lab else None
            anchor = None
            if first and label_x0 is not None and re.fullmatch(r"\d{1,2}", first[0]) and abs(first[1] - label_x0) < 15:
                anchor = {"typ": "zeile", "nr": int(first[0]),
                          "label": re.sub(r"^\d{1,2}\s*[+=\-]?\s*", "", labt)}
            elif first and re.fullmatch(r"\d{6}", first[0]) and len(lab) > 1 and lab[1][0] == "-":
                anchor = {"typ": "konto", "nr": first[0], "label": re.sub(r"^\d{6}\s*-\s*", "", labt)}
            elif labt in SECTION_WORDS:
                state["bereich"] = SECTION_WORDS[labt]
                state["last_nr"] = 0
                continue
            elif labt in ("Einzahlungen", "Auszahlungen"):
                continue
            if anchor:
                if anchor["typ"] == "zeile":
                    state["zeile"] = anchor
                    if plan == "Finanzplan" and anchor["nr"] == 1 and state.get("last_nr", 0) >= 16:
                        # neuer Abschnitt ohne erkannte Überschrift: lfd -> inv -> fin
                        state["bereich"] = {"lfd": "inv", "inv": "fin"}.get(state["bereich"], state["bereich"])
                    state["last_nr"] = anchor["nr"]
                anchor["zeile"] = state["zeile"]
                anchor["bereich"] = state["bereich"]
                anchor["seite"] = pno
                anchor["vals"] = {}
                anchor["vert"] = {}
                out.append(anchor)
                cur = anchor
            elif cur is None and vals and out and out[-1].get("key") == key:
                cur = out[-1]
            if not vals:
                if cur is not None and labt and not anchor:
                    cur["label"] = (cur["label"] + " " + labt).strip()
                continue
            if cur is None:
                continue
            if "VE-Vert" in t:
                for c, w in vals:
                    cur["vert"][c] = to_num(w[0])
                continue
            for c, w in vals:
                if c in cur["vals"]:
                    continue
                cur["vals"][c] = to_num(w[0])
            if not anchor and labt and not labt.startswith("<-"):
                cur["label"] = (cur["label"] + " " + labt).strip()
            cur["key"] = key
        for a in out:
            a.setdefault("key", key)
            a.setdefault("ctx", (plan, ebene, budget, produkt, hj))
    return out


def rows(anchors, dok):
    for a in anchors:
        plan, ebene, budget, produkt, hj = a["ctx"]
        z = a["zeile"]
        if a["typ"] == "konto":
            e, konto, pos = "konto", a["nr"], a["label"]
        else:
            e, konto, pos = ebene, None, a["label"]
        pos = re.sub(r"\s+", " ", pos).strip()
        cols = {1: (hj - 2, "Ergebnis"), 2: (hj - 1, "Ansatz"), 3: (hj, "Ansatz"),
                4: (hj + 1, "Finanzplanung"), 5: (hj + 2, "Finanzplanung"), 6: (hj + 3, "Finanzplanung")}
        base = dict(dokument_id=dok, seite=a["seite"], ebene=e, budget_kz=budget, produkt_nr=produkt,
                    sachkonto=konto, bereich=a["bereich"], zeile_nr=z["nr"] if z else None, position=pos)
        if plan == "Finanzplan" and ebene == "gesamt" and z:
            base["bereich"] = ("lfd" if z["nr"] <= 16 else "inv" if z["nr"] <= 24 else
                               "fin" if z["nr"] <= 28 else "bestand")
        for c, v in sorted(a["vals"].items()):
            if c == 7:
                yield dict(base, plan="VE", jahr=hj, art="Ansatz", betrag_eur=v)
            else:
                y, art = cols[c]
                yield dict(base, plan=plan, jahr=y, art=art, betrag_eur=v)
        for c, v in sorted(a["vert"].items()):
            if c in (4, 5, 6):
                yield dict(base, plan="VE", jahr=cols[c][0], art="Fälligkeit", betrag_eur=v)


if __name__ == "__main__":
    pdf, dok, out = sys.argv[1:4]
    anchors = parse(pdf, dok)
    n = 0
    with open(out, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS)
        wr.writeheader()
        for r in rows(anchors, dok):
            wr.writerow(r)
            n += 1
    print(f"{out}: {n} Werte aus {len(anchors)} Zeilen")
