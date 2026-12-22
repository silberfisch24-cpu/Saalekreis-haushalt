#!/usr/bin/env python3
"""T10 – Verbindlichkeiten, Rücklagen und Bundes-Sondervermögen Infrastruktur (HH 2027).

Erzeugt aus db/haushalt.sqlite, db/haushalt_2026.sqlite und den PDFs HH 2024/2025, JA 2023/2024 (nur lesend):
  V1_VERBINDLICHKEITEN_RUECKLAGEN.md   – Schulden, Verbindlichkeiten, Rücklagen, Sonderrücklage 2025–2030
  V2_SONDERVERMOEGEN.md                – Sondervermögen Infrastruktur im Plan und Prüfung der These Christians
  V3_SCHULDENDIENST_VE.md              – Tilgung, Zinsen und Verpflichtungsermächtigungen 2021–2030
  V4_EIGENKAPITAL.md                   – Eigenkapital 2021–2030 und Überschuldung
  README.md                            – Übersicht
  out/sv_massnahmen.csv                – alle Maßnahmen mit Mitteln aus dem Sondervermögen (Anlage 3)
  out/vorjahresvergleich_modell.csv    – Abgleich der SV-Maßnahmen mit den Plänen 2024–2026 und dem 1. Nachtrag 2026
  out/pruefungen.txt                   – Abstimmungen und Textbelegprüfung (müssen alle OK sein)
  out/t10_atlas.json                   – Kernaussagen für den Haushaltsatlas

Aufruf aus dem Repo-Root:  python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py
Zahlen aus der DB (Tabellen wert/anlage_zeile). Werte, die nur im Fließtext stehen, werden als wörtlicher Textbeleg
gegen den Seitentext (Tabelle seite) geprüft; ein fehlender Beleg bricht den Lauf ab.
"""
import csv
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "db" / "haushalt.sqlite"
OUT_DIR = Path(__file__).resolve().parent
OUT = OUT_DIR / "out"
DOK = "HH2027_T1"
PJ, PS = 2027, "Vorlage"
JAHRE_FP = [2026, 2027, 2028, 2029, 2030]          # Investitionsprogramm Anlage 3


def fz(x, nk=1, vz=False):
    s = f"{abs(x):,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if x < 0 and round(abs(x), nk) != 0:
        return "−" + s
    return ("+" + s) if (vz and round(x, nk) != 0) else s


def teur(eur, vz=False):
    return fz(eur / 1e3, 1, vz)


def mio(eur, vz=False):
    return fz(eur / 1e6, 1, vz)


# ------------------------------------------------------------------ Textbelege (wörtlich, gegen Seitentext geprüft)
TB = {
    # Rücklagen / Bilanz
    "rl_92_stand25": (DOK, 92, "Stand 31.12.2025: 36.485,6 TEUR"),
    "rl_92_zuf": (DOK, 92, "Zuführung Ergebnis 2025: 26.950,2 TEUR"),
    "rl_92_reste": (DOK, 92, "Haushaltsreste Ergebnishaushalt 2025: -5.657,4 TEUR"),
    "rl_92_ausgl26": (DOK, 92, "Ausgleich Ergebnisplan 2026: -38.112,3 TEUR"),
    "rl_92_stand26": (DOK, 92, "voraussichtlicher Stand 31.12.2026: 19.666,1 TEUR"),
    "rl_92_30mio": (DOK, 92, "tatsächlich ca. 30,0 Mio. EUR bestandsmäßig für den Haushaltsausgleich 2027 zur Verfügung "
                             "stehen könnten"),
    "srl_92_stand25": (DOK, 92, "Bestand der Sonderrücklage für Investitionen Stand 31.12.2025: 24.638,3 TEUR"),
    "srl_92_zuf": (DOK, 92, "Zuführung Jahresergebnis 2025: +1.746,8 TEUR"),
    "srl_92_her": (DOK, 92, "Finanzierung Haushaltsermächtigungen netto aus 2025: -22.788,2 TEUR"),
    "srl_92_inv26": (DOK, 92, "Finanzierung Investitionen 2026 -1.428,7 TEUR"),
    "srl_92_stand26": (DOK, 92, "voraussichtlicher Stand 31.12.2026 2.168,2 TEUR"),
    "rl_769_fn": (DOK, 769, "*1 stehen zum Haushaltsausgleich zur Verfügung"),
    "rl_769_srl": (DOK, 769, "2.2 für andere Zwecke 24.638,3 2.168,2 *1"),
    "rl_769_ord": (DOK, 769, "(nach Haushaltsausgleich) 36.485,6 24.600,0 *1"),
    "bilanz_22_rl": (DOK, 22, "Rücklagen 26.562.807,85 31.619.552,04 32.881.367,80 31.230.976,97 36.485.580,76"),
    "bilanz_22_srl": (DOK, 22, "Sonderrücklage 6.489.422,88 14.352.279,38 16.039.894,18 12.158.909,48 24.638.265,96"),
    "bilanz_22_jue": (DOK, 22, "Jahresüberschuss 5.801.276,91 5.438.727,14 -1.232.562,31 5.481.490,00 28.697.083,35"),
    "liq_25_srl": (DOK, 25, "aus der Sonderrücklage für Investitionen (hoher Bestand aufgrund der hohen "
                            "Haushaltsausgabeermächtigungen)"),
    "vorlage_196": ("HH2027_VORLAGE", 1, "Der Bestand der Rücklage beträgt gemäß Jahresabschluss 2025 19,6 Mio. EUR."),
    # Verschuldung
    "vs_36_tab": (DOK, 36, "Verschuldung 47.771,2 48.624,7 48.897,4 45.241,6 42.108,1 38.878,1 47.323,6"),
    "vs_36_ew": (DOK, 36, "EUR/EW 261,31 264,30 265,78 247,97 232,22 216,24 265,06"),
    "vs_36_kredit": (DOK, 36, "eine Kreditaufnahme in Höhe von 11.745,5 TEUR veranschlagt"),
    "vs_36_tilg": (DOK, 36, "Auszahlungen für die Tilgung von Krediten sind in Höhe von 3.300,0 TEUR geplant."),
    "vs_36_zins": (DOK, 36, "Zinsen 244,6 230,8 347,3 460,9 608,0 667,0 847,1"),
    "vs_37_tilg": (DOK, 37, "Tilgung 3.230,0 3.300,0 3.750,0 4.350,0 4.140,0"),
    "vs_94_2030": (DOK, 94, "wird sich die Verschuldung planmäßig im HHJ 2030 bei 69.292,6 TEUR bewegen. Das bedeutet "
                            "mittelfristig eine Neuverschuldung von 27.184,5 TEUR."),
    "vs_94_kassenkr": (DOK, 94, "Das bedeutet, dass der Schuldendienst nicht mehr aus eigenen Mitteln erbracht werden kann "
                                "und zukünftig über Kassenkredite finanziert werden muss."),
    "vs_20_kredit25": (DOK, 20, "Im HHJ 2025 erfolgte die Aufnahme von einem Kommunalkredit in Höhe von 2.000,0 TEUR"),
    "anl3_14_kredit": ("HH2027_ANL3", 14, "Kreditaufnahme 11.745.500 16.773.700 16.787.100 648.200"),
    "anl3_14_srl": ("HH2027_ANL3", 14, "Entnahme Sonderrücklage 1.428.700 2.168.200"),
    "anl3_14_afa": ("HH2027_ANL3", 14, "die Tilgung hinaus 3.303.900"),
    "anl3_14_zb": ("HH2027_ANL3", 14, "Zuschussbedarf gesamt 11.319.600 20.510.900 23.370.900 23.384.300 7.245.400"),
    "anl3_14_keine_srl": ("HH2027_ANL3", 14, "Mittel aus der Sonderrücklage für Investitionen stehen nicht mehr zur "
                                            "Verfügung."),
    "fin_35": (DOK, 35, "Entnahme Sonderrücklage 2.168,2 TEUR Investitionspauschale 4.176,1 TEUR Mittel für kommunalen "
                        "Straßenbau 2.421,1 TEUR Aufnahme Kommunalkredit 11.745,5 TEUR"),
    "liqkr_vorlage": ("HH2027_VORLAGE", 2, "Der Höchstbetrag der Liquiditätskredite wird auf 20.000.000 EUR festgesetzt."),
    # Nachtrag 2026 (im Vorbericht 2027 beschrieben)
    "nt26_strasse": (DOK, 21, "Planung von erheblichen, bisher nicht veranschlagten Auszahlungen und Verpflichtungs"
                              "ermächtigungen für Investitionen im Bereich Straßenbau"),
    "nt26_99_4": (DOK, 22, "Budget 99-4 Bauinvestitionen Hoch-/Tiefbau 10.905,3 TEUR"),
    "nt26_kredit": (DOK, 22, "Reduzierung Kreditaufnahme 9.622,0 TEUR"),
    "nt26_ve": (DOK, 22, "Reduzierung VE 9.125,3 TEUR"),
    "fin26_srl": (DOK, 20, "Aufnahme Kommunalkredit sowie einer Entnahme aus der Sonderrücklage."),
    # Sondervermögen
    "sv_94": (DOK, 94, "Von den Mitteln aus dem Infrastrukturvermögen des Bundes in Höhe von 56,7 Mio. EUR sind "
                       "bereits 32,8 Mio. EUR mittelfristig verplant."),
    "sv_anl3_14": ("HH2027_ANL3", 14, "Obwohl der Landkreis aus dem Infrastruktursondervermögen des Bundes 56,7 Mio. EUR "
                                      "zur Finanzierung wichtiger Investitionen erhält, wird die Neuverschuldung steigen."),
    "sv_anl3_20": ("HH2027_ANL3", 20, "Die kreisangehörigen Gemeinden im Landkreis Saalekreis erhalten insgesamt "
                                      "71,2 Mio. EUR, der Landkreis 56,7 Mio. EUR."),
    "sv_anl3_20_entl": ("HH2027_ANL3", 20, "stellt die Bereitstellung von Infrastrukturfördermitteln aus dem "
                                           "Sondervermögen des Bundes eine finanzielle Entlastung der Kommunen dar"),
    "sv_anl3_20_versch": ("HH2027_ANL3", 20, "müssen daher teils wichtige Investitionen verschoben werden, was abermals "
                                             "zum weiteren Anwachsen des Investitionsstaus führt"),
    "sv_31_hochbau": (DOK, 31, "Fördermittel sind in Höhe von 7.844,5 TEUR veranschlagt, davon 4.255,0 TEUR aus dem "
                               "Sondervermögen „Infrastruktur“."),
    "sv_93_fin": (DOK, 93, "Zur Finanzierung der Investitionen stehen Einzahlungen aus Fördermitteln, aus dem Infra"
                           "struktursondervermögen des Bundes sowie aus der Investitionspauschale gemäß FAG zur Verfügung."),
    "sv_93_kredit": (DOK, 93, "Ein großer Teil der Investitionen muss jedoch über Kommunalkredite finanziert werden."),
    "inv_93_volumen": (DOK, 93, "Damit sinkt das Volumen im Vergleich zum Vorjahr von 33.464,3 TEUR um 8.579,6 TEUR auf "
                                "24.884,7 TEUR."),
    # Maßnahmen: Laufzeit und Gesamtkosten laut Vorbericht/Anlage
    "m_ftz": (DOK, 31, "500,0 TEUR (gesamt 2026-2029 - 6.000,0 TEUR) Für diese Maßnahme wurden im Rahmen des Programms "
                       "Sondervermögen „Infrastruktur“ Fördermittel in Höhe von 6.000,0 TEUR beantragt."),
    "m_funk": (DOK, 31, "300,0 TEUR (gesamt 2027-2029 - 7.450,0 TEUR) Für diese Maßnahme wurden im Rahmen des Programms "
                        "Sondervermögen „Infrastruktur“ Fördermittel in Höhe von 7.450,0 TEUR beantragt."),
    "m_leuna": (DOK, 31, "825,0 TEUR (gesamt 2025-2029 - 8.000,0 TEUR) Für diese Maßnahme wurden im Rahmen des Programms "
                         "Sondervermögen „Infrastruktur“ Fördermittel in Höhe von 8.000,0 TEUR beantragt."),
    "m_wallwitz": (DOK, 31, "1.708,0 TEUR (gesamt 2026-2029 - 5.500,0 TEUR) Für diese Maßnahme wurden im Rahmen des "
                            "Programms Sondervermögen „Infrastruktur“ Fördermittel in Höhe von 5.500,0 TEUR beantragt."),
    "m_wallwitz_ve": (DOK, 107, "SK \"Am Petersberg\" Wallwitz VE 3.000,0 VE 3.200,0"),
    "m_wettin": (DOK, 107, "Technische Ertüchtigung und Brandschutzmaßnahmen Kunsttrakt - 1.200,0 T€"),
    "m_wettin_kopf": (DOK, 107, "Burg-Gymnasium Wettin 2015 - 2026"),
    "m_landsberg": (DOK, 109, "Sondervermögen Infrastruktur (Landesarm §3 Abs. 3 Infra-SVG) 50%"),
    "m_luppe": (DOK, 34, "1.280,0 TEUR (gesamt 2023-2027 - 1.426,8 TEUR) davon gefördert über Sondervermögen "
                         "„Infrastruktur“ 1.280,0 TEUR"),
    "m_kt917": (DOK, 110, "KT Beschluss 917/26 Sondervermögen"),
    "zins_767": (DOK, 767, "551701 - Zinsaufwendungen für 611.282,89 670.000 850.000 1.630.000 2.340.000 2.300.000 Kommunalkredite"),
    # V3 Schuldendienst und Verpflichtungsermächtigungen
    "s36_stand": (DOK, 36, "Verschuldung 47.771,2 48.624,7 48.897,4 45.241,6 42.108,1 38.878,1 47.323,6"),
    "s36_sd": (DOK, 36, "Schuldendienst 4.039,6 3.995,1 4.074,6 4.116,7 3.741,5 3.897,0 4.147,1"),
    "s36_zins": (DOK, 36, "Zinsen 244,6 230,8 347,3 460,9 608,0 667,0 847,1 (inkl. Negativzins)"),
    "s36_tilg": (DOK, 36, "Tilgung 3.795,0 3.764,3 3.727,3 3.655,8 3.133,5 3.230,0 3.300,0"),
    "s36_text": (DOK, 36, "Auszahlungen für die Tilgung von Krediten sind in Höhe von 3.300,0 TEUR geplant."),
    "s37_tilg": (DOK, 37, "Tilgung 3.230,0 3.300,0 3.750,0 4.350,0 4.140,0"),
    "zertr_767": (DOK, 767, "461700 - Zinserträge von 1.417.151,19 1.300.000 1.300.000 0 0 0 Kreditinstituten"),
    "zins15_767": (DOK, 767, "15 + Zinsen und sonstige 686.668,43 720.000 912.600 1.692.600 2.402.600 2.362.600 "
                             "Finanzaufwendungen"),
    "zins_92": (DOK, 92, "Die Zinsaufwendungen für Kommunalkredite steigen um 180,0 TEUR, die Zinserträge sinken um "
                         "111,0 TEUR."),
    "kk_92": (DOK, 92, "Ab den HHJ 2028/2029 wird zunehmend die Inanspruchnahme von Kassenkrediten erforderlich sein."),
    "kk_94": (DOK, 94, "Schuldendienst nicht mehr aus eigenen Mitteln erbracht werden kann und zukünftig über "
                       "Kassenkredite finanziert werden muss."),
    "kk_anl3": ("HH2027_ANL3", 20, "den Schuldendienst mit Kassenkrediten finanzieren müssen"),
    "ve27_s9": (DOK, 9, "34.080.100,00 EUR die künftige Haushaltsjahre mit Auszahlungen für Investitionen"),
    "ve27_s34": (DOK, 34, "Im Haushaltsplan 2027 sind Verpflichtungsermächtigungen in Höhe von 34.080,1 TEUR veranschlagt."),
    "ve27_s34_ber": (DOK, 34, "Hochbau 30.050,0 TEUR Tiefbau 3.060,1 TEUR Brand- und Katastrophenschutzamt 750,0 TEUR "
                              "Digitalpakt 150,0 TEUR Wirtschaftsförderung 70,0 TEUR"),
    "ve27_s124": (DOK, 124, "Summe: 34.080.100 25.730.100 8.350.000"),
    "ve25_s19": (DOK, 19, "Die Verpflichtungsermächtigungen wurden auf 34.960,0 TEUR festgesetzt."),
    "ve26_s21": (DOK, 21, "Die Verpflichtungsermächtigungen wurden auf 32.832,0 TEUR festgesetzt."),
    "ve26_s22": (DOK, 22, "Reduzierung VE 9.125,3 TEUR"),
    "ja25_rpa": (DOK, 22, "Der Jahresabschluss 2025 wurde vollständig erstellt und dem Rechnungsprüfungsamt übergeben."),
    # V4 Eigenkapital
    "ek_s22": (DOK, 22, "Eigenkapital 130.081.370,81 135.548.488,26 134.279.156,45 139.763.098,95 168.496.468,31"),
    "rl_s22": (DOK, 22, "Rücklagen 26.562.807,85 31.619.552,04 32.881.367,80 31.230.976,97 36.485.580,76"),
    "srl_s22": (DOK, 22, "Sonderrücklage 6.489.422,88 14.352.279,38 16.039.894,18 12.158.909,48 24.638.265,96"),
    "jue_s22": (DOK, 22, "Jahresüberschuss 5.801.276,91 5.438.727,14 -1.232.562,31 5.481.490,00 28.697.083,35"),
    "ek_s94": (DOK, 94, "Ab dem HHJ 2026 weist die mittelfristige Finanzplanung erhebliche Haushaltsfehlbeträge aus, so "
                       "dass sich dadurch das Eigenkapital verringern wird."),
    "ausgl_s94": (DOK, 94, "ab dem HHJ 2028 nicht mehr gegeben"),
    "rl_92_10mio": (DOK, 92, "Ergebnisverbesserung von ca. 10,0 Mio. EUR tatsächlich ca. 30,0 Mio. EUR"),
    "nt25_s19": (DOK, 19, "um 5.664,9 TEUR auf 11.501,8 TEUR reduziert"),
}

# Maßnahmen mit Sondervermögen: Schlüssel (produkt, massnahme) → Name, Beginn laut Plan, Gesamtkosten TEUR, Belegschlüssel
MASSNAHMEN = {
    ("11171", "01.0219"): ("FTZ Blösien, Neubau Kfz-Halle", "2026", 6000.0, "m_ftz"),
    ("11171", "01.0519"): ("FTZ Blösien, Neubau Funktionsgebäude", "2027", 7450.0, "m_funk"),
    ("21615", "01.0132"): ("SekS „A. Bebel“ Leuna, Ausbau Nebengebäude", "2025", 8000.0, "m_leuna"),
    ("21625", "01.0540"): ("SekS „Am Petersberg“ Wallwitz, 1-Feld-Sporthalle", "2026", 5500.0, "m_wallwitz"),
    ("21714", "01.0944"): ("Burg-Gymnasium Wettin, Kunsttrakt Brandschutz", "vor 2026", 1200.0, "m_wettin"),
    ("42415", "01.0260"): ("Mehrzweckhalle Landsberg, Hallenbeleuchtung (Landesarm)", "2027", 15.4, "m_landsberg"),
    ("54211", "02.0002"): ("K 2064 Kütten", "2026", None, "m_kt917"),
    ("54211", "02.0003"): ("K 2065 Möhstinsdorf", "2026", None, "m_kt917"),
    ("54211", "02.0007"): ("K 2110 Domnitz", "2026", None, "m_kt917"),
    ("54211", "02.0047"): ("K 2149 Etzdorf", "2026", None, "m_kt917"),
    ("54211", "02.0048"): ("K 2150 Holleben", "2026", None, "m_kt917"),
    ("54211", "02.0082"): ("K 2272 Knoten Gatterstädt", "2026", None, None),
    ("54211", "03.0030"): ("K 2177 Brücke über die Luppe", "2023", 1426.8, "m_luppe"),
}
AUSZ_KONTEN = ("096100", "096101", "096104", "096200", "014100")

# ------------------------------------------------------------------ Vorjahrespläne und Jahresabschlüsse
# Freigabe der Datenaufnahme 2024/2025 durch Christian am 03.12.2026 (E-007). Seiten = PDF-Seiten.
DB26 = ROOT / "db" / "haushalt_2026.sqlite"                  # HH2026_T1 (Satzung) und HH2026_NT1 (1. Nachtrag)
PDF = {"HH2024_KF": "raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf",
       "HH2025_T1": "raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf",
       "JA2023": "raw/pdf/2023_JA_Jahresabschluss.pdf",
       "JA2024": "raw/pdf/2024_JA_Jahresabschluss.pdf",
       "JA2022": "raw/pdf/2022_JA_Jahresabschluss.pdf"}
PLAN = {"HH2024_KF": (2024, "Beschluss (Kurzfassung, BV 575/2023/1)"), "HH2025_T1": (2025, "Beschluss (BV 724/2024/1)"),
        "HH2026_T1": (2026, "Beschluss (BV 871/2025)"), "HH2026_NT1": (2026, "1. Nachtrag (BV 973/2026)")}
SPALTEN = {"HH2024_KF": [2023, 2024, 2025, 2026, 2027], "HH2025_T1": [2024, 2025, 2026, 2027, 2028],
           "HH2026_T1": [2025, 2026, 2027, 2028, 2029],
           "NT_INV": ["hhr", "alt", 2026, 2027, 2028, 2029],      # HHR VJ · 2026 bisher · Plan neu 2026 · 2027–2029
           "NT_SV": ["alt", 2026, 2027, 2028, 2029],              # Hochbau-Zeile 234600 ohne HHR-Spalte
           "NT_SVT": ["hhr", "alt", 2026, 2027, 2028, 2029],      # Tiefbau-Zeile 234600
           "NT_ERH": ["rs", "alt", 2026, 2027, 2028, 2029],       # Erhaltung: Rückstellung 2025 · 2026 bisher · neu …
           "RE": ["re"]}                                          # Rechnungsergebnis Vorjahr
