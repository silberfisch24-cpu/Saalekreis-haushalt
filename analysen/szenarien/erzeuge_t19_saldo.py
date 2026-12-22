"""T19 – Saldo aus laufender Verwaltungstätigkeit: Ist 2020–2025 und Verlauf 2026–2032 nach dem Dämpfungsmodell.

Auftrag Auftraggeber 21.12.2026 13:19 (über Koordinator): Analyse, noch KEIN neues Ziel. Die Kommunalaufsicht verweist auf den
negativen Saldo aus laufender Verwaltungstätigkeit (Genehmigung HH 2025, S. 4: negative Verwaltungstätigkeitsquote ab 2026).

Fakten: Jahresabschlüsse 2020–2024 (data/ja/ja_eckwerte.csv), Ist 2025 laut HH 2027 (HH2027_T1 S. 120/121, JA 2025 liegt
noch nicht vor), Plan 2026–2030 (HH2027_T1 S. 121/122), ordentliche Tilgung (HH2023_HP S. 30, HH2027_T1 S. 36/37).
Modell: Jahresergebnis je Variante aus erzeuge_t19.py (Dämpfungsmodell wie Teil 1-02: Beginn 2028, Einsparungen Best Case B,
Kreisumlage +4/+7/+10 Punkte, Kostensteigerung TH 01–09 höchstens 3,5 % bzw. 2 % im Jahr).
Saldo lfd. Verwaltungstätigkeit = Jahresergebnis + zahlungsunwirksame Brücke des Plans (Plan-Saldo − Plan-Ergebnis) [M].

Aufruf: python3 -I analysen/szenarien/erzeuge_t19_saldo.py
"""
import contextlib
import csv
import io
import json
import os
import runpy
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
DB = os.path.join(ROOT, 'db')

with contextlib.redirect_stdout(io.StringIO()):
    _g = runpy.run_path(os.path.join(ROOT, 'analysen', 'szenarien', 'erzeuge_t19.py'))
M = _g['b1'].__globals__
BB = list(M['BEST'].values())[1]          # Best Case B (Einsparungen von rund 17 auf 27 Mio. EUR)
mio = lambda v: v / 1e6

