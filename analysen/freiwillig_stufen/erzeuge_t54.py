#!/usr/bin/env python3
"""T54: freiwillige Leistungen 2028-2032 schrittweise senken (Zuschüsse an Dritte, Sachmittel eigener Kultureinrichtungen).
Liest DB, D05-*.json und t19_abschluss.json; schreibt out/. Aufruf aus dem Repo-Root:
python3 -I analysen/freiwillig_stufen/erzeuge_t54.py"""
import csv, json, os, re, sqlite3
HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HIER))
os.chdir(ROOT)
OUT = os.path.join(HIER, 'out')
DB = sqlite3.connect('file:db/haushalt.sqlite?mode=ro', uri=True)
JAHRE = range(2028, 2033)
PREIS = 1.035                      # Preisfortschreibung des Modells (Regel B5)
KUERZ, STUFE = 0.25, 0.05
# Faktor 2025 -> 2032 aus dem Kapitel TH 05, damit der Best-Case-Rest genau dieselbe Fortschreibung abzieht
FAKTOR_2032 = float(re.search(r'^FORTSCHREIBUNG = ([\d.]+)', open('gesamtanalyse/werkzeuge/erzeuge_steckbrief_daten.py', encoding='utf-8').read(), re.M).group(1))

def konten(p):
    q = """select sachkonto, zeile_nr, jahr, betrag_eur, seite from wert where produkt_nr=? and dokument_id='HH2027_T1'
           and plan='Ergebnisplan' and ebene='konto' and massnahme_nr is null and anlage_zeile_id is null
           and ((jahr=2025 and art like 'E%') or (jahr=2027 and art like 'A%'))"""
    d = {}
    for k, z, j, b, s in DB.execute(q, (p,)):
        e = d.setdefault(k, {'z': z, 2025: 0.0, 2027: 0.0, 's': s}); e[j] += b
    return d

def zeile(p, z, j):
    r = DB.execute("""select betrag_eur from wert where produkt_nr=? and dokument_id='HH2027_T1' and plan='Ergebnisplan'
        and ebene='produkt' and zeile_nr=? and jahr=?""", (p, z, j)).fetchall()
    assert len(r) == 1, (p, z, j, r)
    return r[0][0]

# --- A Zuschuesse an Dritte: (Label, Gemeinde, Produkt, Konto, Zeile der Anlage 1 oder None = Konto, erstes Jahr)
A = [
 ('Goethe-Theater und Kuranlagen GmbH', 'Bad Lauchstädt', '28121', '531703', None, 2030),
 ('Museum Petersberg, Förderverein', 'Petersberg', '28121', '531801', None, 2028),
 ('Sportvereine, Kreissportbund', 'kreisweit', '42111', '531800', None, 2028),
 ('Suchtprävention', 'kreisweit', '41431', 'Anl1', '41431.531701/531801 Suchtpräventionskraft', 2028),
 ('Denkmalpflege', 'kreisweit', '52311', '531800', None, 2028),
 ('Hilfsorganisationen, Notfallseelsorge', 'kreisweit', '12811', '531800', None, 2028),
 ('Gesundheitsförderung', 'kreisweit', '41411', '531800', None, 2028),
 ('Kulturvereine', 'kreisweit', '28121', '531800', None, 2028),
 ('Kultur in Gemeinden', 'kreisweit', '28121', '531200', None, 2028),
 ('Naturparke', 'kreisweit', '55411', '531800', None, 2028),
 ('Schleuse Bad Dürrenberg, GESA', 'Bad Dürrenberg', '55211', '531703', None, 2028),
 ('Kreisfeuerwehrverband', 'kreisweit', '12621', '531800', None, 2028),
 ('Gründungsberatung mitz GmbH', 'Merseburg', '57111', '531800', None, 2028),
 ('Planetarium, Leseförderung', 'Merseburg/kreisweit', '24321', '531200+531800', None, 2028),
 ('Himmelswege', 'kreisweit', '57511', '531703', None, 2028)]
