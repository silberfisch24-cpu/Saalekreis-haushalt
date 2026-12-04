#!/usr/bin/env python3
"""T5 – Kosten je Nutzer 2023–2027 über alle Objekte mit Nutzerzahl im Plan (Auftrag Christian 04.12.2026 14:31).

Liest normierung.csv (aus erzeuge_normierung.py, Mengen aus der Zeile „Grundzahlen“, Zuschussbedarf = −Zeile 25).
Je Jahr gilt der jüngste Plan: Ist 2023 (HH2025_T1), Ist 2024 (HH2026_T1), Ist 2025, Plan 2026 und 2027 (HH2027_T1).

Ausgaben (Ordner dieses Skripts):
  je_nutzer.csv                     eine Zeile je Objekt und Einheit, Jahre 2023–2027
  grafiken/je_nutzer_veraenderung.svg  Balken ab Mittellinie: Veränderung je Nutzer Ist 2023 → Plan 2027 in %,
                                       Strich = Ist 2025 (Regel 4.6/4.7)
  AUSWERTUNG.md                     Tabelle zwischen <!-- JENUTZER:START --> und <!-- JENUTZER:END -->
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_je_nutzer.py
"""
import csv
import os
import re

HIER = os.path.dirname(os.path.abspath(__file__))
JAHRE = [(2023, 'Ergebnis'), (2024, 'Ergebnis'), (2025, 'Ergebnis'), (2026, 'Ansatz'), (2027, 'Ansatz')]
KURZ = {'Kulturhistorisches Museum Schloss Merseburg': 'Museum Schloss Merseburg',
        'Kreismusikschule Merseburg': 'Musikschule Merseburg',
        'Kreismusikschule Außenstelle Querfurt': 'Musikschule Querfurt',
        'Kreismusikschule „Carl Loewe“ Halle': 'Musikschule Halle',
        'Kreisvolkshochschule': 'Volkshochschule'}
FARBEN = """<style>
  .t{fill:#1f2328}.m{fill:#59636e}.gut{fill:#2563eb}.schlecht{fill:#ea580c}.achse{stroke:#59636e}
  .strich{stroke:#1f2328;stroke-width:2.5}
  @media (prefers-color-scheme: dark){.t{fill:#e6edf3}.m{fill:#9198a1}.gut{fill:#60a5fa}.schlecht{fill:#fb923c}
  .achse{stroke:#9198a1}.strich{stroke:#e6edf3}}
</style>"""  # wie erzeuge_gesamtuebersicht.py


def eur(x, nk=0):
    return f"{x:,.{nk}f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def lesen():
    d = {}
    for r in csv.DictReader(open(os.path.join(HIER, 'normierung.csv'), encoding='utf-8'), delimiter=';'):
        j, ar = int(r['jahr']), r['wertart']
        if (j, ar) in JAHRE:
            d.setdefault((r['produkt'], r['objekt'], r['einheit']), {})[j] = r
    zeilen = []
    for (p, o, e), jr in d.items():
        z = dict(produkt=p, objekt=KURZ.get(o, o), einheit=e)
        for j, _ in JAHRE:
            r = jr.get(j)
            z[f'nutzer_{j}'] = int(r['menge']) if r else None
            z[f'je_nutzer_{j}'] = float(r['je_nutzer_eur']) if r else None
            z[f'beleg_{j}'] = f"{r['dokument_id']} S. {r['seite_menge']}/{r['seite_zuschuss']}" if r else ''
        a, b, c = z['je_nutzer_2023'], z['je_nutzer_2025'], z['je_nutzer_2027']
        z['veraenderung_2023_2025_pct'] = round((b / a - 1) * 100, 1)
        z['veraenderung_2023_2027_pct'] = round((c / a - 1) * 100, 1)
        zeilen.append(z)
    return zeilen


