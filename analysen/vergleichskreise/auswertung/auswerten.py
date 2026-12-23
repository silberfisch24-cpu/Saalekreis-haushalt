"""Vergleichsauswertung der Kreise, Ansatz 2026 gegen Ansatz 2026 des Saalekreises.

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/auswertung/auswerten.py [--html <Datei>] [--db-ordner <Ordner>]
Erzeugt ergebnis.csv (jeder Wert mit Quelle) und LESEFASSUNG.md, mit --html zusätzlich die druckbare Fassung.
Regeln (../README.md): nur freigegebene Zuordnungen, jedes Produkt einmal, Zuschuss ist Zeile 22. Ein Kreis zählt nur,
wenn seine Produkte genau die gesuchten Saalekreis-Produkte abdecken. Spanne und Median ab drei Landkreisen, ohne Halle.
"""
import argparse
import csv
import html
import sqlite3
import statistics
from pathlib import Path

HIER = Path(__file__).resolve().parent
VK = HIER.parent
REPO = VK.parents[1]
KREISE = {"blk": "Burgenlandkreis", "msh": "Mansfeld-Südharz", "abi": "Anhalt-Bitterfeld", "slk": "Salzlandkreis",
          "hrz": "Harz", "wb": "Wittenberg", "hal": "Halle (Saale)"}
KURZ = {"zuschuss": "Zuschuss", "zuschuss_ohne_personal": "Zuschuss ohne Personal", "aufwand_ohne_personal": "Aufwand ohne Personal",
        "kdu": "Leistungsaufwand"}
SK_EINWOHNER = 182451  # Statistischer Bericht 6A102, 2. Halbjahr 2024, PDF-S. 9
PLANWERTE = "Verglichen werden Planwerte, eine knappe oder großzügige Planung ist daraus nicht erkennbar."
MAX_BEFUNDE = 5


