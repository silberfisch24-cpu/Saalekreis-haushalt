"""Liest den Haushalt 2026 der Stadt Halle (Saale) aus den PDFs und schreibt daten/*.csv für baue_db.py (T41).

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/hal/erfassen.py
Fehlen die PDFs oder sind PDFs, Skript und einstufung.csv unverändert (stand.txt), endet das Skript ohne Änderung mit Exit 0.
Keine Rechnung und keine Schätzung: Jeder Wert steht gedruckt auf der angegebenen PDF-Seite. Eigene Zuordnungen: einstufung.csv
und die Listen FREIGABE/NORM unten. Regeln: ../README.md.
"""
import csv, hashlib, pathlib, re, subprocess, sys

HIER = pathlib.Path(__file__).resolve().parent
REPO = HIER.parents[2]
PDF = pathlib.Path("/mnt/project-files/vergleichskreise/halle")
AUS = HIER / "daten"
URL = "https://halle.de/fileadmin/Binaries/Verwaltung/Stadtpolitik_und_Ortsrecht/Haushalt/"
B1, B2, HKK, NT, BEK, BEI, LVWA, STALA = ("HAL_HH2026_BAND1", "HAL_HH2026_BAND2", "HAL_HH2026_HKK", "HAL_NT2026", "HAL_NT2026_BEK",
                                   "HAL_HH2026_BEITRITT", "HAL_HH2026_LVWA", "STALA_6A102_2024_12")
DATEI = {B1: PDF / "HHPLAN_2026_Band_I_050626.pdf", B2: PDF / "HaushaltsPlan_2026_Band_II_neu.pdf",
         HKK: PDF / "HHkonsolidierungskonzept_2026_ueberarb_nach_SR_25.03.2026.pdf",
         NT: PDF / "Nachtragshaushaltssatzung_und_Nachtragshaushaltplan_2026.pdf",
         BEK: PDF / "OEffentliche_Bekanntmachung_Nachtragshaushaltssatzung_2026.pdf",
         BEI: REPO / "raw/pdf/vergleich/Halle_HH2026_Beitrittsbeschluss-Vorlage.pdf",
         LVWA: REPO / "raw/pdf/vergleich/Halle_HH2026_LVwA-Verfuegung-2026-05-04.pdf",
         STALA: PDF.parent / "gemeinsam/6A102_06_2024_A.pdf"}
FASSUNG, NACHTRAG, STICHTAG = "Neufassung", "Nachtrag1", "2024-12-31"
ART = {2024: "Ist", 2025: "Ansatz", 2026: "Ansatz", 2027: "Finanzplanung", 2028: "Finanzplanung", 2029: "Finanzplanung"}
NEGATIV = {"Ergebnisplan": {*range(10, 18), 20, 24}, "Finanzplan": {*range(9, 16), 20, 21, 22, 26}, "Investition": set(range(9, 16))}
ZAHL = r"-?\d{1,3}(?:\.\d{3})*|-"
T = {}                                               # dokument_id → Seitentexte
tab = {}                                             # Tabelle → Zeilen


def neu(tabelle, **werte):
    tab.setdefault(tabelle, []).append({k: "" if v is None else v for k, v in werte.items()})


def ganz(druck):
    """'-1.234' oder '1.234-' (Nachtrag) → -1234"""
    d = druck.strip()
    n = int(re.sub(r"\D", "", d) or 0)
    return -n if d.startswith("-") or d.endswith("-") else n


def wert(fassung, plan, ebene, schluessel, zeile, bez, jahr, art, druck, dok, seite):
    if druck == "-":
        return
    b = ganz(druck)
    if zeile in NEGATIV[plan]:
        b = -b
    neu("wert", haushaltsjahr=2026, fassung=fassung, plan=plan, ebene=ebene, schluessel=schluessel, zeile_nr=zeile, bezeichnung=bez, jahr=jahr,
        wertart=art, betrag_eur=b, betrag_druck=druck, dokument_id=dok, pdf_seite=seite)


def flach(s):
    """Zellentext in einer Zeile; Trennstriche am Zeilenende werden aufgelöst."""
    s = (s or "").replace("\xad", "-")
    s = re.sub(r"-\n(?=[a-zäöüß])(?!und |oder |bzw)", "", s)
    return re.sub(r"\s+", " ", re.sub(r"-\n", "-", s)).strip()


def saeubern(t):
    aus = []
    for z in t.split("\n"):
        s = z.strip()
        if not s or s.startswith("Mandant:") or re.match(r"^8000(\s+E76)?$|^20\d\d$|^\d{1,4}$|^Seite \d+ von \d+$", s):
            continue
        aus.append(re.sub(r"\s{2,}", "  ", s.replace("\xad", "-")))
    return "\n".join(aus)


# ---------------------------------------------------------------- Teilpläne
def planzeilen(text, spalten):
    """Musterzeilen einer Planseite: (Zeile, Bezeichnung, [Druckwerte]). Umbrochene Zahlen stehen eine Zeile tiefer."""
    zeilen, aus = text.split("\n"), []
    muster = re.compile(r"^\s*(\d{1,2})\s+(?:[+\-=]\s)?\s*(\D.*?)\s{2,}((?:(?:" + ZAHL + r")\s*){" + str(spalten) + r"})$")
    for i, z in enumerate(zeilen):
        m = muster.match(z)
        if not m:
            kopf = re.match(r"^\s*(\d{1,2})\s+(?:[+\-=]\s)?\s*(\D.*?)\s{2,}(?=-?\d)", z)
            if not kopf or i + 1 >= len(zeilen):
                continue
            finde = lambda s, ab=0: [(x.end(), x.group()) for x in re.finditer(r"(?<=\s)-?\d[\d.]*(?=\s|$)", s) if x.start() >= ab]
            alle = sorted(finde(z, kopf.end() - 1) + finde(zeilen[i + 1]))
            if len(alle) != spalten or re.match(r"^\s*\d", zeilen[i + 1]):
                continue
            aus.append((int(kopf[1]), kopf[2].strip(), [v for _, v in alle]))
            continue
        w = re.findall(ZAHL, m[3])
        tief = re.findall(r"\d{1,3}(?:\.\d{3})+", zeilen[i + 1]) if i + 1 < len(zeilen) else []
        if "-" in w and len(tief) == w.count("-"):   # Minuszeichen oben, Betrag darunter
            it = iter(tief)
            w = ["-" + next(it) if x == "-" else x for x in w]
        aus.append((int(m[1]), m[2].strip(), w))
    return aus


def codes(text):
    kopf = re.split(r"Teil(?:ergebnis|finanz)plan|Gesamt(?:ergebnis|finanz)plan|\n\s+Ergebnis\s+Ansatz", text)[0]
    return [(a, b) for a, b in re.findall(r"^[ \t]*(1\.\d{5}|26_\S+|\d{4}\S*)[ \t]{2,}(\S.*?)[ \t]*$", kopf, re.M) if b != "E76"]


def ergebnisplaene():
    """Gesamtpläne, Geschäftsbereiche und Produkte aus Band I. Rückgabe: {Produkt: (Name, GB, Zuständig, Seite)}"""
    produkte = {}
    for plan, seiten in (("Ergebnisplan", [125]), ("Finanzplan", [126, 127])):
        for s in seiten:
            for z, bez, w in planzeilen(T[B1][s - 1], 6):
                for j, d in zip(ART, w):
                    wert(FASSUNG, plan, "gesamt", "gesamt", z, bez, j, ART[j], d, B1, s)
    for s, t in enumerate(T[B1], 1):
        c = codes(t)
        if s < 128 or not c:
            continue
        gb = c[0][0]
        if "Teilergebnisplan" in t and (c[-1][0] == gb or c[-1][0].startswith("1.")):
            ist_gb = c[-1][0] == gb
            if ist_gb:
                neu("teilhaushalt", haushaltsjahr=2026, th_nr=gb, bezeichnung=c[-1][1], dokument_id=B1, pdf_seite=s)
            else:
                amt = [b for a, b in c if a.startswith("26_") and not b.startswith("Fachbereiche des")]
                produkte[c[-1][0]] = (c[-1][1], gb, " / ".join(amt[1:]) or amt[0], s)
            for z, bez, w in planzeilen(t, 6):
                for j, d in zip(ART, w):
                    wert(FASSUNG, "Ergebnisplan", "teilhaushalt" if ist_gb else "produkt", gb if ist_gb else c[-1][0][2:], z, bez, j, ART[j], d, B1, s)
        elif "A. Zahlungsübersicht" in t and len(c) == 1:
            finanz_gb(FASSUNG, B1, s, gb, 7)
    return produkte


