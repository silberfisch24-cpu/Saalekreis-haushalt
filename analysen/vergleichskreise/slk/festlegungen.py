"""Festlegungen von Hand zum Haushalt 2026 des Salzlandkreises (T42): Dokumente, Satzung, Seiten, Zuordnungen, Lücken. Gelesen von erfassen.py."""
import re

ORDNER = "/mnt/project-files/vergleichskreise/salzlandkreis/"
PLAN, HKK, PM, STALA = "SLK_HH2026_PLAN", "SLK_HKK2026", "SLK_HH2026_LVWA_PM", "STALA_6A102_2024_12"
GILT, VOR = "Beschluss", "Beschluss vor Verteilung"

DOKUMENTE = {
    PLAN: dict(fassung=GILT, art="Haushaltsplan", titel="Haushaltssatzung und Haushaltsplan 2026 mit Vorbericht, Teilplänen, Stellenplan und Anlagen", vorlage_nr="B/0152/2025", stand_datum="2025-12-03",
               datei=ORDNER + "SLK_HH2026_Anl1_Haushaltssatzung-und-Haushaltsplan.pdf", quelle_url="bi.salzlandkreis.de, kvonr 5166", vorzeichen="Aufwand positiv",
               ist_stand="vorläufiges Rechnungsergebnis 2024, Ausdruck 29.10.2025", vollstaendig=1, hinweis="Anlage 1 der Beschlussvorlage, einschließlich Änderungsantrag (S. 21)"),
    "SLK_HH2026_BESCHLUSS": dict(fassung=GILT, art="Satzung", titel="Beschlussauszug Haushaltssatzung und Haushaltsplan 2026", vorlage_nr="B/0152/2025/9", stand_datum="2025-12-03",
                                 datei=ORDNER + "SLK_HH2026_Beschlussauszug.pdf", quelle_url="bi.salzlandkreis.de, kvonr 5166", vollstaendig=1, hinweis="30 Ja, 12 Nein, 3 Enthaltungen"),
    HKK: dict(fassung=GILT, art="Haushaltskonsolidierungskonzept", titel="Fortschreibung des Haushaltskonsolidierungskonzeptes 2026–2034", stand_datum="2025-12-03",
              datei=ORDNER + "SLK_HKK2026-2034_3_Anlage---Fortschreibung-des-Haushaltskonsolidierungskonzepte.pdf", quelle_url="bi.salzlandkreis.de, kvonr 5165", vollstaendig=1),
    PM: dict(fassung=GILT, art="Pressemitteilung", titel="LVwA genehmigt Haushaltssatzung 2026 des Salzlandkreises unter Auflagen (Nr. 22/2026)", stand_datum="2026-01-26",
             datei=ORDNER + "SLK_HH2026_Genehmigung_LVwA-PM_2026-01-26.pdf", quelle_url="presse.sachsen-anhalt.de", vollstaendig=1, hinweis="Ersatz für den nicht veröffentlichten Genehmigungsbescheid"),
    STALA: dict(fassung="", art="Statistik", titel="Bevölkerung der Gemeinden, Stand 31.12.2024 (6A102)", stand_datum="2024-12-31",
                datei="/mnt/project-files/vergleichskreise/gemeinsam/6A102_06_2024_A.pdf", quelle_url="www.statistischebibliothek.de", vollstaendig=1),
}
FASSUNGEN = [
    dict(fassung=VOR, rang=1, geltend=0, textstand="beschlossen", beschluss_datum="2025-12-03", aufsicht_status="genehmigt mit Auflagen",
         hinweis="Derselbe beschlossene Haushalt, aber vor Verteilung der Kostenstellen auf Produkte (S. 107–163). Nur Gesamt- und Teilergebnispläne, je Produkt nicht gedruckt"),
    dict(fassung=GILT, rang=2, geltend=1, textstand="beschlossen", beschluss_datum="2025-12-03", aufsicht_status="genehmigt mit Auflagen",
         hinweis="Beschluss B/0152/2025/9, genehmigt mit Haushaltssperre (Pressemitteilung vom 26.01.2026). Ergebnisse nach Verteilung der Kostenstellen (S. 80–93 und 165–177)"),
]
SATZUNG = [
    ("Gesamtbetrag der Erträge", 465845200, "EUR", "", PLAN, 5), ("Gesamtbetrag der Aufwendungen", 501626500, "EUR", "", PLAN, 5),
    ("Einzahlungen aus laufender Verwaltungstätigkeit", 456489900, "EUR", "", PLAN, 5), ("Auszahlungen aus laufender Verwaltungstätigkeit", 487664100, "EUR", "", PLAN, 5),
    ("Einzahlungen aus Investitionstätigkeit", 18546200, "EUR", "", PLAN, 5), ("Auszahlungen aus Investitionstätigkeit", 19015100, "EUR", "", PLAN, 5),
    ("Einzahlungen aus Finanzierungstätigkeit", 5599000, "EUR", "", PLAN, 5), ("Auszahlungen aus Finanzierungstätigkeit", 7767000, "EUR", "", PLAN, 5),
    ("Kreditermächtigung", "", "", "Eine Kreditermächtigung wird nicht veranschlagt.", PLAN, 6), ("Verpflichtungsermächtigungen", 31030300, "EUR", "", PLAN, 6),
    ("Höchstbetrag der Liquiditätskredite", 153392000, "EUR", "", PLAN, 6), ("Umlagesatz der Kreisumlage", 38.22, "%", "", PLAN, 6),
    ("Wertgrenze Einzelausweisung Investitionen", 20000, "EUR", "", PLAN, 7),
]
AUFSICHT = [
    (GILT, "Genehmigung", "Haushaltssatzung 2026 geprüft und genehmigt, mit Auflagen verbunden", "", "", "2026-01-26", PM, 1),
    (GILT, "Haushaltssperre", "Der Landrat verfügt mit Vollziehbarkeit der Haushaltssatzung eine haushaltswirtschaftliche Sperre. Ziel ist eine Verbesserung des Finanzplanergebnisses um mindestens 4,7 Millionen Euro.", 4700000, "", "2026-01-26", PM, 1),
    (GILT, "Genehmigung", "Höchstbetrag der Liquiditätskredite in Höhe von rund 153 Mio. Euro", 153392000, "", "2026-01-26", PM, 1),
    (GILT, "Genehmigung", "Erhöhung des Hebesatzes der Kreisumlage von 36,65 auf 38,22 Prozent", "", "", "2026-01-26", PM, 1),
]
EINWOHNER = [dict(jahr=j, stichtag=f"{j}-12-31", anzahl=n, altersgruppe="gesamt", basis="laut Plan ohne Angabe", dokument_id=PLAN, pdf_seite=15)
             for j, n in ((2020, 187457), (2021, 185495), (2022, 183727), (2023, 182296), (2024, 180771))]
EINWOHNER.append(dict(jahr=2024, stichtag="2024-12-31", anzahl=180771, altersgruppe="gesamt", basis="Zensus 2022", dokument_id=STALA, pdf_seite=9))
TEILHAUSHALTE = [
    ("1", "Bereich Landrat", PLAN, 168), ("2", "FB I Zentraler Service, Finanzen, Recht, Ordnung und Sicherheit, Umwelt und Kreisentwicklung", PLAN, 170), ("3", "Verwaltungsdirektion", PLAN, 172),
    ("4", "FB II Soziales, Jugend, Bildung und Kultur, Gesundheit, Brand- und Katastrophenschutz, Rettungsdienst und Bauordnung", PLAN, 174),
    ("5", "Leistungen Eigenbetriebe/Allgemeine Finanzwirtschaft", PLAN, 176),
]
# (Fassung, Plan, Ebene, Schlüssel, PDF-Seiten)
PLANSEITEN = [
    (VOR, "Ergebnisplan", "gesamt", "gesamt", (107,)), (GILT, "Ergebnisplan", "gesamt", "gesamt", (165,)), (GILT, "Finanzplan", "gesamt", "gesamt", (108, 109)),
    *[(VOR, "Ergebnisplan", "teilhaushalt", th, s) for th, s in (("1", (110, 111)), ("2", (116, 117)), ("3", (133, 134)), ("4", (137, 138)), ("5", (159, 160)))],
    *[(GILT, "Ergebnisplan", "teilhaushalt", th, s) for th, s in (("1", (168, 169)), ("2", (170, 171)), ("3", (172, 173)), ("4", (174, 175)), ("5", (176, 177)))],
    *[(GILT, "Investition", "teilhaushalt", th, s) for th, s in (("1", (112, 113)), ("2", (118, 119)), ("3", (135, 136)), ("4", (139, 140)), ("5", (161, 162)))],
]

# ---------------------------------------------------------------- Produkte

