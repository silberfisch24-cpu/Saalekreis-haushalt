"""T19 – Vergleich: korrigierte Planung B1-a mit der vollen Leuna-Mechanik aus T7 (Atlas-Wirkungsmodell).

Auftrag 22.12.2026 (über Koordinator): prüfen, ob das Leuna-Rechenmodell (analysen/leuna_kreisumlage/, T7) im Realszenario
steckt, und als Vergleich rechnen, OHNE die Basis zu ändern. Ob das in die Basis kommt, entscheidet der Auftraggeber.

Mechanik nach T7 Abschnitt 5 (FAG-Fassung 2024–2026; ein FAG 2027 ff. ist nicht beschlossen, die Rechnung setzt die heutige
Mechanik voraus) [M]:
- Kreisumlage Leuna t+2: steckt in B1 schon (2028 12,6, 2029 12,34, ab 2030 Mittel 23,3; Faktor 0,45 je Euro Steuerkraft).
- Schlüsselzuweisung des Kreises t+2: 90 % × 40 % der Steuerkraftänderung (Var. B) bzw. nach Abzug der FAU (Var. A,
  × 0,75); Untergrenze 0. In B1 steht die Schlüsselzuweisung unverändert auf dem Plan (26,0/26,0/22,0, danach 22,0).
- Finanzausgleichsumlage t+3: −39 % × 25 % der Steuerkraftänderung des Vorjahres in der Kreisumlage Leunas. Ob die
  Leuna-Werte in B1 sie schon enthalten (Kämmerei, Leunas Plan), ist offen: Spanne 0 bis voll.
Doppelzählung: Der Plan erhöht die Schlüsselzuweisung 2028/29 auf 26,0 (2027: 21,0) ohne Herleitung (T30 B4). Gerechnet wird
die T7-Schlüsselzuweisung ab dem Stand 2027 und nur der Teil über dem Plan als Zusatz gezählt.

Aufruf: python3 -I analysen/szenarien/erzeuge_t19_leuna_t7.py
"""
import contextlib
import io
import json
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
with contextlib.redirect_stdout(io.StringIO()):
    _g = runpy.run_path(os.path.join(ROOT, 'analysen', 'szenarien', 'erzeuge_t19.py'))
M = _g['b1'].__globals__
J = list(range(2028, 2033))

KU_SATZ_GEWST = 0.45            # Hebesatz Kreisumlage auf die Steuerkraftzahl Gewerbesteuer (HH2027_T1 S. 9)
SZW_SATZ = 0.39                 # Hebesatz auf die Schlüsselzuweisungen (abzgl. FAU) des Vorjahres
FAU_SATZ = 0.25                 # § 12 Abs. 4 Nr. 1 FAG
SZ_KREIS = {'A': 0.9 * 0.4 * (1 - FAU_SATZ), 'B': 0.9 * 0.4}   # T7 Abschnitt 5: 0,27 bzw. 0,36 je Euro Steuerkraft
LEUNA_KU_2027 = 30.565047       # Planung Kreis, HH2027_ANL3 S. 3 (T7 B16)
SZ_2027 = 21.0387  # Schlüsselzuweisung Kreis Plan 2027, HH2027_T1 S. 765 (T7 B21)
SZ_PLAN = {2028: 26.0, 2029: 26.0, 2030: 22.0, 2031: 22.0, 2032: 22.0}   # HH2027_T1 S. 765; 2031/32 wie 2030 (Modell T19)

ku = M['ku_szenario']('a')
d_skz = {j: (ku[j][0] - LEUNA_KU_2027) / KU_SATZ_GEWST for j in J}   # Steuerkraftänderung Leuna ggü. 2027, aus B1 rückgerechnet
d_skz[2027] = 0.0


def zusatz(var, echo):
    """Mehrertrag gegenüber B1-a je Jahr: Schlüsselzuweisung über Plan + optional FAU-Nachhall in der Kreisumlage."""
    out, sz = {}, {}
    for j in J:
        sz[j] = max(0.0, SZ_2027 - SZ_KREIS[var] * d_skz[j])
        fau = -SZW_SATZ * FAU_SATZ * d_skz[j - 1] if echo else 0.0
        out[j] = (sz[j] - SZ_PLAN[j]) + fau
    return out, sz


def rechnen(zus):
    out, mehr = {}, 0.0
    for j in J:
        ohne = M['SZ']['a'][j]['ERG'] + M['SZ']['a'][j]['ZINS'] + zus[j]
        e = ohne - M['zins_kk'](j, mehr, ohne)
        mehr += M['erg_b0'](j) - e
        out[j] = e
    ek = M['ek_pfad']({j: (M['erg_b0'](j) if j <= 2027 else out[j]) for j in range(2026, 2033)})
    return out, ek


