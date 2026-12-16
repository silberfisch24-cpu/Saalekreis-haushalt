"""Verwaltungstexte HH 2020 -> data/texte/texte_2020.jsonl (Schema: data/texte/README_2020.md).
Aufruf aus dem Repo-Root: python3 -I data/texte/build_texte_2020.py  (Laufzeit ca. 5 Minuten)
"""
import json, re, sys
import pdfplumber
def pages(path):
    with pdfplumber.open(path) as pdf:
        return [{"seite": i, "text": pg.extract_text() or ""} for i, pg in enumerate(pdf.pages, 1)]
plan = pages('raw/pdf/2020_Beschluss_HH-Plan.pdf')
for p in plan: p['text']=p['text'].replace('\u00ad','-')
nt = pages('raw/pdf/2020_NT1_Haushaltsplan.pdf')
out = []
def rec(dok, pdf, seite, ebene, abschnitt, ueb, text, th=None, budget=None, amt=None, pnr=None, pname=None):
    text = text.strip()
    if not text: return
    out.append({"jahr":2020,"dokument":dok,"quelle_pdf":pdf,"seite":seite,"ebene":ebene,"th":th,"budget":budget,"amt":amt,
                "produkt_nr":pnr,"produkt_name":pname,"abschnitt":abschnitt,"ueberschrift":ueb,"text":text})

def strip_pnum(lines):
    while lines and lines[-1].strip()=='' : lines.pop()
    if lines and re.fullmatch(r'\s*\d{1,3}\s*', lines[-1]): lines.pop()
    if lines and re.fullmatch(r'\s*\d{1,3}\s*', lines[0]): lines.pop(0)
    return lines

MON='Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember'
HEAD = re.compile(r'^(?:\s*)?([IVX]+\.\s+[A-ZÄÖÜ][a-zäöü].{2,90}|Teilbudget \d+\s*[–-].*|(?:Produkt )?\d{5}\s*[–-]\s*[A-ZÄÖÜ].{2,90})$')
def vorbericht(pages, dok, pdf, first, last, start_head):
    cur = start_head
    ctx=dict(th=None,budget=None,pnr=None,pname=None)
    for p in pages[first-1:last]:
        lines = strip_pnum(p['text'].split('\n'))
        buf=[]
        def flush():
            if buf: rec(dok,pdf,p['seite'],'Vorbericht', abschn(cur), cur, '\n'.join(buf), th=ctx['th'], budget=ctx['budget'], pnr=ctx['pnr'], pname=ctx['pname'])
        for ln in lines:
            s=ln.strip()
            if HEAD.match(s) and len(s)<120 and not re.search(r'\d,\d',s):
                s=s.lstrip('\uf0d8 ')
                flush(); buf=[]; cur=s
                mb=re.match(r'Teilbudget (\d+)\s*[–-]\s*(.*)',s)
                if mb: ctx.update(th=f"{int(mb.group(1)):02d}", budget=s, pnr=None, pname=None)
                elif re.match(r'[IVX]+\.',s): ctx.update(th=None,budget=None,pnr=None,pname=None)
                mpr=re.match(r'(?:Produkt )?(\d{5})\s*[–-]\s*(.*)',s)
                if mpr and ctx['th']: ctx.update(pnr=mpr.group(1), pname=mpr.group(2).strip())
            else: buf.append(ln.rstrip())
        flush()
def abschn(h):
    if re.search(r'Investition', h): return 'Investitionen'
    if re.search(r'Personal|Stellen', h): return 'Personal'
    return 'Erlaeuterung'

# ---- Plan: Teil I
def find(pages, pat, start=1):
    for p in pages[start-1:]:
        if re.search(pat, p['text']): return p['seite']
PDF='2020_Beschluss_HH-Plan.pdf'
vb = 19  # lt. Inhaltsverzeichnis S. 3: Vorbericht S. 19-66 (PDF-Seite = gedruckte Seite in Teil I)
an1 = 67
print('Vorbericht', vb, 'bis', an1-1, file=sys.stderr)
# Teil I vor dem Vorbericht (Überblick, Satzung, Budgetierungsrichtlinie, Abkürzungen)
for p in plan[2:vb-1]:
    t='\n'.join(strip_pnum(p['text'].split('\n')))
    if 'Inhaltsverzeichnis' in t[:200]: continue
    first=next((l.strip() for l in t.split('\n') if l.strip()), '')
    rec('Plan',PDF,p['seite'],'Vorbericht','Sonstiges',first[:120],t)