# Eigene Bezeichnung für fünfstellige Produkte, die der Plan nur über ihre Leistungen druckt
PRODUKTNAMEN = {
    "11110": "Verwaltungssteuerung", "11130": "Zentrale Dienste", "11141": "Personal und Arbeitssicherheit", "11142": "Rechtsangelegenheiten", "11160": "Informationstechnik und Organisation",
    "11170": "Liegenschaften und Gebäudemanagement", "11180": "Presse- und Öffentlichkeitsarbeit", "12260": "Zulassungen und Fahrerlaubnisse", "12610": "Brandschutz", "12710": "Rettungsdienst",
    "12810": "Katastrophenschutz", "21610": "Sekundarschulen", "21710": "Gymnasien", "21910": "Gemeinschaftsschulen", "22110": "Förderschulen", "23110": "Berufsbildende Schulen", "24110": "Schülerbeförderung",
    "24211": "Ausbildungsförderung und Freitische", "24310": "Sonstige schulbezogene Aufgaben", "26310": "Kreismusikschulen", "27110": "Kreisvolkshochschulen", "27210": "Bibliotheken", "28100": "Kulturförderung",
    "31110": "Hilfe zum Lebensunterhalt", "31140": "Hilfen zur Gesundheit", "31150": "Hilfen nach 8. und 9. Kapitel SGB XII", "31160": "Grundsicherung im Alter und bei Erwerbsminderung",
    "31210": "Unterkunft und Heizung sowie Verwaltung SGB II", "31310": "Asyl: Hilfe zum Lebensunterhalt und Leistungen in besonderen Fällen", "31320": "Asyl: Grundleistungen",
    "31550": "Unterkünfte für Asylbewerber", "35180": "Sonstige soziale Hilfen, Projekte", "36110": "Förderung von Kindern in Tageseinrichtungen", "36201": "Projekte Jugendarbeit",
    "36311": "Projekte Jugendsozialarbeit und Kinderschutz", "36340": "Hilfe für junge Volljährige, vorläufige Maßnahmen, Eingliederungshilfe § 35a", "36351": "Adoption, Beistandschaft, Amtsvormundschaft",
    "36750": "Beratungsstellen Sucht und Jobcenter", "41410": "Zahn- und Jugendärztlicher Dienst", "41430": "Sozialpsychiatrischer Dienst und Gemeindepsychiatrie", "52110": "Bau- und Grundstücksordnung",
    "56110": "Immissionsschutz, Abfall- und Bodenschutz", "56140": "Klimaschutz und Klimaanpassung", "57110": "Wirtschaftsförderung und Projekte",
}
_THEMEN = [("2411", "SBEF"), ("547", "OEPNV"), ("361", "KITA"), ("312", "KDU"), ("313", "ASYL"), ("31550", "ASYL"), ("314", "EGH"), ("346", "WOGG"), ("31140", "KRH"), ("341", "UVG"), ("3633", "HZE"), ("3634", "HZE"),
           ("31", "SOZ"), ("33", "SOZ"), ("34", "SOZ"), ("35", "SOZ"), ("21", "SCHULE"), ("22", "SCHULE"), ("23", "SCHULE"), ("24", "SCHULE"), ("25", "KULTUR"), ("26", "KULTUR"), ("27", "KULTUR"), ("28", "KULTUR"),
           ("42", "KULTUR"), ("611", "KU"), ("612", "LIQ")]


def thema(p):
    return next((t for a, t in _THEMEN if p.startswith(a)), "SONST")


# Haushaltskonsolidierungskonzept S. 19–21: Anteile in v. H. für üW (übertragener Wirkungskreis), eW Pflicht und eW freiw. (eigener Wirkungskreis)
_UEW, _PFLICHT, _FREIW = "üW 100,00", "eW Pflicht 100,00", "eW freiw. 100,00"
_WIRKUNGSKREIS = {
    "111": "üW 19,04 / eW Pflicht 77,27 / eW freiw. 3,69", "11150": "üW 100", "11123": "üW 40,00 / eW Pflicht 60,00", "121": "üW 90,00 / eW Pflicht 10,00", "122": _UEW,
    "126": "üW 25,00 / eW Pflicht 75,00", "127": "üW 25,00 / eW Pflicht 75,00", "128": _UEW, "216": _PFLICHT, "217": _PFLICHT, "219": _PFLICHT, "221": _PFLICHT, "231": _PFLICHT, "241": _PFLICHT, "242": _UEW,
    "243": _PFLICHT, "251": _FREIW, "263": "eW Pflicht 25,00 / eW freiw. 75,00", "271": "eW Pflicht 25,00 / eW freiw. 75,00", "272": _FREIW, "281": _FREIW,
    "311": "SH örtlicher Träger: eW Pflicht 100,00; SH überörtlicher Träger: üW 100,00", "312": _PFLICHT, "313": _UEW, "315": _UEW, "31560": _FREIW, "31561": _FREIW, "331": "eW Pflicht 50,00 / eW freiw. 50,00",
    "341": _UEW, "343": _UEW, "344": _UEW, "345": _UEW, "346": _UEW, "351": _PFLICHT, "361": _PFLICHT, "362": _PFLICHT, "36201": _FREIW, "363": "üW 3,00 / eW Pflicht 97,00", "36311": _FREIW, "367": _PFLICHT,
    "412": "üW 70,00 / eW Pflicht 30,00", "414": "üW 70,00 / eW Pflicht 30,00", "421": _FREIW, "511": _UEW, "521": _UEW, "522": _UEW, "523": _UEW, "542": _PFLICHT, "547": _PFLICHT, "552": _UEW, "554": _UEW,
    "561": _UEW, "571": _FREIW, "573": _UEW, "611": "eW Pflicht 95,44 / eW freiw. 4,56", "612": "üW 19,04 / eW Pflicht 77,27 / eW freiw. 3,69",
}


def rechtsbindung(p):
    return _WIRKUNGSKREIS.get(p) or _WIRKUNGSKREIS.get(p[:3], "")


# ---------------------------------------------------------------- Investitionen

_CODE = {"500": 13, "001": 13, "510": 11, "515": 11, "525": 9, "550": 1, "555": 1}


def investitionszeile(nr, name, zahlen):
    """Code der Maßnahme → Zeile im Investitionsblock (gemeinsam/positionen.csv); .900 = Anteile Dritter, Richtung nach dem Vorzeichen."""
    code = nr.split(".")[2]
    if "Grunderwerb" in name:
        return 10
    return _CODE[code] if code != "900" else 1 if any(z.startswith("-") for z in zahlen) else 13


# Leistungen, die nur in der Übersicht S. 88–93 stehen und in S. 80–87 fehlen: (Nummer, Teilhaushalt)
NUR_ZWEITE_UEBERSICHT = [("11170.01.03", "2"), ("24110.06", "2")]

# ---------------------------------------------------------------- Stellenplan: (Titel, von, bis, Ebene, Schlüssel, Gruppe, nur die Summe)
STELLENTEILE = [
    ("Beamte", 186, 188, "gesamt", "gesamt", "Beamte", False), ("darunter Beamte in Eigenbetrieben", 189, 189, "gesamt", "gesamt", "Sonstige", True),
    ("darunter Beamte in Altersteilzeit, Freistellungsphase", 190, 190, "gesamt", "gesamt", "Sonstige", True), ("Beschäftigte", 191, 223, "gesamt", "gesamt", "Arbeitnehmer", False),
    ("darunter Beschäftigte in Altersteilzeit, Freistellungsphase", 224, 225, "gesamt", "gesamt", "Sonstige", True), ("Nachwuchskräfte", 226, 229, "gesamt", "gesamt", "Nachwuchs", False),
    ("Teilplan 1", 230, 233, "teilhaushalt", "1", "", False), ("Teilplan 2", 234, 247, "teilhaushalt", "2", "", False), ("Teilplan 3", 248, 252, "teilhaushalt", "3", "", False),
    ("Teilplan 3, Beamte in Altersteilzeit", 253, 253, "teilhaushalt", "3", "Sonstige", True), ("Teilplan 3, Beschäftigte in Altersteilzeit", 254, 255, "teilhaushalt", "3", "Sonstige", True),
    ("Teilplan 4", 256, 273, "teilhaushalt", "4", "", False),
]

