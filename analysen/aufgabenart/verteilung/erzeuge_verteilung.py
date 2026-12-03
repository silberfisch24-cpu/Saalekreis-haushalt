#!/usr/bin/env python3
"""T5 – Verteilung der nicht pflichtigen Leistungen des Landkreises auf die Städte und Gemeinden.

Standortprinzip: Eine Leistung wird der Gemeinde zugeordnet, in der die Einrichtung steht oder der Empfänger sitzt
(Beleg je Zuordnung in `zuordnung_standorte.csv`). Wo der Plan keinen Ort nennt, bleibt sie „kreisweit“.
Wer die Leistung nutzt (Herkunft der Besucher, Schüler), steht nicht im Plan und wird nicht geschätzt.

Eingaben
  db/haushalt.sqlite              Planwerte (Ergebnisplan, Anlagen, Investitionen)
  gemeinde_grunddaten.csv         je Planjahr und Gemeinde: Einwohner, Kreisumlage (mit Beleg)
  zuordnung_standorte.csv         Objekt → Gemeinde, Kategorie (freiwillig_laufend | mischnutzung), Gültigkeit
  ../katalog_produkte.csv         Einstufung T5 (spielraum = freiwillig → Rest „kreisweit“)

Mehrjährig: Für jedes Planjahr in `gemeinde_grunddaten.csv`, zu dem eine der Quellen (DB und Planstand) Werte hat, wird
eine Auswertung erzeugt (Ansatz des Planjahres); die Zeitreihe steht in `verteilung_zeitreihe.csv`. Fehlt ein Planjahr in
allen Quellen, meldet das Skript das und überspringt es (HH 2024 und HH 2025 liegen noch nicht in einer DB).

Aufruf aus dem Repo-Root:
  python3 -I analysen/aufgabenart/verteilung/erzeuge_verteilung.py [--quelle db/haushalt.sqlite:Vorlage --quelle …]
"""
import argparse
import csv
import os
import sqlite3
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))


def lies(name, delim='|'):
    with open(os.path.join(HIER, name), encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter=delim))


def pz(x, n=1):
    return f"{x:.{n}f}".replace('.', ',')


