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

os.makedirs('data/texte', exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(rows), collections.Counter((r['dokument'], r['ebene']) for r in rows))