# ---------------------------------------------------------------- Tabellen des Vorberichts: Seite → [(Zeilenanfang, Bezeichnung der Tabelle; "" = Ende)]
_ENT, _STO, _TRANS, _SOA = "Entwicklung Allgemeine Finanzwirtschaft", "Sonstige Transfererträge", "Transferaufwendungen", "Sonstige ordentliche Aufwendungen"
_KST = "Kostenstellen: "
TABELLEN = {
    24: [("Teilplan 1 Landrat", _KST + "Teilplan 1"), ("Teilplan 2 Zentrale", _KST + "Teilplan 2"), ("Teilplan 3 Verw", _KST + "Teilplan 3"), ("Teilplan 4 Soz", _KST + "Teilplan 4 und gesamt")],
    25: [("Vorkostenstellen IT - Anw", _KST + "IT-Anwendungsbetreuung"), ("Vorkostenstellen IT-AWB-Ed", _KST + "IT-AWB-Education"), ("Vorkostenstellen IT-AWB-Re", _KST + "IT-AWB-Rechenzentrum")],
    26: [("Vorkostenstellen IT-AWB-Leit", _KST + "IT-AWB-Leitstelle")],
    27: [("Fahrzeugkostenstellen", _KST + "Fahrzeuge"), ("Vorkostenstelle Zentrale", _KST + "Vorkostenstelle Zentrale Dienste"), ("Hauptkostenstelle Zentrale", _KST + "Hauptkostenstelle Zentrale Dienste")],
    28: [("Vorkostenstellen Education", _KST + "FD 14 Education"), ("Vorkostenstellen IT-Rech", _KST + "FD 14 Rechenzentrum"), ("Vorkostenstellen IT-Leit", _KST + "FD 14 Leitstelle"),
         ("Hauptkostenstelle Informations", _KST + "FD 14 Hauptkostenstelle")],
    29: [("Objektkostenstellen", _KST + "Objekte")],
    31: [("2.2.1", "Steuern und ähnliche Abgaben")], 32: [("2.2.2", "Zuwendungen und allgemeine Umlagen")], 33: [("2.2.2.1", "Zuweisungen nach dem FAG")], 34: [("2.2.2.2", "Zuweisungen für lfd. Zwecke")],
    37: [("2.2.2.4", "Aufgabenbezogene Leistungsbeteiligung"), ("2.2.3", _STO)], 38: [("2.2.4", "Öffentlich-rechtliche Leistungsentgelte")], 39: [("2.2.5", "Privatrechtliche Leistungsentgelte, Kostenerstattungen und Kostenumlagen")],
    41: [("2.2.6", "Sonstige ordentliche Erträge"), ("2.2.7", "Finanzerträge")], 43: [("2.3.1", "Personalaufwendungen")], 44: [("2.3.2", "Aufwendungen für Sach- und Dienstleistungen")], 47: [("2.3.3", _TRANS)],
    49: [("2.3.4", _SOA)], 51: [("2.3.5", "Zinsen und sonstige Finanzaufwendungen"), ("2.3.6", "Bilanzielle Abschreibungen")], 69: [("Allgemeine Finanzwirtschaft", "Allgemeine Finanzwirtschaft"), ("Entwicklung", _ENT)],
}
# Zeilen ohne alle sechs Werte: (Seite, Tabelle, Zeile) → (Jahre, Druck)
UNVOLLSTAENDIG_WERTE = {
    (27, _KST + "Vorkostenstelle Zentrale Dienste", "Erträge"): ((2024, 2025, 2026), ("58.988", "0", "0")),
    (27, _KST + "Fahrzeuge", "Erträge"): ((2024, 2025), ("2.757", "300")), (41, "Finanzerträge", "Sonstige Finanzerträge"): ((2024,), ("71",)),
    (51, "Zinsen und sonstige Finanzaufwendungen", "Zinsaufw. für FM-Rückzahlungen"): ((2025, 2026, 2027, 2028, 2029), ("10.000",) * 5),
}
UNVOLLSTAENDIG = {(27, "Erträge 58.988 0 0"), (51, "Zinsaufw. für FM-Rückzahlungen 10.000 10.000 10.000 10.000 10.000")}
# (Tabelle, Zeile mit der Summe, Zeilen mit den Teilen)
TABELLENSUMMEN = [
    ("Zuwendungen und allgemeine Umlagen", "Gesamt", ("Zuweisungen nach dem FAG", "Zuweisungen für lfd. Zwecke", "Kreisumlage", "Aufgabenbezogene Leistungsbeteiligung")),
    ("Zuweisungen nach dem FAG", "Zuweisungen nach dem FAG", ("Auftragskostenerstattung", "BEZ für Kinder- und Jugendhilfe", "BEZ für Schülerbeförderung", "BEZ für Unterhaltung der Kreisstraßen", "Schlüsselzuweisungen")),
    ("Aufgabenbezogene Leistungsbeteiligung", "Gesamt", ("Bürgergeld und Eingliederung", "Kosten der Unterkunft")), (_STO, "Gesamt", ("Grundsicherung im Alter", "Ersatz sozialer Leistungen")),
    ("Öffentlich-rechtliche Leistungsentgelte", "Gesamt", ("Verwaltungsgebühren", "Benutzungsgebühren")), ("Sonstige ordentliche Erträge", "Gesamt", ("Auflösung Sonderposten", "Bußgelder", "Nebenforderungen und Sonstiges")),
    ("Personalaufwendungen", "Personalaufwendungen gesamt", ("Personalkostenbudget", "Aufwendungen für Honorare")),
]
_PRODUKT = [
    (r"Tageseinr.*Pauschalen|Tageseinrichtungen Pausch", "36110"), (r"Tageseinr.*Eltern|Förderung von Kindern Eltern", "36110"), (r"^ÖPNV", "54710"), (r"^(Schülerverkehr|Freigestellter|Ausbildungsverkehr)", "24110"),
    (r"Radweg Schadeleben|Mitteldeutsche", ""), (r"Beratungsstellen", "36750"), (r"^Hilfe zur Erziehung", "36330"), (r"^Grundsicherung", "31160"), (r"^Unterhaltsvorschuss", "34110"),
    (r"^(Eingliederungshilfe für seelisch|Vorläufige Maßnahmen|Hilfe für junge)", "36340"), (r"^Hilfe zum Lebensunterhalt außerhalb", "31110"), (r"^Asyl Hilfe", "31310"), (r"^Asylleistungen für den Lebens", "31320"),
    (r"^Weitere Maßnahmen Kinder", "36320"), (r"^Übrige Hilfen", "36360"), (r"nach § 6b BKGG", "34510"), (r"nach § 28 SGB II", "31260"), (r"SGB II - Bürgergeld", "31240"), (r"Kosten der Unterkunft|^Verwaltung SGB II", "31210"),
    (r"SGB II Eingliederung", "31250"), (r"^Kreisstraßen", "54210"), (r"^Hilfe zur Gesundheit", "31140"), (r"^Rechtsangel", "11142"), (r"^Rettungsdienst Leit", "12710"), (r"^(Schlüsselzu|Auftragskostenerst|BEZ|Kreisumlage|SOBEZ|Ausgleichsl|Zuweisungen (nach dem )?FAG)", "61100"),
    (r"^Zinsa", "61200"),
]


def tabellenzeile(titel, name):
    return ("" if titel.startswith(_KST) else next((p for m, p in _PRODUKT if re.search(m, name)), "")), name


# „Ergebnisse ausgewählter Produkte nach Verteilung“ (S. 55–67), nur als Gegenprobe: Seite → [Leistungen je Tabellenzeile]; ein Kürzel steht für alle Leistungen, die so beginnen
AUSGEWAEHLT = {
    55: [["28100.02"], ["28100.04"], None], 60: [["12610"], ["12710"], None, None], 61: [["21610"], ["21710"], ["21910"], ["22110"], ["23110"], ["24310"]],
    62: [["26310"], ["27110"], ["27210"], ["25110"], ["25111"], ["28100.01"]], 63: [["31110.01", "31110.02", "31110.06", "31110.07", "31110.08", "31120", "31140", "31150"], ["31410"], ["31160"]],
    64: [["34110"], ["36110.01"], ["36110.02"], ["36200"], ["36201"], ["36310"], ["36311"], ["36320", "36330", "36340", "36351", "36360"]], 57: [["24110"], ["54710"], None],
    67: [["31110.05"], ["31210.01.02"], ["31210.02"], ["31230"], ["31240"], ["31250"], ["31260"], ["31310.01.03"], ["34510"], ["36750"]],
}

SCHULARTEN = {"Sekundarschulen": "21610", "Gemeinschaftsschulen": "21910", "Gymnasien": "21710", "Berufsbildende Schulen": "23110", "Förderschulen": "22110"}

# ---------------------------------------------------------------- Kennzahlen aus Text und Einzeltabellen
# (Produkt, Name, Definition, Einheit, Jahr, Wertart, Druck, Norm-Code, Fundort, Dokument, PDF-Seite, Zusatz)
V, K = "Vorbericht", "Konsolidierungskonzept"
_ew = dict(bezug="Einwohner gesamt")


def _reihe(produkt, name, definition, einheit, werte, norm, fundort, dok, seite, **zusatz):
    return [(produkt, name, definition, einheit, j, a, d, norm, fundort, dok, seite, zusatz) for j, a, d in werte]


