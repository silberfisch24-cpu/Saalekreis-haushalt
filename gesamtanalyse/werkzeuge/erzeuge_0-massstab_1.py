# Erzeugt gesamtanalyse/0_massstab/grafiken/0-massstab_1.svg (Einstufung [E], keine Zahlen).
# Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/werkzeuge/erzeuge_0-massstab_1.py
X0,X1,Y0,Y1=110,700,60,380
def px(x): return X0+x*(X1-X0)
def py(y): return Y1-y*(Y1-Y0)
P=[ # x Wirkung belegt, y in der Hand des Kreises, farbe, label, anker, dx, dy
 (0.92,0.10,'g','Landesprogramm mit Abbaupfad','end',-12,-10),
 (0.86,0.04,'g','Konjunktur, Gewerbesteuer','end',-12,5),
 (0.82,0.60,'o','Kreisumlage erhöhen','end',-12,-4),
 (0.72,0.90,'p','Überschüsse in Rücklage und Tilgung','end',-12,5),
 (0.62,0.74,'p','Bezifferter Pfad, Bericht an Kreistag','end',-12,5),
 (0.55,0.52,'p','Jugendhilfe: Preis je Fall steuern','end',-12,5),
 (0.42,0.84,'p','Personal nach Bedarf bemessen','end',-12,5),
 (0.28,0.96,'p','Freiwillige Leistungen kürzen','start',12,5),
 (0.15,0.66,'p','Vorbeugung, Sozialraum','start',12,5),
]
C={'p':'#17211f','g':'#8d9b97','o':'#c84f00'}
s=[]
a=s.append
a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 470" width="760" height="470" font-family="IBM Plex Sans, Arial, sans-serif" role="img" aria-labelledby="t d">')
a('<title id="t">Was sicher wirkte, lag selten in der Hand des Kreises</title>')
a('<desc id="d">Einstufung von Konsolidierungshebeln nach Belegstärke (waagerecht) und Steuerbarkeit durch den Kreis (senkrecht), abgeleitet aus T16, T17 und T18.</desc>')
a('<rect width="760" height="470" fill="#ffffff"/>')
a('<text x="20" y="28" font-size="17" font-weight="600" fill="#17211f">Was sicher wirkte, lag selten in der Hand des Kreises</text>')
xm,ym=px(0.5),py(0.5)
a(f'<rect x="{xm}" y="{Y0}" width="{X1-xm}" height="{ym-Y0}" fill="#eaefed"/>')
a(f'<line x1="{xm}" y1="{Y0}" x2="{xm}" y2="{Y1}" stroke="#d5dedb" stroke-width="1" stroke-dasharray="4 4"/>')
a(f'<line x1="{X0}" y1="{ym}" x2="{X1}" y2="{ym}" stroke="#d5dedb" stroke-width="1" stroke-dasharray="4 4"/>')
a(f'<line x1="{X0}" y1="{Y1}" x2="{X1}" y2="{Y1}" stroke="#5b6b67" stroke-width="1"/>')
a(f'<line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y1}" stroke="#5b6b67" stroke-width="1"/>')
a(f'<text x="{X1-8}" y="{Y0+18}" text-anchor="end" font-size="12" font-weight="600" fill="#17211f">Hier ansetzen</text>')
a(f'<text x="{X1-8}" y="{ym+20}" text-anchor="end" font-size="12" fill="#5b6b67">wirkt, aber nicht planbar</text>')
a(f'<text x="{X0+8}" y="{Y1-10}" font-size="12" fill="#5b6b67">weder belegt noch steuerbar</text>')
for x,y,c,l,an,dx,dy in P:
    cx,cy=px(x),py(y)
    a(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="6" fill="{C[c]}" stroke="#ffffff" stroke-width="2"/>')
    a(f'<text x="{cx+dx:.0f}" y="{cy+dy:.0f}" text-anchor="{an}" font-size="12.5" fill="#17211f">{l}</text>')
    if c=='o': a(f'<text x="{cx+dx:.0f}" y="{cy+dy+15:.0f}" text-anchor="{an}" font-size="11.5" fill="#c84f00">verschiebt Last auf Gemeinden</text>')
a(f'<text x="{X0}" y="{Y1+20}" font-size="12" fill="#5b6b67">schwach</text>')
a(f'<text x="{X1}" y="{Y1+20}" text-anchor="end" font-size="12" fill="#5b6b67">stark</text>')
a(f'<text x="{(X0+X1)/2}" y="{Y1+20}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#17211f">Wirkung in anderen Kommunen belegt</text>')
a(f'<text transform="translate({X0-38},{(Y0+Y1)/2}) rotate(-90)" text-anchor="middle" font-size="12.5" font-weight="600" fill="#17211f">In der Hand des Kreises</text>')
a(f'<text transform="translate({X0-16},{Y1}) rotate(-90)" font-size="12" fill="#5b6b67">Land, Markt</text>')
a(f'<text transform="translate({X0-16},{Y0}) rotate(-90)" text-anchor="end" font-size="12" fill="#5b6b67">Kreis</text>')
a(f'<text x="20" y="{Y1+52}" font-size="11" fill="#5b6b67">Einstufung [E] T20.0 aus T16 (Abschnitt 3), T17 und T18; Lage der Punkte qualitativ, nicht gemessen. Quellen bisher nur als Suchauszug gelesen.</text>')
a(f'<text x="20" y="{Y1+68}" font-size="11" fill="#5b6b67">Dunkel = vom Kreis steuerbar · hellgrau = von außen · orange = wirkt für den Kreis, belastet die Gemeinden.</text>')
a('</svg>')
import sys
open(sys.argv[1] if len(sys.argv)>1 else 'gesamtanalyse/0_massstab/grafiken/0-massstab_1.svg','w').write('\n'.join(s)+'\n')