def finanz_gb(fassung, dok, s, gb, spalten):
    """Teilfinanzplan A eines Geschäftsbereichs: erst laufende Verwaltung (Finanzplan 1–16), dann Investitionen (1–16)."""
    plan, letzte = "Finanzplan", 0
    while True:
        t = T[dok][s - 1]
        zeilen = planzeilen(t, spalten) if dok == B1 else nachtragszeilen(t)
        for z, bez, w in zeilen:
            if z <= letzte:
                plan = "Investition"
            letzte = z
            if dok == NT:
                wert(fassung, plan, "teilhaushalt", gb, z, bez, 2026, "Ansatz", w[2], dok, s)
                continue
            for j, d in zip(ART, w):
                wert(fassung, plan, "teilhaushalt", gb, z, bez, j, ART[j], d, dok, s)
            if plan == "Investition" and ganz(w[6]):
                wert(fassung, plan, "teilhaushalt", gb, z, bez, 2026, "VE", w[6], dok, s)
        s += 1
        n = T[dok][s - 1]
        if codes(n) or "Teilfinanzplan" not in n or "Ein- und Auszahlungsarten" not in n:
            return


def nachtragszeilen(t):
    r = r"^\s*(\d{1,2})\s+(?:[+\-=]\s)?\s*(\D.*?)\s{2,}([\d.]+-?)\s+([\d.]+-?)\s+([\d.]+-?)(?:\s+[\d.]+-?)*\s*$"
    return [(int(a), b.strip(), [c, d, e]) for a, b, c, d, e in re.findall(r, t, re.M)]


def nachtrag():
    neunum = {32: 28, 33: 29, 34: 30}                # Nachtrag zählt Liquiditätsreserven mit, Muster siehe positionen.csv
    for s, plan in ((45, "Ergebnisplan"), (46, "Finanzplan"), (47, "Finanzplan")):
        for z, bez, w in nachtragszeilen(T[NT][s - 1]):
            if plan == "Finanzplan" and z > 27:
                z = neunum.get(z)
            if z:
                wert(NACHTRAG, plan, "gesamt", "gesamt", z, bez, 2026, "Ansatz", w[2], NT, s)
    for s in range(48, len(T[NT]) + 1):
        c = codes(T[NT][s - 1])
        if len(c) != 1:
            continue
        if "Teilergebnisplan" in T[NT][s - 1]:
            for z, bez, w in nachtragszeilen(T[NT][s - 1]):
                wert(NACHTRAG, "Ergebnisplan", "teilhaushalt", c[0][0], z, bez, 2026, "Ansatz", w[2], NT, s)
        elif "Teilfinanzplan" in T[NT][s - 1]:
            finanz_gb(NACHTRAG, NT, s, c[0][0], 3)
    for nr, name, w in re.findall(r"^\s*(8\.\d{8})\s+(\S.*?)\s{2,}(-?[\d.]+(?:\s+-?[\d.]+)+)\s*$", T[NT][7], re.M):
        ein = "Zuweisungen" in name
        wert(NACHTRAG, "Investition", "massnahme", nr, 8 if ein else 15, name, 2026, "Ansatz", ("" if ein else "-") + w.split()[0], NT, 8)
    for g, titel, s1, s2 in (("1", "Erläuterungen zum Nachtragshaushalt", 7, 7), ("2–4", "Veränderungen Finanzplan und Verpflichtungsermächtigungen", 8, 10)):
        abschnitt(NACHTRAG, "Vorbericht", g, titel, "\n".join(saeubern(x) for x in T[NT][s1 - 1:s2]), NT, s1, s2)


# ---------------------------------------------------------------- Produktblätter
NUR_ANSATZ = {"1.11177"}                             # druckt je Leistung nur Ansatz 2025 und 2026
TEILE = [("beschreibung", r"Kurzbeschreibung:?"), ("zielgruppe", r"Zielgruppen?:?"), ("auftragsgrundlage", r"Auftragsgrundlage(?:/Rechtliche Grundlage)?:?"),
         ("ziele", r"Ziele:?"), ("leistungen", r"Leistungen:?"), ("_", r"Darstellung des Zuschuss.*"), ("_", r"Ziele und Kennzahlen.*"),
         ("erlaeuterung", r"(?:Erläuterungen unter Berücksichtigung von )?Gender[ -]Budgeting.*"),
         ("erlaeuterung", r"(?:Ergänzungen|Erläuterungen)(?:/Begründungen)?\s*:.*|Bei der Implementierung des Gender Budgeting.*")]


def bindung(seite, text):
    """Angekreuzte Rechtsbindung: meist Formularfelder ohne Text, zweimal als Zeichen im Text (Band I)."""
    ziele = []
    for w in seite.extract_words():
        if w["text"] == "pflichtig":
            ziele.append((w["x0"], w["top"], "pflichtig übertragener Wirkungskreis" if w["x0"] < 150 else "pflichtig eigener Wirkungskreis"))
        elif w["text"] == "freiwillige" and w["x0"] < 60:
            ziele.append((w["x0"], w["top"], "freiwillige Aufgaben"))
    aus = []
    for a in seite.annots:
        d = a["data"]
        if "Btn" in str(d.get("FT")) and "Yes" in str(d.get("AS")):
            nah = [z for z in ziele if 0 < z[0] - a["x0"] < 25 and abs(z[1] - a["top"]) < 7]
            aus += [z[2] for z in nah]
    for m in re.findall(r"(?:☒|^[ \t]*X )\s*(pflichtig übertragener Wirkungskreis|pflichtig eigener Wirkungskreis|freiwillige Aufgaben)", text, re.M):
        aus.append(m)
    return sorted(set(aus), reverse=True)


def blaetter(pdf, produkte, einst):
    offen, liste = None, []
    for s, t in enumerate(T[B1], 1):
        if s < 128:
            continue
        m = re.search(r"^\s*Produkt:\s+(1\.\d{5})\s+(\S.*?)\s*$", t, re.M)
        if m:
            offen = [m[1], m[2], [s]]
            liste.append(offen)
        elif "Teilergebnisplan" in t or "Teilfinanzplan" in t:
            offen = None
        elif offen and s == offen[2][-1] + 1 and len(t.strip()) > 60 and not re.search(r"Zeilennummer|TEUR,", t[:900]):
            offen[2].append(s)
    blatt = {b[0]: b for b in liste}
    for p, (name, gb, amt, ps) in produkte.items():
        feld, seiten = {}, [ps]
        if p in blatt:
            _, titel, seiten = blatt[p]
            name = titel if len(titel) >= len(name) and not titel.endswith(("-", "/", "und", "nach")) else name
            aktuell = None
            for z in "\n".join(saeubern(T[B1][s - 1]) for s in seiten).split("\n"):
                for f, r in TEILE:
                    if re.match(r"^" + r + r"$", z):
                        aktuell = f
                        z = "" if f != "erlaeuterung" or len(z) < 40 else z
                        break
                else:
                    if re.match(r"^(1\.\d{5}|Ziel\s+Kennzahl)", z):
                        aktuell = "_"
                if aktuell and z and not re.match(r"^(pflichtig|freiwillige Aufgaben)", z):
                    feld.setdefault(aktuell, []).append(z)
            kennzahlen(pdf, p, seiten, einst[p[2:]])
        e = einst[p[2:]]
        neu("produkt", haushaltsjahr=2026, produkt_nr=p[2:], produkt_nr_druck=p, bezeichnung=flach(name), th_nr=gb, thema=e["thema"], zustaendig=amt,
            rechtsbindung_druck="; ".join(dict.fromkeys(b for s in seiten for b in bindung(pdf.pages[s - 1], T[B1][s - 1]))) if p in blatt else "",
            **{f: "\n".join(feld.get(f, [])) for f in ("auftragsgrundlage", "beschreibung", "zielgruppe", "ziele", "leistungen", "erlaeuterung")},
            dokument_id=B1, pdf_seite=seiten[0], pdf_seite_bis=seiten[-1])
        if p in blatt:
            leistungen(pdf, p, seiten)


