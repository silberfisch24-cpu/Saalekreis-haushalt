"""T3 Jugendhilfe – Auswertung Abschnitt 1 (Vergleichsspalten HH 2027, E-009).

Liest die Abfragen aus abfragen.sql, rechnet Veränderungen, Relevanz nach E-011 und die Zerlegung
Mengen-/Preiseffekt je Hilfeart. Schreibt nach analysen/jugendhilfe/out/:
  hilfearten.csv          Fallzahl, Aufwand, Kosten je Fall je Hilfeart und Jahr (mit Beleg)
  zerlegung.csv           Mengen-/Preiseffekt je Hilfeart für die Vergleichspaare, Relevanz E-011
  produkte_07.csv         Erträge, Aufwand, Ergebnis je Produkt und Jahr, Veränderungen, Relevanz E-011
  vorbericht_s81.csv      Tabelle Vorbericht S. 81 (Ist 2023–2025, Plan 2026–2030) mit Abgleich gegen Produktblätter
  stellen_07.csv          Stellen je Produkt (Soll 2026/2027, Ist 30.06.2026)
  befunde.csv             Prüf- und Musterbefunde (Fakt mit Beleg; keine Bewertung)
  jugendhilfe_atlas.json  Datenpaket für die Ansicht im Haushaltsatlas (T2)
  TABELLEN.md             alle Tabellen des Berichts, maschinell erzeugt

Aufruf (Repo-Root): python3 -I analysen/jugendhilfe/auswertung.py
Keine Zahl wird von Hand gesetzt: Alles stammt aus db/haushalt.sqlite (dokument_id + seite).
"""
import csv, json, pathlib, re, sqlite3

ROOT = pathlib.Path(__file__).resolve().parents[2]
HIER = pathlib.Path(__file__).resolve().parent
OUT = HIER / "out"
DB = ROOT / "db" / "haushalt.sqlite"
DOK = "HH2027_T1"
JAHRE = [2025, 2026, 2027, 2028, 2029, 2030]
SPALTE_JAHR = {i + 1: j for i, j in enumerate(JAHRE)}  # Druckspalte → Jahr (Kopf-Druckfehler S. 649 abgefangen)
ART = {2025: "Ergebnis", 2026: "Ansatz", 2027: "Ansatz", 2028: "Finanzplanung", 2029: "Finanzplanung", 2030: "Finanzplanung"}
PAARE = [(2025, 2026), (2026, 2027), (2025, 2027), (2027, 2030)]

# Hilfearten: (Kürzel, Bezeichnung, Produkt, Kennzahl Fälle, Kennzahl Aufwand, Kennzahl Kosten je Fall, Periode)
# Namen exakt wie gedruckt (inkl. Druckfehler „Sationäre“, „Pflegkinder“).
HILFEARTEN = [
    ("HzE-amb", "HzE ambulant (36331)", "36331", "Ambulante Hilfen zur Erziehung",
     "Aufwendungen - Ambulante Hilfen zur Erziehung", "durchschn. Aufwendungen je ambulante Hilfe im Monat", 12),
    ("HzE-stat", "HzE stationär (§ 34 SGB VIII lt. S. 644)", "36331", "Sationäre Hilfen zur Erziehung",
     "Aufwendungen - Stationäre Hilfen zur Erziehung", "durchschn. Aufwendungen je stationäre Hilfe im Monat", 12),
    ("HzE-pfl", "Vollzeitpflege minderjährig (§ 33 SGB VIII lt. S. 644)", "36331", "Pflegkinder - minderjährig",
     "Aufwendungen - Pflegekinder - minderjährig", "durchschn. Aufwendungen je Pflegekind im Monat", 12),
    ("JV-amb", "Junge Volljährige ambulant (§ 41 SGB VIII)", "36341", "Ambulante Hilfen für junge Volljährige",
     "Aufwendungen - Ambulante Hilfen für junge Volljährige", "durchschn. Aufwendungen je ambulante Hilfe im Monat", 12),
    ("JV-stat", "Junge Volljährige stationär (§ 41 SGB VIII)", "36341", "Stationäre Hilfen für junge Volljährige",
     "Aufwendungen - Stationäre Hilfen für junge Volljährige", "durchschn. Aufwendungen je stationäre Hilfe im Monat", 12),
    ("JV-pfl", "Junge Volljährige Vollzeitpflege", "36341", "Pflegkinder - volljährig",
     "Aufwendungen - Pflegekinder - volljährig", "durchschn. Aufwendungen je Pflegekind im Monat", 12),
    ("EGH-amb", "Eingliederungshilfe ambulant (§ 35a SGB VIII)", "36343", "Ambulante Eingliederungshilfen",
     "Aufwendungen - Ambulante Eingliederungshilfe", "durchschn. Aufwendungen je ambulante Eingliedershilfe Monat", 12),
    ("EGH-stat", "Eingliederungshilfe stationär (§ 35a SGB VIII)", "36343", "Sationäre Eingliederungshilfen",
     "Aufwendungen - Stationäre Eingliederungshilfen", "durchschn. Aufwendungen je stationäre im Monat", 12),
    ("IO-einr", "Inobhutnahme in Einrichtungen (§ 42 SGB VIII)", "36342", "Inobhutnahmen in Einrichtungen",
     "Aufwendungen - Inobhutnahmen in Einrichtungen", None, None),
    ("IO-pfl", "Inobhutnahme in Pflegefamilien (§ 42 SGB VIII)", "36342", "Inobhutnahmen in Pflegefamilien",
     "Aufwendungen - Inobhutnahmen in Pflegefamilien", None, None),
    ("UMA-hilfe", "UMA Hilfen gesamt", "36332", "Hilfen UMA - gesamt",
     "Aufwendungen - Hilfen UMA - gesamt", "durchschn. Aufwendungen für Hilfen je UMA im Monat", 12),
    ("UMA-io", "UMA Inobhutnahmen", "36332", "Inobhutnahmen UMA", "Aufwendungen - Inobhutnahmen UMA", None, None),
    ("UVG", "Unterhaltsvorschuss (Fälle im Monatsdurchschnitt = Zahlfälle ÷ 12)", "34111", "Zahlfälle",
     "Aufwendungen für Unter- haltsvorschussleistungen", "durchschn. Kosten je Zahlfall/ Jahr insgesamt", 1),
    ("Kita-EB", "Kita: Erstattung Elternbeiträge (Kinder im Jahresdurchschnitt)", "36111",
     "Kinder, für die eine Erstattung von Elternbeiträgen erfolgt (Jahresdurchschnitt)",
     "Summe Erstattung Elternbeitrag", "Erstattung Elternbeitrag je Kind", 1),
]


