"""T19 – Automatische Abschlussrechnung (VORLÄUFIG; Auftrag 22.12.2026, nur Logik, keine Endzahlen, keine Texte).

Je Jahr 2028–2032, Fälle realistisch und Best Case:
  Lücke im Realszenario (B1-a) → Maßnahmen Teil D (wirkung.json, T33) + Personal (T25) + Investitionsvariante (S4d)
  + Kreisumlage → Zinseffekt → was noch fehlt; dazu Eigenkapital und Kassenkredit (Höchststand, Ende 2032).

Eingänge (ein Lauf erneuert alles):
- gesamtanalyse/D_einzelanalysen/grundlage/daten/wirkung.json (T33; Mio. EUR des jeweiligen Jahres, ohne Personal, ausgenommen
  die übernommenen Pfade aus TH 05 und Hilfen zur Erziehung)
- PARAMETER unten (Personal T25, Kreisumlage, Investitionsvariante) – die einzige Stelle für Modellparameter.

Doppelzählung: Kultur und Hilfen zur Erziehung stehen einmal in wirkung.json (Übernahme) und werden nicht erneut gerechnet.
Die Kürzung um 25 % im Best Case der Kultur (pfad_kuerzung_best in TH05/daten/D05-*.json) enthält Personal; dessen Anteil
(Personalaufwand / ordentliche Aufwendungen Ist 2025 des Produkts) wird abgezogen, weil Personal über T25 zählt. Die Wirkung
Hilfen zur Erziehung bleibt ganz: Die Fallsteuerung ist vom Stellenstopp T25 ausgenommen.

Aufruf: python3 -I analysen/szenarien/erzeuge_t19_abschluss.py [<wirkung.json> <Ausgabeordner>]
Ohne Argumente liest der Lauf die Datei im Repo; fehlt sie (T33 noch nicht gemergt), meldet die Ausgabe nur das.
"""
import contextlib
import io
import json
import os
import runpy
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
TEIL_D = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen')
WIRKUNG = os.path.join(TEIL_D, 'grundlage', 'daten', 'wirkung.json')
if len(sys.argv) == 3:   # Vorschau außerhalb des Repos: <wirkung.json> <Ausgabeordner>
    WIRKUNG, OUT = sys.argv[1], sys.argv[2]
J = list(range(2028, 2033))

# ---------------------------------------------------------------------------------------------------------------
# PARAMETER (vorläufig) – nur hier ändern
# ---------------------------------------------------------------------------------------------------------------
PARAMETER = {
    # Personal T25: Netto-Stopp ab 01.04.2027 (Wahl Auftraggeber 22.12.2026), Wirkung gegen den Trend des Realszenarios.
    # Nur 2032 liegt vor (/mnt/project-files/t25/varianten/Personalstrategie_2027_2026-12-22.md): realistisch 12,5 + 1,9,
    # Best Case 20,2. Bis T25 Jahreswerte liefert: gleichmäßiger Anstieg 2028→2032 [A].
    'personal_2032': {'realistisch': 12.5 + 1.9, 'best': 20.2},
    # Jahrespfad T25 aus analysen/szenarien/personal_t25.json (gemeinsam mit Kassenkredit und Zielpfad)
    'personal_jahre': {f: {int(j): v for j, v in d.items()} for f, d in json.load(open(os.path.join(
        ROOT, 'analysen', 'szenarien', 'personal_t25.json'), encoding='utf-8')).items() if f != 'quelle'},
    # Kreisumlage: Punkte je Jahr (1 Punkt = 1 % der Umlagegrundlagen, wächst mit der Umlage; T19 punkt()).
    'kreisumlage_punkte': {'realistisch': {2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10},   # gestuft wie Teil 1.2
                           'realistisch ohne Kreisumlage': {2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0},
                           'best': {2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0},
                           'best mit Kreisumlage': {2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10}},
    'kreisumlage_hoechstens': 10,    # Ziel Teil 2: nie mehr als 10 Punkte
    # Investitionen (T19 S4d): zusätzlich zur Basis (Bundesmittel), Ergebnis- und Kassenwirkung
    'investitionen': {'realistisch': 'realistisch', 'best': 'Best Case'},
}
FALL = {'realistisch': 'real_mio', 'best': 'best_mio'}
BASIS = {'realistisch': 'realistisch', 'realistisch ohne Kreisumlage': 'realistisch', 'best': 'best', 'best mit Kreisumlage': 'best'}   # Fall -> Maßnahmen/Personal/Investitionen

with contextlib.redirect_stdout(io.StringIO()):
    M = runpy.run_path(os.path.join(ROOT, 'analysen', 'szenarien', 'erzeuge_t19.py'), run_name='abschluss')['b1'].__globals__
S = 'a'


