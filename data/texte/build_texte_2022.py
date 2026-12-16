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

# ---------------------------------------------------------------------------
# 5 Tabellen (Vorbericht, Anlagen 1-4 zum Vorbericht, Nachtrag-Vorbericht) als Markdown
def md_tabelle(rows):
    rows=[[re.sub(r'\s+',' ',(c or '')).strip().replace('|','/') for c in r] for r in rows]
    rows=[r for r in rows if any(r)]
    if not rows: return ''
    n=max(len(r) for r in rows); rows=[r+['']*(n-len(r)) for r in rows]
    out=['| '+' | '.join(rows[0])+' |','|'+'---|'*n]
    out+=['| '+' | '.join(r)+' |' for r in rows[1:]]
    return '\n'.join(out)
def nrm(t): return re.sub(r'\s+','',t or '')
def kontext(dok,seite,oben,txt):
    """Zuordnung: (a) Budget-/Produktkennung in den ersten Tabellenzeilen, sonst
    (b) der Textabschnitt dieser Seite, der den Text direkt über der Tabelle enthält,
    sonst (c) der erste Abschnitt der Seite."""
    seite_recs=[r for r in recs if r['dokument']==dok and r['seite']==seite and r['abschnitt'] not in ('Tabelle','Abbildung')]
    kopf='\n'.join(txt.split('\n')[:5])
    m=re.search(r'\| (\d\d-\d)\b',kopf)
    if m:
        for r in recs:
            if r['dokument']==dok and r['budget']==m[1] and r['abschnitt'] not in ('Tabelle','Abbildung'): return r
    m=re.search(r'\| (\d{5}) ?- ',kopf)
    if m:
        for r in seite_recs:
            if r['produkt_nr'] and m[1] in r['produkt_nr']: return r
    probe=nrm(oben)[-40:]
    if probe:
        for r in seite_recs:
            if probe in nrm(r['text']) or probe in nrm(r['ueberschrift']): return r
    return seite_recs[0] if seite_recs else None
def titel_ueber(pg,top):
    t=(pg.crop((0,max(0,top-45),pg.width,top)).extract_text() or '').strip().split('\n')
    t=[x.strip() for x in t if x.strip()]
    if not t: return ''
    u=t[-1]
    if re.fullmatch(r'-?\(?(T?EUR|in %|in EUR|TEUR)\)?-?',u) and len(t)>1: u=t[-2]+' ('+u.strip('-')+')'
    if u.endswith('.') or len(u)>90 or re.search(r'[a-zäöü]-$',u): return ''
    u=u.replace('\uf0d8','').strip()
    if len(u.split())>8 or len(u)<6 or not u.lstrip(' \uf0d8')[:1].isupper() or len(re.findall(r'\b(19|20)\d\d\b',u))>=3: return ''
    return u
def oben_text(pg,top):
    return pg.crop((0,max(0,top-60),pg.width,top)).extract_text() or ''
