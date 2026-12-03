#!/usr/bin/env python3
"""T5 – Normierung freiwilliger Leistungen auf Mengen (Besucher, Schüler, Teilnehmer), 2023 bis 2030.

Auftrag Christian 03.12.2026 21:46 (Pilot D1): Zuschussbedarf je Nutzer über die Jahre, mit Plausibilitätsprüfung.

Quellen je Haushalt (Teilergebnisplan und Produktblatt „Grundzahlen“ desselben Produkts):
  HH 2025  db/haushalt_2025.sqlite (Beschluss), Beleg HH2025_T1 – Mengen direkt aus dem PDF gelesen (Kennzahlen der
           DB 2025 sind von P nicht geprüft), Zuschussbedarf aus Produktwerten (geprüft)
  HH 2026  db/haushalt_2026.sqlite (Beschluss), Beleg HH2026_T1
  HH 2027  db/haushalt.sqlite (Vorlage), Beleg HH2027_T1
Die Zeile „Grundzahlen“ hat je Plan sechs Werte: Ergebnis des Vorvorjahres, Plan des Vorjahres, Plan des Planjahres und
drei Jahre Finanzplanung. Je Jahr gilt der jüngste Plan; für das Ist das Ergebnis, das der Folgeplan ausweist.

Ausgaben (Ordner dieses Skripts): normierung.csv (eine Zeile je Objekt und Jahr), NORMIERUNG.md (Tabellen und Prüfwerte).
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_normierung.py
"""
import csv
import os
import re
import sqlite3

import pdfplumber

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))

PLAENE = {  # Planjahr: (DB, Planstand, Dokument, PDF für Mengen oder None)
    2025: ('db/haushalt_2025.sqlite', 'Beschluss', 'HH2025_T1', 'raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf'),
    2026: ('db/haushalt_2026.sqlite', 'Beschluss', 'HH2026_T1', None),
    2027: ('db/haushalt.sqlite', 'Vorlage', 'HH2027_T1', None),
}
# Objekt: Produkt, Name, Muster der Mengenzeile, Einheit, Konto der Nutzerentgelte
OBJEKTE = [
    ('25212', 'Burg Querfurt', r'Besucherzahlen\s+Anzahl', 'Besucher', '446102'),
    ('25211', 'Kulturhistorisches Museum Schloss Merseburg', r'Besucherzahlen\s+Anzahl', 'Besucher', '446102'),
    ('25213', 'Kreisbauernmuseum', r'Besucherzahlen\s+Anzahl', 'Besucher', '446102'),
    ('26311', 'Kreismusikschule Merseburg', r'Schüler\s+Anzahl', 'Schüler', '446102'),
    ('26312', 'Kreismusikschule Außenstelle Querfurt', r'Schüler\s+Anzahl', 'Schüler', '446102'),
    ('26313', 'Kreismusikschule „Carl Loewe“ Halle', r'Schüler\s+Anzahl', 'Schüler', '446102'),
    ('27111', 'Kreisvolkshochschule', r'Anzahl der Kursteilnehmer\s+Anzahl', 'Teilnehmer', '446102'),
    ('27111', 'Kreisvolkshochschule', r'Gesamtkursstunden\s+Anzahl', 'Kursstunde', '446102'),
]
# Ohne Nutzerzahl im Plan (nur Fläche oder keine Grundzahlen): Sporthallen 42411–42416 (Bruttogrundfläche),
# Schülerwohnheime 36711/36712 (Fläche, keine Belegung), Wirtschaftsförderung, Tourismus, Breitband, Kulturförderung.
ZAHL = r'(\d{1,3}(?:\.\d{3})*|\d+)'


def zahl(s):
    return int(s.replace('.', ''))


def eur(x, nk=0):
    if x is None:
        return '–'
    return f"{x:,.{nk}f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def mengen(pj, produkt, muster):
    """Mengenzeile des Produktblatts: {jahr: (menge, art, seite)}."""
    db, ps, dok, pdf = PLAENE[pj]
    c = sqlite3.connect(os.path.join(ROOT, db))
    seiten = [s for s, t in c.execute("SELECT seite, text FROM seite WHERE dokument_id=? ORDER BY seite", (dok,))
              if re.search(r'\b' + produkt + r'\b', t or '') and re.search(muster, t or '')]
    for s in seiten:
        if pdf:  # Mengen 2025 direkt aus dem PDF
            with pdfplumber.open(os.path.join(ROOT, pdf)) as p:
                t = p.pages[s - 1].extract_text() or ''
        else:
            t = c.execute("SELECT text FROM seite WHERE dokument_id=? AND seite=?", (dok, s)).fetchone()[0]
        m = re.search(muster + r'\s+' + r'\s+'.join([ZAHL] * 6), t)
        kopf = re.search(r'Grundzahlen\s+Einheit\s+Plan (\d{4})', t)
        if m and kopf:
            erstes_plan = int(kopf.group(1))
            if erstes_plan != pj - 1:
                raise SystemExit(f'{dok} S. {s}: unerwarteter Kopf Plan {erstes_plan}')
            w = [zahl(x) for x in m.groups()]
            jahre = [(pj - 2, 'Ergebnis')] + [(pj - 1 + i, 'Ansatz' if i < 2 else 'Finanzplanung') for i in range(5)]
            return {j: (v, ar, s) for (j, ar), v in zip(jahre, w)}
    return {}


