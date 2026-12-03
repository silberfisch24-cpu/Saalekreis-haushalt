"""Unabhängige Re-Extraktion der Ergebnis-/Finanzplantabellen aus Teil I mit PyMuPDF (Wortkoordinaten).
Spaltenzuordnung über Koordinaten der Jahresköpfe, nicht über Textreihenfolge."""
import pymupdf, re, sys, json, statistics
NUM = re.compile(r'^[\-­‐‑−]?\d{1,3}(\.\d{3})*(,\d{2})?$')
def num(s):
    neg = s[0] in '-­‐‑−'
    s = s.lstrip('-­‐‑−').replace('.', '').replace(',', '.')
    v = float(s); return -v if neg else v

def page_rows(page):
    words = page.get_text('words')
    rot = [l['bbox'] for b in page.get_text('dict')['blocks'] for l in b.get('lines', []) if abs(l['dir'][0]-1) > 0.01]
    inside = lambda w, bb: w[0] >= bb[0]-1 and w[2] <= bb[2]+1 and w[1] >= bb[1]-1 and w[3] <= bb[3]+1
    words = [w for w in words if w[4].strip() and not any(inside(w, bb) for bb in rot)]
    # Kopfjahre
    hdr = [w for w in words if re.fullmatch(r'\(?20\d\d\)?', w[4].strip()) and w[1] < 175]
    y25 = [w[1] for w in hdr if w[4] == '2025']
    if y25: hdr = [w for w in hdr if abs(w[1]-y25[0]) < 3 or w[4].startswith('(') or w[4] in ('2028','2029','2030')]
    if not hdr: return None, []
    cols = []
    for w in sorted(hdr, key=lambda w: (w[0]+w[2])/2):
        c = (w[0]+w[2])/2; y = int(w[4].strip('()'))
        if cols and abs(cols[-1]['c']-c) < 15: continue
        cols.append({'c': c, 'jahr': y})
    if len(cols) < 6: return None, []
    # VE-Spalte: doppelte Jahreszahl ganz rechts
    seen = set()
    for c in cols:
        c['ve'] = c['jahr'] in seen; seen.add(c['jahr'])
    data_top = max(w[3] for w in hdr) + 2
    # Daten-Kopfzeile '1 2 3 4 5 6'
    nums = [w for w in words if w[1] > data_top and NUM.match(w[4]) and w[0] > 150]
    # Kopf-Ziffernzeile 1..6 entfernen (einstellige Ziffern im Kopfbereich)
    digit_row = [w for w in words if w[4] in '123456' and w[1] < 180 and w[0] > 190]
    if digit_row: data_top = max(data_top, max(w[3] for w in digit_row) + 1)
    nums = [w for w in nums if w[1] > data_top]
    # Spaltenzuordnung über rechte Kante
    offs = []
    for w in nums:
        best = min(cols, key=lambda c: abs(w[2]-(c['c']+25)))
        offs.append(w[2]-best['c'])
    off = statistics.median(offs) if offs else 25
    # Zeilen = numerische Token nach y gruppiert
    nums.sort(key=lambda w: (round(w[1]), w[0]))
    rows = []
    for w in nums:
        yc = (w[1]+w[3])/2
        best0 = min(abs(w[2]-(c['c']+off)) for c in cols)
        if best0 > 12: continue
        if rows and abs(rows[-1]['y']-yc) < 3: r = rows[-1]
        else: r = {'y': yc, 'vals': {}, 'err': []}; rows.append(r)
        best = min(range(len(cols)), key=lambda i: abs(w[2]-(cols[i]['c']+off)))
        d = abs(w[2]-(cols[best]['c']+off))
        if d > 12:
            r.setdefault('ignoriert', []).append(w[4]); continue
        key = (cols[best]['jahr'], cols[best]['ve'])
        if key in r['vals']: r['err'].append(f'Doppelt in Spalte {key}: {w[4]}')
        r['vals'][key] = num(w[4])
    # Labels
    left = [w for w in words if w[1] > data_top and w[2] < min(c['c'] for c in cols) - 30]
    lines = {}
    for w in left:
        yc = round((w[1]+w[3])/2)
        k = next((k for k in lines if abs(k-yc) < 3), yc)
        lines.setdefault(k, []).append(w)
    lines = sorted((y, sorted(ws, key=lambda w: w[0])) for y, ws in lines.items())
    prev = data_top
    for r in rows:
        region = [(y, ws) for y, ws in lines if prev < y <= r['y']+3]
        lab = ' '.join(' '.join(w[4] for w in ws) for y, ws in region)
        key = None
        for y, ws in reversed(region):
            t = ws[0][4]
            if re.fullmatch(r'\d{6}', t) and ws[0][0] < 80: key = ('konto', t); break
            if re.fullmatch(r'\d{1,2}', t) and ws[0][0] < 70: key = ('zeile', int(t)); break
        r['key'] = key; r['label'] = lab; prev = r['y']+3
    return cols, rows

if __name__ == '__main__':
    d = pymupdf.open(sys.argv[1])
    for p in map(int, sys.argv[2:]):
        cols, rows = page_rows(d[p-1])
        print('Seite', p, [(c['jahr'], c['ve'], round(c['c'])) for c in cols or []])
        for r in rows: print(' ', r['key'], r['label'][:50], {f'{k[0]}{"VE" if k[1] else ""}': v for k, v in r['vals'].items()}, r['err'] or '')