_IST22 = lambda *d: [(j, "Ist" if j < 2025 else "Plan", x) for j, x in zip(range(2022, 2027), d)]
KENNZAHLEN = [
    ("61100", "Umlagesatz der Kreisumlage", "Umlagesatz v. H. der Umlagegrundlagen, Haushaltssatzung § 5", "%", 2026, "Plan", "38,22", "KU_SATZ", "Sonstiges", PLAN, 6),
    *_reihe("61100", "Umlagesatz der Kreisumlage", "Umlagesatz v. H.", "%", [(2024, "Plan", "37,99"), (2025, "Plan", "36,65")], "KU_SATZ", V, PLAN, 36),
    *_reihe("61100", "Umlagegrundlagen der Kreisumlage", "Summe aus Grundsteuer A und B, Gewerbesteuer, Gemeindeanteilen und Schlüsselzuweisungen", "EUR", [(2024, "Ist", "211.820.555"), (2025, "Plan", "228.214.084"), (2026, "Plan", "231.615.151")], "", V, PLAN, 36, **_ew),
    *_reihe("31310", "Hilfesuchende nach dem Asylbewerberleistungsgesetz", "Erwartete Zahl der Hilfesuchenden im Jahr", "Personen", [(2023, "Ist", "800"), (2024, "Ist", "960"), (2025, "Prognose", "894"), (2026, "Prognose", "770")], "ASYL_PERSONEN", V, PLAN, 40, **_ew),
    ("36340", "Inobhutnahmen außerhalb des Asylbereichs", "Annahme für 2026, Inobhutnahmen p. a.", "Fälle", 2026, "Prognose", "156", "HZE_ION", V, PLAN, 48, {**_ew, "leistung": "36340.02"}),
    ("31160", "Rechtskreiswechsel vom Jobcenter zum Fachdienst Soziales", "Fälle wegen Erreichens der Altersgrenze, ca.", "Fälle", 2026, "Prognose", "267", "", V, PLAN, 37, _ew),
    ("31210", "Rückgang der Bedarfsgemeinschaften", "Prognose für 2026", "%", 2026, "Prognose", "3", "", V, PLAN, 37),
    ("31210", "Bundesbeteiligung an den Kosten der Unterkunft", "v. H. der Nettoaufwendungen", "%", 2026, "Plan", "62,8", "", V, PLAN, 37),
    ("", "Personalkosten mit Gegenfinanzierung", "Personalkosten, die durch Fördermittel oder Erstattungen gegenfinanziert sind", "EUR", 2026, "Plan", "1.255.900", "", V, PLAN, 43, _ew),
    ("", "Kalkulierte Tarifsteigerung ab 01.04.2025", "Annahme für die Personalaufwendungen", "%", 2025, "Plan", "3", "", V, PLAN, 43),
    ("", "Kalkulierte Tarifsteigerung ab 01.05.2026", "Annahme für die Personalaufwendungen", "%", 2026, "Plan", "2,8", "", V, PLAN, 43),
    ("54710", "Zuschuss an die Kreisverkehrsgesellschaft netto", "Ohne den weitergereichten Ausgleich für das Deutschlandticket", "EUR", 2026, "Plan", "8.085.000", "", V, PLAN, 47, _ew),
    *[(p, "Kostendeckungsgrad", "Erträge zu Aufwendungen des Produkts nach Verteilung", "%", j, "Plan", d, "KOSTENDECKUNG", V, PLAN, 62) for p, d25, d26 in
      (("26310", "37,24", "32,66"), ("27110", "73,50", "57,82"), ("25110", "8,24", "13,60"), ("25111", "19,33", "25,89")) for j, d in ((2025, d25), (2026, d26))],
    *[k for name, werte in (
        ("Leistungsbeteiligung Bund für KdU", ("22.499.058", "24.653.727", "24.538.343", "24.303.600", "24.492.000")), ("Erträge aus Rückzahlungen", ("1.650.467", "2.057.166", "2.031.408", "2.250.000", "2.170.000")),
        ("Leistungsbeteiligung LK für KdU brutto", ("37.083.461", "40.881.714", "40.708.468", "40.500.000", "40.700.000")), ("Leistungsbeteiligung Darlehen für KdU", ("592.385", "529.637", "449.286", "450.000", "470.000")),
        ("Ergebnis Leistungen für Unterkunft und Heizung", ("13.821.756", "13.336.541", "14.588.003", "14.396.400", "14.508.000")),
        ("Erträge Landesmittel, SOBEZ (Ausgleich KdU)", ("9.235.318", "6.360.366", "6.329.439", "6.300.000", "5.711.600")), ("Zuschuss des Landkreises für KdU", ("4.586.439", "6.976.175", "8.258.564", "8.096.400", "8.796.400")),
        ("Verwaltungszuschuss SGB II", ("3.818.574", "3.829.463", "3.962.928", "4.130.800", "4.249.300")), ("Zuschuss des Landkreises SGB II einschließlich Verwaltung", ("1.938.333", "3.249.557", "12.221.492", "12.227.200", "13.045.700")))
      for k in _reihe("31210", name, "Tabelle zur Grundsicherung SGB II", "EUR", _IST22(*werte), "", V, PLAN, 68, **_ew)],
    *_reihe("", "Investitionskredite zu Beginn des Haushaltsjahres", "Gesamt", "EUR", _IST22("35.257.079", "28.828.996", "22.856.378", "18.468.706", "14.966.633"), "", V, PLAN, 73, **_ew),
    *_reihe("", "Investitionskredite je Einwohner", "Zu Beginn des Haushaltsjahres", "EUR/Einwohner", _IST22("191,90", "158,14", "126,44", "102,17", "82,79"), "SCHULDEN_EW", V, PLAN, 73, **_ew),
    *_reihe("", "Liquiditätskredite zu Beginn des Haushaltsjahres", "Gesamt", "EUR", _IST22("48.153.822", "52.503.185", "70.855.029", "90.463.977", "106.535.376"), "", V, PLAN, 73, **_ew),
    *_reihe("", "Liquiditätskredite je Einwohner", "Zu Beginn des Haushaltsjahres", "EUR/Einwohner", _IST22("262,09", "288,01", "391,96", "500,43", "589,34"), "", V, PLAN, 73, **_ew),
    *_reihe("", "Eigenkapital zum Jahresende", "Negativ = nicht durch Eigenkapital gedeckter Fehlbetrag", "EUR", [(j, "Ist" if j < 2025 else "Plan", d) for j, d in zip(range(2012, 2027), (
        "-80.453.061,73", "-76.021.088,28", "-69.014.303,19", "-64.886.517,58", "-56.047.417,07", "-50.887.453,10", "-49.555.578,19", "-41.489.112,85", "-29.988.326,90", "-17.675.939,31", "-5.585.677,15",
        "-5.900.789,45", "-32.832.636,86", "-50.162.436,86", "-85.943.736,86"))], "", V, PLAN, 52, **_ew),
    ("36330", "Pflegekinder", "Betreute Pflegekinder im Jahr 2025, einschließlich 83 in Verwandtenpflege", "Fälle", 2025, "Ist", "312", "HZE_FAELLE_VZP", K, HKK, 43, _ew),
    ("36330", "Pflegeverhältnisse in Dauer-, Kurz- und Bereitschaftspflege", "Teil der 312 Pflegekinder", "Fälle", 2025, "Ist", "229", "", K, HKK, 43, _ew),
    ("36330", "Pflegeverhältnisse in Verwandtenpflege", "Teil der 312 Pflegekinder", "Fälle", 2025, "Ist", "83", "", K, HKK, 43, _ew),
    ("36330", "Kosten für einen Heimplatz je Tag", "Derzeit ca.", "EUR/Tag", 2025, "Ist", "229", "HZE_KOSTEN_STAT_TAG", K, HKK, 44),
    ("36330", "Kosten für einen Heimplatz je Jahr", "Vergleichsrechnung, ca.", "EUR/Jahr", 2025, "Ist", "83.731", "", K, HKK, 44),
    ("36330", "Aufwand für eine Pflegefamilie je Tag und Pflegekind", "ca.", "EUR/Tag", 2025, "Ist", "44", "", K, HKK, 44),
    ("36330", "Aufwand für eine Pflegefamilie je Monat und Pflegekind", "ca.", "EUR/Monat", 2025, "Ist", "1.324", "", K, HKK, 44),
    ("36330", "Aufwand für eine Pflegefamilie je Jahr und Pflegekind", "ca.", "EUR/Jahr", 2025, "Ist", "15.888", "HZE_KOSTEN_PFLEGEFAMILIE", K, HKK, 44),
    ("36330", "Ambulante Familienhilfen in Bördeland, Barby und Calbe (Saale)", "Aufwendungen, ca.", "EUR", 2024, "Ist", "330.000", "", K, HKK, 45),
    ("36311", "Betreuungszeit je Familie in den Frühen Hilfen", "Durchschnitt", "Stunden", 2023, "Ist", "13,34", "", K, HKK, 46), ("36311", "Betreuungszeit je Familie in den Frühen Hilfen", "Durchschnitt", "Stunden", 2024, "Ist", "15,97", "", K, HKK, 46),
    ("36330", "Aufwand für Dolmetscher", "Etwa", "EUR", 2024, "Ist", "8.784", "", K, HKK, 47),
    *_reihe("34110", "Rückgriffsquote Unterhaltsvorschuss", "Einnahmen aus dem Unterhaltsrückgriff zu Leistungsausgaben, Salzlandkreis", "%", [(2021, "Ist", "21,32"), (2022, "Ist", "27,88"), (2023, "Ist", "26,09"), (2024, "Ist", "26,09")], "UVG_RUECKGRIFF", K, HKK, 49),
    *_reihe("34110", "Rückgriffsquote Unterhaltsvorschuss, Land Sachsen-Anhalt", "Landesquote", "%", [(2021, "Ist", "15,00"), (2022, "Ist", "16,23"), (2023, "Ist", "17,81"), (2024, "Ist", "15,25")], "", K, HKK, 49),
    ("31110", "Hausbesuche und Vor-Ort-Kontrollen in der Sozialhilfe", "Anlassbezogen", "Kontrollen", 2023, "Ist", "54", "", K, HKK, 42), ("31110", "Hausbesuche und Vor-Ort-Kontrollen in der Sozialhilfe", "Anlassbezogen", "Kontrollen", 2024, "Ist", "62", "", K, HKK, 42),
    ("31410", "Erstattung des Landes für Teilhabe- und Gesamtplanverfahren", "§ 2 Abs. 6 Satz 2 AG SGB IX, jährlich", "EUR", 2026, "Plan", "138.576", "", K, HKK, 42, _ew),
    ("54710", "Zuschuss an die Kreisverkehrsgesellschaft", "Zuschuss an die KVG laut Beteiligungsübersicht", "EUR", 2026, "Plan", "7.990.000", "", K, HKK, 23, _ew), ("54710", "Zuschuss an die Kreisverkehrsgesellschaft, Landesmittel", "Anteil am Zuschuss", "EUR", 2026, "Plan", "2.200.000", "", K, HKK, 23, _ew),
    ("54710", "Zuschuss an die Kreisverkehrsgesellschaft, Landkreismittel", "Anteil am Zuschuss", "EUR", 2026, "Plan", "5.790.000", "", K, HKK, 23, _ew),
    ("31210", "Anteil des Landkreises an den Verwaltungsaufwendungen SGB II", "v. H. der Verwaltungsaufwendungen von 27.955.000 EUR", "%", 2026, "Plan", "15,2", "", K, HKK, 24),
    ("54210", "Länge der Kreisstraßen", "rund", "km", 2026, "Ist", "366,340", "KREISSTRASSEN_KM", K, HKK, 25), ("54210", "Pauschale für die Unterhaltung je Kilometer Kreisstraße", "An den Kreiswirtschaftsbetrieb", "EUR/km", 2026, "Plan", "8.500", "KREISSTRASSEN_EUR_KM", K, HKK, 25),
    ("", "Zuschuss für freiwillige Leistungen", "Auszahlungen abzüglich Einzahlungen", "EUR", 2026, "Plan", "7.265.074", "", K, HKK, 50, _ew), ("", "Anteil der freiwilligen Leistungen", "Zuschuss zu Auszahlungen aus laufender Verwaltungstätigkeit", "%", 2026, "Plan", "1,49", "FREIWILLIG_ANTEIL", K, HKK, 50),
    *[(p, f"Freiwilliger Zuschuss: {n}", f"Freiwilliger Anteil {q} v. H. des Produkts, Aufwendungen abzüglich Erträge nach Verteilung", "EUR", 2026, "Plan", d, "", K, HKK, 50, _ew) for p, n, q, d in (
        ("25110", "Wissenschaftliche Museen", "100,00", "1.112.250"), ("26310", "Kreismusikschulen", "75,00", "1.185.282"), ("27110", "Kreisvolkshochschulen", "75,00", "725.097"), ("27210", "Bibliothek", "100,00", "451.607"),
        ("28100", "Kultur", "100,00", "1.869.460"), ("31560", "Frauenhaus", "100,00", "38.900"), ("31561", "Mehrgenerationenhaus", "100,00", "20.000"), ("36201", "Projekte Jugendarbeit", "100,00", "90.374"),
        ("36311", "Projekte Kinder- und Jugendschutz", "100,00", "460.106"), ("53610", "Breitband", "100,00", "7.800"), ("57110", "Wirtschaftsförderung", "100,00", "522.128"))],
    ("", "Stellenbedarf laut Stellenplan", "Vollzeitäquivalente", "VZÄ", 2026, "Plan", "989,014", "STELLEN_GESAMT", K, HKK, 51, _ew),
    ("", "Planbare Personalabgänge 2026–2035", "Altersabgänge, Summe der Jahre 2026 bis 2035", "Personen", 2026, "Prognose", "237", "", K, HKK, 51), ("", "Planbare Personalabgänge 2026", "Altersabgänge im Jahr", "Personen", 2026, "Prognose", "10", "", K, HKK, 51),
    ("11141", "Beamtendienstposten mit Umlage ohne Beamte", "Nicht mit Beamten besetzt, Umlage an den KVSA", "Stellen", 2025, "Ist", "93", "", K, HKK, 52),
]

