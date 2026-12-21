"""HH 2023 Teilfinanzpläne A je Teilhaushalt (nur Bild) per Texterkennung → data/hh2023/ocr_teilfinanzplaene.csv.

Regel wie beim Gesamtfinanzplan (scripts/ocr_gesamtfinanzplan_2023.py): jede Zelle gekennzeichnet; übernommen wird
ein OCR-Wert nur, wenn er geprüft ist, sonst Lücke. Geprüft heißt mindestens eins von:
  (a) Zeilenidentität: alle Identitäten der Spalte, an denen der Wert beteiligt ist, gehen exakt auf
      (lfd 8=Σ1–7, 15=Σ9–14, 16=8−15; inv 8=Σ1–7, 15=Σ9–14, 16=8−15; Überschriftzeilen = 0),
  (b) Summenprobe: Σ der 10 Teilhaushalte = Gesamtfinanzplan (db/haushalt_2023.sqlite: Ansatz 2023 = Folgeplan
      HH 2024 Textebene; übrige Spalten nur geprüfte Werte) – bestätigt alle 10 Zellen der Zeile,
  (c) gleich einem unabhängig gedruckten Wert mit Textebene (Spalte Ansatz 2022: HH 2022, Teilfinanzplan je TH).
Verfahren: Seite 300 dpi (pdfplumber), Tabellengitter aus den Linien des Bildes, je Wertspalte ein Streifen ohne
Linien, tesseract 5 (psm 6, nur Ziffern . , -). Je Zelle zählt die oberste Zahl (darunter steht kursiv „VE-Vert“).

Aufruf: python3 -I scripts/ocr_teilfinanzplaene_2023.py   (benötigt tesseract-ocr; Laufzeit ca. 1 min)
"""
import collections, csv, os, pathlib, re, sqlite3, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
PDF = ROOT / "raw/pdf/2023_Beschluss_HH-Plan.pdf"
OUT = ROOT / "data/hh2023/ocr_teilfinanzplaene.csv"
SUMMEN = ROOT / "data/hh2023/summenprobe_teilfinanzplaene.csv"
SEITEN = {"01": 263, "02": 285, "03": 321, "04": 351, "05": 489, "06": 519, "07": 602, "08": 647, "09": 680, "10": 725}
SPALTEN = {1: (2021, "Ergebnis"), 2: (2022, "Ansatz"), 3: (2023, "Ansatz"), 4: (2024, "Finanzplanung"),
           5: (2025, "Finanzplanung"), 6: (2026, "Finanzplanung")}
# 36 Wertezeilen in Druckreihenfolge: (bereich, zeile_nr); Überschriften als (bereich, None)
BAENDER = ([("lfd", None)] + [("lfd", z) for z in range(1, 17)] + [("inv", None), ("inv", None)]
           + [("inv", z) for z in range(1, 9)] + [("inv", None)] + [("inv", z) for z in range(9, 17)])
IDENT = {8: [(z, 1) for z in range(1, 8)], 15: [(z, 1) for z in range(9, 15)], 16: [(8, 1), (15, -1)]}
# Zeile Gesamtfinanzplan → Zeilen Teilfinanzplan A (Zuordnung an HH 2022/2025/2026 mit Textebene nachgerechnet:
# Σ Teilhaushalte = Gesamt in allen Spalten)
GESAMT = {**{z: [("lfd", z)] for z in range(1, 17)}, 17: [("inv", z) for z in (1, 5, 6, 7)],
          18: [("inv", z) for z in (2, 3, 4)], 19: [("inv", 8)], 20: [("inv", z) for z in range(10, 15)],
          21: [("inv", 9)], 22: [("inv", 15)], 23: [("inv", 16)]}
NUM = re.compile(r"^-?\d{1,3}(?:\.\d{3})*(?:,\d{2})?$")


def _grp(v):
    g = []
    for x in v:
        if g and x - g[-1][-1] <= 3:
            g[-1].append(x)
        else:
            g.append([x])
    return [(a[0], a[-1]) for a in g]


