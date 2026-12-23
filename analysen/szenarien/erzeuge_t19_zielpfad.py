"""T19 – Zielpfad und Budgettabelle je Bereich (VORLÄUFIG; Auftrag 23.12.2026).

1. Zielpfad: höchstes Wachstum je Jahr des Zuschussbedarfs der Teilhaushalte 01–09 (inkl. Personal), bei dem
   das Ergebnis 2032 ausgeglichen und das Eigenkapital in keinem Jahr negativ ist. Basis Realszenario B1-a
   (Deckungsmittel TH 10, Kassenkreditzins 3 % wie T19). Je ohne und mit gestufter Kreisumlage (+4/+7/+10 ab 2028),
   Start 2027 (Basis Ist 2026 = B1-a 2026, Deckel ab 2027) und Start 2028 (Basis 2027, Deckel ab 2028).
2. Budgettabelle je Bereich (T33 produkte_zeitreihe.csv): Zuschuss Ist 2020/2025, Plan 2027, Trend 2020–2025 %/J,
   2032 nach Trend und nach Zielpfad, Differenz; erreichbares Wachstum aus den Analysen (sonst „offen“);
   Reserve, die Bereiche über dem Pfad verbrauchen, und Wachstum, das den übrigen bleibt.

Personal: Die Zuschüsse enthalten Personal zum Trend. Der Netto-Stopp (T25) steht EINMAL als eigene Zeile
(bereichsübergreifend) und vergrößert die Reserve; erreichbare Werte der Bereiche gelten ohne Personalmaßnahmen.

Aufruf: python3 -I analysen/szenarien/erzeuge_t19_zielpfad.py
"""
import contextlib
import csv
import io
import json
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
ZR = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen', 'grundlage', 'daten', 'produkte_zeitreihe.csv')

# ---------------------------------------------------------------------------------------------------------------
# PARAMETER (vorläufig) – nur hier ändern
# ---------------------------------------------------------------------------------------------------------------
PARAMETER = {
    'ku_gestuft': {2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10},
    'tabelle_variante': ('mit Kreisumlage', 2027),   # ohne Sparbündel; Start 2027 = Basis 2026     # welcher Zielpfad in die Budgettabelle geht
    # Personal-Netto-Stopp T25 (Personalstrategie_2027_Jahrespfad.csv), Entlastung 2032 gegen Trend, realistisch
    'netto_stopp_2032': 14.39,
    # erreichbares Wachstum je Jahr (%) ab 2027 ohne Personalmaßnahmen, Stand der Analysen; None = offen
    'erreichbar': {
        'Hilfen zur Erziehung': (6.1, 'D07-HZE korridor real_prozent'),
        'ÖPNV und Schülerbeförderung': (None, 'T35'),
        'Kita': (None, 'T36'),
        'Soziales': (None, 'T37'),
    },
}
J = list(range(2028, 2033))

with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(ROOT, 'gesamtanalyse', 'werkzeuge', 'erzeuge_6.py'), run_name='zielpfad')
M, S = G['M'], 'a'


def ku_stufe(start, j):
    """Gestufte Kreisumlage relativ zum Start (Teil 1.2), frühestens ab 2028 (Satzung 2027 steht)."""
    k = j - max(start, 2028)
    return 0 if k < 0 else PARAMETER['ku_gestuft'][2028 + min(k, 4)]


def lauf(g, start, ku, buendel=False):
    """Ergebnis und EK je Jahr, wenn der Zuschussbedarf TH 01–09 ab start höchstens um g je Jahr wächst.
    buendel=True: wie Teil 1.2 zusätzlich Sparbündel Best Case B (best_case_zus) vor dem Deckel."""
    basis = M['zuschuss_fach'](S, start - 1)
    erg, mehr = {}, 0.0
    for j in range(2027, 2033):
        if buendel:
            zus = M['best_case_zus'](G['BEST_B'], g, S, j, start=start)
        else:
            zus = min(basis * (1 + g) ** (j - start + 1), M['zuschuss_fach'](S, j)) if j >= start else M['zuschuss_fach'](S, j)
        if j == 2027:
            erg[j] = M['SZ'][S][j]['ERG'] + M['zuschuss_fach'](S, j) - zus
            mehr = M['erg_b0'](j) - erg[j]
            continue
        dck = M['SZ'][S][j]['Z10X'] - M['SZ'][S][j]['P10'] + ((ku_stufe(start, j) if ku else 0) * M['punkt'](S, j))
        e = dck - zus - M['zins_kk'](j, mehr, dck - zus)
        mehr += M['erg_b0'](j) - e
        erg[j] = e
    ek = M['ek_pfad']({2026: M['SZ'][S][2026]['ERG'], **erg})
    return erg, ek


