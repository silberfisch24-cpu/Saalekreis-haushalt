"""T19 – Abschlussrechnung Teil D mit Kapitelpfaden (RAHMEN, VORLÄUFIG; Auftrag 23.12.2026).

Zuschussbedarf TH 01–09 je Jahr 2028–2032 wird je Produkt zusammengesetzt (ohne Personal) plus Personal als Querschnitt:
- Kapitelpfad: absoluter Pfad aus wirkung.json „kapitelpfade“ (real_mio/best_mio, ohne Personal, Start Plan 2027)
- Übernahme: Kultur und Hilfen zur Erziehung = Trend − Wirkung aus wirkung.json „hebel“ (Kultur Best Case ohne Personalanteil)
- Platzhalter „Trend“: Produkt wächst wie sein Block im Realszenario B1-a (TH 07, TH 06, übrige), bis das Kapitel liefert
- Personal: Personalaufwand B1-a − Netto-Stopp T25 (personal_t25.json)
Die Platzhalter summieren sich mit dem Personal genau auf das Realszenario; ein Kapitelpfad ersetzt den Trend des Produkts
(nichts kommt zusätzlich, z. B. Substanzerhalt Bau/Schulen nur einmal). Die verbleibende Lücke bleibt offen.

Fälle: realistisch / Best Case, je ohne und mit gestufter Kreisumlage. Ausgabe: Ergebnis, Eigenkapital, Kassenkredit je Jahr;
je Bereich 2032: Quelle, Abstand zu 2,6 % und 3,5 % ab Plan 2027 (+ frei / − verbraucht) und zum Realszenario.

Aufruf: python3 -I analysen/szenarien/erzeuge_t19_abschluss_d.py
"""
import contextlib
import csv
import io
import json
import os
import runpy
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
GD = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen', 'grundlage', 'daten')
J = list(range(2028, 2033))

PARAMETER = {
    'ku_gestuft': {2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10},
    'raten': (0.026, 0.035),                 # Vergleichsraten ab Plan 2027 (Ausgleichsrate B, Zielpfad)
    'investitionen': {'realistisch': 'realistisch', 'best': 'Best Case'},
    # Bekannte Abweichungen des Realszenarios, die erst mit dem gesammelten Basisstand korrigiert werden
    'basis_korrekturen_offen': [
        'UVG 34111: Modell ersetzt nur den Rückgriff (Plan 2,3 → Ist 0,92); Wertberichtigung und Abführung ans Land sinken mit. '
        'Realszenario rund 0,8 Mio. EUR je Jahr zu ungünstig (2032 rund 1). Befund T48 (PR #420), Korrektur nach P-Bestätigung; '
        'dann nicht zusätzlich über den Kapitelpfad Jugend zählen.',
    ],
}
BLOCK = {'07': 'NS07', '06': 'NS06'}

with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(ROOT, 'gesamtanalyse', 'werkzeuge', 'erzeuge_6.py'), run_name='abschluss_d')
M, S = G['M'], 'a'
W = json.load(open(os.path.join(GD, 'wirkung.json'), encoding='utf-8'))
PERSONAL = {f: {int(j): v for j, v in d.items()} for f, d in json.load(open(os.path.join(
    ROOT, 'analysen', 'szenarien', 'personal_t25.json'), encoding='utf-8')).items() if f != 'quelle'}
BEREINIGUNG = json.load(open(os.path.join(OUT, 't19_abschluss.json'), encoding='utf-8'))['bereinigung_kultur_personal']

