"""Rechnet die Kennzahlen zur Sonderrecherche ÖPNV allgemein und Schülerbeförderung.

Eingabe: daten/*.csv (von Hand aus den Quellen erfasst, je Zeile mit Fundstelle).
Ausgabe: out/TABELLEN.md, out/t35_summen.json
Aufruf aus dem Repo-Root: python3 -I analysen/oepnv_schuelerbefoerderung/erzeuge_t35.py
"""
import csv
import json
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
AUS = ORDNER / "out"
SCHULJAHRE = 4
GRUPPEN = ("Großkayna", "Mücheln", "Landsberg", "übrige Schulen")


def lies(name):
    with open(ORDNER / "daten" / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def de(wert, stellen=0):
    text = f"{wert:,.{stellen}f}"
    return text.replace(",", "#").replace(".", ",").replace("#", ".")


def proz(neu, alt):
    return f"{(neu / alt - 1) * 100:+.0f} %".replace("-", "−")


def tabelle(kopf, zeilen):
    aus = ["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)]
    return aus + ["| " + " | ".join(str(f) for f in zeile) + " |" for zeile in zeilen]


def beleg(r):
    seite = r["seite"]
    return f'{r["dokument_id"]} S. {seite}' if seite[0].isdigit() else f'{r["dokument_id"]}, {seite}'


def summe(lose, jahr, gruppe=None, ohne_los=None):
    treffer = [r for r in lose if r["jahr"] == jahr and gruppe in (None, r["gruppe"]) and r["los"] != ohne_los]
    return sum(float(r["wert_eur"]) for r in treffer), sum(int(r["touren"]) for r in treffer)


def main():
    lose, kinder = lies("vergabe_lose.csv"), lies("kinder_freigestellt.csv")
    ticket = {r["groesse"]: float(r["wert"]) for r in lies("schuelerticket.csv")}
    bus = {r["groesse"]: float(r["wert"]) for r in lies("bus_kennwerte.csv")}
    aus = {}
    md = ["# Tabellen: ÖPNV allgemein und Schülerbeförderung", "",
          "Erzeugt von `erzeuge_t35.py`; nicht von Hand ändern. Fundstellen der Kurzbezeichnungen in Tabelle 9.", "",
          "## 1 Freigestellter Schülerverkehr: vergebene Lose (Wert ohne Umsatzsteuer für vier Schuljahre)", ""]
    md += tabelle(["Vergabe", "Los", "Touren", "Wert EUR", "EUR je Tour und Schuljahr", "Angebote", "Gewinner", "Beleg",
                   "Hinweis"],
                  [[r["jahr"], f'{r["los"]} {r["bezeichnung"]}', r["touren"], de(float(r["wert_eur"])),
                    de(float(r["wert_eur"]) / SCHULJAHRE / int(r["touren"])), r["angebote"], r["gewinner"], beleg(r),
                    r["hinweis"]] for r in lose])

    md += ["", "## 2 Vergleich der beiden Vergaben (je Schuljahr, eigene Rechnung)", "",
           "Vergeben wurde 2021 für 2022/23 bis 2025/26 und 2026 für 2026/27 bis 2029/30. Die Lose „übrige Schulen“ sind "
           "nicht einzeln vergleichbar, weil der Zuschnitt geändert wurde.", ""]
    zeilen = []
    for name, gruppe, ohne in [(g, g, None) for g in GRUPPEN] + [("Alle Lose", None, None), ("Alle ohne Los 3", None, "3")]:
        a, ta = summe(lose, "2021", gruppe, ohne)
        n, tn = summe(lose, "2026", gruppe, ohne)
        ja, jn = a / SCHULJAHRE, n / SCHULJAHRE
        zeilen.append([name, de(ja), de(jn), proz(jn, ja), ta, tn, proz(tn, ta), de(ja / ta), de(jn / tn),
                       proz(jn / tn, ja / ta)])
        aus[name] = {"eur_jahr_alt": round(ja), "eur_jahr_neu": round(jn), "touren_alt": ta, "touren_neu": tn,
                     "eur_tour_alt": round(ja / ta), "eur_tour_neu": round(jn / tn)}
    md += tabelle(["Gruppe", "EUR alt", "EUR neu", "Änderung", "Touren alt", "Touren neu", "Änderung", "EUR je Tour alt",
                   "EUR je Tour neu", "Änderung"], zeilen)
    alle = aus["Alle Lose"]
    mehr = alle["eur_jahr_neu"] - alle["eur_jahr_alt"]
    menge = (alle["touren_neu"] - alle["touren_alt"]) * alle["eur_tour_alt"]
    aus["mehrkosten"] = {"gesamt": mehr, "durch_touren": menge, "durch_preis_je_tour": mehr - menge}
    md += ["", f"Mehrkosten je Schuljahr {de(mehr)} EUR: davon {de(menge)} EUR durch mehr Touren (zum alten Preis) und "
           f"{de(mehr - menge)} EUR durch den höheren Preis je Tour."]

    md += ["", "## 3 Kosten je Kind (Näherung)", "",
           "Kinder Stand 02/2026, Preise ab Schuljahr 2026/27. Großkayna, Mücheln und Landsberg sind Förderschulen für "
           "Geistigbehinderte.", ""]
    zeilen, gesamt = [], sum(int(r["kinder"]) for r in kinder)
    for name, zahl, wo in [(r["gruppe"], int(r["kinder"]), beleg(r)) for r in kinder] + [("Alle Lose", gesamt, "Summe")]:
        w = aus[name]
        zeilen.append([name, zahl, de(zahl / w["touren_neu"], 1), de(w["eur_jahr_neu"] / zahl), wo])
        w.update(kinder=zahl, eur_kind=round(w["eur_jahr_neu"] / zahl))
    md += tabelle(["Gruppe", "Kinder", "Kinder je Tour", "EUR je Kind und Schuljahr", "Beleg Kinder"], zeilen)

    md += ["", "## 4 Haushalt Schülerbeförderung (TEUR)", ""]
    hh = lies("haushalt_24111.csv")
    md += tabelle(["Jahr", "Art", "Beförderung", "Erstattung an Eltern und Schüler", "Summe", "Beleg"],
                  [[r["jahr"], r["art"], de(float(r["befoerderung_teur"]), 1), de(float(r["erstattung_teur"]), 1),
                    de(float(r["befoerderung_teur"]) + float(r["erstattung_teur"]), 1), beleg(r)] for r in hh])
    wert = {r["jahr"]: float(r["befoerderung_teur"]) + float(r["erstattung_teur"]) for r in hh}
    aus["haushalt"] = {"plus_2025_2027_teur": round(wert["2027"] - wert["2025"], 1)}

    md += ["", "## 5 Tarife für Schüler (EUR im Monat)", ""]
    md += tabelle(["Größe", "Wert", "Einheit", "Beleg", "Hinweis"],
                  [[r["bezeichnung"], de(float(r["wert"]), 2 if "Monat" in r["einheit"] else 0), r["einheit"], beleg(r), r["hinweis"]]
                   for r in lies("schuelerticket.csv")])

    md += ["", "## 6 Deutschlandticket gegen günstigere Tarife 2027 (EUR, eigene Rechnung)", "",
           "Brutto: Minderausgabe bei den Fahrkarten. Nicht abgezogen sind geringere Fahrgeldeinnahmen von PNVG und OBS, "
           "die der Kreis über den Ausgleich mittragen kann. Kein Sparbetrag.", ""]
    s, e, d = ticket["schueler_stadt"], ticket["schueler_zone1"], ticket["dticket"]
    monatskarte = ticket["mehrkosten_stadt"] + ticket["mehrkosten_zone1"]
    eigene = sum(n * (7 * max(0, d - p1) + 5 * max(0, d - p2)) for n, p1, p2 in
                 ((s, ticket["monat_stadt"], ticket["monat_stadt_08"]), (e, ticket["monat_zone1"], ticket["monat_zone1_08"])))
    abo = 12 * (s * (d - ticket["abo_stadt"]) + e * (d - ticket["abo_zone1"]))
    steig = ticket["monat_zone1_08"] / ticket["monat_zone1"]
    abo_steig = sum(n * (7 * (d - p) + 5 * (d - p * steig)) for n, p in
                    ((s, ticket["abo_stadt"]), (e, ticket["abo_zone1"])))
    md += tabelle(["Vergleich", "Betrag", "Herkunft"], [
        ["Mehrkosten gegen Monatskarte Azubi", de(monatskarte), "Vorlage"],
        ["dieselbe Rechnung nachvollzogen", de(eigene), "eigene Rechnung, 7 Monate alter und 5 Monate neuer Tarif"],
        ["Mehrkosten gegen Abo Azubi, heutiger Preis", de(abo), "eigene Rechnung, 12 Monate"],
        ["Mehrkosten gegen Abo Azubi, ab August wie Monatskarte erhöht", de(abo_steig), "eigene Rechnung, Annahme"],
        ["Kosten aller Tickets 2027", de(12 * d * ticket["schueler_gesamt"]), "eigene Rechnung, 12 Monate"],
        ["1 EUR höherer Ticketpreis", de(12 * ticket["schueler_gesamt"]), "eigene Rechnung, 12 Monate"]])
    aus["ticket"] = {"gegen_monatskarte": monatskarte, "nachgerechnet": round(eigene), "gegen_abo": round(abo),
                     "gegen_abo_mit_erhoehung": round(abo_steig), "alle_tickets": round(12 * d * ticket["schueler_gesamt"]),
                     "je_euro": round(12 * ticket["schueler_gesamt"]), "je_kind": round(12 * d, 2)}

    md += ["", "## 7 Rufbus und Linienbus: Kennwerte", "",
           "Rufbus: Begleitforschung Baden-Württemberg, andere Verkehrsräume, nur zur Einordnung, keine Grundlage für Beträge im Saalekreis.", ""]
    md += tabelle(["Kennwert", "Wert", "Beleg", "Hinweis"],
                  [[r["kennwert"], r["wert"], beleg(r), r["hinweis"]] for r in lies("rufbus_kennwerte.csv")])
    md += ["", "Linienbus im Saalekreis:", ""]
    md += tabelle(["Größe", "Wert", "Einheit", "Beleg", "Hinweis"],
                  [[r["bezeichnung"], de(float(r["wert"]), 1 if r["einheit"] == "TEUR" else 0), r["einheit"], beleg(r),
                    r["hinweis"]] for r in lies("bus_kennwerte.csv")])
    kosten = bus["gewinnaufschlag"] / 0.05
    aus["bus"] = {"kosten_pnvg_linie_teur": round(kosten), "eur_je_km": round(kosten / bus["km_2025"], 2)}
    md += ["", f"Kosten des Linienverkehrs der PNVG 2025, aus dem Gewinnaufschlag von 5 % zurückgerechnet: rund "
           f"{de(kosten)} TEUR oder {de(kosten / bus['km_2025'], 2)} EUR je Kilometer (Durchschnitt, "
           "eigene Rechnung)."]

    md += ["", "## 8 Entscheidungstermine", ""]
    md += tabelle(["Termin", "Gegenstand", "Folge", "Beleg"],
                  [[r["termin"], r["gegenstand"], r["folge"], beleg(r)] for r in lies("termine.csv")])

    md += ["", "## 9 Quellen außerhalb der Haushaltspläne", ""]
    md += tabelle(["Kurzbezeichnung", "Titel", "Fundstelle", "abgerufen oder abgelegt"],
                  [[r["dokument_id"], r["titel"], r["fundstelle"], r["abgerufen"]] for r in lies("quellen.csv")])

    AUS.mkdir(exist_ok=True)
    (AUS / "TABELLEN.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (AUS / "t35_summen.json").write_text(json.dumps(aus, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