def ocr_seite(kz):
    import numpy as np
    import pdfplumber
    from PIL import Image
    seite = SEITEN[kz]
    with tempfile.TemporaryDirectory() as td:
        png = os.path.join(td, "s.png")
        with pdfplumber.open(PDF) as pdf:
            pdf.pages[seite - 1].to_image(resolution=300).save(png)
        a = np.array(Image.open(png).convert("L"))
        dunkel = a < 128
        vx = _grp([x for x, f in enumerate(dunkel[1000:3200].mean(axis=0)) if f > 0.5])
        hy = [h for h in _grp([y for y, f in enumerate(dunkel[:, 1000:2150].mean(axis=1)) if f > 0.6]) if h[0] >= 680]
        baender = [(hy[i][1] + 1, hy[i + 1][0]) for i in range(len(hy) - 1)]
        if len(baender) != len(BAENDER) or len(vx) < 9:
            raise SystemExit(f"S. {seite}: {len(baender)} Zeilen/{len(vx)} Linien statt {len(BAENDER)}/≥9 – Abbruch")
        spalten = [(vx[i][1] + 1, vx[i + 1][0]) for i in range(2, 8)]
        b = a.copy()
        for y0, y1 in hy:
            b[max(0, y0 - 2):y1 + 3, :] = 255
        for x0, x1 in vx:
            b[:, max(0, x0 - 2):x1 + 3] = 255
        zellen = {}
        for c, (x0, x1) in enumerate(spalten, start=1):
            p = os.path.join(td, f"c{c}.png")
            Image.fromarray(b[baender[0][0]:baender[-1][1], x0:x1]).save(p)
            tsv = subprocess.run(["tesseract", p, "-", "--psm", "6", "-c", "tessedit_char_whitelist=0123456789.,-", "tsv"],
                                 capture_output=True, text=True, env=dict(os.environ, OMP_THREAD_LIMIT="1")).stdout
            for w in csv.DictReader(tsv.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE):
                t = (w["text"] or "").strip()
                if not t or w["conf"] == "-1":
                    continue
                top = baender[0][0] + int(w["top"])
                yc = top + int(w["height"]) / 2
                for i, (y0, y1) in enumerate(baender):
                    if y0 <= yc <= y1 and ((i, c) not in zellen or top < zellen[(i, c)][1]):
                        zellen[(i, c)] = (t, top)
    return kz, {k: t for k, (t, _) in zellen.items()}


def wert(t):
    if not NUM.match(t):
        return None
    neg = t.startswith("-")
    v = float(t.lstrip("-").replace(".", "").replace(",", "."))
    return -v if neg else v


