"""Verwaltungstexte 2020–2027 chronologisch je Teilhaushalt/Amt (Stand 2027) bündeln.

Eingang : data/texte/texte_JAHR.jsonl (2020–2027, Schema siehe Jahres-PRs)
          db/haushalt.sqlite (2027), db/haushalt_2024/2025/2026.sqlite (Amtszuordnung der Produkte)
Ausgang : data/texte/ueberleitung_produkt_amt_budget.csv   Überleitung Produkt/Amt je Jahr -> Amt 2027
          data/texte/texte_chronologisch_2020-2027.jsonl   alle Texte + Zuordnung Stand 2027
          analysen/texte_chronologisch/*.md                 lesbar je Teilhaushalt, darin je Amt und Produkt

Aufruf aus dem Repo-Root: python3 -I data/texte/build_chronologisch.py [--quelle DIR]
Keine inhaltliche Auswertung; Texte werden wörtlich übernommen, Originalfelder bleiben unverändert.
"""
import csv
import glob
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QUELLE = os.path.join(ROOT, "data", "texte")
if "--quelle" in sys.argv:
    QUELLE = sys.argv[sys.argv.index("--quelle") + 1]
OUT_CSV = os.path.join(ROOT, "data", "texte", "ueberleitung_produkt_amt_budget.csv")
OUT_JSONL = os.path.join(ROOT, "data", "texte", "texte_chronologisch_2020-2027.jsonl")
OUT_MD = os.path.join(ROOT, "analysen", "texte_chronologisch")
JAHRE = range(2020, 2028)

# --- Stand 2027: Ämter (Berechtigungsbudgets), Teilhaushalte, Querbudgets -----------------------
db27 = sqlite3.connect(os.path.join(ROOT, "db", "haushalt.sqlite"))
AMT27, TH27, QB27 = {}, {}, {}
for kz, bez, art in db27.execute(
        "SELECT budget_kz, bezeichnung, art FROM budget WHERE haushaltsjahr=2027 ORDER BY budget_kz"):
    {"Berechtigungsbudget": AMT27, "Fachbudget": TH27, "Querbudget": QB27}[art][kz] = bez
PROD27_AMT = defaultdict(list)          # produkt_nr -> [amt_kz] (04-1 vor 04-2)
for kz, p in db27.execute(
        "SELECT bp.budget_kz, bp.produkt_nr FROM budget_produkt bp JOIN budget b USING(budget_kz, haushaltsjahr) "
        "WHERE b.art='Berechtigungsbudget' AND bp.haushaltsjahr=2027 ORDER BY bp.budget_kz"):
    PROD27_AMT[p].append(kz)
PROD27_NAME = dict(db27.execute("SELECT produkt_nr, bezeichnung FROM produkt WHERE haushaltsjahr=2027"))
BELEG27 = "HH2027_T1 S. 15 (Budgetübersicht)"

# Amtszuordnung der Produkte in den Vorjahren (nur 2024–2026 in der DB)
PROD_AMT_JAHR, PROD_NAME_JAHR, AMT_NAME_JAHR, BELEG_JAHR = {}, {}, {}, {}
for y in (2024, 2025, 2026):
    c = sqlite3.connect(os.path.join(ROOT, "db", f"haushalt_{y}.sqlite"))
    for kz, bez, doc, s in c.execute("SELECT budget_kz, bezeichnung, dokument_id, seite FROM budget "
                                     "WHERE haushaltsjahr=? AND art!='Fachbudget'", (y,)):
        AMT_NAME_JAHR[(y, kz)] = bez
        BELEG_JAHR[y] = f"{doc} S. {s} (Budgetübersicht)"
    for kz, p in c.execute("SELECT bp.budget_kz, bp.produkt_nr FROM budget_produkt bp JOIN budget b "
                           "USING(budget_kz, haushaltsjahr) WHERE b.art='Berechtigungsbudget' AND bp.haushaltsjahr=?", (y,)):
        PROD_AMT_JAHR.setdefault((y, p), kz)
    for p, bez in c.execute("SELECT produkt_nr, bezeichnung FROM produkt WHERE haushaltsjahr=?", (y,)):
        PROD_NAME_JAHR[(y, p)] = bez