def betrag(druck):
    """Betrag je Leistung, teils mit Cent gedruckt: '-4.498.402,97', '- 39.176,98', '+682.200'. Druckfehler '-1.489,789' und '-39.018.40' kommen vor."""
    d = re.sub(r"[\s+]", "", druck)
    d = re.sub(r",(\d{3})$", r".\1", d)
    d = re.sub(r"\.(\d{2})$", r",\1", d)
    return 0.0 if d == "-" else float(d.replace(".", "").replace(",", "."))


def leistungen(pdf, p, seiten):
    """Zuschuss je Leistung (Zeile 25), aus dem Text und aus den Tabellen; beide Wege müssen übereinstimmen."""
    text, tafel, z3 = {}, {}, r"((?:[-+] ?)?\d[\d.]*(?:,\d{2,3})?|-)"
    code = r"-?(1\." + p[2:] + r"\.\w{2,3})"
    offen = set()
    for s in seiten:
        for z in T[B1][s - 1].split("\n"):
            m = re.match(r"^\s*" + code + r"(?:\s+(\S.*?))??\s{2,}" + z3 + r"\s+" + z3 + r"(?:\s+" + z3 + r")?\s*$", z)
            if m and "%" not in z:
                w = [x for x in m.groups()[2:] if x]
                if len(w) == 3 or p in NUR_ANSATZ:
                    text.setdefault(m[1], (m[2], w, s))
            offen |= {m[1]} if (m := re.match(r"^\s*" + code, z)) else set()
        for t in pdf.pages[s - 1].extract_tables():
            for r in t:
                c = [flach(x) for x in r if x not in (None, "")]
                if not c or not re.match(r"^" + code + "$", c[0]) or len(r) < 5:
                    continue
                w = c[2:] if len(c) == 5 else [flach(x) for x in r[-3:]]
                if all(re.match(r"^(?:" + z3 + r")?$", x) for x in w) and any(w):
                    tafel.setdefault(c[0].lstrip("-"), (c[1], w, s))
    for nr in sorted(set(text) | set(tafel)):
        name, w, s = text[nr] if nr in text else tafel[nr]
        if nr in text and nr in tafel:
            name = tafel[nr][0] if not re.match(r"^" + z3 + "$", tafel[nr][0]) else name
            if len(w) == 3 and [betrag(x) for x in w] != [betrag(x) if x else None for x in tafel[nr][1]]:
                w = tafel[nr][1]                     # Textzeile gehört zur Tabelle Gender Budgeting (S. 1071)
        for j, d in zip((2024, 2025, 2026) if len(w) == 3 else (2025, 2026), w):
            if d and d != "-":
                neu("wert", haushaltsjahr=2026, fassung=FASSUNG, plan="Ergebnisplan", ebene="leistung", schluessel=nr[2:].replace(".", ""), zeile_nr=25,
                    bezeichnung=name or "ohne Bezeichnung im Druck", jahr=j, wertart=ART[j], betrag_eur=betrag(d), betrag_druck=d, dokument_id=B1, pdf_seite=s)
    if offen := offen - set(text) - set(tafel):
        print(f"   Leistung ohne lesbare Werte: {sorted(offen)}")


def kennzahlwert(s):
    s = s.strip()
    if re.match(r"^\d{1,3}\.\d{1,2}\n\d{1,2}$", s):  # '93.17|0': Zahl in der Zelle umbrochen
        s = s.replace("\n", "")
    k = re.sub(r"\s*(%|WE|ha|EUR|€|\*+)$", "", s)
    if re.match(r"^-?\d{1,3}(\.\d{3})+(,\d+)?$|^-?\d+(,\d+)?$", k):
        return float(k.replace(".", "").replace(",", "."))
    return float(k) if re.match(r"^\d+\.\d{1,2}$", k) else None


# Zellen mit mehreren Kennzahlen: (Seite, Anfang des Namens) → [(Name, Einheit oder None)] in Druckreihenfolge
MEHRFACH = {(1084, "stationär:"): [("Ø Kostensatz je Tag stationär, Kinder 0 – 11 Jahre", None), ("Ø Kostensatz je Tag stationär, Jugendliche 12 – 18 Jahre", None)],
            (612, "Anzahl Fahrgäste"): [("Anzahl Fahrgäste/Betriebsleistung, Betrag nach § 8a ÖPNVG", "Mio. EUR"), ("Anzahl Fahrgäste/Betriebsleistung, Betrag nach § 8b ÖPNVG", "Mio. EUR")],
            (1080, "Eltern AG"): [("Eltern AG (standardisiertes Verfahren)", None), ("Supervisionen und Fallberatungen", None)],
            (649, "Grünflächen intensiv"): [("Grünflächen intensiv", "ha"), ("Grünflächen extensiv", "ha"), ("Bäume in Grünanlagen (Einzelbäume)", "Anzahl")],
            (649, "Straßenbegleit"): [("Straßenbegleitgrün", "ha"), ("Straßenbäume", "Anzahl")],
            (282, "Verwarn- und"): [("Verwarn- und Bußgelder (Anzahl der Verfahren)", "Stück"), ("davon ruhender Verkehr", "Stück"), ("davon fließender Verkehr", "Stück"),
                                      ("davon Allgemeine Ordnungswidrigkeit", "Stück"), ("Verletzung der Haltung von Tieren (in allg. OWI)", "Stück")],
            (525, "Durchschnittliche Unterhaltungs"): [("Durchschnittliche Unterhaltungskosten o. PA für öffentlich-rechtliche Parkeinrichtungen (2.998 PP im Stadtgebiet)", "€/PP"),
                                                       ("Benutzungsgebühren für bewirtschaftete PP (122-PSA)", "T€/jährl.")],
            (783, "Anzahl der Motetten"): [("Anzahl der Motetten in Halle und Leipzig", "Anzahl"), ("Anzahl der Motetten in Merseburg", "Anzahl")],
            (1137, "Bürgerbeschwerden"): [("Bürgerbeschwerden Tierschutz", None), ("Kontrollen Tierschutz", None)],
            (1137, "FM-Betriebe"): [("Futtermittel-Betriebe", None), ("Futtermittel-Kontrollen", None), ("Futtermittel-Proben", None)],
            (1148, "Anzahl der Meldungen"): [("Anzahl der Meldungen und veranlasste Maßnahmen", "Anzahl"), ("Anzahl der begangenen Objekte", "Anzahl")],
            (1149, "Anzahl der Maßnahmen"): [("Anzahl der Maßnahmen", "Anzahl"), ("Anzahl der Probenahmen", "Anzahl"), ("zu beanstandende Objekte", "Anzahl"), ("Anzahl der Stellungnahmen", "Anzahl")],
            (653, "Spiel- und"): [("Spiel- und Bolzplätze", "Anzahl"), ("Wasserspielplätze", "Anzahl")]}
# Eigene Zuordnung zu gemeinsamen Kennzahlen: (Produkt, Muster im Namen) → Code
NORM = [("36303", r"Kostensatz je Tag stationär", "HZE_KOSTEN_STAT_TAG"), ("36303", r"Fachleistungsstunde", "HZE_KOSTEN_FLS"),
        ("36304", r"je Tag", "HZE_KOSTEN_STAT_TAG"), ("36304", r"Fachleistungsstunde", "HZE_KOSTEN_FLS"), ("36308", r"je Tag", "HZE_KOSTEN_STAT_TAG"),
        ("36343", r"je Tag", "HZE_KOSTEN_STAT_TAG"), ("36343", r"Fachleistungsstunde", "HZE_KOSTEN_FLS"), ("36307", r"^Fälle", "HZE_ION"),
        ("34101", r"Zahlfälle", "UVG_FAELLE"), ("24101", r"anspruchsberechtigten", "SBEF_SCHUELER"),
        ("24101", r"besonderen Beförderungsdienst", "SBEF_FREIGESTELLT"), ("36501", r"betreute Kinder|^Kinder$", "KITA_KINDER"),
        *((p, r"^Schülerinnen und Schüler \(an", "SCHULE_SCHUELER") for p in ("21101", "21601", "21701", "21801", "21901", "22101", "23101"))]
