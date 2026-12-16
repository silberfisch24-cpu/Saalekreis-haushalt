"""Verwaltungstexte Haushaltsplan 2022 -> data/texte/texte_2022.jsonl.

Aufruf aus dem Repo-Root: python3 -I data/texte/build_texte_2022.py
Liest raw/pdf/2022_Beschluss_HH-Plan.pdf und raw/pdf/2022_NT1_HH-Plan_Lesefassung.pdf
mit pdfplumber, zerlegt die beschreibenden Texte nach Überschriften und Seiten
und schreibt sie im einheitlichen Schema (/mnt/project-files/texte/SCHEMA_EINHEITLICH.md).
Regeln und Prüfung: data/texte/README_2022.md.
"""
import json,re,sys
import pdfplumber
PLAN='2022_Beschluss_HH-Plan.pdf'; NTP='2022_NT1_HH-Plan_Lesefassung.pdf'
def lesen(name):
    with pdfplumber.open('raw/pdf/'+name) as p:
        return {str(i+1):(pg.extract_text() or '') for i,pg in enumerate(p.pages)}
d=lesen(PLAN); nt=lesen(NTP)
recs=[]
def junk(l,p):
    s=l.strip()
    return s=='' or s==str(p) or re.fullmatch(r'\d{4}\.\d\d\.\d\d|mov|\)\S*|\S*\(|trm\.\S+|<DOKMAPKEY\d+>',s) is not None
class St: pass
def emit(st,p,lines,dok,src):
    if len(lines)<=getattr(st,'hlen',0): st.hlen=0; return
    st.hlen=0
    t='\n'.join(lines).strip()
    if not t: return
    recs.append(dict(jahr=2022,dokument=dok,quelle_pdf=src,seite=p,ebene=st.ebene,th=st.th,budget=st.budget,amt=st.amt,
        produkt_nr=st.pnr,produkt_name=st.pname,abschnitt=st.abschnitt,ueberschrift=st.ueb,text=t))
def abschn(u,default):
    ul=u.lower()
    if 'stellenplan' in ul or 'personal' in ul: return 'Personal'
    if 'investition' in ul: return 'Investitionen'
    if 'kennzahl' in ul: return 'Kennzahlen'
    return default
def subhead(s,prev,nxt):
    if len(s)>60 or len(s)<4 or not s[0].isupper(): return False
    if re.search(r'[.,:;\-–]$',s) or len(re.findall(r'\d',s))>3: return False
    if s.startswith(('Erträge','Aufwendungen','Budget -','EUR','in EUR','Quelle','Summe','Abbildung','gesamt','Pos.')): return False
    if re.search(r'\d|\)$',s) or (len(s.split())<2 and len(s)<12): return False
    if not prev or not re.search(r'[.:!]$',prev.strip()): return False
    if not nxt or len(nxt)<45 or not nxt[0].isupper() or len(re.findall(r'\d',nxt))>4 or len(nxt.split())<6: return False
    return True
TBN={}
def run_vorbericht(pages,src,dok,st,detect=True):
    buf=[];
    for p in pages:
        L=[l.rstrip() for l in d[str(p)].split('\n') if not junk(l,p)] if dok=='Plan' else [l.rstrip() for l in nt[str(p)].split('\n') if not junk(l,p)]
        i=0
        while i<len(L):
            s=L[i].strip(); prev=L[i-1] if i else (buf[-1] if buf else ''); nxt=L[i+1].strip() if i+1<len(L) else ''
            new=None; i0=i
            if not detect: buf.append(L[i]); i+=1; continue
            m=re.match(r'^(I|II|III|IV|V|VI)\.\s+(.+)$',s)
            if m and dok=='Plan':
                new=dict(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None,ueb=s,abschnitt=abschn(s,'Erlaeuterung'))
            elif s.startswith('Erläuterungen zu den Budgets'):
                new=dict(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None,ueb=s,abschnitt='Erlaeuterung')
            elif (m:=re.match(r'^Querbudget (99-\d)\s+(.+)$',s)):
                new=dict(ebene='Budget',th='99',budget=m[1],amt=m[2],pnr=None,pname=None,ueb=s,abschnitt=abschn(s,'Erlaeuterung'))
            elif (m:=re.match(r'^Teilbudget (\d\d?)\s*[–-]\s*(.+)$',s)):
                u=s
                if u.endswith('-') and nxt: u=u[:-1]+nxt; i+=1
                new=dict(ebene='Teilhaushalt',th='%02d'%int(m[1]),budget=None,amt=None,pnr=None,pname=None,ueb=u,abschnitt='Erlaeuterung')
            elif s.startswith('Unterhaltung der Grundstücke und baulichen Anlagen'):
                u=s+(nxt if s.endswith('-') else '')
                if s.endswith('-'): u=s[:-1]+nxt; i+=1
                new=dict(ebene='Budget',th='99',budget='Werterhaltung',amt=None,pnr=None,pname=None,ueb=u,abschnitt='Erlaeuterung')
            elif s=='Sicherheit und Ordnung':
                new=dict(ebene='Teilhaushalt',th='03',budget=None,amt=None,pnr=None,pname=None,ueb=s,abschnitt='Erlaeuterung')
            elif (m:=re.match(r'^(\d\d-\d)\s*[–-]?\s*([A-ZÄÖÜ][^\d]{2,60})$',s)) and (st.budget!=m[1]):
                nm=m[2].strip()
                if nm.endswith('für') and nxt and not re.search(r'\d',nxt): nm+=' '+nxt; i+=1
                new=dict(ebene='Budget',th=m[1][:2],budget=m[1],amt=nm,pnr=None,pname=None,ueb=m[1]+' '+nm,abschnitt='Personal' if m[1]=='99-1' else 'Erlaeuterung')
            elif (m:=re.match(r'^\W?\s*Produkt (\d{5})\s*[–-]\s*(.+)$',s)) and st.pnr!=m[1]:
                nm=m[2].strip()
                if re.search(r'(und|,|-|für|Inobhutnahme)$',nm) and nxt and not re.search(r'\d',nxt): nm+=' '+nxt; i+=1
                if st.ebene=='Produkt' and st.pnr and getattr(st,'hlen',0)>0 and len(buf)<=st.hlen:
                    # gemeinsam erläuterte Produkte (Überschriften direkt untereinander)
                    st.pnr+=','+m[1]; st.pname+='; '+nm; st.ueb+=' / Produkt '+m[1]+' – '+nm
                    buf+= [x.strip() for x in L[i0:i+1]]; st.hlen=len(buf); i+=1; continue
                new=dict(ebene='Produkt',th=st.th,budget=st.budget,amt=st.amt,pnr=m[1],pname=nm,ueb='Produkt '+m[1]+' – '+nm,abschnitt='Erlaeuterung')
            elif subhead(s,prev,nxt):
                new=dict(ebene=st.ebene,th=st.th,budget=st.budget,amt=st.amt,pnr=st.pnr,pname=st.pname,ueb=s,abschnitt=abschn(s,st.abschnitt if st.ebene!='Vorbericht' else 'Erlaeuterung'))
            if new:
                emit(st,st.page,buf,dok,src); buf=[]
                for k,v in new.items(): setattr(st,k,v)
                st.page=p
                buf=[x.strip() for x in L[i0:i+1]]; st.hlen=len(buf)
            else: buf.append(L[i])
            i+=1
        # Seitenwechsel: Abschnitt seitenweise teilen
        emit(st,st.page,buf,dok,src); buf=[]; st.page=p+1