# (Maßnahme, Dokument, Seite, wörtlicher Ausschnitt, Art, Spaltenlayout); Art: Inv = Investitionsauszahlung,
# Erh = Erhaltungsaufwand (Ergebnishaushalt, Konto 522100), SV = Sondervermögen 234600, RE = Rechnungsergebnis VJ
VJ = [
    ("01.0219", "HH2024_KF", 102, "11171-Q096100-01.0219 0,0 0,0 0,0 250,0 1.350,0", "Inv", "HH2024_KF"),
    ("01.0219", "HH2025_T1", 108, "11171-Q096100-01.0219 0,0 600,0 1.450,0 0,0 0,0", "Inv", "HH2025_T1"),
    ("01.0219", "HH2026_T1", 114, "11171-Q096100-01.0219 600,0 1.450,0 0,0 0,0 0,0", "Inv", "HH2026_T1"),
    ("01.0219", "HH2026_NT1", 38, "11171-Q096100-01.0219 0,0 1.450,0 150,0 500,0 4.350,0 1.000,0", "Inv", "NT_INV"),
    ("01.0219", "HH2026_NT1", 38, "11171-Q234600-01.0219 0,0 150,0 500,0 4.350,0 1.000,0", "SV", "NT_SV"),
    ("01.0519", "HH2025_T1", 108, "11171-Q096100-01.0519 0,0 0,0 0,0 2.250,0 2.600,0", "Inv", "HH2025_T1"),
    ("01.0519", "HH2026_T1", 114, "11171-Q096100-01.0519 0,0 0,0 2.250,0 2.600,0 2.600,0", "Inv", "HH2026_T1"),
    ("01.0519", "HH2026_NT1", 38, "11171-Q096100-01.0519 0,0 0,0 0,0 300,0 1.700,0 5.450,0", "Inv", "NT_INV"),
    ("01.0519", "HH2026_NT1", 38, "11171-Q234600-01.0519 0,0 0,0 300,0 1.700,0 5.450,0", "SV", "NT_SV"),
    ("01.0132", "HH2024_KF", 102, "21615-Q096100-01.0132 0,0 0,0 0,0 0,0 0,0", "Inv", "HH2024_KF"),
    ("01.0132", "HH2025_T1", 108, "21615-Q096100-01.0132 0,0 500,0 5.000,0 2.500,0 0,0", "Inv", "HH2025_T1"),
    ("01.0132", "HH2026_T1", 115, "21615-Q096100-01.0132 500,0 5.000,0 2.500,0 0,0 0,0", "Inv", "HH2026_T1"),
    ("01.0132", "HH2026_NT1", 39, "21615-Q096100-01.0132 500,0 5.000,0 0,0 825,0 6.075,0 600,0", "Inv", "NT_INV"),
    ("01.0132", "HH2026_NT1", 39, "21615-Q234600-01.0132 0,0 150,0 1.175,0 6.075,0 600,0", "SV", "NT_SV"),
    ("01.0540", "HH2024_KF", 102, "21625-Q096100-01.0540 0,0 400,0 1.800,0 0,0 0,0", "Inv", "HH2024_KF"),
    ("01.0540", "HH2025_T1", 109, "21625-Q096100-01.0540 400,0 3.800,0 0,0 0,0 0,0", "Inv", "HH2025_T1"),
    ("01.0540", "HH2026_T1", 115, "21625-Q096100-01.0540 3.800,0 0,0 0,0 0,0 0,0", "Inv", "HH2026_T1"),
    ("01.0540", "HH2026_NT1", 39, "21625-Q096100-01.0540 312,0 0,0 200,0 1.708,0 3.220,0 0,0", "Inv", "NT_INV"),
    ("01.0540", "HH2026_NT1", 39, "Rechnungsergebnisse VJ 60,0 21625-Q234600-01.0540", "RE", "RE"),
    ("01.0540", "HH2026_NT1", 39, "21625-Q234600-01.0540 0,0 0,0 2.280,0 3.220,0 0,0", "SV", "NT_SV"),
    ("01.0944", "HH2024_KF", 102, "21714-Q096100-01.0944 50,0 550,0 600,0 0,0 0,0", "Inv", "HH2024_KF"),
    ("01.0944", "HH2025_T1", 109, "21714-Q096100-01.0944 550,0 400,0 250,0 0,0 0,0", "Inv", "HH2025_T1"),
    ("01.0944", "HH2026_T1", 115, "21714-Q096100-01.0944 400,0 250,0 0,0 0,0 0,0", "Inv", "HH2026_T1"),
    ("01.0944", "HH2026_NT1", 39, "21714-Q096100-01.0944 919,1 250,0 250,0 0,0 0,0 0,0", "Inv", "NT_INV"),
    ("01.0944", "HH2026_NT1", 39, "Rechnungsergebnisse VJ 30,9 21714-Q234600-01.0944", "RE", "RE"),
    ("01.0944", "HH2026_NT1", 39, "21714-Q234600-01.0944 0,0 1.200,0 0,0 0,0 0,0", "SV", "NT_SV"),
    ("01.0260", "HH2024_KF", 105, "42415-Q096100-01.0260 30,0 80,0 0,0 0,0 0,0", "Inv", "HH2024_KF"),
    ("01.0260", "HH2025_T1", 112, "42415-Q096100-01.0260 80,0 262,0 0,0 0,0 0,0", "Inv", "HH2025_T1"),
    ("01.0260", "HH2026_T1", 118, "42415-Q096100-01.0260 262,0 0,0 0,0 0,0 0,0", "Inv", "HH2026_T1"),
    ("01.0260", "HH2026_NT1", 42, "42415-Q096100-01.0260 325,9 0,0 0,0 0,0 0,0 0,0", "Inv", "NT_INV"),
    ("02.0002", "HH2025_T1", 105, "522100 K 2064 0,0 150,0 0,0 0,0 0,0", "Erh", "HH2025_T1"),
    ("02.0002", "HH2026_T1", 110, "02.0002 K 2064 dOB Kütten-Kreisgrenze 522100 150,0 0,0 0,0 0,0 0,0", "Erh", "HH2026_T1"),
    ("02.0002", "HH2026_NT1", 43, "54211.02.0002 K 2064 Kütten 096200 150,0 0,0 865,0 0,0 0,0 0,0", "Inv", "NT_INV"),
    ("02.0002", "HH2026_NT1", 43, "234600 Zuwendungen Sondervermögen Infrastruktur 0,0 0,0 500,0 0,0 0,0 0,0 KT", "SV",
     "NT_SVT"),
    ("02.0003", "HH2026_NT1", 35, "02.0003 K 2065 K2065 Sanierung nördl. Möhstinsdorf 9,7 0,0 0,0 0,0 0,0 0,0", "Erh",
     "NT_ERH"),
    ("02.0003", "HH2026_NT1", 43, "54211.02.0003 K 2065 Möhstinsdorf 096200 20,4 0,0 1.082,0 0,0 0,0 0,0", "Inv",
     "NT_INV"),
    ("02.0007", "HH2026_T1", 110, "02.0007 K 2110 Teilinstandsetzung Fahrbahn 522100 (Ersatz Großpflaster durch "
                                  "Aspalteinbau) 0,0 167,0 0,0 0,0 0,0", "Erh", "HH2026_T1"),
    ("02.0007", "HH2026_NT1", 35, "02.0007 K 2110 Teilinstandsetzung Fahrbahn 34,9 167,0 167,0 0,0 0,0 0,0", "Erh",
     "NT_ERH"),
    ("02.0007", "HH2026_NT1", 43, "54211.02.0007 K 2110 Domnitz FS 096200 36,4 0,0 1.000,0 0,0 0,0 0,0", "Inv", "NT_INV"),
    ("02.0047", "HH2024_KF", 100, "02.0047 K 2149 Deckensanierung 522100 2027: BW 020 bis Abzweig nach Höhnstedt "
                                  "0,0 0,0 0,0 0,0 240,0", "Erh", "HH2024_KF"),
    ("02.0047", "HH2025_T1", 106, "FS LK-Grenze MSH bis L 164 0,0 920,0 0,0 0,0 0,0", "Erh", "HH2025_T1"),
    ("02.0047", "HH2026_T1", 111, "FS LK-Grenze MSH bis L 164 920,0 0,0 0,0 0,0 0,0", "Erh", "HH2026_T1"),
    ("02.0047", "HH2026_NT1", 36, "02.0047 K 2149 Deckensanierung FS LK-Grenze MSH Rollsdorf-LK-Grenze bei B 80 + "
                                  "606,3 0,0 0,0 0,0 0,0 0,0", "Erh", "NT_ERH"),
    ("02.0047", "HH2026_NT1", 44, "54211.02.0047 K 2149 Etzdorf 096200 150,0 0,0 800,0 0,0 0,0 0,0", "Inv", "NT_INV"),
    ("02.0048", "HH2026_T1", 111, "02.0048 K 2150 Deckensanierung 522100 BAB 143 - L 173 0,0 550,0 0,0 0,0 0,0", "Erh",
     "HH2026_T1"),
    ("02.0048", "HH2026_NT1", 36, "02.0048 K 2150 Deckensanierung 94,2 550,0 550,0 0,0 0,0 0,0", "Erh", "NT_ERH"),
    ("02.0048", "HH2026_NT1", 44, "54211.02.0048 K 2150 Holleben 096200 18,7 0,0 1.645,3 0,0 0,0 0,0", "Inv", "NT_INV"),
    ("02.0082", "HH2025_T1", 107, "02.0082 K 2272 Deckensanierung 522100 B 180 - Gatterstädt 0,0 380,0 0,0 0,0 0,0",
     "Erh", "HH2025_T1"),
    ("02.0082", "HH2026_T1", 112, "02.0082 K 2272 Deckensanierung 522100 B 180 - Gatterstädt 380,0 0,0 0,0 0,0 0,0",
     "Erh", "HH2026_T1"),
    ("02.0082", "HH2026_T1", 120, "54211.02.0082 K 2272 B 180 - Gatterstädt - LK-Grenze MSH 096200(Richtung Allstedt) "
                                  "0,0 553,0 0,0 0,0 0,0", "Inv", "HH2026_T1"),
    ("02.0082", "HH2026_NT1", 45, "096200 0,0 553,0 1.000,0 0,0 0,0 0,0", "Inv", "NT_INV"),
    ("02.0082", "HH2026_NT1", 45, "234600 Zuwendungen Sondervermögen Infrastruktur 0,0 0,0 553,0 0,0 0,0 0,0", "SV",
     "NT_SVT"),
    ("03.0030", "HH2024_KF", 107, "03.0030 67,0 30,0 865,0 0,0 0,0", "Inv", "HH2024_KF"),
    ("03.0030", "HH2025_T1", 114, "096200 Luppenau/Tragarth 30,0 1.280,0 0,0 0,0 0,0", "Inv", "HH2025_T1"),
    ("03.0030", "HH2026_T1", 120, "096200Luppenau/Tragarth 1.280,0 0,0 0,0 0,0 0,0", "Inv", "HH2026_T1"),
    ("03.0030", "HH2026_NT1", 45, "096200 Luppenau/Tragarth 122,4 0,0 0,0 1.280,0 0,0 0,0", "Inv", "NT_INV"),
    ("03.0030", "HH2026_NT1", 45, "234600 Zuwendungen Sondervermögen Infrastruktur 0,0 0,0 0,0 1.280,0 0,0 0,0", "SV",
     "NT_SVT"),
]
# Maßnahmen, die in einem Vorjahresplan nicht vorkommen: geprüft über die Seiten der Anlagen (Erhaltung, Investitionen)
ANL_SEITEN = {"HH2024_KF": range(96, 109), "HH2025_T1": range(103, 116), "HH2026_T1": range(108, 121)}
TB_VJ = {
    "vj_leuna_fm": ("HH2025_T1", 108, "Rahmen eines Förderprogramms geplant"),
    "vj_ftz_6000": ("HH2026_NT1", 38, "2026 ff. - 3. BA Neubau Halle N2/N3 - 6.000,0 T€"),
    "vj_ftz_1350": ("HH2024_KF", 102, "2027 -3. BA Neubau Halle B - 1.350,0 T€"),
    "vj_funk_5200": ("HH2025_T1", 108, "2028/29 - Neubau Funktionsgebäude - 5.200,0 T€"),
    "vj_wallwitz_5500": ("HH2026_NT1", 39, "Neubau 1-Feld Sporthalle (Gesamtkosten: 5.500,0 T€)"),
    "vj_wallwitz_ve": ("HH2024_KF", 102, "SK \"Am Petersberg\" Wallwitz VE 1.800,0"),
    "vj_wettin_1200": ("HH2026_T1", 115, "Kunsttrakt - 1.200,0 T€"),
    "vj_wettin_zuschuss": ("HH2026_NT1", 39, "Zuschuss 250,0 -950,0 0,0 0,0 0,0"),
    "vj_landsberg_fm": ("HH2026_NT1", 42, "FöMi für Hallenbeleuchtung 2026 erneut beantragt"),
    "vj_landsberg_50": ("HH2025_T1", 112, "Anteil Sportstättenförderung 50%"),
    "vj_luppe_ve": ("HH2024_KF", 107, "Luppe bei VE: 865,0"),
    "vj_gatter_zuschuss": ("HH2026_NT1", 45, "Zuschuss 553,0 447,0 0,0 0,0 0,0"),
    "vj_nt_leuna": ("HH2026_NT1", 22, "99-4 21615 Q096100 01.0132 5.000.000 0 0 0 -5.000.000 SekS Leuna"),
    "vj_nt_kt917": ("HH2026_NT1", 43, "KT Beschluss 917/26 Sondervermögen"),
    # Jahresabschlüsse (Bilanz Passiva und Anhang)
    "ja23_rl": ("JA2023", 13, "1.1 Rücklagen 115.757.481,74 119.471.824,58"),
    "ja23_ord": ("JA2023", 13, "1.1.2 Rücklage aus Überschüssen des ordentlichen Ergebnisses 66.615.650,04 70.366.762,38"),
    "ja23_srl": ("JA2023", 13, "1.2 Sonderrücklagen 14.352.279,38 16.039.894,18"),
    "ja23_jer": ("JA2023", 13, "Jahresfehlbetrag) 5.438.727,14 -1.232.562,31"),
    "ja23_kred": ("JA2023", 13, "4.2 Verbindlichkeiten aus Kreditaufnahmen für Investitionen 44.006.891,08 44.897.395,79"),
    "ja23_liqkr": ("JA2023", 13, "4.3 Verbindlichkeiten aus Liquiditätskrediten 0,00 0,00"),
    "ja23_vb": ("JA2023", 13, "Summe: Verbindlichkeiten 61.450.092,50 61.819.608,95"),
    "ja23_liq": ("JA2023", 22, "Liquide Mittel 48.032.133,98 40.849.571,39"),
    "ja23_frei": ("JA2023", 24, "Davon stehen allerdings nur 32.881.367,80 EUR zum Haushaltsausgleich"),
    "ja23_finav": ("JA2023", 24, "Anlagevermögen 34.996.098,00 37.485.394,58"),
    "ja23_srl_entn": ("JA2023", 24, "2.489.289,58 EUR der Sonderrücklage für Investitionen entnommen"),
    "ja23_srl_entn2": ("JA2023", 25, "Entnahme aus der Sonderrücklage in Höhe von 2.489.296,58 EUR"),
    "ja23_kredit": ("JA2023", 25, "Kreditaufnahmen in Höhe von 4.617.800 EUR aus Kreditermächtigungen des Vorjahres"),
    "ja23_inv": ("JA2023", 25, "Im HHJ 2023 beträgt der Saldo aus der Investitionstätigkeit -8.660.144,89 EUR."),
    "ja24_rl": ("JA2024", 13, "1.1 Rücklagen 119.471.824,58 122.122.699,47"),
    "ja24_ord": ("JA2024", 13, "1.1.2 Rücklage aus Überschüssen des ordentlichen Ergebnisses 70.366.762,38 73.015.184,77"),
    "ja24_srl": ("JA2024", 13, "1.2 Sonderrücklagen 16.039.894,18 12.158.909,48"),
    "ja24_jer": ("JA2024", 13, "Jahresfehlbetrag) -1.232.562,31 5.481.490,00"),
    "ja24_kred": ("JA2024", 13, "4.2 Verbindlichkeiten aus Kreditaufnahmen für Investitionen 44.897.395,79 43.241.633,07"),
    "ja24_liqkr": ("JA2024", 13, "4.3 Verbindlichkeiten aus Liquiditätskrediten 0,00 0,00"),
    "ja24_vb": ("JA2024", 13, "Summe: Verbindlichkeiten 61.819.608,95 61.458.068,30"),
    "ja24_liq": ("JA2024", 25, "2.4 Liquide Mittel 40.849.571,39 45.716.591,19"),
    "ja24_frei": ("JA2024", 26, "Davon stehen allerdings nur 31.230.976,97 EUR zum Haushaltsausgleich"),
    "ja24_finav": ("JA2024", 26, "Anlagevermögen 37.485.394,58 41.784.207,80"),
    "ja24_kredit": ("JA2024", 27, "Kreditaufnahmen in Höhe von 2.000.000 EUR aus Kreditermächtigungen des Vorjahres"),
    "ja24_srl_entn": ("JA2024", 27, "Entnahme aus der Sonderrücklage in Höhe von 4.298.813,22 EUR"),
    "ja24_inv": ("JA2024", 27, "Im HHJ 2024 beträgt der Saldo aus der Investitionstätigkeit -7.909.402,18 EUR."),
    "hh27_kredit25": (DOK, 20, "Aufnahme von einem Kommunalkredit in Höhe von 2.000,0 TEUR aus der Kreditermächtigung des "
                               "HHJ 2023"),
    "nt_rz": ("HH2026_NT1", 22, "99-4 11171 Q096100 01.0419 3.350.000 0 0 0 -3.350.000 FTZ Blösien, Neubau Rechenzentrum"),
    "nt_fs": ("HH2026_NT1", 22, "99-4 22118 Q096100 01.0263 2.400.000 0 0 100.000 -2.300.000 Ersatzneubau Förderschule GE"),
    "hh26_rz": ("HH2026_T1", 114, "11171-Q096100-01.0419 1.400,0 3.350,0 0,0 0,0 0,0"),
    "hh27_rz": (DOK, 106, "11171-Q096100-01.0419 0,0 2.100,0 0,0 0,0 0,0 2027 - Neubau Rechenzentrum"),
    "hh27_fs": (DOK, 108, "22118-Q096100-01.0263 100,0 550,0 4.000,0 4.000,0 0,0 Ersatzneubau Förderschule GE"),
    "ja22_ek": ("JA2022", 10, "Summe: Eigenkapital 130.081.370,81 135.548.488,26"),
    "ja22_eb": ("JA2022", 10, "1.1.1 Rücklage aus der Eröffnungsbilanz 48.097.447,91 48.125.838,22"),
    "ja22_ord": ("JA2022", 10, "1.1.2 Rücklage aus Überschüssen des ordentlichen Ergebnisses 68.977.062,65 66.615.650,04"),
    "ja22_ao": ("JA2022", 10, "1.1.3 Rücklagen aus Überschüssen des außerordentl. Ergebnisses 716.160,46 1.015.993,48"),
    "ja24_ao": ("JA2024", 13, "1.1.3 Rücklagen aus Überschüssen des außerordentl. Ergebnisses 1.015.993,48 1.015.993,48"),
    "ja22_sopo": ("JA2022", 10, "Summe: Sonderposten 128.106.962,56 134.837.624,94"),
    "ja24_ek": ("JA2024", 13, "Summe: Eigenkapital 134.279.156,45 139.763.098,95"),
    "ja24_eb": ("JA2024", 13, "1.1.1 Rücklage aus der Eröffnungsbilanz 48.089.068,72 48.091.521,22"),
    "ja24_sopo": ("JA2024", 13, "Summe: Sonderposten 137.593.241,54 171.932.707,19"),
    "hh27_her": (DOK, 36, "Ist 2021 Ist 2022 Ist 2023 Ist 2024 Ist 2025 Plan 2026 Plan + HER + HER + HER + HER 2027"),
    # V3: Verpflichtungsermächtigungen früherer Haushaltssatzungen (Beträge und Fälligkeiten)
    "ve22_kf": ("HH2024_KF", 19, "Die Verpflichtungsermächtigungen wurden auf 4.930,0 TEUR festgesetzt."),
    "ve23_kf": ("HH2024_KF", 20, "Die Verpflichtungsermächtigungen wurden auf 15.691,1 TEUR festgesetzt."),
    "ve24_kf": ("HH2024_KF", 9, "Verpflichtungen, 47.382.000,00 EUR die künftige Haushaltsjahre"),
    "ve25_sum": ("HH2025_T1", 126, "Summe: 34.960.000 23.388.000 11.547.000 25.000"),
    "ve25_leuna": ("HH2025_T1", 125, "01.0132: Ausbau Nebengebäude bei Umwandlung in 7.500.000 5.000.000 2.500.000"),
    "ve25_gyla": ("HH2025_T1", 125, "01.0645: 15.000.000 8.000.000 7.000.000"),
    "ve25_burg": ("HH2025_T1", 125, "01.0523: Planung/Sanierung Mauern Nord- 400.000 400.000"),
    "ve25_ftz": ("HH2025_T1", 125, "01.0219: 1.450.000 1.450.000 FTZ Blösien"),
    "ve25_k2139": ("HH2025_T1", 125, "02.0038: K 2139 - L 167 Dieskau OT Zwintschöna -3.164.000 1.562.000 1.602.000"),
    "ve26_sum": ("HH2026_T1", 132, "Summe: 32.832.000 29.501.000 3.331.000"),
    "ve26_geraet": ("HH2026_T1", 131, "06.0060: 400.000 400.000"),
    "ve26_leuna": ("HH2026_T1", 131, "01.0132: Ausbau Nebengebäude bei Umwandlung in 2.500.000 2.500.000"),
    "ve26_gyla": ("HH2026_T1", 131, "01.0645: 14.000.000 12.500.000 1.500.000"),
    "ve26_foes": ("HH2026_T1", 131, "01.0263: 4.600.000 4.600.000"),
    "ve26_burg": ("HH2026_T1", 131, "01.0523: Planung/Sanierung Mauern Nord- 400.000 400.000"),
    "ve26_breit": ("HH2026_T1", 131, "13.0136: 7.000.000 7.000.000"),
    "ve26_k2139": ("HH2026_T1", 132, "02.0038: K 2139 - L 167 Dieskau OT Zwintschöna -3.164.000 1.562.000 1.602.000"),
    # 1. Nachtrag 2026: Beträge stehen spaltenweise getrennt von den Namen; Zuordnung über die Zeilenfolge S. 53/54
    "vent_53a": ("HH2026_NT1", 53, "400.000 400.000 0 400.000 400.000 0 1.400.000 825.000 575.000 1.400.000 825.000 575.000 "
                                   "3.000.000 1.700.000 1.300.000"),
    "vent_53b": ("HH2026_NT1", 53, "1.394.600 1.394.600 0 1.394.600 1.394.600 0 0 0 0 0 0 0 900.000 900.000 0 900.000 "
                                   "900.000 0 0 0 0 0 0 0"),
    "vent_54a": ("HH2026_NT1", 54, "400.000 400.000 0 400.000 400.000 0 7.000.000 7.000.000 0 0 7.000.000 7.000.000 0 0 "
                                   "390.000"),
    "vent_54b": ("HH2026_NT1", 54, "1.220.000 500.000 720.000 1.220.000 500.000 720.000 228.000 149.000 79.000 3.164.000 "
                                   "1.562.000 1.602.000 1.000.000 1.000.000 0 3.060.100 3.060.100 0"),
    "vent_sum": ("HH2026_NT1", 54, "7.452.100 5.771.100 1.681.000 23.706.700 19.280.700 4.426.000"),
}


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


class Quellen:
    """Seitentexte der Vorjahresdokumente: HH 2026 aus db/haushalt_2026.sqlite, übrige aus dem PDF (pdfplumber)."""

    def __init__(self):
        self._s, self._pdf = {}, {}
        self.c26 = sqlite3.connect(f"file:{DB26}?mode=ro", uri=True)

    def seite(self, dok, s):
        if (dok, s) not in self._s:
            if dok.startswith("HH2026"):
                r = self.c26.execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()
                t = r[0] if r else ""
            else:
                import pdfplumber
                if dok not in self._pdf:
                    self._pdf[dok] = pdfplumber.open(ROOT / PDF[dok])
                t = self._pdf[dok].pages[s - 1].extract_text() or ""
            self._s[(dok, s)] = norm(t)
        return self._s[(dok, s)]


