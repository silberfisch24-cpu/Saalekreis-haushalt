"""Verwaltungstexte HH 2021 -> data/texte/texte_2021.jsonl (Schema: /mnt/project-files/texte/SCHEMA_EINHEITLICH.md, README_2021.md).
Aufruf aus Repo-Root: python3 -I data/texte/build_texte_2021.py"""
import re, json, pdfplumber, collections
import pathlib
R=str(pathlib.Path(__file__).resolve().parents[2])+'/'
PDF='raw/pdf/2021_Beschluss_HH-Plan_Teil-I.pdf'
TXT='raw/text/2021_Entwurf_HH-Plan_Textfassung.txt'
out=[]
def rec(dok,q,seite,ebene,abschnitt,ueb,text,th=None,budget=None,amt=None,pnr=None,pname=None):
    text=text.strip()
    if not text: return
    out.append(dict(jahr=2021,dokument=dok,quelle_pdf=q.split('/')[-1],seite=seite,ebene=ebene,th=th,budget=budget,amt=amt,
        produkt_nr=pnr,produkt_name=pname,abschnitt=abschnitt,ueberschrift=ueb,text=text))
pdf=pdfplumber.open(R+PDF)
# ---------- Vorbericht S. 21-74 (Beschluss) ----------
def plines(pg):
    ws=pg.extract_words(extra_attrs=['fontname'],keep_blank_chars=False,use_text_flow=True)
    rows=collections.OrderedDict()
    for w in ws:
        k=round(w['top']/3)
        rows.setdefault(k,[]).append(w)
    res=[]
    for k in sorted(rows):
        r=sorted(rows[k],key=lambda w:w['x0'])
        t=' '.join(w['text'] for w in r)
        bold=all('Bold' in w['fontname'] or 'bold' in w['fontname'].lower() for w in r)
        res.append((t,bold,r[0]['top']))
    return res
cur=None; ctx=dict(budget=None,amt=None,pnr=None,pname=None)
NUM=re.compile(r'\d{1,3}(\.\d{3})+(,\d+)?|\d,\d|\d{4} \d{4}')
AMT=re.compile(r'(?:^|Plan 2021 )(\d{2}-\d)\s*[–-]?\s*([A-ZÄÖÜ].*)$')
def flush():
    if cur and cur['text'].strip():
        rec('Plan',PDF,cur['seite'],'Vorbericht',cur['ab'],cur['ueb'],cur['text'],budget=cur['budget'],amt=cur['amt'],pnr=cur['pnr'],pname=cur['pname'])
def abschnitt_of(h):
    hl=h.lower()
    if 'personal' in hl or 'stellen' in hl: return 'Personal'
    if 'investition' in hl: return 'Investitionen'
    if 'grund- und kennzahlen' in hl: return 'Kennzahlen'
    return 'Erlaeuterung'
def newsec(pno,h):
    global cur
    flush()
    cur=dict(seite=pno,ueb=h,text='',ab=abschnitt_of(h),**ctx)
for pno in range(21,75):
    pg=pdf.pages[pno-1]
    for t,bold,top in plines(pg):
        t=t.strip()
        if top<60 and re.fullmatch(r'\d{1,3}',t): continue
        ma=AMT.search(t) if bold else None
        if bold and re.match(r'(I|II|III|IV|V)\. ',t):
            ctx.update(budget=None,amt=None,pnr=None,pname=None); newsec(pno,t); continue
        mtb=re.match(r'(?:Teilbudget|Budget)\s+(\d+)\s*[–-]',t) if bold else None
        if mtb:
            ctx.update(budget='%02d'%int(mtb.group(1)),amt=None,pnr=None,pname=None); newsec(pno,t); continue
        mq=re.match(r'Querbudget (99-\d+)',t) if bold else None
        if mq:
            ctx.update(budget=mq.group(1),amt=re.sub(r'^Querbudget 99-\d+\s*','',t).strip() or None,pnr=None,pname=None); newsec(pno,t); continue
        if ma and not NUM.search(ma.group(2)):
            ctx.update(budget=ma.group(1),amt=ma.group(2).strip(' –-'),pnr=None,pname=None); newsec(pno,t); continue
        m4=re.match(r'(\d{2}) – (Amt .+)$',t) if bold else None
        if m4:
            ctx.update(budget=m4.group(1),amt=m4.group(2),pnr=None,pname=None); newsec(pno,t); continue
        mp=re.match(r'(?:Produkt )?(\d{5})\s*[–-]\s*(.+)$',t) if bold else None
        if mp:
            ctx.update(pnr=mp.group(1),pname=mp.group(2)); newsec(pno,t); continue
        if bold and len(t)>3 and len(t)<140 and not NUM.search(t) and re.match(r'[A-ZÄÖÜ]',t) and not re.search(r'\d\s*$',t):
            if cur and cur['text']=='' and cur['seite']==pno:
                cur['ueb']+=' '+t
                m2=AMT.search(cur['ueb'])
                if cur['amt'] and m2 and cur['amt']!='Personal':
                    cur['amt']=ctx['amt']=m2.group(2).strip(' –-')
                continue
            newsec(pno,t); continue
        if cur is None: cur=dict(seite=pno,ueb='Vorbericht',text='',ab='Erlaeuterung',**ctx)
        cur['text']+=t+'\n'
