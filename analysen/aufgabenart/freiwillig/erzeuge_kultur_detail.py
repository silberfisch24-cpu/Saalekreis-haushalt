#!/usr/bin/env python3
"""T5 – Detailsuche Burg Querfurt und Amt für Kultur und Sport (05-2) im gesamten Plan HH 2027.

Sucht alle Mittel, die die Kultureinrichtungen betreffen, auch außerhalb der Fachprodukte:
  1. Anlagenzeilen (Anl. 2 Erhaltung, Anl. 3 Investitionen, Anl. 4 bewegliches Anlagevermögen) der Kulturprodukte
     und jede Anlagenzeile mit Ortsbezug Querfurt/Burg
  2. Verlagerung der allgemeinen Werterhaltung (Konten 521100/521101) von den Kulturprodukten in 11171
  3. Investitionen der Burg brutto: Auszahlungen, Fördermittel, Zuweisungen an/von der Stadt Querfurt
  4. Textstellen im Plan (alle Dokumente der Vorlage 2027) mit „Burg Querfurt“/„Burganlage“
  0. Mehrjährig: Zuschussbedarf der acht Produkte des Amts 2023–2030 und die Konten 521100/521101 ab 2023, Ist 2023 und
     Ansatz 2024 aus HH 2025 (db/haushalt_2025.sqlite, HH2025_T1), Ist 2024 und Ansatz 2025 aus HH 2026
     (db/haushalt_2026.sqlite, HH2026_T1). Aus HH 2025 nur Produkte und Konten (von P geprüft), keine Anlagenzeilen.

Ausgabe: KULTUR_DETAIL.md und kultur_fundstellen.csv im Ordner dieses Skripts.
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_kultur_detail.py [--db PFAD]
"""
import argparse
import csv
import os
import re
import sqlite3

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
PS = 'Vorlage'
KULTUR = ('25211', '25212', '25213', '26311', '26312', '26313', '28121', '42111')
JAHRE = list(range(2025, 2031))


def eur(v):
    return '–' if v is None else f"{v:,.0f}".replace(',', '.')


