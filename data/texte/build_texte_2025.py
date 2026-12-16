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

out = [d for d in out if len(d["text"].strip()) >= 3]  # leere Seitenreste (nur Seitenzahl) verwerfen
with open(OUT, "w", encoding="utf-8") as f:
    for d in out:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
print(len(out), "Abschnitte ->", OUT.relative_to(ROOT))
