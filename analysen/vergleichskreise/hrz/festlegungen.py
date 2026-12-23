"""Von Hand gelesene oder festgelegte Angaben zum Haushalt 2026 des Landkreises Harz (T43). Jede Zahl mit Dokument und Seite.

Hier steht alles, was erfassen.py nicht aus Tabellen liest: Fassung, Satzung, Aufsicht, Kennzahlen, Zuordnungen, Lücken und
Erklärungen. Rein maschinell gelesene Werte stehen nur in daten/. Seite = PDF-Seite des genannten Dokuments.
"""
ORDNER = "/mnt/project-files/vergleichskreise/harz"
VORL, SATZ_E, VB, INHALT, GESAMT = "HRZ_HH2026_01_VORLAGE", "HRZ_HH2026_02_SATZUNG", "HRZ_HH2026_03_VORBERICHT", "HRZ_HH2026_04_INHALT", "HRZ_HH2026_05_GESAMTPLAN"
TP1, TP2, TP3, TP4, TP5 = (f"HRZ_HH2026_{n:02d}_TEILPLAN{i}" for n, i in zip(range(6, 11), range(1, 6)))
UEB, STP, BESCHL, HKK = "HRZ_HH2026_11_UEBERSICHTEN", "HRZ_HH2026_14_STELLENPLAN", "HRZ_HH2026_22_BESCHLUSS", "HRZ_HH2026_23_HKK"
BEK, PM, SATZ, EW = "HRZ_HH2026_BEKANNTMACHUNG", "HRZ_HH2026_LVWA_PM", "HRZ_HH2026_SATZUNG_VEROEFFENTLICHT", "STALA_6A102_2024_12"
RIS, KREIS = "kreis-hz.ratsinfomanagement.net, Vorgang IV.WP-186/2026", "www.kreis-hz.de, Satzungen und Verordnungen"


def _plan(datei, titel, art="Band", **mehr):
    return dict(datei=datei, titel=titel, art=art, fassung="Beschluss", vorlage_nr="IV.WP-186/2026", stand_datum="2026-03-09", quelle_url=RIS, **mehr)


_w = dict(vorzeichen="Aufwand positiv", ist_stand="Ergebnis 2024; laut Haushaltskonsolidierungskonzept S. 4 Jahresabschluss 2024")
DOKUMENTE = {
    VORL: _plan("HZ_HH2026_01_Beschlussvorlagen-IV.WP-186-2026.pdf", "Beschlussvorlage Haushaltssatzung und Haushaltsplan 2026", "Vorlage"),
    SATZ_E: _plan("HZ_HH2026_02_Anlage-1---Haushaltssatzung-des-Landkreises-Harz-für-das-Haushaltsjahr-2026.pdf", "Haushaltssatzung 2026, Anlage zur Vorlage", "Satzung"),
    VB: _plan("HZ_HH2026_03_Anlage-1.1.---Vorbericht.pdf", "Vorbericht zum Haushaltsplan 2026", "Vorbericht", **_w),
    INHALT: _plan("HZ_HH2026_04_Anlage-1.2.---Haushaltsplan-des-Landkreises-Harz-Inhaltsangaben-.pdf", "Haushaltsplan 2026, Inhaltsangaben"),
    GESAMT: _plan("HZ_HH2026_05_Anlage-1.2.1---Ergebnisplan-Finanzplan-Investitionsplan.pdf", "Gesamtergebnisplan, Gesamtfinanzplan, Investitionsplan 2026", **_w),
    TP1: _plan("HZ_HH2026_06_Anlage-1.2.2.---Teilplan-Verwaltungssteuerung.pdf", "Teilplan I Verwaltungssteuerung", **_w),
    TP2: _plan("HZ_HH2026_07_Anlage-1.2.3.---Teilplan-Hauptverwaltung.pdf", "Teilplan II Hauptverwaltung", **_w),
    TP3: _plan("HZ_HH2026_08_Anlage-1.2.4.---Teilplan-Ordnungsverwaltung.pdf", "Teilplan III Ordnungsverwaltung", **_w),
    TP4: _plan("HZ_HH2026_09_Anlage-1.2.5.---Teilplan---Sozial--Jugend--und-Bildungsverwaltung.pdf", "Teilplan IV Sozial- und Jugendverwaltung", **_w),
    TP5: _plan("HZ_HH2026_10_Anlage-1.2.6.---Teilplan-Investitionen-und-Genehmigungsverwaltung.pdf", "Teilplan V Investitionen und Genehmigungsverwaltung", **_w),
    UEB: _plan("HZ_HH2026_11_Anlage-1.2.7.---Übersichten-Verpflichtungsermächtigungen-Verbindlichkeiten-Rücklagen.pdf", "Übersichten Verpflichtungsermächtigungen, Verbindlichkeiten, Rücklagen"),
    STP: _plan("HZ_HH2026_14_Anlage-3---Stellenplan-2026.pdf", "Stellenplan 2026 mit Vorbericht", "Stellenplan") | dict(stand_datum="2026-01-01", hinweis="S. 14–23 und ab S. 28 sind Scans mit fehlerhafter Texterkennung"),
    BESCHL: _plan("HZ_HH2026_22_Beschlusstext-IV.WP-186-2026-öffentlich-Kreistag-08.04.2026.pdf", "Beschluss KT IV/1402 des Kreistages vom 08.04.2026", "Beschluss") | dict(stand_datum="2026-04-08"),
    HKK: _plan("HZ_HH2026_23_Haushaltskonsolidierungskonzept-des-Landkreis-Harz-für-den-Zeitraum-2026---2034.pdf", "Haushaltskonsolidierungskonzept 2026–2034", "Konsolidierungskonzept")
    | dict(vorlage_nr="IV.WP-187/2026", stand_datum="2026-03-05", quelle_url="kreis-hz.ratsinfomanagement.net, Vorgang IV.WP-187/2026"),
    SATZ: dict(datei="HZ_HH2026_Haushaltssatzung_veroeffentlicht.pdf", titel="Haushaltssatzung 2026, veröffentlichte Fassung", art="Satzung", fassung="Beschluss", stand_datum="2026-05-11",
               quelle_url=KREIS, hinweis="Scan ohne Textebene; am Bild gelesen und mit Vorlage und Gesamtplan verglichen: gleich"),
    BEK: dict(datei="HZ_HH2026_Bekanntmachung-mit-Genehmigung_2026-05-11.pdf", titel="Bekanntmachung der Haushaltssatzung 2026 mit Entscheidungen der Aufsicht", art="Genehmigung", fassung="Beschluss",
              stand_datum="2026-05-11", quelle_url=KREIS, hinweis="Scan ohne Textebene; Az. 206.4.3-10402-LKHZ-2026-HH"),
    PM: dict(datei="HZ_HH2026_Genehmigung_LVwA-PM_2026-05-12.pdf", titel="Landesverwaltungsamt, Pressemitteilung 81/2026", art="Pressemitteilung", fassung="Beschluss", stand_datum="2026-05-12",
             quelle_url="presse.sachsen-anhalt.de"),
    EW: dict(ordner="/mnt/project-files/vergleichskreise/gemeinsam", datei="6A102_06_2024_A.pdf", art="Statistik", fassung="", stand_datum="2024-12-31", quelle_url="www.statistischebibliothek.de",
             titel="Statistischer Bericht A I, A II, A III: Bevölkerung der Gemeinden, 2. Halbjahr 2024"),
}

