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


# =====================================================================================
# Teil 2 (Folgeauftrag 16.12.2026): Tabellen und Abbildungen im Textteil
#   abschnitt "Tabelle": Markdown-Tabelle, Zellen wörtlich
#   abschnitt "Abbildung": Titel + Beschriftung + abgelesene Werte
# Quellen: Vorbericht S. 21-74 und Anlagen 1-4 (S. 75-106) per `pdftotext -layout` (poppler),
# Kennzahlen-/Grundzahlentabellen der Produkte aus der Entwurfs-Textfassung,
# Bild-Tabellen und Grafiken von Hand vom Seitenrender abgelesen (Werte unten fest eingetragen).
# =====================================================================================
import subprocess
def layout(pno):
    return subprocess.run(['pdftotext','-layout','-f',str(pno),'-l',str(pno),R+PDF,'-'],
                          capture_output=True,text=True,check=True).stdout.split('\n')
def md(rows):
    rows=[[c.replace('|','/').strip() for c in r] for r in rows if any(c.strip() for c in r)]
    if not rows: return ''
    n=max(len(r) for r in rows); rows=[r+['']*(n-len(r)) for r in rows]
    out=['| '+' | '.join(rows[0])+' |','|'+'---|'*n]
    out+=['| '+' | '.join(r)+' |' for r in rows[1:]]
    return '\n'.join(out)
GAP=re.compile(r'\S {2,}\S')
def cells(l): return re.split(r' {2,}',l.strip())
AMT_T=re.compile(r'-?\d{1,3}(?:\.\d{3})*(?:,\d+)?%?|-?\d+,\d+%?|-')
def tokens(l):
    """Wortgruppen mit Position. Trennung an >= 2 Leerzeichen; Gruppen aus lauter Beträgen werden
    zusätzlich an Einzelleerzeichen getrennt (ein Betrag je Zelle)."""
    out=[]
    for m in re.finditer(r'\S+(?: \S+)*',l):
        parts=[]
        for x in re.finditer(r'\S+',m.group()):   # „10,95 %“ und „+ 0,50“ bleiben ein Betrag
            st,t=x.start()+m.start(),x.group()
            if parts and (t=='%' and re.search(r'\d$',parts[-1][1]) or parts[-1][1] in ('+','-') and re.match(r'\d',t)):
                parts[-1]=(parts[-1][0],parts[-1][1]+' '+t); continue
            parts.append((st,t))
        if all(AMT_T.fullmatch(t.replace('+ ','').replace('- ','-').replace(' %','%')) for _,t in parts) and any(re.search(r'\d',t) for _,t in parts):
            out+=[(st,st+len(t),t,True) for st,t in parts]
        else:
            out.append((m.start(),m.end(),m.group(),False))
    return out
