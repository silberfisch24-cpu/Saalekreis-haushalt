"""Von Hand gelesene oder festgelegte Angaben zum Haushalt 2026 Mansfeld-Südharz (T39). Jede Zahl mit Dokument und Seite.

Hier steht alles, was erfassen.py nicht aus Tabellen liest: Fassungen, Satzung, Aufsicht, Änderungen gegenüber dem Planband,
Kennzahlen aus dem Fließtext, Zuordnungen und Lücken. Rein maschinell gelesene Werte stehen nur in daten/.
"""
RAW, NACHTRAG_ORDNER = "raw/pdf/vergleich", "/mnt/project-files/vergleichskreise/mansfeld-suedharz"
PLAN, STELLEN, VB, VERF, SATZ, NT = "MSH_HH2026_T1", "MSH_HH2026_T2", "MSH_HH2026_VB_BEITRITT", "MSH_HH2026_LVWA", "MSH_HH2026_SATZUNG", "MSH_HH2026_NT1"
EW = "STALA_6A102_2024_12"
HKK, HKK_A = "MSH_HKK2026", "MSH_HKK2026_ANLAGEN"
PM1 = "MSH_HH2026_PM_BEANSTANDUNG"
SESSION = "session.mansfeldsuedharz.de getfile-id "

DOKUMENTE = {
    PLAN: dict(ordner=RAW, datei="MSH_HH2026_Beschluss-KT-2026-02-11_Teil-I_Stand-2026-01-14.pdf", fassung="Planband", art="Haushaltsplan", titel="Haushaltsplan 2026 Teil I",
               vorlage_nr="KT 123/2026", stand_datum="2026-01-14", quelle_url=SESSION + "70241", vorzeichen="Aufwand positiv", ist_stand="Ergebnis 2024, laut Vorbericht S. 15 vorläufig",
               vollstaendig=1, hinweis="Ohne Kreisumlage gedruckt (Konto 418200 = 0); siehe Fassung Neufassung"),
    STELLEN: dict(ordner=RAW, datei="MSH_HH2026_Beschluss-KT-2026-02-11_Teil-II_Stand-2025-11-05.pdf", fassung="Planband", art="Band", titel="Haushaltsplan 2026 Teil II (Stellenplan, Wirtschaftspläne)",
                  vorlage_nr="KT 123/2026", stand_datum="2025-11-05", quelle_url=SESSION + "70242", vollstaendig=1, hinweis="Stellenplan, Redaktionsstand 04.11.2025. Wirtschaftspläne nicht erfasst"),
    VB: dict(ordner=RAW, datei="MSH_HH2026_Beitritt_Vorbericht-2026-03-25.pdf", fassung="Neufassung", art="Vorbericht", titel="Vorbericht zum Haushaltsplan 2026 (Anlage zum Beitrittsbeschluss)",
             vorlage_nr="KT 131/2026", stand_datum="2026-03-25", quelle_url=SESSION + "71792", vorzeichen="Aufwand positiv", vollstaendig=1),
    SATZ: dict(ordner=NACHTRAG_ORDNER, datei="Haushaltssatzung_2026_nach_Beitritt_15.04.2026_und_Bekanntmachung_200426.pdf", fassung="Neufassung", art="Satzung",
               titel="Haushaltssatzung 2026 mit Bekanntmachung", vorlage_nr="KT 117-11/2026, KT 120-12/2026", stand_datum="2026-04-20", quelle_url="www.mansfeldsuedharz.de, Amt für Finanzen", vollstaendig=1),
    VERF: dict(ordner=RAW, datei="MSH_HH2026_LVwA-Genehmigungsverfuegung.pdf", fassung="Neufassung", art="Genehmigung", titel="Verfügung des Landesverwaltungsamtes zur Haushaltssatzung 2026",
               vorlage_nr="KT 131/2026", stand_datum="2026-03-18", quelle_url=SESSION + "71788", vollstaendig=1, hinweis="Az. 206.4.3-10402-2026-MSH-HH-V2; Texterkennung eines Scans"),
    PM1: dict(ordner=RAW, datei="LVwA_PM_2026-01-19_HH2026_Mansfeld-Suedharz-Beanstandung.pdf", fassung="Beschluss", art="Pressemitteilung", titel="Landesverwaltungsamt, Pressemitteilung 17/2026",
              stand_datum="2026-01-19", quelle_url="presse.sachsen-anhalt.de", vollstaendig=1),
    NT: dict(ordner=NACHTRAG_ORDNER, datei="_1.NT_2026_Satzung_mit_Vorbericht_23.06.2026_.pdf", fassung="Nachtrag1", art="Satzung", titel="1. Nachtragshaushaltssatzung 2026 mit Bekanntmachung",
             stand_datum="2026-09-01", quelle_url="www.mansfeldsuedharz.de, Amt für Finanzen", vollstaendig=1, hinweis="Trotz des Dateinamens ohne Vorbericht"),
    HKK: dict(ordner=NACHTRAG_ORDNER, datei="MSH_HKK2026_1-Fortschreibung_2026-2034_Stand-2026-01-13.pdf", fassung="Neufassung", art="Konsolidierungskonzept",
              titel="1. Fortschreibung des Haushaltskonsolidierungsprogramms 2025 (2026–2034)", vorlage_nr="KT 121/2026", stand_datum="2026-01-13",
              quelle_url="session.mansfeldsuedharz.de kvonr 12648", vollstaendig=1, hinweis="Beschluss KT 115-11/2026 vom 11.02.2026 (Verfügung S. 1)"),
    HKK_A: dict(ordner=NACHTRAG_ORDNER, datei="MSH_HKK2026_Anlagen.pdf", fassung="Neufassung", art="Konsolidierungskonzept", titel="Anlagen zum Haushaltskonsolidierungsprogramm (Maßnahmenliste, Einzelmaßnahmen)",
                vorlage_nr="KT 121/2026", stand_datum="2026-01-13", quelle_url="session.mansfeldsuedharz.de kvonr 12648", vollstaendig=1),
    EW: dict(ordner="/mnt/project-files/vergleichskreise/gemeinsam", datei="6A102_06_2024_A.pdf", fassung="", art="Statistik", titel="Statistischer Bericht A I, A II, A III: Bevölkerung der Gemeinden, 2. Halbjahr 2024",
             stand_datum="2024-12-31", quelle_url="www.statistischebibliothek.de", vollstaendig=1),
}