FASSUNGEN = [dict(fassung="Beschluss", rang=1, geltend=1, textstand="beschlossen", basis_fassung="", beschluss_datum="2026-04-08", aufsicht_status="genehmigt mit Auflagen",
                  hinweis="KT IV/1402 vom 08.04.2026, Planstand 09.03.2026; genehmigt am 08.05.2026, bekannt gemacht am 11.05.2026. Gesamtplan, Vorlage und veröffentlichte Satzung stimmen überein. "
                          "Kein Nachtrag 2026 gefunden (Prüfung vom 23.12.2026)")]

_satz = [(m, w, "EUR", "", 1) for m, w in (
    ("Gesamtbetrag der Erträge", 478665100), ("Gesamtbetrag der Aufwendungen", 499313500), ("Einzahlungen aus laufender Verwaltungstätigkeit", 467221500),
    ("Auszahlungen aus laufender Verwaltungstätigkeit", 486799500), ("Einzahlungen aus Investitionstätigkeit", 29051100), ("Auszahlungen aus Investitionstätigkeit", 29051100),
    ("Einzahlungen aus Finanzierungstätigkeit", 0), ("Auszahlungen aus Finanzierungstätigkeit", 3385000))]
_satz += [("Kreditermächtigung", "", "", "Eine Kreditermächtigung ist nicht festgesetzt", 1), ("Verpflichtungsermächtigungen", 45509800, "EUR", "", 1),
          ("Verpflichtungsermächtigungen, davon Infrastrukturvermögen", 26375000, "EUR", "", 1), ("Höchstbetrag Liquiditätskredite", 160000000, "EUR", "", 1),
          ("Kreisumlage Steuerkraftzahlen", 40.5, "%", "", 1), ("Kreisumlage Zuweisungen", 40.5, "%", "", 1)]
SATZUNG = [("Beschluss", *z[:4], SATZ, z[4]) for z in _satz]

_d = "2026-05-08"
AUFSICHT = [
    ("Beschluss", "Feststellung", "Von einer Beanstandung der Haushaltssatzung 2026 wird abgesehen", "", "", _d, BEK, 1),
    ("Beschluss", "Genehmigung", "Höchstbetrag der Liquiditätskredite in voller Höhe genehmigt", 160000000, "", _d, BEK, 1),
    ("Beschluss", "Bedingung", "Ein Teil des Höchstbetrages der Liquiditätskredite ist aufschiebend bedingt: Er setzt einen Liquiditätsbedarf des Harzklinikums voraus, der ein Gesellschafterdarlehen erfordert",
     16500000, "", _d, BEK, 1),
    ("Beschluss", "Genehmigung", "Umlagesatz der Kreisumlage von 40,5 v. H. genehmigt", "", "", _d, BEK, 1),
    ("Beschluss", "Haushaltssperre", "Haushaltssperre nach § 27 KomHVO, bis sich der Saldo aus laufender Verwaltungstätigkeit um mindestens diesen Betrag verbessert", 6883600, "", _d, BEK, 1),
    ("Beschluss", "Frist", "Bericht über die Umsetzung der Haushaltssperre", "", "2026-08-31", "2026-05-12", PM, 1),
]

THEMEN = [("3633", "HZE"), ("3634", "HZE"), ("547", "OEPNV"), ("2411", "SBEF"), ("3611", "KITA"), ("3612", "KITA"), ("3651", "KITA"), ("312", "KDU"), ("3141", "EGH"), ("313", "ASYL"), ("3155", "ASYL"),
          ("1229", "ASYL"), ("346", "WOGG"), ("3114", "KRH"), ("341", "UVG"), ("31", "SOZ"), ("33", "SOZ"), ("34", "SOZ"), ("35", "SOZ"), ("21", "SCHULE"), ("22", "SCHULE"), ("23", "SCHULE"),
          ("24", "SCHULE"), ("25", "KULTUR"), ("26", "KULTUR"), ("27", "KULTUR"), ("28", "KULTUR"), ("42", "KULTUR"), ("575", "KULTUR"), ("611", "KU"), ("612", "INV")]