def art_der_zeile(sachkonto, bezeichnung, betrag):
    """Einordnung einer Investitionszeile als Auszahlung oder Einzahlung (nach Kontenrahmen LSA, Finanzrechnung)."""
    k = (sachkonto or '')
    b = (bezeichnung or '')
    if k.startswith('2312') or b.startswith('Zuweisungen an'):
        return 'Auszahlung: Zuweisung an Gemeinde'
    if k.startswith('23'):
        return 'Einzahlung: Fördermittel/Zuweisung'
    if betrag is not None and betrag < 0:
        return 'Einzahlung: Fördermittel/Zuweisung'
    return 'Auszahlung'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=os.path.join(ROOT, 'db', 'haushalt.sqlite'))
    ap.add_argument('--db-2026', default=os.path.join(ROOT, 'db', 'haushalt_2026.sqlite'))
    ap.add_argument('--db-2025', default=os.path.join(ROOT, 'db', 'haushalt_2025.sqlite'))
    a = ap.parse_args()
    c = sqlite3.connect(a.db)
    # Spalten: (Verbindung, Planjahr, Planstand, Jahr, Art, Kopf, Dokument)
    vor = []
    for pfad, pj, dok, spalten in ((a.db_2025, 2025, 'HH2025_T1', ((2023, 'Ergebnis', 'Erg. 2023'), (2024, 'Ansatz', 'Plan 2024'))),
                                   (a.db_2026, 2026, 'HH2026_T1', ((2024, 'Ergebnis', 'Erg. 2024'), (2025, 'Ansatz', 'Plan 2025')))):
        if os.path.exists(pfad):
            cx = sqlite3.connect(pfad)
            vor += [(cx, pj, 'Beschluss', j, ar, kopf, dok) for j, ar, kopf in spalten]
    neu = [(c, 2027, PS, j, ar, kopf, 'HH2027_T1') for j, ar, kopf in
           ((2025, 'Ergebnis', 'Erg. 2025'), (2026, 'Ansatz', 'Plan 2026'), (2027, 'Ansatz', 'Plan 2027'),
            (2030, 'Finanzplanung', 'FiPla 2030'))]

    def wert_mj(sp, produkt, sachkonto=None):
        cx, pj, ps, j, ar, _, dok = sp
        q = ("SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE planjahr=? AND planstand=? AND plan='Ergebnisplan' "
             "AND jahr=? AND art=? AND produkt_nr=? AND ")
        par = [pj, ps, j, ar, produkt]
        if sachkonto:
            q += "ebene='konto' AND sachkonto=?"
            par.append(sachkonto)
        else:
            q += "ebene='produkt' AND zeile_nr=25"
        b, se = cx.execute(q, par).fetchone()
        if b is None:
            return None, None
        return (b if sachkonto else -b), se

    def werte_zeile(zid):
        r = dict(c.execute("SELECT jahr, SUM(betrag_eur) FROM wert WHERE anlage_zeile_id=? AND planstand=? "
                           "GROUP BY jahr", (zid, PS)).fetchall())
        return r

    md = ['# Burg Querfurt und Amt für Kultur und Sport – Mittel im gesamten Plan (HH 2027)', '',
          '> Automatisch erzeugt aus `db/haushalt.sqlite` (Planstand „Vorlage“). Beleg `HH2027_T1`, Seite in Klammern. '
          'Fakt ohne Zusatz, eigene Rechnung [R]. Keine Bewertung. Abschnitt 0 und die Spalten 2023/2024 in Abschnitt 2 '
          'zusätzlich aus HH 2025 (`HH2025_T1`) und HH 2026 (`HH2026_T1`), beide Planstand „Beschluss“.', '']

    # ---------- 0. Mehrjährig: Zuschussbedarf der Produkte des Amts ----------
    namen = dict(c.execute("SELECT produkt_nr, bezeichnung FROM produkt WHERE produkt_nr IN (%s)" % ','.join('?' * len(KULTUR)),
                           KULTUR).fetchall())
    sp_alle = vor + neu
    md += ['## 0. Zuschussbedarf der Produkte des Amts 05-2, 2023 bis 2030 [R]', '',
           'Zuschussbedarf = negatives Ergebnis Zeile 25 des Teilergebnisplans. Seiten: HH 2025 / HH 2026 / HH 2027.', '',
           '| Produkt | ' + ' | '.join(sp[5] for sp in sp_alle) + ' | S. |', '|---|' + '---:|' * len(sp_alle) + '---|']
    summen = [0.0] * len(sp_alle)
    for p in KULTUR:
        vals = [wert_mj(sp, p) for sp in sp_alle]
        for i, (b, _) in enumerate(vals):
            summen[i] += b or 0
        seiten = ' / '.join(str(next((se for (b, se), sp in zip(vals, sp_alle) if sp[6] == d and se), '–'))
                            for d in ('HH2025_T1', 'HH2026_T1', 'HH2027_T1'))
        md.append(f"| {p} {(namen.get(p) or '')[:45]} | " + ' | '.join(eur(b) if b is not None else '–' for b, _ in vals)
                  + f" | {seiten} |")
    md.append('| **Summe** | ' + ' | '.join(f"**{eur(x)}**" for x in summen) + ' | |')
    md.append('')
    k = {sp[5]: x for sp, x in zip(sp_alle, summen)}
    if 'Erg. 2023' in k:
        md += [f"- [R] Ist: {eur(k['Erg. 2023'])} EUR (2023), {eur(k['Erg. 2024'])} EUR (2024), {eur(k['Erg. 2025'])} EUR "
               f"(2025); Plan 2027 {eur(k['Plan 2027'])} EUR. Plan-Ist: Ansatz 2024 {eur(k['Plan 2024'])} EUR gegen Ist "
               f"{eur(k['Erg. 2024'])} EUR ({(k['Erg. 2024'] - k['Plan 2024']) / k['Plan 2024'] * 100:+.0f} %), Ansatz 2025 "
               f"{eur(k['Plan 2025'])} EUR gegen Ist {eur(k['Erg. 2025'])} EUR "
               f"({(k['Erg. 2025'] - k['Plan 2025']) / k['Plan 2025'] * 100:+.0f} %).", '']

    # ---------- 1. Anlagenzeilen ----------
    q = """SELECT zeile_id, anlage, produkt_nr, sachkonto, massnahme_nr, kontext, bezeichnung, bemerkung, seite
           FROM anlage_zeile WHERE dokument_id='HH2027_T1' AND zeilentyp = 'Detail'
           AND anlage IN ('Anl2_Erhaltung','Anl3_Investitionen','Anl4_BeweglichesAV')
           AND (produkt_nr IN (%s) OR bezeichnung LIKE '%%Querfurt%%' OR bemerkung LIKE '%%Querfurt%%'
                OR kontext LIKE '%%Querfurt%%' OR bemerkung LIKE '%%Burg Querfurt%%' OR massnahme_nr='06.0068')
           AND bezeichnung NOT LIKE '%%gesamt'
           ORDER BY anlage, seite, zeile_id""" % ','.join('?' * len(KULTUR))
    zeilen = c.execute(q, KULTUR).fetchall()
    fund = []
    md += ['## 1. Anlagenzeilen mit Bezug zu Kultur oder Querfurt', '',
           '| Anlage | Produkt | Maßnahme | Bezeichnung | Ort/Kontext | Art | 2026 | 2027 | 2028 | 2029 | 2030 | S. | im Fachprodukt? |',
           '|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|']
    for zid, an, pr, k, m, ktx, bez, bem, s in zeilen:
        w = werte_zeile(zid)
        if not any(w.get(j) for j in JAHRE):
            continue
        text = ' '.join(x for x in (bez, bem) if x)
        art = art_der_zeile(k, bez, w.get(2027) or w.get(2028))
        im_fach = 'ja' if pr in KULTUR else 'nein'
        fund.append({'quelle': an, 'produkt_nr': pr or '', 'massnahme_nr': m or '', 'sachkonto': k or '',
                     'text': text, 'kontext': ktx or '', 'art': art, 'im_fachprodukt': im_fach,
                     **{f'w_{j}': w.get(j, '') for j in JAHRE}, 'dokument_id': 'HH2027_T1', 'seite': s})
        md.append(f"| {an.split('_')[0]} | {pr or '–'} | {m or '–'} | {text[:110]} | {(ktx or '')[:35]} | {art} | "
                  + ' | '.join(eur(abs(w[j]) if j in w else None) for j in range(2026, 2031))
                  + f" | {s} | {im_fach} |")
    md.append('')

    # ---------- 2. Verlagerung Werterhaltung ----------
    md += ['## 2. Allgemeine Werterhaltung und Wartung: Verlagerung nach 11171', '',
           'Konten 521100 (allgemeine Werterhaltung) und 521101 (Wartung baulicher Anlagen), Teilergebnispläne; '
           'Seiten HH 2025 / HH 2026 / HH 2027:', '',
           '| Konto | Produkt | Erg. 2023 | Erg. 2024 | Erg. 2025 | Plan 2026 | Plan 2027 | FiPla 2028 | S. |',
           '|---|---|---:|---:|---:|---:|---:|---:|---|']
    sp_ist = [sp for sp in vor if sp[4] == 'Ergebnis']
    summe = {}
    for k in ('521100', '521101'):
        for p in ('11171', '25211', '25212', '25213', '26311', '26312', '26313'):
            r = dict(c.execute("SELECT jahr, betrag_eur FROM wert WHERE planstand=? AND ebene='konto' AND plan='Ergebnisplan' "
                               "AND sachkonto=? AND produkt_nr=? AND jahr BETWEEN 2025 AND 2028", (PS, k, p)).fetchall())
            if not any(r.values()):
                continue
            s = c.execute("SELECT MIN(seite) FROM wert WHERE planstand=? AND ebene='konto' AND plan='Ergebnisplan' "
                          "AND sachkonto=? AND produkt_nr=?", (PS, k, p)).fetchone()[0]
            alt = [wert_mj(sp, p, k) for sp in sp_ist]
            md.append(f"| {k} | {p} | " + ' | '.join(eur(v) if v is not None else '–' for v, _ in alt) + ' | ' +
                      ' | '.join(eur(r.get(j, 0)) for j in range(2025, 2029)) + ' | ' +
                      ' / '.join(str(se or '–') for _, se in alt) + f" / {s} |")
            for j in range(2025, 2029):
                summe[(k, p != '11171', j)] = summe.get((k, p != '11171', j), 0) + (r.get(j) or 0)
    md.append('')
    for k in ('521100', '521101'):
        kul = [summe.get((k, True, j), 0) for j in range(2025, 2029)]
        imm = [summe.get((k, False, j), 0) for j in range(2025, 2029)]
        md.append(f"- [R] {k}: Kulturprodukte zusammen {eur(kul[1])} EUR (2026) und {eur(kul[2])} EUR (2027); "
                  f"11171 Immobilienmanagement {eur(imm[1])} EUR (2026) und {eur(imm[2])} EUR (2027); "
                  f"Summe beider {eur(kul[1] + imm[1])} EUR (2026) und {eur(kul[2] + imm[2])} EUR (2027).")
    md += ['', 'Anl. 2 führt 11171 als „Verwaltungsgebäude / Kultureinichtungen“ und weist für 2026 bereits 680,7 TEUR '
           'allgemeine Werterhaltung aus (S. 97), also den Betrag von 11171 einschließlich der Kulturprodukte. '
           'Querbudget 99-4 „Hochbau Werterhaltung (VWG & Kultur)“ umfasst 11171, 25211, 25212, 25213, 26312 (S. 15, 42).', '']

    # ---------- 3. Burg Querfurt brutto ----------
    burg = [f for f in fund if f['produkt_nr'] == '25212' or f['massnahme_nr'] == '06.0068']
    md += ['## 3. Burg Querfurt (25212): Investitionen brutto [R]', '',
           '| Art | ' + ' | '.join(str(j) for j in range(2026, 2031)) + ' |', '|---|' + '---:|' * 5]
    agg = {}
    for f in burg:
        if f['quelle'] == 'Anl2_Erhaltung':
            continue
        for j in range(2026, 2031):
            v = f[f'w_{j}']
            if v == '':
                continue
            agg[(f['art'], j)] = agg.get((f['art'], j), 0) + abs(v)
    arten = sorted({k[0] for k in agg})
    for art in arten:
        md.append(f"| {art} | " + ' | '.join(eur(agg.get((art, j), 0)) for j in range(2026, 2031)) + ' |')
    aus = [sum(agg.get((x, j), 0) for x in arten if x.startswith('Auszahlung')) for j in range(2026, 2031)]
    ein = [sum(agg.get((x, j), 0) for x in arten if x.startswith('Einzahlung')) for j in range(2026, 2031)]
    md.append('| **Auszahlungen gesamt** | ' + ' | '.join(eur(v) for v in aus) + ' |')
    md.append('| **Einzahlungen gesamt** | ' + ' | '.join(eur(v) for v in ein) + ' |')
    md.append('| **Eigenanteil Landkreis** | ' + ' | '.join(eur(x - y) for x, y in zip(aus, ein)) + ' |')
    md += ['', f"- [R] Auszahlungen 2026–2030 zusammen {eur(sum(aus))} EUR, Einzahlungen {eur(sum(ein))} EUR, "
           f"Eigenanteil {eur(sum(aus) - sum(ein))} EUR. Quelle Anl. 3 (S. 108–109) und Anl. 4 (S. 114).", '']

    # ---------- 4. Textstellen ----------
    md += ['## 4. Textstellen mit „Burg Querfurt“ oder „Burganlage“ außerhalb der Produktseiten 25212', '']
    for d, s, t in c.execute("SELECT dokument_id, seite, text FROM seite WHERE dokument_id LIKE 'HH2027%' AND "
                             "(text LIKE '%Burg Querfurt%' OR text LIKE '%Burganlage%') ORDER BY dokument_id, seite"):
        if d == 'HH2027_T1' and 501 <= s <= 504:
            continue
        for m in re.finditer(r'Burg Querfurt|Burganlage', t):
            aus_t = re.sub(r'\s+', ' ', t[max(0, m.start() - 160):m.end() + 200])
            md.append(f"- {d} S. {s}: „…{aus_t}…“")
            fund.append({'quelle': 'Text', 'produkt_nr': '', 'massnahme_nr': '', 'sachkonto': '', 'text': aus_t,
                         'kontext': '', 'art': 'Textstelle', 'im_fachprodukt': 'nein',
                         **{f'w_{j}': '' for j in JAHRE}, 'dokument_id': d, 'seite': s})
            break
    md.append('')

    with open(os.path.join(HIER, 'KULTUR_DETAIL.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md) + '\n')
    felder = ['quelle', 'produkt_nr', 'massnahme_nr', 'sachkonto', 'text', 'kontext', 'art', 'im_fachprodukt'] + \
             [f'w_{j}' for j in JAHRE] + ['dokument_id', 'seite']
    with open(os.path.join(HIER, 'kultur_fundstellen.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(fund)
    print(f"{len(fund)} Fundstellen, KULTUR_DETAIL.md geschrieben")


if __name__ == '__main__':
    main()