FASSUNGEN = [
    dict(fassung="Beschluss", textstand="beschlossen", rang=1, geltend=0, basis_fassung="", beschluss_datum="2025-12-10", aufsicht_status="beanstandet",
         hinweis="Kreisumlage 35 %. Beanstandet am 15.01.2026, vom Kreistag am 11.02.2026 aufgehoben (Verfügung S. 2). Planwerte liegen nicht vor"),
    dict(fassung="Planband", textstand="Entwurf", rang=2, geltend=0, basis_fassung="", beschluss_datum="", aufsicht_status="nicht vorgelegt",
         hinweis="Rechenbasis, keine eigene Beschlussfassung: Planband Teil I (Stand 14.01.2026), der vor der Festsetzung der Kreisumlage gedruckt wurde und sie mit 0 ausweist"),
    dict(fassung="Neufassung", textstand="beschlossen", rang=3, geltend=1, basis_fassung="Planband", beschluss_datum="2026-02-11", aufsicht_status="genehmigt mit Auflagen",
         hinweis="KT 117-11/2026 vom 11.02.2026 mit Beitrittsbeschluss KT 120-12/2026 vom 15.04.2026; Verfügung vom 18.03.2026; bekannt gemacht am 20.04.2026. Werte = Planband plus Tabelle aenderung"),
    dict(fassung="Nachtrag1", textstand="Nachtrag", rang=4, geltend=0, basis_fassung="Neufassung", beschluss_datum="2026-07-29", aufsicht_status="genehmigt",
         hinweis="Genehmigt mit Verfügung vom 01.09.2026 (S. 3). Nur Satzungswerte, Nachtragsplan nicht veröffentlicht"),
]

_g = ["Grundsteuer A", "Grundsteuer B", "Gewerbesteuer", "Einkommensteuer", "Gemeindeanteil aus der Umsatzsteuer", "Schlüsselzuweisungen"]
SATZUNG = [("Neufassung", m, w, "EUR", "", SATZ, s) for m, w, s in (
    ("Gesamtbetrag der Erträge", 255139800, 1), ("Gesamtbetrag der Aufwendungen", 298219700, 1), ("Einzahlungen aus laufender Verwaltungstätigkeit", 250094800, 1),
    ("Auszahlungen aus laufender Verwaltungstätigkeit", 288060200, 1), ("Einzahlungen aus Investitionstätigkeit", 54232600, 1), ("Auszahlungen aus Investitionstätigkeit", 55203900, 1),
    ("Einzahlungen aus Finanzierungstätigkeit", 7724000, 1), ("Auszahlungen aus Finanzierungstätigkeit", 2700000, 1), ("Kreditermächtigung", 7724000, 2),
    ("Verpflichtungsermächtigungen", 70121200, 2), ("Höchstbetrag Liquiditätskredite", 250000000, 2))]
SATZUNG += [("Neufassung", f"Kreisumlage {g}", 40, "%", "", SATZ, 2) for g in _g]
SATZUNG += [
    ("Neufassung", "Kreditermächtigung vor dem Beitrittsbeschluss", 8659700, "EUR", "Festsetzung vom 11.02.2026, durch Beitritt ersetzt", VERF, 7),
    ("Beschluss", "Kreisumlage (alle Umlagegrundlagen)", 35, "%", "Umlagesätze für die Kreisumlage i. H. v. jeweils 35 v. H.", VERF, 2),
    ("Beschluss", "Fehlbetrag Ergebnishaushalt", 52400000, "EUR", "gerundet: 52,4 Mio. Euro", PM1, 2)]
SATZUNG += [("Nachtrag1", m, w, "EUR", "", NT, s) for m, w, s in (
    ("Gesamtbetrag der Erträge", 255139800, 1), ("Gesamtbetrag der Aufwendungen", 298219700, 1), ("Einzahlungen aus laufender Verwaltungstätigkeit", 250094800, 1),
    ("Auszahlungen aus laufender Verwaltungstätigkeit", 311574700, 1), ("Erhöhung der Auszahlungen aus laufender Verwaltungstätigkeit", 23514500, 1),
    ("Einzahlungen aus Investitionstätigkeit", 54232600, 1), ("Auszahlungen aus Investitionstätigkeit", 55203900, 1), ("Einzahlungen aus Finanzierungstätigkeit", 7724000, 1),
    ("Auszahlungen aus Finanzierungstätigkeit", 2700000, 1), ("Höchstbetrag Liquiditätskredite", 275000000, 2))]
SATZUNG += [("Nachtrag1", "Kreditermächtigung, Verpflichtungsermächtigungen, Kreisumlage", "", "", "werden nicht geändert (§§ 2, 3 und 5)", NT, 2)]

