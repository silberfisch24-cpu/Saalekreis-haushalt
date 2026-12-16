#!/usr/bin/env python3
"""Verwaltungstexte HH 2024 (Kurzfassung Teil I) -> data/texte/texte_2024.jsonl.
Aufruf aus dem Repo-Root: python3 -I data/texte/build_texte_2024.py   (Laufzeit ca. 40 s)
Doku: data/texte/README_2024.md"""
import pdfplumber, json, re, collections
SRC='raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf'
PDF='2024_Beschluss_HH-Plan_Kurzfassung.pdf'
OUT='data/texte/texte_2024.jsonl'
# Schritt 1: Zeilen mit Schriftart und -größe
L=[]
with pdfplumber.open(SRC) as p:
  for n,pg in enumerate(p.pages,1):
    for l in pg.extract_text_lines():
      ch=[c for c in l['chars'] if c['text'].strip()]
      if not ch: continue
      fc=collections.Counter(c['fontname'] for c in ch).most_common(1)[0][0]
      sz=round(collections.Counter(round(c['size'],1) for c in ch).most_common(1)[0][0],1)
      L.append({'s':n,'f':fc,'z':sz,'t':l['text'],'x':round(l['x0']),'top':round(l['top'])})
# Schritt 2: Abschnitte
recs=[]
def rec(seite,ebene,th,budget,amt,pnr,pname,abschnitt,ub,lines):
    t=join(lines)
    if len(t.strip())<3: return
    recs.append(dict(jahr=2024,dokument="Kurzfassung",quelle_pdf=PDF,seite=seite,ebene=ebene,th=th,budget=budget,amt=amt,
        produkt_nr=pnr,produkt_name=pname,abschnitt=abschnitt,ueberschrift=ub,text=t))
def join(lines):
    out=''
    for s in lines:
        s=s.strip()
        if not s: continue
        if not out: out=s; continue
        if re.search(r'[a-zäöüß]-$',out) and re.match(r'[a-zäöüß]',s): out=out[:-1]+s   # Silbentrennung
        elif out.endswith('-') and re.match(r'[a-zäöüß]',s): out=out[:-1]+s
        elif re.match(r'^[-•]\s',s) or re.match(r'^[]',s): out+='\n'+s
        else: out+=' '+s
    return out.replace('','•').replace('','►').replace('','→').replace('','▪')
bypage={}
for l in L: bypage.setdefault(l['s'],[]).append(l)
def body(p):  # ohne Seitenzahl-Kopf
    ls=bypage.get(p,[])
    return [l for l in ls if not (l['t'].strip()==str(p))]
# 1) Seiten 5-16: allgemeine Teile
VB=[(5,8,'Allgemeine Angaben zum Landkreis Saalekreis','Beschreibung'),(9,10,'Haushaltssatzung des Landkreises Saalekreis für das Haushaltsjahr 2024','Rechtsbindung'),
    (11,14,'Budgetierungsrichtlinie','Auftragsgrundlage'),(15,16,'Berechtigungsbudgets','Auftragsgrundlage')]
for a,b,ub,ab in VB:
    for p in range(a,b+1):
        rec(p,'Vorbericht',None,None,None,None,None,ab,ub,[l['t'] for l in body(p)])
# 2) Vorbericht + Erläuterungen zu den Budgets, Seiten 19-83
NUMTAIL=re.compile(r'(?:\s-?[\d.]+(?:,\d+)?%?){2,}\s*$')
def is_table(l):
    t=l['t'].strip()
    if l['z']<7.4: return True
    if l['z']<9:
        if l['f'].endswith('+F2') or re.search(r'(Ergebnis|Plan|Ist) 20\d\d|Produkt/Bezeichnung|^darunter:?$',t): return True
        w=t.split()
        if len(w)>1 and len(set(w))<=len(w)/2: return True
    if l['f'].endswith('+F1') or l['f'].endswith('+F6'): return True       # Diagrammbeschriftungen
    if re.match(r'^(in EUR|-?T?EUR-?|EUR|Pos\.|Kennzahlen|Ist \d{4}|Ergebnis \d{4}|Plan \d{4})',t) and len(t)<120 and (re.search(r'\d{4}',t) or len(t)<8) and not re.search(r'[a-zäöüß]{4,}\s+\S{3,}',t): return True
    if NUMTAIL.search(t) and len(re.sub(r'[\d.,%\s-]','',t))<70: return True
    if re.fullmatch(r'[-\d.,%\s]+',t): return True
    return False
