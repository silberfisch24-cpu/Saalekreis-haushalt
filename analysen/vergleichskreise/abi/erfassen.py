"""Liest den Haushalt 2026 des Landkreises Anhalt-Bitterfeld aus den Original-PDFs und schreibt daten/*.csv (T40).

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/abi/erfassen.py     danach: baue_db.py abi
Fehlt ein PDF oder pdftotext, endet das Skript ohne Änderung mit Exit 0. Regeln und Schema: ../README.md, ../gemeinsam/schema.sql.

Fassungen: Entwurf = Gesamtplan im Ratsinfo (Kreisumlage 43,83 %), Beschluss = Entwurf + drei beschlossene Änderungsanträge
(Kreisumlage 42 %, genehmigt, geltend), Nachtrag1 = Änderungen des 1. Nachtrags auf den Beschluss.
Seitenangaben des Gesamtplans sind PDF-Seiten des Originals mit 7.409 Seiten, auch wenn hier zwei Teildateien gelesen werden.
Der Haushaltsplan 2027 ist keine Quelle.
"""
import csv, hashlib, io, pathlib, re, shutil, subprocess, sys
from collections import defaultdict

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[2]
ABLAGE = pathlib.Path("/mnt/project-files/vergleichskreise")
RATSINFO = "https://ratsinfo.anhalt-bitterfeld.de/bi/getfile.php?id={}&type=do"
KREISSEITE = "https://www.anhalt-bitterfeld.de/de/finanzen.html"
JAHR = 2026
PLAN, SATZ, NT, NTS = "ABI_HH2026_GESAMTPLAN", "ABI_HH2026_SATZUNG", "ABI_HH2026_NT1", "ABI_HH2026_NT1_SATZUNG"
PM, VOLLZUG, NIED, HKK = "ABI_HH2026_GENEHMIGUNG_PM", "ABI_HH2026_VOLLZUG", "ABI_HH2026_NIEDERSCHRIFT", "ABI_HH2026_HKK"
AE_SPORT, AE_JUGEND, AE_KU, FREIW, EINW = "ABI_HH2026_AEA1", "ABI_HH2026_AEA2", "ABI_HH2026_AEA4", "ABI_HH2026_FREIWILLIG", "STALA_6A102_2024_2"
TEIL_A = ABLAGE / "abi/ABI_HH2026_HH-Plan-Gesamt_Teil-A_S1-86.pdf"
TEIL_B = ABLAGE / "abi/ABI_HH2026_HH-Plan-Gesamt_Teil-B_S6290-7409.pdf"
VERSATZ_B, SEITEN_PLAN = 6289, 7409
SHA_PLAN = "80b2938ff26ff8fb8f4a3999e50dcb161fda659eee34cb9b5ef3e9a02cf0ccda"
# dokument_id: (Pfad, Fassung, Art, Titel, Vorlage, Stand, URL, Vorzeichen, Hinweis)
DOKUMENTE = {
    SATZ: (ABLAGE / "abi/ABI_HH2026_Haushaltssatzung_veroeffentlicht.pdf", "Beschluss", "Satzung", "Haushaltssatzung 2026 mit Bekanntmachung", "BV/0203/2026", "2026-03-18", KREISSEITE, "", ""),
    PM: (ABLAGE / "abi/ABI_HH2026_Genehmigung_LVwA-PM_2026-03-09.pdf", "", "Pressemitteilung", "Landesverwaltungsamt genehmigt Haushaltssatzung 2026 unter Auflagen (41/2026)", "", "2026-03-09", "", "", "Der Bescheid selbst liegt nicht vor."),
    VOLLZUG: (ROOT / "raw/pdf/vergleich/ABI_HH2026_HH-Vollzug-30-06-2026.pdf", "", "Vollzugsbericht", "Bericht zum Haushaltsvollzug 2026, Stand 30.06.2026", "", "2026-06-30", "", "", "Nur für Angaben zu Genehmigung und Haushaltssperre verwendet."),
    NIED: (ABLAGE / "abi/ABI_HH2026_Niederschrift-KT-2026-01-29.pdf", "", "Niederschrift", "Niederschrift der 14. Sitzung des Kreistages vom 29.01.2026", "", "2026-01-29", RATSINFO.format(59018), "", "Beleg für die Beschlüsse 103-14/2026 (Konsolidierungskonzept) und 104-14/2026 (Haushaltssatzung)."),
    AE_SPORT: (ABLAGE / "abi/ABI_HH2026_AeA1-Schulsportbudget.pdf", "Beschluss", "Änderungsantrag", "Änderungsantrag Schulsportbudget", "BV/0203/2026", "2026-01-27", RATSINFO.format(58772), "Aufwand positiv", ""),
    AE_JUGEND: (ABLAGE / "abi/ABI_HH2026_AeA2.1-Jugendpauschale.pdf", "Beschluss", "Änderungsantrag", "Änderungsantrag Jugendpauschale, Fassung 29.01.2026", "BV/0203/2026", "2026-01-29", RATSINFO.format(58807), "Aufwand positiv", ""),
    AE_KU: (ABLAGE / "abi/ABI_HH2026_AeA4-Kreisumlage.pdf", "Beschluss", "Änderungsantrag", "Gemeinsamer Änderungsantrag Kreisumlage 42 %", "BV/0203/2026", "2026-01-26", RATSINFO.format(58808), "Aufwand positiv", ""),
    NT: (ROOT / "raw/pdf/vergleich/ABI_HH2026_NT1.pdf", "Nachtrag1", "Nachtragshaushaltsplan", "1. Nachtragshaushaltsplan 2026", "", "2026-08-20", "", "Aufwand positiv", "Die Spalte „bisher“ zeigt die beschlossene Ursprungsfassung."),
    NTS: (ABLAGE / "abi/ABI_NT2026_Nachtragshaushaltssatzung_Bekanntmachung.pdf", "Nachtrag1", "Satzung", "1. Nachtragshaushaltssatzung 2026 mit Bekanntmachung", "", "2026-10-15", KREISSEITE, "", ""),
    HKK: (ABLAGE / "abi/ABI_HH2026_Haushaltskonsolidierungskonzept.pdf", "", "Konsolidierungskonzept", "Haushaltskonsolidierungskonzept 2026, Vorlage vom 15.01.2026", "BV/0202/2026", "2026-01-15", RATSINFO.format(58605), "", "Beschlossen am 29.01.2026 mit einem Änderungsantrag, der hier nicht eingearbeitet ist. Zahlen beziehen sich auf den Entwurf."),
    FREIW: (ROOT / "raw/pdf/vergleich/ABI_HH2026_Freiwillige-Leistungen.pdf", "Entwurf", "Anlage", "Ermittlung der freiwilligen Leistungen, Stand 2026", "BV/0203/2026", "", RATSINFO.format(58706), "", ""),
    EINW: (ABLAGE / "gemeinsam/6A102_06_2024_A.pdf", "", "Statistik", "Statistischer Bericht 6A102, Bevölkerung 2. Halbjahr 2024", "", "2024-12-31", "", "", "Gemeinsame Bezugsgröße für alle Kreise."),
}
ZAHL = r"-?\d{1,3}(?:\.\d{3})*(?:,\d{2})?"
KONTO = re.compile(r"^\s{0,3}(\d{6}|\d{5}\.\d{5})\s+(.*)$")
PRODUKT = re.compile(r"(?:Produkt|Teil(?:ergebnis|finanz)plan \d{4})\s+(\d\.\d\.\d\.\d\.\d\d)\s*$", re.M)
FUSS = re.compile(r"R\d\d_\w{4}:|\d+ / \d\d / \d\d\.\d\d\.\d{4} /")
# Kontengruppe → Zeile des Ergebnisplans, geprüft gegen die gedruckten Teilergebnispläne
ZEILE_E = {"40": 1, "41": 2, "42": 3, "43": 4, "44": 5, "45": 6, "46": 7, "47": 8, "49": 19, "50": 10, "51": 11, "52": 12, "53": 13, "54": 14, "55": 15, "57": 16, "59": 20}
AUFWAND = {10, 11, 12, 13, 14, 15, 16, 20, 24}
BEZ = {}
THEMA = [("3.6.3.3", "HZE"), ("3.6.3.4", "HZE"), ("3.6.1", "KITA"), ("5.4.7", "OEPNV"), ("1.2.2.6.03", "OEPNV"), ("2.4.1", "SBEF"), ("3.1.1.3", "EGH"), ("3.1.4", "EGH"),
         ("3.1.1.4", "KRH"), ("3.1.3.3", "KRH"), ("3.1.3", "ASYL"), ("3.1.5.5", "ASYL"), ("3.1.2", "KDU"), ("3.4.6", "WOGG"), ("3.4.1", "UVG"), ("3.4", "SOZ"), ("3.1", "SOZ"), ("3.3", "SOZ"),
         ("3.5", "SOZ"), ("2.1", "SCHULE"), ("2.2", "SCHULE"), ("2.3", "SCHULE"), ("2.4", "SCHULE"), ("2.", "KULTUR"), ("4.2", "KULTUR"), ("5.7.5", "KULTUR"), ("6.1.1", "KU"), ("1.1.1.4.01", "PERS")]
# Gegenstücke im Saalekreis für die Vorrangthemen. Einstufung und Begründung stehen in EINSTUFUNG, ohne Eintrag bleibt das Produkt ungeprüft und gesperrt.
GEGENSTUECK = {"3.6.3.3.01": ["36331"], "3.6.3.3.02": ["36332"], "3.6.3.4.01": ["36341", "36342", "36343"], "3.6.1.0.01": ["36111"], "5.4.7.0.01": ["54711"], "2.4.1.1.01": ["24111"],
               "3.1.1.1.01": ["31111"], "3.1.1.2.01": ["31121"], "3.1.1.4.01": ["31141"], "3.1.1.5.01": ["31151"], "3.1.1.6.01": ["31161"], "3.1.2.1.01": ["31211"], "3.1.2.2.01": ["31221"],
               "3.1.2.3.01": ["31231"], "3.1.2.4.01": ["31241"], "3.1.2.5.01": ["31251"], "3.1.2.6.01": ["31261"], "3.1.3.1.01": ["31311"], "3.1.3.2.01": ["31321"], "3.1.3.3.01": ["31331"],
               "3.1.3.4.01": ["31341"], "3.1.3.5.01": ["31351"], "3.1.4.1.01": ["31411"], "3.4.1.1.01": ["34111"], "3.4.3.1.01": ["34311"], "3.4.6.1.01": ["34611"], "3.4.5.1.01": ["34511"]}
_HZE = ("Nur als Gesamtsumme 363301 + 363302 + 363401 gegen 36331 + 36332 + 36341 + 36342 + 36343, Zeile 22 ohne Zeile 10 (README A6), und nur ohne die 8.230.600 EUR nach § 9 FAG in 363301 (Konto 411100, S. 6947), die der Saalekreis zentral bucht (411104, HH2026_T1 S. 769). "
        "Rechenweg: 22.599.800 − 2.559.100 Personal + 8.230.600 = 28.271.300 EUR. Zeile 22 zeigt den Abzug nicht, der Wert ohne Abzug darf nie verwendet werden.")
