R=sys.argv[1]
import pymupdf,re
doc=pymupdf.open(R+'/raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf')
num=re.compile(r'^-?[\d.]+(,\d+)?$')
def val(s): return float(s.replace('.','').replace(',','.'))
def z25(p):
    L=[l.strip().replace('\xad','-') for l in doc[p-1].get_text().split('\n')]
    got=None
    for i,l in enumerate(L):
        if re.match(r'^25\s*=\s*Ergebnis$',l):
            v=[];j=i+1
            while len(v)<6 and j<len(L):
                if num.match(L[j]): v.append(val(L[j]))
                elif v: break
                j+=1
            if len(v)==6: got=v
    return got
P=list(csv.DictReader(open(R+'/analysen/gesamtbericht/out/produkte.csv')))
bad=0
for r in P:
    v=z25(int(r['seite'])); e=[float(r[f'ergebnis_{y}']) for y in range(2025,2031)]
    if not v or any(abs(a-b)>0.01 for a,b in zip(v,e)): bad+=1; print('ABW',r['produkt_nr'],r['seite'],e,v)
print('Produkte',len(P),'abw',bad)
# KI Punkt 6: brutto/netto je TH 2026->2027
for th in ('04','06'):
    d=[float(r['ergebnis_2027'])-float(r['ergebnis_2026']) for r in P if r['teilhaushalt']==th]
    print('TH',th,'brutto',round(sum(abs(x) for x in d)/1e6,1),'netto',round(sum(d)/1e6,1))
t4=[sum(float(r[f'ergebnis_{y}']) for r in P if r['teilhaushalt']=='04') for y in range(2025,2031)]
print('TH04',[round(x/1e6,2) for x in t4])
A=list(csv.DictReader(open(R+'/analysen/gesamtbericht/out/auffaelligkeiten.csv')))
pw=[a for a in A if a['muster']=='Plan weit vom Ist' and a['schluessel']!='61111']
neg=[a for a in pw if float(a['betrag_eur'])<0]; pos=[a for a in pw if float(a['betrag_eur'])>0]
print('Plan weit vom Ist ohne 61111:',len(neg),round(sum(-float(a['betrag_eur']) for a in neg)/1e6,1),'|',len(pos),round(sum(float(a['betrag_eur']) for a in pos)/1e6,1))
from collections import Counter; print(Counter(a['muster'] for a in A))
