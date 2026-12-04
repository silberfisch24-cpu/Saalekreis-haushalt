"""Produktebene aus dem Haushaltsplan Teil I (SASKIA-Druck): Stammdaten, Produktinformationen, Grund-/Kennzahlen.

Ausgaben (in <outdir>):
  produkte.csv      budget_kz, budget_bez, produkt_nr, bezeichnung, seite_von, seite_bis
  produktinfo.jsonl je Produkt und Abschnitt (Produktverantwortung, Personaleinsatz, Produktbeschreibung,
                    Auftragsgrundlage, Rechtsbindungsgrad, Zielgruppe, Ziele, Erläuterungen) mit Seiten
  kennzahlen.csv    Tabellen „Grundzahlen“/„Kennzahlen“ je Produkt: tabelle, kennzahl, einheit, jahr, art, wert, seite
                    (Jahre und Art so, wie sie im Tabellenkopf stehen)

Aufruf: python3 -I scripts/extract_produkte.py <pdf> <dokument_id> <outdir>
"""
import csv, json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text, is_num, to_num

HEADINGS = ["Produktbeschreibung", "Auftragsgrundlage", "Rechtsbindungsgrad", "Zielgruppe", "Ziele", "Erläuterungen"]
KZ_NUM = re.compile(r"^-?\d{1,3}(?:\.\d{3})*(?:,\d+)?%?$|^-?\d+(?:,\d+)?%?$")


def page_header(ws):
    t = line_text(ws[:60])
    mb = re.search(r"Teilhaushalt (\d{2}) (.+?) (?:Produkt|Ergebnis|Grundzahlen|<DOKMAPKEY)", t)
    mp = re.search(r"Produkt (\d{2})-(\d{5})\b", t)
    return mb, mp


def product_title(lns):
    """Produktbezeichnung = Text rechts von 'Produkt 07-36331 B07' (ggf. zweizeilig)."""
    for i, (top, l) in enumerate(lns):
        if len(l) >= 3 and l[0][0] == "Produkt" and re.fullmatch(r"\d{2}-\d{5}", l[1][0]):
            x = l[2][1]
            parts = [line_text(l[3:])] if re.fullmatch(r"B\d{2}", l[2][0]) else [line_text(l[2:])]
            for top2, l2 in lns[i + 1:i + 3]:
                if top2 - top < 14 and l2 and abs(l2[0][1] - l[3][1] if len(l) > 3 else 99) < 4:
                    parts.append(line_text(l2))
            return " ".join(parts).strip(), top
    return None, None


def find_header_digits(lns):
    for top, ws in lns:
        digs = [w for w in ws if re.fullmatch(r"[1-6]", w[0]) and w[1] > 150]
        if len(digs) >= 6 and [w[0] for w in digs[:6]] == list("123456"):
            return top
    return None


VERWORFEN = []