# Produkt → [(Saalekreis-Produkt, Abgrenzung, Status, Begründung)]. Grundlage: Produktbeschreibungen und Teilpläne beider Haushalte 2026.
_g, _u, _t, _k, _n = "gleich", "überwiegend gleich", "teilweise", "kein Gegenstück", "ungeprüft"
_ja, _nein, _ausn = "verwendbar", "gesperrt", "Ausnahme geprüft"
VERMERK_P = "P2, PR #412, 23.12.2026"
_ohne10 = "Personal unterschiedlich zugeordnet, daher ohne Zeile 10 vergleichen"
_hze = ("Harz teilt die Hilfen auf zwei Produkte (363300, 363400) auf, der Saalekreis auf fünf. Unbegleitete minderjährige Ausländer sind im Harz nicht getrennt. "
        "Nur beide Produkte zusammen gegen 36331, 36332, 36341, 36342 und 36343 zusammen vergleichen, nur Zuschuss Zeile 22. Einzelprodukte nie vergleichen")
_kita = ("Harz führt Zuweisungen nach KiFöG (361100), übernommene Elternbeiträge (361101), Tagespflege (361200) und Fachberatung (365100) getrennt, der Saalekreis in 36111. "
         "Nur alle vier Produkte zusammen gegen 36111 vergleichen, nur Zuschuss Zeile 22. Einzelprodukte nie vergleichen")
_oepnv = "Nur zusammen vergleichen: 241100 und 547100 gegen 24111 und 54711. Schülererlöse stützen den ÖPNV, und jeder Kreis trennt beides anders. "
_zast = "Harz zahlt für die Zentrale Anlaufstelle des Landes in Halberstadt mit aus und bekommt das vom Land erstattet (Vorbericht S. 50). Der Anteil ist im Plan nicht getrennt, daher kein Vergleich"
ZUORDNUNG = {
    "363300": [("36331", _u, _ausn, _hze), ("36332", _t, _ausn, _hze)],
    "363400": [("36341", _t, _ausn, _hze), ("36342", _t, _ausn, _hze), ("36343", _t, _ausn, _hze), ("36332", _t, _ausn, _hze)],
    "547100": [("54711", _u, _ja, _oepnv + "Aufgabenträger des ÖPNV nach ÖPNVG LSA, Landesmittel nach §§ 8 und 9 ÖPNVG in beiden Plänen im Produkt. Unterschiede: Harz mit Zuschuss an die Harzer Schmalspurbahnen "
                                  "und Modellprojekt harzbewegt, Saalekreis mit Straßenbahnlinie 5")],
    "241100": [("24111", _u, _ja, _oepnv + "Träger der Schülerbeförderung nach § 71 SchulG LSA. Die Zuweisung nach § 10 FAG steht in beiden Kreisen zentral in Produktgruppe 611 (Vorbericht S. 34)")],
    "361100": [("36111", _t, _ausn, _kita)], "361101": [("36111", _t, _ausn, _kita)], "361200": [("36111", _t, _ausn, _kita)], "365100": [("36111", _t, _ausn, _kita)],
    "312100": [("31211", _u, _ja, "Beide Landkreise sind Optionskommunen mit Eigenbetrieb. Nur den Zuschuss vergleichen: Verwaltungskosten des Jobcenters und Bundeserstattung stehen in verschiedenen Zeilen. "
                              "Die Ausgleichsleistung des Landes nach SGB II (5.366.200 EUR) steht wie im Saalekreis in Produktgruppe 611, nicht hier")],
    "312200": [("31221", _n, _nein, "Harz mit Sozial- und Familienpass, Umfang der Beratungsleistungen nicht verglichen")],
    "312300": [("31231", _g, _ja, "Einmalige Leistungen nach § 24 Abs. 3 SGB II, nur Leistungsaufwand")],
    "312400": [("31241", _g, _ja, "Bürgergeld ohne Kosten der Unterkunft, vom Bund voll erstattet")],
    "312500": [("31251", _g, _ja, "Eingliederungsleistungen der Optionskommune, vom Bund voll erstattet")],
    "312600": [("31261", _u, _nein, "Harz bucht hier auch die Bundeserstattung für Verwaltungskosten (Vorbericht S. 50) und weist einen Überschuss aus; Abgrenzung offen")],
    "314100": [("31411", _g, _ja, "Leistung zahlt das Land; in beiden Plänen nur Verwaltungsaufwand")],
    "313100": [("31311", _t, _nein, _zast)], "313200": [("31321", _t, _nein, _zast)], "313300": [("31331", _t, _nein, _zast)], "313400": [("31341", _t, _nein, _zast)], "313500": [("31351", _t, _nein, _zast)],
    "315500": [("", _k, _nein, "Eigenes Produkt für Unterkünfte; im Saalekreis in den Leistungsprodukten 31311 und 31321")],
    "315510": [("", _k, _nein, "Eigenes Produkt für Unterkünfte; im Saalekreis in den Leistungsprodukten 31311 und 31321")],
    "122900": [("", _k, _nein, "Gesundheitsamt in der Zentralen Anlaufstelle des Landes, Sonderaufgabe des Landkreises Harz")],
    "346100": [("34611", _g, _nein, "In beiden Plänen nur Verwaltungsaufwand. Halberstadt und Wernigerode haben eigene Wohngeldstellen, für Quedlinburg fehlt ein amtlicher Beleg. "
                              "Alle Einwohner des Kreises sind deshalb die falsche Bezugsgröße")],
    "311400": [("31141", _g, _ja, "Hilfen zur Gesundheit nach 5. Kapitel SGB XII. " + _ohne10)],
    "311100": [("31111", _u, _ja, "Hilfe zum Lebensunterhalt nach 3. Kapitel SGB XII. Harz hier auch mit Leistungen für Minderjährige in Pflegefamilien (Vorbericht S. 48)")],
    "311200": [("31121", _g, _ja, "Leistung zahlt das Land; in beiden Plänen nur Verwaltungsaufwand")],
    "311500": [("31151", _u, _ja, "Hilfen nach 8. und 9. Kapitel SGB XII. " + _ohne10)],
    "311600": [("31161", _g, _ja, "Grundsicherung nach 4. Kapitel SGB XII mit Bundeserstattung")],
    "341100": [("34111", _g, _ja, "Unterhaltsvorschuss mit Landeserstattung und Rückgriff. Wertberichtigungen offener Forderungen können den Aufwand prägen")],
    "343100": [("34311", _u, _ja, "Betreuungsbehörde, in beiden Plänen vor allem Personalaufwand")],
    "345100": [("34511", _g, _ja, "Bildung und Teilhabe nach § 6b BKGG. " + _ohne10)],
    "611100": [("61111", _u, _ja, "Schlüsselzuweisungen, besondere Zuweisungen nach §§ 9–11 FAG, Auftragskostenpauschale und Kreisumlage in beiden Plänen in diesem Produkt (Vorbericht S. 34)")],
    "612100": [("61211", _t, _nein, "Harz plant hier nur Zinsaufwand, der Saalekreis auch 962.200 EUR Finanzerträge (HH2026_T1 S. 771). Der Saldo ist nicht vergleichbar")],
}
UNGEPRUEFT = [("", _n, _nein, "Abgrenzung zum Saalekreis noch nicht geprüft (kein Vorrangthema)")]

