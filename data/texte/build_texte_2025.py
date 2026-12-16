"""Erfasst alle beschreibenden Verwaltungstexte des Haushaltsplans 2025 (wörtlich) in
data/texte/texte_2025.jsonl. Aufruf aus dem Repo-Root: python3 -I data/texte/build_texte_2025.py
Benötigt pdftotext (poppler). Schema siehe data/texte/README_2025.md."""
import csv, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JAHR = 2025
PLAN = "raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf"
NT = "raw/pdf/2025_NT1_HH-Plan_Lesefassung.pdf"
KORR = "raw/pdf/2025_NT1_Korrektur-Vorbericht-Ruecklagen.pdf"
OUT = ROOT / "data/texte/texte_2025.jsonl"


def seiten(pdf, layout=False):
    cmd = ["pdftotext"] + (["-layout"] if layout else []) + [str(ROOT / pdf), "-"]
    txt = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return txt.split("\f")  # Index 0 = PDF-Seite 1 (= gedruckte Seitenzahl)


def sauber(s):
    zeilen = [re.sub(r"[ \t]+", " ", z).strip() for z in s.replace("­", "-").split("\n")]
    out, leer = [], False
    for z in zeilen:
        if z.startswith("\\\\rhein\\"):  # Druckvorlagen-Fußzeile
            continue
        if not z:
            if not leer and out:
                out.append("")
            leer = True
            continue
        out.append(z); leer = False
    return "\n".join(out).strip()


# --- Zuordnungen wie im Original 2025 ----------------------------------------
amt_bez = {}
for r in csv.DictReader(open(ROOT / "data/hh2025/aemter.csv", encoding="utf-8")):
    amt_bez[r["budget_kz"]] = r["bezeichnung"].split(" Bei den ")[0].strip()
prod_budget = {r["produkt_nr"]: r["budget_kz"] for r in csv.DictReader(open(ROOT / "data/hh2025/amt_produkt.csv", encoding="utf-8"))}
prod = {r["produkt_nr"]: r for r in csv.DictReader(open(ROOT / "data/hh2025/produkte.csv", encoding="utf-8"))}


def zuordnung_produkt(nr):
    p = prod.get(nr)
    b = prod_budget.get(nr)
    return dict(th=p["budget_kz"] if p else (nr and None), budget=b, amt=amt_bez.get(b) if b else None,
                produkt_nr=nr, produkt_name=p["bezeichnung"] if p else None)


def zuordnung_ueberschrift(u):
    z = dict(th=None, budget=None, amt=None, produkt_nr=None, produkt_name=None)
    m = re.search(r"(?<!\d)(\d{5})(?!\d)", u)
    if m and (m.group(1) in prod):
        return zuordnung_produkt(m.group(1))
    m = re.search(r"(?:Teil)?[Bb]udget\s+(\d{1,2})(?:-(\d))?\b", u)
    if m:
        th = m.group(1).zfill(2)
        kz = th + ("-" + m.group(2) if m.group(2) else "")
        z.update(th=th if th != "99" else None, budget=kz, amt=amt_bez.get(kz))
    return z


ABSCHNITT_PI = {"Produktbeschreibung": "Beschreibung", "Zielgruppe": "Beschreibung", "Ziele": "Ziele",
                "Auftragsgrundlage": "Auftragsgrundlage", "Rechtsbindungsgrad": "Rechtsbindung",
                "Personaleinsatz": "Personal", "Produktverantwortung": "Personal",
                "Erläuterungen": "Erlaeuterung"}

HEAD = re.compile(r"^(?:[IVX]{1,4}\.\s+[A-ZÄÖÜ][a-zäöüß]{2,}.*|Produkte?\s+\d{5}\b.*|\d{5}\s*[-–]\s*\S.*|"
                  r"(?:Teil)?[Bb]udget\s+\d{1,2}(?:-\d)?\s+[-–]\s+\S.*|"
                  r"Erläuterung(?:en)? der Planänderungen.*|Haushaltsjahr 20\d\d|Ergebnishaushalt|Investitionshaushalt|"
                  r"Leistungen aus dem Finanzausgleich|Kreisumlage|Hochbau \(Anlage \d\)|Tiefbau \(Anlage \d\)|"
                  r"Verpflichtungsermächtigungen|Bewegliches Anlagevermögen.*|Liquidität|Verschuldung des Landkreises|"
                  r"Abschreibungen inkl\..*|Entwicklung des (?:Vermögens|Eigenkapitals)|Finanzierung der Investitionen|"
                  r"Stellenentwicklung|Durchschnittliche Stellenbesetzung|Soziale Leistungen)$")
