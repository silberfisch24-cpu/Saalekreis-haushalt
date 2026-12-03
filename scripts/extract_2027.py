"""Führt alle Extraktoren für den Haushalt 2027 (BV 062/2026) aus → data/hh2027/*.csv|jsonl.

Aufruf (Repo-Root): python3 -I scripts/extract_2027.py
Danach: python3 -I scripts/build_db.py  (lädt DB und schreibt Prüfergebnisse in Tabelle pruefung)
        python3 -I tests/test_plausibilitaet.py   python3 -I tests/stichprobe.py   python3 -I scripts/bericht_quellseiten.py
OCR (langsam, optional): python3 -I scripts/ocr_seiten.py <pdf> data/hh2027/ocr/<datei>.jsonl
"""
import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PDF = ROOT / "raw" / "pdf"
OUT = ROOT / "data" / "hh2027"
T1 = PDF / "2027_Beschluss_HH-Plan_Teil-I.pdf"


def run(*args):
    print("»", " ".join(str(a) for a in args[1:]), flush=True)
    subprocess.run([sys.executable, "-I", *map(str, args)], check=True, cwd=ROOT)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    S = ROOT / "scripts"
    run(S / "extract_plaene.py", T1, "HH2027_T1", OUT / "plaene.csv")
    run(S / "extract_produkte.py", T1, "HH2027_T1", OUT)
    run(S / "extract_stellenplan.py", T1, "HH2027_T1", OUT / "stellenplan.csv")
    run(S / "extract_anlagen.py", T1, "HH2027_T1", OUT)
    run(S / "extract_aemter.py", T1, "HH2027_T1", OUT / "produkte.csv", OUT)
    run(S / "extract_vorbericht.py", T1, "HH2027_T1", OUT)
    run(S / "extract_bv_anlagen.py", PDF / "2027_Beschluss_Anl2_Aenderungen-zum-Entwurf.pdf", "HH2027_ANL2",
        PDF / "2027_Beschluss_Anl3-Anh2_Saldo-lfd-Verwaltungstaetigkeit.pdf", "HH2027_ANL3_ANH2", OUT)
