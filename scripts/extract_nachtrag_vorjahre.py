"""1. Nachtrag 2020 (Druckbild 2020): Ergebnis- und Finanzpläne als Änderungsebene → nachtrag_plaene.csv.

Zwei Seitentypen im Nachtragsplan:
  a) Gesamtergebnisplan, Gesamtfinanzplan, Teilergebnispläne je Teilhaushalt mit vier Spalten
     „bisheriger Ansatz | erhöht um | vermindert um | Gesamtbetrag einschl. Nachträge“ (Spaltenkopf 1–4).
  b) Teilfinanzpläne A je Teilhaushalt im normalen Sechs-Spalten-Druck (Sp. 3 = Ansatz 2020 nach Nachtrag,
     darunter je Zeile „davon Nachtrag (x)“). Diese werden mit scripts/extract_plaene.py gelesen. Bisheriger Ansatz
     = Ansatz neu − gedruckte Änderung „davon Nachtrag“ (Spalte nt_gedruckt); der Ansatz laut Beschluss
     (data/hh2020/plaene.csv) steht zum Abgleich in Spalte beschluss. Er weicht je Teilhaushalt teils ab, weil der
     Nachtrag als „bisherigen Ansatz“ einen zwischenzeitlich umgegliederten Stand ausweist (siehe Plausibilitätsprüfung).

Aufruf: python3 -I scripts/extract_nachtrag_vorjahre.py <nachtrag.pdf> <dokument_id> <beschluss_plaene.csv> <out.csv>
"""
import collections, csv, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text, is_num, to_num  # noqa: E402
import extract_plaene as ep  # noqa: E402

FIELDS = ["dokument_id", "seite", "plan", "ebene", "budget_kz", "bereich", "zeile_nr", "position",
          "betrag_alt", "erhoeht", "vermindert", "betrag_neu", "nt_gedruckt", "beschluss", "quelle_alt"]


def vier_spalten(pdf, dok):
    out = []
    for pno, ws in enumerate(words(pdf), start=1):
        if not ws:
            continue
        lns = lines(ws)
        kopf = line_text([w for _, l in lns[:12] for w in l])
        if "bisheriger" not in kopf or "Nachtrag" not in kopf:
            continue
        plan = "Finanzplan" if re.search(r"(^|\s)Finanzplan", kopf) else "Ergebnisplan"
        mb = re.search(r"Teilhaushalt (\d{2})", kopf)
        budget = mb.group(1) if mb else None
        head = next(((t, [w for w in l if re.fullmatch(r"[1-4]", w[0]) and w[1] > 250]) for t, l in lns
                     if [w[0] for w in l if re.fullmatch(r"[1-4]", w[0]) and w[1] > 250] == list("1234")), None)
        if not head:
            continue
        htop, hw = head
        xs = [w[2] for t, l in lns if t > htop + 2 for w in l if is_num(w[0])]
        edges = []
        for h in hw:
            cand = [round(x) for x in xs if h[2] - 2 <= x <= h[2] + 45]
            edges.append(collections.Counter(cand).most_common(1)[0][0] if cand else h[2] + 28)
        cur = None
        for t, l in lns:
            if t <= htop + 2:
                continue
            txt = line_text(l)
            if txt.startswith("Nachrichtlich"):
                break
            vals = {}
            lab = []
            for w in l:
                if is_num(w[0]) and w[2] > edges[0] - 15:
                    d = [abs(w[2] - e) for e in edges]
                    i = d.index(min(d))
                    if d[i] <= 12 and w[1] > 250:
                        vals[i] = to_num(w[0])
                        continue
                lab.append(w)
            if lab and re.fullmatch(r"\d{1,2}", lab[0][0]) and lab[0][1] < 75:
                nr = int(lab[0][0])
                pos = re.sub(r"^[+=\-]\s*", "", line_text(lab[1:]))
                cur = dict(dokument_id=dok, seite=pno, plan=plan, ebene="budget" if budget else "gesamt",
                           budget_kz=budget or "", zeile_nr=nr, position=pos, vals=vals)
                out.append(cur)
            elif cur is not None:
                if vals and not cur["vals"]:
                    cur["vals"] = vals
                if lab:
                    cur["position"] = (cur["position"] + " " + line_text(lab)).strip()
    for r in out:
        v = r.pop("vals")
        r.update(betrag_alt=v.get(0), erhoeht=v.get(1), vermindert=v.get(2), betrag_neu=v.get(3), quelle_alt="Nachtrag Sp. 1")
        if r["plan"] == "Finanzplan" and r["ebene"] == "gesamt":
            n = r["zeile_nr"]
            r["bereich"] = "lfd" if n <= 16 else "inv" if n <= 24 else "fin" if n <= 28 else "bestand"
        r["position"] = re.sub(r"\s+", " ", r["position"]).strip()
    return out


def teilfinanzplaene(pdf, dok, beschluss_csv):
    """Teilfinanzpläne A im Nachtrag: Ansatz 2020 neu (Sp. 3) gegen Ansatz 2020 im Beschluss."""
    alt = {}
    for r in csv.DictReader(open(beschluss_csv)):
        if r["plan"] == "Finanzplan" and r["ebene"] == "budget" and r["art"] == "Ansatz" and r["jahr"] == "2020":
            alt[(r["budget_kz"], r["bereich"], r["zeile_nr"])] = float(r["betrag_eur"])
    # gedruckte Angabe „davon Nachtrag (x)“ je Seite und Zeile
    nt = collections.defaultdict(list)  # (seite, zeile) -> gedruckte Änderungen in Druckreihenfolge (lfd, inv, fin)
    for pno, ws in enumerate(words(pdf), start=1):
        last = None
        for t, l in lines(ws):
            if l and re.fullmatch(r"\d{1,2}", l[0][0]) and l[0][1] < 60:
                last = int(l[0][0])
            elif l and not re.search(r"davon Nachtrag|VE-Vert", line_text(l)) and any(is_num(w[0]) for w in l):
                last = None  # Abschnittszeile (z. B. „Laufende Verwaltungstätigkeit“) ohne Zeilennummer
            m = re.search(r"davon Nachtrag \((-?[\d.]+)\)", line_text(l))
            if m and last:
                nt[(pno, last)].append(to_num(m.group(1)))
    out = []
    for a in ep.parse(pdf, dok):
        plan, ebene, budget, produkt, hj = a["ctx"]
        if plan != "Finanzplan" or ebene != "budget" or a["typ"] != "zeile" or 3 not in a["vals"]:
            continue
        z = a["zeile"]["nr"]
        neu = a["vals"][3]
        b = alt.get((budget, a["bereich"], str(z)))
        g = nt[(a["seite"], z)].pop(0) if nt.get((a["seite"], z)) else None
        pos = re.sub(r"\s*davon Nachtrag.*$", "", re.sub(r"\s+", " ", a["label"])).strip()
        out.append(dict(dokument_id=dok, seite=a["seite"], plan="Finanzplan", ebene="budget", budget_kz=budget,
                        bereich=a["bereich"], zeile_nr=z, position=pos, betrag_alt=None if g is None else round(neu - g, 2),
                        betrag_neu=neu, nt_gedruckt=g, beschluss=b, quelle_alt="Sp. 3 − davon Nachtrag"))
    return out


if __name__ == "__main__":
    pdf, dok, beschluss, outp = sys.argv[1:5]
    rows = vier_spalten(pdf, dok) + teilfinanzplaene(pdf, dok, beschluss)
    with open(outp, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS)
        wr.writeheader()
        for r in rows:
            wr.writerow(r)
    print(f"{outp}: {len(rows)} Zeilen")
