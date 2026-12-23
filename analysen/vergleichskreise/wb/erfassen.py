"""Liest den Haushalt 2026 des Landkreises Wittenberg aus den PDFs und schreibt daten/*.csv (Regeln: ../README.md).

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/wb/erfassen.py     danach: baue_db.py wb
Fehlen die PDFs oder pdftotext, endet das Skript ohne Änderung mit Exit 0. Handgepflegt ist nur eingabe/*.csv:
Zuordnung der Produkte, Satzung, Aufsicht, Kennzahlen aus Fließtext, Lücken. Jede dieser Zahlen wird auf der genannten Seite gesucht.
"""
import csv, hashlib, pathlib, re, shutil, subprocess, sys, unicodedata
from collections import defaultdict

HIER = pathlib.Path(__file__).resolve().parent
QUELLE = pathlib.Path("/mnt/project-files/vergleichskreise/wittenberg")
STALA = pathlib.Path("/mnt/project-files/vergleichskreise/gemeinsam/6A102_06_2024_A.pdf")
HJ, FASSUNG = 2026, "Beschluss"
URL = "https://sitzungsdienst.landkreis-wittenberg.de/bi (Vorlage D 20/021/2025, kvonr 4312)"
URL_HKK = "https://sitzungsdienst.landkreis-wittenberg.de/bi (kvonr 4311)"
# Kurzname → (dokument_id, Dateianfang, Art, Titel, Vorlage, Stand, URL, Hinweis)
DOK = {
    "SATZ": ("WB_HH2026_SATZUNG", "WB_HH2026_4_", "Satzung", "Haushaltssatzung 2026", "D 20/021/2025", "2025-12-08", URL, "Ohne Tagesdatum und Unterschrift"),
    "BES": ("WB_HH2026_BESCHLUSS", "WB_HH2026_26_", "Beschlussauszug", "Beschluss I/079-10/2025 zu Haushaltssatzung und Haushaltsplan 2026", "D 20/021/2025", "2025-12-08", URL, ""),
    "VB": ("WB_HH2026_VORBERICHT", "WB_HH2026_5_", "Vorbericht", "Vorbericht zum Haushalt 2026", "D 20/021/2025", "2025-11-28", URL, ""),
    "ANL1": ("WB_HH2026_EINZELMASSNAHMEN", "WB_HH2026_6_", "Anlage", "Investive Einzelmaßnahmen 2026 (Anlage 1 zum Vorbericht)", "D 20/021/2025", "", URL, ""),
    "GP": ("WB_HH2026_GESAMTPLAN", "WB_HH2026_10_", "Haushaltsplan", "Ergebnis- und Finanzplan 2026 insgesamt", "D 20/021/2025", "2025-11-28", URL, ""),
    "TP": ("WB_HH2026_TEILPLAENE", "WB_HH2026_11_", "Haushaltsplan", "Teilpläne 2026 mit Investitionen und Produktblättern", "D 20/021/2025", "2025-11-28", URL, ""),
    "PUE": ("WB_HH2026_PRODUKTUEBERSICHT", "WB_HH2026_12_", "Haushaltsplan", "Produktübersicht 2026", "D 20/021/2025", "2025-11-28", URL, ""),
    "ST": ("WB_HH2026_STELLENPLAN", "WB_HH2026_13_", "Stellenplan", "Stellenplan 2026 und Stellenübersicht nach Teilplänen", "D 20/021/2025", "2025-10-08", URL, "Seite 47 enthält Personennamen und wird nicht erfasst"),
    "VE": ("WB_HH2026_VE", "WB_HH2026_14_", "Anlage", "Übersicht über die Verpflichtungsermächtigungen", "D 20/021/2025", "", URL, ""),
    "RL": ("WB_HH2026_RUECKLAGEN", "WB_HH2026_15_", "Anlage", "Übersicht über den Stand der Rücklagen", "D 20/021/2025", "", URL, ""),
    "VBK": ("WB_HH2026_VERBINDLICHKEITEN", "WB_HH2026_16_", "Anlage", "Übersicht über den Stand der Verbindlichkeiten", "D 20/021/2025", "", URL, ""),
    "BUD": ("WB_HH2026_BUDGETS", "WB_HH2026_18_", "Anlage", "Budgets 2026", "D 20/021/2025", "", URL, ""),
    "HKK": ("WB_HKK2026", "WB_HKK2026_2_", "Konsolidierungskonzept", "Haushaltskonsolidierungskonzept zum Haushalt 2026", "D 20/020/2025", "", URL_HKK, ""),
    "LIQ": ("WB_LIQ2026", "WB_HKK2026_3_", "Liquiditätskonzept", "Liquiditätskonzept zum Haushalt 2026", "D 20/020/2025", "", URL_HKK, ""),
    "PM": ("WB_HH2026_GENEHMIGUNG_PM", "WB_HH2026_Genehmigung_", "Pressemitteilung", "Landesverwaltungsamt, Pressemitteilung 16/2026", "", "2026-01-19", "https://presse.sachsen-anhalt.de", "Bescheid selbst liegt nicht vor"),
}
B = r"-?\d{1,3}(?:\.\d{3})*(?:,\d\d)?"                     # gedruckter Betrag
SPALTEN = [(2024, "Ist"), (2025, "Ansatz"), (2026, "Ansatz"), (2027, "Finanzplanung"), (2028, "Finanzplanung"), (2029, "Finanzplanung")]
MIT_VE = SPALTEN[:3] + [(2026, "VE")] + SPALTEN[3:]
INV_ZEILE = {"681": 1, "682": 2, "683": 3, "684": 4, "685": 5, "688": 6, "689": 7, "781": 9, "782": 10, "783": 11, "784": 12, "785": 13, "789": 14}
fehler = []


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def lies(name):
    with open(HIER / "eingabe" / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def schreibe(name, zeilen):
    spalten = list(dict.fromkeys(k for z in zeilen for k in z))
    with open(HIER / "daten" / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, spalten, delimiter=";", lineterminator="\n", restval="")
        w.writeheader()
        w.writerows(zeilen)


def seiten(pfad):
    roh = subprocess.run(["pdftotext", "-layout", str(pfad), "-"], capture_output=True, check=True).stdout.decode("utf-8")
    return [unicodedata.normalize("NFKC", s).replace("\u00ad", "-") for s in roh.split("\f")[:-1]]


def flach(text):
    """Text ohne Umbrüche und Trennstriche, nur für die Belegsuche."""
    return re.sub(r"\s+", " ", re.sub(r"-\n\s*", "", text))


def fliess(zeilen):
    """Gedruckte Zeilen zu Absätzen: Einrückung weg, Wortlaut bleibt."""
    text = "\n".join(re.sub(r"\s{2,}", " ", z.strip()) for z in zeilen)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def pruefe(bedingung, text):
    if not bedingung:
        fehler.append(text)


class Werte:
    def __init__(self):
        self.zeilen, self.index = [], {}

    def neu(self, plan, ebene, schluessel, zeile, bez, spalten, betraege, dok, seite, druck="", konto="", unterkonto="", herkunft="gedruckt"):
        pruefe(len(spalten) == len(betraege), f"{plan} {schluessel} Z. {zeile}: {len(betraege)} Beträge statt {len(spalten)}")
        for (jahr, art), b in zip(spalten, betraege):
            wert = zahl(b) if isinstance(b, str) else b
            k = (plan, ebene, schluessel, zeile, konto, unterkonto, jahr, art)
            pruefe(k not in self.index, f"doppelt: {k}")
            self.index[k] = wert
            self.zeilen.append({"haushaltsjahr": HJ, "fassung": FASSUNG, "plan": plan, "ebene": ebene, "schluessel": schluessel, "zeile_nr": zeile,
                                "sachkonto": konto, "unterkonto": unterkonto, "bezeichnung": bez, "jahr": jahr, "wertart": art,
                                "betrag_eur": f"{wert:.2f}", "betrag_druck": b if isinstance(b, str) else "berechnet", "herkunft": herkunft,
                                "dokument_id": DOK[dok][0], "pdf_seite": seite, "druck_seite": druck})


def gesamtplan(s, w):
    """Zahlen stehen auf der letzten Zeile einer umbrochenen Bezeichnung."""
    for nr, plan, letzte in ((0, "Ergebnisplan", 22), (1, "Finanzplan", 30)):
        pruefe(re.search(rf"^\s*{plan}$", s[nr], re.M), f"Gesamtplan S. {nr + 1}: Überschrift {plan} fehlt")
        akt, gelesen = None, 0
        for l in s[nr].split("\n"):
            if l.startswith("Nachrichtlich"):
                break
            m = re.match(rf"^(.*?)((?:\s+{B}){{6}})\s*$", l)
            kopf = re.match(r"^(\d{1,2})\s+(?:[+=–-] )?(\S.*)", l)
            if kopf and int(kopf[1]) == gelesen + 1:
                akt = [int(kopf[1]), ""]
                l = l[kopf.start(2):]
                m = re.match(rf"^(.*?)((?:\s+{B}){{6}})\s*$", l)
            if akt:
                akt[1] += " " + (m[1] if m else l).strip()
                if m:
                    w.neu(plan, "gesamt", "gesamt", akt[0], re.sub(r"\s+", " ", akt[1]).strip(), SPALTEN, m[2].split(), "GP", nr + 1)
                    gelesen, akt = akt[0], None
        pruefe(gelesen == letzte, f"Gesamtplan {plan}: Zeile {gelesen} statt {letzte} erreicht")


def teilplaene(s, w):
    """Teilergebnisplan, Teilfinanzplan, Investitionen gesamt und je Maßnahme. Zahlen stehen auf der ersten Zeile der Bezeichnung."""
    th, teil, namen, mass = None, None, {}, None
    pos = {(r["plan"], int(r["zeile_nr"])): r["bezeichnung"] for r in csv.DictReader(open(HIER.parent / "gemeinsam/positionen.csv", encoding="utf-8", newline=""), delimiter=";")}
    summe, konten, saldo, null = defaultdict(float), [], {}, 0
    for nr, text in enumerate(s, 1):
        zeilen = text.split("\n")
        m = re.search(r"^Teilhaushaltsplan:\s+(\d\d) (.*?)(?: {3,}|$)", text, re.M)
        if not m:
            pruefe(False, f"Teilpläne S. {nr}: kein Kopf")
            continue
        if m[1] != th:
            th, teil, mass = m[1], None, None
            i = next(i for i, l in enumerate(zeilen) if l.startswith("Teilhaushaltsplan:"))
            forts = zeilen[i + 1][:zeilen[i].index("Verantwortlicher:")].strip()
            namen[th] = {"haushaltsjahr": HJ, "th_nr": th, "bezeichnung": (m[2].strip() + " " + forts).strip(), "dokument_id": DOK["TP"][0], "pdf_seite": nr}
        druck = re.search(r"Seite (\d+)\s*$", text)
        pruefe(druck and int(druck[1]) == nr, f"Teilpläne S. {nr}: gedruckte Seitenzahl weicht ab")
        for i, l in enumerate(zeilen):
            m = re.search(r"\s(-)\s", l) if l.lstrip()[:2].isdigit() else None
            if m and (rest := re.search(r"\s(\d{1,3}(?:\.\d{3})+,\d\d)\s*$", "\n".join(zeilen[i + 1:i + 2]))) and teil in ("Finanzplan", "Investition"):
                l = l[:m.start(1)] + "-" + rest[1] + l[m.end(1):]      # Minuszeichen und Betrag stehen auf zwei Zeilen
            if re.match(r"^\s+Teilergebnisplan\s*$", l):
                teil = "Ergebnisplan"
            elif re.match(r"^\s+Teilfinanzplan\s*$", l):
                teil = "Finanzplan"
            elif re.match(r"^\s+2\. Investitionstätigkeit", l):
                teil = "Investition"
            elif "B. Planung einzelner Investitionen" in l:
                teil = "Maßnahmen"
            elif re.match(r"^Produkt\s+\d{10}", l):
                teil, mass = None, None
            if teil in ("Ergebnisplan", "Finanzplan", "Investition"):
                sp = SPALTEN if teil == "Ergebnisplan" else MIT_VE
                m = re.match(rf"^\s*(?:\d{{2,3}} )?\s*(\d{{1,2}})\s+[^\d\s].*?((?:\s+{B}){{{len(sp)}}})\s*$", l)
                if m:
                    w.neu(teil, "teilhaushalt", th, int(m[1]), pos[(teil, int(m[1]))], sp, m[2].split(), "TP", nr)
            elif teil == "Maßnahmen":
                kopf = re.match(r"^(\d{11,22})(?:\s+(\S.*))?$", l)
                m = re.match(rf"^(\d{{6}})\.(\d{{6}})(?: \D.*?)?((?:\s+{B}){{9}})\s*$", l)
                sm = re.match(rf"^= Saldo aus Ein- und(?: Auszahlungen)?((?:\s+{B}){{7,9}})(?:\s+-)?\s*$", l)
                if kopf:
                    mass = [kopf[1], (kopf[2] or "").strip(), nr, defaultdict(float), defaultdict(int), set()]
                elif m and mass:
                    betraege = m[3].split()[:7]                # Spalten 8 und 9 (bisher bereitgestellt, gesamt) sind im Schema nicht vorgesehen
                    konto, z = f"{m[1]}.{m[2]}", INV_ZEILE.get(m[2][:3])
                    pruefe(z, f"S. {nr}: Konto {konto} ohne Musterzeile")
                    mass[4][konto] += 1
                    if any(zahl(b) for b in betraege):
                        konten.append((mass, z, konto, mass[4][konto], betraege, nr))
                        for sp, b in zip(MIT_VE, betraege):
                            mass[3][(z, sp)] += zahl(b)
                    else:
                        null += 1
                elif sm and mass:
                    for i, sp in enumerate(MIT_VE):
                        ein = sum(v for (z, q), v in mass[3].items() if q == sp and z < 8)
                        aus = sum(v for (z, q), v in mass[3].items() if q == sp and z > 8)
                        g = zahl(sm[1].split()[i])
                        soll = ein - aus
                        if sp[1] != "VE":
                            pruefe(abs(g - soll) < 0.01, f"S. {nr}: Maßnahme {mass[0]} Saldo {sp}: gedruckt {g}, berechnet {soll:.2f}")
                        summe[(th, sp)] += g
                    saldo[(th, mass[0])] = (mass, sm[1].split()[:7], nr)
                    mass = [mass[0], mass[1], mass[2], mass[3], mass[4], {"zu"}]
                elif mass and not mass[5] and not mass[4] and l.strip() and not re.match(r"^(Seite| |\.$|Landkreis|Teilhaus)", l) and "   " not in l.strip():
                    mass[1] += " " + l.strip()
    rest = []
    # Maßnahmen: nur mit Beträgen; Schlüssel = Teilhaushalt-Maßnahmenummer
    for (t, nummer), (ma, betraege, nr) in saldo.items():
        if not ma[3]:
            continue
        key, bez = f"{t}-{nummer}", re.sub(r"- (?=[a-zäöü])", "", ma[1])
        for z in sorted({z for z, _ in ma[3]}):
            w.neu("Investition", "massnahme", key, z, bez, MIT_VE, [round(ma[3].get((z, sp), 0.0), 2) for sp in MIT_VE], "TP", nr, herkunft="berechnet")
        w.neu("Investition", "massnahme", key, 16, bez, MIT_VE, betraege, "TP", nr)
    for ma, z, konto, lfd, betraege, nr in konten:
        t = next(t for (t, n), v in saldo.items() if v[0][3] is ma[3])
        mehrfach = ma[4][konto] > 1
        w.neu("Investition", "massnahme", f"{t}-{ma[0]}", z, re.sub(r"- (?=[a-zäöü])", "", ma[1]), MIT_VE, betraege, "TP", nr, konto=konto, unterkonto=str(lfd) if mehrfach else "")
    for t in namen:
        for z, plan in ((25, "Ergebnisplan"), (16, "Finanzplan"), (16, "Investition")):
            pruefe(all((plan, "teilhaushalt", t, x, "", "", 2026, "Ansatz") in w.index for x in range(1, z + 1)), f"TH {t} {plan}: Zeilen fehlen")
        for sp in MIT_VE:
            g = w.index[("Investition", "teilhaushalt", t, 16, "", "", *sp)]
            if sp[1] != "VE" and abs(g - summe[(t, sp)]) > 0.01:
                rest.append((t, sp[0], g - summe[(t, sp)], w.index[("Investition", "teilhaushalt", t, 9, "", "", *sp)]))
    return namen, null, rest


FELDER = {"Kurzbeschreibung": "beschreibung", "Auftragsgrundlage": "auftragsgrundlage", "Ziele": "ziele", "Zielgruppen": "zielgruppe",
          "Leistungsart": "rechtsbindung_druck", "Leistungswirkung": "wirkung", "Leistungscharakter": "charakter", "Leistungsumfang": "leistungen"}
KOPF = re.compile(r"^\s+Kennzahlen\s+Ist 2023\s+Ist 2024\s+Plan 2025\s+Plan 2026\s*$")
KZ_SPALTEN = [(2023, "Ist"), (2024, "Ist"), (2025, "Plan"), (2026, "Plan")]
KZ_WERT = r"(?:-?\d[\d.,]*\d\*?|-?\d\*?|n\.e\.)"


def produktblaetter(s):
    produkte, kennz = {}, []
    p = feld = kopf = th = None
    for nr, text in enumerate(s, 1):
        zeilen = text.split("\n")
        th = re.search(r"^Teilhaushaltsplan:\s+(\d\d)", text, re.M)[1]
        kopfzeilen = 3 + next(i for i, l in enumerate(zeilen) if l.startswith("Teilhaushaltsplan:"))
        for i, l in enumerate(zeilen):
            if i < kopfzeilen or re.match(r"^\s*Seite \d+\s*$", l):
                continue
            m = re.match(r"^Produkt\s+(\d{10})\s+(\S.*)$", l)
            if m:
                pruefe(m[1].endswith("0000"), f"Produktnummer {m[1]}")
                p = {"nr": m[1][:6], "druck": m[1], "titel": m[2].strip(), "th": th, "seite": nr, "bis": nr, "f": defaultdict(list), "fuss": [], "kz": []}
                pruefe(p["nr"] not in produkte, f"Produkt {p['nr']} doppelt")
                produkte[p["nr"]], feld = p, "titel"
                continue
            if p is None:
                continue
            if re.match(r"^\s+Teilergebnisplan\s*$", l):
                p = feld = None
                continue
            if l.strip() in FELDER:
                feld = FELDER[l.strip()]
            elif KOPF.match(l):
                feld, p["enden"], p["bis"] = "kennzahlen", [m.end() for m in re.finditer(r"(?:Ist|Plan) 20\d\d", l)], nr
            elif l.strip():
                p["bis"] = nr
                if feld == "titel":
                    p["titel"] += " " + l.strip()
                elif feld == "kennzahlen":
                    kennzahlzeile(p, l, nr)
                else:
                    p["f"][feld].append(l)
            elif feld not in ("titel", "kennzahlen"):
                p["f"][feld].append("")
    return produkte


def kennzahlzeile(p, l, nr):
    if re.match(r"^\s*\*", l) or p["fuss"]:
        p["fuss"].append(l)
        return
    # Werte stehen rechts der Bezeichnung mit mindestens zwei Leerzeichen Abstand
    m = re.match(rf"^\s+(\S.*?)((?:\s{{2,}}{KZ_WERT}){{1,4}})\s*$", l)
    if not m:
        p["kz"][-1]["name"] += " " + l.strip()
        return
    werte = [(x[0], m.start(2) + x.end()) for x in re.finditer(KZ_WERT, m[2])]
    if len(werte) == 4:
        plaetze = range(4)
    else:                                                       # Spalte mit dem nächsten rechten Rand der Überschrift
        plaetze = [min(range(4), key=lambda i: abs(p["enden"][i] - e)) for _, e in werte]
        pruefe(len(set(plaetze)) == len(werte), f"S. {nr}: Kennzahlspalten nicht eindeutig: {l.strip()}")
        print(f"   Hinweis: S. {nr} Produkt {p['nr']}: {len(werte)} Werte, Spalten {[KZ_SPALTEN[i] for i in plaetze]}: {re.sub(' +', ' ', l).strip()}")
    p["kz"].append({"name": m[1], "seite": nr, "werte": [(KZ_SPALTEN[i], v) for i, (v, _) in zip(plaetze, werte)]})


NORM = {("311400", "Fallzahlen"): "KRH_FAELLE"}


def bezug(name, produkt):
    """Bezugsgröße laut Bezeichnung. Der Plan nennt keinen Stichtag; nur bei Einwohnern steht er im Vorbericht."""
    if re.search(r"je Einwohner (im Alter von \d+-\d+ Jahren)", name):
        return "Einwohner " + re.search(r"(\d+-\d+)", name)[1].replace("-", "–"), ""
    if "Einwohner" in name and "ausländisch" not in name:
        return "Einwohner gesamt", "2024-12-31"
    if "Fallzahlen" in name or "Kostendeckungsgrad" in name or "Anteil" in name:
        return "keine", ""
    if "Empfängerdichte" in name:
        return "Einwohner (Altersabgrenzung nicht genannt)", ""
    m = re.search(r"\bje (.*?)(?: - in|$)", name)
    pruefe(m, f"Bezugsgröße fehlt: {name}")
    return m[1].strip() if m else "?", ""


def kennzahlen(produkte):
    aus = []
    for p in produkte.values():
        for k in p["kz"]:
            name = re.sub(r"\s+", " ", k["name"]).strip()
            einheit = "EUR" if "in €" in name or name.startswith("Kosten je") else "%" if "in %" in name else "Fälle" if name.startswith("Fallzahlen") else "VbE" if name.startswith("VbE") else ""
            pruefe(einheit, f"Einheit fehlt: {name}")
            groesse, stichtag = bezug(name, p["nr"])
            for (jahr, art), v in k["werte"]:
                rein = v.rstrip("*")
                wert = f"{zahl(rein):.2f}" if re.fullmatch(B, rein) else ""
                grund = "Freigabe durch P offen."
                if name.startswith("Produktkosten") or "Kosten" in name:
                    grund = "Produktkosten enthalten Personal und Sachkosten nach örtlicher Zuordnung; Berechnung laut Plan nicht erläutert. " + grund
                if jahr != HJ:
                    grund = "Nicht Planjahr 2026 (Regel 3)."
                aus.append({"haushaltsjahr": HJ, "fassung": FASSUNG, "produkt_nr": p["nr"], "name_druck": name, "definition_druck": fliess(p["fuss"]).replace("\n", " "),
                            "einheit": einheit, "jahr": jahr, "stichtag": "", "wertart": art, "wert": wert, "wert_druck": v,
                            "kennzahl_norm": NORM.get((p["nr"], name), ""), "fundort": "Produktblatt", "kommunale_ebene": "Kreis",
                            "bezugsgroesse": groesse, "bezug_stichtag": stichtag if jahr == HJ else "", "vergleichsstatus": "gesperrt",
                            "vergleich_begruendung": grund, "dokument_id": DOK["TP"][0], "pdf_seite": k["seite"]})
    return aus


def produktuebersicht(s, w, produkte):
    """Je Produkt Erträge, Aufwendungen, Ergebnis einschließlich interner Leistungen. Zeilen 9, 17 und 22 nur, wo der Teilplan keine bucht."""
    p, akt, ohne_blatt, sperre = {}, None, [], defaultdict(set)
    for nr, text in enumerate(s, 1):
        for l in text.split("\n"):
            m = re.match(rf"^\s*(\d{{6}})?((?:\s+{B}){{6}})\s*$", l)
            if m:
                if m[1]:
                    akt = m[1]
                    p[akt] = (nr, [])
                p[akt][1].append(m[2].split()[:3])
    pruefe(all(len(v[1]) == 3 for v in p.values()), "Produktübersicht: Produkt ohne drei Zeilen")
    pruefe(set(produkte) <= set(p), f"Produktblatt ohne Zeile in der Übersicht: {set(produkte) - set(p)}")
    for nummer, (nr, (e, a, r)) in p.items():
        if nummer not in produkte:
            ohne_blatt.append(nummer)
            pruefe(not any(zahl(x[0]) for x in (e, a, r)), f"Produkt {nummer} ohne Blatt, aber mit Ansatz 2026")
            continue
        th = produkte[nummer]["th"]
        for i, sp in enumerate(((2026, "Ansatz"), (2025, "Ansatz"), (2024, "Ist"))):
            pruefe(abs(zahl(e[i]) - zahl(a[i]) - zahl(r[i])) < 0.01, f"Produkt {nummer} {sp}: Ergebnis ungleich Erträge minus Aufwendungen")
            w.neu("Ergebnisplan", "produkt", nummer, 25, "Ergebnis", [sp], [r[i]], "PUE", nr)
            if any(w.index[("Ergebnisplan", "teilhaushalt", th, z, "", "", *sp)] for z in (19, 20, 23, 24)):
                sperre[sp].add(th)
                continue
            w.neu("Ergebnisplan", "produkt", nummer, 9, "Erträge", [sp], [e[i]], "PUE", nr)
            w.neu("Ergebnisplan", "produkt", nummer, 17, "Aufwendungen", [sp], [a[i]], "PUE", nr)
            w.neu("Ergebnisplan", "produkt", nummer, 22, "Ergebnis vor internen Leistungen (im Teilplan keine gebucht)", [sp], [round(zahl(r[i]), 2)], "PUE", nr, herkunft="berechnet")
        # Gegenprobe der Fassung: Erträge und Aufwendungen je Teilplan
    summe = defaultdict(float)
    for nummer, (nr, z) in p.items():
        for i, sp in enumerate(((2026, "Ansatz"), (2025, "Ansatz"), (2024, "Ist"))):
            for j in range(3):
                summe[(produkte[nummer]["th"] if nummer in produkte else "?", sp, j)] += zahl(z[j][i])
    for th in {q["th"] for q in produkte.values()}:
        g = lambda z: w.index[("Ergebnisplan", "teilhaushalt", th, z, "", "", 2026, "Ansatz")]
        for j, soll in enumerate((g(9) + g(19) + g(23), g(17) + g(20) + g(24), g(25))):
            pruefe(abs(summe[(th, (2026, "Ansatz"), j)] - soll) < 0.01, f"TH {th} 2026: Summe der Produkte {summe[(th, (2026, 'Ansatz'), j)]} ungleich Teilplan {soll}")
    return ohne_blatt, sperre, p


def erklaerungen(w, produkte, uebersicht):
    """Abweichungen im Druck der Jahre 2024 und 2025. Im Planjahr 2026 und danach ist keine zulässig."""
    aus, alt = [], (("363310", "51"), ("363320", "51"), ("217104", "23"))     # Produkte ohne Blatt mit Werten vor 2026: Teilplan aus der Differenz
    summe, anzahl = defaultdict(float), defaultdict(int)
    for (plan, ebene, key, z, konto, uk, jahr, art), b in w.index.items():
        if ebene == "produkt" and not konto:
            summe[("t", plan, produkte[key]["th"], z, jahr, art)] += b
            anzahl[("t", plan, produkte[key]["th"], z, jahr, art)] += 1
        elif ebene == "teilhaushalt":
            summe[("g", plan, "gesamt", z, jahr, art)] += b
    je_th = defaultdict(int)
    for p in produkte.values():
        je_th[p["th"]] += 1
    for (stufe, plan, key, z, jahr, art), b in summe.items():
        if stufe == "t" and anzahl[(stufe, plan, key, z, jahr, art)] < je_th[key]:
            continue
        g = w.index.get((plan, "teilhaushalt" if stufe == "t" else "gesamt", key, z, "", "", jahr, art))
        if g is None or art == "VE" or abs(g - b) < 0.005:
            continue
        pruefe(jahr < HJ, f"{plan} {key} Z. {z} {jahr}: gedruckt {g}, Summe {b:.2f}")
        text = "Gesamtplan und Summe der 19 Teilfinanzpläne sind verschieden gedruckt, eine Ursache nennt der Plan nicht. Ansätze ab 2026 stimmen überein."
        if stufe == "t":
            i = {2025: 1, 2024: 2}[jahr]
            q = [(n, [zahl(x[i]) for x in uebersicht[n][1]]) for n, th in alt if th == key]
            fehlt = sum({9: v[0], 17: v[1], 22: v[2], 25: v[2]}[z] for _, v in q)
            if q and abs(g - b - fehlt) < 0.005:
                text = ("Genau der Betrag der Produkte 363310 und 363320, seit 2026 mit 363300 zusammengelegt (Produktblatt, Teilpläne S. 122)." if key == "51"
                        else "Genau der Betrag des Produkts 217104, das es 2026 nicht mehr gibt (Produktübersicht).")
            else:
                pruefe(key in ("61", "63") and jahr == 2024 and abs(abs(g - b) - 64407.84) < 0.005, f"TH {key} Z. {z} {jahr}: Differenz {g - b:.2f} ungeklärt")
                text = "Ergebnis 2024: 64.407,84 EUR Erträge stehen in den Teilplänen bei 61, in der Produktübersicht bei Produkten von 63. Beide zusammen stimmen."
        aus.append({"pruef_art": "Produkte → Teilhaushalt" if stufe == "t" else "Teilhaushalte → Gesamt", "bezug": f"{FASSUNG} {plan} {key} Z. {z} {jahr}", "erklaerung": text})
    return aus


STELLE = re.compile(r"^(\S.*?)\s+([AB]\d{1,2}[a-zA-Z]*|E\d\d[a-c]?|S\d\d[ab]?)\s+(\d+,\d{3})\s+(\d+,\d{3})\s+(\d+,\d{3})(?:\s+(.*))?$")


def stellenplan(s):
    sp = [(2026, "Soll", ""), (2025, "Soll", ""), (2025, "Ist besetzt", "2025-06-30")]
    aus, summe, gedruckt, mehrfach = [], defaultdict(float), {}, defaultdict(int)

    def neu(ebene, key, gruppe, funktion, bew, werte, typ, hinweis, nr):
        for (jahr, art, tag), v in zip(sp, werte):
            aus.append({"haushaltsjahr": HJ, "fassung": FASSUNG, "ebene": ebene, "schluessel": key, "gruppe": gruppe, "funktion": funktion, "bewertung": bew, "jahr": jahr,
                        "stellenart": art, "stichtag": tag, "anzahl": f"{zahl(v):.3f}", "zeilentyp": typ, "hinweis": hinweis, "dokument_id": DOK["ST"][0], "pdf_seite": nr})

    gruppe = None
    for nr in range(7, 44):
        text = s[nr - 1]
        m = re.search(r"Anlage zum Teilplan (\d\d)", text)
        ebene, key = ("teilhaushalt", m[1]) if m else ("gesamt", "gesamt")
        for l in text.split("\n"):
            if re.match(r"^\s*(Teil A: Beamte|A\. Beamte)\s*$", l):
                gruppe = "Beamte"
            elif re.match(r"^\s*(Teil B: Arbeitnehmer|B\. Arbeitnehmer)\s*$", l):
                gruppe = "Arbeitnehmer"
            m = STELLE.match(l)
            if m:
                # Erläuterungen nennen teils einzelne Beschäftigungsverhältnisse: nur kw- und ku-Vermerke übernehmen
                vermerk = "; ".join(re.sub(r"\s+", " ", x) for x in re.findall(r"\d,\d{3}\*\s+K[WU]\s+(?:\d\d\.\d\d\.\d{4}|[AE]\s?\d+\w?)", m[6] or ""))
                neu(ebene, key, gruppe, re.sub(r"\s+", " ", m[1]), m[2], m.group(3, 4, 5), "Detail", vermerk, nr)
                for i in range(3):
                    summe[(key, gruppe, i)] += zahl(m[3 + i])
                continue
            m = re.match(r"^\s*(?:Insgesamt|insgesamt(?: Beschäftigte:)?|Teil \(A \+ B\) mit A II)\s+(\d+,\d{3})\s+(\d+,\d{3})\s+(\d+,\d{3})\s*$", l)
            if m:
                g = "zusammen" if "(A + B)" in l else gruppe
                neu(ebene, key, g, "", "", m.groups(), "Summe gedruckt", "", nr)
                gedruckt[(key, g)] = [zahl(x) for x in m.groups()]
            elif re.search(r"\d+,\d{3}\s+\d+,\d{3}\s+\d+,\d{3}", l):
                pruefe(re.match(r"^\s*(Summe|Teil \(A \+ B\) ohne A II)\s", l), f"Stellenplan S. {nr}: Zeile nicht gelesen: {l.strip()}")
    for (key, g), v in gedruckt.items():
        for i in range(3):
            soll = summe[(key, g, i)] if g != "zusammen" else summe[("gesamt", "Beamte", i)] + summe[("gesamt", "Arbeitnehmer", i)]
            if abs(v[i] - soll) > 0.0005:
                aus_abw.append((f"{key} {g} {sp[i][0]} {sp[i][1]}", v[i], soll))
    for g in ("Beamte", "Arbeitnehmer"):
        for i in range(3):
            t = sum(v[i] for (key, x), v in gedruckt.items() if x == g and key != "gesamt")
            if abs(t - gedruckt[("gesamt", g)][i]) > 0.0005:
                aus_abw.append((f"Teilpläne → gesamt {g} {sp[i][0]} {sp[i][1]}", gedruckt[("gesamt", g)][i], t))
    m = re.search(r"Nachwuchskräfte und informatorisch.*?\n\s*Summe\s+(\d+)\s+(\d+)", s[43], re.S)
    for jahr, art, tag, v in ((2026, "Soll", "", m[1]), (2025, "Ist besetzt", "2025-09-01", m[2])):
        aus.append({"haushaltsjahr": HJ, "fassung": FASSUNG, "ebene": "gesamt", "schluessel": "gesamt", "gruppe": "Nachwuchs", "funktion": "", "bewertung": "", "jahr": jahr, "stellenart": art,
                    "stichtag": tag, "anzahl": f"{int(v)}.000", "zeilentyp": "Summe gedruckt", "hinweis": "Köpfe, nicht Teil der Stellensumme", "dokument_id": DOK["ST"][0], "pdf_seite": 44})
    return aus


aus_abw = []
# Gliederung → Themen und Produkte (eigene Zuordnung, Überschriften liest das Skript aus dem Inhaltsverzeichnis)
BEZUG = {
    "VB": {"1.1.1": ["SONST"], "1.1.3": ["SCHULE"], "1.1.4": ["KU"], "2": ["HKK"], "3.1": ["KDU"], "3.2": ["KU"], "3.2.1": ["KU", "611100", "HZE", "SBEF"], "4.1": ["PERS"], "4.3": ["HZE", "KITA", "SOZ", "ASYL", "UVG"],
           "5.1": ["KITA", "361100"], "5.2": ["536100"], "5.3": ["KDU", "312100"], "5.4": ["HZE", "363300"], "5.5": ["SOZ", "311600"], "5.6": ["537100"], "5.7": ["SBEF", "241100"],
           "5.8": ["UVG", "341100"], "5.9": ["HZE", "362100", "363110", "363120"], "6.1": ["INV"], "6.1.1": ["INV"], "6.1.2": ["INV"], "6.1.3": ["INV"], "6.2": ["INV"], "8.1": ["INV"], "8.2": ["INV"],
           "9": ["LIQ"], "10": ["HKK", "ASYL", "SOZ", "HZE", "PERS"]},
    "HKK": {"3.2": ["KU"], "3.3.4": ["SCHULE"], "3.3.5": ["SBEF", "241100"], "3.3.6": ["KULTUR", "263000", "271000"], "3.3.7": ["SOZ", "311200"], "3.3.8": ["SOZ", "343100"], "3.3.9": ["WOGG", "346100"],
            "3.3.10": ["362100"], "3.3.15": ["KU", "611100"], "3.4": ["PERS"], "4.1": ["HKK", "KU", "611100"], "4.2": ["HKK", "PERS"], "4.3": ["HKK", "PERS"], "4.4": ["HKK"], "4.5": ["HKK"]},
    "LIQ": {"4.1": ["LIQ", "INV"], "4.2": ["LIQ", "INV"]},
}


def abschnitte(s, dok, quelle, standard, verzeichnis, texte, bezuege):
    """Zerlegt ein Dokument nach seinem Inhaltsverzeichnis. Deckblatt, Impressum und Verzeichnis bleiben weg (Personennamen)."""
    inhalt = []
    for l in "\n".join(s[i - 1] for i in verzeichnis).split("\n"):
        m = re.match(r"^\s*(\d{1,2}(?:\.\d{1,2})*)\.?\s+(\S.*?)\s*\.{3,}\s*(\d+)\s*$", l)
        if m:
            inhalt.append((m[1], m[2].strip(), int(m[3])))
    ende = {"VB": 81, "HKK": 26, "LIQ": len(s)}[dok]
    orte, von = [], 0
    alle = [(nr, i, l) for nr in range(inhalt[0][2], ende + 1) for i, l in enumerate(s[nr - 1].split("\n"))]
    alle = [(nr, l) for nr, i, l in alle if not re.match(r"^\s*(Vorbericht zum Haushalt 2026|Haushaltskonsolidierungskonzept zum Haushalt 2026|Liquiditätskonzept zum Haushalt 2026|Landkreis Wittenberg)\s*$", l)
            and not re.match(rf"^\s*{nr}\s*$", l)]
    for gl, titel, seite in inhalt:
        kern = re.sub(r"\W", "", titel)[:14]
        t = next((j for j in range(von, len(alle)) if alle[j][0] >= seite and re.match(rf"^\s*{re.escape(gl)}\.?\s+\S", alle[j][1])
                  and re.sub(r"\W", "", re.sub(rf"^\s*{re.escape(gl)}\.?", "", alle[j][1])).startswith(kern)), None)
        pruefe(t is not None and alle[t][0] == seite, f"{dok} {gl} {titel}: Überschrift nicht auf S. {seite}")
        if t is not None:
            orte.append((gl, titel, t))
            von = t + 1
    for (gl, titel, a), b in zip(orte, [o[2] for o in orte[1:]] + [len(alle)]):
        teil = alle[a:b]
        while teil and not teil[-1][1].strip():
            teil = teil[:-1]
        nr = len(texte) + 1
        texte.append({"abschnitt_id": nr, "haushaltsjahr": HJ, "fassung": FASSUNG, "quelle": quelle, "gliederung": gl, "titel": titel, "text": fliess(l for _, l in teil),
                      "dokument_id": DOK[dok][0], "pdf_seite": teil[0][0], "pdf_seite_bis": teil[-1][0]})
        for x in BEZUG[dok].get(gl, standard):
            bezuege.append({"abschnitt_id": nr, "produkt_nr": x if x.isdigit() else "", "thema": "" if x.isdigit() else x})


def seitentexte(s, dok, quelle, titel, von, bis, themen, texte, bezuege, produkte):
    for nr in range(von, bis + 1):
        text = fliess(l for l in s[nr - 1].split("\n") if l.strip() != "Landkreis Wittenberg")
        if not text:
            continue
        i = len(texte) + 1
        texte.append({"abschnitt_id": i, "haushaltsjahr": HJ, "fassung": FASSUNG, "quelle": quelle, "gliederung": "", "titel": f"{titel}, S. {nr}", "text": text,
                      "dokument_id": DOK[dok][0], "pdf_seite": nr, "pdf_seite_bis": nr})
        for t in themen:
            bezuege.append({"abschnitt_id": i, "produkt_nr": "", "thema": t})
        for p in sorted(set(re.findall(r"^(\d{6}) \d{6}\b", text, re.M)) & produkte):
            bezuege.append({"abschnitt_id": i, "produkt_nr": p, "thema": ""})


def main():
    pfade = {k: next(iter(sorted(QUELLE.glob(d[1] + "*.pdf"))), None) for k, d in DOK.items()} if QUELLE.is_dir() else {}
    if not pfade or None in pfade.values() or not STALA.exists() or not shutil.which("pdftotext"):
        print("wb: PDFs oder pdftotext fehlen, daten/ bleibt unverändert")
        return 0
    (HIER / "daten").mkdir(exist_ok=True)
    s = {k: seiten(p) for k, p in pfade.items()}
    pruefe(not s["HKK"][25].strip(), "Konsolidierungskonzept S. 26 hat jetzt eine Textebene, Abschrift entfernen")
    s["HKK"][25] = (HIER / "eingabe" / "hkk_kapitel_7.txt").read_text(encoding="utf-8")   # Seite liegt nur als Bild vor
    dokumente = [{"dokument_id": d[0], "haushaltsjahr": HJ, "fassung": FASSUNG, "art": d[2], "titel": d[3], "vorlage_nr": d[4], "stand_datum": d[5], "datei": str(pfade[k]),
                  "sha256": hashlib.sha256(pfade[k].read_bytes()).hexdigest(), "seiten": len(s[k]), "quelle_url": d[6], "vorzeichen": "Aufwand positiv" if k in ("GP", "TP", "PUE") else "", "hinweis": d[7]}
                 for k, d in DOK.items()]
    stala = seiten(STALA)
    dokumente.append({"dokument_id": "STALA_6A102_2024_2", "haushaltsjahr": HJ, "fassung": "", "art": "Statistik", "titel": "Statistischer Bericht A I, A II, A III: Bevölkerung der Gemeinden, 2. Halbjahr 2024",
                      "datei": str(STALA), "sha256": hashlib.sha256(STALA.read_bytes()).hexdigest(), "seiten": len(stala), "hinweis": "Fortschreibung auf Basis Zensus 2022"})
    w = Werte()
    gesamtplan(s["GP"], w)
    namen, null, inv_rest = teilplaene(s["TP"], w)
    produkte = produktblaetter(s["TP"])
    pruefe(len(produkte) == 123, f"{len(produkte)} Produktblätter statt 123 (Vorbericht S. 10)")
    ohne_blatt, mit_ilv, uebersicht = produktuebersicht(s["PUE"], w, produkte)

    eingabe = {r["produkt_nr"]: r for r in lies("produkte")}
    pruefe(set(eingabe) == set(produkte), f"eingabe/produkte.csv passt nicht zum Plan: {set(eingabe) ^ set(produkte)}")
    zeilen, zuordnung = [], []
    for nr, p in produkte.items():
        f = {k: fliess(v) for k, v in p["f"].items()}
        zusatz = " · ".join(x for x in (f"Leistungswirkung: {f['wirkung']}" if f.get("wirkung") else "", f"Leistungscharakter: {f['charakter']}" if f.get("charakter") else "", fliess(p["fuss"]).replace("\n", " ")) if x)
        zeilen.append({"haushaltsjahr": HJ, "produkt_nr": nr, "produkt_nr_druck": p["druck"], "bezeichnung": p["titel"].rstrip("*"), "th_nr": p["th"], "thema": eingabe[nr]["thema"],
                       "zustaendig": namen[p["th"]]["bezeichnung"], **{k: f.get(k, "") for k in ("rechtsbindung_druck", "auftragsgrundlage", "beschreibung", "zielgruppe", "ziele", "leistungen")},
                       "erlaeuterung": zusatz, "dokument_id": DOK["TP"][0], "pdf_seite": p["seite"], "pdf_seite_bis": p["bis"]})
        e = eingabe[nr]
        for sk in e["sk_produkte"].split(","):
            # Eigener Vorschlag je Produkt. Eine Ausnahme gilt erst mit Prüfvermerk von P2, bis dahin bleibt sie gesperrt.
            status, grund = "gesperrt", e["begruendung"]
            if e["vorschlag"] == "verwendbar":
                status = "verwendbar"
            elif e["vorschlag"] == "ausnahme":
                status, grund = ("Ausnahme geprüft", grund) if e["pruefvermerk"] else ("gesperrt", "Ausnahme vorgeschlagen, Prüfung durch P2 offen. " + grund)
            elif not e["vorschlag"]:
                grund += " Nachrangiges Thema, Abgrenzung nicht abschließend geprüft."
            zuordnung.append({"haushaltsjahr": HJ, "produkt_nr": nr, "sk_produkt_nr": sk, "abgrenzung": e["abgrenzung"], "kommunale_ebene": "Kreis", "bezugsgroesse": "Einwohner gesamt",
                              "bezug_stichtag": "2024-12-31", "vergleichsstatus": status, "begruendung": grund, "ausnahme_pruefung": e["pruefvermerk"]})

    def belegt(dok, seite, text, was):
        pruefe(text in flach(s[dok][int(seite) - 1]), f"{was}: „{text}“ nicht auf {dok} S. {seite}")

    satzung = []
    for r in lies("satzung"):
        seite = r["pdf_seite"] if r["pdf_seite"] != "*" else next((i for i, t in enumerate(s["SATZ"], 1) if r["beleg"] in flach(t)), 0)
        pruefe(seite, f"Satzung: „{r['beleg']}“ nicht gefunden")
        belegt("SATZ", seite or 1, r["beleg"], r["merkmal"])
        satzung.append({"haushaltsjahr": HJ, "fassung": FASSUNG, "merkmal": r["merkmal"], "wert": r["wert"], "einheit": r["einheit"], "wert_text": r["wert_text"], "dokument_id": DOK["SATZ"][0], "pdf_seite": seite})
    aufsicht = []
    for r in lies("aufsicht"):
        belegt(r["dokument"], r["pdf_seite"], r["text"], "Aufsicht")
        aufsicht.append({"haushaltsjahr": HJ, "fassung": FASSUNG, "art": r["art"], "text": r["text"], "betrag_eur": r["betrag_eur"], "datum": r["datum"], "dokument_id": DOK[r["dokument"]][0], "pdf_seite": r["pdf_seite"]})
    kz = kennzahlen(produkte)
    for r in lies("kennzahl"):
        belegt(r["dokument"], r["pdf_seite"], r["wert_druck"], r["name_druck"])
        dok, seite = r.pop("dokument"), r.pop("pdf_seite")
        kz.append({"haushaltsjahr": HJ, "fassung": FASSUNG, **r, "wert": zahl(r["wert_druck"]), "kommunale_ebene": "Kreis", "vergleichsstatus": "gesperrt", "dokument_id": DOK[dok][0], "pdf_seite": seite})
    stellen = stellenplan(s["ST"])
    for r, jahr, tag in ((x, x["jahr"], x["stichtag"]) for x in list(stellen) if x["gruppe"] == "zusammen"):
        kz.append({"haushaltsjahr": HJ, "fassung": FASSUNG, "produkt_nr": "", "name_druck": "Teil (A + B) mit A II", "definition_druck": "Beamte und Arbeitnehmer ohne Nachwuchs und befristete Stellen" + (", tatsächlich besetzt" if tag else ""),
                   "einheit": "VZÄ", "jahr": jahr, "stichtag": tag, "wertart": "Ist" if tag else "Plan", "wert": r["anzahl"], "wert_druck": r["anzahl"].replace(".", ","), "kennzahl_norm": "" if tag else "STELLEN_GESAMT",
                   "fundort": "Stellenplan", "kommunale_ebene": "Kreis", "bezugsgroesse": "keine", "vergleichsstatus": "gesperrt",
                   "vergleich_begruendung": "Freigabe durch P offen. Aufgabenumfang und Ausgliederungen je Kreis verschieden." if jahr == HJ else "Nicht Planjahr 2026 (Regel 3).", "dokument_id": DOK["ST"][0], "pdf_seite": r["pdf_seite"]})

    m = re.search(r"^15091\s+Wittenberg\s+(\d+) (\d+)\s", stala[8], re.M)
    pruefe(m, "Einwohner im Statistischen Bericht nicht gefunden")
    einwohner = [{"jahr": 2024, "stichtag": "2024-12-31", "anzahl": m[1] + m[2], "altersgruppe": "gesamt", "basis": "Zensus 2022", "dokument_id": "STALA_6A102_2024_2", "pdf_seite": 9}]
    gruppen = (("0–2", r"Kinder im Krippenalter \(0-2 Jahre\)"), ("3–5", r"Kinder Kindergartenalter \(3-5 Jahre\)"), ("6–17", r"Kinder Schulalter \(6-17 Jahre\)"), ("18–45", r"jüngere Erwerbsbevölkerung \(18-45 Jahre\)"),
               ("46–65", r"ältere Erwerbsbevölkerung \(46-65 Jahre\)"), ("über 65", r"Senioren \(über 65\)"))
    for name, muster in gruppen:
        m = re.search(muster + r"\s+(?:[\d.]+\s+){4}([\d.]+)\s*$", s["VB"][4], re.M)
        pruefe(m, f"Altersgruppe {name} fehlt")
        einwohner.append({"jahr": 2024, "stichtag": "2024-12-31", "anzahl": m[1].replace(".", ""), "altersgruppe": name, "basis": "laut Plan, Statistisches Landesamt", "dokument_id": DOK["VB"][0], "pdf_seite": 5})

    texte, bezuege, menge = [], [], set(produkte)
    abschnitte(s["VB"], "VB", "Vorbericht", ["SONST"], (3, 4), texte, bezuege)
    seitentexte(s["ST"], "ST", "Vorbericht Stellenplan", "Erläuterungen zum Stellenplan 2026", 2, 5, ["PERS"], texte, bezuege, set())
    abschnitte(s["HKK"], "HKK", "Konsolidierungskonzept", ["HKK"], (3,), texte, bezuege)
    abschnitte(s["LIQ"], "LIQ", "Liquiditätskonzept", ["LIQ"], (3,), texte, bezuege)
    seitentexte(s["ANL1"], "ANL1", "Anlage 1 zum Vorbericht", "Investive Einzelmaßnahmen 2026", 1, len(s["ANL1"]), ["INV"], texte, bezuege, menge)
    seitentexte(s["BUD"], "BUD", "Anlage Budgets", "Budgets 2026", 1, len(s["BUD"]), ["SONST"], texte, bezuege, set())

    luecken = [{"haushaltsjahr": HJ, "bereich": r["bereich"], "bezug": r["bezug"], "art": r["art"], "text": r["text"], "dokument_id": DOK[r["dokument"]][0] if r["dokument"] else "", "pdf_seite": r["pdf_seite"]} for r in lies("luecke")]
    for (jahr, art), ths in sorted(mit_ilv.items()):
        luecken.append({"haushaltsjahr": HJ, "bereich": "wert", "bezug": f"Produkte: Erträge und Aufwendungen vor internen Leistungen, {art} {jahr}", "art": "nicht im Dokument",
                        "text": f"In den Teilplänen {', '.join(sorted(ths))} sind interne Leistungen gebucht. Die Produktübersicht druckt Erträge und Aufwendungen nur einschließlich dieser Beträge; erfasst ist dort nur das Ergebnis (Zeile 25).",
                        "dokument_id": DOK["PUE"][0], "pdf_seite": 1})
    alt = [n for n in ohne_blatt if any(zahl(x) for z in uebersicht[n][1] for x in z)]
    luecken.append({"haushaltsjahr": HJ, "bereich": "produkt", "bezug": "Produkte ohne Ansatz 2026", "art": "nicht im Dokument",
                    "text": f"Die Produktübersicht führt {len(ohne_blatt)} weitere Nummern ohne Produktblatt und ohne Ansatz 2026: {', '.join(sorted(ohne_blatt))}. Werte aus 2024 oder 2025 haben {', '.join(sorted(alt))}. "
                            "Sie sind nicht erfasst, die Summe der Produkte weicht für 2024 und 2025 deshalb teils vom Teilplan ab.", "dokument_id": DOK["PUE"][0], "pdf_seite": 1})
    luecken.append({"haushaltsjahr": HJ, "bereich": "wert", "bezug": "Investitionen je Maßnahme", "art": "nicht im Dokument",
                    "text": f"{null} Kontenzeilen, die in allen Jahren 0 drucken, sind nicht einzeln erfasst. Die Spalten „Bisher bereitgestellt“ und „Gesamteinzahlungen/-auszahlungen“ sind im Schema nicht vorgesehen.", "dokument_id": DOK["TP"][0], "pdf_seite": 3})
    pruefe({t for t, *_ in inv_rest} <= {"23"}, f"Investitionen ohne Maßnahme: {inv_rest}")
    luecken.append({"haushaltsjahr": HJ, "bereich": "wert", "bezug": "Teilhaushalt 23, Investitionen ohne Maßnahme", "art": "nicht im Dokument",
                    "text": "Zuwendungen für Investitionen (Zeile 9) stehen im Teilhaushalt 23 nur in der Summe, nicht bei den Einzelmaßnahmen. Für 2026 sind es laut Vorbericht S. 67 Tilgungsleistungen für PPP-Objekte. Nicht zugeordneter Saldo: "
                            + "; ".join(f"{j}: {b:.2f} EUR" for _, j, b, _ in inv_rest) + ".", "dokument_id": DOK["TP"][0], "pdf_seite": 34})
    for p in produkte.values():
        if not p["kz"]:
            luecken.append({"haushaltsjahr": HJ, "bereich": "kennzahl", "bezug": p["nr"], "art": "nicht im Dokument", "text": f"Produktblatt „{p['titel']}“ ohne Kennzahl.", "dokument_id": DOK["TP"][0], "pdf_seite": p["bis"]})
    for r in kz:
        if r["wert"] == "":
            luecken.append({"haushaltsjahr": HJ, "bereich": "kennzahl", "bezug": f"{r['produkt_nr']} {r['name_druck']} {r['jahr']}", "art": "nicht im Dokument" if r["wert_druck"] == "n.e." else "nicht lesbar",
                            "text": "Gedruckt ist „n.e.“ (nicht erhoben)." if r["wert_druck"] == "n.e." else f"Druckfehler im Plan: „{r['wert_druck']}“.", "dokument_id": r["dokument_id"], "pdf_seite": r["pdf_seite"]})
    for name, g, b in aus_abw:
        luecken.append({"haushaltsjahr": HJ, "bereich": "stelle", "bezug": name, "art": "nicht im Dokument", "text": f"Gedruckte Summe {g:.3f}, Summe der Einzelzeilen {b:.3f}.", "dokument_id": DOK["ST"][0], "pdf_seite": ""})

    fassung = [{"haushaltsjahr": HJ, "fassung": FASSUNG, "rang": 1, "geltend": 1, "textstand": "beschlossen", "basis_fassung": "", "beschluss_datum": "2025-12-08", "aufsicht_status": "genehmigt mit Auflagen",
                "hinweis": "Beschluss I/079-10/2025. Der Beschlussauszug nennt den Stand 8. Oktober 2025, Plan und Vorbericht tragen den Stand 28.11.2025. Die Gesamtbeträge des Plans stimmen mit der beschlossenen Satzung überein."}]
    # Schutz: keine Personennamen aus Impressum, Unterschriften oder Stellenplan S. 47
    namen_pdf = set(re.findall(r"^([A-ZÄÖÜ][a-zäöüß]+), [A-ZÄÖÜ][a-zäöüß]+\s", s["ST"][46], re.M)) | set(re.findall(r"Gestaltung:\s+\S+ (\S+)", s["VB"][1]))
    pruefe(len(namen_pdf) >= 2, "Namensschutz: Muster greifen nicht")
    alles = "\n".join(str(v) for t in (zeilen, texte, kz, stellen) for z in t for v in z.values())
    for n in namen_pdf:
        pruefe(not re.search(rf"\b{n}\b", alles), "Personenname in den Daten (Impressum oder Stellenplan S. 47)")
    pruefe("@" not in alles, "E-Mail-Adresse in den Daten")
    erkl = erklaerungen(w, produkte, uebersicht)
    if fehler:
        print(f"wb: {len(fehler)} Fehler, daten/ bleibt unverändert")
        for f in fehler[:40]:
            print("   !! " + f)
        return 1
    for name, t in (("dokument", dokumente), ("fassung", fassung), ("satzung", satzung), ("aufsicht", aufsicht), ("einwohner", einwohner), ("teilhaushalt", list(namen.values())), ("produkt", zeilen),
                    ("wert", w.zeilen), ("kennzahl", kz), ("stelle", stellen), ("textabschnitt", texte), ("textbezug", bezuege), ("zuordnung", zuordnung), ("luecke", luecken), ("erklaerungen", erkl)):
        schreibe(name, t)
    print(f"wb: {len(w.zeilen)} Werte, {len(kz)} Kennzahlen, {len(stellen)} Stellenwerte, {len(texte)} Textabschnitte, {len(luecken)} Lücken")
    return 0


if __name__ == "__main__":
    sys.exit(main())