def grid(lines):
    """Spalten über Wortpositionen: Betragsspalten = Häufungen der rechten Zahlenenden,
    Textspalten = Häufungen der linken Textanfänge; Kopfzeilen werden zu einer Zeile zusammengeführt."""
    lines=[l.rstrip() for l in lines if l.strip()]
    if not lines: return []
    T=[tokens(l) for l in lines]
    isdat=[sum(1 for t in tk if t[3] and not re.fullmatch(r'(19|20)\d\d',t[2]))>=2 or
           (sum(1 for t in tk if t[3])>=1 and len(tk)>=2 and any(not t[3] for t in tk)) for tk in T]
    if not any(isdat): return [cells(l) for l in lines]
    d0=isdat.index(True)
    pos=[k for k,l in enumerate(lines) if re.match(r'\s*\d{1,2}\s{2,}[A-Za-zÄÖÜäöü]',l)]
    if pos and pos[0]<d0: d0=pos[0]
    def cluster(xs,tol):
        xs=sorted(xs); cl=[]
        for x in xs:
            if cl and x-cl[-1][-1]<=tol: cl[-1].append(x)
            else: cl.append([x])
        return [sum(c)/len(c) for c in cl if len(c)>=1]
    data=[T[k] for k in range(d0,len(T))]
    # Betragsspalten: rechte Enden der Zeile mit den meisten Beträgen (Vorlagezeile)
    vorl=max(data,key=lambda tk:sum(1 for t in tk if t[3]))
    num=[t[1] for t in vorl if t[3]]
    txt=cluster([t[0] for tk in data for t in tk if not t[3]],8)
    cols=sorted([('n',x) for x in num]+[('t',x) for x in txt],key=lambda c:c[1])
    def col_of(t):
        if t[3]: cand=[(abs(t[1]-x),i) for i,(k,x) in enumerate(cols) if k=='n']
        else: cand=[(abs(t[0]-x),i) for i,(k,x) in enumerate(cols) if k=='t']
        return min(cand)[1] if cand else 0
    n=len(cols); rows=[]
    ncol=[i for i,(k,x) in enumerate(cols) if k=='n']
    for tk in data:
        r=['']*n; last=-1
        amts=[t for t in tk if t[3]]
        for j,t in enumerate(tk):
            if t[3]:   # Beträge der Reihe nach: nächste freie Betragsspalte rechts der vorigen, Platz für die übrigen lassen
                rest=len([u for u in amts if u[0]>t[0]])
                cand=[i for i in ncol if i>last][:max(1,len([i for i in ncol if i>last])-rest)]
                c=min(cand,key=lambda i:abs(t[1]-cols[i][1])) if cand else col_of(t)
                last=c
            else: c=col_of(t)
            r[c]=(r[c]+' '+t[2]).strip()
        rows.append(r)
    kopf=[]
    if d0>0:
        k=['']*n
        for tk in T[:d0]:
            for t in tk:   # Kopfwort in die Spalte, deren Position seiner Mitte bzw. seinem Ende am nächsten liegt
                mid=(t[0]+t[1])/2
                c=min(range(n),key=lambda i:abs((t[1] if cols[i][0]=='n' else t[0])-cols[i][1]) if cols[i][0]=='n' or t[0]<=cols[i][1]+4 else abs(mid-cols[i][1]))
                k[c]=(k[c]+' '+t[2]).strip()
        kopf=[k]
    # benachbarte Spalten gleicher Art, die nie in derselben Zeile belegt sind, zusammenlegen (verschobene Spalten)
    c=0
    while c+1<n:
        if cols[c][0]==cols[c+1][0] and not any(r[c] and r[c+1] for r in rows):
            for r in rows: r[c]=r[c] or r[c+1]; del r[c+1]
            if kopf: kopf[0][c]=(kopf[0][c]+' '+kopf[0][c+1]).strip(); del kopf[0][c+1]
            del cols[c+1]; n-=1
        else: c+=1
    leer=[c for c in range(n) if all(not r[c] for r in rows)]
    if leer:
        if kopf:
            for c in reversed(leer):
                if c+1<n and kopf[0][c]: kopf[0][c+1]=(kopf[0][c]+' '+kopf[0][c+1]).strip()
        keep=[c for c in range(n) if c not in leer]
        kopf=[[k[c] for c in keep] for k in kopf]; rows=[[r[c] for c in keep] for r in rows]
    return kopf+rows
vb=[o for o in out if o['ebene']=='Vorbericht']
def kontext(pno):
    k=[o for o in vb if o['seite']<=pno]
    return k[-1] if k else None
# --- Tabellen im Vorbericht (Textebene) ---
for pno in range(21,75):
    ls=layout(pno)
    istab=[len(GAP.findall(l))>=2 and re.search(r'\d',l) and not re.fullmatch(r'\s*\d{1,3}\s*',l) for l in ls]
    i=0
    while i<len(ls):
        if not istab[i]: i+=1; continue
        j=i
        while j+1<len(ls) and (istab[j+1] or (ls[j+1].strip()=='' and j+2<len(ls) and istab[j+2]) or
                               (len(GAP.findall(ls[j+1]))>=1 and len(ls[j+1].strip())<60 and j+2<len(ls) and istab[j+2])):
            j+=1
        if sum(istab[i:j+1])>=2:
            # Kopfzeilen oberhalb (kurze Zeilen mit Spaltenabstand)
            h=i
            while h-1>=0 and i-h<6:
                b=h-1
                while b>=0 and not ls[b].strip() and b>h-3: b-=1
                zahl=lambda x: re.fullmatch(r'\s*\d{1,3}(\.\d{3})+\s*|\s*\d\s*',x)
                ueber=next((ls[x] for x in range(b-1,max(b-4,-1),-1) if ls[x].strip()),'')
                achse=zahl(ls[b]) or (re.fullmatch(r'\s*((Ist |Plan )?(19|20)\d\d\s*)+',ls[b]) and zahl(ueber))   # Achsenbeschriftung einer Grafik
                if achse: break   # Achsenbeschriftung einer Grafik darüber: Kopf endet hier
                if b>=0 and ls[b].strip() and not achse and (GAP.search(ls[b]) or len(ls[b].strip())<45) and not re.fullmatch(r'\s*\d{1,3}\s*',ls[b]): h=b
                else: break
            cap=None
            for b in range(h-1,-1,-1):
                s=ls[b].strip()
                if s and not re.fullmatch(r'\d{1,3}',s): cap=s; break
            rows=grid(ls[h:j+1])
            k=kontext(pno)
            rec('Plan',PDF,pno,'Vorbericht','Tabelle',(cap or 'Tabelle')[:200],md(rows),
                budget=k['budget'] if k else None,amt=k['amt'] if k else None,pnr=k['produkt_nr'] if k else None,pname=k['produkt_name'] if k else None)
        i=j+1
