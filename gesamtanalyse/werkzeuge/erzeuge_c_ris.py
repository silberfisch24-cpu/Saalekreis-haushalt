#!/usr/bin/env python3
"""T30 – Teil C „Risiken der Finanzplanung bis 2032“ (Sonderkapitel C-RIS): Grafiken und Anhang C.

Rechnet nichts neu: liest die gemergten Ausgaben von T30 (analysen/risiken/out: t30_daten.json, risikoregister.csv)
und T19 (analysen/szenarien/out/t19_szenarien.csv für Plan B0, t19_realszenario_b0.csv für das Realszenario nach
Methode B0, t19_abschluss_d.json für die Landeszuweisungen). Die Seitentexte C-RIS_1, C-RIS_3 und C-RIS_4 sind von Hand geschrieben
(Kernaussagen, Tabellen ≤ 6 Zeilen) und spiegeln die Abschnitte des Anhangs (DOKUPRAXIS A5/A6).

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_c_ris.py
Schreibt
  - gesamtanalyse/C_risiken_szenarien/grafiken/C-RIS_1.svg  Fehlbetrag 2032 je Fall
  - gesamtanalyse/C_risiken_szenarien/grafiken/C-RIS-4_1.svg  Eigenkapital 2027–2032 je Fall
  - gesamtanalyse/C_risiken_szenarien/grafiken/AH-C_1–3.svg   Anhang: Landeszuweisungen, Verlauf je Gruppe, Treffsicherheit
  - gesamtanalyse/anhang/AH-C_risiken.md                   Anhang C (Register, Rechenweg, Belege)
Lesefassung:  python3 -I gesamtanalyse/werkzeuge/erzeuge_pdf.py --sonder C-RIS
"""
import csv
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

GA = REPO / 'gesamtanalyse'
GRAF = GA / 'C_risiken_szenarien' / 'grafiken'
D = json.load(open(REPO / 'analysen/risiken/out/t30_daten.json', encoding='utf-8'))
REG = list(csv.DictReader(open(REPO / 'analysen/risiken/out/risikoregister.csv', encoding='utf-8'), delimiter=';'))
T19 = {(r['szenario'], int(r['jahr'])): r for datei in ('t19_szenarien.csv', 't19_realszenario_b0.csv')
       for r in csv.DictReader(open(REPO / 'analysen/szenarien/out' / datei, encoding='utf-8'), delimiter=';')}
REAL = 'B0-real'   # Realszenario nach Methode B0 (Entscheidung 24.12.2026)
LZ = json.load(open(REPO / 'analysen/szenarien/out/t19_abschluss_d.json', encoding='utf-8'))['landeszuweisungen_spruenge']

# ---------------------------------------------------------------------------
# 1 Grafiken
# ---------------------------------------------------------------------------
F, EK = D['faelle_luecke'], D['eigenkapital']
REGD = {r['id']: r for r in REG}
v = lambda k, j=2032: F[k][str(j)]

# 1 Lücke 2032 je Fall (Stapel: Plan, Realszenario-Aufschlag, Fortführung, erhöhte Risiken)
plan, real, fort, ung = v('Plan (Finanzplanung)'), v('Realszenario'), v('Realszenario + Fortführung'), v('ungünstig')
s = g.Svg(f'Mit allen zusätzlichen Risiken fehlen 2032 bis zu rund {ung:.0f} Mio. EUR', 'Fehlbetrag 2032 je Fall in Mio. EUR', h=190)
x = g.balken_h(s, [
    dict(label='Finanzplanung', wert=plan, farbe=g.IST),
    dict(label='Realszenario', wert=real, farbe=g.IST, teile=[(real - plan, g.SCHLECHT)]),
    dict(label='+ Fortführung', wert=fort, farbe=g.IST, teile=[(fort - real, g.SCHLECHT_HELL), (real - plan, g.SCHLECHT)]),
    dict(label='ungünstig', wert=ung, farbe=g.IST, teile=[(ung - fort, '#f0b48a'), (fort - real, g.SCHLECHT_HELL), (real - plan, g.SCHLECHT)]),
], oben=24, links=150, zeile=30, nk=0, schritt=20)
g.legende(s, 150, 178, [('Plan', g.IST, 'flaeche'), ('Trend und Zinsen', g.SCHLECHT, 'flaeche'),
                        ('politische Fortführung', g.SCHLECHT_HELL, 'flaeche'), ('Risiken von außen', '#f0b48a', 'flaeche')])
s.schreibe(GRAF / 'C-RIS_1.svg')

# 3 Eigenkapital 2027–2032 je Fall
jahre = list(range(2027, 2033))
ek0 = 89.7
reihen = [dict(name='Plan', werte={2027: ek0, **{int(j): w for j, w in EK['Plan (Finanzplanung)'].items()}}, farbe=g.IST, strich=g.STRICH_PLAN, beschriftung='letzter'),
          dict(name='Real', werte={2027: ek0, **{int(j): w for j, w in EK['Realszenario'].items()}}, farbe=g.SCHLECHT, beschriftung='letzter'),
          dict(name='+ Fortf.', werte={2027: ek0, **{int(j): w for j, w in EK['Realszenario + Fortführung'].items()}}, farbe='#e08a50', beschriftung='letzter'),
          dict(name='ungünstig', werte={2027: ek0, **{int(j): w for j, w in EK['ungünstig'].items()}}, farbe='#8a3500', strich='2 3', beschriftung='letzter')]
