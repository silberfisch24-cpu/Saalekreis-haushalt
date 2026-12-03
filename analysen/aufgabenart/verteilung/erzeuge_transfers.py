#!/usr/bin/env python3
"""T5 – Leistungen und Zahlungsströme zwischen Landkreis und Gemeinden über mehrere Haushaltsjahre.

Ergänzt `erzeuge_verteilung.py` (nur freiwillige Leistungen, ein Planjahr) um
  - alle Zuweisungen und Erstattungen an Gemeinden im Ergebnisplan (Konten 5312…, 5452…),
  - Investitionszuweisungen an Gemeinden (531204, 531210, Anl. 3 „Zuweisungen an Stadt …“),
  - Sondereffekte (Straßenbahn Linie 5 im Saalekreis),
  - mittelbar zugeordnete Leistungen (Standorte, Kreisstraßen, Kanalanteile, Linie 5 nach Haltestellen) mit Sicherheit,
  - die Gegenrichtung (Zuweisungen und Erstattungen von Gemeinden; Kreisumlage nur in gemeinde_jahr.csv),
  - je Haushaltsjahr 2021–2030, soweit ein Plan in einer der DBs liegt (HH 2027 Vorlage, HH 2026 Beschluss, …).

Grundsätze
  - Standortprinzip wie in `erzeuge_verteilung.py`; Gemeinde nur mit Beleg (Spalte beleg), sonst „nicht aufgeteilt“.
  - Jeder Wert behält planjahr (aus welchem Plan) und wertart (Ergebnis, Ansatz, Finanzplanung).
  - Zeitreihe: je Haushaltsjahr der Wert aus dem jüngsten Plan, Vorrang Ergebnis vor Ansatz vor Finanzplanung.
  - zaehlt_in_summe = nein, wenn der Betrag schon in einer anderen Zeile steckt (z. B. Zuweisung innerhalb eines
    freiwilligen Produkts, dessen Zuschussbedarf schon gezählt ist). Summen nur über zaehlt_in_summe = ja.
  - in_summe_mittelbar = ja für Summen der Ansicht „mittelbar“; mittelbare Zeilen haben immer zaehlt_in_summe = nein,
    damit sie nie mit den direkten Zahlungen zusammen summiert werden.
  - zeitreihe = ja markiert genau die Zeile, die für Haushaltsjahr, Posten und Gemeinde gilt (Absprache T2).
  - in_summe_freiwillig = ja für die Summe „freiwillige Leistungen“ (Standort und kreisweit); Mischnutzung und
    Investitions-Eigenanteil stehen außerhalb dieser Summe.
  - Mehrere Pläne: je Quelle (DB und Planstand) jedes Planjahr, das dort liegt. Zeilen-IDs von Anlagen sind je DB
    verschieden; Zuordnungen auf Anlagenzeilen gelten deshalb nur für den Plan, dessen Dokument sie belegen.

Ausgaben (Ordner dieses Skripts, Trenner „;“)
  gemeinde_transfer.csv      lange Tabelle, eine Zeile je Posten, Gemeinde, Planjahr und Haushaltsjahr
  gemeinde_jahr.csv          Einwohner und Kreisumlage je Gemeinde und Jahr (mit Beleg)
  gemeinde_ausreisser.csv    regelbasierte Ausreißer einzelner Jahre [Muster]
  TRANSFERS_TABELLEN.md      Übersicht je Jahr, kumuliert, je Einwohner, Ausreißer

Aufruf aus dem Repo-Root:
  python3 -I analysen/aufgabenart/verteilung/erzeuge_transfers.py [--quelle db/haushalt.sqlite:Vorlage --quelle …]
"""
import argparse
import csv
import os
import re
import sqlite3
import statistics
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
RANG = {'Ergebnis': 0, 'Ansatz': 1, 'Finanzplanung': 2}
# Ausreißerregel [Muster]: Abweichung vom Median der Reihe um mehr als 50 % und mehr als 100 TEUR
AUSREISSER_PROZ, AUSREISSER_EUR = 50, 100_000
# Sondereffekte: Zahlung an den Verkehrsträger = Aufwandskonto − Ertragskonto der durchgeleiteten Investitionsmittel.
# Linie 5: Zahlung gesamt enthält 0,5 Mio. EUR Landesmittel nach § 8 ÖPNVG; Landkreisanteil laut S. 71 (2027 2,9 Mio. EUR).
# Die Kategorie ist deshalb keine reine Kreisbelastung.
SONDEREFFEKTE = [
    {'schluessel': '54711.531602', 'minus': '54711.414114', 'bezeichnung': 'Straßenbahn Linie 5 im Saalekreis (HAVAG), '
     'Zahlung gesamt einschließlich Landesmittel § 8 ÖPNVG (Landkreisanteil siehe S. 71)', 'gemeinde': 'Streckengemeinden (Aufteilung offen)',
     'beleg': 'Plan nennt „Linie 5 auf dem Gebiet des Saalekreises“ (S. 70), keine Gemeinden', 'aufgabenart': 'pflicht'},
]

FELDER = ['planjahr', 'haushaltsjahr', 'wertart', 'richtung', 'kategorie', 'aufgabenart', 'gemeinde', 'aufteilung',
          'produkt_nr', 'sachkonto', 'massnahme_nr', 'bezeichnung', 'betrag_eur', 'zaehlt_in_summe', 'in_summe_freiwillig',
          'zeitreihe', 'in_summe_mittelbar', 'sicherheit', 'methode', 'dokument_id', 'seite', 'beleg']


def lies(name, delim='|'):
    with open(os.path.join(HIER, name), encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter=delim))


