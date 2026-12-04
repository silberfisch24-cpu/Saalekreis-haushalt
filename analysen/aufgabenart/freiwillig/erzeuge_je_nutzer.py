#!/usr/bin/env python3
"""T5 – Kosten je Nutzer 2023–2027 je Objekt mit Nutzerzahl im Plan (Christian 04.12.2026 14:31 und 14:46).

Liest normierung.csv (aus erzeuge_normierung.py: Nutzer aus der Zeile „Grundzahlen“, Zuschussbedarf = −Zeile 25).
Je Jahr gilt der jüngste Plan: Ist 2023 (HH2025_T1), Ist 2024 (HH2026_T1), Ist 2025, Plan 2026 und 2027 (HH2027_T1).

Gebäudeunterhalt: Konten 521100 (allgemeine Werterhaltung) und 521101 (Wartung baulicher Anlagen) des Produkts. Sie stehen
bis 2026 im Fachprodukt und ab 2027 gesammelt im Immobilienmanagement 11171 (nicht je Gebäude). Vergleichbar über alle
Jahre ist deshalb der Zuschussbedarf ohne diese Konten („ohne Gebäudeunterhalt“) [R].

Ausgaben (Ordner dieses Skripts):
  je_nutzer.csv                   eine Zeile je Objekt und Einheit, Jahre 2023–2027
  grafiken/je_nutzer_<nr>.svg     je Objekt zwei Kurven: Nutzer und Kosten je Nutzer (mit/ohne Gebäudeunterhalt)
  AUSWERTUNG.md                   Grafiken zwischen <!-- JENUTZER-GRAFIKEN:START/END -->,
                                  Tabelle zwischen <!-- JENUTZER:START --> und <!-- JENUTZER:END -->
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_je_nutzer.py
"""
import csv
import os
import re
import sqlite3

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
JAHRE = [(2023, 'Ergebnis'), (2024, 'Ergebnis'), (2025, 'Ergebnis'), (2026, 'Ansatz'), (2027, 'Ansatz')]
QUELLE = {2023: ('db/haushalt_2025.sqlite', 2025, 'Beschluss', 'HH2025_T1'),
          2024: ('db/haushalt_2026.sqlite', 2026, 'Beschluss', 'HH2026_T1'),
          2025: ('db/haushalt.sqlite', 2027, 'Vorlage', 'HH2027_T1'),
          2026: ('db/haushalt.sqlite', 2027, 'Vorlage', 'HH2027_T1'),
          2027: ('db/haushalt.sqlite', 2027, 'Vorlage', 'HH2027_T1')}
GEBAEUDE = ('521100', '521101')
EINHEIT_GRAFIK = {'Besucher', 'Schüler', 'Teilnehmer'}   # Kursstunden nur in der Tabelle
KURZ = {'Kulturhistorisches Museum Schloss Merseburg': 'Museum Schloss Merseburg',
        'Kreismusikschule Merseburg': 'Musikschule Merseburg',
        'Kreismusikschule Außenstelle Querfurt': 'Musikschule Querfurt',
        'Kreismusikschule „Carl Loewe“ Halle': 'Musikschule Halle',
        'Kreisvolkshochschule': 'Volkshochschule'}
MEHRZAHL = {'Besucher': 'Besucher', 'Schüler': 'Schüler', 'Teilnehmer': 'Teilnehmer', 'Kursstunde': 'Kursstunden'}
FARBEN = """<style>
  .t{fill:#1f2328}.m{fill:#59636e}.g{stroke:#d0d7de}.linie{stroke:#59636e;stroke-width:2;fill:none}
  .ohne{stroke:#59636e;stroke-width:1.5;stroke-dasharray:4 3;fill:none}
  .ist{fill:#6e7781}.plan{fill:#0f766e}
  @media (prefers-color-scheme: dark){.t{fill:#e6edf3}.m{fill:#9198a1}.g{stroke:#3d444d}
  .linie{stroke:#9198a1}.ohne{stroke:#9198a1}.ist{fill:#9198a1}.plan{fill:#2dd4bf}}
</style>"""  # Ist grau, Plan Petrol wie erzeuge_gesamtuebersicht.py (Checkliste Abschnitt 5)