vorbericht(plan,'Plan',PDF,vb,an1-1,'Vorbericht zum Haushaltsplan 2020')

# ---- Plan: Teil II Budgets und Produkte
SECT = [(r'Produktverantwortlich?e?.*|Produktverantwortung.*','Personal'),(r'Produktbeschreibung','Beschreibung'),(r'Auftragsgrundlagen?','Auftragsgrundlage'),
        (r'Rechtsbindungsgrad','Rechtsbindung'),(r'Zielgruppen?','Sonstiges'),(r'Ziele','Ziele'),(r'Erläuterungen?','Erlaeuterung'),
        (r'Kennzahlen.*','Kennzahlen'),(r'Leistungen','Sonstiges'),(r'Sonstiges','Sonstiges')]
SECTRE=[(re.compile(r'^\s*'+a+r'\s*$'),b) for a,b in SECT]
stats={'budget':0,'produkte':set(),'skip':0}
cur_budget=None; cur_th=None; last={}
for p in plan[an1:]:
    t=p['text']; lines=strip_pnum(t.split('\n'))
    m=re.match(r'\s*Budget (\d+) (.+)', '\n'.join(lines[:1]))
    if m and 'Produktgruppe' in t:
        name=m.group(2).strip()
        # Folgezeile gehört ggf. zum Namen
        if len(lines)>1 and not lines[1].startswith('Produktgruppe'): name+=' '+lines[1].strip()
        cur_budget=f"Budget {m.group(1)} {name}"; cur_th=f"{int(m.group(1)):02d}"
        rec('Plan',PDF,p['seite'],'Budget','Beschreibung',cur_budget,'\n'.join(lines),th=cur_th,budget=cur_budget); stats['budget']+=1; continue
    if cur_budget and lines and lines[0].startswith('Produktgruppe') and 'Produkt' in t and 'Teilergebnisplan' not in t:
        rec('Plan',PDF,p['seite'],'Budget','Beschreibung',cur_budget+' (Forts.)','\n'.join(lines),th=cur_th,budget=cur_budget); continue
    mp=re.search(r'^Produkt (\d{2})-(\d{5})\s+(?:B\d{2}\s+)?(.*)$', t, re.M)
    if not mp: continue
    i=next(k for k,l in enumerate(lines) if l.startswith('Produkt '+mp.group(1)+'-'+mp.group(2)))
    mth=re.search(r'^Teilhaushalt (\d{2}) (.+?)(?:\s*<DOKMAPKEY\d+>)?$', t, re.M)
    pname=mp.group(3).strip()
    body=lines[i+1:]
    head='\n'.join(body[:12])
    if re.search(r'Aufwandsarten|Auszahlungsarten|Einzahlungs|Teilfinanzplan', head):
        stats['skip']+=1; continue
    th=mp.group(1); pnr=mp.group(2)
    nb=[l for l in body if l.strip()]
    if len(nb)>1 and re.match(r'Produktverantwort',nb[1].strip()) and not re.match(r'Produktverantwort',nb[0].strip()):
        pname=(pname+' '+nb[0].strip()).replace('- ','-') if pname.endswith('-') else pname+' '+nb[0].strip(); body=body[body.index(nb[0])+1:]
    budget=cur_budget if cur_th==th else (f"Teilhaushalt {th} {mth.group(2).strip()}" if mth else None)
    stats['produkte'].add(pnr)
    sec,ueb,buf=(last['sec'],last['ueb']+' (Forts.)',[]) if last.get('pnr')==pnr else ('Sonstiges','(ohne Überschrift)',[])
    def fl():
        if buf: rec('Plan',PDF,p['seite'],'Produkt',sec,ueb,'\n'.join(buf),th=th,budget=budget,pnr=pnr,pname=pname)
    for ln in body:
        s=ln.strip(); hit=None
        for rx,ab in SECTRE:
            if rx.match(s): hit=ab; break
        if s.startswith('Kennzahlen') and len(s)<60: hit='Kennzahlen'
        if hit:
            fl(); buf=[]; sec=hit; ueb=s
        else: buf.append(ln.rstrip())
    fl()
    last.update(pnr=pnr,sec=sec,ueb=ueb.replace(' (Forts.)',''))
