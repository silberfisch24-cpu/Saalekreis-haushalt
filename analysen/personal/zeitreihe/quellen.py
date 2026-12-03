"""Seitentexte der Haushaltsdokumente für T4: aus den T2-Datenbanken (2026, 2027) oder direkt aus den PDFs (2024, 2025, JA).

PDF-Texte werden mit pdfplumber gelesen und im Temp-Verzeichnis zwischengespeichert (nicht im Repo).
dokument_id-Konvention wie T2: HH<Jahr>_<Teil>; JA<Jahr> = Jahresabschluss. Seitenzahl = PDF-Seite
(bei Haushaltsplänen identisch mit der gedruckten Seitenzahl, bei den JA nicht – dort zusätzlich gedruckte Seite angeben).
"""
import json, os, sqlite3, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CACHE = Path(tempfile.gettempdir()) / "t4_pdfcache"

DOKUMENTE = {
    "HH2027_T1": ("db", ROOT / "db/haushalt.sqlite"),
    "HH2026_T1": ("db", ROOT / "db/haushalt_2026.sqlite"),
    "HH2026_NT1": ("db", ROOT / "db/haushalt_2026.sqlite"),
    "HH2025_T1": ("pdf", ROOT / "raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf"),
    "HH2025_NT1": ("pdf", ROOT / "raw/pdf/2025_NT1_HH-Plan_Lesefassung.pdf"),
    "HH2024_KF": ("pdf", ROOT / "raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf"),
    "JA2023": ("pdf", ROOT / "raw/pdf/2023_JA_Jahresabschluss.pdf"),
    "JA2024": ("pdf", ROOT / "raw/pdf/2024_JA_Jahresabschluss.pdf"),
}


def seiten(dok, von=1, bis=9999):
    """Liefert [(seite, text)] für den Seitenbereich."""
    art, pfad = DOKUMENTE[dok]
    if art == "db":
        con = sqlite3.connect(pfad)
        return list(con.execute(
            "select seite, text from seite where dokument_id=? and seite between ? and ? order by seite", (dok, von, bis)))
    CACHE.mkdir(exist_ok=True)
    out = []
    pdf = None
    try:
        for s in range(von, bis + 1):
            f = CACHE / f"{dok}_{s:04d}.json"
            if f.exists():
                out.append((s, json.loads(f.read_text())))
                continue
            if pdf is None:
                import pdfplumber
                pdf = pdfplumber.open(pfad)
            if s > len(pdf.pages):
                break
            t = pdf.pages[s - 1].extract_text() or ""
            f.write_text(json.dumps(t))
            out.append((s, t))
    finally:
        if pdf is not None:
            pdf.close()
    return out


def seite(dok, s):
    r = seiten(dok, s, s)
    return r[0][1] if r else ""
