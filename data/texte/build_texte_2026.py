"""Erfassung der Verwaltungstexte HH 2026 -> data/texte/texte_2026.jsonl
Aufruf aus dem Repo-Root: python3 -I data/texte/build_texte_2026.py
Feldauslegung nach /mnt/project-files/texte/SCHEMA_EINHEITLICH.md (Vorgabe P, Referenz PR #229).
Quellen: db/haushalt_2026.sqlite (Tabellen seite, textabschnitt, textabschnitt_bezug, budget),
data/hh2026/produkte.csv, data/hh2026/amt_produkt.csv. Text wörtlich (pdfplumber-Seitentext)."""
import csv, json, re, sqlite3, collections, os

DB = 'db/haushalt_2026.sqlite'
OUT = 'data/texte/texte_2026.jsonl'
c = sqlite3.connect(DB)
PDF = {r[0]: os.path.basename(r[1]) for r in csv.reader(open('data/dokumente_2026.csv')) if r[0] != 'dokument_id' for r in [[r[0], r[-1]]]}
BUD = {k: n for k, n in c.execute("select budget_kz,bezeichnung from budget")}
# DB-Bezeichnung Budget 10 enthält angehängten Fließtext aus S. 15 -> nur die Bezeichnung (vgl. Teil I S. 765)
BUD = {k: n.split(' Bei den Berechtigungsbudgets')[0] for k, n in BUD.items()}
def bname(kz):
    return f"{kz} {BUD[kz]}" if kz in BUD else kz

def seite(dok, s):
    t = c.execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()
    L = (t[0] if t else '').split('\n')
    if L and L[0].strip() == str(s):  # Seitenzahl-Kopfzeile entfernen
        L = L[1:]
    return L

rows = []
def add(**k):
    base = dict(jahr=2026, dokument=None, quelle_pdf=None, seite=None, ebene=None, th=None, budget=None,
                amt=None, produkt_nr=None, produkt_name=None, abschnitt=None, ueberschrift=None, text=None)
    base.update(k)
    if base['text'] and base['text'].strip():
        base['text'] = base['text'].strip()
        rows.append(base)

# ---------- Fließtext mit Überschriftenerkennung (Vorbericht, Abwägung KU, Nachtrag-Vorbericht)
RE_ROM = re.compile(r'^[IVX]+\.\s+\S')
RE_BUD = re.compile(r'^(Querbudget|Teilbudget|Budget)\s+(\d{1,2}(?:-\d+)?)\b\s*[-–]?\s*(.*)$')
RE_AMT = re.compile(r'^(\d{2}-\d+)\s*[-–]?\s+([A-ZÄÖÜ].*)$')
BUL = '\uf0d8\uf0b7\uf0a7•'
RE_PROD = re.compile(r'^[' + BUL + r']?\s*Produkte?:?\s*(\d{5})')
def is_heading(l, prev):
    s = l.strip()
    if RE_ROM.match(s) or RE_BUD.match(s) and 'Zuschuss/Überschuss' not in s or RE_PROD.match(s):
        return True
    s2 = s.lstrip(BUL + ' ').strip()
    if not s2 or len(s2) > 70 or len(s2.split()) > 9: return False
    if not s2[0].isupper(): return False
    if s2[-1] in '.,;:-–' or re.search(r'TEUR|EUR|\d{3}|\d,\d|\d+\s+\d+', s2): return False
    p = prev.strip()
    return p == '' or p[-1] in '.:!)' or p.startswith('in EUR') is False and p[-1].isdigit()