# Zum Vergleich freigegebene Kennzahlen des Planjahrs: (Produkt, Muster) → (Bezugsgröße, Begründung). Alles andere bleibt gesperrt.
PREIS = "Preis je Leistungseinheit, unabhängig von der Einwohnerzahl; Halle ist örtlicher Träger der Jugendhilfe wie der Saalekreis (§ 69 SGB VIII). "
NETTO = "Laut Plan Nettobetrag ohne Sonderleistungen und Beihilfen, nur Leistungen in Halle. Vor dem Vergleich prüfen, ob der andere Wert ebenso abgegrenzt ist."
FREIGABE = [(("36303", "36304", "36308", "36343"), r"Kostensatz", "keine", PREIS + NETTO),
            (("34101",), r"Zahlfälle", "Einwohner gesamt", "Unterhaltsvorschuss ist Aufgabe des örtlichen Trägers der Jugendhilfe, in Landkreis und kreisfreier Stadt gleich."),
            (("34101",), r"Rückholquote", "keine", "Verhältnis von Ein- zu Auszahlungen nach UVG, Aufgabe in Landkreis und kreisfreier Stadt gleich.")]


def kennzahlen(pdf, p, seiten, einst):
    kopf, letzte, zeilen = None, None, []
    for s in seiten:
        seite = pdf.pages[s - 1]
        klein = [c for c in seite.chars if c["size"] < 6.5]
        rein = seite.filter(lambda o: o["object_type"] != "char" or o["size"] >= 6.5)
        unten = 0
        for t in rein.find_tables():
            daten = t.extract()
            erste = " ".join(flach(c) for c in daten[0])
            if re.search(r"Kennzahl|Maß", erste) and re.search(r"Ergeb|Ansatz|IST|Ist|Erg\.", erste):
                kopf, k0 = [flach(c) for c in daten[0]], 1
                if len(daten) > 1 and not any(re.search(r"20\d\d|jahr", x) for x in kopf) and re.search(r"20\d\d", flach(daten[1][-1])):
                    kopf, k0 = [(a + " " + flach(b)).strip() for a, b in zip(kopf, daten[1])], 2
            elif kopf and len(daten[0]) == len(kopf) and len(kopf) >= 7 and not re.match(r"^1\.\d|Leistung|Produkt", erste) and "Nutzung" not in erste:
                k0 = 0                               # Fortsetzung der Tabelle auf der nächsten Seite, ohne Kopf
            else:
                continue
            unten = max(unten, t.bbox[3])
            marken = "".join(c["text"] for c in klein if c["top"] < t.bbox[1] + 45 and t.bbox[1] < c["top"]) if k0 else ""
            for r, z in list(zip(t.rows, daten))[k0:]:
                if not any(z):
                    continue
                if any(re.match(r"Mitgliederzahlen|weiblich|Nutzung \d", flach(x)) for x in z):
                    kopf = None                      # angehängte Tabelle zum Gender Budgeting
                    break
                if not any(z[3:]):                   # abgetrennter Rest der vorigen Zeile
                    if zeilen and k0 == 0:
                        zeilen[-1]["z"][1] = (zeilen[-1]["z"][1] or "") + "\n" + (z[1] or "")
                    continue
                if z[0]:
                    letzte = z[0]
                box = [b for b in r.cells if b]
                m = "".join(c["text"] for c in klein if any(b[0] <= c["x0"] < b[2] and b[1] <= c["top"] < b[3] for b in box))
                zeilen.append({"s": s, "kopf": kopf, "z": list(z), "ziel": flach(letzte), "marken": m, "kopfmarken": marken})
        noten = fussnoten(rein, seite, unten) if unten else {}
        for z in zeilen:
            if z["s"] == s:
                z["noten"] = noten
    for z in zeilen:
        kennzahlzeile(p[2:], z, einst)


def fussnoten(rein, seite, unten):
    noten, offen = {}, None
    for w in seite.crop((0, max(unten, 1), seite.width, seite.height)).extract_text_lines() if unten < seite.height - 5 else []:
        t = w["text"].strip()
        m = re.match(r"^(\*{1,4}|[1-9¹²³⁴])\s*(\D.*)?$", t)
        if m and t != "8000 E76":
            offen = m[1]
            noten[offen] = [m[2] or ""]
        elif re.match(r"^(Gender|Quelle|Ergänz|Erläut|Bei der|8000|Nutzung|EUR|Leistung|Darstellung)", t) and not (offen and noten[offen] == [""]):
            offen = None
        elif offen:
            noten[offen].append(t)
    return {k: " ".join(v).strip() for k, v in noten.items() if " ".join(v).strip()}


def kennzahlzeile(p, z, einst):
    kopf, r = z["kopf"], z["z"]
    ohne_name = "Kennzahl" not in " ".join(kopf[:2]) and re.search("Maß", kopf[1])
    ohne_einheit = not any("Maß" in k or "einheit" in k for k in kopf)
    ab = 2 if ohne_name or ohne_einheit else 3
    name = flach(r[0] or z["ziel"]) if ohne_name else flach(r[1]) or z["ziel"]
    einheit = "" if ohne_einheit else re.sub(r"^Fallza hl$", "Fallzahl", flach(r[ab - 1]))
    if ohne_einheit and re.search(r"EUR", name):
        einheit = "EUR"
    marken = set(re.findall(r"\*+|[1-9¹²³⁴]", z["marken"] + z["kopfmarken"])) | set(re.findall(r"\*+|[¹²³⁴]", name + einheit + " ".join(kopf) + " ".join(x or "" for x in r)))
    defi = " | ".join(f"{m}: {z['noten'][m]}" for m in sorted(marken) if m in z.get("noten", {}))
    jahre = [int(m[0]) if (m := re.search(r"20\d\d", k)) else None for k in kopf]
    for i, k in enumerate(kopf):                     # 'Vorjahr' = Jahr vor der nächsten Spalte mit Jahreszahl
        if jahre[i] is None and re.search(r"[Vv]or-?\s?jahr", k):
            jahre[i] = next((j for j in jahre[i + 1:] if j), 0) - 1
    namen = next((v for (s, a), v in MEHRFACH.items() if s == z["s"] and name.startswith(a)), None)
    for i in range(ab, min(len(kopf), len(r))):
        druck = (r[i] or "").strip()
        if not druck or not jahre[i] or jahre[i] < 2000:
            continue
        ist = bool(re.search(r"Erg|IST|Ist", kopf[i]))
        jahr, stichtag = jahre[i], ""
        if p == "36501" and ist:                     # Fußnote 1: Belegung am 30.06.2025
            jahr, stichtag = 2025, "2025-06-30"
        teile = [x.strip(" /") for x in re.split(r"\n|/\s*(?=\d)", druck) if x.strip(" /")]
        if namen and len(teile) == len(namen):
            paare = [(n, e or einheit, re.sub(r"\s*\(§.*?\)", "", x), x) for (n, e), x in zip(namen, teile)]
        else:
            paare = [(name, einheit, druck, flach(druck))]
        for n, e, roh, d in paare:
            w = kennzahlwert(roh)
            n = re.sub(r"\*+|[¹²³⁴]", "", n).strip()
            frei = next((f for f in FREIGABE if p in f[0] and re.search(f[1], n) and jahr == 2026 and w is not None), None)
            neu("kennzahl", haushaltsjahr=2026, fassung=FASSUNG, produkt_nr=p, ziel_druck=z["ziel"], name_druck=n, definition_druck=defi, einheit=e or "ohne Angabe", jahr=jahr,
                stichtag=stichtag, wertart="Ist" if ist else "Plan", wert=w, wert_druck=d,
                kennzahl_norm=next((c for q, m, c in NORM if q == p and re.search(m, n)), ""), fundort="Produktblatt", kommunale_ebene=einst["kommunale_ebene"],
                bezugsgroesse=frei[2] if frei else "Einwohner gesamt", bezug_stichtag="" if frei and frei[2] == "keine" else STICHTAG,
                vergleichsstatus="verwendbar" if frei else "gesperrt",
                vergleich_begruendung=frei[3] if frei else ("Nur das Planjahr 2026 ist für Vergleiche zugelassen (README Regel 3)." if jahr != 2026
                                                           else einst["begruendung"] if einst["vergleichsstatus"] == "gesperrt"
                                                           else "Kennzahl noch nicht auf gleiche Abgrenzung mit dem Saalekreis geprüft."),
                dokument_id=B1, pdf_seite=z["s"])