basis = {j: M['SZ']['a'][j]['ERG'] for j in J}
ek_basis = M['ek_pfad']({j: (M['erg_b0'](j) if j <= 2027 else basis[j]) for j in range(2026, 2033)})
VAR = {
    'A ohne FAU-Nachhall (unten)': ('A', False),
    'A mit FAU-Nachhall': ('A', True),
    'B ohne FAU-Nachhall': ('B', False),
    'B mit FAU-Nachhall (oben)': ('B', True),
}
ERG = {}
for n, (v, e) in VAR.items():
    zus, sz = zusatz(v, e)
    erg, ek = rechnen(zus)
    ERG[n] = {'zusatz': zus, 'sz': sz, 'erg': erg, 'ek': ek}


def f(x, nd=1):
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


lo, hi = ERG['A ohne FAU-Nachhall (unten)'], ERG['B mit FAU-Nachhall (oben)']
L = []
w = L.append
w('# Vergleich: korrigierte Planung mit der vollen Leuna-Mechanik (T7) – Basis unverändert\n')
w('Stand 22.12.2026. Auftrag: Auftraggeber 22.12.2026. Mio. EUR. [F] Fakt, [R] Rechnung, [M] Modell, [A] Annahme. '
  'Ein FAG für 2027 ff. ist nicht beschlossen; gerechnet wird mit der heutigen Mechanik (T7 Abschnitt 5).\n')
w('## Kernaussage\n')
w(f'- Die Basis enthält das T7-Modell nur teilweise: Die Kreisumlage Leunas ist zeitversetzt angesetzt, die Schlüsselzuweisung des '
  f'Kreises steht aber auf dem Planwert ({f(SZ_PLAN[2028])} 2028/29, {f(SZ_PLAN[2030])} ab 2030) und reagiert nicht auf Leunas '
  'Steuerkraft; der Nachhall der Finanzausgleichsumlage (t+3) ist nicht gesondert gerechnet [F].')
w(f'- Mit der vollen Mechanik ist das Ergebnis besser: 2028 um {f(lo["zusatz"][2028])} bis {f(hi["zusatz"][2028])}, 2032 um '
  f'{f(lo["erg"][2032] - basis[2032])} bis {f(hi["erg"][2032] - basis[2032])} (mit Zinseffekt). Der Fehlbetrag 2032 läge bei '
  f'{f(lo["erg"][2032])} bis {f(hi["erg"][2032])} statt {f(basis[2032])}, das Eigenkapital Ende 2032 bei {f(lo["ek"][2032])} bis '
  f'{f(hi["ek"][2032])} statt {f(ek_basis[2032])} [M].')
w(f'- Am Bild ändert das wenig: Die Lücke 2032 bleibt über {int(-hi["erg"][2032] // 5 * 5)} Mio. EUR, das Eigenkapital ist weiter Ende 2029 aufgebraucht [M].\n')
assert max(v['ek'][2029] for v in ERG.values()) < 0, 'EK 2029 nicht mehr in allen Varianten negativ'
w('## 1 Was die Basis heute enthält [F]\n')
w('| Kanal (T7) | Wirkung | in der Basis B1-a |')
w('|---|---|---|')
w(f'| Kreisumlage Leuna (t+2) | 45 % der Steuerkraft | ja: 2028 {f(ku[2028][0])} (Kämmerei), 2029 {f(ku[2029][0])} (Leunas Plan), ab 2030 {f(ku[2030][0])} (Mittel 2019–2027 ohne 2025) |')
w(f'| Schlüsselzuweisung Kreis (t+2) | −27 % (A) bzw. −36 % (B) der Steuerkraft, Untergrenze 0 | nein: Planwert {f(SZ_PLAN[2028])}/{f(SZ_PLAN[2029])}/{f(SZ_PLAN[2030])}, 2031/32 wie 2030 |')
w('| Finanzausgleichsumlage Leuna (t+3) | −9,75 % der Steuerkraft des Vorjahres in der Kreisumlage | offen: steckt in den Leuna-Werten, soweit Kämmerei und Leuna sie eingerechnet haben |')
w('| Faktor 0,405 | Kreisumlage je Euro Gewerbesteuer (brutto) | nur in den Varianten b und c |')
w('\n## 2 Vergleich je Jahr [M]\n')
w('| | ' + ' | '.join(str(j) for j in J) + ' |')
w('|---|' + '---:|' * len(J))
w('| Steuerkraft Leuna ggü. 2027 (aus der Kreisumlage in B1, ÷ 0,45) | ' + ' | '.join(f(d_skz[j]) for j in J) + ' |')
w('| Schlüsselzuweisung Plan | ' + ' | '.join(f(SZ_PLAN[j]) for j in J) + ' |')
for n in ('A ohne FAU-Nachhall (unten)', 'B mit FAU-Nachhall (oben)'):
    w(f'| Schlüsselzuweisung nach T7, {n[0]} (ab Stand 2027 = {f(SZ_2027)}) | ' + ' | '.join(f(ERG[n]["sz"][j]) for j in J) + ' |')