# --- Anlagen 1-4 zum Vorbericht (S. 75-106, quer) ---
ANL={1:'Anlage 1 – Erhaltungsaufwand 2020 bis 2024 – Hoch- und Tiefbau',2:'Anlage 2 – Investitionsprogramm 2020 bis 2024 – Hoch- und Tiefbau',
     3:'Anlage 3 – Investitionen bewegliches Anlagevermögen',4:'Anlage 4 – Zuweisungen und Zuschüsse an Vereine und Verbände'}
KOPF_ANL={1:['Produkt / Sachkonto','2020','2021','2022','2023','2024','Maßnahmen'],
          2:['Objekt / Produktsachkonto','2020','2021','2022','2023','2024','Maßnahmen'],
          3:['Bezeichnung','Produkt','Sachkonto','Nachtrag 2020','Finanzplan 2021','Finanzplan 2022','Finanzplan 2023','Finanzplan 2024','Bemerkung'],
          4:['SK','Sonstige Zuschüsse an','Ergebnis 2019','Plan/Nachtrag 2020','Plan 2021','Differenz 2021-2020']}
BETRAG=re.compile(r'^-?\d{1,3}(\.\d{3})*(,\d+)?$|^-?\d+,\d+$')
def anl_zeile(anl,l):
    """Zeile einer Anlage in Spalten: Bezeichnung(en) | n Beträge | Text. None = Zeile ohne Beträge."""
    tok=l.split(); N=4 if anl==4 else 5
    for i in range(len(tok)):
        if anl==3 and (re.fullmatch(r'\d{5,6}',tok[i])): continue
        run=0
        while i+run<len(tok) and run<N and (BETRAG.match(tok[i+run]) if anl in (3,4) else re.fullmatch(r'-?[\d.]+,\d+',tok[i+run])): run+=1
        if run==N or (run>=2 and i+run==len(tok)):
            links,werte,rest=tok[:i],tok[i:i+run]+['']*(N-run),' '.join(tok[i+run:])
            if anl in (1,2): return [' '.join(links)]+werte+[rest]
            if anl==3:
                sk=links.pop() if links and re.fullmatch(r'\d{6}',links[-1]) else ''
                pr=links.pop() if links and re.fullmatch(r'\d{5}',links[-1]) else ''
                return [' '.join(links),pr,sk]+werte+[rest]
            sk=links.pop(0) if links and re.match(r'^\d{5}\.',links[0]) else ''
            return [sk,' '.join(links)]+werte+([rest] if rest else [])
    return None
for pno in range(75,107):
    ls=[l for l in layout(pno) if l.strip() and not re.fullmatch(r'\s*\d{1,3}\s*',l)]
    titel=ls[0].strip() if ls else ''
    anl=3 if pno in range(103,106) else 4 if pno==106 else 2 if pno>=95 else 1
    K=KOPF_ANL[anl]; rows=[K]; kopf=True
    for l in ls[1:]:
        z=anl_zeile(anl,l)
        if kopf and z is None and re.search(r'Sachkonto|Bezeichnung|konto|Nachtrag|Finanzplan|Maßnahmen|Bemerkung|^\s*20\d\d|Ergebnis|Zuschüsse an|Differenz|^\s*SK',l):
            continue   # gedruckte Kopfzeilen (durch festen Kopf ersetzt)
        kopf=False
        if z: rows.append(z); continue
        lead=len(l)-len(l.lstrip())
        if len(rows)>1 and lead>len(l)*0.45:   # Fortsetzung der Text-/Bemerkungsspalte
            rows[-1][-1]=(rows[-1][-1]+' '+l.strip()).strip()
        else:
            rows.append([l.strip()]+['']*(len(K)-1))   # Gruppen-/Objektzeile
    rec('Plan',PDF,pno,'Vorbericht','Tabelle',f'{ANL[anl]} ({titel})'[:200],md(rows))