s = g.Svg(f'In jedem Fall ist das Eigenkapital spätestens Ende {max(D["ek_negativ_ab"].values())} aufgebraucht', 'Eigenkapital zum 31.12., Mio. EUR', h=240)
x, y = g.linien(s, reihen, jahre, vmin=-550, vmax=100, schritt=100, oben=15, unten=215, links=70, rechts=600, nk=0)
s.linie(70, y(0), 620, y(0), g.TEXT, 1.2)
s.schreibe(GRAF / 'C-RIS-4_1.svg')

# Anhang 1: Landeszuweisungen – Ist in Sprüngen, Realszenario gleichmäßig, Finanzplanung flach
jl = list(range(2020, 2033))
lz_ist = {int(j): v['wert'] for j, v in LZ['ist'].items()}
p27, st, fp30, fpj = LZ['trend']['plan_2027'], LZ['trend']['steigung_je_jahr'], LZ['finanzplan']['plan_2030'], LZ['finanzplan']['je_jahr']
lz_plan = {j: (p27 + (fp30 - p27) * (j - 2027) / 3 if j <= 2030 else fp30 + fpj * (j - 2030)) for j in range(2027, 2033)}
lz_real = {j: p27 + st * (j - 2027) for j in range(2027, 2033)}
s = g.Svg('Das Land erhöhte bisher in Sprüngen; das Realszenario setzt den Anstieg gleichmäßig an',
          'Auftragskostenpauschale und Ergänzungszuweisungen, Mio. EUR', h=240)
g.linien(s, [dict(name='Ist', werte=lz_ist, farbe=g.IST, beschriftung='letzter'),
             dict(name='Plan', werte=lz_plan, farbe=g.IST, strich=g.STRICH_PLAN, beschriftung='letzter'),
             dict(name='Realszenario', werte=lz_real, farbe=g.SCHLECHT, beschriftung='letzter')],
         jl, vmin=20, vmax=80, schritt=10, oben=15, unten=215, links=70, rechts=600, nk=0)
s.schreibe(GRAF / 'AH-C_1.svg')

# Anhang 2: Verlauf der drei Gruppen 2028–2032 (obere Werte, ohne Zins; Risiken von außen ohne einmaligen Darlehensausfall)
gs = lambda gr: {j: sum(float(r[f'oben_{j}']) for r in REG if r['gruppe'] == gr and r['id'] != 'E7') for j in range(2028, 2033)}
s = g.Svg('Die Risiken von außen wachsen bis 2032 am stärksten, vor allem durch das Land',
          'Mehrbelastung des Jahresergebnisses je Gruppe, obere Werte ohne Zins, Mio. EUR', h=230)
g.linien(s, [dict(name='im Realszenario', werte=gs('A'), farbe=g.SCHLECHT, beschriftung='letzter'),
             dict(name='von außen', werte=gs('E'), farbe='#e08a50', beschriftung='letzter'),
             dict(name='politisch', werte=gs('P'), farbe=g.IST, beschriftung='letzter')],
         list(range(2028, 2033)), vmin=0, vmax=60, schritt=10, oben=15, unten=205, links=70, rechts=560, nk=0)
s.schreibe(GRAF / 'AH-C_2.svg')

# Anhang 3: Treffsicherheit – Aufwendungen Ist über der Finanzplanung, die ein bis drei Jahre vorher aufgestellt wurde
TREFF = [('Plan 2020 → Ist 2022', 360.2, 374.7), ('Plan 2020 → Ist 2023', 363.2, 395.7), ('Plan 2023 → Ist 2024', 419.5, 433.9),
         ('Plan 2023 → Ist 2025', 423.1, 470.8), ('Plan 2024 → Ist 2025', 442.2, 470.8)]
s = g.Svg('Gegenüber der Finanzplanung zwei bis drei Jahre vorher lagen die Aufwendungen jedes Mal höher',
          'Aufwendungen Ist minus Finanzplanung, Mio. EUR (Finanzplanung aufgestellt 2020, 2023, 2024)', h=200)
g.balken_h(s, [dict(label=n, wert=i - pl, farbe=g.SCHLECHT) for n, pl, i in TREFF], oben=24, links=170, zeile=28, nk=0, schritt=10)
s.schreibe(GRAF / 'AH-C_3.svg')

# ---------------------------------------------------------------------------
# 2 Anhang C
# ---------------------------------------------------------------------------
de = lambda x, n=1: f'{x:,.{n}f}'.replace(',', 'X').replace('.', ',').replace('X', '.').replace('-', '−')
J = [2028, 2029, 2030, 2031, 2032]
# Abstand Realszenario minus Plan ohne Kreisumlage (Schlüsselzuweisung in beiden gleich) [R], für Abschnitt 8
OHNE_KU = {j: (float(T19[('B0', j)]['ergebnis']) - float(T19[(REAL, j)]['ergebnis']))
           - (float(T19[('B0', j)]['kreisumlage']) - float(T19[(REAL, j)]['kreisumlage'])) for j in J}
FN = {'Plan (Finanzplanung)': 'Finanzplanung', 'Realszenario': 'Realszenario',
      'Realszenario + Fortführung': 'mit Fortführung politischer Leistungen', 'ungünstig': 'dazu alle Risiken von außen'}