def erlaeuterungen():
    letzter = None
    for s, t in enumerate(T[B1], 1):
        if s < 128:
            continue
        if "Teilergebnisplan" in t:
            c = codes(t)[-1][0]
            letzter = c if c.startswith("1.") or re.match(r"^26_(GB_\w+|FW)$", c) else None
            m = re.search(r"Erläuterungen? zu den Abweichungen[^\n]*\n(.*)", t, re.S)
            text = m[1] if m else None
        elif letzter and re.search(r"TEUR|[Zz]u Zeilennummer", t) and "Teilfinanzplan" not in t and not re.search(r"^\s*Produkt:", t, re.M):
            text = t
        elif letzter and "Teilfinanzplan" not in t and "Geschäftsbereich:" not in t and len(t.strip()) > 60 and s in (882, 1179):
            text = t
        else:
            letzter = None
            continue
        if not letzter or not text:
            continue
        ebene, schl = ("produkt", letzter[2:]) if letzter.startswith("1.") else ("teilhaushalt", letzter)
        for teil in re.split(r"\n(?=\s*[Zz]u (?:den )?Zeilennummern?)", "\n" + saeubern(text)):
            if not teil.strip():
                continue
            nr = re.match(r"\s*[Zz]u (?:den )?Zeilennummern?\s*(\d+)\s*:?\s*\n?(.*)", teil, re.S)
            b = re.search(r"([+\-–])\s?([\d.]+(?:,\d+)?)\s*TEUR", teil.split("\n", 3)[1] if nr and "\n" in teil else "")
            neu("erlaeuterung", haushaltsjahr=2026, fassung=FASSUNG, ebene=ebene, schluessel=schl, zeile_nr=nr[1] if nr else "", jahr=2026,
                betrag_eur=round((-1 if b[1] in "-–" else 1) * float(b[2].replace(".", "").replace(",", ".")) * 1000, 2) if b else "",
                text=teil.strip(), dokument_id=B1, pdf_seite=s)


# ---------------------------------------------------------------- Vorbericht
GLIEDERUNG = [("1", "Statistische Angaben", 31, r"1\. Statistische Angaben"), ("2", "Finanzlage der Stadt", 33, r"2\. Finanzlage der Stadt"),
              ("2.1", "Ergebnishaushalt", 33, r"2\.1\.? "), ("2.2", "Finanzhaushalt", 34, r"2\.2\.? "), ("2.3", "Schulden", 35, r"2\.3\.? "), ("2.4", "Kennzahlen", 39, r"2\.4\.? "),
              ("2.5", "Analyse und Entwicklung", 41, r"2\.5\.? "), ("2.6", "Haushaltsermächtigungen", 43, r"2\.6\.? "), ("2.7", "Risiken im Haushaltsplan 2026", 44, r"2\.7\.? "),
              ("2.8", "Energiewende", 44, r"2\.8\.? "), ("3.1", "Ergebnishaushalt", 46, r"3\.1\. "), ("3.1.2", "Übersicht der Erträge und Aufwendungen", 46, r"3\.1\.2 "),
              ("3.1.2.1", "Erträge", 47, r"3\.1\.2\.1 "), ("3.1.2.1/1", "Steuern und ähnliche Abgaben", 48, r"1\. "), ("3.1.2.1/2", "Zuwendungen und allgemeine Umlagen", 52, r"2\. "),
              ("3.1.2.1/3", "Sonstige Transfererträge", 55, r"3\. "), ("3.1.2.1/4", "Öffentlich-rechtliche Leistungsentgelte", 57, r"4\. "),
              ("3.1.2.1/5", "Privatrechtliche Leistungsentgelte, Kostenerstattungen und Kostenumlagen", 59, r"5\. "), ("3.1.2.1/6", "Sonstige ordentliche Erträge", 62, r"6\. "),
              ("3.1.2.1/7", "Finanzerträge", 64, r"7\. "), ("3.1.2.2", "Aufwendungen", 65, r"3\.1\.2\.2 "), ("3.1.2.2/10", "Personal- und Versorgungsaufwendungen", 65, r"10\. "),
              ("3.1.2.2/12", "Aufwendungen für Sach- und Dienstleistungen", 67, r"12\. "), ("3.1.2.2/13", "Transferaufwendungen", 71, r"13\. "),
              ("3.1.2.2/14", "Sonstige ordentliche Aufwendungen", 74, r"14\. "), ("3.1.2.2/15", "Zinsen und sonstige Finanzaufwendungen", 77, r"15\. "),
              ("3.1.2.2/16", "Bilanzielle Abschreibungen", 78, r"16\. "), ("3.1.2.2/17", "Summen und Ergebnis", 79, r"17\. "), ("3.2", "Budgetübersicht", 80, r"3\.2\. "),
              ("3.2.2", "Budgetvergleich 2026 zu 2025 nach Teilhaushalten", 85, r"3\.2\.2\. "), ("3.3", "Übersicht über Zuschüsse an Dritte", 92, r"3\.3\.? "),
              ("3.4", "PPP-Projekte", 95, r"3\.4 "), ("3.5", "Immobilienbewirtschaftung", 99, r"3\.5\.? "), ("3.6", "Investitionstätigkeit", 101, r"3\.6\. "),
              ("3.7", "Entwicklung der Auszahlungen besonderer Programme", 109, r"3\.7\.? "), ("3.8", "Finanzielle Auswirkung auf Folgejahre", 116, r"3\.8\.? "),
              ("3.9", "Investitionen mit Neubeginn in 2026", 121, r"3\.9\.? ")]
THEMEN = [("HZE", r"Hilfen? zur Erziehung|\bHzE\b|Hilfen zur\s+Erziehung"), ("OEPNV", r"ÖPNV|HAVAG|Deutschland-?\s?[Tt]icket"), ("SBEF", r"Schülerbeförderung"),
          ("KITA", r"Kindertages|\bKita|KiFöG|Kinderförderungsgesetz"), ("KDU", r"Kosten der Unterkunft|\bKdU\b|nach\s+SGB II\b"), ("ASYL", r"Asylb"), ("SOZ", r"SGB XII|Grundsicherung im Alter"),
          ("WOGG", r"Wohngeld"), ("UVG", r"Unterhaltsvorschuss|\bUVG\b"), ("PERS", r"Personalaufwend|Stellenplan"), ("LIQ", r"Liquiditätskredit"), ("HKK", r"Haushaltskonsolidierung"),
          ("INV", r"Investition"), ("SCHULE", r"Schulbau|Schulen|Schulerweiterung")]


def abschnitt(fassung, quelle, gl, titel, text, dok, von, bis):
    nr = len(tab.get("textabschnitt", [])) + 1
    neu("textabschnitt", abschnitt_id=nr, haushaltsjahr=2026, fassung=fassung, quelle=quelle, gliederung=gl, titel=titel, text=text, dokument_id=dok, pdf_seite=von, pdf_seite_bis=bis)
    for thema, r in THEMEN:
        if re.search(r, text):
            neu("textbezug", abschnitt_id=nr, thema=thema)


