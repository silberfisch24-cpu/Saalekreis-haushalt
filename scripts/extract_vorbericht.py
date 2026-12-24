"""Zeitreihen-Tabellen des Vorberichts (Teil I), die über den Planzeitraum hinaus zurückreichen.

Derzeit: Stellenübersichten „Stellenart 2022 … 2027“ (Abbildungen 2 und 3 des Vorberichts) – Entwicklung der
Planstellen, Stellen, befristeten Stellen und Projektstellen sowie der Ist-Besetzung (Stichtag 30.06. des Vorjahres).
Jugendhilfe (Anfrage T3): Tabellen 2023–2030 auf S. 74 (Unterhaltsvorschuss), S. 76 (Elternbeiträge) und S. 81
(Hilfen zur Erziehung, junge Volljährige, Eingliederungshilfe, Inobhutnahme je Hilfeart mit Erträgen, Aufwendungen
und Fallbestand) als Tabelle „Vorbericht Jugendhilfe“. 2023–2025 sind Ist-Werte, 2026–2030 Planansätze (Druck).

Bildtabellen: Liegt in <outdir> eine Abschrift `vorbericht_abschrift.csv` (gleiche Spalten + spalte, pruefung; von Hand
abgeschrieben, Prüfung mit tests/pruefe_abschrift_hh2024.py), werden ihre Werte angehängt. Derzeit nur HH 2024
(Stellenübersichten S. 33/35, Jugendhilfe S. 65/67/71 nur als Bild gedruckt).

Ausgabe: <outdir>/vorbericht_zeitreihen.csv
  dokument_id, seite, tabelle, kennzahl, jahr, wert, einheit, roh

Aufruf: python3 -I scripts/extract_vorbericht.py <pdf> <dokument_id> <outdir>
"""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text

ZAHL = re.compile(r"^-?\d+(?:\.\d{3})*(?:,\d+)?%?$")
JAHR = re.compile(r"^(19|20)\d{2}$")


JH_SEITEN = (74, 76, 81)
JH_JAHRE = list(range(2023, 2031))
JH_ZAHL = re.compile(r"^-?\d+(?:\.\d{3})*(?:,\d+)?€?$")
JH_GRUPPE = re.compile(r"^(Hilfen|Eingliederungshilfen|Inobhutnahmen)\b|\(\d{5}")


def jugendhilfe(W, dok):
    """Tabellen mit 8 Jahresspalten 2023–2030 auf den Jugendhilfe-Seiten des Vorberichts."""
    out = []
    for pno in JH_SEITEN:
        lns = lines(W[pno - 1])
        rows = []  # (top, label_tokens, values)
        for t, l in lns:
            toks = [w[0] for w in l if w[0] != "€"]
            if len(toks) >= 8 and all(JH_ZAHL.match(x) for x in toks[-8:]) and \
                    not all(re.fullmatch(r"20\d\d", x) for x in toks[-8:]):
                rows.append([t, toks[:-8], toks[-8:]])
            else:
                rows.append([t, toks, None])
        vrows = [r for r in rows if r[2]]
        if pno == 81:
            gruppe, teil = None, None
            for t, lab, vals in rows:
                txt = " ".join(lab)
                if vals is None:
                    if not txt or re.fullmatch(r"[\d ]+|Ist .*|.*Planansatz.*", txt):
                        continue
                    if txt.startswith("(") and gruppe:
                        gruppe += " " + txt
                    elif JH_GRUPPE.search(txt):
                        gruppe, teil = txt, None
                    elif gruppe and len(txt) < 40:
                        teil = txt
                    continue
                merkmal = txt.strip()
                if merkmal.startswith("Fallbestand"):  # „ø“ = Jahresdurchschnitt; ohne „ø“ (Inobhutnahmen) lt. Fußzeile „kumuliert“
                    merkmal = "Fallbestand (Durchschnitt)" if "ø" in merkmal else "Fallbestand (kumuliert)"
                name = f"{gruppe}{' – ' + teil if teil else ''}: {merkmal}"
                ein = "Fälle" if merkmal.startswith("Fallbestand") else "EUR"
                out += [dict(dokument_id=dok, seite=pno, tabelle="Vorbericht Jugendhilfe", kennzahl=name, jahr=j,
                             wert=float(v.rstrip("€").replace(".", "").replace(",", ".")), einheit=ein, roh=v)
                        for j, v in zip(JH_JAHRE, vals)]
            continue
        # S. 74/76: Bezeichnung ggf. über/unter der Wertezeile umbrochen – Labelzeilen der nächstgelegenen Wertezeile zuordnen
        lab_extra = {id(v): [] for v in vrows}
        for t, lab, vals in rows:
            txt = " ".join(lab)
            if vals is not None or not txt or re.search(r"20\d\d|Anordnungssoll|^Plan|^Kennzahlen|^per ", txt):
                continue
            near = min(vrows, key=lambda v: abs(v[0] - t)) if vrows else None
            if near and abs(near[0] - t) < 14:
                lab_extra[id(near)].append((t, txt))
        for v in vrows:
            teile = sorted(lab_extra[id(v)] + ([(v[0], " ".join(v[1]))] if v[1] else []))
            name = re.sub(r"\s+", " ", " ".join(x for _, x in teile)).strip()
            ein = "EUR" if "EUR" in name else None
            out += [dict(dokument_id=dok, seite=pno, tabelle="Vorbericht Jugendhilfe", kennzahl=name, jahr=j,
                         wert=float(x.rstrip("€").replace(".", "").replace(",", ".")), einheit=ein, roh=x)
                    for j, x in zip(JH_JAHRE, v[2])]
    return out