def kennzahl_tables(lns, pno):
    """Tabellen mit Kopf '... Einheit <Jahre>' parsen."""
    out = []
    i = 0
    while i < len(lns):
        top, l = lns[i]
        ein = [w for w in l if w[0] == "Einheit"]
        if not ein:
            i += 1
            continue
        ein = ein[0]
        tab = line_text([w for w in l if w[2] < ein[1]]).strip() or "Grundzahlen"
        # Jahres-/Spaltenköpfe in dieser und den Nachbarzeilen (±12 pt)
        heads = []
        HW = re.compile(r"20\d\d|Plan|Ergebnis|Ist|Soll")
        hlines = []
        for t2, l2 in lns[max(0, i - 2):i + 3]:
            right = [w for w in l2 if w[1] > ein[2]]
            if abs(t2 - top) > 16 or not right or not all(HW.fullmatch(w[0]) for w in right):
                continue
            if t2 != top and any(w[1] <= ein[2] and w[0] not in ("Grundzahlen", "Kennzahlen") for w in l2):
                continue
            hlines.append(right)
        words_h = [w for r in hlines for w in r]
        for r in hlines:
            for j, w in enumerate(r):
                if not re.fullmatch(r"20\d\d", w[0]):
                    continue
                if j > 0 and r[j - 1][0] in ("Plan", "Ergebnis", "Ist", "Soll") and w[1] - r[j - 1][2] < 8:
                    art = r[j - 1][0]
                else:
                    c = (w[1] + w[2]) / 2
                    lab = [x for x in words_h if not re.fullmatch(r"20\d\d", x[0])]
                    art = min(lab, key=lambda x: abs((x[1] + x[2]) / 2 - c))[0] if lab else "Plan"
                heads.append([(w[1] + w[2]) / 2, int(w[0]), art, w[2]])
        # Spaltenkopf ohne lesbares Jahr (z. B. Druckfehler „205“): Jahr aus Nachbarspalte ableiten
        for x in words_h:
            if x[0] in ("Ergebnis", "Plan") and heads and all(abs((x[1] + x[2]) / 2 - h[0]) > 15 for h in heads):
                nxt = min(heads, key=lambda h: h[0])
                if (x[1] + x[2]) / 2 < nxt[0]:
                    heads.append([(x[1] + x[2]) / 2, nxt[1] - 1, x[0] + "*", x[2] + 15])
        heads.sort()
        # Doppelungen entfernen
        hs = []
        for h in heads:
            if not hs or abs(hs[-1][0] - h[0]) > 8:
                hs.append(h)
        heads = hs
        if len(heads) < 2:
            i += 1
            continue
        # Datenzeilen bis Lücke > 25 pt oder nächster Tabellenkopf
        rows = []
        last = top + 8
        j = i + 1
        while j < len(lns):
            t2, l2 = lns[j]
            txt = line_text(l2)
            if any(w[0] == "Einheit" for w in l2) or t2 - last > 25 or txt.startswith("C:\\") or "SASKIA" in txt:
                break
            if abs(t2 - top) <= 16 and all(re.fullmatch(r"20\d\d|Plan|Ergebnis|Ist|Soll", w[0]) for w in l2):
                j += 1
                continue
            vals = [w for w in l2 if KZ_NUM.match(w[0]) and w[1] > ein[1] + 25]
            # Zahlen mit fehlerhaftem Druckbild („2.2000“, „-9.00,00“) werden nicht übernommen, aber protokolliert
            for w in l2:
                if w[1] > heads[0][0] - 30 and w not in vals and re.search(r"\d", w[0]) and \
                        not re.fullmatch(r"20\d\d", w[0]):
                    VERWORFEN.append(dict(seite=pno, tabelle=tab, zeile=line_text([x for x in l2 if x[2] < ein[1] - 2]),
                                          roh=w[0]))
            unit = [w for w in l2 if ein[1] - 6 <= w[1] < heads[0][0] - 18 and w not in vals]
            lab = [w for w in l2 if w[2] < ein[1] - 2]
            rows.append((t2, lab, unit, vals))
            last = t2
            j += 1
        # Werte einer Kennzahl auf zwei Druckzeilen (S. 735 „Veranlagte Haushalte (Objekte) Landkreis“: 2027–2030 oben
        # ohne Einheit, 2025–2026 darunter mit Einheit) zu einer Wertezeile zusammenführen
        vrows = [r for r in rows if r[3]]
        for a, b in zip(vrows, vrows[1:]):
            if a[3] and not a[2] and b[2] and 0 < b[0] - a[0] < 12 and \
                    max(w[2] for w in b[3]) < min(w[1] for w in a[3]):
                b[1].extend(a[1]); b[3].extend(a[3]); b[3].sort(key=lambda w: w[1])
                a[3].clear(); a[1].clear()
        vrows = [r for r in rows if r[3]]
        # Labelzeilen ohne Werte der nächstgelegenen Wertezeile zuordnen; mehrzeilige Bezeichnungen als Kette
        # (Abstand < 12 pt zur Nachbarzeile derselben Bezeichnung, S. 700 „- online (getrennte Erfassung … 2027)“)
        lrows = sorted([r for r in rows if not r[3] and r[1]], key=lambda r: r[0])
        ziel = {}
        for _ in range(3):
            for r in lrows:
                if id(r) in ziel:
                    continue
                near = min(vrows, key=lambda v: abs(v[0] - r[0])) if vrows else None
                if near and abs(near[0] - r[0]) < 12:
                    ziel[id(r)] = (near, abs(near[0] - r[0]))
                    continue
                oben = [q for q in lrows if id(q) in ziel and 0 < r[0] - q[0] < 12]
                unten = [q for q in lrows if id(q) in ziel and 0 < q[0] - r[0] < 12]
                # zwischen zwei Bezeichnungen: zur oberen nur, wenn diese erkennbar weiterläuft (Trennstrich, Komma,
                # offene Klammer), sonst beginnt hier die untere (S. 748 „Biotopkartierungen/ Benachrichtigungen …“)
                if oben:
                    q = max(oben, key=lambda q: q[0]); txt = " ".join(w[0] for w in q[1])
                    weiter = re.search(r"[-,/(]$", txt) or txt.count("(") > txt.count(")")
                if oben and (weiter or not unten):
                    ziel[id(r)] = (ziel[id(q)][0], 99)
                elif unten:
                    ziel[id(r)] = (ziel[id(min(unten, key=lambda q: q[0]))][0], 99)
        # Wertezeile ohne eigene Bezeichnung, Bezeichnung mittig darum gesetzt (S. 745, 748): unter der Wertezeile höchstens
        # so viele Zeilen wie darüber; weitere gehören zur nächsten Wertezeile (Anfang ihrer Bezeichnung)
        for k, v in enumerate(vrows[:-1]):
            if v[1]:
                continue
            ab = [r for r in lrows if id(r) in ziel and ziel[id(r)][0] is v and r[0] < v[0]]
            un = sorted([r for r in lrows if id(r) in ziel and ziel[id(r)][0] is v and r[0] > v[0]], key=lambda r: r[0])
            if ab and len(un) > len(ab):
                for r in un[len(ab):]:
                    if r[0] < vrows[k + 1][0]:
                        ziel[id(r)] = (vrows[k + 1], 98)
        for r in lrows:
            if id(r) in ziel:
                ziel[id(r)][0][1].extend(r[1])
        namen = []
        for t2, lab, unit, vals in vrows:
            lab = sorted(lab, key=lambda w: (round(w[3] / 3), w[1]))
            namen.append(re.sub(r"\s+", " ", " ".join(w[0] for w in sorted(lab, key=lambda w: (w[3], w[1])))).strip())
        # offene Klammer: Fortsetzung bis „)“ gehört zur vorigen Bezeichnung (S. 700 „… (bis 2026 incl. Online- Belehrungen)“)
        for k in range(len(namen) - 1):
            a, b = namen[k], namen[k + 1]
            m = re.match(r"^([^()]*\))\s*(.*)$", b)
            if a.count("(") > a.count(")") and m:
                namen[k], namen[k + 1] = f"{a} {m.group(1)}".strip(), m.group(2)
        start = len(out)
        for (t2, lab, unit, vals), name in zip(vrows, namen):
            einheit = line_text(unit).strip()
            if not name or name in ("Kennzahlen", "Grundzahlen"):
                continue  # Kopf-Reste (z. B. Druckfehler „205“ statt 2025)
            for k, w in enumerate(vals):
                c = (w[1] + w[2]) / 2
                if len(vals) == len(heads):
                    h = heads[k]  # vollständige Zeile: Werte in Spaltenreihenfolge
                else:
                    h = min(heads, key=lambda h: min(abs(h[0] - c), abs(h[3] - w[2])))
                    if min(abs(h[0] - c), abs(h[3] - w[2])) > 30:
                        continue
                s = w[0].rstrip("%")
                out.append(dict(seite=pno, tabelle=tab, spalte=heads.index(h) + 1, kennzahl=name, einheit=einheit or None,
                                jahr=h[1], art=h[2], wert=to_num(s) if is_num(s) else float(s.replace(",", ".")),
                                roh=w[0]))
        # Spalten fortlaufend über die belegten Spaltenköpfe zählen (S. 700/742: Phantomkopf links verschob 1–6 auf 2–7)
        belegt = sorted({o["spalte"] for o in out[start:]})
        for o in out[start:]:
            o["spalte"] = belegt.index(o["spalte"]) + 1
        i = j
    return out


