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
CTXLOG=[]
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
    return [l for l in ls if not (l['t'].strip()==str(p)) and not STEUER.match(l['t'].strip())]
# Drucksteuerzeilen (gespiegelter Druckvermerk, z. B. S. 9/10: "9102.90.21", "mov", ")C1F0…(", "trm.gnuztaS…")
STEUER=re.compile(r'^(\d{4}\.\d\d\.\d\d|mov|\)[0-9A-F]{8,}\(|trm\..*)$')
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
        CTXLOG.append((p,l['top'],dict(ctx),ub))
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
# 4) Tabellen im Textteil (Vorbericht S. 19-83, Anlagen 1-4 zum Vorbericht S. 84-112) als Markdown
def cell(c):
    return '' if c is None else re.sub(r'\s*\n\s*','<br>',str(c).strip()).replace('|','/')
AMT=re.compile(r'^-?\d{1,3}(?:\.\d{3})*(?:,\d+)?$|^VE [\d.,]+$')
def explode(r):
    # Zelle mit mehreren Beträgen (Zeilenumbruch) -> je Betrag eine Zeile; Textzellen mit passender Zeilenzahl werden mit aufgeteilt
    parts=[x.split('\n') if x else [''] for x in r]
    k=max((len(pp) for pp in parts if len(pp)>1 and all(AMT.match(q.strip()) for q in pp if q.strip())),default=1)
    if k==1: return [r]
    rows=[]
    for i in range(k):
        rows.append([ (pp[i] if i<len(pp) else '') if (len(pp)==k or (len(pp)>1 and all(AMT.match(q.strip()) for q in pp if q.strip()))) else (('\n'.join(pp)) if i==0 else '') for pp in parts])
    return rows
def md(tb):
    tb=[[('' if c is None else str(c).strip()) for c in r] for r in tb]
    tb=[x for r in tb for x in explode(r)]
    rows=[[cell(c) for c in r] for r in tb]
    rows=[r for r in rows if any(x for x in r)]
    if not rows: return ''
    # leere Spalten entfernen
    keep=[j for j in range(len(rows[0])) if any(j<len(r) and r[j] for r in rows)]
    rows=[[r[j] if j<len(r) else '' for j in keep] for r in rows]
    out=['| '+' | '.join(rows[0])+' |','|'+'---|'*len(keep)]
    out+=['| '+' | '.join(r)+' |' for r in rows[1:]]
    return '\n'.join(out)
ANL=[(84,101,'Anlage 1 – Erhaltungsaufwand 2023 bis 2027 - Hoch- und Tiefbau'),(102,107,'Anlage 2 – Investitionsprogramm 2023 bis 2027 - Hoch- und Tiefbau inkl. Zuwendungen an Dritte für investive Maßnahmen'),
     (108,110,'Anlage 3 – Investitionen bewegliches Anlagevermögen'),(111,112,'Anlage 4 – Zuweisungen und Zuschüsse an Vereine und Verbände einschließlich Projektförderung')]
def ctx_at(p,top):
    # Zustand unmittelbar vor der ersten Textzeile unterhalb der Position (= nach allen Zeilen darüber)
    for e in CTXLOG:
        if (e[0],e[1])>(p,top): return e
    return CTXLOG[-1] if CTXLOG else None
