"""T31 – Vorhaben ohne Projektförderung 2027–2030: Einstufung, Abgleich mit dem freien Sondervermögen, Preisfälle Merseburg.

Fakten [F]: out/vorhaben.csv (aus erzeuge_t31.py, HH2027_T1 S. 106–116), Budget Anlage zu § 7 Abs. 3 Infra-SVG,
Belegung und Kredite aus db/haushalt.sqlite und out/t31_werte.json.
Einstufung [E] T31: einstufung.csv (Handeingabe, keine Fakten). Nicht einzeln eingestufte Vorhaben müssen unter 0,3 Mio. EUR liegen.

Aufruf (nach erzeuge_t31.py): python3 -I analysen/investitionen_tragbarkeit/erzeuge_t31b.py
"""
import collections
import csv
import json
import os
import sqlite3

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, 'out')
ROOT = os.path.dirname(os.path.dirname(HIER))
BUDGET = 56.752675                       # Anlage zu § 7 Abs. 3 Infra-SVG, Zeile Saalekreis
KLEIN = 0.30
JAHRE = (2027, 2028, 2029, 2030)
ZINS, TILG_J, NUTZ_J = 0.03, 25, 50      # wie erzeuge_t31.py


def de(v, n=1):
    s = f'{v:,.{n}f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')
    return s.replace('-', '−') if float(f'{v:.{n}f}') else f'{0:.{n}f}'.replace('.', ',')


def lies(pfad):
    with open(pfad, encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter=';'))


werte = json.load(open(os.path.join(OUT, 't31_werte.json'), encoding='utf-8'))
ohne = [r for r in lies(os.path.join(OUT, 'vorhaben.csv')) if r['klasse'] == 'ohne']
einst = {(r['produkt_nr'], r['massnahme_nr']): r for r in lies(os.path.join(HIER, 'einstufung.csv'))}
fehlt = set(einst) - {(r['produkt_nr'], r['massnahme_nr']) for r in ohne}
assert not fehlt, f'Einstufung ohne Vorhaben: {fehlt}'

zeilen, klein = [], [0, 0.0]
for r in ohne:
    summe = int(r['auszahlung_summe']) / 1e6
    jahre = [int(r[f'auszahlung_{j}']) / 1e6 for j in JAHRE]
    e = einst.get((r['produkt_nr'], r['massnahme_nr']))
    if e:
        zeilen.append(dict(e, summe=summe, jahre=jahre, seiten=r['seiten']))
    else:
        assert summe <= KLEIN + 1e-9, (r['produkt_nr'], r['massnahme_nr'], summe)
        klein[0] += 1
        klein[1] += summe
gesamt = sum(z['summe'] for z in zeilen) + klein[1]
assert abs(gesamt - sum(werte['klassen']['ohne']['aus'])) < 1e-3
zeilen.sort(key=lambda z: (z['vorschlag'], -z['summe']))

# ---------------------------------------------------------------- freies Sondervermögen (Konto 234600, HH2027_T1 S. 106–112)
db = sqlite3.connect(os.path.join(ROOT, 'db', 'haushalt.sqlite'))
belegt = db.execute("select sum(w.betrag_eur)/1e6 from anlage_zeile a join wert w on w.anlage_zeile_id=a.zeile_id "
                    "where a.anlage like 'Anl3%' and a.zeilentyp='Detail' and a.sachkonto like '%234600%' "
                    "and w.jahr between 2026 and 2030").fetchone()[0]
belegt = abs(belegt)
frei = BUDGET - belegt
assert 23.8 < frei < 23.9, frei

V = collections.OrderedDict()
for z in zeilen:
    v = V.setdefault(z['vorschlag'], [0, 0.0, [0.0] * 4])
    v[0] += 1
    v[1] += z['summe']
    for i in range(4):
        v[2][i] += z['jahre'][i]
G = collections.OrderedDict()
for z in zeilen:
    g = G.setdefault(z['gruppe'], collections.Counter())
    g['n'] += 1
    g['summe'] += z['summe']
    g[z['sv_faehig']] += z['summe']


def hole(p, m):
    return next(z for z in zeilen if (z['produkt_nr'], z['massnahme_nr']) == (p, m))


stufe1 = V['1 Sondervermögen'][1]
mers, ausst, land = (hole(*k)['summe'] for k in (('22118', '01.0263'), ('22118', '-'), ('22117', '01.0851')))
rest1 = stufe1 - mers - ausst - land
# Preisfälle Merseburg: Gesamtkosten laut Haushalten, abzüglich 0,1 Ansatz 2026
FAELLE = [('Planpreis HH 2027', 8.65, 'HH2027_T1 S. 32'),
          ('Planpreis plus Sporthalle und Außenanlage aus dem HH 2025', 8.65 + 4.2 + 1.8, 'HH2025_T1 S. 110'),
          ('Neubaupreis HH 2026', 31.1, 'HH2026_T1 S. 28')]
kredit = sum(werte['kredit'])
last = lambda b: (b / NUTZ_J + b * ZINS, b * ZINS + b / TILG_J)

NAME = {'1 Sondervermögen': '1 aus dem Sondervermögen bezahlen', '2 weiterführen': '2 weiterführen (läuft oder laufender Bedarf)',
        '3 erst klären': '3 erst klären, dann entscheiden', '4 verschieben': '4 verschieben, bis Geld da ist'}