# ---------------------------------------------------------------- Kennzahlen
# (Dokument, Seite, Fundort, Produkt, Name, Definition, Einheit, Jahr, Stichtag, Wertart, Druck, Norm, Bezugsgröße, Bezugsstichtag, Status, Begründung)
_ew, _31 = "Einwohner gesamt", "2024-12-31"
_def = "Plan nennt weder genaue Definition noch Stichtag; vor einem Vergleich beim Kreis klären"
_bem = "Bemessungsgröße, für sich keine Vergleichskennzahl"
_org = "Umfang der Aufgaben und Zuordnung des Personals unterscheiden sich je Kreis"
_nb, _hk = "Vorbericht", "Konsolidierungskonzept"
KENNZAHLEN = []


def _k1(dok, seite, name, einheit, jahr, art, druck, grund, prod="", defi="", stichtag="", norm="", bezug="keine", bstich="", status=_nein, fundort=None):
    KENNZAHLEN.append((dok, seite, fundort or {VB: _nb, HKK: _hk, STP: "Stellenplan"}.get(dok, "Anlage"), prod, name, defi, einheit, jahr, stichtag, art, druck, norm, bezug, bstich, status, grund))


def _reihe(dok, seite, name, einheit, werte, grund, **mehr):
    """werte: {Jahr: (Wertart, Druck)}; freigegeben wird höchstens 2026."""
    for jahr, (art, druck) in werte.items():
        _k1(dok, seite, name, einheit, jahr, art, druck, grund if jahr == 2026 or mehr.get("status", _nein) == _nein else "Nur 2026 ist Vergleichsjahr (Regel 3)",
            **{**mehr, "status": mehr.get("status", _nein) if jahr == 2026 else _nein})


# Strukturdaten
_k1(VB, 7, "Einwohner", "Personen", 2024, "Ist", "205.484", _bem, stichtag=_31, norm="EINWOHNER")
_k1(VB, 7, "Fläche", "ha", 2023, "Ist", "210.492", _bem, stichtag="2023-12-31")
_k1(VB, 7, "Länge der Kreisstraßen", "km", 2026, "Ist", "383,387", "Straßennetz je Kreis verschieden; nur als Bezugsgröße geeignet", prod="542100", defi="Kreisstraßenübersicht zum 01.01.2026 (S. 11, 12)", stichtag="2026-01-01")
for _n1, _p, _v in (("Sekundarschulen", "216100", ("4.489", "4.540")), ("Gemeinschaftsschulen", "219100", ("642", "653")), ("Gymnasien", "217100", ("4.465", "4.406")),
                    ("Förderschulen", "221100", ("1.131", "1.185")), ("Berufsbildende Schulen", "231100", ("3.246", "3.193")), ("insgesamt", "", ("13.973", "13.977"))):
    for _j, _x in zip((2024, 2025), _v):
        _k1(VB, 10, f"Schülerzahl {_n1}", "Schüler", _j, "Ist", _x, "Schuljahr, nicht Haushaltsjahr; Schulformen je Kreis verschieden", prod=_p, norm="SCHULE_SCHUELER", defi=f"Schuljahr {_j}/{str(_j + 1)[2:]}")
# Kreisumlage und Finanzausgleich
_k1(VB, 21, "Umlagesatz der Kreisumlage", "%", 2026, "Plan", "40,50", "Harz erhebt einen einheitlichen Satz auf alle Umlagegrundlagen. Der Saalekreis staffelt 2026: 39 % Schlüsselzuweisungen, 41 % Grundsteuern und "
    "Gemeindeanteile, 45 % Gewerbesteuer (HH2026_T1 S. 9). Nur je Umlagegrundlage vergleichen, keinen Durchschnitt bilden", prod="611100", norm="KU_SATZ", status=_ja)