def vorjahre(d, q, sv):
    """Liest die Belege der Vorjahrespläne, prüft sie wörtlich und rechnet die Vergleichswerte (TEUR)."""
    for k, (dok, s, txt) in TB_VJ.items():
        seite = d.seite(dok, s) if dok == DOK else q.seite(dok, s)
        ok = norm(txt) in seite
        pruefe(f"Textbeleg {k} ({dok} S. {s})", ok, txt[:70])
        if not ok:
            print("FEHLT Textbeleg:", k, dok, s, txt, file=sys.stderr)
    zeilen = {}
    for mn, dok, s, txt, art, sp in VJ:
        ok = norm(txt) in q.seite(dok, s)
        pruefe(f"Vorjahresbeleg {mn} {art} ({dok} S. {s})", ok, txt[:70])
        if not ok:
            print("FEHLT Vorjahresbeleg:", mn, dok, s, txt, file=sys.stderr)
        zahlen = [zahl(x) for x in re.findall(r"-?\d{1,3}(?:\.\d{3})*,\d(?!\d)", txt)]
        lay = SPALTEN[sp]
        werte = dict(zip(lay, zahlen[-len(lay):]))
        pruefe(f"Vorjahresbeleg {mn} {art} {dok}: Spaltenzahl", len(zahlen) >= len(lay), str(zahlen))
        zeilen.setdefault(mn, []).append(dict(dok=dok, s=s, art=art, w=werte))
    # Fehlende Maßnahmen: nicht auf den Anlagenseiten des Vorjahresplans
    for m in sv:
        mn = m["massnahme"]
        for dok, rng in ANL_SEITEN.items():
            if not any(z["dok"] == dok for z in zeilen.get(mn, [])):
                frei = all(mn not in q.seite(dok, s) for s in rng)
                pruefe(f"{mn} steht nicht in {dok} (Anlagen S. {rng.start}–{rng.stop - 1})", frei)
    return zeilen

PRUEF = []


def pruefe(name, ok, detail=""):
    PRUEF.append((name, bool(ok), detail))


def norm(t):
    t = t.replace("­", "")
    t = re.sub(r"-\n(?=[a-zäöüß])", "", t)
    t = t.replace("-\n", "-")
    t = t.replace("„", "„").replace("“", "“")
    t = re.sub("[\uf0b7\uf0e8\u2022\u27a2\u2794]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


class Daten:
    def __init__(self, con):
        self.c = con
        self._s = {}

    def seite(self, dok, s):
        if (dok, s) not in self._s:
            r = self.c.execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()
            self._s[(dok, s)] = norm(r[0]) if r else ""
        return self._s[(dok, s)]

    def f(self, z, j):
        return self.c.execute("select betrag_eur from wert where planjahr=? and planstand=? and ebene='gesamt' and "
                              "plan='Finanzplan' and zeile_nr=? and jahr=?", (PJ, PS, z, j)).fetchone()[0]

    def e(self, z, j):
        return self.c.execute("select betrag_eur from wert where planjahr=? and planstand=? and ebene='gesamt' and "
                              "plan='Ergebnisplan' and zeile_nr=? and jahr=?", (PJ, PS, z, j)).fetchone()[0]

    def anl(self, anlage, muster, jahr):
        r = self.c.execute("select w.betrag_eur from anlage_zeile z join wert w on w.anlage_zeile_id=z.zeile_id where "
                           "z.anlage=? and z.bezeichnung like ? and w.jahr=?", (anlage, muster, jahr)).fetchall()
        assert len(r) == 1, (anlage, muster, jahr, r)
        return r[0][0]

    def zeile_jahre(self, zeile_id):
        return {j: b for j, b in self.c.execute("select jahr, betrag_eur from wert where anlage_zeile_id=?", (zeile_id,))}


def textbelege(d):
    for k, (dok, s, txt) in TB.items():
        ok = norm(txt) in d.seite(dok, s)
        pruefe(f"Textbeleg {k} ({dok} S. {s})", ok, txt[:70])
        if not ok:
            print("FEHLT Textbeleg:", k, dok, s, txt, file=sys.stderr)


# ------------------------------------------------------------------ Sondervermögen-Maßnahmen aus Anlage 3
def sv_massnahmen(d):
    rows = d.c.execute(
        "select zeile_id, seite, produkt_nr, sachkonto, massnahme_nr from anlage_zeile where anlage='Anl3_Investitionen' "
        "and zeilentyp='Detail' and (bemerkung like '%ondervermögen%' or bezeichnung like '%Sondervermögen%')"
        " order by zeile_id").fetchall()
    res = []
    for zid, seite, prod, sk, mn in rows:
        key = (prod, mn)
        sv = d.zeile_jahre(zid)
        ausz = {j: 0.0 for j in JAHRE_FP}
        for (aid,) in d.c.execute("select zeile_id from anlage_zeile where anlage='Anl3_Investitionen' and "
                                  "zeilentyp='Detail' and produkt_nr=? and massnahme_nr=? and sachkonto in (%s)"
                                  % ",".join("?" * len(AUSZ_KONTEN)), (prod, mn, *AUSZ_KONTEN)):
            for j, b in d.zeile_jahre(aid).items():
                ausz[j] += b
        name, beginn, gesamt, beleg = MASSNAHMEN[key]
        res.append(dict(produkt=prod, massnahme=mn, name=name, seite=seite, sachkonto_sv=sk,
                        landesarm=(sk == "234100"), beginn=beginn, gesamt_teur=gesamt, beleg=beleg,
                        sv={j: sv.get(j, 0.0) for j in JAHRE_FP}, ausz=ausz))
    pruefe("Alle SV-Zeilen der Anlage 3 einer Maßnahme zugeordnet", len(res) == len(MASSNAHMEN), f"{len(res)} Zeilen")
    return res


def schreibe_csv(sv, vj):
    with open(OUT / "sv_massnahmen.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["produkt", "massnahme", "bezeichnung", "beginn_laut_plan", "gesamtkosten_teur_laut_plan",
                    "quelle_sv", *[f"auszahlung_{j}" for j in JAHRE_FP], *[f"sv_{j}" for j in JAHRE_FP],
                    "auszahlung_2026_2030", "sv_2026_2030", "sv_minus_auszahlung", "sv_anteil_gesamtkosten",
                    "dokument_id", "seite"])
        for m in sv:
            a, s = sum(m["ausz"].values()), sum(m["sv"].values())
            ant = (s / 1e3 / m["gesamt_teur"]) if m["gesamt_teur"] else ""
            w.writerow([m["produkt"], m["massnahme"], m["name"], m["beginn"], m["gesamt_teur"] or "",
                        "Landesarm Infra-SVG" if m["landesarm"] else "Sondervermögen Infrastruktur (234600)",
                        *[f"{m['ausz'][j]:.2f}" for j in JAHRE_FP], *[f"{m['sv'][j]:.2f}" for j in JAHRE_FP],
                        f"{a:.2f}", f"{s:.2f}", f"{s - a:.2f}", f"{ant:.4f}" if ant != "" else "", DOK, m["seite"]])
    # Vorjahresvergleich: je Maßnahme und Plan (2024, 2025, 2026, 1. Nachtrag 2026)
    with open(OUT / "vorjahresvergleich_modell.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["produkt", "massnahme", "bezeichnung", "sv_2026_2030_eur_hh2027", "planjahr_vergleich",
                    "planstand_vergleich", "dokument_id_vergleich", "seite_vergleich", "im_vorjahresplan_enthalten",
                    "auszahlungen_vorjahresplan_eur", "finanzierung_vorjahresplan", "eigenmittel_kredit_vorjahresplan_eur",
                    "foerdermittel_vorjahresplan_eur", "erhaltungsaufwand_vorjahresplan_eur", "bemerkung"])
        for m in sv:
            mn = m["massnahme"]
            for dok, (pj, ps) in PLAN.items():
                zs = [z for z in vj.get(mn, []) if z["dok"] == dok]
                inv = sum(v for z in zs if z["art"] == "Inv" for kk, v in z["w"].items() if isinstance(kk, int))
                erh = sum(v for z in zs if z["art"] == "Erh" for kk, v in z["w"].items() if isinstance(kk, int))
                fm = sum(v for z in zs if z["art"] == "SV" for kk, v in z["w"].items() if isinstance(kk, int))
                arten = sorted({z["art"] for z in zs if z["art"] in ("Inv", "Erh")})
                enth = ("nein" if not arten else "ja (" + ", ".join({"Inv": "Investition", "Erh": "Erhaltungsaufwand"}[a]
                                                                      for a in arten) + ")")
                if dok == "HH2026_NT1":
                    fin = f"Sondervermögen {fz(fm)} TEUR" if fm else "ohne Sondervermögen"
                elif mn == "01.0260":
                    fin = "eigene Mittel/Kredit; 50 % Sportstättenförderung (Sammelzeile 01.0260/360/460)"
                else:
                    fin = "eigene Mittel/Kredit (kein Fördermittelansatz)" if inv else ""
                if erh:
                    fin = (fin + "; " if fin else "") + "Erhaltungsaufwand im Ergebnishaushalt"
                bem = []
                for z in zs:
                    teile = [f"{kk}: {fz(v)}" for kk, v in z["w"].items() if v]
                    bem.append(f"{z['art']} S. {z['s']} ({', '.join(teile) or 'alle 0,0'})")
                w.writerow([m["produkt"], mn, m["name"], f"{sum(m['sv'].values()):.2f}", pj, ps, dok if zs else "",
                            ",".join(str(x) for x in sorted({z["s"] for z in zs})), enth,
                            f"{inv * 1e3:.2f}" if zs else "", fin,
                            f"{(inv - fm) * 1e3:.2f}" if inv else "", f"{fm * 1e3:.2f}" if fm else "",
                            f"{erh * 1e3:.2f}" if erh else "",
                            "; ".join(bem) + ("" if zs else "nicht in den Anlagen dieses Plans") + " (TEUR; hhr = "
                            "Haushaltsrest Vorjahr, re = Rechnungsergebnis Vorjahr, rs = Rückstellung 2025, alt = 2026 "
                            "vor Nachtrag; Nachtrag: eigenmittel negativ = Sondervermögen deckt auch Reste aus 2025)" * bool(zs)])


def vj_kennzahlen(sv, vj):
    """Kennzahlen des Vorjahresabgleichs in TEUR."""
    svm = {m["massnahme"]: m for m in sv}

    def summe(mn, dok, art):
        return sum(v for z in vj.get(mn, []) if z["dok"] == dok and z["art"] == art
                   for kk, v in z["w"].items() if isinstance(kk, int))

    def feld(mn, art, key):
        return sum(z["w"].get(key, 0.0) for z in vj.get(mn, []) if z["dok"] == "HH2026_NT1" and z["art"] == art)

    vor = ("HH2024_KF", "HH2025_T1", "HH2026_T1")
    frueher = [mn for mn in svm if any(z["dok"] in vor for z in vj.get(mn, []))]
    inv26 = [mn for mn in svm if summe(mn, "HH2026_T1", "Inv") > 0 and not svm[mn]["landesarm"]]
    hhr = {mn: feld(mn, "Inv", "hhr") for mn in ("01.0132", "01.0540", "01.0944")}
    re_ = {mn: feld(mn, "RE", "re") for mn in hhr}
    zelle, restzelle = {}, {}
    for mn in svm:
        zelle[mn] = {}
        for dok in vor:
            i, e = summe(mn, dok, "Inv"), summe(mn, dok, "Erh")
            da = any(z["dok"] == dok for z in vj.get(mn, []))
            teile = ([f"{fz(i)} I"] if i or any(z["dok"] == dok and z["art"] == "Inv" for z in vj.get(mn, [])) else []) \
                + ([f"{fz(e)} E"] if e else [])
            zelle[mn][dok] = " + ".join(teile) if da and teile else "–"
        r = feld(mn, "Inv", "hhr") + feld(mn, "RE", "re") + feld(mn, "Erh", "rs")
        restzelle[mn] = fz(r) if r else "–"
    nt_sv = {}
    for mn in svm:
        for z in vj.get(mn, []):
            if z["dok"] == "HH2026_NT1" and z["art"] == "SV":
                j = 2027 if mn == "03.0030" else 2026
                nt_sv[mn] = (j, z["w"][j])
    return dict(svm=svm, frueher=frueher, inv26=inv26, inv26_sum=sum(summe(mn, "HH2026_T1", "Inv") for mn in inv26),
                inv26_sv=sum(sum(svm[mn]["sv"].values()) for mn in inv26) / 1e3, hhr=hhr, re=re_,
                rest={mn: hhr[mn] + re_[mn] for mn in hhr}, zelle=zelle, restzelle=restzelle, nt_sv=nt_sv)


# ------------------------------------------------------------------ Bericht V1
def tbz(key):
    """Euro-Beträge (mit zwei Nachkommastellen) aus einem Textbeleg TB_VJ, in Reihenfolge."""
    return [zahl(x) for x in re.findall(r"-?\d{1,3}(?:\.\d{3})*,\d{2}(?!\d)", TB_VJ[key][2])]