HEAD_NUM = re.compile(r"^\d\.(?:\d\.?)?\s+[A-ZÄÖÜ][a-zäöüß]+(?:\s+\S+){0,6}$")  # nur Budgetierungsrichtlinie
ROEMISCH = re.compile(r"^[IVX]{1,4}\.$")


def segmentiere(pages, von, bis, start_ueberschrift, nummern=False):
    """Zerlegt Fließtextseiten an Gliederungsüberschriften; jeder Abschnitt bleibt auf einer Seite
    (Seitenbeleg exakt). Über Seitengrenzen wird die Überschrift mit '(Forts.)' weitergeführt.
    Kleinstabschnitte (< 150 Zeichen, z. B. Aufzählungen 'Budget 07 Jugend') bleiben im vorigen Abschnitt."""
    segs, aktuell = [], start_ueberschrift
    for s in range(von, bis + 1):
        txt = sauber(pages[s - 1])
        zeilen = txt.split("\n")
        if zeilen and zeilen[0].strip() == str(s):
            zeilen = zeilen[1:]
        cur = {"seite": s, "ueberschrift": aktuell + " (Forts.)", "zeilen": []}
        blocks = [cur]
        # römische Gliederungsziffer allein auf einer Zeile mit der nächsten Textzeile verbinden
        zz = []
        for z in zeilen:
            if zz and ROEMISCH.match(zz[-1]) and z:
                zz[-1] = zz[-1] + " " + z
            elif zz and ROEMISCH.match(zz[-1]) and not z:
                continue
            else:
                zz.append(z)
        for z in zz:
            if len(z) < 120 and (HEAD.match(z) or (nummern and HEAD_NUM.match(z))) and not re.search(r"\d[\d.]*,\d\s*$", z):
                cur = {"seite": s, "ueberschrift": z, "zeilen": [z]}
                blocks.append(cur)
            else:
                cur["zeilen"].append(z)
        merged = []
        for b in blocks:
            t = "\n".join(b["zeilen"]).strip()
            if merged and len(t) < 150:
                merged[-1]["zeilen"] += b["zeilen"]
            else:
                merged.append(b)
        for b in merged:
            t = "\n".join(b["zeilen"]).strip()
            if t:
                segs.append((b["seite"], b["ueberschrift"], t))
        if merged and merged[-1]["ueberschrift"]:
            aktuell = re.sub(r" \(Forts\.\)$", "", merged[-1]["ueberschrift"])
    return segs


def rec(dokument, pdf, seite, ebene, abschnitt, ueberschrift, text, **z):
    d = dict(jahr=JAHR, dokument=dokument, quelle_pdf=Path(pdf).name, seite=seite, ebene=ebene,
             th=None, budget=None, amt=None, produkt_nr=None, produkt_name=None)
    d.update({k: v for k, v in z.items() if k in d})
    d.update(abschnitt=abschnitt, ueberschrift=ueberschrift, text=text)
    return {k: (None if v == "" else v) for k, v in d.items()}


out = []
P = seiten(PLAN)
PL = seiten(PLAN, layout=True)

# 1. Allgemeine Angaben (S. 5–8), Budgetierungsrichtlinie (S. 11–14), Berechtigungsbudgets (S. 15–16)
for s in range(5, 9):
    t = sauber(P[s - 1])
    if t:
        out.append(rec("Plan", PLAN, s, "Vorbericht", "Sonstiges", "Allgemeine Angaben zum Landkreis Saalekreis", t))
for s, u, t in segmentiere(P, 11, 14, "Budgetierungsrichtlinie des Landkreises Saalekreis", nummern=True):
    out.append(rec("Plan", PLAN, s, "Vorbericht", "Sonstiges", "Budgetierungsrichtlinie – " + u, t))
