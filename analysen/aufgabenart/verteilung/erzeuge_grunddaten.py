#!/usr/bin/env python3
"""T5 – Grunddaten der Gemeinden je Planjahr: Einwohner und Kreisumlage, 2023–2027.

Quellen (je Plan dieselben Seiten):
  - Einwohner: Teil I, S. 7 „Gemeinden / Verbandsgemeinden im Landkreis Saalekreis“
  - Kreisumlage: Anlage 3 (Abwägung Kreisumlage), S. 3 „Entwicklung der Kreisumlage im Vergleich zum Vorjahr“:
    Spalte 1 = Festsetzung des Vorjahres, Spalte 2 = Planung (vorläufige Kreisumlage) des Planjahres.

HH 2027 und HH 2026 liegen in den Datenbanken (Seitentexte), HH 2025 und HH 2024 werden aus den PDFs in raw/pdf gelesen.
Dokument-IDs für 2024/2025 nach dem Muster der DB (HH2025_T1, HH2025_ANL3, HH2024_KF, REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage); die Datei steht in
der Spalte quelle_datei.

Ausgaben (Ordner dieses Skripts, Trenner „|“)
  gemeinde_grunddaten.csv   je Planjahr und Gemeinde: Einwohner und geplante Kreisumlage (Eingabe für die Verteilung)
  kreisumlage_reihe.csv     je Haushaltsjahr und Gemeinde: Kreisumlage als Planung und als Festsetzung, mit Quelle

Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/verteilung/erzeuge_grunddaten.py
"""
import csv
import os
import re
import sqlite3

import pdfplumber

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))

GEMEINDEN = ['Bad Dürrenberg', 'Bad Lauchstädt', 'Barnstädt', 'Braunsbedra', 'Farnstädt', 'Kabelsketal', 'Landsberg',
             'Leuna', 'Wettin-Löbejün', 'Merseburg', 'Mücheln (Geiseltal)', 'Nemsdorf-Göhrendorf', 'Obhausen', 'Petersberg',
             'Querfurt', 'Salzatal', 'Schkopau', 'Schraplau', 'Steigra', 'Teutschenthal']

# Planjahr: (Quelle Einwohner, Quelle Kreisumlage, Stichtag Einwohner)
# Quelle = ('db', Pfad, dokument_id, seite) oder ('pdf', Datei, dokument_id, seite)
PLAENE = {
    2027: (('db', 'db/haushalt.sqlite', 'HH2027_T1', 7), ('db', 'db/haushalt.sqlite', 'HH2027_ANL3', 3)),
    2026: (('db', 'db/haushalt_2026.sqlite', 'HH2026_T1', 7), ('db', 'db/haushalt_2026.sqlite', 'HH2026_ANL3', 3)),
    2025: (('pdf', 'raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf', 'HH2025_T1', 7),
           ('pdf', 'raw/pdf/2025_Beschluss_Anl3_Abwaegung-Kreisumlage.pdf', 'HH2025_ANL3', 3)),
    2024: (('pdf', 'raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf', 'HH2024_KF', 7),
           ('pdf', 'raw/pdf/2024_Beschluss_Anl3_Abwaegung-Kreisumlage.pdf', 'REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage', 3)),
}


def seitentext(q):
    art, pfad, dok, seite = q
    if art == 'db':
        c = sqlite3.connect(os.path.join(ROOT, pfad))
        return c.execute("SELECT text FROM seite WHERE dokument_id=? AND seite=?", (dok, seite)).fetchone()[0]
    with pdfplumber.open(os.path.join(ROOT, pfad)) as p:
        return p.pages[seite - 1].extract_text() or ''


def zahl(s):
    return float(s.replace('.', '').replace(',', '.'))


def einwohner(text):
    """Zeilen wie „EG Stadt Bad Dürrenberg 11.458 36,15 316,96“ oder „Barnstädt 911 18,38 49,56“."""
    erg = {}
    zeilen = text.splitlines()
    for g in GEMEINDEN:
        kurz = g.split(' (')[0]
        for z in zeilen:
            m = re.search(re.escape(kurz) + r'(?:\s*\(Geiseltal\))?(?:, Stadt)?\s+([\d.]+)\s+[\d,]+\s+[\d,]+\s*$', z)
            if m:
                erg[g] = int(m.group(1).replace('.', ''))
                break
    stichtag = re.search(r'Einwohner zum (\d\d\.\d\d\.\d{4})', text)
    return erg, stichtag.group(1) if stichtag else ''