def bericht_v1(d, sha):
    J = [2025, 2026, 2027, 2028, 2029, 2030]
    z25 = {j: d.f(25, j) for j in J}
    z26 = {j: d.f(26, j) for j in J}
    fmb = {j: d.f(30, j) for j in J}
    kred = {2027: 11745500.0, 2028: 16773700.0, 2029: 16787100.0, 2030: 648200.0}       # ANL3 S. 14
    tilg = {2026: 3230000.0, 2027: 3300000.0, 2028: 3750000.0, 2029: 4350000.0, 2030: 4140000.0}  # S. 37
    stand = {2025: 42108100.0}
    stand[2026] = 38878100.0                                                          # S. 36 (Plan 2026 + HER)
    for j in (2027, 2028, 2029, 2030):
        stand[j] = stand[j - 1] + kred.get(j, 0.0) - tilg[j]
    pruefe("Schuldenstand 2027 = 38.878,1 + 11.745,5 − 3.300,0 = 47.323,6 (S. 36)", round(stand[2027]) == 47323600)
    pruefe("Schuldenstand 2030 fortgeschrieben = 69.292,6 (S. 94)", round(stand[2030]) == 69292600, teur(stand[2030]))
    pruefe("Neuverschuldung 2025–2030 = 27.184,5 (S. 94)", round(stand[2030] - stand[2025]) == 27184500)
    pruefe("Verbindlichkeiten aus Investitionskrediten Beginn 2026 = Verschuldung Ist 2025 (S. 768/S. 36)",
           d.anl("Verbindlichkeiten", "%Investitionsförderungsmaßnahmen", 2026) == 42108092.0)
    pruefe("Verbindlichkeiten aus Investitionskrediten Beginn 2027 = Plan 2026 (S. 768/S. 36)",
           d.anl("Verbindlichkeiten", "%Investitionsförderungsmaßnahmen", 2027) == 38878092.0)
    vb = {}
    for name, muster in [("Investitionskredite", "%Investitionsförderungsmaßnahmen"),
                         ("Liquiditätskredite", "3. Verbindlichkeiten aus Liquiditätskrediten"),
                         ("kreditähnliche Vorgänge", "%wirtschaftlich gleichkommen"),
                         ("Lieferungen und Leistungen", "5. Verbindlichkeiten aus Lieferungen%"),
                         ("Transferleistungen", "6. Verbindlichkeiten aus Transferleistungen"),
                         ("Sonstige", "7. Sonstige Verbindlichkeiten"),
                         ("Summe", "Summe Verbindlichkeiten")]:
        vb[name] = (d.anl("Verbindlichkeiten", muster, 2026), d.anl("Verbindlichkeiten", muster, 2027))
    pruefe("Summe Verbindlichkeiten S. 768 rechnet (2026, 2027)",
           all(abs(sum(v[i] for k, v in vb.items() if k != "Summe") - vb["Summe"][i]) < 1 for i in (0, 1)))
    rl = {k: (d.anl("Ruecklagen", m, 2026), d.anl("Ruecklagen", m, 2027)) for k, m in
          [("eb", "1.1 Rücklage aus der Eröffnungsbilanz"), ("ord", "1.2 Rücklage aus Überschüssen des ordentlichen%"),
           ("inv", "1.2.1 Finanzierung von Investitionen%"), ("ao", "1.3 Rücklage aus Überschüssen des außerordentl%"),
           ("srl", "2.2 für andere Zwecke")]}
    ord92 = 36485600 + 26950200 - 5657400 - 38112300
    pruefe("Rücklagenrechnung S. 92 rechnet: 36.485,6 + 26.950,2 − 5.657,4 − 38.112,3 = 19.666,1", ord92 == 19666100)
    srl92 = 24638300 + 1746800 - 22788200 - 1428700
    pruefe("Sonderrücklage S. 92 rechnet: 24.638,3 + 1.746,8 − 22.788,2 − 1.428,7 = 2.168,2", srl92 == 2168200)
    pruefe("Sonderrücklage S. 769 = S. 92 (24.638,3 / 2.168,2)", rl["srl"] == (24638300.0, 2168200.0))
    pruefe("Jahresüberschuss 2025 (S. 22) = Zuführung Rücklage 26.950,2 + Sonderrücklage 1.746,8 (S. 92)",
           abs(28697083.35 - (26950200 + 1746800)) < 100, "Rundungsdifferenz < 0,1 TEUR")
    d_inv = rl["inv"][1] - rl["inv"][0]
    pruefe("Zuwachs Pos. 1.2.1 (S. 769) = 22.788,2 + 1.428,7 − 1.746,8 = 22.470,1",
           round(d_inv) == 22788200 + 1428700 - 1746800, teur(d_inv))
    diff_ord = rl["ord"][1] - ord92
    pruefe("Ordentliche Rücklage S. 769 − S. 92 = 4.933,9 TEUR (S. 769 laut Verwaltung fehlerhaft, P-24 geklärt)", round(diff_ord) == 4933900)
    sonst = {j: z25[j] - kred[j] for j in kred}
    # Jahresabschlüsse 2023/2024 (Bilanz Passiva; Spalten Vorjahr | Berichtsjahr)
    ja = {}
    for kz in ("rl", "ord", "srl", "jer", "kred", "vb", "liq", "finav"):
        a23, b23 = tbz(f"ja23_{kz}")
        a24, b24 = tbz(f"ja24_{kz}")
        pruefe(f"JA 2024 Vorjahresspalte = JA 2023 ({kz})", abs(a24 - b23) < 0.01, fz(b23, 2))
        ja[kz] = {2022: a23, 2023: b23, 2024: b24}
    ja["frei"] = {2022: ja["ord"][2022] - ja["finav"][2022], 2023: tbz("ja23_frei")[0], 2024: tbz("ja24_frei")[0]}
    for j in (2023, 2024):
        pruefe(f"Ordentliche Rücklage {j} = frei verfügbar + Gegenkonto Finanzierung Anlagevermögen (JA)",
               abs(ja["frei"][j] + ja["finav"][j] - ja["ord"][j]) < 0.01)
    pruefe("Freie ordentliche Rücklage 2022–2024 (JA) = Zeile „Rücklagen“ S. 22",
           [round(ja["frei"][j], 2) for j in (2022, 2023, 2024)] == [31619552.04, 32881367.80, 31230976.97])
    pruefe("Sonderrücklage 2022–2024 (JA) = S. 22", [round(ja["srl"][j], 2) for j in (2022, 2023, 2024)]
           == [14352279.38, 16039894.18, 12158909.48])
    pruefe("Jahresergebnis 2022–2024 (JA) = S. 22", [round(ja["jer"][j], 2) for j in (2022, 2023, 2024)]
           == [5438727.14, -1232562.31, 5481490.00])
    kr_auf = {2023: 4617800.0, 2024: 2000000.0}                       # JA2023 S. 25, JA2024 S. 27
    tilg_ist = {2023: 3727300.0, 2024: 3655800.0}                     # S. 36
    for j in (2023, 2024):
        pruefe(f"Investitionskredite Bilanz {j} = Vorjahr + Aufnahme − Tilgung (S. 36), Abweichung < 0,1 TEUR",
               abs(ja["kred"][j - 1] + kr_auf[j] - tilg_ist[j] - ja["kred"][j]) < 100)
    vs36 = {2022: 48624700.0, 2023: 48897400.0, 2024: 45241600.0}     # S. 36 „Ist + HER“
    her = {j: vs36[j] - ja["kred"][j] for j in vs36}
    pruefe("S. 36 minus Bilanz 2022 = Kreditaufnahme 2023 aus Ermächtigung 2022 (4.617,8 TEUR)", round(her[2022], -2) == 4617800)
    pruefe("S. 36 minus Bilanz 2023 = Aufnahmen 2024 und 2025 aus Ermächtigung 2023 (2 × 2.000,0 TEUR)",
           round(her[2023], -2) == 4000000)
    pruefe("S. 36 minus Bilanz 2024 = 2.000,0 TEUR (2025 aufgenommen, Ermächtigung 2023, S. 20)", round(her[2024], -2) == 2000000)
    pruefe("Finanzplan Zeile 25 2027 = 12.018,0 TEUR (S. 121)", z25[2027] == 12018000.0)

    L = []
    L.append("# V1 – Verbindlichkeiten, Rücklagen und Sonderrücklage 2025–2030\n")
    L.append(f"> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus "
             f"`db/haushalt.sqlite` (SHA-256 {sha[:12]}…). HH 2027, Planstand **Vorlage** (BV 062/2026, Kreistag "
             "09.12.2026). Ist-Werte 2022–2024 aus den Jahresabschlüssen 2023 und 2024.\n>\n> **Belege:** „S.“ = "
             "PDF-Seite in `HH2027_T1` (Teil I); andere Dokumente mit Kennung (`HH2027_ANL3` = Anlage 3 Abwägung "
             "Kreisumlage, `HH2027_VORLAGE` = Beschlussvorlage, `JA2023`/`JA2024` = Jahresabschluss 2023 bzw. 2024, "
             "BV 767/2025 und BV 916/2026, jeweils PDF-Seite). **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · "
             "**[KI]** = Einschätzung der KI, keine Feststellung.\n")
    L.append("## Kernaussage\n")
    L.append(f"Die Kreditschulden des Landkreises sinken bis Ende 2026 auf {mio(stand[2026])} Mio. EUR und steigen dann "
             f"nach Plan bis 2030 auf {mio(stand[2030])} Mio. EUR, also um {mio(stand[2030] - stand[2025])} Mio. EUR "
             f"gegenüber Ende 2025; der Höchststand liegt 2029 bei {mio(stand[2029])} Mio. EUR [R] (S. 36, S. 94). Zusätzlich rechnet der Plan ab 2028 mit Kassenkrediten, weil der "
             f"Finanzmittelbestand bis 2030 auf {mio(fmb[2030])} Mio. EUR fällt (S. 122). Beide Rücklagen sind Ende 2026 "
             "nahezu verbraucht: Die Sonderrücklage für Investitionen sinkt von 24,6 auf 2,2 Mio. EUR, weil sie die aus "
             "2025 übertragenen Investitionen bezahlt (S. 92). Für die ordentliche Rücklage zu Beginn 2027 gilt "
             f"{teur(ord92)} TEUR (S. 92); der Wert {teur(rl['ord'][1])} TEUR auf S. 769 ist nach Auskunft der "
             f"Verwaltung vom 07.12.2026 fehlerhaft und wird korrigiert. Die Jahresabschlüsse 2023 und 2024 "
             f"zeigen, woher der Kreis kommt: Die Investitionskredite lagen laut Bilanz Ende 2022 bis 2024 stabil bei "
             f"{mio(ja['kred'][2022])}, {mio(ja['kred'][2023])} und {mio(ja['kred'][2024])} Mio. EUR, die frei verfügbare "
             f"ordentliche Rücklage zwischen {mio(min(ja['frei'].values()))} und {mio(max(ja['frei'].values()))} Mio. EUR, Kassenkredite gab "
             "es nicht (`JA2023` S. 13, 24, `JA2024` S. 13, 26). Bis 2030 steigen die Schulden damit auf mehr als das "
             "Anderthalbfache des Standes von 2024, und die Rücklage, die 2022 bis 2025 bei rund 31 bis 36 Mio. EUR lag, "
             "ist 2026 weitgehend aufgebraucht [R].\n")

    L.append("## 1 Kreditschulden (Investitionskredite)\n")
    L.append("| TEUR | Ist 2021 | Ist 2022 | Ist 2023 | Ist 2024 | Ist 2025 | Plan 2026 | Plan 2027 | 2028 [R] | "
             "2029 [R] | 2030 |\n|---|" + "---:|" * 10)
    L.append("| Schuldenstand 31.12. | 47.771,2 | 48.624,7 | 48.897,4 | 45.241,6 | 42.108,1 | 38.878,1 | 47.323,6 | "
             f"{teur(stand[2028])} | {teur(stand[2029])} | {teur(stand[2030])} |")
    L.append(f"| darunter laut Bilanz (JA) | | {teur(ja['kred'][2022])} | {teur(ja['kred'][2023])} | "
             f"{teur(ja['kred'][2024])} | | | | | | |")
    L.append("| Kreditaufnahme | | | 4.617,8 | 2.000,0 | 2.000,0 | – | 11.745,5 | 16.773,7 | 16.787,1 | 648,2 |")
    L.append("| Tilgung | 3.795,0 | 3.764,3 | 3.727,3 | 3.655,8 | 3.133,5 | 3.230,0 | 3.300,0 | 3.750,0 | 4.350,0 | "
             "4.140,0 |\n")
    L.append("Belege: Stände 2021–2027, Tilgung bis 2027 und Euro je Einwohner S. 36; Tilgung 2028–2030 S. 37; "
             "Kreditaufnahme 2027–2030 `HH2027_ANL3` S. 14; Kredit 2025 S. 20; Kredit 2023 `JA2023` S. 25, 2024 `JA2024` "
             "S. 27; Bilanzstände `JA2023` S. 13, `JA2024` S. 13; Stand 2030 S. 94. 2028 und 2029 sind "
             "fortgeschrieben [R]; die Fortschreibung trifft den Stand 2030 auf S. 94 genau.\n")
    L.append("**Plan-Stände und Bilanz.** Die Ist-Werte auf S. 36 sind als „Ist + HER“ bezeichnet und liegen über der "
             f"Bilanz: 2022 um {teur(her[2022])}, 2023 um {teur(her[2023])} und 2024 um {teur(her[2024])} TEUR [R]. Die "
             "Differenzen entsprechen genau den Krediten, die am Jahresende ermächtigt, aber noch nicht aufgenommen "
             "waren: Ende 2022 die 4.617,8 TEUR, die 2023 aus der Ermächtigung 2022 aufgenommen wurden (`JA2023` S. 25); "
             "Ende 2023 zweimal 2.000,0 TEUR aus der Ermächtigung 2023, aufgenommen 2024 und 2025 (`JA2024` S. 27, "
             "S. 20); Ende 2024 die verbliebenen 2.000,0 TEUR [R]. Die Bilanz zeigt damit "
             "die tatsächlich aufgenommenen Kredite, S. 36 die ermächtigten. Die Bilanzstände lassen sich aus "
             "Vorjahresstand, Aufnahme und Tilgung (S. 36) auf weniger als 0,1 TEUR genau fortschreiben [R].\n")
    L.append(f"In den Ist-Jahren war der Investitionshaushalt klein: Der Saldo aus Investitionstätigkeit betrug 2023 "
             f"−8.660,1 TEUR und 2024 −7.909,4 TEUR; finanziert wurde er aus Krediten, Abschreibungen und Entnahmen aus "
             f"der Sonderrücklage (`JA2023` S. 25, `JA2024` S. 27). Für 2027 plant der Kreis einen Saldo von "
             f"{teur(d.f(19, 2027) - d.f(22, 2027))} TEUR (S. 121, Zeilen 19 und 22) [R], also fast doppelt so viel.\n")
    L.append("Je Einwohner steigt die Verschuldung von 216,24 EUR (Plan 2026) auf 265,06 EUR (Plan 2027) (S. 36). Die "
             "Zinsen für Kommunalkredite steigen von 670,0 TEUR (2026) auf 2.300,0 TEUR (2030) (S. 767, Konto 551701).\n")
    L.append("**Auffälligkeit Finanzplan Zeile 25 (S. 121).** Die Zeile „Einzahlungen aus der Aufnahme von Krediten "
             "… sonstige Einzahlungen aus Finanzierungstätigkeit“ enthält mehr als die Kreditaufnahme laut Vorbericht:\n")
    L.append("| TEUR | 2027 | 2028 | 2029 | 2030 |\n|---|---:|---:|---:|---:|")
    L.append("| Zeile 25 Finanzplan (S. 121) | " + " | ".join(teur(z25[j]) for j in kred) + " |")
    L.append("| Kreditaufnahme (`HH2027_ANL3` S. 14) | " + " | ".join(teur(kred[j]) for j in kred) + " |")
    L.append("| Differenz [R] | " + " | ".join(teur(sonst[j]) for j in kred) + " |\n")
    L.append(f"2027, 2028 und 2030 liegt die Differenz bei rund 0,2 bis 0,3 Mio. EUR (vermutlich Rückflüsse aus "
             f"Ausleihungen, vgl. Hinweis P zur Tilgung 2027). **2029 sind es {teur(sonst[2029])} TEUR**, die der "
             "Vorbericht nicht erklärt. Ob dahinter ein Kassenkredit, eine Umschuldung oder eine andere "
             "Finanzierungseinzahlung steht, ist offen (Frage an die Verwaltung).\n")

    L.append("## 2 Übersicht der Verbindlichkeiten (S. 768)\n")
    L.append("| EUR | Beginn 2026 | voraussichtlich Beginn 2027 |\n|---|---:|---:|")
    for k, (a, b) in vb.items():
        bold = "**" if k == "Summe" else ""
        L.append(f"| {bold}{k}{bold} | {bold}{fz(a, 0)}{bold} | {bold}{fz(b, 0)}{bold} |")
    L.append("\nBürgschaften, Gewährverträge und sonstige Vorbelastungen sind mit 0 ausgewiesen (S. 768). Die "
             "Investitionskredite entsprechen den Schuldenständen auf S. 36. Die Übersicht endet mit dem Stand zu "
             "Beginn 2027 und zeigt die Neuaufnahme 2027 noch nicht.\n")

    L.append("## 3 Ordentliche Rücklage zu Beginn 2027 – S. 92 gilt, S. 769 wird korrigiert\n")
    L.append("| TEUR | Vorbericht S. 92 | Rücklagenübersicht S. 769 |\n|---|---:|---:|")
    L.append(f"| Stand 31.12.2025 / Beginn 2026 | 36.485,6 | {teur(rl['ord'][0])} |")
    L.append("| + Zuführung Ergebnis 2025 | +26.950,2 | keine Herleitung |")
    L.append("| − Haushaltsreste Ergebnishaushalt 2025 | −5.657,4 | |")
    L.append("| − Ausgleich Ergebnisplan 2026 | −38.112,3 | |")
    L.append(f"| **voraussichtlich 31.12.2026 / Beginn 2027** | **{teur(ord92)}** | **{teur(rl['ord'][1])}** |")
    L.append(f"| Differenz [R] | | {teur(diff_ord, True)} |\n")
    L.append("**Geklärt (P-24).** Das Amt für Finanzwesen hat am 07.12.2026 auf eine Rückfrage der Fraktion bestätigt: "
             f"Planmäßig stehen zu Beginn 2027 {teur(ord92)} TEUR zur Verfügung (Herleitung S. 92). Der Wert "
             f"{teur(rl['ord'][1])} TEUR auf S. 769 enthielt eine Ergebnisverbesserung 2026 von 5,0 Mio. EUR, mit der "
             "im August 2026 gerechnet wurde; die Übersicht wurde nicht angepasst, eine Korrektur ist veranlasst. Nach der "
             "aktuellen Hochrechnung erwartet die Verwaltung für 2026 eine Ergebnisverbesserung von rund 10,0 Mio. EUR; "
             "dann wäre die Rücklage zu Beginn 2027 entsprechend höher (Mitteilung Amt für Finanzwesen vom 07.12.2026, "
             "nicht im Repo). Die Beschlussvorlage nennt 19,6 Mio. EUR „gemäß Jahresabschluss 2025“ (`HH2027_VORLAGE` "
             "S. 1); gemeint ist der Stand nach Ausgleich 2026.\n")
    L.append("### 3.1 Rücklagen in den Jahresabschlüssen 2022–2024\n")
    L.append("| TEUR | 31.12.2022 | 31.12.2023 | 31.12.2024 | 31.12.2025 |\n|---|---:|---:|---:|---:|")
    L.append("| Rücklage aus Überschüssen des ordentlichen Ergebnisses (Bilanz) | " +
             " | ".join(teur(ja["ord"][j]) for j in (2022, 2023, 2024)) + " | – |")
    L.append("| davon frei für den Haushaltsausgleich | " + " | ".join(teur(ja["frei"][j]) for j in (2022, 2023, 2024)) +
             " | 36.485,6 |")
    L.append("| davon Gegenkonto „Finanzierung von Anlagevermögen“ | " +
             " | ".join(teur(ja["finav"][j]) for j in (2022, 2023, 2024)) + " | – |")
    L.append("| Sonderrücklage für Investitionen | " + " | ".join(teur(ja["srl"][j]) for j in (2022, 2023, 2024)) +
             " | 24.638,3 |")
    L.append("| Jahresergebnis | " + " | ".join(teur(ja["jer"][j]) for j in (2022, 2023, 2024)) + " | 28.697,1 |\n")
    L.append("Belege: `JA2023` S. 13 und 24, `JA2024` S. 13 und 26; 2025 S. 22 und S. 92. Der freie Teil 2022 ist "
             "Bilanzwert minus Gegenkonto [R].\n")
    L.append("Die Bilanz weist eine sehr hohe ordentliche Rücklage aus (2024: 73,0 Mio. EUR). Mehr als die Hälfte davon "
             "ist aber nur das Gegenkonto zu verbrauchten Sonderrücklagen, also in Anlagevermögen gebunden. Für den "
             "Haushaltsausgleich standen 2024 „nur 31.230.976,97 EUR“ zur Verfügung (`JA2024` S. 26). Genau diese freien "
             "Beträge stehen im Plan 2027 als „Rücklagen“ (S. 22) [R]. Der freie Teil lag 2022 bis 2024 stabil bei "
             "31 bis 33 Mio. EUR, stieg mit dem Überschuss 2025 auf 36,5 Mio. EUR und fällt nach dem Defizit 2026 auf "
             "19,7 Mio. EUR (S. 92). Der Jahresüberschuss 2025 von 28,7 Mio. EUR teilt sich auf in 26.950,2 TEUR für die "
             "ordentliche Rücklage und 1.746,8 TEUR für die Sonderrücklage (S. 92) [R].\n")

    L.append("## 4 Sonderrücklage für Investitionen\n")
    L.append("| TEUR | Betrag |\n|---|---:|")
    L.append("| Stand 31.12.2025 | 24.638,3 |\n| + Zuführung Jahresergebnis 2025 | +1.746,8 |")
    L.append("| − Finanzierung Haushaltsermächtigungen netto aus 2025 | −22.788,2 |")
    L.append("| − Finanzierung Investitionen 2026 | −1.428,7 |\n| **= voraussichtlich 31.12.2026** | **2.168,2** |\n")
    L.append("Belege S. 92, gleich auf S. 769. Die 2.168,2 TEUR werden 2027 vollständig für Investitionen eingesetzt "
             "(S. 35, `HH2027_ANL3` S. 14); danach stehen „Mittel aus der Sonderrücklage für Investitionen … nicht mehr "
             "zur Verfügung“ (`HH2027_ANL3` S. 14). Der hohe Bestand Ende 2025 erklärt sich aus den hohen übertragenen "
             "Ermächtigungen (S. 25): 51.286,6 TEUR investive Ermächtigungen wurden nach 2026 übertragen (S. 20).\n")
    L.append(f"Verlauf: Die Sonderrücklage stand Ende 2022 bei {mio(ja['srl'][2022])}, 2023 bei {mio(ja['srl'][2023])} "
             f"und 2024 bei {mio(ja['srl'][2024])} Mio. EUR; entnommen wurden 2023 2.489,3 TEUR und 2024 4.298,8 TEUR "
             "für Investitionen (`JA2023` S. 25, `JA2024` S. 27). Ende 2025 waren es 24,6 Mio. EUR, Ende 2026 noch "
             "2,2 Mio. EUR (S. 92). Hinweis: Der Jahresabschluss 2023 nennt die Entnahme 2023 an zwei Stellen "
             "unterschiedlich, 2.489.289,58 EUR (S. 24) und 2.489.296,58 EUR (S. 25), Differenz 7,00 EUR.\n")
    L.append(f"Gegenbuchung: Die Position 1.2.1 „Finanzierung von Investitionen aus Sonderrücklage (Anlagevermögen)“ "
             f"wächst von {teur(rl['inv'][0])} auf {teur(rl['inv'][1])} TEUR, also um {teur(d_inv)} TEUR (S. 769). Das "
             "ist genau der Verbrauch der Sonderrücklage abzüglich der Zuführung 2025 [R]. Das Geld ist also in "
             "Anlagevermögen gebunden und nicht mehr verfügbar.\n")
    L.append("**Widerspruch in der Zweckbestimmung.** S. 769 versieht auch die Sonderrücklage von 2.168,2 TEUR mit der "
             "Fußnote „stehen zum Haushaltsausgleich zur Verfügung“. Der Vorbericht setzt denselben Betrag für die "
             "Investitionsfinanzierung 2027 ein (S. 35). Der Betrag kann nur einmal verwendet werden. Nach Einordnung von "
             "Thread R bildet die Kommune Sonderrücklagen „vorrangig zu § 23“ (§ 22 Satz 3 KomHVO), und § 23 nennt für den "
             "Ausgleich nur die Ergebnisrücklagen; die Fußnote ist damit nach dieser Lesart nicht gedeckt "
             "(`docs/06_RECHTSGRUNDLAGEN.md` Abschnitt 5.3). Für 2027 ändert das nichts, weil auch alle Rücklagen "
             "zusammen das Defizit nicht decken [R].\n")
    L.append("**Auffälligkeit 2026.** Die Finanzierungstabelle weist für 2026 „erwirtschaftete Abschreibung über die "
             "Tilgung hinaus“ von 3.303,9 TEUR aus (`HH2027_ANL3` S. 14), obwohl der Ergebnisplan 2026 einen "
             "Fehlbetrag von 38.112,3 TEUR hat (S. 120). [KI] Bei einem Fehlbetrag wird keine Abschreibung "
             "erwirtschaftet; die Mittel kommen faktisch aus dem Finanzmittelbestand.\n")

    L.append("## 5 Finanzmittelbestand und Kassenkredite\n")
    L.append("| TEUR | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |\n|---|---:|---:|---:|---:|---:|---:|")
    L.append("| Bestand Jahresende (S. 122) | " + " | ".join(teur(fmb[j]) for j in J) + " |\n")
    L.append("Ab 2028 ist der Bestand negativ. Der Höchstbetrag der Liquiditätskredite liegt 2027 bei 20,0 Mio. EUR "
             f"(`HH2027_VORLAGE` S. 2); 2030 fehlen nach Plan {mio(-fmb[2030])} Mio. EUR. Laut S. 35 sind ca. 80 % des "
             "Bestands Ende 2025 gebundene Mittel. Details: T9 A2 (Liquidität).\n")
    L.append(f"Zum Vergleich die Bilanz: Liquide Mittel Ende 2022 {teur(ja['liq'][2022])}, 2023 {teur(ja['liq'][2023])} "
             f"und 2024 {teur(ja['liq'][2024])} TEUR, Verbindlichkeiten aus Liquiditätskrediten jeweils 0 (`JA2023` "
             "S. 13 und 22, `JA2024` S. 13 und 25). [KI] Liquide Mittel der Bilanz und Finanzmittelbestand des Plans "
             "sind nicht deckungsgleich abgegrenzt; der Sprung auf 109,2 Mio. EUR Ende 2025 passt zu den hohen "
             "übertragenen Ermächtigungen (S. 20) und dem Überschuss 2025.\n")

    L.append("## 6 Faktencheck\n")
    L.append("| Aussage der Verwaltung | Zahlen im Plan | Bewertung |\n|---|---|---|")
    L.append("| „Der Bestand der Rücklage beträgt gemäß Jahresabschluss 2025 19,6 Mio. EUR.“ (`HH2027_VORLAGE` S. 1) | "
             "Laut Jahresabschluss 2025 (S. 22, S. 92) 36,5 Mio. EUR zum 31.12.2025; 19,7 Mio. EUR ist der "
             "voraussichtliche Stand Ende 2026 nach Ausgleich 2026 (S. 92); S. 769 nennt 24,6 Mio. EUR, laut Verwaltung "
             "fehlerhaft (07.12.2026). | Ungenau (Stichtag falsch bezeichnet); S. 769 wird korrigiert (P-19, P-24). |")
    L.append("| „Mittel aus der Sonderrücklage für Investitionen stehen nicht mehr zur Verfügung.“ (`HH2027_ANL3` S. 14) "
             "| Bestand Ende 2026 2.168,2 TEUR, 2027 vollständig eingesetzt (S. 35, S. 92). | Stimmt ab 2028. Fußnote "
             "S. 769 („zum Haushaltsausgleich“) widerspricht dem Einsatz für Investitionen. |")
    L.append(f"| „Neuverschuldung von 27.184,5 TEUR“ bis 2030 (S. 94) | Fortschreibung aus Kreditaufnahme "
             f"(`HH2027_ANL3` S. 14) und Tilgung (S. 37) ergibt {teur(stand[2030] - stand[2025])} TEUR [R]. | Stimmt. "
             "Kassenkredite kommen hinzu und sind darin nicht enthalten. |")
    L.append(f"| „Verschuldung Ist 2023: 48.897,4 TEUR“ (S. 36, „Ist + HER“) | Bilanz 31.12.2023: "
             f"{teur(ja['kred'][2023])} TEUR (`JA2023` S. 13). | Stimmt mit dem Zusatz „+ HER“ (ermächtigte, später "
             "aufgenommene Kredite); als Bilanzstand zu hoch. |")
    L.append("| „Die Liquidität war über das gesamte Haushaltsjahr gesichert“ (2025, S. 20) | Bestand Ende 2025 "
             "109.185,2 TEUR (S. 122), davon ca. 80 % gebunden (S. 35). | Stimmt für 2025. |")
    L.append("")
    L.append("## 7 Offene Fragen an die Verwaltung\n")
    L.append("1. Steht die Sonderrücklage von 2.168,2 TEUR für den Haushaltsausgleich (S. 769) oder für Investitionen "
             "2027 (S. 35) zur Verfügung?")
    L.append(f"2. Was enthält Zeile 25 des Finanzplans 2029 über die Kreditaufnahme hinaus ({teur(sonst[2029])} TEUR)?")
    L.append("3. Wie wird 2026 „erwirtschaftete Abschreibung“ von 3.303,9 TEUR bei einem Fehlbetrag von 38,1 Mio. EUR "
             "begründet?\n")
    atlas = {"id": "V1", "titel": "V1 – Verbindlichkeiten, Rücklagen und Sonderrücklage",
             "datei": "analysen/verbindlichkeiten_ruecklagen/V1_VERBINDLICHKEITEN_RUECKLAGEN.md",
             "kernaussage": L[L.index("## Kernaussage\n") + 1].strip()}
    return "\n".join(L), atlas, dict(stand=stand, fmb=fmb, kred=kred, kr_ist={**kr_auf, 2025: 2000000.0})


