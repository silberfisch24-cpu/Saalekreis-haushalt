#!/usr/bin/env python3
"""T5 – Gegencheck Besucherzahlen der Kultureinrichtungen über die Eintrittserlöse (Christian 04.12.2026 14:49/14:53).

Rechnung [R]: Erlöse Konto 446102 („Sonstige privatrechtliche Leistungsentgelte“, Einstufung als Eintritt [E]) geteilt
durch einen Eintrittspreis ergibt die Zahl zahlender Besucher. Spanne: höchster Preis (alle zahlen voll) bis niedrigster
Preis (alle ermäßigt). Kinder bis 18 Jahre zahlen keinen Eintritt und fehlen in der Schätzung.

Preise (Recherche 04.12.2026, keine Haushaltsquelle):
  Burg Querfurt     6 EUR, ermäßigt 4 EUR (burg-querfurt.de/de/eintrittspreise.html); ältere Seite 5/3 EUR → Spanne 3–6
  Museum Merseburg  6 EUR, ermäßigt 4 EUR (nur Drittseiten, z. B. tourispo.de); ältere Preise unbekannt → Spanne 3–6
  Bauernmuseum      kein belastbarer Preis (eine Bewertung nennt 2 EUR) → Spanne 2–6
Erlöse und gemeldete Besucher: jüngster Plan je Jahr (Ist 2023 HH2025_T1, Ist 2024 HH2026_T1, Ist 2025 HH2027_T1).

Ausgaben: gegencheck_besucher.csv, grafiken/gegencheck_besucher.svg,
          AUSWERTUNG.md zwischen <!-- GEGENCHECK:START --> und <!-- GEGENCHECK:END -->
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_gegencheck.py
"""
import csv
import os
import re
import sqlite3

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
QUELLE = {2023: ('db/haushalt_2025.sqlite', 2025, 'Beschluss', 'HH2025_T1'),
          2024: ('db/haushalt_2026.sqlite', 2026, 'Beschluss', 'HH2026_T1'),
          2025: ('db/haushalt.sqlite', 2027, 'Vorlage', 'HH2027_T1')}
OBJEKTE = [('25212', 'Burg Querfurt', 3.0, 6.0), ('25211', 'Museum Schloss Merseburg', 3.0, 6.0),
           ('25213', 'Kreisbauernmuseum', 2.0, 6.0)]
KONTO = '446102'
FARBEN = """<style>
  .t{fill:#1f2328}.m{fill:#59636e}.g{stroke:#d0d7de}.ist{fill:#6e7781}.band{fill:#0f766e;opacity:.35}
  .bandrand{stroke:#0f766e;stroke-width:1.5}
  @media (prefers-color-scheme: dark){.t{fill:#e6edf3}.m{fill:#9198a1}.g{stroke:#3d444d}.ist{fill:#9198a1}
  .band{fill:#2dd4bf}.bandrand{stroke:#2dd4bf}}
</style>"""


def eur(x, nk=0):
    return f"{x:,.{nk}f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def lesen():
    besucher = {}
    for r in csv.DictReader(open(os.path.join(HIER, 'normierung.csv'), encoding='utf-8'), delimiter=';'):
        if r['wertart'] == 'Ergebnis' and r['einheit'] == 'Besucher':
            besucher[(r['produkt'], int(r['jahr']))] = (int(r['menge']), r['dokument_id'], r['seite_menge'])
    zeilen = []
    for p, name, pmin, pmax in OBJEKTE:
        for j, (db, pj, ps, dok) in QUELLE.items():
            c = sqlite3.connect(os.path.join(ROOT, db))
            e, s = c.execute("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? AND "
                             "plan='Ergebnisplan' AND ebene='konto' AND produkt_nr=? AND sachkonto=? AND jahr=? "
                             "AND art='Ergebnis'", (pj, ps, p, KONTO, j)).fetchone()
            n, dn, sn = besucher[(p, j)]
            zeilen.append(dict(produkt=p, objekt=name, jahr=j, besucher_gemeldet=n, beleg_besucher=f'{dn} S. {sn}',
                               erloes_446102_eur=round(e, 2), beleg_erloes=f'{dok} S. {s}',
                               preis_min_eur=pmin, preis_max_eur=pmax,
                               zahlende_min=round(e / pmax), zahlende_max=round(e / pmin),
                               anteil_min_pct=round(e / pmax / n * 100), anteil_max_pct=round(e / pmin / n * 100),
                               erloes_je_gemeldetem_besucher_eur=round(e / n, 2)))
    return zeilen