print('Budgetseiten',stats['budget'],'Produkte',len(stats['produkte']),'Zahlenseiten übersprungen',stats['skip'],file=sys.stderr)

# ---- Nachtrag 1
PDF2='2020_NT1_Haushaltsplan.pdf'
vb2=find(nt, r'Vorbericht\s*\n\s*zum 1\. Nachtragshaushaltsplan')
cur=None; ntb={'b':None}
for p in nt[vb2-1:]:
    if p['seite']>40: break
    if not p['text'].strip() or re.match(r'\s*\d*\s*$', p['text']): continue
    if not re.search(r'[a-zäöü]{4} [a-zäöü]{3}', p['text']): continue
    lines=strip_pnum(p['text'].split('\n'))
    buf=[]
    def fl2():
        if buf:
            mb=re.match(r'Teilbudget (\d+)\s*[–-]\s*(.*)',cur or '')
            mam=re.match(r'(\d{2}-\d)\s*[–-]?\s*(.*)',cur or '')
            th = f"{int(mb.group(1)):02d}" if mb else (mam.group(1)[:2] if mam else None)
            if mb: ntb['b']=cur
            rec('Nachtrag',PDF2,p['seite'],'Amt' if mam else ('Budget' if mb else 'Vorbericht'),'Erlaeuterung',cur or 'Vorbericht zum 1. Nachtragshaushaltsplan 2020','\n'.join(buf),
                th=th, budget=(cur if mb else (ntb['b'] if mam and ntb['b'] and ntb['b'].startswith('Teilbudget '+str(int(th))+' ') else None)), amt=(cur if mam else None))
    for ln in lines:
        s=ln.strip()
        if re.match(r'^(Teilbudget \d+\s*[–-].*|\d{2}-\d\s*[–-]?\s*[A-ZÄÖÜ].{2,60}|[IVX]+\.\s+\S.{0,90}|[IVX]+\.\s+[A-ZÄÖÜ][^\d]{2,90})$', s) and not re.search(r'\d,\d',s):
            fl2(); buf=[]; cur=s
        else: buf.append(ln.rstrip())
    fl2()
# Budgetseiten NT
for p in nt[40:]:
    lines=strip_pnum(p['text'].split('\n'))
    m=re.match(r'\s*Budget (\d+) (.+)', lines[0] if lines else '')
    if (m and 'Produktgruppe' in p['text']):
        cb=f"Budget {m.group(1)} {m.group(2).strip()}"; ct=f"{int(m.group(1)):02d}"
        rec('Nachtrag',PDF2,p['seite'],'Budget','Beschreibung',cb,'\n'.join(lines),th=ct,budget=cb)
    elif lines and lines[0].startswith('Produktgruppe'):
        rec('Nachtrag',PDF2,p['seite'],'Budget','Beschreibung',cb+' (Forts.)','\n'.join(lines),th=ct,budget=cb)
# ---------------------------------------------------------------------------
# Teil B: Tabellen und Abbildungen im Textteil (Folgeauftrag 16.12.2026)
# ---------------------------------------------------------------------------
import subprocess, collections
def md_table(rows):
    rows = [[re.sub(r'\s+', ' ', (c or '')).strip().replace('|', '/') for c in r] for r in rows]
    rows = [r for r in rows if any(r)]
    if len(rows) < 2: return None
    n = max(len(r) for r in rows)
    rows = [r + [''] * (n - len(r)) for r in rows]
    # leere Spalten entfernen
    keep = [j for j in range(n) if any(r[j] for r in rows)]
    rows = [[r[j] for j in keep] for r in rows]
    if len(keep) < 2: return None
    out_ = ['| ' + ' | '.join(rows[0]) + ' |', '|' + '---|' * len(keep)]
    out_ += ['| ' + ' | '.join(r) + ' |' for r in rows[1:]]
    return '\n'.join(out_)