# ---------------------------------------------------------------- 1 Ist 2020–2025
IST = {}
with open(os.path.join(ROOT, 'data', 'ja', 'ja_eckwerte.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        j = int(r['ja_jahr'])
        if 2020 <= j <= 2024 and r['rechenwerk'] == 'Finanzrechnung' and r['abschnitt'] == 'Laufende Verwaltungstätigkeit' \
                and r['position'] == 'Saldo' and r['spalte'] == f'Ist {j}':
            IST.setdefault(j, {})['saldo'] = (mio(float(r['betrag_eur'])), f"{r['dokument_id']} S. {r['seite']}")
        if 2020 <= j <= 2024 and r['rechenwerk'] == 'Ergebnisrechnung' and r['abschnitt'] == 'Jahresergebnis' \
                and r['spalte'] == f'Ergebnis {j}':
            IST.setdefault(j, {})['erg'] = (mio(float(r['betrag_eur'])), f"{r['dokument_id']} S. {r['seite']}")

c27 = sqlite3.connect(os.path.join(DB, 'haushalt.sqlite'))


def gesamt(plan, zeile, jahr, db=c27):
    r = db.execute("select sum(betrag_eur), min(seite), min(dokument_id) from wert where plan=? and ebene='gesamt' and zeile_nr=? "
                   "and jahr=? and planjahr=2027", (plan, zeile, jahr)).fetchone() if db is c27 else \
        db.execute("select sum(betrag_eur), min(seite), min(dokument_id) from wert where plan=? and ebene='gesamt' and zeile_nr=? "
                   "and jahr=?", (plan, zeile, jahr)).fetchone()
    return mio(r[0]), f'{r[2]} S. {r[1]}'


IST[2025] = {'saldo': gesamt('Finanzplan', 16, 2025), 'erg': gesamt('Ergebnisplan', 22, 2025)}
# Ordentliche Tilgung (ohne Umschuldung), Mio. EUR
TILGUNG = {2020: (4.9014, 'HH2023_HP S. 30'), 2021: (3.7950, 'HH2027_T1 S. 36'), 2022: (3.7643, 'HH2027_T1 S. 36'),
           2023: (3.7273, 'HH2027_T1 S. 36'), 2024: (3.6558, 'HH2027_T1 S. 36'), 2025: (3.1335, 'HH2027_T1 S. 36')}


def konto_z2(db, jahr, konto):
    r = db.execute("select sum(betrag_eur), min(seite), min(dokument_id) from wert where plan='Ergebnisplan' and ebene='konto' "
                   "and art='Ergebnis' and jahr=? and zeile_nr=2 and sachkonto like ?", (jahr, konto + '%')).fetchone()
    return mio(r[0] or 0), f'{r[2]} S. {r[1]}'


c26 = sqlite3.connect(os.path.join(DB, 'haushalt_2026.sqlite'))
KU24, KU25 = konto_z2(c26, 2024, '418200'), konto_z2(c27, 2025, '418200')
SZ24, SZ25 = konto_z2(c26, 2024, '411101'), konto_z2(c27, 2025, '411101')

# ---------------------------------------------------------------- 2 Plan 2026–2030 und Fortschreibung bis 2032
JAHRE = list(range(2026, 2033))
PLAN = {}
for j in range(2026, 2031):
    PLAN[j] = {'saldo': gesamt('Finanzplan', 16, j)[0], 'erg': gesamt('Ergebnisplan', 22, j)[0],
               'inv': gesamt('Finanzplan', 23, j)[0], 'fin': gesamt('Finanzplan', 27, j)[0], 'tilg': gesamt('Finanzplan', 26, j)[0]}
for j in (2031, 2032):   # Fortschreibung [A]: Brücke, Investitions- und Finanzierungssaldo, Tilgung wie 2030
    PLAN[j] = {k: PLAN[2030][k] for k in ('inv', 'fin', 'tilg')}
    PLAN[j]['erg'] = M['erg_b0'](j)
    PLAN[j]['saldo'] = PLAN[j]['erg'] + (PLAN[2030]['saldo'] - PLAN[2030]['erg'])
BRUECKE = {j: PLAN[j]['saldo'] - PLAN[j]['erg'] for j in JAHRE}
BESTAND_2025 = gesamt('Finanzplan', 30, 2025)[0]
HOECHSTBETRAG = 20.0   # Höchstbetrag Liquiditätskredite, HH2027_T1 S. 9 (§ 4 Haushaltssatzung 2027)
ZINS = M['A']['zins_kassenkredit']


def stufe(st, j):
    k = j - st
    return 0 if k < 0 else (4 if k < 2 else (7 if k < 4 else 10))


def daempfung(d, s='a', st=2028):
    """Jahresergebnis nach Dämpfungsmodell (wie Teil 1-02); bis zum Beginn korrigierte Planung."""
    out, mehr = {}, 0.0
    for j in JAHRE:
        if j < st:
            e = M['SZ'][s][j]['ERG']
        else:
            zus = M['best_case_zus'](BB, d, s, j, start=st)
            dck = M['SZ'][s][j]['Z10X'] - M['SZ'][s][j]['P10'] + stufe(st, j) * M['punkt'](s, j)
            e = dck - zus - M['zins_kk'](j, mehr, dck - zus)
        mehr += M['erg_b0'](j) - e
        out[j] = e
    return out


VARIANTEN = {
    'Plan (HH 2027)': {j: PLAN[j]['erg'] for j in JAHRE},
    'korrigiert, ohne Maßnahmen': {j: M['SZ']['a'][j]['ERG'] for j in JAHRE},
    'Dämpfung realistisch (3,5 %)': daempfung(0.035),
    'Dämpfung Best Case (2 %)': daempfung(0.02),
}


def finanz(erg, inv=True):
    # Bundesmittel statt Kredite (T19 S4d): in der Kasse zählt Tilgung statt Abschreibung
    saldo = {j: erg[j] + BRUECKE[j] + ((M['inv'](j, 1) - M['inv'](j, 0)) if inv else 0.0) for j in JAHRE}
    best, bestand, kk = BESTAND_2025, {}, {}
    for j in JAHRE:
        best += saldo[j] + PLAN[j]['inv'] + PLAN[j]['fin']
        bestand[j] = best
        kk[j] = max(0.0, -best)
    return saldo, bestand, kk


ERG = {n: finanz(e, n != 'Plan (HH 2027)') for n, e in VARIANTEN.items()}


# ---------------------------------------------------------------- 3 Ausgabe
def f(x, nd=1):
    if x is None:
        return '–'
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


L = []
w = L.append
ist_j = sorted(IST)
s25, e25 = IST[2025]['saldo'][0], IST[2025]['erg'][0]
plan_min = min(PLAN[j]['saldo'] for j in range(2026, 2031))
plan_max = max(PLAN[j]['saldo'] for j in range(2026, 2031))
real, best = ERG['Dämpfung realistisch (3,5 %)'], ERG['Dämpfung Best Case (2 %)']
korr, plan = ERG['korrigiert, ohne Maßnahmen'], ERG['Plan (HH 2027)']
erst_pos = lambda sal: min((j for j in JAHRE if sal[j] >= 0), default=None)

w('# Saldo aus laufender Verwaltungstätigkeit 2020–2032 (T19, Analyse, kein Ziel)\n')
w('Stand 21.12.2026. Auftrag: Auftraggeber 21.12.2026 (Analyse vor einer Zielentscheidung). Beträge in Mio. EUR. '
  '[F] Fakt, [R] Rechnung, [M] Modell, [A] Annahme, [E] Einschätzung.\n')
w('## Kernaussage\n')
w(f'- 2020 bis 2024 war der Saldo stets positiv, aber klein: {f(min(IST[j]["saldo"][0] for j in range(2020, 2025)))} bis '
  f'{f(max(IST[j]["saldo"][0] for j in range(2020, 2025)))}; nach ordentlicher Tilgung blieb 2023 nichts übrig '
  f'({f(IST[2023]["saldo"][0] - TILGUNG[2023][0])}) [F][R].')
w(f'- 2025 ({f(s25)}) ist ein Einmaleffekt: Der Gewerbesteuer-Boom in Leuna 2023 hob die Kreisumlage 2025 um '
  f'{f(KU25[0] - KU24[0])} und strich die Schlüsselzuweisung ({f(SZ24[0])} auf {f(SZ25[0])}) [F].')
w(f'- Der Plan sieht ab 2026 {f(plan_min)} bis {f(plan_max)} im Jahr vor. Korrigiert ohne Maßnahmen sinkt der Saldo bis 2032 auf '
  f'{f(korr[0][2032])}, der Kassenkredit steigt auf {f(korr[2][2032])}, rund das {f(korr[2][2032] / HOECHSTBETRAG, 0)}-Fache des '
  f'Höchstbetrags von {f(HOECHSTBETRAG, 0)}; schon der Plan überschreitet ihn ab {min(j for j in JAHRE if plan[2][j] > HOECHSTBETRAG)} '
  f'({f(plan[2][min(j for j in JAHRE if plan[2][j] > HOECHSTBETRAG)])}) [M].')
w(f'- Mit dem Dämpfungsmodell wird der Saldo {erst_pos(real[0]) or "bis 2032 nicht"} wieder positiv (realistisch) bzw. '
  f'{erst_pos(best[0]) or "bis 2032 nicht"} (Best Case). Der Kassenkredit erreicht trotzdem {f(max(real[2].values()))} bzw. '
  f'{f(max(best[2].values()))} und liegt Ende 2032 bei {f(real[2][2032])} bzw. {f(best[2][2032])} [M].\n')

w('## 1 Ist 2020–2025 [F][R]\n')
w('| Jahr | Saldo lfd. Verwaltungstätigkeit | ordentliche Tilgung | Saldo nach Tilgung [R] | Jahresergebnis | Saldo − Ergebnis [R] | Belege |')
w('|---|---:|---:|---:|---:|---:|---|')
for j in ist_j:
    s, e, t = IST[j]['saldo'], IST[j]['erg'], TILGUNG[j]
    w(f'| {j} | {f(s[0])} | {f(t[0])} | {f(s[0] - t[0])} | {f(e[0])} | {f(s[0] - e[0])} | {s[1]}; {t[1]}; {e[1]} |')
w('\n2025: vorläufiges Ist laut HH 2027 (Jahresabschluss 2025 liegt nicht vor). Tilgung ohne Umschuldung '
  '(2025 zusätzlich 70,0 Mio. EUR Umschuldung, Finanzierungstätigkeit HH2027_T1 S. 121).\n')
w('**Ausschläge.**')
w(f'- 2023 ({f(IST[2023]["saldo"][0])}): Jahresergebnis {f(IST[2023]["erg"][0])}; die Kreisumlage 2023 litt unter dem '
  'Gewerbesteuer-Einbruch 2021 in der steuerstärksten Gemeinde (Genehmigungen HH 2022 und HH 2023, S. 2–3) [F].')
w(f'- 2025 ({f(s25)}): Kreisumlage (Konto 418200) {f(KU24[0])} → {f(KU25[0])}, Schlüsselzuweisungen (411101) '
  f'{f(SZ24[0])} → {f(SZ25[0])} ({KU24[1]}; {KU25[1]}). Grund: Die Steuerkraft 2023 stieg vor allem durch die Gewerbesteuer '
  'in Leuna um 150,6 Mio. EUR; die Schlüsselzuweisungen wurden auf 0 gesetzt (HH2025_T1 S. 23–24) [F]. '
  'Schon 2026 kehrt sich das um, weil Leuna 2025 eine hohe Finanzausgleichsumlage zahlt (HH2027_T1 S. 29) [F].')
w(f'- Zusätzlich lag der Saldo 2025 um {f(s25 - e25)} über dem Ergebnis (sonst 1,7–6,7): mehr Einzahlungen als Erträge bei '
  'Zuwendungen und weniger Auszahlungen als Aufwand bei Sach- und Dienstleistungen (HH2027_T1 S. 120/121) [F]. '
  'Ob das Vorauszahlungen oder Rückstellungen sind, klärt erst der Jahresabschluss 2025 [E].\n')

w('## 2 Verlauf 2026–2032: Plan, korrigiert, Dämpfungsmodell [M]\n')
w('| Variante | Größe | ' + ' | '.join(str(j) for j in JAHRE) + ' |')
w('|---|---|' + '---:|' * len(JAHRE))
for n, (sal, bst, kk) in ERG.items():
    w(f'| {n} | Jahresergebnis | ' + ' | '.join(f(VARIANTEN[n][j]) for j in JAHRE) + ' |')
    w(f'| | Saldo lfd. Verwaltungstätigkeit | ' + ' | '.join(f(sal[j]) for j in JAHRE) + ' |')
    w(f'| | Saldo nach Tilgung | ' + ' | '.join(f(sal[j] - PLAN[j]['tilg']) for j in JAHRE) + ' |')
    w(f'| | Kassenkredit Ende Jahr | ' + ' | '.join(f(kk[j]) for j in JAHRE) + ' |')
    w(f'| | Zins 3 % darauf | ' + ' | '.join(f(ZINS * kk[j], 2) for j in JAHRE) + ' |')
w('\n**Rechenweg.**')
w(f'- Saldo = Jahresergebnis + zahlungsunwirksame Brücke des Plans (Plan-Saldo − Plan-Ergebnis: '
  + ', '.join(f'{j} {f(BRUECKE[j])}' for j in range(2026, 2031)) + '; 2031/32 wie 2030) [M]. Ist 2020–2024 lag die Brücke bei 1,7–6,7.')
w(f'- Kassenkredit = −Finanzmittelbestand, Start Ende 2025 {f(BESTAND_2025)} (HH2027_T1 S. 122); Investitions- und Finanzierungssaldo wie Plan '
  '(2031/32 wie 2030) [A]. Plan-Bestand Ende 2030: −85,1 (HH2027_T1 S. 122).')
w('- Dämpfungsmodell wie Teil 1-02: Beginn 2028, Zuschussbedarf TH 01–09 steigt höchstens 3,5 % (Best Case 2 %) im Jahr, Einsparungen von '
  'rund 17 auf 27 Mio. EUR (Best Case B), Kreisumlage +4/+7/+10 Hebesatzpunkte; 2026/27 korrigierte Planung [M].')
w('- Zins: Im Jahresergebnis steckt bereits 3 % auf den Fehlbetrag über Plan; die Zeile „Zins 3 % darauf“ zeigt die Größenordnung '
  'auf den ganzen Kassenkredit (nicht zusätzlich abziehen) [M].')
w(f'- Höchstbetrag Liquiditätskredite 2027: {f(HOECHSTBETRAG, 0)} (HH2027_T1 S. 9).\n')
w('## 3 Was die bisherigen Ziele zulassen [R][E]\n')
w('Die Ziele messen nur das Ergebnis (Haushalt 2032 ausgeglichen, Eigenkapital jedes Jahr ≥ 0, Kreisumlage höchstens +10 Punkte). '
  'Kassenkredit und Liquidität sind kein Ziel. Theoretisch dürfen deshalb Kassenkredite dauerhaft bleiben, und die Tilgung darf aus '
  'Kassenkredit bezahlt werden [F] (Zielvorgabe 21.12.2026).\n')
w('| Variante | Jahre mit Tilgung aus Kassenkredit (Saldo nach Tilgung < 0) | Fehlbetrag nach Tilgung 2026–2032 zusammen | höchster Kassenkredit | Kassenkredit Ende 2032 | Jahre über Höchstbetrag 20 |')
w('|---|---|---:|---:|---:|---|')
for n, (sal, bst, kk) in ERG.items():
    neg = [j for j in JAHRE if sal[j] - PLAN[j]['tilg'] < 0]
    ueber = [j for j in JAHRE if kk[j] > HOECHSTBETRAG]
    summe = sum(min(0.0, sal[j] - PLAN[j]['tilg']) for j in JAHRE)
    w(f'| {n} | {", ".join(str(j) for j in neg) or "keine"} | {f(summe)} | {f(max(kk.values()))} | {f(kk[2032])} | '
      f'{", ".join(str(j) for j in ueber) or "keine"} |')
w('')
w(f'- Realistisch (Ergebnis 2032 {f(VARIANTEN["Dämpfung realistisch (3,5 %)"][2032])}, Eigenkapital bleibt positiv) bleibt Ende 2032 ein '
  f'Kassenkredit von {f(real[2][2032])}; die laufende Verwaltung deckt die Tilgung erst 2032 fast ({f(real[0][2032] - PLAN[2032]["tilg"])}). '
  'Abgebaut würde er erst mit Überschüssen nach 2032 [R].')
w(f'- Der Finanzmittelbestand Ende 2025 ({f(BESTAND_2025)}) trägt die Fehlbeträge 2026 und 2027; je nach Variante ist er 2028 oder 2029 '
  'verbraucht, danach zahlt der Kassenkredit Fehlbeträge und Tilgung [R].')
w('- Ein Ziel „Saldo nach Tilgung ≥ 0“ wäre strenger als die bisherigen Ziele: Es verlangt den Ausgleich in Geld, nicht nur im Ergebnis [E].\n')
w('## Grenzen\n')
w('- Ist 2025 vorläufig; die Brücke ist der Plan des Kreises, nicht nachgerechnet; keine Unterjahresspitzen (Kassenkredit am Jahresende).')
w('- Analyse, kein Ziel: Ein Saldo-Ziel wäre ein neues Top-Level-Ziel (Vorgabe 21.12.2026) und ist nicht Teil des Modells.')
with open(os.path.join(OUT, 'SALDO_LFD.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')


# ---------------------------------------------------------------- 4 Grafik
def svg():
    W, H, Lr, R, O, U = 840, 440, 56, 250, 62, 40
    jahre = list(range(2020, 2033))
    vmin, vmax = -120, 60
    x = lambda j: Lr + (j - jahre[0]) * (W - Lr - R) / (len(jahre) - 1)
    y = lambda v: O + (vmax - v) * (H - O - U) / (vmax - vmin)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<text x="16" y="22" font-size="15" font-weight="600" fill="#191919">Saldo aus laufender Verwaltungstätigkeit 2020–2032 (Mio. EUR)</text>',
         '<text x="16" y="40" fill="#666666">Ist 2020–2025, ab 2026 Plan, korrigiert und Dämpfungsmodell (Beginn 2028)</text>']
    for v in range(vmin, vmax + 1, 20):
        s.append(f'<line x1="{Lr}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{"#9c9c9c" if v == 0 else "#e6e6e6"}" stroke-width="1"/>')
        s.append(f'<text x="{Lr-8}" y="{y(v)+4:.1f}" text-anchor="end" fill="#666666">{v}</text>')
    for j in jahre:
        s.append(f'<text x="{x(j):.1f}" y="{H-U+18}" text-anchor="middle" fill="#666666">{str(j)[2:] if j != 2020 else j}</text>')
    bw = (W - Lr - R) / (len(jahre) - 1) * 0.5
    for j in ist_j:
        v = IST[j]['saldo'][0]
        s.append(f'<rect x="{x(j)-bw/2:.1f}" y="{min(y(v), y(0)):.1f}" width="{bw:.1f}" height="{abs(y(v)-y(0)):.1f}" fill="#9c9c9c"/>')
    s.append(f'<text x="{x(2025):.1f}" y="{y(s25)-6:.1f}" text-anchor="middle" fill="#666666">{f(s25)}</text>')
    farben = {'Plan (HH 2027)': ('#9c9c9c', '6 4'), 'korrigiert, ohne Maßnahmen': ('#d63c3c', ''),
              'Dämpfung realistisch (3,5 %)': ('#257de0', ''), 'Dämpfung Best Case (2 %)': ('#7b4fd6', '')}
    for n, (sal, _, _) in ERG.items():
        col, dash = farben[n]
        pts = ' '.join(f'{x(j):.1f},{y(sal[j]):.1f}' for j in JAHRE)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    ys = sorted(((ERG[n][0][2032], n) for n in ERG), reverse=True)
    last = -1e9
    for v, n in ys:
        yy = max(y(v) + 4, last + 15)
        last = yy
        s.append(f'<text x="{x(2032)+8:.1f}" y="{yy:.1f}" fill="{farben[n][0]}">{n}: {f(v)}</text>')
    s.append('</svg>')
    return '\n'.join(s)


with open(os.path.join(OUT, 't19_saldo_lfd.svg'), 'w', encoding='utf-8') as fh:
    fh.write(svg())
with open(os.path.join(OUT, 't19_saldo_lfd.json'), 'w', encoding='utf-8') as fh:
    json.dump({'ist': {j: {'saldo': round(IST[j]['saldo'][0], 2), 'tilgung': round(TILGUNG[j][0], 2),
                           'ergebnis': round(IST[j]['erg'][0], 2)} for j in ist_j},
               'modell': {n: {'saldo': {j: round(v[0][j], 2) for j in JAHRE}, 'kassenkredit': {j: round(v[2][j], 2) for j in JAHRE}}
                          for n, v in ERG.items()}}, fh, ensure_ascii=False, indent=1)
print('Saldo lfd:', {j: round(IST[j]['saldo'][0], 1) for j in ist_j})
for n, v in ERG.items():
    print(n, {j: round(v[0][j], 1) for j in JAHRE}, 'KK', {j: round(v[2][j], 1) for j in JAHRE})