def kreisumlage(text, pj):
    """Tabelle „Entwicklung der Kreisumlage“: Gemeinde, Wert 1, Wert 2, Differenz; Namen können umbrechen."""
    i = text.find('Entwicklung der Kreisumlage')
    teil = text[i:]
    # Spaltenköpfe: erste Spalte Festsetzung Vorjahr oder Planung? Reihenfolge aus dem Kopf bestimmen
    kopf = teil[:300]
    jahre = [int(x) for x in re.findall(r'\b(20\d\d)\b', kopf)]
    planung_zuerst = bool(jahre) and jahre[0] == pj        # erste Wertspalte = Planjahr (2026, 2027) oder Vorjahr (2024, 2025)
    flach = re.sub(r'\n(?=[A-ZÄÖÜa-zäöü(][^\d\n]*\s[\d.]+(?:,\d+)?\s+-?[\d.]+(?:,\d+)?\s+-?[\d.]+(?:,\d+)?\s*$)', ' ', teil, flags=re.M)
    erg = {}
    for g in GEMEINDEN:
        kurz = g.split(' (')[0]
        m = re.search(re.escape(kurz) + r'[^\d\n]*?\s(-?[\d.]+(?:,\d+)?)\s+(-?[\d.]+(?:,\d+)?)\s+(-?[\d.]+(?:,\d+)?)', flach)
        if m:
            a, b = zahl(m.group(1)), zahl(m.group(2))
            erg[g] = (a, b) if planung_zuerst else (b, a)        # (Planung Planjahr, Festsetzung Vorjahr)
    return erg


def main():
    grund, reihe, fehler = [], [], []
    for pj, (q_ew, q_ku) in sorted(PLAENE.items()):
        ew, stichtag = einwohner(seitentext(q_ew))
        ku = kreisumlage(seitentext(q_ku), pj)
        for g in GEMEINDEN:
            if g not in ew or g not in ku:
                fehler.append(f'{pj} {g}: Einwohner {g in ew}, Kreisumlage {g in ku}')
                continue
            plan, fest = ku[g]
            name = g.split(' (')[0]          # Schreibweise wie in den übrigen T5-Dateien („Mücheln“)
            grund.append({'planjahr': pj, 'gemeinde': name, 'einwohner': ew[g], 'einwohner_stichtag': stichtag,
                          'dokument_id_ew': q_ew[2], 'seite_ew': q_ew[3], 'kreisumlage_eur': round(plan),
                          'kreisumlage_art': f'Planung {pj}', 'dokument_id_ku': q_ku[2], 'seite_ku': q_ku[3]})
            datei = q_ku[1] if q_ku[0] == 'pdf' else ''
            reihe.append({'haushaltsjahr': pj, 'gemeinde': name, 'art': 'Planung', 'kreisumlage_eur': round(plan, 2),
                          'planjahr_quelle': pj, 'dokument_id': q_ku[2], 'seite': q_ku[3], 'quelle_datei': datei})
            reihe.append({'haushaltsjahr': pj - 1, 'gemeinde': name, 'art': 'Festsetzung', 'kreisumlage_eur': round(fest, 2),
                          'planjahr_quelle': pj, 'dokument_id': q_ku[2], 'seite': q_ku[3], 'quelle_datei': datei})
    if fehler:
        raise SystemExit('FEHLER beim Lesen:\n' + '\n'.join(fehler))
    # Prüfung: Summe der Gemeinden je Spalte gegen die Gesamtzeile wird im Bericht ausgewiesen; hier nur Vollständigkeit
    for name, felder, zeilen in (
            ('gemeinde_grunddaten.csv', list(grund[0]), sorted(grund, key=lambda r: (-r['planjahr'], r['gemeinde']))),
            ('kreisumlage_reihe.csv', list(reihe[0]), sorted(reihe, key=lambda r: (r['haushaltsjahr'], r['art'], r['gemeinde'])))):
        with open(os.path.join(HIER, name), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=felder, delimiter='|', lineterminator='\n')
            w.writeheader()
            w.writerows(zeilen)
    for pj in sorted(PLAENE):
        s = sum(r['kreisumlage_eur'] for r in grund if r['planjahr'] == pj)
        e = sum(r['einwohner'] for r in grund if r['planjahr'] == pj)
        f = sum(r['kreisumlage_eur'] for r in reihe if r['planjahr_quelle'] == pj and r['art'] == 'Festsetzung')
        print(f'HH {pj}: Einwohner {e:,}, Kreisumlage Planung {s:,.0f}, Festsetzung {pj - 1} {f:,.0f}'.replace(',', '.'))


if __name__ == '__main__':
    main()