def fliesstext(dok, von, bis, dokument, ueberschrift0, abschnitt='Erlaeuterung'):
    ctx = dict(th=None, budget=None, amt=None, produkt_nr=None, produkt_name=None)
    head = ueberschrift0; buf = []; prev = ''; next_amt = False
    def flush(s):
        if buf:
            add(dokument=dokument, quelle_pdf=PDF[dok], seite=s, ebene=ebene(), abschnitt=abschnitt,
                ueberschrift=head, text='\n'.join(buf), **ctx)
            buf.clear()
    def ebene():
        if ctx['produkt_nr']: return 'Produkt'
        if ctx['amt']: return 'Amt'
        if ctx['budget']: return 'Budget'
        return 'Vorbericht'
    for s in range(von, bis + 1):
        L = seite(dok, s)
        for i, l in enumerate(L):
            st = l.strip()
            if next_amt:
                m = RE_AMT.match(st)
                if m:
                    kz = m.group(1); fk = kz.split('-')[0]
                    ctx.update(amt=bname(kz) if kz in BUD else f"{kz} {m.group(2)}", produkt_nr=None, produkt_name=None)
                    if fk != '99': ctx.update(th=fk, budget=bname(fk))
                next_amt = False
            if st.startswith('in EUR'):
                next_amt = True
            if st.lstrip(BUL + ' ') in ('Produkte:', 'Produkt:'):
                nrs = []
                for x in L[i + 1:]:
                    mx = re.match(r'^(\d{5})\s*[-–]', x.strip())
                    if not mx: break
                    nrs.append(mx.group(1))
                if nrs and nrs[0] in PROD:
                    flush(s); head = st.lstrip(BUL + ' ') + ' ' + '; '.join(L[i + 1:i + 1 + len(nrs)])
                    fk = PROD[nrs[0]][1]
                    ctx.update(th=fk, budget=bname(fk), produkt_nr=', '.join(nrs),
                               produkt_name=PROD[nrs[0]][0] if len(nrs) == 1 else None,
                               amt='; '.join(AMT.get(nrs[0], [])) or ctx['amt'])
                    buf.append(l); prev = l; continue
            if is_heading(l, prev):
                flush(s); head = st.lstrip(BUL + ' ').strip()
                if RE_ROM.match(st) or re.match(r'^(Änderungen|Erläuterungen zu den Budgets)', head):
                    ctx.update(th=None, budget=None, amt=None, produkt_nr=None, produkt_name=None)
                m = RE_BUD.match(st)
                if m:
                    kz = m.group(2); kz = kz if '-' in kz else f'{int(kz):02d}'; fk = kz.split('-')[0] if not kz.startswith('99') else kz
                    ctx.update(th=None if kz.startswith('99') else fk, budget=bname(fk),
                               amt=bname(kz) if '-' in kz and not kz.startswith('99') else None,
                               produkt_nr=None, produkt_name=None)
                m = RE_PROD.match(st)
                if m:
                    ctx.update(produkt_nr=m.group(1), produkt_name=PROD.get(m.group(1), (None,))[0])
                    if m.group(1) in PROD:
                        fk = PROD[m.group(1)][1]
                        ctx.update(th=fk, budget=bname(fk), amt='; '.join(AMT.get(m.group(1), [])) or ctx['amt'])
            buf.append(l); prev = l
        flush(s)

# ---------- Produktdaten
PROD = {}
for r in csv.DictReader(open('data/hh2026/produkte.csv')):
    PROD[r['produkt_nr']] = (r['bezeichnung'], r['budget_kz'])
AMT = collections.defaultdict(list)
for r in csv.DictReader(open('data/hh2026/amt_produkt.csv')):
    a = bname(r['budget_kz'])
    if a not in AMT[r['produkt_nr']]: AMT[r['produkt_nr']].append(a)

MAP = {'Produktbeschreibung': 'Beschreibung', 'Ziele': 'Ziele', 'Auftragsgrundlage': 'Auftragsgrundlage',
       'Rechtsbindungsgrad': 'Rechtsbindung', 'Personaleinsatz': 'Personal', 'Produktverantwortung': 'Personal',
       'Erläuterungen': 'Erlaeuterung', 'Zielgruppe': 'Sonstiges'}

# 1) Sonstige einleitende Teile Plan Teil I (Inhaltsverzeichnis S. 3)
for von, bis, u in [(5, 5, 'Der Landkreis Saalekreis im Überblick'), (9, 10, 'Haushaltssatzung 2026'),
                    (11, 14, 'Budgetierungsrichtlinie'), (15, 15, 'Berechtigungsbudgets')]:
    for s in range(von, bis + 1):
        add(dokument='Plan', quelle_pdf=PDF['HH2026_T1'], seite=s, ebene='Vorbericht', abschnitt='Sonstiges',
            ueberschrift=u, text='\n'.join(seite('HH2026_T1', s)))
# 2) Vorbericht S. 19-90
fliesstext('HH2026_T1', 19, 90, 'Plan', 'Vorbericht zum Haushaltsplan 2026')
# 3) Budget-Deckblätter (Produktgruppen-/Produktliste je Budget)
kz = None
for s, t in c.execute("select seite,text from seite where dokument_id='HH2026_T1' and seite between 289 and 771"):
    L = t.split('\n')
    if 'Teilergebnisplan' in t or 'Teilfinanzplan' in t or len([x for x in L if x.strip()]) < 3: continue
    m = re.search(r'Budget\s+(\d+)', t)
    if m:  # sonst Folgeseite eines Deckblatts: Budget der Vorseite
        kz = f"{int(m.group(1)):02d}"
    add(dokument='Plan', quelle_pdf=PDF['HH2026_T1'], seite=s, ebene='Teilhaushalt', th=kz, budget=bname(kz),
        abschnitt='Beschreibung', ueberschrift=f'Budget {int(kz)} – Produktgruppen und Produkte',
        text='\n'.join(seite('HH2026_T1', s)))
# 4) Produkttexte aus DB (textabschnitt)
for aid, dok, sv, sb, titel, text, nr in c.execute(
        "select t.abschnitt_id,t.dokument_id,t.seite_von,t.seite_bis,t.titel,t.text,b.schluessel from textabschnitt t "
        "join textabschnitt_bezug b using(abschnitt_id) where b.ebene='produkt' order by t.seite_von,t.abschnitt_id"):
    name, fk = PROD.get(nr, (None, None))
    add(dokument='Plan', quelle_pdf=PDF[dok], seite=sv, ebene='Produkt', th=fk, budget=bname(fk) if fk else None,
        amt='; '.join(AMT.get(nr, [])) or None, produkt_nr=nr, produkt_name=name,
        abschnitt=MAP.get(titel, 'Sonstiges'), ueberschrift=titel, text=text)
