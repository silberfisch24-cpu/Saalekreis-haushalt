#!/usr/bin/env python3
"""T19 – Haushaltsszenarien 2027–2032 (Ergebnishaushalt), Zielhorizont fünf Haushalte 2028–2032.

Aufruf aus dem Repo-Root:  python3 -I analysen/szenarien/erzeuge_t19.py

Rechnet
  B0  = Plan HH 2027 (Vorlage BV 062/2026) mit Finanzplanung bis 2030, 2031/2032 fortgeschrieben [A]
  B1  = korrigierte Planung: ab 2028 Wachstum wie im Ist 2020–2025, Kreisumlage mit bekannten Leuna-Effekten
        und drei Einnahmeszenarien a/b/c (Christian, 17.12.2026)
  H1–H9 = Hebel (Wirkung gegenüber B1), Pakete, notwendige Dämpfung bis zum Ausgleich.

Kennzeichnung in den Ausgaben: F = Fakt (Plan/Ist mit Beleg), A = Annahme, R = Rechnung, E = Einstufung.
Alle Beträge Mio. EUR. Ergebnisse: analysen/szenarien/out/
"""
import csv
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
DB = os.path.join(ROOT, 'db')
os.makedirs(OUT, exist_ok=True)

JAHRE = list(range(2025, 2033))          # Ist 2025, Plan 2026/2027, FP 2028–2030, fortgeschrieben 2031/2032
ZIEL = 2032                               # Christian 17.12.2026 12:24: Ausgleich über fünf Haushalte 2028–2032
START = 2028                              # erstes "planbares" Jahr (Christian: 2027 ist nur Reaktion)
TH_FACH = ['01', '02', '03', '04', '05', '06', '07', '08', '09']
TH_REST = ['01', '02', '03', '04', '05', '08', '09']

# ---------------------------------------------------------------------------
# Annahmen [A] – an einer Stelle, damit P und Christian sie prüfen können
# ---------------------------------------------------------------------------
A = {
    'zins_kassenkredit': 0.03,     # Zins auf den ganzen Kassenkredit (heutiger Satz), Jahresdurchschnitt (Vorgabe 21.12.2026)
    'sonstige_abgaenge': 0.02,     # [E] Christian 21.12.2026: sonstige Abgänge je Jahr in % der besetzten Stellen (ohne Fallsteuerung HzE),
                                   # zusätzlich zu den Altersabgängen HH2027_T1 S. 41; ersetzt die frühere Fluktuation 4 % (wie T25)
    'wachstum_uebrige19': None,    # wird aus T15 L8a gerechnet (2019–2026), s. unten
    'leuna_ku_2028': 12.6,         # Kämmerei 07.12.2026: −18 Mio. ggü. 2027 (T15 Abschnitt 6a)
    'leuna_ku_2028_leunaplan': 5.15,  # Leunas eigener Plan (T15 BELEGE Z. 85, T7 B82–B84) – Empfindlichkeit
    'leuna_ku_2029': 12.34,        # Leunas Plan (Steuerjahr 2027), T15 BELEGE Z. 85
    'leuna_ku_ab2030_a': None,     # Mittel 2019–2027 ohne Ausreißer 2025, wird gerechnet
    'leuna_gewst_minus_b': 20.0,   # Szenario b: dauerhaft 20 Mio. weniger Gewerbesteuer in Leuna
    'ku_je_gewst': 0.405,          # T7: +10 Mio. GewSt (350 v. H.) → +4,05 Mio. Kreisumlage (brutto)
    'fag_ausgleich': (0.6, 0.8),   # T7: davon über Schlüsselzuweisungen zurück (Spanne, netto ≈ 0–0,7 je 4,05)
    'uebrige_minus_c': 0.05,       # Szenario c: übrige 19 Gemeinden 5 % weniger Kreisumlage ab 2028
    'sperre_satz': 0.05,           # H9: Haushaltssperre 5 % (wie 2021/2022, T15 Abschnitt 7)
    'sperre_wirkung': (0.5, 1.0),  # Anteil der gesperrten Mittel, der tatsächlich nicht abfließt
    'deckel_inflation': 0.02,      # Inflationsziel als Vergleichsmaßstab
    'zuweisung_trend': None,       # Vorgabe 22.12.2026: Auftragskostenpauschale und Ergänzungszuweisungen nach Trend wie die Kosten
                                   # (Ist 2020–2025); linear, weil das Land in Stufen erhöht (2022, 2024) – wie NSR
}

# "Echte Pflicht" nach Christians Definition (17.12.2026, Antwort 6): nur Leistungen, die 1:1 in EUR
# festgeschrieben oder durchgereicht werden. Einstufung T19 [E] auf Produktebene, Grundlage T5-Katalog.
ECHTE_PFLICHT = {
    '24211': 'Ausbildungsförderung: übertragene Pflicht (BAföG), Zuschuss nur Personal (HH2027_T1 S. 457; Hinweis T47)',
    '36111': 'Kita-Finanzierung: gesetzlicher Finanzierungsanteil nach KiFöG LSA an die Gemeinden',
    '34111': 'Unterhaltsvorschuss: Beträge nach UVG, Kreisanteil gesetzlich (FamBeFöG LSA)',
    '31111': 'Hilfe zum Lebensunterhalt: Regelsätze SGB XII',
    '31121': 'Hilfe zur Pflege: Leistung nach SGB XII, Kostenbeteiligung nach AG SGB XII LSA',
    '31141': 'Hilfe zur Gesundheit: Leistungsumfang wie GKV (SGB XII)',
    '31151': 'Hilfen nach 8./9. Kap. SGB XII (u. a. Blindenhilfe, Beträge gesetzlich)',
    '31161': 'Grundsicherung im Alter: 100 % Bundeserstattung (durchgereicht)',
    '31231': 'Einmalige Leistungen SGB II (Beträge gesetzlich)',
    '31241': 'SGB II Optionskommune: durchgereicht (Bund)',
    '31261': 'Bildung und Teilhabe SGB II (Beträge gesetzlich, Bund erstattet)',
    '34511': 'Bildung und Teilhabe BKGG (Beträge gesetzlich, Bund erstattet)',
    '31311': 'AsylbLG § 2 (Land erstattet)',
    '31321': 'AsylbLG § 3 (Land erstattet)',
    '31322': 'AsylbLG § 3 ZAST (Land erstattet)',
    '31331': 'AsylbLG § 4 (Leistungsumfang gesetzlich)',
    '31342': 'AsylbLG § 5 ZAST',
    '31351': 'AsylbLG § 6 (Leistungsumfang gesetzlich)',
    '31411': 'Eingliederungshilfe SGB IX: Land Träger, Kreisbeteiligung gesetzlich',
    '36332': 'UMA: Land erstattet (durchgereicht)',
    '53710': 'Abfallwirtschaft: Gebührenhaushalt, kostendeckend',
    '53711': 'BgA duale Systeme: kostendeckend',
    '12711': 'Rettungsdienst: kostendeckend über Entgelte',
}
# Gebührenhaushalte, deren Mehrerträge nicht dem Kreishaushalt zufließen (Kostendeckungsprinzip)
GEBUEHREN_AUSGENOMMEN = {'53710', '53711', '12711'}


def mio(x):
    return x / 1e6


def con(name):
    return sqlite3.connect(os.path.join(DB, name))


# ---------------------------------------------------------------------------
# 1 Daten [F]
# ---------------------------------------------------------------------------
c27 = con('haushalt.sqlite')
IST_DB = {2020: 'haushalt_2022.sqlite', 2021: 'haushalt_2023.sqlite', 2022: 'haushalt_2024.sqlite',
          2023: 'haushalt_2025.sqlite', 2024: 'haushalt_2026.sqlite', 2025: 'haushalt.sqlite'}

# Teilhaushalte: Zeile 10 (Personal) und 18 (ordentliches Ergebnis = Zuschuss, negativ = Bedarf)
TH = {}      # (jahr, th, zeile) -> Mio.
BELEG = {}   # (jahr, th, zeile) -> 'DOK S.'
for j, f in IST_DB.items():
    for th, z, v, d, s in con(f).execute(
            "select budget_kz,zeile_nr,betrag_eur,dokument_id,seite from wert where plan='Ergebnisplan' "
            "and ebene='budget' and art='Ergebnis' and jahr=? and zeile_nr in (10,18)", (j,)):
        TH[(j, th, z)] = mio(v)
        BELEG[(j, th, z)] = f'{d} S. {s}'
for th, z, j, v, d, s in c27.execute(
        "select budget_kz,zeile_nr,jahr,betrag_eur,dokument_id,seite from wert where planjahr=2027 "
        "and plan='Ergebnisplan' and ebene='budget' and zeile_nr in (10,18) and jahr between 2026 and 2030"):
    TH[(j, th, z)] = mio(v)
    BELEG[(j, th, z)] = f'{d} S. {s}'

# Gesamtergebnis Plan 2027 (S. 120) zur Abstimmung
GES = {j: mio(v) for j, v in c27.execute(
    "select jahr,betrag_eur from wert where planjahr=2027 and plan='Ergebnisplan' and ebene='gesamt' and zeile_nr=18")}

# Kreisumlage Konto 418200 (HH2027_T1 S. 765)
KU_PLAN = {j: mio(v) for j, v in c27.execute(
    "select jahr,sum(betrag_eur) from wert where planjahr=2027 and plan='Ergebnisplan' and ebene='konto' "
    "and sachkonto='418200' group by jahr")}

# Umlagegrundlagen 2027 und Kreisumlage je Gemeinde 2027 (HH2027_ANL3 S. 3) – Werte wie gedruckt
UMLAGEGRUNDLAGEN_2027 = 287_326_392 / 1e6          # HH2027_ANL3 S. 3, Summe
KU_GEMEINDE_2027 = {}
with open(os.path.join(ROOT, 'analysen', 'leuna_kreisumlage', 'zeitreihe_kreisumlage_gemeinden.csv'), encoding='utf-8') as fh:
    rows = list(csv.DictReader(fh, delimiter=','))
KU_REIHE = {}   # (jahr, gemeinde) -> Mio.
for r in rows:
    try:
        KU_REIHE[(int(r['jahr']), r['gemeinde'])] = float(r['kreisumlage_eur']) / 1e6
    except (KeyError, ValueError):
        pass
if not KU_REIHE:
    raise SystemExit('Spalten in zeitreihe_kreisumlage_gemeinden.csv unerwartet – bitte prüfen')
for (j, g), v in KU_REIHE.items():
    if j == 2027:
        KU_GEMEINDE_2027[g] = v


def ku_summen(j):
    leuna = sum(v for (jj, g), v in KU_REIHE.items() if jj == j and g.startswith('Leuna'))
    ges = sum(v for (jj, g), v in KU_REIHE.items() if jj == j)
    return leuna, ges - leuna


# Produkte 2027 (Zeilen 4, 5, 9, 10, 12, 16, 25) und Ist 2021/2025 (Zeile 25)
PROD = {}
for p, z, v in c27.execute("select produkt_nr,zeile_nr,betrag_eur from wert where planjahr=2027 and plan='Ergebnisplan' "
                           "and ebene='produkt' and jahr=2027 and zeile_nr in (4,5,9,10,12,16,17,25)"):
    PROD.setdefault(p, {})[z] = mio(v)
# Hebelbasis Ist 2025 aus HH 2027 („Ergebnis 2025“), Regelwerk B1/B5 und DOKUPRAXIS §13 (Christian 21.12.2026)
PROD25 = {}
for p, z, v in c27.execute("select produkt_nr,zeile_nr,betrag_eur from wert where planjahr=2027 and plan='Ergebnisplan' "
                           "and ebene='produkt' and jahr=2025 and art='Ergebnis' and zeile_nr in (4,5,9,10,12,16,17,24,25)"):
    PROD25.setdefault(p, {})[z] = mio(v)
PROD_SEITE = {p: s for p, s in c27.execute("select produkt_nr,max(seite) from wert where planjahr=2027 and plan='Ergebnisplan' "
                                            "and ebene='produkt' and zeile_nr=25 group by produkt_nr")}
IST25 = {p: mio(v) for p, v in c27.execute("select produkt_nr,betrag_eur from wert where planjahr=2027 and plan='Ergebnisplan' "
                                           "and ebene='produkt' and jahr=2025 and zeile_nr=25")}
IST21 = {}
for p, v, s in con('haushalt_2023.sqlite').execute(
        "select produkt_nr,betrag_eur,seite from wert where plan='Ergebnisplan' and ebene='produkt' and jahr=2021 "
        "and art='Ergebnis' and zeile_nr=25"):
    IST21[p] = (mio(v), s)