# ------------------------------------------------------------------ Bericht V2
def bericht_v2(d, sha, sv, v1, vj):
    tot = lambda key, flt=lambda m: True: {j: sum(m[key][j] for m in sv if flt(m)) for j in JAHRE_FP}
    bund = lambda m: not m["landesarm"]
    sv_j = tot("sv", bund)
    sv_sum = sum(sv_j.values())
    hb_sv = {j: sum(m["sv"][j] for m in sv if bund(m) and not m["produkt"].startswith("54")) for j in JAHRE_FP}
    tb_sv = {j: sum(m["sv"][j] for m in sv if m["produkt"].startswith("54")) for j in JAHRE_FP}
    pruefe("SV Hochbau 2027 (Bundesanteil) = 4.255,0 TEUR (S. 31)", round(hb_sv[2027]) == 4255000)
    pruefe("SV Tiefbau je Jahr = Summenzeile 234600 (S. 112)",
           all(round(tb_sv[j]) == round(d.anl("Anl3_Investitionen", "234600 Zuwend. v. Land - Sondervermögen%", j))
               for j in JAHRE_FP))
    pruefe("SV 2026–2030 aus Anlage 3 ≈ 32,8 Mio. EUR „verplant“ (S. 94), Abweichung < 0,1 Mio. EUR",
           abs(sv_sum - 32.8e6) < 0.1e6, mio(sv_sum))
    ein = {j: d.f(19, j) for j in [2025] + JAHRE_FP}
    ausz = {j: d.f(22, j) for j in [2025] + JAHRE_FP}
    avg = sum(ausz.values()) / len(ausz)
    pruefe("Durchschnitt Investitionsauszahlungen 2025–2030 = 24.884,7 TEUR (S. 93)", round(avg / 100) == 248847,
           teur(avg))
    zb = {2026: 11319600, 2027: 20510900, 2028: 23370900, 2029: 23384300, 2030: 7245400}   # ANL3 S. 14
    pruefe("Transferaufwendungen 2026 = 198,1 und 2030 = 216,5 Mio. EUR (S. 120)",
           round(d.e(13, 2026) / 1e5) == 1981 and round(d.e(13, 2030) / 1e5) == 2165)
    rest = 56752675 - sv_sum   # Budget laut Anlage zu § 7 Abs. 3 Infra-SVG; im Plan gerundet 56,7 Mio. EUR
    vor26 = [m for m in sv if m["beginn"] in ("2023", "2025", "vor 2026")]
    ueber = [m for m in sv if m in vor26 and sum(m["sv"].values()) - sum(m["ausz"].values()) > 1]
    ueber_sum = sum(sum(m["sv"].values()) - sum(m["ausz"].values()) for m in ueber)
    ww = next(m for m in sv if m["massnahme"] == "01.0540")
    ww_diff = sum(ww["sv"].values()) - sum(ww["ausz"].values())
    pruefe("Vor 2026 veranschlagte Kosten aus SV gedeckt (Leuna + Wettin) = 1.450,0 TEUR", round(ueber_sum) == 1450000)
    pruefe("Wallwitz: SV über Auszahlungen 2026–2030 = 372,0 TEUR, Auszahlung 2029 = 0", round(ww_diff) == 372000
           and ww["ausz"][2029] == 0)
    voll = [m for m in sv if m["gesamt_teur"] and abs(sum(m["sv"].values()) / 1e3 - m["gesamt_teur"]) < 0.05]
    tb26 = [m for m in sv if m["produkt"] == "54211" and m["massnahme"].startswith("02.")]
    tb26_a = sum(sum(m["ausz"].values()) for m in tb26)
    tb26_s = sum(sum(m["sv"].values()) for m in tb26)
    # Vorjahresabgleich (TEUR aus den Belegzeilen VJ)
    vz = vj_kennzahlen(sv, vj)
    svm, k = vz["svm"], vz
    for mn in ("01.0132", "01.0540", "01.0944"):
        m = svm[mn]
        pruefe(f"{mn}: SV minus Auszahlungen 2026–2030 (HH 2027) = HHR VJ + Rechnungsergebnis VJ (NT 2026)",
               abs((sum(m["sv"].values()) - sum(m["ausz"].values())) / 1e3 - k["rest"][mn]) < 0.05,
               f"{teur(sum(m['sv'].values()) - sum(m['ausz'].values()))} = {fz(k['hhr'][mn])} + {fz(k['re'][mn])}")
    for mn, (jahr, wert) in k["nt_sv"].items():
        pruefe(f"{mn}: Sondervermögen {jahr} im Nachtrag 2026 = HH 2027", abs(svm[mn]["sv"][jahr] / 1e3 - wert) < 0.05,
               fz(wert))

    L = []
    L.append("# V2 – Bundes-Sondervermögen Infrastruktur im Haushalt 2027\n")
    L.append(f"> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus "
             f"`db/haushalt.sqlite` (SHA-256 {sha[:12]}…). HH 2027, Planstand **Vorlage**. Vorjahresabgleich mit den "
             "Plänen 2024–2026 und dem 1. Nachtrag 2026 (Abschnitt 3.1 und 6, `out/vorjahresvergleich_modell.csv`).\n>\n"
             "> **Belege:** „S.“ = PDF-Seite in `HH2027_T1`; `HH2024_KF` = Haushalt 2024 Kurzfassung (BV 575/2023/1), "
             "`HH2025_T1` = Haushalt 2025 Teil I (BV 724/2024/1), `HH2026_T1` = Haushalt 2026 Teil I (BV 871/2025), "
             "`HH2026_NT1` = 1. Nachtrag 2026 (BV 973/2026), jeweils PDF-Seite.\n>\n"
             "> **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[These]** = "
             "These von Christian (Bewertung, keine Feststellung) · **[KI]** = Einschätzung der KI.\n")
    L.append("## Kernaussage\n")
    L.append(f"Der Landkreis erhält 56,7 Mio. EUR aus dem Infrastruktur-Sondervermögen des Bundes; im "
             f"Investitionsprogramm 2026–2030 sind davon {mio(sv_sum)} Mio. EUR eingeplant, {mio(rest)} Mio. EUR sind noch frei [R] "
             f"(S. 94, Anlage 3 S. 106–112). Insgesamt erhalten {len(sv)} Maßnahmen Mittel aus dem Sondervermögen: "
             f"{sum(1 for m in sv if bund(m))} aus dem Bundesanteil des Kreises, eine (Hallenbeleuchtung Landsberg, "
             f"{teur(sum(sum(m['sv'].values()) for m in sv if not bund(m)))} TEUR) aus dem Landesarm (S. 109). Der Abgleich mit den Haushalten "
             f"2024 bis 2026 bestätigt den ersten Teil von Christians These weitgehend: {len(k['frueher'])} der "
             f"{len(sv)} Maßnahmen standen schon in früheren Plänen. {len(k['inv26'])} davon waren im Haushalt 2026 "
             f"für 2025 bis 2029 als Investitionen ohne Bundesmittel mit zusammen {fz(k['inv26_sum'])} TEUR veranschlagt, also aus "
             f"eigenen Mitteln oder Krediten [R]; jetzt trägt das Sondervermögen dort {fz(k['inv26_sv'])} TEUR. Die "
             f"Straßenmaßnahmen standen vorher überwiegend als kleinere Erhaltungsansätze im Ergebnishaushalt. Bei "
             f"Leuna, Wallwitz und Wettin decken die Bundesmittel zusätzlich Haushaltsreste und Zahlungen aus 2025 von "
             f"zusammen {fz(sum(k['rest'].values()))} TEUR [R]. Mit dem Nachtrag 2026, der das Sondervermögen "
             "einführte, sank die Kreditaufnahme 2026 um 9,6 Mio. EUR (S. 22). Dass dadurch Sozialausgaben finanziert "
             "werden, steht in keinem Dokument; der Weg dahin läuft über die gemeinsame Kasse und ist nur mittelbar "
             "zu zeigen.\n")

    L.append("## 1 Was der Plan zum Sondervermögen sagt\n")
    L.append("- Der Landkreis erhält 56,7 Mio. EUR, die kreisangehörigen Gemeinden zusammen 71,2 Mio. EUR "
             "(`HH2027_ANL3` S. 20).")
    L.append("- „Von den Mitteln … in Höhe von 56,7 Mio. EUR sind bereits 32,8 Mio. EUR mittelfristig verplant.“ (S. 94)")
    L.append("- „Obwohl der Landkreis aus dem Infrastruktursondervermögen des Bundes 56,7 Mio. EUR zur Finanzierung "
             "wichtiger Investitionen erhält, wird die Neuverschuldung steigen.“ (`HH2027_ANL3` S. 14)")
    L.append("- Die Verwaltung nennt das Sondervermögen „eine finanzielle Entlastung der Kommunen“ "
             "(`HH2027_ANL3` S. 20).")
    L.append("- Im Haushalt laufen die Mittel als „Zuweisungen vom Land“ auf Konto 234600; eine Maßnahme nutzt den "
             "Landesarm nach § 3 Abs. 3 Infra-SVG (Konto 234100, S. 109).\n")
    L.append("| TEUR | 2026 | 2027 | 2028 | 2029 | 2030 | Summe |\n|---|---:|---:|---:|---:|---:|---:|")
    L.append("| Sondervermögen Hochbau | " + " | ".join(teur(hb_sv[j]) for j in JAHRE_FP) +
             f" | {teur(sum(hb_sv.values()))} |")
    L.append("| Sondervermögen Tiefbau | " + " | ".join(teur(tb_sv[j]) for j in JAHRE_FP) +
             f" | {teur(sum(tb_sv.values()))} |")
    L.append(f"| **Sondervermögen gesamt** [R] | " + " | ".join(teur(sv_j[j]) for j in JAHRE_FP) +
             f" | **{teur(sv_sum)}** |")
    L.append("| Investitionseinzahlungen gesamt (S. 121, Z. 19) | " + " | ".join(teur(ein[j]) for j in JAHRE_FP) +
             f" | {teur(sum(ein[j] for j in JAHRE_FP))} |")
    L.append("| Investitionsauszahlungen gesamt (S. 121, Z. 22) | " + " | ".join(teur(ausz[j]) for j in JAHRE_FP) +
             f" | {teur(sum(ausz[j] for j in JAHRE_FP))} |")
    L.append("| Eigener Finanzierungsbedarf (`HH2027_ANL3` S. 14) | " + " | ".join(teur(zb[j]) for j in JAHRE_FP) +
             f" | {teur(sum(zb.values()))} |\n")
    L.append(f"Die Summe aus Anlage 3 ({teur(sv_sum)} TEUR) passt zu den „32,8 Mio. EUR“ auf S. 94 "
             "(Rundung). Der Landesarm für Landsberg (7,7 TEUR) ist nicht mitgezählt.\n")

    L.append("## 2 Die Maßnahmen\n")
    L.append("| Maßnahme | Laufzeit ab (laut Plan) | Gesamtkosten | Auszahlungen 2026–30 | Sondervermögen 2026–30 | "
             "SV minus Auszahlungen | Beleg |\n|---|---|---:|---:|---:|---:|---|")
    for m in sv:
        a, s = sum(m["ausz"].values()), sum(m["sv"].values())
        g = fz(m["gesamt_teur"]) if m["gesamt_teur"] else "–"
        L.append(f"| {m['name']} | {m['beginn']} | {g} | {teur(a)} | {teur(s)} | {teur(s - a, True)} | "
                 f"S. {m['seite']}{', ' + str(TB[m['beleg']][1]) if m['beleg'] not in (None, 'm_kt917') and TB[m['beleg']][1] != m['seite'] else ''} |")
    L.append("\nTEUR. Laufzeitbeginn (nicht rechtlicher Maßnahmebeginn, siehe Abschnitt 5) und Gesamtkosten aus dem Vorbericht (S. 31–34) bzw. der Maßnahmenbeschreibung in Anlage 3; "
             "Auszahlungen und Sondervermögen aus Anlage 3. Volle Liste: `out/sv_massnahmen.csv`.\n")

    L.append("## 3 Prüfung der These\n")
    L.append("**[These]** Vorhaben, die schon in Vorjahren geplant waren, laufen jetzt als „neue“ Investitionen über "
             "das Sondervermögen. Das ist faktisch eine Sanierung des Kreishaushalts: Eigenmittel werden frei, und mit "
             "Bundesschulden werden mehr Sozialausgaben zu Lasten eigener Investitionen finanziert.\n")
    L.append("Die These hat drei Teile. Grundlage sind der Plan 2027 und die Pläne 2024 bis 2026 einschließlich "
             "des 1. Nachtrags 2026:\n")
    L.append(f"### 3.1 Früher geplante Vorhaben im Sondervermögen – **belegt für {len(k['frueher'])} von "
             f"{len(sv)} Maßnahmen**\n")
    L.append("Wo die Maßnahmen in den Plänen standen (TEUR, Summe der Planjahre im jeweiligen Plan; I = "
             "Investition ohne Bundesmittel, E = Erhaltungsaufwand im Ergebnishaushalt):\n")
    L.append("| Maßnahme | Plan 2024 (2023–27) | Plan 2025 (2024–28) | Plan 2026 (2025–29) | Nachtrag 2026: Reste "
             "2025 | Sondervermögen 2026–30 (HH 2027) |\n|---|---:|---:|---:|---:|---:|")
    for m in sv:
        mn = m["massnahme"]
        zellen = [k["zelle"][mn][dok] for dok in ("HH2024_KF", "HH2025_T1", "HH2026_T1")]
        L.append(f"| {m['name']} | " + " | ".join(zellen) + f" | {k['restzelle'][mn]} | {teur(sum(m['sv'].values()))} |")
    L.append("\nBelege: `out/vorjahresvergleich_modell.csv` (Dokument und Seite je Zeile). Reste 2025 = Haushaltsrest "
             "(HHR VJ) plus Rechnungsergebnis Vorjahr bzw. Rückstellung 2025 laut Nachtrag (`HH2026_NT1` S. 35–45).\n")
    L.append("Fakten:")
    L.append(f"- **{len(k['frueher'])} von {len(sv)} Maßnahmen** standen schon in einem der Pläne 2024 bis 2026. Nur "
             "K 2065 Möhstinsdorf taucht in keinem davon auf; der Nachtrag 2026 nennt aber auch dort Reste aus 2025 "
             "(Rückstellung 9,7 TEUR, Haushaltsrest 20,4 TEUR, `HH2026_NT1` S. 35, 43).")
    L.append(f"- **Gleiche Kosten, neue Finanzierung:** Das FTZ-Funktionsgebäude stand im Plan 2025 mit 2.250,0 TEUR "
             "Planung 2027 und „2028/29 - Neubau Funktionsgebäude - 5.200,0 T€“, zusammen 7.450,0 TEUR, im Plan 2026 mit "
             "7.450,0 TEUR für 2027 bis 2029 (`HH2025_T1` S. 108, `HH2026_T1` S. 114), Leuna mit 8.000,0 TEUR "
             "(500,0 + 5.000,0 + 2.500,0; `HH2025_T1` S. 108, `HH2026_T1` S. 115) und der Kunsttrakt Wettin seit dem Plan "
             "2024 mit 1.200,0 TEUR (`HH2024_KF` S. 102). Fördermittel waren dort nicht veranschlagt; für Leuna stand "
             "nur der Hinweis „Finanzierung im Rahmen eines Förderprogramms geplant“. Heute zahlt das Sondervermögen "
             "jeweils genau diese Summe (Abschnitt 2).")
    L.append("- **Teurer geworden:** Die Kfz-Halle im FTZ (3. Bauabschnitt) stand 2024 mit 1.600,0 TEUR im Plan "
             "(`HH2024_KF` S. 102), 2025 und 2026 mit 2.050,0 TEUR, seit dem Nachtrag mit 6.000,0 TEUR (`HH2026_NT1` "
             "S. 38). Die Sporthalle Wallwitz stieg von 2.200,0 TEUR (Plan 2024, Auszahlungen ab 2024) über 4.200,0 TEUR "
             "(Plan 2025) auf 5.500,0 TEUR (`HH2026_NT1` S. 39).")
    L.append("- **Verschoben:** Die Luppe-Brücke war für 2025 veranschlagt (Plan 2024: 865,0 TEUR mit "
             "Verpflichtungsermächtigung, Pläne 2025 und 2026: 1.280,0 TEUR) und steht jetzt mit denselben 1.280,0 TEUR "
             "für 2027 im Plan, voll aus dem Sondervermögen (`HH2026_NT1` S. 45). Leuna wanderte von 2025/2026 nach "
             "2027 bis 2029.")
    L.append(f"- **Reste aus 2025 werden mitfinanziert:** Die Spalte „SV minus Auszahlungen“ aus Abschnitt 2 erklärt "
             f"sich vollständig aus dem Nachtrag 2026: Leuna 500,0 TEUR = Haushaltsrest 500,0 TEUR; Wallwitz "
             f"372,0 TEUR = Haushaltsrest 312,0 + Rechnungsergebnis 2025 60,0 TEUR; Wettin 950,0 TEUR = Haushaltsrest "
             f"919,1 + Rechnungsergebnis 30,9 TEUR (`HH2026_NT1` S. 39) [R]. Die Bundesmittel decken also auch Geld, das "
             f"2025 schon ermächtigt oder ausgegeben war, zusammen {fz(sum(k['rest'].values()))} TEUR.")
    L.append("- **Straßenbau:** K 2272 Gatterstädt stand im Plan 2026 schon als Investition mit 553,0 TEUR; der "
             "Nachtrag erhöhte auf 1.000,0 TEUR und deckt genau 553,0 TEUR aus dem Sondervermögen, der eigene Anteil "
             "sank von 553,0 auf 447,0 TEUR (`HH2026_T1` S. 120, `HH2026_NT1` S. 45). K 2064 Kütten (150,0), K 2110 "
             "Domnitz (167,0), K 2149 Etzdorf (920,0) und K 2150 Holleben (550,0 TEUR) standen vorher als "
             "Erhaltungsaufwand im Ergebnishaushalt (`HH2025_T1` S. 105–106, `HH2026_T1` S. 110–111). Als Investitionen "
             f"mit 800,0 bis 1.645,3 TEUR sind sie neu und deutlich größer. Alle sechs Straßenmaßnahmen 2026 zusammen "
             f"(einschließlich K 2065 und K 2272) trägt das Sondervermögen zu {fz(100 * tb26_s / tb26_a, 0)} % "
             f"({teur(tb26_s)} von {teur(tb26_a)} TEUR) [R].")
    L.append("\nGegenbefund:")
    L.append("- Kein Vorhaben ist nur umetikettiert: Bei Kfz-Halle, Wallwitz und den Straßen ist der Umfang gewachsen, "
             "die Bundesmittel bezahlen also auch Neues.")
    L.append("- Die Hallenbeleuchtung Landsberg läuft seit dem Plan 2024 und war schon zur Hälfte gefördert "
             "(Sportstättenförderung 50 %, `HH2025_T1` S. 112); der Landesarm ersetzt hier eine frühere Landesförderung.")
    L.append("\nAuffälligkeit:")
    L.append("- **Erhaltung und Investition nebeneinander:** Für K 2110 Domnitz (167,0 TEUR) und K 2150 Holleben "
             "(550,0 TEUR) bleibt der Erhaltungsansatz 2026 im Nachtrag stehen, obwohl dieselbe Straße zusätzlich als "
             "Investition mit 1.000,0 bzw. 1.645,3 TEUR veranschlagt ist (`HH2026_NT1` S. 35–36, 43–44). Ob es sich um "
             "verschiedene Abschnitte handelt, sagt der Plan nicht (Frage an die Verwaltung).")
    L.append("- **Laufzeit Wallwitz:** Der Vorbericht 2027 nennt „gesamt 2026–2029“ (S. 31). Tatsächlich standen "
             "Auszahlungen ab 2024 im Plan (`HH2024_KF` S. 102, Verpflichtungsermächtigung 1.800,0 TEUR), 2025 wurden "
             "60,0 TEUR ausgegeben (`HH2026_NT1` S. 39).\n")

    L.append("### 3.2 Entlastung des Kreishaushalts – **im Finanzhaushalt belegt**\n")
    L.append("Fakten:")
    L.append("- Mit dem Nachtrag 2026 wurden die Bauinvestitionen (Budget 99-4) um 10.905,3 TEUR entlastet, die "
             "Kreditaufnahme um 9.622,0 TEUR und die Verpflichtungsermächtigungen um 9.125,3 TEUR gesenkt (S. 22), "
             "obwohl gleichzeitig neue Straßenbaumaßnahmen dazukamen (S. 21). 2026 ist nach dem Nachtrag kein "
             "Kommunalkredit mehr eingeplant (`HH2027_ANL3` S. 14).")
    L.append(f"- Für {len(k['inv26'])} Vorhaben, die der Haushalt 2026 mit {fz(k['inv26_sum'])} TEUR ohne "
             f"Bundesmittel veranschlagt hatte, stehen jetzt {fz(k['inv26_sv'])} TEUR Sondervermögen im Plan [R] "
             "(Abschnitt 3.1). Im Nachtrag 2026 fielen dadurch 2026 allein bei Kfz-Halle, Leuna, Wettin und "
             "Gatterstädt eigene Ansätze weg oder wurden durch Bundesmittel ersetzt (`HH2026_NT1` S. 22–23, 38–39, 45).")
    L.append(f"- Ein Teil der Bundesmittel deckt Ausgaben, die 2025 schon ermächtigt oder bezahlt waren (Leuna, "
             f"Wallwitz, Wettin, zusammen {fz(sum(k['rest'].values()))} TEUR [R]). Dieses Geld fließt in die Kasse "
             "zurück bzw. bleibt dort.")
    L.append("- Trotzdem bleibt ein eigener Finanzierungsbedarf von 20,5 Mio. EUR 2027 und 23,4 Mio. EUR 2028 und 2029, "
             "der überwiegend über Kredite gedeckt wird (`HH2027_ANL3` S. 14). Die Kreditschulden steigen bis 2030 um "
             "27,2 Mio. EUR (S. 94, V1).")
    L.append("\n[KI] Das Sondervermögen entlastet den Kreis vor allem bei den Krediten und der Kasse. Den Fehlbetrag "
             "im Ergebnishaushalt (35,0 Mio. EUR 2027) deckt es nicht: Investitionszuweisungen gehen in Sonderposten "
             "und werden über die Nutzungsdauer aufgelöst, sie verbessern das Jahresergebnis nur in Höhe der "
             "Abschreibung der geförderten Anlagen.\n")

    L.append("### 3.3 Mehr Sozialausgaben zu Lasten eigener Investitionen – **nicht direkt belegt, mittelbar plausibel**\n")
    L.append("Fakten:")
    L.append("- Kein Dokument der BV 062/2026 verknüpft das Sondervermögen mit Sozialausgaben (Volltextsuche).")
    L.append(f"- Die Investitionsauszahlungen fallen nach dem Höhepunkt 2028 ({mio(ausz[2028])} Mio. EUR) auf "
             f"{mio(ausz[2030])} Mio. EUR im Jahr 2030 (S. 121). Für 2030 ist kein Sondervermögen eingeplant; "
             f"{mio(rest)} Mio. EUR sind noch nicht verplant [R]. Der Durchschnitt 2025–2030 sinkt laut Vorbericht von "
             "33.464,3 auf 24.884,7 TEUR (S. 93).")
    L.append("- Die Verwaltung schreibt selbst, dass „teils wichtige Investitionen verschoben werden“ müssen "
             "(`HH2027_ANL3` S. 20).")
    L.append("- Derselbe Nachtrag 2026 schob eigenfinanzierte Vorhaben nach hinten: Das Rechenzentrum im FTZ "
             "(Plan 2026: 3.350,0 TEUR in 2026) entfiel 2026 und steht jetzt mit 2.100,0 TEUR für 2027 im Plan; der "
             "Ersatzneubau der Förderschule GE sank 2026 von 2.400,0 auf 100,0 TEUR und folgt ab 2027 "
             "(`HH2026_T1` S. 114, `HH2026_NT1` S. 22, S. 106 und 108).")
    L.append("- Transferaufwendungen steigen von 198,1 Mio. EUR (2026) auf 216,5 Mio. EUR (2030) (S. 120).")
    L.append("- Die Rücklagenübersicht erklärt auch die Sonderrücklage für Investitionen als „zum Haushaltsausgleich "
             "zur Verfügung“ stehend (S. 769, V1 Abschnitt 4).")
    L.append("\n[KI] Rechtlich dürfen Investitionskredite und Investitionszuweisungen nicht für laufende Ausgaben "
             "eingesetzt werden (§ 108 Abs. 1 KVG LSA, `docs/06` Abschnitt 5.4, hier Abschnitt 5); auch die Sonderrücklage "
             "steht nach `docs/06` Abschnitt 5.3 nicht für den Haushaltsausgleich zur Verfügung. Der Kreis hat aber nur eine Kasse: Jeder Euro Bundesmittel, der eigene "
             "Mittel oder Kredite ersetzt, lässt den Finanzmittelbestand später ins Minus laufen und verschiebt den "
             "Zeitpunkt der Kassenkredite, aus denen dann auch die laufenden Fehlbeträge bezahlt werden. In diesem "
             "Sinn ist die These plausibel. Dass gezielt eigene Investitionen zugunsten von Sozialausgaben gestrichen "
             "werden, lässt sich aus den Plänen nicht belegen; die Verschiebungen im Nachtrag 2026 nennen keinen solchen Grund. Der Rückgang der Investitionen ab 2029 ist "
             "dokumentiert, die Ursache nennt der Plan mit der Finanzlage allgemein.\n")

    L.append("### 3.4 Ergebnis\n")
    L.append("| Teil der These | Stand | Belege |\n|---|---|---|")
    L.append(f"| Früher geplante Vorhaben laufen über das Sondervermögen | weitgehend belegt: {len(k['frueher'])} "
             f"von {len(sv)} Maßnahmen in früheren Plänen, {len(k['inv26'])} davon als eigenfinanzierte Investition "
             f"({fz(k['inv26_sum'])} TEUR im Plan 2026); Umfang teils gewachsen, Straßen vorher nur Erhaltung | "
             "Abschnitt 3.1, `HH2024_KF`, `HH2025_T1`, `HH2026_T1`, `HH2026_NT1` |")
    L.append("| Eigenmittel werden frei, Haushalt wird entlastet | belegt für Kredite und Kasse; nicht für den "
             "Ergebnishaushalt | S. 22, 107, `HH2027_ANL3` S. 14 |")
    L.append("| Mehr Sozialausgaben zu Lasten eigener Investitionen über Bundesschulden | nicht direkt belegt; "
             "über die gemeinsame Kasse mittelbar plausibel | S. 120–122, 769, `HH2027_ANL3` S. 20 |")
    L.append("| Eigene Investitionen werden verschoben | belegt für Rechenzentrum FTZ und Förderschule GE im "
             "Nachtrag 2026; ein Bezug zu Sozialausgaben steht nicht im Plan | `HH2026_NT1` S. 22 |\n")

    L.append("## 4 Faktencheck\n")
    L.append("| Aussage der Verwaltung | Zahlen im Plan | Bewertung |\n|---|---|---|")
    L.append("| Sondervermögen ist „eine finanzielle Entlastung der Kommunen“ (`HH2027_ANL3` S. 20) | Kreditaufnahme "
             "2026 um 9,6 Mio. EUR gesenkt (S. 22); 32,9 Mio. EUR bis 2029 eingeplant [R]. | Stimmt für Kredite "
             "und Kasse; der Fehlbetrag im Ergebnishaushalt bleibt. |")
    L.append("| „32,8 Mio. EUR mittelfristig verplant“ (S. 94) | Anlage 3: " + teur(sv_sum) + " TEUR [R]. | Stimmt "
             "(Rundung). |")
    L.append("| „wird die Neuverschuldung steigen“ trotz Sondervermögen (`HH2027_ANL3` S. 14) | Neuverschuldung "
             "27,2 Mio. EUR bis 2030 (S. 94). | Stimmt. |")
    L.append("| Hochbau 2027: „davon 4.255,0 TEUR aus dem Sondervermögen“ (S. 31) | Anlage 3: " + teur(hb_sv[2027]) +
             " TEUR [R]. | Stimmt. |")
    L.append("| Maßnahmen werden als Investitionen 2027 dargestellt (S. 31–34) | 12 von 13 Maßnahmen standen in den "
             "Plänen 2024–2026, Funktionsgebäude, Leuna und Wettin mit denselben Kosten (Abschnitt 3.1). | Darstellung "
             "als neue Vorhaben trifft nicht zu; der Vorbericht nennt frühere Laufzeiten nur teilweise. |")
    L.append("| „bisher nicht veranschlagte Auszahlungen … im Bereich Straßenbau“ (Nachtrag 2026, S. 21) | K 2272 "
             "Gatterstädt war mit 553,0 TEUR veranschlagt (`HH2026_T1` S. 120); vier weitere Straßen standen als "
             "Erhaltungsaufwand im Plan. | Für die Investitionen überwiegend richtig, für Gatterstädt nicht. |")
    L.append("| SekS Wallwitz „gesamt 2026–2029“ (S. 31) | Plan 2024: 400,0 TEUR in 2024 und 1.800,0 TEUR in 2025; "
             "Ausgabe 2025 60,0 TEUR (`HH2024_KF` S. 102, `HH2026_NT1` S. 39). | Ungenau, das Vorhaben läuft seit "
             "2024. |\n")

    L.append("## 5 Rechtliche Einordnung\n")
    L.append("Einordnung durch Thread R (03.12.2026), Fundstellen und Wortlaut in `docs/06_RECHTSGRUNDLAGEN.md` "
             "Abschnitt 5.3 (Rücklagen) und 5.4 (Sondervermögen), Wortlaut in `docs/recht/WORTLAUT_AUSZUEGE.md`:\n")
    L.append("- **Stichtag:** Förderfähig sind Maßnahmen, „sofern sie nicht vor dem 1. Januar 2025 begonnen wurden“ "
             "(§ 4 Abs. 1 LuKIFG). Früher begonnene Vorhaben nur als selbständiger Abschnitt. Für Maßnahmen mit Beginn "
             "vor dem 01.01.2026 verlangt § 9 Abs. 1 Satz 2 Infra-SVG eine nachgeholte Anzeige.")
    L.append("- **Zusätzlichkeit:** Für Kommunen gibt es keine Zusätzlichkeitsklausel und kein Verbot, bereits geplante "
             "Vorhaben umzufinanzieren. Art. 143h Abs. 1 Satz 2 GG misst Zusätzlichkeit nur am Bundeshaushalt.")
    L.append("- **Förderquote:** Das Pauschalbudget (Saalekreis laut Anlage zum Infra-SVG 56.752.675 EUR, im Plan "
             "56,7 Mio. EUR) wird ohne Eigenanteil erstattet, also bis 100 % (§ 7 Abs. 4 Infra-SVG); beim Landesarm ist "
             "Vollfinanzierung zulässig (§ 6).")
    L.append("- **Erstattung bereits bezahlter Ausgaben:** nach § 11 Abs. 1 Infra-SVG („bereits fällig“) wahrscheinlich, "
             "aber nicht sicher; die Verwaltungsvereinbarung ist nicht geprüft.")
    L.append("- **Kredite:** nur für Investitionen, Investitionsförderung und Umschuldung (§ 108 Abs. 1 KVG LSA) und "
             "nachrangig, wenn eine andere Finanzierung möglich ist (§ 99 Abs. 5). Sondervermögen senkt den Kreditbedarf, "
             "finanziert aber nichts Konsumtives; der Ergebnishaushalt wird nur mittelbar entlastet (frei bleibende "
             "Eigenmittel, Zinsen).\n")
    L.append("**Laufzeit laut Plan ist nicht Maßnahmebeginn.** Die Laufzeiten in diesem Bericht („gesamt 2023–2027“ "
             "usw., S. 31–34) geben an, ab wann der Plan Kosten führt. Maßgeblich nach § 4 Abs. 1 LuKIFG ist der "
             "rechtliche Maßnahmebeginn (in der Regel Vergabe oder Baubeginn); den nennt der Plan für kein Vorhaben. Eine "
             "Laufzeit ab 2023 ist deshalb ein Hinweis auf einen Beginn vor dem Stichtag 01.01.2025, kein Beleg.\n")
    L.append("Folgen für diesen Bericht:\n")
    L.append("- Die Umfinanzierung früher geplanter Vorhaben (Abschnitt 3.1) ist **rechtlich zulässig**. „Sanierung des "
             "Kreishaushalts“ bleibt eine Bewertung, kein Rechtsverstoß.")
    L.append("- **Brücke über die Luppe:** Laufzeit laut Plan „gesamt 2023–2027“ (S. 34), also Kosten vor 2025. Liegt auch "
             "der rechtliche Maßnahmebeginn vor dem 01.01.2025, ist sie nur als selbständiger Abschnitt förderfähig; den "
             "Maßnahmebeginn nennt der Plan nicht (Frage an die Verwaltung).")
    L.append("- **Leuna (Laufzeit laut Plan ab 2025) und Wettin (Kosten vor 2026):** zulässig, sofern der rechtliche "
             "Maßnahmebeginn am oder nach dem 01.01.2025 liegt; bei Beginn vor 2026 ist die Anzeige nachzuholen "
             "(§ 9 Abs. 1 Satz 2 Infra-SVG). Den Beginn nennt der Plan auch hier nicht.")
    L.append("- **Hinweis aus den Vorjahresplänen:** Für den Kunsttrakt Wettin standen schon 2023 und 2024 "
             "Auszahlungen im Plan (50,0 und 550,0 TEUR, `HH2024_KF` S. 102), für Wallwitz ab 2024 (400,0 TEUR). Lag der "
             "rechtliche Maßnahmebeginn vor dem 01.01.2025, wären sie nur als selbständiger Abschnitt förderfähig; ob "
             "die Ansätze abgeflossen sind, zeigen die Pläne nicht (Frage an die Verwaltung).\n")
    L.append("## 6 Vorjahresvergleich – Methode und Daten\n")
    L.append("Geprüft wurden die Investitionsprogramme und Erhaltungsübersichten der Haushalte 2024 (nur Kurzfassung "
             "veröffentlicht), 2025 und 2026 sowie der 1. Nachtrag 2026, jeweils über Produkt und Maßnahmennummer. "
             f"{len(VJ)} Belegzeilen sind wörtlich gegen den Seitentext geprüft (`out/pruefungen.txt`); dass eine "
             "Maßnahme in einem Plan fehlt, ist über alle Seiten der Anlagen geprüft. Ergebnis je Maßnahme und Plan: "
             "`out/vorjahresvergleich_modell.csv` (Auszahlungen, Erhaltungsaufwand, Finanzierung, Dokument, Seite).\n")
    L.append("Antworten auf die vier Prüffragen:\n")
    L.append(f"1. **Enthalten?** {len(k['frueher'])} von {len(sv)} Maßnahmen: {len(k['inv26'])} als Investition ohne "
             "Fördermittel, die Hallenbeleuchtung Landsberg als geförderte Investition und vier Straßen als "
             "Erhaltungsaufwand (Abschnitt 3.1).")
    L.append("2. **Finanzierung vorher?** Ohne Fördermittel, also aus Investitionspauschale, Sonderrücklage oder "
             "Kredit; einzige Ausnahme ist die Hallenbeleuchtung Landsberg (50 % Sportstättenförderung).")
    L.append(f"3. **Ersetzte eigene Mittel [R]:** Gegenüber dem Haushalt 2026 vor dem Nachtrag {fz(k['inv26_sum'])} TEUR "
             f"Investitionsansätze ohne Bundesmittel, dazu {fz(sum(k['rest'].values()))} TEUR Reste aus 2025. Ein Teil "
             "des Sondervermögens bezahlt zusätzlich die Kostensteigerungen.")
    L.append("4. **Weggefallen oder verschoben?** Keine Maßnahme ist weggefallen; verschoben wurden Luppe-Brücke "
             "(2025 → 2027) und Leuna (2025/26 → 2027–29). Im selben Nachtrag wurden das Rechenzentrum FTZ und die "
             "Förderschule GE auf 2027 ff. verschoben (Abschnitt 3.3).\n")
    atlas = {"id": "V2", "titel": "V2 – Bundes-Sondervermögen Infrastruktur",
             "datei": "analysen/verbindlichkeiten_ruecklagen/V2_SONDERVERMOEGEN.md",
             "kernaussage": L[L.index("## Kernaussage\n") + 1].strip()}
    return "\n".join(L), atlas


