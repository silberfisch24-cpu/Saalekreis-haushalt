"""T19 – Vorabrechnung Nebenziel Kassenkredite (Auftrag 22.12.2026): Kassenkredit je Jahr 2028–2032 für Realszenario,
Pakete 1–3, das realistische Bündel (Teil 1.2) nach Startjahr und Best Case B; was „vermeiden“ mindestens verlangt;
Abbau nach 2032. Nur Rechnung, keine Texte. Mio. EUR, Kassenkredit zum Jahresende [M].

Kassenkredit Ende j = max(0, kumulierter Mehrfehlbetrag ggü. Plan − Kassenvorteil Bundesmittel − Finanzmittelbestand Plan j)
(wie zins_kk in erzeuge_t19.py; Finanzmittelbestand HH2027_T1 S. 122, 2031/32 fortgeschrieben).

Aufruf: python3 -I analysen/szenarien/erzeuge_t19_kassenkredit.py
"""
import contextlib
import io
import json
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(ROOT, 'gesamtanalyse', 'werkzeuge', 'erzeuge_6.py'), run_name='kk')
M, BB, J, S = G['M'], G['BEST_B'], list(range(2028, 2033)), 'a'
P = M['PLAN_BESTAND']


def pfad(ohne):
    """ohne: Jahr -> Ergebnis ohne Kassenkreditzins. Rückgabe Ergebnis, Kassenkredit, Zins je Jahr."""
    erg, kk, zs, mehr = {}, {}, {}, 0.0
    for j in J:
        z = M['zins_kk'](j, mehr, ohne[j])
        erg[j] = ohne[j] - z
        mehr += M['erg_b0'](j) - erg[j]
        zs[j], kk[j] = z, max(0.0, mehr - M['inv_kasse_mehr'](j) - P[j])
    return erg, kk, zs


def ku_punkte(st, j, art):
    if art is None or j < st:
        return 0
    if art == 'frueh':
        return 10
    k = j - st
    return 4 if k < 2 else (7 if k < 4 else 10)   # gestuft wie Teil 1.2: +4 im Startjahr, +7 ab Start+2, +10 ab Start+4


def inv_zusatz(stufe):
    return lambda j: M['INV'][stufe].get(j, (0.0, 0.0))[0]


PERSONAL = {f: {int(j): v for j, v in d.items()} for f, d in json.load(open(os.path.join(
    ROOT, 'analysen', 'szenarien', 'personal_t25.json'), encoding='utf-8')).items() if f != 'quelle'}
BB_OHNE_STELLEN = dict(BB, stellen2022=False)      # Personal statt „Stellen wie 2022“ nach T25 (Prüfliste Nr. 14)


def buendel(st, d, ku='gestuft', inv='realistisch'):
    """Maßnahmen Best Case B ab Start st (Personal nach T25-Pfad, um st−2028 verschoben), Zuschussbedarf danach höchstens
    +d je Jahr, Kreisumlage nach ku."""
    o = {}
    for j in J:
        zus = M['best_case_zus'](BB_OHNE_STELLEN, d, S, j, start=st) - PERSONAL[inv].get(j - (st - 2028), 0.0)
        o[j] = (M['SZ'][S][j]['Z10X'] - M['SZ'][S][j]['P10'] + ku_punkte(st, j, ku) * M['punkt'](S, j) - zus
                + inv_zusatz(inv)(j))
    alt = M['A']['investitionen']
    M['A']['investitionen'] = {'realistisch': 'realistisch', 'best': 'Best Case'}[inv]   # Kassenvorteil der Variante im Zins
    try:
        return pfad(o)
    finally:
        M['A']['investitionen'] = alt


basis = {j: M['SZ'][S][j]['ERG'] + M['SZ'][S][j]['ZINS'] for j in J}
FAELLE = {'Plan HH 2027': ({j: M['erg_b0'](j) for j in J}, {j: max(0.0, -P[j]) for j in J}, {j: 0.0 for j in J}),
          'Realszenario ohne Maßnahmen': pfad(basis)}
for n, namen in M['PAKETE'].items():
    FAELLE[n.split(':')[0]] = pfad({j: basis[j] + M['paket_wirkung'](namen, j) for j in J})
for st in (2028, 2029, 2030):
    FAELLE[f'realistisch (Bündel 1.2, Personal T25), Start {st}'] = buendel(st, 0.035)
FAELLE['Best Case B mit Personal T25 (Deckel 2 %, ohne Kreisumlage)'] = buendel(2028, 0.02, ku=None, inv='best')


def hoechstes_d(ku):
    """Größtes Wachstum des Zuschussbedarfs nach Maßnahmen (Start 2028), bei dem 2028–2032 kein Kassenkredit entsteht."""
    lo, hi = -0.3, 0.2
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if max(buendel(2028, m, ku=ku)[1].values()) <= 0.05 else (lo, m)
    return lo, buendel(2028, lo, ku=ku)[0][2032]