_FREI = {("Transferaufwendungen", n): g for n, g in (
    ("Grundsicherung", "Leistungen nach dem 4. Kapitel SGB XII"), ("Unterhaltsvorschussleistungen", "Leistungen nach dem Unterhaltsvorschussgesetz"),
    ("Hilfe zum Lebensunterhalt außerhalb der Einrichtung", "Leistungen nach dem 3. Kapitel SGB XII außerhalb von Einrichtungen; stationäre Leistungen sind nicht enthalten"),
    ("Eingliederungshilfe für seelisch behinderte Menschen", "Leistungen nach § 35a SGB VIII"), ("Hilfe für junge Volljährige", "Leistungen nach § 41 SGB VIII"), ("Bildung und Teilhabe nach § 6b BKGG/ BuT", "Leistungen nach § 6b BKGG"))}
_FREI.update({("Sonstige ordentliche Aufwendungen", n): g for n, g in (
    ("Leistungen SGB II - Kosten der Unterkunft", "Leistungen nach § 22 SGB II, beide Kreise Optionskommune mit Eigenbetrieb"), ("Bildung und Teilhabe nach § 28 SGB II", "Leistungen nach § 28 SGB II"),
    ("Hilfe zur Gesundheit SGB XII (Krankenhilfe)", "Erstattungen an Krankenkassen nach dem 5. Kapitel SGB XII, laut Vorbericht S. 50 vor allem für Personen aus der Ukraine"))})


def freigabe(name, definition, jahr):
    """→ (Vergleichsstatus, Begründung) je Kennzahl. Verwendbar ist nur, was reiner Leistungsaufwand des Kreises im Jahr 2026 ist."""
    if jahr != 2026:
        return "gesperrt", "Nicht Haushaltsjahr 2026"
    if (definition, name) in _FREI:
        return "verwendbar", _FREI[(definition, name)] + ". Reiner Leistungsaufwand ohne Personal und Verteilung; nur dem Leistungsaufwand 2026 des Saalekreises gegenüberstellen, nicht dem Zuschuss. Planwert"
    if name == "Umlagesatz der Kreisumlage":
        return "verwendbar", "Umlagesatz der beschlossenen und genehmigten Haushaltssatzung 2026, ein Satz für alle Umlagegrundlagen. Der Saalekreis staffelt 2026: 39 v. H. der Schlüsselzuweisungen, " \
            "41 v. H. der Grundsteuern und der Gemeindeanteile an Einkommen- und Umsatzsteuer, 45 v. H. der Gewerbesteuer (HH2026_T1 S. 9). Nur je Umlagegrundlage vergleichen, keinen Durchschnitt bilden. Planwert"
    if name == "Hilfe zur Erziehung" and definition == "Transferaufwendungen":
        return "gesperrt", "Reiner Leistungsaufwand, aber der Plan trennt Hilfen für unbegleitete minderjährige Ausländer nicht ab; nur der Summe aus 36331 und 36332 gegenüberstellen. Ausnahme durch P zu prüfen"
    if name == "Vorläufige Maßnahmen zum Schutz von Kindern" and definition == "Transferaufwendungen":
        return "gesperrt", "Enthält unbegleitete minderjährige Ausländer (Vorbericht S. 48). Ausnahme durch P zu prüfen"
    if "nach Verteilung" in definition:
        return "gesperrt", "Enthält verteilte Gemeinkosten für Gebäude und IT, die der Saalekreis nicht auf Produkte verteilt"
    return "gesperrt", "Abgrenzung zum Saalekreis noch nicht geprüft"