zus = []
for lab, gem, p, k, zl, start in A:
    if zl:
        q = DB.execute("""select w.jahr, w.betrag_eur, a.seite from wert w join anlage_zeile a on a.zeile_id=w.anlage_zeile_id
            where a.dokument_id='HH2027_T1' and a.anlage='Anl1_Zuschuesse' and a.bezeichnung=? and w.jahr in (2025, 2027)""", (zl,)).fetchall()
        assert len(q) == 2, q
        d = {k: {**{j: b for j, b, _ in q}, 's': q[0][2]}}; ks = [k]
    else:
        d = konten(p); ks = k.split('+')
    b, pl = (sum(d[x][j] for x in ks) for j in (2025, 2027)); s = min(d[x]['s'] for x in ks)
    r = {'posten': lab, 'gemeinde': gem, 'produkt': p, 'konten': '+'.join(ks), 'seite': s, 'ist_2025': b, 'plan_2027': pl, 'ab': start}
    for j in JAHRE:
        a = STUFE * (j - 2027)
        r[f'w1_{j}'] = b * STUFE * max(0, j - start + 1)               # Weg 1: jeder startet mit 5 %
        r[f'w2_{j}'] = b * a if j >= start else 0.0                    # Weg 2: spaeter Startende holen auf
        r[f'heute_{j}'] = b * PREIS ** (j - 2025) - (b - r[f'w2_{j}']) # gegen steigende Fortschreibung
    zus.append(r)

# --- B Sachmittel eigener Haeuser
HAUS = [('25212', 'Burg Querfurt', .15), ('25211', 'Museum Schloss Merseburg', .15), ('25213', 'Kreisbauernmuseum', .15),
        ('26311', 'Musikschule Merseburg', .40), ('26312', 'Musikschule Querfurt', .40), ('26313', 'Musikschule Halle', .40),
        ('28121', 'Kulturförderung (eigene Veranstaltungen)', 0.0), ('27111', 'Kreisvolkshochschule', 0.0)]
OHNE_KUERZUNG = {'25212', '27111'}   # Burg: Festlegung 24.12.2026, keine Kürzung und kein Einfrieren; KVHS: nur Vergleich
STEUERBAR = {'527100', '527101', '527102', '527103', '527117', '527123', '543106', '543112'}   # Veranstaltungen, Ausstellungen, Werbung [E]
def sachart(p, k):
    if k in STEUERBAR: return 'Sachmittel steuerbar'
    if k == '525500' or (k == '529100' and p in ('25212', '25213')): return 'Sachmittel gebunden'   # Geräteprüfung, Kassendienst (S. 57)
    return 'Sachmittel nicht erkennbar'
def gruppe(p, k):
    if k[:2] in ('50',) or k == '545501': return 'Personal'                 # inkl. Personal ueber Eigenbetrieb fuer Arbeit
    if k[:4] in ('5211', '5241') or k == '523100': return 'Gebäude'
    if k[:3] == '571': return 'Abschreibung'
    if k == '581100': return 'Interne Verrechnung'
    if k[:2] == '53': return 'Zuschüsse an Dritte'
    if p == '28121' and k == '542900': return 'Mitgliedsbeiträge'
    if k == '528100': return 'nicht gekürzt: durch Verkauf gedeckt'
    if k in ('527104', '527113', '526105', '481101'): return 'nicht gekürzt: gefördert'
    if k in ('525507', '526101'): return 'nicht gekürzt: ab 2027 zentral geplant'
    if k in ('544100', '544102', '526100', '541100', '541101', '541104', '542100') or k[:3] in ('545', '547', '549'):
        return 'nicht gekürzt: gebunden'
    if k[:3] in ('523', '525', '527', '529', '542', '543'): return sachart(p, k)
    raise SystemExit(f'Konto ohne Gruppe {p} {k}')
haus, kzeilen = [], []
for p, lab, z in HAUS:
    g = {}
    for k, e in sorted(konten(p).items()):
        if k[0] != '5' or (e[2025] == 0 and e[2027] == 0): continue
        gr = gruppe(p, k); g.setdefault(gr, [0, 0]); g[gr][0] += e[2025]; g[gr][1] += e[2027]
        kzeilen.append({'produkt': p, 'haus': lab, 'konto': k, 'bezeichnung': DB.execute('select bezeichnung from konto where sachkonto=? and haushaltsjahr=2027', (k,)).fetchone()[0],
                        'gruppe': gr, 'ist_2025': round(e[2025], 2), 'plan_2027': round(e[2027], 2), 'seite': e['s']})
    ges = zeile(p, 17, 2025) + zeile(p, 24, 2025)
    diff = ges - sum(v[0] for v in g.values())
    assert abs(diff) < 1, (p, diff)
    b = g.get('Sachmittel steuerbar', [0, 0])[0]
    r = {'produkt': p, 'haus': lab, 'kosten': ges, 'zuschuss': -zeile(p, 25, 2025), 'gruppen': g, 'sach': b, 'ziel': z}
    for j in JAHRE:
        r[f'fest_{j}'] = b * KUERZ
        r[f'heute_{j}'] = b * (PREIS ** (j - 2025) - (1 - KUERZ))
        stufen = 5 if z == .40 else 3
        r[f'netto_{j}'] = r[f'heute_{j}'] * (1 - z * min(1, (j - 2027) / stufen))   # Entgeltziel in % der Kosten sinkt mit
    haus.append(r)