# ------------------------------------------------------------------ Bericht V3 (Schuldendienst und VE)
def zahlen(txt):
    """Alle Beträge eines Textbelegs (deutsches Format, auch ganze Euro ohne Nachkommastellen), in Reihenfolge."""
    return [zahl(x) if "," in x else float(x.replace(".", ""))
            for x in re.findall(r"(?<![\d.,])-?\d{1,3}(?:\.\d{3})*(?:,\d+)?(?![\d.,]*\d)", txt)]


def tb(key):
    return (TB.get(key) or TB_VJ[key])


def belegt(key, eur):
    """Prüft, dass der Betrag (EUR) im Textbeleg steht (als ganze Euro oder als TEUR mit einer Nachkommastelle)."""
    txt = tb(key)[2]
    e = f"{round(eur):,}".replace(",", ".")
    t = fz(eur / 1e3, 1)
    ok = e in txt or t in txt
    pruefe(f"Betrag {t} TEUR steht im Beleg {key}", ok)
    return eur


def quelle(key):
    dok, s, _ = tb(key)
    return f"S. {s}" if dok == DOK else f"`{dok}` S. {s}"


# Kurznamen der VE-Maßnahmen 2027 (Anlage VE-Übersicht S. 123–124)
VE_NAMEN = {"01.0263": "Förderschule G Merseburg, Neubau", "01.0851": "Regenbogenschule Landsberg, Klassenräume",
            "01.0132": "Sekundarschule Leuna, Sanierung Gebäudeteil", "01.0219": "FTZ Blösien, Neubau Halle B",
            "01.0540": "Sekundarschule Wallwitz, Sporthalle", "05.0007": "Radweg an der K 2267 Dornstedt–Steuden",
            "01.0205": "Verwaltungsgebäude Domstraße 4, Datennetz", "06.0060": "Gerätewagen Dekontamination",
            "06.0069": "Wechselladerfahrzeug", "06.0072": "Kommandowagen Rettungsdienst",
            "06.0049": "Digitalpakt", "13.0177": "LEADER-Projekt Geiseltalsee"}
VE_SV = {"01.0132", "01.0219", "01.0540"}          # Maßnahmen mit Sondervermögen (V2, MASSNAHMEN)
# Wiederkehrende VE: Satzung 2025 · Satzung 2026 · 1. Nachtrag 2026 · Entwurf 2027 (TEUR, Belegschlüssel); 2027 aus der DB
VE_WIEDER = [
    ("01.0132", "Sekundarschule Leuna", [(7500.0, "ve25_leuna"), (2500.0, "ve26_leuna"), (1400.0, "vent_53a")]),
    ("01.0645", "Gymnasium Landsberg, Klassenräume", [(15000.0, "ve25_gyla"), (14000.0, "ve26_gyla"), (0.0, "vent_53b")]),
    ("01.0263", "Förderschule G Merseburg", [None, (4600.0, "ve26_foes"), (0.0, "vent_53b")]),
    ("01.0219", "FTZ Blösien, Halle B", [(1450.0, "ve25_ftz"), None, (1220.0, "vent_54b")]),
    ("02.0038", "K 2139 Dieskau–Naundorf", [(3164.0, "ve25_k2139"), (3164.0, "ve26_k2139"), (3164.0, "vent_54b")]),
    ("13.0136", "Breitband „Graue Flecken 26“", [None, (7000.0, "ve26_breit"), (7000.0, "vent_54a")]),
    ("01.0523", "Burg Querfurt, Mauern", [(400.0, "ve25_burg"), (400.0, "ve26_burg"), (400.0, "vent_54a")]),
    ("06.0060", "Gerätewagen Dekontamination", [None, (400.0, "ve26_geraet"), (400.0, "vent_53a")]),
    ("01.0540", "Sekundarschule Wallwitz, Sporthalle", [None, None, (3000.0, "vent_53a")]),
    ("01.0851", "Regenbogenschule Landsberg", [None, None, (900.0, "vent_53b")]),
    ("05.0007", "Radweg an der K 2267", [None, None, (3060.1, "vent_54b")]),
]


