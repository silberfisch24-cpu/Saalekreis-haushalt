"""Tabellarische Anlagen des Haushaltsplans Teil I → CSV (eine Zeile je gedruckter Wertezeile).

Erfasste Anlagen (Seitenbereich über die Überschrift erkannt, daher jahresunabhängig):
  Anl1_Zuschuesse         Zuweisungen und Zuschüsse einschl. Projektförderung (EUR)
  Anl2_Erhaltung          Erhaltungsaufwand Hoch- und Tiefbau (TEUR)
  Anl3_Investitionen      Investitionsprogramm Hoch- und Tiefbau (TEUR)
  Anl4_BeweglichesAV      Investitionen bewegliches Anlagevermögen (EUR)
  VE_Uebersicht           Übersicht der aus VE voraussichtlich fällig werdenden Auszahlungen (EUR)
  Verbindlichkeiten       Übersicht über den voraussichtlichen Stand der Verbindlichkeiten (EUR)
  Ruecklagen              Übersicht über den voraussichtlichen Stand der Rücklagen (TEUR)
  Fraktionen              Zuwendungen an Fraktionen (EUR)

Vorgehen: Spaltenköpfe = Jahreszahlen im Kopfbereich; Werte = Zahlen, deren rechte Kante einer Jahresspalte
zugeordnet werden kann. Textzeilen ohne Werte werden der vertikal nächsten Wertezeile zugeordnet
(umbrochene Bezeichnungen), Zeilen mit Kennung am linken Rand (Produkt/Projekt/Objekt) bilden den Kontext.
Kennungen (Produkt, Sachkonto, Maßnahme) werden aus Text und Kontext gelesen; der Originaltext bleibt erhalten.

Aufruf: python3 -I scripts/extract_anlagen.py <pdf> <dokument_id> <outdir>
Ausgabe: anlagen_zeilen.csv (Zeilen) und anlagen_werte.csv (Werte, betrag_eur bereits in EUR)
"""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text, is_num, to_num

ANLAGEN = [  # (kürzel, Titel-Regex, plan, Faktor in EUR)
    ("Anl1_Zuschuesse", r"Zuweisungen und Zuschüsse des Landkreises", "Zuschuss", 1),
    ("Anl2_Erhaltung", r"Erhaltungsaufwand 20\d\d ?(bis|-) ?20\d\d", "Erhaltung", 1000),
    ("Anl3_Investitionen", r"Investitionsprogramm 20\d\d (bis|-) 20\d\d", "Investition", 1000),
    ("Anl4_BeweglichesAV", r"Investitionen bewegliches Anlagevermögen", "Investition", 1),
    ("VE_Uebersicht", r"Übersicht über die aus Verpflichtungsermächtigungen", "VE", 1),
    ("Verbindlichkeiten", r"Stand der Verbindlichkeiten", "Bilanz", 1),
    ("Ruecklagen", r"Stand der Rücklagen", "Bilanz", 1000),
    ("Fraktionen", r"Zuwendungen an Fraktionen", "Zuschuss", 1),
]
ENDE = r"^(Produktübersicht|Gesamthaushalt|Stellenplan|Ergebnisplan|Teilergebnisplan)"
YEAR = re.compile(r"^\(?(20\d\d)\s?\)?:?$")
ZWISCHEN = re.compile(r"^(Gesamtausgaben|Zuwendungen|Zuschuss|Ausgaben)\b[^:]{0,40}:$")  # Anl. 4: „Zuschuss Schulen:“
BLOCK = re.compile(r"^(54211\.)?\d\d\.(\d{4,5})?$")  # Tiefbau-Maßnahmenkopf: „02.0050“, „02.“, „54211.02.0016“
SUMME = re.compile(r"(gesamt|Summe|Zwischensumme|insgesamt)\b", re.I)
ZFIELDS = ["zeile_id", "dokument_id", "seite", "anlage", "kontext", "bezeichnung", "bemerkung", "produkt_nr",
           "sachkonto", "massnahme_nr", "zeilentyp"]
WFIELDS = ["zeile_id", "dokument_id", "seite", "anlage", "plan", "jahr", "art", "spalte", "betrag_eur", "roh"]


