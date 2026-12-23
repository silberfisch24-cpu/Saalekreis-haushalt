"""Burgenlandkreis, Haushalt 2026: liest Planentwurf, Vorbericht, Stellenplan und Änderungsanlagen aus und schreibt daten/*.csv.

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/blk/erfassen.py [--neu]
Ohne --neu passiert nichts, solange PDFs und Skript unverändert sind (daten/stand.json) oder die PDFs fehlen.
Von Hand gepflegt und hier nicht überschrieben: fassung, satzung, aufsicht, einwohner, textbezug, zuordnung, luecke, erklaerungen (.csv).
Texte mit pdftotext -layout, Stellen je Produkt über Wortkoordinaten (pdfplumber). Personennamen werden nicht übernommen.
"""
import csv, hashlib, json, pathlib, re, subprocess, sys

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[2]
DATEN, RAW = HIER / "daten", ROOT / "raw" / "pdf" / "vergleich"
URL = "https://www.ratsinfo-online.de/blk-bi/vo020.asp?VOLFDNR=3225"
HJ = 2026
DOKS = {  # dokument_id: (Datei, Fassung, Art, Titel, Vorlage, Stand, Seiten, vollständig, Hinweis)
    "BLK_HH2026_ENTWURF": ("BLK_HH2026_HH-Planentwurf-2026-01-21.pdf", "Entwurf", "Haushaltsplan", "Haushaltsplan 2026, Entwurf mit Vorbericht und Stellenplan", "26/0186", "2026-01-21", 631, 1, ""),
    "BLK_HH2026_AEND_UEBERSICHT": ("BLK_HH2026_Anl1_Aenderungen-Planentwurf-Uebersicht-2026-03-18.pdf", "Beschluss", "Änderungsliste", "Änderungen zum Planentwurf 2026 – Übersicht", "26/0186 Anl. 1", "2026-03-18", 1, 1, ""),
    "BLK_HH2026_AEND_KONTEN": ("BLK_HH2026_Anl2_Aenderungen-Planentwurf-Konten-2026-03-18.pdf", "Beschluss", "Änderungsliste", "Änderungen zum Planentwurf 2026 – Konten", "26/0186 Anl. 2", "2026-03-18", 1, 1, ""),
    "BLK_HH2026_SATZUNG": ("BLK_HH2026_Anl3_HH-Satzung-mit-Aenderungen-2026-03-18.pdf", "Beschluss", "Satzung", "Haushaltssatzung 2026 mit Änderungen", "26/0186 Anl. 3", "2026-03-18", 2, 1, ""),
    "BLK_HH2026_ERGEBNISPLAN": ("BLK_HH2026_Anl4_Ergebnisplan-mit-Aenderungen-2026-03-18.pdf", "Beschluss", "Haushaltsplan", "Ergebnisplan 2026 mit Änderungen", "26/0186 Anl. 4", "2026-03-18", 2, 1, "nur Gesamtplan"),
    "BLK_HH2026_FINANZPLAN": ("BLK_HH2026_Anl5_Finanzplan-mit-Aenderungen-2026-03-18.pdf", "Beschluss", "Haushaltsplan", "Finanzplan 2026 mit Änderungen", "26/0186 Anl. 5", "2026-03-18", 2, 1, "nur Gesamtplan"),
    "BLK_HH2026_HKK": ("BLK_HH2026_HKK-Fortschreibung-2026-02-18.pdf", "", "Konsolidierungskonzept", "Haushaltskonsolidierungskonzept, Fortschreibung", "26/0187", "2026-02-18", 24, 1, ""),
    "BLK_HH2026_LVWA_PM": ("LVwA_PM_2026-05-08_HH2026_Burgenlandkreis.pdf", "Beschluss", "Pressemitteilung", "Landesverwaltungsamt genehmigt Haushaltssatzung 2026 des Burgenlandkreises unter Auflagen", "", "2026-05-08", 3, 1, "Ersatz für die Verfügung, die nicht vorliegt"),
}
STALA = dict(dokument_id="STALA_6A102_2024_2", haushaltsjahr=HJ, fassung="", art="Statistik", titel="Bevölkerung der Gemeinden, 2. Halbjahr 2024 (Statistischer Bericht A I, A II, A III)",
             vorlage_nr="6A102", stand_datum="2024-12-31", datei="/mnt/project-files/vergleichskreise/gemeinsam/6A102_06_2024_A.pdf",
             sha256="8360ed1c06ef530c1de485d58d45822d3135e90d9d1a2bbf4b85467d96b6a9df", seiten=41,
             quelle_url="https://www.statistischebibliothek.de/mir/receive/STHeft_mods_00012012", vorzeichen="", vollstaendig=1, hinweis="Stand 31.12.2024")