# --- Manuelle Überleitung: Produkte, die es 2027 nicht (mehr) als Amtsprodukt gibt ----------------
# produkt_nr -> (amt_2027, aenderung, beleg, hinweis)
PRODUKT_MANUELL = {
    "11181": ("01-1", "zusammengelegt", "HH 2021 Entwurf, Produktname 11181", "Pressearbeit ab 2021 im Produkt 11183"),
    "21614": ("04-1", "zusammengelegt", "HH 2021 Entwurf, Produkt 21614 (Beschreibung)",
              "seit Schuljahr 2020/2021 Gemeinschaftsschule, neu im Produkt 21913"),
    "21623": ("04-1", "zusammengelegt", "HH2025_T1 S. 402 (Produktname, raw/text/2025_plan.txt)",
              "ab 2024 im Produkt 21914"),
    "22114": ("04-1", "entfallen", "HH 2023, Produkt 22114 (Produktname)",
              "Förderschule geschlossen 08/2022; Turnhalle weiter betrieben; Produktgruppe 221 bei 04-1"),
    "31131": ("06-1", "zusammengelegt", "HH 2020, Produktname 31131 (raw/text/2020_plan.txt)",
              "Eingliederungshilfe ab 2020 im Produkt 31411"),
    "31551": ("06-2", "entfallen", "HH2025_T1 S. 15 (31551 bei 06-2)", "Unterbringung Ukraine; 2027 kein Produkt"),
    "31552": ("06-2", "entfallen", "HH2025_T1 S. 607 (Produktseite, TH 06)",
              "Unterbringung Ukraine, Gebäudewirtschaft; Zuordnung wie 31551 (Ausländeramt)"),
    "31557": ("06-2", "entfallen", "HH2024_KF S. 15 (31557 bei 06-2)", "2027 kein Produkt"),
    "35181": ("06-3", "entfallen", "HH 2020, Produkt 35181 (Beschreibung)",
              "Bundesprogramm „Soziale Teilhabe am Arbeitsmarkt“, endete 2018; Zuordnung zur Stabsstelle Soziale "
              "Steuerung ist Annahme (Produktgruppe 351)"),
    "36751": ("07", "zusammengelegt", "HH 2021 Entwurf, Produkt 36751 (Beschreibung)",
              "ab 01.01.2021 im Produkt 36331 Hilfen zur Erziehung"),
    "36363": ("07", "unverändert", "HH2027_T1 S. 672 (Produktseite, TH 07)",
              "in der Budgetübersicht S. 15 nicht genannt; TH 07 hat nur das Jugendamt"),
    "41442": ("08-2", "unverändert", "HH2027_T1 S. 704 (Produktseite, TH 08)",
              "Impfzentrum; in der Budgetübersicht S. 15 nicht genannt; Zuordnung Gesundheitsamt ist Annahme"),
}

# --- Manuelle Überleitung: Amtskennziffern der Vorjahre -> Amt 2027 --------------------------------
# kennziffer -> (bis_jahr, amt_2027, aenderung, hinweis); gilt für die Jahre bis einschließlich bis_jahr
AMT_MANUELL = {
    "01-3": (2025, "02-5", "zusammengelegt", "Stabsstelle Informationssicherheit (2025) ab 2026 in 02-5"),
    "03-1": (2023, "03-1", "aufgeteilt", "bis 2022 als Ordnungsamt belegt; 2024 aufgeteilt in Brand-/Katastrophenschutz "
                                         "03-1 und Öffentliche Ordnung 03-3 (ab 2026 in 02-2). Hauptnachfolger 03-1"),
    "03-3": (2025, "02-2", "zusammengelegt", "Öffentliche Ordnung (2024/2025) ab 2026 im Rechtsamt 02-2"),
    "04":   (2026, "04-1", "aufgeteilt", "bis 2026 ein Amt; 2027 04-1 und 04-2 (Bau); 3 Sportprodukte zu 05-2"),
    "05-1": (2026, "05-1", "aufgeteilt", "bis 2026 Wirtschaftsförderung, Kultur, Tourismus und Sport; 2027 Kultur/Sport "
                                         "im Amt für Kultur und Sport 05-2. Hauptnachfolger 05-1"),
    "05-2": (2026, "05-2", "zusammengelegt", "Burg Querfurt und Bauernmuseum 2027 im Amt für Kultur und Sport"),
}


def manuell(kz, jahr):
    m = AMT_MANUELL.get(kz)
    return m[1:] if m and jahr <= m[0] else None