def lade_abfragen():
    text = (HIER / "abfragen.sql").read_text(encoding="utf-8")
    bloecke = {}
    for teil in re.split(r"^-- name: ", text, flags=re.M)[1:]:
        name, rest = teil.split("\n", 1)
        bloecke[name.strip()] = rest
    return bloecke


def relevant_e011(alt, neu):
    """E-011: relevant ab 50 TEUR und zugleich 5 % oder ab 250 TEUR (Beträge in EUR)."""
    if alt is None or neu is None:
        return ""
    d = abs(neu - alt)
    p = d / abs(alt) if alt else float("inf")
    if d >= 250_000:
        return "ja (≥ 250 TEUR)"
    if d >= 50_000 and p >= 0.05:
        return "ja (≥ 50 TEUR und ≥ 5 %)"
    return "nein"


def pct(alt, neu):
    if alt in (None, 0) or neu is None:
        return None
    return (neu - alt) / abs(alt) * 100


def fmt(x, nk=0):
    if x is None:
        return "–"
    s = f"{x:,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def fp(x):
    return "–" if x is None else (("+" if x > 0 else "") + fmt(x, 1) + " %")


def teur(x):
    return "–" if x is None else fmt(x / 1000, 1)


def schreibe_csv(name, kopf, zeilen):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(kopf)
        w.writerows(zeilen)


