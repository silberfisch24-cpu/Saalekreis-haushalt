"""T19 – Abschlussrechnung Teil D nach Regel B0 (DOKUPRAXIS, #407; gültige Fassung #459, 23.12.2026).

Zuschussbedarf TH 01–09 je Jahr 2028–2032 (ohne Personal je Produkt, Personal als Querschnitt):
- Hauptrechnung = Blocksumme wie Realszenario B1-a (Niveau Plan 2027, dann Blocktrend: TH 06/07 Jahresrate, übrige linear)
  − belegte Posten der Kapitel (abweichung_trend.posten, nur art massnahme/entwicklung) − belegte Einmaleffekte (Sprung,
  nach Plan-2027-Anteil im Block verteilt). Keine Untergrenze.
- Übernahme: Kultur und freiwillige Leistungen = Blocktrend − Wirkung aus wirkung.json „hebel“.
- Personal: Personalaufwand B1-a − Netto-Stopp T25 (personal_t25.json).
- Darstellung je Bereich: eigener Gruppentrend der Kapitel, Rest je Block als Zeile, Prüfstein; Spanne und Empfindlichkeit.

Fälle: realistisch / Best Case, je ohne und mit gestufter Kreisumlage. Ausgabe: out/ABSCHLUSS_D_VORLAEUFIG.md,
out/t19_abschluss_d.json, Kurzfassung out/GESPRAECH_ABSCHLUSS_D.md.

Aufruf: python3 -I analysen/szenarien/erzeuge_t19_abschluss_d.py
"""
import contextlib
import csv
import io
import json
import os
import runpy
import sqlite3
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'analysen', 'szenarien', 'out')
GD = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen', 'grundlage', 'daten')
J = list(range(2028, 2033))

PARAMETER = {
    'ku_gestuft': {2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10},
    'ku_stufen': [4, 4, 7, 7, 10],           # Punkte im 1.–5. Jahr ab Beginn (Tabelle nach Beginnjahr)
    'zielpfad': 0.035,                       # Steuerungsseite: höchstens 3,5 % je Jahr
    'daempfung': (0.025, 0.020),             # Tabelle 1.2 neu (Rückmeldung zu Teil 1–6, 30.12.2026): 2,5 % gedämpft, 2,0 % für EK nie negativ
    # Landeszuweisungen nach Trend (Entscheidung 24.12.2026: bleibt): Auftragskostenpauschale 413101 und Ergänzungszuweisungen
    # 411104–411106, Produkt 61111, Ist je Jahr aus der Jahres-DB (Spalte Ergebnis); Belege in der DB (dokument_id, seite)
    'zuw_konten': ('413101', '411104', '411105', '411106'),
    'zuw_ist_db': {2020: 'haushalt_2022', 2021: 'haushalt_2023', 2022: 'haushalt_2024', 2023: 'haushalt_2025',
                   2024: 'haushalt_2026', 2025: 'haushalt'},
    'zuw_spruenge': (2022, 2024),
    'raten': (0.026, 0.035),                 # Vergleichsraten ab Plan 2027 (Ausgleichsrate B, Zielpfad)
    # Festlegung Koordinator 23.12. 15:37: steigende Gebühren im Zuschusstrend bleiben in der Hauptrechnung, nur ungünstige Spanne (2032)
    'gebuehren_spanne': [('Ordnung, Zulassungsgebühren (Gegenrechnung je Konto, #453)', 0.35, ''),
                         ('Bau und Umwelt, Bauaufsicht (aus 0,22 über Finanzplanung 2030, #456)', 0.25, 'Schätzung')],
    # Spanne aus der tiefen QA (P 23.12., /mnt/project-files/p/QA_BEFUNDE_P_2026-12-23.md): Wirkung Ergebnis 2032 von … bis (+ besser)
    # Spanne aus der tiefen Prüfung (gemeinsame Befundliste 23.12.): Wirkung Ergebnis 2032 von … bis (+ besser), Vermerk
    'spanne_qa': [('Rückfluss der Kreisumlage über das FAG bei KU über Plan', -2.8, -2.1, ''),
                  ('Klinikum: eigener Abschnitt nicht enthalten, belegt ist der Rest Investitionszuschuss 2,5', -1.5, 0.0, ''),
                  ('ÖPNV-Einmaleffekte auf beide Teilhaushalte verteilt', -0.9, -0.9, 'c'),
                  ('Stufen im Trend der Landeszuweisungen gleich behandelt (Grundsatzfrage an den Auftraggeber)', -18.0, 0.0, ''),
                  ('Personal-Stopp mit Stellenmenge 0,95 %/J (Stand 30.06. des Vorjahres): 13,0 statt 14,4', -1.4, -1.4, 'd'),
                  ('Personal-Stopp zusätzlich mit Preis 4,92 %/J: 10,3 statt 14,4', -4.1, -4.1, 'd'),
                  ('Planvorsicht: Ist 2020–2025 besser als Plan', 5.7, 11.0, 'b')],
    # Korrekturen aus der tiefen QA (gemeinsame Liste P/P2/Q, /mnt/project-files/p/QA_GESAMTLISTE_2026-12-23.md; Koordinator 17:06/17:10):
    # nur in dieser Abschlussrechnung, erzeuge_t19.py und Teil 1–6 bleiben unverändert (Vorschlag an Christian)
    'qa_korrektur': {
        'K1_uvg': True,              # Modellersetzung Rückgriff UVG 34111 entfällt, es zählt nur der Kapitelposten (D07-UEJ +0,5432)
        'K2_umbuchung_ist2020': 0.828,   # Ist 2020 Landeszuweisungen + (12241 0,1097, 36371 0,2342, 56141 0,0594, 56151 0,3389,
                                          # 55411 0,086; Konto 448103 „2. FRG“, HH2022 S. 28, HH2023 S. 24), seit 2022 in der AKP
        'K4_haushaltsreste_kk': True,    # Haushaltsreste 2025 (5,6574, HH2027_T1 S. 92) auch in Kassenkredit und Zins
    },
    # K3: Einmaleffekte, die kein Kapitel führt (gleicher Belegmaßstab für günstige und ungünstige Effekte)
    'einmal_zusatz': {'31161': [{'jahr': 2020, 'mio': 0.484, 'typ': 'einmalig', 'belegstaerke': 'Kontozeile',
                                 'beleg': 'HH2022_HP S. 48–49 (Grundsicherung, 100 % Bundeserstattung; 2019, 2021–2025 je < 0,1)',
                                 'text': 'Grundsicherung im Alter: ungedeckter Betrag nur im Ist 2020'}]},
    # K9 Belegstärke (Ist, Kontozeile, Planwert, Schätzung); Kapitel können sie mit „belegstaerke“ setzen.
    # Ohne Angabe: schwache Belege nach QA (P2 5–7), sonst Kontozeile, wenn ein Konto genannt ist, sonst Ist.
    'belegstaerke_schwach': {'54711': 'Planwert', '31111': 'Schätzung', '31141': 'Schätzung', ('24321', 'Heizung und Strom'): 'Schätzung'},
    # Spanne „Stufen streng“ (Q B4): Preis- und Unterhaltsschritte, die nur in der ungünstigen Lesart im Trend bleiben
    'stufen_preis': [('24321', 'Laufende Unterhaltung'), ('24321', 'Heizung und Strom')],   # Produkt + Textanfang; jeder Eintrag muss genau einen Effekt treffen
    # Feste Rahmen für Einzelmaßnahmen am Bau (Vorgabe des Kreises, Posten massnahme im Kapitel; Schulen #465, Verwaltungsgebäude #469):
    # der Bausprung geht im Rahmen auf und bleibt deshalb auch in „Stufen streng“ und beim Substanzerhalt bereinigt;
    # Gegenrisiko „Rahmen nicht gehalten“: Gegenprobe des Kapitels (gegenprobe_unguenstig), sonst Posten voll zurück (Trend)
    'rahmen_bau': [
        {'name': 'Schulen', 'posten': ('24321', 'Fester Rahmen für Einzelmaßnahmen am Bau'), 'stufe': ('24321', 'Einzelmaßnahmen am Bau'),
         'datei': 'TH04/daten/D04-SCHULEN.json',
         'gegenprobe': [('Niveau 2024–2027', 'bau_bleibt_wie_2024_bis_2027'), ('Trend', 'bau_folgt_dem_trend')]},
        {'name': 'Verwaltungsgebäude', 'posten': ('11171', 'Fester Rahmen für Einzelmaßnahmen an Verwaltungsgebäuden'),
         'stufe': ('11171', 'Erhöhter Erhalt'), 'datei': None, 'gegenprobe': []},
    ],
    # Substanzerhalt nach V-02 (nicht im Plan, daher kein Posten): Untergrenze aus V-02 (Gebäude ab 3, Schul-IT rund 1),
    # Obergrenze = die als Einmaleffekt bereinigten Erhaltungsschritte (Netto-Messung der Kapitel) wieder im Trend
    'substanz_untergrenze': 4.0,
    'substanz_stufen': [('54211', 'Spitze Straßenunterhaltung'), ('24321', 'Laufende Unterhaltung'), ('24321', 'Schul-IT')],
    'investitionen': {'realistisch': 'realistisch', 'best': 'Best Case'},
    # Bekannte Abweichungen des Realszenarios, die erst mit dem gesammelten Basisstand korrigiert werden
    'basis_korrekturen_offen': [
        'UVG 34111: Modell ersetzt nur den Rückgriff (Plan 2,3 → Ist 0,92); Wertberichtigung und Abführung ans Land sinken mit. '
        'Realszenario rund 0,8 Mio. EUR je Jahr zu ungünstig (2032 rund 1). Befund T48 (PR #420): in der Abschlussrechnung korrigiert '
        '(nur Kapitelposten); im Realszenario B1-a unverändert bis zur Entscheidung des Auftraggebers.',
    ],
}
BLOCK = {'07': 'NS07', '06': 'NS06'}

with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(ROOT, 'gesamtanalyse', 'werkzeuge', 'erzeuge_6.py'), run_name='abschluss_d')
M, S = G['M'], 'a'
W = json.load(open(os.path.join(GD, 'wirkung.json'), encoding='utf-8'))
PERSONAL = {f: {int(j): v for j, v in d.items()} for f, d in json.load(open(os.path.join(
    ROOT, 'analysen', 'szenarien', 'personal_t25.json'), encoding='utf-8')).items() if f != 'quelle'}
BEREINIGUNG = json.load(open(os.path.join(OUT, 't19_abschluss.json'), encoding='utf-8'))['bereinigung_kultur_personal']
# Freiwillige Zuschüsse und Sachmittel stufenweise abbauen (PR #472): Entlastung je Produkt und Jahr ab Ist 2025, ohne Personal;
# im Best Case ersetzt best_rest die −25-%-Kürzung der Kultur nach Abzug Personal (sonst doppelt)
_T54 = json.load(open(os.path.join(ROOT, 'analysen', 'freiwillig_stufen', 'out', 't54_uebergabe.json'), encoding='utf-8'))
T54_REAL = defaultdict(lambda: defaultdict(float))
for _x in _T54['real']:
    for _j, _v in _x['pfad'].items():
        T54_REAL[_x['produkt']][int(_j)] += float(_v)
T54_BEST_REST = {p: {int(j): float(v) for j, v in d.items()} for p, d in _T54['best_rest'].items()}
assert all(abs(sum(T54_REAL[p][j] for p in T54_REAL) - float(_T54['summe_real'][str(j)])) < 0.001 for j in range(2028, 2033))

