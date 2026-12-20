"""Zeilenparser für Stellenplantabellen (Teil A Beamte, Teil B Arbeitnehmer, Anlagen je Teilplan) – T25.1.

Liest die Wortpositionen der Original-PDFs (pdfplumber) statt des Seitentexts der DB, weil umbrochene
Funktionsbezeichnungen und Erläuterungen im Fließtext nicht sicher zuzuordnen sind.

Spalten werden je Seite an der Spaltennummernzeile „1 2 3 4 5 6“ ausgerichtet:
1 Funktion/Amtsbezeichnung · 2 Entgelt-/Besoldungsgruppe · 3 Stellen Haushaltsjahr · 4 Stellen Vorjahr ·
5 besetzt am 30.06. des Vorjahres · 6 Erläuterungen (KU-/KW-Vermerke).
"""
import re
from pathlib import Path

import pdfplumber

ZAHL = re.compile(r"^\d{1,3}(?:\.\d{3})*,\d{3}$")
GRUPPE = re.compile(r"^(?:[AB]\d{1,2}(?:hD|gD|mD|eD)?|S\s?\d{1,2}[ab]?|\d{1,2}[abc]?|Ü|AT)$")
KOPF = re.compile(r"^(Beamte auf Zeit|Laufbahngruppe|Beschäftigte|Tarifbeschäftigte|Wahlbeamte|Beamte|Sonstige|Auszubildende|Dienstordnungs)")
VERMERK = re.compile(r"(\d{1,3},\d{3})\s*\*\s*(KU|KW)\b(.*?)(?=\d{1,3},\d{3}\s*\*\s*K[UW]\b|$)", re.S)
DATUM = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})")


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def gruppe_norm(g, teil):
    """Einheitliche Schreibweise: Beamte A13hD/B6 bleiben, Tarif 09b -> E9b, S08a -> S8a."""
    g = g.replace(" ", "")
    if teil == "A" or g[0] in "AB" and g[1:2].isdigit():
        return g
    if g.startswith("S"):
        m = re.match(r"S0*(\d+)([ab]?)", g)
        return f"S{m.group(1)}{m.group(2)}"
    if g in ("Ü", "AT"):
        return g
    m = re.match(r"0*(\d+)([abc]?)", g)
    return f"E{m.group(1)}{m.group(2)}"


def zeilen(page, toleranz=2.6):
    """Wörter zu Zeilen bündeln (gleiche Oberkante ± toleranz)."""
    ws = sorted(page.extract_words(x_tolerance=1.2), key=lambda w: (round(w["top"], 1), w["x0"]))
    out = []
    for w in ws:
        if out and abs(out[-1][0] - w["top"]) <= toleranz:
            out[-1][1].append(w)
        else:
            out.append([w["top"], [w]])
    return [(top, sorted(z, key=lambda w: w["x0"])) for top, z in out]


def spaltenkopf(z):
    t = [w["text"] for w in z]
    return t == ["1", "2", "3", "4", "5", "6"]


def vermerke(text):
    """KU-/KW-Vermerke aus der Erläuterung: Anzahl, Art, Datum, von/zu-Gruppe."""
    out = []
    for anz, art, rest in VERMERK.findall(text):
        # Datum der Umwandlung/des Wegfalls steht direkt hinter KU <Zielgruppe> bzw. KW; spätere Daten im Text
        # („Stellenbewertung vom …“) sind Anlass, nicht Termin
        d = re.match(r"\s*(?:S?\s?\d{1,2}[abc]?(?:hD|gD|mD)?|A\s?\d+\w*|B\d)?\s*(\d{2})\.(\d{2})\.(\d{4})", rest)
        vz = re.search(r"von\s+(?:EG\s*|A\s*)?(S?\s?\d{1,2}[abc]?(?:hD|gD|mD)?|A\s?\d+\w*)\s+zu\s+(?:EG\s*|A\s*)?(S?\s?\d{1,2}[abc]?(?:hD|gD|mD)?|A\s?\d+\w*)", rest)
        typ = ("zum Termin" if d else "bei Ausscheiden/künftig") if art == "KU" else ("zum Termin" if d else "bei Ausscheiden/künftig")
        out.append({"anzahl": zahl(anz), "art": art, "typ": typ,
                     "datum": f"{d.group(3)}-{d.group(2)}-{d.group(1)}" if d else "",
                     "von": vz.group(1).replace(" ", "") if vz else "", "zu": vz.group(2).replace(" ", "") if vz else "",
                     "text": " ".join(rest.split())[:200]})
    return out