def gmax(start, ku, buendel=False):
    def ok(g):
        e, k = lauf(g, start, ku, buendel)
        return e[2032] >= 0 and min(k[j] for j in range(2027, 2033)) >= 0
    lo, hi = -0.2, 0.2
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if ok(m) else (lo, m)
    e, k = lauf(lo, start, ku, buendel)
    nur_erg = lo
    lo2, hi2 = -0.2, 0.2
    for _ in range(60):
        m = (lo2 + hi2) / 2
        lo2, hi2 = (m, hi2) if lauf(m, start, ku, buendel)[0][2032] >= 0 else (lo2, m)
    return {'g': lo, 'g_nur_ausgleich': lo2, 'bindend': 'Eigenkapital' if lo2 > lo + 1e-6 else 'Ausgleich 2032',
            'erg_2032': e[2032], 'ek_min': min(k[j] for j in range(2027, 2033)), 'ek_2032': k[2032],
            'basis': M['zuschuss_fach'](S, start - 1)}


KU = {'ohne Kreisumlage': False, 'mit Kreisumlage': True}
STARTS = (2027, 2028, 2029, 2030)
ZP = {(n, st): gmax(st, ku) for n, ku in KU.items() for st in STARTS}
ZB = {st: gmax(st, True, True) for st in STARTS}   # Teil 1.2: mit Sparbündel Best Case B + gestufter KU

