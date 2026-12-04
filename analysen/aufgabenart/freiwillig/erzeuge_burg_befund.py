#!/usr/bin/env python3
"""T5 – Grafiken zum Befund Burg Querfurt und Gebäudeunterhalt (Christian 04.12.2026 14:58).

1. grafiken/gebaeudeunterhalt_verlagerung.svg: Werterhaltung und Wartung (Konten 521100 + 521101) je Jahr 2023–2028,
   gestapelt: Immobilienmanagement 11171 und Kulturprodukte (25211, 25212, 25213, 26311, 26312). Zeigt die Verlagerung 2027.
2. grafiken/burg_befund.svg: Burg Querfurt, links gemeldete gegen zahlende Besucher Ist 2023–2025 (aus
   gegencheck_besucher.csv), rechts Gebäudeunterhalt im Produkt 25212 2023–2027.
Daten: jüngster Plan je Jahr (Ist 2023 HH2025_T1, Ist 2024 HH2026_T1, ab Ist 2025 HH2027_T1). Ausgabe gebaeudeunterhalt.csv.
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_burg_befund.py (nach erzeuge_gegencheck.py)
"""
import csv
import os
import sqlite3

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
QUELLE = {2023: ('db/haushalt_2025.sqlite', 2025, 'Beschluss', 'Ergebnis', 'HH2025_T1'),
          2024: ('db/haushalt_2026.sqlite', 2026, 'Beschluss', 'Ergebnis', 'HH2026_T1'),
          2025: ('db/haushalt.sqlite', 2027, 'Vorlage', 'Ergebnis', 'HH2027_T1'),
          2026: ('db/haushalt.sqlite', 2027, 'Vorlage', 'Ansatz', 'HH2027_T1'),
          2027: ('db/haushalt.sqlite', 2027, 'Vorlage', 'Ansatz', 'HH2027_T1'),
          2028: ('db/haushalt.sqlite', 2027, 'Vorlage', 'Finanzplanung', 'HH2027_T1')}
KULTUR = ['25211', '25212', '25213', '26311', '26312']
FARBEN = """<style>
  .t{fill:#1f2328}.m{fill:#59636e}.g{stroke:#d0d7de}.imm{fill:#8c959f}.kul{fill:#0f766e}.ist{fill:#6e7781}
  .band{fill:#0f766e;opacity:.35}.bandrand{stroke:#0f766e;stroke-width:1.5}.leer{fill:none;stroke:#8c959f;stroke-dasharray:3 3}
  @media (prefers-color-scheme: dark){.t{fill:#e6edf3}.m{fill:#9198a1}.g{stroke:#3d444d}.imm{fill:#6e7681}
  .kul{fill:#2dd4bf}.ist{fill:#9198a1}.band{fill:#2dd4bf}.bandrand{stroke:#2dd4bf}.leer{stroke:#6e7681}}
</style>"""  # wie erzeuge_gesamtuebersicht.py; Petrol = Fokusreihe, Grau = Bezugsreihe


def eur(x, nk=0):
    return f"{x:,.{nk}f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def unterhalt(produkt, jahr):
    db, pj, ps, art, dok = QUELLE[jahr]
    c = sqlite3.connect(os.path.join(ROOT, db))
    b, s = c.execute("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? AND plan='Ergebnisplan' "
                     "AND ebene='konto' AND produkt_nr=? AND jahr=? AND art=? AND sachkonto IN ('521100','521101')",
                     (pj, ps, produkt, jahr, art)).fetchone()
    return (b or 0.0), f'{dok} S. {s}'


def daten():
    zeilen = []
    for j in QUELLE:
        imm, bi = unterhalt('11171', j)
        kul = {p: unterhalt(p, j) for p in KULTUR}
        zeilen.append(dict(jahr=j, wertart=QUELLE[j][3], immobilienmanagement_11171=round(imm, 2), beleg_11171=bi,
                           kulturprodukte=round(sum(v for v, _ in kul.values()), 2),
                           burg_25212=round(kul['25212'][0], 2), beleg_25212=kul['25212'][1],
                           belege_kultur='; '.join(f'{p}: {b}' for p, (_, b) in kul.items())))
    return zeilen