# ---------------------------------------------------------------- Texte: (Seite, Gliederung, Titel, letzte Seite der Gliederung)

def _gliederung(ende, *z):
    return [(*e, ende) for e in z]


VORBERICHT = _gliederung(78,
    (15, "II.", "Rechtsgrundlagen"), (15, "III.", "Allgemeines"), (15, "1.", "Einwohnerzahlen am 31.12."), (16, "2.", "Übersicht über die Einwohner der Städte, Gemeinden, Verbandsgemeinden im Salzlandkreis"),
    (17, "3.", "Anzahl der Schüler je Schule"), (19, "IV.", "Rückblick auf das Haushaltsjahr 2024"), (19, "1.", "Ergebnisrechnung"), (20, "2.", "Finanzrechnung"), (21, "V.", "Haushaltsplan 2026"), (21, "1.", "Eckwerte zum Ergebnis- und Finanzplan"),
    (21, "1.1", "Eckwerte zum Ergebnisplan"), (22, "1.2", "Eckwerte zum Finanzplan"), (23, "1.3", "Abweichungen zwischen Ergebnis- und Finanzplan"), (24, "2.", "Detaillierte Darstellung des Ergebnisplanes"), (24, "2.1", "Kostenstellenübersicht nach Teilplänen"),
    (30, "2.2", "Erträge des Ergebnisplanes"), (31, "2.2.1", "Steuern und ähnliche Abgaben"), (32, "2.2.2", "Zuwendungen und allgemeine Umlagen"), (33, "2.2.2.1", "Zuweisungen nach dem FAG"), (34, "2.2.2.2", "Zuweisungen für lfd. Zwecke"), (36, "2.2.2.3", "Kreisumlage"),
    (37, "2.2.2.4", "Aufgabenbezogene Leistungsbeteiligung"), (37, "2.2.3", "Sonstige Transfererträge"), (38, "2.2.4", "Öffentlich-rechtliche Leistungsentgelte"), (39, "2.2.5", "Privatrechtliche Leistungsentgelte, Kostenerstattungen und Kostenumlagen"),
    (41, "2.2.6", "Sonstige ordentliche Erträge"), (41, "2.2.7", "Finanzerträge"), (42, "2.3", "Aufwendungen des Ergebnisplanes"), (43, "2.3.1", "Personalaufwendungen"), (44, "2.3.2", "Aufwendungen für Sach-u.Dienstleistungen"), (47, "2.3.3", "Transferaufwendungen"),
    (49, "2.3.4", "Sonstige ordentliche Aufwendungen"), (51, "2.3.5", "Zinsen und sonstige Finanzaufwendungen"), (51, "2.3.6", "Bilanzielle Abschreibungen"), (52, "2.4", "Entwicklung der Verschuldung"), (53, "2.4", "Haushaltsplan 2026"),
    (55, "2.4.1", "Teilplan 1 Landrat"), (56, "2.4.2", "Teilplan 2 Zentraler Service, Finanzen, Recht, Ordnung und Sicherheit, Umwelt und Kreisentwicklung"), (59, "2.4.3", "Teilplan 3 Verwaltungsdirektion"),
    (60, "2.4.4", "Teilplan 4 Soziales, Jugend, Bildung und Kultur, Gesundheit, Brand- und Katastrophenschutz, Rettungsdienst und Bauordnung"), (66, "2.4.5", "Teilplan 5 Eigenbetriebe/Allg. Finanzwirtschaft"), (69, "", "Allgemeine Finanzwirtschaft"),
    (70, "3.", "Haushaltsplan 2026"), (70, "3.1", "laufende Verwaltungstätigkeit"), (70, "3.2", "Investitionstätigkeit"), (73, "3.3", "Finanzierungstätigkeit"), (73, "3.4", "Entwicklung der Liquidität"), (75, "VI.", "Mittelfristige Planung"))
STELLENBEDARF = _gliederung(179, (179, "", "Darstellung der Stellenmehrbedarfe in der Planung des Salzlandkreises für das Haushaltsjahr 2026"))
KONZEPT = _gliederung(75,
    (7, "1.", "Rechtsgrundlagen"), (8, "1.1.", "Hervorzuhebende Situation im Salzlandkreis"), (9, "2.", "Ausgangssituation"), (9, "2.1.", "Haushaltssituation"), (9, "2.1.1.", "Jahresabschlüsse 2012-2024"), (10, "2.1.2.", "Vorläufiger Jahresabschluss 2024"),
    (11, "2.1.3.", "Haushaltsplan des Vorjahres 2025"), (13, "2.2.", "Schuldenstatus"), (13, "2.2.1.", "Investitionskredite"), (16, "2.2.2.", "Liquiditätskredite"), (17, "2.2.3.", "Eigenkapital"), (18, "3.", "Analyse zur Ausgangssituation"),
    (18, "3.1.", "Haushaltswirtschaft, Ergebnis- und Finanzplan 2026"), (18, "3.1.1.", "Ergebnisplan 2026"), (18, "3.1.2.", "Finanzplan 2026"), (19, "3.2.", "Darstellung der Wahrnehmung der Aufgaben im übertragenen Wirkungskreis (üW) und im eigenen Wirkungskreis"),
    (22, "3.3.", "Zuschüsse an Gesellschaften und Eigenbetriebe des Salzlandkreises"), (22, "3.3.1.", "Zuschüsse an Gesellschaften"), (24, "3.3.2.", "Eigenbetrieb – Jobcenter Salzlandkreis"), (25, "3.3.3.", "Eigenbetrieb – Kreiswirtschaftsbetrieb des Salzlandkreises"),
    (26, "3.4.", "Betrachtung der Weiterentwicklung der Haushaltswirtschaft 2026 bis 2034"), (26, "3.4.1.", "Ergebnisplan"), (26, "3.4.2.", "Sachvermögen"), (28, "3.4.3.", "Finanzplan"), (29, "4.", "Konsolidierungspotentiale"), (29, "4.1.", "Instrumente zur Verwaltungssteuerung"),
    (29, "4.1.1.", "Ausweitung der Kosten- und Leistungsrechnung im Salzlandkreis"), (30, "4.1.2.", "Strategisches Controlling der einmaligen Unterhaltung von Grundstücken und baulichen Anlagen"), (30, "4.1.3.", "Investitionscontrolling"),
    (31, "4.2.", "Strategische Ausrichtung der Haushaltskonsolidierung"), (32, "5.", "Einzelmaßnahmen"), (32, "5.1.", "Ausbau eines Fördermittelmanagements"), (33, "5.2.", "Erstellung und Umsetzung Mobilitätskonzept – effizientere Bewirtschaftung des Fuhrparks"),
    (35, "5.3.", "Aufbau eines zentralen Gebäudemanagements (ZGM)"), (38, "5.4.", "Liegenschaftsmanagement"), (39, "5.5.", "Projekt Innovatives Finanzmanagement (IFM) und Aufbau eines zentralen Controllings"), (40, "5.6.", "Aufbau eines Zins- und Schuldenmanagements"),
    (41, "5.7.", "Aufgabenwahrnehmung im Bereich FD 21 – Soziales"), (42, "5.8.", "Aufgabenwahrnehmung im Bereich FD 22 – Jugend und Familie"), (50, "6.", "Auswertung der Aufwendungen und Erträge des eigenen Wirkungskreises (eW freiw.)"), (51, "7.", "Personalmanagement"),
    (53, "8.", "Konsolidierungsmaßnahmen nach Produktgruppen anhand der Handlungsoptionen für Kommunen zu Einsparun"), (74, "9.", "Konsolidierungsziel"), (75, "10.", "Anlagen"))


def genehmigung(seiten, dok):
    """Die Pressemitteilung nennt Personen, deshalb nur eine eigene Zusammenfassung ohne Namen."""
    return [dict(quelle="Genehmigung", gliederung="", titel="Haushaltsgenehmigung des Landesverwaltungsamtes (Pressemitteilung 22/2026)", dokument_id=dok, pdf_seite=1, pdf_seite_bis=1,
                 text="Eigene Zusammenfassung: Das Landesverwaltungsamt hat die Haushaltssatzung 2026 unter Auflagen genehmigt. Der Landrat muss mit Vollziehbarkeit der Satzung eine haushaltswirtschaftliche Sperre verfügen; "
                      "das Finanzplanergebnis soll sich um mindestens 4,7 Mio. EUR verbessern. Genehmigt sind der Höchstbetrag der Liquiditätskredite (rund 153 Mio. EUR) und der Umlagesatz der Kreisumlage von 38,22 v. H. (bisher 36,65 v. H.).")]