def eur(x, nk=0):
    return f"{x:,.{nk}f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def gebaeude(produkt, jahr):
    """Summe 521100 + 521101 des Produkts im Jahr: (betrag, seite) oder (0, None)."""
    db, pj, ps, _ = QUELLE[jahr]
    art = dict(JAHRE)[jahr]
    c = sqlite3.connect(os.path.join(ROOT, db))
    b, s = c.execute("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? AND "
                     "plan='Ergebnisplan' AND ebene='konto' AND produkt_nr=? AND jahr=? AND art=? "
                     "AND sachkonto IN (?, ?)", (pj, ps, produkt, jahr, art) + GEBAEUDE).fetchone()
    return (b or 0.0), s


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
            r = jr[j]
            n, zb = int(r['menge']), float(r['zuschussbedarf_eur'])
            g, sg = gebaeude(p, j)
            z[f'nutzer_{j}'] = n
            z[f'zuschussbedarf_{j}'] = round(zb, 2)
            z[f'gebaeudeunterhalt_{j}'] = round(g, 2)
            z[f'seite_geb_{j}'] = sg
            z[f'je_nutzer_{j}'] = round(zb / n, 2)
            z[f'je_nutzer_ohne_geb_{j}'] = round((zb - g) / n, 2)
            z[f'beleg_{j}'] = f"{r['dokument_id']} S. {r['seite_menge']}/{r['seite_zuschuss']}"
        z['veraenderung_2023_2027_pct'] = round((z['je_nutzer_2027'] / z['je_nutzer_2023'] - 1) * 100, 1)
        z['veraenderung_ohne_geb_2023_2027_pct'] = round((z['je_nutzer_ohne_geb_2027'] / z['je_nutzer_ohne_geb_2023'] - 1) * 100, 1)
        zeilen.append(z)
    return zeilen


def panel(s, x0, breite, werte, werte2, titel, nk, oben=52, hoehe=120):
    """Ein Liniendiagramm 2023–2027 mit Nullachse; werte2 gestrichelt (optional)."""
    alle = [v for v in werte + (werte2 or []) if v is not None]
    hi = max(alle) * 1.18
    jx = [x0 + 18 + i * (breite - 36) / 4 for i in range(5)]
    y = lambda v: oben + hoehe - v / hi * hoehe
    s.append(f'<text class="t" x="{x0}" y="{oben - 14}" font-size="12" font-weight="bold">{titel}</text>')
    s.append(f'<line class="g" x1="{x0}" x2="{x0 + breite}" y1="{oben + hoehe}" y2="{oben + hoehe}"/>')
    if werte2 and any(a != b for a, b in zip(werte, werte2)):
        s.append('<polyline class="ohne" points="' + ' '.join(f'{x:.1f},{y(v):.1f}' for x, v in zip(jx, werte2)) + '"/>')
    s.append('<polyline class="linie" points="' + ' '.join(f'{x:.1f},{y(v):.1f}' for x, v in zip(jx, werte)) + '"/>')
    for i, (x, v) in enumerate(zip(jx, werte)):
        kl = 'ist' if i < 3 else 'plan'
        s.append(f'<circle class="{kl}" cx="{x:.1f}" cy="{y(v):.1f}" r="4"/>')
        s.append(f'<text class="t" x="{x:.1f}" y="{y(v) - 9:.1f}" font-size="11" text-anchor="middle">{eur(v, nk)}</text>')
        s.append(f'<text class="m" x="{x:.1f}" y="{oben + hoehe + 16}" font-size="11" text-anchor="middle">{2023 + i}</text>')
        s.append(f'<text class="m" x="{x:.1f}" y="{oben + hoehe + 29}" font-size="9.5" text-anchor="middle">'
                 f'{"Ist" if i < 3 else "Plan"}</text>')


def svg_objekt(z, pfad):
    B, H = 720, 262
    jahre = [j for j, _ in JAHRE]
    nutzer = [z[f'nutzer_{j}'] for j in jahre]
    je = [z[f'je_nutzer_{j}'] for j in jahre]
    ohne = [z[f'je_nutzer_ohne_geb_{j}'] for j in jahre]
    mz = MEHRZAHL[z['einheit']]
    hat_geb = any(a != b for a, b in zip(je, ohne))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{H}" viewBox="0 0 {B} {H}" '
         f'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="{z["objekt"]}: {mz} und Kosten je {z["einheit"]}">',
         FARBEN,
         f'<text class="t" x="16" y="22" font-size="15" font-weight="bold">{z["objekt"]}</text>']
    panel(s, 16, 320, nutzer, None, f'{mz} (Anzahl)', 0, oben=62)
    panel(s, 380, 320, je, ohne if hat_geb else None, f'Zuschussbedarf je {z["einheit"]} (EUR)', 0, oben=62)
    leg = 'Punkte: grau Ist, petrol Plan'
    if hat_geb:
        leg += ' · gestrichelt: ohne Gebäudeunterhalt (ab 2027 im Immobilienmanagement)'
    s.append(f'<text class="m" x="16" y="{H - 24}" font-size="10">{leg}</text>')
    s.append(f'<text class="m" x="16" y="{H - 10}" font-size="10">Quelle: {z["beleg_2023"]}, {z["beleg_2024"]}, '
             f'{z["beleg_2027"]} (Nutzer/Zuschuss). [R]</text>')
    s.append('</svg>')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(s) + '\n')