def vorbericht():
    zeilen = [(s, z) for s in range(29, 122) for z in saeubern(T[B1][s - 1]).split("\n") if z]
    start = [0]
    for gl, titel, seite, r in GLIEDERUNG:
        treffer = [i for i, (s, z) in enumerate(zeilen) if s == seite and re.match(r, z) and i >= start[-1]]
        if not treffer:
            sys.exit(f"Vorbericht: Überschrift {gl} {titel} auf S. {seite} nicht gefunden")
        start.append(treffer[0])
    for (gl, titel, _, _), a, b in zip([("0", "Einleitung und Gliederung", 29, "")] + GLIEDERUNG, start, start[1:] + [len(zeilen)]):
        if b > a:
            abschnitt(FASSUNG, "Vorbericht", gl, titel, "\n".join(z for _, z in zeilen[a:b]), B1, zeilen[a][0], zeilen[b - 1][0])
    abschnitt(FASSUNG, "Vorbericht Stellenplan", "11", "Übersicht und verbaler Teil der Veränderungen zum Vorjahr", saeubern(T[B2][71]), B2, 72, 72)

    grund = "Gesamthaushalt der kreisfreien Stadt: Kreis- und Gemeindeaufgaben sind nicht getrennt."

    def kz(name, einheit, jahr, ist, druck, seite, defi="", bezug="keine", norm=""):
        neu("kennzahl", haushaltsjahr=2026, fassung=FASSUNG, name_druck=name, definition_druck=defi, einheit=einheit, jahr=jahr, wertart=ist, wert=kennzahlwert(druck), wert_druck=druck,
            kennzahl_norm=norm, fundort="Vorbericht", kommunale_ebene="nicht trennbar", bezugsgroesse=bezug, vergleichsstatus="gesperrt", vergleich_begruendung=grund, dokument_id=B1, pdf_seite=seite)
    defi = {"B.1": "Erträge aus Steuern und ähnlichen Abgaben * 100 / Gesamtbetrag der ordentlichen Erträge (S. 40)",
            "B.2": "Erträge aus Zuwendungen und allgemeinen Umlagen * 100 / Gesamtbetrag der ordentlichen Erträge (S. 40)",
            "C.1": "Personalaufwendungen * 100 / Gesamtbetrag der ordentlichen Aufwendungen (S. 40)",
            "C.2": "Aufwendungen für Zinsen * 100 / Gesamtbetrag der ordentlichen Aufwendungen (S. 41)"}
    text = re.sub(r"Jahresüberschuss \(\+\)/ -fehlbetrag\s*\n\s*A\s+\(-\)", "A Jahresüberschuss (+)/ -fehlbetrag (-)", T[B1][38])
    for kenn, name, w in re.findall(r"^\s*([A-D](?:\.\d)?)\s+(\S.*?)\s{2,}((?:-?[\d.]+,\d+%?\s*){4})$", text, re.M):
        for (j, a), d in zip(((2024, "Ist"), (2025, "Plan"), (2026, "Plan"), (2027, "Plan")), w.split()):
            kz(f"{kenn} {name}", "%" if d.endswith("%") else "Mio. EUR", j, a, d, 39, defi.get(kenn, ""))
    for tag, soll, ist, ksoll, kist in re.findall(r"^\s*(31\.12\.20\d\d)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s*$", T[B1][36], re.M):
        j = int(tag[-4:])
        for name, einheit, d, a in (("Schulden insgesamt, Soll", "Mio. EUR", soll, "Plan"), ("Schulden insgesamt, Ist", "Mio. EUR", ist, "Ist"),
                                    ("Schulden pro Kopf der Bevölkerung, Soll", "EUR", ksoll, "Plan"), ("Schulden pro Kopf der Bevölkerung, Ist", "EUR", kist, "Ist")):
            kz(name, einheit, j, "Prognose" if a == "Ist" and j >= 2025 else a, d, 37, "Geldschulden aus Investitionskrediten; Werte 2025 und 2026 laut Text voraussichtlich",
               "Einwohner gesamt" if "Kopf" in name else "keine", "SCHULDEN_EW" if "Kopf" in name else "")
    for steuer, w in re.findall(r"^\s*(Grundsteuer B|Gewerbesteuer)\s+2024 \(RE\).*\n\s*Hebesatz in %\s+([\d ]+)$", T[B1][48], re.M):
        for j, d in zip(ART, w.split()):
            kz(f"Hebesatz {steuer}", "%", j, "Ist" if j == 2024 else "Plan", d, 49)


# ---------------------------------------------------------------- Stellenplan (Band II)
UMBRUCH = {"002": "GB II - Stadtentwicklung, Umwelt und Sicherheit", "012": "Stabsstelle für Gremiengrundsatzangelegenheiten/HHKO", "61": "Fachbereich Städtebau und Bauordnung",
           "80": "FB Wirtschaft, Wissenschaft und Digitalisierung"}

EIGENBETRIEB = {"EFA": "EFA Eigenbetrieb für Arbeitsförderung", "Kita": "Kita Eigenbetrieb Kindertageseinrichtungen"}


def stelle(ebene, schl, gruppe, jahr, art, druck, seite, typ, funktion="", bewertung="", hinweis=""):
    neu("stelle", haushaltsjahr=2026, fassung=FASSUNG, ebene=ebene, schluessel=schl, gruppe=gruppe, funktion=funktion, bewertung=bewertung, jahr=jahr, stellenart=art,
        stichtag="2025-06-30" if art == "Ist besetzt" else "", anzahl=float(druck.replace(".", "").replace(",", ".")), zeilentyp=typ, hinweis=hinweis, dokument_id=B2, pdf_seite=seite)


def stellenplan():
    n3, bereiche = r"-?[\d.]*\d,\d{3}", {}
    for struk, plan, name, w in re.findall(r"^\s*(\d{2,3})\s+(26_\S+)[ ]+(\S.*?)??\s*((?:\s+" + n3 + r"){4,5})\s*$", T[B2][72], re.M):
        name, w = UMBRUCH.get(struk, name.strip()), w.split()
        b = bereiche[struk] = f"{struk} {name}"
        if len(w) == 5:
            stelle("bereich", b, "Beamte", 2026, "Soll", w[0], 73, "Summe gedruckt", hinweis=plan)
        stelle("bereich", b, "Arbeitnehmer", 2026, "Soll", w[-4], 73, "Summe gedruckt", hinweis=plan)
        stelle("bereich", b, "zusammen", 2026, "Soll", w[-3], 73, "Summe gedruckt", hinweis=plan)
        stelle("bereich", b, "zusammen", 2025, "Soll", w[-1], 73, "Summe gedruckt", hinweis=plan)
    for g, r in (("Beamte", r"Teil A: Beamte"), ("Arbeitnehmer", r"Teil B: Arbeitnehmer"), ("zusammen", r"Stadtverwaltung gesamt:")):
        w = re.search(r + r"\s+(\S+)\s+\S+\s+(\S+)", T[B2][71])
        stelle("gesamt", "gesamt", g, 2026, "Soll", w[1], 72, "Summe gedruckt")
        stelle("gesamt", "gesamt", g, 2025, "Soll", w[2], 72, "Summe gedruckt")
    summe, offen = {}, []                            # Muster 8: Stellen je Funktion, gegen Teilergebnisse geprüft
    for s in (104, 105, *range(114, 167)):
        plan = re.search(r"Anlage zum Teilplan\s+(\S+)", T[B2][s - 1])
        for z in T[B2][s - 1].split("\n"):
            m = re.match(r"^\s*(EFA|Kita|\d{2,3}(?:\.\d)?(?:-\d{3})?)\s+(\S.*?)\s{1,}(" + n3 + r")\s+(" + n3 + r")\s+(" + n3 + r")(?:\s+(.*))?$", z)
            if not m:
                continue
            struk, name, w = m[1], m[2].strip(), [float(x.replace(".", "").replace(",", ".")) for x in m.groups()[2:5]]
            if re.match(r"Teilergebnis|Summe", name):
                art = "Summe" if name.startswith("Summe") else "Teil"
                soll = summe.pop((struk, art), None) or summe.pop((struk, "Teil"), [0, 0, 0])   # kleine Bereiche haben nur eine Summe
                if any(abs(a - b) > 0.002 for a, b in zip(soll, w)):
                    offen.append(f"S. {s} {struk} {name}: gedruckt {w}, Summe {[round(x, 3) for x in soll]}")
                if art == "Teil":
                    alt = summe.setdefault((struk, "Summe"), [0, 0, 0])
                    summe[(struk, "Summe")] = [a + b for a, b in zip(alt, w)]
                elif struk in EIGENBETRIEB:
                    for j, a, d in ((2026, "Soll", m[3]), (2025, "Soll", m[4]), (2025, "Ist besetzt", m[5])):
                        stelle("bereich", EIGENBETRIEB[struk], "zusammen", j, a, d, s, "Summe gedruckt", hinweis="Eigenbetrieb, nicht in den Stellen der Stadtverwaltung enthalten")
                continue
            g = re.search(r"\s+((?:A|B|E|S|N|P)\s?\d{1,2}\w*(?:\s?[+/]\s?\w+)*|SONV\w*|AT|ohne|TVÖD|SuE|TVAöD\S*(?: flege)?)$", name)
            bew = g[1] if g else ""
            name = name[:g.start()].strip() if g else name
            alt = summe.setdefault((struk, "Teil"), [0, 0, 0])
            summe[(struk, "Teil")] = [a + b for a, b in zip(alt, w)]
            gruppe = "Beamte" if re.match(r"[AB]\s?\d", bew) else "Arbeitnehmer"
            for j, a, d in ((2026, "Soll", m[3]), (2025, "Soll", m[4]), (2025, "Ist besetzt", m[5])):
                stelle("bereich", EIGENBETRIEB.get(struk) or bereiche.get(struk, struk), gruppe, j, a, d, s, "Detail", name, bew, plan[1] if plan else "")
    return offen


