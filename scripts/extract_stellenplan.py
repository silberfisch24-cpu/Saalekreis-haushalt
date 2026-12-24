"""Stellenplan aus dem Haushaltsplan Teil I (SASKIA-Druck) → CSV (eine Zeile je gedruckter Stellenplanzeile).

Bereiche:
  Kernverwaltung   Stellenplan Teil A (Beamte) / Teil B (Arbeitnehmer) – Gesamt
  Sondervermögen   zweiter Block „Stellenplan Teil A/B“ (lt. Vorbericht: Planstellen Sondervermögen)
  Teilplan         „Anlage zum Teilplan <Produkt>“ – A. Beamte / B. Arbeitnehmer je Produkt
  Nachwuchs        „Anlage zum Stellenplan: Nachwuchskräfte und informatorisch beschäftigte Dienstkräfte“
                   (Nachwuchskräfte, Sonstige, Projektstellen und befristete Stellen)

Spalten: soll_planjahr (Sp. 3), soll_vorjahr (Sp. 4), besetzt (Sp. 5; Stichtag lt. Kopf), Erläuterung (Sp. 6).

Aufruf: python3 -I scripts/extract_stellenplan.py <pdf> <dokument_id> <out.csv>
"""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text, to_num

STELLEN = re.compile(r"^\d{1,3},\d{3}$")
EG = re.compile(r"^(B\d{1,2}|A\d{1,2}(hD|mD|gD)?|\d{2}[a-c]?|S\s?\d{1,2}[a-b]?|E\d{1,2}|Ü)$")
SUMME = re.compile(r"^(Summe|insgesamt|Insgesamt)")
FIELDS = ["dokument_id", "seite", "bereich", "teil", "produkt_nr", "produkt_bez", "gruppe", "funktion", "besoldung_eg",
          "soll_planjahr", "soll_vorjahr", "besetzt", "stichtag_besetzt", "befristet_bis", "erlaeuterung", "zeilentyp"]


def head_digits(l):
    d = [w for w in l if re.fullmatch(r"[1-6]", w[0])]
    return d if len(d) == 6 and [w[0] for w in d] == list("123456") else None