# --- C Rest Best Case
ab = json.load(open('analysen/szenarien/out/t19_abschluss.json', encoding='utf-8'))['bereinigung_kultur_personal']
rest = {}
kern = [r for r in haus if r['produkt'] not in OHNE_KUERZUNG]
for p in ab:
    h = json.load(open(f'gesamtanalyse/D_einzelanalysen/TH05/daten/D05-{p}.json', encoding='utf-8'))['hebel']
    alt = h['pfad_kuerzung_best']['2032'] - ab[p]['abzug']['2032']
    basis = sum(r['ist_2025'] for r in zus if r['produkt'] == p) + sum(r['sach'] for r in kern if r['produkt'] == p)
    pfad = {j: h['pfad_kuerzung_best'][str(j)] - ab[p]['abzug'][str(j)] - KUERZ * FAKTOR_2032 * basis / 1e6 * (j - 2027) / 5 for j in JAHRE}
    rest[p] = {'pfad_neu': pfad, 'alt': alt, 'neu': alt - KUERZ * FAKTOR_2032 * basis / 1e6, 'basis': basis}
    if p in OHNE_KUERZUNG: rest[p].update(pfad_neu={j: 0.0 for j in JAHRE}, neu=0.0)   # auch im Best Case keine Kürzung; Entgeltziel bleibt

def s(liste, k): return sum(r[k] for r in liste)
erg = {'zuschuesse_ist': s(zus, 'ist_2025'), 'zuschuesse_plan': s(zus, 'plan_2027'), 'sach_ist': s(kern, 'sach'), 'sach_plan': sum(r['gruppen']['Sachmittel steuerbar'][1] for r in kern),
       'weg1': {j: s(zus, f'w1_{j}') for j in JAHRE}, 'weg2': {j: s(zus, f'w2_{j}') for j in JAHRE}, 'weg2_heute': {j: s(zus, f'heute_{j}') for j in JAHRE},
       'sach_fest': {j: s(kern, f'fest_{j}') for j in JAHRE}, 'sach_heute': {j: s(kern, f'heute_{j}') for j in JAHRE}, 'sach_netto': {j: s(kern, f'netto_{j}') for j in JAHRE},
       'best_alt': sum(v['alt'] for v in rest.values()), 'best_neu': sum(v['neu'] for v in rest.values()), 'best_rest': rest}
def th(p): return DB.execute('select budget_kz from produkt where produkt_nr=? and haushaltsjahr=2027', (p,)).fetchone()[0][:2]
def r4(d): return {str(j): round(v, 4) for j, v in d.items()}
ueb = {'einheit': 'Mio. EUR, Entlastung positiv', 'basis': 'Ist 2025 laut HH2027_T1', 'hinweis': 'Best-Rest ersetzt pfad_kuerzung_best (nach Abzug Personal) in TH 05; Burg Querfurt (25212) ohne Kürzung, daher Best-Rest 0',
       'real': [], 'best_rest': {p: r4(v['pfad_neu']) for p, v in rest.items()}}