# Anlage 1/2: zeilengenaue Tabellen aus Wortpositionen
NUM=re.compile(r'^\(?-?[\d.]+,\d+\)?$')
def zeilen_tabelle(pg,t,tol=8.0,block=False):
    """Tabelle zeilengenau aus Wortpositionen: Spalten aus den Zellgrenzen von find_tables,
    jede Druckzeile mit Zahlenwerten = eine Tabellenzeile; reine Textzeilen (umbrochene
    Bezeichnungen) werden der nächstgelegenen Zahlenzeile (Abstand < tol pt) zugeschlagen."""
    rows=[r for r in t.rows]
    best=max(rows,key=lambda r:sum(1 for c in r.cells if c))
    xs=sorted({round(c[0],1) for c in best.cells if c}|{round(c[2],1) for c in best.cells if c})
    x0,top,x1,bot=t.bbox
    words=[w for w in pg.extract_words(keep_blank_chars=False,use_text_flow=False) if w['x0']>=x0-1 and w['x1']<=x1+1 and w['top']>=top-1 and w['bottom']<=bot+1]
    # zusammengeklebte Wörter trennen (z. B. "0,02021-2023:" = Wert 0,0 + Maßnahmentext)
    neu=[]
    for w in words:
        m=re.match(r'^(-?[\d.]*\d,\d)(\d{4}\S*|\d\.\S*|[^\d,.)\s]\S*)$',w['text'])
        if m:
            k=len(m[1])/len(w['text']); xm=w['x0']+(w['x1']-w['x0'])*k
            neu.append(dict(w,text=m[1],x1=xm)); neu.append(dict(w,text=m[2],x0=xm+0.5))
        else: neu.append(w)
    words=neu
    def col(w):
        xc=(w['x0']+w['x1'])/2
        for i in range(len(xs)-1):
            if xs[i]<=xc<xs[i+1]: return i
        return len(xs)-2
    words.sort(key=lambda w:(round(w['top']),w['x0']))
    lines=[]
    for w in words:
        yc=(w['top']+w['bottom'])/2
        if lines and abs(lines[-1]['y']-yc)<=2.5: lines[-1]['w'].append(w)
        else: lines.append({'y':yc,'w':[w]})
    ncol=len(xs)-1
    def zellen(ws):
        c=[[] for _ in range(ncol)]
        for w in sorted(ws,key=lambda w:w['x0']): c[col(w)].append(w['text'])
        return c
    zahl=[0]*ncol; alle=[0]*ncol
    for w in words:
        alle[col(w)]+=1; zahl[col(w)]+=bool(NUM.match(w['text']) or w['text'] in ('VE',))
    wert={i for i in range(ncol) if alle[i] and zahl[i]/alle[i]>0.5}
    for l in lines:
        l['c']=zellen(l['w']); l['anker']=any(NUM.match(w['text']) for w in l['w'] if col(w) in wert)
    if block:
        # Tiefbau-Erhaltung (S. 95-96): ein Projekt = Block ab Projektnummer in Spalte 1,
        # Werte stehen unten im Block -> ganzer Block = eine Tabellenzeile
        L=sorted(lines,key=lambda l:l['y'])
        starts=[l['y'] for l in L if l['c'][0] or any('Summe' in x for c in l['c'] for x in c)]
        if not starts or starts[0]>L[0]['y']+5.5: starts=[L[0]['y']]+starts
        bl=[[] for _ in starts]
        k_prev=0
        for l in L:
            k=max(i for i,y in enumerate(starts) if y<=l['y']+5.5)
            erster=next((' '.join(c) for c in l['c'] if c),'')
            if not l['c'][0] and erster[:1].islower(): k=k_prev   # Zeilenumbruch-Fortsetzung
            bl[k].append(l); k_prev=k
        bl=[g for g in bl if g]
        return [[' '.join(' '.join(l['c'][i]) for l in g if l['c'][i]).strip() for i in range(ncol)] for g in bl]
    anker=[l for l in lines if l['anker']]
    gruppen={id(a):[a] for a in anker}; frei=[]
    for l in lines:
        if l['anker']: continue
        a=min(anker,key=lambda a:abs(a['y']-l['y'])) if anker else None
        unten=[x for x in anker if 0<x['y']-l['y']<14]
        if any(' '.join(c).endswith('-') for c in l['c']) and unten: gruppen[id(unten[0])].append(l)
        elif a is not None and abs(a['y']-l['y'])<tol: gruppen[id(a)].append(l)
        else: frei.append(l)
    out=[]
    for a in anker:
        g=sorted(gruppen[id(a)],key=lambda l:l['y'])
        cells=[' '.join(' '.join(l['c'][i]) for l in g if l['c'][i]).strip() for i in range(ncol)]
        out.append((a['y'],cells))
    for l in frei: out.append((l['y'],[' '.join(x) for x in l['c']]))
    out.sort(key=lambda r:r[0])
    return [r for _,r in out]

ABB_TITEL={(35,1):'Abbildung 1 – Planstellen und Stellen 2022 gesamt',
           (38,0):'Abbildung 4 - altersbedingte Personalabgänge (Datentabelle der Grafik)',
           (37,0):'Abbildung 2 – Veränderung der befristeten Stellen und Projektstellen (Stand 27.07.2021)'}