def parse(pdf, dok, von=None, bis=None):
    W = words(pdf)
    # Seitenbereich Stellenplan: von der ersten Seite mit 'Stellenplan'+'Teil A: Beamte' bis zur Nachwuchs-Anlage
    if von is None:
        von = next(i for i, ws in enumerate(W, 1) if "Teil A: Beamte" in line_text(ws[:40]))
    hj = next(int(m.group(1)) for ws in W[:5] for m in [re.search(r"Haushaltsplan (20\d\d)", line_text(ws))] if m)
    out = []
    bereich, teil, produkt, pbez, gruppe = "Kernverwaltung", None, None, None, None
    teilA_count = 0
    cols = None
    cur = None
    nachwuchs = False
    nw_gruppe = None
    stichtag = None
    for pno in range(von, len(W) + 1):
        lns = lines(W[pno - 1])
        txt = " ".join(line_text(l) for _, l in lns[:6])
        if pno > von and ("Teilergebnisplan" in txt or "Budget 1" in txt):
            break
        if not lns:
            continue
        nl = [l for _, l in lns if any(STELLEN.match(w[0]) for w in l) and not STELLEN.match(l[0][0])]
        margin = min((l[0][1] for l in nl), default=0)
        if nachwuchs:
            rows, nw_gruppe = nachwuchs_page(lns, dok, pno, stichtag, nw_gruppe)
            out.extend(rows)
            continue
        for top, l in lns:
            t = line_text(l)
            if re.fullmatch(r"\d{1,3}", t) and l[0][1] > 450:
                continue  # Seitenzahl
            # Überschriften: „Teil A: Beamte“; ab HH 2024 „Teil A: Beamte Sondervermögen“, ab HH 2025
            # „Stellenplan Teil A: Sondervermögen Beamte“ / „Teil B: Sondervermögen Arbeitnehmer“
            if re.fullmatch(r"(?:Stellenplan )?Teil A: (?:Sondervermögen )?Beamte(?: Sondervermögen)?", t):
                teilA_count += 1
                bereich = "Kernverwaltung" if teilA_count == 1 and "Sondervermögen" not in t else "Sondervermögen"
                # HH 2024 S. 133: Teil B des Sondervermögens trägt die Kopfzeile „Teil A: Beamte“ (Druckfehler;
                # Summenzeile „insgesamt Stellenplan Teil B: Arbeitnehmer“) – nur dort dritte Teil-A-Überschrift = Teil B
                teil, gruppe, cur = ("Arbeitnehmer" if teilA_count > 2 and hj == 2024 else "Beamte"), None, None
                cols = None
                continue
            if re.fullmatch(r"(?:Stellenplan )?Teil B: (?:Sondervermögen )?Arbeitnehmer(?: Sondervermögen)?", t):
                if "Sondervermögen" in t:
                    bereich = "Sondervermögen"
                teil, gruppe, cur = "Arbeitnehmer", None, None
                cols = None
                continue
            mt = re.match(r"Anlage zum Teilplan (\d{5})\s*(.*)", t)
            if mt:
                bereich, produkt, pbez, teil, gruppe, cur = "Teilplan", mt.group(1), mt.group(2), None, None, None
                cols = None
                continue
            if t.startswith("Anlage zum Stellenplan"):
                bereich, produkt, pbez, teil, gruppe, cur, nachwuchs = "Nachwuchs", None, None, None, None, None, True
                stichtag = f"01.10.{hj - 1}"
                rows, nw_gruppe = nachwuchs_page(lns, dok, pno, stichtag, None)
                out.extend(rows)
                break
            if bereich == "Teilplan" and produkt and cur is None and teil is None and top < 140 \
                    and not t.startswith(("A. Beamte", "B. Arbeitnehmer", "Wahlbeamte")):
                pbez = (pbez + " " + t).strip()  # zweizeilige Produktbezeichnung
                continue
            if t == "A. Beamte":
                teil, gruppe, cur = "Beamte", None, None
                cols = None
                continue
            if t == "B. Arbeitnehmer":
                teil, gruppe, cur = "Arbeitnehmer", None, None
                cols = None
                continue
            if "30.6" in t or "30.06" in t:
                stichtag = f"30.06.{hj - 1 if hj else ''}"
            if "01.10" in t:
                stichtag = f"01.10.{hj - 1 if hj else ''}"
            hd = head_digits(l)
            if hd:
                cols = dict(f1=hd[0], eg=hd[1], c3=hd[2][2] + 27, c4=hd[3][2] + 27, c5=hd[4][2] + 27, er=hd[4][2] + 29)
                cur, gruppe = None, None
                continue
            if not cols or teil is None:
                continue
            nums = [w for w in l if STELLEN.match(w[0]) and cols["c3"] - 45 < w[2] < cols["c5"] + 12]
            er = [w for w in l if w[1] > cols["er"] and w not in nums]
            rest = [w for w in l if w not in nums and w not in er]
            if nums:
                vals = {}
                for w in nums:
                    k = min(("c3", "c4", "c5"), key=lambda c: abs(cols[c] - w[2]))
                    vals[k] = to_num(w[0])
                egw = [w for w in rest if EG.match(w[0]) and w[1] > cols["eg"][1] - 60]
                fn = [w for w in rest if w not in egw]
                ftxt = line_text(fn).strip()
                typ = "Summe" if SUMME.match(ftxt) else "Detail"
                cur = dict(dokument_id=dok, seite=pno, bereich=bereich, teil=teil, produkt_nr=produkt,
                           produkt_bez=pbez, gruppe=gruppe, funktion=ftxt, besoldung_eg=line_text(egw) or None,
                           soll_planjahr=vals.get("c3"), soll_vorjahr=vals.get("c4"), besetzt=vals.get("c5"),
                           stichtag_besetzt=stichtag, befristet_bis=None, erlaeuterung=line_text(er) or None,
                           zeilentyp=typ)
                out.append(cur)
                continue
            if not rest and er and cur is not None:
                cur["erlaeuterung"] = ((cur["erlaeuterung"] or "") + " " + line_text(er)).strip()
                continue
            if rest:
                rt = line_text(rest)
                if rest[0][1] > margin + 4 and rest[-1][2] < cols["c3"] - 60:
                    gruppe, cur = rt, None
                elif cur is not None:
                    cur["funktion"] = (cur["funktion"] + " " + rt).strip()
                else:
                    gruppe = rt
                if er and cur is not None:
                    cur["erlaeuterung"] = ((cur["erlaeuterung"] or "") + " " + line_text(er)).strip()
    return out


GRUPPEN_NW = ("Nachwuchskräfte", "Sonstige", "Projektstellen", "Einarbeitungsstellen", "Befristete Stellen")


