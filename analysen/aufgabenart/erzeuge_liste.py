#!/usr/bin/env python3
"""T5 – Einstufung Pflicht/freiwillig, HH 2027 (BV 062/2026).

Erzeugt aus der Datenbank und dem Einstufungskatalog:
  data/aufgabenart.csv                                  Einstufung je Produkt + Teilpositionen (Import durch T2)
  analysen/aufgabenart/ergebnis_2027/konten_2027.csv     jede Sachkontozeile des Ergebnisplans mit Einstufung
  analysen/aufgabenart/ergebnis_2027/teilpositionen_2027.csv   Zuschüsse Anl. 1 (Maßnahmen/Empfänger)
  analysen/aufgabenart/ergebnis_2027/investitionen_2027.csv    Investitionsprogramm Anl. 3 je Maßnahme
  analysen/aufgabenart/ergebnis_2027/produkte_2027.csv   Produktsicht mit Zuschussbedarf
  analysen/aufgabenart/ergebnis_2027/UEBERSICHT.md       Summen und Prüfungen (automatisch)

Grundsatz: Beträge sind Fakten aus der DB (dokument_id + Seite). Kategorie/Spielraum sind eigene,
begründete Einstufung (Katalog). Bewertungen enthält diese Ausgabe nicht.

Aufruf aus dem Repo-Root:  python3 -I analysen/aufgabenart/erzeuge_liste.py [--db db/haushalt.sqlite]
"""
import argparse
import csv
import os
import sqlite3
import sys
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..'))
PLANJAHR, PLANSTAND = 2027, 'Vorlage'   # E-013: Planstand der BV 062/2026 heißt in der DB 'Vorlage'
SPALTEN = [(2025, 'Ergebnis'), (2026, 'Ansatz'), (2027, 'Ansatz'),
           (2028, 'Finanzplanung'), (2029, 'Finanzplanung'), (2030, 'Finanzplanung')]
SP_NAMEN = ['ergebnis_2025', 'ansatz_2026', 'ansatz_2027', 'fp_2028', 'fp_2029', 'fp_2030']

# Spielraum-Arten, die nach E-010 gelistet werden (alles außer „kein“ und „Deckungsmittel“)
GELISTET = {'freiwillig', 'gestaltbarer_Umfang', 'Standard_ueber_Minimum'}

KONTENART = {10: 'Personal', 11: 'Personal', 12: 'Sachaufwand', 14: 'Sachaufwand', 13: 'Transfer/Zuschüsse',
             15: 'Zinsen', 16: 'Abschreibungen', 24: 'Interne Leistungen'}
TRANSFER_UNTER = {'531': 'Zuschüsse lfd. Zwecke', '532': 'Schuldendiensthilfen', '533': 'Soziale Leistungen',
                  '534': 'Steuerbeteiligungen', '535': 'Allgemeine Zuweisungen', '537': 'Allgemeine Umlagen',
                  '539': 'Sonstige Transfers'}


def kennzeichnung(spielraum, querschnitt):
    """E-012: Kennzeichnung und Block je Position."""
    if spielraum == 'freiwillig':
        return 'freiwillig', 'A Fachaufgaben'
    if spielraum in ('gestaltbarer_Umfang', 'Standard_ueber_Minimum'):
        txt = 'Pflicht im Ob, Umfang gestaltbar' if spielraum == 'gestaltbarer_Umfang' else 'Standard über Minimum'
        return (txt + ' (interner Dienst)', 'B Interne Querschnittsdienste') if querschnitt == '1' \
            else (txt, 'A Fachaufgaben')
    if spielraum == 'kein':
        return 'Pflicht, kein Spielraum', 'C Pflicht ohne Spielraum'
    if spielraum == 'Deckungsmittel':
        return 'Deckungsmittel (keine Aufgabe)', 'D Deckungsmittel'
    return 'ungeklärt', 'E ungeklärt'


def kontenart(zeile_nr, sachkonto):
    if zeile_nr is not None and zeile_nr <= 8:
        return 'Ertrag', ''
    if zeile_nr == 23:
        return 'Ertrag', 'Interne Leistungen'
    art = KONTENART.get(zeile_nr, 'Sonstiges')
    unter = TRANSFER_UNTER.get((sachkonto or '')[:3], '') if art == 'Transfer/Zuschüsse' else ''
    return art, unter


def lies_csv(pfad):
    with open(pfad, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter=';'))