GR = {'A': 'Im Realszenario enthalten', 'E': 'Risiken von außen', 'P': 'Politische Risiken'}
sp = lambda lo, hi: de(hi) if abs(lo - hi) < 0.05 else f'{de(lo)}–{de(hi)}'
L = ['---', 'id: AH-C', 'teil: AH', 'titel: Anhang B-2 – Zusätzliche Risiken bis 2032', 'dient: C-RIS', 'status: vorläufig abgeschlossen', '---', '',
     '# Anhang B-2 – Zusätzliche Risiken bis 2032', '',
     'Der Anhang belegt die Zahlen von B-2 für Leser, die nachrechnen wollen. Jeder Abschnitt beginnt mit seiner Frage und seinem Ergebnis. Beträge in Mio. EUR im Preisstand des jeweiligen Jahres; „Wirkung“ heißt Mehrbelastung des Jahresergebnisses.', '',
     '## 1 Fehlbetrag, Eigenkapital und Kassenkredit je Fall', '',
     'Wie entwickeln sich die vier Fälle bis 2032? In jedem Fall ist das Eigenkapital spätestens Ende 2030 aufgebraucht; der Kassenkredit steigt bis 2032 auf 184 bis ' + f'{D["kassenkredit_je_fall"]["ungünstig"]["2032"]:.0f}' + ' Mio. EUR.', '',
     '| Fehlbetrag | Ansatz 2026 | Plan 2027 | ' + ' | '.join(map(str, J)) + ' | Summe 2028–2032 |', '|---|' + '---:|' * 8]
for k, v in D['faelle_luecke'].items():
    L.append(f'| {FN[k]} | 38,1 | 35,0 | ' + ' | '.join(de(v[str(j)]) for j in J) + f' | {de(sum(v[str(j)] for j in J))} |')
L += ['', 'Bis 2027 sind alle Fälle gleich: Das Realszenario setzt erst ab 2028 vom Plan ab.[^q1]', '',
      '| Eigenkapital 31.12. | 2027 | ' + ' | '.join(map(str, J)) + ' | negativ ab |', '|---|' + '---:|' * 6 + '---|']
for k, v in D['eigenkapital'].items():
    L.append(f'| {FN[k]} | 89,7 | ' + ' | '.join(de(v[str(j)]) for j in J) + f' | {D["ek_negativ_ab"][k]} |')
L += ['', '| Kassenkredit 31.12. | ' + ' | '.join(map(str, J)) + ' | Höchststand | Mehrzins 2032 +1 / +2 Punkte |', '|---|' + '---:|' * 5 + '---:|---:|']
for k, v in D['kassenkredit_je_fall'].items():
    hj = max(J, key=lambda j: v[str(j)]); zp = D['zins_plus_je_fall'][k]
    L.append(f'| {FN[k]} | ' + ' | '.join(de(v[str(j)]) for j in J) + f' | {de(v[str(hj)])} ({hj}) | {de(zp["1"]["2032"])} / {de(zp["2"]["2032"])} |')
L += ['', 'Höherer Zins trifft nur, wer Kassenkredit hat. Plan und Realszenario aus dem Modell (Kassenkredit je Szenario); bei Fortführung und im ungünstigen Fall erhöhen die zusätzlichen Fehlbeträge samt Zins den Kassenkredit des Realszenarios [A]. Mehrzins auf den mittleren Kassenkredit des Jahres; im ungünstigen Fall ist +1 Punkt schon enthalten.[^q1]']
BL = [('personal', 'Personal', -1), ('jugend_ohne_personal', 'Jugend ohne Personal', 1), ('soziales_ohne_personal', 'Soziales ohne Personal', 1),
      ('uebrige_ohne_personal', 'übrige Bereiche ohne Personal', 1), ('zins_kassenkredit', 'Zinsen Kassenkredit', -1)]
L += ['', '| Block (Aufwand bzw. Zuschussbedarf) | Plan 2027 | Plan 2032 | Realszenario 2032 | Anstieg Plan | Anstieg Realszenario | Anteil im Plan |', '|---|---:|---:|---:|---:|---:|---:|']
for f, n, vz in BL:
    b27, p32, a32 = (abs(float(T19[(s, j)][f])) for s, j in (('B0', 2027), ('B0', 2032), (REAL, 2032)))
    ant = f'{(p32 - b27) / (a32 - b27) * 100:.0f} %' if a32 != b27 else '–'
    L.append(f'| {n} | {de(b27)} | {de(p32)} | {de(a32)} | {de(p32 - b27)} | {de(a32 - b27)} | {ant} |')