# --- Kennzahlen-/Grundzahlentabellen der Produkte (Textfassung Entwurf) ---
NUMT=re.compile(r'^-{1,2}[\d.]+(,\d+)?%?$|^[\d.]+(,\d+)?%?$|^-$')
for o in [x for x in out if x['ebene']=='Produkt' and x['abschnitt']=='Kennzahlen']:
    t=o['text']; ls=[l.strip() for l in t.split('\n') if l.strip()]
    kopf=' '.join(ls)
    jahre=re.findall(r'((?:Ergebnis|Plan|Ist)\s*\d{4})',kopf[:200])
    first=ls[0].split(' Einheit')[0]
    rows=[[first,'Einheit']+[re.sub(r'\s+',' ',j) for j in jahre]]
    lab=[]
    KOPF={'Grundzahlen','Kennzahlen','Einheit','Ergebnis','Plan','Ist'}
    for l in ls:
        if all(w in KOPF or re.fullmatch(r'\d{4}',w) for w in l.split()): continue
        toks=re.sub(r'(?<= )(€|%)(?=-?\d)',r'\1 ',' '+l).strip().split(' ')   # „€0“: Einheit und erster Wert in der Textfassung verklebt (S. 319)
        k=len(toks)
        while k>0 and NUMT.match(toks[k-1]): k-=1
        vals=toks[k:]; text=toks[:k]
        if not vals:
            lab+=text; continue
        lt=lab+text; lab=[]
        einheit=lt[-1] if lt else ''
        rows.append([' '.join(lt[:-1]),einheit]+[re.sub(r'^--(?=\d)','-',v) for v in vals])   # „--“ = Extraktionsfehler der Textfassung
    if len(rows)>1:
        rec(o['dokument'],TXT,o['seite'],'Produkt','Tabelle',o['ueberschrift'],md(rows),th=o['th'],budget=o['budget'],pnr=o['produkt_nr'],pname=o['produkt_name'])
# --- Bild-Tabellen und Grafiken, vom Seitenrender abgelesen ---
def manuell(pno,ab,ueb,text,**kw):
    k=kontext(pno)
    rec('Plan',PDF,pno,'Vorbericht',ab,ueb,text,budget=kw.get('budget',k['budget'] if k else None),
        amt=kw.get('amt',k['amt'] if k else None),pnr=kw.get('pnr'),pname=kw.get('pname'))
manuell(25,'Abbildung','Kreisdiagramm Erträge 2021 [aus Grafik abgelesen]',
 'Kreisdiagramm ohne Zahlenangaben. Beschriftete Segmente: Zuwendungen und allgemeine Umlagen (größtes Segment), Steuern und ähnliche Abgaben, '
 'Sonstige Transfererträge, Öffentlich-rechtliche Leistungsentgelte, Privatrechtl. Leistungsentgelte, Kostenerstattungen und -umlagen, '
 'Finanzerträge, Sonstige ordentliche Erträge. Werte siehe Tabelle „Erträge“ S. 25.',budget=None,amt=None)
manuell(37,'Abbildung','Abbildung 3 - verfügbare Personalkapazitäten in Arbeitstagen',
 'Kreisdiagramm „Personalkapazitäten in Arbeitstagen“ (Werte im Diagramm beschriftet):\n'+md([['Segment','Arbeitstage'],
 ['abzüglich Teilzeiten','25.549'],['abzüglich Krankentage (Wert 2019)','22.544'],['abzüglich Urlaubstage (Jahres-Durchschnitt)','30.488'],
 ['Verfügbare Personalkapazitäten (Netto)','161.768']]))
manuell(37,'Abbildung','Abbildung 4 - altersbedingte Personalabgänge',
 'Säulendiagramm „Personalabgang durch Erreichen der Regelaltersgrenze Stand 30.06.2020“, Achse: Anzahl der ausscheidenden Mitarbeiter (Werte im Diagramm beschriftet):\n'+
 md([['Jahr']+[str(j) for j in range(2020,2031)],['Ausscheidende Mitarbeiter','12','11','23','41','17','24','20','25','20','27','38']]))
