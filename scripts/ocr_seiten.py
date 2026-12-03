"""OCR für Seiten ohne Textebene (reine Scans) → JSONL {seite, text, verfahren}.

Nutzt pdftoppm (300 dpi, Graustufen) und tesseract (Sprache deu, --psm 6). Seiten mit vorhandener Textebene
(> 50 Zeichen via pdfplumber) werden übersprungen, außer --alle ist gesetzt.
OCR-Text ist eine Hilfsfassung: Zahlen daraus werden NICHT automatisch in die Faktentabellen übernommen.

Aufruf: python3 -I scripts/ocr_seiten.py <pdf> <out.jsonl> [--alle]
"""
import json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import page_texts


def main(pdf, out, alle=False):
    texts = page_texts(pdf)
    done = {}
    outp = pathlib.Path(out)
    if outp.exists():
        for line in outp.open():
            r = json.loads(line)
            done[r["seite"]] = r
    with tempfile.TemporaryDirectory() as td, outp.open("a") as fh:
        for i, t in enumerate(texts, 1):
            if i in done or (len(t.strip()) > 50 and not alle):
                continue
            img = pathlib.Path(td) / f"p{i}"
            subprocess.run(["pdftoppm", "-r", "300", "-gray", "-f", str(i), "-l", str(i), "-png", pdf, str(img)],
                           check=True)
            png = next(pathlib.Path(td).glob(f"p{i}*.png"))
            r = subprocess.run(["tesseract", str(png), "-", "-l", "deu", "--psm", "6"], capture_output=True, text=True)
            png.unlink()
            fh.write(json.dumps(dict(seite=i, text=r.stdout, verfahren="tesseract deu psm6 300dpi"),
                                ensure_ascii=False) + "\n")
            fh.flush()
            print(i, len(r.stdout), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--alle" in sys.argv)