L += ['', 'Plan 2031/2032 fortgeschrieben; Anteil im Plan = wie viel vom Anstieg des Realszenarios der Plan aufnimmt.[^q1]', '',
      '![Das Land erhöhte bisher in Sprüngen; das Realszenario setzt den Anstieg gleichmäßig an](../C_risiken_szenarien/grafiken/AH-C_1.svg)[^q8]', '',
      '**Fortschreibung der Landeszuweisungen [R][A]:** Kosten und Landeszuweisungen werden nach demselben Verlauf fortgeschrieben; Einnahmen, die an Fälle gebunden sind, und Gebühren nicht. Auftragskostenpauschale und Ergänzungszuweisungen stiegen von '
      + f'{de(LZ["ist"]["2020"]["wert"])} (2020, vorläufiges Ergebnis laut Entwurf Haushalt 2022) auf {de(LZ["ist"]["2025"]["wert"])} Mio. EUR (2025, vorläufig), nicht gleichmäßig, sondern in Sprüngen: '
      + f'2022 um {de(LZ["spruenge"]["2022"]["netto"])} (netto) und 2024 um {de(LZ["spruenge"]["2024"]["netto"])} Mio. EUR. Weil offen ist, wann das Land das nächste Mal erhöht, setzt das Realszenario den Anstieg gleichmäßig an: ab 2028 den Plan 2027 ({de(LZ["trend"]["plan_2027"])}) plus '
      + f'{de(LZ["trend"]["steigung_je_jahr"])} Mio. EUR je Jahr an (Ist 2020 um die erst ab 2022 enthaltene Landeserstattung bereinigt); bis 2032 sind das {de(LZ["trend"]["anstieg_ab_plan_2027"])} Mio. EUR, etwa {de(LZ["trend"]["entspricht_spruengen"])} Sprünge in fünf Jahren wie bisher alle zwei bis drei Jahre. '
      + f'Die Finanzplanung rechnet nur mit {de(LZ["finanzplan"]["je_jahr"], 2)} Mio. EUR je Jahr. Die Schlüsselzuweisung folgt der Steuerkraft der Gemeinden und bleibt beim Plan.[^q8]', '',
      '| Landeszuweisungen | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | Plan 2027 | Realszenario 2032 |', '|---|' + '---:|' * 8,
      '| Auftragskostenpauschale und Ergänzungszuweisungen | ' + ' | '.join(de(LZ['ist'][str(j)]['wert']) for j in range(2020, 2026))
      + f' | {de(LZ["trend"]["plan_2027"])} | {de(LZ["trend"]["wert_2032"])} |', '',
      'Kommen die Sprünge so oft wie bisher, bleibt der Fehlbetrag 2032 etwa gleich; nur das Eigenkapital der Zwischenjahre verschiebt sich. Bleibt bis 2032 ein Sprung aus, fehlen 2032 rund '
      + f'{-LZ["risiko_ein_sprung_bleibt_aus"]["kleiner Sprung"]["mit_zins_2032"]:.0f} Mio. EUR mit Zins; das ist die untere Spanne des Risikos „Land erhöht nicht wie bisher“. Bleibt die Erhöhung ganz aus, ist das die obere Spanne (bis rund 19 ohne Zins).[^q11]', '',
      '## 2 Risikoregister {.quer}', '',
      'Welche Risiken gibt es, wie wahrscheinlich sind sie und wer entscheidet? Die Tabelle nennt alle ' + f'{len(REG)}' + ' Risiken, in drei Gruppen. Was schon im Realszenario steckt, zählt außerhalb nicht noch einmal.', '',
      '**Wahrscheinlichkeit:** hoch = schon eingetreten, seit mindestens fünf Jahren stabil oder vom Kreistag in gleicher Lage schon so entschieden; mittel = Ursache belegt, Eintritt hängt von Dritten ab (Land, Bund, Tarifparteien, Gemeinden, Beteiligungen); niedrig = nur wenn mehrere ungünstige Umstände zusammenkommen.', '',
      '| Risiko | im Realszenario | Wahrscheinlichkeit | Wirkung 2032 | Summe 2028–2032 | Wer entscheidet wann? |', '|---|---|---|---:|---:|---|']
for g in 'AEP':
    L.append(f'| **{GR[g]}** | | | | | |')
    for r in [x for x in REG if x['gruppe'] == g]:
        lo, hi = float(r['unten_2032']), float(r['oben_2032'])
        w = sp(lo, hi) if (lo or hi) else ('2029: 10,0 einmalig' if r['id'] == 'E7' else 'ohne Betrag')
        s = sp(float(r['summe_2028_2032_unten']), float(r['summe_2028_2032_oben'])) if float(r['summe_2028_2032_oben']) else '–'
        L.append(f'| {r["risiko"]} | {r["im_realszenario"]} | {r["wahrscheinlichkeit"]} | {w} | {s} | {r["entscheidung"] or "–"} |')
L += ['', 'Untere Werte: belegte Mindestwirkung bzw. Beendigung der Leistung; obere Werte: voller Eintritt bzw. Fortführung. Die Gruppe „im Realszenario“ zerlegt den Abstand Realszenario minus Plan 2032 von ' + f'{de(real - plan)} Mio. EUR ({de(real)} − {de(plan)}). ' + 'Die Deckungsmittel (Kreisumlage und Landeszuweisungen) sind 2028 eine Belastung, ab 2029 eine Entlastung (Leuna ab 2030, Landeszuweisungen nach Trend). Klinikum: Der Ausfall des Darlehens und der Verlustausgleich sind zwei verschiedene Risiken; gleicht der Kreis die Verluste aus, fällt das Darlehen nicht aus, deshalb zählt im ungünstigen Fall nur der Verlustausgleich.', '',
      '## 3 Verlauf je Risiko 2028–2032', '',
      'Wie wächst jedes Risiko bis 2032? Die Tabelle zeigt die Mehrbelastung des Jahresergebnisses gegenüber dem Plan (Realszenario) bzw. gegenüber dem Realszenario (übrige Gruppen), jeweils den oberen Wert, ohne Zins. Negative Werte sind Entlastungen.', '',
      '![Die Risiken von außen wachsen bis 2032 am stärksten, vor allem durch das Land](../C_risiken_szenarien/grafiken/AH-C_2.svg)', '',
      '| Risiko | ' + ' | '.join(map(str, J)) + ' |', '|---|' + '---:|' * 5]
for g in 'AEP':
    rs = [r for r in REG if r['gruppe'] == g and any(float(r[f'oben_{j}']) for j in J)]
    L.append(f'| **{GR[g]}** | ' + ' | '.join('**' + de(sum(float(r[f"oben_{j}"]) for r in rs if not (g == 'E' and r['id'] == 'E7'))) + '**' for j in J) + ' |')
    for r in rs:
        L.append(f'| {r["risiko"]} | ' + ' | '.join(de(float(r[f"oben_{j}"])) for j in J) + ' |')