flush()
nv=len(out)
# ---------- Budget-Deckblätter S. 259-301 (Beschluss) ----------
thname={}
blast=None
for pno in range(259,302):
    t=pdf.pages[pno-1].extract_text() or ''
    if 'Teilergebnisplan' in t or 'Teilfinanzplan' in t: continue
    if 'Produktgruppe' not in t and not re.search(r'^Budget',t,re.M): continue
    lines=t.split('\n')
    if re.fullmatch(r'\d{1,3}',lines[0].strip()): lines=lines[1:]
    m=re.match(r'Budget\s+(\d+)\s+(.*)',lines[0])
    if m:
        blast=('%02d'%int(m.group(1)), lines[0].strip())
    rec('Plan',PDF,pno,'Teilhaushalt','Beschreibung',blast[1] if blast else lines[0],'\n'.join(lines),th=blast[0] if blast else None,budget=blast[0] if blast else None)
nb=len(out)-nv
# ---------- Produkte (Entwurf, Textfassung) ----------
L=open(R+TXT,encoding='utf-8').read().split('\n')
pages=[];cur2=[];exp=1
for i,l in enumerate(L):
    s=l.strip(); nxt=L[i+1].strip() if i+1<len(L) else ''
    if re.fullmatch(r'\d{1,3}',s) and nxt=='' and int(s) in (exp,exp+1):
        pages.append((int(s),cur2)); cur2=[]; exp=int(s)+1; continue
    cur2.append(l)
if any(x.strip() for x in cur2): pages.append((exp,cur2))
HEAD={'Produktverantwortung Personaleinsatz':'Personal','Produktverantwortung':'Personal','Produktbeschreibung':'Beschreibung',
 'Auftragsgrundlage':'Auftragsgrundlage','Auftragsgrundlagen':'Auftragsgrundlage','Rechtsbindungsgrad':'Rechtsbindung',
 'Zielgruppe':'Sonstiges','Zielgruppen':'Sonstiges','Ziele':'Ziele','Erläuterungen':'Erlaeuterung','Erläuterung':'Erlaeuterung'}
prodre=re.compile(r'^Produkt (\d{2})-(\d{5})\b\s*(B\d{2})?\s*(.*)$')
seen=set(); prods=set()
for seite,ls in pages:
    txt='\n'.join(ls)
    m=None; thn=None
    for l in ls[:12]:
        mm=prodre.match(l.strip())
        if mm: m=mm
        mt=re.match(r'Teilhaushalt (\d{2}) (.*?)( <DOKMAPKEY\d+>)?$',l.strip())
        if mt: thn=mt.group(2)
    if not m: continue
    if 'Ertrags- und Aufwandsarten' in txt or 'Teilfinanzplan' in txt or 'Einzahlungs- und' in txt: continue
    th,pnr,bud,pname=m.group(1),m.group(2),m.group(3),m.group(4).strip()
    idx=[i for i,l in enumerate(ls) if prodre.match(l.strip())][0]
    if not bud or not pname:
        ti=[i for i,l in enumerate(ls[:idx]) if l.strip().startswith('Teilhaushalt ')]
        pre=' '.join(x.strip() for x in ls[(ti[-1]+1 if ti else idx):idx]).strip()
        mb=re.match(r'(B\d{2})\s*(.*)',pre)
        if mb: bud=bud or mb.group(1); pre=mb.group(2)
        pname=(pre+' '+pname).strip() if pre else pname
    bud=(bud or 'B'+th)[1:]
    prods.add(pnr)
    body=ls[idx+1:]
    sec=None; buf=[]; ueb=None
    def fl():
        if sec and any(b.strip() for b in buf):
            rec('Entwurf',TXT,seite,'Produkt',sec,ueb,'\n'.join(b.rstrip() for b in buf),th=th,budget=bud,pnr=pnr,pname=pname)
    for l in body:
        s=l.strip()
        if s in HEAD:
            fl(); sec=HEAD[s]; ueb=s; buf=[]; continue
        if re.match(r'^(Grundzahlen|Kennzahlen) Einheit',s):
            fl(); sec='Kennzahlen'; ueb=s.split(' Einheit')[0]; buf=[l]; continue
        if sec is None:
            sec='Sonstiges'; ueb='Fortsetzung'
        buf.append(l)
    fl()
with open(R+'data/texte/texte_2021.jsonl','w',encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o,ensure_ascii=False)+'\n')
c=collections.Counter((o['ebene'],o['abschnitt']) for o in out)
print(len(out),nv,nb,len(prods)); print(c)