def werte(pj, produkt, konto):
    """Zuschussbedarf (−Zeile 25) und Nutzerentgelte je Jahr: {(jahr, art): (zb, entgelt, seite)}."""
    db, ps, dok, _ = PLAENE[pj]
    c = sqlite3.connect(os.path.join(ROOT, db))
    erg = {}
    for j, ar, b, s in c.execute("SELECT jahr, art, betrag_eur, seite FROM wert WHERE planjahr=? AND planstand=? AND "
                                 "plan='Ergebnisplan' AND ebene='produkt' AND produkt_nr=? AND zeile_nr=25",
                                 (pj, ps, produkt)):
        e = c.execute("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? AND "
                      "plan='Ergebnisplan' AND ebene='konto' AND produkt_nr=? AND sachkonto=? AND jahr=? AND art=?",
                      (pj, ps, produkt, konto, j, ar)).fetchone()
        erg[(j, ar)] = (-b, e[0] or 0.0, s, e[1])
    return erg


def main():
    zeilen, md = [], ['# Normierung freiwilliger Leistungen auf Nutzer (Besucher, Schüler, Teilnehmer)', '',
                      '> Automatisch erzeugt mit `erzeuge_normierung.py`. Mengen aus der Zeile „Grundzahlen“ des '
                      'Produktblatts, Zuschussbedarf = −Zeile 25 des Teilergebnisplans, Entgelte = Konto 446102 '
                      '(„Sonstige privatrechtliche Leistungsentgelte“). Je Jahr der jüngste Plan, Ist aus dem Folgeplan. '
                      'Mengen 2023/2024 aus HH 2025 direkt aus dem PDF. [R] = eigene Rechnung. Keine Bewertung.', '']
    for produkt, name, muster, einheit, konto in OBJEKTE:
        reihe = {}
        for pj in sorted(PLAENE):
            mg = mengen(pj, produkt, muster)
            wt = werte(pj, produkt, konto)
            dok = PLAENE[pj][2]
            for j, (menge, ar, sm) in mg.items():
                if (j, ar) not in wt:
                    continue
                zb, ent, sz, se = wt[(j, ar)]
                # je Jahr und Wertart der jüngste Plan; Ergebnis vor Ansatz vor Finanzplanung
                reihe[(j, ar)] = dict(produkt=produkt, objekt=name, jahr=j, wertart=ar, einheit=einheit, menge=menge,
                                      zuschussbedarf_eur=round(zb, 2), je_nutzer_eur=round(zb / menge, 2) if menge else '',
                                      entgelte_eur=round(ent, 2), entgelte_je_nutzer_eur=round(ent / menge, 2) if menge else '',
                                      dokument_id=dok, seite_menge=sm, seite_zuschuss=sz, planjahr_quelle=pj)
        rang = {'Ergebnis': 0, 'Ansatz': 1, 'Finanzplanung': 2}
        # ältere Finanzplanung entfällt, wenn ein jüngerer Plan das Jahr enthält; ältere Ansätze bleiben für Plan-Ist
        juengster = {}
        for r in reihe.values():
            juengster[r['jahr']] = max(juengster.get(r['jahr'], 0), r['planjahr_quelle'])
        rows = sorted((r for r in reihe.values() if r['wertart'] != 'Finanzplanung'
                       or r['planjahr_quelle'] == juengster[r['jahr']]),
                      key=lambda r: (r['jahr'], rang[r['wertart']]))
        for r in rows:
            r['einheit'] = einheit
        zeilen += rows
        md += [f'## {name} ({produkt}) – je {einheit}', '',
               f'| Jahr | Wertart | Quelle | {einheit} | Zuschussbedarf | je {einheit} [R] | Entgelte {konto} | Entgelte je {einheit} [R] | S. Menge / Zuschuss |',
               '|---|---|---|---:|---:|---:|---:|---:|---|']
        for r in rows:
            md.append(f"| {r['jahr']} | {r['wertart']} | {r['dokument_id']} | {eur(r['menge'])} | {eur(r['zuschussbedarf_eur'])} | "
                      f"{eur(r['je_nutzer_eur'], 2)} | {eur(r['entgelte_eur'])} | {eur(r['entgelte_je_nutzer_eur'], 2)} | "
                      f"{r['seite_menge']} / {r['seite_zuschuss']} |")
        # Plan-Ist der Mengen [R]
        md.append('')
        for j in sorted({r['jahr'] for r in rows}):
            ist = reihe.get((j, 'Ergebnis'))
            plan_vj = [r for r in rows if r['jahr'] == j and r['wertart'] == 'Ansatz']
            if ist and plan_vj:
                p_ = plan_vj[0]
                md.append(f"- [R] {j}: Ist {eur(ist['menge'])} {einheit} gegen Plan {eur(p_['menge'])} "
                          f"({(ist['menge'] - p_['menge']) / p_['menge'] * 100:+.0f} %; Plan {p_['dokument_id']} S. {p_['seite_menge']}).")
        md.append('')
    with open(os.path.join(HIER, 'normierung.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(zeilen)
    with open(os.path.join(HIER, 'NORMIERUNG.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md) + '\n')
    print(f'{len(zeilen)} Zeilen normiert')


if __name__ == '__main__':
    main()