def svg(zeilen, pfad):
    B, o, zeile, gruppe = 720, 70, 26, 34
    objekte = [p for p, *_ in OBJEKTE]
    H = o + len(objekte) * (3 * zeile + gruppe) + 40
    x0, breite, xl = 110, 380, 510
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{H}" viewBox="0 0 {B} {H}" '
         'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Gemeldete und aus Eintritt geschätzte Besucher">',
         FARBEN,
         '<text class="t" x="16" y="24" font-size="16" font-weight="bold">Passen Besucherzahl und Eintrittserlös zusammen?</text>',
         '<text class="m" x="16" y="42" font-size="12">grauer Balken: gemeldete Besucher (Ist laut Plan) · grünes Band: zahlende '
         'Besucher, geschätzt aus dem Erlös [R]</text>',
         '<text class="m" x="16" y="57" font-size="12">Jedes Objekt mit eigener Skala. Kinder bis 18 zahlen keinen Eintritt '
         'und fehlen im Band.</text>']
    y = o
    for p in objekte:
        rs = [z for z in zeilen if z['produkt'] == p]
        m = max(max(z['besucher_gemeldet'], z['zahlende_max']) for z in rs) * 1.08
        s.append(f'<text class="t" x="16" y="{y + 12}" font-size="13" font-weight="bold">{rs[0]["objekt"]}</text>')
        y += 18
        for z in rs:
            w = z['besucher_gemeldet'] / m * breite
            a, b = x0 + z['zahlende_min'] / m * breite, x0 + z['zahlende_max'] / m * breite
            s.append(f'<text class="m" x="{x0 - 10}" y="{y + 14}" font-size="11" text-anchor="end">Ist {z["jahr"]}</text>')
            s.append(f'<rect class="ist" x="{x0}" y="{y + 3}" width="{w:.1f}" height="8"/>')
            s.append(f'<rect class="band" x="{a:.1f}" y="{y + 13}" width="{b - a:.1f}" height="8"/>')
            s.append(f'<line class="bandrand" x1="{a:.1f}" x2="{a:.1f}" y1="{y + 13}" y2="{y + 21}"/>')
            s.append(f'<line class="bandrand" x1="{b:.1f}" x2="{b:.1f}" y1="{y + 13}" y2="{y + 21}"/>')
            s.append(f'<text class="t" x="{xl}" y="{y + 11}" font-size="10.5">{eur(z["besucher_gemeldet"])} gemeldet</text>')
            s.append(f'<text class="t" x="{xl}" y="{y + 22}" font-size="10.5">{eur(z["zahlende_min"])}–'
                     f'{eur(z["zahlende_max"])} zahlend</text>')
            y += zeile
        y += gruppe - 18
    s.append(f'<text class="m" x="16" y="{H - 24}" font-size="10">Erlös: Konto 446102; Besucher: Zeile „Grundzahlen“. '
             'HH2025_T1, HH2026_T1, HH2027_T1, Seiten in der Tabelle.</text>')
    s.append(f'<text class="m" x="16" y="{H - 10}" font-size="10">Preise: Burg 3–6 EUR, Museum Merseburg 3–6 EUR, '
             'Bauernmuseum 2–6 EUR (Recherche 04.12.2026). [R]</text>')
    s.append('</svg>')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(s) + '\n')


def tabelle(zeilen):
    t = ['| Objekt | Jahr | Besucher gemeldet | Erlös 446102 | Preisspanne | zahlende Besucher [R] | Anteil an gemeldeten [R] '
         '| Erlös je gemeldetem Besucher [R] | Belege (Besucher; Erlös) |',
         '|---|---|---:|---:|---|---:|---:|---:|---|']
    for z in zeilen:
        t.append(f"| {z['objekt']} | Ist {z['jahr']} | {eur(z['besucher_gemeldet'])} | {eur(z['erloes_446102_eur'])} EUR | "
                 f"{eur(z['preis_min_eur'])}–{eur(z['preis_max_eur'])} EUR | {eur(z['zahlende_min'])}–{eur(z['zahlende_max'])} | "
                 f"{z['anteil_min_pct']}–{z['anteil_max_pct']} % | {eur(z['erloes_je_gemeldetem_besucher_eur'], 2)} EUR | "
                 f"{z['beleg_besucher']}; {z['beleg_erloes']} |")
    return t


def main():
    zeilen = lesen()
    os.makedirs(os.path.join(HIER, 'grafiken'), exist_ok=True)
    svg(zeilen, os.path.join(HIER, 'grafiken', 'gegencheck_besucher.svg'))
    with open(os.path.join(HIER, 'gegencheck_besucher.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(zeilen)
    p = os.path.join(HIER, 'AUSWERTUNG.md')
    text = open(p, encoding='utf-8').read()
    neu = '<!-- GEGENCHECK:START -->\n' + '\n'.join(tabelle(zeilen)) + '\n<!-- GEGENCHECK:END -->'
    text, n = re.subn(r'<!-- GEGENCHECK:START -->.*?<!-- GEGENCHECK:END -->', lambda _: neu, text, flags=re.S)
    if n != 1:
        raise SystemExit('Marker GEGENCHECK in AUSWERTUNG.md fehlt')
    open(p, 'w', encoding='utf-8').write(text)
    for z in zeilen:
        print(z['objekt'][:14], z['jahr'], z['besucher_gemeldet'], z['erloes_446102_eur'], z['zahlende_min'],
              z['zahlende_max'], z['anteil_min_pct'], z['anteil_max_pct'], z['erloes_je_gemeldetem_besucher_eur'],
              z['beleg_besucher'], z['beleg_erloes'])


if __name__ == '__main__':
    main()