_JOB = "Nur Leistungsaufwand vergleichen (Zeile 17 ohne Zeile 10): Anhalt-Bitterfeld bucht hier Personal des Jobcenters ({}), "
_ASYL = "Unterkunft, Personal und Landeserstattung sind anders verteilt: Anhalt-Bitterfeld bucht die Unterbringung in 315501 (S. 6612), der Saalekreis in 31321 (HH2026_T1 S. 582 bis 584)."
_LINIE = ("Nur die Summe aus 241101 und 547001 mit 24111 und 54711 vergleichen, weil Schülerverkehr und ÖPNV je Kreis verschieden getrennt sind (README A6), Zeile 22, und nur ohne die 1.915.200 EUR nach § 10 FAG in 241101 (Konto 411100, S. 6591), die der Saalekreis zentral bucht (HH2026_T1 S. 769). "
          "Rechenweg: 5.927.100 + 1.540.600 + 1.915.200 = 9.382.900 EUR. Zeile 22 zeigt den Abzug nicht, der Wert ohne Abzug darf nie verwendet werden.")
# Einstufung je Produkt: Abgrenzung, Status, Begründung. Seiten ohne Zusatz: Gesamtplan Anhalt-Bitterfeld.
EINSTUFUNG = {
    "3.6.3.3.01": ("überwiegend gleich", "Ausnahme geprüft", "Beide: Hilfen nach §§ 27 bis 35 SGB VIII einschließlich Beratung nach § 28 (S. 6946, HH2026_T1 S. 652). " + _HZE),
    "3.6.3.3.02": ("gleich", "Ausnahme geprüft", "Beide: unbegleitete minderjährige Ausländer, Kosten überwiegend vom Land erstattet (S. 6953 f., HH2026_T1 S. 657). " + _HZE),
    "3.6.3.4.01": ("überwiegend gleich", "Ausnahme geprüft", "Ein Produkt, im Saalekreis drei: junge Volljährige, Inobhutnahme, Eingliederungshilfe § 35a (S. 6958, HH2026_T1 S. 660, 663, 666). Anhalt-Bitterfeld bucht hier auch Einzelbetreuung nach § 35 (270.000 EUR, S. 6961). " + _HZE),
    "3.6.1.0.01": ("überwiegend gleich", "verwendbar", "Beide: Zuweisungen nach KiFöG und Übernahme von Elternbeiträgen (S. 6930 bis 6934, HH2026_T1 S. 636 bis 638). Nur Zuschuss vergleichen, beide buchen investive Weiterleitungen im Ergebnis. "
                   "In Anhalt-Bitterfeld übersteigt deren Aufwand (2.885.900 EUR, S. 6933) den Ertrag (2.278.600 EUR, S. 6931) um 607.300 EUR, im Saalekreis gleichen sie sich aus (2.417.000 EUR)."),
    "3.1.1.1.01": ("gleich", "verwendbar", "Beide: Hilfe zum Lebensunterhalt, 3. Kap. SGB XII (S. 6866, HH2026_T1 S. 548)."),
    "3.1.1.2.01": ("gleich", "verwendbar", "Beide: Hilfe zur Pflege, 7. Kap. SGB XII. Nur Verwaltung, die Leistung zahlt das Land (S. 6874, HH2026_T1 S. 551)."),
    "3.1.1.4.01": ("gleich", "verwendbar", "Beide: Hilfen zur Gesundheit, 5. Kap. SGB XII (S. 6878, HH2026_T1 S. 554). Leistungsaufwand vergleichen (Zeile 17 ohne Zeile 10)."),
    "3.1.1.5.01": ("überwiegend gleich", "verwendbar", "Beide: Hilfen nach 8. und 9. Kap. SGB XII (S. 6881, HH2026_T1 S. 557). Der Saalekreis nennt hier auch die Verwaltung der Blindenhilfe, Anhalt-Bitterfeld nicht."),
    "3.1.1.6.01": ("gleich", "verwendbar", "Beide: Grundsicherung im Alter und bei Erwerbsminderung, 4. Kap. SGB XII, Leistungen erstattet (S. 6885, HH2026_T1 S. 560). Nur Zuschuss vergleichen."),
    "3.1.2.1.01": ("teilweise", "gesperrt", "Ansatz enthält Landesmittel zum SGB II (405200 mit 3.641.000 EUR, 405300 mit 362.400 EUR, S. 7024), der Saalekreis bucht sie zentral in 61111 (HH2026_T1 S. 769). Zuschuss nicht vergleichbar. "
                   "Freigegeben ist nur der Leistungsaufwand Konto 533300 mit 28.596.000 EUR (S. 7025) gegen 546100 + 546110 des Saalekreises (HH2026_T1 S. 566), P2, PR #428, 23.12.2026. Das Produkt selbst bleibt gesperrt."),
    "3.1.2.3.01": ("überwiegend gleich", "verwendbar", "Beide: einmalige Leistungen nach § 24 Abs. 3 SGB II (S. 7029, HH2026_T1 S. 570). " + _JOB.format("1.613.700 EUR, S. 7030") + "der Saalekreis im Eigenbetrieb."),
    "3.1.2.6.01": ("überwiegend gleich", "verwendbar", "Beide: Bildung und Teilhabe nach § 28 SGB II (S. 7040, HH2026_T1 S. 576). " + _JOB.format("1.605.200 EUR, S. 7041") + "der Saalekreis im Eigenbetrieb."),
    "3.4.5.1.01": ("überwiegend gleich", "verwendbar", "Beide: Bildung und Teilhabe nach § 6b BKGG (S. 7043, HH2026_T1 S. 613). " + _JOB.format("1.605.200 EUR, S. 7044") + "der Saalekreis nur Personal des Sozialamts."),
    **{p: ("teilweise", "gesperrt", _ASYL) for p in ("3.1.3.1.01", "3.1.3.2.01", "3.1.3.3.01", "3.1.3.4.01", "3.1.3.5.01")},
    "3.1.4.1.01": ("gleich", "verwendbar", "Beide: Eingliederungshilfe nach SGB IX. Nur Verwaltung, die Leistung zahlt das Land (S. 6900, HH2026_T1 S. 602)."),
    "3.4.1.1.01": ("überwiegend gleich", "verwendbar", "Beide: Unterhaltsvorschuss (S. 6920, HH2026_T1 S. 633). Nur Zuschuss vergleichen: Rückgriff, Wertberichtigungen und Auflösungen sind verschieden gebucht (S. 6921 bis 6923)."),
    "3.4.3.1.01": ("gleich", "verwendbar", "Beide: Betreuungsbehörde, vor allem Personal (S. 6925, HH2026_T1 S. 608)."),
    "3.4.6.1.01": ("überwiegend gleich", "gesperrt", "Beide: nur Verwaltungskosten der Wohngeldstelle. Nicht je Einwohner des ganzen Kreises vergleichen, weil Städte ab 20.000 Einwohnern Wohngeld selbst bearbeiten. "
                   "Für die Stadt Zerbst arbeitet der Landkreis gegen Erstattung (153.000 EUR, Konto 448219, S. 6913). Zähler und Bezugsgröße müssen zusammenpassen: Aufwand mit 92.333 Einwohnern (einschließlich Zerbst) oder Zuschuss, in dem die Erstattung schon abgezogen ist, mit 71.209 Einwohnern (ohne Zerbst). Nach Prüfung durch P2 weiter gesperrt (PR #428)."),
    "2.4.1.1.01": ("überwiegend gleich", "Ausnahme geprüft", _LINIE), "5.4.7.0.01": ("überwiegend gleich", "Ausnahme geprüft", _LINIE)}
VERMERK_P = "P2, PR #428, 23.12.2026"
_GEBAEUDE = "Gebäudekosten stehen zentral in 111701 und kommen erst durch interne Verrechnung zum Produkt, soweit es Gebäude nutzt. Buchung im Saalekreis und Abgrenzung noch nicht geprüft."
FAG = {"5.4.2.1.01": "3.141.300 EUR nach § 11 FAG"}


def zahl(t):
    return float(t.replace(".", "").replace(",", "."))


def spalten(z, n):
    """(Text davor, gedruckte Werte, Werte) der letzten n Zahlen einer Zeile, sonst None."""
    m = re.search(r"((?:\s+%s){%d})\s*$" % (ZAHL, n), z)
    return (z[:m.start()].strip(), m[1].split(), [zahl(x) for x in m[1].split()]) if m else None


def glatt(t):
    """Eine Zeile; Silbentrennung am Zeilenende aufgelöst."""
    return re.sub(r"(?<=[a-zäöüß])- (?!und |oder |bzw|u\. )(?=[a-zäöüß])", "", re.sub(r"\s+", " ", t)).strip()


def absatz(t):
    """Seitentext ohne Leerzeilen; Spaltenabstände werden zu ' | '."""
    return "\n".join(re.sub(r" {3,}", " | ", z.strip()) for z in t.splitlines() if z.strip())


def seiten(pfad):
    r = subprocess.run(["pdftotext", "-layout", str(pfad), "-"], capture_output=True, check=True)
    return r.stdout.decode("utf-8", "replace").split("\f")[:-1]


def nr(p):
    return p.replace(".", "")


def pruefe(bedingung, text):
    if not bedingung:
        sys.exit("ABBRUCH: " + text)


class Tabellen(dict):
    def neu(self, tabelle, **z):
        self.setdefault(tabelle, []).append(z)

    def wert(self, fassung, plan, ebene, schluessel, zeile, bez, jahr, art, betrag, druck, dok, seite, konto="", usk="", herkunft="gedruckt"):
        self.neu("wert", haushaltsjahr=JAHR, fassung=fassung, plan=plan, ebene=ebene, schluessel=schluessel, th_nr="", zeile_nr=zeile, sachkonto=konto, unterkonto=usk,
                 bezeichnung=bez, jahr=jahr, wertart=art, betrag_eur=round(betrag, 2), betrag_druck=druck, vorlaeufig=1 if art == "Ist" else 0, herkunft=herkunft,
                 dokument_id=dok, pdf_seite=seite, druck_seite=seite - 1 if dok == PLAN else "")

    def schreibe(self):
        ziel = HIER / "daten"
        ziel.mkdir(exist_ok=True)
        for tabelle, zeilen in sorted(self.items()):
            kopf = list(dict.fromkeys(k for z in zeilen for k in z))
            puffer = io.StringIO()
            w = csv.DictWriter(puffer, kopf, delimiter=";", lineterminator="\n", restval="")
            w.writeheader()
            w.writerows({k: f"{v:.10g}" if isinstance(v, float) and abs(v) < 1e7 else f"{v:.2f}" if isinstance(v, float) else v for k, v in z.items()} for z in zeilen)
            pfad = ziel / f"{tabelle}.csv"
            if not pfad.exists() or pfad.read_text(encoding="utf-8") != puffer.getvalue():
                pfad.write_text(puffer.getvalue(), encoding="utf-8")
            print(f"{tabelle:15}{len(zeilen):7}")