def jahrwerte(d):
    return {int(j): float(v) for j, v in (d or {}).items()}


def personal(fall):
    if PARAMETER['personal_jahre']:
        return {j: PARAMETER['personal_jahre'][BASIS[fall]][j] for j in J}
    v = PARAMETER['personal_2032'][BASIS[fall]]
    return {j: v * (j - 2027) / 5 for j in J}


def personalanteil(produkt):
    """Personalaufwand (Z. 10, 11) / ordentliche Aufwendungen (Z. 17), Ist 2025 des Produkts (HH2027_T1)."""
    c = sqlite3.connect(os.path.join(ROOT, 'db', 'haushalt.sqlite'))
    z = dict(c.execute("select zeile_nr, sum(betrag_eur) from wert where plan='Ergebnisplan' and ebene='produkt' and jahr=2025 "
                       "and art='Ergebnis' and produkt_nr=? and zeile_nr in (10, 11, 17) group by zeile_nr", (produkt,)))
    auf = z.get(17) or 0.0
    return min(1.0, ((z.get(10) or 0.0) + (z.get(11) or 0.0)) / auf) if auf else 0.0


def massnahmen_d():
    """Maßnahmen Teil D je Fall und Jahr, Best Case um das Personal in der Kultur-Kürzung bereinigt."""
    if not os.path.exists(WIRKUNG):
        return None, None, {}
    w = json.load(open(WIRKUNG, encoding='utf-8'))
    summe = {f: jahrwerte(w['gesamt'][k]) for f, k in FALL.items()}
    bereinigung = {}
    for h in w['hebel']:
        if h['hebelart'] != 'Übernahme' or h['bereich'] == 'Hilfen zur Erziehung':
            continue
        datei = os.path.join(TEIL_D, 'TH05', 'daten', f"D05-{h['produkt']}.json")
        if not os.path.exists(datei):
            continue
        kuerz = jahrwerte(json.load(open(datei, encoding='utf-8'))['hebel'].get('pfad_kuerzung_best'))
        if kuerz:
            a = personalanteil(h['produkt'])
            bereinigung[h['produkt']] = {'anteil_personal': round(a, 3), 'abzug': {j: a * kuerz.get(j, 0.0) for j in J}}
    for j in J:
        summe['best'][j] -= sum(b['abzug'][j] for b in bereinigung.values())
    return w, summe, bereinigung


def rechnen(fall, d_massn):
    """Ergebnis, Kassenkredit, Zins je Jahr mit allen Maßnahmen des Falls."""
    alt = M['A']['investitionen']
    M['A']['investitionen'] = PARAMETER['investitionen'][BASIS[fall]]
    try:
        pers = personal(fall)
        inv = {j: M['inv'](j, 0) - M['inv'](j, 0, 'Realszenario (Bundesmittel)') for j in J}
        ku = {j: min(PARAMETER['kreisumlage_punkte'][fall][j], PARAMETER['kreisumlage_hoechstens']) * M['punkt'](S, j) for j in J}
        zeilen, mehr = {}, 0.0
        for j in J:
            ohne = M['SZ'][S][j]['ERG'] + M['SZ'][S][j]['ZINS'] + d_massn[j] + pers[j] + inv[j] + ku[j]
            zins = M['zins_kk'](j, mehr, ohne)
            e = ohne - zins
            mehr += M['erg_b0'](j) - e
            zeilen[j] = {'luecke': -M['SZ'][S][j]['ERG'], 'teil_d': d_massn[j], 'personal': pers[j], 'investitionen': inv[j],
                         'kreisumlage': ku[j], 'zinseffekt': M['SZ'][S][j]['ZINS'] - zins, 'ergebnis': e,
                         'kassenkredit': max(0.0, mehr - M['inv_kasse_mehr'](j) - M['PLAN_BESTAND'][j])}
        ek = M['ek_pfad']({j: (M['SZ'][S][j]['ERG'] if j <= 2027 else zeilen[j]['ergebnis']) for j in range(2026, 2033)})
        for j in J:
            zeilen[j]['eigenkapital'] = ek[j]
        return zeilen
    finally:
        M['A']['investitionen'] = alt


def f(x, nd=1):
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


W, MASSN, BEREINIGUNG = massnahmen_d()
L = []
w = L.append
w('# Abschlussrechnung – VORLÄUFIG (nur Logik, Werte noch nicht abgenommen)\n')
w('\n> **Überholt, Zahlen nicht verwenden.** Maßgeblich ist die Hauptrechnung Abschluss D nach DOKUPRAXIS B0 (Kapitelpfade).\n')
w('Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss.py`, Auftrag 22.12.2026. Mio. EUR des jeweiligen Jahres. [M] Modell; '
  'Eingänge: Teil D `grundlage/daten/wirkung.json` (T33, vorläufig), Personal T25 (Netto-Stopp ab 04/2027), Investitionen T19 S4d, '
  'Realszenario B1-a (T19). Ein Lauf erneuert alles.\n')