ANLAGE={1:'Anlage 1 – Erhaltungsaufwand 2021 bis 2025 – Hoch- und Tiefbau',2:'Anlage 2 – Investitionsprogramm 2021 bis 2025 – Hoch- und Tiefbau',
        3:'Anlage 3 – Investitionen bewegliches Anlagevermögen',4:'Anlage 4 – Zuweisungen und Zuschüsse des Landkreises Saalekreis einschließlich Projektförderung'}
def anlage(p): return 1 if p<=96 else 2 if p<=102 else 3 if p<=106 else 4
tabs=[]
for name,dok,seiten in ((PLAN,'Plan',list(range(21,77))+list(range(77,108))),(NTP,'Nachtrag',[5,6,7])):
    with pdfplumber.open('raw/pdf/'+name) as pdf:
        for p in seiten:
            pg=pdf.pages[p-1]
            found=[t for t in pg.find_tables() if len(t.rows)>=2 and len(t.rows[0].cells)>=2]
            if dok=='Plan' and 103<=p<=106 and not found:
                # Anlage 3 ohne Linien: Seitentext zeilenweise als Tabelle
                L=[l for l in d[str(p)].split('\n') if not junk(l,p)]
                tabs.append((dok,name,p,None,ANLAGE[3]+' (Textlayout, zeilenweise)','\n'.join(L),''))
                continue
            for j,t in enumerate(found):
                txt=md_tabelle(zeilen_tabelle(pg,t,block=p in (95,96)) if (dok=='Plan' and (21<=p<=102)) or dok=='Nachtrag' else t.extract())
                if not txt: continue
                if dok=='Plan' and p>=77: u=ANLAGE[anlage(p)]; ob=''
                else:
                    ob=oben_text(pg,t.bbox[1])
                    u=ABB_TITEL.get((p,j))
                    m=re.search(r'\| ((?:\d\d-\d|\d{5}|10) ?[–-]? ?[^|]{2,60}?) Erträge',txt)
                    if not u and m: u='Budgettabelle '+m[1].strip()
                    u=u or titel_ueber(pg,t.bbox[1]) or 'Tabelle S. %d'%p
                tabs.append((dok,name,p,j,u,txt,ob))
for dok,name,p,j,u,txt,ob in tabs:
    k=kontext(dok,p,ob,txt) if not (dok=='Plan' and p>=77) else None
    recs.append(dict(jahr=2022,dokument=dok,quelle_pdf=name,seite=p,ebene='Vorbericht',
        th=k['th'] if k else None,budget=k['budget'] if k else None,amt=k['amt'] if k else None,
        produkt_nr=k['produkt_nr'] if k else None,produkt_name=k['produkt_name'] if k else None,
        abschnitt='Tabelle',ueberschrift=u,text=txt))
# ---------------------------------------------------------------------------
# 6 Abbildungen/Grafiken (Seitenrender gesichtet; Werte aus Datenbeschriftung oder abgelesen)
def abb(seite,u,text,th=None,budget=None,amt=None,pnr=None,pname=None):
    recs.append(dict(jahr=2022,dokument='Plan',quelle_pdf=PLAN,seite=seite,ebene='Vorbericht',th=th,budget=budget,amt=amt,
        produkt_nr=pnr,produkt_name=pname,abschnitt='Abbildung',ueberschrift=u,text=text))
abb(25,'Liniendiagramm Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad [aus Grafik abgelesen]',
 'Liniendiagramm ohne Titel, Achse "Prozent", Zeitpunkte EöB, 2010–2017; Reihen Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad.\n'
 'Werte 2010–2017 = Tabelle "Bilanzkennzahlen" S. 25. Zusätzlicher Punkt Eröffnungsbilanz (abgelesen): Eigenkapitalquote I ca. 55 %, Fremdkapitalquote ca. 43 %, Verschuldungsgrad ca. 78 %.')
