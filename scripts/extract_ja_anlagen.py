"""Anlagen 3–5 der Jahresabschlüsse 2019–2024 → data/ja/ (Auftrag Christian 16.12.2026: Jahresabschlüsse nachziehen).

- Anlage 3 Verbindlichkeitenübersicht → ja_verbindlichkeiten.csv
  2019 auf Textebene, 2021–2024 nur als Bild gedruckt: Abschrift von Hand in data/ja/abschrift/anlage3_verbindlichkeiten.csv.
  Gesichert durch Zeilen- und Spaltensummen und den Abgleich mit der Bilanz (Passiva 4.1–4.7, Summe Verbindlichkeiten).
  Den Abschluss 2020 gibt es nur gemeinsam mit 2021 (Spalte „Beginn“ der Übersicht 2021 = 31.12.2020).
- Anlage 4 Kreditübersicht → ja_kredite.csv (je Kredit Nennbetrag, Bank, Zins, Zinsbindung, Tilgung, Restkapital).
  Prüfung: Summe Restkapital = gedruckte Summe = Bilanz Passiva 4.2.
- Anlage 5 übertragene Ermächtigungen → ja_ermaechtigungen.csv (Teilhaushalte und Investitionsmaßnahmen:
  fortgeschriebener Ansatz, Ergebnis, übertragene Ansätze). Prüfung: Maßnahmen je Teilhaushalt = gedruckte Summe.
  JA 2024 Anlage 5 ist nur als Bild in geringer Auflösung gedruckt (S. 46–48) und wird nicht erfasst.

Werte wie gedruckt (EUR). dokument_id wie extract_ja.py (REG_<Dateiname>). Voraussetzung: extract_ja.py ist gelaufen
(Bilanzabgleich liest data/ja/ja_eckwerte.csv).

Aufruf: python3 -I scripts/extract_ja_anlagen.py
"""
import csv, pathlib, re
import pdfplumber

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "ja"
NUM = r"-?\d{1,3}(?:\.\d{3})*,\d{2}"
A3_ZEILEN = {"1": "Anleihen", "2": "Verbindlichkeiten aus Kreditaufnahmen für Investitionen und Investitionsfördermaßnahmen",
             "3": "Verbindlichkeiten aus Liquiditätskrediten",
             "4": "Verbindlichkeiten aus Vorgängen, die Kreditaufnahmen wirtschaftlich gleichkommen",
             "5": "Verbindlichkeiten aus Lieferungen und Leistungen", "6": "Verbindlichkeiten aus Transferleistungen",
             "7": "Sonstige Verbindlichkeiten", "Summe": "Summe", "N1": "Nachrichtlich: Haftungsverhältnisse",
             "N1.1": "Nachrichtlich: Bürgschaften", "N1.2": "Nachrichtlich: Gewährverträge",
             "N1.3": "Nachrichtlich: ähnliche Verträge", "N2": "Nachrichtlich: Sonstige Vorbelastungen"}
A3_SPALTEN = ["Beginn des Haushaltsjahres", "Ende des Haushaltsjahres", "Restlaufzeit bis 1 Jahr",
              "Restlaufzeit 1 bis 5 Jahre", "Restlaufzeit über 5 Jahre"]


def zahl(s):
    return round(float(s.strip().replace(".", "").replace(",", ".")), 2)


def dok_id(f):
    return "REG_" + re.sub(r"\W+", "_", f.stem)


def ja_dateien():
    for f in sorted((ROOT / "raw" / "pdf").glob("*_JA_Jahresabschluss.pdf")):
        yield int(f.name.split("_")[0][-4:]), f


def seiten_ab(texte, start, ende):
    """Seitennummern ab der ersten Seite, deren Kopf start enthält, bis vor die erste Folgeseite mit ende im Kopf."""
    erste = next((i for i, t in enumerate(texte) if re.search(start, t[:300]) and "Anlagen zur Bilanz" not in t[:300]), None)
    if erste is None:
        return []
    letzte = next((i for i in range(erste + 1, len(texte)) if re.search(ende, texte[i][:300])), len(texte))
    return list(range(erste, letzte))