manuell(38,'Abbildung','Abbildung 5 - Personalkostenentwicklung',
 'Gestapeltes Balkendiagramm „PK-Entwicklung 2016 - 2021“ (EUR). Legende: Dienstaufwendungen für Beamte; Beiträge zu Versorgungskassen für Beamte; '
 'Beihilfe u. Unterstützungsleistungen für Beamte; Dienstaufwendungen für tariflich Beschäftigte; Leistungsentgelt § 18 TVöD - Beschäftigte; '
 'Aufwand ATZ - Rückstellung; Beiträge zu Versorgungskassen für tariflich Beschäftigte -ZVK-; Beiträge zur gesetzlichen Sozialversicherung - tariflich Beschäftigte. '
 'Im Diagramm beschriftete Werte:\n'+md([['Jahr','Dienstaufwendungen Beamte','Dienstaufwendungen tariflich Beschäftigte','Beiträge gesetzl. Sozialversicherung tariflich Beschäftigte'],
 ['2021 Planansatz','5.778.600,00','38.304.800,00','7.638.800,00'],['2020 Planansatz incl. Nachtrag','5.206.856,00','35.755.546,00','7.137.618,00'],
 ['2019 gebucht','5.324.148,78','34.305.170,47','6.874.991,79'],['2018 gebucht','5.093.799,17','32.279.694,94','6.391.010,54'],
 ['2017 gebucht','5.292.337,50','31.052.858,38','6.214.177,43'],['2016 gebucht','5.186.973,99','30.082.637,73','6.003.354,26']])+
 '\nÜbrige Segmente ohne Zahlenbeschriftung.')
manuell(61,'Abbildung','Möglichkeiten des Rückgriffs – fallweise Erfassung bei Ende der Leistungszahlung (Quelle: bmfsfj.de)',
 'Kreisdiagramm (Anteile beschriftet):\n'+md([['Kategorie','Anteil'],
 ['A – Elternteil muss nicht zahlen (z.B. zu wenig Einkommen) → kein Rückgriff möglich','44 %'],
 ['B – Elternteil muss nur teilweise zahlen → Anteil, für den kein Rückgriff möglich ist','10 %'],
 ['C – Elternteil muss zahlen, kann aber voraussichtlich nicht (z.B. Insolvenz, Tod)','7 %'],
 ['D – Elternteil hat noch nichts gezahlt, aber vielleicht bekommen die Stellen noch etwas','4 %'],
 ['E – Elternteil hat Vorschuss teilweise zurück gezahlt und zahlt weiter ab (z.B. Ratenzahlung)','22 %'],
 ['F – Elternteil hat Vorschuss vollständig zurück gezahlt','13 %']])+'\nBeschriftung: „Rückgriff möglich“ (D, E, F), „kein Rückgriff möglich“ (A, B, C).',
 pnr='34111',pname='Unterhaltsvorschussleistungen')
manuell(64,'Tabelle','Bevölkerungsentwicklung 0 bis unter 21 Jahre (Bild-Tabelle)',md([
 ['Berichtsjahr','Einwohner gesamt','Einwohner von 0 bis unter 21 Jahren','Veränderung der Zahl der EW von 0 bis unter 21 Jahren zum Vorjahr','Anteil der EW von 0 bis unter 21 Jahren an allen EW'],
 ['2015','186.431','30.639','','16,43%'],['2016','185.951','31.437','2,60%','16,91%'],['2017','185.494','31.941','1,60%','17,22%'],
 ['2018','184.582','32.200','0,19%','17,34%'],['2019','183.815','32.375','0,54%','17,61%']]))
manuell(65,'Tabelle','Erziehungsberatung, Kennzahlen 2015–2024 (Bild-Tabelle)',md([
 ['Kennzahl','2015','2016','2017','2018','2019','Plan 2020','Plan 2021','Plan 2022','Plan 2023','Plan 2024'],
 ['Fälle alle','891','952','905','858','884','1.200','1.200','1.200','1.200','1.200'],
 ['Fälle neu','645','693','669','599','615','900','900','900','900','900'],
 ['Kontakteinheiten*','4.787','5.084','4.911','4.532','4.949','6.000','6.000','6.000','6.000','6.000'],
 ['Aufwendungen','449.290 €','482.744 €','535.308 €','559.592 €','574.571 €','575.000 €','705.000 €','725.000 €','743.000 €','762.000 €'],
 ['Zuweisung vom Land','0 €','53.228 €','53.470 €','54.073 €','62.321 €','63.200 €','63.200 €','63.200 €','63.200 €','63.200 €'],
 ['Eigenmittel Landkreis Saalekreis','449.290 €','429.517 €','481.838 €','505.519 €','512.250 €','511.800 €','641.800 €','661.800 €','679.800 €','698.800 €']])+
 '\n*1 Kontakteinheit = 30 Minuten Vor- und Nachbereitung + 60 Minuten Klientenkontakt',pnr='36331',pname='Erziehungsberatungsstellen (§ 28)')