ERLAEUTERUNGSSEITEN = [35, 40, 47, 48, 50, 57, 59, 60, 61, 63, 65]
ERLAEUTERUNGSZIELE = [
    (r"Tageseinrichtungen|Kitapauschalen|Elternbeiträge|Elternermäßigung|Kindertageseinrichtungen", ["36110"]), (r"KVG|ÖPNVG|ÖSPV|Im ÖPNV", ["54710"]), (r"Schülerverkehr|Schülerbeförderung|Ausbildungsverkehr", ["24110"]), (r"Radweg|wirtschafsf", ["57110"]),
    (r"Kammerphilharmonie", ["28100"]), (r"Beratungsstelle", ["36750"]), (r"Leistungen der Jugendhilfe|In allen Hilfearten", ["36330", "36340"]), (r"vorl\. Maßnahmen|Maßnahmen zum Schutz", ["36340"]), (r"267 Fällen", ["31160"]), (r"Unterhaltsvorschuss", ["34110"]),
    (r"Hilfen zum Lebensunterhalt außerhalb", ["31110"]), (r"[Aa]syl", ["31310", "31320"]), (r"Übrigen Hilfen", ["36360"]), (r"Bundeskindergeldgesetz", ["34510"]), (r"§ 28 SGB II", ["31260"]), (r"Bürgergeld|Verwaltung des JC", ["31240", "31210"]),
    (r"Kreistraßen", ["54210"]), (r"SGB XII|Krankenkassen für nicht", ["31140"]), (r"Rechtsangel", ["11142"]), (r"Leitstelle|Rettungsdienst", ["12710"]), (r"Eingliederungshilfe", ["31410"]), (r"Sekundarschulen", ["21610", "21710"]), (r"Gemeinschaftsschule", ["21910"]),
    (r"Förderschule", ["22110"]), (r"Berufsschulen", ["23110"]), (r"sonstigen schulbez", ["24310"]), (r"Kooperations Projekt", ["36311"]), (r"Gebäudemanagement", ["11170"]),
]
# (Fassung, Ebene, Schlüssel, Zeile, Jahr, Betrag, Text, Dokument, Seite)
ERLAEUTERUNGEN = []
# (Muster auf den Titel, Produkt, Thema)
TEXTBEZUG = [
    (r"^Zuweisungen nach dem FAG|^Kreisumlage$|^Allgemeine Finanzwirtschaft", "61100", "KU"), (r"^Aufgabenbezogene Leistungsb|Jobcenter Salz|Teilplan 5", "31210", "KDU"), (r"^Personal|Stellenmehr", "", "PERS"), (r"Investition", "", "INV"), (r"Liquidität|Verschuldung|Schulden", "", "LIQ"),
    (r"FD 21", "31110", "SOZ"), (r"FD 22", "36330", "HZE"), (r"FD 22", "34110", "UVG"), (r"Konsolidierung", "", "HKK"), (r"Anzahl der Schüler", "", "SCHULE"), (r"^Transferaufwendungen", "36330", "HZE"), (r"^Transferaufwendungen", "36110", "KITA"), (r"^Transferaufwendungen", "54710", "OEPNV"),
    (r"^Sonstige ordentliche Aufw", "31210", "KDU"), (r"^Sonstige ordentliche Aufw", "24110", "SBEF"),
]

# ---------------------------------------------------------------- Zuordnung zu den Produkten des Saalekreises

_VERT = "Die Werte stehen nur nach Verteilung der Kostenstellen für Gebäude, IT und zentrale Dienste zur Verfügung. Der Saalekreis verteilt sie nicht auf diese Weise; der Anteil ist je Produkt nicht gedruckt. Gesperrt, bis die Verteilung herausgerechnet werden kann. "
_UNGEPRUEFT = [("", "ungeprüft", "gesperrt", _VERT + "Abgrenzung zum Saalekreis nicht geprüft (kein Vorrangthema)")]
_g, _u, _t = "gleich", "überwiegend gleich", "teilweise"
# Freigegebene Produkte im Teilhaushalt 5: Ergebnis vor Verteilung (Zeile 22) = gedrucktes Ergebnis (Zeile 25), im Teilergebnisplan für alle Jahre gleich
OHNE_VERTEILUNG = ("31230", "31240", "31250", "31260")
_TH5 = "Ohne Personal und ohne Verteilung (Teilhaushalt 5 ist vor und nach Verteilung gleich). "


def _v(zusatz, *sk, abgrenzung=_u):
    return [(p, abgrenzung, "gesperrt", _VERT + zusatz) for p in sk]


ZUORDNUNG = {
    "36330": _v("Enthält Personal. Reiner Leistungsaufwand steht in kennzahl (Vorbericht S. 47). Hilfen für unbegleitete Minderjährige nicht getrennt", "36331", "36332", abgrenzung=_t),
    "36340": _v("Ein Produkt für §§ 41, 42 und 35a SGB VIII, getrennt nur je Leistung (36340.01 bis .03)", "36341", "36342", "36343", abgrenzung=_t),
    "36110": _v("Leistungen 36110.01 Pauschalen und 36110.02 Elternermäßigung; Landesmittel sind durchgereicht", "36111"), "54710": _v("Aufgabenträger des Straßenpersonennahverkehrs; 2026 mit 2.163.000 EUR durchgereichtem Ausgleich für das Deutschlandticket. Nur als Summe mit 24110 vergleichen", "54711"),
    "24110": _v("Besondere Ergänzungszuweisung nach FAG (2.171.300 EUR) ist zentral in 61100 gebucht. Nur als Summe mit 54710 vergleichen", "24111"), "31110": _v("Leistung 31110.05 (Bildung und Teilhabe) liegt in Teilhaushalt 5", "31111"), "31120": _v("Leistung zahlt das Land", "31121"),
    "31140": _v("Reiner Leistungsaufwand steht in kennzahl (Vorbericht S. 49)", "31141"), "31150": _v("Hilfen nach dem 8. und 9. Kapitel SGB XII", "31151"), "31160": _v("Reiner Leistungsaufwand steht in kennzahl (Vorbericht S. 47)", "31161"),
    "31210": [("31211", _t, "gesperrt", _TH5 + "Das Produkt enthält auch die Verwaltung SGB II (31210.02). Nur die Leistung 31210.01.02 ist gleich; ihr Aufwand steht in kennzahl")],
    "31230": [("31231", _g, "verwendbar", _TH5 + "Einmalige Leistungen nach § 24 Abs. 3 SGB II, reiner Leistungsaufwand")],
    "31240": [("31241", _g, "verwendbar", _TH5 + "Bürgergeld, beide Kreise Optionskommune mit Eigenbetrieb; der Bund erstattet voll")], "31250": [("31251", _g, "verwendbar", _TH5 + "Eingliederungsleistungen, beide Kreise Optionskommune mit Eigenbetrieb; der Bund erstattet voll")],
    "31260": [("31261", _g, "verwendbar", _TH5 + "Bildung und Teilhabe nach § 28 SGB II, nur Leistungsaufwand und Erstattung")],
    "34510": [("34511", _t, "gesperrt", _TH5 + "Enthält Verwaltungskosten des Jobcenters (Konsolidierungskonzept S. 24). Reiner Leistungsaufwand steht in kennzahl")],
    "31310": _v("Leistung zum Lebensunterhalt, Beratung und Betreuung in einem Produkt; Unterkünfte gesondert in 31550", "31311", abgrenzung=_t), "31320": _v("Grundleistungen; Unterkünfte gesondert in 31550", "31321", abgrenzung=_t), "31330": _v("Krankenleistungen nach § 4 AsylbLG", "31331"),
    "31340": _v("Kleinstbetrag", "31341"), "31350": _v("Sonstige Leistungen nach § 6 AsylbLG", "31351"), "31550": [("", "kein Gegenstück", "gesperrt", _VERT + "Unterkünfte als eigenes Produkt; im Saalekreis in den Asylprodukten enthalten")],
    "31410": _v("Leistung zahlt das Land, nur Verwaltungsaufwand", "31411"), "34610": _v("Nur Verwaltungsaufwand, das Wohngeld zahlt das Land. Bezugsgröße wären 70.532 Einwohner ohne Aschersleben, Bernburg, Schönebeck und Staßfurt (31.12.2024, STALA_6A102_2024_12), weil Städte ab 20.000 Einwohnern Wohngeld selbst bearbeiten; Zuständigkeit der vier Städte noch nicht amtlich belegt", "34611"),
    "34110": _v("Reiner Leistungsaufwand steht in kennzahl (Vorbericht S. 47)", "34111"), "34310": _v("Betreuungsbehörde", "34311"),
    "61100": [("61111", _u, "gesperrt", _TH5 + "Besondere Ergänzungszuweisungen für Jugendhilfe, Schülerbeförderung und Kreisstraßen (14.733.400 EUR, Vorbericht S. 33) sind hier zentral gebucht. Vor einem Vergleich prüfen, wo der Saalekreis sie bucht")],
    "61200": [("61211", _u, "gesperrt", _TH5 + "Zinsen für Investitions- und Liquiditätskredite; Inhalt des Saalekreis-Produkts noch nicht geprüft")],
}