TABREC=[]
ZA=r'-?\d{1,3}(?:\.\d{3})*'
A3=re.compile(r'^(?P<bez>.*?)\s*(?P<prod>\b\d{5}\b)?\s*(?P<sk>\b\d{6}(?:-\d\d\.\d{4})?)\s+(?P<w>(?:'+ZA+r'\s+){4}'+ZA+r')(?:\s+(?P<bem>.*))?$')
def anl3_md(p):
    # Anlage 3 hat kein Linienraster: Spalten über Wortpositionen (x-Mitte der Jahresköpfe 2023–2027)
    pg=PDFH.pages[p-1]
    W=pg.extract_words(keep_blank_chars=False,use_text_flow=False)
    kw=[w for w in W if w['text']=='konto'][0]          # Kopfzeile "konto 2023 2024 2025 2026 2027"
    kopf=[w for w in W if w['text'] in ('2023','2024','2025','2026','2027') and abs(w['top']-kw['top'])<3]
    cols=sorted(((w['x0']+w['x1'])/2,w['text']) for w in kopf)[:5]
    ytop=max(w['bottom'] for w in kopf)+1
    lines={}; key=None; t0=-99
    for w in sorted(W,key=lambda w:(w['top'],w['x0'])):
        if w['top']<=ytop or w['text']==str(p): continue
        if w['top']-t0>2.5: key=w['top']; t0=w['top']
        lines.setdefault(key,[]).append(w)
    rows=[]
    for key in sorted(lines):
        ws=sorted(lines[key],key=lambda w:w['x0'])
        vals=['']*5; links=[]; rechts=[]
        x_first=cols[0][0]-30; x_last=cols[-1][0]+30
        for w in ws:
            xm=(w['x0']+w['x1'])/2
            if re.fullmatch(ZA,w['text']) and x_first<=xm<=x_last:
                j=min(range(5),key=lambda j:abs(cols[j][0]-xm)); vals[j]=w['text']
            elif xm<x_first: links.append(w['text'])
            else: rechts.append(w['text'])
        lt=' '.join(links); m=re.match(r'^(.*?)\s*(\b\d{5}\b)?\s*(\b\d{6}(?:-\d\d\.\d{4})?)?$',lt)
        bez,prod,sk=(m.group(1),m.group(2) or '',m.group(3) or '') if m else (lt,'','')
        bem=' '.join(rechts)
        if not any(vals) and not sk and rows and not prod:
            # Fortsetzungszeile: Text links an Bezeichnung, rechts an Bemerkung
            if bez: rows[-1][0]=(rows[-1][0]+' '+bez).strip()
            if bem: rows[-1][-1]=(rows[-1][-1]+' '+bem).strip()
            continue
        if rows and prod and not sk and not rows[-1][1] and all(not (v and rows[-1][3+j]) for j,v in enumerate(vals)):
            # Zeile mit vertikal zentrierten Werten (z. B. S. 109 Katastrophenschutz 12811/071100): zur Vorzeile zusammenführen
            rows[-1][1]=prod; rows[-1][0]=(rows[-1][0]+' '+bez).strip()
            for j,v in enumerate(vals):
                if v: rows[-1][3+j]=v
            if bem: rows[-1][-1]=(rows[-1][-1]+' '+bem).strip()
            continue
        rows.append([bez,prod,sk]+vals+[bem])
    out=['| Bezeichnung | Produkt | Sachkonto | Plan 2023 | Plan 2024 | Finanzplan 2025 | Finanzplan 2026 | Finanzplan 2027 | Bemerkung |','|'+'---|'*9]
    out+=['| '+' | '.join(r)+' |' for r in rows]
    return '\n'.join(out)
with pdfplumber.open(SRC) as pdf:
    PDFH=pdf
    for p in range(19,113):
        pg=pdf.pages[p-1]
        tabs=pg.find_tables()
        anl=[a for a in ANL if a[0]<=p<=a[1]]
        if anl and all(max(len(r) for r in t.extract())<=1 for t in tabs): tabs=[]   # Raster nicht erkannt
        if not tabs and anl:   # Seite ohne Linienraster: Zeilen wörtlich
            TABREC.append(dict(seite=p,ctx=None,ub=anl[0][2]+' (Tabelle)',text=anl3_md(p),ab=anl[0][2]))
            continue
        for tb in tabs:
            m=md(tb.extract())
            if not m or m.count('\n')<1: continue
            if m.count('\n')<=2 and m.split('\n')[0].count('|')<=2: continue
            cells=[c.strip() for c in m.split('\n')[0].strip('|').split('|') if c.strip()]
            if p<84 and len(cells)<=2 and cells and max(len(c) for c in cells)>60: continue   # gerahmter Fließtext (schon als Erlaeuterung erfasst)
            if anl: TABREC.append(dict(seite=p,ctx=None,ub=anl[0][2]+' (Tabelle)',text=m,ab=anl[0][2])); continue
            e=ctx_at(p,tb.bbox[1])
            mk=re.search(r'(?:\| |<br>)(\d\d-\d|\d\d) [A-ZÄÖÜ]','\n'.join(m.split('\n')[:4]))
            if mk:   # Unterbudget-Kopf steht in der Tabelle selbst
                hit=[x for x in CTXLOG if x[0]==p and x[2]['budget']==mk.group(1)]
                if hit: e=hit[0]
            TABREC.append(dict(seite=p,ctx=e[2] if e else None,ub=(e[3] if e else 'Vorbericht')+' (Tabelle)',text=m,ab=None))