AUFSICHT = [
    ("Beschluss", "Beanstandung", "Beschlüsse vom 10.12.2025 über die Kreisumlage 2026 und die Haushaltssatzung 2026 mit Verfügung vom 15.01.2026 beanstandet", "", "", "2026-01-15", VERF, 2),
    ("Neufassung", "Feststellung", "Von einer Beanstandung der Beschlüsse über die Haushaltssatzung 2026 (Beschluss-Nr. KT 117-11/2026) und das Haushaltskonsolidierungskonzept 2026 (Beschluss-Nr. 115-11/2026) wird abgesehen.", "", "", "2026-03-18", VERF, 1),
    ("Neufassung", "Genehmigung", "Die Genehmigung des in § 2 der Haushaltssatzung festgesetzten Gesamtbetrages der vorgesehenen Kreditaufnahmen für Investitionen und Investitionsfördermaßnahmen wird nur bis zu einer Höhe von 7.797.100 EUR erteilt und im Übrigen versagt.", 7797100, "", "2026-03-18", VERF, 1),
    ("Neufassung", "Genehmigung", "Der in § 3 festgesetzte Gesamtbetrag der Verpflichtungsermächtigungen in Höhe von 70.121.200 EUR, der im Umfang von 18.278.300 EUR der Genehmigung bedarf, wird in vollem Umfang genehmigt.", 18278300, "", "2026-03-18", VERF, 1),
    ("Neufassung", "Bedingung", "Die Genehmigung zu den Ziffern 2. und 3. erfolgt unter der aufschiebenden Bedingung, dass für die mit Fördermitteln geplanten Maßnahmen Kredite bzw. Verpflichtungsermächtigungen erst in Anspruch genommen werden dürfen, wenn die entsprechenden Fördermittelbescheide vorliegen.", "", "", "2026-03-18", VERF, 1),
    ("Neufassung", "Genehmigung", "Die Genehmigung des in § 4 der Haushaltssatzung festgesetzten Höchstbetrages der Liquiditätskredite in Höhe von 250.000.000 EUR wird in voller Höhe erteilt.", 250000000, "", "2026-03-18", VERF, 2),
    ("Neufassung", "Genehmigung", "Die Genehmigung zur Erhöhung der in § 5 der Haushaltssatzung festgelegten Umlagesätze für die Erhebung der Kreisumlage im Haushaltsjahr 2026 auf jeweils 40,00 v. H. der Umlagegrundlagen wird erteilt.", "", "", "2026-03-18", VERF, 2),
    ("Neufassung", "Haushaltssperre", "Zur Reduzierung des Defizites aus laufender Verwaltungstätigkeit ist durch den Landrat mit Vollziehbarkeit der Haushaltssatzung eine haushaltswirtschaftliche Sperre gemäß § 27 KomHVO LSA zu verfügen. Die Sperre ist so lange aufrechtzuerhalten, bis eine Verbesserung des Finanzplanergebnisses in Höhe von mindestens 9.586.900 EUR sichergestellt ist.", 9586900, "", "2026-03-18", VERF, 2),
    ("Neufassung", "Frist", "Halbjährlicher Bericht zur Haushaltssperre. Der Bericht zum Stand 30.06.2026 ist bis zum 31.08.2026 vorzulegen.", "", "2026-08-31", "2026-03-18", VERF, 14),
    ("Nachtrag1", "Genehmigung", "Erforderliche Genehmigung nach § 110 Abs. 3 KVG LSA mit Verfügung vom 01.09.2026 erteilt (Az. 206.4.4.10402-2026-MSH-1. NT)", "", "", "2026-09-01", NT, 3),
]

# Planband → Neufassung: (Plan, Produkt, Zeile, Konto, Bezeichnung, alt, neu, Begründung, Seite Vorbericht)
AENDERUNGEN = [
    ("Ergebnisplan", "611101", 2, "418200", "Allgemeine Umlagen von Gemeinden und Gemeindeverbänden", 0, 62844000, "Kreisumlage 40 v. H. auf 157.110.021 EUR Umlagegrundlagen; im Planband mit 0 gedruckt", 24),
    ("Finanzplan", "611101", 2, "618200", "Allgemeine Umlagen von Gemeinden und Gemeindeverbänden", 0, 62844000, "Kreisumlage 40 v. H.; im Planband mit 0 gedruckt (S. 1058); Einzahlung wie Ertrag (Zeile 2 in beiden Plänen 200.380.800 EUR, S. 20 und 56)", 24),
    ("Investition", "111611", 1, "681100", "Investitionszuweisungen vom Land", 500000, 814600, "Zuweisungen für Investitionen der digitalen Verwaltungsarbeit gem. LuKIFG", 59),
    ("Investition", "216101", 1, "681100", "Investitionszuweisungen vom Land", 3184400, 3732400, "Zuweisungen für Sekundarschulen", 59),
    ("Investition", "221101", 1, "681100", "Investitionszuweisungen vom Land", 2613600, 3563600, "Zuweisungen für Förderschulen", 59),
    ("Investition", "111252", 11, "783100", "Auszahlungen für den Erwerb von Vermögensgegenständen des Anlagevermögens", 71500, 1500, "Kassenautomat (70.000 EUR, Planband S. 1074) entfällt; Kreiskasse nur noch 1.500 EUR", 60),
    ("Investition", "111611", 11, "783100", "Auszahlungen für den Erwerb von Vermögensgegenständen des Anlagevermögens", 878900, 839800, "IT-Technik 812.400 statt 851.500 EUR; dazu unverändert 27.400 EUR Telefonanlage", 60),
    ("Investition", "111405", 11, "783400", "Auszahlungen für den Erwerb von immateriellen Vermögensgegenständen", 18000, 54000, "Software für Arbeitssicherheit", 62),
    ("Investition", "221101", 13, "785100", "Auszahlungen für Hochbaumaßnahmen", 1248700, 2198700, "Neuerrichtung Außenanlagen Förderschule Eisleben 1.467.000 statt 517.000 EUR", 63),
]