def fresh(ueb,ebene='Vorbericht',abschnitt='Sonstiges'):
    st=St(); st.ebene=ebene;st.th=st.budget=st.amt=st.pnr=st.pname=None;st.ueb=ueb;st.abschnitt=abschnitt;st.page=None; return st
# 1 Allgemeine Angaben, Budgetierungsrichtlinie, Budgetübersicht
for rng,u in [((5,),'Der Landkreis Saalekreis im Überblick'),((11,12,13,14,15),'Budgetierungsrichtlinie des Landkreises Saalekreis'),((17,),'Budgetübersicht 2022')]:
    st=fresh(u); st.page=rng[0]; run_vorbericht(rng,PLAN,'Plan',st,detect=False)
# 2 Vorbericht
st=fresh('Vorbericht zum Haushaltsplan des Landkreises Saalekreis für das Haushaltsjahr 2022','Vorbericht','Erlaeuterung'); st.page=21
run_vorbericht(range(21,77),PLAN,'Plan',st)
# 3 Budget-Einleitungsseiten Teilhaushalte
th=None
for p in range(261,304):
    t=d[str(p)]
    if 'Teilergebnisplan' in t or 'Teilfinanzplan' in t or len(t)<20: continue
    L=[l for l in t.split('\n') if not junk(l,p)]
    m=re.match(r'^Budget (\d+)\s+(.+)$',L[0].strip())
    if m:
        th='%02d'%int(m[1]); name=m[2]
        if name.endswith('-'): name=name[:-1]+L[1].strip()
        ueb='Budget %s %s'%(m[1],name)
    recs.append(dict(jahr=2022,dokument='Plan',quelle_pdf=PLAN,seite=p,ebene='Teilhaushalt',th=th,budget=None,amt=None,produkt_nr=None,produkt_name=None,abschnitt='Beschreibung',ueberschrift=ueb,text='\n'.join(L).strip()))
# 4 Nachtrag Vorbericht S.5-7
st=fresh('Vorbericht zum 1. Nachtragshaushaltsplan des Landkreises Saalekreis für das Haushaltsjahr 2022','Vorbericht','Erlaeuterung'); st.page=5
run_vorbericht((5,6,7),NTP,'Nachtrag',st)
recs=[r for r in recs if r['text'].strip() and r['text'].strip()!=r['ueberschrift']]
for r in recs:
    # einheitliches Schema: ebene = Fundort; Budget-/Produktabschnitte des Vorberichts -> Vorbericht
    if r['ebene'] in ('Budget','Produkt'): r['ebene']='Vorbericht'
    if r['budget']=='Werterhaltung': r['budget']=None; r['amt']='Werterhaltung'
    if r['th']=='99': r['th']=None
    if r['budget'] is None and r['th']: r['budget']=r['th']   # 2022: Teilhaushalt = Budget 1-10
    if r['produkt_nr']: r['produkt_nr']=r['produkt_nr'].replace(',','; ')
out=sys.argv[1] if len(sys.argv)>1 else 'data/texte/texte_2022.jsonl'
with open(out,'w') as f:
    for r in recs: f.write(json.dumps(r,ensure_ascii=False)+'\n')
print(len(recs))
