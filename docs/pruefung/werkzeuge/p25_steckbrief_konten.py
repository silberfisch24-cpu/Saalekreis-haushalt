import pymupdf,re,sys
R=sys.argv[1]
doc=pymupdf.open(R+'/raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf')
num=re.compile(r'^-?[\d.]+(,\d+)?$')
def val(s): return round(float(s.replace('.','').replace(',','.')))
md=open(R+'/analysen/aufgabenart/freiwillig/STECKBRIEFE.md').read().split('\n')
cur=None;page=None;checked=0;bad=[];inkonten=False
pdfcache={}
def pdfkonten(p):
    if p in pdfcache: return pdfcache[p]
    d={}
    for q in range(max(1,p-3),p+1):
        L=[l.strip().replace('\xad','-') for l in doc[q-1].get_text().split('\n')]
        for i,l in enumerate(L):
            m=re.match(r'^(\d{6}) - ',l)
            if m:
                v=[];j=i+1
                while len(v)<6 and j<len(L):
                    if num.match(L[j]): v.append(val(L[j]))
                    elif v: break
                    j+=1
                if len(v)==6: d.setdefault(m.group(1),[]).append((q,v))
    pdfcache[p]=d; return d
for l in md:
    m=re.match(r'^\*\*Teilergebnisplan\*\* \((\d+)\)',l)
    if m: page=int(m.group(1))
    if l.startswith('### '): cur=l; page=None
    if l.startswith('**Sachkonten**'): inkonten=True; continue
    if inkonten and l.startswith('| ') and re.match(r'^\| \d{6}',l):
        c=[x.strip() for x in l.strip('|').split('|')]
        k=c[0].split()[0]; v=[int(x.replace('.','')) for x in c[2:8]]
        if page is None: continue
        d=pdfkonten(page); checked+=1
        cands=d.get(k,[])
        if not any(cv==v for q,cv in cands): bad.append((cur,page,k,v,cands[:2]))
    elif inkonten and not l.startswith('|') and l.strip(): inkonten=False
print('geprüft',checked,'abweichend',len(bad))
for b in bad[:40]: print(b)