def parse_seiten(pdfpfad, seiten, teil_start=None):
    """Liefert (zeilen, summen) für die angegebenen PDF-Seiten (1-basiert).

    teil wird aus Seitenköpfen ermittelt („Teil A“/„A. Beamte“ bzw. „Teil B“/„B. Arbeitnehmer“);
    teilplan aus „Anlage zum Teilplan NNNNN“ (Fortsetzungsseiten erben den letzten Teilplan).
    """
    rows, summen = [], []
    teil, teilplan, abschnitt = teil_start, "", ""
    pdf = pdfplumber.open(pdfpfad)
    for s in seiten:
        page = pdf.pages[s - 1]
        pos = None
        cur = None
        zl = zeilen(page)
        # linker Rand der Funktionsspalte: kleinstes x0 der Zeilen mit drei Zahlen (Layout wechselt je Jahr)
        anker = [z[0]["x0"] for _, z in zl if sum(1 for w in z if ZAHL.match(w["text"])) >= 3]
        rand = min(anker) if anker else 31
        for top, z in zl:
            txt = " ".join(w["text"] for w in z)
            m = re.search(r"Anlage zum Teilplan (\d{5})", txt)
            if m:
                teilplan, abschnitt = m.group(1), ""
                continue
            if re.search(r"(^|Stellenplan )Teil A:|^A\. Beamte", txt):
                teil, abschnitt, cur = "A", "", None
                continue
            if re.search(r"(^|Stellenplan )Teil B:|^B\. Arbeitnehmer", txt):
                teil, abschnitt, cur = "B", "", None
                continue
            if spaltenkopf(z):
                c = [w["x0"] for w in z]
                pos = {"p2": c[1], "p3": c[2], "p4": c[3], "p5": c[4], "p6": c[5]}
                continue
            if pos is None:
                continue
            grenze6 = pos["p5"] + 25
            zahlen = [w for w in z if ZAHL.match(w["text"]) and w["x0"] < grenze6]
            erl = [w for w in z if w["x0"] >= grenze6]
            links = [w for w in z if w["x0"] < pos["p3"] - 25 and w not in zahlen]
            if len(zahlen) == 3:
                # Gruppe = letztes Wort links, das dem Muster entspricht und in der Spalte 2 steht
                g = [w for w in links if GRUPPE.match(w["text"]) and w["x0"] >= pos["p2"] - 55]
                name = [w for w in links if w not in g]
                nm = " ".join(w["text"] for w in name)
                werte = [zahl(w["text"]) for w in sorted(zahlen, key=lambda w: w["x0"])]
                if not g or (name and name[0]["x0"] >= rand + 60):
                    summen.append({"seite": s, "teil": teil, "teilplan": teilplan, "text": " ".join(w["text"] for w in links),
                                   "soll": werte[0], "soll_vj": werte[1], "besetzt_vj": werte[2]})
                    cur = None
                    continue
                cur = {"seite": s, "teil": teil, "teilplan": teilplan, "abschnitt": abschnitt, "funktion": nm,
                       "gruppe_orig": g[-1]["text"], "gruppe": gruppe_norm(g[-1]["text"], teil),
                       "soll": werte[0], "soll_vj": werte[1], "besetzt_vj": werte[2],
                       "erlaeuterung": " ".join(w["text"] for w in erl)}
                rows.append(cur)
                continue
            if zahlen:
                # Zeile mit 1–2 Zahlen links der Erläuterung: nicht erwartet -> als Fehler melden
                summen.append({"seite": s, "teil": teil, "teilplan": teilplan, "text": "UNVOLLSTÄNDIG " + txt,
                               "soll": None, "soll_vj": None, "besetzt_vj": None})
                continue
            if links and links[0]["x0"] >= rand + 5 and KOPF.match(" ".join(w["text"] for w in links)):
                abschnitt = " ".join(w["text"] for w in links)
                cur = None
                continue
            if cur is not None:
                if links and links[0]["x0"] < rand + 4:
                    cur["funktion"] += " " + " ".join(w["text"] for w in links)
                if erl:
                    cur["erlaeuterung"] = (cur["erlaeuterung"] + " " + " ".join(w["text"] for w in erl)).strip()
    return rows, summen