for s in (15, 16):
    out.append(rec("Plan", PLAN, s, "Vorbericht", "Sonstiges", "Berechtigungsbudgets", sauber(P[s - 1])))

# 2. Vorbericht (S. 19–85)
for s, u, t in segmentiere(P, 19, 85, "Vorbericht zum Haushaltsplan 2025"):
    out.append(rec("Plan", PLAN, s, "Vorbericht", "Erlaeuterung", u, t, **zuordnung_ueberschrift(u)))

# 3. Einleitungsseiten der Teilhaushalte (Produktgliederung, Budgeteinheiten)
th_seiten = [s for s in range(283, 776) if "Teilergebnisplan" not in PL[s - 1][:1500]
             and "Teilfinanzplan" not in PL[s - 1][:1500] and len(sauber(P[s - 1])) > 10]
th = None
for s in th_seiten:
    t = sauber(P[s - 1])
    t = re.sub(r"^\d+\n+", "", t)
    m = re.search(r"Budget\s+(\d+)\s+(.*)", t)
    if m:
        th = m.group(1).zfill(2)
        thname = m.group(2).strip()
    out.append(rec("Plan", PLAN, s, "Teilhaushalt", "Beschreibung", f"Budget {int(th)} {thname} – Produktgliederung", t, th=th))

# 4. Produktinformationen (bestehender Export, Quelle db/haushalt_2025.sqlite = data/hh2025/produktinfo.jsonl)
pi = [json.loads(l) for l in open(ROOT / "data/hh2025/produktinfo.jsonl", encoding="utf-8")]
erfasst = {(d["produkt_nr"], d["seite_von"]) for d in pi if d["abschnitt"] == "Erläuterungen"}
for d in pi:
    out.append(rec("Plan", PLAN, d["seite_von"], "Produkt", ABSCHNITT_PI[d["abschnitt"]], d["abschnitt"], d["text"],
                   **zuordnung_produkt(d["produkt_nr"])))

# 4b. Ergänzung: Erläuterungen auf Produktseiten, die der Bestandsparser nicht erfasst hat
for s in range(283, 776):
    lay = PL[s - 1]
    m = re.search(r"Produkt\s+\d{2}[-­]?(\d{5})", lay)
    if not m or not re.search(r"^\s*Erläuterungen?\s*$", lay, re.M):
        continue
    nr = m.group(1)
    if (nr, s) in erfasst:
        continue
    teil = re.split(r"^\s*Erläuterungen?\s*$", lay, maxsplit=1, flags=re.M)[1]
    text = sauber(teil.split("\\\\rhein\\")[0])
    if text:
        out.append(rec("Plan", PLAN, s, "Produkt", "Erlaeuterung", "Erläuterungen", text, **zuordnung_produkt(nr)))

# 5. 1. Nachtrag: Vorbericht (S. 7–17) und Korrekturblatt
N = seiten(NT)
for s, u, t in segmentiere(N, 7, 17, "Vorbericht zum 1. Nachtragshaushaltsplan 2025"):
    out.append(rec("Nachtrag", NT, s, "Vorbericht", "Erlaeuterung", u, t, **zuordnung_ueberschrift(u)))
K = seiten(KORR)
for s, u, t in segmentiere(K, 1, len([p for p in K if p.strip()]), "Korrektur zum Vorbericht 1. Nachtrag 2025, Seite 17"):
    out.append(rec("Nachtrag", KORR, s, "Vorbericht", "Erlaeuterung", u, t, **zuordnung_ueberschrift(u)))

# --- 6. Tabellen im Textteil (Vorbericht S. 5–85, Nachtrag-Vorbericht S. 7–17) als Markdown -----------------
# Ausgelassen: Anlagen 1–4 zum Vorbericht (S. 86–118), Kennzahlentabellen der Produktblätter, Nachtrag S. 18–61
# (stehen bereits in db/haushalt_2025.sqlite: anlage_zeile, kennzahl, planaenderung, wert).
import pdfplumber


