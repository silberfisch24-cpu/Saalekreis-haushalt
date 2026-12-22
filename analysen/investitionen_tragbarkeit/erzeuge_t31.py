"""T31 – Tragbarkeit der Investitionen 2027–2030: Förderung je Vorhaben, Finanzierung, Kasse und Eckfall-Modell.

Fakten [F]: HH2027_T1 (Beschlussvorlage) Anlagen 3/4 S. 106–116, Finanzplan S. 121–122, Ergebnisplan S. 120, aus db/haushalt.sqlite.
Realszenario [R]: analysen/szenarien/out/t19_saldo_lfd.json („korrigiert, ohne Maßnahmen“).
Modell [M] mit Annahmen [A]: 3 % Zins für beide Kreditarten, 25 Jahre lineare Tilgung, 50 Jahre Nutzungsdauer, Schuldendienst
ab dem Jahr nach der Kreditaufnahme.

Förderklasse je Vorhaben (Produkt + Maßnahmennummer), Förderung / Auszahlung 2027–2030:
hoch ≥ 80 %, teilweise > 0 und < 80 %, ohne = 0. Pauschalen des Landes zählen nicht als Projektförderung.

Aufruf: python3 -I analysen/investitionen_tragbarkeit/erzeuge_t31.py
"""
import collections
import csv
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'investitionen_tragbarkeit', 'out')
JAHRE = (2027, 2028, 2029, 2030)
DOPPELT = {284}          # Zeile steht in der Datenbank zweimal
ZINS, TILG_J, NUTZ_J, BAU = 0.03, 25, 50, 10.0
db = sqlite3.connect(os.path.join(ROOT, 'db', 'haushalt.sqlite'))


def de(v, n=1):
    s = f'{v:,.{n}f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')
    return s.replace('-', '−') if float(f'{v:.{n}f}') else f'{0:.{n}f}'.replace('.', ',')


def gesamt(plan, zeile, jahr):
    r = db.execute("select sum(betrag_eur) from wert where plan=? and ebene='gesamt' and zeile_nr=? and jahr=? "
                   "and planjahr=2027", (plan, zeile, jahr)).fetchone()[0]
    return (r or 0) / 1e6


# ------------------------------------------------------------ 1 Vorhaben und Förderung
V = {}
for z, bez, bem, prod, sk, mn, seite in db.execute(
        "select zeile_id, bezeichnung, bemerkung, produkt_nr, sachkonto, massnahme_nr, seite from anlage_zeile "
        "where (anlage like 'Anl3%' or anlage like 'Anl4%') and zeilentyp='Detail' order by zeile_id"):
    if z in DOPPELT:
        continue
    w = dict(db.execute('select jahr, sum(betrag_eur)/1e6 from wert where anlage_zeile_id=? group by jahr', (z,)))
    werte = [abs(w.get(j) or 0) for j in JAHRE]
    if not any(werte):
        continue
    # Konten 23xxxx sind Sonderposten (Förderung), 2312xx ist die Weiterleitung an die Stadt Querfurt (Auszahlung)
    foerd = (sk.startswith('23') and not sk.startswith('2312')) or 'Anteil MDSE' in (bez or '')
    v = V.setdefault((prod, mn or '-'), {'aus': [0.0] * 4, 'foe': [0.0] * 4, 'name': '', 'seiten': set()})
    v['seiten'].add(seite)
    if not foerd and not v['name']:
        v['name'] = ' – '.join(' '.join(x.split()) for x in (bez, bem) if x)
    for i in range(4):
        v['foe' if foerd else 'aus'][i] += werte[i]