# Neue Werte des Gesamtplans laut Vorbericht 25.03.2026: (Plan, Zeile, Konto, Bezeichnung, Betrag, Druck, Seite); Druck leer = berechnet
_e, _f, _u = "Ergebnisplan", "Finanzplan", "Allgemeine Umlagen von Gemeinden und Gemeindeverbänden"
GEDRUCKT_NEU = [
    (_e, 2, "", "Zuwendungen und allgemeine Umlagen", 200380800, "200.380.800", 20), (_e, 2, "418200", _u, 62844000, "62.844.000", 24),
    (_e, 9, "", "Ordentliche Erträge", 255139800, "255.139.800", 20), (_e, 18, "", "Ordentliches Ergebnis", -43079900, "- 43.079.900", 20), (_e, 22, "", "Ergebnis", -43079900, "-43.079.900", 69),
    (_f, 2, "", "Zuwendungen und allgemeine Umlagen", 200380800, "200.380.800", 56), (_f, 2, "618200", _u, 62844000, "", 24),
    (_f, 8, "", "Einzahlungen aus laufender Verwaltungstätigkeit", 250094800, "250.094.800", 56), (_f, 16, "", "Saldo aus laufender Verwaltungstätigkeit", -37965400, "- 37.965.400", 57),
    (_f, 17, "", "Einzahlungen aus Investitionszuwendungen und -beiträgen", 53457600, "53.457.600", 59), (_f, 17, "681100", "Investitionszuweisungen vom Land", 50807400, "50.807.400", 59),
    (_f, 19, "", "Einzahlungen aus Investitionstätigkeit", 54232600, "54.232.600", 59), (_f, 20, "", "Auszahlungen für eigene Investitionen", 52164000, "52.164.000", 59),
    (_f, 20, "783100", "Erwerb von Vermögensgegenständen über 1.000 EUR", 2770400, "2.770.400", 60), (_f, 20, "783400", "Immaterielle Vermögensgegenstände", 2834500, "2.834.500", 62),
    (_f, 20, "785100", "Hochbaumaßnahmen", 31243700, "", 62), (_f, 22, "", "Auszahlungen aus Investitionstätigkeit", 55203900, "55.203.900", 59),
    (_f, 23, "", "Saldo aus Investitionstätigkeit", -971300, "-971.300", 59), (_f, 24, "", "Finanzmittelfehlbetrag", -38936700, "- 38.936.700", 67),
    (_f, 25, "", "Einzahlungen aus der Aufnahme von Krediten für Investitionen", 7724000, "7.724.000", 67), (_f, 25, "692730", "Kreditaufnahmen für Investitionen", 7724000, "7.724.000", 67),
    (_f, 27, "", "Saldo aus Finanzierungstätigkeit", 5024000, "5.024.000", 68), (_f, 28, "", "Änderung des Finanzmittelbestandes im Haushaltsjahr", -33912700, "- 33.912.700", 68),
    (_f, 30, "", "Voraussichtlicher Bestand an Finanzmitteln zum 31.12.2026", -67717800, "- 67.717.800", 68),
]

KENNZAHL_NORM = {"00363026": "HZE_QUOTE_STAT", "00365013": "KITA_QUOTE", "00312004": "KDU_KOSTEN_BG"}

# Kennzahlen aus dem Vorbericht: (Name, Definition, Einheit, Jahr, Wertart, Wert, Druck, Norm, Fundort, Bezugsgröße, Stichtag, Status, Begründung, Seite)
_ok, _nein = "Gesamtwert des Kreishaushalts, Einwohnerbezug und Stichtag im Plan genannt (S. 36)", "Umfang der Aufgaben und des Personals unterscheidet sich (z. B. Personal im Jobcenter, S. 36)"
_ew, _tag = "Einwohner gesamt", "2024-12-31"
_S = "\"Steuerkraft\", S. 74"


def _reihe(name, defi, einh, bez, status, grund, seite, *werte):
    aus = []
    for (jahr, art), druck in zip(((2024, "Ist"), (2025, "Plan"), (2026, "Plan")), werte):
        if druck:
            aus.append((name, defi, einh, jahr, art, float(druck.replace(".", "").replace(",", ".")), druck, "", "Vorbericht", bez, _tag if bez == _ew else "", status, grund, seite))
    return aus


VB_KENNZAHLEN = [
    ("Umlagesatz Kreisumlage", "", "%", 2026, "Plan", 40, "40,00", "KU_SATZ", "Vorbericht", "keine", "", "verwendbar", "Einheitlicher Satz, genehmigt. Nur je Umlagegrundlage vergleichen: Saalekreis staffelt 2026 (39 % Schlüsselzuweisungen, 41 % Grundsteuern und Gemeindeanteile, 45 % Gewerbesteuer; HH2026_T1 S. 9)", 19),
    ("Einwohner am 31.12.2024 lt. StaLA", "", "Personen", 2024, "Ist", 129029, "129.029", "EINWOHNER", "Vorbericht", "keine", "", "gesperrt", "Bezugsgröße, keine Vergleichskennzahl", 36),
    ("Umlagegrundlagen Kreisumlage", "Steuerkraftmesszahl und Schlüsselzuweisungen des Vorjahres", "EUR", 2026, "Plan", 157110021, "157.110.021", "", "Vorbericht", "keine", "", "verwendbar", "Gesetzliche Berechnung nach § 19 FAG", 24),
    ("Stellen laut Stellenplan insgesamt", "davon 1,0 im Sondervermögen Eigenbetrieb Abfallwirtschaft", "Stellen", 2026, "Plan", 730.5, "730,5", "STELLEN_GESAMT", "Vorbericht", "keine", "", "gesperrt", _nein, 36),
    ("Stellen je 1.000 Einwohner", "", "Stellen je 1.000 Einwohner", 2026, "Plan", 5.61, "5,61", "", "Vorbericht", _ew, _tag, "gesperrt", _nein, 36),
    ("Personalaufwendungen je Einwohner", "", "EUR je Einwohner", 2026, "Plan", 467.4, "467,40", "", "Vorbericht", _ew, _tag, "gesperrt", _nein, 36),
    ("Erstattungen von Personalkosten", "", "EUR", 2026, "Plan", 6274400, "6.274.400", "", "Vorbericht", "keine", "", "gesperrt", _nein, 36),
] + [(f"Schülerzahl {n}", d, "Schüler", 2025, "Ist", w, dr, "", "Vorbericht", "keine", "", "gesperrt", "Schuljahr 2025/2026; Schulformen je Kreis verschieden", 12) for n, d, w, dr in (
    ("Sekundarschulen", "davon 194 Schüler in freier Sek.schule Riestedt / 172 Klassen; Schuljahr 2025/2026", 3843, "3.843"), ("Gymnasien", "104 Klassen; Schuljahr 2025/2026", 2362, "2.362"),
    ("Förderschulen", "Schuljahr 2025/2026", 721, "721"), ("Berufsbildende Schulen Teilzeit", "Schuljahr 2025/2026", 897, "897"), ("Berufsbildende Schulen Vollzeit", "Schuljahr 2025/2026", 764, "764"))]