SPALTEN = [(2024, "Ist"), (2025, "Ansatz"), (2026, "Ansatz"), (2027, "Finanzplanung"), (2028, "Finanzplanung"), (2029, "Finanzplanung"), (2026, "VE")]
ZAHL = r"-?\s?\d{1,3}(?:\.\d{3})*(?:,\d{2})?"
THEMA = {"3411": "UVG", "341": "UVG", "36330": "HZE", "36331": "HZE", "36340": "HZE", "547": "OEPNV", "241": "SBEF", "361": "KITA", "312": "KDU", "314": "EGH",
         "313": "ASYL", "315": "ASYL", "346": "WOGG", "31140": "KRH", "31": "SOZ", "33": "SOZ", "34": "SOZ", "35": "SOZ", "21": "SCHULE", "22": "SCHULE", "23": "SCHULE", "24": "SCHULE",
         "25": "KULTUR", "26": "KULTUR", "27": "KULTUR", "28": "KULTUR", "42": "KULTUR", "57110": "KULTUR", "611": "KU"}


def seiten(datei):
    r = subprocess.run(["pdftotext", "-layout", str(RAW / datei), "-"], capture_output=True, text=True, check=True)
    return [""] + r.stdout.split("\f")           # Index = PDF-Seite


def betrag(s):
    return float(re.sub(r"\s", "", s).replace(".", "").replace(",", "."))


def thema(nr):
    return next((THEMA[nr[:n]] for n in (5, 4, 3, 2) if nr[:n] in THEMA), "SONST")


def tabelle(text, n):
    """Zeilen eines Musterblatts: (zeile_nr, sachkonto, bezeichnung, [n Druckwerte])."""
    aus, akt = [], None
    for l in text.splitlines():
        if re.match(r"\s*(Einzahlungen|Auszahlungen|Investitionstätigkeit)\s*$", l) or not l.strip():
            if not l.strip() and akt and len(l) == 0:
                pass
            continue
        m = re.match(rf"^\s*(?:(\d{{1,2}})\.?\s+|•\s*(\d{{6}})\s+)(\S.*?)((?:\s+{ZAHL}){{{n}}})\s*$", l)
        if m:
            werte = re.findall(ZAHL, m[4])
            akt = [int(m[1]) if m[1] else None, m[2] or "", re.sub(r"^[+=]\s*", "", m[3]).strip(), werte]
            aus.append(akt)
        elif re.match(r"^\d{5,6} ", l) or re.match(r"^\d{5} ", l.strip()) or l.startswith("Notiz") or re.match(r"^\s+\d+\s*$", l):
            break                                    # Fußteil: Notizen zu Konten, Seitenzahl
        elif akt and re.match(r"^\s{10,}\S", l) and not re.search(r"\s{3,}\S", l.strip()):
            akt[2] += " " + l.strip()                # umbrochene Bezeichnung
    zeile = None
    for a in aus:
        if a[1]:
            a[0] = zeile
        else:
            zeile = a[0]
    return aus


