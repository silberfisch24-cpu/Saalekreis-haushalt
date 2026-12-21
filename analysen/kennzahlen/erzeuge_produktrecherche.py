"""T28 Stufe 3: Vorbild-Kennzahlen aus der Recherche den 147 Produkten des HH 2027 zuordnen.

Liest die Recherchetabellen analysen/kennzahlen/recherche/vorbilder_A|B|C.md und produkte_inventar.csv
(von erzeuge_inventar.py) und schreibt:
- vorbilder.csv: eine Zeile je Vorbild-Kennzahl mit Ebene, Beleg (geprüft / ◇ / [KI]) und zugeordneten Produkten
- produkte_recherche.csv: eine Zeile je Produkt mit Zahl und Art der Vorbilder und dem stärksten Vorbild
Prüfung am Original (recherche/pruefung_original.tsv, PC-Browser 21.12.2026): „bestätigt …“ setzt den Beleg auf
geprüft, „nicht bestätigt“ nimmt das Vorbild aus den belegten Vorbildern; „nicht abrufbar“ lässt ◇ stehen.
Zuordnung: 5-stellige Produktnummern in der Spalte PG gehen vor; sonst Stichworte je Produkt (STICHWORTE);
ohne Treffer gilt die Zeile für alle Produkte der Produktgruppe („PG-weit“).
Aufruf aus dem Repo-Root: python3 -I analysen/kennzahlen/erzeuge_produktrecherche.py
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysen" / "kennzahlen"
REC = OUT / "recherche"

# Stichworte (regulärer Ausdruck auf Kennzahl + Formel) je Produkt in Produktgruppen mit mehreren Produkten
STICHWORTE = {
    "31111": r"Lebensunterhalt \(3|HLU|Bestattung", "31121": r"Pflege", "31141": r"Hilfe zur Gesundheit",
    "31151": r"§ 67|Wohnungslos", "31161": r"Grundsicherung im Alter|Grundsicherung",
    "31211": r"Unterkunft|KdU", "31221": r"Integration|K2|Langzeit|K3|Aktivierung", "31241": r"K1",
    "31251": r"Integration|K2", "31261": r"Bildung und Teilhabe|Teilhabe|BuT",
    "31321": r"Bruttoausgaben|dezentral", "31322": r"Bruttoausgaben", "31331": r"Krank",
    "31341": r"Arbeitsgelegenheit|AGH", "31342": r"Arbeitsgelegenheit|AGH",
    "35171": r"Schuldner", "35172": r"Sozialplanung|Steuerung|Sozialbericht",
    "36231": r"[Ii]nternational", "36251": r"Jugendarbeit|Jugendfreizeit|Jugendzentr",
    "36311": r"Jugendsozialarbeit|Schulsozial|Jugendschutz", "36321": r"Familienbildung|Erziehungsberatung|Einigung|Gerichtshilfe|Frühe Hilfen",
    "36331": r"HzE|Hilfeplan|Vollzeitpflege|Fremdunterbringung|Hilfen zur Erziehung|Katamnese|ambulant",
    "36332": r"unbegleitet|UMA|umF", "36341": r"[Vv]olljährig|Careleaver|Inobhut",
    "36342": r"Inobhut|§ 8a|Gefährdung", "36343": r"35a|seelisch", "36351": r"Beistand",
    "36352": r"Adoption", "36353": r"Strafverfahren|Diversion|Jugendgericht", "36354": r"Vormund|Pflegschaft",
    "36371": r"Elterngeld",
    "41411": r"Gesundheitsförderung|Prävention", "41431": r"Schuleingang|Begutachtung|Gutachten|sozialpsychiatr",
    "41441": r"Impf|Hygiene|§ 36|Trinkwasser|Überwachung", "41442": r"Impfzentrum",
    "53710": r"Abfall|Restabfall|Bioabfall", "53711": r"dual|Verpackung",
    "56141": r"Immission|Lärm|Luft|Genehmigung", "56151": r"Altlast|Boden",
}

EBENEN = ("Wirkung", "Output", "Prozess", "Finanz", "Input")


def ebene(text):
    """Erste genannte Ebene; Qualität zählt zu Prozess, Wirtschaftlichkeit zu Finanz, Kontext zu Output."""
    t = text.replace("Qualität", "Prozess").replace("Wirtschaftlichkeit", "Finanz").replace("Kontext", "Output")
    treffer = [(t.find(e), e) for e in EBENEN if e in t]
    return min(treffer)[1] if treffer else "Recht"


def beleg(text):
    if text.startswith("geprüft"):
        return "geprüft"
    if text.startswith("[KI]"):
        return "[KI]"
    return "◇"


def lies_vorbilder():
    zeilen = []
    for x in "ABC":
        for zeile in (REC / f"vorbilder_{x}.md").read_text(encoding="utf-8").splitlines():
            if not re.match(r"^\| *\d", zeile):
                continue
            c = [s.strip() for s in zeile.strip().strip("|").split("|")]
            if len(c) != 8:
                raise SystemExit(f"Tabellenzeile mit {len(c)} Spalten in vorbilder_{x}.md: {zeile[:80]}")
            zeilen.append(c)
    return zeilen


def lies_pruefung():
    with open(REC / "pruefung_original.tsv", encoding="utf-8") as f:
        return {z["id"]: z for z in csv.DictReader(f, delimiter="\t")}


def main():
    with open(OUT / "produkte_inventar.csv", encoding="utf-8") as f:
        produkte = list(csv.DictReader(f, delimiter=";"))
    je_pg = {}
    for p in produkte:
        je_pg.setdefault(p["produktgruppe"], []).append(p["produkt_nr"])

    pruefung = lies_pruefung()
    vorbilder = []
    for i, (pg, name, formel, eb, wert, vorbild, quelle, bel) in enumerate(lies_vorbilder(), 1):
        gruppen = re.findall(r"\b(\d{3})\b", pg.split("(")[0])
        nrs = [n for n in re.findall(r"\b(\d{5})\b", pg) if any(n.startswith(g) for g in gruppen)]
        art = "Produkt"
        if not nrs:
            kandidaten = [n for g in gruppen for n in je_pg.get(g, [])]
            nrs = [n for n in kandidaten if n in STICHWORTE and re.search(STICHWORTE[n], name + " " + formel)]
            if not nrs:
                nrs, art = kandidaten, "PG-weit" if len(kandidaten) > 1 else "Produkt"
        vorbilder.append({
            "id": f"V{i:03d}", "produktgruppen": "/".join(gruppen), "produkte": " ".join(nrs), "zuordnung": art,
            "kennzahl": name, "formel": formel, "ebene": ebene(eb), "ebene_quelle": eb, "beispielwert": wert,
            "vorbild": vorbild, "quelle": quelle, "beleg": beleg(bel), "beleg_text": bel,
            "pruefung": "", "pruefung_befund": ""})
    for v in vorbilder:
        z = pruefung.get(v["id"])
        if not z:
            continue
        v["pruefung"], v["pruefung_befund"] = z["ergebnis"], f'{z["befund"]} ({z["seite"]})'.replace(" ()", "")
        if z["ergebnis"].startswith("bestätigt"):
            v["beleg"] = "geprüft"
        elif z["ergebnis"] == "nicht bestätigt":
            v["beleg"] = "nicht bestätigt"

    with open(OUT / "vorbilder.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(vorbilder[0]), delimiter=";")
        w.writeheader()
        w.writerows(vorbilder)

    zeilen = []
    for p in produkte:
        nr = p["produkt_nr"]
        eigen = [v for v in vorbilder if nr in v["produkte"].split() and v["zuordnung"] == "Produkt"]
        pgweit = [v for v in vorbilder if nr in v["produkte"].split() and v["zuordnung"] == "PG-weit"]
        alle = eigen + pgweit
        belegt = [v for v in alle if v["beleg"] not in ("[KI]", "nicht bestätigt")]
        rang = {"Wirkung": 0, "Output": 1, "Prozess": 2, "Finanz": 3, "Input": 4, "Recht": 5}
        bestes = sorted(belegt or alle, key=lambda v: (v["beleg"] != "geprüft", rang[v["ebene"]], v["id"]))
        zeilen.append({
            "produkt_nr": nr, "bezeichnung": p["bezeichnung"], "produktgruppe": p["produktgruppe"],
            "aufgabenart": p["aufgabenart"], "zuschuss_plan_2027": p["zuschuss_plan_2027"],
            "recherchetiefe": p["recherchetiefe"], "hh_grundzahlen": p["anzahl_grundzahlen"],
            "hh_kennzahlen": p["anzahl_kennzahlen"], "vorbilder_produkt": len(eigen), "vorbilder_pg_weit": len(pgweit),
            **{f"vorbilder_{e.lower()}": sum(v["ebene"] == e for v in alle) for e in EBENEN},
            "vorbilder_ohne_ki": len(belegt), "vorbilder_geprueft": sum(v["beleg"] == "geprüft" for v in alle),
            "staerkstes_vorbild": f"{bestes[0]['id']} {bestes[0]['kennzahl']}" if bestes else "",
            "vorbild_ids": " ".join(v["id"] for v in alle),
            "luecke": "ja" if not belegt else "nein"})

    with open(OUT / "produkte_recherche.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=";")
        w.writeheader()
        w.writerows(zeilen)
    luecken = sum(z["luecke"] == "ja" for z in zeilen)
    print(f"{len(vorbilder)} Vorbilder, {len(zeilen)} Produkte, ohne belegtes Vorbild: {luecken}")


if __name__ == "__main__":
    main()