def main(pdf, dok, outdir):
    outdir = pathlib.Path(outdir)
    W = words(pdf)
    produkte, infos, kz = {}, [], []
    cur = None  # laufende Produktinfo
    for pno, ws in enumerate(W, start=1):
        if not ws:
            continue
        mb, mp = page_header(ws)
        if not mp:
            cur = None
            continue
        bkz, pnr = mp.group(1), mp.group(2)
        lns = lines(ws)
        title, ttop = product_title(lns)
        p = produkte.setdefault(pnr, dict(budget_kz=bkz, budget_bez=mb.group(2).strip() if mb else None,
                                          produkt_nr=pnr, bezeichnung=title, seite_von=pno, seite_bis=pno))
        p["seite_bis"] = pno
        hd = find_header_digits(lns)
        tabs = kennzahl_tables(lns, pno)
        for r in tabs:
            r.update(dokument_id=dok, produkt_nr=pnr)
        kz.extend(tabs)
        # Textabschnitte (Beschreibungsseiten)
        ein_tops = [t for t, l in lns if any(w[0] == "Einheit" for w in l)]
        # Kopf von Grund-/Kennzahltabellen („Ergebnis … Ansatz des …“) beendet den Textteil der Seite
        ein_tops += [t for t, l in lns if l and l[0][0] == "Ergebnis" and any(w[0] == "Ansatz" for w in l)]
        stop = min([t - 14 for t in ein_tops] + ([hd - 60] if hd else []) + [10 ** 6])
        body = [(t, l) for t, l in lns if t > (ttop or 0) + 6 and t < stop]
        for t, l in body:
            txt = line_text(l)
            if txt.startswith("C:\\") or "SASKIA" in txt or "mrt (" in txt:
                continue
            if txt.startswith(("Produktverantwortung", "Produktverantwortliche")):
                cur = dict(produkt_nr=pnr, abschnitt="Produktverantwortung", seite_von=pno, seite_bis=pno, zeilen=[])
                infos.append(cur)
                continue
            first = l[0][0]
            if txt in HEADINGS or (first == "Produktbeschreibung" and l[0][1] < 70 and len(l) <= 6
                                   and not txt.endswith((",", ".", ":"))):
                # Abschnittsüberschrift, ggf. mit Untertitel (z. B. „Produktbeschreibung Personalrat“)
                ab = first if first in HEADINGS else txt
                cur = next((x for x in infos[::-1] if x["produkt_nr"] == pnr and x["abschnitt"] == ab), None) \
                    if txt != ab else None
                if cur is None:
                    cur = dict(produkt_nr=pnr, abschnitt=ab, seite_von=pno, seite_bis=pno, zeilen=[])
                    infos.append(cur)
                if txt != ab:
                    cur["zeilen"].append(txt[len(ab):].strip() + ":")
                continue
            if cur is None or cur["produkt_nr"] != pnr:
                continue
            if cur["abschnitt"] == "Produktverantwortung":
                # rechte Spalte = Personaleinsatz (VbE)
                # nur die rechtsstehende Zahl (+ „VbE“) gehört zum Personaleinsatz, Rest ist Fließtext
                i = len(l)
                while i > 0 and l[i - 1][1] >= 330 and (l[i - 1][0] == "VbE" or is_num(l[i - 1][0])):
                    i -= 1
                left, right = l[:i], l[i:]
                if left and all(w[1] >= 330 for w in left):  # z. B. „davon: 0,800 VbE ATZ-Ruhephase“
                    left, right = [], l
                if left:
                    cur["zeilen"].append(line_text(left))
                if right:
                    pe = next((x for x in infos[::-1] if x["produkt_nr"] == pnr and x["abschnitt"] == "Personaleinsatz"
                               and x["seite_von"] == cur["seite_von"]), None)
                    if not pe:
                        pe = dict(produkt_nr=pnr, abschnitt="Personaleinsatz", seite_von=pno, seite_bis=pno, zeilen=[])
                        infos.append(pe)
                    pe["zeilen"].append(line_text(right))
            else:
                cur["zeilen"].append(txt)
                cur["seite_bis"] = pno
        if hd or ein_tops:
            cur = None if hd else cur
    # Produktübersicht (Budgetzuordnung lt. Übersicht)
    with open(outdir / "produkte.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["dokument_id", "budget_kz", "budget_bez", "produkt_nr", "bezeichnung",
                                            "seite_von", "seite_bis"])
        wr.writeheader()
        for p in produkte.values():
            wr.writerow(dict(p, dokument_id=dok))
    with open(outdir / "produktinfo.jsonl", "w") as fh:
        for x in infos:
            text = "\n".join(x.pop("zeilen")).strip()
            if text:
                fh.write(json.dumps(dict(x, dokument_id=dok, text=text), ensure_ascii=False) + "\n")
    with open(outdir / "kennzahlen.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["dokument_id", "seite", "produkt_nr", "tabelle", "spalte", "kennzahl", "einheit",
                                            "jahr", "art", "wert", "roh"])
        wr.writeheader()
        wr.writerows(kz)
    with open(outdir / "kennzahlen_verworfen.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["dokument_id", "seite", "tabelle", "zeile", "roh"])
        wr.writeheader()
        wr.writerows(dict(v, dokument_id=dok) for v in VERWORFEN)
    print(f"{len(produkte)} Produkte, {len(infos)} Infoabschnitte, {len(kz)} Kennzahlwerte, "
          f"{len(VERWORFEN)} nicht lesbare Kennzahlwerte protokolliert")


if __name__ == "__main__":
    main(*sys.argv[1:4])