ERG = {}
if MASSN is None:
    w('**Eingang fehlt:** `gesamtanalyse/D_einzelanalysen/grundlage/daten/wirkung.json` liegt noch nicht vor (T33). '
      'Keine Rechnung.\n')
else:
    for fall in BASIS:
        z = ERG[fall] = rechnen(fall, MASSN[BASIS[fall]])
        hj = max(J, key=lambda j: z[j]['kassenkredit'])
        w(f'## Fall {fall} (vorläufig)\n')
        w('| | ' + ' | '.join(str(j) for j in J) + ' |')
        w('|---|' + '---:|' * len(J))
        for k, n in (('luecke', 'Lücke im Realszenario (Fehlbetrag B1-a)'), ('teil_d', 'Maßnahmen Teil D (ohne Personal)'),
                     ('personal', 'Personal (T25)'), ('investitionen', 'Investitionen über Bundesmittel hinaus (S4d)'),
                     ('kreisumlage', 'Kreisumlage'), ('zinseffekt', 'Zinseffekt Kassenkredit'),
                     ('ergebnis', 'Ergebnis mit allen Maßnahmen (− = fehlt noch)'), ('eigenkapital', 'Eigenkapital 31.12.'),
                     ('kassenkredit', 'Kassenkredit 31.12.')):
            w(f'| {n} | ' + ' | '.join(f(z[j][k]) for j in J) + ' |')
        pkt = {j: PARAMETER['kreisumlage_punkte'][fall][j] for j in J}
        w(f'\nKreisumlage-Punkte: ' + ', '.join(f'{j}: {pkt[j]}' for j in J) +
          f'. Kassenkredit: Höchststand {f(z[hj]["kassenkredit"])} ({hj}), Ende 2032 {f(z[2032]["kassenkredit"])}. '
          f'Noch fehlend 2032: {f(max(0.0, -z[2032]["ergebnis"]))}, das sind {f(max(0.0, -z[2032]["ergebnis"]) / M["punkt"](S, 2032))} '
          'weitere Hebesatzpunkte.\n')
    w('## Bereinigung Personal in der Kultur-Kürzung (Best Case)\n')
    w('| Produkt | Personalanteil Ist 2025 | Abzug 2032 |')
    w('|---|---:|---:|')
    for p, b in sorted(BEREINIGUNG.items()):
        w(f'| {p} | {f(100 * b["anteil_personal"])} % | {f(b["abzug"][2032], 3)} |')
    w('\n## Annahmen (vorläufig)\n')
    w(f'- Teil D: `gesamt` aus wirkung.json ({W.get("status", "")}); Kultur und Hilfen zur Erziehung einmal als Übernahme, '
      'nicht erneut gerechnet. Hilfen zur Erziehung ohne Personalabzug (Fallsteuerung vom Stopp ausgenommen).')
    w('- Personal T25: Jahrespfad Netto-Stopp ab 04/2027 (realistisch 14,4, Best Case 20,2 im Jahr 2032; Summe 2028–2032 35,9 bzw. 55,2).')
    w('- Kreisumlage realistisch gestuft +4/+7/+10 Punkte ab 2028, Best Case ohne Erhöhung, zum Vergleich auch gestuft; höchstens 10 Punkte.')
    w('- Zins 3 % auf den ganzen Kassenkredit; Kassenkredit und Eigenkapital wie T19 (Plan-Finanzmittelbestand, Bundesmittel kassenwirksam).')
with open(os.path.join(OUT, 'ABSCHLUSS_VORLAEUFIG.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
with open(os.path.join(OUT, 't19_abschluss.json'), 'w', encoding='utf-8') as fh:
    json.dump({'status': 'vorläufig', 'eingang_teil_d': 'grundlage/daten/wirkung.json' if MASSN else None,
               'parameter': {k: v for k, v in PARAMETER.items()},
               'faelle': {fall: {str(j): {k: round(v, 3) for k, v in z[j].items()} for j in J} for fall, z in ERG.items()},
               'bereinigung_kultur_personal': {p: {'anteil_personal': b['anteil_personal'],
                                                   'abzug': {str(j): round(v, 3) for j, v in b['abzug'].items()}}
                                               for p, b in BEREINIGUNG.items()}},
              fh, ensure_ascii=False, indent=1, default=str)
print('Abschluss (vorläufig):', {fall: {j: round(z[j]['ergebnis'], 1) for j in (2028, 2032)} for fall, z in ERG.items()}
      if ERG else 'Eingang wirkung.json fehlt')