_a, _g2 = "gesperrt", "Berechnungsweg im Vorbericht nicht genannt"
for z in (("Ergebnis, absoluter Betrag", "S. 69 nennt für 2024 dagegen -45.579.950 EUR (Jahresergebnis laut Beschluss vom 10.12.2025)", "EUR", "keine", "verwendbar", "Gesamtwert des Kreishaushalts", 74, "-54.934.023", "-44.302.100", "-43.079.900"),
          ("Ergebnis je Einwohner", "", "EUR je Einwohner", _ew, "verwendbar", _ok, 74, "-425,75", "-343,35", "-333,88"),
          ("Aufwandsdeckungsgrad", "", "%", "keine", _a, _g2, 74, "79,78", "84,14", "85,55"), ("Zuweisungsquote", "", "%", "keine", _a, _g2, 74, "59,85", "48,08", "44,32"),
          ("Umlagequote (KU/ord. Erträge)", "Kreisumlage / ordentliche Erträge", "%", "keine", "verwendbar", "Definition genannt, Gesamtwerte des Kreishaushalts", 74, "27,19", "19,44", "24,63"),
          ("Personalintensität", "", "%", "keine", _a, _g2 + "; gedruckte Quote weicht von Personalaufwand / ordentlicher Aufwand (20,22 %) ab", 74, "18,54", "19,14", "19,37"),
          ("Ordentliche Aufwendungen je Einwohner", "", "EUR je Einwohner", _ew, "verwendbar", _ok, 74, "2.105,62", "2.164,72", "2.311,26"),
          ("Steuerkraft, absoluter Betrag", "Steuerkraftmesszahl, Berechnung S. 24", "EUR", "keine", "verwendbar", "Gesetzliche Berechnung nach FAG", 74, "91.414.665", "98.203.704", "104.367.798"),
          ("Steuerkraft je Einwohner", "Steuerkraftmesszahl, Berechnung S. 24", "EUR je Einwohner", _ew, "verwendbar", _ok, 74, "708,48", "761,10", "808,87"),
          ("Saldo lfd. Verwaltungstätigkeit", "", "EUR", "keine", "verwendbar", "Gesamtwert des Kreishaushalts", 74, "-36.760.635", "-41.248.400", "-37.965.400"),
          ("Saldo lfd. Verwaltungstätigkeit je Einwohner", "", "EUR je Einwohner", _ew, "verwendbar", _ok, 74, "-284,90", "-319,68", "-294,24"),
          ("Investitionsquote", "", "%", "keine", _a, _g2, 74, "97,92", "399,39", "564,73"),
          ("Nicht durch Eigenkapital gedeckter Fehlbetrag", "", "EUR", "keine", "verwendbar", "Bilanzposten nach KomHVO, voraussichtlich", 74, "-38.906.849", "-83.208.949", "-126.288.849"),
          ("Eigenkapitalquote", "", "%", "keine", _a, _g2, 74, "0,78", "", ""), ("Fremdkapitalquote", "", "%", "keine", _a, _g2, 74, "58,29", "", ""), ("Sonderpostenquote", "", "%", "keine", _a, _g2, 74, "38,40", "", ""),
          ("Verbindlichkeiten insgesamt", "am Ende des Haushaltsjahres; Aufgliederung S. 69; Liquiditätskredite 2026 = Höchstbetrag", "EUR", "keine", _a, "Enthält für 2026 den Höchstbetrag der Liquiditätskredite, nicht den erwarteten Stand", 74, "181.204.288", "267.274.338", "309.209.438"),
          ("Verbindlichkeiten je Einwohner", "wie Verbindlichkeiten insgesamt", "EUR je Einwohner", _ew, _a, "Enthält für 2026 den Höchstbetrag der Liquiditätskredite, nicht den erwarteten Stand", 74, "1.404,37", "2.071,43", "2.396,43")):
    VB_KENNZAHLEN += _reihe(*z)

THEMEN = [("36.3.3", "HZE"), ("36.3.4", "HZE"), ("36.3.0.02", "HZE"), ("54.7", "OEPNV"), ("24.1", "SBEF"), ("36.1", "KITA"), ("31.2", "KDU"), ("31.4", "EGH"), ("31.3", "ASYL"), ("31.5.5", "ASYL"),
          ("34.6", "WOGG"), ("31.1.4", "KRH"), ("31", "SOZ"), ("33", "SOZ"), ("34.1", "UVG"), ("34", "SOZ"), ("35", "SOZ"), ("21", "SCHULE"), ("22", "SCHULE"), ("23", "SCHULE"), ("24", "SCHULE"),
          ("25", "KULTUR"), ("26", "KULTUR"), ("27", "KULTUR"), ("28", "KULTUR"), ("42", "KULTUR"), ("57.5", "KULTUR"), ("61.1", "KU"), ("61.2", "INV")]

