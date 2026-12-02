"""Zerlegt die Vorbericht-Texte in Abschnitte (Trenner: '➢' und römische Hauptkapitel).
Aufruf: python3 -I sections.py <rawdir> <out.jsonl>
Jeder Abschnitt: quelle, planjahr, idx, titel, zeichen_von, text
"""
import re, sys, json, pathlib

raw, out = pathlib.Path(sys.argv[1]), sys.argv[2]
SPLIT = re.compile(r"(➢ |(?<=\s)(?:I|II|III|IV|V|VI|VII|VIII|IX|X)\. (?=[A-ZÄÖÜ]))")
with open(out, "w") as fh:
    for f in sorted(raw.glob("*.txt")):
        t = re.sub(r"\s+", " ", f.read_text())
        start = t.find("Vorbericht zum Haushaltsplan des Landkreises")
        if start < 0:
            start = t.find("Vorbericht", 2000)
        body = t[start:]
        cuts = [m.start() for m in SPLIT.finditer(body)] + [len(body)]
        prev = 0
        for i, c in enumerate(cuts):
            seg = body[prev:c].strip()
            if len(seg) > 40:
                titel = re.sub(r"^(➢ )", "", seg)[:90]
                fh.write(json.dumps(dict(quelle=f.stem, planjahr=f.stem[:4], idx=i,
                                         titel=titel, zeichen_von=start + prev, text=seg),
                                    ensure_ascii=False) + "\n")
            prev = c
print("ok")
