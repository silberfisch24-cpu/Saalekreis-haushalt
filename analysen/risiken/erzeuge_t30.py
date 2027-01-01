#!/usr/bin/env python3
"""T30 – Risiken der Finanzplanung bis 2032 (übergreifendes Risikoregister).

Aufruf aus dem Repo-Root:  python3 -I analysen/risiken/erzeuge_t30.py

Frage (Christian, 21.12.2026): Welche Risiken bildet die mittelfristige Finanzplanung (HH 2027, Finanzplanung 2028–2030)
nicht oder nicht ausreichend ab, welchen Einfluss hätten sie auf die Haushalte bis 2032, und wie wahrscheinlich sind sie?

Aufbau ohne Doppelzählung (Abgrenzung Christian 21.12.2026):
  Gruppe A  im Realszenario (T19 B0-real: Trends nach Methode B0, Kassenkreditzins 3 %, Unterhaltsvorschuss nach Ist) → Zerlegung B0-real minus Plan B0
  Gruppe E  Risiken von außen (früher „erhöhte Risiken“): schlechter als Trend oder heutiger Zins (nicht im Realszenario)
  Gruppe P  politische Risiken: Mehrbelastung nur durch Beschluss, Fortführung wahrscheinlicher (nicht im Realszenario)
Wirkung je Jahr 2028–2032 als Spanne (unten/oben), nominal = Preisstand des jeweiligen Jahres (Regel B5).

Quellen: DB (HH2027_T1, HH2027_T2WP, Vorjahres-DBs), T19 analysen/szenarien/out/t19_szenarien.csv, Teil C/V der Gesamtanalyse.
Kennzeichnung: F Fakt, R Rechnung, A Annahme, E Einstufung T30.  Ausgaben: analysen/risiken/out/
"""
import csv
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'risiken', 'out')
os.makedirs(OUT, exist_ok=True)
JAHRE = [2028, 2029, 2030, 2031, 2032]
PREIS = 0.035          # Regel B5: Tarif/Preis 3,5 % je Jahr
ZINS = 0.03            # wie T19: Mehrfehlbetrag als Kassenkredit mit 3 %
FEHLER = []


def pruefe(ok, text):
    if not ok:
        FEHLER.append(text)


def db(name='haushalt.sqlite'):
    return sqlite3.connect(os.path.join(ROOT, 'db', name))


C = db()


def wert(schluessel, jahr, dok='HH2027_T1', ebene='konto', zeile=None):
    q = 'select betrag_eur, seite from wert where dokument_id=? and schluessel=? and jahr=? and ebene=?'
    par = [dok, schluessel, jahr, ebene]
    if zeile is not None:
        q += ' and zeile_nr=?'
        par.append(zeile)
    r = C.execute(q, par).fetchone()
    if r is None:
        sys.exit(f'Wert fehlt: {dok} {schluessel} {jahr}')
    return r[0] / 1e6, r[1]


def text(dok, seite):
    return C.execute('select text from seite where dokument_id=? and seite=?', (dok, seite)).fetchone()[0]


def de(x, nd=1):
    s = f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return s.replace('-', '−')