def ctx_for(dok, seite, probe, above=None):
    cands = [r for r in out if r['dokument'] == dok and r['seite'] == seite and r['abschnitt'] not in ('Tabelle', 'Abbildung')]
    if above:
        for r in cands:
            if r['ueberschrift'] == above: return r
        for r in cands:
            if above in r['text']: return r
    for r in cands:
        if probe and probe in re.sub(r'\s+', ' ', r['text']): return r
    return cands[0] if cands else None

def add_tab(dok, pdf, seite, ueb, text, ab='Tabelle', ebene='Vorbericht', probe=None, above=None, **kw):
    c = ctx_for(dok, seite, probe, above)
    f = dict(th=None, budget=None, pnr=None, pname=None)
    if c and (c['ebene'] == ebene or (ebene == 'Vorbericht' and c['ebene'] in ('Budget', 'Amt'))):
        f = dict(th=c['th'], budget=c['budget'], pnr=c['produkt_nr'], pname=c['produkt_name'])
    f.update(kw)
    rec(dok, pdf, seite, ebene, ab, ueb, text, th=f['th'], budget=f['budget'], amt=(c['amt'] if c else None), pnr=f['pnr'], pname=f['pname'])

ntab = collections.Counter()
def tables_flat(path, dok, pdf, rng, ebene='Vorbericht'):
    with pdfplumber.open(path) as doc:
        for s_ in rng:
            pg = doc.pages[s_ - 1]
            for t in pg.find_tables():
                rows = t.extract()
                md = md_table(rows)
                if not md: continue
                first = next((re.sub(r'\s+', ' ', c).strip() for r in rows for c in r if c and c.strip()), '')
                # Überschrift: Textzeile direkt über der Tabelle, sonst Kopfzeile
                above = pg.crop((pg.bbox[0], max(pg.bbox[1], t.bbox[1] - 40), pg.bbox[2], max(pg.bbox[1] + 1, t.bbox[1]))).extract_text() or ''
                above = [l.strip() for l in above.split('\n') if l.strip()]
                ueb = (above[-1] if above else first)[:150]
                add_tab(dok, pdf, s_, ueb, md, ebene=ebene, probe=first[:30], above=(above[-1] if above else None))
                ntab[(dok, ebene)] += 1

def tables_rotated(path, dok, pdf, rng):
    for s_ in rng:
        txt = subprocess.run(['pdftotext', '-layout', '-f', str(s_), '-l', str(s_), path, '-'], capture_output=True, text=True).stdout
        txt = '\n'.join(l.rstrip() for l in txt.replace('\f', '').split('\n')).strip('\n')
        if not txt.strip(): continue
        ueb = re.sub(r'\s{2,}', ' – ', next(l.strip() for l in txt.split('\n') if l.strip()))[:150]
        rec(dok, pdf, s_, 'Vorbericht', 'Tabelle', ueb, '```\n' + txt + '\n```')
        ntab[(dok, 'Anlage')] += 1


P1 = 'raw/pdf/2020_Beschluss_HH-Plan.pdf'; P2 = 'raw/pdf/2020_NT1_Haushaltsplan.pdf'
tables_flat(P1, 'Plan', PDF, range(4, 67))          # Teil I und Vorbericht
tables_rotated(P1, 'Plan', PDF, range(67, 99))       # Anlagen 1-4 zum Vorbericht (Querformat)
tables_flat(P2, 'Nachtrag', PDF2, range(9, 28))      # Vorbericht 1. NT
tables_rotated(P2, 'Nachtrag', PDF2, range(29, 64))  # Anlagen zum Vorbericht 1. NT (Querformat)
# Kennzahlen der Produktblätter: bereits wörtlich als abschnitt 'Kennzahlen' erfasst. Die Tabellenerkennung verschiebt dort
# Spalten (z. B. 21611, PDF S. 351: 6 Werte, Tabelle nur 5), deshalb bewusst keine zweite Fassung als 'Tabelle'.