_k1(VB, 21, "Gewichteter Umlagesatz nach Abwägung", "%", 2026, "Plan", "43,85", "Rechengröße aus der Abwägung nach § 99 KVG LSA; Rechenweg je Kreis verschieden", prod="611100")
_k1(VB, 21, "Umlagesatz für einen ausgeglichenen Ergebnishaushalt", "%", 2026, "Plan", "48,50", "Rechengröße aus der Abwägung nach § 99 KVG LSA; Rechenweg je Kreis verschieden", prod="611100")
_reihe(VB, 36, "Umlagegrundlagen der Kreisumlage", "EUR", {2024: ("Ist", "220.596.647"), 2025: ("Ist", "241.683.113"), 2026: ("Plan", "258.103.447")},
       "Gesetzliche Berechnung nach § 19 FAG", prod="611100", defi="Steuerkraftzahlen des vorvergangenen Jahres und Schlüsselzuweisungen des Vorjahres der Gemeinden (S. 35)", status=_ja)
_reihe(VB, 36, "Kreisumlage je Einwohner", "EUR je Einwohner", {2024: ("Ist", "411,30"), 2025: ("Ist", "453,88"), 2026: ("Plan", "508,71")},
       "Gesamtwert des Kreishaushalts, Einwohnerbezug und Stichtag im Plan genannt (S. 36)", prod="611100", defi="Einwohner des Vorvorjahres; 2026: 205.484", bezug=_ew, bstich=_31, status=_ja)
for _n1, _v in (("Schlüsselzuweisungen (§§ 12–15 FAG)", ("43.172,6", "48.062,6", "44.884,9")), ("Zuweisung Hilfe zur Erziehung (§ 9 FAG)", ("11.030,0", "10.824,9", "10.854,2")),
                ("Zuweisung Schülerbeförderung (§ 10 FAG)", ("2.811,7", "2.737,3", "2.699,0")), ("Zuweisung Unterhaltung der Kreisstraßen (§ 11 FAG)", ("2.915,5", "2.898,7", "2.887,0")),
                ("Auftragskostenpauschale (§ 4 FAG)", ("36.299,4", "37.293,5", "38.183,6")), ("Investitionspauschale (§ 16 FAG)", ("4.941,3", "4.944,4", "4.935,9")),
                ("Investive Kreisstraßenpauschale (§ 16a FAG)", ("2.687,6", "2.672,1", "2.661,3"))):
    _reihe(VB, 34, _n1, "TEUR", dict(zip((2024, 2025, 2026), zip(("Ist", "Ist", "Plan"), _v))), "Verteilung nach FAG LSA, landeseinheitlich", prod="542100" if "investive" in _n1.lower() else "611100",
           defi="2024 und 2025 Bescheid, 2026 Plan", status=_ja)
# Soziales
_k1(VB, 40, "Einbürgerungen im Jahr", "Fälle", 2026, "Plan", "150 bis 200", _def, prod="122700")
_k1(VB, 48, "Pflegekinder in Zuständigkeit des Sozialamtes", "Kinder", 2026, "Ist", "35 Pflegekinder", _def, prod="311100", defi="„derzeit“, ohne Stichtag; Leistungsberechtigte in Pflegefamilien nach § 80 SGB IX")
_k1(VB, 48, "Durchschnittlicher Jahresanspruch je Pflegekind (Sozialamt)", "EUR je Kind und Jahr", 2026, "Plan", "15.000", _def, prod="311100")
_reihe(VB, 49, "Bedarfsgemeinschaften SGB II", "Bedarfsgemeinschaften", {2024: ("Ist", "8.009"), 2025: ("Ist", "7.669"), 2026: ("Plan", "7.330")}, _def, prod="312100", norm="KDU_BG",
       defi="Diagramm „Entwicklung der Bedarfsgemeinschaften und Kosten der Unterkunft“; Jahresdurchschnitt oder Stichtag nicht genannt")
_reihe(VB, 49, "Gesamtaufwendungen Kosten der Unterkunft SGB II", "TEUR", {2024: ("Ist", "33.500"), 2025: ("Ist", "32.900"), 2026: ("Plan", "32.750")},
       "Vorbericht nennt auf derselben Seite auch 32.948.300 EUR; im Teilplan nur in der Summe der Zeile 14 enthalten", prod="312100")