def svg_verlagerung(zeilen, pfad):
    B, H, o, h = 720, 340, 80, 190
    x0, sp = 70, 100
    m = max(z['immobilienmanagement_11171'] + z['kulturprodukte'] for z in zeilen) * 1.15
    y = lambda v: o + h - v / m * h
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{H}" viewBox="0 0 {B} {H}" '
         'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Gebäudeunterhalt: Verlagerung 2027">', FARBEN,
         '<text class="t" x="16" y="24" font-size="16" font-weight="bold">Gebäudeunterhalt wandert 2027 aus den Kulturprodukten</text>',
         '<text class="m" x="16" y="42" font-size="12">Werterhaltung und Wartung (Konten 521100, 521101) in TEUR</text>',
         '<text class="m" x="16" y="57" font-size="12">petrol: in den Kulturprodukten · grau: im Immobilienmanagement 11171</text>',
         f'<line class="g" x1="{x0 - 20}" x2="{B - 20}" y1="{o + h}" y2="{o + h}"/>']
    for i, z in enumerate(zeilen):
        x = x0 + i * sp
        imm, kul = z['immobilienmanagement_11171'], z['kulturprodukte']
        s.append(f'<rect class="imm" x="{x}" y="{y(imm):.1f}" width="56" height="{o + h - y(imm):.1f}"/>')
        if kul:
            s.append(f'<rect class="kul" x="{x}" y="{y(imm + kul):.1f}" width="56" height="{y(imm) - y(imm + kul):.1f}"/>')
            s.append(f'<text class="t" x="{x + 28}" y="{y(imm + kul) - 6:.1f}" font-size="11" text-anchor="middle">'
                     f'{eur(kul / 1000)}</text>')
        else:
            s.append(f'<text class="m" x="{x + 28}" y="{y(imm) - 6:.1f}" font-size="10.5" text-anchor="middle">0</text>')
        s.append(f'<text class="t" x="{x + 28}" y="{y(imm) + 15:.1f}" font-size="11" text-anchor="middle" '
                 f'style="fill:#fff">{eur(imm / 1000)}</text>')
        s.append(f'<text class="m" x="{x + 28}" y="{o + h + 16}" font-size="11" text-anchor="middle">{z["jahr"]}</text>')
        s.append(f'<text class="m" x="{x + 28}" y="{o + h + 29}" font-size="9.5" text-anchor="middle">'
                 f'{ {"Ergebnis": "Ist", "Ansatz": "Plan", "Finanzplanung": "FiPla"}[z["wertart"]] }</text>')
    s.append(f'<text class="m" x="16" y="{H - 24}" font-size="10">Kulturprodukte: Museum Merseburg, Burg Querfurt, '
             'Bauernmuseum, Musikschulen Merseburg und Querfurt. 11171 ohne Aufteilung je Gebäude.</text>')
    s.append(f'<text class="m" x="16" y="{H - 10}" font-size="10">Ist 2023: HH2025_T1, Ist 2024: HH2026_T1, ab 2025: '
             'HH2027_T1 (11171 S. 716); Seiten in gebaeudeunterhalt.csv. [R]</text>')
    s.append('</svg>')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(s) + '\n')