# ---------------------------------------------------------------- feste Angaben mit Fundstelle
def feste():
    seiten = {d: len(t) for d, t in T.items()}
    for d, fass, art, titel, vorl, stand, url, vz, voll, hinw in (
            (B1, FASSUNG, "Haushaltsplan", "Haushaltssatzung, Haushaltsplan und Anlagen 2026, Band I", "", "2026-03-25", 1, "Aufwand negativ", 1, "Stand laut Satzung S. 3; Dateiname nennt 05.06.2026"),
            (B2, FASSUNG, "Band", "Haushaltssatzung, Haushaltsplan und Anlagen 2026, Band II (Stellenplan, Wirtschaftspläne)", "", "2026-03-25", 1, "", 0, "S. 54, 107, 113, 168–289 ohne lesbare Textebene"),
            (HKK, "", "Konsolidierungskonzept", "Haushaltskonsolidierungskonzept 2026, überarbeitet nach Stadtrat 25.03.2026", "", "2026-03-25", 1, "", 0, "S. 6–47 ohne Textebene"),
            (NT, NACHTRAG, "Haushaltsplan", "Nachtragshaushaltssatzung und Nachtragshaushaltsplan 2026", "", "2026-05-27", 1, "Aufwand negativ", 1, "Minuszeichen steht hinter der Zahl"),
            (BEK, "", "Satzung", "Öffentliche Bekanntmachung der Nachtragshaushaltssatzung 2026", "", "2026-07-03", 1, "", 1, ""),
            (BEI, "", "Genehmigung", "Beitrittsbeschluss zur Verfügung des Landesverwaltungsamtes vom 04.05.2026 (Vorlage)", "VIII/2026/02664", "2026-05-06", 0, "", 1, "Beratung im Stadtrat 27.05.2026"),
            (LVWA, "", "Genehmigung", "Verfügung des Landesverwaltungsamtes zur Haushaltssatzung 2026, Az. 206.4.1-10402-hal-hh2026", "", "2026-05-04", 0, "", 0, "Scan; nur S. 1 mit Textebene"),
            (STALA, "", "Statistischer Bericht", "Bevölkerung der Gemeinden, Stand 31.12.2024 (A I, A II, A III)", "", "2024-12-31", 0, "", 1, "Einwohner aller Vergleichskreise, S. 9")):
        pfad = DATEI[d]
        neu("dokument", dokument_id=d, haushaltsjahr=2026, fassung=fass, art=art, titel=titel, vorlage_nr=vorl, stand_datum=stand,
            datei=str(pfad.relative_to(REPO)) if pfad.is_relative_to(REPO) else str(pfad), sha256=hashlib.sha256(pfad.read_bytes()).hexdigest(), seiten=seiten[d],
            quelle_url=URL + pfad.name if url else "", vorzeichen=vz, vollstaendig=voll, hinweis=hinw)
    neu("fassung", haushaltsjahr=2026, fassung=FASSUNG, rang=1, geltend=1, textstand="beschlossen", beschluss_datum="2026-03-25", aufsicht_status="genehmigt mit Auflagen",
        hinweis="Erster Beschluss 17.12.2025, nach Anhörung durch die Kommunalaufsicht am 25.03.2026 geändert neu beschlossen. Planwerte sind der Stand 25.03.2026; "
                "die Kürzungen der Verfügung vom 04.05.2026 (Kredite, VE) und die Haushaltssperre sind darin nicht eingerechnet, siehe Tabellen satzung und aufsicht.")
    neu("fassung", haushaltsjahr=2026, fassung=NACHTRAG, rang=2, geltend=0, textstand="Nachtrag", basis_fassung=FASSUNG, beschluss_datum="2026-05-27", aufsicht_status="offen",
        hinweis="Ergebnisplan unverändert, nur Investitionen aus dem Sondervermögen. Die Entscheidung der Kommunalaufsicht liegt nicht als Dokument vor (siehe luecke).")

    def satz(f, m, w, d, s, t=""):
        neu("satzung", haushaltsjahr=2026, fassung=f, merkmal=m, wert=w, einheit="EUR", wert_text=t, dokument_id=d, pdf_seite=s)
    lfd = tuple(f"{r} aus {t}" for t in ("laufender Verwaltungstätigkeit", "Investitionstätigkeit", "Finanzierungstätigkeit") for r in ("Einzahlungen", "Auszahlungen"))
    for m, w in zip(("Gesamtbetrag der Erträge", "Gesamtbetrag der Aufwendungen") + lfd, (980604493, 1118790829, 951378667, 1062477597, 79945200, 157388400, 77513200, 39947545)):
        satz(FASSUNG, m, w, B1, 3)
    satz(FASSUNG, "Kreditermächtigung Investitionen", 68443200, B1, 3, "Kita- und Schulerweiterung, Brand- und Katastrophenschutz, Brandschutz in Verwaltungsgebäuden, ausgewählte Tiefbaumaßnahmen")
    satz(FASSUNG, "Kreditermächtigung Energiewende", 9000000, B1, 4, "Die Kreditermächtigung bleibt bis zur Freigabe durch die Kommunalaufsicht gesperrt.")
    satz(FASSUNG, "Verpflichtungsermächtigungen", 270478800, B1, 4)
    satz(FASSUNG, "Höchstbetrag Liquiditätskredite", 600000000, B1, 4)
    satz(FASSUNG, "Beitritt: Kreditermächtigung insgesamt", 76576200, BEI, 1, "von 77.443.200 um 867.000 reduziert")
    satz(FASSUNG, "Beitritt: genehmigungspflichtige Verpflichtungsermächtigungen", 183041100, BEI, 1, "von 200.403.100 um 17.362.000 reduziert")
    satz(FASSUNG, "Beitritt: Verpflichtungsermächtigungen insgesamt", 253116800, BEI, seite_auflage(4))
    for m, w in zip(("Gesamtbetrag der Erträge", "Gesamtbetrag der Aufwendungen") + lfd, (980604493, 1118790829, 951378667, 1062477597, 82966200, 160409400, 77513200, 39947545)):
        satz(NACHTRAG, m, w, NT, 5)
    satz(NACHTRAG, "Verpflichtungsermächtigungen", 277116800, NT, 6, "von 253.116.800 um 24.000.000 erhöht; Kreditermächtigung und Liquiditätskredite unverändert")

    def auf(art, nr, text, betrag="", frist=""):
        neu("aufsicht", haushaltsjahr=2026, fassung=FASSUNG, art=art, text=text, betrag_eur=betrag, frist=frist, datum="2026-05-04", dokument_id=BEI, pdf_seite=seite_auflage(nr))
    auf("Genehmigung", 0, "Die Haushaltssatzung 2026 der Stadt Halle (Saale) wird nicht beanstandet; angeordnet sind die folgenden Änderungen und Auflagen.")
    auf("Auflage", 1, "Haushaltskonsolidierungskonzept mit verbindlichen und wirksamen Schritten zur Rückkehr zu einem ausgeglichenen Haushalt beschließen.", frist="2026-11-30")
    auf("Auflage", 2, "Umfassende Analyse der Ursachen der Kostensteigerungen im Bereich Hilfen zur Erziehung unter Hinzuziehung eines externen Sachverständigen.", frist="2026-09-30")
    auf("Genehmigung", 3, "Kreditermächtigung nur bis 76.576.200 EUR genehmigt, 867.000 EUR weniger als beschlossen.", 76576200)
    auf("Genehmigung", 4, "Genehmigungspflichtiger Teil der Verpflichtungsermächtigungen nur in Höhe von 183.041.100 EUR genehmigt, 17.362.000 EUR weniger als beschlossen.", 183041100)
    auf("Haushaltssperre", 5, "Haushaltswirtschaftliche Sperre, die den Saldo aus laufender Verwaltungstätigkeit um mindestens 20.000.000 EUR verbessert; halbjährlicher Bericht.", 20000000)
    auf("Auflage", 6, "Bis zum Ablauf des Haushaltsjahres keine Wiederbesetzung unbesetzter oder freiwerdender Stellen; Ausnahme nur, wenn zur Aufgabenerfüllung zwingend erforderlich.", frist="2026-12-31")
    abschnitt(FASSUNG, "Genehmigung", "", "Beitrittsbeschluss zur Verfügung des Landesverwaltungsamtes vom 04.05.2026", "\n".join(saeubern(t) for t in T[BEI]), BEI, 1, seiten[BEI])
    amtlich = re.search(r"15002\s+Halle \(Saale\), Stadt\s+(\d+ \d+)", T[STALA][8])[1].replace(" ", "")
    for tag, n in re.findall(r"(31\.12\.20\d\d)\s+(2\d\d\.\d{3})", T[B1][30]):
        j, n = int(tag[-4:]), n.replace(".", "")
        if j == 2024 and n != amtlich:
            sys.exit(f"Einwohner 31.12.2024: Haushaltsplan {n}, Statistisches Landesamt {amtlich}")
        neu("einwohner", jahr=j, stichtag=f"{j}-12-31", anzahl=n, basis="Zensus 2022" if j >= 2023 else "Zensus 2011",
            dokument_id=STALA if j == 2024 else B1, pdf_seite=9 if j == 2024 else 31)
    for bereich, bezug, art, text, d, s in (
            ("wert", "Produkte im Finanzplan", "nicht im Dokument", "Teilfinanzpläne druckt Halle nur je Geschäftsbereich und Fachbereich, nicht je Produkt.", B1, 130),
            ("wert", "Investitionsmaßnahmen (Teilfinanzplan B)", "noch nicht erfasst", "Einzelmaßnahmen des Hauptplans stehen in Band I bei den Fachbereichen; erfasst sind die Investitionen je Geschäftsbereich.", B1, 268),
            ("wert", "Sachkonten", "nicht im Dokument", "Der Plan druckt keine Sachkonten je Produkt, nur Musterzeilen.", B1, 125),
            ("wert", "Betriebskosten, Ergebnis 2024", "nicht im Dokument", "Die Ist-Werte 2024 eines Betriebskosten-Objekts (Produktgruppe 1117) stehen im Gesamtplan, aber in keinem gedruckten Produkt des Bands I.", B1, 685),
            ("textabschnitt", "Haushaltskonsolidierungskonzept S. 6–47", "nicht lesbar", "Ohne Textebene. Nur der Umfang (40 Maßnahmen, 17,1 Mio. EUR in 2026) steht im Vorbericht S. 34.", HKK, 6),
            ("aufsicht", "Verfügung vom 04.05.2026, S. 2–13", "nicht lesbar", "Scan ohne Textebene. Die Regelungen sind der Beitrittsvorlage entnommen, die Begründung der Verfügung fehlt.", LVWA, 2),
            ("aufsicht", "Nachtrag 2026", "Dokument fehlt", "Entscheidung der Kommunalaufsicht zur Nachtragshaushaltssatzung.", "", ""),
            ("wert", "Wirtschaftspläne (Band II S. 168–289)", "nicht lesbar", "Wirtschaftspläne der Eigenbetriebe und Beteiligungen ohne lesbare Textebene, darunter Eigenbetrieb Kindertagesstätten.", B2, 168),
            ("wert", "Leistungen", "nicht im Dokument", "Nur ein Teil der Produktblätter druckt den Zuschuss je Leistung. Die Summe der Leistungen weicht bei einzelnen Produkten von Zeile 25 des "
             "Teilergebnisplans ab (z. B. 1.31321, 1.36701, 1.12208), bei 1.51108 (S. 340) sind Ansatz 2025 und 2026 ohne Minuszeichen gedruckt. Maßgeblich ist der Teilergebnisplan.", B1, 340),
            ("stelle", "FB 53 Gesundheit, Muster 8", "nicht im Dokument", "Teilergebnis Beamte 2026 ist mit 5,000 gedruckt, Einzelstellen und Stellenplanvergleich (S. 73) ergeben 6,000. Erfasst sind die Einzelstellen.", B2, 164),
            ("stelle", "Band II S. 54, 107, 113", "nicht lesbar", "Seiten ohne lesbare Textebene.", B2, 107),
            ("kennzahl", "Soziales (SGB II, SGB XII, SGB IX, AsylbLG, Wohngeld)", "nicht im Dokument", "Halle druckt für diese Produkte keine Fallzahlen oder Kennzahlen.", B1, 850),
            ("kennzahl", "Hilfen zur Erziehung", "nicht im Dokument", "Keine Fallzahlen, nur Kostensätze und das Verhältnis ambulanter, teilstationärer und stationärer Leistungen; Fälle nur bei der Inobhutnahme.", B1, 1084),
            ("kennzahl", "1.33101 Soziale Aufwendungen pro EW", "nicht im Dokument", "Der Plan 2026 druckt hier die Jahre 2023 bis 2025, einen Wert 2026 gibt es nicht.", B1, 883)):
        neu("luecke", haushaltsjahr=2026, bereich=bereich, bezug=bezug, art=art, text=text, dokument_id=d, pdf_seite=s)
    for f in (FASSUNG, NACHTRAG):                    # 20 Abweichungen, alle aus demselben nicht gedruckten Objekt
        for z in (5, 6, 9, 12, 14, 17, 18, 22, 24, 25):
            neu("erklaerungen", pruef_art="Produkte → Teilhaushalt", bezug=f"{f} Ergebnisplan 26_GB_III Z. {z} 2024",
                erklaerung="Ergebnis 2024: Der Geschäftsbereich (Band I S. 685) enthält das Objekt 1117 Betriebskosten, das Band I nicht als Produkt druckt. "
                           "Im Entwurf steht es auf S. 699. Ansatz 2025 bis Plan 2029 sind nicht betroffen.")


