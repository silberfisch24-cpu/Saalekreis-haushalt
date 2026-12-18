"""Selbsttest für grafik.py: gültiges SVG, Atlasfarben, Lücken ohne Null und ohne Interpolation.

Aufruf (Repo-Root): python3 -I gesamtanalyse/werkzeuge/test_grafik.py   → Exit-Code 1 bei Fehlschlag
"""
import pathlib, re, sys, tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

NS = "{http://www.w3.org/2000/svg}"


def main():
    ok = True

    def check(bed, msg):
        nonlocal ok
        if not bed:
            ok = False
            print("FEHLSCHLAG:", msg)

    check(g.de(1234.5) == "1.234,5" and g.de(-0.25, 2) == "−0,25" and g.de(None) == g.LUECKE, "Zahlformat")
    check(g.segmente([2020, 2021, 2022, 2023], {2020: 1, 2021: None, 2023: 3}) == [[(2020, 1)], [(2023, 3)]],
          "Segmente trennen an Lücken (None und fehlendes Jahr)")
    check(g.schritt_fuer(0, 9.3) == 2 and g.schritt_fuer(0, 1.16) == 0.25, "Rasterschritt")

    # Säulen mit Lücke: genau 2 Säulen, Lücke beschriftet, keine Säule der Höhe 0
    s = g.Svg("Zuschuss steigt", "Test")
    g.saeulen(s, [("2024", 1.2, "Ist"), ("2025", None, "Ist"), ("2026", -0.4, "Plan")])
    root = ET.fromstring(s.inhalt())
    rects = [r for r in root.iter(NS + "rect") if r.get("width") != "760"]
    check(len(rects) == 2, f"Säulen mit Lücke: {len(rects)} statt 2")
    check(any(t.text == g.LUECKE for t in root.iter(NS + "text")), "Lücke beschriftet")
    check(rects[0].get("fill") == g.GUT and rects[1].get("fill") == g.SCHLECHT_HELL, "Farben Ist günstig / Plan ungünstig")
    check(rects[1].get("stroke-dasharray") == "4 3", "Plan gestrichelt")

    # Linie mit Lücke: zwei Polylinien, keine überbrückt 2022
    s = g.Svg("Linie", "Test", titel_sichtbar=False)
    g.zeitreihe_ist_plan(s, {2020: (1.0, "Ist"), 2021: (1.1, "Ist"), 2022: (None, "Ist"), 2023: (1.3, "Ist"),
                             2024: (1.4, "Ist"), 2025: (1.5, "Plan"), 2026: (1.6, "Plan")},
                         list(range(2020, 2027)), beschriften=(2026,))
    root = ET.fromstring(s.inhalt())
    linien = root.findall(f"{NS}polyline")
    check(len(linien) == 3, f"Ist in 2 Teilen + Plan: {len(linien)} Linien")
    check(linien[-1].get("stroke") == g.IST and linien[-1].get("stroke-dasharray") == g.STRICH_PLAN, "Plan grau gestrichelt")
    check(len(linien[-1].get("points").split()) == 3, "Plan an letztes Ist angeschlossen (2024–2026)")
    check(not any(t.text == "Linie" and t.get("font-size") == "17" for t in root.iter(NS + "text")), "Titel unsichtbar")

    # Waagerechte Balken mit Teilen und Lücke
    s = g.Svg("Balken", "Test", b=640, h=200)
    g.balken_h(s, [dict(label="Musikschule", wert=1.16, farbe=g.RECHTSBINDUNG["freiwillig"],
                        teile=[(0.54, g.GUT), (0.15, g.GUT_ZUSATZ)]),
                   dict(label="Museum", wert=None)])
    root = ET.fromstring(s.inhalt())
    fills = [r.get("fill") for r in root.iter(NS + "rect")][1:]
    check(fills == ["#6b4c9a", g.GUT, g.GUT_ZUSATZ], f"Balkenteile {fills}")

    # Quelle nur im <desc>, nicht als sichtbarer Text (DOKUPRAXIS §7)
    s = g.Svg("Q", "Beschreibung.")
    s.quelle("Quelle: HH2027_T1 S. 511")
    root = ET.fromstring(s.inhalt())
    check("HH2027_T1 S. 511" in root.find(NS + "desc").text, "Quelle im desc")
    check(not any("HH2027" in (x.text or "") for x in root.iter(NS + "text")), "keine sichtbare Quellzeile")

    # Nur Atlasfarben im Ergebnis
    erlaubt = {g.TEXT, g.GEDAEMPFT, g.RASTER, g.IST, g.GUT, g.SCHLECHT, g.GUT_HELL, g.SCHLECHT_HELL, g.GUT_ZUSATZ,
               g.IST_HELL, g.WEISS, *g.RECHTSBINDUNG.values(), *g.AMPEL.values()}
    with tempfile.TemporaryDirectory() as t:
        s = g.Svg("Legende", "Test")
        g.legende(s, 20, 60, [("Ist", g.TEXT, "linie"), ("Plan", g.IST, "linie_plan"), ("Hebel", g.GUT, "flaeche_plan")])
        g.legende_ist_plan(s, 20, 90)
        g.speichere(t, "D05-26311", {"wert": 1}, s, "test")
        txt = (pathlib.Path(t) / "grafiken" / "D05-26311_1.svg").read_text(encoding="utf-8")
        check((pathlib.Path(t) / "daten" / "D05-26311.json").exists(), "speichere Namensregel")
        fremd = set(re.findall(r"#[0-9a-fA-F]{6}", txt)) - erlaubt
        check(not fremd, f"fremde Farben {fremd}")
    print("grafik.py Selbsttest:", "ok" if ok else "FEHLGESCHLAGEN")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
