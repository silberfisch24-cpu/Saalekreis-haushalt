import sqlite3, sys, random, re, json, collections
sys.path.insert(0, sys.argv[3]); import pymupdf
from zelle import words, NUMRE, num, yc, xc
db = sqlite3.connect(sys.argv[1]); doc = pymupdf.open(sys.argv[2]); random.seed(11)
allr = db.execute("select rowid,seite,produkt_nr,tabelle,spalte,kennzahl,jahr,art,wert,einheit,roh from kennzahl where tabelle in ('Grundzahlen','Kennzahlen')").fetchall()
smp = random.sample(allr, 200)
out = []
for r in smp:
    rid, p, pn, tab, sp, kz, jahr, art, wert, einh, roh = r
    ws = words(doc, p); kw = kz.split()
    # Tabellenkopf (Grundzahlen/Kennzahlen) als Bereichsgrenze
    heads = sorted([w for w in ws if w[4] in ('Grundzahlen', 'Kennzahlen') and w[0] < 120], key=yc)
    top = [h for h in heads if h[4] == tab]
    eh = [w for w in ws if w[4] == 'Einheit']
    ex0 = min(w[0] for w in eh) if eh else 250
    xnum = max(w[2] for w in eh) if eh else 250
    cands = []
    for w in ws:
        if w[4] == kw[0] and w[0] < 150:
            line = sorted([v for v in ws if abs(yc(v)-yc(w)) < 3 and v[0] >= w[0] and v[2] < ex0-1], key=lambda v: v[0])
            txt = ' '.join(v[4] for v in line)
            nxt = sorted([v for v in ws if 3 < yc(v)-yc(w) < 12 and v[2] < ex0-1], key=lambda v: v[0])
            txt2 = txt + ' ' + ' '.join(v[4] for v in nxt)
            if txt2.replace(' ', '').startswith(kz.replace(' ', '')) or txt.replace(' ','').startswith(kz.replace(' ','')):
                # richtige Tabelle: letzter Tabellenkopf oberhalb
                above = [h for h in heads if yc(h) < yc(w)]
                if above and above[-1][4] == tab: cands.append(w)
    if not cands: out.append({'r': r, 'ok': False, 'info': 'Anker fehlt'}); continue
    res = []
    for a in cands:
        row = sorted([w for w in ws if NUMRE.match(w[4]) and w[0] > xnum-20 and abs(yc(w)-yc(a)) < 3.5], key=lambda w: w[0])
        if len(row) < sp: row = sorted([w for w in ws if NUMRE.match(w[4]) and w[0] > xnum-20 and -1 < yc(w)-yc(a) < 14], key=lambda w: (w[0]))
        res.append([w[4] for w in row])
    ok = any(len(rw) >= sp and abs(num(rw[sp-1]) - wert) < 0.005 for rw in res)
    # Jahreskopf über der Spalte prüfen
    out.append({'r': r, 'ok': ok, 'info': str(res)})
c = collections.Counter((o['r'][3], o['ok']) for o in out); print(c)
for o in out:
    if not o['ok']: print(o)
json.dump(out, open(sys.argv[4], 'w'), ensure_ascii=False, default=str)
