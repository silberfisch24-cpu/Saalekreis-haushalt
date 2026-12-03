#!/usr/bin/env python3
"""T5 – Steckbriefe freiwillige Leistungen und vergleichbare Zuwendungen, HH 2027.

Liest die Objektliste `objekte.csv` (Produkte oder einzelne Sachkonten) und erzeugt je Objekt einen Steckbrief
mit Fakten aus der DB – jede Zahl mit dokument_id und Seite:
  STECKBRIEFE.md        alle Steckbriefe, gruppiert, von oben nach unten
  kennzahlen.csv        eine Zeile je Objekt (Zuschussbedarf 2025–2030, Erträge, Personal, Investitionen, VE)

Keine Bewertung: Auffälligkeiten sind rechnerisch (E-011-Schwelle, Kostendeckung, Sprünge) und als solche benannt.
Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_steckbriefe.py [--db db/haushalt.sqlite]
"""
import argparse
import csv
import os
import re
import sqlite3
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
PJ, PS, DOK = 2027, 'Vorlage', 'HH2027_T1'
JAHRE = [(2025, 'Ergebnis'), (2026, 'Ansatz'), (2027, 'Ansatz'), (2028, 'Finanzplanung'), (2029, 'Finanzplanung'),
         (2030, 'Finanzplanung')]
KOPF = ['Erg. 2025', 'Plan 2026', 'Plan 2027', 'FiPla 2028', 'FiPla 2029', 'FiPla 2030']
ZEILEN = [(9, 'Ordentliche Erträge', 1), (10, 'Personalaufwendungen', 1), (11, 'Versorgungsaufwendungen', 1),
          (12, 'Sach- und Dienstleistungen', 1), (13, 'Transferaufwendungen', 1), (14, 'Sonstige ord. Aufwendungen', 1),
          (16, 'Abschreibungen', 1), (17, 'Ordentliche Aufwendungen', 1), (23, 'Erträge interne Leistungen', 1),
          (24, 'Aufwendungen interne Leistungen', 1), (25, 'Ergebnis (− = Zuschussbedarf)', 1)]


def eur(x):
    if x is None:
        return '–'
    return f"{x:,.0f}".replace(',', '.')


def proz(a, b):
    return f"{(b - a) / abs(a) * 100:+.1f} %" if a else ('neu' if b else '–')


def betrag(x):
    """Zahlenformat nach Mustervorlage T8: ab 1 Mio. „6,9 Mio. EUR“, darunter ganze TEUR, unter 1 TEUR in EUR."""
    if x is None:
        return '–'
    a = abs(x)
    if a >= 995000:
        return f"{x / 1e6:.1f}".replace('.', ',') + ' Mio. EUR'
    if a >= 1000:
        return f"{x / 1000:,.0f}".replace(',', '.') + ' TEUR'
    return f"{x:,.0f}".replace(',', '.') + ' EUR'


def diff_text(a, b):
    """„(+318 TEUR, +38 %)“"""
    d = (b or 0) - (a or 0)
    vz = '+' if d > 0 else '−' if d < 0 else '±'
    t = f"{vz}{betrag(abs(d))}"
    if a:
        t += f", {vz}{abs(d / abs(a) * 100):.0f} %"
    return f"({t})"


def satz_konto(sk, e):
    return f"{e['pos'].strip()} (Konto {sk}, S. {e['s']})"


