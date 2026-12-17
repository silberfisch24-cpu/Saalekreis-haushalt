# Erzeugt gesamtanalyse/0_massstab/grafiken/0-01_2.svg (Controlling in vier Stufen; Einstufung [E], keine Zahlen).
# Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/werkzeuge/erzeuge_0-01_2.py
import sys
W, H = 760, 520
X_ST, X_AB, X_BE = 20, 190, 480   # Spalten: Stufe, gibt vor, berichtet
STUFEN = [  # Kürzel, Stufe, gibt vor (nach unten), berichtet / liefert (nach oben)
 ('S1', 'Kreistag', ['Ausgleichsjahr und Maßnahmenliste', 'beschließt das Konzept selbst'],
  ['erhält mehrmals im Jahr Ist und Prognose', 'jährlich den Umsetzungsbericht']),
 ('S2', 'Landrat', ['Budgets und Ziele je Dezernat', 'Sperren mit Wirkungsziel'],
  ['berichtet dem Kreistag', 'sofort bei wesentlicher Verschlechterung']),
 ('S3', 'Dezernenten', ['Ziele je Amt', 'Controllinggespräch je Quartal'],
  ['bündeln Prognosen und Gegenmaßnahmen', 'je Dezernat eine Seite']),
 ('S4', 'Amtsleiter', ['verantworten ihr Budget', 'Fachcontrolling in großen Ämtern'],
  ['melden monatlich Ist und Prognose', 'Abweichungen früh, mit Vorschlag']),
]
Y0, ZH = 78, 82
s = []
a = s.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 40 {W} {H-40}" width="{W}" height="{H-40}" font-family="IBM Plex Sans, Arial, sans-serif" role="img" aria-labelledby="t d">')
a('<title id="t">Ein Zahlenwerk, vier Stufen: Vorgaben gehen nach unten, Prognosen nach oben</title>')
a('<desc id="d">Controlling in vier Stufen (Kreistag, Landrat, Dezernenten, Amtsleiter): je Stufe, was sie vorgibt und was sie berichtet. Einstufung T20.0.</desc>')
a(f'<rect y="40" width="{W}" height="{H-40}" fill="#ffffff"/>')
a(f'<text x="{X_AB}" y="{Y0-14}" font-size="12.5" font-weight="600" fill="#17211f">gibt vor</text>')
a(f'<text x="{X_BE}" y="{Y0-14}" font-size="12.5" font-weight="600" fill="#17211f">berichtet</text>')
for i, (k, name, ab, be) in enumerate(STUFEN):
    y = Y0 + i * ZH
    if i % 2 == 0:
        a(f'<rect x="10" y="{y}" width="{W-20}" height="{ZH-4}" fill="#e7ecea"/>')
    a(f'<text x="{X_ST+8}" y="{y+34}" font-size="15" font-weight="600" fill="#17211f">{name}</text>')
    a(f'<text x="{X_ST+8}" y="{y+54}" font-size="12" fill="#5b6b67">{k}</text>')
    for j, t in enumerate(ab):
        a(f'<text x="{X_AB}" y="{y+30+j*20}" font-size="12.5" fill="#17211f">{t}</text>')
    for j, t in enumerate(be):
        a(f'<text x="{X_BE}" y="{y+30+j*20}" font-size="12.5" fill="#17211f">{t}</text>')
# Pfeile: links nach unten (Vorgaben), rechts nach oben (Berichte)
yt, yb = Y0 + 8, Y0 + 4 * ZH - 12
xa, xb = X_AB - 22, X_BE - 22
a(f'<line x1="{xa}" y1="{yt}" x2="{xa}" y2="{yb-8}" stroke="#5b6b67" stroke-width="2"/>')
a(f'<path d="M{xa-6},{yb-10} L{xa},{yb} L{xa+6},{yb-10} Z" fill="#5b6b67"/>')
a(f'<line x1="{xb}" y1="{yb}" x2="{xb}" y2="{yt+8}" stroke="#c84f00" stroke-width="2"/>')
a(f'<path d="M{xb-6},{yt+10} L{xb},{yt} L{xb+6},{yt+10} Z" fill="#c84f00"/>')
yf = Y0 + 4 * ZH + 22
a(f'<text x="20" y="{yf}" font-size="12.5" fill="#17211f">Grundlage aller Stufen: dieselben Zahlen aus der Kosten- und Leistungsrechnung, nach oben verdichtet.</text>')
for j, t in enumerate(['Einstufung [E] T20.0. Rechtspflicht: § 26 KomHVO (Kreistag mehrmals jährlich, sofort bei Verschlechterung)',
                       'und MI-Hinweise HKK Nr. 1.3 und 2 (Beschluss durch den Kreistag, jährlicher Umsetzungsbericht).',
                       'Takte und Aufgaben der Stufen 2 bis 4 sind Praxis anderer Kreise (T21, am Original gelesen) und Vorschlag, keine Rechtspflicht.']):
    a(f'<text x="20" y="{yf+30+j*16}" font-size="11" fill="#5b6b67">{t}</text>')
a('</svg>')
open(sys.argv[1] if len(sys.argv) > 1 else 'gesamtanalyse/0_massstab/grafiken/0-01_2.svg', 'w').write('\n'.join(s) + '\n')