# Produkte: Zuschuss ohne Personal Plan 2027, Teilhaushalt, Bereich
prod = {}
with open(os.path.join(GD, 'produkte_zeitreihe.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['groesse'] in ('zuschuss', 'personal'):
            p = prod.setdefault(r['produkt'], {'th': r['th'], 'bereich': r['bereich'], 'zuschuss': 0.0, 'personal': 0.0})
            p[r['groesse']] = float(r['plan_2027'] or 0) / 1e6
for p in prod.values():
    p['ohne'] = p['zuschuss'] - p['personal']


def blockfaktor(th, j):
    b = BLOCK.get(th, 'NSR')
    return M['SZ'][S][j][b] / M['SZ'][S][2027][b]


uebernahme = {}
for h in W['hebel']:
    if h['hebelart'] == 'Übernahme':
        uebernahme[h['produkt'].split('-')[0]] = h
KP = W.get('kapitelpfade', {})
TEIL_D = os.path.join(ROOT, 'gesamtanalyse', 'D_einzelanalysen')
BELEGT_ARTEN = ('massnahme', 'entwicklung')     # DOKUPRAXIS B0: nur diese zählen; fortschreibung ist unbelegt


def belegte_posten(p):
    """Belegte Abweichung 2032 vom bereinigten Kapiteltrend (positiv = Entlastung), aus der Kapiteldatei laut wirkung.json.
    Fehlt abweichung_trend, gilt alles als Fortschreibung (0); eine fehlende Datei bricht ab."""
    k = KP[p]
    assert not os.path.isabs(k['datei']), f'absoluter Pfad in wirkung.json für {p}: {k["datei"]}'
    f = os.path.join(TEIL_D, k['datei'])
    if not os.path.exists(f):
        f = os.path.join(ROOT, 'gesamtanalyse', k['datei'])
    assert os.path.exists(f), f'Kapiteldatei fehlt für {p}: {k["datei"]}'   # nie still 0 zählen (QA P N4)
    v = (json.load(open(f, encoding='utf-8')).get('pfad_zuschussbedarf') or {}).get(p, {})
    at = (v.get('abweichung_trend') or {}) if isinstance(v, dict) else {}
    op = v.get('ohne_personal') if isinstance(v, dict) else None
    if isinstance(op, dict) and 'real' in op:   # Kapitelpfad aus der Kapiteldatei selbst (nur Vergleich, keine Untergrenze)
        unb = {k: sum(float(x.get(k) or 0) for x in at.get('posten', []) if x.get('art') not in BELEGT_ARTEN)
               for k in ('real_mio', 'best_mio')}
        for k, q in (('real_mio', 'real'), ('best_mio', 'best')):   # Kapiteltrend + belegte Posten (B0, #407)
            reihe = op.get(q, op['real'])
            KP[p][k] = {str(j): float(reihe[str(j)]) - unb[k] * (j - 2027) / 5 for j in range(2027, 2033) if str(j) in reihe}
    po = at.get('posten', [])
    if at.get('trend_2032') is not None:
        TREND_KAP[p] = float(at['trend_2032'])   # Kontrollwert des Kapitels (DOKUPRAXIS B0)
    EINMAL[p] = [dict(x, _korrektur='Korrektur' in str(at.get('vorzeichen', ''))) for x in at.get('einmaleffekte', []) if x.get('beleg')]
    bel = [x for x in po if x.get('art') in BELEGT_ARTEN]   # nur art zählt (T20 23.12., Schlüssel planniveau entfällt)
    POSTEN_JAHR[p] = bel
    return {'real': -sum(float(x.get('real_mio') or 0) for x in bel), 'best': -sum(float(x.get('best_mio') or 0) for x in bel)}, po


EINMAL, TREND_KAP, POSTEN_JAHR = {}, {}, {}
BELEGT = {p: belegte_posten(p) for p in KP}
for _p, _es in PARAMETER['einmal_zusatz'].items():
    EINMAL.setdefault(_p, []).extend(dict(e, _korrektur=False) for e in _es)


def belegstaerke(p, e):
    """Belegstärke eines Einmaleffekts (K9): Ist · Kontozeile · Planwert · Schätzung."""
    if e.get('belegstaerke'):
        return e['belegstaerke']
    sw = PARAMETER['belegstaerke_schwach']
    for (q, t), v in ((k, v) for k, v in sw.items() if isinstance(k, tuple)):
        if q == p and str(e.get('text', '')).startswith(t):
            return v
    if p in sw:
        return sw[p]
    if 'Planwert' in str(e.get('text', '')):
        return 'Planwert'
    return 'Kontozeile' if 'Konto' in str(e.get('beleg', '')) + str(e.get('text', '')) else 'Ist'


SCHWACH = ('Planwert', 'Schätzung')


def treffer(p, t):
    """Einmaleffekte des Produkts p, deren Text mit t beginnt."""
    return [e for e in EINMAL.get(p, []) if str(e.get('text', '')).startswith(t)]


for _p, _t in (PARAMETER['stufen_preis'] + PARAMETER['substanz_stufen'] + [rb['stufe'] for rb in PARAMETER['rahmen_bau']]
               + [k for k in PARAMETER['belegstaerke_schwach'] if isinstance(k, tuple)]):
    assert len(treffer(_p, _t)) == 1, f'Einmaleffekt {_p} „{_t}“ nicht eindeutig gefunden ({len(treffer(_p, _t))} Treffer)'
assert W.get('ohne_personal') is True, 'wirkung.json muss ohne Personal sein (Personal zählt nur über T25)'


def _anteil(x, fall, j):
    """Wirkung eines Postens im Jahr j (Zuschuss, + belastet). Jahrespfad des Kapitels (QA P N2): Schlüssel `pfad_real`/`pfad_best`
    ({Jahr: Mio.}) oder `ab_jahr` (voller Betrag ab diesem Jahr); sonst linear 1/5 je Jahr ab 2028."""
    k = 'real' if fall == 'realistisch' else 'best'
    if isinstance(x.get('pfad_' + k), dict):
        return float(x['pfad_' + k].get(str(j), 0.0))
    v = float(x.get(k + '_mio') or 0)
    if x.get('ab_jahr'):
        return v if j >= int(x['ab_jahr']) else 0.0
    return v * (j - 2027) / 5


def posten(p, fall, j):
    """Entlastung (+) durch belegte Posten des Produkts im Jahr j."""
    return -sum(_anteil(x, fall, j) for x in POSTEN_JAHR.get(p, []))


def einmal_roh(p, j, nur=None):
    """Senkung (+) oder Erhöhung (−) des Blocktrends im Jahr j durch belegte Einmaleffekte des Produkts (Vorgabe 23.12.):
    der Trend des Teilhaushalts wird um genau diesen Effekt bereinigt. Wirkung über die Trendrate (Effekt 2020 oder 2025)
    oder über die Basis (Effekt 2027); Effekte 2021–2024 ändern die Endpunkte nicht. Vorzeichen: mit Schlüssel „vorzeichen“
    „Korrektur“ ist mio die Korrektur (bereinigt = Ist + mio), sonst der Betrag im Ist (bereinigt = Ist − mio, wie D09)."""
    b = BLOCK.get(prod[p]['th'], 'NSR')
    z20, z25 = -M['B'][2020][b], -M['B'][2025][b]
    z27 = -M['SZ'][S][2027][b]
    n = j - 2027
    w_ = 0.0
    for e in EINMAL.get(p, []):
        if nur and not nur(e):
            continue
        k = float(e['mio']) * (1 if e['_korrektur'] else -1)          # Korrektur des Zuschusses (+ erhöht)
        y = int(e['jahr'])
        if y == 2027:
            fak = 1.0 if b == 'NSR' else (1 + M['RATE'][b]) ** n
            w_ -= k * fak
        else:
            if 2020 < y < 2025:
                if e.get('typ') != 'stufe':
                    continue          # einmalig im Zwischenjahr: Endpunkte unberührt
                y = 2025              # Sprung im Zwischenjahr wird vom Ist 2025 abgezogen (B0, #407)
            a20, a25 = z20 + (k if y == 2020 else 0), z25 + (k if y == 2025 else 0)
            if b == 'NSR':
                w_ -= ((a25 - a20) - (z25 - z20)) / 5 * n
            else:
                w_ -= z27 * ((a25 / a20) ** (n / 5) - (z25 / z20) ** (n / 5))
    return w_


def einmal_wirkung(p, j):
    """Anteil des Produkts an der Bereinigung seines Blocktrends (Empfehlung P 23.12., vorläufig festgelegt):
    Summe der Einmaleffekte des Blocks, verteilt nach Plan-2027-Anteil (ohne Personal) auf alle Produkte des Blocks."""
    b = BLOCK.get(prod[p]['th'], 'NSR')
    if b not in _EWB:
        ps = [q for q in prod if BLOCK.get(prod[q]['th'], 'NSR') == b]
        _EWB[b] = ({jj: sum(einmal_roh(q, jj) for q in ps if EINMAL.get(q)) for jj in J}, sum(prod[q]['ohne'] for q in ps))
    w_, tot = _EWB[b]
    return w_[j] * prod[p]['ohne'] / tot if tot else 0.0


_EWB = {}


def produkt_pfad(p, fall, stufe=2):
    pf, q, tr = _produkt_pfad(p, fall, stufe)
    if stufe >= 2:
        pf = {j: pf[j] - einmal_wirkung(p, j) for j in J}
    return pf, q, tr


def _produkt_pfad(p, fall, stufe=2):
    """Zuschuss ohne Personal je Jahr und Quelle."""
    d = prod[p]
    trend = {j: d['ohne'] * blockfaktor(d['th'], j) for j in J}
    if p in KP:   # Regel B0: Trend des Realszenarios minus belegte Posten (linear ab 2028 bis 2032 [A]); Unbelegtes bleibt im Block
        return ({j: trend[j] - posten(p, fall, j) - T54_REAL[p][j] for j in J},
                'Kapitel (belegte Posten' + (' + Einmaleffekte)' if stufe >= 2 else ')'), trend)
    if p in uebernahme:
        h = uebernahme[p]
        w_ = {j: float(h['real_mio' if fall == 'realistisch' else 'best_mio'].get(str(j), 0.0)) for j in J}
        if fall == 'best' and p in T54_BEST_REST:   # −25 % (mit Personal) heraus, Rest aus dem stufenweisen Abbau hinein
            w_ = {j: w_[j] - kuerzung_best(p)[j] + T54_BEST_REST[p][j] for j in J}
        elif fall == 'best' and p in BEREINIGUNG:
            w_ = {j: w_[j] - BEREINIGUNG[p]['abzug'][str(j)] for j in J}
        return {j: trend[j] - w_[j] - T54_REAL[p][j] for j in J}, 'Übernahme', trend
    return {j: trend[j] - T54_REAL[p][j] for j in J}, 'Trend (Platzhalter)', trend


def kuerzung_best(p):
    """Kürzung −25 % im Best Case der Kultur (mit Personal), aus der Einzelanalyse TH 05."""
    d = json.load(open(os.path.join(TEIL_D, 'TH05', 'daten', f'D05-{p}.json'), encoding='utf-8'))
    k = d['hebel']['pfad_kuerzung_best']
    return {j: float(k.get(str(j), 0.0)) for j in J}


def k1_uvg(j):
    """K1: Zuschuss-Änderung TH 07, wenn die Modellersetzung des UVG-Rückgriffs entfällt (Blockrate ohne Ersetzung)."""
    if not PARAMETER['qa_korrektur']['K1_uvg']:
        return 0.0
    n = j - 2027
    return sum(prod[p]['ohne'] * ((1 + M['RATE']['NS07']) ** n - blockfaktor(prod[p]['th'], j)) for p in prod if BLOCK.get(prod[p]['th']) == 'NS07')


def qa_delta(j):
    """Korrekturen K1/K2 der tiefen QA je Jahr als Änderung des Zuschussbedarfs TH 01–09 (+ belastet); fallunabhängig."""
    q, n = PARAMETER['qa_korrektur'], j - 2027
    k1 = k1_uvg(j)
    k2 = q['K2_umbuchung_ist2020'] * n / 5          # Trend Landeszuweisungen linear 2020–2025: Steigung − Betrag/5
    return {'Unterhaltsvorschuss nur über den Kapitelposten (Korrektur der Prüfung)': k1,
            'Umbuchung Landeserstattung → Auftragskostenpauschale auch im Ist 2020 der Landeszuweisungen (Korrektur der Prüfung)': k2}


def szenario(fall, mit_ku, stufe=2, delta=None):
    """Zuschussbedarf je Bereich, Ergebnis, EK, KK."""
    ber = defaultdict(lambda: {'plan_2027': 0.0, 'pfad': {j: 0.0 for j in J}, 'trend': {j: 0.0 for j in J}, 'quellen': set()})
    for p, d in prod.items():
        pf, q, tr = produkt_pfad(p, fall, stufe)
        b = ber[d['bereich']]
        b['plan_2027'] += d['ohne']
        b['quellen'].add(q)
        for j in J:
            b['pfad'][j] += pf[j]
            b['trend'][j] += tr[j]
    pers = {j: M['SZ'][S][j]['PERS'] - M['SZ'][S][j]['P10'] - PERSONAL[fall][j] for j in J}
    alt = M['A']['investitionen']
    M['A']['investitionen'] = PARAMETER['investitionen'][fall]
    try:
        # K4: Haushaltsreste 2025 auch in Kassenkredit und Zins (wie im Eigenkapital, ek_pfad)
        erg, kk, mehr = {}, {}, (M['HH_RESTE_2025'] if PARAMETER['qa_korrektur']['K4_haushaltsreste_kk'] else 0.0)
        for j in J:
            zus = sum(b['pfad'][j] for b in ber.values()) + pers[j] + (delta or {}).get(j, 0.0) + sum(qa_delta(j).values())
            inv = M['inv'](j, 0) - M['inv'](j, 0, 'Realszenario (Bundesmittel)')
            dck = M['SZ'][S][j]['Z10X'] - M['SZ'][S][j]['P10'] + (PARAMETER['ku_gestuft'][j] if mit_ku else 0) * M['punkt'](S, j)
            o = dck - zus + inv
            e = o - M['zins_kk'](j, mehr, o)
            mehr += M['erg_b0'](j) - e
            erg[j], kk[j] = e, max(0.0, mehr - M['inv_kasse_mehr'](j) - M['PLAN_BESTAND'][j])
    finally:
        M['A']['investitionen'] = alt
    ek = M['ek_pfad']({2026: M['SZ'][S][2026]['ERG'], 2027: M['SZ'][S][2027]['ERG'], **erg})
    return {'bereiche': dict(ber), 'personal': pers, 'ergebnis': erg, 'ek': {j: ek[j] for j in J}, 'kk': kk}


FAELLE = {(f, k): szenario(f, k) for f in ('realistisch', 'best') for k in (False, True)}
STUFE1 = {(f, k): szenario(f, k, 1) for f in ('realistisch', 'best') for k in (False, True)}
# Abgleich: nur Platzhalter + Personal ohne Netto-Stopp = Realszenario
_t = sum(sum(b['trend'][2032] for b in FAELLE[('realistisch', False)]['bereiche'].values()) for _ in [0])
ABGLEICH_2032 = M['zuschuss_fach'](S, 2032) - (_t + M['SZ'][S][2032]['PERS'] - M['SZ'][S][2032]['P10'])


# Darstellung nach B0 (DOKUPRAXIS, #407): eigener Gruppentrend je Kapitelbereich, Rest des Blocks als eigene Zeile, Prüfstein.
# Die Hauptrechnung (Blocksumme, FAELLE) ändert sich dadurch nicht.
IST = defaultdict(lambda: defaultdict(dict))
with open(os.path.join(GD, 'produkte_zeitreihe.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['groesse'] in ('zuschuss', 'personal'):
            for j in (2020, 2025):
                IST[r['produkt']][r['groesse']][j] = float(r[f'ist_{j}'] or 0) / 1e6
GRUPPE_UEBER_TH = {'ÖPNV und Schülerbeförderung': '06'}   # Ausnahme B0: Deutschlandticket, gemeinsame Rate (Block TH 06)


def ist_ohne(p, j):
    return IST[p]['zuschuss'].get(j, 0.0) - IST[p]['personal'].get(j, 0.0)


def blockname(th):
    return {'06': 'TH 06', '07': 'TH 07'}.get(th, 'TH 01–05, 08, 09')


def eigener_trend(ps, j):
    """Gruppentrend ab Plan 2027 aus Ist 2020/2025 der Gruppe, um belegte Einmaleffekte bereinigt (Sprung 2021–2025 vom Ist 2025);
    TH 06/07 Jahresrate, übrige linear. Ergebnis: Zuschuss ohne Personal im Jahr j (ohne Posten)."""
    th = GRUPPE_UEBER_TH.get(prod[ps[0]]['bereich'], prod[ps[0]]['th'])
    s27 = sum(prod[p]['ohne'] for p in ps)
    a = sum(ist_ohne(p, 2020) for p in ps)
    b = sum(ist_ohne(p, 2025) for p in ps)
    for p in ps:
        for e in EINMAL.get(p, []):
            k = float(e['mio']) * (-1 if e['_korrektur'] else 1)
            y = int(e['jahr'])
            if y == 2020:
                a -= k
            elif y == 2025 or (e.get('typ') == 'stufe' and 2020 < y < 2025):
                b -= k
    n = j - 2027
    if th in BLOCK:
        return s27 * (b / a) ** (n / 5), ('Rate', ((b / a) ** 0.2 - 1) * 100)
    return s27 + (b - a) / 5 * n, ('Steigung', (b - a) / 5)


GRUPPEN = defaultdict(list)
for p in KP:
    if p in prod:
        GRUPPEN[prod[p]['bereich'] if prod[p]['bereich'] in GRUPPE_UEBER_TH else (prod[p]['th'], prod[p]['bereich'])].append(p)


def bereichstabelle(fall):
    """Zeilen 2032 ohne Personal: Kapitelbereiche mit eigenem Gruppentrend − belegte Posten, Übernahmen, Blockreste, Prüfstein."""
    z = FAELLE[(fall, True)]
    hr = {p: produkt_pfad(p, fall)[0][2032] for p in prod}
    zeilen, info = defaultdict(lambda: {'plan_2027': 0.0, 'wert': 0.0}), {}
    blockhr, blockeigen = defaultdict(float), defaultdict(float)
    for p, d in prod.items():
        blockhr[blockname(d['th'])] += hr[p]
    blockhr['TH 07'] += k1_uvg(2032)   # K1 wirkt auf die Blockrate TH 07
    for g, ps in GRUPPEN.items():
        tr, kenn = eigener_trend(ps, 2032)
        bel = sum(BELEGT[p][0]['real' if fall == 'realistisch' else 'best'] + T54_REAL[p][2032] for p in ps)
        name = prod[ps[0]]['bereich']
        zeilen[name]['plan_2027'] += sum(prod[p]['ohne'] for p in ps)
        zeilen[name]['wert'] += tr - bel
        zeilen[name]['kontrolle'] = zeilen[name].get('kontrolle', 0.0) + sum(TREND_KAP.get(p, float('nan')) - BELEGT[p][0]['real' if fall == 'realistisch' else 'best'] for p in ps)
        info[name] = kenn
        for p in ps:   # Anteil am Plan 2027 je Block (Gruppe über zwei Teilhaushalte)
            blockeigen[blockname(prod[p]['th'])] += (tr - bel) * prod[p]['ohne'] / sum(prod[q]['ohne'] for q in ps)
    for p, d in prod.items():
        if p in uebernahme and p not in KP:
            zeilen[d['bereich'] + ' (Übernahme)']['plan_2027'] += d['ohne']
            zeilen[d['bereich'] + ' (Übernahme)']['wert'] += hr[p]
            blockeigen[blockname(d['th'])] += hr[p]
    pruef = {}
    for bl in blockhr:
        rest = [p for p, d in prod.items() if blockname(d['th']) == bl and p not in KP and p not in uebernahme]
        n = f'übrige Produkte des Blocks {bl}'
        zeilen[n]['plan_2027'] = sum(prod[p]['ohne'] for p in rest)
        zeilen[n]['wert'] = blockhr[bl] - blockeigen[bl]
        pruef[bl] = (zeilen[n]['wert'], eigener_trend(rest, 2032)[0] if rest else 0.0)
    assert abs(sum(v['wert'] for v in zeilen.values()) - sum(b['pfad'][2032] for b in z['bereiche'].values()) - k1_uvg(2032)) < 1e-6
    return dict(zeilen), info, pruef



def _pruef_hinweis():
    """Zerlegung des Prüfsteins im linearen Block (P 16:32): Gruppe 24111/54711 und Ist-Abweichung Block gegen Produkte."""
    oe = [p for p in GRUPPEN['ÖPNV und Schülerbeförderung'] if BLOCK.get(prod[p]['th'], 'NSR') == 'NSR']
    alle = GRUPPEN['ÖPNV und Schülerbeförderung']
    anteil = eigener_trend(alle, 2032)[0] * sum(prod[p]['ohne'] for p in oe) / sum(prod[p]['ohne'] for p in alle)
    lin = sum(prod[p]['ohne'] for p in oe) + sum(ist_ohne(p, 2025) - ist_ohne(p, 2020) for p in oe)
    nsr = [p for p in prod if BLOCK.get(prod[p]['th'], 'NSR') == 'NSR']
    ist = -(M['B'][2025]['NSR'] - M['B'][2020]['NSR']) - sum(ist_ohne(p, 2025) - ist_ohne(p, 2020) for p in nsr)
    return f'{f(lin - anteil)} aus der Gruppe 24111/54711 (Gegenbuchung zu TH 06), {f(ist)} Ist-Abweichung Block gegen Produkte'


TABELLE = {fl: bereichstabelle(fl) for fl in ('realistisch', 'best')}


# Kennzahlen: eine Zählweise (Regel „Einsparung ist die Bremse“, #466) – Wachstum Zuschussbedarf TH 01–09 mit allen Maßnahmen; Überleitung
Z27 = M['zuschuss_fach'](S, 2027)


def zuschuss(fall, j):
    """Zuschussbedarf TH 01–09 der Hauptrechnung mit K1 (UVG; K2 ist eine Einnahme und gehört nicht hinein)."""
    z = FAELLE[(fall, True)]
    return sum(b['pfad'][j] for b in z['bereiche'].values()) + z['personal'][j] + k1_uvg(j)


WACHSTUM = {fl: (zuschuss(fl, 2032) / Z27) ** 0.2 - 1 for fl in ('realistisch', 'best')}


def _rahmen(rb):
    """Rahmen-Posten des Kapitels und Gegenrisiko 2032 vor Zins (+ belastet): {Lesart: Mio.}."""
    p, t = rb['posten']
    hit = [x for x in POSTEN_JAHR.get(p, []) if str(x.get('text', '')).startswith(t)]
    assert len(hit) == 1 and hit[0].get('art') == 'massnahme', f'Rahmen-Posten {rb["posten"]} nicht eindeutig gefunden'
    gp = {'Trend': -_anteil(hit[0], 'realistisch', 2032)}
    if rb['gegenprobe']:
        d = json.load(open(os.path.join(TEIL_D, rb['datei']), encoding='utf-8'))
        basis = d['pfad_summe']['real']['2032']
        gp = {n_: float(d['gegenprobe_unguenstig'][k]['pfad']['2032']) - basis for n_, k in rb['gegenprobe']}
        assert abs(gp['Trend'] + _anteil(hit[0], 'realistisch', 2032)) < 0.01, f'Gegenprobe Trend ≠ Rahmen-Posten ({rb["name"]})'
    return hit[0], gp


RAHMEN = {rb['name']: _rahmen(rb) for rb in PARAMETER['rahmen_bau']}


def zus_real(j, korr=True):
    """Zuschussbedarf TH 01–09 des Realszenarios nach B0 (Entscheidung des Auftraggebers 24.12.2026): B1-a ohne Maßnahmen und KU,
    Blocktrend um die belegten Einmaleffekte bereinigt, mit der UVG-Korrektur (K1). K2 ist eine Einnahme und steht in zus_extra."""
    if j <= 2027:
        return M['zuschuss_fach'](S, j)
    return M['zuschuss_fach'](S, j) - sum(einmal_wirkung(p, j) for p in prod) + (k1_uvg(j) if korr else 0.0)


def zus_extra(j, korr=True):
    """Übrige Prüfungskorrekturen außerhalb der Wachstumsbasis (K2 Umbuchung Ist 2020)."""
    return (sum(qa_delta(j).values()) - k1_uvg(j)) if korr and j >= 2028 else 0.0


def lauf_real(korr=True, g=None, start=2028, ku=False, extra=None):
    """Ergebnis, EK, KK, Zinsen je Jahr auf Basis des Realszenarios nach B0. g: Zuschussbedarf ab start höchstens +g je Jahr
    (Basis Vorjahr des Realszenarios, nie über dem Realszenario); ku: Kreisumlage gestuft ab start. Mit korr auch K4 im Kassenkredit."""
    basis = zus_real(start - 1, korr)
    erg, kk, zins = {}, {}, {}
    mehr = M['HH_RESTE_2025'] if korr and PARAMETER['qa_korrektur']['K4_haushaltsreste_kk'] else 0.0
    for j in J:
        z = zus_real(j, korr)
        if g is not None and j >= start:
            z = min(basis * (1 + g) ** (j - start + 1), z)
        pkt = PARAMETER['ku_stufen'][min(j - start, 4)] if ku and j >= start else 0
        o = M['SZ'][S][j]['Z10X'] - M['SZ'][S][j]['P10'] + pkt * M['punkt'](S, j) - z - zus_extra(j, korr) + (extra or {}).get(j, 0.0)
        zins[j] = M['zins_kk'](j, mehr, o)
        erg[j] = o - zins[j]
        mehr += M['erg_b0'](j) - erg[j]
        kk[j] = max(0.0, mehr - M['inv_kasse_mehr'](j) - M['PLAN_BESTAND'][j])
    ek = M['ek_pfad']({2026: M['SZ'][S][2026]['ERG'], 2027: M['SZ'][S][2027]['ERG'], **erg})
    return {'ergebnis': erg, 'ek': {j: ek[j] for j in J}, 'kk': kk, 'zins': zins}


RS_OHNE_KORR = lauf_real(korr=False)            # Zwischenschritt: B1-a ohne die belegten Einmaleffekte
RS_B0 = dict(lauf_real(), einmal={b: _EWB[b][0][2032] for b in _EWB})
RS_WACHSTUM = (zus_real(2032) / M['zuschuss_fach'](S, 2027)) ** 0.2 - 1


def _suche(test):
    lo, hi = -0.2, 0.2
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if test(m) else (lo, m)
    return lo


def noetig(start):
    """Höchstes Wachstum ab start für Ausgleich 2032 und für EK jedes Jahr ≥ 0 (None = nicht erreichbar)."""
    g1 = _suche(lambda g: lauf_real(g=g, start=start, ku=True)['ergebnis'][2032] >= 0)

    def ok(g):
        x = lauf_real(g=g, start=start, ku=True)
        return x['ergebnis'][2032] >= 0 and min(x['ek'].values()) >= 0
    g2 = _suche(ok)
    return g1, (None if g2 <= -0.199 else g2)


EINE_BEGINN = {}
for _st in (2028, 2029, 2030, 2031):
    _g1, _g2 = noetig(_st)
    _x = lauf_real(g=PARAMETER['zielpfad'], start=_st, ku=True)
    EINE_BEGINN[str(_st)] = {'noetig_ausgleich_2032': round(_g1, 4), 'noetig_ek_nie_negativ': None if _g2 is None else round(_g2, 4),
                             'bei_3_5': {'ergebnis_2032': round(_x['ergebnis'][2032], 4), 'ek_2032': round(_x['ek'][2032], 4),
                                         'ek_min': round(min(_x['ek'].values()), 4),
                                         'kassenkredit_jahresende': {str(j): round(_x['kk'][j], 4) for j in J},
                                         'zinsen_kk': {str(j): round(_x['zins'][j], 4) for j in J}}}
    for _g in PARAMETER['daempfung']:
        _y = lauf_real(g=_g, start=_st, ku=True)
        _neg = [j for j in J if _y['ek'][j] < 0]
        EINE_BEGINN[str(_st)][f'bei_{_g * 100:.1f}'.replace('.', '_')] = {
            'rate': _g, 'ergebnis_2032': round(_y['ergebnis'][2032], 4),
            'ek_jahresende': {str(j): round(_y['ek'][j], 4) for j in J},
            'ek_min': round(min(_y['ek'].values()), 4), 'ek_erstmals_negativ': _neg[0] if _neg else None,
            'kassenkredit_2032': round(_y['kk'][2032], 4),
            'kassenkredit_jahresende': {str(j): round(_y['kk'][j], 4) for j in J},
            'zinsen_kk': {str(j): round(_y['zins'][j], 4) for j in J},    # Modell: Satz auf das Jahresmittel des Kassenkredits
            'zinsen_auf_jahresende': {str(j): round(M['A']['zins_kassenkredit'] * _y['kk'][j], 4) for j in J},
            'fehlbetraege_bis_beginn': round(sum(_y['ergebnis'][j] for j in J if j < _st), 4),
            'ergebnis_jahre': {str(j): round(_y['ergebnis'][j], 4) for j in J}}
EINE_BEZUG = ('Wachstum des Zuschussbedarfs TH 01–09 nach ILV je Jahr; Rate ab Beginn auf den Zuschussbedarf des Vorjahres nach dem '
              'Realszenario (Methode B0: B1-a ohne die belegten Einmaleffekte, mit den Prüfungskorrekturen; Entscheidung 24.12.2026); '
              'alle Maßnahmen innerhalb der Rate, kein Sparbündel zusätzlich; Kreisumlage gestuft +4/+4/+7/+7/+10 Punkte ab Beginn; '
              'Zins 3 % auf den ganzen Kassenkredit (Regel #466)')


def ueberleitung(fall):
    """Ergebnis 2032 vom Realszenario (B0) zur Hauptrechnung (mit KU): Primärwirkungen 2032, Zinsen als Rest. Einmaleffekte und
    Prüfungskorrekturen stecken schon im Realszenario."""
    j = 2032
    start = RS_B0['ergebnis'][j]
    pers = PERSONAL[fall][j]
    posten = sum(BELEGT[p][0]['real' if fall == 'realistisch' else 'best'] for p in KP if p in prod)
    rahmen = {n_: -_anteil(x, fall, j) for n_, (x, _) in RAHMEN.items()}
    posten -= sum(rahmen.values())
    t54 = sum(T54_REAL[p][j] for p in prod)
    kultur = sum(_produkt_pfad(p, fall)[2][j] - _produkt_pfad(p, fall)[0][j] - T54_REAL[p][j] for p in prod if p in uebernahme and p not in KP)
    alt = M['A']['investitionen']
    M['A']['investitionen'] = PARAMETER['investitionen'][fall]
    try:
        inv = M['inv'](j, 0) - M['inv'](j, 0, 'Realszenario (Bundesmittel)')
    finally:
        M['A']['investitionen'] = alt
    ku = PARAMETER['ku_gestuft'][j] * M['punkt'](S, j)
    ende = FAELLE[(fall, True)]['ergebnis'][j]
    zeilen = [('Personal-Stopp (T25)', pers)] + [(f'Fester Rahmen Einzelmaßnahmen am Bau, {n_} (Vorgabe des Kreises)', v) for n_, v in rahmen.items()] + [
              ('übrige belegte Posten der Kapitel', posten),
              ('Freiwillige Zuschüsse und Sachmittel stufenweise abbauen (ab Ist 2025)', t54),
              ('Kultur und freiwillige Leistungen (Übernahme)', kultur), ('Investitionsvariante', inv), ('Kreisumlage gestuft (+10 Punkte 2032)', ku)]
    zeilen.append(('Zinsen auf den Kassenkredit (Rest)', ende - start - sum(v for _, v in zeilen)))
    return start, zeilen, ende


UEBERLEITUNG = {fl: ueberleitung(fl) for fl in ('realistisch', 'best')}




def delta_aus_teilen(fall):
    """Spanne (Festlegung 14:03, P 16:32): TH 06 aus Teilen (eigene Gruppentrends, Rest mit eigener Rate) und 24111 mit seinem Anteil
    an der Gruppenrate ÖPNV/Schülerbeförderung, statt Blocksumme; Unterschied zur Hauptrechnung je Jahr."""
    k = 'real' if fall == 'realistisch' else 'best'
    oe = GRUPPEN['ÖPNV und Schülerbeförderung']
    th06 = [p for p in prod if prod[p]['th'] == '06']
    ps = th06 + [p for p in oe if p not in th06]
    gr = [g for g in GRUPPEN.values() if any(p in th06 for p in g)]
    rest = [p for p in th06 if not any(p in g for g in gr)]
    out = {}
    for j in J:
        n = (j - 2027) / 5
        teile = sum(eigener_trend(g, j)[0] - sum(posten(p, fall, j) for p in g) for g in gr)
        teile += eigener_trend(rest, j)[0] if rest else 0.0
        out[j] = teile - sum(produkt_pfad(p, fall)[0][j] for p in ps)
    return out


AUS_TEILEN = {fl: szenario(fl, True, delta=delta_aus_teilen(fl)) for fl in ('realistisch', 'best')}


OEPNV_IST = json.load(open(os.path.join(TEIL_D, 'TH06', 'daten', 'D06-OEPNV.json'), encoding='utf-8')).get('ist_trend', {})


def delta_oepnv(fall, art):
    """Spanne ÖPNV/Schülerbeförderung (D06-OEPNV.json ist_trend), Unterschied zur Hauptrechnung je Jahr:
    'risiko' = Einzelraten je Produkt (54711 13,4 %/J, nur Risikoband); 'linear' = Gruppe linear bis trend_2032.linear (günstige Grenze, nicht B0)."""
    k = 'real' if fall == 'realistisch' else 'best'
    oe = GRUPPEN['ÖPNV und Schülerbeförderung']
    bel = sum(BELEGT[p][0][k] for p in oe)
    s27 = sum(prod[p]['ohne'] for p in oe)
    out = {}
    for j in J:
        n = (j - 2027) / 5
        if art == 'risiko':
            neu = sum(float(OEPNV_IST['risiko_einzelraten']['trend'][p][str(j)]) for p in oe)
        else:
            neu = s27 + (float(OEPNV_IST['unsicherheit']['trend_2032']['linear']) - s27) * n
        out[j] = neu - sum(posten(p, fall, j) for p in oe) - sum(produkt_pfad(p, fall)[0][j] for p in oe)
    return out


OEPNV_RISIKO = {fl: szenario(fl, True, delta=delta_oepnv(fl, 'risiko')) for fl in ('realistisch', 'best')}
OEPNV_LINEAR = {fl: szenario(fl, True, delta=delta_oepnv(fl, 'linear')) for fl in ('realistisch', 'best')}
TOP3 = [p for _, p in sorted(((einmal_roh(p, 2032), p) for p in EINMAL if EINMAL[p]), reverse=True)[:3]]
OHNE_TOP3 = {fl: szenario(fl, True, delta={j: sum(einmal_roh(p, j) for p in TOP3) for j in J}) for fl in ('realistisch', 'best')}
_rahmen_stufen = {id(treffer(*rb['stufe'])[0]) for rb in PARAMETER['rahmen_bau']}   # gehen im Rahmen auf: bleiben bereinigt
STUFEN_ALLE = {fl: szenario(fl, True, delta={j: sum(einmal_roh(p, j, lambda e: e.get('typ') == 'stufe' and id(e) not in _rahmen_stufen)
                                                   for p in EINMAL) for j in J})
               for fl in ('realistisch', 'best')}
_ss_ids = {id(treffer(p, t)[0]) for p, t in PARAMETER['substanz_stufen']}
SUBSTANZ = {fl: szenario(fl, True, delta={j: sum(einmal_roh(p, j, lambda e: id(e) in _ss_ids) for p in EINMAL) for j in J})
            for fl in ('realistisch', 'best')}
# Rahmen nicht gehalten: Wirkung 2032 laut Gegenprobe, Jahrespfad wie der Posten (sonst linear ab 2028)
RAHMEN_NICHT = {(r_, n_): {fl: szenario(fl, True, delta={j: v * _anteil(x, fl, j) / _anteil(x, fl, 2032) for j in J})
                           for fl in ('realistisch', 'best')} for r_, (x, gp) in RAHMEN.items() for n_, v in gp.items()}
_sp = PARAMETER['stufen_preis']
_sp_ids = {id(treffer(p, t)[0]) for p, t in _sp}
STUFEN_PREIS = {fl: szenario(fl, True, delta={j: sum(einmal_roh(p, j, lambda e: id(e) in _sp_ids) for p in EINMAL) for j in J})
                for fl in ('realistisch', 'best')}


def _ohne_schwach(vz):
    """Zuschuss-Änderung je Jahr, wenn die schwach belegten Effekte (Planwert, Schätzung) einer Richtung entfallen
    (vz = +1 günstige, −1 ungünstige; K9)."""
    def nur(p):
        return lambda e: belegstaerke(p, e) in SCHWACH and vz * einmal_roh(p, 2032, lambda x: x is e) > 0
    return {j: sum(einmal_roh(p, j, nur(p)) for p in EINMAL) for j in J}


OHNE_SCHWACH_GUENSTIG = {fl: szenario(fl, True, delta=_ohne_schwach(1)) for fl in ('realistisch', 'best')}
OHNE_SCHWACH_UNGUENSTIG = {fl: szenario(fl, True, delta=_ohne_schwach(-1)) for fl in ('realistisch', 'best')}


def _delta_th07(fall):
    """Blockrest TH 07 nach eigenem Trend statt Blockrate (Prüfstein): Zuschuss-Änderung je Jahr, linear bis 2032."""
    rest, eig = TABELLE[fall][2]['TH 07']
    return {j: (eig - rest) * (j - 2027) / 5 for j in J}


TH07_EIGEN = {fl: szenario(fl, True, delta=_delta_th07(fl)) for fl in ('realistisch', 'best')}
KU_VARIANTEN = {'ein Jahr später (0/4/4/7/7)': {2028: 0, 2029: 4, 2030: 4, 2031: 7, 2032: 7},
                'ein Jahr früher (4/7/7/10/10)': {2028: 4, 2029: 7, 2030: 7, 2031: 10, 2032: 10},
                'sofort +10 ab 2028': {j: 10 for j in J}}
_ku = dict(PARAMETER['ku_gestuft'])
KU_EMPF = {}
for _n, _v in KU_VARIANTEN.items():
    PARAMETER['ku_gestuft'] = _v
    KU_EMPF[_n] = {fl: szenario(fl, True) for fl in ('realistisch', 'best')}
PARAMETER['ku_gestuft'] = _ku


def f(x, nd=1):
    if round(x, nd) == 0:
        x = 0.0
    return f'{x:,.{nd}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')


PRUEF_HINWEIS = _pruef_hinweis()


L = []
w = L.append
w('# Abschlussrechnung Teil D nach Regel B0 – VORLÄUFIG\n')
w('Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py`. Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. '
  f'Kapitelprodukte in wirkung.json: {len(KP)}. Hauptrechnung = Blocksumme (Niveau Plan 2027 + 5 Jahre Blocktrend) − belegte Posten '
  '− belegte Einmaleffekte (nach Plan-2027-Anteil im Block); keine Untergrenze. Die Lücke bleibt offen; keine unbelegten Maßnahmen.\n')
w('## 0 Stufen 2032 (Ergebnis / EK / KK höchstens)\n')
w('| Stufe | realistisch ohne KU | realistisch KU gestuft | Best Case ohne KU | Best Case KU gestuft |')
w('|---|---:|---:|---:|---:|')
for nst, F in (('1 nur belegte Posten', STUFE1), ('2 Hauptrechnung: zusätzlich belegte Einmaleffekte', FAELLE)):
    w(f'| {nst} | ' + ' | '.join(f'{f(F[k]["ergebnis"][2032])} / {f(F[k]["ek"][2032])} / {f(max(F[k]["kk"].values()))}'
                              for k in (('realistisch', False), ('realistisch', True), ('best', False), ('best', True))) + ' |')
w('\nEinmaleffekte bereinigen nur den Sprung: im linearen Block senken (oder erhöhen) sie den Trend 2032 genau um ihren Betrag, in TH 06/07 wirken '
  'sie über die Jahresrate (z. B. ÖPNV 2,18 Sprung → 3,8 im Jahr 2032). Beleg je Effekt, P bestätigt.\n')
w('## 1 Ergebnis, Eigenkapital und Kassenkredit (Stufe 2)\n')
w('| Fall | Größe | ' + ' | '.join(str(j) for j in J) + ' |')
w('|---|---|' + '---:|' * len(J))
for (fl, k), z in FAELLE.items():
    n = f'{"realistisch" if fl == "realistisch" else "Best Case"}, {"KU gestuft" if k else "ohne KU"}'
    for g, lab in (('ergebnis', 'Ergebnis'), ('ek', 'Eigenkapital 31.12.'), ('kk', 'Kassenkredit 31.12.')):
        w(f'| {n} | {lab} | ' + ' | '.join(f(z[g][j]) for j in J) + ' |')
w('\n## 2 Bereiche 2032 (ohne Personal, mit KU-Fall gleich): eigener Gruppentrend und Blockrest\n')
w('Regel B0 (DOKUPRAXIS, #407): Hauptrechnung = Summe je Block wie im Realszenario (Abschnitt 1). Bereiche mit Kapitel zeigen den eigenen '
  'Gruppentrend (Plan 2027 + 5 Jahre, Ist 2020–2025 um belegte Einmaleffekte bereinigt; TH 06/07 Jahresrate, übrige linear) minus '
  'belegte Posten (massnahme, entwicklung). Der Rest jedes Blocks steht als eigene Zeile. Die Zeilen ergeben zusammen genau die Hauptrechnung.\n')
r1, r2 = PARAMETER['raten']
w(f'Abstand = Zielpfad {f(100 * r2)} % je Jahr ab Plan 2027 − Wert 2032 (+ frei / − verbraucht). Kontrollwert = Summe `trend_2032` des '
  'Kapitels − belegte Posten (Kapitel rechnen teils ab Ist 2025 oder mit Umbuchungen zwischen Gruppen; nur Hinweis).\n')
w('| Bereich | Trend der Gruppe | Plan 2027 | 2032 realistisch | 2032 Best Case | Abstand real / best | Kontrollwert Kapitel real |')
w('|---|---|---:|---:|---:|---:|---:|')
(zr_, info, pr_r), (zb_, _, pr_b) = TABELLE['realistisch'], TABELLE['best']
tab = []
for name in sorted(zr_, key=lambda x: -zr_[x]['plan_2027']):
    a_, b_ = zr_[name], zb_[name]
    zp = a_['plan_2027'] + abs(a_['plan_2027']) * ((1 + r2) ** 5 - 1)
    kn = info.get(name)
    kt = (f'{f(kn[1], 2)} %/J' if kn[0] == 'Rate' else f'{f(kn[1], 2)} Mio./J') if kn else ('Wirkung gegen Blocktrend' if 'Übernahme' in name else 'Rest')
    row = {'bereich': name, 'trend': kt, 'plan_2027': a_['plan_2027'], 'real': a_['wert'], 'best': b_['wert'],
           'abstand': (zp - a_['wert'], zp - b_['wert']), 'kontrolle': a_.get('kontrolle')}
    tab.append(row)
    w(f'| {name} | {kt} | {f(row["plan_2027"])} | {f(row["real"])} | {f(row["best"])} | {f(row["abstand"][0])} / {f(row["abstand"][1])} | '
      + (f(row['kontrolle']) if row['kontrolle'] is not None else '') + ' |')
zr, zb = FAELLE[('realistisch', True)], FAELLE[('best', True)]
pr, pb = zr['personal'][2032], zb['personal'][2032]
p27 = M['SZ'][S][2027]['PERS'] - M['SZ'][S][2027]['P10']
q35 = p27 * (1 + r2) ** 5
w(f'| Personal (Querschnitt) | B1-a − Netto-Stopp T25 | {f(p27)} | {f(pr)} | {f(pb)} | {f(q35 - pr)} / {f(q35 - pb)} | |')
w('\nPrüfstein (B0): Blockrest gegen den eigenen Ist-Trend der übrigen Produkte des Blocks, 2032 realistisch:\n')
for bl, (rest, eig) in sorted(pr_r.items()):
    w(f'- {bl}: Rest {f(rest)}, eigener Trend der übrigen Produkte {f(eig)}, Unterschied {f(rest - eig)}'
      + (' (Blocksumme bleibt, Festlegung Koordinator 23.12.)' if bl == 'TH 06' else '')
      + (': ' + PRUEF_HINWEIS if bl == 'TH 01–05, 08, 09' else '')
      + (': mit der Korrektur beim Unterhaltsvorschuss (Blockrate TH 07) ist der Block günstiger als die Summe der eigenen Gruppentrends; '
         'als ungünstige Zeile in der Spanne' if bl == 'TH 07' and rest - eig < -0.5 else '') + '.')
_d = sum(r - e for r, e in pr_r.values())
w(f'- Zusammen {f(_d)}: so viel ungünstiger (+) bzw. günstiger (−) ist die Blocksumme als die Summe der eigenen Trends.')
_oe = OEPNV_IST.get('risiko_einzelraten', {})
if _oe:
    w(f"- Risiko ÖPNV (nur Risikoband, B0): Einzelrate 54711 {f(_oe['rate_prozent']['54711'])} %/J statt gemeinsamer Rate.")
_hr = {fl: FAELLE[(fl, True)] for fl in ('realistisch', 'best')}
_gs = PARAMETER['gebuehren_spanne']
# Eine Spannentabelle (Prüfung 23.12.): je Zeile Differenz zur Hauptrechnung 2032, getrennt nach ungünstig und günstig
SP_RECHNUNG = [('ÖPNV und Schülerbeförderung linear fortgeschrieben (Grenze, nicht Methode B0)', OEPNV_LINEAR, ''),
               ('TH 06 aus eigenen Gruppentrends, 24111 mit Anteil an der Gruppenrate („aus Teilen“)', AUS_TEILEN, 'c'),
               ('Blockrest TH 07 nach eigenem Trend statt Blockrate', TH07_EIGEN, ''),
               (f"ÖPNV allein {f(OEPNV_IST['risiko_einzelraten']['rate_prozent']['54711'])} %/J (Einzelraten je Produkt)", OEPNV_RISIKO, ''),
               (f"Einmaleffekte ohne die drei größten ({', '.join(TOP3)})", OHNE_TOP3, 'a'),
               ('Stufen streng: Preis- und Unterhaltsschritte im Trend (Schulen Unterhaltung und Energie)', STUFEN_PREIS, 'a'),
               ('Stufen streng: alle Stufen im Trend außer den Bausprüngen in den Rahmen (Schulen, Verwaltungsgebäude), nur einmalige Effekte bereinigt', STUFEN_ALLE, 'a'),
               ('ohne schwach belegte günstige Effekte (Planwert, Schätzung)', OHNE_SCHWACH_GUENSTIG, 'a')]
if abs(OHNE_SCHWACH_UNGUENSTIG['realistisch']['ergebnis'][2032] - _hr['realistisch']['ergebnis'][2032]) > 0.05:   # sonst gibt es keine
    SP_RECHNUNG.append(('ohne schwach belegte ungünstige Effekte (Planwert, Schätzung)', OHNE_SCHWACH_UNGUENSTIG, ''))
SP_RECHNUNG += [(f'Kreisumlage {n_}', d_, 'd') for n_, d_ in KU_EMPF.items()]
_diff = lambda d_, fl: d_[fl]['ergebnis'][2032] - _hr[fl]['ergebnis'][2032]


def _zuw_db(datei, j, art):
    k = PARAMETER['zuw_konten']
    c = sqlite3.connect(os.path.join(ROOT, 'db', datei + '.sqlite'))
    v, dok = c.execute("select sum(betrag_eur), group_concat(distinct dokument_id || ' S. ' || seite) from wert where ebene='konto' "
                       "and produkt_nr='61111' and art=? and jahr=? and sachkonto in (%s)" % ','.join('?' * len(k)), (art, j, *k)).fetchone()
    return v / 1e6, dok


def landeszuweisungen():
    """Sprünge der Landeszuweisungen im Ist, Trend 2025→2032, Risiko „ein Sprung bleibt aus“ (mit Zins), Finanzplan 2028–2030."""
    ist = {j: _zuw_db(d, j, 'Ergebnis') for j, d in PARAMETER['zuw_ist_db'].items()}
    k2 = PARAMETER['qa_korrektur']['K2_umbuchung_ist2020']
    spr = {}
    for j in PARAMETER['zuw_spruenge']:
        brutto = ist[j][0] - ist[j - 1][0]
        netto = brutto - (k2 if j == 2022 else 0.0)        # 2022: Umbuchung Landeserstattung in die Pauschale (K2)
        spr[str(j)] = {'brutto': round(brutto, 3), 'netto': round(netto, 3), 'beleg': f'{ist[j - 1][1]}; {ist[j][1]}'}
    plan27, plan30 = (_zuw_db('haushalt', 2027, 'Ansatz'), _zuw_db('haushalt', 2030, 'Finanzplanung'))
    stg = (ist[2025][0] - ist[2020][0] - k2) / 5             # lineare Steigung 2020–2025 mit K2 (wie Modell + Korrektur)
    trend32 = plan27[0] + 5 * stg
    netto = [v['netto'] for v in spr.values()]
    risiko = {}
    for n_, x in (('kleiner Sprung', min(netto)), ('großer Sprung', max(netto))):
        d_ = {fl: szenario(fl, True, delta={j: x * (j - 2027) / 5 for j in J}) for fl in ('realistisch', 'best')}
        risiko[n_] = {'sprung': round(x, 3), 'ohne_zins_2032': round(-x, 3), 'mit_zins_2032': round(_diff(d_, 'realistisch'), 3)}
    return {'inhalt': 'Auftragskostenpauschale 413101 und Ergänzungszuweisungen 411104–411106 (Produkt 61111, TH 10), Mio. EUR',
            'ist': {str(j): {'wert': round(v, 3), 'beleg': b} for j, (v, b) in ist.items()},
            'spruenge': spr,
            'trend': {'steigung_je_jahr': round(stg, 3), 'plan_2027': round(plan27[0], 3), 'wert_2032': round(trend32, 3),
                      'anstieg_ist_2025_bis_2032': round(trend32 - ist[2025][0], 3), 'anstieg_ab_plan_2027': round(5 * stg, 3),
                      'entspricht_spruengen': round(5 * stg / (sum(netto) / len(netto)), 2),
                      'beleg_plan_2027': plan27[1]},
            'risiko_ein_sprung_bleibt_aus': risiko,
            'finanzplan': {'plan_2027': round(plan27[0], 3), 'plan_2030': round(plan30[0], 3),
                           'anstieg_2027_bis_2030': round(plan30[0] - plan27[0], 3), 'je_jahr': round((plan30[0] - plan27[0]) / 3, 3),
                           'beleg': plan30[1]}}


LZ = landeszuweisungen()


def _rs_jahre():
    """Jahresreihe des Realszenarios nach B0 (ohne Maßnahmen, ohne KU): Ergebnis, EK und Kassenkredit zum Jahresende,
    Zinsen (Jahresmittel = im Ergebnis; Jahresende = Satz × Kassenkredit Ende), Kreisumlagepunkte für den Ausgleich des Jahres
    (Fehlbetrag mit Zins / Punktwert des Jahres)."""
    ek = M['ek_pfad']({2026: M['SZ'][S][2026]['ERG'], 2027: M['SZ'][S][2027]['ERG'], **RS_B0['ergebnis']})
    satz = M['A']['zins_kassenkredit']
    kk27 = max(0.0, (M['HH_RESTE_2025'] if PARAMETER['qa_korrektur']['K4_haushaltsreste_kk'] else 0.0)
               - M['inv_kasse_mehr'](2027) - M['PLAN_BESTAND'][2027])
    out = {'2027': {'ergebnis': round(M['SZ'][S][2027]['ERG'], 3), 'ek_jahresende': round(ek[2027], 3), 'kk_jahresende': round(kk27, 3),
                    'hinweis': 'Plan 2027 (Startjahr der Rechnung); Zinsen und Punkte erst ab 2028'}}
    for j in J:
        e = RS_B0['ergebnis'][j]
        out[str(j)] = {'ergebnis': round(e, 3), 'ek_jahresende': round(ek[j], 3), 'kk_jahresende': round(RS_B0['kk'][j], 3),
                       'zinsen_kk_jahresmittel': round(RS_B0['zins'][j], 3), 'zinsen_kk_jahresende': round(satz * RS_B0['kk'][j], 3),
                       'kreisumlage_punkte_fuer_ausgleich': round(max(0.0, -e) / M['punkt'](S, j), 1),
                       'punktwert': round(M['punkt'](S, j), 3)}
    return {'inhalt': 'Realszenario nach Methode B0, ohne Maßnahmen und ohne Kreisumlage, Mio. EUR; Zins '
                      f'{f(100 * satz)} % auf den ganzen Kassenkredit', 'jahre': out}


RS_JAHRE = _rs_jahre()


def _rs_csv():
    """Zeilen wie t19_szenarien.csv (Szenario „B0-real“): Blöcke aus B1-a, Einmaleffekte je Block heraus, K1 in TH 07,
    K2 bei den Deckungsmitteln, Zinsen aus dem Realszenario nach B0. Prüft, dass die Zeile das Ergebnis trifft."""
    zeilen = []
    for j in range(2026, 2033):
        d = M['SZ'][S][j]
        if j < 2028:
            zeilen.append(['B0-real', j, *(round(d[k], 3) for k in ('PERS', 'NS07', 'NS06', 'NSR', 'Z10X', 'KU', 'ZINS', 'ERG')), 'F'])
            continue
        ew = {b: _EWB[b][0][j] if b in _EWB else 0.0 for b in ('NS07', 'NS06', 'NSR')}
        k2 = zus_extra(j)
        ns07, ns06, nsr = d['NS07'] + ew['NS07'] - k1_uvg(j), d['NS06'] + ew['NS06'], d['NSR'] + ew['NSR']
        z10 = d['Z10X'] - k2
        zins, erg = RS_B0['zins'][j], RS_B0['ergebnis'][j]
        assert abs(-d['PERS'] + ns07 + ns06 + nsr + z10 - zins - erg - (-d['PERS'] + d['NS07'] + d['NS06'] + d['NSR'] + d['Z10X'] - d['ZINS'] - d['ERG'])) < 1e-6, j
        zeilen.append(['B0-real', j, round(d['PERS'], 3), round(ns07, 3), round(ns06, 3), round(nsr, 3), round(z10, 3), round(d['KU'], 3),
                       round(zins, 3), round(erg, 3), 'R'])
    return zeilen


with open(os.path.join(OUT, 't19_realszenario_b0.csv'), 'w', encoding='utf-8', newline='') as _fh:
    _cw = csv.writer(_fh, delimiter=';')
    _cw.writerow(['szenario', 'jahr', 'personal', 'jugend_ohne_personal', 'soziales_ohne_personal', 'uebrige_ohne_personal',
                  'deckungsmittel_th10', 'kreisumlage', 'zins_kassenkredit', 'ergebnis', 'kennzeichnung'])
    _cw.writerows(_rs_csv())


def _regeln_b0():
    """Regel je Block ab Plan 2027 nach B0 (aus den Zeilen B0-real) und die größten belegten Einmaleffekte je Block 2032."""
    z = {r[1]: r for r in _rs_csv()}
    regel = {'personal': {'art': 'Rate', 'wert': round((z[2032][2] / z[2027][2]) ** 0.2 - 1, 5)}}
    for i, k in ((3, 'jugend_ohne_personal'), (4, 'soziales_ohne_personal')):
        regel[k] = {'art': 'Rate', 'wert': round((z[2032][i] / z[2027][i]) ** 0.2 - 1, 5)}
    regel['uebrige_ohne_personal'] = {'art': 'Betrag je Jahr', 'wert': round((z[2032][5] - z[2027][5]) / 5, 4)}
    regel['jugend_ohne_personal']['hinweis'] = 'mit Korrektur Unterhaltsvorschuss (Rückgriff nach Ist, keine Modellersetzung)'
    top = {}
    for p_ in EINMAL:
        b = BLOCK.get(prod[p_]['th'], 'NSR')
        for e in EINMAL[p_]:
            top.setdefault(b, []).append([p_, int(e['jahr']), str(e.get('text') or e.get('beleg', ''))[:90], round(einmal_roh(p_, 2032, lambda x, e=e: x is e), 3)])
    return {'regel_ab_2027': regel,
            'einmaleffekte_2032_je_block': {b: round(_EWB[b][0][2032], 3) for b in _EWB},
            'groesste_einmaleffekte_2032': {b: sorted(v, key=lambda x: -abs(x[3]))[:3] for b, v in top.items()}}


def _empfindlichkeit_b0():
    """Dieselben Varianten wie Teil 6 (erzeuge_6.py, je Variante genau eine Annahme), gerechnet auf dem Realszenario nach B0:
    Abstand des Ergebnisses und des EK 2032 zum Realszenario nach B0. Dazu Landeszuweisungen (Varianten des Modells; die Umbuchung
    Ist 2020 (K2) gilt für alle Ist-Jahre vor 2022 und geht deshalb in den Ausgangswert jedes Trends ein) und Investitionen wie im Plan."""
    global S
    s_alt, ewb_alt = S, dict(_EWB)
    basis = (RS_B0['ergebnis'][2032], RS_B0['ek'][2032])
    zeilen = []
    k2 = PARAMETER['qa_korrektur']['K2_umbuchung_ist2020']
    zuw_ist = dict(M['ZUW_IST'])
    try:

        def zuw(v):
            def f():
                M['A']['zuweisung_trend'] = v
                PARAMETER['qa_korrektur']['K2_umbuchung_ist2020'] = 0.0
                M['ZUW_IST'].update({a: zuw_ist[a] + (k2 if a < 2022 else 0.0) for a in zuw_ist})
            return f

        def inv_plan():
            M['A']['investitionen'] = 'Plan'
        varianten = list(G['VARIANTEN']) + [(5, f'Landeszuweisungen {v}', zuw(v), 'a', None, None)
                                            for v in ('wie Plan', *M['ZUW_VARIANTEN'])] + [
            (8, 'Investitionen wie im Plan (ohne Bundesmittel statt Krediten)', inv_plan, 'a', None, None)]
        for nr, name, aend, s_, extra, leuna in varianten:
            G['zuruecksetzen']()
            PARAMETER['qa_korrektur']['K2_umbuchung_ist2020'] = k2
            M['ZUW_IST'].update(zuw_ist)
            if leuna is not None:
                M['A']['leuna_ku_ab2030_a'] = G['SICHER']['A']['leuna_ku_ab2030_a'] + leuna
            if aend:
                aend()
            M['SZ'] = {x: M['b1'](x, nsr_plan=M.get('_NSR_PLAN', False)) for x in 'abc'}
            S = s_
            _EWB.clear()
            x = lauf_real(extra=extra)
            zeilen.append({'annahme': nr, 'variante': name, 'delta_erg_2032': round(x['ergebnis'][2032] - basis[0], 2),
                           'delta_ek_2032': round(x['ek'][2032] - basis[1], 2)})
    finally:
        S = s_alt
        PARAMETER['qa_korrektur']['K2_umbuchung_ist2020'] = k2
        M['ZUW_IST'].update(zuw_ist)
        G['zuruecksetzen']()
        M['SZ'] = {x: M['b1'](x) for x in 'abc'}
        _EWB.clear()
        _EWB.update(ewb_alt)
    assert abs(lauf_real()['ergebnis'][2032] - basis[0]) < 1e-9
    return {'inhalt': 'Abstand zum Realszenario nach B0 2032 (Ergebnis −83,7) je Variante, ohne Maßnahmen und ohne KU, Mio. EUR; '
                      'Varianten wie Teil 6', 'zeilen': zeilen}


REGELN_B0 = _regeln_b0()
EMPF_B0 = _empfindlichkeit_b0()
_sub = {fl: _diff(SUBSTANZ, fl) for fl in ('realistisch', 'best')}
_rn = {k_: _diff(d_, 'realistisch') for k_, d_ in RAHMEN_NICHT.items()}
SP_FEST = [(n_, lo, hi, v) for n_, lo, hi, v in PARAMETER['spanne_qa']] + [
    ('Substanzerhalt nach V-02 nicht im Trend (nicht im Plan): V-02 Gebäude ab 3 und Schul-IT rund 1 bis bereinigte '
     'Erhaltungsschritte wieder im Trend (Straßen, Schulen Unterhaltung und IT)',
     min(_sub['realistisch'], -PARAMETER['substanz_untergrenze']), -PARAMETER['substanz_untergrenze'], 'a'),
] + [(f'Rahmen Bau {r_} nicht gehalten: ' + ' bis '.join(f'{n_} {f(-v)}' for n_, v in gp.items()) + ' (vor Zins), mit Zins',
       min(v for k_, v in _rn.items() if k_[0] == r_), max(v for k_, v in _rn.items() if k_[0] == r_), 'e')
      for r_, (_, gp) in RAHMEN.items()] + [
    ('Steigende Gebühren im Zuschusstrend (Ordnung 0,35; Bauaufsicht rund 0,25, geschätzt)', -sum(x[1] for x in _gs), -sum(x[1] for x in _gs), '')]


def spannentabelle():
    """Zeilen der Spannentabelle (Markdown), ungünstig zuerst, je Gruppe nach Größe."""
    rows = [(_diff(d_, 'realistisch'), f'| {n_}' + (f' [{v}]' if v else '') + f" | {f(_diff(d_, 'realistisch'))} / {f(_diff(d_, 'best'))} | "
             f"{f(d_['realistisch']['ergebnis'][2032])} / {f(d_['best']['ergebnis'][2032])} | {f(d_['realistisch']['ek'][2032])} / {f(d_['best']['ek'][2032])} |")
            for n_, d_, v in SP_RECHNUNG]
    rows += [((lo + hi) / 2, f'| {n_}' + (f' [{v}]' if v else '') + ' | ' + (f(lo) if lo == hi else f'{f(lo)} bis {f(hi)}') + ' | | |')
             for n_, lo, hi, v in SP_FEST]
    out = ['| Lesart | Differenz real / best | Ergebnis real / best | EK real / best |', '|---|---:|---:|---:|',
           f"| **Hauptrechnung (Blocksummen)** | 0 | **{f(_hr['realistisch']['ergebnis'][2032])} / {f(_hr['best']['ergebnis'][2032])}** | "
           f"{f(_hr['realistisch']['ek'][2032])} / {f(_hr['best']['ek'][2032])} |", '| *ungünstiger* | | | |']
    out += [r for x, r in sorted(rows) if x < 0] + ['| *günstiger* | | | |'] + [r for x, r in sorted(rows, reverse=True) if x >= 0]
    return out


SP_HINWEIS = ('Jede Zeile einzeln gegen die Hauptrechnung (Ergebnis 2032 mit KU; Zeilen mit Festwert nur realistisch, mit Zins). '
              'Nicht addieren: [a] überschneiden sich (gleiche Effekte), die größte gilt; [b] können sich überschneiden; '
              '[c] nicht miteinander addieren; [d] Alternativen; [e] überschneiden sich mit dem Substanzerhalt (Gebäude). Festlegung: Hauptrechnung bleibt Blocksumme.')
w('\n## Spanne und Empfindlichkeit (2032 mit KU)\n')
for r in spannentabelle():
    w(r)
w('\n' + SP_HINWEIS)
w('\n## 3 Wachstum und Überleitung (mit gestufter Kreisumlage)\n')
w(f'- Wachstum Zuschussbedarf TH 01–09 je Jahr ab Plan 2027 ({f(Z27)}), alles in einer Zahl: realistisch {f(100 * WACHSTUM["realistisch"], 2)} %, '
  f'Best Case {f(100 * WACHSTUM["best"], 2)} %.')
w(f"- Realszenario ohne Maßnahmen und ohne KU (Methode B0): {f(100 * RS_WACHSTUM, 2)} % je Jahr "
  f"(Ergebnis 2032 {f(RS_B0['ergebnis'][2032])}).")
w('- Eine Zählweise (Regel „Einsparung ist die Bremse“): alle Maßnahmen stecken in der Rate, kein Sparbündel zusätzlich. '
  'Nötig je Beginn (Rate ab Beginn auf den Zuschussbedarf des Vorjahres nach dem Realszenario, KU gestuft ab Beginn):\n')
w('| Beginn | nötig für Ausgleich 2032 | nötig für EK nie negativ | bei 3,5 %: Ergebnis 2032 | EK 2032 | Kassenkredit Ende 2032 |')
w('|---|---:|---:|---:|---:|---:|')
for _st, _v in EINE_BEGINN.items():
    _e = _v['noetig_ek_nie_negativ']
    w(f"| {_st} | {f(100 * _v['noetig_ausgleich_2032'], 2)} % | {'nicht erreichbar' if _e is None else f(100 * _e, 2) + ' %'} | "
      f"{f(_v['bei_3_5']['ergebnis_2032'])} | {f(_v['bei_3_5']['ek_2032'])} | {f(_v['bei_3_5']['kassenkredit_jahresende']['2032'])} |")
w('')
w('| Überleitung Ergebnis 2032 | realistisch | Best Case |')
w('|---|---:|---:|')
_ur, _ub = UEBERLEITUNG['realistisch'], UEBERLEITUNG['best']
w(f'| Realszenario (Methode B0) | {f(_ur[0])} | {f(_ub[0])} |')
for (n_, vr), (_, vb) in zip(_ur[1], _ub[1]):
    w(f'| {n_} | {f(vr)} | {f(vb)} |')
w(f'| **Hauptrechnung** | **{f(_ur[2])}** | **{f(_ub[2])}** |')
_e = RS_B0['einmal']
_b1a = M['SZ'][S][2032]['ERG']
_d = RS_OHNE_KORR['ergebnis'][2032] - _b1a
w(f"\n## 4 Realszenario nach Methode B0 (ohne Maßnahmen, ohne KU; Entscheidung des Auftraggebers 24.12.2026)\n")
w(f"- 2032: Ergebnis {f(RS_B0['ergebnis'][2032])}, EK {f(RS_B0['ek'][2032])}, Kassenkredit {f(RS_B0['kk'][2032])}; "
  f"Wachstum des Zuschussbedarfs TH 01–09 {f(100 * RS_WACHSTUM, 2)} % je Jahr ab Plan 2027.")
w(f"- Herleitung: B1-a #389 {f(_b1a)} → ohne die belegten Einmaleffekte {f(RS_OHNE_KORR['ergebnis'][2032])} "
  f"(Einmaleffekte {f(sum(_e.values()))}: TH 01–05, 08, 09 {f(_e.get('NSR', 0))}, TH 06 {f(_e.get('NS06', 0))}, TH 07 {f(_e.get('NS07', 0))}; "
  f"Zinsen {f(_d - sum(_e.values()))}) → mit den Prüfungskorrekturen wie in der Hauptrechnung {f(RS_B0['ergebnis'][2032])} "
  f"(Unterhaltsvorschuss, Umbuchung Ist 2020, Haushaltsreste 2025 im Kassenkredit; Zinsen eingerechnet). "
  'Startpunkt und Methode 0, weil B1-a schon Plan 2027 + Blocktrend rechnet. Die Hauptrechnung hängt nicht am Ergebnis des Realszenarios; '
  'nur der Startwert der Überleitung ändert sich.')
w(f'\n- Abgleich: Blocktrend ohne Posten + Personal ohne Netto-Stopp = Realszenario 2032 (Rest {f(ABGLEICH_2032, 2)}).')
w('- Substanzerhalt: Die Erhaltungsschritte bei Straßen und Schulen (Unterhaltung, IT) sind als Einmaleffekte aus dem Trend '
  'bereinigt; der Anstieg steckt also nicht mehr im Trend. Die Einzelmaßnahmen am Bau hält der Kreis mit festen Rahmen (Vorgabe des Kreises, '
  'getrennt vom Trend; Posten 2032: ' + ', '.join(f'{n_} {f(_anteil(x, "realistisch", 2032) * -1)}' for n_, (x, _) in RAHMEN.items())
  + '). Den Bedarf nach V-02 (nicht im Plan, daher kein Posten) und das Risiko, dass ein Rahmen nicht gehalten wird, '
  'zeigt die Spanne als ungünstige Seite.')
w('- Kreisumlage gestuft +4/+7/+10 ab 2028; Zins 3 % auf den ganzen Kassenkredit; Investitionsvariante wie Abschlussrechnung.')
_lz = LZ
w('\n## Landeszuweisungen nach Trend (Auftragskostenpauschale und Ergänzungszuweisungen, Produkt 61111)\n')
w('- Ist: ' + ', '.join(f"{j} {f(v['wert'])} ({v['beleg']})" for j, v in _lz['ist'].items()) + '.')
w('- Sprünge: ' + '; '.join(f"{j} +{f(v['brutto'])}" + (f" (netto +{f(v['netto'])} ohne die Umbuchung der Landeserstattung)" if v['netto'] != v['brutto'] else '')
                         for j, v in _lz['spruenge'].items()) + '; dazwischen je rund +1.')
w(f"- Trend (linear 2020–2025, mit Korrektur Ist 2020): +{f(_lz['trend']['steigung_je_jahr'])} je Jahr ab Plan 2027 ({f(_lz['trend']['plan_2027'])}), "
  f"2032 {f(_lz['trend']['wert_2032'])}; Anstieg ab Plan 2027 {f(_lz['trend']['anstieg_ab_plan_2027'])}, ab Ist 2025 {f(_lz['trend']['anstieg_ist_2025_bis_2032'])}. "
  f"Das entspricht rund {f(_lz['trend']['entspricht_spruengen'], 1)} Sprüngen der Größe 2022/2024.")
w('- Risiko „ein Sprung bleibt aus“ (Ergebnis 2032): ' + '; '.join(f"{n_} {f(v['ohne_zins_2032'])} ohne, {f(v['mit_zins_2032'])} mit Zins"
                                                              for n_, v in _lz['risiko_ein_sprung_bleibt_aus'].items()) + '.')
w(f"- Finanzplan zum Vergleich: Plan 2027 {f(_lz['finanzplan']['plan_2027'])}, 2030 {f(_lz['finanzplan']['plan_2030'])} "
  f"(+{f(_lz['finanzplan']['je_jahr'], 2)} je Jahr; {_lz['finanzplan']['beleg']}).")
w('\n## Belegte Einmaleffekte mit Belegstärke\n')
w('| Produkt | Jahr | Sprung im Ist | Typ | Belegstärke | Wirkung 2032 auf den Trend | Beleg |')
w('|---|---:|---:|---|---|---:|---|')
for _p in sorted(EINMAL):
    for _e in EINMAL[_p]:
        w(f"| {_p} | {_e['jahr']} | {f(float(_e['mio']), 3)} | {_e.get('typ', '')} | {belegstaerke(_p, _e)} | "
          f"{f(einmal_roh(_p, 2032, lambda x, e=_e: x is e), 2)} | {str(_e.get('beleg', '')).replace('|', '/')} |")
w('\nBelegstärke ohne Angabe im Kapitel: die in der Prüfung als schwach eingestuften Belege fest (ÖPNV-Planwerte, Ukraine-Wechsel, Energie Schulen), '
  'sonst „Kontozeile“, wenn ein Konto genannt ist, sonst „Ist“. Ohne schwach belegte ungünstige Effekte: es gibt keine.')
w('\n## Bekannte Basisabweichungen (Korrektur mit dem gesammelten Basisstand)\n')
for t in PARAMETER['basis_korrekturen_offen']:
    w(f'- {t}')
# Gesprächsseite (Auftrag P 23.12. 17:04): Kurzfassung aus denselben Werten, ersetzt FRAGEN_CHRISTIAN_ungeprueft.md im Projektordner
_B = {'ausgleich': EINE_BEGINN['2028']['noetig_ausgleich_2032'], 'mit_ek': EINE_BEGINN['2028']['noetig_ek_nie_negativ']}
_ar, _ab = FAELLE[('realistisch', True)], FAELLE[('best', True)]
_a0, _b0 = FAELLE[('realistisch', False)], FAELLE[('best', False)]
_neg = lambda z: next((str(j) for j in J if z['ek'][j] < 0), 'nie')
GS = ['# Abschlussrechnung Teil D – Kurzfassung für das Gespräch (vorläufig)\n',
      'Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py` (Stand des Repos). Mio. EUR des jeweiligen Jahres. Maßnahmen: '
      'belegte Kapitelposten (darunter feste Rahmen für Einzelmaßnahmen am Bau), Personal-Stopp T25, Übernahmen Kultur, stufenweiser Abbau '
      'freiwilliger Zuschüsse und Sachmittel. Kreisumlage (KU) gestuft +4/+4/+7/+7/+10 Punkte 2028–2032. Herleitung: ABSCHLUSS_D_VORLAEUFIG.md.\n',
      '## Hauptzahl 2032\n', '| | Ergebnis | Eigenkapital | Kassenkredit höchstens | EK erstmals negativ |', '|---|---:|---:|---:|---|',
      f"| realistisch, mit KU | **{f(_ar['ergebnis'][2032])}** | {f(_ar['ek'][2032])} | {f(max(_ar['kk'].values()))} | {_neg(_ar)} |",
      f"| Best Case, mit KU | **{f(_ab['ergebnis'][2032])}** | {f(_ab['ek'][2032])} | {f(max(_ab['kk'].values()))} | {_neg(_ab)} |",
      f"| ohne KU (real / Best) | {f(_a0['ergebnis'][2032])} / {f(_b0['ergebnis'][2032])} | {f(_a0['ek'][2032])} / {f(_b0['ek'][2032])} | "
      f"{f(max(_a0['kk'].values()))} / {f(max(_b0['kk'].values()))} | {_neg(_a0)} / {_neg(_b0)} |",
      '\n## Spanne und Empfindlichkeit (2032 mit KU)\n']
GS += spannentabelle() + ['\n' + SP_HINWEIS]
GS += ['\n## Wachstum des Zuschussbedarfs TH 01–09 je Jahr ab Plan 2027 (eine Zählweise: alles in einer Zahl, mit KU)\n',
       f"- Hauptrechnung: {f(100 * WACHSTUM['realistisch'])} % realistisch, {f(100 * WACHSTUM['best'])} % Best Case.",
       f"- Nötig für den Ausgleich 2032: {f(100 * _B['ausgleich'])} %; damit auch das EK nie negativ wird: {f(100 * _B['mit_ek'])} % (Beginn 2028, Basis Realszenario nach B0).",
       f"- Zielpfad 3,5 % ergibt 2032 rund {f(Z27 * 1.035 ** 5)} (Plan 2027 {f(Z27)}).",
       '\n## Abstand zum Zielpfad 3,5 % im Jahr 2032 (ohne Personal; + frei / − verbraucht; realistisch / Best Case)\n',
       '| Bereich | realistisch | Best Case |', '|---|---:|---:|']
GS += [f"| {r['bereich']} | {f(r['abstand'][0])} | {f(r['abstand'][1])} |" for r in sorted(tab, key=lambda r: r['abstand'][0])]
GS += [f'| Personal (Querschnitt) | {f(q35 - pr)} | {f(q35 - pb)} |',
       f"\n## Überleitung vom Realszenario nach B0 ({f(UEBERLEITUNG['realistisch'][0])})\n", '| Schritt | realistisch | Best Case |', '|---|---:|---:|']
GS += [f'| {n_} | {f(vr)} | {f(vb)} |' for (n_, vr), (_, vb) in zip(UEBERLEITUNG['realistisch'][1], UEBERLEITUNG['best'][1])]
GS += [f"| **Ergebnis** | **{f(UEBERLEITUNG['realistisch'][2])}** | **{f(UEBERLEITUNG['best'][2])}** |",
       f"\n- 1 Hebesatzpunkt KU: {' · '.join(f'{j} {f(M['punkt'](S, j))}' for j in J)}."]
with open(os.path.join(OUT, 'GESPRAECH_ABSCHLUSS_D.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(GS) + '\n')
with open(os.path.join(OUT, 'ABSCHLUSS_D_VORLAEUFIG.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
with open(os.path.join(OUT, 't19_abschluss_d.json'), 'w', encoding='utf-8') as fh:
    json.dump({'status': 'vorläufig, Rahmen', 'kapitelpfade': len(KP),
               'faelle': {f'{fl}|{"ku" if k else "ohne_ku"}': {g: {str(j): round(z[g][j], 3) for j in J} for g in ('ergebnis', 'ek', 'kk')}
                          for (fl, k), z in FAELLE.items()},
               'bereiche_2032': [{k: (round(v, 3) if isinstance(v, float) else [round(x, 3) for x in v] if isinstance(v, tuple) else v)
                                  for k, v in r.items()} for r in tab],
               'abgleich_2032': round(ABGLEICH_2032, 3),
               'wachstum': {k: round(v, 5) for k, v in WACHSTUM.items()},
               'eine_zaehlweise': {
                   'bezug': EINE_BEZUG,
                   'realszenario_ohne_massnahmen': {
                       'inhalt': 'Realszenario nach Methode B0 (Entscheidung 24.12.2026): B1-a ohne Maßnahmen und KU, ohne die belegten '
                                 'Einmaleffekte, mit den Prüfungskorrekturen; Wachstum Plan 2027 → 2032',
                       'wachstum': round(RS_WACHSTUM, 4), 'ergebnis_2032': round(RS_B0['ergebnis'][2032], 4),
                       'ek_2032': round(RS_B0['ek'][2032], 4), 'kk_2032': round(RS_B0['kk'][2032], 4),
                       'herleitung_2032': {'b1a': round(M['SZ'][S][2032]['ERG'], 4),
                                           'ohne_einmaleffekte': round(RS_OHNE_KORR['ergebnis'][2032], 4),
                                           'mit_korrekturen': round(RS_B0['ergebnis'][2032], 4)}},
                   'hauptrechnung': {'inhalt': 'mit allen belegten Maßnahmen (Kapitelposten, Einmaleffekte, Personal-Stopp T25, Übernahmen), '
                                               'mit gestufter Kreisumlage ab 2028; Wachstum Plan 2027 → 2032',
                                     **{fl: {'wachstum': round(WACHSTUM[fl], 5), 'ergebnis_2032': round(FAELLE[(fl, True)]['ergebnis'][2032], 3),
                                             'ek_2032': round(FAELLE[(fl, True)]['ek'][2032], 3)} for fl in ('realistisch', 'best')}},
                   'noetig_je_beginn': EINE_BEGINN},
               'landeszuweisungen_spruenge': LZ,
               'realszenario_b0_jahre': RS_JAHRE,
               'realszenario_b0_regeln': REGELN_B0, 'empfindlichkeit_b0': EMPF_B0,
               'realszenario_b0_2032': {g: round(RS_B0[g][2032], 3) for g in ('ergebnis', 'ek', 'kk')},
               'ueberleitung_2032': {k: {'start': round(v[0], 3), 'zeilen': [[n, round(x, 3)] for n, x in v[1]], 'ende': round(v[2], 3)} for k, v in UEBERLEITUNG.items()}, 'basis_korrekturen_offen': PARAMETER['basis_korrekturen_offen']},
              fh, ensure_ascii=False, indent=1)
print('Abschluss D (Rahmen):', {f'{fl} {"ku" if k else "ohne"}': round(z['ergebnis'][2032], 1) for (fl, k), z in FAELLE.items()},
      '| Abgleich', round(ABGLEICH_2032, 2))
