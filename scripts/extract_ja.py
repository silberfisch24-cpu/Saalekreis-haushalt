"""Eckwerte der Jahresabschlüsse → data/ja/ja_eckwerte.csv (Nachtschicht H4).

Je Jahresabschluss (raw/pdf/<JJJJ>_JA_Jahresabschluss.pdf):
- Bilanz (Abschnitt „II. Jahresabschlussbilanz“, Aktiva und Passiva): jede Position mit Vorjahr und Jahr.
- Ergebnisrechnung (Abschnitt „2.1 Jahresergebnis“): ordentliches, außerordentliches und Jahresergebnis, Plan/Ergebnis/Abweichung.
- Finanzrechnung (Abschnitte 3.1–3.3): Einzahlungen, Auszahlungen, Saldo je Tätigkeit, Plan/Ist.
dokument_id nach der Konvention von T9: REG_<Dateiname ohne Endung>. Werte wie gedruckt (EUR, Cent).

Aufruf: python3 -I scripts/extract_ja.py
"""
import csv, pathlib, re, sys
import pdfplumber

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "ja"
NUM = r"-?\d{1,3}(?:\.\d{3})*(?:[.,]\d{2})?"
DRUCKBILD = []  # Druckbild-Befunde (Hinweis P zu #107)


def zahl(s):
    s = s.strip()
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+\.\d{2}", s):  # Druckfehler „3.249.331.11“ (Punkt statt Komma vor Cent)
        s = s[:-3] + "," + s[-2:]
    return float(s.replace(".", "").replace(",", "."))


def bilanz(pdf, dok, jahr, out):
    for pno, pg in enumerate(pdf.pages[:40], 1):
        t = pg.extract_text() or ""
        m = re.search(r"^(Aktiva|Passiva) (\d{4}) (\d{4})$", t, re.M)
        if not m or int(m.group(3)) != jahr or "Erläuterung" in t[:200]:
            continue
        seite_art, vj = m.group(1), int(m.group(2))
        zeilen = t.split("\n")
        offen = None  # Positionsbeginn ohne Zahlen (umbrochene Bezeichnung)
        for i, z in enumerate(zeilen):
            mm = re.match(rf"^(.*?)\s*({NUM})\s+({NUM})$", z)
            if not mm:
                offen = z if re.match(r"^\d+(\.\d+)*\s", z) else None
                continue
            label = mm.group(1).strip()
            if not label and offen:  # Zahlen auf eigener Zeile: Bezeichnung davor + Fortsetzung danach
                nach = zeilen[i + 1] if i + 1 < len(zeilen) and not re.search(NUM + r"$", zeilen[i + 1]) \
                    and not re.match(r"^\d+(\.\d+)*\s|^Summe", zeilen[i + 1]) else ""
                label = (offen + " " + nach).strip()
            elif label and offen and not re.match(r"^\d+(\.\d+)*\s|^Summe", label):
                label = offen + " " + label
            offen = None
            if not label:
                continue
            for j, v in ((vj, mm.group(2)), (jahr, mm.group(3))):
                if re.fullmatch(r"-?\d{1,3}(\.\d{3})+\.\d{2}", v):
                    de = f"{zahl(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                    DRUCKBILD.append(f"{dok} S. {pno}: „{label}“ 31.12.{j} gedruckt als „{v}“ (Punkt statt Komma vor den Cent), gelesen als {de} EUR")
                out.append(dict(ja_jahr=jahr, rechenwerk="Bilanz", abschnitt=seite_art, position=label, spalte=f"31.12.{j}",
                                betrag_eur=zahl(v), dokument_id=dok, seite=pno, roh=v))


def ergebnis(pdf, dok, jahr, out):
    for pno, pg in enumerate(pdf.pages, 1):
        t = pg.extract_text() or ""
        if "2.1 Jahresergebnis" not in t:
            continue
        ab = None
        for z in t.split("\n"):
            h = re.match(r"^(Ordentliches Ergebnis|Außerordentliches Ergebnis) Plan (\d{4}) Ergebnis (\d{4})", z)
            if h:
                ab = h.group(1); continue
            m = re.match(rf"^(Erträge|Aufwendungen|Ergebnis|Jahresergebnis) ({NUM}) ({NUM}) ({NUM})$", z)
            if m and (ab or m.group(1) == "Jahresergebnis"):
                a = "Jahresergebnis" if m.group(1) == "Jahresergebnis" else ab
                for sp, v in (("Plan", m.group(2)), ("Ergebnis", m.group(3)), ("Abweichung", m.group(4))):
                    out.append(dict(ja_jahr=jahr, rechenwerk="Ergebnisrechnung", abschnitt=a, position=m.group(1),
                                    spalte=f"{sp} {jahr}", betrag_eur=zahl(v), dokument_id=dok, seite=pno, roh=v))
        return