ABSCHNITT_ORDNUNG = ["Beschreibung", "Auftragsgrundlage", "Rechtsbindung", "Ziele", "Kennzahlen", "Personal",
                     "Erlaeuterung", "Investitionen", "Tabelle", "Abbildung", "Sonstiges"]
TH_FALLBACK_AMT = {"07": "07", "10": "10", "04": "04-1"}   # Teilhaushalte mit genau einem (Haupt-)Amt


def norm(s):
    return re.sub(r"[\s\-–]+", " ", (s or "")).strip().lower()


def produkte(r):
    return [p for p in re.split(r"[;,\s]+", r.get("produkt_nr") or "") if re.fullmatch(r"\d{5}", p)]


def kennziffern(r):
    """Amts-/Budgetkennziffer(n) aus budget bzw. amt; tolerant gegenüber den Schreibweisen vor der
    Vereinheitlichung (B04, 'Budget 4 …', '06-1 – Sozialamt'). Originalwerte bleiben unverändert."""
    out = []
    for feld in ("budget", "amt"):
        for teil in re.split(r";\s*", r.get(feld) or ""):
            t = teil.strip()
            m = re.match(r"^(\d{2}-\d)\b", t) or re.match(r"^B?(\d{2})\b", t)
            if m:
                out.append(m.group(1))
                continue
            m = re.match(r"^(?:Teil)?[Bb]udget\s+(\d{1,2})\b", t) or re.match(r"^Querbudget\s+(\d{2}-\d)", t)
            if m:
                out.append(m.group(1).zfill(2) if "-" not in m.group(1) else m.group(1))
    return list(dict.fromkeys(out))


def amt_fuer_produkt(p):
    if len(p) == 3:                       # Produktgruppe (Budgetübersicht 2024 nennt teils nur Gruppen)
        return next((PROD27_AMT[q][0] for q in sorted(PROD27_AMT) if q.startswith(p)), None)
    if p in PROD27_AMT:
        return PROD27_AMT[p][0]
    if p in PRODUKT_MANUELL:
        return PRODUKT_MANUELL[p][0]
    return None


def amt_fuer_kz(kz, jahr):
    if manuell(kz, jahr):
        return manuell(kz, jahr)[0]
    if kz in AMT27 or kz in QB27:
        return kz
    return None


def th_von(kz):
    return kz[:2] if kz and not kz.startswith("99") else ("99" if kz else None)


# --- Texte laden ---------------------------------------------------------------------------------
texte = []
for y in JAHRE:
    f = os.path.join(QUELLE, f"texte_{y}.jsonl")
    if not os.path.exists(f):
        sys.exit(f"fehlt: {f}")
    with open(f, encoding="utf-8") as fh:
        texte += [json.loads(l) for l in fh if l.strip()]

# --- Zuordnung je Text ---------------------------------------------------------------------------
for r in texte:
    ps = produkte(r)
    ziel, ueber, hinweis = None, "keine", None
    amts = list(dict.fromkeys(a for a in (amt_fuer_produkt(p) for p in ps) if a))
    if amts:
        ziel, ueber = amts[0], "produkt"
        if len(amts) > 1:
            hinweis = "Produkte in mehreren Ämtern 2027: " + ", ".join(amts)
    else:
        kzs = kennziffern(r)
        dash = [k for k in kzs if "-" in k]
        if dash and amt_fuer_kz(dash[0], r["jahr"]):
            ziel, ueber = amt_fuer_kz(dash[0], r["jahr"]), "amt"
            if manuell(dash[0], r["jahr"]):
                hinweis = manuell(dash[0], r["jahr"])[2]
        else:
            th = next((k for k in kzs if "-" not in k), None) or (r.get("th") if r.get("th") else None)
            if th and th.zfill(2) in TH27:
                th = th.zfill(2)
                if th in TH_FALLBACK_AMT:
                    ziel, ueber = TH_FALLBACK_AMT[th], "amt"
                    if th == "04" and r["jahr"] < 2027:
                        hinweis = AMT_MANUELL["04"][3]
                else:
                    ziel, ueber = th, "th"
    r["amt_2027"] = ziel if ueber in ("produkt", "amt") else None
    r["th_2027"] = th_von(ziel) if ziel else "00"
    r["zuordnung_ueber"] = ueber
    r["zuordnung_hinweis"] = hinweis

