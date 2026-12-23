"""T19 – Zielpfad, Fall 3,5 % und Budgettabelle je Bereich (VORLÄUFIG; Auftrag 23.12.2026, Steuerungsseite 23.12.).

Bezugsgröße (Teil 1.1/1.2, Teil 6): Zuschussbedarf der Teilhaushalte 01–09 nach interner Leistungsverrechnung (Zeile 18),
inkl. Personal, Ausgangspunkt Plan 2027. Basis-Startjahr ist der Haushalt 2028 (2027 Wirkung 0).

1. Höchstes Wachstum je Jahr ab Start (2028/2029/2030) für Ausgleich 2032 (und Eigenkapital jedes Jahr ≥ 0):
   A wie Teil 1.2 mit Sparbündel und gestufter Kreisumlage; B ohne Bündel mit Kreisumlage; C ohne beides.
2. Fall 3,5 % (Zielpfad): Restlücke 2032 mit gestufter Kreisumlage und was Personal (T25), freiwillige Leistungen und
   Entgelte (Teil D Kultur) zusätzlich beitragen. Die 3,5 % gelten für den Zuschussbedarf VOR diesen Bündelmaßnahmen;
   alle übrigen Dämpfungen aus Teil D stecken in den 3,5 %.
3. Budgettabelle je Bereich (T33 produkte_zeitreihe.csv) ohne Personal; Personal als eine Querschnittszeile (T25).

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
GD = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen', 'grundlage', 'daten')
J = list(range(2028, 2033))

# ---------------------------------------------------------------------------------------------------------------
# PARAMETER (vorläufig) – nur hier ändern
# ---------------------------------------------------------------------------------------------------------------
PARAMETER = {
    'zielpfad': 0.035,                                    # Steuerungsseite 2: höchstens 3,5 % je Jahr ab 2028
    'ku_gestuft': [4, 4, 7, 7, 10],                       # Punkte im 1.–5. Jahr ab Start (Teil 1.2)
    'kultur_bereich': 'Kultur und freiwillige Leistungen',
    # erreichbares Wachstum je Jahr (%) ab Plan 2027, ohne Personal; None = offen (Steuerungsseite 2)
    'erreichbar': {
        'Hilfen zur Erziehung': (6.1, 'D07-HZE, korridor real_prozent'),        # Best Case: ERREICHBAR_BEST
        'ÖPNV und Schülerbeförderung': (3.5, 'T35 PR 401, ohne Personal 28,47 → 33,85'),
        'Kita': (-0.1, 'nur Rate, T36 vorläufig PR 400, Kapitelbasis mit Personal 17,84 → 17,74'),
        'Soziales': (3.0, 'T37 PR 402, ohne Personal, gilt nur für 12 Produkte mit 18,96; Rest offen'),
        'Kultur und freiwillige Leistungen': ('trend', 'Maßnahmen im Bündel, Abschnitt 2'),
    },
}
# Best Case der Bereiche mit Analyse (%/J ab Plan 2027): HzE D07 best_prozent; ÖPNV T35 PR 401 28,47 → 15,99 + 16,55
ERREICHBAR_BEST = {'Hilfen zur Erziehung': 4.5, 'ÖPNV und Schülerbeförderung': 2.7, 'Kita': -0.1, 'Soziales': 2.6}   # Kita: T36 ohne eigene Maßnahmen
PERSONAL = {f: {int(j): v for j, v in d.items()} for f, d in json.load(open(os.path.join(
    ROOT, 'analysen', 'szenarien', 'personal_t25.json'), encoding='utf-8')).items() if f != 'quelle'}
STARTS = (2028, 2029, 2030)
TEILBASIS = {'Soziales': 18.96}   # T37: Rate gilt nur für diesen Teil (Plan 2027 ohne Personal), Rest des Bereichs offen

with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(ROOT, 'gesamtanalyse', 'werkzeuge', 'erzeuge_6.py'), run_name='zielpfad')
M, S = G['M'], 'a'
Z27 = M['zuschuss_fach'](S, 2027)


def ku(start, j):
    k = j - start
    return 0 if k < 0 else PARAMETER['ku_gestuft'][min(k, 4)]


def lauf(g, start, mit_ku, buendel=False, extra=None):
    """Ergebnis und EK je Jahr: Zuschussbedarf TH 01–09 ab start höchstens +g je Jahr (Basis Vorjahr nach B1-a).
    buendel: Sparbündel Teil 1.2 (best_case_zus) vor dem Deckel. extra: weitere Entlastung je Jahr (vor Zins)."""
    basis = M['zuschuss_fach'](S, start - 1)
    erg, mehr = {}, 0.0
    for j in J:
        if buendel:
            zus = (M['best_case_zus'](dict(G['BEST_B'], stellen2022=False), g, S, j, start=start)
                   - PERSONAL['realistisch'].get(j - (start - 2028), 0.0))   # Personal nach T25 statt Stellen 2022
        elif j >= start:
            zus = min(basis * (1 + g) ** (j - start + 1), M['zuschuss_fach'](S, j))
        else:
            zus = M['zuschuss_fach'](S, j)
        dck = M['SZ'][S][j]['Z10X'] - M['SZ'][S][j]['P10'] + (ku(start, j) if mit_ku else 0) * M['punkt'](S, j)
        o = dck - zus + (extra or {}).get(j, 0.0)
        e = o - M['zins_kk'](j, mehr, o)
        mehr += M['erg_b0'](j) - e
        erg[j] = e
    ek = M['ek_pfad']({2026: M['SZ'][S][2026]['ERG'], 2027: M['SZ'][S][2027]['ERG'], **erg})
    return erg, ek


def buendel_umfang(j, d=0.035, start=2028):
    """Entlastung durch das Sparbündel im Jahr j (Start 2028, Deckel d): Regenschirm, freiwillige Leistungen, Entgelte, Personal T25."""
    z = M['zuschuss_fach'](S, 2027) * (1 + d) ** (j - 2027)
    return z - M['best_case_zus'](dict(G['BEST_B'], stellen2022=False), d, S, j, start=start) + PERSONAL['realistisch'].get(j, 0.0)


def suche(test):
    lo, hi = -0.2, 0.2
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if test(m) else (lo, m)
    return lo


def gmax(start, mit_ku, buendel=False):
    def ok_ek(g):
        e, k = lauf(g, start, mit_ku, buendel)
        return e[2032] >= 0 and min(k.values()) >= 0
    g1 = suche(lambda g: lauf(g, start, mit_ku, buendel)[0][2032] >= 0)
    g2 = suche(ok_ek)
    return {'ausgleich': g1, 'mit_ek': None if g2 <= -0.199 else g2}


TAB1 = {st: {'A': gmax(st, True, True), 'B': gmax(st, True), 'C': gmax(st, False)} for st in STARTS}

# 2 Fall 3,5 %
w_d = json.load(open(os.path.join(GD, 'wirkung.json'), encoding='utf-8'))
kb = w_d['bereiche'][PARAMETER['kultur_bereich']]
ab = json.load(open(os.path.join(OUT, 't19_abschluss.json'), encoding='utf-8'))['bereinigung_kultur_personal']
KULTUR = {'realistisch': {j: kb['real_mio'][str(j)] for j in J},
          'best': {j: kb['best_mio'][str(j)] - sum(b['abzug'][str(j)] for b in ab.values()) for j in J}}
FALL35 = {}
for fall in ('realistisch', 'best'):
    schritte = [('Zielpfad 3,5 % + Kreisumlage gestuft', {}),
                ('+ Personal (T25)', PERSONAL[fall]),
                ('+ freiwillige Leistungen und Entgelte (Teil D Kultur)', {j: PERSONAL[fall][j] + KULTUR[fall][j] for j in J})]
    FALL35[fall] = []
    for n_, x in schritte:
        e, k = lauf(PARAMETER['zielpfad'], 2028, True, extra=x)
        FALL35[fall].append({'schritt': n_, 'beitrag_2032': x.get(2032, 0.0), 'ergebnis_2032': e[2032], 'ek_2032': k[2032],
                             'ek_min': min(k.values())})
e0 = lauf(PARAMETER['zielpfad'], 2028, True)[0]
e_ohne_ku = lauf(PARAMETER['zielpfad'], 2028, False)[0]

# 3 Budgettabelle je Bereich
ber = {}
with open(os.path.join(GD, 'produkte_zeitreihe.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['groesse'] in ('zuschuss', 'personal'):
            b = ber.setdefault(r['bereich'], {'zuschuss': [0.0] * 3, 'personal': [0.0] * 3})
            for i, k in enumerate(('ist_2020', 'ist_2025', 'plan_2027')):
                b[r['groesse']][i] += float(r[k] or 0) / 1e6
g, n = PARAMETER['zielpfad'], 5
zeilen = []
for name, b in ber.items():
    o = [z - p for z, p in zip(b['zuschuss'], b['personal'])]     # Zuschuss ohne Personal
    if o[0] > 0 and o[1] > 0:
        t = (o[1] / o[0]) ** (1 / 5) - 1
        trend, tart = o[2] * (1 + t) ** n, f'{100 * t:.1f}'.replace('.', ',') + ' %'
    else:                                                          # Erträge > Sachkosten: lineare Fortschreibung
        t = (o[1] - o[0]) / 5
        trend, tart = o[2] + t * n, f'{t:+.2f}'.replace('.', ',').replace('-', '−') + ' Mio./J'
    pfad = o[2] + abs(o[2]) * ((1 + g) ** n - 1)
    e, q = PARAMETER['erreichbar'].get(name, (None, ''))
    if e == 'trend':                                               # Bündelmaßnahme: hier zum Trend, Wirkung in Abschnitt 2
        e = 100 * t if isinstance(t, float) and o[0] > 0 and o[1] > 0 else 0.0
    teil = TEILBASIS.get(name, o[2]) if e is not None else o[2]
    err = (teil + abs(teil) * ((1 + e / 100) ** n - 1) + (o[2] - teil) * (1 + g) ** n) if e is not None else None
    zeilen.append({'teil': teil, 'bereich': name, 'ist_2020': o[0], 'ist_2025': o[1], 'plan_2027': o[2], 'trend': tart, 'trend_2032': trend,
                   'pfad_2032': pfad, 'erreichbar_proz': e, 'quelle': q, 'erreichbar_2032': err,
                   'reserve': None if err is None else pfad - err})
zeilen.sort(key=lambda z: -z['plan_2027'])
P27 = sum(b['personal'][2] for b in ber.values())
p_fak = M['SZ'][S][2032]['PERS'] / M['SZ'][S][2027]['PERS']
pers = {'plan_2027': P27, 'trend_2032': P27 * p_fak, 'pfad_2032': P27 * (1 + g) ** n,
        'erreichbar_2032': P27 * p_fak}      # zum Trend: der Netto-Stopp schließt die Restlücke (Abschnitt 2), keine Reserve
pers['reserve'] = pers['pfad_2032'] - pers['erreichbar_2032']
PFAD_GESAMT = Z27 * (1 + g) ** n
bekannt = [z for z in zeilen if z['erreichbar_proz'] is not None]
uebrige = [z for z in zeilen if z['erreichbar_proz'] is None]
rest_basis = sum(z['plan_2027'] for z in uebrige) + sum(z['plan_2027'] - z['teil'] for z in bekannt)
rest_2032 = PFAD_GESAMT - pers['erreichbar_2032'] - sum(z['erreichbar_2032'] - (z['plan_2027'] - z['teil']) * (1 + g) ** n for z in bekannt)
g_rest = (rest_2032 / rest_basis) ** (1 / n) - 1
g_rest_ns = ((rest_2032 + PERSONAL['realistisch'][2032]) / rest_basis) ** (1 / n) - 1   # Netto-Stopp in den 3,5 %


# 4 Alles in einem: Netto-Stopp, Kultur und alle Maßnahmen innerhalb der Gesamtrate
def wachse(b, e):
    return b + abs(b) * ((1 + e / 100) ** n - 1)


def alles(gr, fall):
    """Was den offenen Bereichen 2032 bleibt, wenn TH 01–09 insgesamt um gr wächst (alles innerhalb der Rate)."""
    budget = Z27 * (1 + gr) ** n
    teile = {}
    for z in bekannt:
        if z['bereich'] == PARAMETER['kultur_bereich']:
            teile[z['bereich']] = z['trend_2032'] - KULTUR[fall][2032]
        else:
            e = z['erreichbar_proz'] if fall == 'realistisch' else ERREICHBAR_BEST[z['bereich']]
            teile[z['bereich']] = wachse(z['teil'], e)
    teile['Personal (Trend − Netto-Stopp T25)'] = pers['trend_2032'] - PERSONAL[fall][2032]
    rest = budget - sum(teile.values())
    return {'budget_2032': budget, 'teile': teile, 'offen_2032': rest, 'offen_wachstum': (rest / rest_basis) ** (1 / n) - 1}


o20 = sum(z['ist_2020'] for z in uebrige)
o25 = sum(z['ist_2025'] for z in uebrige)
RATEN = {'Ausgleich 2032 (B, Start 2028)': TAB1[2028]['B']['ausgleich'],
         'Ausgleich 2032 und EK ≥ 0 (B)': TAB1[2028]['B']['mit_ek'], 'Zielpfad 3,5 %': PARAMETER['zielpfad']}
ALLES = {}
for nr, gr in RATEN.items():
    e, k = lauf(gr, 2028, True)
    ALLES[nr] = {'rate': gr, 'ergebnis_2032': e[2032], 'ek_2032': k[2032], 'ek_min': min(k.values()),
                 'realistisch': alles(gr, 'realistisch'), 'best': alles(gr, 'best')}


def f(x, nd=1):
    if x is None:
        return 'offen'
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


def pz(x):
    return 'nicht erreichbar' if x is None else f(100 * x) + ' %'


L = []
w = L.append
w('# Zielpfad, Fall 3,5 % und Budgettabelle je Bereich – VORLÄUFIG\n')
w('Erzeugt von `analysen/szenarien/erzeuge_t19_zielpfad.py` (Auftrag 23.12.2026). Mio. EUR des jeweiligen Jahres. [M] Modell T19, '
  f'Realszenario B1-a. Bezugsgröße: Zuschussbedarf der Teilhaushalte 01–09 nach interner Leistungsverrechnung (Zeile 18), inkl. Personal: '
  f'Ist 2025 {f(M["zuschuss_fach"](S, 2025))}, Plan 2027 {f(Z27)}, Realszenario 2032 {f(M["zuschuss_fach"](S, 2032))} '
  f'({f(100 * ((M["zuschuss_fach"](S, 2032) / Z27) ** 0.2 - 1))} % je Jahr). Basis-Startjahr Haushalt 2028.\n')
w('## 1 Höchstes Wachstum je Jahr für den Ausgleich 2032\n')
w('Je Zelle: Ausgleich 2032 / zusätzlich Eigenkapital jedes Jahr ≥ 0.\n')
w('| Start (Basis: Zuschussbedarf Vorjahr) | A wie Teil 1.2: Sparbündel + KU gestuft | B ohne Bündel, KU gestuft | C ohne Bündel, ohne KU |')
w('|---|---:|---:|---:|')
for st, z in TAB1.items():
    w(f'| {st} ({f(M["zuschuss_fach"](S, st - 1))}) | ' + ' | '.join(f'{pz(z[k]["ausgleich"])} / {pz(z[k]["mit_ek"])}' for k in 'ABC') + ' |')
w('\n- A: Wachstum NACH dem Sparbündel (Personal nach T25 statt „Stellen wie 2022“, daher höher als Teil 1.2 vom 22.12.; Regenschirm −10 %, freiwillige Leistungen −25 %, Entgelte; rund ' + f'{buendel_umfang(2028):.0f} → {buendel_umfang(2032):.0f}' + ' Mio. EUR 2028 → 2032). '
  'Wer A nutzt, zählt Personal, freiwillige Leistungen und Entgelte nicht noch einmal als Dämpfung.')
w('- B: Grenze, wenn alle Maßnahmen als Dämpfung im Wachstum stecken. Kreisumlage +4/+7/+10 Punkte im 1./3./5. Jahr ab Start.\n')
w('## 2 Fall 3,5 % ab 2028\n')
w(f'Zuschussbedarf TH 01–09 wächst ab Plan 2027 um 3,5 % je Jahr; Ergebnis 2032 ohne Kreisumlage {f(e_ohne_ku[2032])}, mit gestufter '
  f'Kreisumlage {f(e0[2032])}. Danach kommen die Bündelmaßnahmen hinzu, die NICHT in den 3,5 % stecken:\n')
w('| Schritt | realistisch: Beitrag 2032 | Ergebnis 2032 | EK 2032 | Best Case: Beitrag 2032 | Ergebnis 2032 | EK 2032 |')
w('|---|---:|---:|---:|---:|---:|---:|')
for a, b in zip(FALL35['realistisch'], FALL35['best']):
    w(f'| {a["schritt"]} | {f(a["beitrag_2032"])} | {f(a["ergebnis_2032"])} | {f(a["ek_2032"])} | {f(b["beitrag_2032"])} | '
      f'{f(b["ergebnis_2032"])} | {f(b["ek_2032"])} |')
w('\n- Beitrag kumuliert je Schritt; Ergebnis mit Zinseffekt. Personal: T25-Jahrespfad (2027 = 0). Kultur: wirkung.json, Best Case '
  'ohne Personalanteil der 25-%-Kürzung (wie Abschlussrechnung).')
w('- Die übrigen Maßnahmen aus Teil D sind der Weg zu den 3,5 % und zählen nicht zusätzlich.\n')
w('## 3 Budgettabelle je Bereich (Zielpfad 3,5 %, Basis Plan 2027, ohne Personal)\n')
w('| Bereich | Ist 2020 | Ist 2025 | Plan 2027 | Trend 2020–25 | 2032 Trend | 2032 Zielpfad | erreichbar %/J | 2032 erreichbar | Reserve 2032 (+ frei / − verbraucht) |')
w('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for z in zeilen:
    er = (f(z['erreichbar_proz']) + ' (' + z['quelle'] + ')') if z['erreichbar_proz'] is not None else ('offen' + (' (' + z['quelle'] + ')' if z['quelle'] else ''))
    w(f'| {z["bereich"]} | {f(z["ist_2020"])} | {f(z["ist_2025"])} | {f(z["plan_2027"])} | {z["trend"]} | {f(z["trend_2032"])} | '
      f'{f(z["pfad_2032"])} | {er} | {f(z["erreichbar_2032"])} | {f(z["reserve"])} |')
w(f'| Personal (Querschnitt) | | | {f(pers["plan_2027"])} | B1-a | {f(pers["trend_2032"])} | {f(pers["pfad_2032"])} | '
  f'Trend | {f(pers["erreichbar_2032"])} | {f(pers["reserve"])} |')
w(f'| **Summe TH 01–09** | | | {f(Z27)} | | | {f(PFAD_GESAMT)} | | | |')
w(f'\n- Bekannte Bereiche und Personal: Reserve {f(sum(z["reserve"] for z in bekannt) + pers["reserve"])} '
  f'(davon Personal {f(pers["reserve"])}).')
w(f'- Für die Bereiche mit „offen“ (Plan 2027 ohne Personal {f(rest_basis)}) bleiben 2032 {f(rest_2032)}, das sind höchstens '
  f'{f(100 * g_rest, 2)} % je Jahr.')
w(f'- Zählt man den Netto-Stopp stattdessen in die 3,5 % (dann bleibt die Restlücke 2032 von {f(e0[2032])} offen), wären es '
  f'{f(100 * g_rest_ns, 2)} % je Jahr.')
w('- Zuschuss ohne Personal = Zuschuss − Personalaufwand des Produkts. Wo das negativ ist (Erträge decken mehr als die Sachkosten), '
  'Trend linear und Zielpfad auf den Betrag. Trend sonst geometrisch 2020–2025, ab Plan 2027 fortgeschrieben.')
w('- Personal: Plan 2027 der Produkte, Trend wie Realszenario (Personalaufwand B1-a). Netto-Stopp (T25) und Kultur/Entgelte sind '
  'Bündelmaßnahmen: Sie schließen die Restlücke des 3,5-%-Pfads (Abschnitt 2) und sind deshalb hier keine Reserve (keine Doppelzählung).')
w('- Erreichbare Werte: Übernommen ist nur die Rate je Jahr; die Kapitel rechnen auf ihrer Basis mit Personal (Klammer), die Tabelle wendet die Rate auf den Zuschuss ohne Personal an. Alle Kapitelwerte vorläufig. Sobald wirkung.json „kapitelpfade“ (ohne Personal) enthält, liest der Generator nur diese.')
w('\n## 4 Alles in einem (Netto-Stopp, Kultur und alle Maßnahmen innerhalb der Rate, nichts obendrauf)\n')
w(f'Offene Bereiche: {", ".join(z["bereich"] for z in uebrige)}. Zuschuss ohne Personal: Ist 2020 {f(o20)}, Ist 2025 {f(o25)} '
  f'({f(100 * ((o25 / o20) ** 0.2 - 1))} % je Jahr), Plan 2027 {f(rest_basis)}.\n')
w('| Gesamtrate TH 01–09 (KU gestuft) | Ergebnis 2032 | EK 2032 | EK niedrigster Stand | offen 2032 realistisch | offen %/J realistisch | offen 2032 Best Case | offen %/J Best Case |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
for nr, a in ALLES.items():
    w(f'| {nr}: {f(100 * a["rate"])} % | {f(a["ergebnis_2032"])} | {f(a["ek_2032"])} | {f(a["ek_min"])} | {f(a["realistisch"]["offen_2032"])} | '
      f'{f(100 * a["realistisch"]["offen_wachstum"])} % | {f(a["best"]["offen_2032"])} | {f(100 * a["best"]["offen_wachstum"])} % |')
t35 = ALLES['Zielpfad 3,5 %']
w('\nFestgelegt 2032 (realistisch / Best Case): ' + '; '.join(
    f'{k} {f(v)} / {f(t35["best"]["teile"][k])}' for k, v in t35['realistisch']['teile'].items()) + '.\n')
w('- Kita (T36): Die Entwicklung steht nur hier als erreichbarer Wert; das Realszenario bleibt unverändert (sonst doppelt, T36: 2,7 Mio. 2032).')
w('- Personal: Trend und Netto-Stopp stehen auf derselben Basis (Realszenario B1-a; T25 rechnet gegen diesen Trend).')
w('- Abschnitt 3 (−0,8 %) ist eine andere Lesart, nicht dieselbe Zahl: Dort schließen Netto-Stopp und Kultur zusätzlich die Lücke des '
  '3,5-%-Pfads. Hier zählen sie in der Rate; bei 3,5 % bleibt dann die Lücke 2032 offen, bei der Ausgleichsrate nicht.')
with open(os.path.join(OUT, 'ZIELPFAD_VORLAEUFIG.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')


def r(x):
    return round(x, 4) if isinstance(x, float) else x


# 5 Eine Zählweise (Regel „Einsparung ist die Bremse“, STEUERUNG/DOKUPRAXIS #466): Kennzahl ist allein das Wachstum des
#   Zuschussbedarfs TH 01–09 (nach ILV) je Jahr, alle Maßnahmen in der Rate, gestufte Kreisumlage ab Beginn; kein Bündel zusätzlich.
#   Rate ab Beginn auf den Zuschussbedarf des Vorjahres nach B1-a (vor Beginn gilt B1-a); Fall B dieser Datei.
def lauf_kk(g, start):
    """Wie lauf(g, start, mit_ku=True), zusätzlich Kassenkredit Jahresende und Zinsen 3 % je Jahr."""
    basis = M['zuschuss_fach'](S, start - 1)
    erg, kk, zins, mehr = {}, {}, {}, 0.0
    for j in J:
        zus = min(basis * (1 + g) ** (j - start + 1), M['zuschuss_fach'](S, j)) if j >= start else M['zuschuss_fach'](S, j)
        o = M['SZ'][S][j]['Z10X'] - M['SZ'][S][j]['P10'] + ku(start, j) * M['punkt'](S, j) - zus
        zins[j] = M['zins_kk'](j, mehr, o)
        erg[j] = o - zins[j]
        mehr += M['erg_b0'](j) - erg[j]
        kk[j] = max(0.0, mehr - M['inv_kasse_mehr'](j) - M['PLAN_BESTAND'][j])
    ek = M['ek_pfad']({2026: M['SZ'][S][2026]['ERG'], 2027: M['SZ'][S][2027]['ERG'], **erg})
    assert abs(erg[2032] - lauf(g, start, True)[0][2032]) < 1e-9
    return erg, ek, kk, zins


BEGINN = (2028, 2029, 2030, 2031)
EINE = {}
for st in BEGINN:
    gm = TAB1[st]['B'] if st in TAB1 else gmax(st, True)
    e35, k35, kk35, z35 = lauf_kk(PARAMETER['zielpfad'], st)
    EINE[str(st)] = {
        'noetig_ausgleich_2032': r(gm['ausgleich']),
        'noetig_ek_nie_negativ': None if gm['mit_ek'] is None else r(gm['mit_ek']),
        'bei_3_5': {'ergebnis_2032': r(e35[2032]), 'ek_2032': r(k35[2032]), 'ek_min': r(min(k35.values())),
                    'kassenkredit_jahresende': {str(j): r(kk35[j]) for j in J}, 'zinsen_kk': {str(j): r(z35[j]) for j in J}}}
REAL_RATE = (M['zuschuss_fach'](S, 2032) / Z27) ** 0.2 - 1


with open(os.path.join(OUT, 't19_zielpfad.json'), 'w', encoding='utf-8') as fh:
    json.dump({'status': 'vorläufig', 'zielpfad': PARAMETER['zielpfad'],
               'hoechstes_wachstum': {str(st): {k: {a: r(b) for a, b in v.items()} for k, v in z.items()} for st, z in TAB1.items()},
               'fall_3_5': {'ohne_ku_2032': r(e_ohne_ku[2032]), 'mit_ku_2032': r(e0[2032]),
                            'schritte': {f_: [{k: r(v) for k, v in s.items()} for s in x] for f_, x in FALL35.items()}},
               'bereiche': [{k: r(v) for k, v in z.items()} for z in zeilen], 'personal': {k: r(v) for k, v in pers.items()},
               'alles_in_einem': {nr: {'rate': r(a['rate']), 'ergebnis_2032': r(a['ergebnis_2032']), 'ek_2032': r(a['ek_2032']), 'ek_min': r(a['ek_min']), **{fl: {'offen_2032': r(a[fl]['offen_2032']), 'offen_wachstum': r(a[fl]['offen_wachstum'])} for fl in ('realistisch', 'best')}} for nr, a in ALLES.items()},
               'uebrige': {'basis_2027': r(rest_basis), 'budget_2032': r(rest_2032), 'wachstum': r(g_rest), 'wachstum_netto_stopp_im_pfad': r(g_rest_ns)},
               'eine_zaehlweise': {
                   'bezug': 'Wachstum des Zuschussbedarfs TH 01–09 nach ILV je Jahr; Rate ab Beginn auf den Zuschussbedarf des Vorjahres '
                            'nach Realszenario B1-a (vor Beginn B1-a); alle Maßnahmen innerhalb der Rate, kein Sparbündel zusätzlich; '
                            'Kreisumlage gestuft +4/+4/+7/+7/+10 Punkte ab Beginn; Zins 3 % auf den ganzen Kassenkredit (Regel #466)',
                   'realszenario_ohne_massnahmen': {'inhalt': 'B1-a, ohne Maßnahmen, ohne Kreisumlage; Wachstum Plan 2027 → 2032',
                                                    'wachstum': r(REAL_RATE), 'ergebnis_2032': r(M['SZ'][S][2032]['ERG'])},
                   'beginn': EINE}},
              fh, ensure_ascii=False, indent=1)
print('Zielpfad (vorläufig):', {st: {k: round(100 * z[k]['ausgleich'], 1) for k in 'ABC'} for st, z in TAB1.items()},
      '| 3,5 %:', round(e0[2032], 1), '| übrige', round(100 * g_rest, 2))
