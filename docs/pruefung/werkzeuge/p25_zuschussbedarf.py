import pymupdf,re,csv,sys
R=sys.argv[1]
doc=pymupdf.open(R+'/raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf')
num=re.compile(r'^-?[\d.]+(,\d+)?$')
def val(s): return float(s.replace('.','').replace(',','.'))
def lines(p): return [l.strip().replace('\xad','-') for l in doc[p-1].get_text().split('\n')]
def after(L,i,n=6):
    out=[];j=i+1
    while len(out)<n and j<len(L):
        if num.match(L[j]): out.append(val(L[j]))
        elif out: break
        j+=1
    return out
rows=list(csv.DictReader(open(R+'/analysen/aufgabenart/freiwillig/kennzahlen.csv'),delimiter=';'))
for r in rows:
    p=int(r['seite']); L=lines(p); exp=[float(r[f'zb_{y}']) for y in range(2025,2031)]
    if r['typ']=='produkt':
        txt=' '.join(L)
        ok_prod = r['schluessel'] in txt.replace('\xad','-')
        idx=[i for i,l in enumerate(L) if re.match(r'^25 =\s+Ergebnis$',l) or l=='25 =    Ergebnis' or re.match(r'^25\s*=\s*Ergebnis',l)]
        got=None
        for i in idx:
            v=after(L,i)
            if len(v)==6: got=[-x for x in v]
        st='OK' if got and all(abs(a-b)<0.01 for a,b in zip(got,exp)) else 'DIFF'
        print(r['nr'],r['schluessel'],p,'prod_on_page',ok_prod,st,got if st!='OK' else '')
    else:
        print(r['nr'],r['schluessel'],p,'konto',exp)