def page_ranges(W):
    """Seitenbereiche der Anlagen anhand der Überschriften (erste 12 Zeilen der Seite)."""
    starts = []
    for pno, ws in enumerate(W, 1):
        head = " ".join(line_text(l) for _, l in lines(ws)[:12])
        if re.search(r"Inhaltsverzeichnis|Seiten? \d", head) and pno < 10:
            continue
        for k, rx, plan, f in ANLAGEN:
            if re.search(rx, head) and (not starts or starts[-1][0] != k):
                starts.append((k, pno, plan, f))
    out = []
    for i, (k, p, plan, f) in enumerate(starts):
        end = starts[i + 1][1] - 1 if i + 1 < len(starts) else p
        # Ende: nächste Seite mit fremder Überschrift
        q = p
        while q < end:
            head = " ".join(line_text(l) for _, l in lines(W[q])[:4])
            if re.search(ENDE, head.split(" ", 1)[-1]) or not W[q]:
                break
            q += 1
        out.append((k, p, q, plan, f))
    return out


def header(lns, k):
    """Jahresspalten: Liste [x0, x1, jahr, art_label] aus dem Kopfbereich (Titelzeilen mit 'bis'/'Haushaltsjahr' ausgenommen)."""
    TITEL = re.compile(r"Investitionsprogramm|Erhaltungsaufwand|Haushaltsplan|Haushaltsjahr \d|\bbis\b|Stand \d")
    cand = []
    for top, l in lns[:25]:
        t = line_text(l)
        ys = [(i, w) for i, w in enumerate(l) if YEAR.match(w[0])]
        if ys and not TITEL.search(t):
            cand.append((top, l, ys))
    main = [c for c in cand if len(c[2]) >= 2] or ([c for c in cand] if k in ("Verbindlichkeiten", "Ruecklagen") else [])
    if not main:
        return [], None
    mtop = main[0][0]
    # Spalte „Bemerkungen“: Jahreszahlen rechts davon stehen im Erläuterungstext, nicht im Tabellenkopf
    bem_x = min((w[1] for top, l in lns[:25] if abs(top - mtop) <= 22 for w in l if w[0].startswith("Bemerkung")),
                default=10 ** 6)
    cols, head_bottom = [], None
    for top, l, ys in cand:
        if abs(top - mtop) > 22:
            continue
        for i, w in ys:
            if w[1] >= bem_x - 2:
                continue
            lab = l[i - 1][0] if i > 0 and w[1] - l[i - 1][2] < 8 else ""
            cols.append([w[1], w[2], int(YEAR.match(w[0]).group(1)), lab])
        head_bottom = max(head_bottom or 0, top)
    cols.sort()
    uniq = []
    for c in cols:
        if uniq and abs(uniq[-1][1] - c[1]) < 12:
            if c[3] and not uniq[-1][3]:
                uniq[-1][3] = c[3]
            continue
        uniq.append(c)
    return uniq, head_bottom


def art_of(c, hj, plan):
    if plan == "Bilanz":
        return "Bestand"
    if plan == "VE":
        return "Ansatz" if c[2] == hj else "Fälligkeit"
    if c[3] == "Ergebnis" or c[2] < hj - 1:
        return "Ergebnis"
    return "Finanzplanung" if c[2] > hj else "Ansatz"


def ids(text):
    t = text.replace(" - ", "-").replace(" -", "-").replace("- ", "-")
    p = re.search(r"(?<![\d.])([1-6]\d{4})(?![\d,])", t)
    # Sachkonto frei stehend oder als „Produkt.Sachkonto“ (11111.531800, 11171.Q096100)
    s = re.search(r"(?:(?<=\d{5}\.)|(?<![\d.]))Q?(\d{6})(?![\d,])", t)
    m = re.search(r"(?<![\d])(\d{2}\.\d{4,5})(?![\d,])", t)
    return (p.group(1) if p else None, s.group(1) if s else None, m.group(1) if m else None)


