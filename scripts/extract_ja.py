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
            m1 = None if mm else re.match(rf"^(\d+(?:\.\d+)+ \D+?)\s+({NUM})$", z)
            if m1:  # nur eine Zahl gedruckt: steht in der Vorjahresspalte, Spalte des Jahres leer (JA 2020/21 S. 13, Pos. 3.4)
                label = m1.group(1).strip()
                DRUCKBILD.append(f"{dok} S. {pno}: „{label}“ nur ein Betrag gedruckt ({m1.group(2)}, Spalte 31.12.{vj}); "
                                 f"Spalte 31.12.{jahr} leer, Wert nicht erfasst")
                out.append(dict(ja_jahr=jahr, rechenwerk="Bilanz", abschnitt=seite_art, position=label, spalte=f"31.12.{vj}",
                                betrag_eur=zahl(m1.group(2)), dokument_id=dok, seite=pno, roh=m1.group(2), verfahren="Textebene"))
                offen = None
                continue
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
                                betrag_eur=zahl(v), dokument_id=dok, seite=pno, roh=v, verfahren="Textebene"))


def ergebnis(pdf, dok, jahr, out):
    """Alle Abschnitte „2.1 Jahresergebnis“ (JA 2020/21 enthält zwei Rechenschaftsberichte); Tabelle kann auf die
    Folgeseite umbrechen (JA 2022), deshalb wird die Folgeseite mitgelesen."""
    seiten = [(pno, pg.extract_text() or "") for pno, pg in enumerate(pdf.pages, 1)]
    for k, (pno, t) in enumerate(seiten):
        if "2.1 Jahresergebnis" not in t:
            continue
        ab, j = None, jahr
        for p2, t2 in seiten[k:k + 2]:
            for z in t2.split("\n"):
                h = re.match(r"^(Ordentliches Ergebnis|Außerordentliches Ergebnis) Plan (\d{4}) Ergebnis (\d{4})", z)
                if h:
                    ab, j = h.group(1), int(h.group(2)); continue
                m = re.match(rf"^(Erträge|Aufwendungen|Ergebnis|Jahresergebnis) ({NUM}) ({NUM}) ({NUM})$", z)
                if m and (ab or m.group(1) == "Jahresergebnis"):
                    a = "Jahresergebnis" if m.group(1) == "Jahresergebnis" else ab
                    for sp, v in (("Plan", m.group(2)), ("Ergebnis", m.group(3)), ("Abweichung", m.group(4))):
                        out.append(dict(ja_jahr=j, rechenwerk="Ergebnisrechnung", abschnitt=a, position=m.group(1),
                                        spalte=f"{sp} {j}", betrag_eur=zahl(v), dokument_id=dok, seite=p2, roh=v,
                                        verfahren="Textebene"))
                    if m.group(1) == "Jahresergebnis":
                        break
            else:
                continue
            break


def finanz(pdf, dok, jahr, out):
    """Abschnitte 3.1–3.3; das Jahr folgt dem zuletzt gelesenen Satz „Die Ergebnisrechnung JJJJ weist …“
    (nötig für den gemeinsamen Abschluss 2020/21)."""
    ab, j = None, jahr
    for pno, pg in enumerate(pdf.pages, 1):
        t = pg.extract_text() or ""
        for z in t.split("\n"):
            y = re.search(r"Die Ergebnisrechnung (\d{4}) weist", z)
            if y:
                j = int(y.group(1))
            h = re.match(r"^3\.(\d) (Laufende Verwaltungstätigkeit|Investitionstätigkeit|Finanzierungstätigkeit)", z)
            if h:
                ab = h.group(2); continue
            m = re.match(rf"^(Einzahlungen|Auszahlungen|Saldo): ({NUM}) EUR ({NUM}) EUR", z)
            if m and ab:
                for sp, v in (("Plan", m.group(2)), ("Ist", m.group(3))):
                    out.append(dict(ja_jahr=j, rechenwerk="Finanzrechnung", abschnitt=ab, position=m.group(1),
                                    spalte=f"{sp} {j}", betrag_eur=zahl(v), dokument_id=dok, seite=pno, roh=v,
                                    verfahren="Textebene"))
                if m.group(1) == "Saldo":
                    ab = None