SPALTEN6 = [(2024, "Ist"), (2025, "Ansatz"), (2026, "Ansatz"), (2027, "Finanzplanung"), (2028, "Finanzplanung"), (2029, "Finanzplanung")]


def zeile(e_konto):
    return 23 if e_konto.startswith("481") else 24 if e_konto.startswith("581") else ZEILE_E[e_konto[:2]]


def musterzeilen(je_zeile):
    """Salden und Summen des Ergebnisplans aus den Zeilenbeträgen."""
    s = lambda *z: sum(je_zeile.get(i, 0.0) for i in z)
    aus = dict(je_zeile)
    aus[9], aus[17] = s(*range(1, 9)), s(*range(10, 17))
    aus[18], aus[21] = aus[9] - aus[17], s(19) - s(20)
    aus[22] = aus[18] + aus[21]
    aus[25] = aus[22] + s(23) - s(24)
    return {z: round(v, 2) for z, v in aus.items()}


def lies_plan(P, T):
    """Gesamtplan (Entwurf): Gesamt, Budgets, Produktblätter mit Konten, Einzelinvestitionen."""
    budget, konten, summen, texte, budgets, uebersicht, massnahmen = None, {}, {}, {}, {}, {}, []
    gesehen = set()
    for s in range(6328, 7270):
        t = P.get(s, "")
        kopf = [z.strip() for z in t.splitlines() if z.strip()][:6]
        if len(kopf) > 3 and kopf[1] == "Budget":
            budget = kopf[2]
            budgets[budget] = (glatt(" ".join(z for z in kopf[3:] if not FUSS.search(z) and not z.isdigit())), s)
            continue
        if "plan 2026" in t[:400] and "Sachkonto /" not in t and "B. Planung einzelner" not in t:
            art = "Ergebnisplan" if "rgebnisplan 2026" in t[:400] else "Finanzplan"
            ebene = "teilhaushalt" if "Teilhaushalt:" in t else "gesamt"
            n = 7 if art == "Finanzplan" and ebene == "teilhaushalt" else 6
            invest = False
            for z in t.splitlines():
                if "2. Investitionstätigkeit" in z:
                    invest = True
                p = re.match(r"\s*(\d\.\d\.\d\.\d\.\d\d)\s", z)
                x = spalten(z, n)
                if p and x and art == "Ergebnisplan":
                    uebersicht[(budget, p[1])] = (x[2], x[1], s)
                m = re.match(r"\s*(\d\d)\s+(.*)", z)
                if not (m and x) or p:
                    continue
                plan = "Investition" if invest else art
                schl = "gesamt" if ebene == "gesamt" else budget
                if (plan, schl, m[1]) in gesehen:
                    continue
                gesehen.add((plan, schl, m[1]))
                bez = BEZ[(plan, int(m[1]))]
                for (jahr, wa), v, d in zip(SPALTEN6, x[2], x[1]):
                    T.wert("Entwurf", plan, ebene, schl, int(m[1]), bez, jahr, wa, v, d, PLAN, s)
                if n == 7 and invest:
                    T.wert("Entwurf", plan, ebene, schl, int(m[1]), bez, 2026, "VE", x[2][6], x[1][6], PLAN, s)
            continue
        m = PRODUKT.search(t[:2000]) or re.search(r"^\s*Teilfinanzplan 2026\s+(\d\.\d\.\d\.\d\.\d\d)\s*$", t[:600], re.M)
        if not m:
            continue
        p = m[1]
        # Beschreibung und Konten können auf derselben Seite stehen
        vorn = t.split("Sachkonto /")[0]
        if "B. Planung einzelner" not in t:
            if re.search(r"^\s*verantwortlich\s*$", vorn, re.M):
                texte.setdefault(p, []).append([budget, s, vorn, s])
            elif p in texte and texte[p][-1][3] == s - 1 and re.search(r"[a-zäöü]", "".join(vorn.splitlines()[3:])) and (p, budget) not in konten:
                texte[p][-1][2] += "\n" + vorn
                texte[p][-1][3] = s
        if "Sachkonto /" in t:
            seite, akt = None, None
            for z in t.splitlines():
                if z.strip() in ("ERTRAG", "AUFWAND"):
                    seite, akt = z.strip(), None
                    continue
                if not seite:
                    continue
                x, k = spalten(z, 3), KONTO.match(z)
                if k and x:
                    if len(k[1]) == 6:
                        sk = k[1]
                    bez = x[0].split(None, 1)[1] if len(x[0].split(None, 1)) > 1 else ""
                    akt = [sk, "" if len(k[1]) == 6 else k[1], bez, x[2], x[1], s, seite]
                    konten.setdefault((p, budget), []).append(akt)
                elif x and re.search("Gesamtertrag|Gesamtaufwand|deckung des", z):
                    summen[(p, budget, x[0].strip(":"))] = (x[2], s)
                    akt = None
                elif k or x:
                    sys.exit(f"ABBRUCH: S. {s} nicht lesbar: {z.strip()[:120]}")
                elif akt and z.strip() and not FUSS.search(z) and "Deckungsgrad" not in z and not z.strip().isdigit():
                    akt[2] += " " + z.strip()
        elif "B. Planung einzelner" in t:
            massnahmen.append((p, budget, s, t))
    return konten, summen, texte, budgets, uebersicht, massnahmen


FELDER = {"verantwortlich": "zustaendig", "Beschreibung": "beschreibung", "Auftragsgrundlage": "auftragsgrundlage", "Zielgruppe": "zielgruppe", "Ziele": "ziele", "Leistung": "leistungen",
          "Beiträge zu mittelfristigen Entwicklungsziele / Handlungsschwerpunkte": "erlaeuterung"}


def produkttext(t, p):
    d, feld, name = {}, None, []
    for z in t.splitlines():
        s = z.strip()
        m = re.match(r"Produkt\s+%s\s+(\S.*)$" % re.escape(p), s)
        if m:
            name, feld = [m[1]], "name"
        elif s in FELDER:
            feld = FELDER[s]
            d[feld] = []
        elif s.startswith(("Landkreis Anhalt", "Produktklasse", "Produktbereich", "Produktgruppe", "Produktuntergruppe")) or FUSS.search(s) or s.isdigit() or not s:
            continue
        elif feld == "name":
            name.append(s)
        elif feld:
            d[feld].append(re.sub(r"\s{2,}", " ", s.lstrip("\uf0b7• ")))
    d = {k: "\n".join(v) for k, v in d.items()}
    d["zustaendig"] = re.sub(r"^\d+", "", d.get("zustaendig", ""))
    return glatt(" ".join(name)), d


def produkte(T, konten, summen, texte, budgets, uebersicht, freiwillig):
    """Produktzeilen, Konten, gebildete Musterzeilen. Produkte in mehreren Budgets sind doppelt gedruckt und zählen einmal."""
    je = defaultdict(list)
    for p, b in konten:
        je[p].append(b)
    ergebnis = {}
    for p in sorted(je):
        bs = je[p]
        gewicht = {b: (abs(uebersicht[(b, p)][0][2]) + abs(uebersicht[(b, p)][0][0]) + 1) if (b, p) in uebersicht else 0 for b in bs}
        haupt = max(bs, key=lambda b: gewicht[b])
        liste = konten[(p, haupt)]
        for b in bs:
            pruefe([k[:5] for k in konten[(p, b)]] == [k[:5] for k in liste], f"{p}: Blätter in Budget {haupt} und {b} verschieden")
        blatt = [x for x in texte.get(p, []) if x[0] == haupt] or texte.get(p, [])
        pruefe(blatt, f"{p}: Produktbeschreibung fehlt")
        name, d = produkttext(blatt[0][2], p)
        hinweis = [d.pop("erlaeuterung", "")]
        if len(bs) > 1:
            hinweis.append("Hinweis T40: Blatt ist in den Budgets " + ", ".join(sorted(bs)) + " vollständig abgedruckt, hier einmal erfasst.")
        T.neu("produkt", haushaltsjahr=JAHR, produkt_nr=nr(p), produkt_nr_druck=p, bezeichnung=name, th_nr=haupt, thema=next((c for v, c in THEMA if p.startswith(v)), "SONST"), **d,
              erlaeuterung="\n".join(x for x in hinweis if x), rechtsbindung_druck=freiwillig.get(nr(p), ""), dokument_id=PLAN, pdf_seite=blatt[0][1], pdf_seite_bis=liste[-1][5])
        for i, (jahr, wa) in enumerate(SPALTEN6[:3]):
            zeilen, sk_summe, usk_summe = defaultdict(float), defaultdict(float), defaultdict(float)
            for sk, usk, bez, w, druck, s, seite in liste:
                T.wert("Entwurf", "Ergebnisplan", "produkt", nr(p), zeile(sk), glatt(bez), jahr, wa, w[i], druck[i], PLAN, s, sk, usk)
                (usk_summe if usk else sk_summe)[(sk, seite)] += w[i]
                if not usk:
                    zeilen[zeile(sk)] += w[i]
            for k in sk_summe:
                pruefe(abs(sk_summe[k] - usk_summe[k]) < 0.01, f"{p} {k} {jahr}: Unterkonten ergeben nicht das Konto")
            for name_s, seite in (("Gesamtertrag", "ERTRAG"), ("Gesamtaufwand", "AUFWAND")):
                if (p, haupt, name_s) in summen:
                    g, s = summen[(p, haupt, name_s)]
                    r = sum(v for (k, q), v in sk_summe.items() if q == seite)
                    T["_summen"] = T.get("_summen", 0) + 1
                    pruefe(abs(g[i] - r) < 0.01, f"{p} {name_s} {jahr}: gedruckt {g[i]}, Konten {r}")
            m = musterzeilen(zeilen)
            for z, v in sorted(m.items()):
                T.wert("Entwurf", "Ergebnisplan", "produkt", nr(p), z, BEZ[("Ergebnisplan", z)], jahr, wa, v, "(berechnet)", PLAN, liste[0][5], herkunft="berechnet")
            # Gegenprobe: Produktübersicht der Budgets druckt das Ergebnis vor interner Leistungsverrechnung
            gedruckt = [uebersicht[(b, p)][0][i] for b in budgets if (b, p) in uebersicht]
            if gedruckt and abs(sum(gedruckt) - m[22]) > 0.01:
                ergebnis[(p, jahr)] = (sum(gedruckt), m[22], [uebersicht[(b, p)][2] for b in budgets if (b, p) in uebersicht][0])
        thema = next((c for v, c in THEMA if p.startswith(v)), "SONST")
        if p in EINSTUFUNG:
            abgrenzung, status, grund = EINSTUFUNG[p]
        else:
            abgrenzung, status = "ungeprüft", "gesperrt"
            grund = ("Ansatz enthält " + FAG[p] + "; der Saalekreis bucht diese Mittel zentral in 61111 (HH2026_T1 S. 769). Zuschuss nicht vergleichbar." if p in FAG else
                     _GEBAEUDE if thema in ("SCHULE", "KULTUR") else
                     "Mögliches Gegenstück nach Bezeichnung, Abgrenzung noch nicht geprüft." if p in GEGENSTUECK else "Gegenstück im Saalekreis noch nicht geprüft.")
        for sk in GEGENSTUECK.get(p, [""]):
            T.neu("zuordnung", haushaltsjahr=JAHR, produkt_nr=nr(p), sk_produkt_nr=sk, abgrenzung=abgrenzung, kommunale_ebene="Kreis", bezugsgroesse="Einwohner gesamt", bezug_stichtag="2024-12-31",
                  vergleichsstatus=status, begruendung=grund, ausnahme_pruefung=VERMERK_P if status == "Ausnahme geprüft" else "")
    return ergebnis