ctx=dict(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None)
ub='Vorbericht zum Haushaltsplan 2024'; ab='Erlaeuterung'; cur=[]; curpage=19; pending_amt=None
def flush():
    global cur
    if cur: rec(curpage,ctx['ebene'],ctx['th'],ctx['budget'],ctx['amt'],ctx['pnr'],ctx['pname'],ab,ub,cur)
    cur=[]
def abschnitt_for(h):
    h2=h.lower()
    if re.search(r'personal|stellen',h2): return 'Personal'
    if re.search(r'investition|anlagevermögen|verpflichtungsermächt|baumaßnahm',h2): return 'Investitionen'
    if re.search(r'kennzahl|fallzahl',h2): return 'Kennzahlen'
    return 'Erlaeuterung'
for p in range(19,84):
    ls=body(p); i=0
    flush(); curpage=p
    while i<len(ls):
        l=ls[i]; t=l['t'].strip()
        m_tb=re.match(r'^Teilbudget\s+0?(\d+)\s*[–-]\s*(.+)$',t)
        m_qb=re.match(r'^Querbudget\s+(99-\d+)\s+(.+)$',t)
        m_amt=re.match(r'^(\d\d)(?:-(\d))?\s+(?:[–-]\s*)?([A-ZÄÖÜ].+)$',t) if (l['z']<8 and l['f'].endswith('+F2') and 'Zuschuss/' not in t) else None
        m_pr=re.match(r'^(?:[]\s*)?Produkt(?:e)?\s+(\d{5})(?:\s*(?:und|,|/)\s*\d{5})*\s*[–-]\s*(.+)$',t)
        m_pr2=re.match(r'^(?:[]\s*)?(\d{5})\s*[–-]\s*([A-ZÄÖÜ].{3,})$',t) if l['z']>=9 and len(t)<110 and not t.endswith('.') else None
        if t.startswith('Erläuterungen zu den Budgets'):
            flush(); ub=t; ab='Erlaeuterung'; i+=1; continue
        if m_tb:
            flush(); nr=m_tb.group(1).zfill(2)
            ctx.update(ebene='Budget',th=nr,budget=nr,amt=None,pnr=None,pname=None); ub=t; ab='Erlaeuterung'; i+=1; continue
        if m_qb:
            flush(); ctx.update(ebene='Budget',th=None,budget=m_qb.group(1),amt=None,pnr=None,pname=None); ub=t; ab='Personal' if 'Personal' in t else 'Erlaeuterung'; i+=1; continue
        if m_amt:
            flush(); name=m_amt.group(3); j=i+1
            while j<len(ls) and ls[j]['z']<8 and not re.match(r'^(Erträge|Aufwendungen|Budget|in EUR)',ls[j]['t']) and not NUMTAIL.search(ls[j]['t']) :
                name+=' '+ls[j]['t'].strip(); j+=1
            name=re.sub(r'(\w)- (\w)',lambda m: m.group(1)+('-' if m.group(2).isupper() or m.group(2) in 'u' else '')+(' ' if m.group(2) in 'u' else '')+m.group(2),name)
            name=re.sub(r'\s*\(in EUR\).*$','',name).strip()
            code=m_amt.group(1)+('-'+m_amt.group(2) if m_amt.group(2) else '')
            if code.startswith('99'):
                ctx.update(ebene='Budget',th=None,budget=code,amt=None,pnr=None,pname=None)
                if ub.startswith('Querbudget '+code): i=j; continue
                ub=code+' '+name; ab='Personal' if 'Personal' in name else 'Erlaeuterung'; i=j; continue
            ctx.update(ebene='Amt',th=m_amt.group(1),budget=code,amt=name,pnr=None,pname=None); ub=code+' '+name; ab='Erlaeuterung'; i=j; continue
        pr=m_pr or m_pr2
        if pr:
            nrs=[pr.group(1)]; names=[pr.group(2).strip()]; heads=[t]; j=i+1
            while j<len(ls) and ls[j]['f']==l['f'] and l['f']!='CIDFont+F3' and len(ls[j]['t'])<90 and not is_table(ls[j]):
                tj=ls[j]['t'].strip(); mj=re.match(r'^(?:[\uf0b7\uf0d8\uf0a7]\s*)?Produkt\s+(\d{5})\s*[–-]\s*(.+)$',tj)
                if mj: nrs.append(mj.group(1)); names.append(mj.group(2).strip()); heads.append(tj)
                elif re.match(r'^(\d{5})',tj): break
                else: names[-1]+=' '+tj; heads[-1]+=' '+tj
                j+=1
            flush(); ctx.update(ebene='Produkt',pnr=', '.join(nrs),pname=' / '.join(names)); ub=' / '.join(h.lstrip('\uf0d8\uf0b7\uf0a7 ').strip() for h in heads); ab='Erlaeuterung'; i=j; continue
        if is_table(l): i+=1; continue
        bold = not l['f'].endswith('+F3') and l['z']>=9.2 and not l['f'].endswith('+F10')
        if bold and re.match(r'^(Der|Die|Das|Dies|Dieser|Es|Im|In)\s',t) and len(t)>30: bold=False
        if bold and re.match(r'^(I|II|III|IV|V)\.\s',t):
            flush(); ctx.update(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None)
        if bold and len(t)<90 and not re.match(r'^[-•]',t) and not t.endswith(('.',',')) and re.match(r'^[]?\s*[A-ZÄÖÜIV§0-9]',t):
            flush(); ub=t.lstrip(' ').strip(); ab=abschnitt_for(ub) if ctx['ebene']!='Budget' or not ctx['budget'] or not ctx['budget'].startswith('99') else 'Personal'; i+=1; continue
        t=re.sub(r'^(Fallbestand\s*)+(in\s*$)?','',t).strip()
        if t: cur.append(t)
        i+=1
    flush()