# 5) Beschlussvorlage, Änderungen zum Entwurf, Abwägung Kreisumlage
for s in (1, 2):
    add(dokument='Plan', quelle_pdf=PDF['HH2026_VORLAGE'], seite=s, ebene='Vorbericht', abschnitt='Sonstiges',
        ueberschrift='Beschlussvorlage BV 871/2025 Haushaltssatzung 2026', text='\n'.join(seite('HH2026_VORLAGE', s)))
add(dokument='Plan', quelle_pdf=PDF['HH2026_ANL2'], seite=1, ebene='Vorbericht', abschnitt='Erlaeuterung',
    ueberschrift='Anlage 2 – Änderungen des Haushaltsplanes zum Entwurf 2026', text='\n'.join(seite('HH2026_ANL2', 1)))
fliesstext('HH2026_ANL3', 1, 18, 'Plan', 'Anlage 3 – Abwägungsprozess Hebesätze Kreisumlage 2026')
# 6) 1. Nachtrag 2026
for s in (1, 2):
    add(dokument='Nachtrag', quelle_pdf=PDF['HH2026_NT1_VORLAGE'], seite=s, ebene='Vorbericht', abschnitt='Sonstiges',
        ueberschrift='Beschlussvorlage BV 973/2026 1. Nachtragshaushaltssatzung 2026', text='\n'.join(seite('HH2026_NT1_VORLAGE', s)))
for s in (5, 6):
    add(dokument='Nachtrag', quelle_pdf=PDF['HH2026_NT1'], seite=s, ebene='Vorbericht', abschnitt='Sonstiges',
        ueberschrift='1. Nachtragshaushaltssatzung 2026', text='\n'.join(seite('HH2026_NT1', s)))
fliesstext('HH2026_NT1', 7, 19, 'Nachtrag', 'Vorbericht zum 1. Nachtragshaushaltsplan 2026')
for s in range(20, 25):
    add(dokument='Nachtrag', quelle_pdf=PDF['HH2026_NT1'], seite=s, ebene='Vorbericht', abschnitt='Erlaeuterung',
        ueberschrift='Übersicht Änderungen zum Plan 2026 – 1. Nachtrag (Tabelle mit Erläuterungsspalte)',
        text='\n'.join(seite('HH2026_NT1', s)))

# ---------- Vereinheitlichung (SCHEMA_EINHEITLICH): ebene = Fundort, budget = Kennziffer(n), amt = Bezeichnung(en)
def split_kz(v):
    kz, _, name = v.partition(' ')
    return kz, (name or None)
for r in rows:
    if r['ebene'] in ('Amt', 'Budget') or (r['ebene'] == 'Produkt' and r['quelle_pdf'] != PDF['HH2026_T1']) \
            or (r['ebene'] == 'Produkt' and r['seite'] < 289):
        r['ebene'] = 'Vorbericht'
    src = r['amt'] or r['budget']
    if src:
        parts = [split_kz(x) for x in src.split('; ')]
        r['budget'] = '; '.join(k for k, _ in parts)
        r['amt'] = '; '.join(n for _, n in parts if n) or None
    else:
        r['budget'] = r['amt'] = None
    if r['produkt_nr']:
        r['produkt_nr'] = r['produkt_nr'].replace(', ', '; ')

# ---------- 7) Tabellen (Folgeauftrag 16.12.): pdfplumber-Tabellen im Textteil als Markdown, wörtlich
import pdfplumber
def md(rows):
    rows = [[(c or '').replace('\n', ' ').strip() for c in r] for r in rows]
    keep = [j for j in range(max(len(r) for r in rows)) if any(j < len(r) and r[j] for r in rows)]
    rows = [[r[j] if j < len(r) else '' for j in keep] for r in rows]
    rows = [r for r in rows if any(r)]
    if len(rows) < 2 or len(keep) < 2: return None
    esc = lambda x: x.replace('|', '\\|')
    out = ['| ' + ' | '.join(esc(x) for x in rows[0]) + ' |', '|' + '---|' * len(keep)]
    out += ['| ' + ' | '.join(esc(x) for x in r) + ' |' for r in rows[1:]]
    return '\n'.join(out)
ISNUM = re.compile(r'^[-+]?\d[\d.,]*\*?$')
def zerlege(l):
    # Regel "ein Betrag je Zelle": Läufe von Zahlen (ab 2 Zahlen oder am Zeilenende) werden je Zahl eine Zelle
    # (nachgestelltes €/% bleibt bei der Zahl); Text dazwischen bleibt zusammen. Inhalt wörtlich, nur anders getrennt.
    t = l.split()
    tok = []
    for x in t:
        if x in ('€', '%') and tok and tok[-1][1]:
            tok[-1] = (tok[-1][0] + ' ' + x, True)
        else:
            tok.append((x, bool(ISNUM.match(x)) or bool(re.match(r'^[-+]?\d[\d.,]*[€%]$', x))))
    cells, buf, i = [], [], 0
    while i < len(tok):
        if tok[i][1]:
            j = i
            while j < len(tok) and tok[j][1]: j += 1
            if j - i >= 2 or j == len(tok):
                if buf: cells.append(' '.join(buf)); buf = []
                elif not cells: cells.append('')
                cells += [x for x, _ in tok[i:j]]; i = j; continue
        buf.append(tok[i][0]); i += 1
    if buf: cells.append(' '.join(buf))
    return cells