def investitionen(T, massnahmen):
    """Einzelmaßnahmen: je Maßnahme und Produkt die gedruckten Zeilen, Saldo je Spalte nachgerechnet."""
    zuordnen = {"Einzahlungen aus Investitionszuwendungen": 1, "- Auszahlungen für den Erwerb von": 11, "- Auszahlungen für Baumaßnahmen": 13, "= Saldo aus Einzahlungen und Auszahlungen": 16}
    jahre = SPALTEN6 + [(2026, "VE")]
    seen = {}
    for p, b, s, t in massnahmen:
        akt, name, L = None, [], t.splitlines()
        for i, z in enumerate(L):
            m, x = re.match(r"\s*Maßnahme:\s+(\S.*?)\s*$", z), spalten(z, 9)
            if m:
                akt, name, teil = glatt(m[1]), [], []
            elif akt and not x and not teil and z.strip() and not FUSS.search(z):
                name.append(z.strip())
            elif akt and x:
                label = glatt(x[0])
                if label.startswith("- Auszahlungen für den Erwerb von"):
                    folge = " ".join(L[i + 1:i + 3])
                    label = "- Auszahlungen für den Erwerb von"
                    zl = 11 if "beweglich" in folge else 12 if "Finanzanlagen" in folge else 10 if "Grundst" in folge or "Infrastruktur" in folge else None
                else:
                    zl = zuordnen.get(label)
                pruefe(zl, f"S. {s}: Zeile unbekannt: {label}")
                teil.append((zl, x))
                if zl == 16:
                    schl = f"{nr(p)}/{akt}"
                    soll = [sum((1 if a < 9 else -1) * y[2][j] for a, y in teil[:-1]) for j in range(7)]
                    if any(abs(soll[j] - x[2][j]) > 0.01 for j in range(6)):
                        T.neu("luecke", haushaltsjahr=JAHR, bereich="wert", bezug=f"Maßnahme {schl}", art="nicht lesbar", text="Einzelzeilen ergeben nicht den gedruckten Saldo; Maßnahme nicht erfasst.", dokument_id=PLAN, pdf_seite=s)
                    elif schl not in seen:
                        seen[schl] = [y[1][2] for y in [t[1] for t in teil]]
                        for a, y in teil:
                            for j, (jahr, wa) in enumerate(jahre):
                                T.wert("Entwurf", "Investition", "massnahme", schl, a, glatt(" ".join(name)), jahr, wa, y[2][j], y[1][j], PLAN, s)
                    akt = None
    return len(seen)


def nachtrag(T, N):
    """1. Nachtrag: Kontenänderungen je Produkt, dazu gedruckte neue Werte für Budgets und Gesamtplan (nur 2026)."""
    budget, gesehen, aend, block = None, set(), defaultdict(float), None
    budgetkonto = {}
    for s, t in enumerate(N, 1):
        kopf = t[:1500]
        m = re.search(r"^\s*(Teil)?(ergebnis|finanz)plan 2026", kopf, re.M | re.I)
        if s < 60 or not m or "B. Planung" in kopf:
            continue
        th = re.search(r"Teilhaushalt:\s+(\d\d)\b", t)
        budget = th[1] if th else budget
        q = PRODUKT.search(kopf)
        ebene = "gesamt" if not m[1] else "produkt" if q else "teilhaushalt"
        art = "Ergebnisplan" if m[2].lower() == "ergebnis" else "Finanzplan"
        if "bisher" not in t[:2500]:
            continue                                     # 1.1.1.2.05 ist im alten Spaltenaufbau gedruckt, siehe unten
        n = 7 if art == "Finanzplan" and ebene != "gesamt" else 6
        L = t.splitlines()
        if block != (ebene, budget, art, q and q[1]):    # Investitionsteil läuft über Seitenwechsel weiter
            block, invest = (ebene, budget, art, q and q[1]), False
        for i, z in enumerate(L):
            invest = invest or "2. Investitionstätigkeit" in z
            k, x = re.match(r"\s*(\d{6}|\d\d)\s+(.*)", z), spalten(z, n)
            if not (k and x):
                continue
            alt, neu, diff = x[2][:3]
            pruefe(abs(alt + diff - neu) < 0.01, f"Nachtrag S. {s}: {z.strip()[:90]}")
            if len(k[1]) == 2 and ebene != "produkt":
                plan, schl = "Investition" if invest else art, "gesamt" if ebene == "gesamt" else budget
                if (plan, schl, k[1]) not in gesehen and (plan, int(k[1])) in BEZ:
                    gesehen.add((plan, schl, k[1]))
                    T.wert("Nachtrag1", plan, ebene, schl, int(k[1]), BEZ[(plan, int(k[1]))], 2026, "Ansatz", neu, x[1][1], NT, s)
            elif len(k[1]) == 6 and art == "Ergebnisplan" and diff:
                bez = x[0].split(None, 1)[1]
                for y in L[i + 1:i + 5]:
                    if re.match(r"\s*(\d{6}|\d\d)\s", y) or not y.strip() or FUSS.search(y) or spalten(y, n):
                        break
                    bez += " " + y.strip()
                if ebene == "produkt":
                    aend[(budget, k[1])] += diff
                    T.neu("aenderung", haushaltsjahr=JAHR, fassung="Nachtrag1", plan=art, produkt_nr=nr(q[1]), zeile_nr=zeile(k[1]), sachkonto=k[1], bezeichnung=glatt(bez), jahr=2026, wertart="Ansatz",
                          alt_eur=alt, differenz_eur=diff, neu_eur=neu, dokument_id=NT, pdf_seite=s)
                elif ebene == "teilhaushalt":
                    budgetkonto[(budget, k[1])] = (diff, glatt(bez), s)
    # Produkt 1.1.1.2.05 (Budget 30): Produktblatt S. 81 zeigt nur den alten Stand, die Änderung steht allein im Budget
    alt = {}
    for z in N[80].splitlines():
        k, x = re.match(r"\s*(\d{6})\s", z), spalten(z, 6)
        if k and x:
            alt[k[1]] = x[2][2]
    for (b, konto), (diff, bez, s) in sorted(budgetkonto.items()):
        if (b, konto) in aend:
            continue
        pruefe(b == "30", f"Nachtrag: Änderung {b}/{konto} ohne Produkt")
        T.neu("aenderung", haushaltsjahr=JAHR, fassung="Nachtrag1", plan="Ergebnisplan", produkt_nr="111205", zeile_nr=zeile(konto), sachkonto=konto, bezeichnung=bez, jahr=2026, wertart="Ansatz",
              alt_eur=alt[konto], differenz_eur=diff, neu_eur=alt[konto] + diff, begruendung="Hinweis T40: nur im Budget 30 gedruckt; dem Produkt Beteiligungsmanagement zugeordnet, weil nur dort beide Konten geändert sind und die Summe der Produkte sonst nicht den Gesamtplan ergibt. Alter Ansatz: Nachtrag S. 81.",
              dokument_id=NT, pdf_seite=s)


def beschluss(T, konten):
    """Drei angenommene Änderungsanträge. Alter Ansatz aus dem Entwurf, neuer Ansatz im Nachtrag (Spalte bisher) oder im Antrag gedruckt."""
    def alt(p, konto):
        return next((k for (q, b), l in konten.items() if q == p for k in l if k[0] == konto and not k[1]), None)
    regel = [
        ("6.1.1.1.01", "418200", -3577700, NT, 347, "Kreisumlage 42,00 % statt 43,83 % (gemeinsamer Änderungsantrag, Niederschrift S. 10). Neuer Betrag laut Nachtrag, Spalte „bisher“."),
        ("2.4.3.2.02", "527166", 15000, AE_SPORT, 1, "Schulsportbudget 1,50 EUR je Schüler (Niederschrift S. 10). Konto laut Nachtrag S. 169."),
        ("3.6.2.0.01", "531212", 51000, NT, 217, "Jugendpauschale, kommunale Träger. Der Änderungsantrag nennt nur die Summe 102.000 EUR für beide Konten; der neue Betrag je Konto steht im Nachtrag, Spalte „bisher“."),
        ("3.6.2.0.01", "531845", 51000, NT, 217, "Jugendpauschale, freie Träger. Beleg wie bei Konto 531212."),
        ("3.6.3.1.01", "501200", -102000, AE_JUGEND, 1, "Deckung der Jugendpauschale nach Vorschlag 2 des Antrags. Bestätigt durch den Rückgang der Personalaufwendungen im Nachtrag S. 60, Spalte „bisher“."),
    ]
    for p, konto, diff, dok, s, text in regel:
        a = alt(p, konto)
        vor = a[3][2] if a else 0.0
        name = glatt(a[2]) if a else "Sonstige Schulaufwendungen - Schulsport"
        gemeinsam = dict(haushaltsjahr=JAHR, fassung="Beschluss", produkt_nr=nr(p), bezeichnung=name, jahr=2026, wertart="Ansatz", alt_eur=vor, differenz_eur=float(diff), neu_eur=vor + diff,
                         begruendung=text, dokument_id=dok, pdf_seite=s)
        T.neu("aenderung", **gemeinsam, plan="Ergebnisplan", zeile_nr=zeile(konto), sachkonto=konto)
        fz = {2: 2, 10: 9, 12: 11, 13: 12}[zeile(konto)]
        T.neu("aenderung", **{**gemeinsam, "alt_eur": "", "neu_eur": "", "begruendung": "Zahlungsgleich zum Ergebnisplan; Summen bestätigt durch die Haushaltssatzung S. 1."}, plan="Finanzplan", zeile_nr=fz, sachkonto=("6" if konto[0] == "4" else "7") + konto[1:])