L += ['', 'Lesehilfe: Die übrigen Bereiche liegen 2028/29 am weitesten über dem Plan und nähern sich danach, weil der Plan ab 2030 wieder mehr Erhaltung ansetzt. Die Summe der Risiken von außen ist ohne den einmaligen Darlehensausfall des Klinikums 2029 gebildet.']
L += ['', 'Umstände und Rechenweg je Risiko:', '']
for r in REG:
    L.append(f'- **{r["risiko"]}** ({r["wahrscheinlichkeit"]}): {r["umstaende"]}')
L += ['', 'Zusätzliche Fehlbeträge der Risiken von außen und der politischen Risiken werden als Kassenkredit mit 3 % verzinst. Wirkung auf Lücke 2032 und Eigenkapital je Risiko:', '',
      '| Risiko | Lücke 2032 | Eigenkapital Ende 2032 |', '|---|---:|---:|']
ZINS = 0.03
for r in [x for x in REG if x['gruppe'] in 'PE']:
    kum, z = 0.0, {}
    for j in J:
        z[j] = float(r[f'oben_{j}']) + kum * ZINS; kum += z[j]
    L.append(f'| {r["risiko"]} | {de(z[2032]) if kum else "ohne Betrag"} | {de(-kum) if kum else "ohne Betrag"} |')