# Produkte: Zuschuss ohne Personal Plan 2027, Teilhaushalt, Bereich
prod = {}
with open(os.path.join(GD, 'produkte_zeitreihe.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['groesse'] in ('zuschuss', 'personal'):
            p = prod.setdefault(r['produkt'], {'th': r['th'], 'bereich': r['bereich'], 'zuschuss': 0.0, 'personal': 0.0})
            p[r['groesse']] = float(r['plan_2027'] or 0) / 1e6
for p in prod.values():
    p['ohne'] = p['zuschuss'] - p['personal']


def blockfaktor(th, j):
    b = BLOCK.get(th, 'NSR')
    return M['SZ'][S][j][b] / M['SZ'][S][2027][b]


uebernahme = {}
for h in W['hebel']:
    if h['hebelart'] == 'Übernahme':
        uebernahme[h['produkt'].split('-')[0]] = h
KP = W.get('kapitelpfade', {})
TEIL_D = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen')
BELEGT_ARTEN = ('massnahme', 'entwicklung')     # DOKUPRAXIS B0: nur diese zählen; fortschreibung ist unbelegt


def planniveau(p, x):
    """Posten erklärt nur „Plan 2027 über Ist-Trend 2027“ und steckt damit schon im Niveau Plan 2027 (Empfehlung P Punkt 2).
    Schlüssel „planniveau“, sonst vorläufig nach Text bzw. von P benannten Posten."""
    if 'planniveau' in x:
        return bool(x['planniveau'])
    t = x.get('text', '')
    return (('Plan 2027' in t and 'Trend' in t) or t.startswith('Höhere Kosten laut Plan 2027')
            or (p == '24321' and (t.startswith('Einzelmaßnahmen am Bau: Niveau') or t.startswith('Gastschulbeiträge')))
            or (p == '36111' and '§ 13a' in t))


def belegte_posten(p):
    """Belegte Abweichung 2032 vom bereinigten Kapiteltrend (positiv = Entlastung), aus der Kapiteldatei laut wirkung.json.
    Fehlt abweichung_trend, gilt alles als Fortschreibung (0)."""
    k = KP[p]
    f = os.path.join(TEIL_D, k['datei']) if not os.path.isabs(k['datei']) else k['datei']
    if not os.path.exists(f):
        f = os.path.join(ROOT, 'gesamtanalyse', k['datei'])
    if not os.path.exists(f):
        return {'real': 0.0, 'best': 0.0}, []
    v = (json.load(open(f, encoding='utf-8')).get('pfad_zuschussbedarf') or {}).get(p, {})
    at = (v.get('abweichung_trend') or {}) if isinstance(v, dict) else {}
    op = v.get('ohne_personal') if isinstance(v, dict) else None
    if isinstance(op, dict) and 'real' in op:   # Kapitelpfad (Untergrenze) aus der Kapiteldatei selbst, nicht aus einer Kopie
        unb = {k: sum(float(x.get(k) or 0) for x in at.get('posten', []) if x.get('art') not in BELEGT_ARTEN)
               for k in ('real_mio', 'best_mio')}
        for k, q in (('real_mio', 'real'), ('best_mio', 'best')):   # Untergrenze = Kapiteltrend + belegte Posten (B0, #407)
            reihe = op.get(q, op['real'])
            KP[p][k] = {str(j): float(reihe[str(j)]) - unb[k] * (j - 2027) / 5 for j in range(2027, 2033) if str(j) in reihe}
    po = at.get('posten', [])
    EINMAL[p] = [dict(x, _korrektur='Korrektur' in str(at.get('vorzeichen', ''))) for x in at.get('einmaleffekte', []) if x.get('beleg')]
    bel = [x for x in po if x.get('art') in BELEGT_ARTEN and not planniveau(p, x)]
    return {'real': -sum(float(x.get('real_mio') or 0) for x in bel), 'best': -sum(float(x.get('best_mio') or 0) for x in bel)}, po


EINMAL = {}
BELEGT = {p: belegte_posten(p) for p in KP}
assert W.get('ohne_personal') is True, 'wirkung.json muss ohne Personal sein (Personal zählt nur über T25)'


def einmal_roh(p, j):
    """Senkung (+) oder Erhöhung (−) des Blocktrends im Jahr j durch belegte Einmaleffekte des Produkts (Vorgabe 23.12.):
    der Trend des Teilhaushalts wird um genau diesen Effekt bereinigt. Wirkung über die Trendrate (Effekt 2020 oder 2025)
    oder über die Basis (Effekt 2027); Effekte 2021–2024 ändern die Endpunkte nicht. Vorzeichen: mit Schlüssel „vorzeichen“
    „Korrektur“ ist mio die Korrektur (bereinigt = Ist + mio), sonst der Betrag im Ist (bereinigt = Ist − mio, wie D09)."""
    b = BLOCK.get(prod[p]['th'], 'NSR')
    z20, z25 = -M['B'][2020][b], -M['B'][2025][b]
    z27 = -M['SZ'][S][2027][b]
    n = j - 2027
    w_ = 0.0
    for e in EINMAL.get(p, []):
        k = float(e['mio']) * (1 if e['_korrektur'] else -1)          # Korrektur des Zuschusses (+ erhöht)
        y = int(e['jahr'])
        if y == 2027:
            fak = 1.0 if b == 'NSR' else (1 + M['RATE'][b]) ** n
            w_ -= k * fak
        else:
            if 2020 < y < 2025:
                if e.get('typ') != 'stufe':
                    continue          # einmalig im Zwischenjahr: Endpunkte unberührt
                y = 2025              # Sprung im Zwischenjahr wird vom Ist 2025 abgezogen (B0, #407)
            a20, a25 = z20 + (k if y == 2020 else 0), z25 + (k if y == 2025 else 0)
            if b == 'NSR':
                w_ -= ((a25 - a20) - (z25 - z20)) / 5 * n
            else:
                w_ -= z27 * ((a25 / a20) ** (n / 5) - (z25 / z20) ** (n / 5))
    return w_


def einmal_wirkung(p, j):
    """Anteil des Produkts an der Bereinigung seines Blocktrends (Empfehlung P 23.12., vorläufig festgelegt):
    Summe der Einmaleffekte des Blocks, verteilt nach Plan-2027-Anteil (ohne Personal) auf alle Produkte des Blocks."""
    b = BLOCK.get(prod[p]['th'], 'NSR')
    if b not in _EWB:
        ps = [q for q in prod if BLOCK.get(prod[q]['th'], 'NSR') == b]
        _EWB[b] = ({jj: sum(einmal_roh(q, jj) for q in ps if q in KP) for jj in J}, sum(prod[q]['ohne'] for q in ps))
    w_, tot = _EWB[b]
    return w_[j] * prod[p]['ohne'] / tot if tot else 0.0


_EWB = {}


def produkt_pfad(p, fall, stufe=2):
    pf, q, tr = _produkt_pfad(p, fall, stufe)
    if stufe >= 2:
        pf = {j: pf[j] - einmal_wirkung(p, j) for j in J}
    return pf, q, tr


def _produkt_pfad(p, fall, stufe=2):
    """Zuschuss ohne Personal je Jahr und Quelle."""
    d = prod[p]
    trend = {j: d['ohne'] * blockfaktor(d['th'], j) for j in J}
    if p in KP:   # Regel B0: Trend des Realszenarios minus belegte Posten (linear ab 2028 bis 2032 [A]); Unbelegtes bleibt im Block
        b = BELEGT[p][0]['real' if fall == 'realistisch' else 'best']
        return ({j: trend[j] - b * (j - 2027) / 5 for j in J},
                'Kapitel (belegte Posten' + (' + Einmaleffekte)' if stufe >= 2 else ')'), trend)
    if p in uebernahme:
        h = uebernahme[p]
        w_ = {j: float(h['real_mio' if fall == 'realistisch' else 'best_mio'].get(str(j), 0.0)) for j in J}
        if fall == 'best' and p in BEREINIGUNG:
            w_ = {j: w_[j] - BEREINIGUNG[p]['abzug'][str(j)] for j in J}
        return {j: trend[j] - w_[j] for j in J}, 'Übernahme', trend
    return trend, 'Trend (Platzhalter)', trend


def szenario(fall, mit_ku, stufe=2):
    """Zuschussbedarf je Bereich, Ergebnis, EK, KK."""
    ber = defaultdict(lambda: {'plan_2027': 0.0, 'pfad': {j: 0.0 for j in J}, 'trend': {j: 0.0 for j in J}, 'quellen': set()})
    for p, d in prod.items():
        pf, q, tr = produkt_pfad(p, fall, stufe)
        b = ber[d['bereich']]
        b['plan_2027'] += d['ohne']
        b['quellen'].add(q)
        for j in J:
            b['pfad'][j] += pf[j]
            b['trend'][j] += tr[j]
        if p in KP and stufe >= 2:
            b.setdefault('kp_b0', {j: 0.0 for j in J})
            b.setdefault('kp_kap', {j: 0.0 for j in J})
            sch = 'real_mio' if fall == 'realistisch' else 'best_mio'
            for j in J:
                b['kp_b0'][j] += pf[j]
                b['kp_kap'][j] += float(KP[p][sch].get(str(j), 0.0))
    for b in ber.values():   # Untergrenze (Koordinator 23.12.): kein Bereich günstiger als sein Kapitelpfad
        if 'kp_b0' in b:
            b['grenze'] = {j: max(0.0, b['kp_kap'][j] - b['kp_b0'][j]) for j in J}
            # Untergrenze entfällt (Empfehlung P 23.12., vorläufig festgelegt); Abstand wird nur ausgewiesen
    pers = {j: M['SZ'][S][j]['PERS'] - M['SZ'][S][j]['P10'] - PERSONAL[fall][j] for j in J}
    alt = M['A']['investitionen']
    M['A']['investitionen'] = PARAMETER['investitionen'][fall]
    try:
        erg, kk, mehr = {}, {}, 0.0
        for j in J:
            zus = sum(b['pfad'][j] for b in ber.values()) + pers[j]
            inv = M['inv'](j, 0) - M['inv'](j, 0, 'Realszenario (Bundesmittel)')
            dck = M['SZ'][S][j]['Z10X'] - M['SZ'][S][j]['P10'] + (PARAMETER['ku_gestuft'][j] if mit_ku else 0) * M['punkt'](S, j)
            o = dck - zus + inv
            e = o - M['zins_kk'](j, mehr, o)
            mehr += M['erg_b0'](j) - e
            erg[j], kk[j] = e, max(0.0, mehr - M['inv_kasse_mehr'](j) - M['PLAN_BESTAND'][j])
    finally:
        M['A']['investitionen'] = alt
    ek = M['ek_pfad']({2026: M['SZ'][S][2026]['ERG'], 2027: M['SZ'][S][2027]['ERG'], **erg})
    return {'bereiche': dict(ber), 'personal': pers, 'ergebnis': erg, 'ek': {j: ek[j] for j in J}, 'kk': kk}


FAELLE = {(f, k): szenario(f, k) for f in ('realistisch', 'best') for k in (False, True)}
STUFE1 = {(f, k): szenario(f, k, 1) for f in ('realistisch', 'best') for k in (False, True)}
# Abgleich: nur Platzhalter + Personal ohne Netto-Stopp = Realszenario
_t = sum(sum(b['trend'][2032] for b in FAELLE[('realistisch', False)]['bereiche'].values()) for _ in [0])
ABGLEICH_2032 = M['zuschuss_fach'](S, 2032) - (_t + M['SZ'][S][2032]['PERS'] - M['SZ'][S][2032]['P10'])


def f(x, nd=1):
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


L = []
w = L.append
w('# Abschlussrechnung Teil D mit Kapitelpfaden – RAHMEN, VORLÄUFIG\n')
w('Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py`. Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. '
  f'Kapitelpfade in wirkung.json: {len(KP)} Produkte. Alles ohne Kapitel rechnet sichtbar mit dem Platzhalter „Trend“. '
  'Die Lücke bleibt offen; keine unbelegten Maßnahmen.\n')
w('## 0 Stufen 2032 (Ergebnis / EK / KK höchstens)\n')
w('| Stufe | realistisch ohne KU | realistisch KU gestuft | Best Case ohne KU | Best Case KU gestuft |')
w('|---|---:|---:|---:|---:|')
for nst, F in (('1 nur belegte Posten', STUFE1), ('2 zusätzlich belegte Einmaleffekte (nach Plan-2027-Anteil im Block verteilt)', FAELLE)):
    w(f'| {nst} | ' + ' | '.join(f'{f(F[k]["ergebnis"][2032])} / {f(F[k]["ek"][2032])} / {f(max(F[k]["kk"].values()))}'
                              for k in (('realistisch', False), ('realistisch', True), ('best', False), ('best', True))) + ' |')
w('\nAbstand unter Kapiteltrend + belegte Posten (nur ausgewiesen, keine Untergrenze) 2032 (realistisch / Best Case): ' + (', '.join(
    f"{n} {f(FAELLE[('realistisch', True)]['bereiche'][n]['grenze'][2032])} / {f(FAELLE[('best', True)]['bereiche'][n].get('grenze', {2032: 0})[2032])}"
    for n, b in sorted(FAELLE[('realistisch', True)]['bereiche'].items()) if 'grenze' in b and (b['grenze'][2032] > 0.005 or FAELLE[('best', True)]['bereiche'][n].get('grenze', {2032: 0})[2032] > 0.005)) or 'nirgends') + '\n')
_st3 = {n: any(prod[p]['bereich'] == n and (abs(BELEGT[p][0]['real']) > 1e-9 or EINMAL.get(p)) for p in KP) for n in ('Kita', 'Soziales')}
w('| 3 mit Kita und Soziales | ' + ('= Stufe 2 (Posten beider Kapitel enthalten)' if all(_st3.values())
    else 'offen: Posten fehlen für ' + ', '.join(n for n, x in _st3.items() if not x)) + ' | | | |')
w('\nEinmaleffekte senken (oder erhöhen) den Trend des Teilhaushalts genau um ihren Betrag (Vorgabe 23.12.); Beleg je Effekt, P bestätigt.\n')
w('## 1 Ergebnis, Eigenkapital und Kassenkredit (Stufe 2)\n')
w('| Fall | Größe | ' + ' | '.join(str(j) for j in J) + ' |')
w('|---|---|' + '---:|' * len(J))
for (fl, k), z in FAELLE.items():
    n = f'{"realistisch" if fl == "realistisch" else "Best Case"}, {"KU gestuft" if k else "ohne KU"}'
    for g, lab in (('ergebnis', 'Ergebnis'), ('ek', 'Eigenkapital 31.12.'), ('kk', 'Kassenkredit 31.12.')):
        w(f'| {n} | {lab} | ' + ' | '.join(f(z[g][j]) for j in J) + ' |')
w('\n## 2 Bereiche 2032 (ohne Personal): Quelle und Abstände\n')
w('Regel B0 (DOKUPRAXIS): Ein Teilhaushalt folgt dem Trend des Realszenarios; davon ab gehen nur belegte Posten der Kapitel '
  '(Maßnahme, Entwicklung). Unbelegte Teile eines Kapitelpfads (Fortschreibung) bleiben im Block (Mischeffekt ausgeschlossen).\n')
r1, r2 = PARAMETER['raten']
w(f'Abstand = Vergleichswert − Szenario (+ frei / − verbraucht). Vergleich: Pfad {f(100 * r1)} % bzw. {f(100 * r2)} % je Jahr ab Plan 2027; '
  'Realszenario = Trend des Blocks.\n')
w(f'| Bereich | Quelle | Plan 2027 | 2032 realistisch | 2032 Best Case | zu {f(100 * r1)} % real / best | zu {f(100 * r2)} % real / best | '
  'zum Realszenario real / best |')
w('|---|---|---:|---:|---:|---:|---:|---:|')
zr, zb = FAELLE[('realistisch', True)], FAELLE[('best', True)]
tab = []
for name in sorted(zr['bereiche'], key=lambda x: -zr['bereiche'][x]['plan_2027']):
    a, b = zr['bereiche'][name], zb['bereiche'][name]
    p26, p35 = a['plan_2027'] + abs(a['plan_2027']) * ((1 + r1) ** 5 - 1), a['plan_2027'] + abs(a['plan_2027']) * ((1 + r2) ** 5 - 1)
    row = {'bereich': name, 'quelle': ', '.join(sorted(a['quellen'])), 'plan_2027': a['plan_2027'], 'real': a['pfad'][2032],
           'best': b['pfad'][2032], 'r1': (p26 - a['pfad'][2032], p26 - b['pfad'][2032]),
           'r2': (p35 - a['pfad'][2032], p35 - b['pfad'][2032]), 'trend': (a['trend'][2032] - a['pfad'][2032], b['trend'][2032] - b['pfad'][2032])}
    tab.append(row)
    w(f'| {name} | {row["quelle"]} | {f(row["plan_2027"])} | {f(row["real"])} | {f(row["best"])} | {f(row["r1"][0])} / {f(row["r1"][1])} | '
      f'{f(row["r2"][0])} / {f(row["r2"][1])} | {f(row["trend"][0])} / {f(row["trend"][1])} |')
pr, pb = zr['personal'][2032], zb['personal'][2032]
p27 = M['SZ'][S][2027]['PERS'] - M['SZ'][S][2027]['P10']
q26, q35 = p27 * (1 + r1) ** 5, p27 * (1 + r2) ** 5
w(f'| Personal (Querschnitt) | B1-a − Netto-Stopp T25 | {f(p27)} | {f(pr)} | {f(pb)} | {f(q26 - pr)} / {f(q26 - pb)} | {f(q35 - pr)} / {f(q35 - pb)} | '
  f'{f(PERSONAL["realistisch"][2032])} / {f(PERSONAL["best"][2032])} |')
bz = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
for p, k in KP.items():
    if p in prod:
        q = bz[prod[p]['bereich']]
        q[0] += float(k['real_mio']['2032']); q[1] += float(k['best_mio']['2032'])
        q[2] += BELEGT[p][0]['real']; q[3] += BELEGT[p][0]['best']
if bz:
    w('\nKapitelpfade 2032 zum Vergleich (roh, mit Fortschreibung) und belegte Posten:\n')
    w('| Bereich | Kapitelpfad 2032 real / best | davon belegt (Entlastung) real / best |')
    w('|---|---:|---:|')
    for n_, q in sorted(bz.items()):
        w(f'| {n_} | {f(q[0])} / {f(q[1])} | {f(q[2])} / {f(q[3])} |')
w(f'\n- Abgleich: Platzhalter + Personal ohne Netto-Stopp = Realszenario 2032 (Rest {f(ABGLEICH_2032, 2)}).')
w('- Ein Kapitelpfad ersetzt den Trend seines Produkts; Substanzerhalt (Bau, Schulen) zählt deshalb nur einmal. Den Mehrbedarf nach '
  'Straßenzustand (V-02) enthält kein Pfad.')
w('- Kreisumlage gestuft +4/+7/+10 ab 2028; Zins 3 % auf den ganzen Kassenkredit; Investitionsvariante wie Abschlussrechnung.')
w('\n## Bekannte Basisabweichungen (Korrektur mit dem gesammelten Basisstand)\n')
for t in PARAMETER['basis_korrekturen_offen']:
    w(f'- {t}')
with open(os.path.join(OUT, 'ABSCHLUSS_D_VORLAEUFIG.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
with open(os.path.join(OUT, 't19_abschluss_d.json'), 'w', encoding='utf-8') as fh:
    json.dump({'status': 'vorläufig, Rahmen', 'kapitelpfade': len(KP),
               'faelle': {f'{fl}|{"ku" if k else "ohne_ku"}': {g: {str(j): round(z[g][j], 3) for j in J} for g in ('ergebnis', 'ek', 'kk')}
                          for (fl, k), z in FAELLE.items()},
               'bereiche_2032': [{k: (round(v, 3) if isinstance(v, float) else [round(x, 3) for x in v] if isinstance(v, tuple) else v)
                                  for k, v in r.items()} for r in tab],
               'abgleich_2032': round(ABGLEICH_2032, 3), 'basis_korrekturen_offen': PARAMETER['basis_korrekturen_offen']},
              fh, ensure_ascii=False, indent=1)
print('Abschluss D (Rahmen):', {f'{fl} {"ku" if k else "ohne"}': round(z['ergebnis'][2032], 1) for (fl, k), z in FAELLE.items()},
      '| Abgleich', round(ABGLEICH_2032, 2))