def schreibe_csv(pfad, felder, zeilen, delim=';'):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=delim, extrasaction='ignore')
        w.writeheader()
        w.writerows(zeilen)


def relevanz(d, alt_feld, neu_feld, abs_min, proz_min, abs_allein):
    """E-011: Änderung relevant ab abs_min UND proz_min oder ab abs_allein (Vergleich Ansatz 2026 → 2027)."""
    alt, neu = d.get(alt_feld) or 0.0, d.get(neu_feld) or 0.0
    delta = neu - alt
    proz = (delta / abs(alt) * 100) if alt else None
    rel = abs(delta) >= abs_allein or (abs(delta) >= abs_min and (proz is None or abs(proz) >= proz_min))
    d['aenderung_2026_2027'] = delta
    d['aenderung_proz'] = round(proz, 1) if proz is not None else ('neu' if neu else '')
    d['relevant_E011'] = 'ja' if rel else 'nein'


def eur(x):
    return f"{x:,.0f}".replace(',', '.') if x is not None else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=os.path.join(ROOT, 'db', 'haushalt.sqlite'))
    ap.add_argument('--out', default=os.path.join(HIER, 'ergebnis_2027'))
    ap.add_argument('--data', default=os.path.join(ROOT, 'data', 'aufgabenart.csv'))
    # Relevanzschwelle E-011 (Grundeinstellung, frei einstellbar): 50 TEUR und 5 % oder ab 250 TEUR
    ap.add_argument('--schwelle-abs', type=float, default=50000)
    ap.add_argument('--schwelle-proz', type=float, default=5.0)
    ap.add_argument('--schwelle-allein', type=float, default=250000)
    a = ap.parse_args()
    c = sqlite3.connect(a.db)
    c.row_factory = sqlite3.Row

    fehler = []
    katalog = {r['produkt_nr']: r for r in lies_csv(os.path.join(HIER, 'katalog_produkte.csv'))}
    orte = {r['produkt_nr']: r for r in lies_csv(os.path.join(HIER, 'orte_produkte.csv'))}
    # Einstufung einzelner Anl.-1-Teilpositionen abweichend von der Verwaltungsangabe „freiwillig“ (06 A-11 bis A-13)
    katalog_teil = lies_csv(os.path.join(HIER, 'katalog_teilpositionen.csv'))
    teil_treffer = set()
    # Formatprüfung beider Kataloge: keine überzähligen Spalten (z. B. „;“ im Text ohne Quoting), gültige Sicherheit
    for name, zeilen in (('katalog_produkte', list(katalog.values())), ('katalog_teilpositionen', katalog_teil)):
        for k in zeilen:
            schl = k.get('produkt_nr', '') + (' ' + k['muster'] if 'muster' in k else '')
            if None in k:
                fehler.append(f'{name}: überzählige Spalten bei {schl} (Trennzeichen „;“ im Text ohne Anführungszeichen?)')
            if k.get('sicherheit') not in ('hoch', 'mittel', 'niedrig'):
                fehler.append(f'{name}: sicherheit „{k.get("sicherheit")}“ ungültig bei {schl}')

    def teil_einstufung(p, bez):
        for i, k in enumerate(katalog_teil):
            if k['produkt_nr'] == p and k['muster'] in (bez or ''):
                teil_treffer.add(i)
                return k
        return {'kategorie': 'freiwillig', 'spielraum': 'freiwillig', 'rechtsgrundlage': 'keine Rechtspflicht erkennbar',
                'begruendung': 'Verwaltung weist die Position in Anl. 1 als Zuschuss für freiwillige Aufgaben aus',
                'sicherheit': 'hoch'}

    # --- Produkte (Fakten aus der DB) ------------------------------------------------------------
    produkte = {r['produkt_nr']: dict(r) for r in c.execute(
        "SELECT produkt_nr, bezeichnung, budget_kz, rechtsbindungsgrad, dokument_id, seite_von "
        "FROM produkt WHERE haushaltsjahr=?", (PLANJAHR,))}
    aemter = defaultdict(list)
    for r in c.execute("SELECT bp.produkt_nr, b.budget_kz, b.bezeichnung FROM budget_produkt bp JOIN budget b "
                       "ON b.budget_kz=bp.budget_kz AND b.haushaltsjahr=bp.haushaltsjahr AND b.art='Berechtigungsbudget' "
                       "WHERE bp.haushaltsjahr=? ORDER BY b.budget_kz", (PLANJAHR,)):
        aemter[r['produkt_nr']].append(f"{r['budget_kz']} {r['bezeichnung']}")
    th_bez = {r['budget_kz']: r['bezeichnung'] for r in c.execute(
        "SELECT budget_kz, bezeichnung FROM budget WHERE haushaltsjahr=? AND art='Fachbudget'", (PLANJAHR,))}
    # Auftragsgrundlage lt. Produktblatt (Fakt mit Seite)
    auftrag = {}
    for r in c.execute("SELECT b.schluessel, t.text, t.seite_von FROM textabschnitt t JOIN textabschnitt_bezug b "
                       "USING(abschnitt_id) WHERE b.ebene='produkt' AND t.titel='Auftragsgrundlage'"):
        auftrag[r['schluessel']] = (' '.join(r['text'].split()), r['seite_von'])

    for p in produkte:
        if p not in katalog:
            fehler.append(f'Produkt {p} fehlt im Katalog')
    for p in katalog:
        if p not in produkte:
            fehler.append(f'Katalog-Produkt {p} nicht in der DB')

    def einstufung(p):
        k = katalog.get(p)
        if not k:
            return {'kategorie': 'ungeklaert', 'spielraum': 'ungeklaert', 'querschnitt': '0',
                    'rechtsgrundlage': '', 'begruendung': 'fehlt im Katalog', 'sicherheit': ''}
        return k

    def basis(p):
        pr = produkte.get(p, {})
        e = einstufung(p)
        o = orte.get(p, {})
        return {
            'teilhaushalt': pr.get('budget_kz', ''),
            'teilhaushalt_bez': th_bez.get(pr.get('budget_kz', ''), ''),
            'aemter': ' | '.join(aemter.get(p, [])),
            'produktbereich': p[:2], 'produkt_nr': p, 'produkt_bez': pr.get('bezeichnung', ''),
            'kategorie': e['kategorie'], 'spielraum': e['spielraum'], 'querschnitt': e['querschnitt'],
            'in_summe_gestaltbar': 'ja' if e['spielraum'] in GELISTET else 'nein',
            'kennzeichnung': kennzeichnung(e['spielraum'], e['querschnitt'])[0],
            'block': kennzeichnung(e['spielraum'], e['querschnitt'])[1],
            'rechtsgrundlage': e['rechtsgrundlage'], 'sicherheit': e['sicherheit'],
            'gemeinde': o.get('gemeinde') or ('kreisweit/offen'), 'ort_beleg': o.get('beleg', ''),
        }

    # --- Kontenebene Ergebnisplan --------------------------------------------------------------
    konten = {}
    for r in c.execute(
            "SELECT produkt_nr, sachkonto, zeile_nr, position, jahr, art, betrag_eur, dokument_id, seite FROM wert "
            "WHERE planjahr=? AND planstand=? AND plan='Ergebnisplan' AND ebene='konto'", (PLANJAHR, PLANSTAND)):
        key = (r['produkt_nr'], r['sachkonto'], r['zeile_nr'])
        z = konten.setdefault(key, {'position': r['position'], 'werte': {}, 'beleg': None})
        z['werte'][(r['jahr'], r['art'])] = z['werte'].get((r['jahr'], r['art']), 0) + r['betrag_eur']
        if (r['jahr'], r['art']) == (2027, 'Ansatz'):
            z['beleg'] = (r['dokument_id'], r['seite'])
    konto_zeilen = []
    for (p, sk, zn), z in sorted(konten.items(), key=lambda kv: (kv[0][0] or '', kv[0][2] or 0, kv[0][1] or '')):
        art, unter = kontenart(zn, sk)
        d = basis(p)
        d.update({'sachkonto': sk, 'konto_bez': z['position'], 'zeile_nr': zn, 'kontenart': art,
                  'transferart': unter, 'richtung': 'Ertrag' if art == 'Ertrag' else 'Aufwand',
                  'dokument_id': (z['beleg'] or ('', ''))[0], 'seite': (z['beleg'] or ('', ''))[1]})
        for (j, ar), n in zip(SPALTEN, SP_NAMEN):
            d[n] = z['werte'].get((j, ar))
        # Prüfhinweis: Zuschüsse an Dritte (531*) in Pflichtprodukten ohne Spielraum – nicht gezählt
        d['pruefhinweis'] = ''
        if d['spielraum'] == 'kein' and (sk or '').startswith('531') and (d['ansatz_2027'] or 0) != 0:
            d['pruefhinweis'] = 'Zuschuss an Dritte in Pflichtprodukt: Rechtspflicht zur Förderung prüfen'
        relevanz(d, 'ansatz_2026', 'ansatz_2027', a.schwelle_abs, a.schwelle_proz, a.schwelle_allein)
        konto_zeilen.append(d)
    if not konto_zeilen:
        fehler.append('keine Kontenwerte gefunden')

    # --- Teilpositionen: Anl. 1 Zuschüsse für freiwillige Aufgaben -----------------------------
    anl1 = [dict(r) for r in c.execute(
        "SELECT a.zeile_id, a.seite, a.dokument_id, a.bezeichnung, a.bemerkung, a.produkt_nr, a.massnahme_nr, "
        "a.zeilentyp, "
        "(SELECT SUM(betrag_eur) FROM wert w WHERE w.anlage_zeile_id=a.zeile_id AND w.jahr=2025 AND w.art='Ergebnis') e25, "
        "(SELECT SUM(betrag_eur) FROM wert w WHERE w.anlage_zeile_id=a.zeile_id AND w.jahr=2026 AND w.art='Ansatz') a26, "
        "(SELECT SUM(betrag_eur) FROM wert w WHERE w.anlage_zeile_id=a.zeile_id AND w.jahr=2027 AND w.art='Ansatz') a27 "
        "FROM anlage_zeile a WHERE a.anlage='Anl1_Zuschuesse' ORDER BY a.zeile_id")]
    # Gesamtzeile und „darunter“-Obersummen erkennen
    gesamt_anl1 = None
    obersumme = set()
    for i, r in enumerate(anl1):
        if (r['bezeichnung'] or '').startswith('Gesamtzuschuss'):
            gesamt_anl1 = r
        if (r['bezeichnung'] or '').startswith('darunter') and i > 0:
            obersumme.add(anl1[i - 1]['zeile_id'])
    teil = []
    letzt_p = None
    for r in anl1:
        if r is gesamt_anl1 or r['zeile_id'] in obersumme:
            continue
        p = r['produkt_nr'] or letzt_p        # Folgezeilen ohne Produkt gehören zum vorigen Produkt
        herkunft = 'Druck' if r['produkt_nr'] else 'Folgezeile (Produkt der Vorzeile)'
        if r['produkt_nr']:
            letzt_p = r['produkt_nr']
        if (r['bezeichnung'] or '').startswith('Schulen/'):
            p, herkunft = '', 'Schulen (mehrere Produkte)'
        d = basis(p) if p else {'produkt_nr': '', 'produkt_bez': 'Schulen (mehrere Produkte)', 'kategorie': '',
                                'spielraum': '', 'in_summe_gestaltbar': '', 'kennzeichnung': '', 'block': '', 'gemeinde': 'kreisweit/offen'}
        d.update({'quelle': 'Anl. 1 Zuschüsse für freiwillige Aufgaben', 'zeile_id': r['zeile_id'],
                  'massnahme_nr': r['massnahme_nr'] or '', 'bezeichnung': r['bezeichnung'],
                  'bemerkung': r['bemerkung'] or '', 'produkt_herkunft': herkunft,
                  'ergebnis_2025': r['e25'], 'ansatz_2026': r['a26'], 'ansatz_2027': r['a27'],
                  'dokument_id': r['dokument_id'], 'seite': r['seite'],
                  })
        te = teil_einstufung(p, r['bezeichnung'])
        d.update({'teil_kategorie': te['kategorie'], 'teil_spielraum': te['spielraum'],
                  'teil_rechtsgrundlage': te['rechtsgrundlage'], 'teil_sicherheit': te['sicherheit'],
                  'teil_begruendung': te['begruendung']})
        # Zählweise: in gelisteten Produkten bereits in der Kontenliste enthalten
        d['in_kontensumme_gelistet'] = 'ja' if d.get('in_summe_gestaltbar') == 'ja' else 'nein'
        relevanz(d, 'ansatz_2026', 'ansatz_2027', a.schwelle_abs, a.schwelle_proz, a.schwelle_allein)
        teil.append(d)
    for i, k in enumerate(katalog_teil):
        if i not in teil_treffer:
            fehler.append(f"katalog_teilpositionen: kein Treffer für {k['produkt_nr']} „{k['muster']}“")
    summe_teil = sum(t['ansatz_2027'] or 0 for t in teil)
    if gesamt_anl1 and abs(summe_teil - (gesamt_anl1['a27'] or 0)) > 0.5:
        fehler.append(f'Anl. 1: Summe Teilpositionen {summe_teil} ≠ Gesamtzeile {gesamt_anl1["a27"]}')

    # --- Investitionsprogramm Anl. 3 je Maßnahme -----------------------------------------------
    inv = defaultdict(lambda: {'aus': 0.0, 'ein': 0.0, 'seiten': set(), 'text': []})
    for r in c.execute(
            "SELECT w.massnahme_nr, w.produkt_nr, w.sachkonto, w.betrag_eur, w.seite, w.position "
            "FROM wert w JOIN anlage_zeile a ON a.zeile_id=w.anlage_zeile_id "
            "WHERE a.anlage='Anl3_Investitionen' AND a.zeilentyp='Detail' AND w.planjahr=? AND w.planstand=? "
            "AND w.jahr=2027 AND w.art='Ansatz' AND w.produkt_nr IS NOT NULL", (PLANJAHR, PLANSTAND)):
        k = (r['produkt_nr'], r['massnahme_nr'] or '(ohne Nr.)')
        if (r['sachkonto'] or '').startswith('2'):
            inv[k]['ein'] += r['betrag_eur']
        else:
            inv[k]['aus'] += r['betrag_eur']
        inv[k]['seiten'].add(r['seite'])
        inv[k]['text'].append(r['position'])
    inv_zeilen = []
    for (p, m), v in sorted(inv.items()):
        d = basis(p)
        d.update({'massnahme_nr': m, 'bezeichnung_druck': ' / '.join(v['text'])[:300],
                  'auszahlungen_2027': v['aus'], 'einzahlungen_2027': v['ein'],
                  'eigenanteil_2027': v['aus'] - v['ein'], 'dokument_id': 'HH2027_T1',
                  'seite': ','.join(str(s) for s in sorted(v['seiten']))})
        inv_zeilen.append(d)

    # --- Produktsicht -------------------------------------------------------------------------
    prod_zeilen = []
    pw = defaultdict(dict)
    for r in c.execute("SELECT produkt_nr, zeile_nr, jahr, art, betrag_eur, seite FROM wert WHERE planjahr=? AND "
                       "planstand=? AND plan='Ergebnisplan' AND ebene='produkt' AND zeile_nr IN (9,17,25)",
                       (PLANJAHR, PLANSTAND)):
        pw[r['produkt_nr']][(r['zeile_nr'], r['jahr'], r['art'])] = (r['betrag_eur'], r['seite'])
    for p in sorted(produkte):
        d = basis(p)
        pr = produkte[p]
        ag = auftrag.get(p, ('', ''))
        d.update({'rechtsbindungsgrad_verwaltung': ' '.join((pr['rechtsbindungsgrad'] or '').split()),
                  'auftragsgrundlage_verwaltung': ag[0], 'produktblatt_seite': pr['seite_von'],
                  'begruendung': einstufung(p)['begruendung']})
        for (j, ar), n in zip(SPALTEN, SP_NAMEN):
            erg = pw[p].get((25, j, ar), (None, None))[0]
            d['zuschussbedarf_' + n] = -erg if erg is not None else None
        d['ertraege_2027'] = pw[p].get((9, 2027, 'Ansatz'), (None,))[0]
        d['aufwendungen_2027'] = pw[p].get((17, 2027, 'Ansatz'), (None,))[0]
        relevanz(d, 'zuschussbedarf_ansatz_2026', 'zuschussbedarf_ansatz_2027', a.schwelle_abs, a.schwelle_proz,
                 a.schwelle_allein)
        d['seite_teilergebnisplan'] = pw[p].get((25, 2027, 'Ansatz'), (None, None))[1]
        prod_zeilen.append(d)

    # --- Prüfungen ----------------------------------------------------------------------------
    s_aufw_konto = sum(z['ansatz_2027'] or 0 for z in konto_zeilen if z['richtung'] == 'Aufwand' and z['zeile_nr'] not in (23, 24))
    s_aufw_prod = sum(z['aufwendungen_2027'] or 0 for z in prod_zeilen)
    if abs(s_aufw_konto - s_aufw_prod) > 0.5:
        fehler.append(f'Konten-Aufwand {s_aufw_konto} ≠ Produkt-Aufwand {s_aufw_prod}')
    s_ertr_konto = sum(z['ansatz_2027'] or 0 for z in konto_zeilen if z['richtung'] == 'Ertrag' and z['zeile_nr'] != 23)
    s_ertr_prod = sum(z['ertraege_2027'] or 0 for z in prod_zeilen)
    if abs(s_ertr_konto - s_ertr_prod) > 0.5:
        fehler.append(f'Konten-Ertrag {s_ertr_konto} ≠ Produkt-Ertrag {s_ertr_prod}')

    # --- Ausgabe ------------------------------------------------------------------------------
    B = ['teilhaushalt', 'teilhaushalt_bez', 'aemter', 'produktbereich', 'produkt_nr', 'produkt_bez',
         'block', 'kennzeichnung', 'kategorie', 'spielraum', 'in_summe_gestaltbar', 'querschnitt', 'sicherheit', 'gemeinde']
    schreibe_csv(os.path.join(a.out, 'konten_2027.csv'),
                 B + ['sachkonto', 'konto_bez', 'zeile_nr', 'kontenart', 'transferart', 'richtung'] + SP_NAMEN +
                 ['aenderung_2026_2027', 'aenderung_proz', 'relevant_E011'] + ['dokument_id', 'seite', 'rechtsgrundlage', 'pruefhinweis'], konto_zeilen)
    schreibe_csv(os.path.join(a.out, 'teilpositionen_2027.csv'),
                 B + ['quelle', 'massnahme_nr', 'bezeichnung', 'bemerkung', 'produkt_herkunft', 'teil_kategorie', 'teil_spielraum',
                      'in_kontensumme_gelistet', 'ergebnis_2025', 'ansatz_2026', 'ansatz_2027'] + ['aenderung_2026_2027', 'aenderung_proz', 'relevant_E011'] + ['dokument_id',
                      'seite', 'teil_rechtsgrundlage', 'teil_sicherheit', 'teil_begruendung'], teil)
    schreibe_csv(os.path.join(a.out, 'investitionen_2027.csv'),
                 B + ['massnahme_nr', 'bezeichnung_druck', 'auszahlungen_2027', 'einzahlungen_2027',
                      'eigenanteil_2027', 'dokument_id', 'seite'], inv_zeilen)
    schreibe_csv(os.path.join(a.out, 'produkte_2027.csv'),
                 B + ['ertraege_2027', 'aufwendungen_2027'] + ['zuschussbedarf_' + n for n in SP_NAMEN] + ['aenderung_2026_2027', 'aenderung_proz', 'relevant_E011'] +
                 ['seite_teilergebnisplan', 'rechtsgrundlage', 'begruendung', 'rechtsbindungsgrad_verwaltung',
                  'auftragsgrundlage_verwaltung', 'produktblatt_seite', 'ort_beleg'], prod_zeilen)

    # data/aufgabenart.csv – Tabellenformat aufgabenart (+ Zusatzspalten, Schemaerweiterung über T2)
    au = []
    for p in sorted(produkte):
        e = einstufung(p)
        pr = produkte[p]
        au.append({'ebene': 'produkt', 'schluessel': p, 'gueltig_ab': PLANJAHR, 'kategorie': e['kategorie'],
                   'rechtsgrundlage': e['rechtsgrundlage'], 'begruendung': e['begruendung'],
                   'quelle': f"Einstufung T5; Verwaltungsangabe {pr['dokument_id']} S. {pr['seite_von']}",
                   'spielraum': e['spielraum'], 'querschnitt': e['querschnitt'], 'sicherheit': e['sicherheit'],
                   'block': kennzeichnung(e['spielraum'], e['querschnitt'])[1],
                   'kennzeichnung': kennzeichnung(e['spielraum'], e['querschnitt'])[0],
                   'in_summe_gestaltbar': 'ja' if e['spielraum'] in GELISTET else 'nein', 'anlage_zeile_id': ''})
    for t in teil:
        if t['in_summe_gestaltbar'] == 'nein' and t.get('produkt_nr'):
            sl = f"{t['produkt_nr']}.{t['massnahme_nr']}" if t['massnahme_nr'] else f"{t['produkt_nr']}.Anl1#{t['zeile_id']}"
            sp = t['teil_spielraum']
            kz, bl = kennzeichnung(sp, '0')
            if sp == 'freiwillig':
                kz = 'freiwillig (Einzelzuschuss in Pflichtprodukt)'
            elif sp in GELISTET:
                kz += ' (Teilposition in Pflichtprodukt)'
            au.append({'ebene': 'massnahme', 'schluessel': sl, 'anlage_zeile_id': t['zeile_id'],
                       'block': bl, 'kennzeichnung': kz,
                       'in_summe_gestaltbar': 'zusaetzlich' if sp in GELISTET else 'nein',
                       'gueltig_ab': PLANJAHR, 'kategorie': t['teil_kategorie'], 'rechtsgrundlage': t['teil_rechtsgrundlage'],
                       'begruendung': t['teil_begruendung'] + f" ({t['bezeichnung']})",
                       'quelle': f"{t['dokument_id']} S. {t['seite']}", 'spielraum': sp,
                       'querschnitt': '0', 'sicherheit': t['teil_sicherheit']})
    schreibe_csv(a.data, ['ebene', 'schluessel', 'gueltig_ab', 'kategorie', 'rechtsgrundlage', 'begruendung',
                          'quelle', 'spielraum', 'querschnitt', 'sicherheit', 'block', 'kennzeichnung',
                          'in_summe_gestaltbar', 'anlage_zeile_id'], au, delim=',')

    # --- Übersicht ----------------------------------------------------------------------------
    def summe(zeilen, feld, filt):
        return sum((z[feld] or 0) for z in zeilen if filt(z))

    L = ['# T5 – Übersicht Einstufung HH 2027 (automatisch erzeugt)', '',
         f'Datenbasis: `{os.path.relpath(a.db, ROOT)}`, Planjahr {PLANJAHR}, Planstand {PLANSTAND}. '
         'Beträge in EUR, Ansatz 2027. Einstufung = eigene, begründete Annahme (Katalog), keine Bewertung.', '']
    if fehler:
        L += ['**Prüfungen: FEHLER**', ''] + [f'- {f}' for f in fehler] + ['']
    else:
        L += ['**Prüfungen:** Konten-Aufwand und -Ertrag stimmen mit den Produktsummen überein; Anl. 1 Teilpositionen '
              'stimmen mit der Gesamtzeile überein; alle Produkte eingestuft.', '']
    L += ['## Zuschussbedarf 2027 nach Block (Produktebene, Ergebnis nach ILV; E-012)', '',
          '| Block | Kennzeichnung | Produkte | Aufwendungen | Erträge | Zuschussbedarf | in Summe gestaltbar |',
          '|---|---|---:|---:|---:|---:|---|']
    for (bl, kz) in sorted({(z['block'], z['kennzeichnung']) for z in prod_zeilen}):
        zz = [z for z in prod_zeilen if z['block'] == bl and z['kennzeichnung'] == kz]
        L.append(f"| {bl} | {kz} | {len(zz)} | {eur(summe(zz, 'aufwendungen_2027', lambda z: 1))} | "
                 f"{eur(summe(zz, 'ertraege_2027', lambda z: 1))} | {eur(summe(zz, 'zuschussbedarf_ansatz_2027', lambda z: 1))} | "
                 f"{zz[0]['in_summe_gestaltbar']} |")
    ges = [z for z in prod_zeilen if z['in_summe_gestaltbar'] == 'ja']
    fach = [z for z in ges if z['block'] == 'A Fachaufgaben']
    L += ['', f"**Summe gestaltbar (Zuschussbedarf):** {eur(summe(ges, 'zuschussbedarf_ansatz_2027', lambda z: 1))} EUR, "
              f"davon Fachaufgaben {eur(summe(fach, 'zuschussbedarf_ansatz_2027', lambda z: 1))} EUR und interne "
              f"Querschnittsdienste {eur(summe(ges, 'zuschussbedarf_ansatz_2027', lambda z: z['block'].startswith('B')))} EUR. "
              'Pflicht ohne Spielraum und Deckungsmittel sind aufgeführt, aber nicht eingerechnet.', '']
    sch = [z for z in fach if z['produkt_nr'][:2] in ('21', '22', '23', '24') or z['produkt_nr'][:3] in ('424', '367')]
    L += [f"darin Schulträgerschaft (Schulen, Schulsporthallen, Schülerwohnheime, Schülerbeförderung, zentrale Schulleistungen): "
          f"{len(sch)} Produkte, Zuschussbedarf {eur(summe(sch, 'zuschussbedarf_ansatz_2027', lambda z: 1))} EUR "
          '(Kennzeichnung „Pflicht im Ob, Umfang gestaltbar“).', '']
    t_pf = [t for t in teil if t['in_kontensumme_gelistet'] == 'nein' and t.get('produkt_nr')]
    t_fw = [t for t in t_pf if t['teil_spielraum'] == 'freiwillig']
    t_gs = [t for t in t_pf if t['teil_spielraum'] in GELISTET and t['teil_spielraum'] != 'freiwillig']
    t_kn = [t for t in t_pf if t['teil_spielraum'] not in GELISTET]
    L += [f"Zusätzlich gelistet (Teilpositionen laut Anl. 1 in Produkten ohne Spielraum, Ansatz 2027): "
          f"{len(t_fw)} freiwillig mit {eur(summe(t_fw, 'ansatz_2027', lambda z: 1))} EUR und "
          f"{len(t_gs)} „Pflicht im Ob, Umfang gestaltbar“ mit {eur(summe(t_gs, 'ansatz_2027', lambda z: 1))} EUR, "
          f"zusammen {eur(summe(t_fw + t_gs, 'ansatz_2027', lambda z: 1))} EUR. Nicht gelistet, weil Pflicht ohne Spielraum "
          f"(entgegen Verwaltungsangabe „freiwillig“): {len(t_kn)} mit {eur(summe(t_kn, 'ansatz_2027', lambda z: 1))} EUR.", '']
    L += ['## Gelistete Aufwendungen 2027 nach Kontenart', '', '| Kontenart | freiwillig | gestaltbarer Umfang |',
          '|---|---:|---:|']
    for ka in ['Personal', 'Sachaufwand', 'Transfer/Zuschüsse', 'Abschreibungen', 'Zinsen', 'Interne Leistungen', 'Sonstiges']:
        f1 = summe(konto_zeilen, 'ansatz_2027', lambda z: z['kontenart'] == ka and z['spielraum'] == 'freiwillig')
        f2 = summe(konto_zeilen, 'ansatz_2027', lambda z: z['kontenart'] == ka and z['spielraum'] == 'gestaltbarer_Umfang')
        if f1 or f2:
            L.append(f'| {ka} | {eur(f1)} | {eur(f2)} |')
    L += ['', '## Gelistete Produkte nach Teilhaushalt', '', '| Teilhaushalt | freiwillig | gestaltbarer Umfang |',
          '|---|---:|---:|']
    for th in sorted({z['teilhaushalt'] for z in prod_zeilen}):
        f1 = summe(prod_zeilen, 'zuschussbedarf_ansatz_2027', lambda z: z['teilhaushalt'] == th and z['spielraum'] == 'freiwillig')
        f2 = summe(prod_zeilen, 'zuschussbedarf_ansatz_2027', lambda z: z['teilhaushalt'] == th and z['spielraum'] == 'gestaltbarer_Umfang')
        L.append(f"| {th} {th_bez.get(th, '')} | {eur(f1)} | {eur(f2)} |")
    L += ['', '(Zuschussbedarf je Produkt = −Ergebnis Zeile 25 des Teilergebnisplans.)', '']
    ph = [z for z in konto_zeilen if z['pruefhinweis']]
    L += [f"Prüfhinweise (Zuschüsse an Dritte in Produkten ohne Spielraum, nicht in den Summen): {len(ph)} Konten, "
          f"Ansatz 2027 zusammen {eur(summe(ph, 'ansatz_2027', lambda z: 1))} EUR.", '']
    inv_g = [z for z in inv_zeilen if z['in_summe_gestaltbar'] == 'ja']
    L += [f"Investitionen (Anl. 3, nur Maßnahmen mit Produktbezug): {len(inv_zeilen)} Maßnahmen; in gelisteten Produkten "
          f"{len(inv_g)} mit Auszahlungen {eur(summe(inv_g, 'auszahlungen_2027', lambda z: 1))} und Eigenanteil "
          f"{eur(summe(inv_g, 'eigenanteil_2027', lambda z: 1))} EUR. Abgleich Anl. 3 ↔ Finanzplan offen (siehe METHODIK).", '']
    with open(os.path.join(a.out, 'UEBERSICHT.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')

    print('\n'.join(L))
    if fehler:
        print('\nFEHLER:', *fehler, sep='\n- ', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
