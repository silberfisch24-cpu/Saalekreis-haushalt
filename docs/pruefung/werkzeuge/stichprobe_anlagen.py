import sqlite3, sys, random, re, json
sys.path.insert(0, sys.argv[3]); import pymupdf
from zelle import cell
db = sqlite3.connect(sys.argv[1]); doc = pymupdf.open(sys.argv[2])
random.seed(20261203)
rows = db.execute("""select w.wert_id,a.anlage,a.seite,a.bezeichnung,a.kontext,a.produkt_nr,a.sachkonto,a.massnahme_nr,w.jahr,w.art,w.betrag_eur,w.hinweis,a.zeile_id
 from wert w join anlage_zeile a on a.zeile_id=w.anlage_zeile_id""").fetchall()
by = {}
for r in rows: by.setdefault(r[1], []).append(r)
N = {'Anl1_Zuschuesse': 45, 'Anl2_Erhaltung': 45, 'Anl3_Investitionen': 45, 'Anl4_BeweglichesAV': 40, 'VE_Uebersicht': 59, 'Fraktionen': 15, 'Ruecklagen': 12, 'Verbindlichkeiten': 25}
FAK = {'Anl2_Erhaltung': 1000, 'Anl3_Investitionen': 1000, 'Ruecklagen': 1000}
out = []
for an, lst in by.items():
    smp = random.sample(lst, min(N.get(an, 30), len(lst)))
    for r in smp:
        wid, _, p, bez, ktx, pn, sk, mn, jahr, art, betrag, hinweis, zid = r
        druck = re.search(r'Druckbild (.*)$', hinweis or '')
        anchor = None
        bezw = (bez or '').split()
        if an == 'VE_Uebersicht': anchor = [mn + ':'] if mn else bezw[:2]
        elif an in ('Anl2_Erhaltung',) and mn: anchor = [f'{pn}-{sk}-{mn}' if pn else f'{sk}-{mn}'] if sk else [mn]
        elif an == 'Anl1_Zuschuesse' and mn: anchor = [mn]
        elif an == 'Anl3_Investitionen':
            anchor = bezw[:2] if bezw else [mn]
        elif an == 'Anl4_BeweglichesAV': anchor = bezw[:2] if bezw else [sk]
        else: anchor = bezw[:2] if bezw else [sk or mn]
        hdr = {'VE_Uebersicht': rf'\({jahr}\)'}.get(an, rf'\(?{jahr}\)?')
        val, info = cell(doc, p, anchor, hdr, hdr_pick='above')
        exp = betrag / FAK.get(an, 1)
        if isinstance(val, list):
            vals = [v for v, i in val]
            ok = any(v is not None and abs(v-exp) < 0.006 for v in vals); info = f'mehrdeutig {val}'
        else: ok = val is not None and abs(val-exp) < 0.006
        if not ok and val is None and exp == 0 and an in ('VE_Uebersicht',): ok = 'leer=0'
        out.append({'id': wid, 'anlage': an, 'seite': p, 'anker': anchor, 'jahr': jahr, 'art': art, 'db': betrag, 'erwartet_druck': exp, 'pdf': val if not isinstance(val, list) else str(val), 'info': info, 'ok': ok})
import collections
c = collections.Counter((o['anlage'], bool(o['ok'])) for o in out); print(sorted(c.items()))
for o in out:
    if not o['ok']: print(o)
json.dump(out, open(sys.argv[4], 'w'), ensure_ascii=False, indent=0)