def zelle(c):
    return re.sub(r"\s+", " ", (c or "").replace("­", "-")).strip().replace("|", "/")


BETRAG = re.compile(r"^[-–]?\s?\d{1,3}(?:\.\d{3})*(?:,\d+)?\s?(?:%|€|EUR|TEUR)?$|^[-–]?\d+(?:,\d+)?$")


def betraege(c):
    """Liste der Beträge, wenn die Zelle nur aus Beträgen besteht (zeilen- oder leerzeichengetrennt), sonst None."""
    tok = (c or "").replace("\u00ad", "-").split()
    tok2 = []
    for t in tok:  # '- 1.000,0' -> '-1.000,0'
        if tok2 and tok2[-1] in ("-", "–"):
            tok2[-1] = "-" + t
        else:
            tok2.append(t)
    if tok2 and all(BETRAG.match(t) for t in tok2):
        return tok2
    return None


def zeilen_teilen(row):
    """Ein Betrag je Zelle: Druckblöcke mit mehreren Beträgen untereinander (Erträge/Aufwendungen/Zuschuss u. ä.)
    in getrennte Zeilen aufteilen. Textzellen: die letzten k Zeilen sind die Bezeichnungen, davor stehende Zeilen
    bilden den gemeinsamen Vorsatz (z. B. Budgetname)."""
    num = [betraege(c) for c in row]
    k = max((len(b) for b in num if b), default=0)
    if k < 2:
        return [[zelle(c) for c in row]]
    out_rows = [[""] * len(row) for _ in range(k)]
    for j, c in enumerate(row):
        b = num[j]
        if b:
            for i, v in enumerate(b):
                out_rows[i][j] = v
            continue
        L = []
        for z in (c or "").split("\n"):
            z = zelle(z)
            if not z:
                continue
            if L and (z[0].islower() or z.startswith("v.H.")):  # umbrochene Bezeichnung (z. B. "100,0 / v.H.")
                L[-1] += " " + z
            else:
                L.append(z)
        if not L:
            continue
        if len(L) >= k:
            vors = " ".join(L[:-k])
            for i, z in enumerate(L[-k:]):
                out_rows[i][j] = (vors + " – " + z) if vors else z
        else:
            out_rows[0][j] = " ".join(L)
            for i in range(1, k):
                out_rows[i][j] = "″" if j == 0 else ""
    return out_rows


def spannzellen(rows):
    """pdfplumber legt bei verbundenen Zellen (S. 7 VerbGem Weida-Land) den Text aller überspannten Zeilen in die erste
    Zelle. Die Zelle wird auf ihren eigenen Text gekürzt; Zeilen, die sonst nirgends stehen (z. B. 'Verband'), werden
    als eigene Tabellenzeile angehängt (Bezeichnung + Beträge)."""
    rows = [list(r) for r in rows]
    alle = " ".join(zelle(c) for r in rows for c in r[1:] if c)
    for i, r in enumerate(rows):
        c = r[0] or ""
        andere = [zelle(x) for x in r[1:] if x and zelle(x)]
        if "\n" in c and andere and andere[0] in c and zelle(c) != andere[0]:
            pos = c.index(andere[0])
            zeilen = c[pos:].split("\n")
            r[0] = c[:pos].strip()
            extra = []
            for z in zeilen[1:]:
                teile = z.split()
                name = " ".join(t for t in teile if not BETRAG.match(t))
                if name and name not in alle:
                    werte = [t for t in teile if BETRAG.match(t)]
                    extra.append([name] + [""] * (len(r) - 1 - len(werte)) + werte)
            if extra:
                # nach dem letzten Folge-Eintrag des Blocks einfügen
                j = i + 1
                while j < len(rows) and not (rows[j][0] or "").strip():
                    j += 1
                rows[j:j] = extra
    return rows