def main():
    with ProcessPoolExecutor(min(10, os.cpu_count() or 1)) as ex:
        roh = dict(ex.map(ocr_seite, SEITEN))
    ocr, kopf_ok = {}, collections.defaultdict(lambda: True)  # ocr[(kz, bereich, z, c)] = (wert, text)
    for kz, zellen in roh.items():
        for i, (ber, z) in enumerate(BAENDER):
            for c in range(1, 7):
                t = zellen.get((i, c), "")
                v = wert(t)
                if z is None:
                    kopf_ok[(kz, c)] &= v == 0
                elif v is not None:
                    ocr[(kz, ber, z, c)] = (v, t)
    gepr = collections.defaultdict(set)
    # (a) Zeilenidentitäten
    for kz in SEITEN:
        for c in range(1, 7):
            for ber in ("lfd", "inv"):
                beteiligt, fehl = collections.defaultdict(list), set()
                for z, teile in IDENT.items():
                    ks = [(kz, ber, z, c)] + [(kz, ber, t, c) for t, _ in teile]
                    ok = all(k in ocr for k in ks) and abs(ocr[ks[0]][0] - sum(
                        f * ocr[(kz, ber, t, c)][0] for t, f in teile)) < 0.005
                    for k in ks:
                        beteiligt[k].append(ok)
                for k, oks in beteiligt.items():
                    if k in ocr and all(oks):
                        gepr[k].add("Zeilenidentität")
    # (b) Summenprobe Σ TH = Gesamt
    db23 = sqlite3.connect(ROOT / "db/haushalt_2023.sqlite")
    ges = {(z, j): v for z, j, v in db23.execute(
        """SELECT zeile_nr, jahr, betrag_eur FROM wert WHERE plan='Finanzplan' AND ebene='gesamt'
           AND hinweis NOT LIKE 'berechnet: Σ Teilfinanzpläne%'""")}

    def summenprobe():
        erg = []
        for gz, tz in GESAMT.items():
            for c, (j, _) in SPALTEN.items():
                ks = [(kz, ber, z, c) for kz in SEITEN for ber, z in tz]
                if not all(k in ocr for k in ks):
                    erg.append((gz, c, None, None, "TH-Zelle fehlt"))
                    continue
                s = round(sum(ocr[k][0] for k in ks), 2)
                ref = ges.get((gz, j))
                if ref is None:
                    erg.append((gz, c, s, None, "Gesamt Lücke"))
                    continue
                ok = abs(s - ref) < 0.005
                erg.append((gz, c, s, ref, "stimmt" if ok else "Abweichung"))
                if ok:
                    for k in ks:
                        gepr[k].add("Σ TH = Gesamtfinanzplan")
        return erg
    summenprobe()
    # (d) Summenzeilen 8/15/16, die nicht geprüft sind (Vorzeichen verloren, Ziffer falsch, nicht erkannt): aus den
    #     geprüften Teilzeilen berechnen; übernommen nur, wenn danach Σ TH = Gesamt stimmt oder der OCR-Betrag bis
    #     aufs Vorzeichen gleich ist.
    berechnet, orig = {}, dict(ocr)
    for _ in range(2):
        for kz in SEITEN:
            for c in range(1, 7):
                for ber in ("lfd", "inv"):
                    for z in (8, 15, 16):
                        k = (kz, ber, z, c)
                        teile = [(kz, ber, t, c) for t, _ in IDENT[z]]
                        if k in gepr or not all(t in gepr for t in teile):
                            continue
                        v = round(sum(f * ocr[(kz, ber, t, c)][0] for t, f in IDENT[z]), 2)
                        alt = orig.get(k, (None, roh[kz].get((BAENDER.index((ber, z)), c), "")))
                        ocr[k] = (v, alt[1])
                        berechnet[k] = alt[0] is not None and abs(abs(alt[0]) - abs(v)) < 0.005
                        if berechnet[k]:
                            gepr[k].add("Zeilenidentität" if abs(alt[0] - v) < 0.005 else
                                        "Zeilenidentität (Vorzeichen ergänzt)")
    summen = summenprobe()
    for k, vz in berechnet.items():
        if k in gepr and not vz:
            gepr[k] = {"berechnet aus Zeilenidentität"} | gepr[k]
        elif k not in gepr:
            del ocr[k]
    # (c) HH 2022, Teilfinanzplan Spalte Ansatz 2022
    ref22 = {(kz, ber, z): v for kz, ber, z, v in sqlite3.connect(ROOT / "db/haushalt_2022.sqlite").execute(
        """SELECT budget_kz, bereich, zeile_nr, betrag_eur FROM wert WHERE plan='Finanzplan' AND ebene='budget'
           AND jahr=2022 AND art='Ansatz' AND planstand=(SELECT MIN(planstand) FROM wert)""")}
    for (kz, ber, z, c), (v, _) in ocr.items():
        if c == 2 and (kz, ber, z) in ref22 and abs(v - ref22[(kz, ber, z)]) < 0.005:
            gepr[(kz, ber, z, c)].add("HH 2022 Ansatz 2022")
    with open(OUT, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["budget_kz", "seite", "bereich", "zeile_nr", "spalte", "jahr", "art", "ocr_text", "betrag_eur",
                     "status", "pruefung", "vergleich_hh2022"])
        for kz in SEITEN:
            for ber, z in BAENDER:
                if z is None:
                    continue
                for c, (j, a) in SPALTEN.items():
                    k = (kz, ber, z, c)
                    v, t = ocr.get(k, (None, roh[kz].get((BAENDER.index((ber, z)), c), "")))
                    st = "geprüft" if k in gepr else "Lücke (nicht erkannt)" if v is None else "Lücke (ungeprüft)"
                    wr.writerow([kz, SEITEN[kz], ber, z, c, j, a, t, "" if v is None else v, st,
                                 "; ".join(sorted(gepr.get(k, []))), ref22.get((kz, ber, z), "") if c == 2 else ""])
    with open(SUMMEN, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["zeile_nr_gesamt", "zeilen_teilfinanzplan", "spalte", "jahr", "art", "summe_th", "gesamtfinanzplan", "status"])
        for gz, c, s, ref, st in summen:
            wr.writerow([gz, " + ".join(f"{b} {z}" for b, z in GESAMT[gz]), c, *SPALTEN[c], "" if s is None else s,
                         "" if ref is None else ref, st])
    n = sum(1 for k in ocr if k in gepr)
    print(f"{OUT}: Zellen 1.920, erkannt {len(ocr)}, geprüft {n}, Lücke {1920 - n}")
    print("Überschriftzeilen = 0:", sum(kopf_ok.values()), "von", len(kopf_ok))
    print(f"{SUMMEN}: Σ TH = Gesamt", collections.Counter(s[-1] for s in summen))
    for s in summen:
        if s[-1] == "Abweichung":
            print("  Abweichung", s)


if __name__ == "__main__":
    main()