# Abschrift 2020 → Bezeichnungen der Bilanzen 2019 und 2021–2024 (Abschnitt, Positionen)
GLEICHNAMIG = {
    ("Aktiva", "1"): ("Aktiva", ["Summe: Anlagevermögen"]),
    ("Aktiva", "1.1"): ("Aktiva", ["1.1 Immaterielles Vermögen", "Summe: Immaterielles Vermögen"]),
    ("Aktiva", "1.2"): ("Aktiva", ["Summe: Sachanlagevermögen"]),
    ("Aktiva", "1.3"): ("Aktiva", ["Summe: Finanzanlagen"]),
    ("Aktiva", "2"): ("Aktiva", ["Summe: Umlaufvermögen"]),
    ("Aktiva", "3"): ("Aktiva", ["3. aktive Rechnungsabgrenzungsposten"]),
    ("Passiva", "4"): ("Aktiva", ["4. nicht durch Eigenkapital gedeckter Fehlbetrag"]),  # 2020 auf der Passivseite gedruckt
    ("Passiva", "1"): ("Passiva", ["Summe: Eigenkapital"]),
    ("Passiva", "2"): ("Passiva", ["Summe: Sonderposten"]),
    ("Passiva", "3"): ("Passiva", ["Summe: Rückstellungen"]),
    ("Passiva", "4V"): ("Passiva", ["Summe: Verbindlichkeiten"]),
    ("Passiva", "5"): ("Passiva", ["5. passive Rechnungsabgrenzungsposten"]),
}


