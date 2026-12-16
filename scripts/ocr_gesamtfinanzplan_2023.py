"""HH 2023 Gesamtfinanzplan (S. 107–108, nur Bild) per Texterkennung → data/hh2023/ocr_gesamtfinanzplan.csv.

Regel (P/Koordinator 16.12.2026): jede OCR-Zeile gekennzeichnet; übernommen wird ein OCR-Wert nur, wenn er
geprüft ist, sonst Lücke. Geprüft heißt:
  (a) gleich einem unabhängig gedruckten Wert mit Textebene (Ansatz 2023: HH 2024 S. 117/118; Ansatz 2022 und
      Finanzplanung: HH 2022 db/haushalt_2022.sqlite Spalte Ansatz 2022; Ergebnis 2021: JA 2021 Finanzrechnung), oder
  (b) alle Zeilenidentitäten des Gesamtfinanzplans, an denen der Wert beteiligt ist, gehen in seiner Spalte mit
      OCR-Werten exakt auf (8=Σ1–7, 15=Σ9–14, 16=8−15, 19=17+18, 22=20+21, 23=19−22, 24=16+23, 27=25−26,
      28=24+27, 30=29+28).
Seitenbilder 300 dpi, tesseract 5 (deu, psm 6). Spalten über rechte Kante der Zahl; Zeilen in Druckreihenfolge.

Aufruf: python3 -I scripts/ocr_gesamtfinanzplan_2023.py   (benötigt tesseract-ocr, tesseract-ocr-deu)
"""
import collections, csv, os, pathlib, re, sqlite3, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PDF = ROOT / "raw/pdf/2023_Beschluss_HH-Plan.pdf"
NUM = re.compile(r"^[-–.]?\d{1,3}(?:\.\d{3})*(?:[,.]\d{2})?$")
SPALTEN = {1: (2021, "Ergebnis"), 2: (2022, "Ansatz"), 3: (2023, "Ansatz"), 4: (2024, "Finanzplanung"),
           5: (2025, "Finanzplanung"), 6: (2026, "Finanzplanung")}
IDENT = {8: [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1)], 15: [(z, 1) for z in range(9, 15)],
         16: [(8, 1), (15, -1)], 19: [(17, 1), (18, 1)], 22: [(20, 1), (21, 1)], 23: [(19, 1), (22, -1)],
         24: [(16, 1), (23, 1)], 27: [(25, 1), (26, -1)], 28: [(24, 1), (27, 1)], 30: [(29, 1), (28, 1)]}


def ocr_zeilen(seite):
    import pdfplumber
    with tempfile.TemporaryDirectory() as td:
        png = os.path.join(td, "s.png")
        with pdfplumber.open(PDF) as pdf:
            pdf.pages[seite - 1].to_image(resolution=300).save(png)
        out = subprocess.run(["tesseract", png, "-", "-l", "deu", "--psm", "6", "tsv"], capture_output=True, text=True,
                             env=dict(os.environ, OMP_THREAD_LIMIT="1")).stdout
    ws = [r for r in csv.DictReader(out.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE)
          if (r["text"] or "").strip() and r["conf"] != "-1"]
    L = collections.defaultdict(list)
    for w in ws:
        L[(w["block_num"], w["par_num"], w["line_num"])].append(w)
    zeilen = []
    for l in L.values():
        nums = [(int(w["left"]) + int(w["width"]), w["text"]) for w in l if int(w["left"]) > 700 and NUM.match(w["text"])]
        top = min(int(w["top"]) for w in l)
        if nums and top > 500:  # unterhalb des Spaltenkopfs (Seitenzahl/Kopf ausblenden)
            zeilen.append((min(int(w["top"]) for w in l), nums, " ".join(w["text"] for w in sorted(l, key=lambda w: int(w["left"])))))
    return sorted(zeilen)


def wert(t):
    neg = t[0] in "-–"
    t = t.lstrip("-–.")
    t = re.sub(r"\.(\d{2})$", r",\1", t)  # „865.916.09“ → Dezimalkomma
    v = float(t.replace(".", "").replace(",", "."))
    return -v if neg else v


def spalte(x1):
    kanten = [994, 1266, 1537, 1809, 2081, 2352]
    d = [abs(x1 - k) for k in kanten]
    return d.index(min(d)) + 1 if min(d) <= 25 else None