# --- Überleitungstabelle -------------------------------------------------------------------------
zeilen = {}
for r in texte:
    y = r["jahr"]
    for p in produkte(r):
        name = PROD_NAME_JAHR.get((y, p)) or (r.get("produkt_name") if len(produkte(r)) == 1 else None)
        zeilen.setdefault(("Produkt", y, p), name)
    for kz in kennziffern(r):
        if "-" in kz:
            zeilen.setdefault(("Amt", y, kz), AMT_NAME_JAHR.get((y, kz)))
for (y, p) in PROD_AMT_JAHR:
    zeilen.setdefault(("Produkt", y, p), PROD_NAME_JAHR.get((y, p)))
for (y, kz) in AMT_NAME_JAHR:
    zeilen.setdefault(("Amt", y, kz), AMT_NAME_JAHR[(y, kz)])
for p, kzs in PROD27_AMT.items():
    zeilen.setdefault(("Produkt", 2027, p), PROD27_NAME.get(p))

csv_rows = []
for (art, y, nr), name in sorted(zeilen.items(), key=lambda x: (x[0][0] != "Amt", x[0][2], x[0][1])):
    amt_jahr = PROD_AMT_JAHR.get((y, nr)) if art == "Produkt" else nr
    if y == 2027 and art == "Produkt":
        amt_jahr = "; ".join(PROD27_AMT.get(nr, [])) or None
    hinweis = ""
    if art == "Produkt":
        if nr in PRODUKT_MANUELL:
            ziel, aend, beleg, hinweis = PRODUKT_MANUELL[nr]
        else:
            ziel = amt_fuer_produkt(nr)
            beleg = BELEG27
            if ziel is None:
                aend, beleg, hinweis = "offen", "", "keine Zuordnung gefunden"
            elif name and nr in PROD27_NAME and norm(name)[:40] != norm(PROD27_NAME[nr])[:40]:
                aend = "umbenannt"
                hinweis = f"2027: {PROD27_NAME[nr]}"
            else:
                aend = "unverändert"
            if amt_jahr and ziel and y < 2027 and amt_fuer_kz(amt_jahr, y) != ziel:
                aend = "Amt gewechselt" if aend == "unverändert" else aend + "; Amt gewechselt"
                hinweis = (hinweis + "; " if hinweis else "") + f"{y}: Amt {amt_jahr}"
            if len(PROD27_AMT.get(nr, [])) > 1:
                hinweis = (hinweis + "; " if hinweis else "") + "2027 auch " + ", ".join(PROD27_AMT[nr][1:])
        if y in BELEG_JAHR and (y, nr) in PROD_AMT_JAHR:
            beleg = f"{beleg}; {y}: {BELEG_JAHR[y]}" if beleg else BELEG_JAHR[y]
    else:
        ziel = amt_fuer_kz(nr, y)
        if manuell(nr, y):
            aend, hinweis = manuell(nr, y)[1], manuell(nr, y)[2]
        elif ziel is None:
            aend, hinweis = "offen", "Kennziffer 2027 unbekannt"
        else:
            name27 = AMT27.get(nr) or QB27.get(nr)
            aend = "unverändert" if not name or norm(name).startswith(norm(name27)) else "umbenannt"
            if aend == "umbenannt":
                hinweis = f"2027: {name27}"
        beleg = "; ".join(x for x in (BELEG_JAHR.get(y) if (y, nr) in AMT_NAME_JAHR else
                                      f"texte_{y}.jsonl (Amtsabschnitt)", BELEG27) if x)
    name27 = AMT27.get(ziel) or QB27.get(ziel) if ziel else None
    csv_rows.append({"art": art, "jahr": y, "nr": nr, "bezeichnung_jahr": name or "", "amt_jahr": amt_jahr or "",
                     "amt_2027": ziel or "", "amt_2027_bezeichnung": name27 or "", "th_2027": th_von(ziel) or "",
                     "aenderung": aend, "beleg": beleg, "hinweis": hinweis})
with open(OUT_CSV, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(csv_rows[0]))
    w.writeheader()
    w.writerows(csv_rows)

# --- Gesamt-JSONL --------------------------------------------------------------------------------
def sortkey(r):
    return (r["th_2027"], r["amt_2027"] or "", produkte(r)[0] if produkte(r) else "",
            ABSCHNITT_ORDNUNG.index(r["abschnitt"]) if r.get("abschnitt") in ABSCHNITT_ORDNUNG else 99,
            r["jahr"], r.get("seite") or 0)

