"""Personalaufwand (Zeile 10) und Sachkonto 502100 je Produkt aus den Teilergebnisplänen HH 2025 (HH2025_T1, PDF).

Spalten im Plan 2025: Ergebnis 2023, Ansatz 2024, Ansatz 2025, Finanzplanung 2026–2028.
Ausgabe: ergebnis/personalaufwand_hh2025.csv. Aufruf aus dem Repo-Root:
python3 -I analysen/personal/zeitreihe/personalaufwand_2025.py
"""
import csv, re, sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
from quellen import seiten  # noqa: E402

NUM = r"(-?\d{1,3}(?:\.\d{3})*(?:,\d\d)?)"
SECHS = re.compile(r"^" + r"\s+".join([NUM] * 6) + r"\s*$")
PROD = re.compile(r"Produkt\s+\d\d\W+(\d{5})\s+\S*\s*(.*)")
JAHRE = [(2023, "Ergebnis"), (2024, "Ansatz"), (2025, "Ansatz"), (2026, "Finanzplanung"), (2027, "Finanzplanung"), (2028, "Finanzplanung")]


def z(s):
    return float(s.replace(".", "").replace(",", "."))


def main():
    rows, gesehen = [], set()
    alle = dict(seiten("HH2025_T1", 280, 779))
    for seite, text in sorted(alle.items()):
        if "Teilergebnisplan" not in text:
            continue
        m = PROD.search(text)
        if not m:
            continue
        p = m.group(1)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip().startswith("10 Personalaufwendungen") and p not in gesehen:
                werte = None
                rest = line.strip()[len("10 Personalaufwendungen"):].strip()
                if SECHS.match(rest):
                    werte = SECHS.match(rest).groups()
                elif i + 1 < len(lines) and SECHS.match(lines[i + 1].strip()):
                    werte = SECHS.match(lines[i + 1].strip()).groups()
                if werte is None:
                    raise SystemExit(f"Zeile 10 nicht lesbar: {p} S. {seite}")
                k = [0.0] * 6
                # Kontenzeilen bis Zeile 11; reicht die Liste auf die Folgeseite (z. B. 36111, S. 641/642), dort weiterlesen
                folge = alle.get(seite + 1, "").splitlines()
                for l2 in lines[i + 1:] + folge:
                    if re.match(r"\s*11 \+", l2):
                        break
                    m2 = re.match(r"\s*502100\b.*?" + r"\s+".join([NUM] * 6) + r"\s*$", l2)
                    if m2:
                        k = [z(x) for x in m2.groups()]
                gesehen.add(p)
                r = {"produkt_nr": p, "bezeichnung": m.group(2).strip(), "dokument_id": "HH2025_T1", "seite": seite}
                for (j, art), w, kk in zip(JAHRE, werte, k):
                    r[f"pa_{j}_{art.lower()}"] = z(w)
                    r[f"k502100_{j}_{art.lower()}"] = kk
                rows.append(r)
    with open(HIER / "ergebnis/personalaufwand_hh2025.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader(); w.writerows(rows)
    print(len(rows), "Produkte; Σ Ansatz 2025", round(sum(r["pa_2025_ansatz"] for r in rows)),
          "Σ Ansatz 2024", round(sum(r["pa_2024_ansatz"] for r in rows)), "Σ Ergebnis 2023", round(sum(r["pa_2023_ergebnis"] for r in rows), 2))


if __name__ == "__main__":
    main()