_k1(VB, 49, "Bundesbeteiligung an Unterkunft und Heizung nach § 46 Abs. 6 SGB II", "%", 2026, "Plan", "27,6", "Bundesrechtlicher Satz, in allen Kreisen gleich", prod="312100")
_k1(VB, 49, "Bundesbeteiligung an Unterkunft und Heizung nach § 46 Abs. 7 SGB II", "%", 2026, "Plan", "35,2", "Landesrechtlicher Satz, Umfang der Beteiligung nicht erläutert", prod="312100")
_k1(VB, 50, "Angemietete Wohnungen für Asylbewerber", "Wohnungen", 2026, "Ist", "66 Wohnungen", _def, prod="315510", defi="„Zurzeit“, ohne Stichtag")
_k1(VB, 50, "Angemietete Wohnungen für Asylbewerber", "Wohnungen", 2025, "Ist", "83 Wohnungen", _def, prod="315510")
_k1(VB, 50, "Angemietete Wohnungen für Vertriebene aus der Ukraine", "Wohnungen", 2025, "Ist", "93 Wohnungen", _def, prod="315510")
_k1(VB, 50, "Plätze in der Gemeinschaftsunterkunft", "Plätze", 2026, "Ist", "35 Plätze", "Nur Gemeinschaftsunterkunft, Plätze in Wohnungen nicht genannt; dazu Zentrale Anlaufstelle des Landes im Kreis", prod="315510")
# Jugend
_k1(VB, 20, "Stationäre Fälle mit Tagessätzen über 1.000 Euro", "Fälle", 2025, "Ist", "vier besonders aufwändige", _def, prod="363300", defi="„2025 wurden vier besonders aufwändige stationäre Fälle mit Tagessätzen über 1.000 Euro betreut“")
_k1(VB, 53, "Eigenanteil des Landkreises nach § 12a KiFöG", "EUR", 2026, "Plan", "189.995,36", "Hängt von der Zahl betreuter Kinder ab, die der Plan nicht nennt", prod="361100")
_k1(VB, 53, "Zuweisung des Landes nach § 12 KiFöG", "EUR", 2026, "Plan", "41.328.200", "Hängt von der Zahl betreuter Kinder ab, die der Plan nicht nennt", prod="361100", defi="Bemessung nach betreuten Kindern am 01.03.2025")
_k1(VB, 54, "Geförderte Schulsozialarbeiter", "Personen", 2026, "Plan", "48 Schulsozialarbeiter", _def, prod="363100")
_k1(VB, 54, "Bewilligte Anträge Schulsozialarbeit (ESF+, Förderzyklus 2024–2028)", "Anträge", 2024, "Ist", "36 Anträge", _def, prod="363100")
_k1(HKK, 14, "Zuschussbedarf Hilfen zur Erziehung ohne FAG-Zahlungen", "Mio. EUR", 2024, "Ist", "26,4", "Zahlungen, nicht Aufwand; Abgrenzung der Hilfen nicht genannt", prod="363300")
_k1(HKK, 14, "Zuschussbedarf Hilfen zur Erziehung ohne FAG-Zahlungen", "Mio. EUR", 2025, "Ist", "32,6", "Zahlungen, nicht Aufwand; Abgrenzung der Hilfen nicht genannt", prod="363300")
_k1(HKK, 14, "Anteil der FAG-Zuweisung an den Auszahlungen für Hilfen zur Erziehung", "%", 2024, "Ist", "34 %", "Abgrenzung der Hilfen nicht genannt", prod="363300")
_k1(HKK, 14, "Anteil der FAG-Zuweisung an den Auszahlungen für Hilfen zur Erziehung", "%", 2025, "Ist", "30%", "Abgrenzung der Hilfen nicht genannt", prod="363300")
_k1(HKK, 14, "Unterhaltsvorschuss: Quote Einzahlungen zu gebuchten Erträgen", "%", 2024, "Ist", "76 %", "Nur Transfererträge; Buchungspraxis je Kreis verschieden", prod="341100")
_k1(HKK, 14, "Unterhaltsvorschuss: Quote Einzahlungen zu gebuchten Erträgen", "%", 2025, "Ist", "59 %", "Nur Transfererträge; Buchungspraxis je Kreis verschieden", prod="341100")
# ÖPNV und Übriges
_k1(VB, 61, "Zuschuss an die Harzer Verkehrsbetriebe GmbH", "EUR", 2026, "Plan", "13.293.100", "Zuschuss an ein Unternehmen; Leistungsumfang nicht genannt", prod="547100")
_k1(VB, 61, "Zuschuss an die Harzer Schmalspurbahnen GmbH", "EUR", 2026, "Plan", "896.300", "Besonderheit des Landkreises Harz", prod="547100")
_k1(VB, 61, "Eigenmittelanteil des Landkreises an den Zuschüssen an die Harzer Verkehrsbetriebe", "%", 2026, "Plan", "ca. 30%", "Näherungswert, Rechenweg nicht genannt", prod="547100")
_k1(VB, 41, "Löschflugzeug: Vorhaltekosten im Jahr", "EUR", 2026, "Plan", "267.000", "Besonderheit des Landkreises Harz", prod="126100", defi="Mietkosten April bis September, bis 2028 jährlich")
_k1(VB, 41, "Löschflugzeug: variable Einsatzkosten", "EUR", 2026, "Plan", "70.000", "Besonderheit des Landkreises Harz", prod="126100", defi="rund; erstatten die anfordernden Gemeinden")
_k1(VB, 27, "Verlustausgleich Harzklinikum für die Geschäftsjahre 2024 und 2025", "EUR", 2026, "Plan", "13.666.000", "Einmaliger Sondereffekt im Ergebnis 2026", prod="111203")
# Liquidität und Schulden
_reihe(VB, 65, "Inanspruchnahme der Liquiditätskredite zum 31.12.", "TEUR", {2024: ("Ist", "98.949,5"), 2025: ("Ist", "90.490,5")}, "Kein Wert für 2026", prod="612100")
_k1(VB, 65, "Höchststand der Liquiditätskredite im Jahr", "EUR", 2025, "Ist", "120.621.047,53", "Kein Wert für 2026", prod="612100")
_k1(VB, 65, "Liquiditätskredite je Einwohner am 31.12.2025", "EUR je Einwohner", 2025, "Ist", "440,38", "Kein Wert für 2026", prod="612100", stichtag="2025-12-31", bezug=_ew, bstich=_31)
_k1(VB, 65, "Grenze der genehmigungsfreien Liquiditätskredite", "TEUR", 2026, "Plan", "93.444,3", "Ein Fünftel der Einzahlungen aus laufender Verwaltungstätigkeit, § 110 Abs. 2 KVG LSA", prod="612100", status=_ja)
_k1(VB, 80, "Schuldenstand Investitionskredite am 31.12.", "EUR", 2025, "Ist", "33.631.273,80", "Nur 2026 ist Vergleichsjahr (Regel 3)", prod="612100", stichtag="2025-12-31")
_k1(VB, 80, "Schuldenstand Investitionskredite am 31.12.", "EUR", 2026, "Plan", "30.246.300", "Gesamtwert des Kreishaushalts, Plan zum 31.12.2026", prod="612100", stichtag="2026-12-31", status=_ja)
_k1(VB, 80, "Investitionskredite je Einwohner am 31.12.", "EUR je Einwohner", 2026, "Plan", "147,20", "Gesamtwert des Kreishaushalts, Einwohnerbezug und Stichtag im Plan genannt", prod="612100", stichtag="2026-12-31", bezug=_ew, bstich=_31, status=_ja)
_k1(VB, 80, "Kreditzinsen für Investitionskredite", "EUR", 2026, "Plan", "436.000", "Gesamtwert des Kreishaushalts", prod="612100", status=_ja)
_k1(VB, 72, "Pauschalbudget aus dem Sondervermögen Infrastruktur", "EUR", 2026, "Plan", "68.063.102", "Gesamtbudget bis 2036, kein Jahreswert", defi="Bewilligung bis 31.12.2036")
_k1(VB, 73, "Einsatz von Mitteln aus dem Sondervermögen Infrastruktur", "EUR", 2026, "Plan", "15.360.000", "Zeitliche Verteilung entscheidet jeder Kreis selbst")
for _j, _x in ((2027, "28.059.800,00"), (2028, "13.485.000,00"), (2029, "3.965.000,00")):
    _k1(UEB, 2, "Fällige Auszahlungen aus Verpflichtungsermächtigungen", "EUR", _j, "Plan", _x, "Nur 2026 ist Vergleichsjahr (Regel 3)")
