"""Vollabgleich DB (wert, Ergebnis-/Finanzplan, Teil I) gegen eigene Re-Extraktion."""
import sqlite3, sys, collections, json, re
sys.path.insert(0, sys.argv[3])
import pymupdf
from plaene_extract import page_rows
db = sqlite3.connect(sys.argv[1]); doc = pymupdf.open(sys.argv[2])
rows = db.execute("""select wert_id,seite,ebene,schluessel,sachkonto,plan,bereich,zeile_nr,position,jahr,art,betrag_eur
  from wert where dokument_id='HH2027_T1' and plan in ('Ergebnisplan','Finanzplan','VE') and ebene in ('gesamt','budget','produkt','konto')""").fetchall()
bypage = collections.defaultdict(list)
for r in rows: bypage[r[1]].append(r)
def norm(s): return re.sub(r'[^a-zäöüß0-9]', '', (s or '').lower().replace('­',''))
stats = collections.Counter(); fehler = []; fehlend_db = []
ARTOK = {2025: 'Ergebnis', 2026: 'Ansatz', 2027: 'Ansatz', 2028: 'Finanzplanung', 2029: 'Finanzplanung', 2030: 'Finanzplanung'}
for p in sorted(bypage):
    cols, prow = page_rows(doc[p-1])
    if cols is None: fehler.append((p, 'Seite ohne Tabellenkopf', len(bypage[p]))); continue
    used = set()
    # DB-Zeilen nach (key) gruppieren, Reihenfolge nach wert_id
    groups = collections.OrderedDict()
    for r in sorted(bypage[p]):
        k = ('konto', r[4]) if r[2] == 'konto' else ('zeile', r[7])
        gk = (k, r[5], r[6], r[8])
        groups.setdefault(gk, []).append(r)
    for (k, plan, bereich, pos), rs in groups.items():
        cands = [i for i, x in enumerate(prow) if x['key'] == k and (i not in used or plan == 'VE')]
        if len(cands) > 1:
            c2 = [i for i in cands if norm(pos)[:30] in norm(prow[i]['label'])]
            cands = c2 or cands
        if not cands:
            for r in rs: fehler.append((p, 'Zeile nicht gefunden', r)); stats['nicht_gefunden'] += 1
            continue
        i = cands[-1] if plan == 'VE' else cands[0]; used.add(i); pr = prow[i]
        for r in rs:
            ve = plan == 'VE'
            key = (r[9], ve) if not ve or r[10] == 'Ansatz' else None
            if key is None: stats['VE-Fälligkeit (nicht in Teilplan)'] += 1; continue
            if key not in pr['vals']:
                fehler.append((p, 'Spalte fehlt', r)); stats['spalte_fehlt'] += 1; continue
            v = pr['vals'][key]
            if abs(v - r[11]) > 0.005: fehler.append((p, f'WERT pdf={v}', r)); stats['abweichung'] += 1
            else: stats['ok'] += 1
            if not ve and ARTOK.get(r[9]) != r[10]: fehler.append((p, 'art/jahr', r)); stats['art'] += 1
    for i, x in enumerate(prow):
        if i not in used and x['key'] and any(x['vals'].values()):
            fehlend_db.append((p, x['key'], x['label'][:60], x['vals']))
print(dict(stats)); print('Fehler', len(fehler))
for f in fehler[:60]: print(f)
print('PDF-Zeilen mit Werten ≠0 ohne DB-Gegenstück:', len(fehlend_db))
for f in fehlend_db[:40]: print(f)
json.dump({'stats': stats, 'fehler': fehler, 'fehlend_db': [(a, list(b), c, {str(k): v for k, v in d.items()}) for a, b, c, d in fehlend_db]}, open(sys.argv[4], 'w'), ensure_ascii=False, default=str)