def stellenplan(T, P):
    """Stellen gesamt, je Budget und Produkt. Jede gedruckte Produktsumme wird gegen die Einzelzeilen gerechnet."""
    gruppe, budget, akt, einzel, n_ok = None, None, None, [], 0
    zahl4 = r"(\d+,\d{4})"
    haupt = {z["produkt_nr"]: z["th_nr"] for z in T["produkt"]}
    def neu(ebene, schl, g, jahr, art, anzahl, typ, s, funktion="", bewertung="", hinweis=""):
        T.neu("stelle", haushaltsjahr=JAHR, fassung="Entwurf", ebene=ebene, schluessel=schl, gruppe=g, funktion=funktion, bewertung=bewertung, jahr=jahr, stellenart=art,
              stichtag="2025-06-30" if art == "Ist besetzt" else "", anzahl=round(anzahl, 4), zeilentyp=typ, hinweis=hinweis, dokument_id=PLAN, pdf_seite=s)
    drei = lambda *a, **k: [neu(a[0], a[1], a[2], j, art, v, a[4], a[5], **k) for (j, art), v in zip([(2026, "Soll"), (2025, "Soll"), (2025, "Ist besetzt")], a[3])]
    teile, budgetsumme, gesamt = defaultdict(int), defaultdict(float), {}
    for s in range(7285, 7409):
        t = P[s]
        gruppe = "Beamte" if re.search(r"^\s*A\. Beamte", t, re.M) else "Arbeitnehmer" if re.search(r"^\s*B\. Arbeitnehmer", t, re.M) else gruppe
        b = re.search(r"Anlage zum Teilplan \[Budget (\d\d)\]", t)
        if b:
            budget = b[1]
        for z in t.splitlines():
            m = re.match(r"\s*Insgesamt (Beamte|Arbeitnehmer)\s+" + r"\s+".join([zahl4] * 3), z)
            if m and m[1] not in gesamt:                     # wird am Ende der Einzelübersicht wiederholt
                gesamt[m[1]] = [zahl(x) for x in m.groups()[1:]]
                drei("gesamt", "gesamt", m[1], gesamt[m[1]], "Summe gedruckt", s)
            if not budget:
                continue
            m = re.match(r"\s*Insgesamt \[Budget (\d\d)\].*?\s+" + r"\s+".join([zahl4] * 3), z)
            if m:
                w = [zahl(x) for x in m.groups()[1:]]
                teile[(m[1], gruppe)] += 1
                for i in range(3):
                    budgetsumme[(gruppe, i)] += w[i]
                drei("teilhaushalt", m[1], gruppe, w, "Summe gedruckt", s, hinweis=f"Teilsumme {teile[(m[1], gruppe)]}, Teilsummen addieren" if teile[(m[1], gruppe)] > 1 else "")
                continue
            m = re.match(r"\s*(\d\.\d\.\d\.\d\.\d\d)\s+\S", z)
            if m:
                if m[1] != akt:
                    akt, einzel = m[1], []
                continue
            m = re.match(r"\s*Summe (\d\.\d\.\d\.\d\.\d\d):\s+" + r"\s+".join([zahl4] * 3), z)
            if m:
                w = [zahl(x) for x in m.groups()[1:]]
                stimmt = all(abs(sum(e[2][i] for e in einzel) - w[i]) < 0.002 for i in range(3))
                n_ok += stimmt
                teile[(nr(m[1]), gruppe)] += 1
                hinweis = "; ".join(x for x in ("" if haupt.get(nr(m[1])) == budget else f"laut Stellenübersicht Budget {budget}",
                                                f"Teilsumme {teile[(nr(m[1]), gruppe)]}, Teilsummen addieren" if teile[(nr(m[1]), gruppe)] > 1 else "") if x)
                drei("produkt", nr(m[1]), gruppe, w, "Summe gedruckt", s, hinweis=hinweis)
                if stimmt:
                    for f, bew, v, h, s0 in einzel:
                        drei("produkt", nr(m[1]), gruppe, v, "Detail", s0, funktion=f, bewertung=bew, hinweis=h)
                else:
                    T.neu("luecke", haushaltsjahr=JAHR, bereich="stelle", bezug=f"{nr(m[1])} {gruppe}", art="nicht lesbar", text="Einzelzeilen ergeben nicht die gedruckte Produktsumme; nur die Summe ist erfasst.", dokument_id=PLAN, pdf_seite=s)
                akt, einzel = None, []
                continue
            m = re.match(r"\s*(\S.*?)\s{2,}((?:Std-|AT|Verg|[ABESPN])[\w .\-]*?)\s{2,}" + zahl4 + r"\s+" + zahl4 + r"\s+(?:[\d.]+x\s*[^,]+,\s*)?" + zahl4 + r"\s*(.*)$", z)
            if m and akt:
                einzel.append((glatt(m[1]), glatt(m[2]), [zahl(m[i]) for i in (3, 4, 5)], glatt(m[6]), s))
    for g, w in gesamt.items():
        pruefe(all(abs(budgetsumme[(g, i)] - w[i]) < 0.01 for i in range(3)), f"Stellenplan: Budgets ergeben nicht Insgesamt {g}: {[round(budgetsumme[(g, i)], 4) for i in range(3)]} / {w}")
    pruefe(n_ok > 100, "Stellenplan: zu wenige Produktsummen bestätigt")
    m = re.search(r"\s(\d+,\d\d)\s+(\d+,\d\d)\s+(\d+,\d\d)\s*\n\s*7408", P[7409])
    for g, wert_ in (("Nachwuchs", m[1]),):
        neu("gesamt", "gesamt", "Sonstige", 2026, "Soll", zahl(wert_), "Summe gedruckt", 7409, hinweis="nachrichtlich: Nachwuchskräfte, Fleischbeschau, Bundesfreiwilligendienst und informatorisch Beschäftigte; nicht im Stellenplan enthalten")
    return n_ok


def abschnitte(T, S, dok, fassung, quelle, von, bis, seite_text, muster=r"^\s{0,8}(\d(?:\.\d){0,2})\.?\s+([A-ZÄÖÜ][^\n]{3,90})$", ordnung=None):
    """Zerlegt einen Seitenbereich nach nummerierten Überschriften, die im Inhaltsverzeichnis (ordnung) stehen."""
    akt = None
    offen = list(ordnung)
    for s in range(von, bis + 1):
        for z in S[s].splitlines():
            t = z.strip()
            if not t or t == seite_text(s):
                continue
            if offen and re.sub(r"\W", "", t).lower().startswith(re.sub(r"\W", "", offen[0][0] + offen[0][1]).lower()[:28]):
                g, titel = offen.pop(0)
                akt = dict(haushaltsjahr=JAHR, fassung=fassung, quelle=quelle, gliederung=g, titel=titel, text="", dokument_id=dok, pdf_seite=s, pdf_seite_bis=s)
                T.neu("textabschnitt", **akt)
                akt = T["textabschnitt"][-1]
            elif akt:
                akt["text"] += re.sub(r" {3,}", " | ", t) + "\n"
                akt["pdf_seite_bis"] = s
    pruefe(not offen, f"{quelle}: Überschrift nicht gefunden: {offen[:1]}")


VORBERICHT = [tuple(x.split(" ", 1)) for x in """1 Rechtliche Grundlagen
2 Rückblick auf das Haushaltsjahr 2024
2.1 Haushaltsplanung 2024
2.2 Vorläufige Ergebnisrechnung 2024
2.3 Vorläufige Finanzrechnung 2024
2.4 Schuldenentwicklung 2024
2.5 Kassenliquidität 2024
3 Überblick über das Haushaltsjahr 2025
3.1 Haushaltsplanung 2025
3.2 Vorläufige Ergebnisrechnung 2025
3.3 Vorläufige Finanzrechnung 2025
3.4 Schuldenentwicklung 2025
4 Haushaltsplanung 2026
4.1 Besonderheiten
4.2 Budgets und Produkte
4.2.1 Budgetregeln
4.2.2 Bewirtschaftung der Haushaltsmittel
4.2.3 Investitionsmaßnahmen oberhalb und unterhalb der Wertgrenze
4.3 Ausgangssituation für die Erarbeitung des Haushaltsplanes 2026
4.3.1 Haushaltsausgleich
4.4 Statistische Angaben des Landkreises Anhalt-Bitterfeld
5 Ergebnisplan 2026
5.1 Erträge
5.2 Aufwendungen 2026
6 Finanzplan 2026
6.1 Überblick
6.2 Einzahlungen
6.3 Auszahlungen
6.4 Investitionsplanung 2026
6.5 Analyse der Schuldensituation
6.6 Kassenliquidität
7 Erläuterung einzelner Bilanzpositionen
7.1 Entwicklung des Anlagevermögens
7.2 Entwicklung der Forderungen
7.3 Entwicklung der Verbindlichkeiten
7.4 Entwicklung der liquiden Mittel
7.5 Entwicklung der Jahresergebnisse und der Rücklagen""".splitlines()]
# S. 6319 ist ein Bild ohne Text, am PDF abgeschrieben; Summe gleich § 3 der Satzung (2.453.800 EUR)
VE_BILDSEITE = """Verpflichtungsermächtigungen | Gesamtbetrag 2026 | fällig 2027 | fällig 2028
Maßnahme K 1233 4: K 1233 Güterglück - Zerbst, 3. BA | 500.000 | 500.000 | 0
Maßnahme 111602 14: Planungsleistungen - Haushaltssoftware | 550.000 | 300.000 | 250.000
Maßnahme 216101 3: Sekundarschule "Helene Lange" Bitterfeld, Hauswirtschaftsküche | 60.000 | 60.000 | 0
Maßnahme 216104 1: Sekundarschule Raguhn - Verschattungsanlage | 390.400 | 390.400 | 0
Maßnahme 2161095: Sekundarschule I Wolfen-Nord, Neubau Schulsportanlage | 800.000 | 800.000 | 0
Maßnahme 217101 1: Europagymnasium "Walther Rathenau" Bitterfeld-Wolfen, OT Bitterfeld, Verschattungsanlage | 153.400 | 153.400 | 0
Summe | 2.453.800 | 2.203.800 | 250.000
Nachrichtlich: In künftigen Haushaltsjahren vorgesehene Kreditaufnahmen | 0 | 3.735.700 | 623.600"""
KONZEPT = [tuple(x.split(" ", 1)) for x in """1. Notwendigkeit zur Haushaltskonsolidierung
1.1. Grundsätze
1.2. Haushaltsplan 2026 und mittelfristige Planung
2. Ausgangssituation
2.1. Ursachenanalyse
2.2. Analyse der Liquiditäts- und Investitionsverschuldung
3. Übersicht der Konsolidierungsmaßnahmen bis 2025
3.1. Verkauf von Grundstücken und Gebäuden
3.2. Konzeptionelle Maßnahmen
4. Handlungsoptionen für Kommunen zu Einsparungen
5. Konsolidierungsmaßnahmen ab 2026
6. Zusammenfassung
7. Ergebnisanalyse und Ausblick""".splitlines()]