abb(26,'Kreisdiagramm ordentliche Erträge 2022',
 'Kreisdiagramm (3D) ohne Titel und ohne Werte; Segmente: Zuwendungen und allgemeine Umlagen, Sonstige Transfererträge, Öffentlich-rechtliche Leistungsentgelte, Privatrechtl. Leistungsentgelte, Kostenerstattungen und -umlagen, Sonstige ordentliche Erträge, Finanzerträge, Steuern und ähnliche Abgaben.\nWerte = Tabelle "Erträge" S. 26, Spalte Erträge 2022.')
abb(27,'Kreisdiagramm ordentliche Aufwendungen 2022',
 'Kreisdiagramm (3D) ohne Titel und ohne Werte; Segmente: Personalaufwendungen, Aufwendungen für Sach- und Dienstleistungen, Transferaufwendungen, Sonstige ordentliche Aufwendungen, Zinsen und sonstige Finanzaufwendungen, Bilanzielle Abschreibungen.\nWerte = Tabelle "Aufwendungen" S. 27, Spalte Aufwendungen 2022.')
abb(34,'Flächendiagramm "Verschuldung" 2015–Plan 2022',
 'Flächendiagramm "Verschuldung" in TEUR, 2015 bis Plan 2022, Achse 44.000–60.000. Werte = Tabelle "Entwicklung der Verschuldung" S. 34.')
abb(34,'Säulendiagramm Schuldendienst (Tilgung, Zinsen) 2015–Plan 2022',
 'Gestapeltes Säulendiagramm ohne Titel, Reihen Tilgung und Zinsen, 2015 bis Plan 2022, Achse 0–7.000 (TEUR). Werte = Tabelle "Entwicklung des Schuldendienstes (ordentliche Tilgung)" S. 34.')
P99=dict(budget='99-1',amt='Personal')
abb(38,'Abbildung 3 - verfügbare Personalkapazitäten in Arbeitstagen',
 'Kreisdiagramm "Personalkapazitäten in Arbeitstagen" (Datenbeschriftung):\n'
 '| Segment | Arbeitstage |\n|---|---|\n| abzüglich unbesetzte Zeitanteile | 26.258 |\n| abzüglich Kranktage (Wert 2020) | 25.236 |\n'
 '| abzüglich Urlaubstage (Jahres-Durchschnitt) | 29.502 |\n| Verfügbare Personalkapazitäten (Netto) | 151.581 |',**P99)
abb(38,'Abbildung 4 - altersbedingte Personalabgänge',
 'Säulendiagramm "Personalabgang durch Erreichen der Regelaltersgrenze Stand 30.06.2021", Achse "Anzahl der ausscheidenden Mitarbeiter", mit linearer Trendlinie (steigend). Datentabelle der Grafik:\n'
 '| Jahr | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |\n|---|---|---|---|---|---|---|---|---|---|---|\n'
 '| Ausscheidende Mitarbeiter | 11 | 23 | 41 | 17 | 24 | 20 | 25 | 20 | 27 | 38 |',**P99)
abb(46,'Liniendiagramm Schülerbeförderung IST 2018–Plan 2022',
 'Liniendiagramm ohne Titel, Reihen Beförderungskosten, private Fahrtkosten, Gesamt (TEUR), IST 2018 bis PLAN 2022. Werte = Tabelle "Schülerbeförderung" S. 46.',
 th='04',budget='04',pnr='24111',pname='Schülerbeförderung')
abb(51,'Liniendiagramm Bildung und Teilhabe Ergebnis 2019–Plan 2022 [aus Grafik abgelesen]',
 'Liniendiagramm ohne Titel (TEUR), Reihen Summe Aufwendungen BuT, Bundesbeteiligung Bildung und Teilhabe, Belastung LK; Ergebnis 2019, Ergebnis 2020, Plan 2021, Plan 2022. Zugehörige Tabelle S. 50–51.\n'
 'Abgelesen (ca.): Summe Aufwendungen BuT 1.420 / 1.460 / 1.800 / 1.920; Bundesbeteiligung 1.130 / 1.360 / 1.470 / 1.320; Belastung LK 280 / 100 / 320 / 590.',
 th='06',budget='06-1',amt='Sozialamt')
