"""Selbsttest für register.py mit Beispiel-Steckbriefen in einem Temp-Ordner.

Aufruf (Repo-Root): python3 -I gesamtanalyse/werkzeuge/test_register.py   → Exit-Code 1 bei Fehlschlag
"""
import pathlib, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import register  # noqa: E402

KOPF = """---
id: {id}
teil: D
th: "05"
produkt: "{prod}"
titel: {titel}
rechtsbindung: {rb}
zuschussbedarf_2027_mio: 1.25
hebel_real_mio: 0.3
hebel_best_mio: 0.6
hebel_ab: 2028
hebel_voll: {voll}
ampel: {ampel}
massstab: [GG3, GG6]
status: Entwurf
pruefstand: ""
---
"""
TEXT = """
## Kernaussage
Test.

![Grafik](grafiken/{id}_1.svg)

## Fragen an die Verwaltung
1. Warum steigt der Zuschuss?
2. Welche Gebühren gelten?

<details><summary>Weitere Details</summary>
1. keine Frage, nur Detail
</details>
"""


def schreibe(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    ok = True

    def check(bed, msg):
        nonlocal ok
        if not bed:
            ok = False
            print("FEHLSCHLAG:", msg)

    with tempfile.TemporaryDirectory() as t:
        ga = pathlib.Path(t)
        th = ga / "D_einzelanalysen" / "TH05"
        schreibe(ga / "register" / "punkte.csv",
                 "id,teil,th,produkt,titel,stufe,paket,fundstellen\n"
                 "D05-26311,D,05,26311,Musikschule,voll,D05,G1\n"
                 "D05-25211,D,05,25211,Museum,kurz,D05,G2\n"
                 "D05-REST,D,05,,Kleinere Produkte,Sammelzeile,D05,G3\n")
        schreibe(th / "00_kapitelanfang.md",
                 "---\nid: D05-00\nteil: D\ntitel: Kultur\nstatus: QA\n---\n"
                 "![k](grafiken/D05-kapitel_1.svg)\n<details>daten/D05-REST.json daten/D05-kapitel.json</details>\n")
        for n in ("grafiken/D05-kapitel_1.svg", "daten/D05-REST.json", "daten/D05-kapitel.json"):
            schreibe(th / n, "{}")
        schreibe(th / "hebel_regeln.csv", "a\n")
        schreibe(ga / "0_einleitung" / "3_handlungsrahmen" / "00_kapitelanfang.md",
                 "---\nid: 3-00\nteil: 3\ntitel: Handlungsrahmen\nstatus: Entwurf\n---\n")
        schreibe(ga / "0_einleitung" / "3_handlungsrahmen" / "leitlinien.md",
                 "---\nid: 3-01\nteil: 3\ntitel: Handlungsrahmen\nstatus: Entwurf\n---\n")
        schreibe(ga / "0_einleitung" / "00_uebersicht.md", "---\nid: 0-00\nteil: \"0\"\ntitel: Übersicht\nstatus: Entwurf\n---\n")
        schreibe(ga / "0_einleitung" / "2_zielsetzung" / "falsch.md",
                 "---\nid: 5-01\nteil: 5\ntitel: Prinzip\nstatus: Entwurf\n---\n")
        schreibe(ga / "anhang" / "AH-01_recherche.md",
                 "---\nid: AH-01\nteil: AH\ntitel: Anhang 1 – Recherche\nstatus: Entwurf\ndient: \"3\"\n---\n")
        schreibe(ga / "anhang" / "AH-D05_kultur.md", "---\nid: AH-D05\nteil: AH\ntitel: Anhang D05 – Kultur\n"
                 "status: vorläufig abgeschlossen\ndient: D05-00\n---\n")
        schreibe(ga / "anhang" / "AH-02_ohne.md", "---\nid: AH-2\nteil: AH\ntitel: Anhang 2 – X\nstatus: Entwurf\n---\n")
        schreibe(ga / "B_gesamtlage" / "kapitel.md", "---\nid: B-00\nteil: B\ntitel: Lage\nstatus: Entwurf\n---\n")
        schreibe(ga / "A_datenlage" / "00_kapitelanfang.md", "---\nid: A-01\nteil: A\ntitel: Daten\nstatus: Entwurf\n---\n")
        schreibe(th / "26311_musikschule.md",
                 KOPF.format(id="D05-26311", prod="26311", titel="Musikschule", rb="Pflicht mit Spielraum", ampel="gelb", voll=2032)
                 + TEXT.format(id="D05-26311"))
        schreibe(th / "grafiken" / "D05-26311_1.svg", "<svg/>")
        # falsch abgelegt, unzulässige Ampel, fehlende Grafik
        schreibe(ga / "D_einzelanalysen" / "TH04" / "Burg.md",
                 KOPF.format(id="D05-27111", prod="27111", titel="Burg", rb="freiwillig", ampel="orange", voll=2035)
                 + TEXT.format(id="D05-27111"))
        schreibe(ga / "0_massstab" / "MASSSTAB.md",
                 "---\nid: 0-massstab\nteil: \"0\"\ntitel: Maßstab\nstatus: Entwurf\nquellenstand: suchauszug\n---\n"
                 "![g](grafiken/0-massstab_1.svg)\n[tot](fehlt.md)\n")
        schreibe(ga / "0_massstab" / "grafiken" / "0-massstab_1.svg", "<svg/>")
        schreibe(ga / "0_massstab" / "grafiken" / "erzeuge.py", "pass\n")
        schreibe(ga / "0_massstab" / "VERTIEFUNG.md", "---\nid: 0-vertiefung\nteil: \"0\"\ntitel: Vertiefung\nstatus: offen\n---\n")

        zeilen, kap, fragen, fehler, hinweise = register.baue(ga)
        ids = {z["id"]: z for z in zeilen}
        check(set(ids) == {"D05-26311", "D05-25211", "D05-27111", "D05-REST", "0-massstab", "0-vertiefung", "B-00", "3-01", "5-01"}, f"Punkte {sorted(ids)}")
        check([z["id"] for z in kap if z["teil"] != "AH"] == ["0-00", "3-00", "A-01", "D05-00"], f"Kapitelanfänge getrennt: {kap}")
        check(ids["D05-REST"]["status"] == "QA" and ids["D05-REST"]["datei"].endswith("00_kapitelanfang.md#weitere-details"),
              f"Sammelzeile im Kapitelanfang: {ids['D05-REST']}")
        check(ids["D05-26311"]["hebel_voll"] == "2032", "hebel_voll")
        check(not any("00_kapitelanfang.md: Kopffeld" in f or "D05-REST.json" in f or "D05-kapitel" in f for f in fehler),
              f"Kapitelanfang ohne Steckbrief-Pflichtfelder: {fehler}")
        check(any("A_datenlage/00_kapitelanfang.md: id des Kapitelanfangs soll `A-00`" in f for f in fehler), "Kapitel-ID")
        check(any("hebel_voll 2035" in f for f in fehler), "hebel_voll > 2032 erkannt")
        check(any("kapitel.md: id B-00 ist ein Kapitelanfang" in f for f in fehler), "Kapitelanfang falsch benannt")
        check("0-00" not in ids and "0-00" in [z["id"] for z in kap], f"Übersicht als Kapitelanfang: {kap}")
        check(not any("00_uebersicht" in f for f in fehler), f"Übersicht ohne Fehler: {fehler}")
        check("3-01" in ids and ids["3-01"]["teil"] == "3", "Einleitungsteil 3 im Register")
        check("AH-01" not in ids and [z["id"] for z in kap][-3:] == ["AH-01", "AH-2", "AH-D05"], f"Anhänge nicht als Punkte: {kap}")
        check(not any("AH-01_recherche" in f for f in fehler), f"AH-01 ohne Fehler: {fehler}")
        check(any("AH-02_ohne.md: Kopffeld `dient` fehlt" in f for f in fehler), "dient Pflicht")
        check(any("AH-02_ohne.md: id eines Anhangs" in f for f in fehler), "AH-id geprüft")
        check([z["id"] for z in kap][:2] == ["0-00", "3-00"], f"Übersicht, dann Kapitelanfang 3-00: {kap}")
        check(not any("leitlinien.md" in f or "3_handlungsrahmen/00_kapitelanfang" in f for f in fehler), f"Teil 3 ohne Fehler: {fehler}")
        check(any("falsch.md: teil 5 gehört nach `0_einleitung/5_grundprinzipien/`" in f for f in fehler), "Teil 5 falsch abgelegt")
        check(any("hebel_regeln.csv: gehört nach `daten/`" in f for f in fehler), "lose Datei in TH erkannt")
        check(ids["0-massstab"]["quellenstand"] == "suchauszug", "quellenstand")
        check(not any("MASSSTAB.md: Kopffeld" in f for f in fehler), f"Kapiteldokument braucht nur Mindestkopf: {fehler}")
        check(any("VERTIEFUNG.md: status = „offen“" in f for f in fehler), "status offen ungültig")
        check(any("erzeuge.py: keine Bilddatei" in f for f in fehler), "Skript in grafiken/ erkannt")
        check(ids["D05-26311"]["status"] == "Entwurf" and ids["D05-26311"]["stufe"] == "voll", "Planspalten + Kopf")
        check(ids["D05-26311"]["zuschussbedarf_2027_mio"] == "1.25", "Zahl aus Kopf")
        check(ids["D05-26311"]["massstab"] == "GG3; GG6", "Liste massstab")
        check(ids["D05-25211"]["status"] == "geplant" and ids["D05-25211"]["datei"] == "", "geplanter Punkt offen")
        check(len([f for f in fragen if f["id"] == "D05-26311"]) == 2, f"Fragen {fragen}")
        text = "\n".join(fehler)
        check("gehört nach `D_einzelanalysen/TH05/`" in text, "Ablage TH falsch erkannt")
        check("Dateiname soll `27111_" in text, "Dateiname erkannt")
        check("ampel" not in text and "pruefstand" not in text, "ampel/pruefstand werden ignoriert (C1)")
        check(not any(f.startswith("anhang/AH-D05") for f in fehler), f"AH-<Kapitel-ID> erlaubt: {fehler}")
        check("grafiken/D05-27111_1.svg` fehlt" in text, "fehlende Grafik erkannt")
        check("Verweis `fehlt.md` ins Leere" in text, "toter Verweis erkannt")
        check(not any("26311_musikschule" in f for f in fehler), f"korrekter Steckbrief ohne Fehler: {fehler}")
        # Sonderkapitel (DOKUPRAXIS A5): ein Punkt über mehrere Produkte, Teilseiten ohne eigenen Punkt
        schreibe(th / "D05-KULT_kulturbetriebe.md",
                 "---\nid: D05-KULT\nteil: D\nseitentyp: sonderkapitel\ntitel: Kulturbetriebe\n"
                 "rechtsbindung: freiwillig\nstatus: Entwurf\nprodukte: [25211, 99998]\nanhang: AH-01\n---\n"
                 "![g](grafiken/D05-KULT_1.svg)\n## Fragen an die Verwaltung\n1. Eins?\n")
        schreibe(th / "grafiken" / "D05-KULT_1.svg", "<svg/>")
        schreibe(th / "D05-KULT_2_befund.md", "---\nid: D05-KULT-2\nteil: D\ntitel: Befund\n---\n"
                 "![g](grafiken/D05-KULT_1.svg)\n## Fragen an die Verwaltung\n1. Zwei?\n")
        schreibe(th / "D05-WAISE_3.md", "---\nid: D05-WAISE-3\nteil: D\ntitel: Rest\nstatus: Entwurf\n---\n")
        schreibe(th / "D05-FALSCH.md", "---\nid: D05-FALSCH\nteil: D\nseitentyp: sonderkapitel\ntitel: F\n"
                 "rechtsbindung: freiwillig\nstatus: Entwurf\nprodukte: [123]\nanhang: AH-09\n---\n")
        zeilen, kap, fragen, fehler, hinweise = register.baue(ga)
        ids = {z["id"]: z for z in zeilen}
        text = "\n".join(fehler)
        check("D05-KULT" in ids and ids["D05-KULT"]["stufe"] == "Sonderkapitel"
              and ids["D05-KULT"]["produkt"] == "25211; 99998" and ids["D05-KULT"]["th"] == "05", f"Sonderkapitel: {ids.get('D05-KULT')}")
        check("D05-KULT-2" not in ids and ids["D05-KULT"]["fragen"] == "2", "Teilseite kein Punkt, Fragen beim Sonderkapitel")
        check(ids["D05-25211"]["status"] == "im Sonderkapitel D05-KULT", f"Planpunkt abgedeckt: {ids['D05-25211']}")
        check(not any("D05-KULT" in f for f in fehler), f"Sonderkapitel ohne Fehler: {fehler}")
        check("Teilseite D05-WAISE-3 – Sonderkapitel D05-WAISE" in text, "Teilseite ohne Sonderkapitel")
        check("produkte – keine fünfstellige Produktnummer: 123" in text, "produkte geprüft")
        check(any("anhang AH-09 – Anhang nicht gefunden" in h for h in hinweise), "Anhangverweis geprüft")
        check(not any("D05-KULT_kulturbetriebe.md: anhang" in h for h in hinweise), "vorhandener Anhang ok")
        md = register.stand_md(zeilen, kap, fragen, fehler, hinweise)
        check("11 Punkte im Register" in md, "STAND.md Zählung")
        # Planliste aus 01_inventar/punkteliste.csv hat Vorrang vor register/punkte.csv (register/* = reine Ausgabe)
        schreibe(ga / "01_inventar" / "punkteliste.csv",
                 "id,teil,th,produkt,titel,stufe,paket,fundstellen,umfang\n"
                 "D05-26311,D,05,26311,Musikschule,voll,D05,G1,x\n"
                 "D05-99999,D,05,99999,Neu geplant,kurz,D05,G9,y\n")
        ids2 = {z["id"]: z for z in register.baue(ga)[0]}
        check("D05-99999" in ids2 and "D05-25211" not in ids2, f"Planliste aus 01_inventar: {sorted(ids2)}")
        check(ids2["D05-99999"]["fundstellen"] == "G9" and ids2["D05-99999"]["status"] == "geplant", "Planspalten aus punkteliste")
    print("register.py Selbsttest:", "ok" if ok else "FEHLGESCHLAGEN")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
