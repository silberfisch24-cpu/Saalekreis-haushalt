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
    for k,v in r.items():
        if v == '': r[k] = None
with open('data/texte/texte_2020.jsonl','w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
from collections import Counter
print(Counter((r['dokument'],r['ebene'],r['abschnitt']) for r in out), len(out), file=sys.stderr)