def parse(pdf, dok, hj=None):
    W = words(pdf)
    if hj is None:
        hj = next(int(m.group(1)) for ws in W[:5] for m in [re.search(r"Haushaltsplan (20\d\d)", line_text(ws))] if m)
    zeilen, werte = [], []
    zid = 0
    for k, p0, p1, plan, faktor in page_ranges(W):
        cols_prev = None
        kontext = None
        for pno in range(p0, p1 + 1):
            lns = lines(W[pno - 1])
            cols, hb = header(lns, k)
            if len(cols) < 1:
                cols, hb = cols_prev, 0
            if not cols:
                continue
            cols_prev = cols
            # rechte Kanten der Wertespalten aus den Zahlen der Seite (Cluster), in Reihenfolge den Jahren zuordnen
            xs = sorted(w[2] for top, l in lns if hb is None or top > hb + 1 for i, w in enumerate(l)
                        if is_num(w[0]) and w[1] > cols[0][0] - 80 and not (i > 0 and l[i - 1][0] == "VE")
                        and not re.fullmatch(r"\d|0\d", w[0]))
            cl = []
            for x in xs:
                if cl and x - cl[-1][-1] <= 10:
                    cl[-1].append(x)
                else:
                    cl.append([x])
            cl = [c for c in cl if len(c) >= 2]
            edges = [max(set(round(v) for v in c), key=[round(v) for v in c].count) for c in cl]
            if len(edges) > len(cols):  # ggf. Ausreißer: die len(cols) stärksten Cluster behalten
                keep = sorted(sorted(range(len(cl)), key=lambda i: -len(cl[i]))[:len(cols)])
                edges = [edges[i] for i in keep]
            if len(edges) == len(cols):
                cols = [c[:] for c in cols]
                for c, e in zip(cols, edges):
                    c[1] = e
            elif edges:
                # weniger Cluster als Spalten: Cluster der Kopfspalte links davon zuordnen, Rest mit mittlerem Versatz
                cols = [c[:] for c in cols]
                offs, used = [], set()
                for e in edges:
                    left = [c for c in cols if c[1] <= e + 5 and id(c) not in used]
                    if left:
                        c = max(left, key=lambda c: c[1])
                        offs.append(e - c[1]); used.add(id(c)); c.append(e)
                off = sum(offs) / len(offs) if offs else 0
                for c in cols:
                    c[1] = c.pop() if len(c) == 5 else c[1] + off
            x_first = cols[0][0] - 60
            x_last = cols[-1][1] + 6
            # Erläuterungsspalte („Bemerkungen …“) beginnt rechts der letzten Wertespalte: Zahlen dort sind Text
            bem = [w[1] for top, l in lns[:25] for w in l if w[0].startswith("Bemerkung") and w[1] > cols[-1][1] - 5]
            if bem:
                x_last = min(x_last, min(bem) - 2)
            anchors, texts = [], []
            for top, l in lns:
                if hb is not None and top <= hb + 1:
                    continue
                t = line_text(l)
                if re.fullmatch(r"\d{1,3}", t) or t.startswith("Anlage") or "SASKIA" in t:
                    continue
                if len(l) >= 3 and all(re.fullmatch(r"\d|EUR", w[0]) for w in l):
                    continue  # Spaltennummern-Zeile
                vals = []
                for i, w in enumerate(l):
                    if not is_num(w[0]) or w[2] < x_first or w[1] > x_last or re.fullmatch(r"0\d", w[0]):
                        continue
                    if i > 0 and l[i - 1][0] == "VE":
                        continue  # VE-Hinweis im Investitionsprogramm, bleibt im Text
                    c = min(cols, key=lambda c: abs(c[1] - w[2]))
                    tol = 14 if ("," in w[0] or "." in w[0] or w[0] == "0") else 4
                    if abs(c[1] - w[2]) <= tol:
                        vals.append((c, w))
                if vals:
                    anchors.append(dict(top=top, l=l, vals=vals, extra=[]))
                else:
                    texts.append((top, l))
            # Tiefbau (Anl. 2 S. 103 ff., Anl. 3 S. 110 ff.): Blocksatz je Maßnahme. Die Kopfzeile „02.0050 K 2151 …“ bzw.
            # „54211.02.0016 K 2119 …“ eröffnet den Block; alle Zeilen bis zur nächsten Kopfzeile gehören zur Maßnahme.
            blocks = sorted(top for top, l in lns if (hb is None or top > hb + 1) and l and l[0][1] < 60
                            and BLOCK.match(l[0][0])) if k in ("Anl2_Erhaltung", "Anl3_Investitionen") else []
            if blocks:
                hdr_last = next(line_text(l) for top, l in lns if top == blocks[-1])
                blk = lambda top: max([b for b in blocks if b <= top + 1], default=None)
                for top, l in texts:
                    if not anchors:
                        continue
                    b = blk(top)
                    if top in blocks:  # Kopfzeile: Kontext ab der ersten Wertezeile des Blocks
                        nxt = [a for a in anchors if blk(a["top"]) == b]
                        if nxt:
                            min(nxt, key=lambda a: a["top"]).setdefault("ctx_before", []).append((top, line_text(l)))
                        continue
                    same = [a for a in anchors if blk(a["top"]) == b]
                    above = [a for a in same if a["top"] < top]
                    below = [a for a in same if a["top"] > top]
                    if above and (not below or k == "Anl3_Investitionen"):
                        max(above, key=lambda a: a["top"])["extra"].append((top, l))  # Fortsetzung der Erläuterung
                    elif below:
                        min(below, key=lambda a: a["top"])["extra"].append((top, l))  # Text vor der Wertezeile
                for a in anchors:
                    if a["top"] in blocks:  # Kopfzeile trägt selbst Werte
                        a.setdefault("ctx_before", []).append((a["top"], line_text(a["l"])))
                    a["block"] = blk(a["top"])
                texts = []
            for top, l in texts:
                if not anchors:
                    continue
                t = line_text(l)
                if not t.startswith("HH-Vermerk"):
                    # S. 98: Überschrift „VG Kirchplan Querfurt - 13“ überlappt die HH-Vermerk-Zeile; pdfplumber mischt
                    # die Zeichen („- 1 H3H-Vermerk: …“). Ziffern zurück an die Überschrift, Vermerktext abtrennen.
                    t = re.sub(r"\s*H(\d*)H-Vermerk:.*$", r"\1", t)
                a = min(anchors, key=lambda a: abs(a["top"] - top))
                if k == "Anl4_BeweglichesAV" and l and l[0][1] > x_last - 4:
                    # Anl. 4: reine Bemerkungszeile setzt die Bemerkung der Wertezeile darüber fort (oben bündig,
                    # S. 114 „Erwerb Geräte KatS …“ gehört zu 082100, nicht zur nächsten Zeile). Ausnahme: zweizeilige,
                    # mittig gesetzte Bemerkung beginnt knapp über ihrer Wertezeile (S. 114 Burg Querfurt, 3 pt).
                    nah = [b for b in anchors if 0 < b["top"] - top <= 4]
                    oben = [b for b in anchors if b["top"] < top - 1]
                    if not nah and oben:
                        max(oben, key=lambda b: b["top"])["extra"].append((top, l))
                        continue
                left = l[0][1] < x_first - 120 if len(l) else False
                pid = ids(line_text(l))
                # Kontextzeile: Kennung am linken Rand und nächste Wertezeile liegt nicht direkt daneben
                # Anl. 2: Objektüberschrift ohne Kennung (Schule, Museum …) am linken Rand, links der Kennungsspalte
                # (gilt ab der nächsten Wertezeile darunter, nicht für eine darüberstehende Summenzeile)
                objekt = k == "Anl2_Erhaltung" and l[0][1] < 34 and not pid[1] and \
                    not t.startswith(("HH-Vermerk", "Sachkonto"))
                below = [b for b in anchors if b["top"] - top > 4]
                if objekt and below:
                    min(below, key=lambda b: b["top"]).setdefault("ctx_before", []).append((top, t))
                elif (pid[0] or pid[2] or re.match(r"^(VG|Teilhaushalt|\d{5} B\d\d)", t)) and \
                        a["top"] - top > 4 and l[0][1] < x_first - 150:
                    a.setdefault("ctx_before", []).append((top, t))
                elif abs(a["top"] - top) <= 13:
                    a["extra"].append((top, l))
            for a in sorted(anchors, key=lambda a: a["top"]):
                for top, ct in a.get("ctx_before", []):
                    kontext = ct
                vw = [w for _, w in a["vals"]]
                bez, bem = [], []
                for top, l in sorted(a["extra"] + [(a["top"], a["l"])], key=lambda x: x[0]):
                    for w in l:
                        if w in vw:
                            continue
                        (bem if w[1] > x_last - 4 else bez).append(w[0])
                bez_t = re.sub(r"^[()]+\s+", "", " ".join(bez).strip())  # Klammerreste aus Grafikelementen
                typ = "Summe" if SUMME.search(bez_t) or ZWISCHEN.match(bez_t) else "Detail"
                ctx = kontext  # im Blocksatz vor der ersten Kopfzeile: Fortsetzung der Maßnahme von der Vorseite
                if "block" in a and (SUMME.search(bez_t) or re.match(r"^VE\b", bez_t)):
                    ctx = None  # Gesamtsumme bzw. VE-Gesamtvermerk: keiner Maßnahme zugeordnet
                pr, sk, mn = ids(bez_t)
                kp, ks, km = ids(ctx or "")
                if "block" in a and ctx:
                    mn = km  # Maßnahme = Kopfzeile des Blocks
                zid += 1
                zeilen.append(dict(zeile_id=zid, dokument_id=dok, seite=pno, anlage=k, kontext=ctx,
                                   bezeichnung=bez_t, bemerkung=" ".join(bem).strip() or None,
                                   produkt_nr=pr or kp, sachkonto=sk or ks, massnahme_nr=mn or km, zeilentyp=typ))
                for c, w in a["vals"]:
                    werte.append(dict(zeile_id=zid, dokument_id=dok, seite=pno, anlage=k, plan=plan, jahr=c[2],
                                      art=art_of(c, hj, plan), spalte=cols.index(c) + 1,
                                      betrag_eur=round(to_num(w[0]) * faktor, 2), roh=w[0]))
            if blocks:
                kontext = hdr_last  # letzte Maßnahme der Seite kann auf der Folgeseite weiterlaufen
    zeilentypen_anl1(zeilen)
    zeilentypen_anl2(zeilen)
    zeilentypen_anl3(zeilen)
    zeilentypen_anl4(zeilen)
    return zeilen, werte