texte.sort(key=sortkey)
with open(OUT_JSONL, "w", encoding="utf-8") as fh:
    for r in texte:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")

# --- Markdown je Teilhaushalt --------------------------------------------------------------------
os.makedirs(OUT_MD, exist_ok=True)
for f in glob.glob(os.path.join(OUT_MD, "TH*.md")):
    os.remove(f)


def quelle(r):
    teile = [str(r["jahr"]), r.get("dokument") or "", f"S. {r['seite']}" if r.get("seite") else "",
             r.get("ebene") or ""]
    return ", ".join(t for t in teile if t)


def block(r, mit_jahr=True):
    kopf = f"**{r['jahr']}**" if mit_jahr else ""
    u = (r.get("ueberschrift") or "").strip()
    titel = " – ".join(t for t in (kopf, u) if t)
    zeile = f"- {titel} _({r.get('quelle_pdf')}, {quelle(r)})_" if titel else f"- _({r.get('quelle_pdf')}, {quelle(r)})_"
    if r.get("zuordnung_hinweis"):
        zeile += f"  \n  _Zuordnung: {r['zuordnung_hinweis']}_"
    zeilen = (r.get("text") or "").strip().splitlines()
    if any(z.lstrip().startswith("|") for z in zeilen):
        # Markdown-Tabelle (abschnitt Tabelle/Kennzahlen nach SCHEMA_EINHEITLICH): Tabellenzeilen unverändert ausgeben,
        # damit sie als Tabelle dargestellt werden; Zeilen davor/danach als Zitat
        teile, tab = [""], False
        for z in zeilen:
            ist_tab = z.lstrip().startswith("|")
            if ist_tab != tab:
                teile.append("")
                tab = ist_tab
            teile.append(z.strip() if ist_tab else ("> " + z if z.strip() else ">"))
        return zeile + "\n" + "\n".join(teile) + "\n"
    text = "\n".join("  > " + z if z.strip() else "  >" for z in zeilen)
    return zeile + "\n\n" + text + "\n"


def jahre_zeile(rs):
    c = Counter(r["jahr"] for r in rs)
    return " · ".join(f"{y}: {c.get(y, 0)}" for y in JAHRE)


TH_NAME = dict(TH27)
TH_NAME["99"] = "Querbudgets"
TH_NAME["00"] = "Gesamthaushalt (ohne Zuordnung zu Teilhaushalt oder Amt)"
nach_th = defaultdict(list)
for r in texte:
    nach_th[r["th_2027"]].append(r)

index = []
for th in sorted(nach_th):
    rs = nach_th[th]
    fname = f"TH{th}_{re.sub(r'[^A-Za-z0-9]+', '_', TH_NAME[th].split(' (')[0]).strip('_')[:40]}.md"
    out = [f"# {'Teilhaushalt ' + th + ' – ' if th not in ('00', '99') else ''}{TH_NAME[th]}",
           "", "Verwaltungstexte 2020–2027 wörtlich, zugeordnet nach Stand HH 2027 "
           "(Überleitung: `data/texte/ueberleitung_produkt_amt_budget.csv`). Keine Auswertung.", "",
           f"Texte je Jahr: {jahre_zeile(rs)}", ""]
    ueber = [r for r in rs if r["amt_2027"] is None]
    if ueber:
        out += [f"## {'Teilhaushalt insgesamt' if th != '00' else 'Vorbericht und Gesamtebene'}", ""]
        for y in JAHRE:
            ry = [r for r in ueber if r["jahr"] == y]
            if ry:
                out += [f"### {y}", ""] + [block(r, False) for r in ry]
    amter = sorted({r["amt_2027"] for r in rs if r["amt_2027"]})
    for a in amter:
        ra = [r for r in rs if r["amt_2027"] == a]
        name = AMT27.get(a) or QB27.get(a)
        out += [f"## {a} {name}", "", f"Texte je Jahr: {jahre_zeile(ra)}", ""]
        amtsebene = [r for r in ra if not produkte(r)]
        if amtsebene:
            out += ["### Amt insgesamt (Vorbericht, Amts- und Budgetabschnitte)", ""]
            out += [block(r) for r in sorted(amtsebene, key=lambda r: (r["jahr"], r.get("seite") or 0))]
        prods = defaultdict(list)
        for r in ra:
            if produkte(r):
                prods[produkte(r)[0] if len(produkte(r)) == 1 else "; ".join(produkte(r))].append(r)
        for p in sorted(prods):
            rp = prods[p]
            pname = PROD27_NAME.get(p) or next((r.get("produkt_name") for r in reversed(rp) if r.get("produkt_name")), "")
            out += [f"### Produkt {p} {pname}".rstrip(), "", f"Texte je Jahr: {jahre_zeile(rp)}", ""]
            for ab in ABSCHNITT_ORDNUNG + sorted({r.get('abschnitt') or '' for r in rp} - set(ABSCHNITT_ORDNUNG)):
                rab = [r for r in rp if (r.get("abschnitt") or "") == ab]
                if rab:
                    out += [f"#### {ab or 'ohne Abschnitt'}", ""] + [block(r) for r in rab]
        index.append((th, a, name, fname, len(ra), jahre_zeile(ra)))
    if ueber:
        index.append((th, "", "übergreifend" if th != "00" else "Gesamtebene", fname, len(ueber), jahre_zeile(ueber)))
    with open(os.path.join(OUT_MD, fname), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out).rstrip() + "\n")