def seite_auflage(nr):
    """PDF-Seite der Beitrittsvorlage, auf der die Regelung Nr. nr steht (0 = Einleitungssatz)."""
    suche = {0: "nicht beanstandet", 1: "30. November 2026", 2: "30. September 2026", 3: "867.000 EUR", 4: "253.116.800 EUR", 5: "20.000.000 EUR", 6: "Wiederbesetzung"}[nr]
    treffer = [s for s, t in enumerate(T[BEI], 1) if suche in t]
    return treffer[0]


def schreibe():
    AUS.mkdir(exist_ok=True)
    for name, zeilen in tab.items():
        felder = list(dict.fromkeys(k for z in zeilen for k in z))
        with open(AUS / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, felder, delimiter=";", restval="", lineterminator="\n")
            w.writeheader()
            w.writerows(zeilen)
        print(f"   {name}: {len(zeilen)}")


def main():
    fehlt = [str(p) for p in DATEI.values() if not p.exists()]
    if fehlt:
        print("Halle: PDFs nicht vorhanden, daten/ bleibt unverändert:", ", ".join(fehlt))
        return
    stand = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in (*DATEI.values(), pathlib.Path(__file__), HIER / "einstufung.csv"))
    if (HIER / "stand.txt").exists() and (HIER / "stand.txt").read_text(encoding="utf-8") == stand:
        print("Halle: PDFs, Skript und Einstufung unverändert.")
        return
    import pdfplumber
    for d, p in DATEI.items():
        t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace").split("\f")
        T[d] = t[:-1]
    with open(HIER / "einstufung.csv", encoding="utf-8", newline="") as f:
        einst = {r["produkt_nr"]: r for r in csv.DictReader(f, delimiter=";")}
    feste()
    produkte = ergebnisplaene()
    if fehlend := {p[2:] for p in produkte} ^ set(einst):
        sys.exit(f"einstufung.csv passt nicht zu den Produkten: {sorted(fehlend)}")
    nachtrag()
    vorbericht()
    erlaeuterungen()
    with pdfplumber.open(DATEI[B1]) as pdf:
        blaetter(pdf, produkte, einst)
    for r in einst.values():
        for sk in r["sk_produkt_nr"].split() or [""]:
            neu("zuordnung", haushaltsjahr=2026, produkt_nr=r["produkt_nr"], sk_produkt_nr=sk, abgrenzung=r["abgrenzung"], kommunale_ebene=r["kommunale_ebene"],
                bezugsgroesse="Einwohner gesamt", bezug_stichtag=STICHTAG, vergleichsstatus=r["vergleichsstatus"], begruendung=r["begruendung"])
    for o in stellenplan():
        print("   Stellen:", o)
    schreibe()
    (HIER / "stand.txt").write_text(stand, encoding="utf-8")


if __name__ == "__main__":
    main()