def markdown(rows):
    rows = spannzellen(rows)
    rows = [r for r in rows if any(zelle(c) for c in r)]
    if len(rows) < 2:
        return ""
    kopf0 = [zelle(c) for c in rows[0]]
    bloecke = []
    for r in rows[1:]:
        b = zeilen_teilen(r)
        v = bloecke[-1] if bloecke else None
        # Spalte, die pdfplumber als eigene Tabellenzeile liest (z. B. "Veränderung" im Nachtrag S. 8): in den Block davor einfügen
        if v and len(v) == len(b) and len(b) > 1 and not b[0][0] and all(len(x) == len(v[0]) for x in b) and all(
                not v[i][j] for j in range(len(b[0])) for i in range(len(b)) if any(bb[j] for bb in b)):
            for i in range(len(b)):
                for j in range(len(b[0])):
                    if b[i][j]:
                        v[i][j] = b[i][j]
            continue
        # Einzelwert-Zeilen (Spalte "Veränderung" je Betrag als eigene pdfplumber-Zeile): der Reihe nach in den Block davor
        nz = [j for j in range(len(b[0])) if b[0][j]] if len(b) == 1 else []
        if v and len(nz) == 1 and nz[0] > 0 and len(v) > 1:
            j = nz[0]
            frei = [i for i in range(len(v)) if j < len(v[i]) and not v[i][j]]
            if frei and all(not v[i][j] for i in frei) and frei == list(range(len(v) - len(frei), len(v))):
                v[frei[0]][j] = b[0][j]
                continue
        bloecke.append(b)
    rows = [kopf0] + [z for b in bloecke for z in b]
    n = max(len(r) for r in rows)
    rows = [r + [""] * (n - len(r)) for r in rows]
    # Spaltenkopf eine Spalte rechts neben seinen Werten (verbundene Kopfzellen): Kopf nach links ziehen
    for j in range(1, n):
        if rows[0][j] and not any(r[j] for r in rows[1:]) and not rows[0][j - 1] and any(r[j - 1] for r in rows[1:]):
            rows[0][j - 1], rows[0][j] = rows[0][j], ""
    leer = [j for j in range(n) if not any(r[j] for r in rows)]
    rows = [[c for j, c in enumerate(r) if j not in leer] for r in rows]
    kopf = "| " + " | ".join(rows[0]) + " |"
    trenn = "|" + "---|" * len(rows[0])
    return "\n".join([kopf, trenn] + ["| " + " | ".join(r) + " |" for r in rows[1:]])


def segment_zu(dokument, pdfname, seite, zeile_davor):
    kand = [d for d in out if d["quelle_pdf"] == pdfname and d["seite"] == seite and d["ebene"] == "Vorbericht"
            and d["abschnitt"] not in ("Tabelle", "Abbildung")]
    if not kand:
        return None
    if zeile_davor:
        key = re.sub(r"\W+", "", zeile_davor)[:40]
        for d in kand:
            if key and key in re.sub(r"\W+", "", d["text"]):
                return d
    return kand[0]


def tabellen(pdf, dokument, seiten_bereich):
    name = Path(pdf).name
    neu = []
    with pdfplumber.open(ROOT / pdf) as doc:
        for s in seiten_bereich:
            page = doc.pages[s - 1]
            for k, t in enumerate(page.find_tables(), start=1):
                rows = t.extract()
                # Werte, die über den rechten Tabellenrand hinausragen (z. B. S. 72), sonst abgeschnitten:
                rechts = [w for w in page.extract_words() if w["x0"] < t.bbox[2] < w["x1"] + 0.5 and t.bbox[1] < w["top"] < t.bbox[3]]
                if any(w["x1"] > t.bbox[2] + 1 for w in rechts):
                    for i, row in enumerate(t.rows):
                        c = row.cells[-1]
                        if c is not None:
                            rows[i][-1] = page.crop((max(0, c[0]), max(0, c[1]), min(page.width, c[2] + 40), min(page.height, c[3]))).extract_text()
                if len(rows) < 2 or max(len(r) for r in rows) < 2:
                    continue  # Rahmen/Textkästen ohne Tabellenstruktur (Text bereits erfasst)
                md = markdown(rows)
                if not md or md.count("\n") < 2 and len(md) < 40:
                    continue
                oben = page.crop((0, max(0, t.bbox[1] - 40), page.width, t.bbox[1])).extract_text() or ""
                zeile = [z.strip() for z in oben.split("\n") if z.strip()]
                zeile = zeile[-1] if zeile else ""
                seg = segment_zu(dokument, name, s, zeile)
                z = {k2: seg[k2] for k2 in ("th", "budget", "amt", "produkt_nr", "produkt_name")} if seg else {}
                m = re.search(r"\((\d{5})\)", zeile)
                if m and m.group(1) in prod:
                    z = zuordnung_produkt(m.group(1))
                if len(zeile) > 90 or re.search(r"[.,;]$|^\d+$", zeile) or zeile.startswith("-"):
                    zeile = ""  # Fließtextzeile, keine Tabellenüberschrift
                u = (seg["ueberschrift"].replace(" (Forts.)", "") if seg else "Vorbericht")
                neu.append(rec(dokument, pdf, s, "Vorbericht", "Tabelle",
                               f"Tabelle S. {s} Nr. {k} – {u}" + (f" – {zeile}" if zeile else ""), md, **z))
    return neu