def svg_burg(zeilen, gegen, pfad):
    B, H, o, h = 720, 330, 80, 150
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{H}" viewBox="0 0 {B} {H}" '
         'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Burg Querfurt: Besucher und Gebäudeunterhalt">', FARBEN,
         '<text class="t" x="16" y="24" font-size="16" font-weight="bold">Burg Querfurt: zwei Lücken in den Zahlen</text>',
         '<text class="t" x="16" y="56" font-size="12" font-weight="bold">Besucher: gemeldet (grau) und zahlend, geschätzt (Band)</text>',
         '<text class="t" x="400" y="56" font-size="12" font-weight="bold">Gebäudeunterhalt im Produkt (TEUR)</text>']
    # links: Besucher
    m = max(max(g['besucher_gemeldet'], g['zahlende_max']) for g in gegen) * 1.12
    y = lambda v: o + h - v / m * h
    s.append(f'<line class="g" x1="16" x2="350" y1="{o + h}" y2="{o + h}"/>')
    for i, g in enumerate(gegen):
        x = 40 + i * 105
        n, a, b = g['besucher_gemeldet'], g['zahlende_min'], g['zahlende_max']
        s.append(f'<rect class="ist" x="{x}" y="{y(n):.1f}" width="34" height="{o + h - y(n):.1f}"/>')
        s.append(f'<text class="t" x="{x + 17}" y="{y(n) - 5:.1f}" font-size="10.5" text-anchor="middle">{eur(n)}</text>')
        s.append(f'<rect class="band" x="{x + 40}" y="{y(b):.1f}" width="30" height="{y(a) - y(b):.1f}"/>')
        s.append(f'<line class="bandrand" x1="{x + 40}" x2="{x + 70}" y1="{y(b):.1f}" y2="{y(b):.1f}"/>')
        s.append(f'<line class="bandrand" x1="{x + 40}" x2="{x + 70}" y1="{y(a):.1f}" y2="{y(a):.1f}"/>')
        s.append(f'<text class="t" x="{x + 55}" y="{y(a) + 12:.1f}" font-size="10" text-anchor="middle">'
                 f'{eur(a / 1000)}–{eur(b / 1000)} Tsd.</text>')
        s.append(f'<text class="m" x="{x + 35}" y="{o + h + 16}" font-size="11" text-anchor="middle">Ist {g["jahr"]}</text>')
    # rechts: Gebäudeunterhalt Burg
    rz = [z for z in zeilen if z['jahr'] <= 2027]
    m2 = max(z['burg_25212'] for z in rz) * 1.2
    y2 = lambda v: o + h - v / m2 * h
    s.append(f'<line class="g" x1="390" x2="{B - 16}" y1="{o + h}" y2="{o + h}"/>')
    for i, z in enumerate(rz):
        x = 405 + i * 60
        v = z['burg_25212']
        if v:
            s.append(f'<rect class="kul" x="{x}" y="{y2(v):.1f}" width="38" height="{o + h - y2(v):.1f}"/>')
            s.append(f'<text class="t" x="{x + 19}" y="{y2(v) - 5:.1f}" font-size="10.5" text-anchor="middle">{eur(v / 1000)}</text>')
        else:
            s.append(f'<rect class="leer" x="{x}" y="{y2(198600):.1f}" width="38" height="{o + h - y2(198600):.1f}"/>')
            s.append(f'<text class="t" x="{x + 19}" y="{y2(198600) - 18:.1f}" font-size="10.5" text-anchor="middle">0</text>')
            s.append(f'<text class="m" x="{x + 19}" y="{y2(198600) - 5:.1f}" font-size="9.5" text-anchor="middle">→ 11171</text>')
        s.append(f'<text class="m" x="{x + 19}" y="{o + h + 16}" font-size="11" text-anchor="middle">{z["jahr"]}</text>')
        s.append(f'<text class="m" x="{x + 19}" y="{o + h + 29}" font-size="9.5" text-anchor="middle">'
                 f'{"Ist" if z["wertart"] == "Ergebnis" else "Plan"}</text>')
    s.append(f'<text class="m" x="16" y="{H - 38}" font-size="10">Zahlende: Erlös Konto 446102 ÷ 3 bis 6 EUR Eintritt; '
             'Kinder bis 18 und Burghof frei. Besucher S. 501, HH2025_T1 S. 516, HH2026_T1 S. 517.</text>')
    s.append(f'<text class="m" x="16" y="{H - 24}" font-size="10">Gebäudeunterhalt: Konten 521100, 521101; HH2025_T1 S. 518, '
             'HH2026_T1 S. 519, HH2027_T1 S. 503. Ab 2027 im Immobilienmanagement 11171 (S. 716).</text>')
    s.append(f'<text class="m" x="16" y="{H - 10}" font-size="10">[R] eigene Rechnung, Einstufung 446102 als Eintritt [E].</text>')
    s.append('</svg>')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(s) + '\n')


def main():
    zeilen = daten()
    gegen = [dict(jahr=int(r['jahr']), besucher_gemeldet=int(r['besucher_gemeldet']), zahlende_min=int(r['zahlende_min']),
                  zahlende_max=int(r['zahlende_max']))
             for r in csv.DictReader(open(os.path.join(HIER, 'gegencheck_besucher.csv'), encoding='utf-8'), delimiter=';')
             if r['produkt'] == '25212']
    os.makedirs(os.path.join(HIER, 'grafiken'), exist_ok=True)
    svg_verlagerung(zeilen, os.path.join(HIER, 'grafiken', 'gebaeudeunterhalt_verlagerung.svg'))
    svg_burg(zeilen, gegen, os.path.join(HIER, 'grafiken', 'burg_befund.svg'))
    with open(os.path.join(HIER, 'gebaeudeunterhalt.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(zeilen)
    for z in zeilen:
        print(z['jahr'], z['immobilienmanagement_11171'], z['kulturprodukte'], z['burg_25212'])


if __name__ == '__main__':
    main()
