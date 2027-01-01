"""Rechnet die Summen zu Baumitteln und Förderung der Burg Querfurt.

Eingabe: daten/*.csv (von Hand aus den Plänen und Jahresabschlüssen erfasst, je Zeile mit Seite).
Ausgabe: out/TABELLEN.md, out/t55_summen.json
Aufruf aus dem Repo-Root: python3 -I analysen/burg_querfurt/erzeuge_t55.py
"""
import csv
import json
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
AUS = ORDNER / "out"


def lies(name):
    with open(ORDNER / "daten" / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def z(wert):
    return float(wert or 0)


def de(wert, stellen=1):
    text = f"{wert:,.{stellen}f}"
    return text.replace(",", "#").replace(".", ",").replace("#", ".")


def tabelle(kopf, zeilen):
    aus = ["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)]
    return aus + ["| " + " | ".join(str(f) for f in zeile) + " |" for zeile in zeilen]


def main():
    inv, erh = lies("ist_investiv_th05.csv"), lies("ist_erhaltung_25212.csv")
    plan, reste = lies("plan_vorhaben.csv"), lies("reste_nach_2026.csv")
    reihe = lies("veranstaltungsreihe.csv")
    summen = {}
    md = ["# Tabellen: Baumittel und Förderung Burg Querfurt", "",
          "Erzeugt von `erzeuge_t55.py`; nicht von Hand ändern.", "",
          "## 1 Ausgegeben: Investitionen im Teilhaushalt Kultur (Ist, TEUR)", ""]

    zeilen = [[r["jahr"], de(z(r["bau_eur"]) / 1000), de(z(r["zuwendungen_an_dritte_eur"]) / 1000),
               de(z(r["zuwendungen_erhalten_eur"]) / 1000), f'{r["dokument_id"]} S. {r["seite"]}', r["hinweis"]]
              for r in inv]
    bau = sum(z(r["bau_eur"]) for r in inv) / 1000
    dritte = sum(z(r["zuwendungen_an_dritte_eur"]) for r in inv) / 1000
    zeilen.append(["Summe", de(bau), de(dritte), "nicht trennbar", "", ""])
    md += tabelle(["Jahr", "Bau", "Zuwendungen an Dritte", "Zuwendungen erhalten", "Beleg", "Hinweis"], zeilen)
    frueh = [r for r in inv if int(r["jahr"]) <= 2020]
    aus_frueh = sum(z(r["bau_eur"]) + z(r["zuwendungen_an_dritte_eur"]) for r in frueh) / 1000
    ein_frueh = sum(z(r["zuwendungen_erhalten_eur"]) for r in frueh) / 1000
    summen["ist_2018_2025"] = {"bau": round(bau, 1), "an_dritte": round(dritte, 1)}
    summen["ist_2018_2020"] = {"auszahlungen": round(aus_frueh, 1), "zuwendungen": round(ein_frueh, 1),
                              "anteil": round(ein_frueh / aus_frueh, 3)}

    md += ["", "## 2 Ausgegeben: Erhaltung der Burg (Ist-Aufwand, TEUR)", ""]
    zeilen, gesamt = [], 0
    for r in erh:
        werte = [z(r[k]) / 1000 for k in ("k521100_eur", "k521101_eur", "k521102_eur")]
        gesamt += sum(werte)
        zeilen.append([r["jahr"], *[de(w) for w in werte], de(sum(werte)), f'{r["dokument_id"]} S. {r["seite"]}'])
    zeilen.append(["Summe", "", "", "", de(gesamt), ""])
    md += tabelle(["Jahr", "Unterhaltung 521100", "Wartung 521101", "Einzelmaßnahmen 521102", "Summe", "Beleg"], zeilen)
    summen["erhaltung_2018_2025"] = round(gesamt, 1)

    md += ["", "## 3 Ausgegeben je Maßnahme laut Jahresabschluss (Ergebnis, TEUR)", "",
           "Das Ergebnis im Jahresabschluss weicht in einzelnen Jahren von der Zahlung in Tabelle 1 ab. "
           "2020 ist je Maßnahme nicht erläutert, der Jahresabschluss 2025 liegt nicht vor.", ""]
    md += tabelle(["Maßnahme", "Jahr", "Ergebnis", "übertragen", "Beleg", "Hinweis"],
                  [[r["massnahme"], r["jahr"], de(z(r["ausgabe_eur"]) / 1000),
                    de(z(r["rest_eur"]) / 1000) if r["rest_eur"] else "–",
                    f'{r["dokument_id"]} S. {r["seite"]}', r["hinweis"]] for r in lies("ist_massnahmen.csv")])

    md += ["", "### Gebuchte Städtebauförderung „Wege und Plätze“ (TEUR)", "",
           "Nach Abzug des Anteils an die Stadt Querfurt. Zugang zum Sonderposten, nicht Geldeingang.", ""]
    wege = lies("ist_foerderung_wege.csv")
    netto = [z(r["netto_eur"]) or z(r["erhalten_eur"]) - z(r["anteil_stadt_eur"]) for r in wege]
    md += tabelle(["Jahr", "Förderung netto", "Beleg", "Hinweis"],
                  [[r["jahr"], de(n / 1000), f'{r["dokument_id"]} S. {r["seite"]}', r["hinweis"]]
                   for r, n in zip(wege, netto)] + [["Summe", de(sum(netto) / 1000), "", ""]])
    summen["foerderung_wege_2019_2024_netto"] = round(sum(netto) / 1000, 1)

    md += ["", "## 4 Geplant 2026 bis 2030 je Vorhaben (TEUR)", ""]
    zeilen, je = [], {}
    for r in plan:
        kosten = z(r["ausgabe_teur"]) + z(r["an_stadt_teur"])
        foerd = z(r["foerderung_teur"])
        zeilen.append([r["vorhaben"], r["art"], r["jahr"], de(kosten), de(foerd), de(kosten - foerd),
                       r["stand_foerderung"], f'{r["dokument_id"]} S. {r["seite"]}'])
        s = je.setdefault((r["art"], int(r["jahr"])), [0, 0])
        s[0] += kosten
        s[1] += foerd
    md += tabelle(["Vorhaben", "Art", "Jahr", "Kosten mit Anteil an Stadt", "Förderung", "Eigenanteil Kreis",
                   "Stand Förderung", "Beleg"], zeilen)
    md += ["", "### Summen je Jahr (TEUR)", ""]
    md += tabelle(["Art", "Jahr", "Kosten", "Förderung", "Eigenanteil Kreis"],
                  [[a, j, de(k), de(f), de(k - f)] for (a, j), (k, f) in sorted(je.items())])
    for name, jahre in (("plan_2026_2030", range(2026, 2031)), ("plan_2027_2030", range(2027, 2031))):
        for art in ("investiv", "Erhaltung"):
            k = sum(v[0] for (a, j), v in je.items() if a == art and j in jahre)
            f = sum(v[1] for (a, j), v in je.items() if a == art and j in jahre)
            summen[f"{name}_{art}"] = {"kosten": round(k, 1), "foerderung": round(f, 1), "eigen": round(k - f, 1)}

    md += ["", "## 5 Reste aus Vorjahren, nach 2026 übertragen (TEUR)", ""]
    md += tabelle(["Vorhaben", "Rest", "Förderung", "Beleg"],
                  [[r["vorhaben"], de(z(r["rest_teur"])), r["foerderung"], f'{r["dokument_id"]} S. {r["seite"]}']
                   for r in reste])
    summen["reste_nach_2026"] = round(sum(z(r["rest_teur"]) for r in reste), 1)

    md += ["", "## 6 Veranstaltungsreihe 2027/2028 (EUR, Summen stimmen mit BV 991/2026 S. 2 überein)", ""]
    md += tabelle(["Konto", "Art", "2027", "2028", "Beleg"],
                  [[r["konto"], r["art"], de(z(r["plan2027_eur"]), 0), de(z(r["plan2028_eur"]), 0),
                    f'{r["dokument_id"]} S. {r["seite"]}'] for r in reihe])
    s = {}
    for r in reihe:
        s[r["art"]] = s.get(r["art"], 0) + z(r["plan2027_eur"]) + z(r["plan2028_eur"])
    summen["veranstaltungsreihe_eur"] = {**s, "Eigenanteil": s["Aufwand"] - s["Eintritt"] - s["Förderung Land"]}

    AUS.mkdir(exist_ok=True)
    (AUS / "TABELLEN.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (AUS / "t55_summen.json").write_text(json.dumps(summen, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