def lies(pfad):
    with open(pfad, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def betrag(z, art):
    """Belastung des Kreises, positiv = Zuschuss bzw. Aufwand; None, wenn der Plan eine nötige Zeile nicht druckt."""
    if art == "zuschuss":
        return -z[22] if 22 in z else None
    if 10 not in z:
        return None
    if art == "zuschuss_ohne_personal":
        return -z[22] - z[10] if 22 in z else None
    return z[17] - z[10] if 17 in z else None


def quelle(seiten):
    return ", ".join(f"{d} S. {'/'.join(str(s) for s in sorted(p))}" for d, p in sorted(seiten.items()))


def summe(con, produkte, art, sql, personal):
    gesamt, seiten = 0, {}
    for p in sorted(produkte):
        zeilen = {}
        for nr, wert, dok, seite in con.execute(sql, (p,)):
            zeilen[nr] = wert
            seiten.setdefault(dok, set()).add(seite)
        if personal and zeilen:
            zeilen.setdefault(10, 0)  # Plan druckt Personal je Produkt: fehlende Zeile heißt kein Personal
        b = betrag(zeilen, art)
        if b is None:
            return None, ""
        gesamt += b
    return gesamt, quelle(seiten)


SQL_SK = """SELECT zeile_nr, betrag_eur, dokument_id, seite FROM wert WHERE plan='Ergebnisplan' AND ebene='produkt' AND produkt_nr=?
  AND COALESCE(sachkonto,'')='' AND jahr=2026 AND art='Ansatz' AND planstand='Beschluss' AND zeile_nr IN (10,17,22)"""
SQL_KREIS = """SELECT zeile_nr, betrag_eur, dokument_id, pdf_seite FROM v_wert WHERE plan='Ergebnisplan' AND ebene='produkt' AND schluessel=?
  AND sachkonto='' AND jahr=2026 AND wertart='Ansatz' AND zeile_nr IN (10,17,22)"""


def kreiswert(con, sk, art, sonder):
    """(Betrag, Quelle) aus freigegebenen Produkten; Zuweisungen nach §§ 9–11 FAG (411*) nur mit belegtem Abzug."""
    frei = con.execute("SELECT produkt_nr, sk_produkt_nr FROM zuordnung WHERE vergleichsstatus <> 'gesperrt' AND sk_produkt_nr <> ''").fetchall()
    produkte = {p for p, s in frei if s in sk}
    if not produkte or {s for p, s in frei if p in produkte} != sk:
        return None, ""
    personal = con.execute("SELECT 1 FROM v_wert WHERE plan='Ergebnisplan' AND ebene='produkt' AND zeile_nr=10 AND jahr=2026 LIMIT 1").fetchone()
    ohne = {q["produkt_nr"] for q in sonder if q["art"] == "ohne_personal"}
    b, q = summe(con, produkte, art, SQL_KREIS, personal or produkte <= ohne)
    if b is None or not art.startswith("zuschuss"):
        return b, q
    gebucht = sum(x or 0 for p in produkte for (x,) in con.execute("SELECT SUM(betrag_eur) FROM v_wert WHERE plan='Ergebnisplan' AND ebene='produkt' AND schluessel=? AND sachkonto LIKE '411%' AND unterkonto='' AND jahr=2026 AND wertart='Ansatz'", (p,)))
    abzug = 0
    for s in sonder:
        if s["art"] == "abzug":
            konto, unterkonto = s["schluessel"].split("/")
            (x, dok, seite), = con.execute("SELECT betrag_eur, dokument_id, pdf_seite FROM v_wert WHERE plan='Ergebnisplan' AND ebene='produkt' AND schluessel=? AND sachkonto=? AND unterkonto=? AND jahr=2026 AND wertart='Ansatz'", (s["produkt_nr"], konto, unterkonto)).fetchall()
            abzug += x
            q += f"; abgezogen {x:.2f} EUR {s['begruendung']}, Konto {s['schluessel']}, {dok} S. {seite}"
    if gebucht != abzug:
        raise SystemExit(f"Zuweisungen 411* ohne belegten Abzug: Produkte {sorted(produkte)}, gebucht {gebucht}, abgezogen {abzug}")
    return b + abzug, q


def sonderwert(con, q):
    """Leistungsaufwand aus einzelnen Konten oder aus einer freigegebenen Kennzahl."""
    if q["art"] == "kennzahl":
        r = con.execute("SELECT wert, dokument_id, pdf_seite FROM kennzahl WHERE jahr=2026 AND name_druck=? AND produkt_nr=? AND vergleichsstatus <> 'gesperrt'", (q["schluessel"], q["produkt_nr"])).fetchall()
        if len(r) != 1:
            raise SystemExit(f"Kennzahl nicht eindeutig: {q}")
        return r[0][0], f"{r[0][1]} S. {r[0][2]}"
    gesamt, seiten = 0, {}
    for konto in q["schluessel"].split(","):
        if q["kreis"] == "sk":
            r = con.execute("SELECT betrag_eur, dokument_id, seite FROM wert WHERE plan='Ergebnisplan' AND ebene='konto' AND produkt_nr=? AND sachkonto=? AND jahr=2026 AND art='Ansatz' AND planstand='Beschluss'", (q["produkt_nr"], konto)).fetchall()
        else:
            r = con.execute("SELECT betrag_eur, dokument_id, pdf_seite FROM v_wert WHERE plan='Ergebnisplan' AND ebene='produkt' AND schluessel=? AND sachkonto=? AND unterkonto='' AND jahr=2026 AND wertart='Ansatz'", (q["produkt_nr"], konto)).fetchall()
        if len(r) != 1:
            raise SystemExit(f"Konto nicht eindeutig: {q['kreis']} {konto}: {r}")
        gesamt += r[0][0]
        seiten.setdefault(r[0][1], set()).add(r[0][2])
    return gesamt, quelle(seiten)


def nachtrag(con, sk, art, sonder):
    """Änderung durch den 1. Nachtrag 2026 des Saalekreises in derselben Größe, EUR."""
    konten = {k for q in sonder if q["kreis"] == "sk" for k in q["schluessel"].split(",")}
    summe_eur = 0
    for p, konto, teil, d in con.execute("SELECT produkt_nr, sachkonto, teil, aenderung_nachtrag FROM v_nachtrag_konto WHERE planjahr=2026"):
        if p not in sk or (konten and konto not in konten) or (art != "zuschuss" and konto.startswith("50")):
            continue
        if teil == "Aufwendungen":
            summe_eur += d
        elif art.startswith("zuschuss"):
            summe_eur -= d
    return summe_eur


def rechne(ordner):
    con = {}
    for k in KREISE:
        pfad = ordner / f"{k}.sqlite" if ordner else VK / k / f"vergleich_{k}.sqlite"
        if pfad.exists():
            con[k] = sqlite3.connect(f"file:{pfad}?mode=ro", uri=True)
    eigen = sqlite3.connect(f"file:{REPO / 'db/haushalt_2026.sqlite'}?mode=ro", uri=True)
    einwohner = {k: c.execute("SELECT DISTINCT anzahl FROM einwohner WHERE stichtag='2024-12-31' AND altersgruppe='gesamt'").fetchone()[0] for k, c in con.items()}
    einwohner["sk"] = SK_EINWOHNER
    alle_sonder = lies(HIER / "sonderwerte.csv")
    ergebnis = []
    for g in lies(HIER / "groessen.csv"):
        sk, art = set(g["sk_produkte"].split(",")), g["groesse"]
        sonder = [q for q in alle_sonder if q["code"] == g["code"]]
        direkt = {q["kreis"]: q for q in sonder if q["art"] in ("konten", "kennzahl")}
        werte = {"sk": sonderwert(eigen, direkt["sk"]) if "sk" in direkt else summe(eigen, sk, art, SQL_SK, True)}
        for k, c in con.items():
            if k in g["ausser"].split(",") or g["gruppe"] not in ("landkreise", k):
                continue
            if k in direkt:
                werte[k] = sonderwert(c, direkt[k])
            elif art != "kdu":
                werte[k] = kreiswert(c, sk, art, [q for q in sonder if q["kreis"] == k])
        g["werte"] = {k: dict(eur=b, quelle=q, einwohner=einwohner[k], je=b / einwohner[k]) for k, (b, q) in werte.items() if b is not None}
        g["nachtrag"] = nachtrag(eigen, sk, art, sonder)
        lk = [w["je"] for k, w in g["werte"].items() if k in KREISE and k != "hal"]
        g["n"] = len(lk)
        if g["gruppe"] == "landkreise" and g["n"] >= 3:
            g.update(min=min(lk), max=max(lk), median=statistics.median(lk))
        ergebnis.append(g)
    return ergebnis, [k for k in KREISE if k in con]


def eur(x, st=2):
    return f"{x:,.{st}f}".replace(",", "\u00a0").replace(".", ",")


def befunde(ergebnis):
    """Auffällig: Saalekreis liegt außerhalb der Spanne; geordnet nach dem Abstand zum Median in EUR je Einwohner."""
    a = [g for g in ergebnis if "median" in g and not g["min"] <= g["werte"]["sk"]["je"] <= g["max"]]
    return sorted(a, key=lambda g: -abs(g["werte"]["sk"]["je"] - g["median"]))


def lesefassung(ergebnis, vorhanden):
    t = ["# Saalekreis im Vergleich mit den Nachbarkreisen, Haushalt 2026", "",
         f"**{PLANWERTE}** Alle Werte sind Ansätze 2026 in EUR je Einwohner (Stand 31.12.2024).", "", "## Die größten Abweichungen", ""]
    alle = befunde(ergebnis)
    b = alle[:MAX_BEFUNDE]
    for i, g in enumerate(b, 1):
        s = g["werte"]["sk"]["je"]
        lage = "über" if s > g["max"] else "unter"
        t += [f"{i}. **{g['bezeichnung']}: {eur(s)} EUR, das liegt {lage} allen {g['n']} Landkreisen, deren Wert in dieser Größe vorliegt.** Median {eur(g['median'])} EUR, Spanne {eur(g['min'])} bis {eur(g['max'])} EUR ({KURZ[g['groesse']]}, {g['hinweis']}). Frage: {g['frage']}"]
    if alle[MAX_BEFUNDE:]:
        t += ["", "Ebenfalls außerhalb der Spanne, mit kleinerem Abstand: " + ", ".join(g["bezeichnung"] for g in alle[MAX_BEFUNDE:]) + "."]
    neu = [(g, (g["werte"]["sk"]["eur"] + g["nachtrag"]) / SK_EINWOHNER) for g in b if g["nachtrag"]]
    t += ["", "**Verglichen wird bei allen Kreisen der Hauptplan ohne Nachtrag.** Der 1. Nachtrag 2026 des Saalekreises ändert davon: "
          + "; ".join(f"{g['bezeichnung']} {eur(g['werte']['sk']['je'])} auf {eur(w)} EUR" for g, w in neu)
          + " (HH2026_NT1 S. 20). " + ("Die Lage zur Spanne bleibt gleich." if all((w > g["max"]) == (g["werte"]["sk"]["je"] > g["max"]) and (w < g["min"]) == (g["werte"]["sk"]["je"] < g["min"]) for g, w in neu)
          else "Die Lage zur Spanne ändert sich dadurch bei: " + ", ".join(g["bezeichnung"] for g, w in neu if g["min"] <= w <= g["max"]) + ".")]
    t += ["", "Eine Abweichung ist ein Befund mit einer Frage. Sie ist kein Sparbetrag und sagt nicht, ob eine Leistung zu hoch oder zu niedrig ist. "
          "Fallzahlen liegen für die anderen Kreise kaum vor, deshalb bleiben die Ursachen offen.", "",
          "## Übersicht", "", "| Leistung | Größe | Saalekreis | niedrigster | Median | höchster | Landkreise | Halle* |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for g in ergebnis:
        if "median" in g:
            h = g["werte"].get("hal")
            t.append(f"| {g['bezeichnung']} | {KURZ[g['groesse']]} | {eur(g['werte']['sk']['je'])} | {eur(g['min'])} | {eur(g['median'])} | {eur(g['max'])} | {g['n']} | {eur(h['je']) if h else '–'} |")
    t += ["", "\\* Halle ist kreisfrei und zählt nicht in Spanne und Median. Der Wert steht nur, wo die Aufgabe der eines Landkreises entspricht.", ""]
    paare = [g for g in ergebnis if g["gruppe"] != "landkreise" and g["gruppe"] in g["werte"]]
    if paare:
        t += ["**Nur einzeln vergleichbar**, weil die Abgrenzung von den übrigen Kreisen abweicht:", "", "| Leistung | Größe | Saalekreis | Gegenüber |", "|---|---|---:|---|"]
        t += [f"| {g['bezeichnung']} | {KURZ[g['groesse']]}, {g['hinweis']} | {eur(g['werte']['sk']['je'])} | {KREISE[g['gruppe']]} {eur(g['werte'][g['gruppe']]['je'])} |" for g in paare]
        t.append("")
    fehlt = [KREISE[k] for k in KREISE if not any(k in g["werte"] for g in ergebnis)]
    t += ["## Lesehilfe", "",
          "- **Zuschuss:** Aufwand minus Ertrag vor interner Leistungsverrechnung. **Aufwand:** ohne Abzug von Erträgen.",
          "- **Warum nicht alle Kreise überall stehen:** Gezeigt werden nur Werte, deren Abgrenzung unabhängig geprüft ist. Der Salzlandkreis verteilt seine Gemeinkosten schon vorab, dort ist oft nur der Leistungsaufwand nutzbar.",
          "- **Nicht enthalten:** Wohngeld, Schulen und Asyl, weil die Werte nicht vergleichbar sind.",
          "- **Verwendung:** Die Werte gehen nicht in das Modell des Saalekreises ein."]
    if fehlt:
        t.append(f"- **Noch ohne freigegebene Werte:** {', '.join(fehlt)}.")
    t += ["", "## Werte je Kreis", "", "| Leistung | " + " | ".join(["Saalekreis"] + [KREISE[k] for k in KREISE if k in vorhanden]) + " |",
          "|---|" + "---:|" * (len(vorhanden) + 1)]
    for g in ergebnis:
        if "median" in g:
            t.append(f"| {g['bezeichnung']} | " + " | ".join(eur(g["werte"][k]["je"]) if k in g["werte"] else "–" for k in ["sk"] + [k for k in KREISE if k in vorhanden]) + " |")
    t += ["", "Quellen: Haushaltspläne 2026 der Kreise, je Wert mit Dokument und Seite in `analysen/vergleichskreise/auswertung/ergebnis.csv`. "
          "Einwohner: Statistisches Landesamt, Bericht A I, A II, A III, 2. Halbjahr 2024, S. 9.", ""]
    return "\n".join(t)


CSS = """@page{size:A4;margin:15mm 14mm}body{font:9.6pt/1.4 'IBM Plex Sans','DejaVu Sans',Arial,sans-serif;color:#1c2733}
h1{font-size:16pt;margin:0 0 6px;color:#123a5c}h2{font-size:11.5pt;margin:14px 0 5px;color:#123a5c;break-after:avoid}
p{margin:5px 0}li{margin:4px 0;break-inside:avoid}ol,ul{padding-left:18px;margin:4px 0}table{border-collapse:collapse;width:100%;font-size:8.4pt;margin:5px 0}
th{background:#e6eef5;text-align:left;vertical-align:bottom}th,td{padding:3px 5px;border-bottom:1px solid #c9d4de}.r{text-align:right;white-space:nowrap}tr{break-inside:avoid}h2:last-of-type{break-before:page}"""


def als_html(md):
    """Nur die in der Lesefassung genutzten Markdown-Teile."""
    import re

    def inline(s):
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s.replace("\\*", "\u2217"), quote=False))
        return re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    aus, zeilen, i = [], md.split("\n"), 0
    while i < len(zeilen):
        z = zeilen[i]
        if z.startswith("|"):
            block = []
            while i < len(zeilen) and zeilen[i].startswith("|"):
                block.append([c.strip() for c in zeilen[i].strip("|").split("|")])
                i += 1
            r = ["r" if c.endswith(":") else "" for c in block[1]]
            zeile = lambda tag, cs: "<tr>" + "".join(f'<{tag} class="{k}">{inline(c)}</{tag}>' for c, k in zip(cs, r)) + "</tr>"
            aus.append("<table><thead>" + zeile("th", block[0]) + "</thead>" + "".join(zeile("td", b) for b in block[2:]) + "</table>")
            continue
        liste = re.match(r"(\d+\. |- )", z)
        if liste:
            tag, muster = ("ul", r"- ") if z.startswith("-") else ("ol", r"\d+\. ")
            punkte = []
            while i < len(zeilen) and re.match(muster, zeilen[i]):
                punkte.append("<li>" + inline(re.sub("^" + muster, "", zeilen[i])) + "</li>")
                i += 1
            aus.append(f"<{tag}>{''.join(punkte)}</{tag}>")
            continue
        if z.startswith("#"):
            n = len(z) - len(z.lstrip("#"))
            aus.append(f"<h{n}>{inline(z[n + 1:])}</h{n}>")
        elif z:
            aus.append(f"<p>{inline(z)}</p>")
        i += 1
    return f'<!DOCTYPE html><html lang="de"><meta charset="utf-8"><title>Kreisvergleich 2026</title><style>{CSS}</style><body>{"".join(aus)}</body></html>'


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--html", type=Path)
    a.add_argument("--db-ordner", type=Path, help="nur zum Probelauf mit Datenbanken aus offenen PRs")
    a.add_argument("--ziel", type=Path, default=HIER)
    a = a.parse_args()
    ergebnis, vorhanden = rechne(a.db_ordner)
    with open(a.ziel / "ergebnis.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(["code", "bezeichnung", "groesse", "sk_produkte", "kreis", "betrag_eur", "einwohner", "eur_je_einwohner", "quelle"])
        for g in ergebnis:
            for k, v in g["werte"].items():
                w.writerow([g["code"], g["bezeichnung"], KURZ[g["groesse"]], g["sk_produkte"], k, f"{v['eur']:.2f}", v["einwohner"], f"{v['je']:.2f}", v["quelle"]])
    md = lesefassung(ergebnis, vorhanden)
    (a.ziel / "LESEFASSUNG.md").write_text(md, encoding="utf-8")
    if a.html:
        a.html.write_text(als_html(md), encoding="utf-8")
    print(f"{len(ergebnis)} Größen, {sum('median' in g for g in ergebnis)} mit Spanne und Median, {len(befunde(ergebnis))} außerhalb der Spanne, Kreise: {', '.join(vorhanden)}")


if __name__ == "__main__":
    main()