KL = ('hoch', 'teilweise', 'ohne')
K = {k: {'n': 0, 'aus': [0.0] * 4, 'foe': [0.0] * 4} for k in KL}
liste = []
for (prod, mn), v in V.items():
    a, f = sum(v['aus']), sum(v['foe'])
    if not a:
        raise SystemExit(f'Förderung ohne Auszahlung: {prod} {mn}')
    q = f / a
    kl = 'hoch' if q >= .8 - 1e-9 else 'teilweise' if q > 0 else 'ohne'
    K[kl]['n'] += 1
    for i in range(4):
        K[kl]['aus'][i] += v['aus'][i]
        K[kl]['foe'][i] += v['foe'][i]
    liste.append((a, f, kl, prod, mn, v))
liste.sort(key=lambda r: (-r[0], r[3], r[4]))

INV = [sum(K[k]['aus'][i] for k in KL) for i in range(4)]
FOE = [sum(K[k]['foe'][i] for k in KL) for i in range(4)]
for i, j in enumerate(JAHRE):       # Prüfung: Vorhabensliste = Finanzplan Zeile 22
    assert abs(INV[i] - gesamt('Finanzplan', 22, j)) < 0.01, (j, INV[i], gesamt('Finanzplan', 22, j))

# ------------------------------------------------------------ 2 Finanzierung (Kreditaufnahme: VE-Übersicht S. 124, nachrichtlich)
KREDIT = [db.execute("select sum(w.betrag_eur)/1e6 from anlage_zeile a join wert w on w.anlage_zeile_id=a.zeile_id "
                     "where a.anlage='VE_Uebersicht' and a.zeilentyp='Nachrichtlich' and w.jahr=?", (j,)).fetchone()[0] for j in JAHRE]
EIGEN = [INV[i] - FOE[i] for i in range(4)]
UEBRIG = sum(EIGEN) - sum(KREDIT)   # Investitionspauschale, Straßenmittel FAG, Sonderrücklage (S. 35, S. 92)

# ------------------------------------------------------------ 3 Lage je Jahr
T19 = json.load(open(os.path.join(ROOT, 'analysen', 'szenarien', 'out', 't19_saldo_lfd.json'), encoding='utf-8'))
REAL = T19['modell']['korrigiert, ohne Maßnahmen']
lage = []
for i, j in enumerate(JAHRE):
    lage.append(dict(jahr=j, erg=gesamt('Ergebnisplan', 22, j), saldo=gesamt('Finanzplan', 16, j),
                     tilg=abs(gesamt('Finanzplan', 26, j)), zins=abs(gesamt('Finanzplan', 14, j)), best=gesamt('Finanzplan', 30, j),
                     saldo_r=REAL['saldo'][str(j)], kk_r=REAL['kassenkredit'][str(j)], grenze=gesamt('Finanzplan', 8, j) / 5))

# ------------------------------------------------------------ 4 Was bringt der Verzicht auf alle Kredite? [M]
rest = vermieden = kum = 0.0
verzicht = []
for i, j in enumerate(JAHRE):
    aufgenommen = sum(KREDIT[:i])
    dienst = rest * ZINS + aufgenommen / TILG_J
    kum += dienst
    verzicht.append((j, dienst, kum))
    rest += KREDIT[i] - aufgenommen / TILG_J
voll = (sum(KREDIT) * ZINS, sum(KREDIT) / TILG_J)
bestand30 = lage[-1]['best']

# ------------------------------------------------------------ 5 Eckfälle je 10 Mio. EUR Bauvorhaben [M]


def eckfall(foerderung, leer):
    k = BAU * (1 - foerderung)
    inv, kasse, zins = k, 0.0, 0.0
    verlauf = [k]
    for _ in range(TILG_J):
        z = (inv + kasse) * ZINS
        t = k / TILG_J
        zins += z
        inv -= t
        if leer:                    # Zins und Tilgung werden mit Kassenkredit bezahlt
            kasse += z + t
        verlauf.append(inv + kasse)
    afa = k / NUTZ_J
    return dict(eigen=k, afa_brutto=BAU / NUTZ_J, sopo=BAU * foerderung / NUTZ_J, afa=afa, zins1=k * ZINS, tilg=k / TILG_J,
                ergebnis=-(afa + k * ZINS), kasse=-(k * ZINS + k / TILG_J), zins_ges=zins, r10=verlauf[10], r25=max(verlauf[25], 0),
                verlauf=[round(x, 4) for x in verlauf])