# Konsolidierung
_k1(HKK, 71, "Ergebnisverbesserung aus Konsolidierungsmaßnahmen", "EUR", 2026, "Plan", "2.161.150", "Auswahl und Rechenweise der Maßnahmen je Kreis verschieden")
_k1(HKK, 71, "Mehrerträge aus Konsolidierungsmaßnahmen", "EUR", 2026, "Plan", "762.400", "Auswahl und Rechenweise der Maßnahmen je Kreis verschieden")
_k1(HKK, 71, "Minderaufwand aus Konsolidierungsmaßnahmen", "EUR", 2026, "Plan", "1.398.750", "Auswahl und Rechenweise der Maßnahmen je Kreis verschieden")
_k1(HKK, 20, "Jährliche Einsparung aus dem Standortkonzept", "EUR", 2026, "Plan", "441.554,20", "Besonderheit des Gebäudebestandes", prod="111700")
_reihe(HKK, 17, "Anteil der Personalaufwendungen an den Gesamtaufwendungen", "%", {2024: ("Ist", "13,21%"), 2025: ("Ist", "14,58%"), 2026: ("Plan", "14,30%")}, _org, defi="Stand 23.02.2026")
# Personal
_k1(STP, 2, "Stellen laut Stellenplan insgesamt", "vbe", 2026, "Plan", "911,939", _org, norm="STELLEN_GESAMT", defi="Verwaltung und Schulen, davon 129,00 Beamtenstellen")
_k1(STP, 7, "Stellen der Kernverwaltung", "vbe", 2026, "Plan", "872,680", _org)
_k1(STP, 7, "Stellenquote Kernverwaltung", "vbe je 1.000 Einwohner", 2026, "Plan", "4,158", "Bezogen auf 209.859 Einwohner statt 205.484 am 31.12.2024; Aufgaben je Kreis verschieden", bezug=_ew, defi="Einwohnerzahl laut Plan 209.859")
_k1(STP, 7, "Stellenquote Kernverwaltung, bereinigt", "vbe je 1.000 Einwohner", 2026, "Plan", "3,982", "Bezogen auf 209.859 Einwohner; Bereinigung nach eigener Liste des Kreises", bezug=_ew,
    defi="ohne drittfinanzierte Stellen und Stellen aufgrund gesetzlichen Auftrags")
_k1(STP, 4, "Zielwert Stellenquote Kernverwaltung der Landkreise in Sachsen-Anhalt", "vbe je 1.000 Einwohner", 2026, "Plan", "3,14", "Zielwert, kein Wert des Kreises", bezug=_ew, defi="laut Haushaltskennzahlensystem")
_k1(STP, 4, "Personalaufwand je Stelle", "EUR je vbe", 2025, "Ist", "75.202,45", "Kein Wert für 2026", defi="Rechnungsergebnis geteilt durch Stellen laut Stellenplan")
_k1(STP, 2, "Reduzierungsziel der Stellenkonsolidierung 2024 bis 2027", "vbe", 2027, "Plan", "66,567", _org)
_k1(STP, 22, "Stellen Bezirkssozialarbeiter", "vbe", 2026, "Plan", "21,939", "Zuschnitt des Allgemeinen Sozialen Dienstes je Kreis verschieden; Leitung und Pflegekinderdienst nicht enthalten", prod="363300", norm="STELLEN_ASD",
    defi="Entgeltgruppe S14, Teil B Arbeitnehmer S. 9; Scan, am Bild geprüft")
_k1(STP, 22, "Stellen Pflegekinderdienst", "vbe", 2026, "Plan", "5,269", "Zuschnitt je Kreis verschieden", prod="363300", defi="Entgeltgruppe S14, Teil B Arbeitnehmer S. 9; Scan, am Bild geprüft")