# ---------------------------------------------------------------------------------------------
# Anlage zum Stellenplan: Nachwuchskräfte und informatorisch beschäftigte Dienstkräfte
# Spalten: Funktion · Art des Entgelts · Stellen Haushaltsjahr · besetzt am 01.10. des Vorjahres ·
# Befristung („bis TT.MM.JJJJ“) · Erläuterung. Zellen sind ab 2022 vertikal zentriert (Name über und
# unter der Zahlenzeile), 2021 oben bündig -> Fragmente werden der nächstgelegenen Zahlenzeile zugeordnet.
KATEGORIEN = ("Nachwuchskräfte", "Sonstige", "Projektstellen", "Einarbeitungsstellen", "Befristete Stellen")


def parse_info(pdfpfad, seiten, oben_buendig=False):
    rows, summen = [], []
    kat = ""
    pdf = pdfplumber.open(pdfpfad)
    fertig = False
    for s in seiten:
        if fertig:
            break
        zl = zeilen(pdf.pages[s - 1])
        anker_idx = [i for i, (_, z) in enumerate(zl)
                     if sum(1 for w in z if ZAHL.match(w["text"])) >= 2]
        if not anker_idx:
            continue
        # Spaltenlage aus der ersten Zahlenzeile; danach zählt jede Zeile mit einer Zahl in Spalte Soll
        # (Besetzungszelle ist in Einzelfällen leer, z. B. HH2025_T1 S. 281)
        from collections import Counter
        erste, zweite = Counter(), Counter()
        for i in anker_idx:
            nums = sorted([w for w in zl[i][1] if ZAHL.match(w["text"])], key=lambda w: w["x0"])
            erste[round(nums[0]["x1"])] += 1  # Zahlen rechtsbündig -> x1 stabiler als x0
            zweite[round(nums[1]["x1"])] += 1
        x_soll1, x_bes1 = erste.most_common(1)[0][0], zweite.most_common(1)[0][0]
        x_soll = x_soll1 - 20
        x_bes = x_bes1 - 20
        anker_idx = [i for i, (_, z) in enumerate(zl)
                     if any(ZAHL.match(w["text"]) and abs(w["x1"] - x_soll1) < 6 for w in z)]
        eg_x = next((w["x0"] for _, z in zl for w in z if w["text"] == "Entgeltes"), x_soll - 60) - 15
        zuordnung = {i: {"name": [], "erl": []} for i in anker_idx}
        lauf = {}
        for i, (top, z) in enumerate(zl):
            txt = " ".join(w["text"] for w in z)
            if txt.strip() in KATEGORIEN:
                kat = txt.strip()
                lauf[i] = ("kat", kat)
                continue
            if txt.startswith("Produktgruppe") or txt.startswith("Budget "):
                fertig = True
                break
            lauf[i] = ("zeile", kat)
            if i in anker_idx or not zl or z[0]["x0"] < 0:
                continue
            if txt.startswith("Summe") or re.match(r"^\d{1,3}$", txt) or txt.startswith("Anlage zum") or i < anker_idx[0] - 1 and kat == "" :
                continue
            # nächstgelegene Zahlenzeile (gleiche Kategorie)
            kand = [j for j in anker_idx if lauf.get(j, ("", kat))[1] == kat or j > i]
            if oben_buendig:
                vor = [j for j in kand if j < i]
                ziel = vor[-1] if vor else None
            else:
                ziel = min(kand, key=lambda j: (abs(zl[j][0] - top), -j)) if kand else None
            if ziel is None:
                continue
            for w in z:
                (zuordnung[ziel]["name"] if w["x0"] < eg_x else zuordnung[ziel]["erl"] if w["x0"] > x_bes + 40 else []).append((top, w))
        for i in anker_idx:
            if i not in lauf or lauf[i][0] != "zeile":
                continue
            top, z = zl[i]
            # Besetzungsspalte ist nicht auf allen Seiten gleich ausgerichtet (HH2023_HP S. 256: Nachwuchs
            # rechtsbündig bei x≈332, Projektstellen bei x≈373) -> zweite Zahl links der Befristung
            nums = sorted([w for w in z if ZAHL.match(w["text"]) and w["x1"] < x_soll1 + 160], key=lambda w: w["x0"])
            besetzt = zahl(nums[1]["text"]) if len(nums) > 1 else None
            rand_rechts = max(w["x1"] for w in nums) + 3
            name = [w for w in z if w["x0"] < eg_x]
            eg = [w for w in z if eg_x <= w["x0"] < nums[0]["x0"] - 3]
            rest = [w for w in z if w["x0"] > rand_rechts]
            rtxt = " ".join(w["text"] for w in rest)
            m = re.match(r"bis\s*(\d{2})\.(\d{2})\.(\d{4})\s*(.*)", rtxt)
            if txt_summe(name):
                summen.append({"seite": s, "kategorie": lauf[i][1], "soll": zahl(nums[0]["text"]), "besetzt": besetzt})
                continue
            vorn = sorted([(t, w) for t, w in zuordnung[i]["name"] if t < top], key=lambda x: (x[0], x[1]["x0"]))
            hinten = sorted([(t, w) for t, w in zuordnung[i]["name"] if t > top], key=lambda x: (x[0], x[1]["x0"]))
            nm = " ".join([w["text"] for _, w in vorn] + [w["text"] for w in name] + [w["text"] for _, w in hinten])
            erl_frag = sorted(zuordnung[i]["erl"], key=lambda x: (x[0], x[1]["x0"]))
            erl_vorn = [w["text"] for t, w in erl_frag if t < top]
            erl_hint = [w["text"] for t, w in erl_frag if t > top]
            erl = " ".join(erl_vorn + ([m.group(4)] if m else [rtxt]) + erl_hint).strip()
            egt = " ".join(w["text"] for w in eg)
            rows.append({"seite": s, "kategorie": lauf[i][1], "funktion": nm.strip(), "entgelt_orig": egt,
                         "gruppe": gruppe_norm(egt, "B") if GRUPPE.match(egt.replace(" ", "")) else "",
                         "soll": zahl(nums[0]["text"]), "besetzt_0110_vj": besetzt,
                         "befristet_bis": f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else "",
                         "erlaeuterung": erl})
    return rows, summen