def zeilentypen_anl4(zeilen):
    """Bewegliches Anlagevermögen: Produktnummer steht nur in der ersten Zeile eines Produkts (mit Produktname);
    die Folgezeilen (nur Sachkonto/Maßnahme) gehören zum selben Produkt, auch über den Seitenwechsel. Summenzeilen
    („Gesamtausgaben Verwaltung:“ …) schließen den Abschnitt ab."""
    pr = None
    for z in zeilen:
        if z["anlage"] != "Anl4_BeweglichesAV":
            continue
        if z["zeilentyp"] != "Detail":
            pr = None
        elif z["produkt_nr"]:
            pr = z["produkt_nr"]
        elif pr and z["sachkonto"]:
            z["produkt_nr"] = pr


def zeilentypen_anl2(zeilen):
    """Erhaltungsaufwand: Finanzierungszeilen (Ertragskonto 4…, z. B. 414107 ÖGD-Pakt S. 97) sind nachrichtlich,
    nicht Teil des Aufwands; „Zuschuss“ der Schlussübersicht S. 102 (Werterhaltung gesamt − Erträge) ist eine Summe."""
    for z in zeilen:
        if z["anlage"] != "Anl2_Erhaltung":
            continue
        if z["zeilentyp"] == "Detail" and (z["sachkonto"] or "").startswith("4"):
            z["zeilentyp"] = "Nachrichtlich"
        elif z["bezeichnung"] == "Zuschuss":
            z["zeilentyp"] = "Summe"


