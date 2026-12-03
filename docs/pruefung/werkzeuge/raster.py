"""Tabellen mit Linienraster (Anl. 2/3): Zeilen = Bänder zwischen horizontalen Linien, Spalten = Jahresköpfe."""
MODE='linien'
import pymupdf, re, statistics, sys, sqlite3, difflib
sys.path.insert(0, sys.argv[3])
from zelle import words, NUMRE, num, yc, xc
def hlines(pg):
    hs = []
    for dr in pg.get_drawings():
        for it in dr['items']:
            if it[0] == 'l' and abs(it[1].y-it[2].y) < 0.5 and abs(it[1].x-it[2].x) > 150: hs.append(it[1].y)
            elif it[0] == 're' and it[1].height < 1.5 and it[1].width > 150: hs.append(it[1].y0)
    hs = sorted(hs); out = []
    for h in hs:
        if not out or h-out[-1] > 1.5: out.append(h)
    return out
def bands(doc, p, years):
    ws = words(doc, p); pg = doc[p-1]
    hdr = [w for w in ws if w[4] in years]
    # Kopfzeile: die y-Position mit den meisten Jahrestoken
    from collections import Counter
    ycnt = Counter(round(yc(w)) for w in hdr)
    hy = ycnt.most_common(1)[0][0]
    hdr = sorted([w for w in hdr if abs(yc(w)-hy) < 3], key=xc)
    cols = [(w[4], xc(w), w) for w in hdr]
    x_left = min(w[0] for w in hdr) - 25
    hs = [h for h in hlines(pg) if h > hy]
    if MODE == 'zahlzeilen':
        nums = [w for w in ws if NUMRE.match(w[4]) and yc(w) > hy+3 and any(abs(w[2]-c[2][2]) < 25 for c in cols)]
        ys = sorted({round(yc(w)) for w in nums}); rows = []
        for y in ys:
            if rows and y-rows[-1][-1] < 3: rows[-1].append(y)
            else: rows.append([y])
        prev = hy+3; hs = []
        for r in rows: hs.append((prev, max(r)+3)); prev = max(r)+3
        pairs = hs
    else:
        pairs = list(zip(hs, hs[1:]))
    res = []
    for a, b in pairs:
        bw = [w for w in ws if a-1 < yc(w) < b+1]
        nums = [w for w in bw if NUMRE.match(w[4]) and w[0] > x_left - 40]
        vals = {}
        for w in nums:
            c = min(cols, key=lambda c: abs(w[2]-(c[2][2]+0)))  # rechte Kante unter rechter Kopfkante
            d = abs(w[2]-c[2][2])
            if d > 25: continue
            vals[c[0]] = num(w[4])
        text = ' '.join(w[4] for w in sorted(bw, key=lambda w: (round(yc(w)), w[0])) if w[2] < x_left)
        res.append({'y0': a, 'y1': b, 'text': text, 'vals': vals})
    return res, [c[0] for c in cols]
if __name__ == '__main__':
    db = sqlite3.connect(sys.argv[1]); doc = pymupdf.open(sys.argv[2])
    years = ('2026', '2027', '2028', '2029', '2030')
    pages = range(int(sys.argv[4]), int(sys.argv[5])+1)
    MODE = sys.argv[6] if len(sys.argv) > 6 else 'linien'
    tot = {'pdf': 0, 'db': 0, 'ok': 0, 'keyfehler': 0, 'wertfehler': 0}
    for p in pages:
        bs, cols = bands(doc, p, years)
        bs = [b for b in bs if len(b['vals']) == 5]
        dbr = db.execute("select zeile_id,produkt_nr,sachkonto,massnahme_nr,zeilentyp,bezeichnung,kontext from anlage_zeile where seite=? and anlage in ('Anl2_Erhaltung','Anl3_Investitionen') order by zeile_id", (p,)).fetchall()
        dbv = []
        for r in dbr:
            v = dict(db.execute("select jahr,betrag_eur from wert where anlage_zeile_id=?", (r[0],)).fetchall())
            dbv.append(tuple(round(v.get(int(y), float('nan'))/1000, 3) if int(y) in v else None for y in years))
        pv = [tuple(b['vals'].get(y) for y in years) for b in bs]
        cur = getattr(sys.modules[__name__], 'CUR', None); curs = []
        for b in bs:
            m = re.findall(r'(?<!\d)(\d\d\.\d{4,5})(?!\d)', b['text'].replace(' ', ' '))
            if m: cur = m[-1]
            curs.append(cur)
        sys.modules[__name__].CUR = cur
        sm = difflib.SequenceMatcher(a=pv, b=dbv, autojunk=False)
        tot['pdf'] += len(pv); tot['db'] += len(dbv)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    r = dbr[j]; t = bs[i]['text'].replace(' ', '')
                    keys = [k for k in (r[2],) if k]
                    miss = [k for k in keys if k not in t]
                    if r[3] and r[3] != curs[i]: miss.append(f'Maßnahme DB {r[3]} ≠ Druck {curs[i]}')
                    if r[3]: keys.append(r[3])
                    if miss or not keys:
                        tot['keyfehler'] += 1
                        print(f'S.{p} SCHLÜSSEL: PDF-Zeile "{bs[i]["text"][:70]}" {pv[i]} ↔ DB zeile_id {r[0]} sk={r[2]} mn={r[3]} fehlt im Druck: {miss or "keine Schlüssel"}')
                    else: tot['ok'] += 1
            else:
                tot['wertfehler'] += 1
                print(f'S.{p} {tag}: PDF {[ (bs[i]["text"][:40], pv[i]) for i in range(i1,i2)]} | DB {[(dbr[j][0], dbr[j][3], dbv[j]) for j in range(j1,j2)]}')
    print(tot)