for t in TABREC:
    c=t['ctx'] or dict(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None)
    th=c['th']; bud=c['budget']
    if t['ab'] and t['ab'].startswith('Anlage 4'): pass
    recs.append(dict(jahr=2024,dokument="Kurzfassung",quelle_pdf=PDF,seite=t['seite'],ebene='Vorbericht',th=th,budget=bud,amt=c['amt'],
        produkt_nr=c['pnr'],produkt_name=c['pname'],abschnitt='Tabelle',ueberschrift=t['ub'],text=t['text']))
# 5) Abbildungen und Bild-Tabellen (Rasterbilder bzw. Diagramme, von Hand aus Seitenrender übertragen)
#    "[Bild-Tabelle, abgeschrieben]" = Zahlen stehen im Bild und sind exakt lesbar;
#    "[aus Grafik abgelesen]" = Werte geschätzt anhand der Achsen; "[Werte wie Tabelle]" = Grafik zeigt Tabellenwerte derselben Seite.
BILDER=[
 (21,'Abbildung','Eigenkapitalquote/Fremdkapitalquote/Verschuldungsgrad (Liniendiagramm) [Werte wie Tabelle]',
  'Liniendiagramm, y-Achse Prozent 0–80, x-Achse EöB, 2010–2022. Reihen: Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad. '
  'Werte 2014–2022 siehe Tabelle „Bilanzkennzahlen“ derselben Seite. Verlauf abgelesen: Eigenkapitalquote I steigt von rund 55 (EöB) auf rund 78 (2022); '
  'Fremdkapitalquote sinkt von rund 43 auf rund 21; Verschuldungsgrad sinkt von rund 78 auf rund 27.'),
 (22,'Abbildung','Erträge 2024 nach Ertragsarten (Kreisdiagramm) [Werte wie Tabelle]',
  'Kreisdiagramm ohne Zahlenangaben; Segmente: Zuwendungen und allgemeine Umlagen (größter Anteil), Privatrechtl. Leistungsentgelte, Kostenerstattungen und -umlagen, '
  'Öffentlich-rechtliche Leistungsentgelte, Sonstige Transfererträge, Sonstige ordentliche Erträge, Finanzerträge, Steuern und ähnliche Abgaben. Werte siehe Tabelle „Erträge“ S. 22.'),
 (23,'Abbildung','Aufwendungen 2024 nach Aufwandsarten (Kreisdiagramm) [Werte wie Tabelle]',
  'Kreisdiagramm ohne Zahlenangaben; Segmente: Transferaufwendungen (größter Anteil), Sonstige ordentliche Aufwendungen, Personalaufwendungen, Aufwendungen für Sach- und Dienstleistungen, '
  'bilanzielle Abschreibungen, Zinsen und sonstige Finanzaufwendungen. Werte siehe Tabelle „Aufwendungen“ S. 22.'),
 (31,'Abbildung','Verschuldung 2017 bis Plan 2024 (Flächendiagramm) [aus Grafik abgelesen]',
  'Flächendiagramm „Verschuldung“, y-Achse 44.000–56.000 (TEUR), x-Achse 2017, 2018, 2019, 2020, 2021, 2022, Plan 2023, Plan 2024. '
  'Abgelesen: 2017 rund 54.000; 2018 rund 51.000; 2019 rund 48.300; 2020 rund 47.900; 2021 rund 47.900; 2022 rund 48.700; Plan 2023 rund 48.700; Plan 2024 rund 45.000.'),
 (31,'Abbildung','Schuldendienst Tilgung und Zinsen 2017 bis Plan 2024 (Säulendiagramm) [Werte wie Tabelle]',
  'Gestapeltes Säulendiagramm Tilgung/Zinsen, y-Achse 0–7.000 (TEUR), x-Achse 2017–2021, Ist 2022, Plan 2023, Plan 2024. Werte siehe Tabelle „Entwicklung des Schuldendienstes“ derselben Seite.'),
 (33,'Tabelle','Abbildung 2 – Planstellen und Stellen 2024 gesamt [Bild-Tabelle, abgeschrieben]',
  '| Stellenart | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |\n|---|---|---|---|---|---|---|\n'
  '| Planstellen Beamte | 147,150 | 143,000 | 141,000 | 141,000 | 135,000 | 135,000 |\n'
  '| Planstellen Beamte Sondervermögen | 8,850 | 9,000 | 8,000 | 8,000 | 6,000 | 6,000 |\n'
  '| Stellen Beschäftigte | 754,766 | 754,591 | 757,141 | 783,191 | 798,146 | 823,996 |\n'
  '| Stellen Beschäftigte Sondervermögen | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 |\n'
  '| Dauerstellen gesamt | 910,766 | 906,591 | 906,141 | 932,191 | 939,146 | 964,996 |\n'
  '| davon |  |  |  |  |  |  |\n'
  '| - neue Dauerstellen | 0,000 | 0,000 | 0,000 | 26,050 | 4,000 | 25,850 |\n'
  '| - Stellenpool (Auslernerstellen) | 5,500 | 5,000 | 10,000 | 10,000 | 10,000 | 10,000 |\n'
  '| - BEM-Stellen | 0,000 | 6,000 | 6,000 | 6,000 | 7,000 | 10,000 |\n'
  '| nachrichtlich |  |  |  |  |  |  |\n'
  '| Ist-Besetzung der Soll-Stellen (jeweils zum 30.06. des Vorjahres) | 810,265 | 818,981 | 809,798 | 824,299 | 832,611 | 847,365 |\n'
  '| anteilige Besetzung | 88,97% | 90,34% | 89,37% | 88,43% | 89,32% | 90,23% |'),
 (35,'Tabelle','Abbildung 3 - Entwicklung der befristeten Stellen und Projektstellen (Stand 07/2023) [Bild-Tabelle, abgeschrieben]',
  '| Stellenart | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |\n|---|---|---|---|---|---|---|\n'
  '| befristete Stellen – haushaltsfinanziert | 27,500 | 26,100 | 38,800 | 27,500 | 35,090 | 32,590 |\n'
  '| Einarbeitungsstellen (inkl. ATZ) | 8,000 | 16,300 | 16,000 | 11,000 | 9,300 | 3,500 |\n'
  '| befristete Stellen | 35,500 | 42,400 | 54,800 | 38,500 | 44,390 | 36,090 |\n'
  '| (teil-)refinanzierte Projektstellen | 19,800 | 16,800 | 15,300 | 24,150 | 21,200 | 17,600 |'),
 (36,'Abbildung','Abbildung 4 - verfügbare Personalkapazitäten in Arbeitstagen (Kreisdiagramm)',
  'Kreisdiagramm mit Datenbeschriftung (Arbeitstage): abzüglich unbesetzte Zeitanteile 23.758; abzüglich Kranktage (Wert 2022) 30.293; '
  'abzüglich Urlaubstage (Jahres-Durchschnitt) 30.629; Verfügbare Personalkapazitäten (Netto) 158.423.'),
 (37,'Abbildung','Abbildung 5 - altersbedingte Personalabgänge (Säulendiagramm mit Trendlinie)',
  'Säulendiagramm mit Datenbeschriftung (Anzahl Abgänge): 2023: 2; 2024: 5; 2025: 17; 2026: 11; 2027: 22; 2028: 21; 2029: 26; 2030: 36; 2031: 28; 2032: 27; 2033: 28. Dazu lineare Trendlinie (steigend).'),
 (51,'Abbildung','soziale Leistungen je Fall (Liniendiagramm) [Werte wie Tabelle]',
  'Liniendiagramm Durchschnittl. Aufwendungen je Fall § 67 SGB XII und je Bestattungsfall, Ergebnis 2021 bis Plan 2024; Werte siehe Tabelle „Grund- und Kennzahlen“ derselben Seite.'),
 (52,'Abbildung','Jährliche soziale Leistungen; soziale Leistungen je Bedarfsgemeinschaft (zwei Diagramme) [Werte wie Tabelle]',
  'Gestapeltes Säulendiagramm „Jährliche soziale Leistungen“ (bei Erwerbsminderung / im Alter) und Liniendiagramm „soziale Leistungen je Bedarfsgemeinschaft“ (je BG bei EM / im Alter pro Monat), '
  'Erg. 2021 bis Plan 2024; Werte siehe Tabelle „Grund- und Kennzahlen“ derselben Seite.'),
 (54,'Abbildung','Transferaufwendungen Asyl (Säulendiagramm) [aus Grafik abgelesen]',
  'Säulendiagramm „Transferaufwendungen Asyl“, y-Achse 0,0–20.000,0 (TEUR), abgelesen: Erg. 2021 rund 7.300; Erg. 2022 rund 11.500; Plan 2023 rund 15.300; Plan 2024 rund 13.300.'),
 (64,'Abbildung','Entwicklung der Höhe des Unterhaltsvorschusses (Liniendiagramm)',
  'Liniendiagramm mit Datenbeschriftung (EUR je Monat), Zeitpunkte ab Jan. 2019, ab Juli 2019, ab Jan. 2020, ab Jan. 2021, ab Jan. 2022, ab Jan. 2023: '
  'Kinder von 0 bis 5 Jahren 160 / 150 / 165 / 174 / 177 / 187; Kinder von 6 bis 11 Jahren 212 / 202 / 220 / 232 / 236 / 252; '
  'Kinder von 12 bis 17 Jahren 282 / 272 / 293 / 309 / 314 / 338. (Bildauflösung gering; Werte 2019–2022 bei Unschärfe gegen UVG-Mindestbeträge prüfen.)'),
 (65,'Tabelle','Landkreis- und Landeszuweisung § 12 KiFöG [Bild-Tabelle, abgeschrieben; bei 300 dpi gelesen, über Steigerungsraten gegengerechnet]',
  '|  | per 31.12. 2020 | per 31.12. 2021 | per 31.12. 2022 | per 15.04.2023 | Plan 2024 | Plan 2025 | Plan 2026 | Plan 2027 |\n|---|---|---|---|---|---|---|---|---|\n'
  '| Landkreiszuweisung § 12 KiFöG | 11.670.793 € | 12.000.979 € | 11.996.904 € | 12.855.400 € | 13.302.000 € | 14.346.000 € | 14.919.000 € | 15.514.000 € |\n'
  '| prozentuale Steigerung | 5,18 | 2,83 | -0,03 | 7,16 | 3,47 | 7,85 | 3,99 | 3,99 |\n'
  '|  |  | Mittelwert | 2019 - 2023 | 4,66 |  |  |  |  |\n'
  '| Landeszuweisung § 12 KiFöG | 35.144.012 € | 35.434.355 € | 35.601.995 € | 37.749.500 € | 40.393.000 € | 43.221.000 € | 46.247.000 € | 49.485.000 € |\n'
  '| prozentuale Steigerung | 8,74 | 0,83 | 0,47 | 6,03 | 7,00 | 7,00 | 7,00 | 7,00 |\n'
  '|  |  | Mittelwert | 2019 - 2023 | 5,98 |  |  |  |  |'),
 (65,'Tabelle','Beträge je Kind nach Altersgruppe 2020–2023 [Bild-Tabelle, abgeschrieben]',
  '|  | 2023 | 2022 | 2021 | 2020/2 | 2020 |\n|---|---|---|---|---|---|\n'
  '| für Kinder unter 3 Jahren | 144,13 € | 138,42 € | 137,28 € | 133,49 € | 129,17 € |\n'
  '| für Kinder von 3 Jahren bis zum Eintritt in die Schule | 85,23 € | 81,86 € | 81,19 € | 78,95 € | 76,40 € |\n'
  '| für Schulkinder (Hort) | 39,17 € | 37,62 € | 37,31 € | 36,28 € | 35,10 € |'),
 (67,'Tabelle','36231 Kennzahlen [Bild-Tabelle, abgeschrieben]',
  '| Kennzahlen | per 31.12. 2020 | per 31.12. 2021 | per 31.12. 2022 | Plan 2023 | Plan 2024 | Plan 2025 | Plan 2026 | Plan 2027 |\n|---|---|---|---|---|---|---|---|---|\n'
  '| Anzahl geförderter Projekte | 0 (17 geplant) | 0 | 10 | 28 | 28 | 28 | 28 | 28 |\n'
  '| Jährliche Ausgaben insgesamt | 0 € | 0 € | 27.170 € | 30.000 € | 30.000 € | 30.000 € | 30.000 € | 30.000 € |'),
 (67,'Tabelle','36311 Kennzahlen [Bild-Tabelle, abgeschrieben]',
  '| Kennzahlen | per 31.12. 2020 | per 31.12. 2021 | per 31.12. 2022 | Plan 2023 | Plan 2024 | Plan 2025 | Plan 2026 | Plan 2027 |\n|---|---|---|---|---|---|---|---|---|\n'
  '| Anzahl geförderter Projekte Jugendschutz (IST-Zahl) | 27 | 4 | 8 | 11 | 11 | 11 | 11 | 11 |\n'
  '| Mittel aus 527100 | 61.936 € | 8.731 € | 52.188 € | 50.000 € | 40.000 € | 40.000 € | 40.000 € | 40.000 € |\n'
  '| Durchschnitt pro Projekt | 2.294 € | 2.183 € | 6.523 € | 4.545 € | 3.636 € | 3.636 € | 3.636 € | 3.636 € |\n'
  '| Anzahl berufsvorbereitender Angebote für benachteiligte Jugendliche (IST-Zahl) | 10 | 9 | 8 | 11 | 12 | 12 | 12 | 12 |\n'
  '| Mittel aus 531808 (533100) | 75.624 € | 69.674 € | 75.320 € | 80.000 € | 90.000 € | 90.000 € | 90.000 € | 90.000 € |\n'
  '| Durchschnitt pro Projekt | 7.562 € | 7.741 € | 9.415 € | 7.273 € | 7.500 € | 7.500 € | 7.500 € | 7.500 € |\n'
  '| Schulsozialarbeit an Grundschulen, Gymnasien, Berufsbildenden Schulen (IST-Zahl) | 1 | 0 | 2 | 5 | 35 | 35 | 35 | 35 |\n'
  '| Mittel aus 531800 | 32.597 € | 0 € | 26.854 € | 150.000 € | 425.000 € | 600.000 € | 600.000 € | 600.000 € |\n'
  '| Durchschnitt pro Projekt | 32.597 € | 0 € | 13.427 € | 30.000 € | 12.143 € | 17.143 € | 17.143 € | 17.143 € |'),
 (71,'Tabelle','36332 Kennzahlen [Bild-Tabelle, abgeschrieben]',
  '| Kennzahlen | per 31.12. 2020 | per 31.12. 2021 | per 31.12. 2022 | per 31.05. 2023 | 2024 | 2025 | 2026 | 2027 |\n|---|---|---|---|---|---|---|---|---|\n'
  '| Inobhutnahmen §42 kumuliert | 11,00 | 23,00 | 32,00 | 22,00 | 15,00 | 15,00 | 15,00 | 15,00 |\n'
  '| Inobhutnahmen §42a kumuliert | 0,00 | 14,00 | 22,00 | 3,00 | 5,00 | 5,00 | 5,00 | 5,00 |\n'
  '| Heimunterbringung - minderjährige | 8,75 | 8,33 | 16,08 | 14,20 | 16,00 | 16,00 | 16,00 | 16,00 |\n'
  '| Betreutes Wohnen - minderjährige | 0,92 | 0,75 | 2,75 | 11,20 | 5,00 | 5,00 | 5,00 | 5,00 |\n'
  '| Heimunterbringung - volljährige | 1,08 | 0,75 | 0,00 | 0,00 | 1,00 | 1,00 | 1,00 | 1,00 |\n'
  '| Betreutes Wohnen - volljährige | 3,33 | 2,42 | 3,08 | 4,60 | 5,00 | 5,00 | 5,00 | 5,00 |\n'
  '| Inobhutnahme §42 i.V.m. §33 | 1,00 | 0,00 | 7,00 | 6,00 | 5,00 | 5,00 | 5,00 | 5,00 |\n'
  '| Erziehungsbeistand §§ 27/30 | 0,00 | 0,00 | 0,92 | 2,00 | 2,00 | 2,00 | 2,00 | 2,00 |\n'
  '| Nachbetreuung junge Volljährige | 6,83 | 3,50 | 0,42 | 2,00 | 5,00 | 5,00 | 5,00 | 5,00 |\n'
  '| Intensive sozialpädagogische Einzelbetreuung - minderjährige | 0,58 | 0,00 | 0,25 | 1,00 | 2,00 | 2,00 | 2,00 | 2,00 |'),
 (80,'Abbildung','Abfallmengen 2014–2022 in Tonnen (Liniendiagramm) [aus Grafik abgelesen]',
  'Liniendiagramm, y-Achse t (0–25.000), x-Achse 2014–2022. Abgelesen (gerundet): Restabfall 2016 rund 24.000, 2017–2022 rund 21.400 / 21.200 / 21.100 / 22.000 / 22.200 / 21.200 (2014/2015 oberhalb der Legende, nicht ablesbar); '
  'Baum- und Strauchschnitt 2015–2022 rund 17.000 / 15.700 / 14.800 / 13.300 / 14.400 / 15.600 / 18.100 / 14.600; '
  'Sperrmüll 2014–2022 rund 8.700 / 8.600 / 8.900 / 9.300 / 10.100 / 10.300 / 11.400 / 11.400 / 10.000; '
  'Papier, Pappe, Kartonagen rund 10.200 / 10.100 / 10.300 / 10.100 / 10.000 / 10.100 / 10.400 / 10.600 / 9.800; '
  '„gelbe Tonne“ rund 9.300 / 9.600 / 9.800 / 9.400 / 9.100 / 9.000 / 9.400 / 9.300 / 8.700; '
  'Bioabfall rund 2.800 / 2.700 / 2.800 / 3.200 / 3.200 / 3.300 / 3.500 / 3.800 / 3.400; Flurberäumung (Siedlungsabfälle) durchgehend rund 400.'),
]
TOPS=[600,470,90,60,280,60,270,290,100,400,370,60,490,420,525,104,531,576,57]   # Lage (pt von oben) je Eintrag, für die Zuordnung
for (p,art,ub,txt),top in zip(BILDER,TOPS):
    e=ctx_at(p,top)
    c=dict(e[2]) if e else dict(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None)
    if ub.startswith('36332 Kennzahlen'):   # Tabelle steht vor der Produktüberschrift 36332 (S. 72), beschriftet mit 36332
        c.update(pnr='36332',pname='Hilfen für unbegleitete minderjährige Flüchtlinge')
    recs.append(dict(jahr=2024,dokument="Kurzfassung",quelle_pdf=PDF,seite=p,ebene='Vorbericht',th=c['th'],budget=c['budget'],amt=c['amt'],
        produkt_nr=c['pnr'],produkt_name=c['pname'],abschnitt=art,ueberschrift=ub,text=txt))