# Abbildungen (Seitenrender gesichtet; Werte aus Beschriftung/Datentabelle bzw. abgelesen)
ABB = [
 ('Plan', PDF, 6, None, 'Karte: Städte und Gemeinden/Verbandsgemeinde des Landkreises Saalekreis',
  'Karte der Gemeindegrenzen mit Beschriftung: Wettin-Löbejün, Petersberg, Salzatal, Landsberg, Teutschenthal, Kabelsketal, Goethestadt Bad Lauchstädt, Schkopau, Querfurt, Weida-Land (farbig hervorgehoben), Mücheln (Geiseltal), Merseburg, Braunsbedra, Leuna, Bad Dürrenberg. Keine Zahlenwerte.'),
 ('Plan', PDF, 22, None, 'Liniendiagramm Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad (Prozent) [aus Grafik abgelesen]',
  'Achse x: Eröffnungsbilanz, 2010, 2011, 2012, 2013, 2014, 2015, 2016; Achse y: Prozent 0–80.\nEigenkapitalquote I (steigend): ca. 55 · 57 · 58 · 61 · 63 · 65 · 66 · 68\nFremdkapitalquote (fallend): ca. 43 · 41 · 39 · 35 · 34 · 32 · 31 · 30\nVerschuldungsgrad (fallend): ca. 78 · 72 · 66 · 56 · 53 · 48 · 45 · 43\nAbgelesene Näherungswerte (± 2 Prozentpunkte), keine Datentabelle im Plan.'),
 ('Plan', PDF, 23, None, 'Kreisdiagramm Erträge 2020',
  'Segmente: Zuwendungen und allgemeine Umlagen (größter Anteil), Steuern und ähnliche Abgaben, Sonstige Transfererträge, Öffentlich-rechtliche Leistungsentgelte, Privatrechtl. Leistungsentgelte, Kostenerstattungen und -umlagen, Sonstige ordentliche Erträge, Finanzerträge. Werte: siehe Tabelle „Erträge“ S. 22 (Spalte Erträge 2020).'),
 ('Plan', PDF, 23, None, 'Kreisdiagramm Aufwendungen 2020',
  'Segmente: Transferaufwendungen (größter Anteil), Sonstige ordentliche Aufwendungen, Personalaufwendungen, Aufwendungen für Sach- und Dienstleistungen, Bilanzielle Abschreibungen, Zinsen und sonstige Finanzaufwendungen. Werte: siehe Tabelle „Aufwendungen“ S. 23 (Spalte Aufwendungen 2020).'),
 ('Plan', PDF, 30, None, 'Abbildung 3 – altersbedingte Personalabgänge (Personalabgang durch Erreichen der Regelaltersgrenze)',
  'Säulendiagramm mit Trendlinie, Anzahl der ausscheidenden Mitarbeiter, Werte laut Datentabelle der Grafik:\n| Jahr | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n| altersbedingte Personalabgänge | 20 | 19 | 6 | 19 | 35 | 43 | 21 | 27 | 20 | 27 | 21 | 27 | 37 |'),
 ('Plan', PDF, 41, '04', 'Liniendiagramm Schülerbeförderung: Beförderungskosten, private Fahrtkosten, Gesamt (Ist 2016 – Plan 2020)',
  'Stellt die Tabelle „Schülerbeförderung“ (TEUR) auf derselben Seite dar; Achse in EUR 0–10.000.000. Werte siehe Tabelle.'),
] + [('Plan', PDF, s_, '07', t_, 'Diagramme „Fallbestand“ (Linien) und „Aufwendungen“ (Säulen) zu ambulanten Hilfen, stationären Hilfen und Pflegekindern bzw. Hilfeart der Seite; stellen die Tabelle darüber dar. Werte siehe Tabelle.')
      for s_, t_ in [(57, 'Diagramme Hilfe zur Erziehung: Fallbestand und Aufwendungen'), (58, 'Diagramme Fallbestand und Aufwendungen'),
                     (59, 'Diagramme Fallbestand und Aufwendungen'), (60, 'Diagramme Fallbestand und Aufwendungen')]] + [
 ('Plan', PDF, 61, '07', 'Tabelle UMA-Kennzahlen (als Bild eingefügt) [aus Grafik abgelesen]',
  '| Kennzahl | Dez. 15 | Mai. 16 | Dez. 16 | Mai. 17 | Dez. 17 | Mai. 18 | Dez. 18 | Mai. 19 |\n|---|---|---|---|---|---|---|---|---|\n'
  '| Inobhutnahmen §42 kumuliert | 23 | 96 | 163 | 17 | 30 | 8 | 13 | 6 |\n| Inobhutnahmen §42a | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |\n'
  '| Heimunterbringung / Betreutes Wohnen §§ 27/34 | 2 / 2 | 52 / 1 | 90 / 6 | 61 / 16 | 50 / 17 | 32 / 11 | 26 / 8 | 22 / 0 |\n'
  '| Hilfen für junge Volljährige / Betreutes Wohnen §§ 41/34 | 0 | 0 / 1 | 1 / 5 | 4 / 10 | 1 / 8 | 2 / 20 | 3 / 3 | 1 / 5 |\n'
  '| Tagesgruppe §§ 27/32 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 |\n| Erziehungbeistand §§ 27/30 | 0 | 3 | 9 | 4 | 1 | 0 | 0 | 0 |\n'
  '| Nachbetreuung junge Volljährige | 0 | 0 | 0 | 7 | 4 | 6 | 2 | 8 |\n'
  '| Intensive sozialpädagogische Einzelbetreuung § 35 minderj. / vollj. | 0 | 2 / 0 | 1 / 0 | 0 | 0 | 0 | 1 | 1 |\n'
  '| Sozialpädagogische Familien-Hilfe §§ 27/31 |  |  | 1 | 2 | 2 | 0 | 0 |  |'),
 ('Plan', PDF, 64, '09', 'Liniendiagramm Abfallmengen 2011–2018 (Tonnen) [aus Grafik abgelesen]',
  'Reihen (Werte 2011 · 2012 · 2013 · 2014 · 2015 · 2016 · 2017 · 2018, abgelesen ± 300 t):\nRestabfall: 28.500 · 27.000 · 24.800 · 24.600 · 24.500 · 24.400 · 21.400 · 21.200\nBaum- und Strauchschnitt: 10.300 · 13.500 · 13.700 · 15.600 · 15.200 · 15.400 · 14.800 · 13.400\nAltpapier / Pappe: 11.600 · 10.500 · 10.400 · 10.200 · 10.200 · 10.400 · 10.200 · 10.100\n„gelbe Tonne“: 9.000 · 9.000 · 9.200 · 9.400 · 9.700 · 9.800 · 9.300 · 9.000\nSperrmüll: 8.800 · 8.600 · 8.600 · 8.800 · 8.700 · 8.900 · 8.300 · 9.100\nBioabfall: 3.100 · 2.900 · 2.800 · 2.900 · 2.800 · 2.800 · 3.200 · 3.300'),
 ('Nachtrag', PDF2, 22, '07', 'Tabelle Kennzahlen Hilfen zur Erziehung, Jahr / Mittelwerte 2015–2020 (als Bild eingefügt) [aus Grafik abgelesen]',
  '| Kennzahlen | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 (31.05.20) |\n|---|---|---|---|---|---|---|\n'
  '| Erziehungsbeistand / Betreuungshelfer | 84 | 77 | 78 | 88 | 89 | 95 |\n| Sozialpäd. Familienhilfe | 187 | 194 | 186 | 187 | 205 | 213 |\n'
  '| Triple P / Clearing / AFT | 17 | 12 | 8 | 9 | 18 | 24 |\n| Vollzeitpflege / minderj. Pflegekinder | 187 | 181 | 225 | 227 | 224 | 230 |\n'
  '| Tagesgruppe | 39 | 45 | 43 | 42 | 44 | 46 |\n| Heimerziehung / sonst. betreute Wohnform - Minderjährige | 123 | 115 | 114 | 140 | 149 | 156 |\n'
  '| Intensive sozialp. Einzelbetreuung | 3 | 5 | 5 | 3 | 4 | 4 |\n| Vollzeitpflege / vollj. Pflegekinder | 4 | 9 | 12 | 13 | 17 | 18 |\n'
  '| ambul. Eingliederungshilfe - seel. Behinderte | 59 | 53 | 42 | 75 | 94 | 96 |\n| stationäre Eingliederungshilfe - seel. Behinderte | 20 | 16 | 22 | 26 | 35 | 37 |\n'
  '| Betreuungshelfer / Nachbetreuung - Volljährige | 9 | 1 | 12 | 15 | 17 | 12 |\n| Heimerziehung / sonst. betreute Wohnform - Volljährige | 4 | 4 | 6 | 5 | 6 | 8 |\n'
  '| Gemeinsame Wohnform für Mütter/Väter + Kinder stationär | 13 | 16 | 17 | 14 | 19 | 20 |\n| Gemeinsame Wohnform für Mütter/Väter + Kinder ambulant |  |  | neu ab 2018 | 9 | 4 | 5 |'),
 ('Nachtrag', PDF2, 22, '07', 'Tabelle Kennzahlen Inobhutnahmen, Jahr / Mittelwerte 2015–2020 (als Bild eingefügt) [aus Grafik abgelesen]',
  '| Kennzahlen | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 (31.05.20) |\n|---|---|---|---|---|---|---|\n'
  '| Inobhutnahmen Heim | 62 | 38 | 46 | 68 | 80 | 35 |\n| Inobhutnahme Pflegefamilie | 17 | 24 | 9 | 9 | 15 | 1 |'),
]
ABB_PRODUKT = {41: ('24111', 'Schülerbeförderung'), 57: ('36331', 'Hilfen zur Erziehung'), 58: ('36341', 'Hilfen für junge Volljährige, Inobhutnahme'),
               59: ('36341', 'Hilfen für junge Volljährige, Inobhutnahme'), 60: ('36343', 'Eingliederungshilfen für seelisch behinderte Kinder und'),
               61: ('36332', 'Hilfen für unbegleitete minderjährige Flüchtlinge (UMA)'), 64: ('53710', 'Abfallwirtschaft')}