abb(51,'Säulendiagramm "Transferaufwendungen" Ist 2018–Plan 2022',
 'Säulendiagramm "Transferaufwendungen" (TEUR), Ist 2018 bis Plan 2022. Werte = Tabelle "Entwicklung der Transferaufwendungen" S. 51.',
 th='06',budget='06-2',amt='Ausländeramt')
UV=dict(th='07',budget='07',pnr='34111',pname='Unterhaltsvorschussleistungen')
abb(61,'Liniendiagramm "Entwicklung der Höhe des Unterhaltsvorschusses"',
 'Liniendiagramm (Bild), monatlicher Unterhaltsvorschuss je Altersstufe (Datenbeschriftung):\n'
 '| ab | Jan. 2017 | Juli 2017 | Jan. 2018 | Jan. 2019 | Juli 2019 | Jan. 2020 | Jan. 2021 |\n|---|---|---|---|---|---|---|---|\n'
 '| Kinder von 0 bis 5 Jahren | 150 € | 150 € | 154 € | 160 € | 150 € | 165 € | 174 € |\n'
 '| Kinder von 6 bis 11 Jahren | 201 € | 201 € | 205 € | 212 € | 202 € | 220 € | 232 € |\n'
 '| Kinder von 12 bis 17 Jahren | 0 € | 268 € | 273 € | 282 € | 272 € | 293 € | 309 € |',**UV)
abb(61,'Kreisdiagramm "Möglichkeiten des Rückgriffs" (Quelle: bmfsfj.de)',
 'Kreisdiagramm (Bild) "Möglichkeiten des Rückgriffs – fallweise Erfassung bei Ende der Leistungszahlung", Quelle: bmfsfj.de:\n'
 '| Fall | Anteil |\n|---|---|\n| A – Elternteil muss nicht zahlen (z.B. zu wenig Einkommen) → kein Rückgriff möglich | 44 % |\n'
 '| B – Elternteil muss nur teilweise zahlen → Anteil, für den kein Rückgriff möglich ist | 10 % |\n'
 '| C – Elternteil muss zahlen, kann aber voraussichtlich nicht (z.B. Insolvenz, Tod) | 7 % |\n'
 '| D – Elternteil hat noch nichts gezahlt, aber vielleicht bekommen die Stellen noch etwas | 4 % |\n'
 '| E – Elternteil hat Vorschuss teilweise zurück gezahlt und zahlt weiter ab (z.B. Ratenzahlung) | 22 % |\n'
 '| F – Elternteil hat Vorschuss vollständig zurück gezahlt | 13 % |\n'
 'Beschriftung: A–D "kein Rückgriff möglich", E–F "Rückgriff möglich".',**UV)
abb(72,'Liniendiagramm Abfallmengen 2014–2020 in t [aus Grafik abgelesen]',
 'Liniendiagramm ohne Titel und ohne Datenbeschriftung, Mengen in t, 2014–2020 (Bezug im Text: "vgl. Diagramm"). Abgelesen, gerundet auf 100 t:\n'
 '| Reihe | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 |\n|---|---|---|---|---|---|---|---|\n'
 '| Restabfall | 24.700 | 24.500 | 24.400 | 21.400 | 21.200 | 21.200 | 21.600 |\n'
 '| Sperrmüll | 8.800 | 8.700 | 8.900 | 8.300 | 9.100 | 10.300 | 11.400 |\n'
 '| "gelbe Tonne" | 9.400 | 9.600 | 9.800 | 9.400 | 9.100 | 9.100 | – |\n'
 '| Bioabfall | 2.900 | 2.800 | 2.800 | 3.200 | 3.300 | 3.300 | 3.500 |\n'
 '| Flurberäumung (Siedlungsabfälle) | 400 | 400 | 500 | 500 | 500 | 500 | 500 |',
 th='09',budget='09-3',amt='Umweltamt',pnr='53710',pname='Abfallwirtschaft')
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