# 6) Tabellen mit verrutschter Spaltenlage (verbundene Zellen, Seitenumbruch): am Seitenbild korrigiert
KORR={
 (21,'| EUR | 2018'):'| EUR | 2018 | 2019 | 2020 | 2021 | 2022 |\n|---|---|---|---|---|---|\n'
  '| Eigenkapital | 111.621.591,83 | 113.878.566,35 | 124.407.871,47 | 130.081.370,81 | 135.548.488,26 |\n'
  '| Rücklagen | 12.712.420,72 | 21.872.558,38 | 21.872.558,38 | 26.562.807,85 | 31.619.552,04 |\n'
  '| Sonderrücklage | 10.753.753,17 | 4.173.365,90 | 5.085.716,32 | 6.489.422,88 | 14.352.279,38 |\n'
  '| Jahresüberschuss | 9.837.323,06 | 2.897.967,66 | 10.449.415,12 | 5.801.276,91 | 5.438.727,14 |',
 (21,'| Bilanzkennzahlen in %'):'| Bilanzkennzahlen in % | Bilanz 2014 | Bilanz 2015 | Bilanz 2016 | Bilanz 2017 | Bilanz 2018 | Bilanz 2019 | Bilanz 2020 | Bilanz 2021 | Bilanz 2022 | Entwicklung 2021/2022 |\n|---|---|---|---|---|---|---|---|---|---|---|',
 (24,'| -EUR-'):'| -EUR- | Festsetzung 2021 | Festsetzung 2022 | Festsetzung 2023 | Plan 2024 |\n|---|---|---|---|---|',
 (25,'| Investitionspauschale'):'| -EUR- (Fortsetzung von S. 24) | Festsetzung 2021 | Festsetzung 2022 | Festsetzung 2023 | Plan 2024 |\n|---|---|---|---|---|\n'
  '| Investitionspauschale | 2.554.777 | 3.076.821 | 4.114.609 | 4.116.700 |\n| Kommunaler Tiefbau |  |  | 2.411.631 | 2.409.400 |\n'
  '| (Summe) | 49.250.885 | 49.678.170 | 63.867.331 | 75.204.000 |',
 (26,'|  |  |  | 1.395.808,46'):'| EUR (Fortsetzung von S. 25) | Festsetzung KUL 2023 | vorläufige KUL 2024 | Differenz |\n|---|---|---|---|\n'
  '| Kabelsketal | 5.263.820,00 | 6.659.628,46 | 1.395.808,46 |',
 (64,'| Kennzahlen |  | 2021'):'| Kennzahlen | 2021 (Erträge = Anordnungssoll) | 2022 (Erträge = Anordnungssoll) | Plan 2023 | Plan 2024 | Plan 2025 | Plan 2026 | Plan 2027 |\n|---|---|---|---|---|---|---|---|',
 (66,'| Kennzahlen | per 31.12.'):'| Kennzahlen | per 31.12.2020 | per 31.12.2021 | per 31.12.2022 | Plan 2023 | Plan 2024 | Plan 2025 | Plan 2026 | Plan 2027 |\n|---|---|---|---|---|---|---|---|---|',
 (66,'|  | per<br>31.12.<br>2020'):'| Kennzahlen | per 31.12.2020 | per 31.12.2021 | per 31.12.2022 | Plan 2023 | Plan 2024 | Plan 2025 | Plan 2026 | Plan 2027 |\n|---|---|---|---|---|---|---|---|---|',
 (67,'| Kennzahlen | per | per'):'| Kennzahlen | per 31.12.2020 | per 31.12.2021 | per 31.12.2022 | Plan 2023 | Plan 2024 | Plan 2025 | Plan 2026 | Plan 2027 |\n|---|---|---|---|---|---|---|---|---|\n'
  '| Anzahl gestellter Anträge | 389 | 303 | 358 | 400 | 400 | 400 | 400 | 400 |\n'
  '| Anzahl geförderter Projekte | 267 | 193 | 271 | 370 | 370 | 370 | 370 | 370 |\n'
  '| Anzahl geförderter Träger | 63 | 64 | 69 | 102 | 102 | 102 | 102 | 102 |\n'
  '| davon freie Träger | 51 | 52 | 57 | 87 | 87 | 87 | 87 | 87 |\n'
  '| davon öffentliche Träger | 12 | 12 | 12 | 15 | 15 | 15 | 15 | 15 |\n'
  '| geförderte Anträge für Betriebskostenzuschüsse | 43 | 40 | 42 | 47 | 47 | 47 | 47 | 47 |\n'
  '| Personalkostenzuschüsse | 39 | 36 | 35 | 44 | 44 | 44 | 44 | 44 |\n'
  '| Ausgaben gesamt in EUR | 991.140 | 1.216.471 | 1.025.583 | 1.231.000 | 1.315.000 | 1.336.000 | 1.359.000 | 1.381.000 |\n'
  'Ausgaben aus Sachkonten 527113/51..; 531200; 531800; 531802; 531804; 531805',
}
def korr_kopf(text,neu):
    """neu = vollständige Tabelle (hat mehr als Kopf+Trenner) oder nur neuer Kopf: dann Datenzeilen übernehmen,
    Leerzellen-Spalten so entfernen, dass die Spaltenzahl zum Kopf passt (nur Spalten, die in allen Datenzeilen leer sind)."""
    if neu.count('\n')>1: return neu
    kopf_n=neu.split('\n')[0].count('|')-1
    rows=[[c.strip() for c in z.strip().strip('|').split('|')] for z in text.split('\n')[2:]]
    rows=[r for r in rows if any(r)]
    # Unterzeilen des alten Kopfes (nur Jahres-/Einheitsangaben, keine Zahlen in Datenspalten) verwerfen
    rows=[r for r in rows if not all(re.fullmatch(r'(19|20)\d\d|Bilanz',c) for c in r if c)]   # Kopf-Restzeilen (nur Jahreszahlen)
    out=[]
    for r in rows:
        if len(r)>kopf_n:
            r=[r[0] or '(Summe)']+[c for c in r[1:] if c]
            if len(r)<kopf_n: r+=['']*(kopf_n-len(r))
        out.append('| '+' | '.join(r)+' |')
    return neu+'\n'+'\n'.join(out)
_used=set()
for r in recs:
    if r['abschnitt']!='Tabelle': continue
    for (p,pre),neu in KORR.items():
        if r['seite']==p and r['text'].startswith(pre) and (p,pre) not in _used:
            r['text']=korr_kopf(r['text'],neu); r['ueberschrift']+=' [Spalten am Seitenbild korrigiert]'; _used.add((p,pre)); break
assert len(_used)==len(KORR), set(KORR)-_used
recs.sort(key=lambda r:(r['seite']))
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