# ---------- Anlage 3 ----------
def anlage3():
    rows = []
    with open(OUT / "abschrift" / "anlage3_verbindlichkeiten.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            j = int(r["ja_jahr"])
            dok = "REG_2020_2021_JA_Jahresabschluss" if j == 2021 else f"REG_{j}_JA_Jahresabschluss"
            for i, sp in enumerate(A3_SPALTEN, 1):
                rows.append(dict(ja_jahr=j, nr=r["nr"], art=A3_ZEILEN[r["nr"]], spalte=sp, betrag_eur=zahl(r[f"sp{i}"]),
                                 dokument_id=dok, seite=int(r["seite"]), roh=r[f"sp{i}"], verfahren=r["verfahren"]))
    return rows


# ---------- Anlage 4 ----------
KREDIT = re.compile(rf"^(\d+[a-z]?) ({NUM}) ?(\D.*?) (?:(-?\d+,\d+) )?(\d{{2}}\.\d{{2}}\.\d{{4}}) "
                    rf"(\d[\d.]*,\d+ ?%|{NUM}(?: ?€)?) ({NUM})(.*)$")


def anlage4(pdf, texte, j, dok, rows, offen):
    seiten = seiten_ab(texte, r"Kreditübersicht", r"Anlage 5|Übersicht über die in das folgende Jahr")
    summe, summe_s = None, None
    for i in seiten:
        zeilen = texte[i].split("\n")
        for k, z in enumerate(zeilen):
            m = KREDIT.match(z)
            if m:
                nach = zeilen[k + 1] if k + 1 < len(zeilen) else ""
                n2 = re.match(r"^(\d+)\b(.*)$", nach)  # zweite Zeile: weitere Kennung (IFR-Nr.) und Bemerkung
                bem = (m.group(8).strip() + (" " + n2.group(2).strip() if n2 else
                                              (" " + nach.strip() if nach and not KREDIT.match(nach) and not re.fullmatch(NUM, nach.strip()) else ""))).strip()
                rows.append(dict(ja_jahr=j, kennung=m.group(1), kennung2=n2.group(1) if n2 else "",
                                 nennbetrag_eur=zahl(m.group(2)), bank=m.group(3).strip(), zins_prozent=m.group(4) or "",
                                 zinsbindung_bis=m.group(5), tilgung=m.group(6).strip(), restkapital_eur=zahl(m.group(7)),
                                 bemerkung=bem, dokument_id=dok, seite=i + 1, roh=z, verfahren="Textebene"))
            elif re.fullmatch(NUM, z.strip()):
                summe, summe_s = zahl(z), i + 1
            elif re.match(rf"^\d+[a-z]? {NUM}", z):
                offen.append(f"{dok} S. {i + 1}: Kreditzeile nicht gelesen: {z}")
    return summe, summe_s


# ---------- Anlage 5 ----------
KOPF = re.compile(r"^(Art der Aufwendungen|Ansatz \d{4}|\d{4} \d{4} Ansätze|1 2 3 4$|Fortgeschriebener|Übertragene|Anlage 5|"
                  r"Übersicht über die in das folgende|Aufwendungen und Auszahlungen|dungen und Auszahlungen|\d+$)")
ABSCHNITT = re.compile(r"^(\d\.(?:\d\.?)*)\s+([A-Za-zÄÖÜäöü].*)$")


def anlage5(pdf, texte, j, dok, rows, summen, offen):
    seiten = seiten_ab(texte, r"Anlage 5", r"Anlage 6")
    if seiten and sum(len(texte[i]) for i in seiten) < 500:
        offen.append(f"{dok} S. {seiten[0] + 1}–{seiten[-1] + 1}: Anlage 5 nur als Bild gedruckt, nicht erfasst")
        return
    ab, th, rest = None, None, ""
    for i in seiten:
        for z in texte[i].split("\n"):
            z = z.strip()
            if not z or KOPF.match(z):
                rest = ""; continue
            m = ABSCHNITT.match(z)
            if m and not re.search(rf"{NUM} {NUM} {NUM}$", z):  # Abschnittszeile, ggf. mit einzelnem Betrag (JA 2022 S. 41)
                titel = re.sub(rf"\s+{NUM}$", "", m.group(2))
                ab, th, rest = f"{m.group(1).rstrip('.')} {titel}", None, ""; continue
            m = re.match(r"^Teilhaushalt (\d+):?$", z)
            if m:
                th, rest = int(m.group(1)), ""; continue
            m = re.match(rf"^Summe ({NUM})$", z)
            if m:
                summen.append(dict(ja_jahr=j, abschnitt=ab, teilhaushalt=th, betrag=zahl(m.group(1)), dokument_id=dok, seite=i + 1))
                rest = ""; continue
            m = re.match(rf"^(.*?)\s*({NUM}) ({NUM}) ({NUM})$", z)
            if not m:
                rest = (rest + " " + z).strip(); continue
            label = m.group(1).strip()
            t = re.match(r"^Teilhaushalt (\d+)$", label)
            if t:
                th_z, massnahme, label = int(t.group(1)), "", label
            else:
                if rest and not re.match(r"^\d{5}[.,]", label):
                    label = (rest + " " + label).strip()
                mm = re.match(r"^(\d{5}[.,]\S+(?: \d\d\.\d{4,5})?)\s+(.*)$", label)
                if mm and mm.group(1)[5] == ",":  # Druckbild JA 2019 S. 48: „24321,Q082209/06“
                    offen.append(f"{dok} S. {i + 1}: Maßnahmennummer „{mm.group(1)}“ mit Komma gedruckt, als Punkt gelesen")
                    mm = re.match(r"^(.*)$", mm.group(1)[:5] + "." + mm.group(1)[6:] + " " + mm.group(2))
                    mm = re.match(r"^(\d{5}\.\S+(?: \d\d\.\d{4,5})?)\s+(.*)$", mm.group(1))
                th_z, massnahme, label = th, (mm.group(1) if mm else ""), (mm.group(2) if mm else label)
            rest = ""
            for sp, v in ((f"Fortgeschriebener Ansatz {j}", m.group(2)), (f"Ergebnis {j}", m.group(3)),
                          ("Übertragene Ansätze", m.group(4))):
                rows.append(dict(ja_jahr=j, abschnitt=ab, teilhaushalt=th_z, massnahme=massnahme, bezeichnung=label,
                                 spalte=sp, betrag_eur=zahl(v), dokument_id=dok, seite=i + 1, roh=v, verfahren="Textebene"))


# Prüfungen, die an der Quelle scheitern (Befund, kein Lesefehler)
QUELLBEFUND = {(2023, "2.2.1 Bauinvestitionen", 9): "gedruckte Summe passt nicht zu den 21 gedruckten Maßnahmen "
               "(Summe der Zeilen S. 43–44 = 8.518.149,23 EUR); Zeilen wie gedruckt erfasst, Summe als Quellbefund"}


def schreibe(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";"); wr.writeheader(); wr.writerows(rows)


def main():
    a3, a4, a5, summen5, offen, kredit_summe = anlage3(), [], [], [], [], {}
    for j, f in ja_dateien():
        dok = dok_id(f)
        with pdfplumber.open(f) as pdf:
            texte = [p.extract_text() or "" for p in pdf.pages]
            kredit_summe[j] = anlage4(pdf, texte, j, dok, a4, offen)
            anlage5(pdf, texte, j, dok, a5, summen5, offen)
    schreibe("ja_verbindlichkeiten.csv", a3); schreibe("ja_kredite.csv", a4); schreibe("ja_ermaechtigungen.csv", a5)

    # Bilanzwerte (Passiva 4.x) aus ja_eckwerte.csv
    bil = {}
    with open(OUT / "ja_eckwerte.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["rechenwerk"] == "Bilanz" and r["abschnitt"] == "Passiva":
                m = re.match(r"^4\.(\d) ", r["position"])
                key = m.group(1) if m else ("Summe" if r["position"] in ("Summe: Verbindlichkeiten", "4 Verbindlichkeiten") else None)
                if key:
                    bil[(r["spalte"][-4:], key)] = float(r["betrag_eur"])
    pr = []
    v3 = {(r["ja_jahr"], r["nr"], r["spalte"]): r["betrag_eur"] for r in a3}
    for j in sorted({r["ja_jahr"] for r in a3}):
        nrs = [n for n in A3_ZEILEN if (j, n, A3_SPALTEN[0]) in v3]
        f_z = [n for n in nrs if abs(sum(v3[(j, n, s)] for s in A3_SPALTEN[2:]) - v3[(j, n, A3_SPALTEN[1])]) > 0.005]
        pr.append((f"{j} Anlage 3: Restlaufzeiten = Ende des Jahres (je Zeile)", not f_z, f"Abweichungen {f_z}"))
        f_s = [s for s in A3_SPALTEN if abs(sum(v3[(j, n, s)] for n in "1234567") - v3[(j, "Summe", s)]) > 0.005]
        pr.append((f"{j} Anlage 3: Zeilen 1–7 = Summe (je Spalte)", not f_s, f"Abweichungen {f_s}"))
        for sp, stich in ((A3_SPALTEN[0], j - 1), (A3_SPALTEN[1], j)):
            ab, n = [], 0
            for nr in list("1234567") + ["Summe"]:
                b = bil.get((str(stich), nr))
                if b is None:
                    continue
                n += 1
                if abs(b - v3[(j, nr, sp)]) > 0.005:
                    ab.append(nr)
            pr.append((f"{j} Anlage 3 „{sp}“ = Bilanz 31.12.{stich} Passiva 4.x", n >= 8 and not ab, f"{n} Positionen, Abweichungen {ab}"))
    for j, (s, seite) in sorted(kredit_summe.items()):
        rk = round(sum(r["restkapital_eur"] for r in a4 if r["ja_jahr"] == j), 2)
        b = bil.get((str(j), "2"))
        pr.append((f"{j} Anlage 4: Summe Restkapital = gedruckte Summe (S. {seite})", s is not None and abs(rk - s) < 0.005, f"{rk} / {s}"))
        pr.append((f"{j} Anlage 4: gedruckte Summe = Bilanz 31.12.{j} Passiva 4.2", None not in (s, b) and abs(s - b) < 0.005, f"{s} / {b}"))
    for s in summen5:
        ist = round(sum(r["betrag_eur"] for r in a5 if r["ja_jahr"] == s["ja_jahr"] and r["abschnitt"] == s["abschnitt"]
                        and r["teilhaushalt"] == s["teilhaushalt"] and r["massnahme"] and r["spalte"] == "Übertragene Ansätze"), 2)
        ok = abs(ist - s["betrag"]) < 0.005
        qb = QUELLBEFUND.get((s["ja_jahr"], s["abschnitt"], s["teilhaushalt"]))
        pr.append((f"{s['ja_jahr']} Anlage 5 {s['abschnitt']} TH {s['teilhaushalt']}: Maßnahmen = Summe (S. {s['seite']})",
                   ok or ("QUELLE" if qb else False), f"{ist} / {s['betrag']}" + (f" – {qb}" if qb and not ok else "")))
    with open(OUT / "ja_anlagen_pruefungen.txt", "w", encoding="utf-8") as fh:
        for b, ok, d in pr:
            fh.write(f"{'QUELLE ' if ok == 'QUELLE' else 'OK ' if ok else '!! '}{b}: {d}\n")
        for d in offen:
            fh.write(f"HINWEIS: {d}\n")
    print(sum(1 for x in pr if x[1] is True), "von", len(pr), "Prüfungen ok,", sum(1 for x in pr if x[1] == "QUELLE"), "Quellbefund;", len(a3), "Werte Anl. 3,", len(a4), "Kredite,",
          len(a5), "Werte Anl. 5;", len(offen), "Hinweise")


if __name__ == "__main__":
    main()