LUECKEN = [
    ("fassung", "Nachtrag 2026", "nicht im Dokument", "Kein Nachtragshaushalt 2026 gefunden. Geprüft am 23.12.2026: Satzungsseite des Kreises (Einträge 11.12.2025 bis 04.12.2026) und Suche im Ratsinformationssystem; "
     "dort wurden die Treffer unter „Anlagen“ nicht einzeln durchgesehen", "", ""),
    ("wert", "Sachkonten", "nicht im Dokument", "Der Plan druckt Produkte nur nach Musterzeilen, keine Sachkonten. Einzelne Leistungen lassen sich nur mit Hilfe des Vorberichts trennen", TP4, 1),
    ("wert", "Zeilen 23 und 24", "nicht im Dokument", "Harz plant keine internen Leistungsbeziehungen (überall 0). Zeile 25 ist gleich Zeile 22 und nicht mit Zeile 25 von Kreisen mit interner Verrechnung vergleichbar", GESAMT, 1),
    ("wert", "Ämter", "noch nicht erfasst", "Zwischensummen der 19 Ämter und Stabsstellen sind gelesen und geprüft, aber nicht gespeichert, weil das Schema nur Teilhaushalte und Produkte kennt", TP1, 5),
    ("wert", "Teilpläne und Produkte", "nicht im Dokument", "Der Plan rechnet einzelne Beträge einem anderen Teilplan zu als dem, in dem das Produkt gedruckt ist, z. B. die Ausgleichsleistung des Landes nach SGB II "
     "(5.366.200 EUR): Produkt 611100 in Teilplan II, Summe in Teilplan IV. Welche Beträge das sonst sind, sagt der Plan nicht. Für Vergleiche immer das Produkt nehmen, nicht den Teilplan", TP4, 1),
    ("wert", "Teilfinanzplan B, letzte Spalte", "noch nicht erfasst", "„Bisher bereitgestellt“ und „Gesamteinzahlungen/-auszahlungen“ je Maßnahme: dafür hat das Schema kein Feld", TP5, 74),
    ("wert", "Leere Felder je Maßnahme", "nicht im Dokument", "In Teilfinanzplan B lässt der Plan Jahre ohne Betrag leer. Diese Felder sind nicht erfasst und nicht als 0 zu zitieren", TP2, 74),
    ("wert", "Investition 315600", "nicht im Dokument", "Zuweisung und Weitergabe von je 3.100 EUR im Jahr stehen im Teilfinanzplan, aber nicht als Einzelmaßnahme", TP4, 1),
    ("wert", "Investition Ergebnis 2024", "nicht im Dokument", "Bei 15 Produktzeilen ist die Summe der Einzelmaßnahmen 2024 kleiner als der Teilfinanzplan. Für 2025 bis 2029 stimmen beide überein", TP5, 74),
    ("erlaeuterung", "Produkte", "nicht im Dokument", "Keine Begründungen zu Planzeilen in den Teilplänen, nur Vermerke zur Übertragbarkeit und kurze Texte zu Einzelmaßnahmen. Begründungen stehen im Vorbericht (textabschnitt)", TP4, 1),
    ("kennzahl", "Produktkennzahlen", "nicht im Dokument", "Die Produktbeschreibungen enthalten keine Ziele, Kennzahlen oder Fallzahlen", TP4, 1),
    ("kennzahl", "HZE", "nicht im Dokument", "Keine Fallzahlen und Kostensätze. Der Vorbericht verweist auf eine „Aufstellung der durchschnittlichen Kosten je Fall“, die nicht abgedruckt ist", VB, 55),
    ("kennzahl", "OEPNV, SBEF", "nicht im Dokument", "Keine Fahrplankilometer, Fahrgäste oder beförderten Schüler", VB, 61),
    ("kennzahl", "KITA, WOGG, KRH, EGH, UVG", "nicht im Dokument", "Keine betreuten Kinder und keine Fallzahlen", VB, 53),
    ("stelle", "Arbeitnehmer nach Funktion", "noch nicht erfasst", "Teil B des Stellenplans ist ein Scan mit fehlerhafter Texterkennung. Erfasst sind Gesamtzahlen, Ämter, Produkte und zwei Funktionen des Sozialen Dienstes (kennzahl)", STP, 14),
    ("stelle", "Stellen je Amt und Produkt", "noch nicht erfasst", "Teil C und weitere Aufteilungen ab S. 27 sind Scans mit fehlerhafter Texterkennung", STP, 28),
    ("Beteiligungsbericht", "Anlage 4", "noch nicht erfasst", "Beteiligungsbericht 2026 (Dateien 15–21) liegt vor, ist aber nicht erfasst; Leistungsdaten der Verkehrsunternehmen stehen nur dort", "", ""),
    ("textabschnitt", "Abwägung Kreisumlage", "noch nicht erfasst", "Anlage 2 (107 Seiten, Datei 13) mit Daten je Gemeinde liegt vor, ist aber nicht erfasst", "", ""),
    ("Genehmigung", "Verfügung vom 08.05.2026", "Dokument fehlt", "Nur Entscheidungssätze in der Bekanntmachung und die Pressemitteilung liegen vor, nicht die Begründung", BEK, 1),
    ("textabschnitt", "363300", "nicht im Dokument", "Vorbericht nennt 38.100.000 EUR Aufwendungen ohne Personal, der Teilplan 40.361.200 EUR einschließlich 2.261.200 EUR Personal: gleich. Für 312100 (32.948.300 statt 32.750.000), "
     "312300 (424.600 statt 375.000) und 312600 (Aufwendungen 1.550.500 statt 1.600.000, Erträge 2.924.800 statt 1.826.300) weicht der Text vom Plan ab. Maßgeblich ist der Plan", VB, 49),
    ("wert", "Vorbericht S. 67, Zeile 17", "nicht im Dokument", "Der Vorbericht druckt in der Tabelle des Finanzplans für 2028 und 2029 in Zeile 17 eine 0. Maßgeblich ist der Gesamtfinanzplan", VB, 67),
]

ERKLAERUNGEN = []
_z30 = ("Druck des Plans (Gesamtplan S. 2): Zeile 28 und Zeile 29 ergeben 2024 nicht Zeile 30. Der Plan nennt keinen Grund")
ERKLAERUNGEN.append(("Zeilen → Summe/Saldo", "Beschluss Finanzplan gesamt Z. 30 2024", _z30))