GP = D['gegenprobe_werterhaltung']
L += ['', '## 4 Warum die Risiken nicht doppelt zählen', '',
      'Steckt ein Risiko schon im Plan oder im Realszenario? 2026 und 2027 sind Plan und Realszenario gleich (Fehlbetrag 38,1 bzw. 35,0 Mio. EUR); alle Risiken wirken erst ab 2028. Drei Punkte könnten doppelt wirken, tun es aber nicht:', '',
      '- **Puffer im Plan:** Der Plan hat keinen, der einen Teil der Risiken schon auffangen würde: keine allgemeine Deckungsreserve 2027 (2026: 0,1 Mio. EUR), Personalreserve −1,0 (2026) und −0,5 Mio. EUR (2027) als pauschale Kürzung, Tarif 2027 durch Fluktuation verrechnet, ab 2028 rund 2 % „kaum ausreichend“.[^q2] Das Realszenario rechnet deshalb nichts heraus.',
      f'- **Erhalt von Gebäuden und Kreisstraßen:** Er erklärt {D["werterhaltung_anteil_trend"] * 100:.0f} % des Anstiegs der übrigen Bereiche 2020–2025. Im Realszenario liegt die Werterhaltung 2028 bis 2032 um ' + ', '.join(de(g['we_im_trend']) for g in GP) + ' Mio. EUR über dem Plan; das deckt den nicht geplanten Mehrbedarf (3 bis 12 Mio. EUR im Jahr) größtenteils ab. Zusätzlich bleibt 2028 ein Rest bis ' + de(GP[0]['v02_zusaetzlich_hi']) + ', 2029 bis 2032 bis ' + de(max(g['v02_zusaetzlich_hi'] for g in GP[1:])) + ' Mio. EUR.[^q3]',
      '- **Ende von Förderungen:** Die Mittel für Schulsozialarbeit gehen direkt an die Träger; im Haushalt stand nur der Eigenanteil des Kreises, also steckt nur er im bisherigen Verlauf. Führt der Kreis die Arbeit nach Förderende fort, trägt er die vollen Kosten; das zählt als politisches Risiko.', '',
      '**Weitere Risiken ohne eigenen Betrag:** dritte Stufe der inklusiven Kinder- und Jugendhilfe ab 2028 (Bundesgesetz steht aus), Begrenzung der Krankenhauserlöse ab 2027 (Klinikum), offener Preis des Deutschlandtickets in der Schülerbeförderung, Konnexität bei neuen Aufgaben von Bund und Land.', '',
      '## 5 Finanzausgleich ab 2027', '',
      'Was ist über die Zuweisungen des Landes ab 2027 bekannt? Beziffert sind sie nur bis 2026; die Empfehlungen zur Neuordnung stützen einen weiteren Anstieg der Pauschale, lassen für die Schlüsselzuweisung des Saalekreises aber eher weniger erwarten. Stand der Recherche 01.01.2027; ein Gesetzentwurf für 2027 oder später war nicht zu finden.[^q9]', '',
      '- **Gesetz:** Das Finanzausgleichsgesetz beziffert die Finanzausgleichsmasse und die Auftragskostenpauschale nur bis 2026; für die Jahre danach ist die Ausstattung rechtzeitig zu ermitteln und anzupassen (§ 2 Abs. 3 FAG LSA). Die Finanzplanung des Landes 2025–2029 rechnet mit einer gleichbleibenden Masse.',
      '- **Haushalt 2027 des Kreises:** Für 2027/2028 ist zunächst ein Übergangsgesetz vorgesehen. Der Plan 2027 beruht auf vorläufigen Zahlen des Statistischen Landesamts vom 28.09.2026, gerechnet mit der Masse 2026.',
      '- **Gutachten zur Neuordnung (Endfassung August 2026):** Rechenweg, Gesamtbetrag und Verteilung der Auftragskostenpauschale bleiben; ihre Höhe folgt dem fortgeschriebenen Bedarf. Als andere Wege nennt das Gutachten einen Festbetrag, mit dem Risiko, Preissteigerungen zu vernachlässigen, oder einen Preisindex. Die besonderen Ergänzungszuweisungen für Jugendhilfe und Schülerbeförderung sollen bleiben. Der Anteil der Landkreise an der Schlüsselmasse sinkt um 2,7 Prozentpunkte; der Saalekreis gehört bei den Schlüsselzuweisungen zu den Kreisen mit den höchsten Verlusten, vor allem wegen seiner niedrigen SGB-II-Quote. Der Übergang dauert zwei Jahre, im ersten gilt altes und neues Recht je zur Hälfte.',
      '- **Einordnung [E]:** Das Realszenario lässt Pauschale und Ergänzungszuweisungen weiter steigen, gleichmäßig mit rund 4 Mio. EUR im Jahr, weil der Zeitpunkt der nächsten Erhöhung offen ist. Das folgt der empfohlenen Methode; tatsächlich erhöhte das Land bisher in Sprüngen. Offen bleibt, ob und wann das Land den Bedarf fortschreibt (Risiko „Land erhöht nicht wie bisher“). Bei der Schlüsselzuweisung spricht das Gutachten eher für weniger (Risiko „Schlüsselzuweisung“); einen Betrag für den Saalekreis nennt es nicht.', '',
      '## 6 Quellen', '',
      '- Haushalt 2027 Teil I: S. 9, 19, 37, 51, 64, 65–68, 79–86, 92–96, 120–122, 626, 765, 767; Teil II Wirtschaftspläne: Klinikum S. 79, 80, 87.',
      '- Haushalte und Jahresergebnisse 2018–2026 (Unterhaltsvorschuss Konto 421299, Werterhaltung, Kreisumlage).',
      '- Modellrechnung der Haushaltsszenarien (Plan und Realszenario, Varianten Leuna und Gemeinden), Kassenkredit und Zinsen je Jahr (Anhang A-5.3, Abschnitt E).',
      '- Liste der geförderten Projekte (Anhang B-3); Genehmigungen des Landesverwaltungsamts 2021–2026; §§ 99, 100, 110 KVG LSA; § 13a SGB VIII.', '',
      '## 7 Befristete Stellen, Entfristung und Förderprojekte', '',
      'Sind befristete Stellen ein Risiko? Nur soweit Förderung wegfällt: Der mögliche Zuwachs an Dauerstellen steckt schon im Realszenario.', '',
      '| Weiche Stellen im Plan 2027 | Stellen | Frist endet | Kosten 2032 brutto | Förderung, die wegfallen kann |',
      '|---|---:|---|---:|---:|',
      '| befristet, aus dem Haushalt | 37,5 | 27,0 Stellen 2027, Rest bis 2030 | 4,0 | – |',
      '| Musikschullehrkräfte (seit 2025 statt Honoraren) | 15,5 | 31.12.2027 | 1,4 | keine (Landesförderung rund 0,59 läuft weiter) |',
      '| Projektstellen | 15,8 | 14,5 Stellen 2027/2028 | 1,7 | 1,3 (Förderanteil, politisches Risiko „übrige Förderprojekte“) |',
      '| **zusammen** | **68,8** | | **7,1** | **1,3** |', '',
      'Kosten je besetzter Stelle 83,9 TEUR (Ist 2025) × 1,035 je Jahr = 106,7 TEUR 2032; Musikschule nach dem Querschnitt Personal (1,15 Mio. EUR 2027). Nach Abzug beider Förderungen bleiben 5,2 Mio. EUR.[^q4]', '',
      '**Bisherige Praxis [F]:** Die befristeten, aus dem Haushalt bezahlten Stellen stiegen von 27,5 (2022) auf 53,0 (2027, mit Musikschule), die Projektstellen sanken von 24,1 auf 15,8. Entfristet wurden 2022 14,55, 2024 12, 2025 11 und 2026 7 Stellen. Von den Stellen, deren Frist 2024 bis 2026 endete (57,8), standen 38,8 im Folgeplan wieder, also zwei von drei.[^q4] Nach Förderende weitergeführt wurden die Schulsozialarbeit (Kreistag 2022 und 2024) und die Psychiatriekoordination (Dauerstelle ab 2027).', '',
      '**Abgrenzung ohne Doppelzählung [R]:** Alle weichen Stellen stehen im Plan 2027, von dem das Realszenario ausgeht; ihr Fortbestand und weiterer Stellenaufbau wie 2020–2025 sind im Personaltrend enthalten. Zusätzlich zählt nur, was an Förderung wegfällt, wenn die Aufgabe bleibt: die Projektstellen des Kreises und die Schulsozialarbeit der Träger, beide als politisches Risiko. Läuft keine weiche Stelle aus, entfällt allerdings ein Teil der Personalmaßnahme in Teil C (Personal: Hälfte der weichen Stellen auslaufen lassen, 26 Stellen, rund 2,8 Mio. EUR 2032). Das ist ein Risiko für die Maßnahme, nicht für die Lücke.', '',
      '**Was daraus für die Planung folgt [E]:** Ein Fristende ist keine Einsparung. Zwei von drei befristeten Stellen blieben bisher; die Planung rechnet deshalb besser mit ihrem Fortbestand und legt Fortführungen nach Förderende dem Kreistag früh zur Entscheidung vor.', '',
      '**Vollständigkeit der Förderprogramme:** Der Pakt für den Öffentlichen Gesundheitsdienst ist ausgelaufen; die Stellen laufen weiter, der Wegfall der Erträge (Personalbudget 2,7 Mio. EUR 2025, 1,8 Mio. EUR Plan 2027) ist im Plan schon enthalten und damit kein offenes Risiko. Die Fachberatung Kita wird dauerhaft gesetzlich erstattet. Offen bleibt nur „Demokratie leben“ (Bundesprogramm bis Ende 2027, 0,5 Stellen, Träger) mit geringem Betrag. Weitere Förderprogramme mit Personal des Kreises enthält der Haushalt 2027 nicht.[^q5]', '',
      '## 8 Rückschau: Risiken in den Vorberichten 2022–2027', '',
      'Hat die Verwaltung Risiken genannt, die hier fehlen? Nein: Alle wiederkehrenden Risiken aus den Vorberichten der Haushalte 2022 bis 2027 stehen im Realszenario oder im Register. Die Tabelle zeigt, was daraus wurde und wo sie stehen. Gelesen wurden die Abschnitte Mittelfristige Finanzplanung und Mehrbedarf/Belastung.[^q6]', '',
      '| Von der Verwaltung genanntes Risiko | genannt | was daraus wurde [F] | in B-2 |',
      '|---|---|---|---|',
      '| Tarif: 2 % im Jahr „kaum ausreichend“, Ausgleich über unbesetzte Stellen | 2022–2027 jährlich | Personal lag 2 bis 3 Jahre später 7 bis 17 % über dem Plan | im Realszenario; darüber höherer Tarif |',
      '| Jugend: steigende Fallzahlen und Kosten, 2023 mit 2,0 Mio. EUR Mehrbedarf im Jahr angesetzt | 2023–2027 jährlich | Planansatz Jugendamt 2022–2026 von 41,6 auf 56,3 Mio. EUR, rund 3,7 im Jahr | im Realszenario |',
      '| Soziale Leistungen „schwer einschätzbar“ (Bürgergeld, Ukraine, Chancen-Aufenthaltsrecht) | 2023–2027 | jährlich gestiegen, Mehrbedarf SGB II 2023 +1,7 Mio. EUR | im Realszenario; dazu Asyl |',
      '| Gewerbesteuer Leuna schwankt, wirkt zwei Jahre später auf die Kreisumlage | 2022–2027 jährlich | beide Richtungen: Kreisumlage 2023 −8,3 Mio. EUR, 2025 +69,2 Mio. EUR (Einmaleffekt) | Leuna bleibt schwach; Anstieg nur als Gegenrisiko |',
      '| Land finanziert nicht auskömmlich; Sonder-Bundesergänzungszuweisung SGB II „gegen Null“ | 2022–2027 jährlich | Zuweisung SGB II 6,7 → 4,2 Mio. EUR (2022–2024); Finanzausgleich 2026 aber +21,5 Mio. EUR | Schlüsselzuweisung, Kürzung Finanzausgleich, Land erhöht nicht wie bisher |',
      '| Energiepreise | 2023 | Bewirtschaftung 2022–2023 von 6,3 auf 9,0 Mio. EUR | im Trend der übrigen Bereiche |',
      '| ÖPNV, Schülerbeförderung, Deutschlandticket-Preis | 2023–2027 jährlich | Mehrbedarf 2023, 2024 und 2026 je 0,7 bis 2,4 Mio. EUR; Ticketpreis 2027 noch offen | im Trend der übrigen Bereiche |',
      '| Neue Aufgaben ohne Ausgleich durch das Land | 2022–2027 jährlich | Stellenaufbau und Entfristungen (Abschnitt 7) | im Realszenario; kein eigener Betrag |',
      '| Klinikum: Kreditrahmen, Investitionszuschüsse | 2022–2027 | Kreditrahmen 2022–2025; Zuschüsse 2024 2,0 (außerplanmäßig) und 2025 (Ist 2,0); 2027 Darlehen 10 Mio. EUR | Verlustausgleich und Darlehen Klinikum |',
      '| Liquidität läuft ins Minus, Kassenkredite | 2022–2027 jährlich | angekündigt für 2024, dann 2028, 2027, jetzt 2028/29; verschoben nur durch die Kreisumlage aus Leuna | im Realszenario; dazu höherer Zins |',
      '| Kredite für Investitionen nur mit Genehmigung; Straßenbaumittel des Landes nach 2027 „erwartet“ | 2023, 2027 | noch offen | ohne Betrag (B-3) |', '',
      '**Was daraus für die Planung folgt [E]:** Die Verwaltung hat die Risiken jedes Jahr früh und zutreffend benannt. Einen Betrag dafür enthielt die Finanzplanung meist nicht; ein Puffer in Höhe der bisherigen Abweichungen würde sie belastbarer machen.', '',
      '![Gegenüber der Finanzplanung zwei bis drei Jahre vorher lagen die Aufwendungen jedes Mal höher](../C_risiken_szenarien/grafiken/AH-C_3.svg)[^q7]', '',
      '**Treffsicherheit der Finanzplanung [F]:** Verglichen wird die Finanzplanung, die ein bis drei Jahre vorher aufgestellt wurde, mit dem Ist. Die Aufwendungen lagen 3 bis 11 % über dem Plan. Gemessen an der Finanzplanung früherer Jahre lagen die Ergebnisse trotzdem meist besser, wegen Kreisumlage und Schlüsselzuweisungen. Gegen den Haushaltsplan desselben Jahres sieht es anders aus: Dort kam das bessere Ergebnis meist aus weniger Aufwand, nur 2022 und 2024 vor allem aus Mehrerträgen.[^q10]', '',
      '| Plan von → Jahr | Aufwendungen Plan / Ist | Kreisumlage und Schlüsselzuweisung Plan / Ist | Ergebnis Plan / Ist | ohne Kreisumlage und Schlüsselzuweisung |',
      '|---|---:|---:|---:|---:|',
      '| 2020 → 2022 | 360,2 / 374,7 | 105,8 / 106,9 | −1,7 / 5,4 | +6,0 |',
      '| 2020 → 2023 | 363,2 / 395,7 | 107,6 / 108,5 | 0,0 / −1,2 | −2,1 |',
      '| 2023 → 2024 | 419,5 / 433,9 | 117,0 / 129,8 | −12,4 / 5,5 | +5,1 |',
      '| 2023 → 2025 | 423,1 / 470,8 | 113,0 / 177,5 | −18,4 / 28,7 | −17,4 |',
      '| 2024 → 2025 | 442,2 / 470,8 | 138,7 / 177,5 | 0,0 / 28,7 | −10,1 |', '',
      'Ohne Kreisumlage und Schlüsselzuweisung lagen die Ergebnisse bis zu 17,4 Mio. EUR schlechter als geplant, zuletzt mit wachsendem Abstand. Das Realszenario setzt ohne Kreisumlage und Schlüsselzuweisung 2028 bis 2030 ' + ', '.join(f'{OHNE_KU[j]:.0f}' for j in (2028, 2029)) + f' und {OHNE_KU[2030]:.0f} Mio. EUR schlechter an als der Plan.[^q7] ' + 'Es liegt damit in der Größe der bisherigen Abweichungen. Es enthält aber Kassenkreditzinsen, die es früher nicht gab, und keine Einnahmen aus Leuna über der Planung der Stadt.', '',
      '**Was daraus für die Planung folgt [E]:** Die Finanzplanung setzte die Aufwendungen bisher zu niedrig an; besser gedeckt wurde das nur durch Kreisumlage und Schlüsselzuweisungen. Ein Ansatz nach dem Verlauf der Vorjahre, wie im Realszenario, trifft das Ist besser.', '',
      '**Folgerung für das Register [R]:** Alle wiederkehrenden Risiken der Vorberichte stehen schon im Realszenario oder im Register. Bestätigt werden die Einstufungen Tarif, Jugend und Kassenkredit (Realszenario) sowie den Verlustausgleich des Klinikums (hoch: Stützung 2024, 2025 und 2027). Neu, aber ohne eigenen Betrag: Straßenbaumittel des Landes nach 2027 und die Genehmigung der Investitionskredite; beides wirkt auf Kredite und Zinsen, nicht direkt auf die Lücke. Das größte Gegenrisiko zeigt die Rückschau ebenfalls: Ein neuer Gewerbesteuersprung in Leuna hat 2024 und 2025 jede Planung übertroffen. Er ist nicht planbar und deshalb nicht eingerechnet.', '',
      '[^q1]: Haushalt 2027 Teil I S. 120; Modellrechnung der Haushaltsszenarien',
      '[^q2]: Haushalt 2027 Teil I S. 37, 92, 93, 767',
      '[^q3]: Anhang B-3; Haushalt 2027 Teil I Anlage 2, S. 743',
      '[^q4]: Haushalt 2027 Teil I S. 37, 40, 278–279; Haushalte 2022 S. 36, 2024 S. 33, 269–271, 2025 S. 33, 279–282, 2026 S. 34, 285–287; Auswertung Personalkosten',
      '[^q5]: Haushalt 2027 Teil I S. 37, 65–68, 79–86, 95–96, 278; Liste der geförderten Projekte (Anhang B-3)',
      '[^q8]: Modellrechnung der Haushaltsszenarien (Abschlussrechnung, Landeszuweisungen); Haushalt 2022 (Entwurf) S. 707, 2023 S. 727, 2024 S. 767, 2025 Teil I S. 773, 2026 Teil I S. 769, 2027 Teil I S. 765',
      '[^q6]: Vorberichte Haushalt 2022 S. 73–75; 2023 S. 25–26, 71–74; 2024 (Kurzfassung) S. 26, 30, 81; 2025 Teil I S. 26, 83–84, Nachtrag 2025 S. 7; 2026 Teil I S. 27, 87; 2027 Teil I S. 51, 92–94, 96',
      '[^q7]: Gesamtergebnispläne Haushalt 2020 S. 103, 2023 S. 106, 2024 S. 116, 2026 S. 128, 2027 Teil I S. 120; Kreisumlage (Konto 418200) und Schlüsselzuweisungen (411101, 411107) Haushalt 2020 S. 690, 2023 S. 727, 2024 S. 767, 2025 S. 773, 2027 S. 765; Ist 2025 vorläufig; Modellrechnung der Haushaltsszenarien',
      '[^q10]: Abbildung der Jahresabschlüsse gegen den Haushaltsplan desselben Jahres: A-1',
      '[^q11]: Modellrechnung der Haushaltsszenarien (Landeszuweisungen); B-2.1',
      '[^q9]: FAG LSA i. d. F. vom 20.03.2024 (GVBl. LSA S. 34) mit FAG 2025/2026 (GVBl. LSA S. 374), § 2 Abs. 1 und 3, § 4 Abs. 1; Mittelfristige Finanzplanung des Landes 2025–2029 S. 23, 29; Haushalt 2027 Teil I S. 27–28, 91; Hesse, Starke, Lenk: Novellierung des kommunalen Finanzausgleichs in Sachsen-Anhalt, Gutachten im Auftrag des Ministeriums der Finanzen, Endfassung August 2026, S. 2–3, 143–148 (Tabelle 12), 237–240, 245']
(GA / 'anhang' / 'AH-C_risiken.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
print('C-RIS: Grafiken C-RIS_1, C-RIS-4_1, AH-C_1–3 und Anhang AH-C geschrieben')