tab = tabellen(PLAN, "Plan", [7]) + tabellen(PLAN, "Plan", range(19, 86)) + tabellen(NT, "Nachtrag", range(7, 18))

# --- 7. Abbildungen und Tabellen als Bild (Seiten gerendert und gelesen, 16.12.2026) ----------------------
ABB = [
    (6, None, "Abbildung", "Karte Landkreis Saalekreis mit Städten und Gemeinden",
     "Karte des Landkreises mit Gemeindegrenzen (Allgemeine Angaben). Beschriftet: Wettin-Löbejün, Petersberg, Salzatal, "
     "Landsberg, Teutschenthal, Kabelsketal, Goethestadt Bad Lauchstädt, Schkopau sowie weitere Gemeinden; eine Verbandsgemeinde farbig "
     "hervorgehoben. Keine Zahlenwerte."),
    (22, None, "Abbildung", "Kreisdiagramm ordentliche Erträge 2025 nach Ertragsarten",
     "Kreisdiagramm ohne Zahlenbeschriftung. Segmente: Zuwendungen und allgemeine Umlagen (größter Anteil), Privatrechtl. "
     "Leistungsentgelte, Kostenerstattungen und -umlagen, Sonstige Transfererträge, Öffentlich-rechtliche Leistungsentgelte, "
     "Steuern und ähnliche Abgaben, Finanzerträge, Sonstige ordentliche Erträge. Werte siehe Tabelle Erträge auf derselben Seite."),
    (23, None, "Abbildung", "Kreisdiagramm ordentliche Aufwendungen 2025 nach Aufwandsarten",
     "Kreisdiagramm ohne Zahlenbeschriftung. Segmente: Transferaufwendungen (größter Anteil), Sonstige ordentliche Aufwendungen, "
     "Personalaufwendungen, Aufwendungen für Sach- und Dienstleistungen, Bilanzielle Abschreibungen, Zinsen und sonstige "
     "Finanzaufwendungen. Werte siehe Tabelle Aufwendungen S. 22."),
    (31, None, "Abbildung", "Säulendiagramm Tilgung und Zinsen 2018 bis Plan 2025 (TEUR)",
     "Gestapelte Säulen Tilgung/Zinsen in TEUR, Achse 0–7.000. Werte lt. Tabelle über der Grafik (S. 31):\n"
     "| Jahr | Tilgung | Zinsen (inkl. Negativzins) |\n|---|---|---|\n| 2018 | 5.187,2 | 506,7 |\n| 2019 | 5.897,7 | 382,2 |\n"
     "| 2020 | 4.901,4 | 307,3 |\n| 2021 | 3.795,0 | 244,6 |\n| Ist 2022 | 3.764,3 | 230,8 |\n| Ist 2023 | 3.727,3 | 347,3 |\n"
     "| Plan 2024 | 3.700,0 | 526,5 |\n| Plan 2025 | 3.200,0 | 656,7 |"),
    (36, None, "Abbildung", "Abbildung 5 – altersbedingte Personalabgänge (Personalabgang durch Erreichen der Regelaltersgrenze)",
     "Säulendiagramm mit Trendlinie, Datentabelle in der Grafik (Ergebnis):\n| 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2031 | 2032 | 2033 | 2034 | 2035 |\n"
     "|---|---|---|---|---|---|---|---|---|---|---|\n| 37 | 8 | 21 | 30 | 34 | 48 | 42 | 42 | 38 | 47 | 44 |"),
    (66, "34111", "Abbildung", "Entwicklung der Höhe des Unterhaltsvorschusses",
     "Liniendiagramm, monatlicher UVG-Betrag je Altersgruppe (Datenbeschriftungen teils überlagert, Werte für Jan. 2022/2023 unsicher):\n"
     "| Altersgruppe | ab Jan. 2021 | ab Jan. 2022 | ab Jan. 2023 | ab Jan. 2024 |\n|---|---|---|---|---|\n"
     "| Kinder von 0 bis 5 Jahren | 174 € | 177 € | 187 € | 230 € |\n| Kinder von 6 bis 11 Jahren | 232 € | 236 € | 252 € | 301 € |\n"
     "| Kinder von 12 bis 17 Jahren | 309 € | 314 € | 338 € | 395 € |"),
    (71, "36331", "Tabelle", "Tabelle als Bild – Hilfen zur Erziehung u. a. (Produkte 36321–36343), Ergebnis 2023 / Plan 2024 / Plan 2025",
     "| Produkte | Ergebnis 2023 | Plan 2024 | Plan 2025 | Vergleich 2024/2025 |\n|---|---|---|---|---|\n"
     "| 36321 | 1.320.899,57 | 1.272.800 | 1.422.800 | -150.000 |\n| 36331 | 19.420.307,61 | 18.856.300 | 22.119.200 | -3.262.900 |\n"
     "| 36341 | 418.833,16 | 744.000 | 1.064.000 | -320.000 |\n| 36342 | 388.291,71 | 361.800 | 390.000 | -28.200 |\n"
     "| 36343 | 4.642.218,90 | 4.899.300 | 5.299.600 | -400.300 |\n| Gesamt | 26.190.550,95 | 26.134.200 | 30.295.600 | -4.161.400 |"),
    (74, "36332", "Tabelle", "Tabelle als Bild – 36332 Kennzahlen Hilfen für unbegleitete minderjährige Flüchtlinge",
     "| 36332 Kennzahlen | per 31.12.2021 | per 31.12.2022 | per 31.12.2023 | 2024 | 2025 | 2026 | 2027 | 2028 |\n|---|---|---|---|---|---|---|---|---|\n"
     "| Inobhutnahmen §42 kumuliert | 23,00 | 32,00 | 68,00 | 15,00 | 65,00 | 65,00 | 65,00 | 65,00 |\n"
     "| Inobhutnahmen §42a kumuliert | 14,00 | 22,00 | 11,00 | 5,00 | 5,00 | 5,00 | 5,00 | 5,00 |\n"
     "| Heimunterbringung - minderjährige | 8,33 | 16,08 | 19,00 | 16,00 | 20,00 | 20,00 | 20,00 | 20,00 |\n"
     "| Betreutes Wohnen - minderjährige | 0,75 | 2,75 | 18,83 | 5,00 | 20,00 | 20,00 | 20,00 | 20,00 |\n"
     "| Heimunterbringung - volljährige | 0,75 | 0,00 | 0,50 | 1,00 | 3,00 | 3,00 | 3,00 | 3,00 |\n"
     "| Betreutes Wohnen - volljährige | 2,42 | 3,08 | 4,17 | 5,00 | 10,00 | 10,00 | 10,00 | 10,00 |\n"
     "| Inobhutnahme §42 i.V.m. §33 | 0,00 | 7,00 | 13,00 | 5,00 | 5,00 | 5,00 | 5,00 | 5,00 |\n"
     "| Erziehungsbeistand §§ 27/30 | 0,00 | 0,92 | 2,08 | 2,00 | 5,00 | 5,00 | 5,00 | 5,00 |\n"
     "| Nachbetreuung junge Volljährige | 3,50 | 0,42 | 2,75 | 5,00 | 5,00 | 5,00 | 5,00 | 5,00 |\n"
     "| Intensive sozialpädagogische Einzelbetreuung - minderjährige | 0,00 | 0,25 | 1,25 | 2,00 | 3,00 | 3,00 | 3,00 | 3,00 |"),
    (82, "53710", "Abbildung", "Liniendiagramm Abfallsammelmengen 2014–2023 in t [aus Grafik abgelesen]",
     "Liniendiagramm, Mengen in t (Achse 0–25.000), Werte auf ca. 100 t abgelesen:\n"
     "| Fraktion | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
     "| Restabfall | >23.000 (über Achse/Legende) | >23.000 | >23.000 | 21.400 | 21.200 | 21.200 | 22.000 | 22.200 | 21.200 | 21.400 |\n"
     "| Sperrmüll | 8.800 | 8.700 | 8.900 | 9.300 | 10.000 | 10.400 | 11.500 | 11.400 | 10.100 | 10.500 |\n"
     "| gelbe Tonne | 9.400 | 9.600 | 9.800 | 9.400 | 9.100 | 9.100 | 9.500 | 9.400 | 8.800 | 8.900 |\n"
     "| Bioabfall | 2.900 | 2.800 | 2.800 | 3.200 | 3.200 | 3.300 | 3.500 | 3.800 | 3.400 | 3.500 |\n"
     "| Flurbereinigung (Siedlungsabfälle) | 400 | 400 | 400 | 400 | 400 | 400 | 400 | 400 | 400 | 400 |\n"
     "| Baum- und Strauchschnitt | (verdeckt) | 17.000 | 15.700 | 14.800 | 13.400 | 14.400 | 17.200 | 20.000 | 16.000 | 18.200 |\n"
     "| Papier, Pappe, Kartonagen | 10.200 | 10.200 | 10.400 | 10.200 | 10.100 | 10.100 | 10.400 | 10.600 | 9.200 | 9.200 |"),
]
for s, nr, art, u, text in ABB:
    seg = segment_zu("Plan", Path(PLAN).name, s, None)
    z = zuordnung_produkt(nr) if nr else ({k2: seg[k2] for k2 in ("th", "budget", "amt", "produkt_nr", "produkt_name")} if seg else {})
    tab.append(rec("Plan", PLAN, s, "Vorbericht", art, u, text, **z))