# Produkt → [(Saalekreis-Produkt, Abgrenzung, Status, Begründung, bei Ausnahmen Prüfvermerk von P)]. Grundlage: Produktblätter und Konten beider Haushaltspläne 2026.
_g3, _u3, _t3 = "gleich", "überwiegend gleich", "teilweise"
_pers = "Saalekreis bucht das Personal in diesem Produkt, Mansfeld-Südharz zentral in 363002: nur Zeile 22 ohne Zeile 10 vergleichen"
_uml = "Unterkünfte und Personal sind im Saalekreis in den Leistungsprodukten, hier teils in 315501 gebucht. Auch der Vergleich als Summe aller Asylprodukte ist nicht genehmigt (P, PR #414)"
ZUORDNUNG = {
    "363301": [("36331", _u3, "verwendbar", "Hilfen nach §§ 27 ff. SGB VIII. " + _pers)],
    "363302": [("36332", _u3, "verwendbar", "Unbegleitete minderjährige Ausländer. " + _pers)],
    "363401": [(sk, _t3, "Ausnahme geprüft", f"Ein Produkt für {was}: nur gegen die Summe aus 36341, 36342 und 36343 vergleichen, oder als Hilfen zur Erziehung gesamt: 363301, 363302 und 363401 gegen 36331, 36332, 36341, 36342 und 36343. " + _pers, "P2, PR #414, 23.12.2026")
               for sk, was in (("36341", "§ 41"), ("36342", "§ 42"), ("36343", "§ 35a SGB VIII"))],
    "363002": [("", "kein Gegenstück", "gesperrt", "Jugendamt allgemein mit dem Personal des Sozialen Dienstes; im Saalekreis auf die Hilfeprodukte verteilt")],
    "547101": [("54711", _u3, "verwendbar", "Aufgabenträger des Straßenpersonennahverkehrs. Unterschied: Saalekreis mit Straßenbahnlinie 5. Nur den Zuschuss (Zeile 22) und nur die Summe aus 241101 und 547101 mit der Summe aus 24111 und 54711 vergleichen, weil jeder Kreis Schülerverkehr und ÖPNV anders trennt")],
    "241101": [("24111", _u3, "verwendbar", "Träger der Schülerbeförderung nach § 71 SchulG LSA. Nur den Zuschuss (Zeile 22) und nur die Summe aus 241101 und 547101 mit der Summe aus 24111 und 54711 vergleichen, weil jeder Kreis Schülerverkehr und ÖPNV anders trennt")],
    "361001": [("36111", _u3, "verwendbar", "Finanzierung nach KiFöG LSA auf Kreisebene, einschließlich übernommener Elternbeiträge und durchgereichter Landesmittel. Nur den Zuschuss vergleichen: Saalekreis bucht in 36111 auch investive Weiterleitungen (2.417.000 EUR, HH2026_T1 S. 637)")],
    "312101": [("31211", _t3, "gesperrt", "Mansfeld-Südharz: gemeinsame Einrichtung mit eigenem Personal (3,12 Mio. EUR kommunaler Finanzierungsanteil). Saalekreis: Optionskommune mit Eigenbetrieb. Der Zuschuss bleibt gesperrt. Freigegeben von P2 (PR #414, 23.12.2026) ist nur der Leistungsaufwand für Unterkunft und Heizung: Konto 546100 (32.550.000 EUR, S. 581) gegen die Saalekreis-Konten 546100 und 546110 zusammen (HH2026_T1 S. 566)")],
    "312201": [("31221", "ungeprüft", "gesperrt", "Eingliederungsleistungen bei gemeinsamer Einrichtung und Optionskommune verschieden organisiert")],
    "312301": [("31231", _g3, "verwendbar", "Einmalige Leistungen nach § 24 Abs. 3 SGB II, nur Leistungsaufwand")],
    "312601": [("31261", _g3, "verwendbar", "Bildung und Teilhabe nach § 28 SGB II, nur Leistungsaufwand und Bundeserstattung")],
    "314101": [("31411", _g3, "verwendbar", "Leistung zahlt das Land; in beiden Plänen nur Verwaltungsaufwand")],
    "313101": [("31311", _t3, "gesperrt", _uml)], "313201": [("31321", _t3, "gesperrt", _uml)], "313501": [("31351", _t3, "gesperrt", _uml)],
    "313401": [("31341", "ungeprüft", "gesperrt", "Arbeitsgelegenheiten nach § 5 AsylbLG, Kleinstbetrag, nicht geprüft")],
    "313301": [("31331", _t3, "gesperrt", "Krankenleistungen nach § 4 AsylbLG. Asyl ist nur als Summe aller Asylprodukte vergleichbar, und das Personal ist verschieden verteilt")],
    "315501": [("", "kein Gegenstück", "gesperrt", "Gemeinkosten der Unterkünfte nach Aufnahmegesetz; im Saalekreis in 31311 und 31321 enthalten")],
    "346101": [("34611", _g3, "gesperrt", "In beiden Plänen nur Verwaltungsaufwand, das Wohngeld zahlt das Land. Lutherstadt Eisleben und Sangerhausen bearbeiten Wohngeld selbst: Bezug sind 81.132 Einwohner (129.029 − 22.505 − 25.392, STALA_6A102_2024_12 S. 9 und 36), nicht der ganze Kreis. Freigabe durch P offen")],
    "311402": [("31141", _g3, "verwendbar", "Hilfen zur Gesundheit nach 5. Kapitel SGB XII samt Erstattungen an Krankenkassen. Saalekreis mit Personal: ohne Zeile 10 vergleichen")],
    "311101": [("31111", _g3, "verwendbar", "Hilfe zum Lebensunterhalt nach 3. Kapitel SGB XII")],
    "311202": [("31121", _g3, "verwendbar", "Leistung zahlt das Land; in beiden Plänen nur Verwaltungsaufwand")],
    "311502": [("31151", _u3, "verwendbar", "Hilfen nach 8. und 9. Kapitel SGB XII")],
    "311602": [("31161", _g3, "verwendbar", "Grundsicherung nach 4. Kapitel SGB XII mit Bundeserstattung")],
    "341101": [("34111", _g3, "verwendbar", "Unterhaltsvorschussgesetz mit Landeserstattung und Rückgriff. Nur den Zuschuss vergleichen: Saalekreis bucht Wertberichtigungen brutto (HH2026_T1 S. 635)")],
    "343101": [("34311", _u3, "verwendbar", "Betreuungsbehörde, in beiden Plänen Personal und Sachaufwand")],
    "345101": [("34511", _g3, "verwendbar", "Bildung und Teilhabe nach § 6b BKGG")],
    "344101": [("34411", "ungeprüft", "gesperrt", "Nicht geprüft")], "331101": [("33111", "ungeprüft", "gesperrt", "Förderrichtlinien nicht verglichen")],
    "611101": [("61111", _u3, "verwendbar", "Schlüsselzuweisungen, Auftragskostenpauschale, Kreisumlage und Landesmittel SGB II in beiden Plänen in diesem Produkt")],
    "612101": [("61211", _t3, "gesperrt", "Zinsen für Investitions- und Liquiditätskredite. Saalekreis bucht in 61211 auch 962.200 EUR Finanzerträge (HH2026_T1 S. 771), Mansfeld-Südharz die Zinserträge in 614001 (S. 760)")],
}