def kontext(pdfname, s, probe):
    cand = [r for r in rows if r['quelle_pdf'] == pdfname and r['seite'] == s and r['abschnitt'] not in ('Tabelle', 'Abbildung')]
    hit = [r for r in cand if probe and probe in r['text']]
    r = (hit or cand or [None])[0]
    if r is None:
        prev = [x for x in rows if x['quelle_pdf'] == pdfname and x['seite'] < s]
        r = prev[-1] if prev else None
    keys = ('dokument', 'ebene', 'th', 'budget', 'amt', 'produkt_nr', 'produkt_name')
    return {k: r[k] for k in keys} if r else {}, (r['ueberschrift'] if r else '')
TAB = []
for dok, von, bis in [('HH2026_T1', 19, 90), ('HH2026_ANL3', 1, 18), ('HH2026_NT1', 7, 24)]:
    with pdfplumber.open('raw/pdf/' + PDF[dok]) as pdf:
        for s in range(von, bis + 1):
            for t in pdf.pages[s - 1].find_tables():
                raw = t.extract()
                # Zellen aus Tabellenerkennung können Zahlen zerteilen -> Zeilen wörtlich aus dem Textbereich der Tabelle,
                # je Zeile Text in Spalte 1, nachgestellte Zahlen je eine Spalte
                lines = [l for l in (pdf.pages[s - 1].crop(t.bbox).extract_text() or '').split('\n') if l.strip()]
                m = md([[lines[0].strip()]] + [zerlege(l) for l in lines[1:]]) if lines else None  # Kopfzeile ungeteilt
                if not m: continue
                flat = ' '.join((c or '') for r in raw for c in r)
                if 'Zuschuss/Überschuss' in flat and dok != 'HH2026_NT1':
                    continue  # Budgettabellen Vorbericht: Zahlen schon in data/budgets_vorbericht.csv
                probe = (lines[1] if len(lines) > 1 else lines[0]).strip() if lines else ''
                ctx, u = kontext(PDF[dok], s, probe)
                kzs = {re.match(r'^(\d{2}-\d+)\b', l.strip()).group(1) for l in lines if re.match(r'^\d{2}-\d+\b', l.strip())}
                kzl = kzs.pop() if len(kzs) == 1 else None  # nur bei genau einem Budget in der Tabelle
                if kzl and kzl in BUD and ctx:
                    ctx.update(budget=kzl, amt=BUD[kzl], th=None if kzl.startswith('99') else kzl[:2], produkt_nr=None, produkt_name=None)
                TAB.append(dict(jahr=2026, quelle_pdf=PDF[dok], seite=s, abschnitt='Tabelle',
                                ueberschrift=f'Tabelle zu: {u}', text=m, **ctx))
rows.extend(TAB)

# ---------- 8) Kennzahlen der Produktblätter (Werte wörtlich aus Spalte roh, data/hh2026/kennzahlen.csv)
KZ = collections.OrderedDict()
for r in csv.DictReader(open('data/hh2026/kennzahlen.csv')):
    KZ.setdefault((int(r['seite']), r['produkt_nr'], r['tabelle']), []).append(r)
prodrow = {r['produkt_nr']: r for r in rows if r['ebene'] == 'Produkt'}
for (s, nr, tab), L in KZ.items():
    cols = list(collections.OrderedDict.fromkeys(f"{x['art']} {x['jahr']}" for x in L))
    names = list(collections.OrderedDict.fromkeys((x['kennzahl'], x['einheit']) for x in L))
    val = {(x['kennzahl'], x['einheit'], f"{x['art']} {x['jahr']}"): x['roh'] for x in L}
    out = ['| Kennzahl | Einheit | ' + ' | '.join(cols) + ' |', '|' + '---|' * (len(cols) + 2)]
    for k, e in names:
        out.append(f'| {k} | {e} | ' + ' | '.join(val.get((k, e, c), '') for c in cols) + ' |')
    p = prodrow.get(nr, {})
    rows.append(dict(jahr=2026, dokument='Plan', quelle_pdf=PDF['HH2026_T1'], seite=s, ebene='Produkt',
                     th=p.get('th'), budget=p.get('budget'), amt=p.get('amt'), produkt_nr=nr,
                     produkt_name=p.get('produkt_name'), abschnitt='Tabelle',
                     ueberschrift=f'Kennzahlen – {tab}', text='\n'.join(out)))