def tabelle(zeilen):
    t = ['| Objekt | Einheit | Ist 2023 | Ist 2024 | Ist 2025 | Plan 2026 | Plan 2027 | Nutzer 2023 → 2025 → 2027 '
         '| Veränd. 2023→2027 | Belege (Nutzer/Zuschuss) |',
         '|---|---|---:|---:|---:|---:|---:|---|---:|---|']
    vz = lambda v: f"{'+' if v > 0 else '−'}{eur(abs(v))} %"
    for z in zeilen:
        t.append(f"| {z['objekt']} | je {z['einheit']} | "
                 + ' | '.join(eur(z[f'je_nutzer_{j}'], 2) for j, _ in JAHRE)
                 + f" | {eur(z['nutzer_2023'])} → {eur(z['nutzer_2025'])} → {eur(z['nutzer_2027'])} | "
                 f"{vz(z['veraenderung_2023_2027_pct'])} | {z['beleg_2023']}; {z['beleg_2024']}; {z['beleg_2027']} |")
        if any(z[f'gebaeudeunterhalt_{j}'] for j, _ in JAHRE):
            t.append(f"| ohne Gebäudeunterhalt | je {z['einheit']} | "
                     + ' | '.join(eur(z[f'je_nutzer_ohne_geb_{j}'], 2) for j, _ in JAHRE)
                     + f" | Gebäudeunterhalt: {' / '.join(eur(z[f'gebaeudeunterhalt_{j}']) for j, _ in JAHRE)} EUR | "
                     f"{vz(z['veraenderung_ohne_geb_2023_2027_pct'])} | Konten 521100, 521101: "
                     f"{QUELLE[2023][3]} S. {z['seite_geb_2023']}; {QUELLE[2024][3]} S. {z['seite_geb_2024']}; "
                     f"{QUELLE[2025][3]} S. {z['seite_geb_2025']} |")
    return t


def ersetzen(text, marke, inhalt):
    neu = f'<!-- {marke}:START -->\n{inhalt}\n<!-- {marke}:END -->'
    text, n = re.subn(rf'<!-- {marke}:START -->.*?<!-- {marke}:END -->', lambda _: neu, text, flags=re.S)
    if n != 1:
        raise SystemExit(f'Marker {marke} in AUSWERTUNG.md fehlt')
    return text


def main():
    zeilen = lesen()
    os.makedirs(os.path.join(HIER, 'grafiken'), exist_ok=True)
    bilder = []
    for z in zeilen:
        if z['einheit'] not in EINHEIT_GRAFIK:
            continue
        name = f"je_nutzer_{z['produkt']}.svg"
        svg_objekt(z, os.path.join(HIER, 'grafiken', name))
        bilder.append(f"![{z['objekt']}: {MEHRZAHL[z['einheit']]} und Zuschussbedarf je {z['einheit']} 2023–2027]"
                      f"(grafiken/{name})")
    with open(os.path.join(HIER, 'je_nutzer.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(zeilen)
    p = os.path.join(HIER, 'AUSWERTUNG.md')
    text = open(p, encoding='utf-8').read()
    text = ersetzen(text, 'JENUTZER-GRAFIKEN', '\n\n'.join(bilder))
    text = ersetzen(text, 'JENUTZER', '\n'.join(tabelle(zeilen)))
    open(p, 'w', encoding='utf-8').write(text)
    for z in zeilen:
        print(f"{z['objekt']:26} {z['einheit']:10} "
              + ' '.join(f"{z[f'je_nutzer_{j}']:8.2f}/{z[f'je_nutzer_ohne_geb_{j}']:8.2f}" for j, _ in JAHRE)
              + f"  {z['veraenderung_2023_2027_pct']:+6.1f} {z['veraenderung_ohne_geb_2023_2027_pct']:+6.1f}")


if __name__ == '__main__':
    main()