out += tab
# --- 8. Kennzahlentabellen der Produktblätter (Einheitlichkeit mit 2021/2026, Koordinator 16.12.2026 22:20) ----------
# Quelle: data/hh2025/kennzahlen.csv (= Tabelle kennzahl in db/haushalt_2025.sqlite), Werte als gedruckter Rohwert ("roh").
kz_gruppen = {}
for r in csv.DictReader(open(ROOT / "data/hh2025/kennzahlen.csv", encoding="utf-8")):
    kz_gruppen.setdefault((int(r["seite"]), r["produkt_nr"], r["tabelle"]), []).append(r)
for (s, nr, tabname), rows in kz_gruppen.items():
    spalten = sorted({(int(r["spalte"]), r["art"], r["jahr"]) for r in rows})
    zeilen = []
    for r in rows:
        k = (r["kennzahl"], r["einheit"])
        if k not in zeilen:
            zeilen.append(k)
    wert = {((r["kennzahl"], r["einheit"]), int(r["spalte"])): r["roh"] for r in rows}
    kopf = "| Kennzahl | Einheit | " + " | ".join(f"{a} {j}" for _, a, j in spalten) + " |"
    md = [kopf, "|" + "---|" * (2 + len(spalten))]
    for k in zeilen:
        md.append("| " + " | ".join([zelle(k[0]), zelle(k[1])] + [zelle(wert.get((k, sp), "")) for sp, _, _ in spalten]) + " |")
    out.append(rec("Plan", PLAN, s, "Produkt", "Tabelle", f"Kennzahlen – {tabname}", "\n".join(md), **zuordnung_produkt(nr)))
out = [d for d in out if len(d["text"].strip()) >= 3]  # leere Seitenreste (nur Seitenzahl) verwerfen
with open(OUT, "w", encoding="utf-8") as f:
    for d in out:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
print(len(out), "Abschnitte ->", OUT.relative_to(ROOT))