def texte(T, P, H):
    abschnitte(T, P, PLAN, "Entwurf", "Vorbericht", 7, 45, lambda s: str(s - 1), ordnung=VORBERICHT)
    for a, b, q, titel in ((7283, 7284, "Vorbericht Stellenplan", "Stellenplan 2026: Entwicklung und Begründung der Veränderungen"), (6293, 6293, "Anlage", "Schuldenübersicht zum 31.12.2025"),
                           (6296, 6313, "Anlage", "Investitionsübersicht 2026"), (6317, 6317, "Anlage", "Rücklagenübersicht"),
                           (6321, 6321, "Anlage", "Übersicht über den voraussichtlichen Stand der Verbindlichkeiten"), (6325, 6325, "Anlage", "Budgetzuordnung ab 2026")):
        T.neu("textabschnitt", haushaltsjahr=JAHR, fassung="Entwurf", quelle=q, gliederung="", titel=titel, text="\n".join(absatz(P[s]) for s in range(a, b + 1)), dokument_id=PLAN, pdf_seite=a, pdf_seite_bis=b)
    T.neu("textabschnitt", haushaltsjahr=JAHR, fassung="Entwurf", quelle="Anlage", gliederung="", titel="Übersicht der Verpflichtungsermächtigungen", text=VE_BILDSEITE, dokument_id=PLAN, pdf_seite=6319, pdf_seite_bis=6319)
    abschnitte(T, H, HKK, "Entwurf", "Konsolidierungskonzept", 3, 36, str, ordnung=KONZEPT)
    bereich = [("4.1", "Fachbereich 07 – Strategische Entwicklung/Controlling/ÖPNV", ["OEPNV", "HKK"]), ("4.2", "Stabstelle 08 – Organisation", ["PERS", "HKK"]), ("4.3", "Fachbereich 10 – Interner Service", ["HKK"]),
               ("4.4", "Fachbereich 30 – Recht/Kreisangelegenheiten", ["HKK"]), ("4.5", "Fachbereich 32 – Ausländerangelegenheiten, Ordnung und Verkehr", ["HKK"]), ("4.6", "Fachbereich 38 – Brand-, Katastrophenschutz und Rettungsdienst", ["HKK"]),
               ("4.7", "Fachbereich 40 - Schulverwaltung", ["SCHULE", "HKK"]), ("4.8", "Fachbereich 50 – Soziales, Senioren und Inklusion", ["SOZ", "HKK"]), ("4.9", "Fachbereich 51 – Kinder, Jugend und Familie", ["HZE", "KITA", "UVG", "HKK"]),
               ("4.10", "Fachbereich 53 - Gesundheit", ["HKK"]), ("4.11", "Fachbereich 66 – Umwelt- und Klimaschutz", ["HKK"])]
    # Abschnitt 4 des Konzepts nach Fachbereichen teilen, damit die Themen einzeln auffindbar sind
    lang = next(z for z in T["textabschnitt"] if z["quelle"] == "Konsolidierungskonzept" and z["gliederung"] == "4.")
    stellen = []
    for g, titel, th in bereich:
        i = lang["text"].find(titel)
        pruefe(i >= 0, f"Konsolidierungskonzept: {titel} fehlt")
        stellen.append((i, g, titel, th))
    ende = [s[0] for s in stellen[1:]] + [len(lang["text"])]
    seite = lambda titel: next(s for s in range(17, 31) if titel in H[s])
    ab = [seite(x[2]) for x in stellen]
    ganz = lang["text"]
    lang.update(text=ganz[:stellen[0][0]], pdf_seite_bis=ab[0])
    for (i, g, titel, th), e, s, bis in zip(stellen, ende, ab, ab[1:] + [30]):
        T.neu("textabschnitt", **{**lang, "gliederung": g, "titel": titel, "text": ganz[i + len(titel):e].strip(), "pdf_seite": s, "pdf_seite_bis": bis})
    bezug = {"4.3": ["HKK"], "5.1": ["KU", "KDU", "SOZ"], "5.2": ["PERS", "SOZ", "ASYL", "OEPNV"], "6.4": ["INV"], "6.5": ["INV"], "6.6": ["LIQ"], "7.4": ["LIQ"], "4.4": ["SCHULE"]}
    for i, z in enumerate(T["textabschnitt"], 1):
        z["text"] = re.sub(r"\b(?:Frau|Herrn?) (?:Dr\. )?[A-ZÄÖÜ][a-zäöüß]{2,}", "[Name entfernt]", z["text"]).strip() or "(nur Überschrift)"
        z["abschnitt_id"] = i
        themen = next((th for g, titel, th in bereich if titel == z["titel"]), None) or (["HKK"] if z["quelle"] == "Konsolidierungskonzept" else ["PERS"] if "Stellenplan" in z["quelle"] else
                 {"Schuldenübersicht zum 31.12.2025": ["INV"], "Investitionsübersicht 2026": ["INV"]}.get(z["titel"]) or (bezug.get(z["gliederung"], []) if z["quelle"] == "Vorbericht" else []))
        for th in themen:
            T.neu("textbezug", abschnitt_id=i, thema=th)


def kennzahlen(T, P, S, H, F, freiwillig_zeilen):
    dok = {PLAN: P, SATZ: S, HKK: H}
    def k(name, einheit, jahr, wertart, druck, d, s, fundort, norm="", p="", definition="", stichtag="", fassung="Entwurf", bezug="keine", bezug_stichtag="", grund=""):
        text = re.sub(r"\s+", " ", dok[d][s])
        pruefe(re.search(r"(?<![\d.,])" + re.escape(druck) + r"(?!\d|[.,]\d)", text), f"Kennzahl {name} {jahr}: {druck} steht nicht auf S. {s}")
        T.neu("kennzahl", haushaltsjahr=JAHR, fassung=fassung, produkt_nr=nr(p), name_druck=name, definition_druck=definition, einheit=einheit, jahr=jahr, stichtag=stichtag, wertart=wertart, wert=zahl(druck.strip("-")), wert_druck=druck,
              kennzahl_norm=norm, fundort=fundort, kommunale_ebene="Kreis", bezugsgroesse=bezug, bezug_stichtag=bezug_stichtag, vergleichsstatus="gesperrt",
              vergleich_begruendung=grund or "Noch nicht gegen die Definition im Saalekreis geprüft.", dokument_id=d, pdf_seite=s, druck_seite=s - 1 if d == PLAN else "")
    trend = "Wert liegt vor 2026 und ist nach Regel 3 der README nicht vergleichbar."
    k("Anzahl der Bevölkerung", "Personen", 2024, "Ist", "153.035", PLAN, 27, "Vorbericht", "EINWOHNER", stichtag="2024-12-31", grund=trend)
    k("Umlagesatz in v. H.", "%", 2025, "Ist", "39,500", PLAN, 32, "Vorbericht", "KU_SATZ", p="6.1.1.1.01", grund=trend)
    k("Umlagesatz in v. H.", "%", 2026, "Plan", "43,830", PLAN, 32, "Vorbericht", "KU_SATZ", p="6.1.1.1.01", grund="Entwurfswert, beschlossen sind 42,00 %.")
    k("Umlagesatz Kreisumlage", "%", 2026, "Plan", "42,00", SATZ, 1, "Sonstiges", "KU_SATZ", p="6.1.1.1.01", fassung="Beschluss", definition="v. H. der Steuerkraftzahlen des vorvergangenen Jahres und der Schlüsselzuweisungen 2025 der Gemeinden (§ 5 der Satzung)")
    k("Stellen gesamt", "VZÄ", 2026, "Plan", "1.183,64", PLAN, 7283, "Stellenplan", "STELLEN_GESAMT", definition="Arbeitnehmer und Beamte einschließlich Altersteilzeit-Freistellungsphase, ohne nachrichtliche Stellen")
    k("Stellen gesamt", "VZÄ", 2025, "Plan", "1.218,00", PLAN, 7283, "Stellenplan", "STELLEN_GESAMT", definition="wie 2026", grund=trend)
    k("Stellen nachrichtlich", "VZÄ", 2026, "Plan", "168,87", PLAN, 7409, "Stellenplan", definition="Nachwuchskräfte und informatorisch beschäftigte Dienstkräfte")
    k("Liquiditätskredite", "EUR", 2024, "Ist", "-64.500.000,00", PLAN, 44, "Vorbericht", stichtag="2024-12-31", grund=trend)
    k("Liquiditätskredite", "EUR", 2025, "Prognose", "-61.500.000,00", PLAN, 44, "Vorbericht", stichtag="2025-12-31", grund=trend)
    k("Liquiditätskredite", "EUR", 2026, "Plan", "-92.469.100,00", PLAN, 44, "Vorbericht", stichtag="2026-12-31", definition="entspricht dem Höchstbetrag nach § 4 der Satzung")
    k("Schuldenstand Investitionskredite", "EUR", 2026, "Prognose", "19.081.149,50", PLAN, 41, "Vorbericht", stichtag="2026-01-01")
    k("Schuldenstand Investitionskredite", "EUR", 2026, "Prognose", "16.239.636,20", PLAN, 41, "Vorbericht", stichtag="2026-12-31", definition="bei planmäßiger Tilgung ohne neue Kredite")
    k("Rücklage aus Überschüssen des ordentlichen Ergebnisses", "EUR", 2026, "Plan", "17.295.882", PLAN, 6317, "Anlage", stichtag="2026-12-31", definition="verbleibende Rücklage nach Entnahme des geplanten Fehlbetrags von 10.930.600 EUR (Entwurf)")
    k("Höchstbetrag Liquiditätskredite je Einwohner", "EUR/Einwohner", 2026, "Plan", "607,76", HKK, 7, "Konsolidierungskonzept", definition="92.419.000 EUR laut Konzept (Satzung: 92.469.100 EUR) je 152.065 Einwohner", bezug="Einwohner gesamt", bezug_stichtag="2025-06-30")
    k("Höchstbetrag Liquiditätskredite an Einzahlungen aus laufender Verwaltungstätigkeit", "%", 2026, "Plan", "23,62", HKK, 7, "Konsolidierungskonzept", definition="bezogen auf 391.297.600 EUR (Entwurf)")
    k("Anteil freiwilliger Leistungen", "%", 2026, "Plan", "2,62", HKK, 12, "Konsolidierungskonzept", definition="bezogen auf die Auszahlungen des Haushaltsjahres 2026")
    k("Pflegekinder", "Fälle", 2023, "Ist", "226", HKK, 28, "Konsolidierungskonzept", "HZE_FAELLE_VZP", p="3.6.3.3.01", definition="Fallzahlen der Pflegekinder", grund=trend)
    k("ku- und kw-Vermerke", "Vermerke", 2026, "Plan", "18", HKK, 19, "Konsolidierungskonzept", definition="im Entwurf des Stellenplans 2026 vorgesehen")
    k("Auslastung Jugendwohnheim", "%", 2024, "Ist", "85,6", HKK, 15, "Konsolidierungskonzept", p="3.6.7.1.01", definition="Durchschnitt der letzten vier Ausbildungsjahre, Zeitraum im Konzept nicht näher bezeichnet", grund=trend)
    n = 0
    for z in P[28].splitlines():
        m = re.match(r"\s*(\S.*?)\s{2,}([\d.]+)\s+([\d.]+)\s*$", z)
        if m:
            n += zahl(m[3]) if m[1] != "Gesamtschülerzahl" else -zahl(m[3])
            k("Schülerzahl " + glatt(m[1]) if m[1] != "Gesamtschülerzahl" else "Gesamtschülerzahl", "Personen", 2024, "Ist", m[3], PLAN, 28, "Vorbericht", definition="Schuljahr 2024/2025, Schulen des Landkreises", grund=trend)
    pruefe(n == 0, f"Schülerzahlen ergeben nicht die Gesamtzahl ({n})")
    dok[FREIW] = F
    for p, s, name, konto, druck in freiwillig_zeilen:
        T.neu("kennzahl", haushaltsjahr=JAHR, fassung="Entwurf", produkt_nr=p, name_druck="Zuschuss / Eigenmittel für freiwillige Leistung", definition_druck=glatt(f"{name} {konto}"), einheit="EUR", jahr=2026, wertart="Plan", wert=zahl(druck),
              wert_druck=druck, fundort="Anlage", kommunale_ebene="Kreis", bezugsgroesse="keine", vergleichsstatus="gesperrt", vergleich_begruendung="Einstufung als freiwillig ist die des Kreises und nicht geprüft.", dokument_id=FREIW, pdf_seite=s)