# Abweichende Bezugsgröße der Zuordnung, sonst „Einwohner gesamt“
BEZUG = {"346101": "Einwohner außerhalb der Städte mit eigener Wohngeldstelle"}

LUECKEN = [
    ("fassung", "Neufassung", "Dokument fehlt", "Ein Planband mit eingearbeiteter Kreisumlage ist nicht veröffentlicht. Die Neufassung ist aus Planband und Tabelle aenderung berechnet und gegen Satzung und Vorbericht geprüft", PLAN, 97),
    ("wert", "2027–2029", "nicht im Dokument", "Die Finanzplanung 2027–2029 enthält keine Kreisumlage; neue Werte sind nicht gedruckt. Erträge, Einzahlungen und Salden dieser Jahre sind nicht verwendbar", PLAN, 97),
    ("aenderung", "216101", "nicht im Dokument", "Änderungen 2027 bei Investitionen (Erweiterungsbau Sekundarschule Th. Müntzer) nur im Text, nicht als Planwert erfasst", VB, 65),
    ("aenderung", "Kredit", "nicht im Dokument", "Minderung der Kreditermächtigung um 935.700 EUR steht nur im Gesamtfinanzplan, weil Teilfinanzpläne keine Finanzierungstätigkeit drucken", VB, 67),
    ("wert", "Finanzplan Konto 785100", "nicht im Dokument", "Vorbericht druckt für Hochbau weiter 30.293.700 EUR, obwohl die Einzelposten und Zeile 20 die Erhöhung um 950.000 EUR enthalten. Kontowert daher berechnet (31.243.700 EUR)", VB, 62),
    ("textabschnitt", "Konsolidierungskonzept Anlagen S. 1–2", "noch nicht erfasst", "Ergebnis- und Finanzrechnung bis 2034 nicht erfasst: Folgejahre sind für Vergleiche gesperrt", HKK_A, 1),
    ("Nachtrag1", "Nachtragsplan", "Dokument fehlt", "Kein Nachtragsplan und kein Vorbericht veröffentlicht. Wofür die 23.514.500 EUR höheren Auszahlungen anfallen, steht nicht in der Satzung", NT, 1),
    ("Beschluss", "Planwerte 10.12.2025", "Dokument fehlt", "Planband der beanstandeten Fassung liegt nicht vor; für den Vergleich nicht nötig", PM1, 1),
    ("teilhaushalt", "Budgets", "nicht im Dokument", "Der Plan hat keine Teilhaushalte. Die 62 Budgets (S. 15–17) folgen den Ämtern und Kostenstellen und lassen sich nicht auf Produkte verteilen. th_nr ist hier der Produktbereich, ohne eigene Planwerte", PLAN, 15),
    ("wert", "Teilfinanzplan B", "noch nicht erfasst", "Einzelne Investitionsmaßnahmen mit Verpflichtungsermächtigungen (S. 1067–1223) nicht einzeln erfasst; Summen je Produkt sind enthalten", PLAN, 1067),
    ("stelle", "Nachwuchs und befristete Projektstellen", "noch nicht erfasst", "Anlage zum Stellenplan (Teil II S. 61–64) nicht erfasst", STELLEN, 61),
    ("Wirtschaftspläne", "Eigenbetriebe und Beteiligungen", "noch nicht erfasst", "Teil II ab S. 65 und Beteiligungsbericht nicht erfasst; Fahrplankilometer und Fahrgäste der Verkehrsgesellschaft stehen nur dort", STELLEN, 65),
    ("kennzahl", "HZE", "nicht im Dokument", "Keine Fallzahlen und Kostensätze der Hilfen zur Erziehung; der Plan nennt nur den Anteil stationär betreuter Kinder", PLAN, 281),
    ("kennzahl", "OEPNV", "nicht im Dokument", "Keine Leistungsdaten zum ÖPNV, nur die Zahl der Förderanträge", PLAN, 316),
    ("kennzahl", "KITA, ASYL, WOGG, KRH", "nicht im Dokument", "Keine absoluten Fallzahlen (betreute Kinder, Leistungsberechtigte, Wohngeldhaushalte, Krankenhilfe)", PLAN, 273),
]

# Dasselbe für die Prüfungen von baue_db.py → daten/erklaerungen.csv: (Prüfart, Bezug, Erklärung)
ERKLAERUNGEN = [
    ("Änderung: gedruckter neuer Wert", "Neufassung Finanzplan gesamt Z. 24  2026",
     "Differenz 935.700 EUR = geänderte Investitionen (Einzahlungen +1.812.600, Auszahlungen +876.900 EUR, Vorbericht S. 59–63). Sie stehen im Plan Investition und werden nicht in den Finanzplan fortgeschrieben; der gedruckte Wert gilt"),
    ("Gesamtplan → Satzung", "Nachtrag1 Auszahlungen aus laufender Verwaltungstätigkeit",
     "Differenz 23.514.500 EUR = Erhöhung laut § 1 der Nachtragssatzung (S. 1). Ein Nachtragsplan mit den einzelnen Ansätzen ist nicht veröffentlicht"),
]