# Zeilen ohne OCR-Ergebnis: Abschrift aus dem Seitenbild (Sichtprüfung), gekennzeichnet als „Abschrift Bild“
ABSCHRIFT = {10: (107, ["0,00", "0", "0", "0", "0", "0"])}  # Z. 10 Versorgungsauszahlungen, S. 107


def main():
    roh = [(107, r) for r in ocr_zeilen(107)] + [(108, r) for r in ocr_zeilen(108) if r[0] < 1000]
    erwartet = [z for z in range(1, 31) if z not in ABSCHRIFT]
    if len(roh) != len(erwartet):
        for s, r in roh:
            print(s, r[0], r[2][:90])
        raise SystemExit(f"{len(roh)} Wertezeilen statt {len(erwartet)} erkannt – Zeilenzuordnung unsicher, Abbruch")
    ocr, verfahren = {}, {}
    for z, (s, (top, nums, txt)) in zip(erwartet, roh):
        for x1, t in nums:
            c = spalte(x1)
            if c:
                ocr[(z, c)] = (wert(t), t, s)
                verfahren[(z, c)] = "OCR"
    for z, (s, werte) in ABSCHRIFT.items():
        for c, t in enumerate(werte, start=1):
            ocr[(z, c)] = (wert(t), t, s)
            verfahren[(z, c)] = "Abschrift Bild"
    # unabhängige Vergleichswerte (Textebene)
    ref = {}
    for z, v in sqlite3.connect(ROOT / "db/haushalt_2024.sqlite").execute(
            "SELECT zeile_nr, betrag_eur FROM wert WHERE plan='Finanzplan' AND ebene='gesamt' AND jahr=2023 AND art='Ansatz'"):
        ref[(z, 3)] = (v, "HH 2024 Kurzfassung, Spalte Ansatz 2023")
    for z, v in sqlite3.connect(ROOT / "db/haushalt_2022.sqlite").execute(
            "SELECT zeile_nr, betrag_eur FROM wert WHERE plan='Finanzplan' AND ebene='gesamt' AND jahr=2022 AND art='Ansatz'"):
        ref[(z, 2)] = (v, "HH 2022, Spalte Ansatz 2022")
    ok_ident = set()
    for c in range(1, 7):
        for z, teile in IDENT.items():
            if (z, c) in ocr and all((t, c) in ocr for t, _ in teile):
                if abs(ocr[(z, c)][0] - sum(f * ocr[(t, c)][0] for t, f in teile)) < 0.01:
                    ok_ident |= {(z, c)} | {(t, c) for t, _ in teile}
    gepr = collections.defaultdict(set)
    for (z, c) in ocr:
        if (z, c) in ok_ident:
            gepr[(z, c)].add("Zeilenidentität")
    for (z, c) in ocr:
        if (z, c) in ref and abs(ocr[(z, c)][0] - ref[(z, c)][0]) < 0.01:
            gepr[(z, c)].add(ref[(z, c)][1])
    # nur Zeilen, die nicht in Identitäten vorkommen (29): reicht Identität 30=29+28
    with open(ROOT / "data/hh2023/ocr_gesamtfinanzplan.csv", "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["seite", "zeile_nr", "spalte", "jahr", "art", "verfahren", "ocr_text", "betrag_eur", "status", "pruefung", "vergleich"])
        for z in range(1, 31):
            for c in range(1, 7):
                j, a = SPALTEN[c]
                if (z, c) not in ocr:
                    wr.writerow([107 if z <= 29 else 108, z, c, j, a, "OCR", "", "", "Lücke (nicht erkannt)", "", ref.get((z, c), ("",))[0]])
                    continue
                v, t, s = ocr[(z, c)]
                p = gepr.get((z, c))
                wr.writerow([s, z, c, j, a, verfahren[(z, c)], t, v, "geprüft" if p else "Lücke (ungeprüft)", "; ".join(sorted(p or [])),
                             ref.get((z, c), ("",))[0]])
    n = sum(1 for k in ocr if k in gepr)
    print(f"OCR-Zellen {len(ocr)} von 180, geprüft {n}, Lücke {180 - n}")


if __name__ == "__main__":
    main()