def bilanz_abschrift(out):
    """Vermögensrechnung 2020 (JA 2020/21 Anlage 8, S. 50–52) ist nur als Bild gedruckt: Abschrift von Hand in
    data/ja/abschrift/vermoegensrechnung_2020.csv, gesichert durch Teilsummen, Aktiva = Passiva und den Abgleich
    der Anfangsspalte mit der Bilanz 31.12.2019 (Prüfungen unten)."""
    # Unterpositionen: Bezeichnung wie in der Bilanz 2019 (gleiche Positionsnummer), damit Zeitreihen 2020 finden
    namen19 = {}
    for r in out:
        m = re.match(r"^(\d+(?:\.\d+)+) ", r["position"])
        if r["ja_jahr"] == 2019 and r["rechenwerk"] == "Bilanz" and m:
            namen19[(r["abschnitt"], m.group(1))] = r["position"]
    f = OUT / "abschrift" / "vermoegensrechnung_2020.csv"
    with open(f, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            ab = r["abschnitt"]
            pos = f"Summe {ab.upper()}" if r["nr"] == "Summe" else namen19.get((ab, r["nr"]), f"{r['nr']} {r['position']}")
            namen = [pos]
            nr = "4V" if (ab, r["nr"]) == ("Passiva", "4") and r["position"].startswith("Verbindlichkeiten") else r["nr"]
            if (ab, nr) in GLEICHNAMIG:  # Hauptposten wie in den übrigen Jahren benennen (Hinweis P zu #224)
                ab, namen = GLEICHNAMIG[(ab, nr)]
            for name in namen:
                for sp, v in (("31.12.2019", r["beginn"]), ("31.12.2020", r["ende"])):
                    out.append(dict(ja_jahr=2020, rechenwerk="Bilanz", abschnitt=ab, position=name, spalte=sp,
                                    betrag_eur=zahl(v), dokument_id="REG_2020_2021_JA_Jahresabschluss", seite=int(r["seite"]),
                                    roh=v, verfahren="Abschrift Bild"))


def main():
    out = []
    for f in sorted((ROOT / "raw" / "pdf").glob("*_JA_Jahresabschluss.pdf")):
        jahr = int(f.name.split("_")[0][-4:])  # „2020-2021“ → Bilanz 2021 (gemeinsamer Abschluss 2020/21)
        dok = "REG_" + re.sub(r"\W+", "_", f.stem)
        with pdfplumber.open(f) as pdf:
            bilanz(pdf, dok, jahr, out); ergebnis(pdf, dok, jahr, out); finanz(pdf, dok, jahr, out)
    bilanz_abschrift(out)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "ja_eckwerte.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter=";"); wr.writeheader(); wr.writerows(out)
    # Prüfungen: Summe AKTIVA = Summe PASSIVA; Vorjahresspalte = Bilanz des Vergleichsjahres (Abgleich über die
    # Positionsnummer, weil die Abschrift 2020 andere Bezeichnungen trägt); Ergebnis = Erträge − Aufwendungen;
    # Jahresergebnis der Ergebnisrechnung = Bilanzposition Passiva 1.4
    v = {(r["ja_jahr"], r["rechenwerk"], r["abschnitt"], r["position"], r["spalte"]): r["betrag_eur"] for r in out}

    def bil(j, sp):  # {(Abschnitt, Positionsnummer oder Summe): Betrag}
        d = {}
        for k, x in v.items():
            if k[0] == j and k[1] == "Bilanz" and k[4] == sp:
                m = re.match(r"^(\d+(?:\.\d+)*)\.?\s", k[3])
                key = m.group(1) if m else (k[3] if k[3].startswith("Summe ") else None)
                if key:
                    d[(k[2], key)] = x
        return d

    pr = []
    for j in sorted({r["ja_jahr"] for r in out}):
        spalten = sorted({k[4] for k in v if k[0] == j and k[1] == "Bilanz"}, key=lambda s: s[-4:])
        for sp in spalten:
            a, p_ = v.get((j, "Bilanz", "Aktiva", "Summe AKTIVA", sp)), v.get((j, "Bilanz", "Passiva", "Summe PASSIVA", sp))
            pr.append((f"{j} Bilanz {sp}: Summe AKTIVA = Summe PASSIVA", a is not None and a == p_, f"{a} / {p_}"))
        if len(spalten) == 2:
            vj = int(spalten[0][-4:])
            alt, neu = bil(vj, spalten[0]), bil(j, spalten[0])
            if alt:
                ab = [k for k in alt if k in neu and abs(alt[k] - neu[k]) > 0.005]
                pr.append((f"{j} Bilanz: Vorjahresspalte {spalten[0]} = Bilanz {vj}", not ab and len(set(alt) & set(neu)) > 30,
                           f"{len(set(alt) & set(neu))} Positionen, Abweichungen {ab[:5]}"))
        for sp in ("Plan", "Ergebnis"):
            e, a, x = (v.get((j, "Ergebnisrechnung", "Ordentliches Ergebnis", k, f"{sp} {j}")) for k in ("Erträge", "Aufwendungen", "Ergebnis"))
            pr.append((f"{j} Ergebnisrechnung {sp}: Erträge − Aufwendungen = Ergebnis", None not in (e, a, x) and abs(e - a - x) < 0.01, f"{e} − {a} = {x}"))
        je = v.get((j, "Ergebnisrechnung", "Jahresergebnis", "Jahresergebnis", f"Ergebnis {j}"))
        jb = bil(j, f"31.12.{j}").get(("Passiva", "1.4"))
        pr.append((f"{j} Jahresergebnis Ergebnisrechnung = Bilanz Passiva 1.4", None not in (je, jb) and abs(je - jb) < 0.01, f"{je} / {jb}"))
        for ab_ in ("Laufende Verwaltungstätigkeit", "Investitionstätigkeit", "Finanzierungstätigkeit"):
            for sp in ("Plan", "Ist"):
                e, a, x = (v.get((j, "Finanzrechnung", ab_, k, f"{sp} {j}")) for k in ("Einzahlungen", "Auszahlungen", "Saldo"))
                pr.append((f"{j} Finanzrechnung {ab_} {sp}: Ein − Aus = Saldo", None not in (e, a, x) and abs(e - a - x) < 0.01, f"{e} − {a} = {x}"))
    # Abschrift 2020: Teilsummen (Position = Summe der direkten Unterpositionen), direkt aus der Abschrift
    with open(OUT / "abschrift" / "vermoegensrechnung_2020.csv", encoding="utf-8") as fh:
        ab_rows = list(csv.DictReader(fh, delimiter=";"))
    for sp in ("beginn", "ende"):
        d = {(r["abschnitt"], r["nr"]): zahl(r[sp]) for r in ab_rows
             if r["nr"] != "Summe" and not r["position"].startswith("Nicht durch Eigenkapital")}
        fehl = [p for (ab_, p), x in d.items()
                if (ks := [k for k in d if k[0] == ab_ and k[1].startswith(p + ".") and k[1].count(".") == p.count(".") + 1])
                and abs(sum(d[k] for k in ks) - x) > 0.005]
        pr.append((f"2020 Bilanz {sp} (Abschrift): Teilsummen stimmen", not fehl, f"Abweichungen {fehl}"))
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