E = {'A': ('ohne Förderung, laufender Überschuss', eckfall(0, False)), 'B': ('ohne Förderung, Kasse leer', eckfall(0, True)),
     'C': ('90 % gefördert, laufender Überschuss', eckfall(.9, False)), 'D': ('90 % gefördert, Kasse leer', eckfall(.9, True))}
assert abs(E['B'][1]['r25'] - BAU * (1 + ZINS) ** TILG_J) < 1e-9

# ------------------------------------------------------------ Ausgaben
T = ['# T31 – Tabellen (erzeugt, nicht von Hand ändern)', '',
     'Beträge in Mio. EUR. [F] Fakt aus HH2027_T1 (Beschlussvorlage), [R] Rechnung Realszenario T19, [M] Modell, [A] Annahme.', '',
     '## I1 Investitionen 2027–2030 nach Förderung [F, Einteilung T31]', '',
     '| Förderklasse | Vorhaben | 2027 | 2028 | 2029 | 2030 | Summe | Projektförderung | Eigenanteil |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
NAME = {'hoch': 'hoch gefördert (ab 80 %)', 'teilweise': 'teilweise gefördert', 'ohne': 'ohne Projektförderung'}
for k in KL:
    a, f = sum(K[k]['aus']), sum(K[k]['foe'])
    T.append(f"| {NAME[k]} | {K[k]['n']} | " + ' | '.join(de(x) for x in K[k]['aus']) + f' | {de(a)} | {de(f)} | {de(a - f)} |')
T.append(f"| **Summe** | {sum(K[k]['n'] for k in KL)} | " + ' | '.join(de(x) for x in INV) +
         f' | {de(sum(INV))} | {de(sum(FOE))} | {de(sum(EIGEN))} |')
T += ['', 'Quelle: HH2027_T1 S. 106–116; Summe je Jahr = Finanzplan Zeile 22, S. 121–122 (im Skript geprüft).', '',
      '## I2 Finanzierung des Eigenanteils [F]', '', '| Quelle | 2027 | 2028 | 2029 | 2030 | Summe |', '|---|---:|---:|---:|---:|---:|',
      '| Eigenanteil | ' + ' | '.join(de(x) for x in EIGEN) + f' | {de(sum(EIGEN))} |',
      '| davon Investitionskredite | ' + ' | '.join(de(x) for x in KREDIT) + f' | {de(sum(KREDIT))} |',
      '| davon Pauschalen des Landes, Sonderrücklage | ' + ' | '.join(de(EIGEN[i] - KREDIT[i]) for i in range(4)) + f' | {de(UEBRIG)} |',
      '', 'Quelle: HH2027_T1 S. 123–124 (Kreditaufnahmen), S. 35.', '',
      '## I3 Lage je Jahr [F] und [R]', '',
      '| Jahr | Jahresergebnis | Saldo lfd. Verwaltung Plan | Auszahlungen Finanzierung (v. a. Tilgung) | Zinsauszahlungen | Finanzmittel Jahresende Plan | Saldo realistisch | Kassenkredit realistisch | Genehmigungsgrenze § 110 |',
      '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for l in lage:
    T.append(f"| {l['jahr']} | " + ' | '.join(de(l[k]) for k in ('erg', 'saldo', 'tilg', 'zins', 'best', 'saldo_r', 'kk_r', 'grenze')) + ' |')
T += ['', 'Quelle: HH2027_T1 S. 120–122; realistisch: analysen/szenarien/out/SALDO_LFD.md.', '',
      '## I4 Verzicht auf alle kreditfinanzierten Vorhaben 2027–2030 [M]', '', '| Jahr | ersparter Schuldendienst | aufgelaufen |', '|---|---:|---:|']
T += [f'| {j} | {de(d)} | {de(s)} |' for j, d, s in verzicht]
T += ['', f'Finanzmittelbestand Ende 2030: Plan {de(bestand30)}, mit Verzicht {de(bestand30 + kum)}; '
      f'Kredite nicht genehmigt, aber trotzdem gebaut: {de(bestand30 - sum(KREDIT) + kum)}.',
      f'Volle Jahreslast der neuen Kredite: Zins {de(voll[0])}, Tilgung {de(voll[1])}.', '',
      '## I5 Eckfälle je 10 Mio. EUR Bauvorhaben [M]', '',
      '| | ' + ' | '.join(f'{k}: {E[k][0]}' for k in E) + ' |', '|---|---:|---:|---:|---:|']
for t, key in (('Eigenanteil, voll über Investitionskredit', 'eigen'), ('Abschreibung im Jahr', 'afa_brutto'),
               ('Auflösung Sonderposten im Jahr', 'sopo'), ('Zins im 1. Jahr', 'zins1'), ('Tilgung im Jahr', 'tilg'),
               ('Wirkung auf das Ergebnis im 1. Jahr', 'ergebnis'), ('Wirkung auf die Kasse im 1. Jahr', 'kasse'),
               ('Schulden nach 10 Jahren', 'r10'), ('Schulden nach 25 Jahren', 'r25'), ('Zinsen in 25 Jahren', 'zins_ges')):
    T.append(f'| {t} | ' + ' | '.join(de(E[k][1][key], 2) for k in E) + ' |')
T += ['', f'Annahmen [A]: {de(ZINS * 100, 0)} % Zins für Investitions- und Kassenkredit, {TILG_J} Jahre lineare Tilgung, {NUTZ_J} Jahre Nutzungsdauer.', '',
      '## I6 Vorhaben ab 1 Mio. EUR 2027–2030 [F]', '', '| Vorhaben | Produkt | Summe | Förderung | Klasse | Seite |', '|---|---|---:|---:|---|---|']
for a, f, kl, prod, mn, v in liste:
    if a >= 1:
        T.append(f"| {v['name']} | {prod} | {de(a)} | {de(f)} | {kl} | {', '.join(str(s) for s in sorted(v['seiten']))} |")
open(os.path.join(OUT, 'TABELLEN.md'), 'w', encoding='utf-8').write('\n'.join(T) + '\n')

with open(os.path.join(OUT, 'vorhaben.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter=';', lineterminator='\n')
    w.writerow(['produkt_nr', 'massnahme_nr', 'vorhaben'] + [f'auszahlung_{j}' for j in JAHRE] + [f'foerderung_{j}' for j in JAHRE] +
               ['auszahlung_summe', 'foerderung_summe', 'klasse', 'dokument_id', 'seiten'])
    for a, f, kl, prod, mn, v in liste:
        w.writerow([prod, mn, v['name']] + [f'{x * 1e6:.0f}' for x in v['aus'] + v['foe'] + [a, f]] +
                   [kl, 'HH2027_T1', ' '.join(str(s) for s in sorted(v['seiten']))])
json.dump({'klassen': {k: {'n': K[k]['n'], 'aus': [round(x, 4) for x in K[k]['aus']], 'foe': [round(x, 4) for x in K[k]['foe']]} for k in KL},
           'kredit': [round(x, 4) for x in KREDIT], 'eigenanteil': [round(x, 4) for x in EIGEN],
           'lage': [{k: round(x, 4) for k, x in l.items()} for l in lage],
           'verzicht': [[j, round(d, 4), round(s, 4)] for j, d, s in verzicht],
           'eckfaelle': {k: {'name': n, **{a: (round(b, 4) if not isinstance(b, list) else b) for a, b in e.items()}} for k, (n, e) in E.items()}},
          open(os.path.join(OUT, 't31_werte.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ------------------------------------------------------------ Grafiken
BLAU, ROT, TXT, GRAU, GITTER = '#257de0', '#d63c3c', '#191919', '#666666', '#e6e6e6'


def svg(name, breite, hoehe, titel, teile):
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {breite} {hoehe}" font-family="Arial, Helvetica, sans-serif" role="img" '
        f'aria-label="{titel}"><rect width="{breite}" height="{hoehe}" fill="#fff"/>'
        f'<text x="20" y="28" font-size="17" font-weight="bold" fill="{TXT}">{titel}</text>' + ''.join(teile) + '</svg>\n')


def txt(x, y, s, farbe=TXT, anker='start', gr=13, fett=False):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{gr}" fill="{farbe}" text-anchor="{anker}"{" font-weight=\"bold\"" if fett else ""}>{s}</text>'


b = [txt(20, 48, 'Investitionen 2027–2030 in Mio. EUR', GRAU)]
b += [f'<rect x="20" y="62" width="12" height="12" rx="2" fill="{BLAU}"/>', txt(38, 73, 'Projektförderung'),
      f'<rect x="160" y="62" width="12" height="12" rx="2" fill="{ROT}"/>', txt(178, 73, 'Eigenanteil des Kreises')]
mst = 430 / 80
for i, k in enumerate(KL):
    y, a, f = 96 + i * 52, sum(K[k]['aus']), sum(K[k]['foe'])
    e = max(a - f, 0)
    b.append(txt(20, y + 13, NAME[k].split(' (')[0]))
    b.append(txt(20, y + 28, f"{K[k]['n']} Vorhaben", GRAU, gr=11))
    x = 180
    for wert, farbe in ((f, BLAU), (e, ROT)):
        if wert * mst > 2:
            b.append(f'<rect x="{x:.1f}" y="{y}" width="{wert * mst - 2:.1f}" height="26" rx="3" fill="{farbe}"/>')
            x += wert * mst
    b.append(txt(x + 8, y + 18, f'{de(a)}, davon Eigenanteil {de(e)}'))
svg('t31_finanzierung.svg', 820, 260, 'Der Eigenanteil steckt fast ganz in den Vorhaben ohne Förderung', b)

X = lambda n: 60 + n * 560 / 25
Y = lambda v: 330 - v * 250 / 22
g = [txt(20, 48, 'Schulden aus einem Bauvorhaben über 10 Mio. EUR, in Mio. EUR', GRAU)]
for v in (0, 5, 10, 15, 20):
    g += [f'<line x1="60" x2="620" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GITTER}"/>', txt(52, Y(v) + 4, v, GRAU, 'end', 12)]
for n in (0, 5, 10, 15, 20, 25):
    g.append(txt(X(n), 350, n, GRAU, 'middle', 12))
g.append(txt(340, 372, 'Jahre nach der Kreditaufnahme', GRAU, 'middle', 12))
for k, farbe, strich, dy in (('B', ROT, '', 0), ('A', ROT, ' stroke-dasharray="6 4"', 0), ('D', BLAU, '', 0), ('C', BLAU, ' stroke-dasharray="6 4"', 0)):
    p = ' '.join(f'{X(n):.1f},{Y(v):.1f}' for n, v in enumerate(E[k][1]['verlauf']))
    g.append(f'<polyline points="{p}" fill="none" stroke="{farbe}" stroke-width="2.5"{strich}/>')
g += [txt(630, Y(20.94) + 4, f"B ohne Förderung, Kasse leer: {de(E['B'][1]['r25'])}"), txt(X(12.5), Y(5) - 24, 'A ohne Förderung, Überschuss'),
      txt(630, Y(2.09) - 2, f"D 90 % gefördert, Kasse leer: {de(E['D'][1]['r25'])}"), txt(630, Y(0) + 4, 'A und C (Überschuss): 0')]
svg('t31_eckfaelle.svg', 870, 385, 'Ohne laufenden Überschuss wird ein Kredit nie getilgt, nur umgebucht', g)
print('\n'.join(T))