def main(pdf, dok, outdir):
    W = words(pdf)
    out = []
    for pno, ws in enumerate(W, start=1):
        if pno > 120:  # nur Vorbericht
            break
        lns = lines(ws)
        jahre, prev_label, tab = None, None, None
        for i, (t, l) in enumerate(lns):
            toks = [w[0] for w in l]
            if toks[0] == "Stellenart" and len(toks) > 3 and all(JAHR.match(x) for x in toks[1:]):
                jahre = [int(x) for x in toks[1:]]
                tab = "Vorbericht Stellenübersicht"
                prev_label = None
                continue
            if not jahre:
                continue
            if toks[0].startswith("Abbildung"):
                jahre = None
                continue
            n = len(jahre)
            vals = toks[-n:] if len(toks) >= n else []
            if vals and all(ZAHL.match(v) for v in vals):
                label = " ".join(toks[:-n]).strip()
                if not label:  # Werte stehen unter der Bezeichnung, ggf. mit Zusatz in der Folgezeile
                    label = prev_label or ""
                    if i + 1 < len(lns) and line_text(lns[i + 1][1]).startswith("("):
                        label += " " + line_text(lns[i + 1][1])
                if label.startswith("- "):
                    label = "davon " + label[2:]
                for j, v in zip(jahre, vals):
                    pct = v.endswith("%")
                    num = float(v.rstrip("%").replace(".", "").replace(",", "."))
                    out.append(dict(dokument_id=dok, seite=pno, tabelle=tab, kennzahl=label, jahr=j, wert=num,
                                    einheit="%" if pct else "Stellen", roh=v))
                prev_label = None
            else:
                prev_label = line_text(l)
    out += jugendhilfe(W, dok)
    abschrift = pathlib.Path(outdir) / "vorbericht_abschrift.csv"
    if abschrift.exists():
        with open(abschrift, encoding="utf-8") as fh:
            out += [{k: r[k] for k in ("dokument_id", "seite", "tabelle", "kennzahl", "jahr", "wert", "einheit", "roh")}
                    for r in csv.DictReader(fh)]
    outp = pathlib.Path(outdir) / "vorbericht_zeitreihen.csv"
    with open(outp, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["dokument_id", "seite", "tabelle", "kennzahl", "jahr", "wert", "einheit", "roh"])
        wr.writeheader()
        wr.writerows(out)
    print(f"{outp}: {len(out)} Werte, {len({(r['seite'], r['kennzahl']) for r in out})} Zeilen")


if __name__ == "__main__":
    main(*sys.argv[1:4])
