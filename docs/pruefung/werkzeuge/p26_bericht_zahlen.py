import pymupdf,re,sys
R=sys.argv[1]
doc=pymupdf.open(R+'/raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf')
num=re.compile(r'^-?[\d.]+(,\d+)?$')
def val(s): return float(s.replace('.','').replace(',','.'))
cache={}
def z25(p):
    if p in cache: return cache[p]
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
    cache[p]=got; return got
t=open(R+'/analysen/gesamtbericht/BERICHT_HH2027.md').read()
def T(s): return float(s.replace('.','').replace(',','.').replace('−','-'))
n=bad=0
# Produktzeilen: "- 11111 Name: −1.962,5 → **−1.815,0** TEUR (...); 2030: −1.902,6 (S. 286)"
for m in re.finditer(r'^- (\d{5}) [^\n]*?: ([−\-\d.,]+) → \*\*([−\-\d.,]+)\*\* TEUR[^\n]*?2030: ([−\-\d.,]+) \(S\. (\d+)\)',t,re.M):
    nr,a,b,c,p=m.groups(); v=z25(int(p)); n+=1
    exp=[T(a),T(b),T(c)]
    if not v or any(abs(x-y/1000)>0.051 for x,y in zip(exp,[v[1],v[2],v[5]])):
        bad+=1; print('PROD',nr,p,exp,v)
print('Produktzeilen',n,'abw',bad)
# Teilhaushalt-Tabelle
n=bad=0
for m in re.finditer(r'^\| (\d\d) \| [^|]+\| ([^|]+)\| ([^|]+)\| \*\*([^*]+)\*\* \| ([^|]+)\|.*S\. (\d+) \|$',t,re.M):
    th,a,b,c,d,p=m.groups(); v=z25(int(p)); n+=1
    exp=[T(x.strip()) for x in (a,b,c,d)]
    if not v or any(abs(x-y/1000)>0.051 for x,y in zip(exp,[v[0],v[1],v[2],v[5]])): bad+=1; print('TH',th,p,exp,v)
print('TH',n,'abw',bad)