# Abweichungen, die aus dem Druck selbst stammen: (Prüfart, regulärer Ausdruck auf den Bezug, Erklärung)
_v = "Verwahrgelder (Konto 699980) und Vorschüsse (Konto 799980) stehen nur im Gesamtfinanzplan (S. 106, 108), keinem Produkt zugeordnet; die Differenz entspricht genau diesen Konten"
_n = "Investitionszuweisungen und Hochbau 2027 sind in den Teilplänen um je 181.500 EUR höher als im Gesamtplan gedruckt (S. 106 ff.); der Saldo stimmt. Betrifft nur 2027 (gesperrt)"
ABWEICHUNG_ERKLAERT = [
    ("Produkte → Gesamtplan", r"^Planband Finanzplan Z\. (6|8|13|15|16) \d{4}$", _v),
    ("Produkte → Gesamtplan", r"^Planband Finanzplan Z\. (17|20) 2027$", _n),
]

UNTERTITEL = {
    "haupt": {("I.", "Strukturdaten"), ("1.", "Gesetzliche Grundlagen"), ("1.1", "Inhalt der einzelnen Positionen des Ergebnis- und Finanzplanes"), ("1.2", "Ziele und Kennzahlen"),
              ("2.", "Verwaltungsgliederung"), ("2.1", "Bevölkerungsentwicklung"), ("2.2", "Einrichtungen und Liegenschaften"), ("3.", "Steuerkraft der Kommunen"), ("4.", "Erwerbstätigkeit"),
              ("5.", "Aufteilung der Fraktionen"), ("II.", "Rückblick auf das Jahr 2024"), ("III.", "Rückblick auf den Haushaltsplan 2025"), ("IV.", "Ausblick auf die Jahre 2026 ff."),
              ("1.", "Aktuelle allgemeine finanzwirtschaftliche Rahmenbedingungen"), ("2.", "Wesentliche Ziele des Verwaltungshandelns"), ("3.", "Eckdaten des Haushaltes 2026"),
              ("3.1", "Ergebnisplan"), ("3.1.1", "Ertragsstruktur"), ("3.1.2", "Aufwandstruktur"), ("3.2", "Budgetierung/Dezentrale Ressourcenverantwortung"), ("4.", "Finanzplan"),
              ("4.1", "Einzahlungen"), ("4.2", "Auszahlungen"), ("5.", "Investitionstätigkeit"), ("V.", "Sonstiges"), ("1.", "Übersicht über die Verbindlichkeiten des Landkreises Mansfeld-Südharz"),
              ("2.", "Entwicklung des ordentlichen-/ außerordentlichen Ergebnisses"), ("3.", "Rücklagen"), ("4.", "Vorschriften zum Haushaltsausgleich"), ("VI.", "Prognose/ Mittelfristige Finanzplanung"),
              ("VII.", "Kennzahlen zur Beurteilung der finanziellen Leistungsfähigkeit")},
    "zwischen": {"Berechnung der Kreisumlage", "Aufgabenbezogene Leistungsbeteiligungen", "Verpflichtungsermächtigungen", "Saldo aus Investitionstätigkeit"},
    "verfuegung": [((2, "Begründung:"), "Begründung: Sachverhalt"), ((3, "Der Beschluss des Landkreises Mansfeld-Südharz über die Haushaltssatzung für das Jahr 2026"), "Begründung 1: Haushaltssatzung und Konsolidierungskonzept"),
                   ((7, "2."), "Begründung 2: Kreditaufnahmen"), ((8, "3."), "Begründung 3: Verpflichtungsermächtigungen"), ((9, "4."), "Begründung 4: Aufschiebende Bedingung"),
                   ((10, "5."), "Begründung 5: Liquiditätskredite"), ((10, "6."), "Begründung 6: Kreisumlage"), ((12, "7."), "Begründung 7: Haushaltssperre"), ((13, "Hinweise:"), "Hinweise")],
    "hkk": ["1. Allgemeines/ Aufstellungsverpflichtung", "2.1 Haushaltssituation des Landkreises", "2.2 Schuldenstand", "2.3 Umsetzung des Haushaltskonsolidierungsprogramms",
            "2.4 Darstellung der Wahrnehmung der Aufgaben im übertragenen Wirkungskreis und eigenem Wirkungskreis", "2.5 Mitgliedschaft in Verbänden und Vereinen/ Freiwillige Aufgaben",
            "2.6 Entwicklung der Produktbereiche", "2.7 Zuschüsse an Gesellschaften", "2.8 Eigenbetriebe", "3 Weitere Haushaltskonsolidierung", "3.1 Mittelfristige Finanzplanung",
            "3.2.1 Bisherige, weiterführende Konsolidierungsmaßnahmen", "3.2.2 Weitere Konsolidierungspotentiale"],
    "themen": [(r"[Kk]reisumlage|Steuerkraft", "KU"), (r"Soziale Leistungen in|Soziale Leistungen an natürliche Personen in", "HZE"),
               (r"Soziale Leistungen", "SOZ"), (r"^Transferaufwendungen", "KITA"), (r"^Transferaufwendungen", "OEPNV"), (r"^Aufgabenbezogene Leistungsbeteiligungen|Sonstige ordentliche Aufwendungen", "KDU"),
               (r"Sonstige ordentliche Aufwendungen", "SBEF"), (r"Sonstige ordentliche Aufwendungen", "KRH"), (r"Investition|Kreditaufnahmen|Verpflichtungsermächtigungen", "INV"),
               (r"Liquiditätskredite|Verbindlichkeiten", "LIQ"), (r"Konsolidierungskonzept|Haushaltssperre|[Kk]onsolidierung|Einzelmaßnahme|Maßnahme", "HKK"),
               (r"Kosten der Unterkunft|Jobcenter", "KDU"), (r"Personal", "PERS"), (r"Novalis", "KULTUR"), (r"VGS Südharz", "OEPNV")],
}
