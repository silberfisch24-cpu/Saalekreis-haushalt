import sqlite3, sys, random, re, json, collections
sys.path.insert(0, sys.argv[3]); import pymupdf
from zelle import words, NUMRE, num, yc, xc
db = sqlite3.connect(sys.argv[1]); doc = pymupdf.open(sys.argv[2]); random.seed(int(sys.argv[5]) if len(sys.argv) > 5 else 7)
allr = db.execute("select stelle_id,seite,bereich,stellenart,art,jahr,zeilentyp,funktion,besoldung_eg,anzahl,organisation,gruppe from stelle order by stelle_id").fetchall()
# Zeilenidentität: (seite, funktion, eg, zeilentyp, gruppe) – Vorkommen in Reihenfolge
occ = {}; seen = collections.Counter(); keyof = {}
for r in allr:
    if r[4] == 'Soll' and r[5] == 2027:
        k = (r[1], r[7], r[8], r[6]); keyof[r[0]] = (k, seen[k]); seen[k] += 1
    else:
        # zugehörige Soll-2027-Zeile = letzte gesehene mit gleicher Identität
        k = (r[1], r[7], r[8], r[6]); keyof[r[0]] = (k, seen[k]-1)
strata = collections.defaultdict(list)
for r in allr: strata[(r[2], r[4], r[5], r[6])].append(r)
smp = []
for s, lst in strata.items():
    n = max(4, round(160*len(lst)/len(allr))) if s[3] == 'Detail' else 6
    smp += random.sample(lst, min(n, len(lst)))
out = []
def dedup(s):
    if not s: return s
    h = s.split(); n = len(h)
    return ' '.join(h[:n//2]) if n % 2 == 0 and h[:n//2] == h[n//2:] else s
for r in smp:
    sid, p, ber, sa, art, jahr, zt, fn, eg, anz, org, gr = r
    ws = words(doc, p); (k, o) = keyof[sid]
    fn2, eg2 = dedup(fn), dedup(eg)
    if zt == 'Summe':
        cands = [w for w in ws if w[4].lower() == (fn2 or '').split()[0].lower()]
    else:
        egw = [w for w in ws if eg2 and w[4] == eg2.split()[0]]
        first = (fn2 or '').split()[0]
        fw = (fn2 or '').split()
        def region(e):
            return [v for v in ws if v[2] <= e[0]+1 and -11 < yc(v)-yc(e) < 11]
        def matches(e):
            reg = region(e)
            # Zeilenstart der Funktion: erstes Funktionswort auf Höhe der EG oder eine Zeile darüber
            starts = [v for v in reg if v[4] == fw[0] and -11 < yc(v)-yc(e) < 3]
            for st in starts:
                seq = sorted([v for v in reg if yc(v) >= yc(st)-2], key=lambda v: (round(yc(v)), v[0]))
                txt = ' '.join(v[4] for v in seq)
                i = txt.find(fw[0])
                if txt[i:].replace(' ', '').startswith(''.join(fw)): return True
            return False
        cands = [e for e in egw if matches(e)]
    cands.sort(key=lambda w: (round(yc(w)), w[0]))
    if o >= len(cands) or o < 0:
        out.append({'id': sid, 'seite': p, 'r': r, 'ok': False, 'info': f'Anker {o}/{len(cands)}'}); continue
    a = cands[o]
    row = sorted([w for w in ws if NUMRE.match(w[4]) and w[0] > a[2] and abs(yc(w)-yc(a)) < 3.5 and ',' in w[4]], key=lambda w: w[0])
    if ber == 'Nachwuchs': idx = 0 if art == 'Soll' else 1
    else: idx = {('Soll', 2027): 0, ('Soll', 2026): 1, ('Ist-Besetzung', 2026): 2}[(art, jahr)]
    if len(row) <= idx: out.append({'id': sid, 'seite': p, 'r': r, 'ok': False, 'info': f'Zeile {[w[4] for w in row]}'}); continue
    v = num(row[idx][4])
    out.append({'id': sid, 'seite': p, 'r': r, 'ok': abs(v-anz) < 0.0005, 'info': f'Druck {[w[4] for w in row]} Spalte {idx}'})
c = collections.Counter((o['r'][2], o['r'][4], o['r'][5], o['r'][6], o['ok']) for o in out)
for k in sorted(c): print(k, c[k])
print('gesamt', len(out), 'ok', sum(1 for o in out if o['ok']))
for o in out:
    if not o['ok']: print(o)
json.dump(out, open(sys.argv[4], 'w'), ensure_ascii=False, default=str)