z = Counter(r["zuordnung_ueber"] for r in texte)
jahre = Counter(r["jahr"] for r in texte)
readme = ["# Verwaltungstexte chronologisch je Amt (2020–2027)", "",
          "Alle erfassten Verwaltungstexte der Haushaltspläne 2020–2027 wörtlich, geordnet nach der Organisation "
          "des HH 2027: je Teilhaushalt eine Datei, darin je Amt (Berechtigungsbudget) zuerst die Amtsebene, dann "
          "jedes Produkt, darin je Abschnitt (Beschreibung, Ziele, Erläuterung …) die Jahre nacheinander.",
          "Keine Auswertung. Erzeugt mit `python3 -I data/texte/build_chronologisch.py`.", "",
          "## Bestand", "",
          f"- Texte gesamt: {len(texte)} ({', '.join(f'{y}: {jahre[y]}' for y in JAHRE)})",
          f"- Zuordnung über Produkt: {z['produkt']}, über Amtskennziffer: {z['amt']}, nur Teilhaushalt: {z['th']}, "
          f"ohne (Gesamtebene): {z['keine']}", "",
          "## Dateien", "", "| TH | Amt | Bezeichnung (Stand 2027) | Texte | je Jahr | Datei |", "|---|---|---|---|---|---|"]
readme += [f"| {th} | {a} | {n} | {cnt} | {jz} | [{f}]({f}) |" for th, a, n, f, cnt, jz in index]
readme += ["", "## Regeln der Zuordnung", "",
           "1. Produktnummer → Amt 2027 laut Budgetübersicht HH2027_T1 S. 15; entfallene oder verschobene Produkte "
           "manuell mit Beleg (Überleitungstabelle, Spalte `aenderung`).",
           "2. Ohne Produkt: Amtskennziffer des Jahres (z. B. 03-3 → 02-2). Bei Aufteilung gilt der Hauptnachfolger, "
           "der Hinweis steht am Text.",
           "3. Nur Teilhaushalt bekannt: Abschnitt „Teilhaushalt insgesamt“; TH 04, 07, 10 haben ein (Haupt-)Amt und "
           "werden diesem zugeordnet.",
           "4. Weder Produkt noch Budget: Datei TH00 (Vorbericht/Gesamtebene).",
           "5. Produkte, die 2027 in 04-1 und 04-2 stehen, laufen unter 04-1.", "",
           "Lücken der Quellen (z. B. 2022 nur Vorbericht/Teilhaushalte, 2024 nur Kurzfassung) stehen in den "
           "Jahres-READMEs der Texterfassung; sie zeigen sich hier als Jahre ohne Texte.", ""]
STAND = os.path.join(OUT_MD, "_stand_eingang.md")   # von Hand gepflegt: Herkunft der Jahresdateien
if os.path.exists(STAND):
    with open(STAND, encoding="utf-8") as fh:
        readme.append(fh.read())
with open(os.path.join(OUT_MD, "README.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(readme))

offen = [r for r in csv_rows if r["aenderung"] == "offen"]
print(f"Texte: {len(texte)}  Zuordnung: {dict(z)}")
print(f"Überleitung: {len(csv_rows)} Zeilen, offen: {len(offen)}")
for r in offen:
    print("  offen:", r["art"], r["jahr"], r["nr"], r["bezeichnung_jahr"])