def bericht_v3(d, sha, v1):
    J = list(range(2021, 2031))
    FP = [2027, 2028, 2029, 2030]
    # Tilgung: Ist 2021–2025 und Plan 2026/2027 S. 36, 2028–2030 S. 37 (TEUR → EUR)
    t36 = dict(zip(range(2021, 2028), [x * 1e3 for x in zahlen(TB["s36_tilg"][2])[-7:]]))
    t37 = dict(zip(range(2026, 2031), [x * 1e3 for x in zahlen(TB["s37_tilg"][2])[-5:]]))
    pruefe("Tilgung 2026/2027 S. 36 = S. 37", t36[2026] == t37[2026] and t36[2027] == t37[2027])
    tilg = {**t36, **t37}
    z36 = dict(zip(range(2021, 2028), [x * 1e3 for x in zahlen(TB["s36_zins"][2])[-7:]]))
    sd36 = dict(zip(range(2021, 2028), [x * 1e3 for x in zahlen(TB["s36_sd"][2])[-7:]]))
    pruefe("Schuldendienst S. 36 = Zinsen + Tilgung (2021–2027)",
           all(abs(sd36[j] - z36[j] - t36[j]) < 150 for j in sd36), "Rundung ≤ 0,1 TEUR")
    stand = dict(zip(range(2021, 2028), [x * 1e3 for x in zahlen(TB["s36_stand"][2])[-7:]]))
    stand.update({j: v1["stand"][j] for j in (2028, 2029, 2030)})
    pruefe("Schuldenstand 2025–2027 S. 36 = V1", all(round(stand[j]) == round(v1["stand"][j]) for j in (2025, 2026, 2027)))
    kred = {2026: 0.0, **v1["kred"], **v1["kr_ist"]}
    pruefe("Kreditaufnahme 2027–2030 = VE-Übersicht nachrichtlich (S. 124)",
           all(d.c.execute("select betrag_eur from wert w join anlage_zeile z on z.zeile_id=w.anlage_zeile_id where "
                           "z.anlage='VE_Uebersicht' and z.zeilentyp='Nachrichtlich' and w.jahr=?", (j,)).fetchone()[0]
               == kred[j] for j in FP))
    pruefe("Plan 2026: keine Kreditaufnahme (Stand 2026 = Stand 2025 − Tilgung, S. 36)",
           round(stand[2025] - tilg[2026]) == round(stand[2026]))
    for j in FP:
        pruefe(f"Finanzplan Zeile 26 {j} ≥ Tilgung S. 37 (Zeile enthält sonstige Auszahlungen)", d.f(26, j) >= tilg[j])
    t_fp = sum(tilg[j] for j in FP)
    k_fp = sum(kred[j] for j in FP)
    pruefe("2024/2025 Kreditaufnahme < Tilgung", all(kred[j] < tilg[j] for j in (2024, 2025)))
    pruefe("Kreditaufnahme 2028 ≈ 2029 (je 16,8 Mio. EUR)", mio(kred[2028]) == mio(kred[2029]) == "16,8")
    pruefe("Kreditaufnahme 2027–2030 rund dreimal so hoch wie Tilgung (Faktor 2,8–3,2) [R]", 2.8 < k_fp / t_fp < 3.2)
    netto = {j: kred[j] - tilg[j] for j in range(2023, 2031)}
    dauer = {j: stand[j] / tilg[j] for j in (2021, 2024, 2025, 2027, 2030)}

    # Zinsen: Konto 551701 (Kommunalkredite) und 461700 (Zinserträge von Kreditinstituten), Produkt 61211, S. 767
    zk = dict(zip(range(2025, 2031), zahlen(TB["zins_767"][2])[-6:]))
    ze = dict(zip(range(2025, 2031), zahlen(TB["zertr_767"][2])[-6:]))
    z15 = dict(zip(range(2025, 2031), zahlen(TB["zins15_767"][2])[-6:]))
    for j in range(2025, 2031):
        db = d.c.execute("select betrag_eur from wert where planjahr=? and sachkonto='551701' and jahr=?", (PJ, j)).fetchone()
        pruefe(f"Zinsaufwand 551701 {j}: Beleg = DB", db and abs(db[0] - zk[j]) < 0.01)
        db = d.c.execute("select betrag_eur from wert where planjahr=? and sachkonto='461700' and jahr=?", (PJ, j)).fetchone()
        pruefe(f"Zinsertrag 461700 {j}: Beleg = DB", db and abs(db[0] - ze[j]) < 0.01)
    pruefe("Zinsaufwand 2027 steigt um 180,0 TEUR (S. 92 = S. 767)", round(zk[2027] - zk[2026]) == 180000)
    pruefe("Zins-Einzahlungen 2027 sinken um 111,0 TEUR (S. 92 = Finanzplan Zeile 7, S. 121)",
           round(d.f(7, 2026) - d.f(7, 2027)) == 111000)
    zins = {**{j: z36[j] for j in range(2021, 2026)}, **{j: zk[j] for j in range(2026, 2031)}}
    z_fp = sum(zk[j] for j in FP)
    pruefe("Zinsen Kommunalkredite 2027–2030 = 7.120,0 TEUR [R]", round(z_fp) == 7120000)
    z_fp_fin = sum(d.f(14, j) for j in FP)
    z_alt = sum(z36[j] for j in (2023, 2024, 2025)) + zk[2026]
    netto_z = {j: ze[j] - zins[j] for j in range(2025, 2031)}          # Aufwand wie Tabelle (2025: S. 36)
    satz = {j: zk[j] / ((stand[j - 1] + stand[j]) / 2) for j in range(2026, 2031)}
    # Kassenkredite: Modell [M] – mittlerer negativer Bestand je Jahr = Mittel aus Anfangs- und Endbestand, nur negative Teile
    fmb = {j: d.f(30, j) for j in range(2025, 2031)}
    neg = {j: (max(0.0, -fmb[j - 1]) + max(0.0, -fmb[j])) / 2 for j in (2028, 2029, 2030)}
    je_pp = sum(neg.values()) * 0.01
    kk_konto = d.c.execute("select count(*) from wert where planjahr=? and sachkonto like '5517%' and sachkonto<>'551701'",
                           (PJ,)).fetchone()[0]
    pruefe("Kein weiteres Zinskonto 5517xx (z. B. Liquiditätskredite) im Plan", kk_konto == 0)

    # Verpflichtungsermächtigungen
    ve_s = {"2022": (4930.0, "ve22_kf"), "2023": (15691.1, "ve23_kf"), "2024": (47382.0, "ve24_kf"),
            "2025": (34960.0, "ve25_s19"), "2026": (32832.0, "ve26_s21"), "2026 nach 1. Nachtrag": (23706.7, "vent_sum"),
            "2027 (Entwurf)": (34080.1, "ve27_s9")}
    for k, (v, key) in ve_s.items():
        belegt(key, v * 1e3)
    pruefe("VE 2026 nach Nachtrag = 32.832,0 − 9.125,3 (S. 22)", round((32832.0 - 9125.3) * 10) == round(23706.7 * 10))
    rows = d.c.execute("select z.zeile_id, z.massnahme_nr from anlage_zeile z where z.anlage='VE_Uebersicht' and "
                       "z.zeilentyp='Detail'").fetchall()
    ve27 = []
    for zid, mn in rows:
        w = d.zeile_jahre(zid)
        ve27.append(dict(mn=mn, name=VE_NAMEN[mn], ve=w[2027], f28=w.get(2028, 0.0), f29=w.get(2029, 0.0),
                         sv=mn in VE_SV))
        pruefe(f"VE 2027 {mn}: Fälligkeiten 2028 + 2029 = VE", abs(w.get(2028, 0) + w.get(2029, 0) - w[2027]) < 1)
    ve27.sort(key=lambda m: -m["ve"])
    ve_sum = sum(m["ve"] for m in ve27)
    f28, f29 = sum(m["f28"] for m in ve27), sum(m["f29"] for m in ve27)
    pruefe("VE 2027 Summe der Maßnahmen = 34.080,1 TEUR (S. 9, S. 34, S. 124)", round(ve_sum) == 34080100)
    pruefe("VE 2027 fällig 2028/2029 = 25.730,1 / 8.350,0 (S. 124)", (round(f28), round(f29)) == (25730100, 8350000))
    ber = dict(zip(["Hochbau", "Tiefbau", "Brand- und Katastrophenschutz", "Digitalpakt", "Wirtschaftsförderung"],
                   zahlen(TB["ve27_s34_ber"][2])))
    pruefe("VE-Bereiche S. 34 ergeben 34.080,1 TEUR", round(sum(ber.values()) * 10) == 340801)
    ve_sv = sum(m["ve"] for m in ve27 if m["sv"])
    inv = {j: d.f(22, j) for j in (2028, 2029)}
    # Fälligkeiten der VE nach Satzung (TEUR): Satzung → {Jahr: Betrag}
    faell = {"VE 2025 (Satzung)": dict(zip([2026, 2027, 2028], zahlen(TB_VJ["ve25_sum"][2])[1:])),
             "VE 2026 (Satzung)": dict(zip([2027, 2028], zahlen(TB_VJ["ve26_sum"][2])[1:])),
             "VE 2026 (nach 1. Nachtrag)": dict(zip([2027, 2028], zahlen(TB_VJ["vent_sum"][2])[4:])),
             "VE 2027 (Entwurf)": {2028: f28, 2029: f29}}
    pruefe("VE 2025 fällig 2026–2028 = 34.960,0", round(sum(faell["VE 2025 (Satzung)"].values())) == 34960000)
    pruefe("VE 2026 fällig 2027/2028 = 32.832,0", round(sum(faell["VE 2026 (Satzung)"].values())) == 32832000)
    pruefe("VE 2026 nach Nachtrag fällig 2027/2028 = 23.706,7",
           round(sum(faell["VE 2026 (nach 1. Nachtrag)"].values())) == 23706700)
    # Wiederkehrende Maßnahmen: Belege prüfen, 2027 aus der DB
    v27 = {m["mn"]: m["ve"] / 1e3 for m in ve27}
    wieder = []
    for mn, name, werte in VE_WIEDER:
        for w in werte:
            if w and w[0]:
                belegt(w[1], w[0] * 1e3)
        wieder.append((mn, name, [w[0] if w else None for w in werte] + [v27.get(mn)]))
    leuna4 = [x for x in wieder if x[0] == "01.0132"][0][2]
    pruefe("Leuna steht in allen vier VE-Listen 2025–2027", all(x for x in leuna4))

    # ------------------------------------------------------------ Text
    q = {k: quelle(k) for k in ("s36_tilg", "s37_tilg", "zins_767", "ve27_s124")}
    L = []
    L.append("# V3 – Tilgung, Zinsen und Verpflichtungsermächtigungen 2021–2030\n")
    L.append(f"> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus "
             f"`db/haushalt.sqlite` (SHA-256 {sha[:12]}…). HH 2027, Planstand **Vorlage**; Ist und Finanzplanung so, wie "
             "der HH 2027 sie ausweist. Frühere VE aus den Haushaltsplänen 2024–2026.\n>\n> **Belege:** „S.“ = PDF-Seite "
             "in `HH2027_T1`; andere Dokumente mit Kennung (`HH2024_KF`, `HH2025_T1`, `HH2026_T1`, `HH2026_NT1` = "
             "1. Nachtrag 2026, `HH2027_ANL3`, `HH2027_VORLAGE`). **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · "
             "**[R]** = Rechnung · **[M]** = Modellrechnung mit Annahme · **[KI]** = Einschätzung der KI, keine "
             "Feststellung.\n")
    L.append("## Kernaussage\n")
    kern = (f"Für Zinsen auf seine Investitionskredite plant der Landkreis 2027 bis 2030 zusammen **{mio(z_fp)} Mio. EUR**; "
            f"der Jahresbetrag steigt von {fz(zk[2027] / 1e6, 2)} Mio. EUR (2027) auf {fz(zk[2030] / 1e6, 2)} Mio. EUR (2030) "
            f"(S. 767). Die Tilgung wächst nur leicht auf {fz(min(tilg[j] for j in FP) / 1e6, 2)} bis "
            f"{fz(max(tilg[j] for j in FP) / 1e6, 2)} Mio. EUR im Jahr; weil der Kreis 2027 bis 2030 dreimal so viel neue Kredite "
            f"aufnimmt ({mio(k_fp)} Mio. EUR) wie er tilgt ({mio(t_fp)} Mio. EUR), steigen die Schulden bis 2030 auf "
            f"{mio(stand[2030])} Mio. EUR [R]. Zinsen für die ab 2028 erwarteten Kassenkredite sind nicht veranschlagt; "
            f"je Prozentpunkt Zins kämen 2028 bis 2030 rund {mio(je_pp)} Mio. EUR hinzu [M]. Mit dem HH 2027 sollen "
            f"Verpflichtungsermächtigungen von {mio(ve_sum)} Mio. EUR beschlossen werden; sie binden 2028 bereits "
            f"{mio(f28)} Mio. EUR, {fz(100 * f28 / inv[2028], 0)} % der für 2028 geplanten Investitionsauszahlungen [R] "
            "(S. 124, S. 121). Dieselben Großprojekte stehen seit 2025 Jahr für Jahr mit neuen VE im Plan, allen voran "
            "die Sekundarschule Leuna.")
    L.append(kern + "\n")

    # 1 Tilgung
    L.append("## 1 Tilgung\n")
    L.append("### Worum es geht\n")
    L.append("Tilgung ist die Rückzahlung der Kredite, mit denen der Kreis Schulen, Straßen und andere Investitionen "
             "bezahlt hat. Sie läuft über den Finanzhaushalt und muss aus laufenden Einzahlungen erwirtschaftet werden. "
             "Ob die Schulden sinken oder steigen, hängt davon ab, ob der Kreis mehr tilgt als er neu aufnimmt.\n")
    L.append("### Auf einen Blick\n")
    L.append(f"Bis 2025 sank die Tilgung von {teur(tilg[2021])} TEUR (2021) auf {teur(tilg[2025])} TEUR "
             f"({q['s36_tilg']}); 2024 und 2025 nahm der Kreis je {mio(kred[2024])} Mio. EUR neue Kredite auf, "
             f"weniger als er tilgte. Ab 2027 steigt sie wieder, auf {teur(tilg[2029])} TEUR im Jahr 2029 "
             f"({q['s37_tilg']}). Zugleich nimmt der Kreis 2027 bis 2029 jedes Jahr {mio(kred[2027])} bis "
             f"{mio(kred[2029])} Mio. EUR neue Kredite auf (S. 124). Zusammen tilgt er 2027 bis 2030 {mio(t_fp)} Mio. EUR "
             f"und leiht sich {mio(k_fp)} Mio. EUR; die Schulden steigen dadurch um {mio(k_fp - t_fp)} Mio. EUR auf "
             f"{mio(stand[2030])} Mio. EUR [R]. Nach 2026 tilgt der Kreis erst 2030 wieder mehr, als er aufnimmt.\n")
    L.append("**Grafik (Atlas):** Säulen je Jahr 2021–2030, Tilgung und Kreditaufnahme nebeneinander; Linie Schuldenstand "
             "(Daten: `out/t10_atlas.json`, Schlüssel `schuldendienst.tilgung`).\n")
    L.append("### Weitere Details\n")
    L.append("| TEUR | " + " | ".join(("Ist " if j <= 2025 else "Plan " if j <= 2027 else "") + str(j) for j in J) + " |")
    L.append("|---|" + "---:|" * len(J))
    L.append("| Tilgung | " + " | ".join(teur(tilg[j]) for j in J) + " |")
    L.append("| Kreditaufnahme | " + " | ".join(teur(kred[j]) if j in kred else "" for j in J) + " |")
    L.append("| Saldo (Aufnahme − Tilgung) [R] | " + " | ".join(teur(netto[j], True) if j in netto else "" for j in J) + " |")
    L.append("| Schuldenstand 31.12. | " + " | ".join(teur(stand[j]) for j in J) + " |\n")
    L.append(f"Belege: Tilgung 2021–2027 und Schuldenstand bis 2027 {q['s36_tilg']}, Tilgung 2028–2030 {q['s37_tilg']}; "
             "Kreditaufnahme 2023 `JA2023` S. 25, 2024 `JA2024` S. 27, 2025 S. 20, 2026 keine (Stand 2026 = Stand 2025 "
             "minus Tilgung, S. 36) [R], 2027–2030 S. 124 und `HH2027_ANL3` S. 14; Schuldenstand 2028–2030 fortgeschrieben, "
             "2030 = S. 94 (V1). Schuldenstände bis 2024 „Ist + HER“, also einschließlich ermächtigter, noch nicht "
             "aufgenommener Kredite (V1, Abschnitt 1).\n")
    L.append(f"- **Rückzahlungsdauer [R]:** Schuldenstand geteilt durch Jahrestilgung: 2021 {fz(dauer[2021])} Jahre, "
             f"2025 {fz(dauer[2025])} Jahre, 2027 {fz(dauer[2027])} Jahre, 2030 {fz(dauer[2030])} Jahre. Die neuen Kredite "
             "werden also langsamer getilgt als die alten [KI].")
    L.append(f"- **Finanzplan Zeile 26** (S. 121) liegt über der Tilgung, 2027 bei {teur(d.f(26, 2027))} TEUR statt "
             f"{teur(tilg[2027])} TEUR: Die Zeile enthält neben der Tilgung „sonstige Auszahlungen aus "
             "Finanzierungstätigkeit“. Diese Analyse verwendet die Tilgung laut S. 36/37.")
    L.append("- Ab 2028 rechnet der Kreis damit, Tilgung und Zinsen nicht mehr aus eigenen Mitteln zahlen zu können: "
             f"„{TB['kk_94'][2]}“ (S. 94).\n")
    L.append("")

    # 2 Zinsen
    L.append("## 2 Zinsen\n")
    L.append("### Worum es geht\n")
    L.append("Zinsen sind der Preis der Kredite. Sie belasten anders als die Tilgung direkt das Jahresergebnis und "
             "erhöhen damit das Defizit. Umgekehrt bringen Guthaben bei Banken Zinserträge, solange der Kreis Geld auf "
             "dem Konto hat.\n")
    L.append("### Auf einen Blick\n")
    L.append(f"Die Zinsen für Kommunalkredite steigen von {teur(zins[2021])} TEUR (2021) und {teur(zins[2025])} TEUR "
             f"(Ist 2025) auf {teur(zk[2027])} TEUR (2027) und {teur(zk[2029])} TEUR (2029) (S. 36, {q['zins_767']}). "
             f"**2027 bis 2030 sind es zusammen {mio(z_fp)} Mio. EUR** [R], {fz(z_fp / z_alt)}-mal so viel wie in den vier Jahren "
             f"2023 bis 2026 ({mio(z_alt)} Mio. EUR) [R]. Zugleich plant der Kreis ab 2028 keine Zinserträge von Banken "
             f"mehr; 2027 sind es noch {mio(ze[2027])} Mio. EUR ({q['zins_767']}, Konto 461700). Netto dreht das "
             f"Zinsergebnis damit von {teur(netto_z[2027], True)} TEUR (2027) auf {teur(netto_z[2028], True)} TEUR "
             f"(2028) [R]. Nicht eingeplant sind Zinsen für Kassenkredite, obwohl der Plan selbst sagt, dass sie ab "
             f"2028/2029 nötig werden (S. 92); je Prozentpunkt Zins wären das 2028 bis 2030 rund {mio(je_pp)} Mio. EUR "
             "[M].\n")
    L.append("**Grafik (Atlas):** Säulen Zinsaufwand 2021–2030 (Summe 2027–2030 hervorgehoben); dazu Zinserträge von "
             "Banken 2025–2030, die ab 2028 wegfallen (Daten: `schuldendienst.zinsen`).\n")
    L.append("### Weitere Details\n")
    L.append("| TEUR | " + " | ".join(("Ist " if j <= 2025 else "Plan " if j <= 2027 else "") + str(j) for j in J) + " |")
    L.append("|---|" + "---:|" * len(J))
    L.append("| Zinsaufwand Kredite | " + " | ".join(teur(zins[j]) for j in J) + " |")
    L.append("| Zinserträge von Banken (461700) | " + " | ".join(teur(ze[j]) if j in ze else "" for j in J) + " |")
    L.append("| Zinssaldo (Erträge − Aufwand der Zeile darüber) [R] | " + " | ".join(teur(netto_z[j], True) if j in netto_z else "" for j in J) + " |")
    L.append("| Zinsen in % des mittleren Schuldenstands [R] | " +
             " | ".join(fz(100 * satz[j], 1) if j in satz else "" for j in J) + " |\n")
    L.append(f"Belege: 2021–2025 Zeile „Zinsen (inkl. Negativzins)“ S. 36; 2026–2030 Konto 551701 „Zinsaufwendungen für "
             f"Kommunalkredite“ und 461700 „Zinserträge von Kreditinstituten“, Produkt 61211, {q['zins_767']} "
             f"(Ist 2025 dort {teur(zk[2025])} TEUR). S. 36 weist für 2026/2027 je rund 3 TEUR weniger aus "
             f"({teur(z36[2026])} und {teur(z36[2027])} TEUR) als S. 767.\n")
    L.append(f"- **Weitere Abgrenzungen:** Die gesamte Zeile 15 „Zinsen und sonstige Finanzaufwendungen“ des Produkts "
             f"61211 enthält zusätzlich sonstige Finanzaufwendungen und die Aufzinsung der Deponie-Rückstellung; sie "
             f"beträgt 2027 bis 2030 {teur(sum(z15[j] for j in FP))} TEUR ({q['zins_767']}). Als Auszahlung "
             f"(Finanzplan Zeile 14, S. 121) sind 2027 bis 2030 {teur(z_fp_fin)} TEUR geplant.")
    L.append(f"- **Zinssatz [R]:** Zinsaufwand geteilt durch den mittleren Schuldenstand steigt von "
             f"{fz(100 * satz[2027])} % (2027) auf {fz(100 * satz[2029])} % (2029). Der Plan unterstellt damit für die "
             "neuen Kredite deutlich höhere Zinsen als für den Altbestand [KI].")
    L.append(f"- **Kassenkredite [M]:** Der Finanzmittelbestand fällt auf {mio(fmb[2028])} (2028), {mio(fmb[2029])} "
             f"(2029) und {mio(fmb[2030])} Mio. EUR (2030) (S. 122). Ein Zinskonto für Liquiditätskredite gibt es im Plan "
             f"nicht. Modell: mittlerer Fehlbestand je Jahr = Mittel aus Anfangs- und Endbestand, wobei ein positiver Bestand "
             f"als null zählt "
             f"({mio(neg[2028])}, {mio(neg[2029])} und {mio(neg[2030])} Mio. EUR); je Prozentpunkt Zins ergibt das "
             f"zusammen {mio(je_pp)} Mio. EUR für 2028–2030. Annahme: gleichmäßiger Abfluss über das Jahr; der "
             "tatsächliche Verlauf ist nicht bekannt.")
    L.append(f"- **Schuldendienst gesamt [R]:** Tilgung und Zinsen für Kommunalkredite zusammen 2027–2030: "
             f"{mio(t_fp + z_fp)} Mio. EUR ({mio(t_fp)} Tilgung, {mio(z_fp)} Zinsen).\n")
    L.append("")

    # 3 VE
    L.append("## 3 Verpflichtungsermächtigungen (VE)\n")
    L.append("### Worum es geht\n")
    L.append("Eine Verpflichtungsermächtigung erlaubt der Verwaltung, schon heute Bauaufträge zu vergeben, die erst in "
             "den Folgejahren bezahlt werden. Sie ist also ein Vorgriff auf künftige Haushalte: Wird sie genutzt, stehen "
             "die Zahlungen fest, bevor der Kreistag über diese Haushalte beschließt. Eine nicht genutzte VE erlischt "
             "mit der nächsten Haushaltssatzung (§ 107 KVG LSA).\n")
    L.append("### Auf einen Blick\n")
    top = ve27[:3]
    L.append(f"Mit dem HH 2027 sollen VE von {teur(ve_sum)} TEUR beschlossen werden (S. 9, S. 34). Davon werden "
             f"{teur(f28)} TEUR im Jahr 2028 und {teur(f29)} TEUR im Jahr 2029 fällig ({q['ve27_s124']}). Die VE für 2028 "
             f"entsprechen {fz(100 * f28 / inv[2028], 0)} % der Investitionsauszahlungen, die der Finanzplan für 2028 "
             f"vorsieht ({mio(inv[2028])} Mio. EUR, S. 121) [R]; dieser Teil des Investitionsprogramms ist damit "
             f"faktisch vorentschieden [KI]. Die drei größten Posten sind {top[0]['name']} ({teur(top[0]['ve'])} TEUR), "
             f"{top[1]['name']} ({teur(top[1]['ve'])} TEUR) und {top[2]['name']} ({teur(top[2]['ve'])} TEUR). "
             f"{teur(ve_sv)} TEUR ({fz(100 * ve_sv / ve_sum, 0)} %) betreffen Maßnahmen, die auch Mittel aus dem "
             "Sondervermögen Infrastruktur erhalten (V2) [R].\n")
    L.append(f"Die VE früherer Jahre schwanken stark: {teur(ve_s['2022'][0] * 1e3)} TEUR (2022), "
             f"{teur(ve_s['2024'][0] * 1e3)} TEUR (2024), {teur(ve_s['2026'][0] * 1e3)} TEUR (2026, im Nachtrag auf "
             f"{teur(ve_s['2026 nach 1. Nachtrag'][0] * 1e3)} TEUR gekürzt). Auffällig ist, dass dieselben Maßnahmen "
             "Jahr für Jahr neu ermächtigt werden: Die Sekundarschule Leuna steht in allen vier VE-Listen seit 2025, "
             "die K 2139 dreimal mit demselben Betrag von 3.164,0 TEUR, das FTZ Blösien dreimal. Eine genutzte VE "
             "müsste nicht erneuert werden; die Wiederholung spricht dafür, dass die Aufträge noch nicht vergeben waren "
             "und sich die Projekte verschieben [KI].\n")
    L.append("**Grafik (Atlas):** liegende Balken VE 2027 je Maßnahme, größte oben, geteilt nach Fälligkeit 2028/2029; "
             "dazu Säulen VE je Haushaltssatzung 2022–2027 (Daten: `schuldendienst.ve`).\n")
    L.append("### Weitere Details\n")
    L.append("**VE 2027 nach Maßnahme** (TEUR; S. 123–124)\n")
    L.append("| Maßnahme | Nr. | VE 2027 | fällig 2028 | fällig 2029 | Sondervermögen |\n|---|---|---:|---:|---:|---|")
    for m in ve27:
        L.append(f"| {m['name']} | {m['mn']} | {teur(m['ve'])} | {teur(m['f28']) if m['f28'] else ''} | "
                 f"{teur(m['f29']) if m['f29'] else ''} | {'ja' if m['sv'] else ''} |")
    L.append(f"| **Summe** | | **{teur(ve_sum)}** | **{teur(f28)}** | **{teur(f29)}** | |\n")
    L.append("Nach Bereichen (S. 34): " + ", ".join(f"{k} {fz(v)} TEUR" for k, v in ber.items()) + ".\n")
    L.append("**VE je Haushaltssatzung** (TEUR)\n")
    L.append("| Haushalt | VE | Beleg |\n|---|---:|---|")
    for k, (v, key) in ve_s.items():
        L.append(f"| {k} | {fz(v)} | {quelle(key)} |")
    L.append("")
    L.append("**Wann die VE fällig werden** (TEUR, laut der jeweiligen Übersicht)\n")
    L.append("| VE aus | 2026 | 2027 | 2028 | 2029 | Beleg |\n|---|---:|---:|---:|---:|---|")
    fb = {"VE 2025 (Satzung)": "`HH2025_T1` S. 126", "VE 2026 (Satzung)": "`HH2026_T1` S. 132",
          "VE 2026 (nach 1. Nachtrag)": "`HH2026_NT1` S. 54", "VE 2027 (Entwurf)": "S. 124"}
    for k, w in faell.items():
        L.append(f"| {k} | " + " | ".join(teur(w[j]) if j in w else "" for j in (2026, 2027, 2028, 2029)) +
                 f" | {fb[k]} |")
    L.append("")
    L.append("Die Zeilen lassen sich nicht addieren: Eine VE gilt nur bis zur nächsten Haushaltssatzung, und dieselben "
             "Maßnahmen werden mehrfach ermächtigt. Welche früheren VE tatsächlich durch Aufträge gebunden sind, weist "
             "der Plan nicht aus; deren Zahlungen stecken dann in den Auszahlungsansätzen 2027 ff.\n")
    L.append("**Maßnahmen mit wiederholter VE** (TEUR; leer = keine VE)\n")
    L.append("| Maßnahme | Nr. | Satzung 2025 | Satzung 2026 | 1. Nachtrag 2026 | Entwurf 2027 |\n|---|---|---:|---:|---:|---:|")
    for mn, name, w in wieder:
        L.append(f"| {name} | {mn} | " + " | ".join("" if x is None else fz(x) for x in w) + " |")
    L.append("")
    L.append("Belege: `HH2025_T1` S. 125, `HH2026_T1` S. 131–132, `HH2026_NT1` S. 53–54 (Beträge dort spaltenweise; "
             "Zuordnung über die Zeilenfolge), S. 123–124. Im Nachtrag 2026 wurden die VE für das Gymnasium Landsberg "
             "(14.000,0 TEUR) und die Förderschule (4.600,0 TEUR) auf null gesetzt; die Förderschule kommt 2027 mit "
             "8.000,0 TEUR wieder.\n")
    L.append("**Rechtlicher Rahmen.** VE sind nur für Investitionen zulässig, belasten höchstens die drei Folgejahre und "
             "dürfen den Ausgleich künftiger Haushalte nicht gefährden. Sie sind genehmigungspflichtig, soweit in den "
             "Jahren der Fälligkeit Kreditaufnahmen vorgesehen sind (§ 107 KVG LSA, `docs/06_RECHTSGRUNDLAGEN.md` A.7). "
             f"Das trifft für 2028 und 2029 zu (Kreditaufnahme je rund {mio(kred[2028])} Mio. EUR, S. 124); die VE "
             "2027 brauchen also die Genehmigung der Kommunalaufsicht [R]. Die Aufsicht stellt sie zurück, bis der "
             "Jahresabschluss 2025 dem Rechnungsprüfungsamt vorliegt (§ 102 Abs. 3); laut Plan ist er übergeben (S. 22).\n")
    L.append("")

    # 4 Faktencheck
    L.append("## 4 Faktencheck\n")
    L.append("| Aussage der Verwaltung | Zahlen im Plan | Bewertung |\n|---|---|---|")
    L.append(f"| „{TB['s36_text'][2]}“ (S. 36) | Tilgung 3.300,0 TEUR (S. 36, S. 37); Satzung § 1 nennt "
             f"{teur(d.f(26, 2027))} TEUR Auszahlungen aus Finanzierungstätigkeit (S. 9, S. 121). | Stimmt; die "
             "Differenz sind sonstige Finanzierungsauszahlungen. |")
    L.append(f"| „{TB['zins_92'][2]}“ (S. 92) | Konto 551701: {teur(zk[2026])} → {teur(zk[2027])} TEUR (S. 767); "
             f"Zins-Einzahlungen {teur(d.f(7, 2026))} → {teur(d.f(7, 2027))} TEUR (S. 121). | Stimmt. Nicht erwähnt: "
             f"ab 2028 steigen die Zinsen auf {teur(zk[2028])} TEUR und die Bankzinsen entfallen. |")
    L.append(f"| „{TB['kk_92'][2]}“ (S. 92); Schuldendienst künftig über Kassenkredite (S. 94, `HH2027_ANL3` S. 20) | "
             f"Finanzmittelbestand {mio(fmb[2028])} / {mio(fmb[2029])} / {mio(fmb[2030])} Mio. EUR (S. 122); kein "
             "Zinsansatz für Liquiditätskredite. | Aussage stimmt; die Zinskosten dafür fehlen im Plan [R]. |")
    L.append(f"| VE 2027 „in Höhe von 34.080,1 TEUR“ (S. 34) | Satzung § 3 (S. 9), Übersicht S. 124 und die Summe der "
             f"Maßnahmen ergeben {teur(ve_sum)} TEUR [R]. | Stimmt. |")
    L.append(f"| „Reduzierung VE 9.125,3 TEUR“ im 1. Nachtrag 2026 (S. 22) | 32.832,0 − 23.706,7 = 9.125,3 TEUR "
             "(S. 21, `HH2026_NT1` S. 54) [R]. | Stimmt. |\n")
    atlas = {"id": "V3", "titel": "V3 – Tilgung, Zinsen und Verpflichtungsermächtigungen",
             "datei": "analysen/verbindlichkeiten_ruecklagen/V3_SCHULDENDIENST_VE.md", "kernaussage": kern}

    # ------------------------------------------------------------ Grafikdaten für den Atlas
    def art(j):
        return "Ist" if j <= 2025 else ("Plan" if j <= 2027 else "Finanzplanung")

    def serie(name, werte, belege):
        return {"name": name, "einheit": "TEUR",
                "werte": [{"jahr": j, "wert": round(v / 1e3, 1), "art": art(j), "beleg": belege(j)}
                          for j, v in sorted(werte.items())]}

    b_t = lambda j: "HH2027_T1 S. 36" if j <= 2027 else "HH2027_T1 S. 37"
    b_k = {2023: "JA2023 S. 25", 2024: "JA2024 S. 27", 2025: "HH2027_T1 S. 20", 2026: "HH2027_T1 S. 36 [R]"}
    b_s = lambda j: "HH2027_T1 S. 36" if j <= 2027 else ("HH2027_T1 S. 94" if j == 2030 else "[R] V1")
    b_z = lambda j: "HH2027_T1 S. 36" if j <= 2025 else "HH2027_T1 S. 767"
    sd = {
        "einfuehrung": {"tilgung": L[L.index("## 1 Tilgung\n") + 2].strip(),
                        "zinsen": L[L.index("## 2 Zinsen\n") + 2].strip(),
                        "ve": L[L.index("## 3 Verpflichtungsermächtigungen (VE)\n") + 2].strip()},
        "kernaussage": {"tilgung": L[L.index("## 1 Tilgung\n") + 4].strip(),
                        "zinsen": L[L.index("## 2 Zinsen\n") + 4].strip(),
                        "ve": L[L.index("## 3 Verpflichtungsermächtigungen (VE)\n") + 4].strip()},
        "tilgung": {"serien": [serie("Tilgung", tilg, b_t),
                               serie("Kreditaufnahme", kred, lambda j: b_k.get(j, "HH2027_T1 S. 124")),
                               serie("Schuldenstand 31.12.", stand, b_s)],
                    "summe_2027_2030": {"tilgung": round(t_fp / 1e3, 1), "kreditaufnahme": round(k_fp / 1e3, 1)}},
        "zinsen": {"serien": [serie("Zinsaufwand Kommunalkredite", zins, b_z),
                              serie("Zinserträge von Banken", ze, lambda j: "HH2027_T1 S. 767")],
                   "summe_2027_2030": round(z_fp / 1e3, 1),
                   "kassenkredite_je_prozentpunkt_2028_2030": {"wert": round(je_pp / 1e3, 1), "kennzeichnung": "[M]"}},
        "ve": {"massnahmen_2027": [{"name": m["name"], "massnahme": m["mn"], "ve": round(m["ve"] / 1e3, 1),
                                    "faellig_2028": round(m["f28"] / 1e3, 1), "faellig_2029": round(m["f29"] / 1e3, 1),
                                    "sondervermoegen": m["sv"], "beleg": "HH2027_T1 S. 123–124"} for m in ve27],
               "je_satzung": [{"haushalt": k, "wert": v, "einheit": "TEUR",
                               "beleg": f"{tb(key)[0]} S. {tb(key)[1]}"} for k, (v, key) in ve_s.items()],
               "faelligkeit": {k: {str(j): round(v / 1e3, 1) for j, v in w.items()} for k, w in faell.items()},
               "anteil_investitionen_2028_prozent": round(100 * f28 / inv[2028], 1)},
    }
    return "\n".join(L), atlas, sd


