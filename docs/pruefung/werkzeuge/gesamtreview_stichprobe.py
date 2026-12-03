"""Gesamtreview P (03.12.2026): Zufallsstichprobe DB-Werte gegen den PDF-Seitentext (zweites Werkzeug pdftotext).

Zieht n Werte (betrag ≠ 0) aus `wert` der HH-2027-Dokumente und prüft, ob der Betrag in einer der gedruckten
Schreibweisen (EUR mit/ohne Cent, TEUR mit einer Stelle) auf der belegten Seite steht.

Aufruf (Repo-Root): python3 -I docs/pruefung/werkzeuge/gesamtreview_stichprobe.py [n] [seed]
"""
import random
import sqlite3
import subprocess
import sys

n = int(sys.argv[1]) if len(sys.argv) > 1 else 80
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261203
random.seed(seed)
con = sqlite3.connect("db/haushalt.sqlite")
docs = dict(con.execute("SELECT dokument_id, datei FROM dokument"))
rows = con.execute("SELECT dokument_id, seite, ebene, schluessel, plan, position, jahr, art, betrag_eur FROM wert "
                   "WHERE dokument_id LIKE 'HH2027%' AND betrag_eur <> 0").fetchall()
cache = {}


def seitentext(dok, s):
    if (dok, s) not in cache:
        cache[(dok, s)] = subprocess.run(["pdftotext", "-f", str(s), "-l", str(s), docs[dok], "-"],
                                         capture_output=True, text=True).stdout.replace(" ", "")
    return cache[(dok, s)]


def de(x, nd):
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formen(v):
    return {de(abs(v), 2), de(abs(v), 0), de(abs(v), 1), de(abs(v) / 1000, 1)}


fehl = 0
for r in random.sample(rows, n):
    if not any(f in seitentext(r[0], r[1]) for f in formen(r[-1])):
        fehl += 1
        print("NICHT GEFUNDEN", r)
print(f"geprüft {n}, nicht gefunden {fehl} (Seed {seed})")
sys.exit(1 if fehl else 0)