def zuordnung(produkte, themen):
    fehlt = set(ZUORDNUNG) - set(produkte)
    if fehlt:
        raise SystemExit(f"Zuordnung ohne Produkt: {fehlt}")
    return [dict(haushaltsjahr=2026, produkt_nr=p, sk_produkt_nr=sk, abgrenzung=a, kommunale_ebene="Kreis", bezugsgroesse="Einwohner gesamt", bezug_stichtag="2024-12-31", vergleichsstatus=st, begruendung=g)
            for p in produkte for sk, a, st, g in ZUORDNUNG.get(p, _UNGEPRUEFT)]


# ---------------------------------------------------------------- Lücken und Erklärungen
LUECKEN = [
    ("aufsicht", "Genehmigungsbescheid", "Dokument fehlt", "Der Bescheid des Landesverwaltungsamtes ist nicht veröffentlicht. Erfasst ist nur die Pressemitteilung vom 26.01.2026; Wortlaut der Auflagen und Fristen fehlen", PM, 1),
    ("satzung", "Bekanntmachung", "Dokument fehlt", "Die öffentliche Bekanntmachung der Satzung liegt nicht vor", PLAN, 5),
    ("fassung", "Nachtrag 2026", "Dokument fehlt", "Bei der Suche in den Vorlagen des Kreistages (11/2025 bis 12/2026) wurde kein Nachtrag gefunden", "SLK_HH2026_BESCHLUSS", 1),
    ("wert", "Verteilung je Produkt", "nicht im Dokument", "Die Produkte sind nur nach Verteilung der Kostenstellen (18.555.700 EUR netto, S. 24) gedruckt. Der verteilte Betrag je Produkt fehlt. Der Saalekreis verteilt Gebäude und IT nicht auf diese Weise; Zuschüsse bleiben gesperrt", PLAN, 80),
    ("wert", "Ertrags- und Aufwandsarten je Produkt", "nicht im Dokument", "Je Produkt sind nur Ertrag, Aufwand, Personalkosten und Ergebnis gedruckt. Transfer- und Sachaufwand je Produkt, das vorläufige Ergebnis 2024 je Produkt sowie Ertrag und Aufwand 2027–2029 fehlen", PLAN, 80),
    ("wert", "Sachkonten", "nicht im Dokument", "Der Plan enthält keine Sachkonten", PLAN, 107),
    ("produkt", "Produktblätter", "nicht im Dokument", "Beschreibung, Ziele, Auftragsgrundlage und Zielgruppe der Produkte sind nicht gedruckt. Der Wirkungskreis stammt aus dem Konsolidierungskonzept S. 19–21", PLAN, 80),
    ("produkt", "Namen", "nicht im Dokument", "Namen der Leistungen sind im Druck nach rund 30 Zeichen abgeschnitten. Für Produkte mit mehreren Leistungen ist kein Name gedruckt; die Bezeichnung ist dann eine eigene (festlegungen.py, PRODUKTNAMEN)", PLAN, 80),
    ("wert", "11170.01.03 und 24110.06", "nicht im Dokument", "Beide Leistungen fehlen in der Übersicht S. 80–87. Ihr Ergebnis 2027–2029 ist der Rest zur gedruckten Summe des Fachdienstes; Rundungsreste sind enthalten", PLAN, 80),
    ("wert", "Teilfinanzpläne B", "noch nicht erfasst", "Einzelne Maßnahmen stehen im Investitionsprogramm (S. 95–102) und sind von dort erfasst. Zusätzliche Angaben der Teilfinanzpläne B (S. 114–163) sind nicht erfasst", PLAN, 114),
    ("Anlagen zum Haushaltsplan", "Eigenbetriebe und Beteiligungen", "noch nicht erfasst", "Wirtschaftspläne und Abschlüsse der Eigenbetriebe und Gesellschaften (S. 282–387), teils nur als Bild", PLAN, 282),
    ("Kreisumlage", "Abwägung", "noch nicht erfasst", "Abwägung der Kreisumlage und Auswirkung eines Satzes von 36,65 v. H. (Anlagen 2 und 3 der Vorlage) liegen vor, sind aber nicht erfasst", "", ""),
    ("textabschnitt", "Konsolidierungskonzept S. 27–28 und 76–81", "noch nicht erfasst", "Grafiken zur Entwicklung bis 2034 und Ergebnis- und Finanzplan 2026–2034", HKK, 76),
    ("kennzahl", "HZE", "nicht im Dokument", "Keine Fallzahlen für ambulante, teilstationäre und stationäre Hilfen. Nur Pflegekinder, Inobhutnahmen und Platzkosten", HKK, 43),
    ("kennzahl", "KITA, KDU, GRUSI, HZP, EGH, WOGG, KRH, UVG", "nicht im Dokument", "Keine absoluten Fallzahlen (betreute Kinder, Bedarfsgemeinschaften, Leistungsberechtigte, Zahlfälle)", PLAN, 47),
    ("kennzahl", "OEPNV, SBEF", "nicht im Dokument", "Im Vorbericht keine Fahrplankilometer, Fahrgäste oder beförderten Schüler; mögliche Angaben in den nicht erfassten Unterlagen der Kreisverkehrsgesellschaft", PLAN, 49),
    ("kennzahl", "Unterhaltsvorschuss 2029", "nicht im Dokument", "Widerspruch im Druck: S. 47 nennt 13.976.000 EUR, S. 77 nennt 14.676.800 EUR. Erfasst ist S. 47; das Jahr ist gesperrt", PLAN, 77),
    ("kennzahl", "Eigenkapital 2024", "nicht im Dokument", "Widerspruch im Druck: Konsolidierungskonzept S. 11 nennt 15.956.776 EUR, S. 17 und Vorbericht S. 52 nennen 32.832.636,86 EUR nicht gedeckten Fehlbetrag. Erfasst ist der Vorbericht; das Jahr ist gesperrt", HKK, 11),
    ("wert", "Investition I1.239068, 2027", "nicht im Dokument", "Widerspruch im Druck: Investitionsprogramm 2.621.900 EUR, Verpflichtungsermächtigung 2.611.900 EUR. Beide sind erfasst; das Jahr ist gesperrt", PLAN, 276),
    ("kennzahl", "freiwillige Leistungen", "nicht im Dokument", "Der Plan nennt zwei Zuschüsse: 7.265.074 EUR nach dem Finanzplan und 7.524.483 EUR nach dem Ergebnisplan (Konsolidierungskonzept S. 21 und 50)", HKK, 50),
]
# Eigene Prüfungen: {(Prüfart, Bezug): Erklärung}
_st = "Stellen: Teilpläne und Eigenbetriebe → Beamte und Beschäftigte"
_gems = ("Vorbericht: ausgewählte Produkte → Leistungen", "Der Vorbericht lässt die Leistung 21910.01 (61.800 EUR, S. 91) weg. Betrifft nur 2025")
ERKLAERT = {
    (_gems[0], "S. 61 21910 Zeile 17 2025"): _gems[1], (_gems[0], "S. 61 21910 Zeile 25 2025"): _gems[1],
    (_st, "Soll 2025"): "Der Druck stimmt in sich nicht überein; Ursache nicht erkennbar. Die Stellenentwicklung (S. 185) nennt 997,658. Betrifft nur 2025",
}
# Prüfungen von baue_db.py → daten/erklaerungen.csv: (Prüfart, Bezug, Erklärung)
_ao = "Im Druck stimmt der Saldo der außerordentlichen Posten 2024 nicht mit den gedruckten Zeilen 19 und 20 überein (Teilhaushalt 2: 49.654,56 EUR, Teilhaushalt 4: 18.045,34 EUR, zusammen 67.699,90 EUR). Ursache nicht erkennbar. Betrifft nur das vorläufige Ergebnis 2024 (gesperrt)"
_rd = "Rundung: Das Produkt ist die Summe mehrerer auf volle Euro gerundeter Leistungen"
ERKLAERUNGEN = [("Zeilen → Summe/Saldo", f"{fa} Ergebnisplan {th} Z. {z} 2024", _ao) for fa in (VOR, GILT) for th in "24" for z in (21, 22, 25)]
ERKLAERUNGEN += [("Teilhaushalte → Gesamt", f"{fa} Ergebnisplan gesamt Z. {z} 2024", _ao) for fa in (VOR, GILT) for z in (21, 22)]
ERKLAERUNGEN += [("Zeilen → Summe/Saldo", f"Beschluss Ergebnisplan {p} Z. 25 {j}", _rd) for p, j in (("11160", 2025), ("11170", 2025), ("11180", 2025), ("22110", 2025), ("36311", 2026))]