for dok, pdf, s_, th_, ueb, txt in ABB:
    ab = 'Tabelle' if ueb.startswith('Tabelle') else 'Abbildung'
    pn_, pna_ = ABB_PRODUKT.get(s_, (None, None)) if dok == 'Plan' else (None, None)
    rec(dok, pdf, s_, 'Vorbericht', ab, ueb, txt, th=th_, pnr=pn_, pname=pna_)
    ntab[(dok, ab)] += 1
print('Tabellen/Abbildungen', dict(ntab), file=sys.stderr)

# Einheitliche Feldauslegung (SCHEMA_EINHEITLICH, Referenz PR #229)
for r in out:
    if r['ebene'] in ('Budget','Amt'):
        r['ebene'] = 'Teilhaushalt' if r['abschnitt']=='Beschreibung' else 'Vorbericht'
    if r['amt']:
        m = re.match(r'(\d{2}-\d)\s*[–-]?\s*(.*)', r['amt'])
        r['budget'] = m.group(1); r['amt'] = m.group(2).strip() or None
        # Überschriften mit Zeilenumbruch bzw. angehängter Tabellenzeile (NT S. 13, 19-21), Name wie gedruckt vervollständigt
        r['amt'] = {'Stabstelle Soziale': 'Stabstelle Soziale Steuerung', 'Grundsicherung für': 'Grundsicherung für Arbeitsuchende',
                    'IT Miete & Wartung keine Ergebnisse,': 'IT Miete & Wartung'}.get(r['amt'], r['amt'])
    else:
        r['budget'] = r['th']
    if r['th'] == '99': r['th'] = None  # Querbudget: th null, budget bleibt 99-x
    for k,v in r.items():
        if v == '': r[k] = None
with open('data/texte/texte_2020.jsonl','w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
from collections import Counter
print(Counter((r['dokument'],r['ebene'],r['abschnitt']) for r in out), len(out), file=sys.stderr)
