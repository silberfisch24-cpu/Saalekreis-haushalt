"""Nachtragshaushalt: „Änderungen zum Plan JJJJ – n. Nachtrag“ → nachtrag_aenderungen.csv (Änderungsebene).

Je Zeile: Budget, Produkt, Sachkonto, Maßnahme, Plan alt, Plan neu und Änderung getrennt nach Ertrag/Einzahlung und
Aufwand/Auszahlung, Erläuterung. Die Spalten werden über die rechte Kante (x1) zugeordnet, weil leere Zellen fehlen
können. Mehrzeilige Erläuterungen werden der nächstgelegenen Zahlenzeile zugeordnet.

Aufruf: python3 -I scripts/extract_nachtrag.py <lesefassung.pdf> <dokument_id> <von_seite> <bis_seite> <outdir> [layout 2026|2025]
"""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text, is_num, to_num

# rechte Spaltenkanten (Druckbild NT1 2026): Plan alt, Plan neu E, Änd. E, Plan neu A, Änd. A
LAYOUTS = {  # Druckbild je Nachtrag: Spaltengrenzen (x1) und Beginn der Erläuterung (x0)
    "2026": ((("plan_alt", 225, 270), ("neu_e", 290, 330), ("diff_e", 340, 392), ("neu_a", 410, 455), ("diff_a", 470, 515)), 511),
    "2025": ((("plan_alt", 230, 292), ("neu_e", 300, 362), ("diff_e", 370, 432), ("neu_a", 440, 505), ("diff_a", 510, 578)), 636),
}
SPALTEN, X_TEXT = LAYOUTS["2026"]
ABSCHNITT = re.compile(r"Änderungen zum Plan \d{4}\s*-\s*\d\. Nachtrag\s*-\s*(.+)$")
TEILE = {"Ergebnisplan": ("Erträge", "Aufwendungen"), "Investitionsplan": ("Einzahlungen", "Auszahlungen"),
         "Finanzierungstätigkeit": ("Einzahlungen", "Auszahlungen")}


def spalte(w):
    for name, lo, hi in SPALTEN:
        if lo <= w[2] <= hi:
            return name
    return None


def nachtrag(pdf, dok, von, bis):
    out, abschnitt = [], None
    for pno, ws in enumerate(words(pdf), 1):
        if not von <= pno <= bis:
            continue
        zeilen, texte = [], []
        for top, l in lines(ws):
            t = line_text(l)
            m = ABSCHNITT.search(t)
            if m:
                abschnitt = m.group(1).strip()
                continue
            nums = {spalte(w): w for w in l if w[1] < X_TEXT and is_num(w[0]) and spalte(w)}
            links = [w for w in l if w[1] < X_TEXT and w not in nums.values()]
            if "plan_alt" in nums or len(nums) >= 2 or (nums and re.match(r"Veränderung|Saldo", t)):
                zeilen.append(dict(top=top, nums=nums, links=links, text=[w for w in l if w[1] >= X_TEXT], ab=abschnitt))
            elif links and zeilen and abs(zeilen[-1]["top"] - top) < 4:  # Kopfteil 1 pt versetzt
                zeilen[-1]["links"] += links
            else:
                texte += [(top, w) for w in l if w[1] >= X_TEXT and w[0] != "Erläuterung"]
                if links and re.match(r"\d{2}(-\d)?$|WE$", links[0][0]):  # Kopf ohne Zahlen, Zahlen folgen
                    zeilen.append(dict(top=top, nums={}, links=links, text=[], ab=abschnitt))
        # Kopf ohne Zahlen mit folgender Zahlenzeile zusammenführen
        z2 = []
        for z in zeilen:
            if z2 and not z2[-1]["nums"] and z["nums"] and not z["links"] or (z2 and not z2[-1]["nums"] and abs(z["top"] - z2[-1]["top"]) < 4):
                z2[-1]["nums"].update(z["nums"]); z2[-1]["text"] += z["text"]; z2[-1]["links"] += z["links"]
            else:
                z2.append(z)
        zeilen = [z for z in z2 if z["nums"]]
        for top, w in texte:
            if zeilen and top > zeilen[0]["top"] - 8 and w[1] < 790:  # ohne Spaltenkopf und Seitenzahl
                min(zeilen, key=lambda z: abs(z["top"] - top))["text"].append(w)
        for z in zeilen:
            toks = [w[0] for w in sorted(z["links"], key=lambda w: w[1])]
            rt = " ".join(toks)
            typ = "Summe" if re.match(r"Veränderung|Saldo|Jahresergebnis|Nachtrag", rt) or not toks else "Detail"
            budget = produkt = sk = mn = None
            i = 0
            if typ == "Detail":
                if re.fullmatch(r"\d{2}(-\d)?|WE", toks[0]):
                    budget = toks[0]; i = 1
                if i < len(toks) and re.fullmatch(r"\d{5}", toks[i]):
                    produkt = toks[i]; i += 1
                if i < len(toks) and re.fullmatch(r"Q?\d{4,6}\*?", toks[i]):
                    sk = toks[i]; i += 1
                if i < len(toks) and re.fullmatch(r"\d{2}(\.\d{4,5})?", toks[i]):
                    mn = toks[i]; i += 1
            txt = " ".join(w[0] for w in sorted(z["text"], key=lambda w: (round(w[3]), w[1])))
            erl = (" ".join(toks[i:]) + " " + txt).strip() if typ == "Detail" else (rt + (" | " + txt if txt else "")).strip()
            v = {k: to_num(w[0]) for k, w in z["nums"].items()}
            if typ == "Summe" and rt.startswith("Veränderung durch Nachtrag"):
                for nk, dk in (("neu_e", "diff_e"), ("neu_a", "diff_a")):  # NT1 2025 S. 19: Summe in der Spalte „Nachtrag“
                    if dk not in v and v.get(nk):
                        v[dk] = v.pop(nk); erl = (erl or "") + " [Lesart: Summe in Spalte Plan neu gedruckt, als Änderung gelesen]"
            if typ == "Detail":  # Lesart-Vermerke (Befund P, 03.12.2026)
                if "plan_alt" not in v:
                    erl += " [Lesart: Altwert im Druck leer, als 0 gelesen; durch Summenzeile gedeckt]"
                pa = v.get("plan_alt", 0)
                if any(k in v and v[k] == 0 and v.get(dk, 0) and pa + v[dk] != 0 for k, dk in (("neu_e", "diff_e"), ("neu_a", "diff_a"))) and pa == 0:
                    erl += " [Quelle: Plan neu ≠ Plan alt + Änderung; nur die Änderung verwenden]"
            out.append(dict(dokument_id=dok, seite=pno, abschnitt=z["ab"], budget_kz=budget, produkt_nr=produkt,
                            sachkonto=sk, massnahme_nr=mn, erlaeuterung=erl or None, zeilentyp=typ,
                            plan_alt=v.get("plan_alt"), neu_e=v.get("neu_e"), diff_e=v.get("diff_e"),
                            neu_a=v.get("neu_a"), diff_a=v.get("diff_a")))
    return out


if __name__ == "__main__":
    pdf, dok, von, bis, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), pathlib.Path(sys.argv[5])
    if len(sys.argv) > 6:
        SPALTEN, X_TEXT = LAYOUTS[sys.argv[6]]
    rows = nachtrag(pdf, dok, von, bis)
    with open(outdir / "nachtrag_aenderungen.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    print(f"Nachtrag: {len(rows)} Zeilen ({sum(r['zeilentyp'] == 'Detail' for r in rows)} Detail)")