def svg(zeilen, pfad):
    r = sorted(zeilen, key=lambda z: -z['veraenderung_2023_2027_pct'])   # größte Belastung oben
    B, zeile, o = 720, 34, 92
    H = o + zeile * len(r) + 56
    mitte, halb = 400, 150
    m = max(max(abs(z['veraenderung_2023_2027_pct']), abs(z['veraenderung_2023_2025_pct'])) for z in r)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{H}" viewBox="0 0 {B} {H}" '
         'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Veränderung des Zuschussbedarfs je Nutzer">',
         FARBEN,
         '<text class="t" x="16" y="26" font-size="16" font-weight="bold">Was ein Nutzer den Landkreis kostet</text>',
         '<text class="m" x="16" y="46" font-size="12">Veränderung des Zuschussbedarfs je Nutzer, Ist 2023 → Plan 2027, '
         'in % · Strich = Ist 2025</text>',
         '<text class="m" x="16" y="62" font-size="12">orange: je Nutzer teurer · blau: je Nutzer günstiger</text>',
         f'<text class="m" x="{mitte - 6}" y="{o - 10}" font-size="11" text-anchor="end">← sinkt</text>',
         f'<text class="m" x="{mitte + 6}" y="{o - 10}" font-size="11">steigt →</text>']
    for i, z in enumerate(r):
        v, v25 = z['veraenderung_2023_2027_pct'], z['veraenderung_2023_2025_pct']
        w = max(abs(v) / m * halb, 1.5)
        yy = o + i * zeile
        x0 = mitte if v > 0 else mitte - w
        s.append(f'<text class="t" x="16" y="{yy + 14}" font-size="12">{z["objekt"]} (je {z["einheit"]})</text>')
        s.append(f'<text class="m" x="16" y="{yy + 28}" font-size="10.5">{eur(z["je_nutzer_2023"])} → '
                 f'{eur(z["je_nutzer_2025"])} → {eur(z["je_nutzer_2027"])} EUR (2023 · 2025 · 2027)</text>')
        s.append(f'<rect class="{"schlecht" if v > 0 else "gut"}" x="{x0:.1f}" y="{yy + 6}" width="{w:.1f}" height="18"/>')
        x25 = mitte + v25 / m * halb
        s.append(f'<line class="strich" x1="{x25:.1f}" x2="{x25:.1f}" y1="{yy + 2}" y2="{yy + 28}"/>')
        lab = ('+' if v > 0 else '−') + eur(abs(v)) + ' %'
        xl = max(mitte + (w if v > 0 else 0), x25) + 8
        s.append(f'<text class="t" x="{xl:.1f}" y="{yy + 19}" font-size="11">{lab}</text>')
    s.append(f'<line class="achse" x1="{mitte}" x2="{mitte}" y1="{o - 4}" y2="{o + zeile * len(r)}"/>')
    s.append(f'<text class="m" x="16" y="{H - 30}" font-size="10">Nutzer: Zeile „Grundzahlen“ des Produktblatts; '
             'Zuschussbedarf: Zeile 25 des Teilergebnisplans. [R]</text>')
    s.append(f'<text class="m" x="16" y="{H - 16}" font-size="10">Ist 2023: HH2025_T1, Ist 2024: HH2026_T1, '
             'Ist 2025 bis Plan 2027: HH2027_T1; Seiten in der Tabelle.</text>')
    s.append('</svg>')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(s) + '\n')
    return r


def tabelle(zeilen):
    t = ['| Objekt | Einheit | Ist 2023 | Ist 2024 | Ist 2025 | Plan 2026 | Plan 2027 | Nutzer 2023 → 2025 → 2027 '
         '| Veränd. je Nutzer 2023→2027 | Belege (Nutzer/Zuschuss) |',
         '|---|---|---:|---:|---:|---:|---:|---|---:|---|']
    for z in zeilen:
        v = z['veraenderung_2023_2027_pct']
        t.append(f"| {z['objekt']} | je {z['einheit']} | "
                 + ' | '.join(eur(z[f'je_nutzer_{j}'], 2) for j, _ in JAHRE)
                 + f" | {eur(z['nutzer_2023'])} → {eur(z['nutzer_2025'])} → {eur(z['nutzer_2027'])} | "
                 f"{'+' if v > 0 else '−'}{eur(abs(v))} % | "
                 f"{z['beleg_2023']}; {z['beleg_2024']}; {z['beleg_2027']} |")
    return t


def main():
    zeilen = lesen()
    os.makedirs(os.path.join(HIER, 'grafiken'), exist_ok=True)
    svg(zeilen, os.path.join(HIER, 'grafiken', 'je_nutzer_veraenderung.svg'))
    with open(os.path.join(HIER, 'je_nutzer.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(zeilen)
    p = os.path.join(HIER, 'AUSWERTUNG.md')
    text = open(p, encoding='utf-8').read()
    neu = '<!-- JENUTZER:START -->\n' + '\n'.join(tabelle(zeilen)) + '\n<!-- JENUTZER:END -->'
    text, n = re.subn(r'<!-- JENUTZER:START -->.*?<!-- JENUTZER:END -->', lambda _: neu, text, flags=re.S)
    if n != 1:
        raise SystemExit('Marker JENUTZER in AUSWERTUNG.md fehlt')
    open(p, 'w', encoding='utf-8').write(text)
    for z in zeilen:
        print(f"{z['objekt']:28} {z['einheit']:10} {z['je_nutzer_2023']:9.2f} {z['je_nutzer_2025']:9.2f} "
              f"{z['je_nutzer_2027']:9.2f} {z['veraenderung_2023_2025_pct']:+6.1f} {z['veraenderung_2023_2027_pct']:+6.1f}")


if __name__ == '__main__':
    main()