def finanz(pdf, dok, jahr, out):
    ab = None
    for pno, pg in enumerate(pdf.pages, 1):
        t = pg.extract_text() or ""
        for z in t.split("\n"):
            h = re.match(r"^3\.(\d) (Laufende Verwaltungstätigkeit|Investitionstätigkeit|Finanzierungstätigkeit)", z)
            if h:
                ab = h.group(2); continue
            m = re.match(rf"^(Einzahlungen|Auszahlungen|Saldo): ({NUM}) EUR ({NUM}) EUR", z)
            if m and ab:
                for sp, v in (("Plan", m.group(2)), ("Ist", m.group(3))):
                    out.append(dict(ja_jahr=jahr, rechenwerk="Finanzrechnung", abschnitt=ab, position=m.group(1),
                                    spalte=f"{sp} {jahr}", betrag_eur=zahl(v), dokument_id=dok, seite=pno, roh=v))
                if m.group(1) == "Saldo":
                    ab = None


def main():
    out = []
    for f in sorted((ROOT / "raw" / "pdf").glob("*_JA_Jahresabschluss.pdf")):
        jahr = int(f.name[:4]); dok = "REG_" + re.sub(r"\W+", "_", f.stem)
        with pdfplumber.open(f) as pdf:
            bilanz(pdf, dok, jahr, out); ergebnis(pdf, dok, jahr, out); finanz(pdf, dok, jahr, out)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "ja_eckwerte.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter=";"); wr.writeheader(); wr.writerows(out)
    # Prüfungen: Summe AKTIVA = Summe PASSIVA; Vorjahresspalte = Vorjahresabschluss; Ergebnis = Erträge − Aufwendungen
    v = {(r["ja_jahr"], r["rechenwerk"], r["abschnitt"], r["position"], r["spalte"]): r["betrag_eur"] for r in out}
    pr = []
    for j in sorted({r["ja_jahr"] for r in out}):
        for sp in (f"31.12.{j - 1}", f"31.12.{j}"):
            a, p_ = v.get((j, "Bilanz", "Aktiva", "Summe AKTIVA", sp)), v.get((j, "Bilanz", "Passiva", "Summe PASSIVA", sp))
            pr.append((f"{j} Bilanz {sp}: Summe AKTIVA = Summe PASSIVA", a is not None and a == p_, f"{a} / {p_}"))
        if (j - 1, "Bilanz", "Aktiva", "Summe AKTIVA", f"31.12.{j - 1}") in v:
            alt = {k[2:4]: x for k, x in v.items() if k[0] == j - 1 and k[1] == "Bilanz" and k[4] == f"31.12.{j - 1}"}
            neu = {k[2:4]: x for k, x in v.items() if k[0] == j and k[1] == "Bilanz" and k[4] == f"31.12.{j - 1}"}
            ab = [k for k in alt if k in neu and abs(alt[k] - neu[k]) > 0.005]
            pr.append((f"{j} Bilanz: Vorjahresspalte = Bilanz {j - 1}", not ab, f"{len(set(alt) & set(neu))} Positionen, Abweichungen {ab[:5]}"))
        for sp in ("Plan", "Ergebnis"):
            e, a, x = (v.get((j, "Ergebnisrechnung", "Ordentliches Ergebnis", k, f"{sp} {j}")) for k in ("Erträge", "Aufwendungen", "Ergebnis"))
            pr.append((f"{j} Ergebnisrechnung {sp}: Erträge − Aufwendungen = Ergebnis", None not in (e, a, x) and abs(e - a - x) < 0.01, f"{e} − {a} = {x}"))
        for ab_ in ("Laufende Verwaltungstätigkeit", "Investitionstätigkeit", "Finanzierungstätigkeit"):
            for sp in ("Plan", "Ist"):
                e, a, x = (v.get((j, "Finanzrechnung", ab_, k, f"{sp} {j}")) for k in ("Einzahlungen", "Auszahlungen", "Saldo"))
                pr.append((f"{j} Finanzrechnung {ab_} {sp}: Ein − Aus = Saldo", None not in (e, a, x) and abs(e - a - x) < 0.01, f"{e} − {a} = {x}"))
    with open(OUT / "ja_pruefungen.txt", "w", encoding="utf-8") as fh:
        for b, ok, d in pr:
            fh.write(f"{'OK ' if ok else '!! '}{b}: {d}\n")
        for d in DRUCKBILD:
            fh.write(f"HINWEIS Druckbild: {d}\n")
    print(sum(1 for x in pr if x[1]), "von", len(pr), "Prüfungen ok")
    from collections import Counter
    print(len(out), "Werte", Counter((r["ja_jahr"], r["rechenwerk"]) for r in out))


if __name__ == "__main__":
    main()