T = ['# T31 – Tabellen zu den Vorhaben ohne Förderung (erzeugt, nicht von Hand ändern)', '',
     'Beträge in Mio. EUR, 2027–2030. [F] Fakt, [E] Einstufung T31 (`einstufung.csv`), [M] Modell.', '',
     '## U1 Vorschlag je Stufe [E]', '', '| Stufe | Vorhaben | 2027 | 2028 | 2029 | 2030 | Summe |', '|---|---:|---:|---:|---:|---:|---:|']
for k, (n, s, j) in V.items():
    T.append(f'| {NAME[k]} | {n} | ' + ' | '.join(de(x) for x in j) + f' | {de(s)} |')
T += [f'| kleine Vorhaben bis 0,3 Mio. EUR, nicht einzeln eingestuft | {klein[0]} | | | | | {de(klein[1])} |',
      f'| **Summe** | **{len(zeilen) + klein[0]}** | | | | | **{de(gesamt)}** |', '',
      '## U2 Förderfähigkeit im Sondervermögen nach Bereichen [E]', '',
      '| Bereich | Vorhaben | Summe | ja | prüfen |', '|---|---:|---:|---:|---:|']
for k, g in sorted(G.items(), key=lambda x: -x[1]['summe']):
    T.append(f"| {k} | {g['n']} | {de(g['summe'])} | {de(g['ja'])} | {de(g['prüfen'])} |")
T += [f"| **Summe** | **{len(zeilen)}** | **{de(sum(g['summe'] for g in G.values()))}** | **{de(sum(g['ja'] for g in G.values()))}** | "
      f"**{de(sum(g['prüfen'] for g in G.values()))}** |", '',
      '## U3 Freies Sondervermögen und Stufe 1 [F] und [M]', '', '| | Betrag |', '|---|---:|',
      f'| Budget Saalekreis | {de(BUDGET)} |', f'| im Haushalt 2026–2030 verplant | {de(belegt)} |', f'| frei | {de(frei)} |',
      f'| Stufe 1 zum Planpreis | {de(stufe1)} |', f'| danach frei | {de(frei - stufe1)} |', '',
      '## U4 Was der Preis von Merseburg verändert [M]', '',
      '| Gesamtkosten Merseburg | Betrag | Stufe 1 | Rest oder Lücke | Rest oder Lücke ohne Landsberg | Quelle |', '|---|---:|---:|---:|---:|---|']
faelle = []
for n, p, q in FAELLE:
    s1 = p - 0.1 + ausst + land + rest1
    faelle.append(dict(name=n, preis=round(p, 3), stufe1=round(s1, 3), rest=round(frei - s1, 3), rest_ohne_landsberg=round(frei - s1 + land, 3)))
    T.append(f'| {n} | {de(p)} | {de(s1)} | {de(frei - s1)} | {de(frei - s1 + land)} | {q} |')
assert abs(faelle[0]['stufe1'] - stufe1) < 1e-3
e1, k1 = last(stufe1)
versch = V['4 verschieben'][1]
j1, j4 = V['1 Sondervermögen'][2], V['4 verschieben'][2]
# je Jahr gerechnet: Entlastung über den Kredit des Jahres hinaus senkt keinen Kredit früherer Jahre
k_s1 = [max(k - a, 0) for k, a in zip(werte['kredit'], j1)]
k_s14 = [max(k - a - b, 0) for k, a, b in zip(werte['kredit'], j1, j4)]
T += ['', '## U5 Wirkung auf die Kredite, je Jahr gerechnet [M]', '', '| | 2027 | 2028 | 2029 | 2030 | Summe |', '|---|---:|---:|---:|---:|---:|']
for n, w in (('geplante Kredite', werte['kredit']), ('nach Stufe 1 (Sondervermögen)', k_s1), ('nach Stufe 1 und 4 (dazu verschoben)', k_s14)):
    T.append(f'| {n} | ' + ' | '.join(de(x) for x in w) + f' | {de(sum(w))} |')
T += ['', '| Entlastung durch Stufe 1 bei voller Wirkung | im Jahr |', '|---|---:|',
      f'| Ergebnis | {de(e1)} |',
      f'| Kasse | {de(k1)} |', '',
      'Annahmen [A]: jeder ersetzte Euro senkt den Kredit; 3 % Zins, 25 Jahre Tilgung, 50 Jahre Nutzung.', '',
      '## U6 Alle einzeln eingestuften Vorhaben [F] Beträge, [E] Einstufung', '',
      '| Vorhaben | Summe | Seite HH2027_T1 | Stand | Zeitdruck | Sondervermögen | Vorschlag | Begründung |', '|---|---:|---|---|---|---|---|---|']
for z in zeilen:
    T.append(f"| {z['name']} | {de(z['summe'], 2)} | {z['seiten'].replace(' ', ', ')} | {z['stand']} | {z['zeitdruck']} | {z['sv_faehig']} | "
             f"{z['vorschlag'][2:]} | {z['begruendung']} |")
open(os.path.join(OUT, 'TABELLEN_UNGEFOERDERT.md'), 'w', encoding='utf-8').write('\n'.join(T) + '\n')
json.dump({'budget': BUDGET, 'belegt': round(belegt, 4), 'frei': round(frei, 4), 'stufen': {k: round(v[1], 4) for k, v in V.items()},
           'klein': round(klein[1], 4), 'faelle': faelle, 'kredit': round(kredit, 4), 'kredit_stufe1': round(sum(k_s1), 4), 'kredit_stufe1_4': round(sum(k_s14), 4)},
          open(os.path.join(OUT, 't31b_werte.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n'.join(T))