def zeilentypen_anl1(zeilen):
    """Zuschussliste: „Gesamtzuschuss …“ und Obersummen mit folgender „darunter:“-Aufgliederung als 'Summe'
    (Obersumme 41431 = Σ der fünf darunter-Zeilen, S. 96); eingerückte Einzelposten ohne eigene Kennung stehen
    unter Produkt/Sachkonto der vorangehenden Zeile."""
    a1 = [z for z in zeilen if z["anlage"] == "Anl1_Zuschuesse"]
    eltern = None
    for i, z in enumerate(a1):
        b = z["bezeichnung"]
        if b.startswith("Gesamtzuschuss") or (i + 1 < len(a1) and a1[i + 1]["bezeichnung"].startswith("darunter:")):
            z["zeilentyp"] = "Summe"
        if z["produkt_nr"] or z["sachkonto"]:
            eltern = z
        elif z["zeilentyp"] == "Detail" and eltern:
            z["produkt_nr"], z["sachkonto"] = eltern["produkt_nr"], eltern["sachkonto"]
            z["kontext"] = eltern["bezeichnung"]


HB_ID = re.compile(r"\b\d{5}[.-]Q\d{6}[A-Z]?(?:[.-]\d{2}\.\d{4,5})?")


def zeilentypen_anl3(zeilen):
    """Investitionsprogramm: abgeleitete Zeilen als 'Summe' (Zuschuss je Maßnahme = Ausgaben − Zuweisungen,
    Rekapitulation Hochbau/Tiefbau nach Sachkonten), VE-Hinweiszeilen als 'Nachrichtlich'."""
    a3 = [z for z in zeilen if z["anlage"] == "Anl3_Investitionen"]
    for i, z in enumerate(a3[:-1]):
        # Hochbau: Objektüberschrift steht im Druck über der Kennungszeile der nächsten Maßnahme (z. B. S. 107
        # „SK "Prof. Otto Schmeil" Gröbers“ über 21621-…-01.0136); Text nach der letzten Kennung gehört zur Folgezeile
        ms = list(HB_ID.finditer(z["bezeichnung"]))
        rest = z["bezeichnung"][ms[-1].end():].strip() if ms else ""
        if rest and a3[i + 1]["seite"] - z["seite"] in (0, 1) and \
                not re.match(r"^(Zuschuss|Gesamtausgaben|Gesamteinnahmen)\b", a3[i + 1]["bezeichnung"]):
            z["bezeichnung"] = z["bezeichnung"][:ms[-1].end()].strip()
            if re.fullmatch(r"(Hoch|Tief)baumaßnahmen", rest):
                a3[i + 1]["kontext"] = a3[i + 1]["kontext"] or rest  # Abschnittsüberschrift, keine Objektbezeichnung
            else:
                a3[i + 1]["bezeichnung"] = f"{rest} {a3[i + 1]['bezeichnung']}".strip()
    for i, z in enumerate(a3):
        b = z["bezeichnung"]
        m = re.match(r"^Zuschuss (?!\w+ gesamt)(?!Hochbau$)(.+)$", b)
        if m and i + 1 < len(a3):
            # Überschrift des nächsten Objekts steht im Druck in derselben Zeile wie „Zuschuss“ der vorigen Maßnahme
            z["bezeichnung"] = b = "Zuschuss"
            a3[i + 1]["kontext"] = m.group(1)
        if b.startswith("Zuschuss") or re.match(r"^(Gesamtausgaben|Gesamteinnahmen) ", b) or \
                b == "Erwerb Grund und Boden/Gebäude":
            z["zeilentyp"] = "Summe"
        elif re.match(r"^VEs?\b", b) and not z["sachkonto"]:
            z["zeilentyp"] = "Nachrichtlich"
        if re.match(r"^Zuschuss \w+ gesamt", b):
            # Rekapitulation nach Sachkonten zwischen letzter Maßnahme („Zuschuss“) und Gesamtzeile
            j = i - 1
            while j >= 0 and a3[j]["seite"] == z["seite"] and a3[j]["bezeichnung"] != "Zuschuss":
                a3[j]["zeilentyp"] = "Summe"
                a3[j]["kontext"] = a3[j]["massnahme_nr"] = None  # Rekapitulation gehört zu keiner Maßnahme
                j -= 1


if __name__ == "__main__":
    pdf, dok, outdir = sys.argv[1:4]
    z, w = parse(pdf, dok)
    outdir = pathlib.Path(outdir)
    with open(outdir / "anlagen_zeilen.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=ZFIELDS); wr.writeheader(); wr.writerows(z)
    with open(outdir / "anlagen_werte.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=WFIELDS); wr.writeheader(); wr.writerows(w)
    import collections
    print(f"{len(z)} Zeilen, {len(w)} Werte", dict(collections.Counter(x['anlage'] for x in z)))