def txt_summe(name):
    return bool(name) and name[0]["text"] in ("Summe", "Insgesamt", "insgesamt")


def parse_info_text(pdfpfad, von, bis):
    """Informatorischer Teil aus gedrehten Seiten (HH 2020, /Rotate 270): pdftotext -layout liefert hier
    je Stelle genau eine Zeile. Besetzung in HH 2020: „beschäftigt am 01.10. des Vorjahres“."""
    import subprocess
    rows, summen, kat = [], [], ""
    for s in range(von, bis + 1):
        txt = subprocess.run(["pdftotext", "-f", str(s), "-l", str(s), "-layout", str(pdfpfad), "-"],
                             capture_output=True, text=True, check=True).stdout
        for line in txt.splitlines():
            t = line.strip()
            if t in KATEGORIEN:
                kat = t
                continue
            m = re.match(r"^(?P<name>\S.*?)?\s{2,}(?:(?P<eg>\S+(?: \S+)?)\s{2,})?(?P<soll>\d{1,3},\d{3})\s+(?P<bes>\d{1,3},\d{3})"
                         r"(?:\s+bis\s+(?P<d>\d\d)\.(?P<m>\d\d)\.(?P<y>\d{4}))?\s*(?P<erl>.*)$", line)
            if not m:
                continue
            name = (m.group("name") or "").strip()
            if name.startswith("Summe"):
                summen.append({"seite": s, "kategorie": kat, "soll": zahl(m.group("soll")), "besetzt": zahl(m.group("bes"))})
                continue
            eg = (m.group("eg") or "").strip()
            rows.append({"seite": s, "kategorie": kat, "funktion": name, "entgelt_orig": eg,
                         "gruppe": gruppe_norm(eg, "B") if GRUPPE.match(eg.replace(" ", "")) else "",
                         "soll": zahl(m.group("soll")), "besetzt_0110_vj": zahl(m.group("bes")),
                         "befristet_bis": f"{m.group('y')}-{m.group('m')}-{m.group('d')}" if m.group("y") else "",
                         "erlaeuterung": m.group("erl").strip()})
    return rows, summen
