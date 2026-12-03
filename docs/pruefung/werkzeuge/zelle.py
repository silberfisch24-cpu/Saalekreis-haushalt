"""Generischer Zellprüfer (PyMuPDF): findet Anker im Druck, die zugehörige Druckzeile und die Spalte über den Spaltenkopf."""
import pymupdf, re
NUMRE = re.compile(r'^[\-­−]?\d{1,3}(\.\d{3})*(,\d+)?$|^[\-­−]?\d+(,\d+)?$')
def num(s):
    s = s.strip().rstrip('*%€')
    neg = s[:1] in '-­−'
    s = s.lstrip('-­−').replace('.', '').replace(',', '.')
    v = float(s); return -v if neg else v
_cache = {}
def words(doc, p):
    k = (doc.name, p)
    if k not in _cache:
        page = doc[p-1]
        rot = [l['bbox'] for b in page.get_text('dict')['blocks'] for l in b.get('lines', []) if abs(l['dir'][0]-1) > 0.01]
        ins = lambda w, bb: w[0] >= bb[0]-1 and w[2] <= bb[2]+1 and w[1] >= bb[1]-1 and w[3] <= bb[3]+1
        _cache[k] = [w for w in page.get_text('words') if w[4].strip() and not any(ins(w, bb) for bb in rot)]
    return _cache[k]
def yc(w): return (w[1]+w[3])/2
def xc(w): return (w[0]+w[2])/2
def find_anchor(ws, anchor, near_y=None):
    """anchor: Liste von Teilstrings, die in aufeinanderfolgenden Wörtern derselben Zeile vorkommen müssen."""
    hits = []
    for i, w in enumerate(ws):
        if anchor[0] in w[4]:
            ok = True; j = i
            for a in anchor[1:]:
                nxt = [v for v in ws if abs(yc(v)-yc(w)) < 3 and v[0] > ws[j][0] and a in v[4]]
                if not nxt: ok = False; break
                j = ws.index(min(nxt, key=lambda v: v[0]))
            if ok: hits.append(w)
    return hits
def cell(doc, p, anchor, header, xmin=0, row_window=(-4, 30), hdr_pick='above', occurrence=None):
    """Gibt (gefundener Wert | None, Info) zurück. header: Regex für Spaltenkopf-Token."""
    ws = words(doc, p)
    hits = find_anchor(ws, anchor)
    if not hits: return None, 'Anker nicht gefunden'
    if occurrence is not None: hits = hits[occurrence:occurrence+1]
    res = []
    for a in hits:
        ay = yc(a)
        hdrs = [w for w in ws if re.fullmatch(header, w[4])]
        if hdr_pick == 'above': hdrs = [h for h in hdrs if yc(h) < ay - 2]
        if not hdrs: res.append((None, 'Kopf nicht gefunden')); continue
        h = max(hdrs, key=lambda h: yc(h)) if hdr_pick == 'above' else hdrs[0]
        nums = [w for w in ws if NUMRE.match(w[4].rstrip('*')) and w[0] > xmin and row_window[0] <= yc(w)-ay <= row_window[1] and w is not a]
        if not nums: res.append((None, 'keine Zahlen in Zeile')); continue
        # Zeile = nächstgelegene Zahlenzeile (Zahlen auf gleicher Höhe wie Anker bevorzugt)
        rows = sorted({round(yc(w)) for w in nums}, key=lambda y: (abs(y-ay) > 3, y-ay if y >= ay-3 else 99))
        ry = rows[0]
        row = [w for w in nums if abs(yc(w)-ry) < 3]
        hc = xc(h)
        def dist(w): return 0 if w[0]-4 <= hc <= w[2]+4 else min(abs(hc-w[0]), abs(hc-w[2]))
        best = min(row, key=dist)
        if dist(best) > 48: res.append((None, f'kein Wert unter Kopf {h[4]} (Zeile y={ry})')); continue
        res.append((num(best[4]), f'"{best[4]}" unter Kopf "{h[4]}" y={ry:.0f}'))
    return res[0] if len(res) == 1 else (res, 'mehrere Anker')
