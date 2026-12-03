"""Gemeinsame Hilfsfunktionen für die PDF-Extraktion (Haushaltspläne Saalekreis, SASKIA-Druckformat).

- Wortlisten je Seite mit pdfplumber, zwischengespeichert in .cache/ (nicht versioniert)
- Zahlen im deutschen Format, Soft-Hyphen (U+00AD) als Minus
- Zeilenbildung aus Wortkoordinaten

Die Funktionen sind jahresunabhängig gehalten (Spalten werden aus dem Seitenkopf erkannt),
damit dieselben Parser später auf die Pläne 2024–2026 angewendet werden können.
"""
import gzip, hashlib, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"

NUM_RE = re.compile(r"^-?\d{1,3}(?:\.\d{3})*(?:,\d+)?$")


def norm(s: str) -> str:
    """Soft-Hyphen und typografische Striche vereinheitlichen."""
    return (s.replace("­", "-").replace("–", "-").replace("−", "-")
             .replace(" ", " "))


def is_num(s: str) -> bool:
    return bool(NUM_RE.match(norm(s)))


def to_num(s: str) -> float:
    s = norm(s)
    return float(s.replace(".", "").replace(",", "."))


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def words(pdf_path, x_tolerance=1.5, y_tolerance=2):
    """Liste je Seite: [[text, x0, x1, top, bottom], ...] (Text normalisiert). Mit Cache."""
    pdf_path = pathlib.Path(pdf_path)
    CACHE.mkdir(exist_ok=True)
    cf = CACHE / f"{pdf_path.stem}.{sha256(pdf_path)[:12]}.words.json.gz"
    if cf.exists():
        return json.load(gzip.open(cf, "rt"))
    import pdfplumber
    out = []
    with pdfplumber.open(pdf_path) as pdf:
        for p in pdf.pages:
            ws = p.extract_words(keep_blank_chars=False, x_tolerance=x_tolerance, y_tolerance=y_tolerance)
            out.append([[norm(w["text"]), round(w["x0"], 1), round(w["x1"], 1),
                         round(w["top"], 1), round(w["bottom"], 1)] for w in ws])
    json.dump(out, gzip.open(cf, "wt"))
    return out


def page_texts(pdf_path):
    """Seitentexte (pdfplumber, layout-frei) mit Cache; Liste von Strings, Index 0 = Seite 1."""
    pdf_path = pathlib.Path(pdf_path)
    CACHE.mkdir(exist_ok=True)
    cf = CACHE / f"{pdf_path.stem}.{sha256(pdf_path)[:12]}.text.json.gz"
    if cf.exists():
        return json.load(gzip.open(cf, "rt"))
    import pdfplumber
    out = []
    with pdfplumber.open(pdf_path) as pdf:
        for p in pdf.pages:
            out.append(norm(p.extract_text() or ""))
    json.dump(out, gzip.open(cf, "wt"))
    return out


def lines(ws, tol=2.5):
    """Wörter zu Zeilen gruppieren (nach top), jede Zeile nach x0 sortiert."""
    rows = []
    # senkrecht gedruckte Fußzeile (Reportpfad, Datum) verwerfen
    ws = [w for w in ws if (w[4] - w[3]) <= 20 and not (len(w[0]) >= 3 and (w[4] - w[3]) > 1.5 * (w[2] - w[1]))]
    for w in sorted(ws, key=lambda w: (w[3], w[1])):
        if rows and abs(rows[-1][0] - w[3]) <= tol:
            rows[-1][1].append(w)
        else:
            rows.append([w[3], [w]])
    return [(top, sorted(r, key=lambda w: w[1])) for top, r in rows]


def line_text(ws):
    return " ".join(w[0] for w in ws)