def relevant(a, b, sabs=50000, sp=5.0, sall=250000):
    d = (b or 0) - (a or 0)
    p = abs(d / a * 100) if a else 100.0
    return abs(d) >= sall or (abs(d) >= sabs and p >= sp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=os.path.join(ROOT, 'db', 'haushalt.sqlite'))
    a = ap.parse_args()
    c = sqlite3.connect(a.db)
    c.row_factory = sqlite3.Row
    objekte = list(csv.DictReader(open(os.path.join(HIER, 'objekte.csv'), encoding='utf-8'), delimiter=';'))
    katalog = {r['produkt_nr']: r for r in csv.DictReader(
        open(os.path.join(HIER, '..', 'katalog_produkte.csv'), encoding='utf-8'), delimiter=';')}
    orte = {r['produkt_nr']: r for r in csv.DictReader(
        open(os.path.join(HIER, '..', 'orte_produkte.csv'), encoding='utf-8'), delimiter=';')}

    prod = {r['produkt_nr']: dict(r) for r in c.execute(
        "SELECT * FROM produkt WHERE haushaltsjahr=?", (PJ,))}
    texte = defaultdict(dict)
    for r in c.execute("SELECT b.schluessel, t.titel, t.text, t.seite_von FROM textabschnitt t JOIN textabschnitt_bezug b "
                       "USING(abschnitt_id) WHERE b.ebene='produkt'"):
        texte[r['schluessel']][r['titel']] = (' '.join(r['text'].split()), r['seite_von'])
    aemter = defaultdict(list)
    for r in c.execute("SELECT bp.produkt_nr, b.budget_kz, b.bezeichnung FROM budget_produkt bp JOIN budget b ON "
                       "b.budget_kz=bp.budget_kz AND b.haushaltsjahr=bp.haushaltsjahr AND b.art='Berechtigungsbudget' "
                       "WHERE bp.haushaltsjahr=?", (PJ,)):
        aemter[r['produkt_nr']].append(f"{r['budget_kz']} {r['bezeichnung']}")

    def produktwerte(p):
        w = {}
        for r in c.execute("SELECT zeile_nr, jahr, art, betrag_eur, seite FROM wert WHERE planjahr=? AND planstand=? AND "
                           "plan='Ergebnisplan' AND ebene='produkt' AND produkt_nr=?", (PJ, PS, p)):
            w[(r['zeile_nr'], r['jahr'], r['art'])] = (r['betrag_eur'], r['seite'])
        return w

    def kontowerte(p, sk=None):
        q = ("SELECT sachkonto, position, zeile_nr, jahr, art, SUM(betrag_eur) b, MIN(seite) s FROM wert WHERE planjahr=? "
             "AND planstand=? AND plan='Ergebnisplan' AND ebene='konto' AND produkt_nr=?")
        par = [PJ, PS, p]
        if sk:
            q += " AND sachkonto=?"
            par.append(sk)
        q += " GROUP BY sachkonto, zeile_nr, jahr, art"
        k = defaultdict(lambda: {'pos': '', 'z': None, 'w': {}, 's': None})
        for r in c.execute(q, par):
            e = k[r['sachkonto']]
            e['pos'], e['z'], e['s'] = r['position'], r['zeile_nr'], e['s'] or r['s']
            e['w'][(r['jahr'], r['art'])] = r['b']
        return k

    def fundstellen(begriffe, maxn=4):
        """Vorbericht/Anlagen (S. 1–283) und Produktteil: Seiten, auf denen ein Suchbegriff vorkommt."""
        tr = []
        for b in [x for x in begriffe.split('|') if x]:
            for r in c.execute("SELECT seite, text FROM seite WHERE dokument_id=? AND verfahren='pdfplumber' AND text LIKE ? "
                               "ORDER BY seite", (DOK, f'%{b}%')):
                t = ' '.join(r['text'].split())
                i = t.lower().find(b.lower())
                tr.append((r['seite'], t[max(0, i - 120): i + 280]))
        seen, out = set(), []
        for s, t in sorted(tr):
            if s not in seen:
                seen.add(s)
                out.append((s, t))
        return out[:maxn], sorted(seen)

    def investitionen(p):
        inv = defaultdict(lambda: defaultdict(float))
        txt, seiten = {}, defaultdict(set)
        # Detailzeilen der Anl. 3/4; Produktnummer aus der Anlagenzeile, wenn die Wertzeile keine hat
        # (Folgezeilen in Anl. 4, Fördermittelzeilen). Summen- und nachrichtliche Zeilen bleiben außen vor.
        for r in c.execute("SELECT w.massnahme_nr, w.sachkonto, w.jahr, w.betrag_eur, w.seite, "
                           "COALESCE(w.position, a.bezeichnung) position FROM wert w "
                           "JOIN anlage_zeile a ON a.zeile_id = w.anlage_zeile_id WHERE w.planjahr=? "
                           "AND w.planstand=? AND w.plan='Investition' AND a.zeilentyp='Detail' "
                           "AND COALESCE(w.produkt_nr, a.produkt_nr)=?", (PJ, PS, p)):
            m = r['massnahme_nr'] or 'ohne Maßnahme'
            # Einzahlung: Zuweisungen/Zuschüsse für Investitionen (Sonderposten 23x); 231… sind dagegen
            # geleistete Investitionszuweisungen des Landkreises (z. B. Eigenanteil an die Stadt Querfurt) = Auszahlung
            sk = r['sachkonto'] or ''
            vz = -1 if (sk.startswith('2') and not sk.startswith('231')) else 1
            inv[m][r['jahr']] += vz * abs(r['betrag_eur'])
            txt.setdefault(m, r['position'])
            seiten[m].add(r['seite'])
        ve = {r['massnahme_nr']: (r['b'], r['s']) for r in c.execute(
            "SELECT massnahme_nr, SUM(betrag_eur) b, MIN(seite) s FROM wert WHERE planjahr=? AND planstand=? AND plan='VE' "
            "AND ebene='massnahme' AND produkt_nr=? AND art='Ansatz' GROUP BY massnahme_nr", (PJ, PS, p))}
        erh = [(r['massnahme_nr'], r['position'], r['j'], r['s']) for r in c.execute(
            "SELECT massnahme_nr, MIN(position) position, group_concat(jahr||':'||CAST(betrag_eur AS INT), ' ') j, MIN(seite) s "
            "FROM wert WHERE planjahr=? AND planstand=? AND plan='Erhaltung' AND ebene='massnahme' AND produkt_nr=? "
            "GROUP BY massnahme_nr", (PJ, PS, p))]
        return inv, txt, seiten, ve, erh

    def stellen(p):
        return {(r['jahr'], r['art']): r['n'] for r in c.execute(
            "SELECT jahr, art, ROUND(SUM(stellen),3) n FROM v_stellen_produkt WHERE planjahr=? AND produkt_nr=? "
            "GROUP BY jahr, art", (PJ, p))}

    def kennzahlen(p):
        k = defaultdict(dict)
        for r in c.execute("SELECT kennzahl, jahr, wert, einheit, seite FROM kennzahl WHERE planjahr=? AND produkt_nr=? "
                           "ORDER BY kennzahl, jahr", (PJ, p)):
            k[(r['kennzahl'], r['einheit'] or '', r['seite'])][r['jahr']] = r['wert']
        return k

    def anl1(p):
        return [dict(r) for r in c.execute(
            "SELECT a.zeile_id, a.seite, a.bezeichnung, a.bemerkung, "
            "(SELECT SUM(betrag_eur) FROM wert w WHERE w.anlage_zeile_id=a.zeile_id AND w.jahr=2025) e25, "
            "(SELECT SUM(betrag_eur) FROM wert w WHERE w.anlage_zeile_id=a.zeile_id AND w.jahr=2026) a26, "
            "(SELECT SUM(betrag_eur) FROM wert w WHERE w.anlage_zeile_id=a.zeile_id AND w.jahr=2027) a27 "
            "FROM anlage_zeile a WHERE a.anlage='Anl1_Zuschuesse' AND a.produkt_nr=? ORDER BY a.zeile_id", (p,))]

    def lade(name):
        pfad = os.path.join(HIER, name)
        d = defaultdict(list)
        if os.path.exists(pfad):
            for r in csv.DictReader(open(pfad, encoding='utf-8'), delimiter='|'):
                d[r['schluessel']].append(r)
        return d
    faktencheck = lade('faktencheck.csv')
    zusatz = lade('analyse_zusatz.csv')

    def analyse_absatz(typ, zb, kw_obj, seite, schluessel):
        """Analysetext nach Mustervorlage T8: Kernaussage, Treiber, Gegenbewegung, Finanzplanung, Auffälligkeit."""
        alt, neu, fp = zb[1], zb[2], zb[5]
        wort = 'Der Zuschussbedarf' if typ == 'produkt' else 'Der Betrag'
        saetze = []
        if alt is None or neu is None:
            return ''
        d = neu - alt
        if abs(d) < 1000 or (alt and abs(d / alt) < 0.005):
            saetze.append(f"{wort} bleibt 2027 mit {betrag(neu)} nahezu unverändert (S. {seite}).")
        else:
            saetze.append(f"{wort} {'steigt' if d > 0 else 'sinkt'} 2027 um {betrag(abs(d))} auf {betrag(neu)} "
                          f"(Vorjahr {betrag(alt)}, {'+' if d > 0 else '−'}{abs(d / alt * 100) if alt else 0:.0f} %; S. {seite}).")
        # Wirkung je Konto auf den Zuschussbedarf: Aufwand +, Ertrag −
        wirk = []
        for sk, (e, vz) in kw_obj.items():
            w26, w27 = e['w'].get((2026, 'Ansatz')) or 0, e['w'].get((2027, 'Ansatz')) or 0
            ertrag = (e['z'] or 99) <= 8 or e['z'] == 23
            eff = (w27 - w26) * (-1 if ertrag else 1) * (1 if vz > 0 else -1)
            if abs(eff) >= 1000:
                wirk.append((eff, sk, e, ertrag, w26, w27))
        if abs(d) >= 1000 and len(kw_obj) > 1:
            gleich = sorted([x for x in wirk if x[0] * d > 0], key=lambda x: -abs(x[0]))[:2]
            gegen = sorted([x for x in wirk if x[0] * d < 0 and relevant(x[4], x[5])], key=lambda x: -abs(x[0]))[:1]
            if gleich:
                teile = [f"{e['pos'].strip()} ({'Ertrag ' if er else ''}{'+' if w27 > w26 else '−'}{betrag(abs(w27 - w26))}, "
                         f"Konto {sk}, S. {e['s']})" for _, sk, e, er, w26, w27 in gleich]
                saetze.append(f"Den {'Anstieg' if d > 0 else 'Rückgang'} tragen vor allem {' und '.join(teile)}.")
            if gegen:
                _, sk, e, er, w26, w27 = gegen[0]
                saetze.append(f"Gegenläufig entwickelt sich {e['pos'].strip()} ({'Ertrag ' if er else ''}"
                              f"{'+' if w27 > w26 else '−'}{betrag(abs(w27 - w26))}, Konto {sk}, S. {e['s']}).")
        if fp is not None and neu:
            if abs(fp - neu) / abs(neu) >= 0.05:
                saetze.append(f"Bis 2030 {'steigt' if fp > neu else 'sinkt'} {wort[0].lower() + wort[1:]} laut Finanzplanung "
                              f"auf {betrag(fp)} ({'+' if fp > neu else '−'}{abs(fp - neu) / abs(neu) * 100:.0f} %).")
            else:
                saetze.append(f"Bis 2030 bleibt {wort[0].lower() + wort[1:]} laut Finanzplanung bei rund {betrag(fp)}.")
        for z in zusatz.get(schluessel, []):
            saetze.append(z['satz'])
        return ' '.join(saetze) + '\n'

    md = ['# Steckbriefe: freiwillige Leistungen und vergleichbare Zuwendungen – HH 2027', '',
          '> Automatisch erzeugt aus `db/haushalt.sqlite` (Planstand „Vorlage“, BV 062/2026). Beträge in EUR. '
          'Beleg: `HH2027_T1`, Seite in Klammern. Einstufung aus `analysen/aufgabenart/katalog_produkte.csv`. '
          '**Keine Bewertung** – „Auffälligkeiten“ sind rechnerische Hinweise (Schwelle E-011: 50 TEUR und 5 % '
          'oder ab 250 TEUR).', '']
    kz_rows = []
    gruppe_alt = None
    produkt_objekte = {o['schluessel'] for o in objekte if o['typ'] == 'produkt'}
    for o in objekte:
        if o['gruppe'] != gruppe_alt:
            md += [f"## {o['gruppe']}", '']
            gruppe_alt = o['gruppe']
        nr, typ, titel = o['nr'], o['typ'], o['titel']
        md += [f"### {nr}. {titel}", '']
        auff = []
        row = {'nr': nr, 'gruppe': o['gruppe'], 'titel': titel, 'typ': typ, 'schluessel': o['schluessel'],
               'in_summe': 'ja', 'teil_von': '', 'dokument_id': DOK}
        if typ == 'konto':
            # Konto-Objekt, dessen Produkt selbst als Objekt gelistet ist: nicht doppelt summieren
            p_obj = o['schluessel'].lstrip('-').split('.')[0]
            if p_obj in produkt_objekte:
                row['in_summe'], row['teil_von'] = 'nein', p_obj
        if typ == 'produkt':
            p = o['schluessel']
            pr = prod[p]
            k = katalog.get(p, {})
            t = texte.get(p, {})
            w = produktwerte(p)
            seite_tep = w.get((25, 2027, 'Ansatz'), (None, None))[1]
            md += [f"- **Produkt** {p} {pr['bezeichnung']} · Teilhaushalt {pr['budget_kz']} · Amt: "
                   f"{'; '.join(aemter.get(p, [])) or '–'} · Ort: {orte.get(p, {}).get('gemeinde', 'kreisweit/offen')}",
                   f"- **Einstufung T5:** {k.get('kategorie')} / {k.get('spielraum')} – {k.get('rechtsgrundlage')} "
                   f"(Sicherheit {k.get('sicherheit')})",
                   f"- **Angabe Verwaltung (Fakt):** {' '.join((pr['rechtsbindungsgrad'] or '–').split())[:300]} "
                   f"({pr['seite_von']}); Auftragsgrundlage: {t.get('Auftragsgrundlage', ('–', ''))[0][:300]}"]
            if o['hinweis']:
                md.append(f"- **Hinweis:** {o['hinweis']}")
            for tt in ('Produktbeschreibung', 'Ziele'):
                if tt in t:
                    md.append(f"- **{tt}** ({t[tt][1]}): {t[tt][0][:600]}{'…' if len(t[tt][0]) > 600 else ''}")
            md.append('')
            pos_analyse = len(md)
            md += [f"**Teilergebnisplan** ({seite_tep})", '', '| Zeile | ' + ' | '.join(KOPF) + ' |',
                   '|---|' + '---:|' * 6]
            for zn, name, _ in ZEILEN:
                vals = [w.get((zn, j, ar), (None,))[0] for j, ar in JAHRE]
                if any(v for v in vals):
                    md.append(f"| {name} | " + ' | '.join(eur(v) for v in vals) + ' |')
            zb = [(-w[(25, j, ar)][0] if (25, j, ar) in w else None) for j, ar in JAHRE]
            ertr = w.get((9, 2027, 'Ansatz'), (0,))[0]
            aufw = w.get((17, 2027, 'Ansatz'), (0,))[0]
            pers = sum(w.get((z, 2027, 'Ansatz'), (0,))[0] for z in (10, 11))
            if aufw:
                deck = ertr / aufw * 100
                row['kostendeckung_2027_proz'] = round(deck, 1)
                md += ['', f"Kostendeckung 2027 (Erträge/Aufwendungen): {deck:.1f} %; Personalanteil an den "
                           f"Aufwendungen: {pers / aufw * 100:.1f} %."]
            # Konten mit Bewegung
            kw = kontowerte(p)
            kw_obj, seite_obj = {sk: (e, 1) for sk, e in kw.items()}, seite_tep
            md += ['', '**Sachkonten** (nur Konten mit Wert ≠ 0; E = Ertrag)', '',
                   '| Konto | Bezeichnung | ' + ' | '.join(KOPF) + ' | Veränderung 2026 zu 2027 |', '|---|---|' + '---:|' * 7]
            for sk, e in sorted(kw.items(), key=lambda x: (x[1]['z'] or 0, x[0])):
                vals = [e['w'].get(ja) for ja in JAHRE]
                if not any(vals):
                    continue
                d = (vals[2] or 0) - (vals[1] or 0)
                flag = ' ⚑' if relevant(vals[1], vals[2]) else ''
                if flag:
                    auff.append(f"Konto {sk} {e['pos'].strip()[:50]} {'steigt' if (vals[2] or 0) > (vals[1] or 0) else 'sinkt'} von "
                                f"{betrag(vals[1] or 0)} auf {betrag(vals[2] or 0)} {diff_text(vals[1] or 0, vals[2] or 0)} (S. {e['s']}).")
                md.append(f"| {sk}{' E' if (e['z'] or 99) <= 8 or e['z'] == 23 else ''} | {e['pos'][:55]} | "
                          + ' | '.join(eur(v) for v in vals) + f" | {eur(d)}{flag} |")
            # Personal
            st = stellen(p)
            md += ['', f"**Personal:** Personaleinsatz lt. Produktblatt {pr['personaleinsatz_vbe'] or '–'} VbE "
                       f"({pr['seite_von']}); Teilstellenplan Soll 2026 {st.get((2026, 'Soll'), '–')}, Soll 2027 "
                       f"{st.get((2027, 'Soll'), '–')}, Ist 30.06.2026 {st.get((2026, 'Ist-Besetzung'), '–')}."]
            row.update({'vbe': pr['personaleinsatz_vbe'], 'stellen_soll_2026': st.get((2026, 'Soll')),
                        'stellen_soll_2027': st.get((2027, 'Soll')), 'personal_2027': pers,
                        'ertraege_2027': ertr, 'aufwendungen_2027': aufw, 'seite': seite_tep})
            # Investitionen / VE / Erhaltung
            inv, itxt, iseiten, ve, erh = investitionen(p)
            if inv:
                md += ['', '**Investitionen (Anl. 3 und 4, Saldo Auszahlungen − Einzahlungen)**', '',
                       '| Maßnahme | Druck | 2026 | 2027 | 2028 | 2029 | 2030 | VE 2027 | Seite |', '|---|---|' + '---:|' * 6 + '---|']
                for m in sorted(inv):
                    v = inv[m]
                    md.append(f"| {m} | {itxt[m][:60]} | " + ' | '.join(eur(v.get(j)) for j in range(2026, 2031))
                              + f" | {eur(ve.get(m, (None,))[0])} | {','.join(map(str, sorted(iseiten[m])))} |")
                row['invest_saldo_2027'] = sum(v.get(2027, 0) for v in inv.values())
                row['invest_saldo_2026_2030'] = sum(sum(v.values()) for v in inv.values())
                row['ve_2027'] = sum(x[0] for x in ve.values())
            if erh:
                md += ['', '**Erhaltungsmaßnahmen (Anl. 2)**', '']
                for m, pos, j, s in erh:
                    md.append(f"- {m}: {pos[:90]} – {j} ({s})")
            # Anl. 1
            z = anl1(p)
            if z:
                md += ['', '**Zuschüsse laut Anl. 1** (freiwillige Aufgaben)', '', '| Position | Erg. 2025 | Plan 2026 | Plan 2027 | Seite |',
                       '|---|---:|---:|---:|---|']
                for r in z:
                    bem = f" – {r['bemerkung'][:120]}" if r['bemerkung'] else ''
                    md.append(f"| {r['bezeichnung'][:70]}{bem} | {eur(r['e25'])} | {eur(r['a26'])} | {eur(r['a27'])} | {r['seite']} |")
            # Kennzahlen
            kz = kennzahlen(p)
            if kz:
                md += ['', '**Kennzahlen Produktblatt**', '']
                for (name, einh, s), v in kz.items():
                    md.append(f"- {name} ({einh}, S. {s}): " + ', '.join(f"{j}: {eur(x) if abs(x) >= 100 else x}" for j, x in sorted(v.items())))
                    if 2027 in v and v[2027] and zb[2] and einh.lower().startswith(('anzahl', 'schül', 'besuch', 'teiln')):
                        auff.append(f"[R] Zuschussbedarf 2027 je „{name}“ (Plan {eur(v[2027])}, S. {s}): {eur(zb[2] / v[2027])} EUR.")
            if zb[1] is not None and zb[2] is not None and relevant(zb[1], zb[2]):
                auff.insert(0, f"Der Zuschussbedarf ändert sich 2027 über der Schwelle E-011: von {betrag(zb[1])} auf {betrag(zb[2])} "
                                 f"{diff_text(zb[1], zb[2])}.")
            if zb[2] is not None and zb[5] is not None and zb[2] and abs(zb[5] - zb[2]) / abs(zb[2]) >= 0.1:
                auff.append(f"Bis 2030 {'steigt' if zb[5] > zb[2] else 'sinkt'} der Zuschussbedarf laut Finanzplanung von "
                            f"{betrag(zb[2])} auf {betrag(zb[5])} {diff_text(zb[2], zb[5])}.")
        else:  # konto-Objekt(e)
            teile = [x.strip() for x in o['schluessel'].split(',')]
            summe = defaultdict(float)
            zeilen = []
            for tk in teile:
                vz = -1 if tk.startswith('-') else 1
                p, sk = tk.lstrip('-').split('.')
                kw = kontowerte(p, sk)
                for skk, e in kw.items():
                    vals = [e['w'].get(ja) for ja in JAHRE]
                    zeilen.append((p, skk, e['pos'], vals, e['s'], vz))
                    for i, ja in enumerate(JAHRE):
                        summe[ja] += vz * (e['w'].get(ja) or 0)
            md += [f"- **Konten:** {o['schluessel']} (Ertragskonten mit −) · Einstufung Produkt "
                   f"{teile[0].lstrip('-').split('.')[0]}: {katalog.get(teile[0].lstrip('-').split('.')[0], {}).get('spielraum')}"]
            if o['hinweis']:
                md.append(f"- **Hinweis:** {o['hinweis']}")
            md.append('')
            pos_analyse = len(md)
            md += ['| Produkt.Konto | Bezeichnung | ' + ' | '.join(KOPF) + ' | Seite |', '|---|---|' + '---:|' * 6 + '---|']
            for p, sk, pos, vals, s, vz in zeilen:
                md.append(f"| {'−' if vz < 0 else ''}{p}.{sk} | {pos[:55]} | " + ' | '.join(eur(v) for v in vals) + f" | {s} |")
            zb = [summe[ja] for ja in JAHRE]
            kw_obj = {f"{p}.{sk}": ({**{'pos': pos, 's': s_, 'z': 13}, 'w': dict(zip(JAHRE, vals))}, vz)
                      for p, sk, pos, vals, s_, vz in zeilen}
            seite_obj = zeilen[0][4] if zeilen else ''
            md.append('| **Zuschussbedarf (netto)** | | ' + ' | '.join(eur(v) for v in zb) + ' | |')
            row['seite'] = zeilen[0][4] if zeilen else ''
            if relevant(zb[1], zb[2]):
                auff.append(f"Der Betrag ändert sich 2027 über der Schwelle E-011: von {betrag(zb[1])} auf {betrag(zb[2])} "
                            f"{diff_text(zb[1], zb[2])}.")
        for j, v in zip(SP := ['zb_2025', 'zb_2026', 'zb_2027', 'zb_2028', 'zb_2029', 'zb_2030'], zb):
            row[j] = v
        # Fundstellen im Text des Haushaltsplans
        fs, alle = fundstellen(o['suchbegriffe'])
        if fs:
            md += ['', f"**Fundstellen im Plan** (Suchbegriffe: {o['suchbegriffe'].replace('|', ', ')}; alle Seiten: "
                       f"{', '.join(map(str, alle[:25]))}{' …' if len(alle) > 25 else ''})", '']
            for s, t in fs:
                md.append(f"- S. {s}: „…{t}…“")
        md.insert(pos_analyse, analyse_absatz(typ, zb, kw_obj, seite_obj, o['schluessel']))
        fc = faktencheck.get(o['schluessel'], [])
        if fc:
            md += ['', '**Faktencheck** (Abgleich mit der Begründung der Verwaltung)', '']
            for f in fc:
                md += [f"- *Aussage der Verwaltung:* „{f['aussage']}“ (S. {f['seite']}).",
                       f"- *Zahlen:* {f['zahlen']}",
                       f"- *Bewertung:* **{f['bewertung']}**. {f['begruendung']}", '']
        md += ['', '**Auffälligkeiten [Muster]:** ' + (' '.join(auff) if auff else 'keine über der Schwelle E-011.'),
               '', '**Bewertung:** – (Christian)', '', '---', '']
        row['auffaelligkeiten'] = ' | '.join(auff)
        kz_rows.append(row)

    with open(os.path.join(HIER, 'STECKBRIEFE.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md) + '\n')
    felder = ['nr', 'gruppe', 'titel', 'typ', 'schluessel', 'in_summe', 'teil_von', 'dokument_id', 'zb_2025', 'zb_2026', 'zb_2027', 'zb_2028', 'zb_2029', 'zb_2030',
              'ertraege_2027', 'aufwendungen_2027', 'personal_2027', 'kostendeckung_2027_proz', 'vbe', 'stellen_soll_2026',
              'stellen_soll_2027', 'invest_saldo_2027', 'invest_saldo_2026_2030', 've_2027', 'seite', 'auffaelligkeiten']
    with open(os.path.join(HIER, 'kennzahlen.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(kz_rows)
    print(f"{len(kz_rows)} Steckbriefe erzeugt")


if __name__ == '__main__':
    main()