class Sammler:
    def __init__(self):
        self.t = {}

    def add(self, tab, **z):
        self.t.setdefault(tab, []).append(z)

    def schreibe(self):
        for tab, zeilen in self.t.items():
            sp = list(dict.fromkeys(k for z in zeilen for k in z))
            with open(DATEN / f"{tab}.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, sp, delimiter=";", lineterminator="\n", restval="")
                w.writeheader()
                w.writerows(zeilen)


def werte(s, dok, fassung, plan, ebene, schl, seite, zeilen, gesehen, letzte):
    """letzte: laufende Musterzeile über Seitenumbrüche hinweg. Mehrfach gedruckte Konten werden durchnummeriert (1, 2 …)."""
    for nr, konto, bez, druck in zeilen:
        nr = nr or letzte[0]
        letzte[0] = nr
        k = (plan, ebene, schl, nr, konto)
        neue = []
        gesehen.setdefault(k, []).append(neue)
        if konto and len(gesehen[k]) > 1:
            for n, zz in enumerate(gesehen[k], 1):
                for z in zz:
                    z["unterkonto"] = str(n)
        for (jahr, art), d in zip(SPALTEN, druck):
            s.add("wert", haushaltsjahr=HJ, fassung=fassung, plan=plan, ebene=ebene, schluessel=schl, zeile_nr=nr, sachkonto=konto,
                  unterkonto=str(len(gesehen[k])) if konto and len(gesehen[k]) > 1 else "", bezeichnung=bez, jahr=jahr, wertart=art, betrag_eur=betrag(d),
                  betrag_druck=re.sub(r"\s+", "", d), dokument_id=dok, pdf_seite=seite)
            neue.append(s.t["wert"][-1])


FELDER = {"Kurzbeschreibung": "beschreibung", "Auftragsgrundlage": "auftragsgrundlage", "Zielgruppe": "zielgruppe", "Ziele": "ziele",
          "Erläuterungen/Vermerke": "erlaeuterung"}


def teilplaene(s, b):
    dok, th, produkte, gesehen, letzte, notiz = "BLK_HH2026_ENTWURF", None, {}, {}, {}, []
    for i in range(122, 625):
        t = b[i]
        if m := re.search(r"THH (\d) (.+)", t):
            if m[1] != th:
                th = m[1]
                s.add("teilhaushalt", haushaltsjahr=HJ, th_nr=th, bezeichnung=m[2].strip(), dokument_id=dok, pdf_seite=i)
            schl, ebene = th, "teilhaushalt"
        elif m := re.search(r"^\s{15,}(\d\.\d\.\d\.\d\d) (.+)$", t, re.M):
            schl, ebene = m[1].replace(".", ""), "produkt"
            if schl not in produkte:
                produkte[schl] = dict(haushaltsjahr=HJ, produkt_nr=schl, produkt_nr_druck=m[1], bezeichnung=m[2].strip(), th_nr=th, thema=thema(schl),
                                      zustaendig="", rechtsbindung_druck="", auftragsgrundlage="", beschreibung="", zielgruppe="", ziele="",
                                      erlaeuterung="", dokument_id=dok, pdf_seite=i, pdf_seite_bis=i)
            produkte[schl]["pdf_seite_bis"] = i
        elif "Muster 5" not in t and "Muster 6" not in t:
            continue
        fuss = re.split(r"^(?=\d{6} |\d{5} .*\d{6} )", t, maxsplit=1, flags=re.M)
        for z in re.split(r"^(?=\d{6} |\d{5} .*\d{6} )", fuss[1], flags=re.M) if len(fuss) > 1 else []:
            m = re.match(r"(?:\d{5} .*?)?(\d{6}) (.+)\n([\s\S]*)", z)
            if m and ebene == "produkt":
                text = " ".join(re.sub(r"^Notiz", "", m[3]).split())
                text = re.sub(rf"\s{i}$", "", text).replace(" Notiz ", " ")
                s.add("erlaeuterung", haushaltsjahr=HJ, fassung="Entwurf", ebene="produkt", schluessel=schl, zeile_nr="", jahr="", betrag_eur="",
                      text=f"{m[1]} {m[2].strip()}: {text}", dokument_id=dok, pdf_seite=i)
        if "Ertrags- und Aufwandsarten" in t or "Einzahlungs- und Auszahlungsarten" in t:
            plan, n = ("Ergebnisplan", 6) if "Muster 5" in t else ("Investition", 7)
            werte(s, dok, "Entwurf", plan, ebene, schl, i, tabelle(t, n), gesehen, letzte.setdefault((plan, schl), [None]))
        elif "Muster 5" in t and ebene == "produkt" and len(fuss) >= 1:
            feld = produkte[schl].setdefault("_feld", None)
            for l in fuss[0].splitlines():
                m = re.match(r"^(Kurzbeschreibung|Auftragsgrundlage|Zielgruppe|Ziele|Erläuterungen/Vermerke|Produktverantwortlicher|Produkt\w*)(?:\s{2,}(.*))?$", l)
                if m:
                    feld = FELDER.get(m[1])
                    if m[1] == "Produktverantwortlicher":
                        produkte[schl]["zustaendig"] = re.split(r"\s*[-–]\s*(?=[A-Z])|\s+Götz", m[2] or "")[0].strip()
                    inhalt = m[2]
                else:
                    inhalt = l.strip() if re.match(r"^\s{15,}\S", l) and "Muster 5" not in l and "Teilergebnisplan" not in l \
                        and not re.match(r"^\s*(\d\.\d\.\d\.\d\d .*|\d+)$", l) else None
                if feld and inhalt:
                    produkte[schl][feld] = (produkte[schl][feld] + "\n" + inhalt.strip()).strip()
            produkte[schl]["_feld"] = feld
    for p in produkte.values():
        p.pop("_feld", None)
        s.add("produkt", **p)
    return produkte


def gesamtplaene(s, b):
    gesehen = {}
    for plan, paare in (("Ergebnisplan", (("BLK_HH2026_ENTWURF", "Entwurf", (73, 74)), ("BLK_HH2026_ERGEBNISPLAN", "Beschluss", (1, 2)))),
                        ("Finanzplan", (("BLK_HH2026_ENTWURF", "Entwurf", (75, 76)), ("BLK_HH2026_FINANZPLAN", "Beschluss", (1, 2))))):
        for dok, fassung, ss in paare:
            quelle = b if dok == "BLK_HH2026_ENTWURF" else seiten(DOKS[dok][0])
            for i in ss:
                werte(s, dok, fassung, plan, "gesamt", "gesamt", i, tabelle(quelle[i], 6), {}, [None])


def aenderungen(s):
    dok = "BLK_HH2026_AEND_KONTEN"
    t = seiten(DOKS[dok][0])[1]
    teil, konto_inv = None, None
    zeile = lambda k: {"41": 2, "42": 3, "43": 4, "44": 5, "45": 6, "46": 7, "50": 10, "51": 11, "52": 12, "53": 13, "54": 14, "55": 15, "57": 16}[k[:2]]
    for l in t.splitlines():
        if m := re.match(r"(Erträge|Aufwendungen|Einzahlungen für|Auszahlungen für|Verpflichtungs)", l.strip()):
            teil = m[1]
        m = re.match(r"\s*(\d{5})-(\d{6})\s+(.+?)((?:\s+-?[\d.]+){3,12})\s*$", l)
        mi = re.match(r"\s*(\d{6})\s+(\S.+?)((?:\s+-?[\d.]+){3,12})\s*$", l)
        if k := re.match(r"\s*(\d{5})-(\d{4})-\s*$", l):
            konto_inv = (k[1], k[2])
        if m:
            zahlen = [betrag(x) for x in m[4].split()]
            for j, jahr in enumerate((2026, 2027, 2028, 2029)[: len(zahlen) // 3]):
                alt, neu, diff = zahlen[3 * j: 3 * j + 3]
                s.add("aenderung", haushaltsjahr=HJ, fassung="Beschluss", plan="Ergebnisplan", produkt_nr=m[1], zeile_nr=zeile(m[2]), sachkonto=m[2],
                      bezeichnung=m[3].strip(), massnahme_nr="", jahr=jahr, wertart="Ansatz" if jahr == HJ else "Finanzplanung", alt_eur=alt,
                      differenz_eur=diff, neu_eur=neu, dokument_id=dok, pdf_seite=1)
        elif mi and konto_inv:
            zahlen = [betrag(x) for x in mi[3].split()]
            nr = {"681105": 1, "783105": 11}[mi[1]]
            for j, jahr in enumerate((2026, 2027)[: len(zahlen) // 3]):
                alt, neu, diff = zahlen[3 * j: 3 * j + 3]
                art = "VE" if teil == "Verpflichtungs" else "Ansatz" if jahr == HJ else "Finanzplanung"
                s.add("aenderung", haushaltsjahr=HJ, fassung="Beschluss", plan="Investition", produkt_nr=konto_inv[0], zeile_nr=nr, sachkonto=mi[1],
                      bezeichnung=mi[2].strip(), massnahme_nr=konto_inv[1], jahr=jahr, wertart=art, alt_eur=alt, differenz_eur=diff, neu_eur=neu,
                      dokument_id=dok, pdf_seite=1)


def stellen(s, b, produkte):
    dok, st = "BLK_HH2026_ENTWURF", "2025-06-30"
    def zeile(ebene, schl, gruppe, funktion, bew, zahlen, typ, seite, hinweis=""):
        for (jahr, art, tag), z in zip(((2026, "Soll", ""), (2025, "Soll", ""), (2025, "Ist besetzt", st)), zahlen):
            s.add("stelle", haushaltsjahr=HJ, fassung="Entwurf", ebene=ebene, schluessel=schl, gruppe=gruppe, funktion=funktion, bewertung=bew, jahr=jahr,
                  stellenart=art, stichtag=tag, anzahl=betrag(z.replace(",", ",") + ""), zeilentyp=typ, hinweis=hinweis, dokument_id=dok, pdf_seite=seite)
    dez = r"\d{1,3},\d{3}"
    for i in list(range(90, 106)) + [i for i in range(122, 625) if "Anlage zum Teilplan" in b[i]]:
        t = b[i]
        m = re.search(r"Anlage zum Teilplan\s+(\d)", t)
        ebene, schl = ("teilhaushalt", m[1]) if m else ("gesamt", "gesamt")
        gruppe = None
        for l in t.splitlines():
            if m := re.search(r"(?:[AB]\.|Teil [AB]:)\s+(Beamte|Arbeitnehmer|Tarif\w*)", l):
                gruppe = "Beamte" if m[1] == "Beamte" else "Arbeitnehmer"
            m = re.match(rf"^\s*(\S.*?)\s+([ABES]\d{{1,2}}[a-zü]*(?: [A-Z]\w*)?)\s+({dez})\s+({dez})\s+({dez})\s*(.*)$", l)
            if m:
                zeile(ebene, schl, gruppe, m[1], m[2], m.groups()[2:5], "Detail", i, m[6].strip())
                continue
            m = re.match(rf"^\s*(Insgesamt|insgesamt.*?|Summe.*?|Zusammen)\s*:?\s+({dez})\s+({dez})\s+({dez})\s*$", l)
            if m and not m[1].startswith("Summe"):
                zeile(ebene, schl, gruppe, "", "", m.groups()[1:4], "Summe gedruckt", i)
            elif re.search(rf"{dez}\s+{dez}\s+{dez}", l) and not (m and m[1].startswith("Summe")):
                raise SystemExit(f"Stellenplan S. {i}: Zeile nicht erkannt: {' '.join(l.split())}")
    # Stellenübersicht: Produkt × Bewertung, Spalte über die x-Position
    import pdfplumber
    summe = {}
    with pdfplumber.open(RAW / DOKS[dok][0]) as pdf:
        for i in range(106, 116):
            ws = pdf.pages[i - 1].extract_words(x_tolerance=1.5, y_tolerance=2)
            gruppe = "Arbeitnehmer" if "Tarifbeschäftigte" in b[i] else "Beamte"
            kopfzeile = [w for w in ws if re.fullmatch(r"[ABES]\d{1,2}[a-z]?|Zusammen", w["text"])]
            y = min(w["top"] for w in kopfzeile if w["text"] != "Zusammen")
            kopf = [((w["x0"] + w["x1"]) / 2, w["x1"], w["text"]) for w in kopfzeile if abs(w["top"] - y) < 12]
            zeilen = {}
            for w in ws:
                if re.fullmatch(dez, w["text"]):
                    zeilen.setdefault(round(w["top"]), []).append(w)
            for top, zz in sorted(zeilen.items()):
                nr = [w["text"] for w in ws if abs(w["top"] - zz[0]["top"]) < 4 and re.fullmatch(r"\d{5}", w["text"])]
                name = nr[0] if nr else " ".join(w["text"] for w in ws if abs(w["top"] - zz[0]["top"]) < 4 and w["x0"] < 200 and not re.fullmatch(dez, w["text"]))
                if not nr and "Gesamtsumme" not in name:
                    if not name and i == 114:            # gedruckte Zeile ohne Produkt, zählt in der Plansumme mit
                        s.t.setdefault("_ohne", []).append(betrag(zz[-1]["text"]))
                    continue
                for w in zz:
                    sp = min(kopf, key=lambda k: abs(k[1] - w["x1"]))[2]
                    k = ("produkt" if nr else "SUMME", name if nr else "", gruppe, "" if sp == "Zusammen" else sp)
                    summe.setdefault(k, [0.0, i])
                    summe[k][0] = round(summe[k][0] + betrag(w["text"]), 3)
    for (ebene, nr, gruppe, bew), (z, i) in summe.items():
        if ebene == "produkt":
            s.add("stelle", haushaltsjahr=HJ, fassung="Entwurf", ebene="produkt", schluessel=nr, gruppe=gruppe, funktion="", bewertung=bew, jahr=2026,
                  stellenart="Soll", stichtag="", anzahl=z, zeilentyp="Detail" if bew else "Summe gedruckt",
                  hinweis="Summe der gedruckten Zeilen des Produkts", dokument_id=dok, pdf_seite=i)
    for i in (120, 121):                             # Nachwuchs und informatorisch Beschäftigte
        teil = "Nachwuchs"
        for l in b[i].splitlines():
            if "Informatorisch" in l:
                teil = "Sonstige"
            m = re.match(rf"^\s*\d\s+(\S.*?)\s{{2,}}(Ausbildungsvergütung|TV Fleischuntersuchung)\s+({dez})\s+({dez})", l)
            a = re.match(rf"^\s*\d\s+(\S.*?)\s{{2,}}(A ?\d+)\s+({dez})\s+({dez})\s+({dez})", l)
            if m or a:
                for jahr, art, tag, z in ((2026, "Soll", "", (m or a)[3]), (2025, "Ist besetzt", "2025-10-01" if m else "", (m[4] if m else a[5]))):
                    s.add("stelle", haushaltsjahr=HJ, fassung="Entwurf", ebene="gesamt", schluessel="gesamt", gruppe=teil, funktion=(m or a)[1], bewertung=(m or a)[2],
                          jahr=jahr, stellenart=art, stichtag=tag, anzahl=betrag(z), zeilentyp="Detail", hinweis="nachrichtlich, nicht in den Stellen enthalten", dokument_id=dok, pdf_seite=i)
    pruefe_stellen(s, summe)


def pruefe_stellen(s, summe):
    zz = s.t["stelle"]
    def melde(bezug, gedruckt, berechnet, seite):
        d = round(gedruckt - berechnet, 3)
        rund = abs(d) <= 0.0025
        s.add("pruefung", pruef_art="Stellenplan", bezug=bezug, gedruckt=gedruckt, berechnet=round(berechnet, 3), differenz=d,
              ergebnis="ok" if abs(d) < 0.0005 else "Rundung" if rund else "abweichung", erklaerung="", dokument_id="BLK_HH2026_ENTWURF", pdf_seite=seite)
    for z in zz:
        if z["zeilentyp"] == "Summe gedruckt" and z["ebene"] != "produkt":
            teile = [x["anzahl"] for x in zz if x["zeilentyp"] == "Detail" and all(x[k] == z[k] for k in ("ebene", "schluessel", "gruppe", "jahr", "stellenart"))]
            melde(f"{z['ebene']} {z['schluessel']} {z['gruppe']} {z['stellenart']} {z['jahr']}: Funktionen → Summe", z["anzahl"], sum(teile), z["pdf_seite"])
    for g in ("Beamte", "Arbeitnehmer"):
        for jahr, art in ((2026, "Soll"), (2025, "Soll"), (2025, "Ist besetzt")):
            ges = [z for z in zz if z["ebene"] == "gesamt" and z["zeilentyp"] == "Summe gedruckt" and (z["gruppe"], z["jahr"], z["stellenart"]) == (g, jahr, art)]
            th = [z["anzahl"] for z in zz if z["ebene"] == "teilhaushalt" and z["zeilentyp"] == "Summe gedruckt" and (z["gruppe"], z["jahr"], z["stellenart"]) == (g, jahr, art)]
            melde(f"{g} {art} {jahr}: Teilpläne → Gesamt", ges[-1]["anzahl"], sum(th), ges[-1]["pdf_seite"])
        pr = [z["anzahl"] for z in zz if z["ebene"] == "produkt" and z["bewertung"] == "" and z["gruppe"] == g]
        ges = [z for z in zz if z["ebene"] == "gesamt" and z["zeilentyp"] == "Summe gedruckt" and (z["gruppe"], z["jahr"], z["stellenart"]) == (g, 2026, "Soll")]
        ohne = sum(s.t.pop("_ohne", [])) if g == "Arbeitnehmer" else 0
        melde(f"{g} Soll 2026: Produkte → Gesamt" + (f" (einschließlich {ohne:.3f} ohne Produktangabe, S. 114)" if ohne else ""),
              ges[-1]["anzahl"], sum(pr) + ohne, ges[-1]["pdf_seite"])


def texte(s, b):
    """Vorbericht (S. 24–58), Vorbericht zum Stellenplan (S. 78–88) und Konsolidierungskonzept nach Gliederungsnummern."""
    nr = 0
    kopf = re.compile(r"^\s{0,4}(\d(?:\.\d{1,2}){0,4})\.?\s+([A-ZÄÖÜ][^\n]*?)\s*$")
    hkk = seiten(DOKS["BLK_HH2026_HKK"][0])
    for quelle, dok, buch, ss in (("Vorbericht", "BLK_HH2026_ENTWURF", b, range(24, 59)), ("Vorbericht Stellenplan", "BLK_HH2026_ENTWURF", b, range(78, 89)),
                                  ("Konsolidierungskonzept", "BLK_HH2026_HKK", hkk, range(1, 25))):
        akt = None
        def fertig():
            nonlocal nr
            if akt and "\n".join(akt["z"]).strip():
                nr += 1
                s.add("textabschnitt", abschnitt_id=nr, haushaltsjahr=HJ, fassung="Entwurf" if quelle != "Konsolidierungskonzept" else "Beschluss", quelle=quelle,
                      gliederung=akt["g"], titel=akt["t"], text=re.sub(r"\n{2,}", "\n", "\n".join(akt["z"])).strip(), dokument_id=dok, pdf_seite=akt["v"], pdf_seite_bis=akt["b"])
        for i in ss:
            if dok == "BLK_HH2026_HKK" and (m := re.search(r"Anlage ([123])\s*$", buch[i].split("\n", 1)[0])):
                nr_m = re.search(r"Konsolidierungsmaßnahme Nr\.:\s+(\S+)", buch[i])
                bez = re.search(r"Bezeichnung der Maßnahme:\s+(\S.*)", buch[i])
                fertig()
                akt = dict(g=f"Anlage {m[1]}", t=f"Maßnahme {nr_m[1]}: {bez[1].strip()}" if nr_m else
                           {"2": "Übersicht über die geplanten Maßnahmen", "3": "Stand der Umsetzung beschlossener Maßnahmen"}[m[1]], z=[], v=i, b=i)
            inhaltsverz = "Anlage" in (akt or {"g": ""})["g"] or len(re.findall(r"[._]{8,}", buch[i])) > 3
            for l in buch[i].splitlines():
                if re.fullmatch(rf"\s*{i}\s*", l):
                    continue
                m = kopf.match(l)
                if m and not inhaltsverz and len(m[2]) < 110 and not re.search(r"\d,\d|\s{4,}", m[2]) and not m[2].endswith((".", ",", ";")):
                    fertig()
                    akt = dict(g=m[1], t=m[2], z=[], v=i, b=i)
                    continue
                if akt is None:
                    akt = dict(g="", t="Einleitung", z=[], v=i, b=i)
                akt["z"].append(re.sub(r"\s{3,}", "   ", l.strip()))
                if l.strip():
                    akt["b"] = i
        fertig()


def kennzahlen(s, produkte):
    """Kennzahlen druckt der Kreis bewusst nicht (S. 25). Erfasst sind Schülerzahlen aus den Produktblättern, Verschuldung (S. 58) und Stellen (S. 80, 81)."""
    def k(seite, name, einheit, jahr, art, wert, druck, fundort, norm="", produkt="", stichtag="", bezug="keine", definition=""):
        s.add("kennzahl", haushaltsjahr=HJ, fassung="Entwurf", produkt_nr=produkt, name_druck=name, definition_druck=definition, einheit=einheit, jahr=jahr, stichtag=stichtag,
              wertart=art, wert=wert, wert_druck=druck, kennzahl_norm=norm, fundort=fundort, kommunale_ebene="Kreis", bezugsgroesse=bezug,
              vergleichsstatus="gesperrt", vergleich_begruendung="noch nicht mit dem Saalekreis abgeglichen", dokument_id="BLK_HH2026_ENTWURF", pdf_seite=seite)
    for nr, p in produkte.items():
        for m in re.finditer(r"Schuljahr\s*(20\d\d)/\d\d\s*:\s*(\d+) Schüler und Schülerinnen", p["erlaeuterung"]):
            k(p["pdf_seite"], "Schüler und Schülerinnen", "Personen", int(m[1]), "Ist", int(m[2]), m[2], "Produktblatt", "SCHULE_SCHUELER", nr, definition=f"Schuljahr {m[0].split(':')[0].replace('Schuljahr', '').strip()}")
        if m := re.search(r"Schüleranzahl im gemeinsamen Unterricht: (\d+)", p["erlaeuterung"]):
            k(p["pdf_seite"], "Schüleranzahl im gemeinsamen Unterricht", "Personen", 2025, "Ist", int(m[1]), m[1], "Produktblatt", "", nr)
    for jahr, w in zip(range(2021, 2027), (186, 207, 207, 214, 239, 269)):
        k(58, "Pro-Kopf-Verschuldung im Burgenlandkreis", "EUR/Einwohner", jahr, "Plan" if jahr > 2024 else "Ist", w, str(w), "Vorbericht", "SCHULDEN_EW", bezug="Einwohner gesamt", definition="Abb. 17; Stichtag der Einwohnerzahl nicht genannt")
    for name, w, seite in (("Stellen gesamt", "850,906", 80), ("Stellen im aktiven Dienst", "844,906", 80), ("Stellen für die Kernverwaltung", "713,151", 81), ("Fleischhygiene", "8,364", 81),
                           ("Schulen", "59,340", 81), ("Volkshochschule", "16,960", 81), ("Musikschule", "25,091", 81), ("Beamtenplanstellen für das Jobcenter BLK", "22,000", 81)):
        k(seite, name, "Stellen", 2026, "Plan", betrag(w), w, "Stellenplan", "STELLEN_GESAMT" if name == "Stellen gesamt" else "")


def main():
    dateien = [RAW / d[0] for d in DOKS.values()]
    if not all(p.exists() for p in dateien):
        print("PDFs fehlen, nichts zu tun")
        return
    sha = {k: hashlib.sha256((RAW / d[0]).read_bytes()).hexdigest() for k, d in DOKS.items()}
    stand = {"skript": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(), **sha}
    alt = DATEN / "stand.json"
    if "--neu" not in sys.argv and alt.exists() and json.loads(alt.read_text()) == stand:
        print("PDFs und Skript unverändert, nichts zu tun")
        return
    s = Sammler()
    for k, (datei, fassung, art, titel, vorlage, tag, n, voll, hinweis) in DOKS.items():
        s.add("dokument", dokument_id=k, haushaltsjahr=HJ, fassung=fassung, art=art, titel=titel, vorlage_nr=vorlage, stand_datum=tag, datei=f"raw/pdf/vergleich/{datei}",
              sha256=sha[k], seiten=n, quelle_url="" if "LVWA" in k else URL.replace("3225", "3226") if k.endswith("HKK") else URL,
              vorzeichen="Aufwand positiv" if art == "Haushaltsplan" else "", vollstaendig=voll, hinweis=hinweis)
    s.add("dokument", **STALA)
    b = seiten(DOKS["BLK_HH2026_ENTWURF"][0])
    produkte = teilplaene(s, b)
    gesamtplaene(s, b)
    aenderungen(s)
    stellen(s, b, produkte)
    texte(s, b)
    kennzahlen(s, produkte)
    s.schreibe()
    alt.write_text(json.dumps(stand, indent=1) + "\n")
    print({k: len(v) for k, v in s.t.items()})


if __name__ == "__main__":
    main()
