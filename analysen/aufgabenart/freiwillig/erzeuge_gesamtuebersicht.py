#!/usr/bin/env python3
"""T5 – Gesamtübersicht freiwillige Leistungen 2023 bis 2030 (Auftrag Christian 04.12.2026 14:17/14:19).

Liest kennzahlen.csv (Zuschussbedarf je Objekt: Ist 2023 aus HH 2025, Ist 2024 aus HH 2026, Ist 2025, Plan 2026/2027
und Finanzplanung 2028–2030 aus HH 2027) und normierung.csv (Zuschuss je Nutzer). Linie 5 für 2023 und 2024 mit der
Zahlung laut Tabelle der Verwaltung (../verteilung/linie5_landkreisanteil.csv), weil das Konto 54711.531602 damals nicht
das Zahlungskonto war.

Ausgaben (Ordner dieses Skripts):
  gesamtuebersicht.csv                    eine Zeile je Objekt, 2023–2030, Veränderung, Zuschuss je Nutzer
  grafiken/gesamt_jahre.svg               Säulen: Zuschussbedarf der freiwilligen Produkte und aller Objekte je Jahr
  grafiken/gesamt_veraenderung.svg        Balken ab Mittellinie: Veränderung Ist 2023 → Plan 2027 je Objekt (Regel 4.7)
  AUSWERTUNG.md                           Tabelle zwischen den Markern <!-- GESAMT:START --> und <!-- GESAMT:END -->
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_gesamtuebersicht.py
"""
import csv
import os
import re

HIER = os.path.dirname(os.path.abspath(__file__))
JAHRE = [2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030]
ART = {2023: 'Ist', 2024: 'Ist', 2025: 'Ist', 2026: 'Plan', 2027: 'Plan', 2028: 'FiPla', 2029: 'FiPla', 2030: 'FiPla'}
FARBEN = """<style>
  .t{fill:#1f2328}.m{fill:#59636e}.g{stroke:#d0d7de}.ist{fill:#6e7781}.plan{fill:#0f766e}.fipla{fill:#5eb5ac}
  .gut{fill:#2563eb}.schlecht{fill:#ea580c}.achse{stroke:#59636e}
  @media (prefers-color-scheme: dark){.t{fill:#e6edf3}.m{fill:#9198a1}.g{stroke:#3d444d}.ist{fill:#9198a1}
  .plan{fill:#2dd4bf}.fipla{fill:#99e3da}.gut{fill:#60a5fa}.schlecht{fill:#fb923c}.achse{stroke:#9198a1}}
</style>"""


def eur(x, nk=0):
    if x is None:
        return '–'
    return f"{x:,.{nk}f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def mio(x):
    return f"{x / 1e6:.1f}".replace('.', ',')


def lesen():
    k = list(csv.DictReader(open(os.path.join(HIER, 'kennzahlen.csv'), encoding='utf-8'), delimiter=';'))
    l5 = {(int(r['haushaltsjahr']), r['dokument_id'][:6]): float(r['zahlung_gesamt_eur']) for r in csv.DictReader(
        open(os.path.join(HIER, '..', 'verteilung', 'linie5_landkreisanteil.csv'), encoding='utf-8'), delimiter='|')
        if r['wertart'] == 'Ergebnis'}
    norm = {}
    for r in csv.DictReader(open(os.path.join(HIER, 'normierung.csv'), encoding='utf-8'), delimiter=';'):
        if r['einheit'] == 'Kursstunde':
            continue
        if (r['jahr'], r['wertart']) in (('2025', 'Ergebnis'), ('2027', 'Ansatz')):
            norm.setdefault(r['produkt'], {})[r['jahr']] = (float(r['je_nutzer_eur']), r['einheit'])
    zeilen = []
    for x in k:
        w = {j: (float(x[f'zb_{j}']) if x[f'zb_{j}'] not in ('', None) else None) for j in JAHRE}
        if '54711.531602' in x['schluessel']:
            w[2023], w[2024] = l5[(2023, 'HH2025')], l5[(2024, 'HH2026')]
        w = {j: (0.0 if v is not None and abs(v) < 0.5 else v) for j, v in w.items()}
        p = x['schluessel'].split('.')[0].lstrip('-')
        n = norm.get(p, {})
        zeilen.append(dict(nr=x['nr'], gruppe=x['gruppe'], titel=x['titel'], in_summe=x['in_summe'], produkt=p,
                           **{f'zb_{j}': w[j] for j in JAHRE},
                           veraenderung_2023_2027=(w[2027] - w[2023]) if None not in (w[2023], w[2027]) else None,
                           veraenderung_2027_2030=(w[2030] - w[2027]) if None not in (w[2027], w[2030]) else None,
                           einheit=(n.get('2025') or n.get('2027') or (None, ''))[1],
                           je_nutzer_ist_2025=(n.get('2025') or (None,))[0],
                           je_nutzer_plan_2027=(n.get('2027') or (None,))[0]))
    return zeilen