def main():
    OUT.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    A = lade_abfragen()
    q = lambda name: con.execute(A[name]).fetchall()
    befunde = []  # (id, art, bezug, dokument_id, seite, befund)
    md = ["# T3 Jugendhilfe – Tabellen (maschinell erzeugt)",
          "",
          "> Erzeugt von `analysen/jugendhilfe/auswertung.py` aus `db/haushalt.sqlite` (HH 2027, Planstand Vorlage, BV 062/2026).",
          "> Nicht von Hand ändern. Beträge in TEUR (Rundung auf 0,1), Belege: `HH2027_T1` = Haushaltsplan 2027 Teil I, S. = PDF-Seite.",
          "> Jahre: 2025 Ergebnis · 2026 Ansatz · 2027 Ansatz · 2028–2030 Finanzplanung.", ""]

    # ------------------------------------------------------------------ Teilhaushalt 07
    th = {}
    for znr, pos, j, art, b, dok, s in q("teilhaushalt_07"):
        th.setdefault(znr, {"pos": pos, "w": {}, "s": s})["w"][j] = b
    md += ["## T1 Teilhaushalt 07 Jugend – Teilergebnisplan (Kernzeilen)", "",
           "| Z. | Position | " + " | ".join(str(j) for j in JAHRE) + " | Δ 26→27 | Δ 25→27 | Beleg |",
           "|---|---|" + "---:|" * (len(JAHRE) + 2) + "---|"]
    for znr in sorted(th):
        r = th[znr]
        w = r["w"]
        md.append(f"| {znr} | {r['pos']} | " + " | ".join(teur(w.get(j)) for j in JAHRE)
                  + f" | {fp(pct(w.get(2026), w.get(2027)))} | {fp(pct(w.get(2025), w.get(2027)))} | {DOK} S. {r['s']} |")
    md.append("")

    # ------------------------------------------------------------------ Produkte
    prod, bez = {}, {}
    for nr, b, znr, j, art, betrag, dok, s in q("produkte_07"):
        bez[nr] = b
        prod.setdefault(nr, {}).setdefault(znr, {"w": {}, "s": set()})
        prod[nr][znr]["w"][j] = betrag
        prod[nr][znr]["s"].add(s)
    blatt = {r[0]: r for r in q("produktblatt_07")}
    ein = {r[1]: r for r in q("einstufung_07") if r[0] == "produkt"}
    zeilen_p = []
    md += ["## T2 Produkte Teilhaushalt 07 – Ergebnis nach interner Leistungsverrechnung (Z. 25)", "",
           "Negativ = Zuschussbedarf. Relevanz nach E-011 für die Veränderung des Ergebnisses Ansatz 2026 → Ansatz 2027.", "",
           "| Produkt | " + " | ".join(str(j) for j in JAHRE) + " | Δ 26→27 TEUR | Δ % | E-011 | Einstufung T5 (Annahme) | Beleg |",
           "|---|" + "---:|" * (len(JAHRE) + 2) + "---|---|---|"]
    summe = {j: 0.0 for j in JAHRE}
    for nr in sorted(prod):
        e = prod[nr][25]["w"]
        for j in JAHRE:
            summe[j] += e.get(j, 0)
        seiten = sorted(set().union(*[prod[nr][z]["s"] for z in prod[nr]]))
        rel = relevant_e011(e.get(2026), e.get(2027))
        kz = ein.get(nr, [None] * 9)[5] or "–"
        md.append(f"| {nr} {bez[nr]} | " + " | ".join(teur(e.get(j)) for j in JAHRE)
                  + f" | {teur(e[2027] - e[2026])} | {fp(pct(e[2026], e[2027]))} | {rel} | {kz} | {DOK} S. {seiten[0]}–{seiten[-1]} |")
        for j in JAHRE:
            zeilen_p.append([nr, bez[nr], j, ART[j], prod[nr][9]["w"].get(j), prod[nr][10]["w"].get(j) if 10 in prod[nr] else None,
                             prod[nr][17]["w"].get(j), e.get(j), DOK, f"{seiten[0]}-{seiten[-1]}"])
    md.append("| **Summe Produkte** | " + " | ".join(f"**{teur(summe[j])}**" for j in JAHRE)
              + f" | **{teur(summe[2027] - summe[2026])}** | {fp(pct(summe[2026], summe[2027]))} | | | |")
    md.append("")
    abw = {j: round(summe[j] - th[25]["w"][j], 2) for j in JAHRE}
    md.append(f"Abgleich: Summe der Produkte = Teilhaushalt 07 Z. 25 (S. {th[25]['s']}) – Differenz je Jahr: "
              + ", ".join(f"{j}: {fmt(abw[j], 2)} €" for j in JAHRE) + ".")
    md.append("")
    schreibe_csv("produkte_07.csv", ["produkt_nr", "bezeichnung", "jahr", "art", "ertraege_z9", "personal_z10",
                                     "aufwendungen_z17", "ergebnis_z25", "dokument_id", "seiten"], zeilen_p)

    # Amt-Zuordnung (Fakt): Produkte im Teilhaushalt 07 ohne Berechtigungsbudget 07
    amt = [r for r in q("amt_07") if r[2] == "Berechtigungsbudget"]
    amt_prod = set(re.findall(r"\d{5}", amt[0][3])) if amt else set()
    ohne = sorted(set(prod) - amt_prod)
    if ohne:
        befunde.append(("F-ZUORD", "Abgleich", ",".join(ohne), DOK, 15,
                        f"Produkt(e) {', '.join(ohne)} gehören zum Teilhaushalt 07, sind aber dem Berechtigungsbudget 07 "
                        f"Jugendamt (S. 15) nicht zugeordnet; Summen je Amt (v_amt_*) enthalten sie nicht."))

    # ------------------------------------------------------------------ Kennzahlen / Hilfearten
    kz = {}
    for nr, tab, name, sp, jahr, art, wert, einh, roh, dok, s in q("kennzahlen_07"):
        j = SPALTE_JAHR.get(sp)
        kz.setdefault((nr, name), {})[j] = (wert, roh, s, jahr)
    # Kopf-Druckfehler erkennen: gedrucktes Jahr ≠ Spaltenjahr
    for (nr, name), d in kz.items():
        for j, (w, roh, s, jahr_druck) in d.items():
            if j != jahr_druck and j == 2025:
                befunde.append(("F-KOPF-" + nr, "Druckfehler", nr, DOK, s,
                                f"Kennzahl „{name}“: Spaltenkopf S. {s} nennt {jahr_druck}–{jahr_druck + 5}, die übrigen Tabellen "
                                f"derselben Seite 2025–2030; ausgewertet nach Spaltenposition (Spalte 1 = Ergebnis 2025)."))
    hz = []
    md += ["## T3 Hilfearten – Fallzahl, Aufwand und Aufwand je Fall (Produktblätter)", "",
           "Fallzahl = Grundzahl „Anzahl“ des Produktblatts; Aufwand = Grundzahl „Aufwendungen“ (Betrag ohne Vorzeichen); "
           "Aufwand je Fall/Jahr = Aufwand ÷ Fallzahl (**abgeleitet**). Gedruckte Kennzahl „je Monat“ zum Abgleich.", ""]
    for kurz, name, nr, kf, ka, kk, per in HILFEARTEN:
        F, Aw, K = kz.get((nr, kf), {}), kz.get((nr, ka), {}), kz.get((nr, kk), {}) if kk else {}
        if not F or not Aw:
            befunde.append(("F-FEHLT-" + kurz, "Abgleich", nr, DOK, None, f"Kennzahl für {name} nicht gefunden"))
            continue
        seite = sorted({v[2] for v in list(F.values()) + list(Aw.values())})
        reihe = {}
        for j in JAHRE:
            f = F.get(j, (None,))[0]
            if kurz == "UVG" and f is not None:
                f = f / 12  # „Zahlfälle insgesamt“ = Summe der Monatsfälle; Monatsdurchschnitt lt. Vorbericht S. 74
            a_roh = Aw.get(j, (None,))[0]
            a = abs(a_roh) if a_roh is not None else None
            if a_roh is not None and a_roh > 0 and kurz != "UVG":
                befunde.append(("F-VZ-" + kurz + str(j), "Druckfehler", nr, DOK, Aw[j][2],
                                f"„{ka}“ {j}: gedruckt {Aw[j][1]} ohne Minuszeichen, übrige Jahre negativ; ausgewertet als Aufwand "
                                f"{fmt(a)} € (Plausibilität: Fallzahl × Kennzahl je Monat × 12)."))
            k = a / f if (a is not None and f) else None
            kd = abs(K[j][0]) if j in K else None
            kd_jahr = kd * per if (kd is not None and per) else None
            abw_k = (f * kd_jahr - a) / a * 100 if (kd_jahr and a and f) else None
            reihe[j] = dict(f=f, a=a, k=k, kd=kd, abw=abw_k)
            if abw_k is not None and abs(abw_k) > 0.3:  # Rundung der gedruckten Kennzahl < 0,1 %
                befunde.append((f"F-KZ-{kurz}-{j}", "Abgleich", nr, DOK, K[j][2],
                                f"{name} {j}: Fallzahl {fmt(f)} × gedruckte Kennzahl {fmt(kd)} € × {per} = {fmt(f * kd_jahr)} €, "
                                f"gedruckter Aufwand {fmt(a)} € (Abweichung {fp(abw_k)}); Produktblatt in sich nicht stimmig."))
            hz.append([kurz, name, nr, j, ART[j], f, a, None if k is None else round(k, 2), kd,
                       "Monat" if per == 12 else ("Jahr" if per == 1 else ""),
                       None if abw_k is None else round(abw_k, 2), DOK, "/".join(map(str, seite))])
        md += [f"**{name}** – Produkt {nr}, Beleg {DOK} S. {'/'.join(map(str, seite))}", "",
               "| | " + " | ".join(str(j) for j in JAHRE) + " |", "|---|" + "---:|" * len(JAHRE),
               "| Fallzahl | " + " | ".join(fmt(reihe[j]["f"]) for j in JAHRE) + " |",
               "| Aufwand TEUR | " + " | ".join(teur(reihe[j]["a"]) for j in JAHRE) + " |",
               "| Aufwand je Fall/Jahr € (abgeleitet) | " + " | ".join(fmt(reihe[j]["k"]) for j in JAHRE) + " |"]
        if kk:
            md.append(f"| Kennzahl gedruckt € je {'Monat' if per == 12 else 'Jahr'} | "
                      + " | ".join(fmt(reihe[j]["kd"]) for j in JAHRE) + " |")
            md.append("| Abgleich Fallzahl × Kennzahl vs. Aufwand | " + " | ".join(fp(reihe[j]["abw"]) for j in JAHRE) + " |")
        md.append("")
        HILFE_REIHE[kurz] = (name, nr, reihe, seite)
    schreibe_csv("hilfearten.csv", ["kuerzel", "hilfeart", "produkt_nr", "jahr", "art", "fallzahl", "aufwand_eur",
                                    "aufwand_je_fall_jahr_abgeleitet", "kennzahl_gedruckt", "kennzahl_bezug",
                                    "abgleich_abw_prozent", "dokument_id", "seiten"], hz)

    # ------------------------------------------------------------------ Zerlegung
    zz = []
    md += ["## T4 Zerlegung der Aufwandsveränderung: Mengen- und Preiseffekt je Hilfeart", "",
           "Methode (symmetrisch, ohne Rest): Aufwand A = F × k (k = Aufwand je Fall). "
           "Mengeneffekt = ΔF × (k₀ + k₁)/2, Preiseffekt = Δk × (F₀ + F₁)/2, Summe = ΔA. "
           "E-011 Jugendhilfe: relevant, wenn Fallzahl **oder** Aufwand je Fall um ≥ 5 % ändert. "
           "„Preis“ = Aufwand je Fall (enthält Entgelt-, Dauer- und Strukturänderungen innerhalb der Hilfeart).", "",
           "| Hilfeart | Paar | Fälle | Δ Fälle | Aufwand je Fall € | Δ je Fall | ΔA TEUR | Menge TEUR | Preis TEUR | E-011 JH | E-011 € |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|"]
    for kurz, (name, nr, r, seite) in HILFE_REIHE.items():
        for j0, j1 in PAARE:
            a, b = r[j0], r[j1]
            if None in (a["f"], b["f"], a["a"], b["a"]) or not a["f"] or not b["f"]:
                continue
            dA = b["a"] - a["a"]
            menge = (b["f"] - a["f"]) * (a["k"] + b["k"]) / 2
            preis = (b["k"] - a["k"]) * (a["f"] + b["f"]) / 2
            pf, pk = pct(a["f"], b["f"]), pct(a["k"], b["k"])
            jh = "ja" if (abs(pf) >= 5 or abs(pk) >= 5) else "nein"
            eu = relevant_e011(a["a"], b["a"])
            zz.append([kurz, name, nr, j0, j1, a["f"], b["f"], round(pf, 2), round(a["k"], 2), round(b["k"], 2), round(pk, 2),
                       round(dA, 2), round(menge, 2), round(preis, 2), jh, eu, DOK, "/".join(map(str, seite))])
            md.append(f"| {name} | {j0}→{j1} | {fmt(a['f'])}→{fmt(b['f'])} | {fp(pf)} | {fmt(a['k'])}→{fmt(b['k'])} | {fp(pk)} | "
                      f"{teur(dA)} | {teur(menge)} | {teur(preis)} | {jh} | {eu} |")
    md.append("")
    schreibe_csv("zerlegung.csv", ["kuerzel", "hilfeart", "produkt_nr", "jahr_von", "jahr_bis", "faelle_von", "faelle_bis",
                                   "delta_faelle_prozent", "je_fall_von", "je_fall_bis", "delta_je_fall_prozent", "delta_aufwand",
                                   "mengeneffekt", "preiseffekt", "relevant_e011_jugendhilfe", "relevant_e011_betrag",
                                   "dokument_id", "seiten"], zz)

    # Summen der Zerlegung je Vergleichspaar (Summe über Hilfearten; Mix-Effekte zwischen Hilfearten nicht getrennt)
    # Abgrenzung (Klärung 04.12.2026): Der Bericht nennt die zwölf SGB-VIII-Hilfearten und die zehn ohne UMA; die Atlas-Tabelle
    # „Zerlegung“ zeigt alle 14 Zeilen einschließlich Unterhaltsvorschuss und Kita-Elternbeiträge. Alle drei Summen stehen hier.
    sgb = [k for k in {z[0] for z in zz} if k not in ("UVG", "Kita-EB")]
    kreise = (("alle 14 Hilfearten einschl. UVG und Kita-Elternbeiträge (Summe der Atlas-Tabelle)", None),
              ("zwölf SGB-VIII-Hilfearten (ohne UVG und Kita-Elternbeiträge)", sgb),
              ("zehn SGB-VIII-Hilfearten ohne UMA", [k for k in sgb if not k.startswith("UMA")]),
              ("davon HzE 36331 (amb./stat./Pflege)", ("HzE-amb", "HzE-stat", "HzE-pfl")))
    md += ["Summen der Zerlegung je Abgrenzung, TEUR (Mix-Effekte zwischen Hilfearten nicht getrennt):", "",
           "| Paar | Kreis | ΔA | Mengeneffekt | Preiseffekt |", "|---|---|---:|---:|---:|"]
    for j0, j1 in PAARE:
        for kreis, ks in kreise:
            zs_ = [z for z in zz if z[3] == j0 and z[4] == j1 and (ks is None or z[0] in ks)]
            md.append(f"| {j0}→{j1} | {kreis} | {teur(sum(z[11] for z in zs_))} | {teur(sum(z[12] for z in zs_))} | "
                      f"{teur(sum(z[13] for z in zs_))} |")
    md.append("")

    # ------------------------------------------------------------------ Vorbericht S. 81
    t81 = con.execute("SELECT text FROM seite WHERE dokument_id=? AND seite=81 AND verfahren='pdfplumber'", (DOK,)).fetchone()[0]
    vb, label, gruppe = [], [], None
    for zeile in t81.split("\n"):
        m = re.match(r"^(Erträge|Aufwendungen|Fallbestand ø|Fallbestand)\s+(.*)$", zeile)
        if m:
            werte = [float(x.replace(".", "").replace(",", ".")) for x in re.findall(r"-?[\d.]+(?:,\d+)?(?= €|\s|$)", m.group(2))]
            if len(werte) == 8:
                vb.append([gruppe, " ".join(label), m.group(1).replace(" ø", "")] + werte)
            continue
        if re.match(r"^(\d{4} ?)+$", zeile) or zeile.startswith("Ist ") or zeile.startswith("kumuliert") or zeile.strip() == "81":
            continue
        if zeile.startswith(" Produkt") or zeile.startswith("Die ") or zeile.startswith("Auch") or zeile.startswith("lichen") \
                or zeile.startswith("Kosten") or zeile.startswith("auch die"):
            break
        if re.search(r"\(\d{5}", zeile) or re.match(r"^(Hilfen|Eingliederungshilfen|Inobhutnahmen)", zeile):
            if zeile.startswith("("):
                gruppe = (gruppe or "") + " " + zeile
            else:
                gruppe = zeile
            label = []
            continue
        if zeile.startswith("("):
            gruppe = (gruppe or "") + " " + zeile
            continue
        label = [zeile.strip()]
    VJ = list(range(2023, 2031))
    schreibe_csv("vorbericht_s81.csv", ["gruppe", "teil", "merkmal"] + [str(j) for j in VJ] + ["dokument_id", "seite"],
                 [r + [DOK, 81] for r in vb])
    # Abgleich Vorbericht S. 81 ↔ Produktblätter (2025–2030)
    zuord = {("HzE", "ambulante Hilfen"): "HzE-amb", ("HzE", "stationäre Hilfe"): "HzE-stat", ("HzE", "Pflegekinder"): "HzE-pfl",
             ("JV", "ambulante Hilfen"): "JV-amb", ("JV", "stationäre Hilfe"): "JV-stat", ("JV", "Pflegekinder"): "JV-pfl",
             ("EGH", "ambulante Hilfen"): "EGH-amb", ("EGH", "stationäre Hilfe"): "EGH-stat",
             ("IO", "im Heim"): "IO-einr", ("IO", "in Pflegefamilien"): "IO-pfl"}
    gk = lambda g: "HzE" if "Erziehung" in g else ("JV" if "Volljährige" in g else ("EGH" if "Eingliederung" in g else "IO"))
    diffs = []
    for g, teil, merk, *w in vb:
        key = zuord.get((gk(g), teil))
        if not key or key not in HILFE_REIHE:
            continue
        r = HILFE_REIHE[key][2]
        for i, j in enumerate(VJ):
            if j < 2025:
                continue
            pb = r[j]["a"] if merk == "Aufwendungen" else (r[j]["f"] if merk == "Fallbestand" else None)
            if pb is None:
                continue
            if abs(w[i] - pb) > 0.5:
                diffs.append((key, merk, j, w[i], pb))
    md += ["## T5 Vorbericht S. 81 – Hilfearten mit Erträgen, Ist 2023–2025 und Plan 2026–2030", "",
           "Wiedergabe der Tabelle „Hilfen zur Erziehung …“ des Vorberichts (HH2027_T1 S. 81). Ist 2023 und 2024 stehen im "
           "HH-Plan 2027 selbst (keine Vorjahres-PDFs, E-007). Fallbestand ø = Jahresdurchschnitt; Inobhutnahmen „kumuliert“. "
           "Beträge in TEUR.", "",
           "| Gruppe | Teil | Merkmal | " + " | ".join(str(j) for j in VJ) + " |", "|---|---|---|" + "---:|" * len(VJ)]
    for g, teil, merk, *w in vb:
        md.append(f"| {g.strip()} | {teil or 'gesamt'} | {merk} | "
                  + " | ".join((fmt(x, 0) if merk == "Fallbestand" and x == int(x) else fmt(x, 2)) if merk == "Fallbestand"
                               else teur(x) for x in w) + " |")
    md.append("")
    if diffs:
        md.append("Abweichungen Vorbericht S. 81 ↔ Produktblatt (über 0,50 €/Fall):")
        md.append("")
        for key, merk, j, v, pb in diffs:
            md.append(f"- {HILFE_REIHE[key][0]}, {merk} {j}: Vorbericht {fmt(v, 2)} · Produktblatt {fmt(pb, 2)} "
                      f"(S. {'/'.join(map(str, HILFE_REIHE[key][3]))})")
            befunde.append((f"F-VB81-{key}-{merk}-{j}", "Abgleich", HILFE_REIHE[key][1], DOK, 81,
                            f"{HILFE_REIHE[key][0]}, {merk} {j}: Vorbericht S. 81 {fmt(v, 2)}, Produktblatt "
                            f"S. {'/'.join(map(str, HILFE_REIHE[key][3]))} {fmt(pb, 2)}"))
        md.append("")
    else:
        md += ["Abgleich Vorbericht S. 81 ↔ Produktblätter 2025–2030 (Aufwand, Fallzahl): keine Abweichung.", ""]

    # Netto je Hilfeart 2027 lt. Vorbericht
    md += ["Netto-Belastung je Hilfeart (Aufwendungen − Erträge lt. Vorbericht S. 81), TEUR:", "",
           "| Gruppe | Teil | 2025 Ist | 2026 Plan | 2027 Plan | 2030 Plan |", "|---|---|---:|---:|---:|---:|"]
    vbd = {}
    for g, teil, merk, *w in vb:
        vbd.setdefault((g.strip(), teil), {})[merk] = w
    for (g, teil), d in vbd.items():
        if "Erträge" in d and "Aufwendungen" in d:
            n = [d["Aufwendungen"][i] - d["Erträge"][i] for i in range(8)]
            md.append(f"| {g} | {teil or 'gesamt'} | {teur(n[2])} | {teur(n[3])} | {teur(n[4])} | {teur(n[7])} |")
    md.append("")

    # ------------------------------------------------------------------ Konten Hilfen: Transfer und Erstattungen
    kt = {}
    for nr, k, pos, j, art, b, dok, s in q("konten_hilfen"):
        kt.setdefault((nr, k), {"pos": pos, "w": {}, "s": s})["w"][j] = b
    md += ["## T6 Hilfeprodukte – Transferaufwand (533xxx) und Erstattungen/Zuweisungen (414/42/448)", "",
           "| Produkt.Konto | Bezeichnung | " + " | ".join(str(j) for j in JAHRE) + " | Δ 26→27 | E-011 | Beleg |",
           "|---|---|" + "---:|" * len(JAHRE) + "---:|---|---|"]
    for (nr, k), r in sorted(kt.items()):
        w = r["w"]
        if max(abs(w.get(j, 0)) for j in JAHRE) < 50_000:
            continue
        md.append(f"| {nr}.{k} | {r['pos'][:60]} | " + " | ".join(teur(w.get(j)) for j in JAHRE)
                  + f" | {fp(pct(w.get(2026), w.get(2027)))} | {relevant_e011(w.get(2026), w.get(2027))} | {DOK} S. {r['s']} |")
    md += ["", "Nur Konten mit mindestens 50 TEUR in einem Jahr.", ""]

    # ------------------------------------------------------------------ Kita
    kk_ = {}
    for nr, k, pos, j, art, b, dok, s in q("konten_kita"):
        kk_.setdefault(k, {"pos": pos, "w": {}, "s": s})["w"][j] = b
    md += ["## T7 Produkt 36111 Kindertagesbetreuung – Konten ab 100 TEUR", "",
           "| Konto | Bezeichnung | " + " | ".join(str(j) for j in JAHRE) + " | Δ 26→27 | E-011 | Beleg |",
           "|---|---|" + "---:|" * len(JAHRE) + "---:|---|---|"]
    for k, r in sorted(kk_.items()):
        w = r["w"]
        md.append(f"| {k} | {r['pos'][:60]} | " + " | ".join(teur(w.get(j)) for j in JAHRE)
                  + f" | {fp(pct(w.get(2026), w.get(2027)))} | {relevant_e011(w.get(2026), w.get(2027))} | {DOK} S. {r['s']} |")
    md.append("")

    # Kreisumlage-Größenvergleich
    ku, bez_ = {}, {}
    for nr, k, pos, j, art, b, dok, s in q("kreisumlage"):
        ku.setdefault(k, {})[j] = (b, s)
    KU, HZ = ku["418200"], ku.get("411104", {})
    J2 = [j for j in JAHRE if j >= 2026]
    md += ["## T8 Größenvergleich Zuschussbedarf Jugend ↔ Kreisumlage (Rechnung, keine Zweckbindung)", "",
           "Die Kreisumlage ist eine allgemeine Deckungsmittel-Position; der Vergleich zeigt nur Größenordnungen. "
           "Ergebnis 2025 weggelassen: Die Kreisumlage 2025 (177,1 Mio. EUR, S. 765) ist durch den Sondereffekt der "
           "Finanzausgleichsumlage der Stadt Leuna geprägt (Vorbericht S. 29; Vertiefung T7) und nicht mit 2026 ff. vergleichbar.", "",
           "| | " + " | ".join(str(j) for j in J2) + " | Beleg |", "|---|" + "---:|" * len(J2) + "---|",
           "| Kreisumlage 61111.418200 TEUR | " + " | ".join(teur(KU[j][0]) for j in J2) + f" | {DOK} S. {KU[2027][1]} |",
           "| Zuschussbedarf TH 07 (Z. 25) TEUR | " + " | ".join(teur(-th[25]['w'][j]) for j in J2) + f" | {DOK} S. {th[25]['s']} |",
           "| Anteil an Kreisumlage | " + " | ".join(fp(-th[25]['w'][j] / KU[j][0] * 100).lstrip('+') for j in J2) + " | Rechnung |",
           "| davon 36111 Kita TEUR | " + " | ".join(teur(-prod['36111'][25]['w'][j]) for j in J2) + f" | {DOK} S. {min(prod['36111'][25]['s'])} |",
           "| Anteil 36111 an Kreisumlage | " + " | ".join(fp(-prod['36111'][25]['w'][j] / KU[j][0] * 100).lstrip('+') for j in J2) + " | Rechnung |",
           "| davon 36331 HzE TEUR | " + " | ".join(teur(-prod['36331'][25]['w'][j]) for j in J2) + f" | {DOK} S. {min(prod['36331'][25]['s'])} |"]
    if HZ:
        md += ["| BEZ Hilfe zur Erziehung § 9 FAG 61111.411104 TEUR | " + " | ".join(teur(HZ[j][0]) for j in J2) + f" | {DOK} S. {HZ[2027][1]} |",
               "| 36331 HzE abzüglich BEZ § 9 FAG TEUR | " + " | ".join(teur(-prod['36331'][25]['w'][j] - HZ[j][0]) for j in J2) + " | Rechnung |"]
    md.append("")

    # ------------------------------------------------------------------ Stellen
    st = {}
    for nr, art_, j, art, n, dok, s1, s2 in q("stellen_07"):
        d = st.setdefault(nr, {"s": (s1, s2)})
        d[(j, art)] = d.get((j, art), 0) + n
        d["s"] = (min(d["s"][0], s1), max(d["s"][1], s2))
    zs = []
    md += ["## T9 Stellen Teilhaushalt 07 (Teilstellenpläne, Beamte + Arbeitnehmer)", "",
           "| Produkt | Soll 2026 | Soll 2027 | Δ | Ist 30.06.2026 | Soll 2027 − Ist | VbE Produktblatt | Beleg |",
           "|---|---:|---:|---:|---:|---:|---:|---|"]
    tot = {"a": 0, "b": 0, "c": 0}
    for nr in sorted(st):
        d = st[nr]
        a, b, c = d.get((2026, "Soll"), 0), d.get((2027, "Soll"), 0), d.get((2026, "Ist-Besetzung"), 0)
        tot["a"] += a; tot["b"] += b; tot["c"] += c
        vbe = blatt[nr][2] if nr in blatt else None
        md.append(f"| {nr} {bez.get(nr, '')} | {fmt(a, 3)} | {fmt(b, 3)} | {fmt(b - a, 3)} | {fmt(c, 3)} | {fmt(b - c, 3)} | "
                  f"{fmt(vbe, 3)} | {DOK} S. {d['s'][0]}–{d['s'][1]} |")
        zs.append([nr, bez.get(nr, ""), a, b, round(b - a, 3), c, vbe, DOK, f"{d['s'][0]}-{d['s'][1]}"])
    md.append(f"| **Summe** | **{fmt(tot['a'], 3)}** | **{fmt(tot['b'], 3)}** | **{fmt(tot['b'] - tot['a'], 3)}** | "
              f"**{fmt(tot['c'], 3)}** | **{fmt(tot['b'] - tot['c'], 3)}** | | |")
    md.append("")
    schreibe_csv("stellen_07.csv", ["produkt_nr", "bezeichnung", "soll_2026", "soll_2027", "delta", "ist_30_06_2026",
                                    "vbe_produktblatt", "dokument_id", "seiten"], zs)

    # ------------------------------------------------------------------ Musterprüfungen (Fakt-Hinweise)
    for kurz, (name, nr, r, seite) in HILFE_REIHE.items():
        fl = [r[j]["f"] for j in (2027, 2028, 2029, 2030)]
        al = [r[j]["a"] for j in (2027, 2028, 2029, 2030)]
        if None in fl or None in al:
            continue
        if len(set(al)) == 1:
            befunde.append((f"M-FLACH-{kurz}", "Muster wandernde Finanzplanung", nr, DOK, seite[0],
                            f"{name}: Aufwand 2027–2030 unverändert {fmt(al[0])} € je Jahr bei Fallzahlen "
                            f"{'/'.join(fmt(x) for x in fl)} (keine Preisfortschreibung in der Finanzplanung)."))
        elif len(set(fl)) == 1 and al[-1] > al[0]:
            befunde.append((f"M-PREIS-{kurz}", "Muster wandernde Finanzplanung", nr, DOK, seite[0],
                            f"{name}: Fallzahl 2027–2030 konstant {fmt(fl[0])}, Aufwand steigt von {fmt(al[0])} € auf "
                            f"{fmt(al[-1])} € ({fp(pct(al[0], al[-1]))}); Anstieg der Finanzplanung allein über den Aufwand je Fall."))
        # Richtungswechsel Plan 2026 vs Plan 2027 bei Fallzahl (Hinweis auf Planrevision)
        f25, f26, f27 = r[2025]["f"], r[2026]["f"], r[2027]["f"]
        if f25 and f26 and f27 and (f26 - f25) * (f27 - f26) < 0 and abs(pct(f26, f27)) >= 5:
            befunde.append((f"M-REV-{kurz}", "Muster Planrevision (Hinweis zu Muster 3; ohne Ist 2026 nicht prüfbar)", nr, DOK, seite[0],
                            f"{name}: Fallzahl Ergebnis 2025 {fmt(f25)} → Ansatz 2026 {fmt(f26)} → Ansatz 2027 {fmt(f27)} "
                            f"(Richtungswechsel, 2026→2027 {fp(pct(f26, f27))})."))
    schreibe_csv("befunde.csv", ["id", "art", "bezug", "dokument_id", "seite", "befund"], befunde)
    md += ["## T10 Prüf- und Musterbefunde (Fakten mit Beleg, ohne Bewertung)", "",
           "| ID | Art | Bezug | Beleg | Befund |", "|---|---|---|---|---|"]
    for b in befunde:
        md.append(f"| {b[0]} | {b[1]} | {b[2]} | {b[3]} S. {b[4] if b[4] else '–'} | {b[5]} |")
    md.append("")
    # ------------------------------------------------------------------ Faktencheck: Zitate wörtlich prüfen
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"-\n", "", t)).strip()
    fehlt = []
    with open(HIER / "faktencheck_zitate.csv", encoding="utf-8") as f:
        zitate = list(csv.DictReader(f))
    for z in zitate:
        t = con.execute("SELECT text FROM seite WHERE dokument_id=? AND seite=? AND verfahren='pdfplumber'",
                        (z["dokument_id"], int(z["seite"]))).fetchone()
        if not t or norm(z["zitat"]) not in norm(t[0]):
            fehlt.append(z["id"])
    md += ["## T11 Faktencheck – Zitate der Verwaltung (wörtlich gegen den Seitentext geprüft)", "",
           "| ID | Beleg | Zitat | Bewertung (BERICHT.md) | geprüft |", "|---|---|---|---|---|"]
    for z in zitate:
        md.append(f"| {z['id']} | {z['dokument_id']} S. {z['seite']} | „{z['zitat']}“ | {z['bewertung']} | {'nein' if z['id'] in fehlt else 'ja'} |")
    md.append("")
    if fehlt:
        raise SystemExit(f"Zitat nicht im Seitentext gefunden: {', '.join(fehlt)}")

    # ------------------------------------------------------------------ Unterhaltsvorschuss: Lastenteilung 30/70
    # § 23 Abs. 2 FamBeFöG LSA: Kreis trägt 30 % der Geldleistungen; § 24 Abs. 1: 70 % der Rückgriffe (§ 7 UVG) an das Land
    # (docs/06, A-14). Konten Produkt 34111, Teilergebnisplan S. 626–627.
    UK = {"533900": "Leistungen (533900)", "448100": "Kostenerstattung vom Land (448100)",
          "421299": "Rückgriff § 7 UVG (421299)", "545100": "Erstattungen an das Land (545100)"}
    uv = {}
    for k, j, b, s in con.execute(
            "SELECT sachkonto, jahr, betrag_eur, seite FROM wert WHERE planjahr = 2027 AND planstand = 'Vorlage' "
            "AND produkt_nr = '34111' AND ebene = 'konto' AND sachkonto IN ('533900','448100','421299','545100')"):
        uv.setdefault(k, {})[j] = (b, s)
    uvg_rows = []
    md += ["## T12 Unterhaltsvorschuss – Lastenteilung Land/Kreis (34111)", "",
           "Vorgabe (docs/06, A-14): Kreis trägt 30 % der Geldleistungen (§ 23 Abs. 2 FamBeFöG LSA), 70 % der Rückgriffseinnahmen "
           "nach § 7 UVG gehen an das Land (§ 24 Abs. 1). Gesetzliche Kreis-Nettolast = 30 % der Leistungen − 30 % der Rückgriffe "
           "(**abgeleitet**). Plan-Nettolast = Leistungen − Landeserstattung − Rückgriff + Erstattung an das Land (**abgeleitet**). "
           "Rückgriff als Anordnungssoll (Vorbericht S. 74). TEUR.", "",
           "| Jahr | Leistungen | Landeserstattung | Anteil Land | Rückgriff § 7 | Erstattung an Land | Anteil am Rückgriff "
           "| Nettolast gesetzlich | Nettolast Plan | Beleg |", "|---|" + "---:|" * 8 + "---|"]
    for j in JAHRE:
        L, E, R, A = (uv[k][j][0] for k in ("533900", "448100", "421299", "545100"))
        ng, npl = 0.3 * L - 0.3 * R, L - E - R + A
        uvg_rows.append([j, ART[j], L, E, round(E / L * 100, 2), R, A, round(A / R * 100, 2), round(ng, 2), round(npl, 2), DOK,
                         "626-627"])
        md.append(f"| {j} {ART[j]} | {teur(L)} | {teur(E)} | {fmt(E / L * 100, 1)} % | {teur(R)} | {teur(A)} | "
                  f"{fmt(A / R * 100, 1)} % | {teur(ng)} | {teur(npl)} | {DOK} S. 626–627 |")
    md.append("")
    schreibe_csv("uvg_lastenteilung.csv", ["jahr", "art", "leistungen_eur", "landeserstattung_eur", "anteil_land_prozent",
                                           "rueckgriff_7_eur", "erstattung_an_land_eur", "anteil_erstattung_am_rueckgriff_prozent",
                                           "nettolast_gesetzlich_eur", "nettolast_plan_eur", "dokument_id", "seiten"], uvg_rows)

    (HIER / "TABELLEN.md").write_text("\n".join(md), encoding="utf-8")

    # ------------------------------------------------------------------ Atlas-Paket (T2)
    atlas = dict(
        titel="Schwerpunkt Jugendhilfe (Budget 07) – HH 2027, Vergleichsspalten",
        quelle="db/haushalt.sqlite, Planstand Vorlage (BV 062/2026)",
        jahre=JAHRE, art=ART,
        hilfearten=[dict(kurz=k, name=n, produkt=nr, seiten=s,
                         reihe={j: r[j] for j in JAHRE}) for k, (n, nr, r, s) in HILFE_REIHE.items()],
        zerlegung=[dict(zip(["kurz", "name", "produkt", "von", "bis", "f0", "f1", "pf", "k0", "k1", "pk", "dA", "menge",
                             "preis", "rel_jh", "rel_eur", "dok", "seiten"], z)) for z in zz],
        befunde=[dict(zip(["id", "art", "bezug", "dok", "seite", "befund"], b)) for b in befunde],
        vorbericht_s81=[dict(gruppe=g.strip(), teil=t, merkmal=m, werte=dict(zip(VJ, w)), dok=DOK, seite=81) for g, t, m, *w in vb],
        schwellen=dict(e011_eur="ab 50 TEUR und 5 % oder ab 250 TEUR", e011_jugendhilfe="Fallzahl oder Aufwand je Fall ≥ 5 %"),
    )
    (OUT / "jugendhilfe_atlas.json").write_text(json.dumps(atlas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"ok: {len(HILFE_REIHE)} Hilfearten, {len(zz)} Zerlegungen, {len(vb)} Zeilen Vorbericht S. 81, "
          f"{len(befunde)} Befunde → {OUT.relative_to(ROOT)}, TABELLEN.md")


HILFE_REIHE = {}

if __name__ == "__main__":
    main()
    # Zeitreihen je Hilfeart (Tabellen, Grafiken, Atlas-Paket) bauen auf out/hilfearten.csv auf
    import runpy
    runpy.run_path(str(HIER / "vorjahre.py"), run_name="__main__")
    runpy.run_path(str(HIER / "zeitreihen.py"), run_name="__main__")
    runpy.run_path(str(HIER / "normierung.py"), run_name="__main__")
    runpy.run_path(str(HIER / "nachbarkreise.py"), run_name="__main__")