for r in zus: ueb['real'].append({'th': th(r['produkt']), 'produkt': r['produkt'], 'art': 'zuschuss', 'posten': r['posten'], 'pfad': r4({j: r[f'w2_{j}'] / 1e6 for j in JAHRE})})
for r in kern: ueb['real'].append({'th': th(r['produkt']), 'produkt': r['produkt'], 'art': 'sachmittel', 'posten': r['haus'], 'pfad': r4({j: r[f'netto_{j}'] / 1e6 for j in JAHRE})})
ueb['summe_real'] = r4({j: erg['weg2'][j] / 1e6 + erg['sach_netto'][j] / 1e6 for j in JAHRE})
json.dump(ueb, open(os.path.join(OUT, 't54_uebergabe.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'ergebnis': erg, 'zuschuesse': zus, 'haeuser': haus}, open(os.path.join(OUT, 't54_rechnung.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for name, l in (('t54_zuschuesse.csv', zus), ('t54_konten_eigene_haeuser.csv', kzeilen)):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, l[0].keys(), delimiter=';'); w.writeheader()
        w.writerows([{k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()} for r in l])

# --- Tabellen
Z = lambda x, n=1: f'{x / 1000:,.{n}f}'.replace(',', '_').replace('.', ',').replace('_', '.')
t = ['# Freiwillige Leistungen: Tabellen', '', 'Automatisch erzeugt aus `erzeuge_t54.py`. TEUR, Ist 2025 und Plan 2027 laut HH2027_T1.', '',
     '## Entlastung je Jahr', '', '| Schritt | ' + ' | '.join(map(str, JAHRE)) + ' |', '|---|' + '---|' * 5]
for lab, k in (('Zuschüsse an Dritte', 'weg2'), ('Sachmittel, nur Kürzung', 'sach_fest'), ('Sachmittel, Kürzung und Einfrieren, nach Rückwirkung auf Entgelte', 'sach_netto'),
               ('nachrichtlich: Zuschüsse gegenüber 3,5 % Steigerung im Jahr', 'weg2_heute'), ('nachrichtlich: Goethe-Theater beginnt 2030 mit 5 %', 'weg1')):
    t.append(f'| {lab} | ' + ' | '.join(Z(erg[k][j]) for j in JAHRE) + ' |')
t += ['', 'Best Case, übrige Kürzung 2032: ' + f"{erg['best_neu']:.2f} statt {erg['best_alt']:.2f}".replace('.', ',') + ' Mio. EUR.', '',
      '## Zuschüsse an Dritte', '', '| Posten | Ort | Konto | Ist 2025 | Plan 2027 | ab | ' + ' | '.join(map(str, JAHRE)) + ' | Seite |', '|---|---|---|---|---|---|' + '---|' * 6]
for r in zus:
    t.append(f"| {r['posten']} | {r['gemeinde']} | {r['produkt']}.{r['konten']} | {Z(r['ist_2025'])} | {Z(r['plan_2027'])} | {r['ab']} | " + ' | '.join(Z(r[f'w2_{j}']) for j in JAHRE) + f" | {r['seite']} |")
t += ['', '## Eigene Kultureinrichtungen, Ist 2025', '', 'Steuerbar: Veranstaltungen, Ausstellungen, Werbung. Gebunden: Kassendienst, Geräteprüfung. Nicht erkennbar: Konto ohne Erläuterung im Plan. Die Zuordnung ist eine Einstufung.', '',
      '| Einrichtung | Kosten | Personal | Gebäude | Sachmittel steuerbar | gebunden | nicht erkennbar | steuerbar Plan 2027 | Zuschuss | Wirkung 2032 |', '|---|---|---|---|---|---|---|---|---|---|']
for r in haus:
    G = lambda n, i=0: Z(r['gruppen'].get(n, [0, 0])[i])
    t.append(f"| {r['haus']} | {Z(r['kosten'])} | " + ' | '.join(G(g) for g in ('Personal', 'Gebäude', 'Sachmittel steuerbar', 'Sachmittel gebunden', 'Sachmittel nicht erkennbar'))
             + f" | {G('Sachmittel steuerbar', 1)} | {Z(r['zuschuss'])} | {'keine Kürzung' if r['produkt'] in OHNE_KUERZUNG else Z(r['netto_2032'])} |")
t += ['', f"Steuerbare Sachmittel ohne Burg und Kreisvolkshochschule: Ist 2025 {Z(erg['sach_ist'])}, Plan 2027 {Z(erg['sach_plan'])}, Zielwert ab 2028 {Z(erg['sach_ist'] * (1 - KUERZ))} (gegen Plan 2027 −{100 * (1 - erg['sach_ist'] * (1 - KUERZ) / erg['sach_plan']):.0f} %).",
      '', 'Burg Querfurt und Kreisvolkshochschule sind nur zum Vergleich genannt und nicht in den Summen.', '']
open(os.path.join(OUT, 'TABELLEN.md'), 'w', encoding='utf-8').write('\n'.join(t))
print('T54:', ueb['summe_real'])