# ------------------------------------------------------------------ Bericht V4 (Eigenkapital und Überschuldung)
HOCHRECHNUNG_26 = 10000000.0   # Ergebnisverbesserung 2026 laut Mitteilung Amt für Finanzwesen vom 07.12.2026 (nicht im Repo)


def bericht_v4(d, sha, q):
    IST = list(range(2021, 2026))
    PL = list(range(2026, 2031))
    ek = dict(zip(IST, zahlen(TB["ek_s22"][2])[-5:]))
    jue = dict(zip(IST, zahlen(TB["jue_s22"][2])[-5:]))
    srl = dict(zip(IST, zahlen(TB["srl_s22"][2])[-5:]))
    rl_frei = dict(zip(IST, zahlen(TB["rl_s22"][2])[-5:]))
    pruefe("Eigenkapital 2021/2022 S. 22 = Bilanz JA 2022", [ek[2021], ek[2022]] == tbz("ja22_ek"))
    pruefe("Eigenkapital 2023/2024 S. 22 = Bilanz JA 2024", [ek[2023], ek[2024]] == tbz("ja24_ek"))
    for j in (2022, 2023, 2024, 2025):
        pruefe(f"Eigenkapital {j} = Vorjahr + Jahresergebnis (S. 22), Abweichung < 0,1 Mio. EUR",
               abs(ek[j - 1] + jue[j] - ek[j]) < 1e5, mio(ek[j] - ek[j - 1] - jue[j]))
    eb = {2021: tbz("ja22_eb")[0], 2022: tbz("ja22_eb")[1], 2023: tbz("ja24_eb")[0], 2024: tbz("ja24_eb")[1]}
    ordr = {2021: tbz("ja22_ord")[0], 2022: tbz("ja22_ord")[1], 2023: tbz("ja24_ord")[0], 2024: tbz("ja24_ord")[1]}
    ao = {2021: tbz("ja22_ao")[0], 2022: tbz("ja22_ao")[1], 2023: tbz("ja24_ao")[0], 2024: tbz("ja24_ao")[1]}
    # Beginn 2026 = Stand 31.12.2025 vor Verwendung des Ergebnisses 2025 (S. 769)
    r769 = {k: d.anl("Ruecklagen", m, 2026) for k, m in
            [("eb", "1.1 Rücklage aus der Eröffnungsbilanz"), ("ord", "1.2 Rücklage aus Überschüssen des ordentlichen%"),
             ("inv", "1.2.1 Finanzierung von Investitionen%"), ("ao", "1.3 Rücklage aus Überschüssen des außerordentl%")]}
    ordr[2025], ao[2025] = r769["ord"] + r769["inv"], r769["ao"]
    pruefe("Freie ordentliche Rücklage 2025 S. 769 = S. 22 (36.485,6 TEUR)", round(r769["ord"], -2) == round(rl_frei[2025], -2))
    sopo = {2021: tbz("ja22_sopo")[0], 2022: tbz("ja22_sopo")[1], 2023: tbz("ja24_sopo")[0], 2024: tbz("ja24_sopo")[1]}
    eb[2025] = r769["eb"]
    for j in IST:
        pruefe(f"Eigenkapital {j} = Eröffnungsbilanz + ordentliche + außerordentliche Rücklage + Sonderrücklage + "
               "Jahresergebnis, Abweichung < 0,1 Mio. EUR", abs(eb[j] + ordr[j] + ao[j] + srl[j] + jue[j] - ek[j]) < 1e5,
               mio(eb[j] + ordr[j] + ao[j] + srl[j] + jue[j] - ek[j]))
    erg = {j: d.e(22, j) for j in [2025] + PL}
    pruefe("Jahresergebnis 2025 Ergebnisplan (S. 120) = S. 22", abs(erg[2025] - jue[2025]) < 0.01)
    reste = 5657400.0
    pruefe("Haushaltsreste Ergebnishaushalt 2025 = 5.657,4 TEUR (S. 92)", "5.657,4" in TB["rl_92_reste"][2])
    haupt, hoch, ohne = {}, {}, {}
    a = ek[2025] - reste
    for j in PL:
        a += erg[j]
        haupt[j] = a
        hoch[j] = a + HOCHRECHNUNG_26
        ohne[j] = a + reste
    summe = sum(erg[j] for j in PL)
    pruefe("Fehlbeträge 2026–2030 = 206,3 Mio. EUR [R]", mio(summe) == "−206,3")
    pruefe("Eigenkapital Ende 2026 − ordentliche Rücklage S. 92 = übriges Eigenkapital ≈ 105 Mio. EUR (Plausibilität)",
           100e6 < haupt[2026] - 19666100 < 110e6, mio(haupt[2026] - 19666100))
    jahr = lambda r: min(j for j in PL if r[j] < 0)
    j_u, j_h, j_o = jahr(haupt), jahr(hoch), jahr(ohne)
    pruefe("Eigenkapital aufgebraucht 2030 in allen Varianten [R]", j_u == j_h == j_o == 2030)
    fehl27 = -erg[2027] - 19666100
    alle = {**ek, **haupt}

    L = []
    L.append("# V4 – Eigenkapital und Überschuldung 2021–2030\n")
    L.append(f"> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus "
             f"`db/haushalt.sqlite` (SHA-256 {sha[:12]}…). HH 2027, Planstand **Vorlage**; Ist 2021–2025 laut Vorbericht "
             "und Jahresabschlüssen 2022 und 2024. Rechtsgrundlage: KVG LSA (R-Q01, Seitenzahlen der Broschüre), KomHVO "
             "(R-Q15).\n>\n> **Belege:** „S.“ = PDF-Seite in `HH2027_T1`; `JA2022`/`JA2024` = Jahresabschluss, PDF-Seite. "
             "**Kennzeichnung:** ohne Zusatz = Fakt · **[R]** = Rechnung · **[KI]** = Einschätzung der KI.\n")
    L.append("## Kernaussage\n")
    kern = (f"Nach dem Haushaltsentwurf ist das Eigenkapital des Landkreises **im Jahr 2030 aufgebraucht**; damit wäre der "
            f"Kreis 2030 überschuldet im Sinne von § 98 Abs. 5 KVG LSA [R]. Die geplanten Fehlbeträge 2026 bis 2030 von "
            f"zusammen {mio(-summe)} Mio. EUR (S. 120) zehren das Eigenkapital von {mio(ek[2025])} Mio. EUR Ende 2025 "
            f"(S. 22) auf; Ende 2029 bleiben nur {mio(haupt[2029])} Mio. EUR, Ende 2030 fehlen {mio(-haupt[2030])} Mio. EUR "
            f"[R]. Auch mit der von der Verwaltung erwarteten Verbesserung 2026 um 10 Mio. EUR (S. 92) tritt die Überschuldung "
            f"2030 ein.")
    L.append(kern + "\n")
    L.append("## 1 Eigenkapital und Überschuldung\n")
    L.append("### Worum es geht\n")
    L.append("Das Eigenkapital ist in der Bilanz der Teil des Vermögens, der nicht durch Schulden und Fördermittel "
             "finanziert ist. Jeder Fehlbetrag im Ergebnishaushalt verringert es. Ist es aufgebraucht, ist der Kreis "
             "überschuldet: Das Gesetz verbietet das und verlangt dann ein Konsolidierungskonzept.\n")
    L.append("### Auf einen Blick\n")
    blick = (f"Bis 2025 wuchs das Eigenkapital von {mio(ek[2021])} auf {mio(ek[2025])} Mio. EUR (S. 22). Ab 2026 plant "
             f"der Kreis jedes Jahr Fehlbeträge zwischen {mio(-max(erg[j] for j in PL))} und "
             f"{mio(-min(erg[j] for j in PL))} Mio. EUR (S. 120); das Eigenkapital sinkt dadurch auf {mio(haupt[2027])} "
             f"Mio. EUR Ende 2027 und {mio(haupt[2029])} Mio. EUR Ende 2029 und ist 2030 aufgebraucht [R]. Der "
             "Vorbericht sagt dazu nur, das Eigenkapital werde sich „verringern“ (S. 94).")
    L.append(blick + "\n")
    L.append("**Grafik (Atlas):** Säulen Eigenkapital 31.12. 2021–2030, Ist und Plan unterschieden, Nulllinie markiert, "
             "2030 unter null als Überschuldung (Daten: `out/t10_atlas.json`, Schlüssel `eigenkapital`).\n")
    L.append("### Weitere Details\n")
    L.append("**Entwicklung** (Mio. EUR, 31.12.)\n")
    J = IST + PL
    L.append("| | " + " | ".join(("Ist " if j <= 2025 else "") + str(j) for j in J) + " |")
    L.append("|---|" + "---:|" * len(J))
    L.append("| Jahresergebnis | " + " | ".join(mio(jue[j] if j <= 2025 else erg[j]) for j in J) + " |")
    L.append("| **Eigenkapital** [R ab 2026] | " + " | ".join(f"**{mio(alle[j])}**" for j in J) + " |")
    L.append("| Variante Hochrechnung 2026 [R] | " + " | ".join(mio(hoch[j]) if j in hoch else "" for j in J) + " |")
    L.append("| darunter Rücklage aus der Eröffnungsbilanz | " + " | ".join(mio(eb[j]) if j in eb else "" for j in J) + " |")
    L.append("| darunter Rücklage aus Überschüssen des ordentlichen Ergebnisses | " +
             " | ".join(mio(ordr[j]) for j in IST) + " |" * 6)
    L.append("| davon frei für den Haushaltsausgleich | " + " | ".join(mio(rl_frei[j]) for j in IST) + " | 19,7 |"
             + " |" * 4)
    L.append("| davon gebunden (finanziertes Anlagevermögen) [R] | " +
             " | ".join(mio(ordr[j] - rl_frei[j]) for j in IST) + " |" * 6)
    L.append("| darunter Rücklage aus außerordentlichen Überschüssen | " + " | ".join(mio(ao[j]) for j in IST) + " |" * 6)
    L.append("| darunter Sonderrücklage | " + " | ".join(mio(srl[j]) for j in IST) + " | 2,2 |" + " |" * 4)
    L.append("| nachrichtlich: Sonderposten (kein Eigenkapital) | " + " | ".join(mio(sopo[j]) if j in sopo else ""
                                                                             for j in J) + " |\n")
    L.append("Belege: Eigenkapital, Sonderrücklage und Jahresergebnis 2021–2025 S. 22, für 2021–2024 gleich der Bilanz "
             "(`JA2022` S. 10, `JA2024` S. 13); Rücklagen aus der Eröffnungsbilanz, aus ordentlichen und außerordentlichen "
             "Überschüssen sowie Sonderposten 2021–2024 aus der Bilanz (ebd.), 2025 aus S. 769 (Stand zu Beginn 2026); "
             "der frei verfügbare Teil der ordentlichen Rücklage steht nur auf S. 22, der Rest ist an finanziertes "
             "Anlagevermögen gebunden [R]. Die „darunter“-Zeilen und das Jahresergebnis ergeben zusammen das "
             "Eigenkapital [R]; "
             "Jahresergebnis 2026–2030 Ergebnisplan Zeile 22, S. 120; Rücklagen Ende 2026 S. 92. Der Jahresabschluss 2025 "
             "ist erstellt, aber noch nicht geprüft (S. 22).\n")
    L.append(f"- **Rechnung [R]:** Eigenkapital Ende 2025 ({teur(ek[2025])} TEUR), vermindert um die Haushaltsreste 2025 "
             f"({teur(reste)} TEUR, S. 92) und die geplanten Jahresergebnisse. Das ist dieselbe Rechnung, mit der die "
             "Verwaltung die ordentliche Rücklage von 19,7 Mio. EUR zu Beginn 2027 herleitet (S. 92; bestätigt mit "
             "Mitteilung vom 07.12.2026).")
    L.append(f"- **Variante Hochrechnung 2026:** Die Verwaltung erwartet für 2026 eine Ergebnisverbesserung von ca. "
             f"10,0 Mio. EUR (S. 92; bekräftigt in der Mitteilung des Amts für Finanzwesen vom 07.12.2026). "
             f"Dann bleiben Ende 2029 {mio(hoch[2029])} Mio. EUR; 2030 ist das Eigenkapital trotzdem aufgebraucht "
             f"({mio(hoch[2030])} Mio. EUR) [R]. Ohne Abzug der Haushaltsreste wären es Ende 2029 {mio(ohne[2029])} und "
             f"Ende 2030 {mio(ohne[2030])} Mio. EUR [R].")
    L.append(f"- **Was zuerst verbraucht wird:** Frei für den Haushaltsausgleich ist nur die ordentliche Rücklage von 19,7 "
             f"Mio. EUR zu Beginn 2027 (S. 92). Sie reicht nicht für den Fehlbetrag 2027 von {mio(-erg[2027])} Mio. EUR; es "
             f"fehlen {mio(fehl27)} Mio. EUR [R]. Danach werden die Fehlbeträge vorgetragen (§ 24 Abs. 1 KomHVO) und "
             "zehren das übrige Eigenkapital auf: das Basis-Reinvermögen (Rücklage aus der Eröffnungsbilanz, 48,1 Mio. "
             "EUR) und die Rücklage, die an finanziertes Anlagevermögen gebunden ist (S. 769). Diese Teile stehen nicht "
             "für den Ausgleich zur Verfügung, zählen aber zum Eigenkapital; erst wenn auch sie aufgezehrt sind, ist der "
             "Kreis überschuldet.")
    L.append("- **Sonderposten** (2024: 171,9 Mio. EUR, `JA2024` S. 13) sind Fördermittel und Zuschüsse, die über die "
             "Nutzungsdauer aufgelöst werden. Sie stehen in der Bilanz als eigener Posten neben dem Eigenkapital und "
             "schützen nicht vor Überschuldung.")
    L.append("- **Rechtslage.** § 98 Abs. 5 KVG LSA: „Die Kommune darf sich nicht überschulden. Sie ist überschuldet, wenn "
             "nach der Haushaltsplanung das Eigenkapital im Haushaltsjahr aufgebraucht wird oder in der Vermögensrechnung "
             "ein ‚Nicht durch Eigenkapital gedeckter Fehlbetrag‘ auszuweisen ist.“ (R-Q01, S. 59). Bei Überschuldung ist "
             "ein Haushaltskonsolidierungskonzept aufzustellen, auch wenn der Haushaltsausgleich erreicht wird (§ 100 "
             "Abs. 4, S. 61). Fehlt Eigenkapital, wird auf der Aktivseite der Posten „Nicht durch Eigenkapital gedeckter "
             "Fehlbetrag“ ausgewiesen (§ 24 Abs. 2 KomHVO).")
    L.append("- **Einordnung [KI]:** Formal greift § 98 Abs. 5 mit dem Haushaltsplan, der den Verzehr für sein "
             "Haushaltsjahr ausweist, nach heutiger Planung also spätestens mit dem HH 2030; angelegt ist er schon in "
             "der Finanzplanung 2027. Der Abstand Ende 2029 ist klein: Fehlbeträge, die um wenige Mio. EUR höher "
             "ausfallen (z. B. durch die nicht veranschlagten Zinsen für Kassenkredite, V3), ziehen die Überschuldung auf "
             "2029 vor. Umgekehrt fielen die Ist-Ergebnisse zuletzt besser aus als geplant: 2025 geplant 11,5 Mio. EUR "
             "Überschuss nach dem Nachtrag (S. 19), Ist 28,7 Mio. EUR (S. 22).\n")
    L.append("## 2 Faktencheck\n")
    L.append("| Aussage der Verwaltung | Zahlen im Plan | Bewertung |\n|---|---|---|")
    L.append(f"| „{TB['ek_s94'][2]}“ (S. 94) | Fehlbeträge 2026–2030 {mio(-summe)} Mio. EUR (S. 120) gegen Eigenkapital "
             f"{mio(ek[2025])} Mio. EUR Ende 2025 (S. 22). | Stimmt, ist aber zu schwach: Nach der eigenen Planung ist "
             "das Eigenkapital 2030 aufgebraucht [R]. |")
    L.append(f"| Haushaltsausgleich mit Rücklage „ab dem HHJ 2028 nicht mehr gegeben“ (S. 94) | Ordentliche Rücklage "
             f"19,7 Mio. EUR gegen Fehlbetrag 2027 {mio(-erg[2027])} Mio. EUR (S. 92, S. 120). | Zu spät angesetzt: "
             "Rechnerisch reicht die Rücklage schon 2027 nicht [R]; die Verwaltung räumt ein, dass sich für 2027 „kein "
             "Haushaltsausgleich darstellen“ lässt (Mitteilung 07.12.2026). |\n")
    atlas = {"id": "V4", "titel": "V4 – Eigenkapital und Überschuldung",
             "datei": "analysen/verbindlichkeiten_ruecklagen/V4_EIGENKAPITAL.md", "kernaussage": kern}

    def art(j):
        return "Ist" if j <= 2025 else ("Plan" if j <= 2027 else "Finanzplanung")
    b_ek = lambda j: "HH2027_T1 S. 22" if j <= 2025 else "[R] HH2027_T1 S. 22, S. 92, S. 120"
    ekd = {
        "einfuehrung": L[L.index("### Worum es geht\n") + 1].strip(),
        "kernaussage": blick,
        "serien": [
            {"name": "Eigenkapital 31.12.", "einheit": "Mio. EUR",
             "werte": [{"jahr": j, "wert": round(alle[j] / 1e6, 1), "art": art(j), "beleg": b_ek(j)} for j in J]},
            {"name": "Variante mit Hochrechnung 2026 (+10 Mio. EUR)", "einheit": "Mio. EUR",
             "werte": [{"jahr": j, "wert": round(hoch[j] / 1e6, 1), "art": art(j),
                        "beleg": "[R] HH2027_T1 S. 92"} for j in PL]},
            {"name": "Jahresergebnis", "einheit": "Mio. EUR",
             "werte": [{"jahr": j, "wert": round((jue[j] if j <= 2025 else erg[j]) / 1e6, 1), "art": art(j),
                        "beleg": "HH2027_T1 S. 22" if j <= 2025 else "HH2027_T1 S. 120"} for j in J]}],
        "ueberschuldung_ab": j_u, "eigenkapital_ende_2029": round(haupt[2029] / 1e6, 1),
        "summe_fehlbetraege_2026_2030": round(-summe / 1e6, 1),
        "rechtsgrundlage": "§ 98 Abs. 5 KVG LSA; § 100 Abs. 4 KVG LSA; § 24 Abs. 2 KomHVO",
    }
    return "\n".join(L), atlas, ekd



def main():
    if not DB.exists():
        sys.exit("DB fehlt: " + str(DB))
    sha = hashlib.sha256(DB.read_bytes()).hexdigest()
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    d = Daten(con)
    OUT.mkdir(exist_ok=True)
    textbelege(d)
    sv = sv_massnahmen(d)
    q = Quellen()
    vj = vorjahre(d, q, sv)
    schreibe_csv(sv, vj)
    v1, a1, v1d = bericht_v1(d, sha)
    v2, a2 = bericht_v2(d, sha, sv, v1d, vj)
    v3, a3, sd = bericht_v3(d, sha, v1d)
    v4, a4, ekd = bericht_v4(d, sha, q)
    (OUT_DIR / "V1_VERBINDLICHKEITEN_RUECKLAGEN.md").write_text(v1 + "\n", encoding="utf-8")
    (OUT_DIR / "V3_SCHULDENDIENST_VE.md").write_text(v3 + "\n", encoding="utf-8")
    (OUT_DIR / "V4_EIGENKAPITAL.md").write_text(v4 + "\n", encoding="utf-8")
    (OUT_DIR / "V2_SONDERVERMOEGEN.md").write_text(v2 + "\n", encoding="utf-8")
    readme = ["# T10 – Verbindlichkeiten, Rücklagen und Sondervermögen (HH 2027)\n",
              "Erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` (liest `db/haushalt.sqlite` "
              "nur lesend), die Vorjahrespläne 2024–2026 (`db/haushalt_2026.sqlite`, PDFs 2024/2025) und die "
              "Jahresabschlüsse 2023/2024 (PDF). Planstand Vorlage.\n",
              "| Datei | Inhalt |\n|---|---|",
              "| `V1_VERBINDLICHKEITEN_RUECKLAGEN.md` | Kreditschulden 2021–2030, Verbindlichkeiten (S. 768), ordentliche "
              "Rücklage (S. 92 gilt, S. 769 fehlerhaft), Sonderrücklage, Kassenlage, Faktencheck |",
              "| `V2_SONDERVERMOEGEN.md` | Sondervermögen Infrastruktur, Maßnahmen, Prüfung der These, Faktencheck, "
              "Vorjahresmodell |",
              "| `V3_SCHULDENDIENST_VE.md` | Tilgung, Zinsen 2021–2030 (Summe 2027–2030, Kassenkredite) und "
              "Verpflichtungsermächtigungen 2022–2027 |",
              "| `V4_EIGENKAPITAL.md` | Eigenkapital 2021–2030 und Überschuldung nach § 98 Abs. 5 KVG LSA |",
              "| `out/sv_massnahmen.csv` | Maßnahmen mit Sondervermögen je Jahr (Anlage 3) |",
              "| `out/vorjahresvergleich_modell.csv` | Vorjahresabgleich der Maßnahmen mit den Plänen 2024–2026 und dem "
              "1. Nachtrag 2026 |",
              "| `out/pruefungen.txt` | Abstimmungen und Textbelege |",
              "| `out/t10_atlas.json` | Kernaussagen für den Haushaltsatlas |\n",
              "Verweise: T9 A1 (Defizit, Rücklage), T9 A2 (Liquidität), T7 (Kreisumlage), `docs/06_RECHTSGRUNDLAGEN.md`.\n",
              "## Kernaussagen\n", "**V1:** " + a1["kernaussage"] + "\n", "**V2:** " + a2["kernaussage"] + "\n",
              "**V3:** " + a3["kernaussage"] + "\n",
              "**V4:** " + a4["kernaussage"] + "\n"]
    (OUT_DIR / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    (OUT / "t10_atlas.json").write_text(json.dumps(
        {"meta": {"thread": "T10", "planjahr": PJ, "planstand": PS, "dokument_id": DOK, "db_sha256": sha,
                  "kennzeichnung": "[R] Rechnung · [M] Modellrechnung · [These] These Christian · [KI] Einschätzung der KI"},
         "gesamt": {"hauptbefunde": [a1, a2, a3, a4]}, "schuldendienst": sd,
         "eigenkapital": ekd}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ok = all(p[1] for p in PRUEF)
    with open(OUT / "pruefungen.txt", "w", encoding="utf-8") as fh:
        fh.write(f"T10 Prüfungen – DB {sha[:12]} – {sum(p[1] for p in PRUEF)}/{len(PRUEF)} OK\n\n")
        for n, o, det in PRUEF:
            fh.write(f"{'OK  ' if o else 'FEHL'} {n}{' – ' + det if det else ''}\n")
    print(f"{sum(p[1] for p in PRUEF)}/{len(PRUEF)} Prüfungen OK")
    if not ok:
        for n, o, det in PRUEF:
            if not o:
                print("FEHL", n, det)
        sys.exit(1)


if __name__ == "__main__":
    main()
