"""T31 – Wirkung der freien Bundesmittel und der Investitionsvarianten auf Kredite, Ergebnis und Kasse 2028–2032.

Quelldatei für die Investitionswerte (INV) in analysen/szenarien/erzeuge_t19.py: out/t31c_kreditwirkung.json.
Fakten [F]: geplante Kredite je Jahr (out/t31_werte.json, HH2027_T1 S. 35, 123–124), Beträge je Vorhaben (out/vorhaben.csv,
HH2027_T1 S. 106–116), freie Bundesmittel (out/t31b_werte.json). Einstufung [E]: „noch nicht begonnen“ = Stufe 4 in einstufung.csv.
Annahme [A], Vorgabe 22.12.2026: Die freien Bundesmittel ersetzen vollständig Kredite bisher ungeförderter Vorhaben.

Aufruf (nach erzeuge_t31.py und erzeuge_t31b.py): python3 -I analysen/investitionen_tragbarkeit/erzeuge_t31c.py
"""
import csv
import json
import os

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, 'out')
AUFNAHME, WIRKUNG = (2027, 2028, 2029, 2030), (2028, 2029, 2030, 2031, 2032)
ZINS, TILG_J, NUTZ_J = 0.03, 25, 50      # wie erzeuge_t31.py


def de(v, n=1):
    s = f'{v:,.{n}f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')
    return s.replace('-', '−') if float(f'{v:.{n}f}') else f'{0:.{n}f}'.replace('.', ',')


def lies_json(name):
    with open(os.path.join(OUT, name), encoding='utf-8') as fh:
        return json.load(fh)


def lies_csv(pfad):
    with open(pfad, encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter=';'))


def wirkung(betraege):
    """Zins + Abschreibung (Ergebnis) und Zins + Tilgung (Kasse) je Jahr, jeweils ab dem Jahr nach der Kreditaufnahme."""
    w = {}
    for j in WIRKUNG:
        ergebnis = kasse = 0.0
        for y, b in zip(AUFNAHME, betraege):
            if j > y:
                zins = b * (1 - (j - y - 1) / TILG_J) * ZINS
                ergebnis += zins + b / NUTZ_J
                kasse += zins + b / TILG_J
        w[j] = (ergebnis, kasse)
    return w


def kassenkredit(w):
    """Zins und Tilgung aufsummiert, dazu 3 % Kassenkreditzins auf den Jahresmittelbestand."""
    k, bestand = {}, 0.0
    for j in WIRKUNG:
        bestand += w[j][1] + ZINS * (bestand + w[j][1] / 2)
        k[j] = bestand
    return k


kredit = lies_json('t31_werte.json')['kredit']
frei = lies_json('t31b_werte.json')['frei']
einst = {(r['produkt_nr'], r['massnahme_nr']): r for r in lies_csv(os.path.join(HIER, 'einstufung.csv'))}
offen, faehig = [0.0] * 4, {'offen': 0.0, 'uebrige': 0.0}
for r in lies_csv(os.path.join(OUT, 'vorhaben.csv')):
    e = einst.get((r['produkt_nr'], r['massnahme_nr']))
    if r['klasse'] != 'ohne' or not e:
        continue
    stufe4 = e['vorschlag'].startswith('4')
    if stufe4:
        offen = [a + int(r[f'auszahlung_{j}']) / 1e6 for a, j in zip(offen, AUFNAHME)]
    if e['sv_faehig'] == 'ja':
        faehig['offen' if stufe4 else 'uebrige'] += int(r['auszahlung_summe']) / 1e6

bund = [frei * k / sum(kredit) for k in kredit]                 # [A] verteilt wie die geplanten Kredite
rest = [k - b for k, b in zip(kredit, bund)]
realistisch = [min(r, o) for r, o in zip(rest, offen)]          # höchstens der Kredit, der nach den Bundesmitteln noch übrig ist
assert abs(sum(bund) - frei) < 1e-9 and min(rest) >= 0
assert faehig['uebrige'] >= frei, 'Bundesmittel reichen nicht ohne die noch nicht begonnenen Bauten'

FAELLE = {'plan': kredit, 'bundesmittel': bund, 'realistisch': realistisch, 'best': rest}
W = {n: wirkung(b) for n, b in FAELLE.items()}
KK = {n: kassenkredit(w) for n, w in W.items()}
NAME = {'plan': 'alle geplanten neuen Kredite (Belastung)', 'bundesmittel': 'freie Bundesmittel (Entlastung)',
        'realistisch': 'realistisch: noch nicht begonnene Bauten nur mit weiterer Förderung (zusätzliche Entlastung)',
        'best': 'Best Case: keine neuen Kredite (zusätzliche Entlastung)'}