def nachwuchs_page(lns, dok, pno, stichtag, gruppe):
    """Nachwuchs/Projektstellen einer Seite: Wertezeilen (zwei Stellenzahlen) sind Anker; umbrochene Texte
    über/unter der Wertezeile werden dem vertikal nächsten Anker zugeordnet und nach x-Lage in
    Funktion / Entgeltart / Erläuterung aufgeteilt. Liefert (Zeilen, letzte Gruppe)."""
    anchors, texts = [], []
    started = gruppe is not None
    for top, l in lns:
        t = line_text(l)
        if re.fullmatch(r"\d{1,3}", t) and l[0][1] > 450:
            continue
        if t in GRUPPEN_NW:
            gruppe, started = t, True
            anchors.append(dict(_gruppe=t, _top=top))
            continue
        if not started:
            continue
        nums = [w for w in l if STELLEN.match(w[0])]
        neue_gruppe = None
        for g in GRUPPEN_NW:
            if g in t and t != g:  # Gruppenüberschrift in derselben Zeile wie eine Summenzeile
                gw = g.split()
                idx = next(i for i in range(len(l)) if [w[0] for w in l[i:i + len(gw)]] == gw)
                l = l[:idx] + l[idx + len(gw):]
                neue_gruppe = g
        if nums:
            anchors.append(dict(_top=top, _l=l, _nums=nums, _gruppe_cur=gruppe, _extra=[]))
        if neue_gruppe:
            gruppe = neue_gruppe
            anchors.append(dict(_gruppe=neue_gruppe, _top=top + 0.1))
        else:
            texts.append((top, l))
    real = [a for a in anchors if "_l" in a]
    for top, l in texts:
        if not real:
            continue
        a = min(real, key=lambda a: abs(a["_top"] - top))
        # Gruppenüberschrift zwischen Text und Anker? Dann nicht zuordnen
        if abs(a["_top"] - top) <= 14:
            a["_extra"].append((top, l))
    rows = []
    for a in real:
        nums = a["_nums"]
        x_n = nums[0][1]
        l = a["_l"]
        bisw = [i for i, w in enumerate(l) if w[0] == "bis"]
        datum = l[bisw[0] + 1][0] if bisw and bisw[0] + 1 < len(l) else None
        er_x = (l[bisw[0] + 1][2] + 3) if bisw else nums[-1][2] + 40
        parts = {"fn": [], "eg": [], "er": []}
        for top, ll in sorted(a["_extra"] + [(a["_top"], l)], key=lambda x: x[0]):
            for w in ll:
                if w in nums or w[0] == "bis" or (datum and w[0] == datum):
                    continue
                if w[1] >= er_x - 2:
                    parts["er"].append(w[0])
                elif w[2] < x_n - 5 and w[1] >= x_n - 75:
                    parts["eg"].append(w[0])
                elif w[2] < x_n - 5:
                    parts["fn"].append(w[0])
                else:
                    parts["er"].append(w[0])
        rows.append(dict(dokument_id=dok, seite=pno, bereich="Nachwuchs", teil=a["_gruppe_cur"], produkt_nr=None,
                         produkt_bez=None, gruppe=a["_gruppe_cur"], funktion=" ".join(parts["fn"]),
                         besoldung_eg=" ".join(parts["eg"]) or None, soll_planjahr=to_num(nums[0][0]),
                         soll_vorjahr=None, besetzt=to_num(nums[1][0]) if len(nums) > 1 else None,
                         stichtag_besetzt=stichtag, befristet_bis=datum, erlaeuterung=" ".join(parts["er"]) or None,
                         zeilentyp="Summe" if parts["fn"][:1] == ["Summe"] else "Detail"))
    return rows, gruppe


def entdoppeln(t):
    """Nachwuchsseite S. 278: Bezeichnungen stehen im Textlayer doppelt („Auszubildende Auszubildende“)."""
    w = (t or "").split()
    h = len(w) // 2
    return " ".join(w[:h]) if w and len(w) % 2 == 0 and w[:h] == w[h:] else t


def finalize(rows):
    out = []
    for r in rows:
        if "_gruppe" in r or r.get("_pending") is not None:
            continue
        r = {k: r.get(k) for k in FIELDS}
        if r.get("erlaeuterung") and 278 <= int(r["seite"]) <= 280:
            # Nur S. 278–280: dort stehen einzeilige Vermerke im Textlayer doppelt, im Druck einmal (Befund T4).
            # Sonst nicht: z. B. S. 173 (21611) und S. 248 (36371) drucken zwei gleichlautende KU-Vermerke (Befund P).
            r["erlaeuterung"] = entdoppeln(r["erlaeuterung"])
        if r["bereich"] == "Nachwuchs":
            r["funktion"], r["besoldung_eg"] = entdoppeln(r["funktion"]), entdoppeln(r["besoldung_eg"])
        elif r["zeilentyp"] == "Summe":
            r["gruppe"] = None  # Summe/insgesamt fasst alle Laufbahngruppen zusammen
        out.append(r)
    return out


if __name__ == "__main__":
    pdf, dok, outp = sys.argv[1:4]
    rows = finalize(parse(pdf, dok))
    with open(outp, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS)
        wr.writeheader()
        wr.writerows(rows)
    print(f"{outp}: {len(rows)} Stellenplanzeilen")