def svg_jahre(zeilen, pfad):
    frei = [sum(r[f'zb_{j}'] or 0 for r in zeilen if r['in_summe'] == 'ja' and r['gruppe'][0] in '1234') for j in JAHRE]
    alle = [sum(r[f'zb_{j}'] or 0 for r in zeilen if r['in_summe'] == 'ja') for j in JAHRE]
    B, H, l, o, u = 720, 380, 56, 70, 300
    top = 20e6
    y = lambda v: u - v / top * (u - o)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{H}" viewBox="0 0 {B} {H}" '
         f'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Zuschussbedarf freiwillige Leistungen 2023 bis 2030">',
         FARBEN,
         '<text class="t" x="16" y="26" font-size="16" font-weight="bold">Zuschussbedarf der freiwilligen Leistungen 2023–2030</text>',
         '<text class="m" x="16" y="46" font-size="12">Mio. EUR · dunkle Säule: 15 freiwillige Produkte · helle Säule: alle 30 Objekte '
         '(mit vergleichbaren Zuwendungen und Mischnutzung)</text>']
    for v in range(0, 21, 5):
        s.append(f'<line class="g" x1="{l}" x2="{B - 16}" y1="{y(v * 1e6):.1f}" y2="{y(v * 1e6):.1f}"/>'
                 f'<text class="m" x="{l - 6}" y="{y(v * 1e6) + 4:.1f}" font-size="11" text-anchor="end">{v}</text>')
    breite = (B - 16 - l) / len(JAHRE)
    for i, j in enumerate(JAHRE):
        x0 = l + i * breite + 8
        kl = {'Ist': 'ist', 'Plan': 'plan', 'FiPla': 'fipla'}[ART[j]]
        s.append(f'<rect class="{kl}" opacity="0.35" x="{x0:.1f}" y="{y(alle[i]):.1f}" width="{breite - 16:.1f}" '
                 f'height="{u - y(alle[i]):.1f}"/>')
        s.append(f'<rect class="{kl}" x="{x0 + 8:.1f}" y="{y(frei[i]):.1f}" width="{breite - 32:.1f}" height="{u - y(frei[i]):.1f}"/>')
        s.append(f'<text class="t" x="{x0 + (breite - 16) / 2:.1f}" y="{y(alle[i]) - 5:.1f}" font-size="11" '
                 f'text-anchor="middle">{mio(alle[i])}</text>')
        s.append(f'<text class="t" x="{x0 + (breite - 16) / 2:.1f}" y="{y(frei[i]) + 14:.1f}" font-size="11" '
                 f'text-anchor="middle" font-weight="bold" style="fill:#fff">{mio(frei[i])}</text>')
        s.append(f'<text class="m" x="{x0 + (breite - 16) / 2:.1f}" y="{u + 16}" font-size="11" text-anchor="middle">{j}</text>')
        s.append(f'<text class="m" x="{x0 + (breite - 16) / 2:.1f}" y="{u + 30}" font-size="10" text-anchor="middle">{ART[j]}</text>')
    s.append(f'<text class="m" x="16" y="{H - 14}" font-size="10">Quellen: HH2025_T1 (Ist 2023), HH2026_T1 (Ist 2024), '
             f'HH2027_T1 (ab 2025); Linie 5 2023/2024 laut Tabelle der Verwaltung. [R]</text>')
    s.append('</svg>')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(s) + '\n')
    return frei, alle


def svg_veraenderung(zeilen, pfad, anzahl=10):
    """Größte Anstiege oben (orange), alle Rückgänge unten (blau), Balken ab Mittellinie (Regel 4.6/4.7)."""
    r = [z for z in zeilen if z['in_summe'] == 'ja' and z['veraenderung_2023_2027'] is not None]
    plus = sorted((z for z in r if z['veraenderung_2023_2027'] > 0), key=lambda z: -z['veraenderung_2023_2027'])[:anzahl]
    minus = sorted((z for z in r if z['veraenderung_2023_2027'] < 0), key=lambda z: -z['veraenderung_2023_2027'])
    r = plus + minus
    B, zeile, o = 720, 26, 84
    H = o + zeile * len(r) + 40
    mitte, halb = 370, 270
    m = max(abs(z['veraenderung_2023_2027']) for z in r)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{H}" viewBox="0 0 {B} {H}" '
         f'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Veränderung des Zuschussbedarfs je Objekt">',
         FARBEN,
         '<text class="t" x="16" y="26" font-size="16" font-weight="bold">Wo der Zuschussbedarf seit 2023 wächst</text>',
         '<text class="m" x="16" y="46" font-size="12">Veränderung des Zuschussbedarfs, Ist 2023 → Plan 2027, in TEUR · '
         f'die {len(plus)} größten Anstiege (orange) und alle {len(minus)} Rückgänge (blau)</text>',
         f'<text class="m" x="{mitte - 6}" y="{o - 12}" font-size="11" text-anchor="end">← sinkt</text>',
         f'<text class="m" x="{mitte + 6}" y="{o - 12}" font-size="11">steigt →</text>']
    for i, z in enumerate(r):
        v = z['veraenderung_2023_2027']
        w = max(abs(v) / m * halb, 1.5)
        yy = o + i * zeile
        x0 = mitte if v > 0 else mitte - w
        s.append(f'<text class="t" x="16" y="{yy + 15}" font-size="12">{z["titel"][:46]}</text>')
        s.append(f'<rect class="{"schlecht" if v > 0 else "gut"}" x="{x0:.1f}" y="{yy + 4}" width="{w:.1f}" height="{zeile - 8}"/>')
        lab = ('+' if v > 0 else '−') + eur(abs(v) / 1000)
        s.append(f'<text class="t" x="{(mitte + w + 6) if v > 0 else (mitte + 6):.1f}" y="{yy + 15}" font-size="11">{lab}</text>')
    s.append(f'<line class="achse" x1="{mitte}" x2="{mitte}" y1="{o - 4}" y2="{o + zeile * len(r)}"/>')
    s.append(f'<text class="m" x="16" y="{H - 14}" font-size="10">Ist 2023: HH2025_T1, Plan 2027: HH2027_T1; '
             f'Linie 5 2023 laut Tabelle HH2025_T1 S. 62. [R]</text>')
    s.append('</svg>')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(s) + '\n')
    return r