VERMEIDEN = {'ohne Kreisumlage': hoechstes_d(None), 'Kreisumlage gestuft (+4/+7/+10)': hoechstes_d('gestuft'),
             'Kreisumlage +10 ab 2028': hoechstes_d('frueh')}


def f(x, nd=1):
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


L = []
w = L.append
w('# Vorabrechnung: Kassenkredite nach Szenario (Nebenziel „Kassenkredite vermeiden“)\n')
w('Stand 22.12.2026, Auftrag Auftraggeber 22.12.2026. Mio. EUR, Kassenkredit zum Jahresende. [M] Modell T19 (Realszenario mit '
  'Landeszuweisungen nach Trend und Bundesmitteln). Erzeugt von `erzeuge_t19_kassenkredit.py`.\n')
w('## 1 Kassenkredit je Fall [M]\n')
w('| Fall | ' + ' | '.join(str(j) for j in J) + ' | Höchststand (Jahr) | Zins 2028–2032 | Ergebnis 2032 | Abbau nach 2032 |')
w('|---|' + '---:|' * len(J) + '---|---:|---:|---|')
for n, (e, k, z) in FAELLE.items():
    hj = max(J, key=lambda j: k[j])
    if k[2032] <= 0.05:
        ab = 'kein Kassenkredit'
    elif e[2032] > 0:
        ab = f'rund {max(1, round(k[2032] / e[2032]))} Jahr(e) mit dem Überschuss 2032'
    else:
        ab = 'kein Abbau, wächst weiter'
    w(f'| {n} | ' + ' | '.join(f(k[j]) for j in J) + f' | {f(k[hj])} ({hj}) | {f(sum(z.values()))} | {f(e[2032])} | {ab} |')
w('\n## 2 Was „vermeiden“ verlangt (Start 2028, Maßnahmen des Best Case B) [M]\n')
w('| Kreisumlage | höchstes Wachstum des Zuschussbedarfs danach | Ergebnis 2032 | Hauptziel Ausgleich 2032 |')
w('|---|---:|---:|---|')
for n, (d, e32) in VERMEIDEN.items():
    w(f'| {n} | {f(100 * d)} % | {f(e32)} | {"erreicht" if e32 >= 0 else "verfehlt (Kassenkredit beginnt nach 2032)"} |')
w('\n## Annahmen\n')
w('- Realistisch = Bündel aus Teil 1.2: Maßnahmen des Best Case B (Stellen bis 2032 auf Stand 2022 über Abgänge, Regenschirm −10 %, '
  'freiwillige Leistungen −25 %, Entgelte nach Zieldeckung), danach Zuschussbedarf höchstens +3,5 % je Jahr, Kreisumlage +4/+7/+10 '
  'Punkte ab Start; Investitionsvariante realistisch (T19 S4d). Best Case B: Deckel 2 %, ohne Kreisumlage, Investitionsvariante Best Case.')
w('- Abweichung zu C-11, S4d und S6a (Best Case B 2032 +3,2 bzw. +4,4, Bündel 1.2 Start 2028 +17,6/+18,1): Dort zählt Personal als „Stellen wie 2022“; hier gilt der T25-Pfad (Netto-Stopp, 2032 14,4 bzw. 20,2), der mehr bringt. Die Bündelzeilen tragen deshalb den Zusatz „Personal T25“.')
w('- Pakete 1–3 wie T19 S6, ohne Kreisumlage. Zins 3 % auf den ganzen Kassenkredit (Jahresmittel), wie im Realszenario.')
w('- Auch der Plan braucht ab 2028 Kassenkredite (Finanzmittelbestand HH2027_T1 S. 122), unter anderem für die Tilgung der '
  'Investitionskredite; „vermeiden“ heißt deshalb besser als der Plan.')
w('- Abbau nach 2032: Überschuss 2032 bleibt gleich, ohne weitere Zinsersparnis [A]. Plan: Zinsen für Kassenkredite sind nicht veranschlagt (0,0).')
with open(os.path.join(OUT, 'KASSENKREDIT_VORAB.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
with open(os.path.join(OUT, 't19_kassenkredit.json'), 'w', encoding='utf-8') as fh:
    json.dump({'faelle': {n: {'kassenkredit': {j: round(k[j], 2) for j in J}, 'zins': {j: round(z[j], 2) for j in J},
                              'ergebnis': {j: round(e[j], 2) for j in J}} for n, (e, k, z) in FAELLE.items()},
               'vermeiden_hoechstes_wachstum_pct': {n: round(100 * d, 2) for n, (d, _) in VERMEIDEN.items()}},
              fh, ensure_ascii=False, indent=1)
print({n: round(v[1][2032], 1) for n, v in FAELLE.items()})
print({n: round(100 * d, 1) for n, (d, _) in VERMEIDEN.items()})