T5 = {}
with open(os.path.join(ROOT, 'analysen', 'aufgabenart', 'ergebnis_2027', 'produkte_2027.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        T5[r['produkt_nr']] = r

# Stellen (T15 L6 / T4): Dauerstellen und Ist-Besetzung 30.06. Vorjahr
STELLEN = {2020: (906.6, 819.0), 2022: (932.2, 824.3), 2025: (1002.5, 858.8), 2027: (1021.6, 920.6)}
STELLEN_BELEG = 'T15 L6 (HH2025_T1 S. 33; HH2027_T1 S. 38)'

# ---------------------------------------------------------------------------
# 2 Blöcke: Personal, Netto-Sachbedarf Jugend/Soziales/übrige, Deckungsmittel TH 10
# ---------------------------------------------------------------------------

def bloecke(j):
    pers = sum(TH.get((j, t, 10), 0) for t in TH_FACH + ['10'])
    ns = lambda ths: sum(TH[(j, t, 18)] + TH[(j, t, 10)] for t in ths)   # Zuschuss ohne Personal (negativ = Bedarf)
    z10x = TH.get((j, '10', 18), float('nan')) + TH.get((j, '10', 10), 0)
    return {'PERS': pers, 'NS07': ns(['07']), 'NS06': ns(['06']), 'NSR': ns(TH_REST), 'Z10X': z10x,
            'P10': TH.get((j, '10', 10), 0.0)}


B = {j: bloecke(j) for j in range(2020, 2031) if (j, '01', 18) in TH}
for j in range(2025, 2031):   # Abstimmung gegen Gesamtergebnisplan S. 120
    e = B[j]['NS07'] + B[j]['NS06'] + B[j]['NSR'] + B[j]['Z10X'] - B[j]['PERS']
    assert abs(e - GES[j]) < 0.05, (j, e, GES[j])


def cagr(a, b, n):
    return (b / a) ** (1 / n) - 1


RATE = {
    'PERS': cagr(B[2020]['PERS'], B[2025]['PERS'], 5),
    'NS07': cagr(B[2020]['NS07'], B[2025]['NS07'], 5),
    'NS06': cagr(B[2020]['NS06'], B[2025]['NS06'], 5),
}
LIN_NSR = (B[2025]['NSR'] - B[2020]['NSR']) / 5     # linear (negativ), s. Bericht: CAGR durch 2024/25 verzerrt
RATE_NSR_CAGR = cagr(B[2020]['NSR'], B[2025]['NSR'], 5)
MENGE = cagr(STELLEN[2020][1], STELLEN[2025][1], 5)  # besetzte Stellen
PREIS = (1 + RATE['PERS']) / (1 + MENGE) - 1

# B0 2031/2032: jeden Block mit seiner Veränderung 2029→2030 fortschreiben [A]
B0 = {j: dict(B[j]) for j in range(2025, 2031)}
for j in (2031, 2032):
    B0[j] = {k: B0[j-1][k] * (B0[2030][k] / B0[2029][k]) for k in B0[2030] if k != 'P10'}
    B0[j]['P10'] = B0[2030]['P10']

# Kreisumlage
leu = {j: ku_summen(j) for j in range(2019, 2028)}
A['wachstum_uebrige19'] = cagr(leu[2019][1], leu[2026][1], 7)
A['leuna_ku_ab2030_a'] = sum(leu[j][0] for j in range(2019, 2028) if j != 2025) / 8
for j in (2031, 2032):
    KU_PLAN[j] = KU_PLAN[j-1] * (1 + A['wachstum_uebrige19'])
    B0[j]['Z10X'] = B0[2030]['Z10X'] + (KU_PLAN[j] - KU_PLAN[2030])   # übrige Deckungsmittel wie 2030


def erg_b0_roh(j):
    d = B0[j]
    return d['NS07'] + d['NS06'] + d['NSR'] + d['Z10X'] - d['PERS']


# Finanzmittelbestand des Plans (HH2027_T1 S. 121/122, Zeile 30); 2031/32: Plan-Ergebnis + Brücke, Investitions- und
# Finanzierungssaldo wie 2030 [A]. Ein Szenario liegt um seinen kumulierten Mehrfehlbetrag darunter.
def _fp(zeile, j):
    return mio(c27.execute("select sum(betrag_eur) from wert where plan='Finanzplan' and ebene='gesamt' and planjahr=2027 "
                           "and zeile_nr=? and jahr=?", (zeile, j)).fetchone()[0])


PLAN_BESTAND = {j: _fp(30, j) for j in range(2025, 2031)}
PLAN_BRUECKE_2030 = _fp(16, 2030) - GES[2030]
for _j in (2031, 2032):
    PLAN_BESTAND[_j] = PLAN_BESTAND[_j - 1] + erg_b0_roh(_j) + PLAN_BRUECKE_2030 + _fp(23, 2030) + _fp(27, 2030)

# Unterhaltsvorschuss, Rückgriff Konto 34111.421299 (TH 07): Fortschreibung nach Ist statt Plan (Vorgabe 21.12.2026)
UVG_PLAN27 = mio(c27.execute("select betrag_eur from wert where schluessel='34111.421299' and jahr=2027").fetchone()[0])
UVG_IST25 = mio(c27.execute("select betrag_eur from wert where schluessel='34111.421299' and jahr=2025 and art='Ergebnis'").fetchone()[0])


# Landeszuweisungen nach FAG ohne Schlüsselzuweisung (TH 10, Produkt 61111): Auftragskostenpauschale und
# Ergänzungszuweisungen. Realszenario: Plan 2027 + linearer Trend Ist 2020–2025 (Vorgabe 22.12.2026). Die Schlüsselzuweisung
# (411101) bleibt beim Plan (Steuerkraft, Leuna-Vergleich im Anhang). Kein Doppelzählen: die Konten liegen in TH 10, nicht in
# den Zuschussbedarfen der Fachbereiche.
ZUW_KONTEN = ('413101', '411104', '411105', '411106')


def _zuw(f, j, art):
    return mio(con(f).execute("select sum(betrag_eur) from wert where ebene='konto' and produkt_nr='61111' and art=? and jahr=? "
                              "and sachkonto in (%s)" % ','.join('?' * len(ZUW_KONTEN)), (art, j, *ZUW_KONTEN)).fetchone()[0])


ZUW_IST = {2018: _zuw('haushalt_2020.sqlite', 2018, 'Ergebnis'), 2020: _zuw('haushalt_2022.sqlite', 2020, 'Ergebnis'),
           2025: _zuw('haushalt.sqlite', 2025, 'Ergebnis')}          # HH2020_HP S. 690; HH2022_E S. 707; HH2027_T1 S. 765
ZUW_PLAN = {j: _zuw('haushalt.sqlite', j, 'Ansatz' if j <= 2027 else 'Finanzplanung') for j in range(2026, 2031)}
for _j in (2031, 2032):
    ZUW_PLAN[_j] = ZUW_PLAN[2030]                                      # wie 2030 (Modell T19)
ZUW_VARIANTEN = {'linear 2020–2025': (2020, 'lin'), 'prozentual 2020–2025': (2020, 'pct'),
                 'linear 2018–2025': (2018, 'lin'), 'prozentual 2018–2025': (2018, 'pct')}
A['zuweisung_trend'] = 'linear 2020–2025'


def zuw_zusatz(j, var=None):
    """Mehrertrag Landeszuweisungen gegenüber Plan im Jahr j: Plan 2027 fortgeschrieben mit dem Ist-Trend (fester Betrag
    oder Prozentsatz je Jahr)."""
    if j < START or (var or A['zuweisung_trend']) == 'wie Plan':
        return 0.0
    a, art = ZUW_VARIANTEN[var or A['zuweisung_trend']]
    n = 2025 - a
    if art == 'lin':
        wert = ZUW_PLAN[2027] + (ZUW_IST[2025] - ZUW_IST[a]) / n * (j - 2027)
    else:
        wert = ZUW_PLAN[2027] * (ZUW_IST[2025] / ZUW_IST[a]) ** ((j - 2027) / n)
    return wert - ZUW_PLAN[j]


# Investitionen (T31, Teil V V-06, Vorgabe 22.12.2026): Zinsen, Tilgung und Abschreibungen der geplanten Investitionskredite
# (46,0 Mio. EUR 2027–2030) stehen im Plan (Zinsen 61211.551701 in TH 10, HH2027_T1 S. 767; Tilgung Finanzplan Z. 26, S. 122)
# und damit in B1. Realszenario: die freien 23,9 Mio. EUR Bundesmittel (Sondervermögen Infrastruktur, V-04) ersetzen Kredite,
# verteilt wie diese. Varianten für die Abschlussrechnung: realistisch (noch nicht begonnene Bauten nur mit Förderung) und
# Best Case (keine neuen Investitionskredite) – jeweils zusätzlich. Entlastung je Jahr (Ergebnis: Zins + Abschreibung;
# Kasse: Zins + Tilgung), 3 % Zins, 25 Jahre Tilgung, 50 Jahre Nutzung, ab Folgejahr [M].
# Quelle: analysen/investitionen_tragbarkeit/out/t31c_kreditwirkung.json, Schlüssel wirkung_ergebnis_kasse (T31, #461; vorher fest
# eingetragen nach V-06.json, Abweichung höchstens 0,005). „realistisch“ ist eine Obergrenze: Fließen die Bundesmittel in noch nicht
# begonnene Bauten, schrumpft diese zusätzliche Entlastung (T31 23.12.).
with open(os.path.join(ROOT, 'analysen', 'investitionen_tragbarkeit', 'out', 't31c_kreditwirkung.json'), encoding='utf-8') as _fh:
    INV = {k: {int(j): tuple(v) for j, v in d.items()} for k, d in json.load(_fh)['wirkung_ergebnis_kasse'].items()
           if k in ('bundesmittel', 'realistisch', 'best')}
INV_STUFEN = {'Plan': (), 'Realszenario (Bundesmittel)': ('bundesmittel',), 'realistisch': ('bundesmittel', 'realistisch'),
              'Best Case': ('bundesmittel', 'best')}
A['investitionen'] = 'Realszenario (Bundesmittel)'


def inv(j, k=0, stufe=None):
    """Entlastung aus Investitionen im Jahr j: k=0 Ergebnis, k=1 Kasse."""
    return sum(INV[t].get(j, (0.0, 0.0))[k] for t in INV_STUFEN[stufe or A['investitionen']])


def inv_kasse_mehr(j, stufe=None):
    """Kumulierter Kassenvorteil über dem Ergebniseffekt bis Ende j (Tilgung statt Abschreibung)."""
    return sum(inv(i, 1, stufe) - inv(i, 0, stufe) for i in range(START, j + 1))


def zins_kk(j, mehr, e_ohne_zins):
    """Kassenkreditzins im Jahr j: Satz × Kassenkredit im Jahresmittel (Bestand Vorjahresende und Jahresende ohne Zins).
    mehr = kumulierter Mehrfehlbetrag gegenüber dem Plan bis Ende j−1."""
    kk0 = max(0.0, mehr - inv_kasse_mehr(j - 1) - PLAN_BESTAND[j - 1])
    kk1 = max(0.0, mehr - inv_kasse_mehr(j) + erg_b0(j) - e_ohne_zins - PLAN_BESTAND[j])
    return A['zins_kassenkredit'] * (kk0 + kk1) / 2


def ku_szenario(s, leuna2028=None):
    """Kreisumlage je Jahr: (Leuna, übrige 19, gesamt). s in 'a','b','c'."""
    l2028 = A['leuna_ku_2028'] if leuna2028 is None else leuna2028
    res = {}
    u27 = leu[2027][1]
    for j in JAHRE:
        if j <= 2027:
            res[j] = (None, None, KU_PLAN[j]) if j < 2027 else (leu[2027][0], u27, KU_PLAN[2027])
            continue
        u = u27 * (1 + A['wachstum_uebrige19']) ** (j - 2027)
        if s == 'c':
            u *= 1 - A['uebrige_minus_c']
        if j == 2028:
            l = l2028
        elif j == 2029:
            l = A['leuna_ku_2029']
        else:
            l = A['leuna_ku_ab2030_a']
            if s in 'bc':
                l -= A['leuna_gewst_minus_b'] * A['ku_je_gewst']
        res[j] = (l, u, l + u)
    return res


def b1(s, leuna2028=None, nsr_plan=False):
    """Korrigierte Planung B1 je Jahr: Blöcke + Ergebnis."""
    ku = ku_szenario(s, leuna2028)
    out = {}
    mehr = 0.0   # kumulierter Mehrfehlbetrag gegenüber B0 (Kassenkredit)
    for j in JAHRE:
        if j < START:
            d = dict(B0[j]); d['ZINS'] = 0.0; d['KU'] = ku[j][2]
        else:
            n = j - 2027
            d = {
                'PERS': B0[2027]['PERS'] * (1 + RATE['PERS']) ** n,
                'NS07': (B0[2027]['NS07'] - UVG_PLAN27) * (1 + RATE['NS07']) ** n + UVG_IST25,
                'NS06': B0[2027]['NS06'] * (1 + RATE['NS06']) ** n,
                'NSR': B0[j]['NSR'] if nsr_plan else B0[2027]['NSR'] + LIN_NSR * n,
                'Z10X': B0[j]['Z10X'] + (ku[j][2] - KU_PLAN[j]) + zuw_zusatz(j) + inv(j),
                'INV': inv(j),
                'ZUW': zuw_zusatz(j),
                'KU': ku[j][2],
                'P10': B0[j]['P10'],
            }
            d['ZINS'] = zins_kk(j, mehr, d['NS07'] + d['NS06'] + d['NSR'] + d['Z10X'] - d['PERS'])
        d['ERG'] = d['NS07'] + d['NS06'] + d['NSR'] + d['Z10X'] - d['PERS'] - d['ZINS']
        b0e = B0[j]['NS07'] + B0[j]['NS06'] + B0[j]['NSR'] + B0[j]['Z10X'] - B0[j]['PERS']
        if j >= START:
            mehr += b0e - d['ERG']
        out[j] = d
    return out


def erg_b0(j):
    d = B0[j]
    return d['NS07'] + d['NS06'] + d['NSR'] + d['Z10X'] - d['PERS']


SZ = {s: b1(s) for s in 'abc'}
SZ_LEUNAPLAN = b1('a', A['leuna_ku_2028_leunaplan'])
SZ_NSRPLAN = b1('a', nsr_plan=True)   # Empfindlichkeit: übrige Bereiche wie Plan
INV_ERG = {}                          # S4d: Stufe -> (B1-a 2032, EK 2032, Best Case B 2032)
SZ_ZUW = {}                           # Empfindlichkeit: Trend der Landeszuweisungen (Zeitraum, Betrag oder Prozent)
for _v in ['wie Plan', *ZUW_VARIANTEN]:
    _alt, A['zuweisung_trend'] = A['zuweisung_trend'], _v
    SZ_ZUW[_v] = b1('a')
    A['zuweisung_trend'] = _alt

# Eigenkapital (T10 V4: 168,5 Mio. Ende 2025, HH2027_T1 S. 22)
EK_2025 = 168.4965
HH_RESTE_2025 = 5.6574   # Haushaltsreste Ergebnishaushalt 2025 (HH2027_T1 S. 92), wie T10 V4


def ek_pfad(erg):
    ek, out = EK_2025 - HH_RESTE_2025, {}
    for j in range(2026, 2033):
        ek += erg[j]
        out[j] = ek
    return out


# ---------------------------------------------------------------------------
# 3 Hebel – Wirkung gegenüber B1 (positiv = Verbesserung)
# ---------------------------------------------------------------------------
def p_wert(p, z):
    """Plan 2027 (nur für H7 und beschreibende Tabellen)."""
    return PROD.get(p, {}).get(z, 0.0)


def p25(p, z):
    """Ist 2025 aus HH 2027 – Basis aller Hebel."""
    return PROD25.get(p, {}).get(z, 0.0)


PREIS13 = 0.035   # DOKUPRAXIS §13 / Regelwerk B5: Preisfaktor 1,035^(Jahr−2025), Tarif Ist 2020–2025


def preis13(j):
    return (1 + PREIS13) ** (j - 2025)


def gestaltbar_netto(p):
    """Zuschussbedarf Ist 2025 ohne Personal und Abschreibungen (≥ 0), Mio."""
    return max(0.0, -p25(p, 25) - p25(p, 10) - p25(p, 16))


fach = [p for p in sorted(set(PROD) | set(PROD25)) if T5.get(p, {}).get('teilhaushalt') in TH_FACH]
basis_h4 = sum(gestaltbar_netto(p) for p in fach if p not in ECHTE_PFLICHT)
basis_pflicht = sum(gestaltbar_netto(p) for p in fach if p in ECHTE_PFLICHT)
frei = [p for p in fach if T5[p]['kennzeichnung'] == 'freiwillig']
basis_h1 = sum(gestaltbar_netto(p) for p in frei)                       # ohne Personal (Teil der H4-Basis)
basis_h1_voll = sum(max(0.0, -p25(p, 25) - p25(p, 16)) for p in frei)  # inkl. Personal (Schließung)
ns_2025 = -(B[2025]['NS07'] + B[2025]['NS06'] + B[2025]['NSR'])


def ns_faktor(s, j):
    """Wachstum des Netto-Sachbedarfs in B1 gegenüber Ist 2025 (Prozenthebel = % × Blockwert des Jahres, §13)."""
    d = SZ[s][j]
    return -(d['NS07'] + d['NS06'] + d['NSR']) / ns_2025


def pers_faktor(s, j):
    """Wachstum des Personalaufwands in B1 gegenüber Ist 2025."""
    return SZ[s][j]['PERS'] / B[2025]['PERS']


def h1_wert(x, s, j):
    """Freiwillige Leistungen −x: Sachteil wächst wie der Sachbedarf, Personalteil wie das Personal (B1)."""
    return x * (basis_h1 * ns_faktor(s, j) + (basis_h1_voll - basis_h1) * pers_faktor(s, j))


HEBEL = {}   # name -> {jahr: wirkung} (Szenario a; Basen wachsen mit B1)


def jahre_ab():
    return [j for j in JAHRE if j >= START]


for x in (0.25, 0.5, 1.0):
    HEBEL[f'H1 freiwillige Leistungen −{int(x*100)} %'] = {j: h1_wert(x, 'a', j) for j in jahre_ab()}

geb = [p for p in fach if p not in GEBUEHREN_AUSGENOMMEN]
basis_geb = sum(p25(p, 4) for p in geb)

# Gebührenregel (Christian 17.12.2026 13:06): Abfall außen vor; Gebühren ohne Einfluss des Kreises nur konstant;
# freiwillige Leistungen mit Zielkostendeckung (KVHS, Musikschulen 50 %, Museen 15 %); eigene Amtsgebühren: Ziele erst
# zu vereinbaren -> im Modell konstant (Christian 13:21).
KOSTEN25 = {}   # Ist 2025: Aufwand inkl. Abschreibungen (Zeile 17) + Aufwand aus internen Leistungen (Zeile 24)
for p, v in c27.execute("select produkt_nr,sum(betrag_eur) from wert where planjahr=2027 and jahr=2025 and art='Ergebnis' "
                        "and ebene='produkt' and plan='Ergebnisplan' and zeile_nr in (17,24) group by produkt_nr"):
    KOSTEN25[p] = mio(v)
NICHT_GEBUEHR = {'35172'}   # Zeile 5 ist dort Kostenerstattung des Landes (Konto 448106, S. 615), kein Entgelt
ZIEL_DECKUNG = {'27111': 0.50, '26311': 0.40, '26312': 0.40, '26313': 0.40,     # KVHS 50 %; Musikschulen realistisch 40 % (Christian 21.12.2026)
                '25211': 0.15, '25213': 0.15, '25212': 0.15}                    # Museen; Burg Querfurt 15 % (Christian 13:21)
ZIEL_DECKUNG_BEST = {**ZIEL_DECKUNG, '26311': 0.50, '26312': 0.50, '26313': 0.50}   # Best Case: Musikschulen 50 % (Christian 21.12.2026;
# Beleg Größenordnung: VdM-Statistik, Gebühren decken bundesweit 37,4 % 2024, 47 % 2010/11 – Nachrecherche T20 R1–R3)
GEB_STUFEN = 3   # Ziel in drei gleichen Schritten 2028–2030 erreicht [A]
MUSIKSCHULEN = ('26311', '26312', '26313')


def einnahme27(p):
    """Deckung durch Nutzer und Kostenträger Ist 2025: Gebühren (Zeile 4) + Entgelte und Kostenerstattungen (Zeile 5)."""
    return p25(p, 4) + p25(p, 5)


ZIEL_LUECKE = {p: max(0.0, z * KOSTEN25[p] - einnahme27(p)) for p, z in ZIEL_DECKUNG.items()}
ZIEL_LUECKE_BEST = {p: max(0.0, z * KOSTEN25[p] - einnahme27(p)) for p, z in ZIEL_DECKUNG_BEST.items()}
basis_entgelt_frei = sum(p25(p, 5) for p in frei if p not in NICHT_GEBUEHR)


# Regelwerk B7 (eine Zahl, eine Quelle): die Entgeltwirkung je Jahr für Musikschulen, Museen und Burg erzeugt TH 05 (T20.D05);
# das Modell liest sie nur (ohne die Kürzung −25 % des Rests, die rechnet Best Case B nach Regelwerk B4 selbst).
D05 = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen', 'TH05', 'daten')


def _d05_pfad(p):
    with open(os.path.join(D05, f'D05-{p}.json'), encoding='utf-8') as fh:
        h = json.load(fh)['hebel']
    return {int(j): v for j, v in h['pfad_real'].items()}, {int(j): v for j, v in h['pfad_entgelt_best'].items()}


MUSEEN = ('25211', '25212', '25213')
PFAD_MS = {p: _d05_pfad(p) for p in MUSIKSCHULEN + MUSEEN}   # {produkt: (real, best)}, Mio. EUR nominal je Jahr 2028–2032
MS_2032 = sum(PFAD_MS[p][0][2032] for p in MUSIKSCHULEN)
MS_2032_BEST = sum(PFAD_MS[p][1][2032] for p in MUSIKSCHULEN)
MUS_2032 = sum(PFAD_MS[p][0][2032] for p in MUSEEN)


def gebuehren_ziel(j, best=False):
    """Mehrertrag im Jahr j aus der Zielkostendeckung: Lücke Ist 2025 × 1,035^(j−2025) (§13), ohne Nachfragerückgang [A];
    Musikschulen, Museen und Burg nach TH 05 (B7)."""
    luecke = ZIEL_LUECKE_BEST if best else ZIEL_LUECKE
    eigen = preis13(j) * sum(min(1.0, max(0, j - 2027) / GEB_STUFEN) * l for p, l in luecke.items() if p not in PFAD_MS)
    ms = sum(PFAD_MS[p][1 if best else 0].get(min(j, 2032), 0.0) * (preis13(j) / preis13(2032) if j > 2032 else 1.0)
             for p in PFAD_MS) if j >= 2028 else 0.0
    return eigen + ms


H2_NAME = 'H2 Entgelte freiwillig nach Zieldeckung (KVHS 50 %, Musikschulen 40 %, Museen 15 %)'
HEBEL[H2_NAME] = {j: gebuehren_ziel(j) for j in jahre_ab()}


def punkt(s, j):
    """1 Hebesatzpunkt auf alle Umlagegrundlagen, skaliert mit der Kreisumlage des Szenarios."""
    return UMLAGEGRUNDLAGEN_2027 * 0.01 * SZ[s][j]['KU'] / KU_PLAN[2027]


for pkt in (1, 3, 5):
    HEBEL[f'H3 Kreisumlage +{pkt} Punkte'] = {j: pkt * punkt('a', j) for j in jahre_ab()}
for x in (0.05, 0.10, 0.15, 0.20):
    HEBEL[f'H4 Regenschirm −{int(x*100)} %'] = {j: x * basis_h4 * ns_faktor('a', j) for j in jahre_ab()}


def zuschuss_fach(s, j):
    d = SZ[s][j]
    return -(d['NS07'] + d['NS06'] + d['NSR'] - d['PERS'] + d['P10'])    # positiver Bedarf TH 01–09 inkl. Personal


Z27 = zuschuss_fach('a', 2027)
for dz in (0.0, 0.02, 0.03):
    HEBEL[f'H5 Zuschussbedarf TH 01–09 höchstens +{int(dz*100)} %/J'] = {
        j: zuschuss_fach('a', j) - Z27 * (1 + dz) ** (j - 2027) for j in jahre_ab()}

# H6: zehn Produkte mit dem höchsten Zuschussbedarf Ist 2025
top_zus = sorted(fach, key=lambda p: p25(p, 25))[:10]
basis_h6 = sum(gestaltbar_netto(p) for p in top_zus if p not in ECHTE_PFLICHT)
for x in (0.1, 0.2):
    HEBEL[f'H6 Top-10-Zuschussprodukte −{int(x*100)} %'] = {j: x * basis_h6 * ns_faktor('a', j) for j in jahre_ab()}

# H7: zehn Produkte mit dem stärksten Anstieg des Ist-Zuschussbedarfs 2021→2025
anstieg = {p: (IST21[p][0] - IST25[p]) for p in fach if p in IST21 and p in IST25}
top_anst = sorted(anstieg, key=lambda p: -anstieg[p])[:10]


def h7(j, cap):
    w = 0.0
    for p in top_anst:
        if p in ECHTE_PFLICHT:
            continue
        trend = anstieg[p] / 4                     # Ist-Anstieg je Jahr 2021–2025
        z = -p_wert(p, 25)
        w += trend * (j - 2027) - z * ((1 + cap) ** (j - 2027) - 1)
    return max(w, 0.0)


HEBEL['H7 Top-10-Anstiegsprodukte höchstens +2 %/J'] = {j: h7(j, 0.02) for j in jahre_ab()}
HEBEL['H7 Top-10-Anstiegsprodukte eingefroren'] = {j: h7(j, 0.0) for j in jahre_ab()}

# H8 Personal
P27, BES27 = B0[2027]['PERS'], STELLEN[2027][1]
ziel_abbau = STELLEN[2027][0] - STELLEN[2022][0]           # Dauerstellen 2027 → 2022


def pers_b1(j):
    return SZ['a'][j]['PERS']


ABBAU_JAHRE = 5   # Christian 13:25: Stand 2022 als Maximalziel nach fünf Jahren (2032), nur über Abgänge/Digitalisierung, keine Entlassungen


ABGAENGE_ALTER = {2028: 3, 2029: 12, 2030: 26, 2031: 29, 2032: 27}   # Altersabgänge je Jahr, HH2027_T1 S. 41
AUSGENOMMEN = ("36331", "36332", "36341", "36342", "36343", "36363")  # Fallsteuerung/ASD HzE: wird immer nachbesetzt (wie T25)
with open(os.path.join(ROOT, "analysen/personal/zeitreihe/ergebnis/teilstellenplaene.csv"), encoding="utf-8") as _fh:
    BES_AUSGENOMMEN = sum(float(z["ist_30_06_vj"]) for z in csv.DictReader(_fh, delimiter=";")
                          if z["haushaltsjahr"] == "2027" and z["produkt_nr"] in AUSGENOMMEN)
ANTEIL_EINSPARBAR = 1 - BES_AUSGENOMMEN / BES27


def abgaenge_kum(n):
    """Frei werdende Stellen bis Jahr 2027+n: Altersabgänge (ohne Fallsteuerung) + sonstige Abgänge [E] (Christian 21.12.2026)."""
    return sum(ABGAENGE_ALTER.get(2027 + i, 0) * ANTEIL_EINSPARBAR + A['sonstige_abgaenge'] * (BES27 - BES_AUSGENOMMEN)
               for i in range(1, n + 1))


def abbau_stellen(n):
    """Stellen weniger nach n Jahren: gleichmäßig bis 2032, höchstens so viele wie Abgänge frei werden."""
    return min(ziel_abbau, ziel_abbau * n / ABBAU_JAHRE, abgaenge_kum(n))


def p3(j):
    abbau = abbau_stellen(j - 2027)
    return P27 * (1 + PREIS) ** (j - 2027) * (1 - abbau / BES27)


HEBEL['H8-1 Personal: Zuwachs halbiert'] = {j: pers_b1(j) - P27 * (1 + RATE['PERS'] / 2) ** (j - 2027) for j in jahre_ab()}
HEBEL['H8-2 Personal: nominal konstant (Stand 2027)'] = {j: pers_b1(j) - P27 for j in jahre_ab()}
HEBEL['H8-3 Personal: Stellen auf 2022 bis 2032 (Abgänge, Digitalisierung)'] = {j: pers_b1(j) - p3(j) for j in jahre_ab()}

basis_sperre = sum(abs(p25(p, 12)) for p in fach if p not in ECHTE_PFLICHT and T5[p]['teilhaushalt'] != '07')
basis_sperre += sum(max(0.0, -p25(p, 25) - p25(p, 10) - p25(p, 16) - abs(p25(p, 12))) for p in frei)
for w in A['sperre_wirkung']:
    HEBEL[f'H9 Haushaltssperre 5 %, Wirkung {int(w*100)} % (einmalig je Jahr)'] = {
        j: A['sperre_satz'] * w * basis_sperre * ns_faktor('a', j) for j in jahre_ab()}

# ---------------------------------------------------------------------------
# 4 Pakete und notwendige Dämpfung
# ---------------------------------------------------------------------------
PAKETE = {
    'Paket 1 „Dämpfen“: H8-1 + H4 −5 % + H2 Zieldeckung':
        ['H8-1 Personal: Zuwachs halbiert', 'H4 Regenschirm −5 %', H2_NAME],
    'Paket 2 „Konsequent“: H8-3 + H4 −10 % + H1 −50 % + H2 Zieldeckung':
        ['H8-3 Personal: Stellen auf 2022 bis 2032 (Abgänge, Digitalisierung)', 'H4 Regenschirm −10 %',
         'H1 freiwillige Leistungen −50 %', H2_NAME],
    'Paket 3 „Inflationsdeckel“: Zuschussbedarf TH 01–09 höchstens +2 %/J (H5)':
        ['H5 Zuschussbedarf TH 01–09 höchstens +2 %/J'],
}


def paket_wirkung(namen, j):
    w = sum(HEBEL[n][j] for n in namen)
    # Überschneidung H1 ⊂ H4: freiwillige Leistungen sind in der Regenschirm-Basis enthalten
    h4 = [n for n in namen if n.startswith('H4')]
    h1 = [n for n in namen if n.startswith('H1')]
    if h4 and h1:
        x4 = float(h4[0].split('−')[1].split(' ')[0]) / 100
        w -= x4 * basis_h1 * ns_faktor('a', j)
    # Überschneidung H1 ↔ H8: Personal der freiwilligen Produkte steckt auch im Stellenabbau H8
    h8 = [n for n in namen if n.startswith('H8')]
    if h8 and h1:
        x1 = float(h1[0].split('−')[1].split(' ')[0]) / 100
        w -= x1 * (basis_h1_voll - basis_h1) * pers_faktor('a', j)
    return w


def deckel_noetig(s, j):
    """Höchstes Wachstum je Jahr des Zuschussbedarfs TH 01–09 (ab 2027), bei dem Jahr j ausgeglichen ist."""
    d = SZ[s][j]
    deckung = d['Z10X'] - d['ZINS'] - d['P10']   # Deckungsmittel TH 10 (Zuschuss Zeile 18)
    return (deckung / Z27) ** (1 / (j - 2027)) - 1


def pfad_ziel(j):
    """Linearer Ausgleichspfad: Fehlbetrag 2027 laut Plan in fünf gleichen Schritten auf 0 im Jahr ZIEL [A]."""
    return erg_b0(2027) * max(0, ZIEL - j) / (ZIEL - 2027)


# Sofortmaßnahmen 2027 (Christian 12:24): Haushaltssperre und Gebührenanpassung ab Ende 2027
GEB_MONATE_2027 = 1   # Gebührenanpassung wirksam ab 1.12.2027 [A]
SOFORT_2027 = {
    f'Haushaltssperre 5 %, Wirkung {int(w*100)} %': A['sperre_satz'] * w * basis_sperre * ns_faktor('a', 2027) for w in A['sperre_wirkung']}
SOFORT_2027['Entgelte freiwillig: erste Stufe Zieldeckung ab 1.12.2027'] = gebuehren_ziel(2028) * GEB_MONATE_2027 / 12


def ek_mit(s, verbesserung):
    """Eigenkapitalpfad B1-s plus Verbesserung je Jahr (dict)."""
    return ek_pfad({j: SZ[s][j]['ERG'] + verbesserung.get(j, 0.0) for j in range(2026, 2033)})


# ---------------------------------------------------------------------------
# 4b Best-Case-Varianten (Christian 17.12.2026 12:49; Gebühren nach Regel 13:06): Pakete + Zieldeckung Entgelte
#     + freiwillige Leistungen dauerhaft −25 % (inkl. Burg ohne Unterhaltung, Museen, Theater) – unter Kostendeckel 2 % / 4 %
# ---------------------------------------------------------------------------
# "Unterhaltung" der Burg Querfurt (25212): nur die bauliche Unterhaltung (521…) bleibt ungekürzt; Bewirtschaftung (524…)
# ist Teil der freiwilligen Leistung und wird mitgekürzt (Christian 17.12.2026 12:52)
BURG_UNTERHALT = sum(mio(v) for (v,) in c27.execute(
    "select betrag_eur from wert where planjahr=2027 and ebene='konto' and plan='Ergebnisplan' and jahr=2027 "
    "and produkt_nr='25212' and sachkonto like '521%'"))   # Plan 2027: Ist 2025 enthält einmalige Bauunterhaltung (0,46) [Einzelannahme]
# freiwillige Teilpositionen in Produkten ohne Spielraum (T5, Anl. 1)
TEILPOS_FREI = 0.0
with open(os.path.join(ROOT, 'analysen', 'aufgabenart', 'ergebnis_2027', 'teilpositionen_2027.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r.get('block', '').startswith('C') and r.get('teil_kategorie') == 'freiwillig':
            try:
                TEILPOS_FREI += float(r.get('ansatz_2027') or 0) / 1e6
            except ValueError:
                pass
basis_frei_bc = basis_h1_voll - BURG_UNTERHALT + TEILPOS_FREI      # freiwillig inkl. Personal, ohne AfA und Burg-Unterhalt
BESETZT_2025 = 879.862   # besetzte Stellen 30.06.2025, HH2027_T1 S. 38 (wie T25)
EUR_JE_STELLE = B[2025]['PERS'] / BESETZT_2025                   # Personalaufwand Ist 2025 je besetzter Stelle (§13: × 1,035^(J−2025))


BEST = {
    'A „Paket 1 plus“: Regenschirm −5 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung':
        {'regenschirm': 0.05, 'frei': 0.25, 'gebuehr': True, 'stellen2022': False},
    'B „Paket 2 plus“: Stellen wie 2022 bis 2032, Regenschirm −10 %, freiwillige Leistungen −25 % des Rests nach Entgelt-Zieldeckung (Regelwerk B4)':
        {'regenschirm': 0.10, 'frei': 0.25, 'gebuehr': True, 'stellen2022': True},
}


def best_case_zus(v, d, s, j, start=2028):
    """Zuschussbedarf TH 01–09 im Jahr j mit Best Case v unter Deckel d (Regelwerk B5, DOKUPRAXIS §13).
    Prozenthebel (Regenschirm, freiwillige Leistungen) auf Ist 2025, auf 2027 gebracht mit B1, dann mit dem Deckel;
    Mengenhebel (Stellen) und Entgelte nominal mit 1,035^(j−2025). Start = erstes Maßnahmenjahr; davor gilt B1."""
    if j < start:
        return zuschuss_fach(s, j)
    n = j - start + 1
    basis = Z27 if start == 2028 else zuschuss_fach(s, start - 1)
    proz = (v['regenschirm'] * (basis_h4 - basis_h1) * ns_faktor(s, start - 1)
            + v['frei'] * ((basis_frei_bc - basis_h1_voll + basis_h1) * ns_faktor(s, start - 1)
                           + (basis_h1_voll - basis_h1) * pers_faktor(s, start - 1)))
    menge = abbau_stellen(n) * EUR_JE_STELLE * preis13(j) if v['stellen2022'] else 0.0
    zus = (basis - proz) * (1 + d) ** n - menge - (gebuehren_ziel(2027 + n, best=True) * preis13(j) / preis13(2027 + n) * (1 - v['frei']) if v['gebuehr'] else 0.0)
    return min(zus, zuschuss_fach(s, j))                       # nie schlechter als ohne Maßnahmen


def best_case(v, d, s):
    """Ergebnis je Jahr: Zuschussbedarf TH 01–09 nach best_case_zus, Zins 3 % auf den Kassenkredit (zins_kk)."""
    out, mehr = {}, 0.0
    for j in jahre_ab():
        zus = best_case_zus(v, d, s, j)
        dck = SZ[s][j]['Z10X'] - SZ[s][j]['P10']
        zins = zins_kk(j, mehr, dck - zus)
        e = dck - zus - zins
        mehr += erg_b0(j) - e
        out[j] = e
    return out


# ---------------------------------------------------------------------------
# 5 Ausgabe
# ---------------------------------------------------------------------------
def f(x, nd=1):
    if x is None:
        return '–'
    if round(x, nd) == 0:
        x = 0.0
    s = f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return s.replace('-', '−')


def pz(x):
    return f(100 * x, 1) + ' %'


L = []
w = L.append
w('# T19 – Tabellen Haushaltsszenarien 2027–2032 (Zielhorizont 2028–2032)\n')
w('> Erzeugt von `erzeuge_t19.py`. Nicht von Hand ändern. Mio. EUR. Kennzeichnung: F = Fakt mit Beleg, A = Annahme, '
  'R = Rechnung, E = Einstufung T19. Ergebnis positiv = Überschuss.\n')

w('## S1 Wachstum im Ist 2020–2025 (Grundlage der korrigierten Planung B1) [R]\n')
w('| Block | Ist 2020 | Ist 2025 | Plan 2027 | Wachstum je Jahr (Ist) | Plan 2027→2030 je Jahr | Regel in B1 ab 2028 |')
w('|---|---:|---:|---:|---:|---:|---|')
lab = {'PERS': 'Personalaufwand (alle TH)', 'NS07': 'Jugend TH 07, Bedarf ohne Personal',
       'NS06': 'Soziales TH 06, Bedarf ohne Personal', 'NSR': 'übrige TH 01–05, 08, 09, Bedarf ohne Personal'}
for k in ('PERS', 'NS07', 'NS06', 'NSR'):
    a0, a5, p7, p30 = abs(B[2020][k]), abs(B[2025][k]), abs(B0[2027][k]), abs(B0[2030][k])
    fp = cagr(p7, p30, 3)
    if k == 'NSR':
        regel = f'linear +{f(-LIN_NSR,2)} Mio./J (CAGR {pz(RATE_NSR_CAGR)} durch 2024/25 verzerrt)'
        ist = pz(RATE_NSR_CAGR)
    else:
        regel = f'+{pz(RATE[k])} je Jahr'
        ist = pz(RATE[k])
    w(f'| {lab[k]} | {f(a0)} | {f(a5)} | {f(p7)} | {ist} | {pz(fp)} | {regel} |')
w(f'\nPersonal: besetzte Stellen 2020–2025 +{pz(MENGE)} je Jahr (Menge), daraus Preis/Struktur +{pz(PREIS)} je Jahr [R] '
  f'({STELLEN_BELEG}). Ist je TH = Spalte „Ergebnis“ im Plan zwei Jahre später (HH2022_HP … HH2027_T1, Teilergebnispläne '
  'Zeilen 10 und 18; Seiten in `out/t19_bloecke.csv`). B0 stimmt je Jahr mit dem Gesamtergebnisplan HH2027_T1 S. 120 überein (Prüfung im Skript).\n')

w('## S2 Kreisumlage: Plan und Szenarien [F/A/R]\n')
w('| Jahr | Plan Kreis (S. 765) | a Leuna | a übrige 19 | **a gesamt** | b gesamt | c gesamt | a mit Leunas Plan 2028 |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
ka, kb, kc, kl = ku_szenario('a'), ku_szenario('b'), ku_szenario('c'), ku_szenario('a', A['leuna_ku_2028_leunaplan'])
for j in range(2027, 2033):
    w(f'| {j} | {f(KU_PLAN[j])}{" [A]" if j >= 2031 else ""} | {f(ka[j][0])} | {f(ka[j][1])} | **{f(ka[j][2])}** | '
      f'{f(kb[j][2])} | {f(kc[j][2])} | {f(kl[j][2])} |')
w(f'\nÜbrige 19 Gemeinden: +{pz(A["wachstum_uebrige19"])} je Jahr wie 2019–2026 [R, T15 L8a]. Leuna 2028: Kämmerei 07.12.2026 '
  f'(−18 Mio. ggü. 2027) = {f(A["leuna_ku_2028"])}; Leunas eigener Plan {f(A["leuna_ku_2028_leunaplan"])}. Leuna 2029: '
  f'Leunas Plan {f(A["leuna_ku_2029"])} (T15 BELEGE, T7 B82–B84). Ab 2030 a) Leuna im Mittel 2019–2027 ohne 2025: '
  f'{f(A["leuna_ku_ab2030_a"])} [A]; b) dazu dauerhaft 20 Mio. weniger Gewerbesteuer: −{f(A["leuna_gewst_minus_b"]*A["ku_je_gewst"])} '
  f'Kreisumlage brutto (T7-Faktor 0,405); c) b und übrige 19 ab 2028 −5 %. Alles brutto: Nach T7 kommen bei Steuerkraftverlusten '
  f'{pz(A["fag_ausgleich"][0])} bis {pz(A["fag_ausgleich"][1])} über höhere Schlüsselzuweisungen zurück, wenn das FAG ab 2027 '
  'die Mechanik beibehält (noch nicht beschlossen).\n')

w('## S3 Jahresergebnis: Plan B0 und korrigierte Planung B1 [F/R]\n')
w('| Jahr | B0 Plan | B1-a | B1-b | B1-c | B1-a mit Leunas Plan 2028 | B1-a, übrige Bereiche wie Plan | Kassenkreditzins in B1-a |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
for j in range(2026, 2033):
    w(f'| {j} | {f(erg_b0(j))}{" [A]" if j >= 2031 else ""} | {f(SZ["a"][j]["ERG"])} | {f(SZ["b"][j]["ERG"])} | '
      f'{f(SZ["c"][j]["ERG"])} | {f(SZ_LEUNAPLAN[j]["ERG"])} | {f(SZ_NSRPLAN[j]["ERG"])} | {f(SZ["a"][j]["ZINS"])} |')
w('\n**Zerlegung 2029: B1-a gegenüber Plan** [R]\n')
w('| Block | Plan 2029 | B1-a 2029 | Unterschied (− = schlechter) |')
w('|---|---:|---:|---:|')
for k, n in (('PERS', 'Personal'), ('NS07', 'Jugend ohne Personal'), ('NS06', 'Soziales ohne Personal'),
             ('NSR', 'übrige ohne Personal'), ('Z10X', 'Deckungsmittel TH 10 (darin Kreisumlage)')):
    sgn = -1 if k == 'PERS' else 1
    w(f'| {n} | {f(B0[2029][k])} | {f(SZ["a"][2029][k])} | {f(sgn*(SZ["a"][2029][k]-B0[2029][k]))} |')
w(f'| Kassenkreditzins | 0,0 | {f(SZ["a"][2029]["ZINS"])} | {f(-SZ["a"][2029]["ZINS"])} |')

w('\n## S4 Eigenkapital 31.12. [R]\n')
w('| Jahr | B0 Plan | B1-a | B1-b | B1-c |')
w('|---|---:|---:|---:|---:|')
e0 = ek_pfad({j: erg_b0(j) for j in range(2026, 2033)})
ea, eb, ec = (ek_pfad({j: SZ[s][j]['ERG'] for j in range(2026, 2033)}) for s in 'abc')
for j in range(2026, 2033):
    w(f'| {j} | {f(e0[j])} | {f(ea[j])} | {f(eb[j])} | {f(ec[j])} |')
w('\nStart: Eigenkapital Ende 2025 168,5 (HH2027_T1 S. 22) abzüglich Haushaltsreste 2025 5,7 (S. 92), Rechnung wie T10 V4. '
  'Negativ = Überschuldung (§ 98 Abs. 5 KVG LSA).\n')

w('## S4c Landeszuweisungen nach Trend (Auftragskostenpauschale, Ergänzungszuweisungen) [F/A/R]\n')
w('Vorgabe 22.12.2026: Kosten und Zuweisungen gleich behandeln. Auftragskostenpauschale (413101) und Ergänzungszuweisungen '
  '(411104–411106, Produkt 61111, TH 10) werden ab Plan 2027 nach dem Ist-Trend fortgeschrieben; die Schlüsselzuweisung '
  '(411101) bleibt beim Plan (Steuerkraft; Leuna-Vergleich im Anhang). Fallbezogene Erträge und Gebühren bleiben wie bisher. '
  'Die Konten liegen in TH 10, nicht in den Zuschussbedarfen der Fachbereiche: keine Doppelzählung.\n')
w(f'Ist: 2018 {f(ZUW_IST[2018])} (HH2020_HP S. 690), 2020 {f(ZUW_IST[2020])} (HH2022_E S. 707), 2025 {f(ZUW_IST[2025])} '
  f'(HH2027_T1 S. 765). Plan: 2027 {f(ZUW_PLAN[2027])}, 2030 {f(ZUW_PLAN[2030])} (HH2027_T1 S. 765), 2031/32 wie 2030 [A]. '
  'Das Land erhöhte in Stufen (2022, 2024); deshalb gilt der lineare Trend (fester Betrag je Jahr) wie bei den übrigen '
  'Bereichen, nicht der Prozentsatz.\n')
w('| Trend (B1-a) | Mehrertrag 2028 | Mehrertrag 2032 | Ergebnis 2032 | Eigenkapital Ende 2032 |')
w('|---|---:|---:|---:|---:|')
for _v, _d in SZ_ZUW.items():
    _e = ek_pfad({j: _d[j]['ERG'] for j in range(2026, 2033)})
    _m = ' (Basis)' if _v == A['zuweisung_trend'] else (' (bis 21.12.)' if _v == 'wie Plan' else '')
    w(f'| {_v}{_m} | {f(zuw_zusatz(2028, _v))} | {f(zuw_zusatz(2032, _v))} | {f(_d[2032]["ERG"])} | {f(_e[2032])} |')
w('')

w('## S4d Investitionen: freie Bundesmittel und Varianten [F/A/R]\n')
w('Vorgabe 22.12.2026. Zinsen, Tilgung und Abschreibungen der geplanten Investitionskredite (46,0 Mio. EUR 2027–2030, Teil V V-06) '
  'stehen im Plan und damit in B1: Zinsen 61211.551701 in TH 10 (2027 0,85, 2030 2,3; HH2027_T1 S. 767), Tilgung im Finanzplan '
  '(Z. 26, S. 122), Abschreibungen im Trend der Fachbereiche. Nach 2030 enthält das Modell keine neuen Kredite: 2031/32 wie '
  'Investitions- und Finanzierungssaldo 2030 (Kreditaufnahme 0,9, Tilgung 4,4; S. 122) [A]. Realszenario: Die freien 23,9 Mio. EUR '
  'Bundesmittel ersetzen Kredite (T31, V-06). Investitionskredite 2027–2030 sind 46,0 (S. 123–124, S. 35), 2028–2030 gleich dem '
  'negativen Investitionssaldo (Z. 23); Zeile 25 des Finanzplans (56,9) enthält zusätzlich sonstige Einzahlungen aus '
  'Finanzierungstätigkeit (2029 10,2, vermutlich Rückzahlung des Klinikum-Darlehens, Risiko E7 in Teil C) [E]. Realistisch: zusätzlich noch nicht begonnene Bauten nur mit Förderung; '
  'Best Case: keine neuen Investitionskredite (T31, V-06). Entlastung Ergebnis = Zins + Abschreibung, Kasse = Zins + Tilgung; '
  'der Kassenkreditzins rechnet mit der Kasse [M].\n')
w('| Stufe | Entlastung Ergebnis 2032 | Entlastung Kasse 2032 | B1-a 2032 | Eigenkapital Ende 2032 | Best Case B 2032 |')
w('|---|---:|---:|---:|---:|---:|')
_alt, _sz = A['investitionen'], SZ['a']
for _st in INV_STUFEN:
    A['investitionen'] = _st
    SZ['a'] = b1('a')
    _e = ek_pfad({j: SZ['a'][j]['ERG'] for j in range(2026, 2033)})
    _b = best_case(BEST[list(BEST)[1]], 0.02, 'a')
    INV_ERG[_st] = (SZ['a'][2032]['ERG'], _e[2032], _b[2032])
    _m = ' (Basis)' if _st == _alt else (' (bis 22.12.)' if _st == 'Plan' else ' [Variante]')
    w(f'| {_st}{_m} | {f(inv(2032, 0))} | {f(inv(2032, 1))} | {f(SZ["a"][2032]["ERG"])} | {f(_e[2032])} | {f(_b[2032])} |')
A['investitionen'], SZ['a'] = _alt, _sz
w('\nDie Varianten realistisch und Best Case sind Maßnahmen für die Abschlussrechnung (Teil D), nicht Teil der korrigierten '
  'Planung; sie stehen als eigene Zeile und lassen sich herausnehmen. Welche Vorhaben entfallen, ist nicht Gegenstand der '
  'Rechnung. Im Best Case müssten auch Pflichtbauten wie Schulen auf Förderung warten. Risiko Förderschule (31,1 statt 8,65 Mio. EUR): '
  'Teil C.\n')
w('**Grenze:** Investitionsbedarf nach 2030 ist nicht abgebildet; der Plan endet 2030 und das Modell schreibt 2031/32 ohne neue '
  'Vorhaben fort. Neue Kredite nach 2030 würden das Ergebnis mit Zins und Abschreibung zusätzlich belasten [E].\n')

w('## S4a Sofortmaßnahmen 2027 [R]\n')
w('Christian 17.12.2026 12:24: Für 2027 kommen nur akute Maßnahmen in Frage, Haushaltssperre und Gebührenanpassung ab Ende 2027.\n')
w('| Maßnahme 2027 | Wirkung 2027 | Basis |')
w('|---|---:|---|')
for n, v in SOFORT_2027.items():
    w(f'| {n} | {f(v, 2)} | ' + (f'Sachaufwand und freiwillige Zuschüsse außerhalb Jugend und „echter Pflicht“ Ist 2025: {f(basis_sperre)}, auf 2027 mit B1' if n.startswith('Haushalts')
                             else f'Jahreswert erste Stufe {f(gebuehren_ziel(2028),2)}, wirksam {GEB_MONATE_2027} Monat [A]') + ' |')
w(f'\nGebühren mit Bundes-/Landessätzen bleiben konstant (keine Sofortwirkung). Die Entgelte freiwilliger Einrichtungen steigen ab 2028 in Stufen (H2: Musikschulen fünf Stufen bis 2032, übrige drei bis 2030). Sperre und Gebühren zusammen verbessern 2027 um höchstens '
  f'{f(max(v for n, v in SOFORT_2027.items() if n.startswith("Haushalts")) + max(v for n, v in SOFORT_2027.items() if n.startswith("Entgelte")))} '
  f'bei einem geplanten Fehlbetrag von {f(-erg_b0(2027))}.\n')

w('## S4b Ausgleichspfad über fünf Haushalte 2028–2032 [A/R]\n')
w(f'Ziel (Christian 12:24): Ausgleich spätestens {ZIEL}. Pfad [A]: Der Fehlbetrag 2027 laut Plan ({f(-erg_b0(2027))}) sinkt in fünf gleichen '
  f'Schritten auf 0. Nötige Verbesserung = Pfad minus B1.\n')
w('| | ' + ' | '.join(str(j) for j in jahre_ab()) + ' |')
w('|---|' + '---:|' * len(jahre_ab()))
w('| Zielergebnis laut Pfad | ' + ' | '.join(f(pfad_ziel(j)) for j in jahre_ab()) + ' |')
for s_ in 'abc':
    w(f'| nötige Verbesserung gegenüber B1-{s_} | ' + ' | '.join(f(pfad_ziel(j) - SZ[s_][j]['ERG']) for j in jahre_ab()) + ' |')
ep = ek_pfad({j: (erg_b0(j) if j <= 2027 else pfad_ziel(j)) for j in range(2026, 2033)})
w('| Eigenkapital Ende Jahr auf dem Pfad | ' + ' | '.join(f(ep[j]) for j in jahre_ab()) + ' |')
w('\nAuf dem Pfad bleibt das Eigenkapital positiv (Tiefpunkt Ende ' + str(min(ep, key=ep.get)) + f': {f(min(ep.values()))}). '
  'Die aufgelaufenen Fehlbeträge sind damit nicht abgebaut (§ 100 KVG LSA verlangt den Abbau zum nächstmöglichen Zeitpunkt).\n')

w('## S5 Hebel einzeln: Wirkung gegenüber B1-a [R]\n')
w('| Hebel | ' + ' | '.join(str(j) for j in jahre_ab()) + ' | Basis |')
w('|---|' + '---:|' * len(jahre_ab()) + '---|')
basis_txt = {
    'H1': f'Zuschussbedarf Ist 2025 der 15 freiwilligen Produkte ohne Abschreibungen: {f(basis_h1_voll)}, davon ohne Personal {f(basis_h1)} (T5)',
    'H2': f'Lücke bis Zieldeckung {f(sum(v for p, v in ZIEL_LUECKE.items() if p not in PFAD_MS),2)} (KVHS 50 % der Kosten Ist 2025, × 1,035 je Jahr ab 2025) in drei Stufen bis 2030 [A]; Museen und Burg 15 % in drei Stufen bis 2030, Wirkung 2032 {f(MUS_2032,2)}, Musikschulen 40 % in fünf Stufen bis 2032 (Christian 13:19), Wirkung 2032 {f(MS_2032,2)}, beide aus TH 05 (Regelwerk B7); Gebühren mit Bundes-/Landessätzen ({f(basis_geb)}) konstant; eigene Amtsgebühren konstant (Christian 13:21)',
    'H3': f'1 Punkt auf alle Hebesätze = 1 % von {f(UMLAGEGRUNDLAGEN_2027)} Umlagegrundlagen 2027 (HH2027_ANL3 S. 3) = {f(UMLAGEGRUNDLAGEN_2027/100,2)}, wächst mit der Kreisumlage',
    'H4': f'Bedarf ohne Personal/Abschreibungen außerhalb „echter Pflicht“: {f(basis_h4)} (Ist 2025), wächst wie B1',
    'H5': f'Zuschussbedarf TH 01–09 inkl. Personal 2027: {f(Z27)}',
    'H6': f'zehn größte Zuschussprodukte, ohne „echte Pflicht“, ohne Personal/Abschreibungen: {f(basis_h6)}',
    'H7': 'eigener Ist-Anstieg 2021–2025 je Jahr, fortgeschrieben, gegen Deckel',
    'H8': f'Personal B1 (+{pz(RATE["PERS"])}/J); Preis +{pz(PREIS)}/J; Abgänge = Renten (HH2027_T1 S. 41) + {pz(A["sonstige_abgaenge"])} sonstige von {f(BES27 - BES_AUSGENOMMEN,1)} besetzten Stellen ohne Fallsteuerung; Ziel −{f(ziel_abbau,1)} Stellen',
    'H9': f'Sachaufwand und freiwillige Zuschüsse außerhalb Jugend und „echter Pflicht“: {f(basis_sperre)}',
}
seen = set()
for n, v in HEBEL.items():
    k = n[:2]
    b = basis_txt[k] if k not in seen else ''
    seen.add(k)
    w(f'| {n} | ' + ' | '.join(f(v[j]) for j in jahre_ab()) + f' | {b} |')

w('\n## S6 Lücke bis zum Ausgleich und Pakete [R]\n')
w('| | ' + ' | '.join(str(j) for j in jahre_ab()) + ' |')
w('|---|' + '---:|' * len(jahre_ab()))
for s in 'abc':
    w(f'| Ausgleichspfad: nötige Verbesserung gegenüber B1-{s} | ' + ' | '.join(f(pfad_ziel(j) - SZ[s][j]['ERG']) for j in jahre_ab()) + ' |')
for s in 'abc':
    w(f'| Fehlbetrag B1-{s} | ' + ' | '.join(f(-SZ[s][j]['ERG']) for j in jahre_ab()) + ' |')
for pn, namen in PAKETE.items():
    w(f'| {pn}: Wirkung | ' + ' | '.join(f(paket_wirkung(namen, j)) for j in jahre_ab()) + ' |')
    for s in 'abc':
        w(f'| → Ergebnis B1-{s} mit {pn.split(":")[0]} | ' + ' | '.join(
            f(SZ[s][j]['ERG'] + paket_wirkung(namen, j)) for j in jahre_ab()) + ' |')
        w(f'| → Hebesatzpunkte bis zum Pfad (B1-{s}) | ' + ' | '.join(
            f(max(0.0, pfad_ziel(j) - (SZ[s][j]['ERG'] + paket_wirkung(namen, j))) / punkt(s, j), 1) for j in jahre_ab()) + ' |')
w('\nHebesatzpunkte: so viele Punkte auf alle Hebesätze wären nötig, um im Jahr den Ausgleichspfad (S4b) zu erreichen. '
  'Paket-Wirkung für Szenario a gerechnet; die Hebel wirken in b und c fast gleich (nur H3 hängt an der Kreisumlage). '
  'Überschneidung H1 ⊂ H4 herausgerechnet; H4 ohne Personal, Personal nur über H8.\n')

w('## S6a Best-Case-Varianten unter Kostendeckel [R]\n')
w('Christian 17.12.2026 12:49. Der Zuschussbedarf der Fachbereiche (TH 01–09, inkl. Personal) wächst ab dem um Regenschirm und freiwillige Leistungen gesenkten '
  'Stand 2027 höchstens um 2 % bzw. 4 % im Jahr; Stellenabbau und Entgelte freiwilliger Einrichtungen kommen nominal hinzu (§13); Entgelte freiwilliger Einrichtungen nach Zieldeckung (Regel 13:06, S. 7 in GEBUEHREN_KOSTENDECKUNG.md). Der Deckel ersetzt die Wachstumsbremse beim Personal '
  '(Paket 1: Personalzuwachs halbiert); Personal muss sich in den Deckel einfügen.\n')
w(f'Niveau-Maßnahmen (Basis Ist 2025; Prozenthebel mit B1 auf 2027, dann mit dem Deckel; Stellen und Entgelte × 1,035^(Jahr−2025)): Regenschirm auf {f(basis_h4 - basis_h1)} (ohne freiwillige Leistungen); freiwillige Leistungen auf '
  f'{f(basis_frei_bc)} = 15 freiwillige Produkte inkl. Personal ohne Abschreibungen {f(basis_h1_voll)}, ohne bauliche Unterhaltung '
  f'der Burg Querfurt {f(BURG_UNTERHALT,2)} (Bewirtschaftung wird mitgekürzt), zuzüglich freiwilliger Einzelzuschüsse in Pflichtprodukten {f(TEILPOS_FREI,2)} (T5); Theater und '
  f'Museum Petersberg stecken in 28121, Museen in 25211/25213. Stellen wie 2022: −{f(ziel_abbau,1)} Stellen × {f(EUR_JE_STELLE*1000,1)} TEUR (Ist 2025, besetzte Stellen 30.06.2025), '
  f'gleichmäßig bis 2032 über Altersabgänge und Digitalisierung, ohne Entlassungen (Christian 13:25, Maximalziel). Entgelte: Zieldeckung KVHS 50 %, Musikschulen 40 % (Best Case 50 %, Wirkung nach TH 05), Museen und Burg 15 % (Wirkung nach TH 05), Musikschulen in fünf Stufen bis 2032, übrige in drei bis 2030, 2032 voll '
  f'{f(gebuehren_ziel(2032, best=True),2)} (Musikschulen im Best Case 50 %; anteilig gekürzt, soweit die freiwilligen Leistungen sinken); Gebühren mit Bundes-/Landessätzen konstant.\n')
w('| Variante | Deckel | Szenario | ' + ' | '.join(str(j) for j in jahre_ab()) + ' | Eigenkapital Ende 2032 | Hebesatzpunkte bis Pfad 2032 |')
w('|---|---|---|' + '---:|' * (len(jahre_ab()) + 2))
w('| Ausgleichspfad | | | ' + ' | '.join(f(pfad_ziel(j)) for j in jahre_ab()) + ' | | |')
for vn, v in list(BEST.items()) + [('nur Deckel (Vergleich)', {'regenschirm': 0, 'frei': 0, 'gebuehr': False, 'stellen2022': False})]:
    for d in (0.02, 0.04):
        for s_ in 'abc':
            e = best_case(v, d, s_)
            ek = ek_pfad({j: (erg_b0(j) if j <= 2027 else e[j]) for j in range(2026, 2033)})
            w(f'| {vn} | {int(d*100)} % | {s_} | ' + ' | '.join(f(e[j]) for j in jahre_ab()) + f' | {f(ek[2032])} | '
              f'{f(max(0.0, pfad_ziel(2032) - e[2032]) / punkt(s_, 2032), 1)} |')
w('\nEigenkapital ohne Sofortmaßnahmen 2027. Gebühren mit Bundes-/Landessätzen (Kfz, Aufenthalt, Bauaufsicht u. a.) bleiben konstant; eigene '
  'Amtsgebühren des Kreises sind bis zur Zielvereinbarung nicht eingerechnet. Entgelte freiwilliger Einrichtungen ohne Nachfragerückgang gerechnet [A].\n')

w('## S7 Notwendige Dämpfung: höchstes Wachstum des Zuschussbedarfs TH 01–09 (inkl. Personal) ab 2027 [R]\n')
w('| Ausgleich im Jahr | B1-a | B1-b | B1-c | zulässiger Zuschussbedarf (B1-a) | Zuschussbedarf B1-a ohne Maßnahmen | zum Vergleich Ist 2020–2025 | Inflationsziel |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
zg = cagr(-sum(TH[(2020, t, 18)] for t in TH_FACH), -sum(TH[(2025, t, 18)] for t in TH_FACH), 5)
for j in jahre_ab():
    zul = Z27 * (1 + deckel_noetig('a', j)) ** (j - 2027)
    w(f'| {j} | {pz(deckel_noetig("a", j))} | {pz(deckel_noetig("b", j))} | {pz(deckel_noetig("c", j))} | {f(zul)} | {f(zuschuss_fach("a", j))} | +{pz(zg)} | +{pz(A["deckel_inflation"])} |')
w(f'\nLesart: „Ausgleich 2029 in B1-a verlangt, dass der Zuschussbedarf der Fachbereiche von 2027 bis 2029 je Jahr um höchstens x % wächst“ '
  f'(negativ = er muss sinken). Zuschussbedarf TH 01–09 2027: {f(Z27)}; Deckungsmittel TH 10 laut Szenario.\n')

w('## S8 Teilhaushalte: Zuschussbedarf (Ist und Plan) [F/R]\n')
w('| TH | Ist 2020 | Ist 2025 | Plan 2027 | Plan 2030 | Ist-Wachstum je Jahr | Anteil 2027 | Wirkung Deckel +2 %/J 2029 [R] |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
h5 = HEBEL['H5 Zuschussbedarf TH 01–09 höchstens +2 %/J'][2029]
for t in TH_FACH:
    z0, z5, z7, z30 = (-TH[(j, t, 18)] for j in (2020, 2025, 2027, 2030))
    w(f'| {t} | {f(z0)} | {f(z5)} | {f(z7)} | {f(z30)} | {pz(cagr(z0, z5, 5))} | {pz(z7/Z27)} | {f(h5*z7/Z27)} |')
w('\nTH 05 und TH 02: Personal wurde zwischen Teilhaushalten umgesetzt (Kultur 2020 1,3 → 2025 5,5); Wachstum je TH daher nur Hinweis. '
  'Wirkung je TH = Anteil am Gesamtdeckel [R], keine Einzelplanung.\n')

w('## S9 Zehn Produkte mit dem höchsten Zuschussbedarf Ist 2025 (H6) [F/E]\n')
w('| Produkt | TH | Zuschussbedarf Ist 2025 | davon Personal | ohne Personal/AfA | Einstufung T19 | Beleg |')
w('|---|---|---:|---:|---:|---|---|')
for p in top_zus:
    w(f'| {p} {T5[p]["produkt_bez"][:45]} | {T5[p]["teilhaushalt"]} | {f(-p25(p,25))} | {f(p25(p,10))} | '
      f'{f(gestaltbar_netto(p))} | {"echte Pflicht" if p in ECHTE_PFLICHT else "Aufgabenkritik"} | HH2027_T1 S. {PROD_SEITE.get(p)} |')

w('\n## S10 Zehn Produkte mit dem stärksten Anstieg 2021–2025 (H7) [F/R/E]\n')
w('| Produkt | TH | Ist 2021 | Ist 2025 | Anstieg je Jahr | Plan 2027 | Einstufung T19 | Beleg 2021 / 2025 |')
w('|---|---|---:|---:|---:|---:|---|---|')
for p in top_anst:
    w(f'| {p} {T5[p]["produkt_bez"][:45]} | {T5[p]["teilhaushalt"]} | {f(-IST21[p][0])} | {f(-IST25[p])} | {f(anstieg[p]/4,2)} | '
      f'{f(-p_wert(p,25))} | {"echte Pflicht" if p in ECHTE_PFLICHT else "Aufgabenkritik"} | HH2023_HP S. {IST21[p][1]} / HH2027_T1 S. {PROD_SEITE.get(p)} |')

w('\n## S11 Kreisumlage: Belastung je Gemeinde für 1 Hebesatzpunkt (2027er Verhältnisse) [R]\n')
w('| Gemeinde | Kreisumlage 2027 | +1 Punkt | Anteil |')
w('|---|---:|---:|---:|')
ges27 = sum(KU_GEMEINDE_2027.values())
for g, v in sorted(KU_GEMEINDE_2027.items(), key=lambda x: -x[1]):
    w(f'| {g} | {f(v)} | {f(v/ges27*UMLAGEGRUNDLAGEN_2027/100,2)} | {pz(v/ges27)} |')
w('\nNäherung: Verteilung nach Anteil an der Kreisumlage 2027 (HH2027_ANL3 S. 3). Genau hängt sie an den Umlagegrundlagen je Gemeinde. '
  'Ein höherer Hebesatz ändert die Schlüsselzuweisung des Kreises nicht (sie hängt an der Umlagekraft, nicht am Satz).\n')

w('## S12 „Echte Pflicht“ nach Christians Definition (Einstufung T19) [E]\n')
w(f'Nur Leistungen, die 1:1 in EUR festgeschrieben oder durchgereicht werden. Bedarf ohne Personal/Abschreibungen 2027 zusammen {f(basis_pflicht)}; '
  f'alles andere ({f(basis_h4)}) ist Gegenstand der Aufgabenkritik.\n')
w('| Produkt | Bedarf ohne Personal/AfA 2027 | Begründung |')
w('|---|---:|---|')
for p, txt in sorted(ECHTE_PFLICHT.items(), key=lambda x: -gestaltbar_netto(x[0])):
    if p in PROD:
        w(f'| {p} {T5[p]["produkt_bez"][:40]} | {f(gestaltbar_netto(p))} | {txt} |')

w('\n## S13 Annahmen [A]\n')
w('| Annahme | Wert |')
w('|---|---|')
for k, v in A.items():
    w(f'| {k} | {v if not isinstance(v, float) else f(v, 4)} |')

with open(os.path.join(OUT, 'TABELLEN.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')

# CSV: Blöcke mit Belegen, Ergebnisse je Szenario, Hebel
with open(os.path.join(OUT, 't19_bloecke.csv'), 'w', encoding='utf-8', newline='') as fh:
    cw = csv.writer(fh, delimiter=';')
    cw.writerow(['jahr', 'teilhaushalt', 'zeile', 'betrag_mio', 'beleg', 'kennzeichnung'])
    for (j, t, z), v in sorted(TH.items()):
        cw.writerow([j, t, z, round(v, 4), BELEG[(j, t, z)], 'F'])
with open(os.path.join(OUT, 't19_szenarien.csv'), 'w', encoding='utf-8', newline='') as fh:
    cw = csv.writer(fh, delimiter=';')
    cw.writerow(['szenario', 'jahr', 'personal', 'jugend_ohne_personal', 'soziales_ohne_personal', 'uebrige_ohne_personal',
                 'deckungsmittel_th10', 'kreisumlage', 'zins_kassenkredit', 'ergebnis', 'kennzeichnung'])
    for j in range(2026, 2033):
        d = B0[j]
        cw.writerow(['B0', j, *(round(d[k], 3) for k in ('PERS', 'NS07', 'NS06', 'NSR', 'Z10X')), round(KU_PLAN[j], 3), 0,
                     round(erg_b0(j), 3), 'F' if j <= 2030 else 'A'])
    for s in 'abc':
        for j in range(2026, 2033):
            d = SZ[s][j]
            cw.writerow([f'B1-{s}', j, *(round(d[k], 3) for k in ('PERS', 'NS07', 'NS06', 'NSR', 'Z10X', 'KU', 'ZINS', 'ERG')),
                         'F' if j < START else 'R'])
with open(os.path.join(OUT, 't19_hebel.csv'), 'w', encoding='utf-8', newline='') as fh:
    cw = csv.writer(fh, delimiter=';')
    cw.writerow(['hebel', *jahre_ab()])
    for n, v in HEBEL.items():
        cw.writerow([n, *(round(v[j], 3) for j in jahre_ab())])

print('Raten:', {k: round(v * 100, 2) for k, v in RATE.items()}, 'NSR linear', round(LIN_NSR, 2), 'Preis', round(PREIS * 100, 2))
for s in 'abc':
    print(s, {j: round(SZ[s][j]['ERG'], 1) for j in JAHRE})
print('B0', {j: round(erg_b0(j), 1) for j in range(2026, 2033)})
print('Basen: H1', round(basis_h1, 2), 'H4', round(basis_h4, 2), 'Pflicht', round(basis_pflicht, 2), 'Geb', round(basis_geb, 2),
      round(basis_entgelt_frei, 2), 'Sperre', round(basis_sperre, 2), 'Z27', round(Z27, 1))


# ---------------------------------------------------------------------------
# 6 Grafiken (SVG, Stil wie analysen/hauptbefunde)
# ---------------------------------------------------------------------------
def svg_linien():
    W, H, Lr, R, O, U = 800, 380, 56, 215, 58, 40
    jahre = list(range(2026, 2033))
    p2 = list(PAKETE)[1]
    reihen = [
        ('Plan (B0)', '#9c9c9c', '6 4', {j: erg_b0(j) for j in jahre}),
        ('korrigiert, a', '#d63c3c', '', {j: SZ['a'][j]['ERG'] for j in jahre}),
        ('korrigiert, c', '#8b1a1a', '', {j: SZ['c'][j]['ERG'] for j in jahre}),
        ('a + Paket 2', '#257de0', '', {j: SZ['a'][j]['ERG'] + (paket_wirkung(PAKETE[p2], j) if j >= START else 0) for j in jahre}),
        ('Best Case B, Deckel 2 %', '#7b4fd6', '', {j: (best_case(list(BEST.values())[1], 0.02, 'a')[j] if j >= START else erg_b0(j)) for j in jahre}),
        ('Ausgleichspfad', '#00b894', '6 4', {j: pfad_ziel(j) if j >= 2027 else erg_b0(j) for j in jahre}),
    ]
    vmin, vmax = -140, 10
    x = lambda j: Lr + (j - jahre[0]) * (W - Lr - R) / (len(jahre) - 1)
    y = lambda v: O + (vmax - v) * (H - O - U) / (vmax - vmin)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<text x="16" y="22" font-size="15" font-weight="600" fill="#191919">Jahresergebnis 2026–2032: Plan, korrigiert, Ausgleichspfad, Paket 2, Best Case (Mio. EUR)</text>',
         '<text x="16" y="40" fill="#666666">Korrigiert = Ist-Wachstum 2020–2025, Kreisumlage mit Leuna-Zahlen; 2031/32 fortgeschrieben. T19 S3, S4b, S6</text>']
    for v in range(-140, 11, 20):
        s.append(f'<line x1="{Lr}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{"#9c9c9c" if v == 0 else "#e6e6e6"}" stroke-width="1"/>')
        s.append(f'<text x="{Lr-8}" y="{y(v)+4:.1f}" text-anchor="end" fill="#666666">{v}</text>')
    for j in jahre:
        s.append(f'<text x="{x(j):.1f}" y="{H-U+18}" text-anchor="middle" fill="#666666">{j}</text>')
    for name, col, dash, d in reihen:
        pts = ' '.join(f'{x(j):.1f},{y(d[j]):.1f}' for j in jahre)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
        s.append(f'<text x="{x(jahre[-1])+8:.1f}" y="{y(d[jahre[-1]])+4:.1f}" fill="{col}">{name}: {f(d[jahre[-1]])}</text>')
    s.append('</svg>')
    return '\n'.join(s)


def svg_hebel():
    j = ZIEL
    auswahl = ['H1 freiwillige Leistungen −100 %', H2_NAME, 'H9 Haushaltssperre 5 %, Wirkung 100 % (einmalig je Jahr)',
               'H8-1 Personal: Zuwachs halbiert', 'H8-3 Personal: Stellen auf 2022 bis 2032 (Abgänge, Digitalisierung)',
               'H8-2 Personal: nominal konstant (Stand 2027)', 'H7 Top-10-Anstiegsprodukte eingefroren',
               'H6 Top-10-Zuschussprodukte −10 %', 'H4 Regenschirm −10 %', 'H3 Kreisumlage +5 Punkte',
               'H5 Zuschussbedarf TH 01–09 höchstens +2 %/J']
    luecke = pfad_ziel(j) - SZ['a'][j]['ERG']
    W, Lr, R, O, zh = 760, 375, 50, 58, 24
    H = O + zh * (len(auswahl) + 1) + 30
    vmax = 130
    x = lambda v: Lr + v * (W - Lr - R) / vmax
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Arial" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="16" y="22" font-size="15" font-weight="600" fill="#191919">Was einzelne Hebel {j} bringen – gegen eine Lücke von {f(luecke)} Mio. EUR</text>',
         '<text x="16" y="40" fill="#666666">Korrigierte Planung, Szenario a. Hebel nicht addierbar (Überschneidungen), s. Pakete in S6</text>']
    for i, n in enumerate(auswahl):
        v = HEBEL[n][j]
        yy = O + i * zh
        s.append(f'<text x="{Lr-8}" y="{yy+15}" text-anchor="end" fill="#191919">{n.replace(" (einmalig je Jahr)", "")}</text>')
        s.append(f'<rect x="{Lr}" y="{yy+3}" width="{x(v)-Lr:.1f}" height="{zh-8}" fill="#257de0" rx="3"/>')
        s.append(f'<text x="{x(v)+6:.1f}" y="{yy+15}" fill="#666666">{f(v)}</text>')
    s.append(f'<line x1="{x(luecke):.1f}" x2="{x(luecke):.1f}" y1="{O-4}" y2="{O+zh*len(auswahl)}" stroke="#d63c3c" stroke-width="2" stroke-dasharray="5 3"/>')
    s.append(f'<text x="{x(luecke)-4:.1f}" y="{O+zh*len(auswahl)+16}" text-anchor="end" fill="#d63c3c">Lücke {j}: {f(luecke)}</text>')
    s.append('</svg>')
    return '\n'.join(s)


with open(os.path.join(OUT, 't19_ergebnis.svg'), 'w', encoding='utf-8') as fh:
    fh.write(svg_linien())
with open(os.path.join(OUT, f't19_hebel_{ZIEL}.svg'), 'w', encoding='utf-8') as fh:
    fh.write(svg_hebel())


# ---------------------------------------------------------------------------
# 7 Gebühren und Entgelte: Kostendeckungsgrad und Gebührenregel (Christian 17.12.2026 12:56 und 13:06)
# ---------------------------------------------------------------------------
# Klasse: A = Abfall (außen vor), B = Sätze von Bund/Land festgelegt -> konstant, K = Kreis hat Einfluss -> individuelles Ziel
# zu vereinbaren (im Modell konstant), F = freiwillig -> Zieldeckung. Grundlage: Auftragsgrundlage/Rechtsbindungsgrad auf der Produktseite
# (HH2027_T1) [F]; Zuordnung zum Gebührenrecht [E]; Volltexte des Landesrechts aus der Cloud nicht abrufbar (nicht geprüft).
GEB_KLASSE = {
    '53710': ('A', 'Kreis: Abfallgebührensatzung (KAG LSA, kostendeckend)', 'Abfallgebührensatzung'),
    '52111': ('B', 'Land: Baugebührenverordnung LSA [E, im HH-Text nicht genannt]', 'übertragener Wirkungskreis 100 %'),
    '12261': ('B', 'Bund: GebOSt', 'übertragener Wirkungskreis 100 %'),
    '12251': ('B', 'Bund: GebOSt [E]', 'übertragener Wirkungskreis 95 %'),
    '12212': ('B', 'Bund: Waffenkostenverordnung; Jagd/Fischerei Land (AllGO LSA) [E]', 'übertragener Wirkungskreis 100 %, Waffenkostenverordnung genannt'),
    '12281': ('B', 'Bund: Aufenthaltsverordnung', 'übertragener Wirkungskreis 100 %, Aufenthaltsverordnung genannt'),
    '12272': ('B', 'Bund: Staatsangehörigkeitsgebührenverordnung', 'übertragener Wirkungskreis 100 %, StAGebV genannt'),
    '55211': ('B', 'Land: AllGO LSA [E]', 'übertragener Wirkungskreis 100 %'),
    '56141': ('B', 'Land: AllGO LSA [E]', 'übertragener Wirkungskreis 100 %'),
    '41441': ('B', 'Land: AllGO LSA [E]', 'übertragener Wirkungskreis 97 %'),
    '12231': ('B', 'EU 2017/625 + Land: AllGO LSA [E]', 'übertragener Wirkungskreis 100 %'),
    '12241': ('B', 'EU 2017/625 + Land: AllGO LSA [E]', 'Rechtsbindungsgrad nicht angegeben'),
    '52311': ('B', 'Land: AllGO LSA [E]', 'übertragener Wirkungskreis 100 %'),
    '56151': ('B', 'Land: AllGO LSA [E]', 'übertragener Wirkungskreis 100 %'),
    '12232': ('K', 'Kreis: eigene „Gebührenfestsetzung“ Schlachttier-/Fleischuntersuchung (seit 1.7.2019), Rahmen EU 2017/625',
              'übertragener Wirkungskreis 100 %, Gebührenfestsetzung des Landkreises genannt'),
    '55411': ('K', 'Kreis: „Gebührenordnung des Landkreises“ neben AllGO LSA', 'übertragener Wirkungskreis 95 %, Gebührenordnung des Landkreises genannt'),
}
GEB_ZEILEN = []
for p in fach:
    fr = T5[p]['kennzeichnung'] == 'freiwillig'
    if p in NICHT_GEBUEHR:
        continue
    e = einnahme27(p) if fr else p25(p, 4)
    if e < 0.02:
        continue
    kl = ('F', 'Kreis: Entgeltordnung/Satzung', 'freiwillige Aufgabe') if fr else GEB_KLASSE.get(p, ('?', 'offen', ''))
    GEB_ZEILEN.append((p, kl, KOSTEN25[p], p25(p, 16), e))
GEB_ZEILEN.sort(key=lambda r: ('AFKB?'.index(r[1][0]), -r[4]))
KL_TXT = {'A': 'außen vor (Gebührenhaushalt)', 'B': 'konstant', 'K': 'konstant (Ziel außerhalb des Modells)', 'F': 'Zieldeckung', '?': 'offen'}

G = []
g = G.append
g('# T19 – Gebühren und Entgelte 2027: Kostendeckung und Gebührenregel\n')
g('> Erzeugt von `erzeuge_t19.py`. Plan 2027 (HH2027_T1, Teilergebnisplan und Produktseite je Produkt). Mio. EUR. '
  'Kosten = ordentliche Aufwendungen (Zeile 17, mit Abschreibungen) + Aufwendungen aus internen Leistungen (Zeile 24). '
  'Gebühren = öffentlich-rechtliche Leistungsentgelte (Zeile 4); bei freiwilligen Einrichtungen zusätzlich Zeile 5 (privatrechtliche Entgelte '
  'und Kostenerstattungen, z. B. KVHS 0,33 Kostenerstattung des Bundes, Konto 448005, S. 466). Erfasst sind alle Produkte der TH 01–09 mit mindestens 20 TEUR.\n')
g('## Kernaussage\n')
fz = [r for r in GEB_ZEILEN if r[1][0] == 'F']
bz = [r for r in GEB_ZEILEN if r[1][0] == 'B']
kz = [r for r in GEB_ZEILEN if r[1][0] == 'K']
g(f'Fast alle Gebühren der Pflichtaufgaben entstehen im übertragenen Wirkungskreis. Ihre Sätze legen Bund oder Land fest; sie bleiben im Modell konstant '
  f'({len(bz)} Produkte, {f(sum(r[4] for r in bz),2)} Mio. EUR). Eigenen Einfluss hat der Kreis bei {len(kz)} Pflichtprodukten mit eigener Gebührenregelung '
  f'({f(sum(r[4] for r in kz),2)}) und bei den freiwilligen Einrichtungen ({f(sum(r[4] for r in fz),2)}). '
  f'Die Zielregel (KVHS 50 %, Musikschulen 40 % realistisch / 50 % Best Case, Museen 15 %) bringt 2032 {f(gebuehren_ziel(2032),2)} bzw. {f(gebuehren_ziel(2032, best=True),2)} Mio. EUR (Preisstand 2032; Musikschulen, Museen und Burg nach TH 05) [R]. '
  f'Das ist weniger als ein Hebesatzpunkt Kreisumlage ({f(UMLAGEGRUNDLAGEN_2027/100,2)}).\n')
g('## 1 Abfallwirtschaft: warum „Kosten übrig bleiben“\n')
g('Es bleiben keine Kosten übrig. Das Produkt 53710 schließt 2027 mit einem Ergebnis von rund 0 ab (HH2027_T1 S. 738). Die 87 % in der ersten '
  'Übersicht zählten nur die Abfallgebühren (Konten 432100/432101, 16,0 Mio. EUR). Den Rest decken Erlöse aus der Papiervermarktung (Konto 442101, 0,78), '
  'sonstige Entgelte (446110, 0,50) und die Auflösung des Sonderpostens für Gebührenausgleich (453300, 0,93), also die Rückgabe früherer '
  'Überdeckungen an die Gebührenzahler nach KAG LSA (HH2027_T1 S. 736–738) [F]. Die Abfallwirtschaft bleibt deshalb außerhalb der Szenarien.\n')
g('## 2 Übersicht je Produkt\n')
g('| Produkt | Klasse | Kosten Ist 2025 | darin Abschreibungen | Gebühren/Entgelte Ist 2025 | Kostendeckung | Ziel realistisch | Mehrertrag realistisch [R] | Ziel Best Case | Mehrertrag Best Case [R] | Wer legt die Sätze fest | Grundlage laut Produktseite | Beleg |')
g('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|')
for p, kl, k, afa, e in GEB_ZEILEN:
    ziel, zb = ZIEL_DECKUNG.get(p), ZIEL_DECKUNG_BEST.get(p)
    g(f'| {p} {T5[p]["produkt_bez"][:38]} | {kl[0]} {KL_TXT[kl[0]]} | {f(k,2)} | {f(afa,2)} | {f(e,2)} | {pz(e/k)} | '
      f'{pz(ziel) if ziel else ("offen" if kl[0] == "K" else "–")} | {(f(PFAD_MS[p][0][2032],2) + "²") if p in PFAD_MS else (f(ZIEL_LUECKE[p],2) if ziel else "–")} | '
      f'{pz(zb) if zb else "–"} | {(f(PFAD_MS[p][1][2032],2) + "²") if p in PFAD_MS else (f(ZIEL_LUECKE_BEST[p],2) if zb else "–")} | {kl[1]} | {kl[2]} | HH2027_T1 S. {PROD_SEITE.get(p)} |')
for kn in 'FBK':
    rr = [r for r in GEB_ZEILEN if r[1][0] == kn]
    g(f'| Summe Klasse {kn} | | {f(sum(r[2] for r in rr),2)} | | {f(sum(r[4] for r in rr),2)} | {pz(sum(r[4] for r in rr)/sum(r[2] for r in rr))} | | '
      f'{f(sum(ZIEL_LUECKE.get(r[0],0) for r in rr if r[0] not in PFAD_MS),2) + " + " + f(MS_2032,2) + "²" if kn == "F" else "–"} | | '
      f'{f(sum(ZIEL_LUECKE_BEST.get(r[0],0) for r in rr if r[0] not in PFAD_MS),2) + " + " + f(MS_2032_BEST,2) + "²" if kn == "F" else "–"} | | | |')
g('\nKlassen: A Abfall (außen vor), F freiwillig (Zieldeckung, Christian 13:06 Punkte 5 und 6), B Pflicht mit Sätzen von Bund oder Land '
  '(konstant, Punkt 2), K Pflicht mit eigener Gebührenregelung des Kreises (individuelles Ziel, Punkt 7). '
  '² Musikschulen, Museen und Burg: Entgeltwirkung 2032 (Preisstand 2032) aus der Einzelanalyse TH 05 (gesamtanalyse/D_einzelanalysen/TH05/daten/D05-<Produkt>.json, Regelwerk B7); KVHS Jahreswert Basis Ist 2025.\n')
g('## 3 Wie das Modell rechnet [A]\n')
g(f'- Klasse F: Entgelte steigen bis zur Zieldeckung, Musikschulen in fünf gleichen Stufen 2028–2032 (Christian 13:19), KVHS, Museen und Burg in drei Stufen 2028–2030 [A], Basis Ist 2025 × 1,035 je Jahr (§13), ohne Nachfragerückgang. Musikschulen realistisch 40 %, im Best Case 50 % (Christian 21.12.2026); die Wirkung je Jahr für Musikschulen, Museen und Burg übernimmt das Modell aus TH 05 (Regelwerk B7). Die erste Stufe kann ab 1.12.2027 '
  f'wirken (Sofortmaßnahme, {f(gebuehren_ziel(2028)/12,2)}). Voll wirksam: {f(sum(ZIEL_LUECKE.values()),2)}, davon Musikschulen '
  f'{f(MS_2032,2)} 2032 (Best Case {f(MS_2032_BEST,2)}; TH 05), KVHS {f(ZIEL_LUECKE["27111"],2)}, Museen und Burg '
  f'{f(MUS_2032,2)} 2032 (TH 05).')
g('- Klasse B: konstant. Kein Mehrertrag im Modell.')
g('- Klasse K: im Modell ebenfalls konstant (Christian 17.12.2026 13:21); individuelle Ziele bleiben eine Aufgabe außerhalb des Modells.')
g(f'- Klasse K, zur Größenordnung: Schlachttier- und Fleischuntersuchung deckt schon {pz(p25("12232",4)/KOSTEN25["12232"])}; beim Naturschutz würde 50 % rund '
  f'{f(max(0, 0.5*KOSTEN25["55411"]-p25("55411",4)),2)} bringen (nur zur Größenordnung, nicht eingerechnet).')
g('- Burg Querfurt: Ziel 15 %, bestätigt von Christian (17.12.2026 13:21).\n')
g('## 4 Grenzen und offene Fragen\n')
g('- Wer die Sätze festlegt, ergibt sich aus der Auftragsgrundlage der Produktseiten und dem Bundesrecht. Die Allgemeine Gebührenordnung LSA gilt nach '
  'ihrem § 1 für Amtshandlungen im übertragenen Wirkungskreis; der Volltext war aus der Cloud nicht abrufbar (landesrecht.sachsen-anhalt.de gesperrt) [E].')
g('- Gebührenordnungen setzen oft Rahmengebühren; innerhalb des Rahmens bemisst die Behörde den Einzelfall. Ob und wo das in der AllGO LSA gilt, '
  'ist nicht geprüft. Wie weit der Kreis Rahmen ausschöpft, ist eine Frage an die Kämmerei und ein möglicher weiterer Einfluss (Klasse K).')
g('- Der Kreis hat eine Verwaltungskostensatzung für den eigenen Wirkungskreis (genannt in HH2027_T1 S. 284). Welche Tarifstellen sie hat und was sie '
  'einbringt, steht nicht im Haushalt. Online war sie nicht auffindbar.')
g('- Land- und Forstwirtschaft (55511) nennt ebenfalls die Gebührenordnung des Landkreises, hat aber nur 2,5 TEUR Gebühren (HH2027_T1 S. 752).')
g('- Die „Stabsstelle Soziale Steuerung“ (35172) ist nicht aufgeführt: ihre 0,24 in Zeile 5 sind eine Kostenerstattung des Landes (Konto 448106, S. 615), kein Entgelt.')
g('- Kostendeckung je Produkt, nicht je Gebührentatbestand. Ein Produkt enthält auch Aufgaben ohne Gebühr (Aufsicht, Beratung).\n')
with open(os.path.join(OUT, 'GEBUEHREN_KOSTENDECKUNG.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(G) + '\n')