def tabelle(zeilen):
    kopf = ('| Objekt | Ist 2023 | Ist 2024 | Ist 2025 | Plan 2026 | Plan 2027 | FiPla 2028 | FiPla 2029 | FiPla 2030 | '
            'Veränd. 2023→2027 | je Nutzer Ist 2025 / Plan 2027 [R] |')
    t = [kopf, '|---|' + '---:|' * 9 + '---|']
    gruppe = None
    for z in zeilen:
        if z['gruppe'] != gruppe:
            gruppe = z['gruppe']
            t.append(f"| **{gruppe}** | | | | | | | | | | |")
        name = z['titel'] if z['in_summe'] == 'ja' else f"davon {z['titel']}"
        nutzer = ''
        if z['je_nutzer_ist_2025'] is not None:
            nutzer = f"{eur(z['je_nutzer_ist_2025'])} / {eur(z['je_nutzer_plan_2027'])} EUR je {z['einheit']}"
        v = z['veraenderung_2023_2027']
        t.append(f"| {name} | " + ' | '.join(eur(z[f'zb_{j}']) for j in JAHRE) +
                 f" | {('+' if v and v > 0 else '−' if v and v < 0 else '') + eur(abs(v)) if v is not None else '–'} | {nutzer} |")
    for titel, f in (('Freiwillige Produkte (Gruppen 1–4)', lambda z: z['gruppe'][0] in '1234'),
                     ('Alle 30 Objekte', lambda z: True)):
        w = [sum(z[f'zb_{j}'] or 0 for z in zeilen if z['in_summe'] == 'ja' and f(z)) for j in JAHRE]
        t.append(f"| **{titel}** | " + ' | '.join(f"**{eur(x)}**" for x in w) + f" | **+{eur(w[4] - w[0])}** | |")
    return t


def main():
    zeilen = lesen()
    os.makedirs(os.path.join(HIER, 'grafiken'), exist_ok=True)
    frei, alle = svg_jahre(zeilen, os.path.join(HIER, 'grafiken', 'gesamt_jahre.svg'))
    top = svg_veraenderung(zeilen, os.path.join(HIER, 'grafiken', 'gesamt_veraenderung.svg'))
    felder = list(zeilen[0])
    with open(os.path.join(HIER, 'gesamtuebersicht.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows({k: (round(v, 2) if isinstance(v, float) else v) for k, v in z.items()} for z in zeilen)
    pfad = os.path.join(HIER, 'AUSWERTUNG.md')
    text = open(pfad, encoding='utf-8').read()
    neu = '<!-- GESAMT:START -->\n' + '\n'.join(tabelle(zeilen)) + '\n<!-- GESAMT:END -->'
    text, n = re.subn(r'<!-- GESAMT:START -->.*?<!-- GESAMT:END -->', lambda _: neu, text, flags=re.S)
    if n != 1:
        raise SystemExit('Marker GESAMT in AUSWERTUNG.md fehlt')
    open(pfad, 'w', encoding='utf-8').write(text)
    print('Freiwillige Produkte:', ' '.join(mio(x) for x in frei))
    print('Alle Objekte:        ', ' '.join(mio(x) for x in alle))
    print('Größte Veränderungen:', '; '.join(f"{z['titel'][:25]} {eur(z['veraenderung_2023_2027'])}" for z in top))
    sinkt = [z['titel'] for z in zeilen if z['in_summe'] == 'ja' and (z['veraenderung_2023_2027'] or 0) < 0]
    print('Sinkend 2023→2027:', sinkt)


if __name__ == '__main__':
    main()