def freiwillige(F):
    """Übersicht freiwilliger Leistungen: Zuschuss 2026 je Zeile. Prüfung gegen die gedruckte Gesamtsumme 10.551.200 EUR."""
    # Zeilen mit leeren Zellen: Lage des Betrags 2026 (Zuschuss) unter den gedruckten Zahlen der Zeile, von Hand am PDF bestimmt
    lage = {("315601", 6): 2, ("315601", 13): 3, ("361001", 14): 4, ("111111", 9): 2, ("351901", 13): 3, ("111205", 9): None, ("111205", 7): 3, ("281202", 12): 2, ("281202", 3): None, ("314101", 9): 2, ("523101", 13): 5}
    aus, summe = [], 0.0
    for s in range(1, 4):
        for z in F[s].splitlines():
            m = re.match(r"\s*(\d\d[.,]\d\d)\s+(\d{6})\s*(.*?)(?=\s-?\s?[\d.]+,\d\d €)", z)
            if not m:
                continue
            v = [x.replace(" ", "") for x in re.findall(r"(-?\s?[\d.]+,\d\d) €", z)]
            i = 5 if len(v) == 15 else lage[(m[2], len(v))] if m[2] != "351901" or len(v) != 13 else (2 if "14.200,00" in v[0] else 3)
            if m[2] == "351901" and len(v) == 13:
                i = 5 if v[0] == "14.200,00" else 3
            if i is None:
                continue
            summe += zahl(v[i])
            konto = " ".join(re.findall(r"\b\d{5}\.\d{5}\b", m[3]))
            aus.append((m[2], s, glatt(re.sub(r"\b\d{5}\.\d{5}\b,?|\b\d{6}\b,?|\balle\b", " ", m[3])), konto and "USK " + konto, v[i]))
    pruefe(abs(summe - 10551200) < 0.01, f"Freiwillige Leistungen: Summe {summe} statt 10.551.200")
    return aus


def stammdaten(T, S, NS, DOK):
    f = lambda **z: T.neu("fassung", haushaltsjahr=JAHR, **z)
    f(fassung="Entwurf", rang=1, geltend=0, textstand="Entwurf", aufsicht_status="nicht vorgelegt", hinweis="Gesamtplan im Ratsinfo (BV/0203/2026, Druckstand 19.01.2026) mit Kreisumlage 43,83 %. Das Titelblatt sagt „beschlossen“, die Zahlen sind der Entwurf.")
    f(fassung="Beschluss", rang=2, geltend=1, textstand="Entwurf mit eingearbeiteten Änderungen", basis_fassung="Entwurf", beschluss_datum="2026-01-29", aufsicht_status="genehmigt mit Auflagen", hinweis="Beschluss 104-14/2026. Ein Gesamtplan in beschlossener Fassung ist nicht veröffentlicht; gebildet aus Entwurf und drei angenommenen Änderungsanträgen, geprüft gegen die veröffentlichte Satzung.")
    f(fassung="Nachtrag1", rang=3, geltend=0, textstand="Nachtrag", basis_fassung="Beschluss", beschluss_datum="2026-09-03", aufsicht_status="genehmigt", hinweis="Genehmigung vom 07.10.2026 laut Bekanntmachung; ob Auflagen damit verbunden sind, geht daraus nicht hervor.")
    merkmale = [("Gesamtbetrag der Erträge", "EUR"), ("Gesamtbetrag der Aufwendungen", "EUR"), ("Einzahlungen aus laufender Verwaltungstätigkeit", "EUR"), ("Auszahlungen aus laufender Verwaltungstätigkeit", "EUR"),
                ("Einzahlungen aus Investitionstätigkeit", "EUR"), ("Auszahlungen aus Investitionstätigkeit", "EUR"), ("Einzahlungen aus Finanzierungstätigkeit", "EUR"), ("Auszahlungen aus Finanzierungstätigkeit", "EUR"),
                ("Kreditermächtigung", "EUR"), ("Verpflichtungsermächtigungen", "EUR"), ("Höchstbetrag der Liquiditätskredite", "EUR"), ("Umlagesatz Kreisumlage", "%")]
    werte = {("Entwurf", PLAN): (4, "403.086.000 414.016.600 391.297.600 403.216.600 28.091.100 28.091.100 0 3.050.100 0 2.453.800 92.469.100 43,83"),
             ("Beschluss", SATZ): (1, "399.508.300 414.031.600 387.719.900 403.231.600 28.091.100 28.091.100 0 3.050.100 0 2.453.800 92.469.100 42,00"),
             ("Nachtrag1", NTS): (1, "400.026.300 418.571.100 388.237.900 420.629.500 26.007.100 26.007.100 0 3.050.100 0 4.205.400 109.323.600 42,00")}
    for (fass, dok), (seite, w) in werte.items():
        for (m, einheit), v in zip(merkmale, w.split()):
            s = next((s for s in range(seite, min(seite + 3, len(DOK[dok]))) if re.search(r"(?<![\d.,])" + re.escape(v) + r"(?!\d|[.,]\d)", DOK[dok][s])), None)
            pruefe(s, f"Satzung {fass}: {m} {v} nicht gefunden")
            T.neu("satzung", haushaltsjahr=JAHR, fassung=fass, merkmal=m, wert=zahl(v), einheit=einheit, dokument_id=dok, pdf_seite=s)
    a = lambda fass, art, text, dok, seite, betrag="", datum="": T.neu("aufsicht", haushaltsjahr=JAHR, fassung=fass, art=art, text=text, betrag_eur=betrag, datum=datum, dokument_id=dok, pdf_seite=seite)
    bis = lambda dok, muster: next(s for s in range(1, len(DOK[dok])) if re.search(muster, DOK[dok][s]))
    a("Beschluss", "Genehmigung", "Genehmigungen nach § 107 Abs. 4 und § 110 Abs. 3 KVG LSA durch das Landesverwaltungsamt, Az. 206.4.4-10402-LK ABI/HH 2026", SATZ, bis(SATZ, "206.4.4"), datum="2026-03-06")
    a("Beschluss", "Genehmigung", "Verpflichtungsermächtigungen 2,5 Mio. EUR, Höchstbetrag der Liquiditätskredite 92,5 Mio. EUR und Kreisumlage 42 Prozent werden genehmigt.", PM, 1, datum="2026-03-06")
    a("Beschluss", "Feststellung", "Das Landesverwaltungsamt sieht von einer Beanstandung der Haushaltssatzung ab.", VOLLZUG, 7, datum="2026-03-06")
    a("Beschluss", "Haushaltssperre", "Auflage, eine haushaltswirtschaftliche Sperre in dieser Höhe anzuordnen. Auszahlungen nur bei rechtlicher Verpflichtung oder wenn zur Weiterführung notwendiger Aufgaben unabweisbar (Pressemitteilung 41/2026).", VOLLZUG, 7, 3050100.0, "2026-03-06")
    a("Beschluss", "Feststellung", "Der Landrat hat die Sperre mit Verfügungen vom 17.03.2026 und 30.03.2026 erlassen.", VOLLZUG, 7, 3050100.0, "2026-03-30")
    a("Nachtrag1", "Genehmigung", "Genehmigungen nach § 107 Abs. 4 und § 110 Abs. 3 KVG LSA durch das Landesverwaltungsamt, Az. 206.4.4-10402-LK-ABI-1.NT2026", NTS, bis(NTS, "1.NT2026"), datum="2026-10-07")
    T.neu("einwohner", jahr=2024, stichtag="2024-12-31", anzahl=153035, basis="Statistisches Landesamt, 6A102", dokument_id=EINW, pdf_seite=9)
    T.neu("einwohner", jahr=2024, stichtag="2024-12-31", anzahl=153035, basis="laut Plan ohne Angabe", dokument_id=PLAN, pdf_seite=27)
    T.neu("einwohner", jahr=2025, stichtag="2025-06-30", anzahl=152065, basis="laut Konsolidierungskonzept ohne Angabe", dokument_id=HKK, pdf_seite=7)
    l = lambda bereich, art, text, bezug="", dok="", seite="": T.neu("luecke", haushaltsjahr=JAHR, bereich=bereich, bezug=bezug, art=art, text=text, dokument_id=dok, pdf_seite=seite)
    l("kennzahl", "nicht im Dokument", "Der Haushalt 2026 enthält keine Fallzahlen, Mengen oder Kostensätze zu Hilfen zur Erziehung, Kita, ÖPNV, Schülerbeförderung, Unterkunft, Eingliederungshilfe, Asyl, Wohngeld und Krankenhilfe. Die Produktblätter nennen Ziele, aber keine Messwerte.", "Vorrangthemen")
    l("kennzahl", "nicht im Dokument", "Fallzahlen der Jugendhilfe für 2024 und 2025 stehen im Jugendhilfebericht (raw/pdf/vergleich/ABI_2026_Jugendhilfebericht-2024-2025.pdf). Er gehört nicht zum Haushalt 2026 und ist deshalb nicht übernommen.", "Jugendhilfebericht")
    l("dokument", "Dokument fehlt", "Der Genehmigungsbescheid vom 06.03.2026 ist nicht veröffentlicht. Inhalt nur aus Satzung, Pressemitteilung und Vollzugsbericht.", "Genehmigung")
    l("dokument", "Dokument fehlt", "Ein Gesamtplan in beschlossener Fassung ist nicht veröffentlicht. Für 2027 bis 2029 zeigt die geltende Fassung deshalb noch die Finanzplanung des Entwurfs.", "Beschluss")
    l("wert", "noch nicht erfasst", "Finanzplanung 2027 bis 2029 je Produkt ist nur als ein Saldo in der Produktübersicht der Budgets gedruckt und nicht übernommen.", "Finanzplanung je Produkt", PLAN, 6332)
    l("aenderung", "noch nicht erfasst", "Änderungen des 1. Nachtrags im Finanzplan je Produkt und bei Einzelinvestitionen; erfasst sind die neuen Summen je Budget und gesamt.", "Nachtrag1", NT, 60)
    l("textabschnitt", "noch nicht erfasst", "Abwägung zur Kreisumlage mit Unterlagen der Gemeinden, S. 46 bis 6290.", "Kreisumlage", PLAN, 46)
    l("wert", "nicht im Dokument", "Änderungen (Beschluss und Nachtrag) sind nur je Sachkonto gedruckt. Unterkonten der geänderten Konten zeigen den Entwurf; maßgeblich ist die Zeile ohne Unterkonto.", "Unterkonten")
    l("wert", "noch nicht erfasst", "Teilpläne der Gebäudekostenstellen (S. 7219 bis 7281) liegen nur als Bild ohne Text vor. Die Beträge sind im Produkt 1.1.1.7.01 enthalten.", "Gebäudekostenstellen", PLAN, 7219)