def schreib(name, felder, zeilen):
    with open(os.path.join(HIER, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(zeilen)


def eur(x):
    return '–' if x is None else f"{x:,.0f}".replace(',', '.')


def betrag(x):
    if abs(x) >= 995_000:
        return f"{x / 1e6:.1f}".replace('.', ',') + ' Mio. EUR'
    return f"{x / 1000:.0f} TEUR"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quelle', action='append',
                    help='DB-Pfad:Planstand, mehrfach; Standard HH 2027 Vorlage und HH 2026 Beschluss')
    a = ap.parse_args()
    quellen = [q.rsplit(':', 1) for q in (a.quelle or ['db/haushalt.sqlite:Vorlage', 'db/haushalt_2026.sqlite:Beschluss'])]
    quellen = [(os.path.join(ROOT, p) if not os.path.isabs(p) else p, ps) for p, ps in quellen if os.path.exists(
        os.path.join(ROOT, p) if not os.path.isabs(p) else p)]
    c = sqlite3.connect(quellen[0][0])
    PS = quellen[0][1]
    grund = lies('gemeinde_grunddaten.csv')
    zuord = lies('zuordnung_standorte.csv')
    katalog = {r['produkt_nr']: r for r in lies(os.path.join('..', 'katalog_produkte.csv'), ';')}
    gemeinden = {r[0] for r in c.execute("SELECT gemeinde FROM gemeinde")} if c.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name='gemeinde'").fetchone()[0] else set()
    if not gemeinden:
        gemeinden = {r['gemeinde'] for r in grund}

    def aufgabenart(p):
        k = katalog.get(p)
        return '' if not k else ('freiwillig' if k['spielraum'] == 'freiwillig' else 'pflicht')

    zeilen, planjahre, plaene = [], [], []
    for db_pfad, PS in quellen:
      c = sqlite3.connect(db_pfad)
      pj_db = [r[0] for r in c.execute("SELECT DISTINCT planjahr FROM wert WHERE planstand=? ORDER BY 1", (PS,))]
      planjahre += pj_db
      plaene += [f'HH {p} {PS}' for p in pj_db]
      for pj in pj_db:
        dok = c.execute("SELECT MIN(dokument_id) FROM seite WHERE dokument_id LIKE ?", (f'HH{pj}_T1',)).fetchone()[0] \
            or f'HH{pj}_T1'
        jahre = c.execute("SELECT DISTINCT jahr, art FROM wert WHERE planjahr=? AND planstand=? AND plan='Ergebnisplan' "
                          "ORDER BY jahr", (pj, PS)).fetchall()

        def neu(**kw):
            z = {f: '' for f in FELDER}
            z.update(planjahr=pj, dokument_id=dok, zaehlt_in_summe='ja')
            z.update(kw)
            # seite als ganze Zahl (erste Seite); weitere Seiten in den Beleg
            se = [int(x) for x in re.findall(r'\d+', str(z['seite']))]
            if len(set(se)) > 1:
                z['beleg'] = (z['beleg'] + '; ' if z['beleg'] else '') + 'Seiten ' + ', '.join(str(x) for x in sorted(set(se)))
            z['seite'] = min(se) if se else ''
            # mittelbar: eigenes Summenfeld; nie mit den direkten Zahlungen summieren (Prüfung P zu PR #55)
            if z['richtung'] == 'mittelbar':
                z['in_summe_mittelbar'] = z['zaehlt_in_summe']
                z['zaehlt_in_summe'] = 'nein'
            else:
                z['in_summe_mittelbar'] = 'nein'
            z['in_summe_freiwillig'] = 'ja' if (z['zaehlt_in_summe'] == 'ja' and (
                z['kategorie'] in ('freiwillig_standort', 'freiwillig_kreisweit') or
                (z['richtung'] == 'an_gemeinde' and z['aufgabenart'] == 'freiwillig'))) else 'nein'
            zeilen.append(z)

        def produkt_zb(p, j, art):
            r = c.execute("SELECT -betrag_eur, seite FROM wert WHERE planjahr=? AND planstand=? AND plan='Ergebnisplan' "
                          "AND ebene='produkt' AND produkt_nr=? AND zeile_nr=25 AND jahr=? AND art=?",
                          (pj, PS, p, j, art)).fetchone()
            return r if r else (None, None)

        def konto(p, sk, j):
            return c.execute("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? "
                             "AND plan='Ergebnisplan' AND ebene='konto' AND produkt_nr=? AND sachkonto=? AND jahr=?",
                             (pj, PS, p, sk, j)).fetchone()

        def invest_eigenanteil(p, j):
            s, seiten = 0.0, set()
            for sk, b, se in c.execute(
                    "SELECT w.sachkonto, w.betrag_eur, w.seite FROM wert w JOIN anlage_zeile a ON a.zeile_id = w.anlage_zeile_id "
                    "WHERE w.planjahr=? AND w.planstand=? AND w.plan='Investition' AND w.jahr=? "
                    "AND a.zeilentyp='Detail' AND COALESCE(w.produkt_nr, a.produkt_nr)=?", (pj, PS, j, p)):
                sk = sk or ''
                s += (-1 if (sk.startswith('2') and not sk.startswith('231')) else 1) * abs(b or 0)
                seiten.add(se)
            return s, ','.join(str(x) for x in sorted(seiten))

        # ---- 1. Freiwillige Leistungen und Mischnutzung am Standort (wie erzeuge_verteilung.py) ----
        zugeordnet, konto_in_produkt = set(), defaultdict(lambda: defaultdict(float))
        for j, art in jahre:
            for z in zuord:
                if int(z['gueltig_ab'] or 0) > pj or (z['gueltig_bis'] and int(z['gueltig_bis']) < pj):
                    continue
                gem = z['gemeinde']
                if gem.startswith('außerhalb'):
                    gem = 'außerhalb'
                kat = 'freiwillig_standort' if z['kategorie'] == 'freiwillig_laufend' else z['kategorie']
                if z['objekt_typ'] == 'produkt':
                    v, s = produkt_zb(z['schluessel'], j, art)
                    p, sk, m = z['schluessel'], '', ''
                    zugeordnet.add(p)
                elif z['objekt_typ'] == 'konto':
                    p, sk = z['schluessel'].split('.')
                    v, s = konto(p, sk, j)
                    m = ''
                    konto_in_produkt[p][j] += v or 0
                else:
                    r = c.execute("SELECT SUM(w.betrag_eur), MIN(w.seite), MIN(a.produkt_nr), MIN(a.sachkonto), "
                                  "MIN(a.massnahme_nr) FROM wert w JOIN anlage_zeile a ON a.zeile_id=w.anlage_zeile_id "
                                  "WHERE w.planjahr=? AND w.planstand=? AND w.anlage_zeile_id=? AND w.jahr=?",
                                  (pj, PS, int(z['schluessel']), j)).fetchone()
                    v, s, p, sk, m = r
                if v is None:
                    continue
                neu(haushaltsjahr=j, wertart=art, richtung='am_standort', kategorie=kat,
                    aufgabenart='freiwillig' if kat == 'freiwillig_standort' else 'gemischt', gemeinde=gem,
                    aufteilung='standort', produkt_nr=p or '', sachkonto=sk or '', massnahme_nr=m or '',
                    bezeichnung=z['bezeichnung'], betrag_eur=round(v, 2), seite=s,
                    beleg=f"{z['beleg_dokument']} S. {z['beleg_seite']}: {z['hinweis']}".strip(': '))
                if z['objekt_typ'] == 'produkt' and kat == 'freiwillig_standort':
                    inv, seiten = invest_eigenanteil(p, j)
                    if inv:
                        neu(haushaltsjahr=j, wertart=art, richtung='am_standort', kategorie='invest_eigenanteil',
                            aufgabenart='freiwillig', gemeinde=gem, aufteilung='standort', produkt_nr=p,
                            bezeichnung=f"{z['bezeichnung']}: Investitionen, Auszahlungen minus Einzahlungen",
                            betrag_eur=round(inv, 2), seite=seiten, beleg=f"{z['beleg_dokument']} S. {z['beleg_seite']}")
        # Rest der freiwilligen Produkte ohne Ort
        for p, k in katalog.items():
            if k['spielraum'] != 'freiwillig' or p in zugeordnet:
                continue
            bez = (c.execute("SELECT bezeichnung FROM produkt WHERE produkt_nr=?", (p,)).fetchone() or [''])[0] or ''
            for j, art in jahre:
                v, s = produkt_zb(p, j, art)
                if v is None:
                    continue
                v -= konto_in_produkt[p].get(j, 0)
                neu(haushaltsjahr=j, wertart=art, richtung='am_standort', kategorie='freiwillig_kreisweit',
                    aufgabenart='freiwillig', gemeinde='kreisweit', aufteilung='offen', produkt_nr=p, bezeichnung=bez,
                    betrag_eur=round(v, 2), seite=s, beleg='ohne Ortsangabe im Plan')

        # ---- 2. Zuweisungen und Erstattungen an / von Gemeinden im Ergebnisplan ----
        freiwillig_gezaehlt = {p for p, k in katalog.items() if k['spielraum'] == 'freiwillig'}
        for sk, p, j, art, b, s, kb in c.execute(
                "SELECT w.sachkonto, w.produkt_nr, w.jahr, w.art, SUM(w.betrag_eur), MIN(w.seite), MIN(k.bezeichnung) "
                "FROM wert w LEFT JOIN konto k ON k.sachkonto=w.sachkonto AND k.haushaltsjahr=w.planjahr "
                "WHERE w.planjahr=? AND w.planstand=? AND w.plan='Ergebnisplan' AND w.ebene='konto' AND "
                "(w.sachkonto LIKE '5312%' OR w.sachkonto LIKE '5452%' OR w.sachkonto LIKE '4142%' OR w.sachkonto LIKE '4482%') "
                "GROUP BY 1,2,3,4", (pj, PS)):
            if not b:
                continue
            if sk.startswith('5312'):
                richtung = 'an_gemeinde'
                kat = 'invest_zuweisung' if sk in ('531204', '531210') else 'lfd_zuweisung'
            elif sk.startswith('5452'):
                richtung, kat = 'an_gemeinde', 'erstattung'
            elif sk.startswith('4142'):
                richtung, kat = 'von_gemeinde', 'zuweisung_von_gemeinde'
            else:
                richtung, kat = 'von_gemeinde', 'erstattung_von_gemeinde'
            # an: Zuweisung schon im Zuschussbedarf des freiwilligen Produkts; von: Erstattung steckt netto im
            # Zuschussbedarf eines Standort- oder Mischnutzungsprodukts (z. B. 42411.448200)
            schon = (richtung == 'an_gemeinde' and p in freiwillig_gezaehlt) or (richtung == 'von_gemeinde' and p in zugeordnet)
            linie5 = p == '54711' and any(abs(abs(b) - float(r['zahlung_gesamt_eur'])) < 1 and int(r['haushaltsjahr']) == j
                                          for r in lies('linie5_landkreisanteil.csv') if r['dokument_id'].startswith(f'HH{pj}_'))
            pb = (c.execute("SELECT bezeichnung FROM produkt WHERE produkt_nr=?", (p,)).fetchone() or [''])[0] or ''
            neu(haushaltsjahr=j, wertart=art, richtung=richtung, kategorie=kat, aufgabenart=aufgabenart(p),
                gemeinde='nicht aufgeteilt', aufteilung='offen', produkt_nr=p, sachkonto=sk,
                bezeichnung=f"{pb}: {kb or sk}", betrag_eur=round(abs(b), 2), seite=s,
                zaehlt_in_summe='nein' if (schon or linie5) else 'ja',
                beleg='Teilergebnisplan nennt keine Empfänger' + (' (netto im Zuschussbedarf des Produkts enthalten)'
                                                                 if schon else '')
                + (' (Zahlung Linie 5 an die HAVAG, Betrag identisch mit der Tabelle der Verwaltung; siehe sondereffekt)'
                   if linie5 else ''))

        # ---- 3. Investitionen mit genannter Gemeinde (Anl. 3: „Zuweisungen an/von Stadt …“) ----
        for zid, p, sk, m, bez, bem, se, j, b in c.execute(
                "SELECT a.zeile_id, a.produkt_nr, a.sachkonto, a.massnahme_nr, a.bezeichnung, a.bemerkung, a.seite, w.jahr, "
                "w.betrag_eur FROM anlage_zeile a JOIN wert w ON w.anlage_zeile_id=a.zeile_id "
                "WHERE w.planjahr=? AND w.planstand=? AND a.zeilentyp='Detail' AND a.anlage='Anl3_Investitionen' "
                "AND (a.bezeichnung LIKE 'Zuweisungen an %' OR a.bezeichnung LIKE 'Zuweisungen von %')", (pj, PS)):
            if not b:
                continue
            t = re.search(r'(?:Stadt|Gemeinde)\s+([A-ZÄÖÜ][\w\-]+(?:\s[A-ZÄÖÜ][\w\-]+)?)', bez or '')
            gem = t.group(1) if t and t.group(1) in gemeinden else None
            if not gem:
                continue          # Zuweisungen von Bund und Land gehören nicht hierher
            richtung = 'an_gemeinde' if bez.startswith('Zuweisungen an') else 'von_gemeinde'
            art = dict(jahre).get(j, '')
            neu(haushaltsjahr=j, wertart=art, richtung=richtung,
                kategorie='invest_zuweisung' if richtung == 'an_gemeinde' else 'invest_zuweisung_von_gemeinde',
                aufgabenart=aufgabenart(p), gemeinde=gem, aufteilung='genannt', produkt_nr=p or '', sachkonto=sk or '',
                massnahme_nr=m or '', bezeichnung=f"{bez} ({bem})" if bem else bez, betrag_eur=round(abs(b), 2), seite=se,
                zaehlt_in_summe='nein' if p in zugeordnet else 'ja',
                beleg=f"Gemeinde in der Bezeichnung der Anl. 3 (S. {se})"
                      + (' (im Investitions-Eigenanteil des Standorts enthalten)' if p in zugeordnet else ''))

        # Linie-5-Tabelle der Verwaltung aus genau diesem Plan (HH 2027 S. 71, HH 2026 S. 66)
        lka_pj = {int(r['haushaltsjahr']): r for r in lies('linie5_landkreisanteil.csv') if r['dokument_id'].startswith(f'HH{pj}_')}

        # ---- 4. Sondereffekte ----
        for se_ in SONDEREFFEKTE:
            p, sk = se_['schluessel'].split('.')
            p2, sk2 = se_['minus'].split('.')
            for j, art in jahre:
                v, s = konto(p, sk, j)
                v2, s2 = konto(p2, sk2, j)
                if v is None:
                    continue
                wert, skt, sei, zus = v - abs(v2 or 0), f"{sk}−{sk2}", (f"{s},{s2}" if s2 else s), ''
                if wert <= 0 and j in lka_pj:
                    # 2024: Zahlung lief über 54711.531200 (Betrag identisch mit der Tabelle HH2026_T1 S. 66)
                    wert, skt, sei = float(lka_pj[j]['zahlung_gesamt_eur']), '531200', lka_pj[j]['seite']
                    zus = f"; Konto 531602 leer, Zahlung gesamt laut Tabelle S. {lka_pj[j]['seite']} ({lka_pj[j]['hinweis']})"
                neu(haushaltsjahr=j, wertart=art, richtung='am_standort', kategorie='sondereffekt',
                    aufgabenart=se_['aufgabenart'], gemeinde=se_['gemeinde'], aufteilung='offen', produkt_nr=p,
                    sachkonto=skt, bezeichnung=se_['bezeichnung'], betrag_eur=round(wert, 2),
                    seite=sei, zaehlt_in_summe='nein',
                    beleg=se_['beleg'] + zus + '; Landkreisanteil als mittelbar_linie5 auf die Haltestellengemeinden verteilt')

        # ---- 5. Mittelbar zugeordnet: Leistungen des Landkreises, die einer Gemeinde zugutekommen ----
        # Getrennt von den direkten Zahlungen (richtung = mittelbar). Sicherheit: hoch = Ort im Plan genannt,
        # mittel = Ortsteil genannt oder Aufteilung nach Produktname, niedrig = Schätzung über einen Schlüssel.
        direkt = {z['schluessel'] for z in zuord if z['objekt_typ'] == 'produkt'}
        standort = {}                                   # produkt → [(gemeinde, anteil, sicherheit, beleg)]
        for oid, gem, hinweis in c.execute("SELECT objekt_id, gemeinde, hinweis FROM ort_zuordnung WHERE objekt_typ='produkt' "
                                           "AND gemeinde IS NOT NULL"):
            if oid not in direkt:
                standort.setdefault(oid, []).append((gem, 1.0, 'hoch', f"Produktstandort laut Plan: {hinweis}"))
        for r in lies('zuordnung_mittelbar.csv'):
            if r['objekt_typ'] == 'produkt' and r['schluessel'] not in direkt:
                standort.setdefault(r['schluessel'], []).append(
                    (r['gemeinde'], float(r['anteil']), r['sicherheit'], f"{r['beleg_dokument']} S. {r['beleg_seite']}: {r['begruendung']}"))
        for p, ziele in sorted(standort.items()):
            bez = (c.execute("SELECT bezeichnung FROM produkt WHERE produkt_nr=?", (p,)).fetchone() or [''])[0] or ''
            for j, art in jahre:
                v, s = produkt_zb(p, j, art)
                inv, seiten = invest_eigenanteil(p, j)
                for gem, ant, sich, bel in ziele:
                    if v is not None:
                        neu(haushaltsjahr=j, wertart=art, richtung='mittelbar', kategorie='mittelbar_standort',
                            aufgabenart=aufgabenart(p), gemeinde=gem, aufteilung='standort' if ant == 1 else 'anteilig',
                            produkt_nr=p, bezeichnung=f"{bez}: Zuschussbedarf", betrag_eur=round(v * ant, 2), seite=s,
                            sicherheit=sich, methode='Zuschussbedarf des Produkts am Standort' + ('' if ant == 1 else f', Anteil {ant:.0%}'),
                            beleg=bel)
                    if inv:
                        neu(haushaltsjahr=j, wertart=art, richtung='mittelbar', kategorie='mittelbar_invest',
                            aufgabenart=aufgabenart(p), gemeinde=gem, aufteilung='standort' if ant == 1 else 'anteilig',
                            produkt_nr=p, bezeichnung=f"{bez}: Investitionen, Auszahlungen minus Einzahlungen",
                            betrag_eur=round(inv * ant, 2), seite=seiten, sicherheit=sich,
                            methode='Investitionen Anl. 3 und 4 des Produkts', beleg=bel)
        # Anlagenzeilen mit Ortsangabe außerhalb der Standortprodukte (z. B. Kreisstraßen, Verwaltungsgebäude)
        produkte_mit_ort = direkt | set(standort)
        ueber = {r['schluessel']: r for r in lies('zuordnung_mittelbar.csv') if r['objekt_typ'] == 'anlage_zeile'
                 and r['beleg_dokument'].startswith(f'HH{pj}_')}      # Zeilen-IDs gelten nur in der DB dieses Plans
        for zid, an, p, sk, m, bez, bem, ktx, se, gems, rang in c.execute(
                "SELECT a.zeile_id, a.anlage, a.produkt_nr, a.sachkonto, a.massnahme_nr, a.bezeichnung, a.bemerkung, a.kontext, a.seite, v.gemeinde, "
                "(SELECT GROUP_CONCAT(DISTINCT z.art) FROM ort_zuordnung z WHERE z.objekt_typ='anlage_zeile' "
                " AND z.objekt_id=CAST(a.zeile_id AS TEXT)) FROM anlage_zeile a JOIN v_ort_objekt v ON v.objekt_typ='anlage_zeile' "
                "AND v.objekt_id=CAST(a.zeile_id AS TEXT) WHERE a.zeilentyp='Detail' AND v.gemeinde <> 'offen' "
                "AND a.anlage IN ('Anl2_Erhaltung','Anl3_Investitionen','Anl4_BeweglichesAV') AND a.dokument_id LIKE ?",
                (f'HH{pj}%',)):
            if p in produkte_mit_ort:
                continue
            liste = [g.strip() for g in gems.split(';')]
            ant = 1 / len(liste)
            sich = 'niedrig' if len(liste) > 1 else ('hoch' if 'Gemeinde genannt' in (rang or '') else 'mittel')
            belegtext = f"Ortszuordnung T2 ({rang}), Zeile {zid}"
            if str(zid) in ueber:
                u = ueber[str(zid)]
                liste, ant, sich = [u['gemeinde']], float(u['anteil']), u['sicherheit']
                belegtext = f"{u['beleg_dokument']} S. {u['beleg_seite']}: {u['begruendung']}"
            # Kostenanteile des Landkreises an Regenwasserkanälen der Gemeinden oder Abwasserverbände (Kreisstraßenbau)
            rw = (sk or '') in ('014100', '522100') and (bool(re.search(r'RW-(Kanal|Einleitung)', f"{bez} {bem or ''}"))
                                                         or ('Unterhaltung RW-Kanal' in (ktx or '') and 'Decke' not in (bez or '')))  # Zeile 240 mischt RW-Kanal und Deckenbau
            kat_a = 'mittelbar_rw_kanal' if rw else 'mittelbar_anlage'
            sk_ = sk or ''
            # Einzahlung: Zuweisungen (2…, außer 231… an Gemeinden) und Finanzierungsanteile Dritter („096200H Anteil …“,
            # S. 111: Kosten 1.000 TEUR, davon 500 TEUR Anteil MDSE und 500 TEUR Zuschuss des Landkreises)
            einz = (sk_.startswith('2') and not sk_.startswith('231')) or bool(re.match(r'\d{6}H ', bez or ''))
            vz = -1 if (an != 'Anl2_Erhaltung' and einz) else 1
            for j, b in c.execute("SELECT jahr, SUM(betrag_eur) FROM wert WHERE anlage_zeile_id=? AND planjahr=? AND planstand=? "
                                  "GROUP BY jahr", (zid, pj, PS)):
                if not b:
                    continue
                for gem in liste:
                    neu(haushaltsjahr=j, wertart=dict(jahre).get(j, ''), richtung='mittelbar', kategorie=kat_a,
                        aufgabenart=aufgabenart(p), gemeinde=gem, aufteilung='genannt' if len(liste) == 1 else 'anteilig',
                        produkt_nr=p or '', sachkonto=sk_, massnahme_nr=m or '',
                        bezeichnung=f"{an.split('_')[0]}: {bez}" + (f" ({bem})" if bem else ''),
                        betrag_eur=round(vz * abs(b) * ant, 2), seite=se, sicherheit=sich,
                        methode=('Ortsangabe der Anlagenzeile' + ('' if len(liste) == 1 else f', gleich auf {len(liste)} Gemeinden verteilt')
                                 + ('' if an != 'Anl2_Erhaltung' else ', Erhaltungsaufwand')),
                        beleg=belegtext)
        # Linie 5: Landkreisanteil nach Haltestellen im Kreisgebiet (Schätzung)
        hst = lies('linie5_schluessel.csv')
        n_ges = sum(int(r['anzahl']) for r in hst)
        for j, art in jahre:
            if j in lka_pj:
                basis, sich, quelle, seite = (float(lka_pj[j]['landkreisanteil_eur']), 'niedrig', 'Landkreisanteil laut Tabelle',
                                              int(lka_pj[j]['seite']))
            else:
                v, s = konto('54711', '531602', j)
                v2, _ = konto('54711', '414114', j)
                if v is None:
                    continue
                basis = v - abs(v2 or 0) - 500_000
                if basis <= 0:
                    continue
                sich, quelle, seite = 'niedrig', 'Annahme: Zahlung gesamt minus 500 TEUR Landesmittel § 8 ÖPNVG wie 2026/2027', s
            for r in hst:
                a_ = int(r['anzahl']) / n_ges
                neu(haushaltsjahr=j, wertart=art, richtung='mittelbar', kategorie='mittelbar_linie5', aufgabenart='pflicht',
                    gemeinde=r['gemeinde'], aufteilung='anteilig', produkt_nr='54711', sachkonto='531602',
                    bezeichnung='Straßenbahn Linie 5, Landkreisanteil', betrag_eur=round(basis * a_, 2), seite=seite,
                    sicherheit=sich, methode=f"{quelle}; Schlüssel Haltestellen im Kreisgebiet {r['anzahl']} von {n_ges}",
                    beleg=f"{r['quelle']} ({r['stand']}): {r['haltestellen']}")

    gj = [{'haushaltsjahr': r['planjahr'], 'planjahr': r['planjahr'], 'gemeinde': r['gemeinde'], 'einwohner': r['einwohner'],
           'einwohner_stichtag': r['einwohner_stichtag'], 'kreisumlage_eur': r['kreisumlage_eur'],
           'dokument_id_ew': r['dokument_id_ew'], 'seite_ew': r['seite_ew'], 'dokument_id_ku': r['dokument_id_ku'],
           'seite_ku': r['seite_ku']} for r in grund]
    schreib('gemeinde_jahr.csv', list(gj[0]), gj)

    # ---- Zeitreihe: je Haushaltsjahr bester Wert (jüngster Plan, Ergebnis vor Ansatz vor Finanzplanung) ----
    # Je Haushaltsjahr gilt genau ein Plan: der jüngste, der das Jahr enthält. Posten sind zwischen den Plänen nicht
    # sicher gleich benannt (Anlagenzeilen, Bemerkungen); eine Auswahl je Posten würde Beträge doppelt zählen.
    plan_fuer_jahr = {}
    for z in zeilen:
        plan_fuer_jahr[z['haushaltsjahr']] = max(plan_fuer_jahr.get(z['haushaltsjahr'], 0), int(z['planjahr']))
    bester = {}
    for z in zeilen:
        if int(z['planjahr']) != plan_fuer_jahr[z['haushaltsjahr']]:
            continue
        k = (z['richtung'], z['kategorie'], z['gemeinde'], z['produkt_nr'], z['sachkonto'], z['massnahme_nr'],
             z['bezeichnung'], z['haushaltsjahr'])
        rang = (RANG.get(z['wertart'], 3), -int(z['planjahr']))
        if k not in bester or rang < bester[k][0]:
            bester[k] = (rang, z)
    for z in zeilen:
        z['zeitreihe'] = 'nein'
    for _, z in bester.values():
        z['zeitreihe'] = 'ja'
    schreib('gemeinde_transfer.csv', FELDER, zeilen)
    reihe = [z for z in zeilen if z['zeitreihe'] == 'ja' and 'ja' in (z['zaehlt_in_summe'], z['in_summe_mittelbar'])]
    jahre_alle = sorted({int(z['haushaltsjahr']) for z in reihe})
    wertart_j = {}
    for z in reihe:
        wertart_j.setdefault(int(z['haushaltsjahr']), set()).add(z['wertart'])

    summe = defaultdict(float)          # (richtung, kategorie, gemeinde, jahr)
    for z in reihe:
        summe[(z['richtung'], z['kategorie'], z['gemeinde'], int(z['haushaltsjahr']))] += float(z['betrag_eur'])

    # ---- Ausreißer [Muster] ----
    ausr = []
    reihen = defaultdict(dict)
    for (ri, ka, ge, j), v in summe.items():
        reihen[(ri, ka, ge)][j] = v
    posten = defaultdict(dict)
    for z in reihe:
        posten[(z['richtung'], z['kategorie'], z['gemeinde'], z['produkt_nr'], z['sachkonto'], z['bezeichnung'])][
            int(z['haushaltsjahr'])] = float(z['betrag_eur'])
    for ebene, quelle in (('Gemeinde und Kategorie', reihen), ('Einzelposten', posten)):
        for k, werte in quelle.items():
            if len(werte) < 3 or (ebene == 'Einzelposten' and k[0] == 'mittelbar'):
                continue          # Investitionen einzelner Anlagenzeilen schwanken naturgemäß; dort nur Summen je Gemeinde
            med = statistics.median(werte.values())
            for j, v in sorted(werte.items()):
                d = v - med
                if abs(d) > AUSREISSER_EUR and (med == 0 or abs(d) / abs(med) * 100 > AUSREISSER_PROZ):
                    ausr.append({'planjahr': max(planjahre), 'ebene': ebene, 'richtung': k[0], 'kategorie': k[1], 'gemeinde': k[2],
                                 'posten': ' '.join(x for x in k[3:] if x) if ebene == 'Einzelposten' else '',
                                 'haushaltsjahr': j, 'wertart': '/'.join(sorted(wertart_j.get(j, []))),
                                 'betrag_eur': round(v, 2), 'median_eur': round(med, 2),
                                 'abweichung_proz': round(d / med * 100) if med else '',
                                 'regel': f'|Wert − Median| > {AUSREISSER_EUR:,} EUR und > {AUSREISSER_PROZ} % des Medians'.replace(',', '.')})
    schreib('gemeinde_ausreisser.csv', ['planjahr', 'ebene', 'richtung', 'kategorie', 'gemeinde', 'posten', 'haushaltsjahr', 'wertart',
                                        'betrag_eur', 'median_eur', 'abweichung_proz', 'regel'], ausr)

    # ---- Bericht ----
    hst_alle = lies('linie5_schluessel.csv')
    ew = {r['gemeinde']: int(r['einwohner']) for r in grund if int(r['planjahr']) == max(int(x['planjahr']) for x in grund)}
    ew_ges = sum(ew.values())
    md = ['# Leistungen und Zahlungen zwischen Landkreis und Gemeinden – mehrere Haushaltsjahre', '',
          f"> Automatisch erzeugt mit `erzeuge_transfers.py` (Pläne: {', '.join(plaene)}). "
          'Je Haushaltsjahr gilt der jüngste Plan, der das Jahr enthält (2024 aus HH 2026, ab 2025 aus HH 2027); innerhalb des '
          'Plans Ergebnis vor Ansatz vor Finanzplanung. Investitionen nennen die Pläne nur als Ansatz, für 2024 und 2025 deshalb '
          'keine Werte. Einzelposten mit Seite in '
          '`gemeinde_transfer.csv`. [R] = eigene Rechnung, [Muster] = regelbasierter Hinweis. Keine Bewertung.', '',
          '- Wertart je Jahr: ' + '; '.join(f"{j} {'/'.join(sorted(wertart_j[j]))}" for j in jahre_alle) + '.',
          f'- Einwohner für „je Einwohner“: Stand des jüngsten Plans ({eur(ew_ges)} gesamt). Die Einwohner der früheren '
          'Pläne stehen in `gemeinde_jahr.csv` (HH 2024 bis HH 2027, je Teil I S. 7); sie ändern sich je Gemeinde um wenige '
          'Prozent und verschieben die Reihenfolge nicht.',
          '- sondereffekt Linie 5 = Zahlung gesamt an die HAVAG (Konto 54711.531602 abzüglich durchgeleiteter '
          'Investitionsmittel 414114). Sie enthält 0,5 Mio. EUR Landesmittel nach § 8 ÖPNVG; der Landkreisanteil 2027 '
          'beträgt 2,9 Mio. EUR (S. 71). 2025 weicht der Kontowert (3,1 Mio. EUR) von der Tabelle auf S. 71 (2,8 Mio. EUR) ab; '
          'die Differenz ist offen. 2024 lief die Zahlung über Konto 54711.531200 „Zuweisungen an Gemeinden“; der Betrag '
          '(2.263.773 EUR) ist identisch mit der Tabelle in HH2026_T1 S. 66 und zählt deshalb nicht als Zuweisung an Gemeinden. '
          'Landkreisanteil 2024 laut derselben Tabelle 1.793.105 EUR. Der Plan 2026 nannte für 2026 noch 2,6 Mio. EUR '
          'Landkreisanteil (HH2026_T1 S. 66), der Plan 2027 nennt 2,8 Mio. EUR (S. 71).', '']

    md += ['## 1. Summen je Kategorie und Jahr [R]', '',
           '| Richtung | Kategorie | ' + ' | '.join(str(j) for j in jahre_alle) + ' | Summe |',
           '|---|---|' + '---:|' * (len(jahre_alle) + 1)]
    kat_summe = defaultdict(lambda: defaultdict(float))
    for (ri, ka, ge, j), v in summe.items():
        kat_summe[(ri, ka)][j] += v
    for (ri, ka) in sorted(kat_summe):
        w = kat_summe[(ri, ka)]
        md.append(f"| {ri} | {ka} | " + ' | '.join(eur(w.get(j)) for j in jahre_alle) + f" | {eur(sum(w.values()))} |")
    md.append('')

    md += ['## 2. Je Gemeinde: Leistungen am Standort und genannte Zuweisungen, je Jahr und kumuliert [R]', '',
           'Enthalten: freiwillige Leistungen am Standort, Mischnutzung, Investitions-Eigenanteil freiwilliger Einrichtungen, '
           'Zuweisungen an die namentlich genannte Gemeinde. Nicht enthalten: kreisweite und nicht aufgeteilte Beträge '
           '(Abschnitt 3).', '',
           '| Gemeinde | ' + ' | '.join(str(j) for j in jahre_alle) + f' | Summe {jahre_alle[0]}–{jahre_alle[-1]} | je EW kumuliert | je EW und Jahr |',
           '|---|' + '---:|' * (len(jahre_alle) + 3)]
    je_gem = defaultdict(lambda: defaultdict(float))
    for (ri, ka, ge, j), v in summe.items():
        if ri in ('am_standort', 'an_gemeinde') and ge in ew:
            je_gem[ge][j] += v
    for ge in sorted(ew, key=lambda g: -sum(je_gem[g].values())):
        w = je_gem[ge]
        s = sum(w.values())
        md.append(f"| {ge} | " + ' | '.join(eur(w.get(j, 0)) for j in jahre_alle) +
                  f" | {eur(s)} | {s / ew[ge]:.0f} | {s / ew[ge] / len(jahre_alle):.0f} |")
    s_ges = sum(sum(w.values()) for w in je_gem.values())
    md += [f"| **alle Gemeinden** | " + ' | '.join(eur(sum(je_gem[g].get(j, 0) for g in ew)) for j in jahre_alle) +
           f" | {eur(s_ges)} | {s_ges / ew_ges:.0f} | {s_ges / ew_ges / len(jahre_alle):.0f} |", '']

    md += ['## 3. Nicht einer Gemeinde zugeordnet [R]', '', '| Richtung | Kategorie | Gemeinde | ' +
           ' | '.join(str(j) for j in jahre_alle) + ' |', '|---|---|---|' + '---:|' * len(jahre_alle)]
    for k, w in sorted(reihen.items()):
        if k[2] in ew or k[0] == 'mittelbar':
            continue
        md.append(f"| {k[0]} | {k[1]} | {k[2]} | " + ' | '.join(eur(w.get(j)) for j in jahre_alle) + ' |')
    md.append('')

    # Kreisumlage je Gemeinde: Festsetzung, wo vorhanden, sonst Planung (Anlage 3, S. 3 der Pläne 2024–2027)
    kur = lies('kreisumlage_reihe.csv')
    ku_j = sorted({int(r['haushaltsjahr']) for r in kur})
    ku = defaultdict(dict)
    for r in kur:
        ku[(r['gemeinde'], int(r['haushaltsjahr']))][r['art']] = r
    def ku_wert(g, j):
        d = ku.get((g, j), {})
        r = d.get('Festsetzung') or d.get('Planung')
        return (float(r['kreisumlage_eur']), r['art'][0]) if r else (None, '')
    md += ['## 4. Gegenrichtung: Kreisumlage je Gemeinde [R]', '',
           'Quelle: Anlage 3 (Abwägung Kreisumlage), S. 3, der Pläne 2024 bis 2027 (REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage, HH2025_ANL3, HH2026_ANL3, '
           'HH2027_ANL3). F = Festsetzung (Ist, im Folgeplan genannt), P = Planung (vorläufige Kreisumlage). '
           'Einzelwerte mit Quelle in `kreisumlage_reihe.csv`.', '',
           '| Gemeinde | ' + ' | '.join(str(j) for j in ku_j) + f' | je EW {ku_j[-1]} |', '|---|' + '---:|' * (len(ku_j) + 1)]
    for g in sorted(ew, key=lambda x: -(ku_wert(x, ku_j[-1])[0] or 0)):
        werte = [ku_wert(g, j) for j in ku_j]
        md.append(f"| {g} | " + ' | '.join(f"{eur(v)} {a}" if v is not None else '–' for v, a in werte) +
                  f" | {(werte[-1][0] or 0) / ew[g]:.0f} |")
    md.append(f"| **Summe** | " + ' | '.join(eur(sum(ku_wert(g, j)[0] or 0 for g in ew)) for j in ku_j) +
              f" | {sum(ku_wert(g, ku_j[-1])[0] or 0 for g in ew) / ew_ges:.0f} |")
    md += ['', '**Planung gegen Festsetzung desselben Jahres** (Abweichung = Festsetzung − Planung)', '',
           '| Gemeinde | ' + ' | '.join(f'{j} Planung | {j} Festsetzung | Abw.' for j in ku_j if
                                          all(a in ku.get((g, j), {}) for g in ew for a in ('Planung', 'Festsetzung'))) + ' |']
    beide = [j for j in ku_j if all(a in ku.get((g, j), {}) for g in ew for a in ('Planung', 'Festsetzung'))]
    md.append('|---|' + '---:|---:|---:|' * len(beide))
    for g in sorted(ew):
        z = []
        for j in beide:
            p_, f_ = float(ku[(g, j)]['Planung']['kreisumlage_eur']), float(ku[(g, j)]['Festsetzung']['kreisumlage_eur'])
            z += [eur(p_), eur(f_), eur(f_ - p_)]
        md.append(f"| {g} | " + ' | '.join(z) + ' |')
    md.append('')

    mk = ['mittelbar_standort', 'mittelbar_invest', 'mittelbar_anlage', 'mittelbar_rw_kanal', 'mittelbar_linie5']
    mtext = {'mittelbar_standort': 'Zuschussbedarf von Einrichtungen am Standort (Schulen, Wohnheime)',
             'mittelbar_invest': 'Investitionen dieser Einrichtungen, Auszahlungen minus Einzahlungen',
             'mittelbar_anlage': 'Erhaltung und Investitionen mit Ortsangabe (z. B. Kreisstraßen)',
             'mittelbar_rw_kanal': 'Kostenanteile an Regenwasserkanälen von Gemeinden und Abwasserverbänden beim Kreisstraßenbau',
             'mittelbar_linie5': 'Straßenbahn Linie 5, Landkreisanteil nach Haltestellen (Schätzung)'}
    md += ['## 5. Mittelbar zugeordnet: Leistungen des Landkreises, die einer Gemeinde zugutekommen [R]', '',
           'Getrennt von den direkten Zahlungen (Abschnitte 1–3). Es sind überwiegend Pflichtaufgaben des Landkreises '
           '(Schulen, Kreisstraßen, ÖPNV), die am Ort wirken; die Zuordnung sagt nichts darüber, wer sie nutzt. Sicherheit: '
           'hoch = Ort im Plan genannt; mittel = Ortsteil genannt oder Aufteilung nach Produktname; niedrig = auf mehrere '
           'Gemeinden gleich verteilt oder über einen Schlüssel geschätzt. Investitionssalden können negativ sein, wenn '
           'Fördermittel in einem Jahr höher sind als die Auszahlungen desselben Jahres.', '',
           '| Kategorie | Inhalt |', '|---|---|'] + [f"| {k} | {mtext[k]} |" for k in mk] + ['',
           '| Gemeinde | ' + ' | '.join(str(j) for j in jahre_alle) + f' | Summe {jahre_alle[0]}–{jahre_alle[-1]} | je EW und Jahr | davon Sicherheit niedrig |',
           '|---|' + '---:|' * (len(jahre_alle) + 3)]
    mit = defaultdict(lambda: defaultdict(float))
    niedrig = defaultdict(float)
    for z in reihe:
        if z['richtung'] == 'mittelbar':
            mit[z['gemeinde']][int(z['haushaltsjahr'])] += float(z['betrag_eur'])
            if z['sicherheit'] == 'niedrig':
                niedrig[z['gemeinde']] += float(z['betrag_eur'])
    for ge in sorted(mit, key=lambda g: -sum(mit[g].values())):
        w = mit[ge]
        su = sum(w.values())
        jew = f"{su / ew[ge] / len(jahre_alle):.0f}" if ge in ew else ''
        md.append(f"| {ge} | " + ' | '.join(eur(w.get(j, 0)) for j in jahre_alle) + f" | {eur(su)} | {jew} | {eur(niedrig[ge])} |")
    md += ['', '**Nach Kategorie, alle Gemeinden**', '',
           '| Kategorie | ' + ' | '.join(str(j) for j in jahre_alle) + ' |', '|---|' + '---:|' * len(jahre_alle)]
    for k in mk:
        md.append(f"| {k} | " + ' | '.join(eur(kat_summe[('mittelbar', k)].get(j)) for j in jahre_alle) + ' |')
    md += ['', '**Linie 5: Schlüssel und Ergebnis 2027 (Schätzung)**', '',
           'Methode: Der Landkreisanteil (2027 2,9 Mio. EUR, HH2027_T1 S. 71) wird nach der Zahl der Haltestellen im Kreisgebiet '
           'verteilt. Streckenkilometer je Gemeinde ließen sich aus dieser Umgebung nicht belegen (Kartendienste gesperrt); '
           'die Haltestellen stammen aus dem Streckenband der Wikipedia. Halle (Saale) ist kreisfrei und bleibt außen vor. '
           'Für 2028–2030 nennt der Plan keinen Landkreisanteil; dort gilt die Annahme Zahlung gesamt minus 500 TEUR '
           'Landesmittel wie 2026 und 2027.', '',
           '| Gemeinde | Haltestellen | Anteil | Landkreisanteil 2027 |', '|---|---:|---:|---:|']
    for r in hst_alle:
        a_ = int(r['anzahl']) / sum(int(x['anzahl']) for x in hst_alle)
        v27 = sum(float(z['betrag_eur']) for z in reihe if z['kategorie'] == 'mittelbar_linie5' and z['gemeinde'] == r['gemeinde']
                  and int(z['haushaltsjahr']) == 2027)
        md.append(f"| {r['gemeinde']} | {r['anzahl']} | {a_ * 100:.0f} % | {eur(v27)} |")
    md.append('')

    md += ['## 6. Ausreißer einzelner Jahre [Muster]', '',
           f'Regel: Ein Jahr weicht um mehr als {AUSREISSER_PROZ} % und mehr als {betrag(AUSREISSER_EUR)} vom Median der Reihe ab. '
           'Ein Ausreißer ist ein Hinweis, kein Urteil.', '',
           '| Ebene | Gemeinde | Kategorie | Posten | Jahr | Wertart | Betrag | Median | Abweichung |',
           '|---|---|---|---|---|---|---:|---:|---:|']
    for r in sorted(ausr, key=lambda x: (x['ebene'] != 'Gemeinde und Kategorie', -abs(x['betrag_eur'] - x['median_eur']))):
        md.append(f"| {r['ebene']} | {r['gemeinde']} | {r['kategorie']} | {r['posten'][:70]} | {r['haushaltsjahr']} | "
                  f"{r['wertart']} | {eur(r['betrag_eur'])} | {eur(r['median_eur'])} | "
                  f"{(str(r['abweichung_proz']) + ' %') if r['abweichung_proz'] != '' else 'neu'} |")
    md.append('')
    with open(os.path.join(HIER, 'TRANSFERS_TABELLEN.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md) + '\n')
    print(f"{len(zeilen)} Zeilen, Planjahre {planjahre}, Haushaltsjahre {jahre_alle}, {len(ausr)} Ausreißer")


if __name__ == '__main__':
    main()
