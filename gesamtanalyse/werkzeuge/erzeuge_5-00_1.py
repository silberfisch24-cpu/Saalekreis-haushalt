# Erzeugt gesamtanalyse/0_einleitung/5_grundprinzipien/grafiken/5-00_1.svg
# Hebel nach Rechtsbindung (Zeilen) und Kostenart (Spalten); Einstufung [E], keine Zahlen.
# Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/werkzeuge/erzeuge_5-00_1.py
import sys
TEXT, GEDAEMPFT, RASTER = '#17211f', '#5b6b67', '#d5dedb'
SCHNELL, LANGSAM, KEIN = '#cce3f0', '#e7ecea', '#ffffff'
RB = {'echte Pflicht': '#6e7b77', 'Pflicht mit Spielraum': '#0c6466', 'freiwillig': '#6b4c9a'}
SPALTEN = ['Sach- und Transferaufwand', 'Personal', 'Abschreibungen, Verrechnung']
ZEILEN = [  # Stufe, Zellen (Text Zeile 1, Text Zeile 2, Füllung)
 ('freiwillig', [('ab 2028 kürzbar', 'Best Case 25 %', SCHNELL),
                 ('nur über Abgänge', 'langsam, bis 2032', LANGSAM),
                 ('kein kurzfristiger Hebel', '', KEIN)]),
 ('Pflicht mit Spielraum', [('Preis, Menge, Form, Dauer', 'Plan auf Ist-Niveau', SCHNELL),
                            ('nur über Abgänge', 'Fallpersonal ausgenommen', LANGSAM),
                            ('kein kurzfristiger Hebel', '', KEIN)]),
 ('echte Pflicht', [('kein eigener Hebel', 'nur Fragen an Bund/Land', KEIN),
                    ('nur über Abgänge', 'langsam, bis 2032', LANGSAM),
                    ('kein kurzfristiger Hebel', '', KEIN)]),
]
W, X0, Y0, CW, CH = 760, 190, 40, 185, 74
s = []
a = s.append
H = Y0 + 3 * CH + 70
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="IBM Plex Sans, Arial, sans-serif" role="img" aria-labelledby="t d">')
a('<title id="t">Schnell wirkt nur, was weder Gesetz noch Arbeitsvertrag bindet</title>')
a('<desc id="d">Raster: Rechtsbindung (Zeilen) gegen Kostenart (Spalten); je Feld, welcher Hebel wirkt. Einstufung T20.0 nach den Grundprinzipien GP1 bis GP3.</desc>')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
for j, t in enumerate(SPALTEN):
    a(f'<text x="{X0 + j*CW + CW/2:.0f}" y="{Y0-14}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{TEXT}">{t}</text>')
for i, (stufe, zellen) in enumerate(ZEILEN):
    y = Y0 + i * CH
    a(f'<rect x="20" y="{y+2}" width="6" height="{CH-4}" fill="{RB[stufe]}"/>')
    a(f'<text x="34" y="{y+CH/2+5:.0f}" font-size="13" font-weight="600" fill="{TEXT}">{stufe}</text>')
    for j, (t1, t2, f) in enumerate(zellen):
        x = X0 + j * CW
        a(f'<rect x="{x+2}" y="{y+2}" width="{CW-4}" height="{CH-4}" fill="{f}" stroke="{RASTER}" stroke-width="1"/>')
        yy = y + CH/2 + (0 if t2 else 5)
        a(f'<text x="{x+CW/2:.0f}" y="{yy:.0f}" text-anchor="middle" font-size="12.5" fill="{TEXT}">{t1}</text>')
        if t2:
            a(f'<text x="{x+CW/2:.0f}" y="{yy+18:.0f}" text-anchor="middle" font-size="11.5" fill="{GEDAEMPFT}">{t2}</text>')
yl = Y0 + 3 * CH + 26
a(f'<rect x="20" y="{yl-11}" width="14" height="14" fill="{SCHNELL}" stroke="{RASTER}"/><text x="40" y="{yl}" font-size="11.5" fill="{GEDAEMPFT}">wirkt ab 2028</text>')
a(f'<rect x="150" y="{yl-11}" width="14" height="14" fill="{LANGSAM}" stroke="{RASTER}"/><text x="170" y="{yl}" font-size="11.5" fill="{GEDAEMPFT}">wirkt langsam</text>')
a(f'<rect x="280" y="{yl-11}" width="14" height="14" fill="{KEIN}" stroke="{RASTER}"/><text x="300" y="{yl}" font-size="11.5" fill="{GEDAEMPFT}">kein kurzfristiger Hebel</text>')
a(f'<text x="20" y="{yl+22}" font-size="11" fill="{GEDAEMPFT}">Einstufung [E] T20.0 nach GP1–GP3. Begründete Werte eines Steckbriefs (Vergleich, konkrete Maßnahme) gehen der Regel vor.</text>')
a('</svg>')

if __name__ == '__main__':
    ziel = sys.argv[1] if len(sys.argv) > 1 else 'gesamtanalyse/0_einleitung/5_grundprinzipien/grafiken/5-00_1.svg'
    open(ziel, 'w').write('\n'.join(s) + '\n')