def erklaerungen(T, abweichung):
    """Gedruckte Unstimmigkeiten. Budgetdifferenzen bei geteilten Produkten nur, wenn sie sich über alle Budgets ausgleichen."""
    e = lambda art, bezug, text: T.neu("erklaerungen", pruef_art=art, bezug=bezug, erklaerung=text)
    th = {z["produkt_nr"]: z["th_nr"] for z in T["produkt"]}
    for fass in ("Entwurf", "Beschluss", "Nachtrag1"):
        je, gedruckt = defaultdict(float), {}
        for z in T["wert"]:
            if z["plan"] == "Ergebnisplan" and z["fassung"] == "Entwurf" and not z["sachkonto"]:
                if z["ebene"] == "produkt":
                    je[(th[z["schluessel"]], z["zeile_nr"], z["jahr"])] += z["betrag_eur"]
                elif z["ebene"] == "teilhaushalt" and z["jahr"] <= 2026:
                    gedruckt[(z["schluessel"], z["zeile_nr"], z["jahr"])] = z["betrag_eur"]
        diff = {k: round(v - je.get(k, 0.0), 2) for k, v in gedruckt.items()}
        rest = defaultdict(float)
        for (b, z, j), d in diff.items():
            rest[(z, j)] += d
        for (b, z, j), d in sorted(diff.items()):
            if abs(d) < 0.005 or (fass == "Nachtrag1" and j == 2026 and b in ("51", "63")):   # im Nachtrag bereits im Hauptbudget gedruckt
                continue
            geteilt = b in ("01", "03", "06", "51", "63")
            text = "Der Plan verteilt einzelne Produkte auf mehrere Budgets, druckt das Produktblatt aber jeweils vollständig. Hier steht das Produkt nur im Hauptbudget." if geteilt else \
                   "Im Plan weicht das Budget von der Summe seiner Produktblätter ab; Ursache nicht angegeben."
            if geteilt and abs(rest[(z, j)]) > 0.005:
                text += f" Über alle Budgets bleibt ein Rest von {rest[(z, j)]:.2f} EUR (siehe übrige Budgets)."
            e("Produkte → Teilhaushalt", f"{fass} Ergebnisplan {b} Z. {z} {j}", text)
    for z in (14, 17, 18, 22):
        for fass in ("Entwurf", "Beschluss", "Nachtrag1"):
            e("Teilhaushalte → Gesamt", f"{fass} Ergebnisplan gesamt Z. {z} 2024", "Ergebnis 2024: Die Budgets ergeben 925,35 EUR weniger sonstige Aufwendungen als der Gesamtplan (S. 6328). Vorläufiges Ergebnis, im Plan nicht erläutert.")
    for fass in ("Entwurf", "Beschluss", "Nachtrag1"):
        e("Zeilen → Summe/Saldo", f"{fass} Finanzplan gesamt Z. 30 2024", "Der Plan rechnet im Endbestand 2024 auch fremde Finanzmittel mit (S. 6329). Sie haben keine eigene Zeile im Muster.")
        for z in (5, 8, 16):
            e("Teilhaushalte → Gesamt", f"{fass} Finanzplan gesamt Z. {z} 2024", "Ergebnis 2024: Die Budgets ergeben 1.080,00 EUR weniger Kostenerstattungen als der Gesamtplan (S. 6329). Vorläufiges Ergebnis, im Plan nicht erläutert.")
    druckfehler = "Der Nachtrag druckt bei Budget 68 (S. 316 f.) 279.700 EUR mehr Sachaufwand, beim Produkt 1.1.1.7.01 (S. 323) aber 379.700 EUR. Der Gesamtplan (S. 60) stimmt mit dem Produktblatt überein."
    umzug = "Der Nachtrag druckt das Produkt Digitalisierung (1.1.1.1.14; 1.157.100 EUR Bundesmittel, 80.000 EUR Aufwand) nicht mehr bei Budget 63, sondern bei Budget 06. Den Ergebnisplan von Budget 06 druckt er nicht."
    kita = "Der Nachtrag druckt 500 EUR des Produkts 3.6.1.0.01 bei Budget 51 statt bei Budget 01. Budget 01 ist im Nachtrag nicht gedruckt."
    for b, zeilen, text in (("68", (12, 17, 18, 22, 25), druckfehler), ("63", (9, 17, 18, 22, 25), umzug), ("51", (13, 17, 18, 22, 25), kita)):
        for z in zeilen:
            e("Änderung: gedruckter neuer Wert", f"Nachtrag1 Ergebnisplan {b} Z. {z}  2026", text)
            if b == "68":
                T["erklaerungen"] = [x for x in T["erklaerungen"] if x["bezug"] != f"Nachtrag1 Ergebnisplan 68 Z. {z} 2026"]
                e("Produkte → Teilhaushalt", f"Nachtrag1 Ergebnisplan 68 Z. {z} 2026", text)
    for z, text in ((2, umzug), (9, umzug), (12, druckfehler), (13, kita), (14, umzug), (17, " ".join((druckfehler, umzug, kita))), (18, " ".join((druckfehler, umzug, kita))), (22, " ".join((druckfehler, umzug, kita)))):
        e("Teilhaushalte → Gesamt", f"Nachtrag1 Ergebnisplan gesamt Z. {z} 2026", text)
    rest = "Außerdem weichen die Ausgangswerte der gedruckten Budgets um 100 EUR vom Ursprungsplan ab."
    for z, text in ((11, druckfehler + " " + rest), (12, kita), (15, " ".join((druckfehler, kita, rest))), (16, " ".join((druckfehler, kita, rest)))):
        e("Teilhaushalte → Gesamt", f"Nachtrag1 Finanzplan gesamt Z. {z} 2026", text)
    for z in (19, 22):
        e("Investitionen der Teilhaushalte → Finanzplan", f"Nachtrag1 Finanzplan gesamt Z. {z} 2026", "Budget 30 zeigt im Nachtrag noch 3.000.000 EUR (S. 76), das Produkt 1.1.1.2.05 dagegen 2.540.000 EUR (S. 84). Der Gesamtplan stimmt mit dem Produktblatt überein.")
    usk = {(z["produkt_nr"], z["zeile_nr"], z["sachkonto"], f) for z in T["aenderung"] if z["plan"] == "Ergebnisplan" and z["alt_eur"] for f in (("Beschluss", "Nachtrag1") if z["fassung"] == "Beschluss" else ("Nachtrag1",))}
    for p, z, k, fass in sorted(usk):
        e("Unterkonten → Konto", f"{fass} Ergebnisplan {p} Z. {z} {k} 2026", "Die Änderung ist nur je Sachkonto gedruckt. Die Unterkonten zeigen weiter den Entwurf.")
    for (p, j), (g, m, s) in sorted(abweichung.items()):
        T.neu("pruefung", pruef_art="Produktblatt → Produktübersicht", bezug=f"Entwurf {nr(p)} {j}", gedruckt=round(g, 2), berechnet=m, differenz=round(g - m, 2), ergebnis="erklärt", erklaerung="Gedruckte Produktübersicht des Budgets weicht vom Produktblatt ab.", dokument_id=PLAN, pdf_seite=s)


def main():
    fehlt = [p for p in (TEIL_A, TEIL_B, *(d[0] for d in DOKUMENTE.values())) if not p.exists()]
    if fehlt or not shutil.which("pdftotext"):
        print("Quellen nicht vollständig vorhanden, keine Änderung:", *(p.name for p in fehlt[:3]) if fehlt else ["pdftotext fehlt"])
        return
    BEZ.update({(z["plan"], int(z["zeile_nr"])): z["bezeichnung"] for z in csv.DictReader(open(HIER.parent / "gemeinsam/positionen.csv", encoding="utf-8"), delimiter=";")})
    A, B = seiten(TEIL_A), seiten(TEIL_B)
    pruefe((len(A), len(B)) == (86, SEITEN_PLAN - VERSATZ_B), "Teildateien haben andere Seitenzahlen")
    P = {i: t for i, t in enumerate(A, 1)} | {i + VERSATZ_B: t for i, t in enumerate(B, 1)}
    DOK, T = {PLAN: P}, Tabellen()
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    T.neu("dokument", dokument_id=PLAN, haushaltsjahr=JAHR, fassung="Entwurf", art="Haushaltsplan", titel="Haushalt Gesamt 2026 (Satzung, Vorbericht, Anlagen, Teilpläne, Stellenplan)", vorlage_nr="BV/0203/2026", stand_datum="2026-01-19",
          datei=str(TEIL_A) + " | " + str(TEIL_B), sha256=SHA_PLAN, seiten=SEITEN_PLAN, quelle_url=RATSINFO.format(58708), vorzeichen="Aufwand positiv", ist_stand="vorläufig, kein festgestellter Jahresabschluss 2024",
          hinweis=f"Original 871 MB, Prüfsumme des Originals. Gesichert sind die Kreisteile: S. 1–86 (SHA-256 {sha(TEIL_A)}) und S. 6290–7409 (SHA-256 {sha(TEIL_B)}, Seite n = Original n + {VERSATZ_B}). S. 87–6289 sind Unterlagen der Gemeinden zur Kreisumlage.")
    for d, (pfad, fass, art, titel, vorlage, stand, url, vz, hinweis) in DOKUMENTE.items():
        t = seiten(pfad)
        DOK[d] = [""] + t
        T.neu("dokument", dokument_id=d, haushaltsjahr=JAHR, fassung=fass, art=art, titel=titel, vorlage_nr=vorlage, stand_datum=stand, datei=str(pfad.relative_to(ROOT) if pfad.is_relative_to(ROOT) else pfad), sha256=sha(pfad), seiten=len(t), quelle_url=url, vorzeichen=vz, hinweis=hinweis)
    stammdaten(T, DOK[SATZ], DOK[NTS], DOK)
    frei = freiwillige(DOK[FREIW])
    konten, summen, blatt, budgets, uebersicht, massnahmen = lies_plan(P, T)
    for b, (name, s) in sorted(budgets.items()):
        T.neu("teilhaushalt", haushaltsjahr=JAHR, th_nr=b, bezeichnung=name, dokument_id=PLAN, pdf_seite=s)
    markiert = {}
    for p, s, *_ in frei:
        markiert.setdefault(p, f"enthält freiwillige Leistungen (Übersicht Freiwillige Leistungen 2026, S. {s})")
    abweichung = produkte(T, konten, summen, blatt, budgets, uebersicht, markiert)
    n_inv = investitionen(T, massnahmen)
    beschluss(T, konten)
    nachtrag(T, DOK[NT][1:])
    n_st = stellenplan(T, P)
    texte(T, P, DOK[HKK])
    kennzahlen(T, P, DOK[SATZ], DOK[HKK], DOK[FREIW], frei)
    erklaerungen(T, abweichung)
    n_su = T.pop("_summen")
    print(f"Produktsummen gegen Konten geprüft: {n_su}, Stellensummen bestätigt: {n_st}, Maßnahmen: {n_inv}")
    T.schreibe()


if __name__ == "__main__":
    main()