# 3) Teilhaushalt-Deckblätter 273-313
TH=[(273,273),(277,277),(281,281),(285,287),(291,291),(295,297),(301,302),(305,305),(309,310),(313,313)]
for a,b in TH:
    head=body(a)[0]['t'].strip()
    m=re.match(r'Budget\s+(\d+)\s+(.+)',head); nr=m.group(1).zfill(2)
    title=head
    if body(a)[1]['z']==body(a)[0]['z'] and not body(a)[1]['t'].startswith('Produkt'): title+=' '+body(a)[1]['t'].strip()
    title=title.replace('- ','-') if title.endswith('-') else title.replace('Verkehrs- angelegenheiten','Verkehrsangelegenheiten').replace('Lebensmittel- überwachung','Lebensmittelüberwachung')
    for p in range(a,b+1):
        rec(p,'Teilhaushalt',nr,nr,None,None,None,'Beschreibung',title,[l['t'] for l in body(p)])
# Feldauslegung nach /mnt/project-files/texte/SCHEMA_EINHEITLICH.md (Vorgabe P, Referenz PR #229)
for r in recs:
    if r['ebene'] in ('Budget','Amt','Produkt'): r['ebene']='Vorbericht'   # Fundort: Vorbericht S. 19-83
    if r['produkt_nr']: r['produkt_nr']=r['produkt_nr'].replace(', ','; ')
    if r['produkt_name']: r['produkt_name']=r['produkt_name'].replace(' / ','; ')
    if r['budget']=='99-1': r['amt']='Personal'
    if r['budget']=='99-8': r['amt']='IT Miete & Wartung'
    for k,v in r.items():
        if v=='': r[k]=None
with open(OUT,'w') as f:
    for r in recs: f.write(json.dumps(r,ensure_ascii=False)+'\n')
print(len(recs))