T = ['# T31 – Wirkung auf Kredite, Ergebnis und Kasse (erzeugt, nicht von Hand ändern)', '',
     'Beträge in Mio. EUR. [F] Fakt, [E] Einstufung, [A] Annahme, [M] Modell. Quelle der Werte für `analysen/szenarien/erzeuge_t19.py`.', '',
     '## K1 Kredite je Jahr der Aufnahme', '', '| | 2027 | 2028 | 2029 | 2030 | Summe |', '|---|---:|---:|---:|---:|---:|']
for n, b in (('geplante Kredite, HH2027_T1 S. 35, 123–124 [F]', kredit), ('davon ersetzt durch freie Bundesmittel [A]', bund),
             ('bleibt im Realszenario [M]', rest), ('noch nicht begonnene Bauten ohne Förderung [E]', offen),
             ('realistisch: davon zusätzlich vermiedene Kredite [M]', realistisch),
             ('bleibt in der Variante realistisch [M]', [a - c for a, c in zip(rest, realistisch)])):
    T.append(f'| {n} | ' + ' | '.join(de(x) for x in b) + f' | {de(sum(b))} |')
for titel, werte in (('## K2 Ergebnis je Jahr: Zins und Abschreibung [M]', lambda n, j: W[n][j][0]),
                     ('## K3 Kasse je Jahr: Zins und Tilgung [M]', lambda n, j: W[n][j][1]),
                     ('## K4 Kassenkredit zum Jahresende, ohne laufenden Überschuss [M]', lambda n, j: KK[n][j])):
    T += ['', titel, '', '| | ' + ' | '.join(map(str, WIRKUNG)) + ' |', '|---|' + '---:|' * 5]
    T += [f'| {NAME[n]} | ' + ' | '.join(de(werte(n, j), 2) for j in WIRKUNG) + ' |' for n in FAELLE]
T += ['', '## Abgrenzung: keine doppelte Zählung der Bundesmittel', '',
      f'- Das Realszenario ersetzt {de(frei)} der geplanten Kredite durch die freien Bundesmittel. Im Haushalt ist ihre Verwendung noch offen; '
      'der Einsatz ist eine Annahme [A], keine Planung des Kreises.',
      f'- „Realistisch“ meint nicht dieselben {de(frei)}. Die Variante setzt auf den Krediten auf, die danach noch übrig sind ({de(sum(rest))}), '
      f'und vermeidet davon {de(sum(realistisch))}: Noch nicht begonnene Bauten warten auf eine weitere Förderung oder entfallen.',
      f'- Das geht nur auf, wenn die Bundesmittel in andere Vorhaben fließen. Außerhalb der noch nicht begonnenen Bauten sind {de(faehig["uebrige"])} förderfähig [E], also genug. '
      f'Fließen sie dagegen in die noch nicht begonnenen Bauten (förderfähig {de(faehig["offen"])}), schrumpft die zusätzliche Entlastung entsprechend: '
      f'Es blieben nur {de(sum(offen) - faehig["offen"])} dieser Bauten ohne Förderung. Die Werte „realistisch“ sind deshalb die Obergrenze.',
      '- „Best Case“ und „realistisch“ sind Alternativen und werden nie addiert.', '',
      'Annahmen [A]: 3 % Zins, 25 Jahre Tilgung, 50 Jahre Nutzung, Beginn im Jahr nach der Kreditaufnahme; Bundesmittel verteilt wie die geplanten Kredite.']
with open(os.path.join(OUT, 'TABELLEN_KREDITWIRKUNG.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(T) + '\n')
r3 = lambda b: [round(x, 3) for x in b]
with open(os.path.join(OUT, 't31c_kreditwirkung.json'), 'w', encoding='utf-8') as fh:
    json.dump({'einheit': 'Mio. EUR', 'quelle': 'HH2027_T1 S. 35, 106–116, 123–124; Annahmen und Abgrenzung in TABELLEN_KREDITWIRKUNG.md',
               'annahmen': {'zins': ZINS, 'tilgung_jahre': TILG_J, 'nutzung_jahre': NUTZ_J},
               'kredite_je_jahr': {n: r3(b) for n, b in FAELLE.items()}, 'kredite_summe': {n: round(sum(b), 3) for n, b in FAELLE.items()},
               'wirkung_ergebnis_kasse': {n: {j: r3(w[j]) for j in WIRKUNG} for n, w in W.items()},
               'kassenkredit': {n: {j: round(k[j], 3) for j in WIRKUNG} for n, k in KK.items()}}, fh, ensure_ascii=False, indent=1)
print('\n'.join(T))