# Bereiche aus T33
ber = {}
with open(ZR, encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['groesse'] not in ('zuschuss', 'personal'):
            continue
        b = ber.setdefault(r['bereich'], {'zuschuss': [0.0] * 4, 'personal': [0.0] * 4})
        for i, k in enumerate(('ist_2020', 'ist_2025', 'plan_2027', 'plan_2026')):
            b[r['groesse']][i] += float(r[k] or 0) / 1e6

g_tab = ZP[PARAMETER['tabelle_variante']]['g']
n_tab = 2032 - PARAMETER['tabelle_variante'][1] + 1
BJ = PARAMETER['tabelle_variante'][1] - 1                 # Basisjahr der Budgettabelle
IB = 3 if BJ == 2026 else 2
Z27 = M['zuschuss_fach'](S, 2027)
ZB_ = M['zuschuss_fach'](S, BJ)
pfad_2032 = ZB_ * (1 + g_tab) ** n_tab
zeilen = []
for name, b in sorted(ber.items(), key=lambda x: -x[1]['zuschuss'][2]):
    z20, z25, z27 = b['zuschuss'][0], b['zuschuss'][1], b['zuschuss'][IB]
    t = (z25 / z20) ** (1 / 5) - 1 if z20 > 0 and z25 > 0 else None
    trend = z27 * (1 + t) ** n_tab if t is not None else None
    pfad = z27 * (1 + g_tab) ** n_tab
    e, quelle = PARAMETER['erreichbar'].get(name, (None, ''))
    err = z27 * (1 + e / 100) ** n_tab if e is not None else None
    zeilen.append({'bereich': name, 'ist_2020': z20, 'ist_2025': z25, 'plan_2027': z27, 'personal_2027': b['personal'][IB],
                   'trend_proz': None if t is None else 100 * t, 'trend_2032': trend, 'pfad_2032': pfad,
                   'differenz': None if trend is None else trend - pfad, 'erreichbar_proz': e, 'erreichbar_quelle': quelle,
                   'erreichbar_2032': err, 'reserve_verbrauch': (err - pfad) if err is not None and err > pfad else 0.0})
bekannt = [z for z in zeilen if z['erreichbar_proz'] is not None]
verbrauch = sum(z['reserve_verbrauch'] for z in zeilen)
rest_basis = ZB_ - sum(z['plan_2027'] for z in bekannt)
rest_2032 = pfad_2032 + PARAMETER['netto_stopp_2032'] - sum(z['erreichbar_2032'] for z in bekannt)
g_rest = (rest_2032 / rest_basis) ** (1 / n_tab) - 1


def f(x, nd=1):
    if x is None:
        return 'offen'
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


L = []
w = L.append
w('# Zielpfad und Budgettabelle je Bereich – VORLÄUFIG\n')
w('Erzeugt von `analysen/szenarien/erzeuge_t19_zielpfad.py` (Auftrag 23.12.2026). Mio. EUR des jeweiligen Jahres. [M] Modell. '
  'Bezugsgröße: Zuschussbedarf der Teilhaushalte 01–09 inkl. Personal (Ist 2025 ' + f(M['zuschuss_fach'](S, 2025)) +
  f', Plan 2027 {f(Z27)}; Realszenario B1-a 2032 {f(M["zuschuss_fach"](S, 2032))}, das sind '
  f'{f(100 * ((M["zuschuss_fach"](S, 2032) / Z27) ** (1 / 5) - 1))} % je Jahr ab 2027). Ziele: Ergebnis 2032 ≥ 0 und Eigenkapital jedes Jahr ≥ 0.\n')
w('## 1 Höchstes Wachstum je Jahr\n')
w('Je Spalte: Ausgleich 2032 / zusätzlich Eigenkapital jedes Jahr ≥ 0. „nicht erreichbar“: Eigenkapital ist schon vor dem Start negativ.\n')
w('| Start (Basisjahr, Zuschussbedarf) | A wie Teil 1.2: Sparbündel + KU gestuft | B ohne Bündel, KU gestuft | C ohne Bündel, ohne KU |')
w('|---|---:|---:|---:|')


def zelle(z):
    eg = 'nicht erreichbar' if z['g'] <= -0.199 else f(100 * z['g'], 1) + ' %'
    return f(100 * z['g_nur_ausgleich'], 1) + ' % / ' + eg


for st in STARTS:
    w(f'| {st} ({st - 1}: {f(ZB[st]["basis"])}) | {zelle(ZB[st])} | {zelle(ZP[("mit Kreisumlage", st)])} | {zelle(ZP[("ohne Kreisumlage", st)])} |')
w('\n- Bezugsgröße wie Teil 1.1/1.2: Zuschussbedarf der Teilhaushalte 01–09 nach interner Leistungsverrechnung (Zeile 18, „Kosten der '
  'Fachbereiche“), inkl. Personal; Start = erstes Jahr mit Deckel, Wachstum je Jahr ab dem Basisjahr.')
w('- Kreisumlage gestuft +4/+7/+10 Punkte im 1./3./5. Jahr, frühestens ab 2028 (Satzung 2027 steht).')
w('- Spalte A = Rechnung Teil 1.2 (Sparbündel Best Case B: Stellen wie 2022, Regenschirm −10 %, freiwillige Leistungen −25 %, '
  'Entgelte nach Zieldeckung; rund 17 → 27 Mio. EUR). Die Grenze gilt für das Wachstum NACH dem Bündel. Wer Spalte A nutzt, darf '
  'Netto-Stopp (Personal), Kürzungen freiwilliger Leistungen und Entgelte aus Teil D nicht noch einmal als Dämpfung zählen.')
w('- Spalte B = Grenze für das Gesamtwachstum, wenn ALLE Maßnahmen (Teil D, Personal) als Dämpfung zählen. Sie ist die Grundlage der '
  'Budgettabelle.\n')
nv, st = PARAMETER['tabelle_variante']
w(f'## 2 Budgettabelle je Bereich (Spalte B, Start {st}, Basis {BJ}: {f(100 * g_tab, 2)} %/J, Eigenkapital ≥ 0)\n')
w('| Bereich | Ist 2020 | Ist 2025 | Basis | davon Personal | Trend 2020–25 %/J | 2032 Trend | 2032 Zielpfad | Differenz | erreichbar %/J | verbraucht Reserve |')
w('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for z in zeilen:
    w(f'| {z["bereich"]} | {f(z["ist_2020"])} | {f(z["ist_2025"])} | {f(z["plan_2027"])} | {f(z["personal_2027"])} | {f(z["trend_proz"])} | '
      f'{f(z["trend_2032"])} | {f(z["pfad_2032"])} | {f(z["differenz"])} | '
      f'{f(z["erreichbar_proz"]) + (" (" + z["erreichbar_quelle"] + ")" if z["erreichbar_quelle"] else "") if z["erreichbar_proz"] is not None else "offen" + (" (" + z["erreichbar_quelle"] + ")" if z["erreichbar_quelle"] else "")} | '
      f'{f(z["reserve_verbrauch"]) if z["erreichbar_proz"] is not None else "–"} |')
sp = [sum(z[k] for z in zeilen if z[k] is not None) for k in ('ist_2020', 'ist_2025', 'plan_2027', 'personal_2027', 'trend_2032', 'pfad_2032')]
w(f'| **Summe** | {f(sp[0])} | {f(sp[1])} | {f(sp[2])} | {f(sp[3])} | | {f(sp[4])} | {f(sp[5])} | {f(sp[4] - sp[5])} | | {f(verbrauch)} |')
w(f'| Netto-Stopp Personal (T25, alle Bereiche einmal) | | | | | | | | | | −{f(PARAMETER["netto_stopp_2032"])} |')
w(f'\n- Realszenario B1-a 2032: {f(M["zuschuss_fach"](S, 2032))}; die Summe „2032 Trend“ rechnet je Bereich mit dem eigenen '
  'Trend ab dem Basisjahr und weicht deshalb ab.')
w(f'- Bereiche mit bekanntem erreichbarem Wachstum über dem Pfad verbrauchen {f(verbrauch)} Reserve; der Netto-Stopp schafft '
  f'{f(PARAMETER["netto_stopp_2032"])}.')
w(f'- Für die übrigen Bereiche (Basis {f(rest_basis)}) bleiben 2032 {f(rest_2032)}, das sind höchstens {f(100 * g_rest, 2)} % je Jahr '
  '(inkl. Personal zum Trend; Bereiche mit „offen“ zählen hier mit).')
w('- Start 2027 heißt: Der Zuschussbedarf 2027 darf höchstens ' + f(ZB_ * (1 + g_tab)) + ' betragen (Plan 2027: ' + f(Z27) + '), '
  'also Gegensteuern schon im laufenden Jahr.')
w('- Trend in % je Jahr 2020–2025 (geometrisch); 2032 Trend und Zielpfad je ab dem Basisjahr (Plan); erreichbares Wachstum ebenso.')
with open(os.path.join(OUT, 'ZIELPFAD_VORLAEUFIG.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
with open(os.path.join(OUT, 't19_zielpfad.json'), 'w', encoding='utf-8') as fh:
    json.dump({'status': 'vorläufig', 'parameter': {k: (v if k != 'erreichbar' else {a: list(b) for a, b in v.items()})
                                                    for k, v in PARAMETER.items()},
               'mit_buendel_teil_1_2': {str(st): {k: round(v, 5) if isinstance(v, float) else v for k, v in z.items()} for st, z in ZB.items()},
               'zielpfad': {f'{n}|{st}': {k: round(v, 5) if isinstance(v, float) else v for k, v in z.items()} for (n, st), z in ZP.items()},
               'bereiche': [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in z.items()} for z in zeilen],
               'reserve': {'verbrauch': round(verbrauch, 3), 'netto_stopp': PARAMETER['netto_stopp_2032'],
                           'uebrige_basis_2027': round(rest_basis, 3), 'uebrige_2032': round(rest_2032, 3),
                           'uebrige_wachstum_proz': round(100 * g_rest, 3)}},
              fh, ensure_ascii=False, indent=1)
print('Zielpfad (vorläufig):', {f'{n} {st}': round(100 * z['g'], 2) for (n, st), z in ZP.items()}, '| übrige', round(100 * g_rest, 2))