# ---------------------------------------------------------------------------
# 1 Modell T19: Plan B0 und korrigierte Planung B1 (a, b, c)
# ---------------------------------------------------------------------------
T19 = {}
with open(os.path.join(ROOT, 'analysen', 'szenarien', 'out', 't19_szenarien.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        T19[(r['szenario'], int(r['jahr']))] = {k: float(v) for k, v in r.items() if k not in ('szenario', 'jahr', 'kennzeichnung')}
# Realszenario nach Methode B0 (Entscheidung 24.12.2026): eigene Datei von T19, gleiche Spalten wie B1-a.
# Gegenüber B1-a ohne belegte Einmaleffekte, mit Korrektur Unterhaltsvorschuss und ohne Umbuchung Ist 2020.
with open(os.path.join(ROOT, 'analysen', 'szenarien', 'out', 't19_realszenario_b0.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        T19[(r['szenario'], int(r['jahr']))] = {k: float(v) for k, v in r.items() if k not in ('szenario', 'jahr', 'kennzeichnung')}
REAL = 'B0-real'

BLOECKE = [  # (Feld, Name, Vorzeichen: Ergebnisbeitrag)
    ('personal', 'Personal', -1), ('jugend_ohne_personal', 'Jugend ohne Personal', 1),
    ('soziales_ohne_personal', 'Soziales ohne Personal', 1), ('uebrige_ohne_personal', 'übrige Bereiche ohne Personal', 1),
    ('deckungsmittel_th10', 'Deckungsmittel (darin Kreisumlage)', 1), ('zins_kassenkredit', 'Kassenkreditzins', -1)]


def abstand(feld, vz, j, s=REAL, basis='B0'):
    """Verschlechterung gegenüber Basis (positiv = Risiko), Mio. EUR."""
    return -vz * (T19[(s, j)][feld] - T19[(basis, j)][feld])


LUECKE = {s: {j: -T19[(s, j)]['ergebnis'] for j in range(2026, 2033)} for s in ('B0', REAL, 'B1-a', 'B1-b', 'B1-c')}
pruefe(abs(LUECKE[REAL][2032] - 83.687) < 0.01, 'Lücke 2032 Realszenario (B0) weicht von T19 ab')
pruefe(abs(LUECKE['B0'][2032] - 54.613) < 0.01, 'Plan 2032 weicht von T19 ab')
for j in JAHRE:  # Gegenprobe: Blockzerlegung = Ergebnisunterschied
    summe = sum(abstand(f, vz, j) for f, _, vz in BLOECKE)
    pruefe(abs(summe - (LUECKE[REAL][j] - LUECKE['B0'][j])) < 0.01, f'Zerlegung {j} geht nicht auf')

# ---------------------------------------------------------------------------
# 2 Fakten aus der DB [F]
# ---------------------------------------------------------------------------
F = {}
# Unterhaltsvorschuss: Rückgriff (übergeleitete Unterhaltsansprüche) Konto 34111.421299
uvg_ist = {}
for name, jahr in [('haushalt_2020.sqlite', 2018), ('haushalt_2023.sqlite', 2021), ('haushalt_2025.sqlite', 2023),
                   ('haushalt_2026.sqlite', 2024), ('haushalt.sqlite', 2025)]:
    r = db(name).execute("select betrag_eur, dokument_id, seite from wert where schluessel='34111.421299' and jahr=? "
                         "and art='Ergebnis'", (jahr,)).fetchone()
    uvg_ist[jahr] = (r[0] / 1e6, f'{r[1]} S. {r[2]}')
uvg_plan = {j: wert('34111.421299', j)[0] for j in (2027, 2028, 2029, 2030)}
F['uvg'] = {'ist': uvg_ist, 'plan': uvg_plan, 'seite': wert('34111.421299', 2028)[1]}
uvg_mittel = sum(uvg_ist[j][0] for j in (2023, 2024, 2025)) / 3
uvg_lo, uvg_hi = uvg_plan[2028] - uvg_mittel, uvg_plan[2028] - uvg_ist[2025][0]

# Asyl: Pauschale gegen Kosten je Person (Vorbericht S. 64), Zuschussbedarf Produkte 313xx
t64 = text('HH2027_T1', 64)
pruefe('13.500,00 EUR' in t64 and '14.652,85 EUR' in t64 and 'nicht auskömmlich' in t64, 'Asyl-Textstelle S. 64 geändert')
pruefe('1.300 Leistungsberechtigten' in text('HH2027_T1', 64), 'Asyl-Personenzahl S. 64 geändert')
asyl_luecke27 = 1300 * (14652.85 - 13500.00) / 1e6
asyl_zb = {j: -sum(r[0] for r in C.execute(
    "select betrag_eur from wert where dokument_id='HH2027_T1' and ebene='produkt' and produkt_nr like '313%' "
    "and zeile_nr=25 and jahr=?", (j,))) / 1e6 for j in (2025, 2027, 2030)}
F['asyl'] = {'luecke_2027': asyl_luecke27, 'zuschussbedarf': asyl_zb}

# Schlüsselzuweisung, Kreisumlage, Zinsen (Gesamtplan TH 10, S. 765/767)
sz = {j: wert('61111.411101', j)[0] for j in (2025, 2026, 2027, 2028, 2029, 2030)}
ku = {j: wert('61111.418200', j)[0] for j in (2025, 2026, 2027, 2028, 2029, 2030)}
zins_kk = {j: wert('61211.551701', j)[0] for j in (2025, 2027, 2028, 2030)}
F['fag'] = {'schluesselzuweisung': sz, 'kreisumlage': ku, 'zinsen_kommunalkredite': zins_kk}

# Klinikum (Wirtschaftsplan im HH2027_T2WP): Jahresergebnisse, Liquiditätsdarlehen, nicht finanzierte Investitionen
t87 = text('HH2027_T2WP', 87)
m = re.search(r'Jahresüberschuss/\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)', t87)
kl_erg = dict(zip(range(2023, 2029), (float(x.replace('.', '').replace(',', '.')) / 1000 for x in m.groups())))
pruefe(abs(kl_erg[2027] + 3.2284) < 1e-6, 'Klinikum Ergebnis 2027 geändert')
t80, t79 = text('HH2027_T2WP', 80), text('HH2027_T2WP', 79)
pruefe('Liquiditätsdarlehens des Landkreises Saalekreis' in t80 and 'in Höhe von 10 Mio. EUR' in t80
       and '31.12.2029' in t80, 'Klinikum-Darlehen S. 80 geändert')
pruefe('Gesamt: 22.250 9.500' in t79 and 'nicht gesichert' in t79, 'Klinikum-Investitionen S. 79 geändert')
kl_inv = 22.25 + 9.5
kl_zuschuss = {j: wert('57311.531506', j)[0] for j in (2025, 2027, 2028, 2030)}
pruefe('2,5 Mio. EUR' in text('HH2027_T1', 19), 'Nachtrag Klinikum S. 19 geändert')
# Gültig ist der Erfolgsplan S. 82–83 (Plan 2027–2031); der Block S. 87 ist aus dem Vorjahresplan übernommen (T49, 23.12.)
t83 = text('HH2027_T2WP', 83)
m83 = re.search(r'Jahresüberschuss/Fehlbetrag\s+' + r'\s+'.join([r'([-\d.]+)'] * 10), t83)
kl_ep = dict(zip((2031, 2030, 2029, 2028, 2027), (float(x.replace('.', '')) / 1e6 for x in m83.groups()[:5])))
kl_ep[2026] = float(m83.group(6).replace('.', '')) / 1e6          # Ist 2026 voraussichtlich
kl_ep[2032] = kl_ep[2031] + (kl_ep[2031] - kl_ep[2030])           # [A] fortgeschrieben mit dem Zuwachs 2030→2031
pruefe(abs(kl_ep[2028] + 4.237174) < 1e-6 and abs(kl_ep[2031] + 5.347404) < 1e-6, 'Klinikum Erfolgsplan S. 83 geändert')
F['klinikum'] = {'jahresergebnis_wp': kl_erg, 'erfolgsplan_s83': kl_ep, 'darlehen': 10.0, 'investitionen_ungedeckt_2026_2031': kl_inv,
                 'zuschuss_kreis_57311': kl_zuschuss}

# Förderende Schulsozialarbeit ESF+ (Produkt 36311): Sachaufwand und Zuweisung
ssa_sach = {j: wert('36311.531809', j)[0] for j in (2027, 2028, 2029, 2030)}
ssa_zuw = {j: wert('36311.414105', j)[0] for j in (2027, 2028, 2029, 2030)}
F['esf'] = {'sachaufwand': ssa_sach, 'zuweisung': ssa_zuw}

# Werterhaltung (Teil V, V-02): Gebäude und Kreisstraßen, nur zur Erklärung von Gruppe A
V02 = json.load(open(os.path.join(ROOT, 'gesamtanalyse', 'V_vermoegen', 'daten', 'V-02.json'), encoding='utf-8'))
we = {j: V02['gebaeude_mio'][str(j)]['wert'] + V02['kreisstrassen_mio'][str(j)]['wert'] for j in (2023, 2025, 2027, 2028, 2029, 2030)}
F['werterhaltung'] = we

# ---------------------------------------------------------------------------
# 3 Risikoregister
# ---------------------------------------------------------------------------
# Wahrscheinlichkeit [E] nach festen Kriterien:
#   hoch    schon eingetreten oder seit mindestens 5 Jahren stabiler Verlauf, ohne Gegenmechanismus im Plan
#   mittel  belegte Ursache, Eintritt hängt aber von Dritten (Land, Bund, Tarifparteien, Gemeinden, Beteiligung) ab
#   niedrig nur, wenn mehrere ungünstige Umstände zusammenkommen
R = []


def risiko(rid, gruppe, titel, abbildung, wkt, lo, hi, umstaende, beleg, mfp_text, entscheidung=''):
    R.append({'id': rid, 'gruppe': gruppe, 'titel': titel, 'abbildung': abbildung, 'wkt': wkt,
              'lo': {j: lo[j] for j in JAHRE}, 'hi': {j: hi[j] for j in JAHRE},
              'umstaende': umstaende, 'beleg': beleg, 'mfp': mfp_text, 'entscheidung': entscheidung,
              'real': 'ja' if gruppe == 'A' else 'nein'})


g = lambda feld, vz: {j: abstand(feld, vz, j) for j in JAHRE}
null = {j: 0.0 for j in JAHRE}

# Abgrenzung (Christian 21.12.2026):
#   A  Realszenario (T19 B0-real, Methode B0): Fortschreibung der Trends und automatische Folgen (Kassenkreditzins zum heutigen Satz,
#      Unterhaltsvorschuss nach Ist) – Zerlegung B0-real minus Plan B0
#   E  erhöhte Risiken: Entwicklung schlechter als Trend oder heutiger Satz (nicht im Realszenario)
#   P  politische Risiken: Mehrbelastung nur durch Entscheidung von Kreistag/Landrat (nicht im Realszenario);
#      die Fortführung ist heute wahrscheinlicher als die Beendigung
# Kassenkredit: Plan aus B-04, Realszenario aus T19 (realszenario_b0_jahre), Zins 3 % auf den Plan-Kassenkredit
B04 = json.load(open(os.path.join(ROOT, 'gesamtanalyse', 'B_gesamtlage', 'daten', 'B-04.json'), encoding='utf-8'))
kk_plan = {j: B04['kassenkredit_ende_jahr_mio']['plan'][str(j)] for j in JAHRE}
# Kassenkredit des Realszenarios nach B0: T19 Abschlussrechnung, Block realszenario_b0_jahre (mit Haushaltsresten 2025)
T19AD = json.load(open(os.path.join(ROOT, 'analysen', 'szenarien', 'out', 't19_abschluss_d.json'), encoding='utf-8'))
kk_korr = {j: T19AD['realszenario_b0_jahre']['jahre'][str(j)]['kk_jahresende'] for j in JAHRE}
kk_zins_plan = {j: B04['zins_3_prozent_mio']['plan'][str(j)] for j in JAHRE}
pruefe(abs(kk_plan[2032] - 184.4) < 0.05 and abs(kk_korr[2032] - 289.256) < 0.01, 'Kassenkredit 2032 geändert')
F['kassenkredit'] = {'plan': kk_plan, 'korrigiert': kk_korr, 'zins_plan_3_prozent': kk_zins_plan,
                     'hoechstbetrag_satzung_2027': 20.0, 'grenze_110': B04['grenze_110_mio']}

# Gruppe A – Realszenario (Spanne: unten = belegte Untergrenze, oben = T19 B0-real)
pers = g('personal', -1)
pers_lo = {j: pers[j] * (107.5 - 90.655) / (109.121 - 90.655) for j in JAHRE}   # T25-Modell Tarif 3 %: 107,5 statt 109,1
risiko('A1', 'A', 'Personalaufwand wächst wie im Ist', 'nein', 'hoch', pers_lo, pers,
       'Plan +2,1 % je Jahr ab 2028 setzt eine Dämpfung voraus, die nicht beschlossen ist; Ist 2020–2025 +5,9 % je Jahr '
       '(Tarif rund die Hälfte, Stellen rund ein Drittel).',
       'T19 S1, S3; T25 Gegenprobe (Trend 109,1, Plan fortgeschrieben 90,7, Modell mit Tarif 3 % 107,5)',
       'Finanzplanung +2,1 %/J')
rate_real = lambda feld: ((T19[(REAL, 2032)][feld] / T19[(REAL, 2028)][feld]) ** 0.25 - 1) * 100  # %/J 2028–2032 [R]
HALB = 0.5  # [A] untere Spanne Jugend/Soziales: nur der halbe Abstand zwischen Plan und Ist-Trend tritt ein
jug = g('jugend_ohne_personal', 1)
uvg_diff = uvg_plan[2027] - uvg_ist[2025][0]
risiko('A2', 'A', 'Jugendhilfe wächst wie im Ist (mit Unterhaltsvorschuss nach Ist)', 'teilweise', 'hoch',
       {j: HALB * (jug[j] - uvg_diff) + uvg_diff for j in JAHRE}, jug,
       'Ansätze lagen in 5 von 7 Jahren unter dem Ist; Kosten je Fall Hilfen zur Erziehung seit 2017 +8,2 % je Jahr. '
       'Plan 2027 liegt über dem Trend, ab 2028 nur +5,4 % je Jahr. Darin: Rückgriff Unterhaltsvorschuss nach Ist 2025 '
       f'({de(uvg_ist[2025][0], 2)} statt Plan {de(uvg_plan[2027], 2)} Mio. EUR), das Ist lag seit 2024 stets unter dem Ansatz.',
       f'T19 S1; T3; T27 (Hilfen zur Erziehung, Trend 8,25 %); HH2027_T1 S. {F["uvg"]["seite"]} (Konto 421299)',
       f'Finanzplanung +5,4 %/J statt {de(rate_real("jugend_ohne_personal"))} %; Rückgriff Unterhaltsvorschuss über dem Ist')
soz = g('soziales_ohne_personal', 1)
risiko('A3', 'A', 'Soziales wächst wie im Ist', 'nein', 'hoch', {j: HALB * soz[j] for j in JAHRE}, soz,
       'Bedarf ohne Personal 2021–2025 in jedem Jahr gestiegen (18,5 auf 30,4 Mio. EUR); Plan ab 2028 nur +1,6 % je Jahr, '
       'unter der Preissteigerung.', 'T19 S1, t19_bloecke.csv', f'Finanzplanung +1,6 %/J statt {de(rate_real("soziales_ohne_personal"))} %')
ueb = g('uebrige_ohne_personal', 1)
risiko('A4', 'A', 'Übrige Bereiche: Werterhaltung und Sachkosten', 'nein', 'mittel', null, ueb,
       'Plan senkt den Bedarf ab 2028, vor allem durch weniger Werterhaltung bei Gebäuden und Kreisstraßen (Teil V). '
       'Ob der Bedarf wie 2020–2025 weiter steigt, hängt davon ab, ob die hohe Werterhaltung 2024/25 Nachholbedarf war.',
       'T19 S1, S3 (Empfindlichkeit „übrige wie Plan“); V-02', 'Finanzplanung sinkt −2,5 %/J')
dm = g('deckungsmittel_th10', 1)
risiko('A5', 'A', 'Deckungsmittel: Kreisumlage und Landeszuweisungen nach Trend', 'teilweise', 'hoch', dm, dm,
       'Leunas Rückgang trifft den Kreis 2028 (Verwaltung: −18 Mio. EUR); ab 2030 rechnet das Modell mit Leuna im Mittel '
       '2019–2027 und steigenden Grundlagen der übrigen Gemeinden, dann besser als der Plan. Auftragskostenpauschale und '
       'Ergänzungszuweisungen wachsen wie 2020–2025 um rund 3,8 Mio. EUR je Jahr (bisher in Sprüngen alle zwei bis drei Jahre); die Schlüsselzuweisung bleibt beim Plan.',
       'T19 S2, S3; T19 Abschlussrechnung (Landeszuweisungen); T7', 'Kreisumlage 2028 nach Finanzplanung Leuna; Zuweisungen fast konstant')
zk = g('zins_kassenkredit', -1)
# untere Spanne: Zins auf den Kassenkredit des Plans sicher; der Rest im Verhältnis der unteren zur oberen Mehrbelastung
_kum_lo = _kum_hi = 0.0
zk_lo = {}
for j in JAHRE:
    sicher = min(zk[j], kk_zins_plan[j])
    zk_lo[j] = sicher + (zk[j] - sicher) * (_kum_lo / _kum_hi if _kum_hi else 0.0)
    _kum_lo += pers_lo[j] + HALB * (jug[j] + soz[j])
    _kum_hi += pers[j] + jug[j] + soz[j] + ueb[j]
risiko('A6', 'A', 'Zinsen für Kassenkredite (3 %)', 'nein', 'hoch', zk_lo, zk,
       f'Schon nach Plan braucht der Kreis ab 2028 Kassenkredit (Ende 2032 {de(kk_plan[2032])} Mio. EUR, im Realszenario '
       f'{de(kk_korr[2032])}); Zinsen dafür sind nicht veranschlagt. Gerechnet mit dem heutigen Satz von 3 % auf den '
       'Kassenkredit im Jahresmittel. Die Verwaltung will Kassenkreditzinsen erst ab dem Haushalt 2028 veranschlagen.',
       'T19 S3; B-04 (HH2027_T1 S. 121–122); Antwort Amt für Finanzwesen 07.12.2026', 'keine Kassenkreditzinsen geplant')

# Gruppe E – erhöhte Risiken (nicht im Realszenario)
zplus = {j: zk[j] / ZINS * 0.01 for j in JAHRE}
risiko('E1', 'E', 'Zins 1 Prozentpunkt über 3 %', 'nein', 'niedrig', null, zplus,
       'Tritt ein, wenn die Zinsen für Kassenkredite dauerhaft über 4 % steigen; wirkt auf den ganzen Kassenkredit des '
       'Realszenarios und wächst mit ihm.', 'T19 S3 (Kassenkreditzins); B-04', 'keine Kassenkreditzinsen geplant')
TARIF_PLUS = 0.01  # [A] Tarif 1 Prozentpunkt je Jahr über dem Trend ab 2028 (Trend +5,9 % enthält die Tarife 2020–2025)
tarif = {j: T19[(REAL, j)]['personal'] * ((1 + TARIF_PLUS) ** (j - 2027) - 1) for j in JAHRE}
risiko('E2', 'E', 'Tarif 1 Prozentpunkt über dem Trend', 'nein', 'niedrig', null, tarif,
       'Der Personaltrend enthält die Tarifabschlüsse 2020–2025 schon. Zusätzlich wirkt nur ein Abschluss, der dauerhaft '
       'über dieser Linie liegt; gerechnet ab 2028 mit +1 Prozentpunkt je Jahr auf das Personal des Realszenarios.',
       'T19 t19_realszenario_b0.csv (Personal); T25', 'Finanzplanung +2,1 %/J')
# E3/E4: Abstände der T19-Varianten b/c zu B1-a; sie hängen nur an den Deckungsmitteln, nicht an der Trendmethode [A]
lb = {j: LUECKE['B1-b'][j] - LUECKE['B1-a'][j] for j in JAHRE}
risiko('E3', 'E', 'Leuna bleibt ab 2030 schwach', 'nein', 'mittel', {j: lb[j] * 0.2 for j in JAHRE}, lb,
       'Tritt ein, wenn Leunas Gewerbesteuer dauerhaft rund 20 Mio. EUR unter dem Mittel 2019–2027 bleibt. Unten: der '
       'Finanzausgleich gleicht 80 % über höhere Schlüsselzuweisungen aus; oben: kein Ausgleich (Zuweisung bei 0 wie 2025).',
       'T19 S2/S3 Szenario b; T7 Abschnitt 5', 'Kreisumlage 2030 125,0 Mio. EUR')
rest_c = {j: LUECKE['B1-c'][j] - LUECKE['B1-b'][j] for j in JAHRE}
risiko('E4', 'E', 'Umlagegrundlagen der übrigen Gemeinden −5 %', 'nein', 'niedrig', null, rest_c,
       'Tritt nur bei einer breiten Rezession ein; die Grundlagen wuchsen 2019–2026 um 4,7 % je Jahr.',
       'T19 S2/S3 Szenario c', 'Plan wie Trend')
asyl_hi = {j: asyl_luecke27 * (1 + PREIS) ** (j - 2027) for j in JAHRE}
risiko('E5', 'E', 'Asyl: Landespauschale nicht auskömmlich', 'nein', 'mittel', null, asyl_hi,
       'Tritt ein, wenn das Land bei 13.500 EUR je Person bleibt und keine Spitzabrechnung zulässt; '
       'die Verwaltung nennt die Pauschale selbst nicht auskömmlich und plant keinen Eigenanteil.',
       'HH2027_T1 S. 64', 'Erstattung wie Kosten geplant')
sz_hi = {j: max(0.0, (sz[min(j, 2030)] - sz[2027])) for j in JAHRE}
risiko('E6', 'E', 'Schlüsselzuweisung und Übergangs-FAG', 'teilweise', 'mittel', null, sz_hi,
       f'Der Plan erhöht die Schlüsselzuweisung 2028/29 von {de(sz[2027])} auf {de(sz[2028])} Mio. EUR; die Herleitung ist nicht veröffentlicht. '
       'Für 2027/2028 ist ein Übergangs-FAG vorgesehen; nach dem Gutachten zur Neuordnung verliert der Saalekreis bei den '
       'Schlüsselzuweisungen eher. Tritt ein, wenn das Übergangs-FAG den Leuna-Rückgang nicht oder später ausgleicht.',
       'HH2027_T1 S. 765 (Konto 411101), S. 27–28, 91; Gutachten Novellierung FAG LSA (Hesse, Starke, Lenk, Endfassung August 2026) S. 237–240, 245', 'Anstieg ohne Herleitung')
kl_darl = {j: 10.0 if j == 2029 else 0.0 for j in JAHRE}
risiko('E7', 'E', 'Klinikum zahlt das Liquiditätsdarlehen nicht zurück', 'nein', 'mittel', null, kl_darl,
       f'Das Darlehen des Kreises über 10 Mio. EUR läuft Ende 2029 aus. Der Wirtschaftsplan zeigt Fehlbeträge ab 2027 '
       f'und {de(kl_inv, 2)} Mio. EUR Investitionen ohne gesicherte Finanzierung; ohne Rückzahlung ist das Darlehen 2029 '
       'abzuschreiben (einmalig). Der Finanzplan rechnet 2029 mit der Rückzahlung: Zeile 25 liegt 2029 genau 10,0 Mio. EUR '
       'über der Kreditaufnahme. Im Fall ungünstig nicht neben P3 (voller Verlustausgleich).',
       'HH2027_T2WP S. 79, 80, 82–83; HH2027_T1 S. 121, 766', 'Rückzahlung unterstellt')

# Finanzausgleich des Landes: Leistungen nach FAG im Plan (TH 10, S. 765), ab 2030 konstant fortgeschrieben
FAG_KONTEN = {'411101': 'Schlüsselzuweisung', '411104': 'Ergänzungszuweisung Hilfe zur Erziehung',
              '411105': 'Ergänzungszuweisung Schülerbeförderung', '411106': 'Ergänzungszuweisung Kreisstraßen',
              '413101': 'Auftragskostenpauschale'}
fag = {k: {j: wert('61111.' + k, j)[0] for j in (2025, 2027, 2028, 2029, 2030)} for k in FAG_KONTEN}
fag_summe = {j: sum(fag[k][min(j, 2030)] for k in FAG_KONTEN) for j in JAHRE}
pruefe(abs(fag['413101'][2027] - 34.01) < 0.01 and abs(fag['411104'][2027] - 10.46) < 0.01, 'FAG-Konten S. 765 geändert')
F['fag']['leistungen'] = {FAG_KONTEN[k]: fag[k] for k in FAG_KONTEN}
FAG_KUERZUNG = 0.05  # [A] Kürzung aller FAG-Leistungen um 5 % ab 2028; 2018–2025 wurde keine nominal gekürzt
fag_hi = {j: fag_summe[j] * FAG_KUERZUNG for j in JAHRE}
risiko('E8', 'E', 'Land kürzt die Leistungen aus dem Finanzausgleich', 'nein', 'niedrig', null, fag_hi,
       f'Der Plan setzt die Leistungen nach FAG bis 2030 fast konstant an ({de(fag_summe[2028])} Mio. EUR 2028: '
       'Schlüsselzuweisung, Auftragskostenpauschale, Ergänzungszuweisungen); das Realszenario übernimmt sie, die Kosten wachsen. '
       'Tritt ein, wenn das Land die Finanzausgleichsmasse kürzt; gerechnet mit 5 % ab 2028. Auftragskostenpauschale und '
       'Ergänzungszuweisungen wurden 2018–2025 nie gekürzt, nur in Stufen erhöht (2022, 2024); 2021 hielt die Aufsicht die '
       'FAG-Ansätze aber für rund 12,5 Mio. EUR zu hoch. Unabhängig von E3 und E6 (Steuerkraft).',
       'HH2027_T1 S. 765 (Konten 411101, 411104–411106, 413101); Haushalte 2020–2026 Gesamtplan TH 10', 'fast konstant fortgeschrieben')

# Landeszuweisungen ohne Schlüsselzuweisung: im Realszenario nach linearem Ist-Trend 2020–2025 (T19 S4c, Vorgabe 22.12.2026)
ZUW = ('413101', '411104', '411105', '411106')


def zuw_summe(dbname, jahr, art):
    c = sqlite3.connect(os.path.join(ROOT, 'db', dbname))
    return c.execute("select sum(betrag_eur) from wert where ebene='konto' and produkt_nr='61111' and art=? and jahr=? "
                     "and sachkonto in (?,?,?,?)", (art, jahr, *ZUW)).fetchone()[0] / 1e6


zuw_ist20, zuw_ist25 = zuw_summe('haushalt_2022.sqlite', 2020, 'Ergebnis'), zuw_summe('haushalt.sqlite', 2025, 'Ergebnis')
zuw_plan = {j: zuw_summe('haushalt.sqlite', min(j, 2030), 'Ansatz' if j <= 2027 else 'Finanzplanung') for j in [2027] + JAHRE}
# Steigung wie im Realszenario nach B0: T19 rechnet die Umbuchung Landeserstattung → Pauschale auch im Ist 2020 ein (K2)
zuw_schritt = T19AD['landeszuweisungen_spruenge']['trend']['steigung_je_jahr']
pruefe(abs(zuw_schritt - (zuw_ist25 - zuw_ist20) / 5 + (T19[('B1-a', 2032)]['deckungsmittel_th10']
       - T19[(REAL, 2032)]['deckungsmittel_th10']) / 5) < 0.01, 'Steigung Landeszuweisungen passt nicht zum Realszenario B0')
zuw_mehr = {j: zuw_plan[2027] + zuw_schritt * (j - 2027) - zuw_plan[j] for j in JAHRE}
pruefe(abs(zuw_mehr[2032] - 18.7) < 0.05, 'Landeszuweisungen nach Trend 2032 weichen vom Realszenario B0 ab')
F['fag']['zuweisungen_trend'] = {'ist_2020': zuw_ist20, 'ist_2025': zuw_ist25, 'schritt': zuw_schritt, 'mehrertrag': zuw_mehr}
# Unten: ein Sprung bleibt aus (der kleinere, 2022 netto) – Wirkung wächst mit dem Trend bis zur Höhe des Sprungs [A];
# oben: das Land erhöht gar nicht weiter (Zuweisungen auf dem Stand des Plans)
LZS = T19AD['landeszuweisungen_spruenge']
sprung_klein = LZS['spruenge']['2022']['netto']
pruefe(abs(sprung_klein - 6.89) < 0.01 and abs(LZS['spruenge']['2024']['netto'] - 9.745) < 0.01, 'Sprünge Landeszuweisungen geändert')
risiko('E9', 'E', 'Land erhöht Pauschale und Ergänzungszuweisungen nicht wie bisher', 'nein', 'mittel',
       {j: min(zuw_mehr[j], sprung_klein) for j in JAHRE}, zuw_mehr,
       f'Das Realszenario schreibt Auftragskostenpauschale und Ergänzungszuweisungen wie 2020–2025 fort ({de(zuw_ist20)} auf '
       f'{de(zuw_ist25)} Mio. EUR, mit der Umbuchung der Landeserstattung im Ist 2020 rund {de(zuw_schritt)} Mio. EUR je Jahr). '
       f'Das Land erhöhte in Sprüngen alle zwei bis drei Jahre (2022 {de(sprung_klein)} netto, 2024 {de(LZS["spruenge"]["2024"]["netto"])}), '
       'jeweils mit einer FAG-Revision, nicht automatisch. Unten: ein Sprung bleibt bis 2032 aus; oben: das Land erhöht gar nicht '
       'weiter, die Zuweisungen bleiben auf dem Stand des Plans. Das Gutachten zur Neuordnung empfiehlt, die Pauschale weiter '
       'nach dem fortgeschriebenen Bedarf zu bemessen; einen Betrag für 2027 oder später nennt es nicht. '
       'E8 (Kürzung) rechnet auf den Planstand und kommt hinzu.',
       'T19 Abschlussrechnung (landeszuweisungen_spruenge); Gutachten Novellierung FAG LSA (Hesse, Starke, Lenk, Endfassung August 2026) S. 143–148; HH2022_E S. 707; HH2023_HP S. 727; HH2024_HP S. 767; '
       'HH2025_T1 S. 773; HH2026_T1 S. 769; HH2027_T1 S. 765', 'Plan fast konstant')

# Gruppe P – politische Risiken (nicht im Realszenario; Fortführung wahrscheinlicher als Beendigung)
FP = os.path.join(ROOT, 'gesamtanalyse', 'V_vermoegen', 'eingabe', 'foerderprojekte_2027.csv')


def ab_jahr(ende):
    """Anteil des Jahres j ohne Förderung: volle Jahre nach dem Förderende, im Endjahr anteilig; offen → ab 2029 [A]."""
    m = re.match(r'(\d{4})-(\d{2})', ende)
    jahr, monat = (int(m.group(1)), int(m.group(2))) if m else (2028, 12)
    return {j: 1.0 if j > jahr else ((12 - monat) / 12 if j == jahr else 0.0) for j in JAHRE}


foerder = {'schul': {j: 0.0 for j in JAHRE}, 'rest': {j: 0.0 for j in JAHRE}}
fp_basis = {'schul': 0.0, 'rest': 0.0, 'ohne_kosten': []}
with open(FP, encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r['kategorie'] != 'A':
            continue
        if not r['projektkosten_teur']:
            fp_basis['ohne_kosten'].append(r['nr'])
            continue
        anteil = (float(r['projektkosten_teur']) - float(r['eigenanteil_teur'])) / 1000
        k = 'schul' if 'Schul' in r['projekt'] else 'rest'
        fp_basis[k] += anteil
        for j, q in ab_jahr(r['foerderende']).items():
            foerder[k][j] += anteil * q * (1 + PREIS) ** (j - 2027)
pruefe(abs(fp_basis['schul'] + fp_basis['rest'] - 4.06) < 0.01, 'Förderanteil Kategorie A ≠ 4,06 (T26)')
F['foerderprojekte'] = fp_basis
risiko('P1', 'P', 'Schulsozialarbeit nach Ende ESF+ weiterführen', 'nein', 'hoch', null, foerder['schul'],
       f'Förderanteil {de(fp_basis["schul"], 2)} Mio. EUR (2027); ESF+ endet am 31.07.2028, Schulsozialarbeit I am '
       '31.12.2027; der Plan setzt danach nichts mehr an. Der Kreistag hat Schulsozialarbeit 2022 und 2024 nach Wegfall der '
       'Förderung aus eigenen Mitteln weitergeführt; seit 2021 Aufgabe nach § 13a SGB VIII.',
       'Projektliste T26 (HH2027_T1 S. 79, 85, 96); AH-V', 'Plan unterstellt Ende mit dem Programm',
       'Kreistag mit dem Haushalt 2028, spätestens vor dem Schuljahr 2028/29')
risiko('P2', 'P', 'Übrige Förderprojekte nach Förderende weiterführen', 'nein', 'mittel', null, foerder['rest'],
       f'{de(fp_basis["rest"], 2)} Mio. EUR Förderanteil (2027) in Soziales, Jugend und Gesundheit (u. a. Koordinatoren, '
       'Teilhabemanagement); Förderende 2027/2028 oder offen (offen ab 2029 gerechnet [A]). Die Psychiatriekoordination '
       'erhält 2027 schon eine Dauerstelle.',
       'Projektliste T26 (HH2027_T1 S. 65–68, 84–86, 95–96, 278); AH-V', 'Plan unterstellt Ende mit dem Programm',
       'Kreistag mit den Haushalten 2028 und 2029, je Projekt vor Förderende')
kl_stuetz = {j: -kl_ep[j] for j in JAHRE}
risiko('P3', 'P', 'Klinikum stützen: Verlustausgleich', 'nein', 'hoch', null, kl_stuetz,
       f'Erfolgsplan des Wirtschaftsplans: Fehlbeträge {de(-kl_ep[2027])} (2027) bis {de(-kl_ep[2031])} Mio. EUR (2031), '
       f'2032 fortgeschrieben {de(-kl_ep[2032])} [A]; der Kreis zahlte 2025 zusätzlich 2,5 Mio. EUR (Nachtrag). Oben: '
       'Fehlbetrag jedes Jahres voll ausgeglichen. Nicht addiert mit E7: Wer die Verluste ausgleicht, rechnet nicht zugleich '
       f'mit dem Ausfall des Darlehens. Nicht beziffert: Anteil an {de(kl_inv, 2)} Mio. EUR ungedeckten Investitionen '
       '2026–2031. Einzelheiten: Abschnitt K (K-00, AH-K).',
       'HH2027_T2WP S. 79, 82–83; HH2027_T1 S. 19, 301; K-00', 'kein Zuschuss ab 2026 geplant',
       'Kreistag als Gesellschafter, jährlich mit dem Wirtschaftsplan; Investitionen bei Antrag des Klinikums')
# P5 Förderschule Merseburg (Christian 01.01.2027: politisches Risiko, Höchstbetrag 32 Mio. EUR Gesamtkosten [A]).
# Mehrkosten gegenüber dem Plan 2027 als Investitionskredit je zur Hälfte 2028/2029; Folgekosten wie Teil V (V-06):
# 3 % Zins auf die Restschuld, 25 Jahre Tilgung, 50 Jahre Nutzung (2 % Abschreibung), ab dem Folgejahr [A].
FS_HOECHST, FS_PLAN, FS_ZINS, FS_TILG, FS_AFA = 32.0, 8.65, 0.03, 1 / 25, 1 / 50
fs_mehr = FS_HOECHST - FS_PLAN
fs = {j: sum(fs_mehr / 2 * (FS_ZINS * (1 - FS_TILG * (j - t - 1)) + FS_AFA) for t in (2028, 2029) if j > t) for j in JAHRE}
pruefe(abs(fs[2032] - 1.10) < 0.02, 'Förderschule 2032 ≠ rund 1,1')
risiko('P5', 'P', 'Förderschule Merseburg teurer als geplant', 'nein', 'mittel', null, fs,
       f'Im Plan 2027 stehen {de(FS_PLAN, 2)} Mio. EUR, im Haushalt 2026 standen 31,1. Standort (vorgesehen Braunsbedra) und '
       f'Kosten sind offen. Oben: Gesamtkosten bis {de(FS_HOECHST)} Mio. EUR, also {de(fs_mehr, 2)} mehr, finanziert über '
       'Investitionskredit je zur Hälfte 2028 und 2029; Zins 3 % und Abschreibung über 50 Jahre ab dem Folgejahr.',
       'HH2027_T1 S. 447; HH2026 Investitionsprogramm; Anhang V, Abschnitt V-06', 'Plan 8,65 Mio. EUR',
       'Kreistag, frühestens im März 2027 (Standort und Kosten)')
risiko('P4', 'P', 'Neue freiwillige Leistungen', 'nein', 'offen', null, null,
       'Kein Betrag: Jede neue oder erweiterte freiwillige Leistung erhöht die Lücke um ihren vollen Betrag, solange keine '
       'Deckung beschlossen wird.', 'Teil D; T19 Best Case B (freiwillige Leistungen)', 'nicht geplant',
       'Kreistag mit jedem Haushalt')

# Risiken von außen: wer entscheidet (Christian 01.01.2027, Gegenstück zu „was der Kreistag wann entscheidet“)
WER_AUSSEN = {'E1': 'Zinsmarkt', 'E2': 'Tarifpartner', 'E3': 'Wirtschaft (Gewerbesteuer Leuna)', 'E4': 'Wirtschaft in den Gemeinden',
              'E5': 'Land (Erstattung Asyl)', 'E6': 'Land (Finanzausgleich)', 'E7': 'Klinikum', 'E8': 'Land (Finanzausgleich)',
              'E9': 'Land (Finanzausgleich)'}
for r in R:
    if r['gruppe'] == 'E' and not r['entscheidung']:
        r['entscheidung'] = WER_AUSSEN[r['id']]

# ---------------------------------------------------------------------------
# 4 Verdichtung: Fälle 2032 und Eigenkapital
# ---------------------------------------------------------------------------
def summe(gruppe, seite, wkt=None):
    return {j: sum(r[seite][j] for r in R if r['gruppe'] == gruppe and (wkt is None or r['wkt'] in wkt)) for j in JAHRE}


A_hi, A_lo = summe('A', 'hi'), summe('A', 'lo')
pruefe(abs(A_hi[2032] - (LUECKE[REAL][2032] - LUECKE['B0'][2032])) < 0.01, 'Gruppe A ≠ Lücke Realszenario minus Plan')
P_fort = summe('P', 'hi', ('hoch', 'mittel'))
E_hi = summe('E', 'hi')
# E7 (Darlehensausfall) nicht zusätzlich zu P3 (voller Verlustausgleich), siehe P3; P3 ist über 2028–2032 das Höhere
E7_hi = next(r['hi'] for r in R if r['id'] == 'E7')
pruefe(sum(kl_stuetz.values()) > sum(E7_hi.values()), 'P3 nicht mehr höher als E7')
E_ung = {j: E_hi[j] - E7_hi[j] for j in JAHRE}


def mit_zins(zusatz):
    """Zusätzlicher Fehlbetrag je Jahr inkl. 3 % Zins auf den aufgelaufenen Zusatz-Kassenkredit (wie T19)."""
    out, kum = {}, 0.0
    for j in JAHRE:
        z = zusatz[j] + kum * ZINS
        out[j] = z
        kum += z
    return out


FAELLE = {}
plan = {j: LUECKE['B0'][j] for j in JAHRE}
FAELLE['Plan (Finanzplanung)'] = plan
FAELLE['Realszenario'] = {j: LUECKE[REAL][j] for j in JAHRE}
z_pol = mit_zins(P_fort)
FAELLE['Realszenario + Fortführung'] = {j: LUECKE[REAL][j] + z_pol[j] for j in JAHRE}
z_ung = mit_zins({j: P_fort[j] + E_ung[j] for j in JAHRE})
FAELLE['ungünstig'] = {j: LUECKE[REAL][j] + z_ung[j] for j in JAHRE}
EK0 = 89.7  # Eigenkapital Ende 2027 (T19 S4)
EK = {}
for k, v in FAELLE.items():
    e, EK[k] = EK0, {}
    for j in JAHRE:
        e -= v[j]
        EK[k][j] = e
pruefe(abs(EK['Plan (Finanzplanung)'][2032] + 149.3) < 0.2, 'EK Plan 2032 weicht von T19 S4 ab')
pruefe(abs(EK['Realszenario'][2032] + 250.3) < 0.2, 'EK Realszenario 2032 weicht von T19 ab')
EK_NULL = {k: next((j for j in [2027] + JAHRE if (EK0 if j == 2027 else EK[k][j]) < 0), '> 2032') for k in EK}

# Nebenziel Kassenkredite (Christian 22.12.): Kassenkredit je Fall und Zinsrisiko über seine Höhe
# Zusätzliche Fehlbeträge der Fälle (inkl. Zins) sind kassenwirksam und erhöhen den Kassenkredit des Realszenarios [R][A].
KK_FALL = {'Plan (Finanzplanung)': dict(kk_plan), 'Realszenario': dict(kk_korr)}
for k, z in (('Realszenario + Fortführung', z_pol), ('ungünstig', z_ung)):
    kum, KK_FALL[k] = 0.0, {}
    for j in JAHRE:
        kum += z[j]
        KK_FALL[k][j] = kk_korr[j] + kum
KK_HOCH = {k: max(((v[j], j) for j in JAHRE)) for k, v in KK_FALL.items()}


def zins_plus(kk, pp):
    """Mehrzins je Jahr bei +pp Prozentpunkten auf den mittleren Kassenkredit des Jahres."""
    out, vor = {}, 0.0
    for j in JAHRE:
        out[j] = (vor + kk[j]) / 2 * pp / 100
        vor = kk[j]
    return out


ZINS_PLUS = {k: {pp: zins_plus(v, pp) for pp in (1, 2)} for k, v in KK_FALL.items()}
pruefe(abs(ZINS_PLUS['Realszenario'][1][2032] - zplus[2032]) < 0.1, 'Zins +1 Realszenario weicht von E1 ab')
pruefe(abs(T19AD['realszenario_b0_jahre']['jahre']['2032']['ek_jahresende'] - EK['Realszenario'][2032]) < 0.2, 'EK Realszenario weicht von T19 realszenario_b0_jahre ab')

# ---------------------------------------------------------------------------
# 4a Gegenprobe T20: Werterhaltung (Teil V) und Förderende – im Trend oder zusätzlich?
# ---------------------------------------------------------------------------
# Werterhaltung (WE) = Gebäude + Kreisstraßen (V-02). Ist 2020 fehlt → übertragen aus 2021 (ü) [A].
WE = {j: V02['gebaeude_mio'][str(j)]['wert'] + V02['kreisstrassen_mio'][str(j)]['wert'] for j in (2021, 2025, 2027, 2028, 2029, 2030)}
we_2020 = WE[2021]
uebr = {2020: 26.0, 2025: 48.5}          # Bedarf übrige ohne Personal (T19 S1), gegengeprüft unten
pruefe(abs(T19[('B0', 2027)]['uebrige_ohne_personal'] + 56.869) < 0.01, 'übrige Plan 2027 weicht von T19 ab')
we_anteil = (WE[2025] - we_2020) / (uebr[2025] - uebr[2020])      # Anteil der WE am Ist-Anstieg 2020–2025 [R]
we_plan = {j: WE[min(j, 2030)] for j in JAHRE}                   # Plan 2031/32: wie 2030 fortgeschrieben [A]
b1_zuwachs = {j: -(T19[(REAL, j)]['uebrige_ohne_personal'] - T19[(REAL, 2027)]['uebrige_ohne_personal']) for j in JAHRE}
we_b1 = {j: WE[2027] + we_anteil * b1_zuwachs[j] for j in JAHRE}  # WE im Trendpfad B1 [R]
we_im_trend = {j: we_b1[j] - we_plan[j] for j in JAHRE}           # WE-Teil des Abstands A4
T26_V02 = (3.0, 12.0)   # V-02 [E]: Gebäude 3–6, Kreisstraßen bis 5, Schul-IT ~1 Mio. EUR je Jahr über Plan (ohne Förderende)
GEGENPROBE = []
for j in JAHRE:
    gedeckt_hi = min(T26_V02[1], we_im_trend[j])
    GEGENPROBE.append({'jahr': j, 'a4': ueb[j], 'we_im_trend': we_im_trend[j], 'we_plan': we_plan[j], 'we_b1': we_b1[j],
                       'v02_lo': T26_V02[0], 'v02_hi': T26_V02[1],
                       'v02_im_trend': gedeckt_hi, 'v02_zusaetzlich_hi': max(0.0, T26_V02[1] - we_im_trend[j]),
                       'v02_zusaetzlich_lo': max(0.0, T26_V02[0] - we_im_trend[j]),
                       'foerder_zusaetzlich_belegt': foerder['schul'][j], 'foerder_zusaetzlich_spanne': foerder['rest'][j]})

# Anteil Werterhaltung an Gruppe A4 (Erklärung, keine Zusatzzahl)
we_spr = we[2025] - we[2023]
ueb_spr = 48.5 - 30.1   # T19 Bedarf übrige ohne Personal Ist 2023 → 2025 (t19_bloecke.csv, gerechnet wie erzeuge_t19.py)

# ---------------------------------------------------------------------------
# 5 Ausgaben
# ---------------------------------------------------------------------------
with open(os.path.join(OUT, 'risikoregister.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['id', 'gruppe', 'risiko', 'im_realszenario', 'in_finanzplanung', 'finanzplanung', 'wahrscheinlichkeit']
               + [f'unten_{j}' for j in JAHRE] + [f'oben_{j}' for j in JAHRE]
               + ['summe_2028_2032_unten', 'summe_2028_2032_oben', 'umstaende', 'entscheidung', 'beleg'])
    for r in R:
        w.writerow([r['id'], r['gruppe'], r['titel'], r['real'], r['abbildung'], r['mfp'], r['wkt']]
                   + [f'{r["lo"][j]:.3f}' for j in JAHRE] + [f'{r["hi"][j]:.3f}' for j in JAHRE]
                   + [f'{sum(r["lo"].values()):.3f}', f'{sum(r["hi"].values()):.3f}', r['umstaende'], r['entscheidung'], r['beleg']])

json.dump({'erzeugt_von': 'analysen/risiken/erzeuge_t30.py', 'fakten': F, 'gegenprobe_werterhaltung': GEGENPROBE,
           'werterhaltung_anteil_trend': we_anteil,
           'faelle_luecke': FAELLE, 'eigenkapital': EK, 'ek_negativ_ab': EK_NULL,
           'kassenkredit_je_fall': KK_FALL, 'zins_plus_je_fall': ZINS_PLUS,
           'werterhaltung_sprung_2023_2025': we_spr, 'uebrige_sprung_2023_2025': ueb_spr},
          open(os.path.join(OUT, 't30_daten.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1,
          default=lambda o: o)

# Tabellen
L = ['# T30 – Tabellen Risiken der Finanzplanung bis 2032', '',
     '> Erzeugt von `erzeuge_t30.py`. Nicht von Hand ändern. Mio. EUR, nominal (= Preisstand des Jahres). '
     'Positiv = Verschlechterung gegenüber der Finanzplanung. Kennzeichnung: F Fakt, R Rechnung, A Annahme, E Einstufung T30.', '',
     '## R1 Risikoregister: Wirkung 2032 und Summe 2028–2032 [R/E]', '',
     '| Nr. | Risiko | im Realszenario | in der Finanzplanung? | Wahrscheinlichkeit | Wirkung 2032 | Summe 2028–2032 '
     '| Entscheidung (wann, wer) |',
     '|---|---|---|---|---|---:|---:|---|']
GRN = {'A': f'A – im Realszenario enthalten (Lücke 2032 {de(LUECKE[REAL][2032])})',
       'E': 'E – Risiken von außen (schlechter als der bisherige Verlauf oder der heutige Zins)',
       'P': 'P – politische Risiken (Mehrbelastung nur durch Beschluss; Fortführung wahrscheinlicher als Beendigung)'}
for gr in ('A', 'E', 'P'):
    L.append(f'| **{gr}** | **{GRN[gr]}** | | | | | | |')
    for r in [x for x in R if x['gruppe'] == gr]:
        lo32, hi32 = r['lo'][2032], r['hi'][2032]
        slo, shi = sum(r['lo'].values()), sum(r['hi'].values())
        sp = lambda a, b: de(b) if abs(a - b) < 0.05 else f'{de(a)} bis {de(b)}'
        einmal = [j for j in JAHRE if r['hi'][j]]
        w32 = (sp(lo32, hi32) if (hi32 or lo32) else
               (f'{einmal[0]}: {de(r["hi"][einmal[0]])} einmalig' if len(einmal) == 1 else 'ohne Betrag'))
        L.append(f'| {r["id"]} | {r["titel"]} | {r["real"]} | {r["abbildung"]} ({r["mfp"]}) | {r["wkt"]} | {w32} '
                 f'| {sp(slo, shi)} | {r["entscheidung"] or "–"} |')
L += ['', 'Gruppe A oben = Realszenario T19 B0-real minus Plan B0; Summe 2032 = '
      f'{de(A_hi[2032])} = {de(LUECKE[REAL][2032])} − {de(LUECKE["B0"][2032])} [R]. '
      'A5 ist bis 2029 eine Belastung, ab 2030 eine Entlastung (Leuna im Mittel, Grundlagen +4,7 %).', '',
      '## R2 Jahrespfad je Risiko (oben) [R]', '', '| Nr. | ' + ' | '.join(map(str, JAHRE)) + ' |',
      '|---|' + '---:|' * len(JAHRE)]
for r in R:
    L.append(f'| {r["id"]} | ' + ' | '.join(de(r['hi'][j]) for j in JAHRE) + ' |')
L += ['', '## R3 Fehlbetrag je Fall [R]', '', '| Fall | ' + ' | '.join(map(str, JAHRE)) + ' | Summe 2028–2032 |',
      '|---|' + '---:|' * (len(JAHRE) + 1)]
for k, v in FAELLE.items():
    L.append(f'| {k} | ' + ' | '.join(de(v[j]) for j in JAHRE) + f' | {de(sum(v.values()))} |')
L += ['', 'Plan = Finanzplanung HH 2027, 2031/32 fortgeschrieben (T19 B0). Realszenario = T19 B0-real (Trends nach Methode B0 fortgeschrieben, '
      'Kassenkreditzins 3 %, Unterhaltsvorschuss nach Ist). Realszenario + Fortführung = zusätzlich die politischen Risiken '
      '„hoch“ und „mittel“ (P1–P3, P5) oben. Ungünstig = dazu alle Risiken von außen (E1–E9) oben, E7 nicht neben P3. '
      'Zusätze mit 3 % Kassenkreditzins aufgezinst.', '',
      '## R4 Eigenkapital 31.12. [R]', '', '| Fall | ' + ' | '.join(map(str, JAHRE)) + ' | negativ ab |',
      '|---|' + '---:|' * len(JAHRE) + '---|']
for k, v in EK.items():
    L.append(f'| {k} | ' + ' | '.join(de(v[j]) for j in JAHRE) + f' | {EK_NULL[k]} |')
L += ['', f'Start: Eigenkapital Ende 2027 {de(EK0)} (T19 S4).', '',
      '## R8 Kassenkredit je Fall und Zinsrisiko [R]', '',
      'Höherer Zins trifft nur, wer Kassenkredit hat. Plan und Realszenario aus T19 (B-04, `analysen/szenarien/out/'
      'KASSENKREDIT_VORAB.md`); bei Fortführung und ungünstig erhöhen die zusätzlichen Fehlbeträge samt Zins den '
      'Kassenkredit des Realszenarios [A]. Mehrzins auf den mittleren Kassenkredit des Jahres.', '',
      '| Fall | Kassenkredit 2028 | 2030 | Ende 2032 | Höchststand (Jahr) | Mehrzins 2032 bei +1 Punkt | bei +2 Punkten |',
      '|---|---:|---:|---:|---|---:|---:|']
for k, v in KK_FALL.items():
    L.append(f'| {k} | {de(v[2028])} | {de(v[2030])} | {de(v[2032])} | {de(KK_HOCH[k][0])} ({KK_HOCH[k][1]}) '
             f'| {de(ZINS_PLUS[k][1][2032])} | {de(ZINS_PLUS[k][2][2032])} |')
L += ['', 'Ohne Kassenkredit kein Zinsrisiko: Jeder Euro weniger Kassenkredit senkt das Zinsrisiko mit. Im Register zählt E1 '
      '(+1 Punkt) auf den Kassenkredit des Realszenarios; +2 Punkte verdoppeln die Wirkung. Im Fall ungünstig ist +1 Punkt '
      'auf den Kassenkredit des Realszenarios schon enthalten.', '',

      '## R7 Politische und erhöhte Risiken einzeln: Wirkung auf Lücke 2032 und Eigenkapital Ende 2032 [R]', '',
      'Je Risiko oben, mit 3 % Kassenkreditzins aufgezinst; Eigenkapital = Minderung gegenüber dem Realszenario.', '',
      '| Nr. | Risiko | Lücke 2032 | Eigenkapital Ende 2032 | Entscheidung (wann, wer) |', '|---|---|---:|---:|---|']
for r in [x for x in R if x['gruppe'] == 'P'] + [x for x in R if x['gruppe'] == 'E']:
    z = mit_zins(r['hi'])
    luecke, ek = (de(z[2032]), de(-sum(z.values()))) if any(r['hi'].values()) else ('ohne Betrag', 'ohne Betrag')
    L.append(f'| {r["id"]} | {r["titel"]} | {luecke} | {ek} | {r["entscheidung"] or "–"} |')
L += ['',
      '## R6 Gegenprobe: Werterhaltung und Förderende – im Trend oder zusätzlich? [R/E]', '',
      f'Werterhaltung (Gebäude + Kreisstraßen) stieg 2020 (ü) bis 2025 von {de(we_2020)} auf {de(WE[2025])} Mio. EUR; '
      f'das sind {de(100 * we_anteil, 0)} % des Anstiegs der übrigen Bereiche ({de(uebr[2020])} → {de(uebr[2025])}). '
      'Mit diesem Anteil enthält der Trendpfad des Realszenarios die Werterhaltung; Plan 2031/32 wie 2030 [A].', '',
      '| Jahr | Abstand übrige Realszenario zu Plan (A4) | Werterhaltung Plan | Werterhaltung im Trend | davon über Plan (im Trend enthalten) '
      '| Mehrbedarf V-02 [E] | V-02 zusätzlich über Trend | Förderende zusätzlich belegt (B6) | Förderende zusätzlich Spanne (B7) |',
      '|---|---:|---:|---:|---:|---:|---:|---:|---:|'] + [
      f'| {g["jahr"]} | {de(g["a4"])} | {de(g["we_plan"])} | {de(g["we_b1"])} | {de(g["we_im_trend"])} '
      f'| {de(g["v02_lo"])}–{de(g["v02_hi"])} | {de(g["v02_zusaetzlich_lo"])}–{de(g["v02_zusaetzlich_hi"])} '
      f'| {de(g["foerder_zusaetzlich_belegt"])} | 0–{de(g["foerder_zusaetzlich_spanne"])} |' for g in GEGENPROBE] + [
      '', 'Lesart: Der obere Mehrbedarf aus V-02 steckt größtenteils schon im Trendpfad (Spalte „davon über Plan“) und darf '
      'insoweit nicht zusätzlich gezählt werden. Zusätzlich bleibt nur der Rest in der Spalte „V-02 zusätzlich über Trend“ '
      f'(2028 bis {de(GEGENPROBE[0]["v02_zusaetzlich_hi"])}, 2029–2032 bis {de(max(g["v02_zusaetzlich_hi"] for g in GEGENPROBE[1:]))} Mio. EUR). '
      'Fällt die Werterhaltung im Trend kleiner aus (A4 unten = 0, Ist 2024/25 nur Nachholbedarf), ist der Mehrbedarf V-02 '
      'nicht in der Lücke und käme ganz hinzu [E]. Förderende: Die ESF+-Mittel der Schulsozialarbeit fließen direkt an die '
      'Träger; im Ist 2020–2025 stand nur der Eigenanteil im Haushalt, im Trend steckt also nur er. Bei Projekten mit Förderung '
      'an den Kreis setzt das Realszenario auf dem Plan 2027 auf, der die Förderung noch enthält; beide Förderanteile sind deshalb zusätzlich.', '',
      '## R5 Fakten aus der DB [F]', '',
      '| Größe | Werte | Beleg |', '|---|---|---|',
      '| Rückgriff Unterhaltsvorschuss, Ist | ' + ', '.join(f'{j}: {de(v[0], 2)}' for j, v in uvg_ist.items())
      + ' | ' + '; '.join(v[1] for v in uvg_ist.values()) + ' |',
      '| Rückgriff Unterhaltsvorschuss, Plan | ' + ', '.join(f'{j}: {de(v, 2)}' for j, v in uvg_plan.items())
      + f' | HH2027_T1 S. {F["uvg"]["seite"]} |',
      '| Kassenkredit Ende Jahr Plan / korrigiert | ' + ', '.join(f'{j}: {de(kk_plan[j])}/{de(kk_korr[j])}' for j in JAHRE)
      + ' | Plan: B-04 (HH2027_T1 S. 9, 121–122); Realszenario: T19 t19_abschluss_d.json, realszenario_b0_jahre |',
      f'| Asyl: Lücke Pauschale 2027 (1.300 × (14.652,85 − 13.500)) | {de(asyl_luecke27, 2)} | HH2027_T1 S. 64 |',
      '| Asyl: Zuschussbedarf Produkte 313xx | ' + ', '.join(f'{j}: {de(v, 2)}' for j, v in asyl_zb.items())
      + ' | HH2027_T1 S. 577–593 |',
      '| Schlüsselzuweisung | ' + ', '.join(f'{j}: {de(v)}' for j, v in sz.items()) + ' | HH2027_T1 S. 765 |',
      '| Kreisumlage | ' + ', '.join(f'{j}: {de(v)}' for j, v in ku.items()) + ' | HH2027_T1 S. 765 |',
      '| Zinsen Kommunalkredite | ' + ', '.join(f'{j}: {de(v, 2)}' for j, v in zins_kk.items()) + ' | HH2027_T1 S. 767 |',
      '| Klinikum Jahresergebnis (WP) | ' + ', '.join(f'{j}: {de(v)}' for j, v in kl_erg.items())
      + ' | HH2027_T2WP S. 87 |',
      f'| Klinikum: Liquiditätsdarlehen Kreis / Investitionen ohne Finanzierung 2026–2031 | 10,0 / {de(kl_inv, 2)} '
      '| HH2027_T2WP S. 80, 79 |',
      '| Zuschuss Kreis an Klinikum (57311.531506) | ' + ', '.join(f'{j}: {de(v)}' for j, v in kl_zuschuss.items())
      + ' | HH2027_T1 S. 301 |',
      '| Schulsozialarbeit ESF+: Sachaufwand / Zuweisung | '
      + ', '.join(f'{j}: {de(ssa_sach[j], 2)}/{de(ssa_zuw[j], 2)}' for j in ssa_sach) + ' | HH2027_T1 S. 639–640 |',
      '| Werterhaltung Gebäude + Kreisstraßen | ' + ', '.join(f'{j}: {de(v)}' for j, v in we.items())
      + ' | V-02 (HH2027_T1 Anl. 2, S. 743) |',
      '', f'Werterhaltung 2023→2025 +{de(we_spr)} von +{de(ueb_spr)} Mio. EUR Anstieg der übrigen Bereiche: '
      'der größte Teil des Trends, den die korrigierte Planung für die übrigen Bereiche fortschreibt (A4) [R].']
open(os.path.join(OUT, 'TABELLEN.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


# Grafik 1: Risikomatrix
def svg_matrix():
    W, H, Lr, O, U, Rr = 760, 440, 70, 64, 52, 24
    stufen = ['niedrig', 'mittel', 'hoch']
    vmax = 25
    x0 = lambda k: Lr + k * (W - Lr - Rr) / 3
    y = lambda v: O + (vmax - min(v, vmax)) * (H - O - U) / vmax
    col = {'A': '#c0392b', 'E': '#d9a400', 'P': '#2f6f9f'}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<desc>Quelle: T30 risikoregister.csv aus T19 S3, HH2027_T1, HH2027_T2WP</desc>',
         '<text x="16" y="24" font-size="15" font-weight="600" fill="#191919">Die großen Risiken sind wahrscheinlich '
         'und stecken schon im Realszenario</text>',
         f'<text x="16" y="44" fill="#666666">Wirkung 2032 in Mio. EUR (obere Spanne); rot = im Realszenario '
         f'({LUECKE[REAL][2032]:.0f} Mio. EUR), gelb = erhöhtes Risiko, blau = politisch; ohne A5 (2032 Entlastung)</text>']
    for k in range(3):
        s.append(f'<rect x="{x0(k):.1f}" y="{O}" width="{(W-Lr-Rr)/3:.1f}" height="{H-O-U}" fill="{["#fafafa", "#f4f4f4", "#eeeeee"][k]}" stroke="#dddddd"/>')
        s.append(f'<text x="{x0(k)+(W-Lr-Rr)/6:.1f}" y="{H-U+20}" text-anchor="middle" fill="#444444">{stufen[k]}</text>')
    for v in range(0, vmax + 1, 5):
        s.append(f'<text x="{Lr-8}" y="{y(v)+4:.1f}" text-anchor="end" fill="#666666">{v}</text>')
    s.append(f'<text x="{x0(1)+(W-Lr-Rr)/6:.1f}" y="{H-8}" text-anchor="middle" fill="#666666">Wahrscheinlichkeit</text>')
    belegt = {}
    for r in sorted((r for r in R if r['hi'][2032] > 0), key=lambda r: -r['hi'][2032]):
        k = stufen.index(r['wkt'])
        v = max(r['hi'][2032], 0.0)
        n = belegt.get(k, 0)
        belegt[k] = n + 1
        cx = x0(k) + 28 + (n % 4) * 52
        cy = y(v)
        rad = 6 + 1.2 * min(v, 25) ** 0.8
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" fill="{col[r["gruppe"]]}" fill-opacity="0.8"/>')
        s.append(f'<text x="{cx:.1f}" y="{cy - rad - 4:.1f}" text-anchor="middle" font-weight="600" fill="#191919">{r["id"]} {de(v)}</text>')
    s.append('</svg>')
    return '\n'.join(s)


# Grafik 2: Lücke 2032 je Fall
def svg_faelle():
    W, H, Lr, O, Rr = 760, 300, 200, 64, 60
    vmax = max(180, 20 * (int(max(v[2032] for v in FAELLE.values())) // 20 + 1))
    x = lambda v: Lr + v * (W - Lr - Rr) / vmax
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<desc>Quelle: T30 TABELLEN.md R3 aus T19 S3 und Risikoregister</desc>',
         f'<text x="16" y="24" font-size="15" font-weight="600" fill="#191919">Im Realszenario fehlen 2032 '
         f'rund {FAELLE["Realszenario"][2032]:.0f} statt {plan[2032]:.0f} Mio. EUR</text>',
         '<text x="16" y="44" fill="#666666">Fehlbetrag 2032 in Mio. EUR je Fall, ohne Maßnahmen</text>']
    farben = ['#9c9c9c', '#e3a8a0', '#c0392b', '#7f1d1d']
    for i, (k, v) in enumerate(FAELLE.items()):
        yy = O + 14 + i * 52
        s.append(f'<text x="{Lr-10}" y="{yy+20}" text-anchor="end" fill="#191919">{k}</text>')
        s.append(f'<rect x="{Lr}" y="{yy}" width="{x(v[2032])-Lr:.1f}" height="30" fill="{farben[i]}"/>')
        s.append(f'<text x="{x(v[2032])+6:.1f}" y="{yy+20}" fill="#191919" font-weight="600">{de(v[2032])}</text>')
    s.append('</svg>')
    return '\n'.join(s)


open(os.path.join(OUT, 't30_risikomatrix.svg'), 'w', encoding='utf-8').write(svg_matrix() + '\n')
open(os.path.join(OUT, 't30_faelle_2032.svg'), 'w', encoding='utf-8').write(svg_faelle() + '\n')

if FEHLER:
    print('Gegenproben ROT:', *FEHLER, sep='\n  ')
    sys.exit(1)
print(f'T30: {len(R)} Risiken, Lücke 2032 ' + ' / '.join(f'{k} {de(v[2032])}' for k, v in FAELLE.items())
      + ' Mio. EUR – Gegenproben grün')