for n in VAR:
    w(f'| Mehrertrag ggü. Basis: {n} | ' + ' | '.join(f(ERG[n]["zusatz"][j]) for j in J) + ' |')
w('| Jahresergebnis Basis B1-a | ' + ' | '.join(f(basis[j]) for j in J) + ' |')
for n in VAR:
    w(f'| Jahresergebnis {n} | ' + ' | '.join(f(ERG[n]["erg"][j]) for j in J) + ' |')
w('\n| Variante | Ergebnis 2032 | Eigenkapital Ende 2032 | Eigenkapital Ende 2029 |')
w('|---|---:|---:|---:|')
w(f'| Basis B1-a | {f(basis[2032])} | {f(ek_basis[2032])} | {f(ek_basis[2029])} |')
for n in VAR:
    w(f'| {n} | {f(ERG[n]["erg"][2032])} | {f(ERG[n]["ek"][2032])} | {f(ERG[n]["ek"][2029])} |')
w('\n## 3 Rechenweg und Doppelzählung [M]\n')
w(f'- Steuerkraftänderung Leuna = (Kreisumlage Leuna in B1 − {f(LEUNA_KU_2027, 2)} Planung 2027, HH2027_ANL3 S. 3) ÷ 0,45. '
  'Vereinfachung: Die ganze Änderung der Kreisumlage Leunas wird der Gewerbesteuer zugerechnet.')
w(f'- Schlüsselzuweisung nach T7 = {f(SZ_2027, 2)} (Plan 2027, HH2027_T1 S. 765) − 0,27 (A) bzw. 0,36 (B) × Steuerkraftänderung, '
  'mindestens 0. Zusatz = T7-Wert minus Planwert. So zählt die Erhöhung des Plans auf 26,0 (2028/29) als schon enthalten; '
  'enthält sie keinen Leuna-Effekt, ist der Zusatz um bis zu 5 Mio. EUR im Jahr zu klein.')
w('- FAU-Nachhall: +0,39 × 0,25 × Steuerkraftrückgang des Vorjahres in der Kreisumlage Leunas; obere Variante. '
  'Gilt nur, solange Leuna über 110 % der Bedarfsmesszahl liegt (T7 Abschnitt 5, Schwelle 2).')
w('- Zins 3 % auf den Kassenkredit wie in der Basis; Eigenkapital wie Teil 6.')
w('\n## Grenzen\n')
w('- Nicht enthalten (T7 Abschnitt 5): Grundbetrag-Effekt der festen Schlüsselmasse und Rückfluss der FAU über die Gemeinden '
  '(beide klein, ohne Landesdaten nicht beziffert); Wachstum der übrigen Gemeinden (+4,7 % im Jahr) senkt die Schlüsselzuweisung '
  'des Kreises zusätzlich, das ist weder im Plan noch hier gerechnet.')
w('- Variante A oder B hängt an der Rechenweise des Statistischen Landesamts (T7, offen P-T7-02); die Kämmerei kann sie abrufen.')
w('- Basis bleibt unverändert; ob die Mechanik in die Basis kommt, ist eine Entscheidung des Auftraggebers.')
with open(os.path.join(OUT, 'LEUNA_T7_VERGLEICH.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
with open(os.path.join(OUT, 't19_leuna_t7.json'), 'w', encoding='utf-8') as fh:
    json.dump({'basis': {'erg': {j: round(basis[j], 2) for j in J}, 'ek_2032': round(ek_basis[2032], 2)},
               'varianten': {n: {'zusatz': {j: round(v['zusatz'][j], 2) for j in J}, 'erg': {j: round(v['erg'][j], 2) for j in J},
                                 'ek_2032': round(v['ek'][2032], 2)} for n, v in ERG.items()}}, fh, ensure_ascii=False, indent=1)
print('Basis', {j: round(basis[j], 1) for j in J}, 'EK', round(ek_basis[2032], 1))
for n, v in ERG.items():
    print(n, 'zus', {j: round(v['zusatz'][j], 1) for j in J}, 'erg32', round(v['erg'][2032], 1), 'EK32', round(v['ek'][2032], 1), 'EK29', round(v['ek'][2029], 1))
