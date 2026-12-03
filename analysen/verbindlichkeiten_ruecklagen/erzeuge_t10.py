#!/usr/bin/env python3
"""T10 – Verbindlichkeiten, Rücklagen und Bundes-Sondervermögen Infrastruktur (HH 2027).

Erzeugt aus db/haushalt.sqlite (nur lesend):
  V1_VERBINDLICHKEITEN_RUECKLAGEN.md   – Schulden, Verbindlichkeiten, Rücklagen, Sonderrücklage 2025–2030
  V2_SONDERVERMOEGEN.md                – Sondervermögen Infrastruktur im Plan und Prüfung der These Christians
  README.md                            – Übersicht
  out/sv_massnahmen.csv                – alle Maßnahmen mit Mitteln aus dem Sondervermögen (Anlage 3)
  out/vorjahresvergleich_modell.csv    – leeres Modell für den Abgleich mit Vorjahresplänen (E-007: noch keine Daten)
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


def schreibe_csv(sv):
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
    # Modell Vorjahresvergleich (leer bis zur Freigabe der Vorjahres-PDFs, E-007)
    with open(OUT / "vorjahresvergleich_modell.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["produkt", "massnahme", "bezeichnung", "sv_2026_2030_eur_hh2027", "planjahr_vergleich",
                    "planstand_vergleich", "dokument_id_vergleich", "seite_vergleich", "im_vorjahresplan_enthalten",
                    "auszahlungen_vorjahresplan_eur", "finanzierung_vorjahresplan", "eigenmittel_kredit_vorjahresplan_eur",
                    "foerdermittel_vorjahresplan_eur", "bemerkung"])
        for m in sv:
            for pj in (2024, 2025, 2026):
                w.writerow([m["produkt"], m["massnahme"], m["name"], f"{sum(m['sv'].values()):.2f}", pj,
                            "", "", "", "", "", "", "", "", "noch nicht erfasst (E-007)"])


# ------------------------------------------------------------------ Bericht V1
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
    pruefe("Ordentliche Rücklage S. 769 ≠ S. 92 (offener Widerspruch P-24, nur ausgewiesen)", round(diff_ord) == 4933900)
    sonst = {j: z25[j] - kred[j] for j in kred}
    pruefe("Finanzplan Zeile 25 2027 = 12.018,0 TEUR (S. 121)", z25[2027] == 12018000.0)

    L = []
    L.append("# V1 – Verbindlichkeiten, Rücklagen und Sonderrücklage 2025–2030\n")
    L.append(f"> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus "
             f"`db/haushalt.sqlite` (SHA-256 {sha[:12]}…). HH 2027, Planstand **Vorlage** (BV 062/2026, Kreistag "
             "09.12.2026). Keine Vorjahrespläne (E-007).\n>\n> **Belege:** „S.“ = PDF-Seite in `HH2027_T1` (Teil I); "
             "andere Dokumente mit Kennung (`HH2027_ANL3` = Anlage 3 Abwägung Kreisumlage, `HH2027_VORLAGE` = "
             "Beschlussvorlage). **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · "
             "**[KI]** = Einschätzung der KI, keine Feststellung.\n")
    L.append("## Kernaussage\n")
    L.append(f"Die Kreditschulden des Landkreises sinken bis Ende 2026 auf {mio(stand[2026])} Mio. EUR und steigen dann "
             f"nach Plan bis 2030 auf {mio(stand[2030])} Mio. EUR, also um {mio(stand[2030] - stand[2025])} Mio. EUR "
             f"gegenüber Ende 2025; der Höchststand liegt 2029 bei {mio(stand[2029])} Mio. EUR [R] (S. 36, S. 94). Zusätzlich rechnet der Plan ab 2028 mit Kassenkrediten, weil der "
             f"Finanzmittelbestand bis 2030 auf {mio(fmb[2030])} Mio. EUR fällt (S. 122). Beide Rücklagen sind Ende 2026 "
             "nahezu verbraucht: Die Sonderrücklage für Investitionen sinkt von 24,6 auf 2,2 Mio. EUR, weil sie die aus "
             "2025 übertragenen Investitionen bezahlt (S. 92). Für die ordentliche Rücklage nennt der Plan zwei "
             f"verschiedene Stände zum Jahresbeginn 2027, {teur(ord92)} TEUR (S. 92) und {teur(rl['ord'][1])} TEUR "
             f"(S. 769); die Differenz von {teur(diff_ord)} TEUR ist ungeklärt.\n")

    L.append("## 1 Kreditschulden (Investitionskredite)\n")
    L.append("| TEUR | Ist 2021 | Ist 2022 | Ist 2023 | Ist 2024 | Ist 2025 | Plan 2026 | Plan 2027 | 2028 [R] | "
             "2029 [R] | 2030 |\n|---|" + "---:|" * 10)
    L.append("| Schuldenstand 31.12. | 47.771,2 | 48.624,7 | 48.897,4 | 45.241,6 | 42.108,1 | 38.878,1 | 47.323,6 | "
             f"{teur(stand[2028])} | {teur(stand[2029])} | {teur(stand[2030])} |")
    L.append("| Kreditaufnahme | | | | | 2.000,0 | – | 11.745,5 | 16.773,7 | 16.787,1 | 648,2 |")
    L.append("| Tilgung | 3.795,0 | 3.764,3 | 3.727,3 | 3.655,8 | 3.133,5 | 3.230,0 | 3.300,0 | 3.750,0 | 4.350,0 | "
             "4.140,0 |\n")
    L.append("Belege: Stände 2021–2027, Tilgung bis 2027 und Euro je Einwohner S. 36; Tilgung 2028–2030 S. 37; "
             "Kreditaufnahme 2027–2030 `HH2027_ANL3` S. 14; Kredit 2025 S. 20; Stand 2030 S. 94. 2028 und 2029 sind "
             "fortgeschrieben [R]; die Fortschreibung trifft den Stand 2030 auf S. 94 genau.\n")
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

    L.append("## 3 Ordentliche Rücklage – zwei Stände für denselben Stichtag\n")
    L.append("| TEUR | Vorbericht S. 92 | Rücklagenübersicht S. 769 |\n|---|---:|---:|")
    L.append(f"| Stand 31.12.2025 / Beginn 2026 | 36.485,6 | {teur(rl['ord'][0])} |")
    L.append("| + Zuführung Ergebnis 2025 | +26.950,2 | keine Herleitung |")
    L.append("| − Haushaltsreste Ergebnishaushalt 2025 | −5.657,4 | |")
    L.append("| − Ausgleich Ergebnisplan 2026 | −38.112,3 | |")
    L.append(f"| **voraussichtlich 31.12.2026 / Beginn 2027** | **{teur(ord92)}** | **{teur(rl['ord'][1])}** |")
    L.append(f"| Differenz [R] | | {teur(diff_ord, True)} |\n")
    L.append("Beide Werte gelten für denselben Stichtag und dieselbe Rücklage. S. 769 versieht den Wert mit der Fußnote "
             "„stehen zum Haushaltsausgleich zur Verfügung“. Die Beschlussvorlage nennt 19,6 Mio. EUR „gemäß "
             "Jahresabschluss 2025“ (`HH2027_VORLAGE` S. 1), das entspricht dem Wert von S. 92. Welcher Stand gilt, "
             "entscheidet Christian (P-24); dieser Bericht löst den Widerspruch nicht auf.\n")
    L.append("Bilanzwerte (S. 22): Rücklagen 2021 bis 2025 26,6 · 31,6 · 32,9 · 31,2 · 36,5 Mio. EUR; der "
             "Jahresüberschuss 2025 von 28,7 Mio. EUR teilt sich auf in 26.950,2 TEUR für die ordentliche Rücklage und "
             "1.746,8 TEUR für die Sonderrücklage (S. 92) [R].\n")

    L.append("## 4 Sonderrücklage für Investitionen\n")
    L.append("| TEUR | Betrag |\n|---|---:|")
    L.append("| Stand 31.12.2025 | 24.638,3 |\n| + Zuführung Jahresergebnis 2025 | +1.746,8 |")
    L.append("| − Finanzierung Haushaltsermächtigungen netto aus 2025 | −22.788,2 |")
    L.append("| − Finanzierung Investitionen 2026 | −1.428,7 |\n| **= voraussichtlich 31.12.2026** | **2.168,2** |\n")
    L.append("Belege S. 92, gleich auf S. 769. Die 2.168,2 TEUR werden 2027 vollständig für Investitionen eingesetzt "
             "(S. 35, `HH2027_ANL3` S. 14); danach stehen „Mittel aus der Sonderrücklage für Investitionen … nicht mehr "
             "zur Verfügung“ (`HH2027_ANL3` S. 14). Der hohe Bestand Ende 2025 erklärt sich aus den hohen übertragenen "
             "Ermächtigungen (S. 25): 51.286,6 TEUR investive Ermächtigungen wurden nach 2026 übertragen (S. 20).\n")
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

    L.append("## 6 Faktencheck\n")
    L.append("| Aussage der Verwaltung | Zahlen im Plan | Bewertung |\n|---|---|---|")
    L.append("| „Der Bestand der Rücklage beträgt gemäß Jahresabschluss 2025 19,6 Mio. EUR.“ (`HH2027_VORLAGE` S. 1) | "
             "Laut Jahresabschluss 2025 (S. 22, S. 92) 36,5 Mio. EUR zum 31.12.2025; 19,7 Mio. EUR ist der "
             "voraussichtliche Stand Ende 2026 nach Ausgleich 2026 (S. 92); S. 769 nennt 24,6 Mio. EUR. | Ungenau "
             "(Stichtag falsch bezeichnet); dritter Wert ungeklärt (P-19, P-24). |")
    L.append("| „Mittel aus der Sonderrücklage für Investitionen stehen nicht mehr zur Verfügung.“ (`HH2027_ANL3` S. 14) "
             "| Bestand Ende 2026 2.168,2 TEUR, 2027 vollständig eingesetzt (S. 35, S. 92). | Stimmt ab 2028. Fußnote "
             "S. 769 („zum Haushaltsausgleich“) widerspricht dem Einsatz für Investitionen. |")
    L.append(f"| „Neuverschuldung von 27.184,5 TEUR“ bis 2030 (S. 94) | Fortschreibung aus Kreditaufnahme "
             f"(`HH2027_ANL3` S. 14) und Tilgung (S. 37) ergibt {teur(stand[2030] - stand[2025])} TEUR [R]. | Stimmt. "
             "Kassenkredite kommen hinzu und sind darin nicht enthalten. |")
    L.append("| „Die Liquidität war über das gesamte Haushaltsjahr gesichert“ (2025, S. 20) | Bestand Ende 2025 "
             "109.185,2 TEUR (S. 122), davon ca. 80 % gebunden (S. 35). | Stimmt für 2025. |")
    L.append("")
    L.append("## 7 Offene Fragen an die Verwaltung\n")
    L.append(f"1. Welcher Stand der ordentlichen Rücklage gilt zu Beginn 2027: {teur(ord92)} TEUR (S. 92) oder "
             f"{teur(rl['ord'][1])} TEUR (S. 769)? Woraus ergibt sich die Differenz von {teur(diff_ord)} TEUR?")
    L.append("2. Steht die Sonderrücklage von 2.168,2 TEUR für den Haushaltsausgleich (S. 769) oder für Investitionen "
             "2027 (S. 35) zur Verfügung?")
    L.append(f"3. Was enthält Zeile 25 des Finanzplans 2029 über die Kreditaufnahme hinaus ({teur(sonst[2029])} TEUR)?")
    L.append("4. Wie wird 2026 „erwirtschaftete Abschreibung“ von 3.303,9 TEUR bei einem Fehlbetrag von 38,1 Mio. EUR "
             "begründet?\n")
    atlas = {"id": "V1", "titel": "V1 – Verbindlichkeiten, Rücklagen und Sonderrücklage",
             "datei": "analysen/verbindlichkeiten_ruecklagen/V1_VERBINDLICHKEITEN_RUECKLAGEN.md",
             "kernaussage": L[L.index("## Kernaussage\n") + 1].strip()}
    return "\n".join(L), atlas, dict(stand=stand, fmb=fmb)


# ------------------------------------------------------------------ Bericht V2
def bericht_v2(d, sha, sv, v1):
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
    rest = 56.7e6 - sv_sum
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

    L = []
    L.append("# V2 – Bundes-Sondervermögen Infrastruktur im Haushalt 2027\n")
    L.append(f"> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus "
             f"`db/haushalt.sqlite` (SHA-256 {sha[:12]}…). HH 2027, Planstand **Vorlage**. Kein Abgleich mit "
             "Vorjahresplänen (E-007); das Vergleichsmodell liegt bereit (`out/vorjahresvergleich_modell.csv`).\n>\n"
             "> **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[These]** = "
             "These von Christian (Bewertung, keine Feststellung) · **[KI]** = Einschätzung der KI.\n")
    L.append("## Kernaussage\n")
    L.append(f"Der Landkreis erhält 56,7 Mio. EUR aus dem Infrastruktur-Sondervermögen des Bundes; im "
             f"Investitionsprogramm 2026–2030 sind davon {mio(sv_sum)} Mio. EUR für {sum(1 for m in sv if bund(m))} Maßnahmen eingeplant, "
             f"{mio(rest)} Mio. EUR sind noch frei [R] (S. 94, Anlage 3 S. 106–112). Der Plan belegt einen Teil von "
             f"Christians These: Mindestens {len(vor26)} Maßnahmen führen laut Plan schon vor 2026 Kosten, bei {len(ueber)} davon decken "
             f"die Bundesmittel auch vorher veranschlagte Kosten von zusammen {teur(ueber_sum)} TEUR [R], und bei "
             f"{len(voll)} Maßnahmen trägt das Sondervermögen die gesamten Kosten. Mit dem Nachtrag 2026, der die ersten "
             "Straßenbaumaßnahmen aus dem Sondervermögen brachte, sank die Kreditaufnahme 2026 um 9,6 Mio. EUR "
             "(S. 21–22, S. 110–112); einen ausdrücklichen Zusammenhang nennt der Vorbericht nicht. Dass dadurch "
             "Sozialausgaben finanziert werden, steht so in keinem Dokument; der Weg dahin läuft über die gemeinsame "
             "Kasse und ist nur mittelbar zu zeigen. Ob die Maßnahmen schon in früheren Plänen standen, lässt sich erst "
             "mit den Vorjahres-PDFs prüfen.\n")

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
    L.append("Die These hat drei Teile. Der Plan 2027 allein erlaubt folgende Aussagen:\n")
    L.append("### 3.1 Vor 2026 laufende oder geplante Vorhaben im Sondervermögen – **im Plan belegt, teilweise**\n")
    L.append("Fakten:")
    L.append("- **SekS Leuna:** Laufzeit „gesamt 2025–2029“, Gesamtkosten 8.000,0 TEUR, beantragt aus dem "
             "Sondervermögen 8.000,0 TEUR (S. 31). In Anlage 3 fließen 2026 schon 150,0 TEUR Bundesmittel ohne "
             "Auszahlung, 2027 1.175,0 TEUR bei 825,0 TEUR Auszahlung (S. 107). Über 2026–2029 stehen 8.000,0 TEUR "
             "Bundesmittel 7.500,0 TEUR Auszahlungen gegenüber; da die Laufzeit 2025 beginnt, betreffen die 500,0 TEUR Differenz "
             "Ausgaben, die schon 2025 veranschlagt waren [R].")
    L.append("- **Burg-Gymnasium Wettin, Kunsttrakt:** Gesamtkosten 1.200,0 TEUR, Auszahlung ab 2026 nur noch "
             "250,0 TEUR, Bundesmittel 2026 aber 1.200,0 TEUR, „Zuschuss“ −950,0 TEUR (S. 107). Das Objekt läuft unter "
             "„Burg-Gymnasium Wettin 2015 - 2026“. 950,0 TEUR der Kosten stehen nicht mehr im Programm ab 2026, waren "
             "also vorher veranschlagt (bezahlt oder als Ermächtigung übertragen), und werden nun aus dem "
             "Sondervermögen gedeckt [R].")
    L.append("- **Brücke über die Luppe (K 2177):** Laufzeit „gesamt 2023–2027“, 1.426,8 TEUR; 1.280,0 TEUR (90 %) "
             "kommen aus dem Sondervermögen (S. 34). Die übrigen 146,8 TEUR fielen vor 2026 an und blieben beim Landkreis [R].")
    L.append(f"- **Vollfinanzierung:** Bei {len(voll)} Maßnahmen ({'; '.join(m['name'] for m in voll)}) "
             "entsprechen die eingeplanten Bundesmittel den gesamten Kosten (S. 31, S. 106–107). Ein Eigenanteil des Landkreises "
             "ist dort nicht vorgesehen.")
    L.append("\nGegenbefund:")
    L.append(f"- Die sechs Straßenmaßnahmen von 2026 (K 2064, K 2065, K 2110, K 2149, K 2150, K 2272) kamen laut "
             "Vorbericht mit dem Nachtrag 2026 als „bisher nicht veranschlagte Auszahlungen … im Bereich Straßenbau“ "
             f"hinzu (S. 21), fünf davon mit Kreistagsbeschluss 917/26 (S. 110–112). Sie sind zu "
             f"{fz(100 * tb26_s / tb26_a, 0)} % aus dem Sondervermögen finanziert ({teur(tb26_s)} von {teur(tb26_a)} "
             "TEUR) [R], der Rest aus eigenen Mitteln. Gegenüber dem Haushalt 2026 waren sie also neu.")
    L.append("- FTZ-Funktionsgebäude (ab 2027) und Hallenbeleuchtung Landsberg (2027) beginnen laut Plan erst mit "
             "dem Sondervermögen; SekS Wallwitz läuft laut Plan 2026–2029 (S. 31).")
    L.append("\nAuffälligkeit:")
    L.append(f"- **SekS Wallwitz, Sporthalle:** Laufzeit „gesamt 2026–2029“, Gesamtkosten 5.500,0 TEUR, alles aus dem "
             f"Sondervermögen beantragt (S. 31). Anlage 3 zeigt 2026–2030 nur {teur(sum(ww['ausz'].values()))} TEUR "
             f"Auszahlungen, 2029 0,0 TEUR, aber 5.500,0 TEUR Bundesmittel (S. 107). {teur(ww_diff)} TEUR Bundesmittel "
             "stehen keiner Auszahlung im Programm gegenüber [R]. Vor 2026 kann der Betrag nach der Laufzeit nicht "
             "veranschlagt sein; die Ursache ist offen (Frage an die Verwaltung).")
    L.append("\nOffen: Ob die Maßnahmen in früheren Haushalten oder Finanzplanungen mit Eigenmitteln oder Krediten "
             "vorgesehen waren, zeigt nur der Abgleich mit den Plänen 2024–2026. Das Modell dafür steht bereit (Abschnitt 6).\n")

    L.append("### 3.2 Entlastung des Kreishaushalts – **im Finanzhaushalt belegt**\n")
    L.append("Fakten:")
    L.append("- Mit dem Nachtrag 2026 wurden die Bauinvestitionen (Budget 99-4) um 10.905,3 TEUR entlastet, die "
             "Kreditaufnahme um 9.622,0 TEUR und die Verpflichtungsermächtigungen um 9.125,3 TEUR gesenkt (S. 22), "
             "obwohl gleichzeitig neue Straßenbaumaßnahmen dazukamen (S. 21). 2026 ist nach dem Nachtrag kein "
             "Kommunalkredit mehr eingeplant (`HH2027_ANL3` S. 14).")
    L.append("- Ein Teil der Bundesmittel deckt Ausgaben, die vor 2026 mit eigenen Mitteln veranschlagt waren "
             f"(Leuna, Wettin, zusammen {teur(ueber_sum)} TEUR [R]). Dieses Geld fließt in die "
             "Kasse zurück bzw. bleibt dort.")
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
    L.append("- Transferaufwendungen steigen von 198,1 Mio. EUR (2026) auf 216,5 Mio. EUR (2030) (S. 120).")
    L.append("- Die Rücklagenübersicht erklärt auch die Sonderrücklage für Investitionen als „zum Haushaltsausgleich "
             "zur Verfügung“ stehend (S. 769, V1 Abschnitt 4).")
    L.append("\n[KI] Rechtlich dürfen Investitionskredite und Investitionszuweisungen nicht für laufende Ausgaben "
             "eingesetzt werden (§ 108 Abs. 1 KVG LSA, `docs/06` Abschnitt 5.4, hier Abschnitt 5); auch die Sonderrücklage "
             "steht nach `docs/06` Abschnitt 5.3 nicht für den Haushaltsausgleich zur Verfügung. Der Kreis hat aber nur eine Kasse: Jeder Euro Bundesmittel, der eigene "
             "Mittel oder Kredite ersetzt, lässt den Finanzmittelbestand später ins Minus laufen und verschiebt den "
             "Zeitpunkt der Kassenkredite, aus denen dann auch die laufenden Fehlbeträge bezahlt werden. In diesem "
             "Sinn ist die These plausibel. Dass gezielt eigene Investitionen zugunsten von Sozialausgaben gestrichen "
             "werden, lässt sich aus dem Plan 2027 nicht belegen. Der Rückgang der Investitionen ab 2029 ist "
             "dokumentiert, die Ursache nennt der Plan mit der Finanzlage allgemein.\n")

    L.append("### 3.4 Ergebnis\n")
    L.append("| Teil der These | Stand | Belege |\n|---|---|---|")
    L.append("| Früher geplante Vorhaben laufen über das Sondervermögen | teilweise belegt (Leuna, Wettin, "
             "Luppe); Straßenbau 2026 war neu; Wallwitz: 372,0 TEUR ungeklärt | S. 21, 31, 34, 107 |")
    L.append("| Eigenmittel werden frei, Haushalt wird entlastet | belegt für Kredite und Kasse; nicht für den "
             "Ergebnishaushalt | S. 22, 107, `HH2027_ANL3` S. 14 |")
    L.append("| Mehr Sozialausgaben zu Lasten eigener Investitionen über Bundesschulden | nicht direkt belegt; "
             "über die gemeinsame Kasse mittelbar plausibel | S. 120–122, 769, `HH2027_ANL3` S. 20 |")
    L.append("| Vorjahresplanung der Maßnahmen | offen bis zur Freigabe der Vorjahres-PDFs (E-007) | – |\n")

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
    L.append("| Maßnahmen werden als Investitionen 2027 dargestellt (S. 31–34) | Leuna „gesamt 2025–2029“, Luppe "
             "„gesamt 2023–2027“, Wettin-Erstattung 950,0 TEUR für Ausgaben vor 2026. | Darstellung als neue "
             "Vorhaben trifft auf diese Maßnahmen nicht zu; der Vorbericht nennt die frühere Laufzeit aber offen. |\n")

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
             "(§ 9 Abs. 1 Satz 2 Infra-SVG). Den Beginn nennt der Plan auch hier nicht.\n")
    L.append("## 6 Vorjahresvergleich (Modell, noch ohne Daten)\n")
    L.append("Nach Freigabe der Vorjahres-PDFs (E-007) wird für jede Maßnahme aus Abschnitt 2 geprüft:\n")
    L.append("1. Stand die Maßnahme im Investitionsprogramm 2024, 2025 oder 2026 (Ursprungsplan und Nachtrag)?")
    L.append("2. Mit welchen Auszahlungen und welcher Finanzierung (Eigenmittel, Kredit, Sonderrücklage, andere "
             "Fördermittel)?")
    L.append("3. Welche eigenen Mittel ersetzt das Sondervermögen also gegenüber dem Vorjahresplan [R]?")
    L.append("4. Welche Maßnahmen sind gegenüber den Vorjahresplänen weggefallen oder nach hinten geschoben?\n")
    L.append("Die Tabelle `out/vorjahresvergleich_modell.csv` enthält dafür je Maßnahme und Vorjahr eine leere Zeile "
             "mit Belegfeldern (Dokument, Seite).\n")
    atlas = {"id": "V2", "titel": "V2 – Bundes-Sondervermögen Infrastruktur",
             "datei": "analysen/verbindlichkeiten_ruecklagen/V2_SONDERVERMOEGEN.md",
             "kernaussage": L[L.index("## Kernaussage\n") + 1].strip()}
    return "\n".join(L), atlas


def main():
    if not DB.exists():
        sys.exit("DB fehlt: " + str(DB))
    sha = hashlib.sha256(DB.read_bytes()).hexdigest()
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    d = Daten(con)
    OUT.mkdir(exist_ok=True)
    textbelege(d)
    sv = sv_massnahmen(d)
    schreibe_csv(sv)
    v1, a1, v1d = bericht_v1(d, sha)
    v2, a2 = bericht_v2(d, sha, sv, v1d)
    (OUT_DIR / "V1_VERBINDLICHKEITEN_RUECKLAGEN.md").write_text(v1 + "\n", encoding="utf-8")
    (OUT_DIR / "V2_SONDERVERMOEGEN.md").write_text(v2 + "\n", encoding="utf-8")
    readme = ["# T10 – Verbindlichkeiten, Rücklagen und Sondervermögen (HH 2027)\n",
              "Erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` (liest `db/haushalt.sqlite` "
              "nur lesend). Planstand Vorlage, keine Vorjahresdaten (E-007).\n",
              "| Datei | Inhalt |\n|---|---|",
              "| `V1_VERBINDLICHKEITEN_RUECKLAGEN.md` | Kreditschulden 2021–2030, Verbindlichkeiten (S. 768), ordentliche "
              "Rücklage (Widerspruch S. 92/S. 769), Sonderrücklage, Kassenlage, Faktencheck |",
              "| `V2_SONDERVERMOEGEN.md` | Sondervermögen Infrastruktur, Maßnahmen, Prüfung der These, Faktencheck, "
              "Vorjahresmodell |",
              "| `out/sv_massnahmen.csv` | Maßnahmen mit Sondervermögen je Jahr (Anlage 3) |",
              "| `out/vorjahresvergleich_modell.csv` | leeres Vergleichsmodell für die Pläne 2024–2026 |",
              "| `out/pruefungen.txt` | Abstimmungen und Textbelege |",
              "| `out/t10_atlas.json` | Kernaussagen für den Haushaltsatlas |\n",
              "Verweise: T9 A1 (Defizit, Rücklage), T9 A2 (Liquidität), T7 (Kreisumlage), `docs/06_RECHTSGRUNDLAGEN.md`.\n",
              "## Kernaussagen\n", "**V1:** " + a1["kernaussage"] + "\n", "**V2:** " + a2["kernaussage"] + "\n"]
    (OUT_DIR / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    (OUT / "t10_atlas.json").write_text(json.dumps(
        {"meta": {"thread": "T10", "planjahr": PJ, "planstand": PS, "dokument_id": DOK, "db_sha256": sha,
                  "kennzeichnung": "[R] Rechnung · [These] These Christian · [KI] Einschätzung der KI"},
         "gesamt": {"hauptbefunde": [a1, a2]}}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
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