# ---------- 9) Produktverantwortung + Personaleinsatz vollständig (zweispaltiger Kopf, Zeilen wie im Original)
for nr, p in prodrow.items():
    first = min(r['seite'] for r in rows if r['ebene'] == 'Produkt' and r['produkt_nr'] == nr and not r['ueberschrift'].startswith('Kennzahlen –'))
    L = seite('HH2026_T1', first)
    try:
        a = next(i for i, l in enumerate(L) if l.startswith('Produktverantwortung'))
    except StopIteration:
        continue
    b = next((i for i in range(a + 1, len(L)) if L[i].strip().startswith(('Produktbeschreibung', 'Zielgruppe', 'Auftragsgrundlage'))), len(L))
    rows.append(dict(jahr=2026, dokument='Plan', quelle_pdf=PDF['HH2026_T1'], seite=first, ebene='Produkt',
                     th=p['th'], budget=p['budget'], amt=p['amt'], produkt_nr=nr, produkt_name=p['produkt_name'],
                     abschnitt='Personal', ueberschrift='Tabelle Produktverantwortung | Personaleinsatz (Zeilen wie im Original)',
                     text='\n'.join(L[a:b])))

# ---------- 10) Tabellen als Bild und Abbildungen (von Hand aus dem Seitenrender übertragen, Prüfung 16.12.2026)
#     Tabellen-Bilder: Werte wörtlich abgeschrieben; Grafiken: Titel, Legende, Werte (Fundstelle oder abgelesen)
BILD = [
 ('HH2026_T1', 70, 'Tabelle', 'Zahlfälle', 'Tabelle (Bild) Kennzahlen Unterhaltsvorschuss 34111 [aus Bild abgeschrieben]',
  '| Kennzahlen | 2022 Erträge = Anordnungssoll | 2023 Erträge = Anordnungssoll | 2024 Erträge = Anordnungssoll | Plan 2025 | Plan 2026 |\n|---|---|---|---|---|---|\n'
  '| Zahlfälle 0 bis 5-jährige Kinder | 5.682 | 5.049 | 4.885 | 5.500 | 4.700 |\n| Zahlfälle 6 bis 11-jährige Kinder | 12.393 | 11.348 | 11.399 | 12.600 | 11.600 |\n'
  '| Zahlfälle 12 bis 18-jährige Kinder | 14.143 | 13.452 | 13.439 | 15.600 | 14.000 |\n| Zahlfälle insgesamt | 32.218 | 29.849 | 29.723 | 33.700 | 30.300 |\n'
  '| Monatsdurchschnitt | 2.685 | 2.487 | 2.477 | 2.808 | 2.525 |\n| durchschn. Kosten je Zahlfall/ Jahr insgesamt in EUR | 2.815,10 | 3.237,98 | 3.877,23 | 3.670,00 | 3.882,00 |\n'
  '| Erträge aus Rückforderungen gem. § 5 UhVorschG in EUR | 122.183,80 | 238.372,79 | 119.014,01 | 200.000,00 | 200.000,00 |\n'
  '| Aufwendungen für Unterhaltsvorschussleistungen insgesamt in EUR | 7.558.076,33 | 8.054.208,87 | 9.603.580,89 | 9.500.000,00 | 9.800.000,00 |\n'
  '| Erträge aus Rückforderungen gem. § 7 UhVorschG in EUR | 3.913.209,53 | 3.330.079,40 | 1.443.499,07 | 1.000.000,00 | 2.500.000,00 |'),
 ('HH2026_T1', 70, 'Tabelle', 'Zahlfälle', 'Tabelle (Bild) Höhe Unterhaltsvorschuss [aus Bild abgeschrieben]',
  '| Höhe Unterhaltsvorschuss | ab Jan. 2022 | ab Jan. 2023 | ab Jan. 2024 | ab Jan. 2025 | ab Jan. 2026 |\n|---|---|---|---|---|---|\n'
  '| Kinder von 0 bis 5 Jahren | 177 € | 187 € | 230 € | 227 € | 227 € |\n| Kinder von 6 bis 11 Jahren | 236 € | 252 € | 301 € | 299 € | 299 € |\n| Kinder von 12 bis 17 Jahren | 314 € | 338 € | 395 € | 394 € | 394 € |'),
 ('HH2026_T1', 72, 'Tabelle', 'Elternbeiträgen', 'Tabelle (Bild) Pauschalen der örtlichen Träger der öffentl. Jugendhilfe nach § 12a KiFöG [aus Bild abgeschrieben]',
  '| Pauschalen § 12a KiFöG | 2022 | 2023 | 2024 | 2025 |\n|---|---|---|---|---|\n| für Kinder unter 3 Jahren | 138,42 € | 145,94 € | 152,58 € | 156,99 € |\n'
  '| für Kinder von 3 Jahren bis zum Eintritt in die Schule | 81,86 € | 86,31 € | 90,24 € | 92,85 € |\n| für Schulkinder (Hort) | 37,62 € | 39,66 € | 41,46 € | 42,66 € |\n'
  '| (Summe) | 257,90 € | 271,91 € | 284,28 € | 292,50 € |\n| (Steigerung) | 1% | 5% | 5% | 3% |'),
 ('HH2026_T1', 73, 'Tabelle', 'Gastkinder', 'Tabelle (Bild) Kennzahlen Gastkinder § 12c KiFöG [aus Bild abgeschrieben]',
  '| Kennzahlen | per 31.12. 2022 | per 31.12. 2023 | per 31.12. 2024 | Plan 2025 | Plan 2026 |\n|---|---|---|---|---|---|\n'
  '| 448203 - Gastkinder § 12c KiFöG: Anzahl der Kinder aus anderen LK und der Stadt Halle, die eine Kita in unserem Landkreis besuchen | 182 | 188 | 151 | 190 | 160 |\n'
  '| 448203 Erträge in EUR | 164.570,88 | 148.203,59 | 128.130,29 | 150.000,00 | 150.000,00 |\n'
  '| 545205 - Gastkinder § 12c KiFöG: Anzahl der Kinder aus dem SK, die eine Kita in anderem LK und der Stadt Halle besuchen | 477 | 479 | 504 | 520 | 520 |\n'
  '| 545205 Aufwendungen in EUR | 255.612,03 | 296.869,61 | 304.942,32 | 300.000,00 | 350.000,00 |'),
 ('HH2026_T1', 75, 'Tabelle', 'Schulsozialarbeit', 'Tabelle (Bild) Kennzahlen Schulsozialarbeit [aus Bild abgeschrieben]',
  '| Kennzahlen - Schulsozialarbeit | per 31.12. 2022 | per 31.12. 2023 | per 31.12. 2024 | Plan 2025 | Plan 2026 |\n|---|---|---|---|---|---|\n'
  '| 51.0061 - Schulsozialarbeit I (Grundschulen, Gymnasien, Berufsbildende Schulen): 100 %ige Förderung - Anzahl Stellen |  |  | 3,5 | 0,5 | 0,5 |\n'
  '| 100 %ige Förderung - in EUR |  |  | 206.729,31 | 100.000,00 | 45.000,00 |\n| 40 %ige Förderung - Anzahl |  |  | 0,0 | 3 | 3,0 |\n| 40 %ige Förderung - in EUR |  |  | 0,00 | 200.000,00 | 120.000,00 |\n'
  '| 51.0062 - Schulsozialarbeit II (Grundschulen, Gymnasien, Berufsbildende Schulen): 10 %ige Förderung - Anzahl |  |  | 28,5 | 28,5 | 28,5 |\n'
  '| 10 %ige Förderung - in EUR |  |  | 85.833,74 | 300.000,00 | 260.000,00 |'),
 ('HH2026_T1', 78, 'Tabelle', 'Hilfen für junge Volljährige', 'Tabelle (Bild) Hilfen für junge Volljährige (36341) [aus Bild abgeschrieben]',
  '| 36341 | Ist 2023 | Ist 2024 | Planansatz 2025 | Planansatz 2026 |\n|---|---|---|---|---|\n'
  '| Hilfen für junge Volljährige: Erträge | 472.095 € | 180.371 € | 210.000 € | 160.100 € |\n| Aufwendungen | 861.565 € | 1.234.866 € | 1.270.000 € | 1.510.000 € |\n| Fallbestand ø | 40,08 | 48,00 | 49,00 | 46,00 |\n'
  '| ambulante Hilfen: Erträge | 0 € | 0 € | 0 € | 0 € |\n| Aufwendungen | 269.476 € | 318.317 € | 395.000 € | 370.000 € |\n| Fallbestand ø | 20,92 | 24,00 | 25,00 | 22,00 |\n'
  '| stationäre Hilfe: Erträge | 389.008 € | 78.526 € | 75.000 € | 75.000 € |\n| Aufwendungen | 420.091 € | 753.946 € | 665.000 € | 965.000 € |\n| Fallbestand ø | 7,83 | 13,00 | 12,00 | 15,00 |\n'
  '| Pflegekinder: Erträge | 83.087 € | 101.844 € | 135.000 € | 85.100 € |\n| Aufwendungen | 171.999 € | 162.603 € | 210.000 € | 175.000 € |\n| Fallbestand ø | 11,33 | 11,00 | 12,00 | 9,00 |'),
 ('HH2026_T1', 78, 'Tabelle', 'Eingliederungshilfe', 'Tabelle (Bild) Eingliederungshilfen (36343) [aus Bild abgeschrieben]',
  '| 36343 | Ist 2023 | Ist 2024 | Planansatz 2025 | Planansatz 2026 |\n|---|---|---|---|---|\n'
  '| Eingliederungshilfen: Erträge | 129.295 € | 244.521 € | 141.000 € | 141.000 € |\n| Aufwendungen | 4.763.907 € | 5.598.648 € | 5.435.000 € | 6.075.000 € |\n| Fallbestand ø | 154,76 | 157,00 | 153,00 | 163,00 |\n'
  '| ambulante Hilfen: Erträge | 36.527 € | 14.469 € | 11.000 € | 11.000 € |\n| Aufwendungen | 1.604.023 € | 2.163.665 € | 1.800.000 € | 2.800.000 € |\n| Fallbestand ø | 120,67 | 122,00 | 120,00 | 132,00 |\n'
  '| stationäre Hilfe: Erträge | 92.768 € | 230.052 € | 130.000 € | 130.000 € |\n| Aufwendungen | 3.159.884 € | 3.434.984 € | 3.635.000 € | 3.275.000 € |\n| Fallbestand ø | 34,09 | 35,00 | 33,00 | 31,00 |'),
 ('HH2026_T1', 79, 'Tabelle', 'Inobhutnahme', 'Tabelle (Bild) Inobhutnahmen (36342) [aus Bild abgeschrieben]',
  '| 36342 | Ist 2023 | Ist 2024 | Planansatz 2025 | Planansatz 2026 |\n|---|---|---|---|---|\n'
  '| Inobhutnahmen: Erträge | 12.005 € | 88.077 € | 11.500 € | 17.000 € |\n| Aufwendungen | 399.163 € | 543.082 € | 400.000 € | 800.000 € |\n| Fallbestand | 88,00 | 72,00 | 116,00 | 116,00 |\n'
  '| im Heim: Erträge | 4.307 € | 77.572 € | 5.500 € | 11.000 € |\n| Aufwendungen | 365.841 € | 476.045 € | 350.000 € | 750.000 € |\n| Fallbestand | 72,00 | 49,00 | 100,00 | 100,00 |\n'
  '| in Pflegefamilien: Erträge | 7.698 € | 10.506 € | 6.000 € | 6.000 € |\n| Aufwendungen | 33.322 € | 67.037 € | 50.000 € | 50.000 € |\n| Fallbestand | 16,00 kumuliert | 23,00 kumuliert | 16,00 kumuliert | 16,00 kumuliert |'),
 ('HH2026_T1', 37, 'Abbildung', 'Personalkapazitäten', 'Abbildung 3 – Personalkapazitäten in Arbeitstagen (Kreisdiagramm, Werte als Datenbeschriftung)',
  'Personalkapazitäten in Arbeitstagen\n| Anteil | Arbeitstage |\n|---|---|\n| abzüglich unbesetzte Zeitanteile | 31.225 |\n| abzüglich Kranktage (Wert 2024) | 26.242 |\n| abzüglich Urlaubstage (Jahres-Durchschnitt) | 32.417 |\n| Verfügbare Personalkapazitäten (Netto) | 165.367 |'),
 ('HH2026_T1', 37, 'Abbildung', 'Personalabgang', 'Abbildung 4 – altersbedingte Personalabgänge (Säulendiagramm mit Trendlinie)',
  'Personalabgang durch Erreichen der Regelaltersgrenze (Datenzeile im Diagramm)\n| Jahr | 2026 | 2027 | 2028 | 2029 | 2030 | 2031 | 2032 | 2033 | 2034 | 2035 | 2036 |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n| Ergebnis | 3 | 8 | 14 | 16 | 33 | 30 | 26 | 29 | 32 | 25 | 28 |'),
 ('HH2026_T1', 86, 'Abbildung', 'Sperrmüll', 'Abbildung Entwicklung Abfallmengen 2014–2024 in t (Liniendiagramm) [aus Grafik abgelesen]',
  'Liniendiagramm Abfallmengen in t, 2014–2024. Werte aus der Grafik abgelesen, Genauigkeit etwa ± 250 t; Restabfall und Baum-/Strauchschnitt 2014–2016 von der Legende verdeckt.\n'
  '| t | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n'
  '| Restabfall | verdeckt | verdeckt | verdeckt | 21.400 | 21.200 | 21.150 | 21.950 | 22.200 | 21.200 | 21.350 | 21.800 |\n'
  '| Sperrmüll | 8.750 | 8.650 | 8.900 | 9.300 | 10.050 | 10.350 | 11.450 | 11.350 | 10.000 | 10.450 | 10.650 |\n'
  '| "gelbe Tonne" | 9.350 | 9.600 | 9.800 | 9.350 | 9.050 | 9.050 | 9.400 | 9.300 | 8.750 | 8.850 | 9.000 |\n'
  '| Bioabfall | 2.850 | 2.750 | 2.750 | 3.200 | 3.200 | 3.250 | 3.450 | 3.750 | 3.400 | 3.500 | 3.550 |\n'
  '| Flurberäumung (Siedlungsabfälle) | 400 | 400 | 400 | 400 | 450 | 450 | 450 | 450 | 400 | 400 | 400 |\n'
  '| Baum- und Strauchschnitt | verdeckt | 17.000 | 15.650 | 14.800 | 13.350 | 14.350 | 17.100 | 19.950 | 15.950 | 18.150 | 19.500 |\n'
  '| Papier, Pappe, Kartonagen | 10.150 | 10.150 | 10.300 | 10.150 | 10.050 | 10.100 | 10.400 | 10.550 | 9.100 | 9.150 | 9.150 |'),
 ('HH2026_T1', 23, 'Abbildung', 'Fremdkapital', 'Abbildung Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad 2015–2024 (Liniendiagramm)',
  'Liniendiagramm in Prozent, Jahre 2015–2024, Reihen: Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad. Werte: Tabelle Bilanzkennzahlen S. 22 (Bilanz 2016–2024).'),
 ('HH2026_T1', 24, 'Abbildung', 'Aufwendungen', 'Abbildungen Erträge und Aufwendungen 2026 nach Arten (zwei Kreisdiagramme)',
  'Kreisdiagramm Erträge 2026 (Segmente u. a. Zuwendungen und allgemeine Umlagen, Steuern und ähnliche Abgaben, öffentlich-rechtliche und privatrechtliche Leistungsentgelte, sonstige ordentliche Erträge, Finanzerträge) und Kreisdiagramm Aufwendungen 2026 (Personalaufwendungen, Aufwendungen für Sach- und Dienstleistungen, Transferaufwendungen, sonstige ordentliche Aufwendungen, Zinsen, Bilanzielle Abschreibungen). Keine Datenbeschriftung; Werte: Tabellen Erträge S. 23 und Aufwendungen S. 24.'),
 ('HH2026_T1', 32, 'Abbildung', 'Verschuldung', 'Abbildungen Verschuldung und Schuldendienst 2019–Plan 2026 (Flächen- und Säulendiagramm)',
  'Flächendiagramm „Verschuldung“ 2019 bis Plan 2026 (TEUR, Achse 40.000–52.000) und gestapeltes Säulendiagramm Tilgung/Zinsen 2019 bis Plan 2026 (Achse 0–7.000 TEUR). Werte: Tabellen „Entwicklung der Verschuldung“ und „Entwicklung des Schuldendienstes“ S. 32.'),
 ('HH2026_T1', 55, 'Abbildung', 'Aufwendungen je', 'Abbildung soziale Leistungen je Fall (Liniendiagramm)',
  'Liniendiagramm Erg. 2023 bis Plan 2026, Reihen: Durchschnittl. Aufwendungen je Fall § 67 SGB XII; Durchschnittl. Aufwendungen je Bestattungsfall. Werte: Tabelle Grund- und Kennzahlen S. 55.'),
 ('HH2026_T1', 56, 'Abbildung', 'Leistungen für Bildung', 'Abbildungen jährliche soziale Leistungen und soziale Leistungen je Bedarfsgemeinschaft (Säulen- und Liniendiagramm)',
  'Gestapeltes Säulendiagramm Erg. 2023 bis Plan 2026: jährl. soziale Leistungen bei Erwerbsminderung und im Alter (Achse 0–18.000.000 EUR). Liniendiagramm: Durchschnittl. soz. Leistungen je BG bei EM pro Monat und im Alter pro Monat (Achse 0–1.000). Werte: Tabellen Grund- und Kennzahlen S. 55 (Grundsicherung im Alter und bei Erwerbsminderung).'),
 ('HH2026_T1', 57, 'Abbildung', 'Leistungen für Bildung', 'Abbildung Bildung und Teilhabe: Aufwendungen, Bundesbeteiligung, Belastung LK (Liniendiagramm)',
  'Liniendiagramm Ergebnis 2023 bis Plan 2026 (TEUR), Reihen: Summe Aufwendungen Bildung und Teilhabe, Bundesbeteiligung Bildung und Teilhabe, Belastung LK. Werte: Tabelle Produkt/Bezeichnung S. 57 (Summe Aufwendungen 2.149,0 / 2.186,9 / 2.316,7 / 2.564,4; Belastung LK 13,3 / 153,9 / 333,3 / 174,1).'),
 ('HH2026_ANL3', 5, 'Abbildung', 'Zuordnung der Aufgaben', 'Abbildung Zuordnung der Aufgaben (Kreisdiagramm)',
  'Kreisdiagramm „Zuordnung der Aufgaben“, Segmente: Pflichtaufgaben übertragener Wirkungskreis, Pflichtaufgaben eigener Wirkungskreis, freiwillige Aufgaben. Werte laut Text S. 5/6: Gesamtnettofinanzbedarf Ergebnisplan 2026 221.879,0 TEUR; Pflichtaufgaben übertragener Wirkungskreis 35.149,4 TEUR (15,84 v. H.), eigener Wirkungskreis 176.872,6 TEUR (79,72 v. H.), freiwillige Aufgaben 9.857,0 TEUR (4,44 v. H.).'),
]
PNR = {'Gastkinder': '36111', 'Schulsozialarbeit': '36311', '(36341)': '36341', '(36343)': '36343', '(36342)': '36342'}
for dok, s, art, probe, u, text in BILD:
    ctx, _ = kontext(PDF[dok], s, probe)
    nr = next((n for k, n in PNR.items() if k in u), None)
    if nr:  # Produkt laut Tabellenkopf bzw. Abschnitt im Original
        ctx.update(produkt_nr=nr, produkt_name=PROD[nr][0])
    rows.append(dict(jahr=2026, quelle_pdf=PDF[dok], seite=s, abschnitt=art, ueberschrift=u, text=text, **ctx))

os.makedirs('data/texte', exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(rows), collections.Counter((r['dokument'], r['ebene'], r['abschnitt'] in ('Tabelle', 'Kennzahlen', 'Abbildung')) for r in rows))