manuell(67,'Tabelle','36332 Hilfen für unbegleitete minderjährige Flüchtlinge (UMA), Kennzahlen Jahr/Mittelwerte (Bild-Tabelle)',md([
 ['Kennzahlen','2015','2016','2017','2018','2019','per 31.05.2020','Plan 2021','Plan 2022','Plan 2023','Plan 2024'],
 ['Inobhutnahmen §42 kumuliert','23','163,00','30,00','13,00','15,00','5,00','5,00','5,00','5,00','5,00'],
 ['Inobhutnahmen §42a','0','0,00','0,00','0,00','0,00','0,00','0,00','0,00','0,00','0,00'],
 ['Heimunterbringung - minderjährige','2 / 2','62,83','64,50','30,75','18,83','11,40','10,00','10,00','10,00','10,00'],
 ['Betreutes Wohnen - minderjährige','2 / 2','3,42','15,92','11,17','0,25','0,00','2,00','2,00','2,00','2,00'],
 ['Heimunterbringung - volljährige','0','0,25','2,67','1,75','1,50','2,00','1,00','1,00','1,00','1,00'],
 ['Betreutes Wohnen - volljährige','0','1,33','7,25','13,08','5,50','3,60','1,00','1,00','1,00','1,00'],
 ['Pflegekinder §§ 27/33','0','0,00','0,00','0,00','0,25','1,00','1,00','1,00','1,00','1,00'],
 ['Tagesgruppe §§ 27/32','0','0,08','1,00','1,00','0,92','0,00','0,00','0,00','0,00','0,00'],
 ['Erziehungbeistand §§ 27/30','0','4,25','4,58','0,00','0,00','0,00','0,00','0,00','0,00','0,00'],
 ['Nachbetreuung junge Volljährige','0','0,00','6,92','6,08','6,00','7,20','5,00','5,00','5,00','5,00'],
 ['Intensive sozialpädagogische Einzelbetreuung - minderjährige','0','0,50','0,00','0,33','1,00','1,00','1,00','1,00','1,00','1,00'],
 ['Intensive sozialpädagogische Einzelbetreuung - volljährige','0','0,00','0,00','0,00','0,00','0,00','0,00','0,00','0,00','0,00'],
 ['Sozialpädagogische Familien- Hilfe §§ 27/31','','0,00','0,83','1,17','0,00','0,00','0,00','0,00','0,00','0,00']]),pnr='36332',pname='Hilfen für unbegleitete minderjährige Flüchtlinge (UMA)')
manuell(72,'Abbildung','Abfallmengen 2011–2019 nach Fraktionen (Liniendiagramm) [aus Grafik abgelesen]',
 'Liniendiagramm ohne Achsentitel und ohne Datenbeschriftung (Einheit vermutlich Tonnen, im Original nicht angegeben). Werte auf ca. ±300 geschätzt:\n'+md([
 ['Fraktion','2011','2012','2013','2014','2015','2016','2017','2018','2019'],
 ['Restabfall','28.500','27.000','24.700','24.600','24.400','24.300','21.400','21.200','21.100'],
 ['Baum- und Strauchschnitt','10.300','13.500','13.600','15.600','15.200','15.300','14.800','13.300','14.300'],
 ['Altpapier / Pappe','11.600','10.500','10.400','10.200','10.200','10.400','10.200','10.100','10.200'],
 ['"gelbe Tonne"','9.000','9.000','9.100','9.200','9.200','9.300','9.400','9.300','9.300'],
 ['Sperrmüll','8.800','8.600','8.600','8.800','8.700','8.900','8.300','9.200','8.500'],
 ['Bioabfall','3.100','2.900','2.800','2.900','2.800','2.800','3.200','3.300','3.300']]),budget='09-3',amt='Umweltamt')
with open(R+'data/texte/texte_2021.jsonl','w',encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o,ensure_ascii=False)+'\n')
print('mit Tabellen/Abbildungen:',len(out),collections.Counter(o['abschnitt'] for o in out if o['abschnitt'] in ('Tabelle','Abbildung')))