def eur(x):
    return '–' if x is None else f"{x:,.0f}".replace(',', '.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quelle', action='append',
                    help='DB-Pfad:Planstand, mehrfach; Standard HH 2027 Vorlage und HH 2026 Beschluss')
    a = ap.parse_args()
    quellen = [q.rsplit(':', 1) for q in (a.quelle or ['db/haushalt.sqlite:Vorlage', 'db/haushalt_2026.sqlite:Beschluss'])]
    quellen = [(os.path.join(ROOT, p), ps) for p, ps in quellen if os.path.exists(os.path.join(ROOT, p))]
    grund = lies('gemeinde_grunddaten.csv')
    zuord = lies('zuordnung_standorte.csv')
    katalog = {r['produkt_nr']: r for r in lies(os.path.join('..', 'katalog_produkte.csv'), ';')}
    planjahre = sorted({int(r['planjahr']) for r in grund})
    zeitreihe = []

    for pj in planjahre:
        c = None
        for pfad, ps in quellen:
            k = sqlite3.connect(pfad)
            if k.execute("SELECT COUNT(*) FROM wert WHERE planjahr=? AND planstand=?", (pj, ps)).fetchone()[0]:
                c, a.planstand = k, ps
                break
        if c is None:
            print(f"Planjahr {pj}: in keiner Quelle – übersprungen")
            continue

        def produkt_zb(p):
            r = c.execute("SELECT -betrag_eur, seite FROM wert WHERE planjahr=? AND planstand=? AND plan='Ergebnisplan' "
                          "AND ebene='produkt' AND produkt_nr=? AND zeile_nr=25 AND jahr=? AND art='Ansatz'",
                          (pj, a.planstand, p, pj)).fetchone()
            return r if r else (None, None)

        def konto(schluessel):
            p, sk = schluessel.split('.')
            r = c.execute("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? "
                          "AND plan='Ergebnisplan' AND ebene='konto' AND produkt_nr=? AND sachkonto=? AND jahr=?",
                          (pj, a.planstand, p, sk, pj)).fetchone()
            return r

        def anlage(zid):
            return c.execute("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? "
                             "AND anlage_zeile_id=? AND jahr=?", (pj, a.planstand, int(zid), pj)).fetchone()

        def invest_eigenanteil(p):
            """Auszahlungen − Einzahlungen der Investitionsmaßnahmen eines Produkts im Planjahr (wie Steckbriefe)."""
            s = 0.0
            for sk, b in c.execute(
                    "SELECT w.sachkonto, w.betrag_eur FROM wert w JOIN anlage_zeile a ON a.zeile_id = w.anlage_zeile_id "
                    "WHERE w.planjahr=? AND w.planstand=? AND w.plan='Investition' AND w.jahr=? "
                    "AND a.zeilentyp='Detail' AND COALESCE(w.produkt_nr, a.produkt_nr)=?", (pj, a.planstand, pj, p)):
                sk = sk or ''
                s += (-1 if (sk.startswith('2') and not sk.startswith('231')) else 1) * abs(b or 0)
            return s

        g = {r['gemeinde']: r for r in grund if int(r['planjahr']) == pj}
        zeilen = []          # Einzelnachweis
        je = defaultdict(lambda: defaultdict(float))
        zugeordnet_produkte = set()
        konto_in_produkt = defaultdict(float)
        for z in zuord:
            if int(z['gueltig_ab'] or 0) > pj or (z['gueltig_bis'] and int(z['gueltig_bis']) < pj):
                continue
            if z['objekt_typ'] == 'produkt':
                v, s = produkt_zb(z['schluessel'])
                zugeordnet_produkte.add(z['schluessel'])
            elif z['objekt_typ'] == 'konto':
                v, s = konto(z['schluessel'])
                konto_in_produkt[z['schluessel'].split('.')[0]] += v or 0
            else:
                v, s = anlage(z['schluessel'])
            inv = invest_eigenanteil(z['schluessel']) if z['objekt_typ'] == 'produkt' and z['kategorie'] == 'freiwillig_laufend' else 0.0
            je[z['gemeinde']][z['kategorie']] += v or 0
            je[z['gemeinde']]['invest'] += inv
            zeilen.append({'planjahr': pj, 'gemeinde': z['gemeinde'], 'kategorie': z['kategorie'], 'objekt_typ': z['objekt_typ'],
                           'schluessel': z['schluessel'], 'bezeichnung': z['bezeichnung'], 'betrag_eur': v,
                           'invest_eigenanteil_eur': inv or '', 'dokument_id': f'HH{pj}_T1',
                           'seite_betrag': s, 'beleg_ort_seite': z['beleg_seite'], 'hinweis': z['hinweis']})
        # Rest der freiwilligen Produkte ohne Ort: kreisweit
        for p, k in katalog.items():
            if k['spielraum'] != 'freiwillig' or p in zugeordnet_produkte:
                continue
            v, s = produkt_zb(p)
            if v is None:
                continue
            v -= konto_in_produkt.get(p, 0)          # bereits einzeln zugeordnete Konten (z. B. Goethe-Theater) abziehen
            je['kreisweit']['freiwillig_laufend'] += v
            zeilen.append({'planjahr': pj, 'gemeinde': 'kreisweit', 'kategorie': 'freiwillig_laufend', 'objekt_typ': 'produkt',
                           'schluessel': p, 'bezeichnung': c.execute("SELECT bezeichnung FROM produkt WHERE produkt_nr=?",
                                                                       (p,)).fetchone()[0] or '',
                           'betrag_eur': v, 'invest_eigenanteil_eur': '', 'dokument_id': f'HH{pj}_T1',
                           'seite_betrag': s, 'beleg_ort_seite': '',
                           'hinweis': 'ohne Ortsangabe' + (' (ohne einzeln zugeordnete Konten)' if p in konto_in_produkt else '')})

        ew_ges = sum(int(r['einwohner']) for r in g.values())
        ku_ges = sum(float(r['kreisumlage_eur']) for r in g.values())
        fl_ges = sum(v['freiwillig_laufend'] for v in je.values())
        fl_geo = sum(v['freiwillig_laufend'] for k, v in je.items() if k in g)
        kreisweit = je['kreisweit']['freiwillig_laufend']
        tab = []
        for name in sorted(g):
            r = g[name]
            ew, ku = int(r['einwohner']), float(r['kreisumlage_eur'])
            fl, mi, inv = je[name]['freiwillig_laufend'], je[name]['mischnutzung'], je[name]['invest']
            tab.append({'planjahr': pj, 'gemeinde': name, 'einwohner': ew, 'kreisumlage_eur': ku,
                        'anteil_einwohner_proz': round(ew / ew_ges * 100, 2), 'anteil_kreisumlage_proz': round(ku / ku_ges * 100, 2),
                        'freiwillig_standort_eur': fl, 'freiwillig_standort_je_ew': round(fl / ew, 2),
                        'anteil_freiwillig_standort_proz': round(fl / fl_geo * 100, 2) if fl_geo else 0,
                        'kreisumlage_je_ew': round(ku / ew, 2),
                        'freiwillig_inkl_kreisweit_nach_ew_eur': round(fl + kreisweit * ew / ew_ges, 2),
                        'mischnutzung_eur': mi, 'invest_eigenanteil_eur': inv,
                        'beleg_einwohner': f"{r['dokument_id_ew']} S. {r['seite_ew']}",
                        'beleg_kreisumlage': f"{r['dokument_id_ku']} S. {r['seite_ku']}"})
        zeitreihe += tab

        # Ausgaben je Planjahr
        with open(os.path.join(HIER, f'verteilung_{pj}.csv'), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(tab[0]), delimiter=';', lineterminator='\n')
            w.writeheader()
            w.writerows(tab)
        with open(os.path.join(HIER, f'verteilung_{pj}_nachweis.csv'), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=';', lineterminator='\n')
            w.writeheader()
            w.writerows(zeilen)

        md = [f'# Verteilung der nicht pflichtigen Leistungen auf die Gemeinden – Tabellen {pj}', '',
              f'> Automatisch erzeugt mit `erzeuge_verteilung.py` (HH {pj}, Planstand „{a.planstand}“, Ansatz {pj}). Standortprinzip, '
              f'Belege je Objekt in `verteilung_{pj}_nachweis.csv`. Einwohner: HH{pj}_T1 S. 7 (Stand '
              f"{next(iter(g.values()))['einwohner_stichtag']}); Kreisumlage: HH{pj}_ANL3 S. 3 (Planung {pj}). "
              '[R] = eigene Rechnung. Keine Bewertung.', '',
              f'- [R] Freiwillige laufende Leistungen gesamt {eur(fl_ges)} EUR, davon einer Gemeinde zugeordnet {eur(fl_geo)} EUR, '
              f"kreisweit {eur(kreisweit)} EUR, Standort außerhalb {eur(sum(v['freiwillig_laufend'] for k, v in je.items() if k.startswith('außerhalb')))} EUR, "
              f"Ort offen {eur(je['offen']['freiwillig_laufend'])} EUR.",
              f'- [R] Einwohner gesamt {eur(ew_ges)}, Kreisumlage gesamt {eur(ku_ges)} EUR; Kreisdurchschnitt der zugeordneten '
              f'freiwilligen Leistungen {pz(fl_geo / ew_ges, 2)} EUR je Einwohner.', '',
              '| Gemeinde | Einwohner | Anteil EW | Kreisumlage | Anteil KU | Freiwillige Leistungen am Standort | je EW | '
              'Anteil | Mischnutzung (Hallen, Wohnheime) | Investitionen Eigenanteil |',
              '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
        for t in sorted(tab, key=lambda x: -x['freiwillig_standort_eur']):
            md.append(f"| {t['gemeinde']} | {eur(t['einwohner'])} | {pz(t['anteil_einwohner_proz'])} % | {eur(t['kreisumlage_eur'])} | "
                      f"{pz(t['anteil_kreisumlage_proz'])} % | {eur(t['freiwillig_standort_eur'])} | {t['freiwillig_standort_je_ew']:.0f} | "
                      f"{pz(t['anteil_freiwillig_standort_proz'])} % | {eur(t['mischnutzung_eur'])} | {eur(t['invest_eigenanteil_eur'])} |")
        md += ['', '**Nicht einer Gemeinde zugeordnet**', '', '| Bereich | Betrag |', '|---|---:|']
        for k in sorted(je):
            if k not in g:
                md.append(f"| {k} | {eur(je[k]['freiwillig_laufend'] + je[k]['mischnutzung'])} |")
        md += ['', '**Einzelnachweis**', '', '| Gemeinde | Kategorie | Objekt | Betrag | S. | Hinweis |', '|---|---|---|---:|---|---|']
        for z in sorted(zeilen, key=lambda x: (x['gemeinde'], x['kategorie'], -(x['betrag_eur'] or 0))):
            md.append(f"| {z['gemeinde']} | {z['kategorie']} | {z['schluessel']} {z['bezeichnung']} | {eur(z['betrag_eur'])} | "
                      f"{z['seite_betrag']} | {z['hinweis']} |")
        with open(os.path.join(HIER, f'VERTEILUNG_{pj}_TABELLEN.md'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(md) + '\n')
        print(f"Planjahr {pj}: freiwillig laufend {eur(fl_ges)} EUR, davon zugeordnet {eur(fl_geo)}, kreisweit {eur(kreisweit)}")

    if zeitreihe:
        with open(os.path.join(HIER, 'verteilung_zeitreihe.csv'), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(zeitreihe[0]), delimiter=';', lineterminator='\n')
            w.writeheader()
            w.writerows(zeitreihe)


if __name__ == '__main__':
    main()
