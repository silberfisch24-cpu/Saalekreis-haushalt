#!/usr/bin/env python3
"""Regressionstest für pruefe_form.py: python3 -I gesamtanalyse/qa/test_pruefe_form.py"""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruefe_form as pf  # noqa: E402

T = Path(__file__).resolve().parent / "testfaelle"
fehlschlaege = []


def lauf(wurzel):
    korpus = pf.inhaltsdateien(wurzel)
    codes = pf.lade_massstab(T / "gut/0_massstab/MASSSTAB.md")
    bef = [pf.pruefe_datei(p, wurzel, pf.lade_begriffe(), codes, {}) for p in korpus]
    pf.querschnitt(bef, korpus)
    pf.verweise_anhang(bef, korpus)
    return {b.datei.name: b for b in bef}


def erwarte(bedingung, text):
    if not bedingung:
        fehlschlaege.append(text)


gut = lauf(T / "gut")
b = gut["99999_testfall.md"]
erwarte(not b.fehler, f"gut: unerwartete Fehler {b.fehler}")
erwarte(b.info["kernsaetze"] == 3, f"gut: Kernaussage-Sätze {b.info['kernsaetze']} statt 3")
erwarte(b.info["grafiken"] == 1, "gut: Grafik nicht erkannt")
erwarte(pf.lade_massstab(T / "gut/0_massstab/MASSSTAB.md") == {"GG1", "GG3", "K1"}, "Maßstab-Kürzel falsch gelesen")
erwarte(gut["MASSSTAB.md"].info.get("kapitel"), "Kapiteldokument nicht als solches erkannt")

s = lauf(T / "schlecht")["99998_Testfall_schlecht.md"]
texte = " | ".join(t for _, t in s.fehler)
for erwartet in ["th „99“ muss zweistellig in Anführungszeichen", "id „D99-99997“ passt nicht", "titel",
                 "rechtsbindung „Pflicht mit Ermessen“", "hebel_real_mio (0.5) größer",
                 "massstab leer", "Platzhalter", "Kernaussage hat 4 Sätze", "nicht als erster Abschnitt",
                 "offene Tabelle", "keine Grafik", "Datendatei fehlt",
                 "nicht nummeriert", "Belege", "Weitere Details", "Ablage"]:
    erwarte(erwartet in texte, f"schlecht: Fehler „{erwartet}“ nicht erkannt")
erwarte(any("Wertung ohne" in t for _, t in s.pruefen), "schlecht: Wertung ohne Kennzeichen nicht erkannt")
erwarte(not any("ampel" in t or "pruefstand" in t for _, t in s.fehler + s.pruefen),
        "C1: ampel/pruefstand werden ignoriert, aber gemeldet")

# Satzzählung mit Abkürzungen und Datumsangaben
for satz, n in [("Der Bedarf steigt um 1,2 Mio. EUR bis 2030 (HH 2027 S. 12). Das ist viel.", 2),
                ("Laut Bescheid vom 17.12.2026 gilt z. B. § 5 Abs. 1 Nr. 2.", 1),
                ("Erst Stufe 1. Dann folgt die 2. Stufe ab 2028.", 2)]:
    erwarte(pf.saetze(satz) == n, f"Satzzählung „{satz}“: {pf.saetze(satz)} statt {n}")

# Definitionstabelle in Teil 0 zulässig (DOKUPRAXIS §5), Kompositum mit Bindestrich kein Begriffsfehler
erwarte(not any("Tabelle" in t for _, t in gut["MASSSTAB.md"].fehler), "Definitionstabelle in Teil 0 beanstandet")
erwarte(not any("Best-Case" in t for _, t in gut["MASSSTAB.md"].fehler), "Kompositum Best-Case-Pfad beanstandet")

# DOKUPRAXIS §6: Kapitelanfang D, Hebel- und Ampelregel
k = gut["00_kapitelanfang.md"]
erwarte(not k.fehler and k.info.get("kapitel"), f"Kapitelanfang D falsch behandelt: {k.fehler}")
fall = T / "gut/D_einzelanalysen/TH99/99999_testfall.md"
roh = fall.read_text(encoding="utf-8")
with tempfile.TemporaryDirectory() as tmp2:
    import shutil  # noqa: E402
    ziel = Path(tmp2) / "w"
    shutil.copytree(T / "gut", ziel)
    f2 = ziel / "D_einzelanalysen/TH99/99999_testfall.md"
    f2.write_text(roh.replace("rechtsbindung: Pflicht mit Spielraum", "rechtsbindung: echte Pflicht")
                  .replace("ampel: gelb", "ampel: grün"), encoding="utf-8")
    b2 = pf.pruefe_datei(f2, ziel, [], {"GG1", "GG3", "K1"}, {})
    t2 = " | ".join(t for _, t in b2.fehler)
    erwarte("echte Pflicht: Hebel" in t2, "Hebelregel echte Pflicht nicht erkannt")

# DOKUPRAXIS §6 (#277): Kapitelanfänge A–C, E einheitlich
KA = "---\nid: C-00\nteil: C\ntitel: {t}\nstatus: Entwurf\n---\n\n## Kernaussage\n\nEin Satz.\n"
with tempfile.TemporaryDirectory() as tmp3:
    w = Path(tmp3)
    (w / "C_x").mkdir()
    schlecht_ka = w / "C_x/C-00_kapitelanfang.md"
    schlecht_ka.write_text(KA.format(t="Kapitelanfang Risiken"), encoding="utf-8")
    t3 = " | ".join(t for _, t in pf.pruefe_datei(schlecht_ka, w, [], set(), {}).fehler)
    erwarte("muss 00_kapitelanfang.md heißen" in t3 and "erwartet „Teil C – <Name>“" in t3,
            f"Kapitelanfang C: Name/Titel nicht erkannt: {t3}")
    gut_ka = w / "C_x/00_kapitelanfang.md"
    gut_ka.write_text(KA.format(t="Teil C – Risiken"), encoding="utf-8")
    b3 = pf.pruefe_datei(gut_ka, w, [], set(), {})
    erwarte(not b3.fehler and b3.info.get("kapitelanfang"), f"Kapitelanfang C beanstandet: {b3.fehler}")

# T20 17.12.: Grafiktitel nicht sichtbar im SVG, Farben nur aus werkzeuge/grafik.py
with tempfile.TemporaryDirectory() as tmp4:
    w = Path(tmp4)
    (w / "werkzeuge").mkdir()
    (w / "werkzeuge/grafik.py").write_text('TEXT = "#17211f"\nGUT = "#0072b2"\nSCHRIFT = "x"\nANDERS = "#123456"\n',
                                           encoding="utf-8")
    (w / "C_x/grafiken").mkdir(parents=True)
    svg = ('<svg><title id="t">Defizit wächst bis 2030 stark</title><rect fill="#0072b2"/>'
           '<text font-size="17" fill="{f}">{t}</text></svg>')
    doc = KA.format(t="Teil C – Risiken").replace(
        "Ein Satz.\n", "Ein Satz.\n\n![Defizit wächst bis 2030 stark](grafiken/C-00_1.svg)\nQuelle: Plan.\n")
    (w / "C_x/00_kapitelanfang.md").write_text(doc, encoding="utf-8")
    (w / "C_x/grafiken/C-00_1.svg").write_text(svg.format(f="#123456", t="Defizit wächst bis 2030 stark"),
                                               encoding="utf-8")
    t4 = " | ".join(t for _, t in pf.pruefe_datei(w / "C_x/00_kapitelanfang.md", w, [], set(), {}).fehler)
    erwarte("als sichtbarer Text im SVG" in t4 and "#123456" in t4, f"SVG-Regeln nicht erkannt: {t4}")
    (w / "C_x/grafiken/C-00_1.svg").write_text(svg.format(f="#17211f", t="2030").replace("17", "11", 1),
                                               encoding="utf-8")
    b4 = pf.pruefe_datei(w / "C_x/00_kapitelanfang.md", w, [], set(), {})
    erwarte(not any(nr == 4 for nr, _ in b4.fehler), f"korrektes SVG beanstandet: {b4.fehler}")

# Einleitungsteil 1–6 (#292): Ablage 0_einleitung/<n>_…/, id <n>-<nr>, Kapitelanfang <n>-00
with tempfile.TemporaryDirectory() as tmp5:
    w = Path(tmp5)
    d3 = w / "0_einleitung/3_leitlinien"
    d3.mkdir(parents=True)
    E = "---\nid: {i}\nteil: 3\ntitel: {t}\nstatus: Entwurf\n---\n\n## Kernaussage\n\nEin Satz.\n"
    (d3 / "00_kapitelanfang.md").write_text(E.format(i="3-00", t="Teil 3 – Leitlinien"), encoding="utf-8")
    (d3 / "3-01_ehrlich.md").write_text(E.format(i="3-01", t="Ehrlich planen"), encoding="utf-8")
    for f in ("00_kapitelanfang.md", "3-01_ehrlich.md"):
        b5 = pf.pruefe_datei(d3 / f, w, [], set(), {})
        erwarte(not b5.fehler, f"Einleitung {f} beanstandet: {b5.fehler}")
    falsch = w / "0_einleitung/3-02_lose.md"
    falsch.write_text(E.format(i="3-2", t="Lose"), encoding="utf-8")
    t5 = " | ".join(t for _, t in pf.pruefe_datei(falsch, w, [], set(), {}).fehler)
    erwarte("0_einleitung/3_<name>/" in t5 and "erwartet 3-<nr>" in t5, f"Einleitung Ablage/id nicht erkannt: {t5}")
    ueb = w / "0_einleitung/00_uebersicht.md"
    ueb.write_text("---\nid: 0-00\nteil: \"0\"\ntitel: Übersicht\nstatus: Entwurf\n---\n\n## Kernaussage\n\nEin Satz.\n",
                   encoding="utf-8")
    erwarte(not pf.pruefe_datei(ueb, w, [], set(), {}).fehler, "Übersicht 0_einleitung/00_uebersicht.md beanstandet")
    (d3 / "README.md").write_text("# Platzhalter\n", encoding="utf-8")
    erwarte(all(p.name != "README.md" for p in pf.inhaltsdateien(w)), "Platzhalter-README als Inhalt geprüft")

# DOKUPRAXIS §7 (#303): Quelle zur Abbildung als Fußnote direkt hinter dem Bild
gb = gut["99999_testfall.md"]
erwarte(not any("Grafik" in t and "§7" in t for _, t in gb.pruefen), f"Fußnote am Bild beanstandet: {gb.pruefen}")
with tempfile.TemporaryDirectory() as tmp6:
    w = Path(tmp6)
    (w / "C_x/grafiken").mkdir(parents=True)
    (w / "C_x/grafiken/C-00_1.svg").write_text("<svg><title>x</title></svg>", encoding="utf-8")
    alt_form = KA.format(t="Teil C – Risiken").replace(
        "Ein Satz.\n", "Ein Satz.\n\n![Defizit wächst bis 2030 stark](grafiken/C-00_1.svg)\nQuelle: Plan.\n")
    (w / "C_x/00_kapitelanfang.md").write_text(alt_form, encoding="utf-8")
    t6 = " | ".join(t for _, t in pf.pruefe_datei(w / "C_x/00_kapitelanfang.md", w, [], set(), {}).pruefen)
    erwarte("Zeile „Quelle: …“ unter der Grafik" in t6 and "keine Fußnotenmarke" in t6, f"§7 nicht erkannt: {t6}")

# DOKUPRAXIS §8 (#308): Anhang statt Ausnahme
with tempfile.TemporaryDirectory() as tmp7:
    w = Path(tmp7)
    (w / "anhang").mkdir()
    (w / "0_einleitung/3_leitlinien").mkdir(parents=True)
    AH = ("---\nid: {i}\nteil: AH\ntitel: {t}\nstatus: Entwurf\n{d}---\n\n# Anhang\n\n{e}\n\n## Recherche\n\n"
          + "Langer Text. " * 400 + "\n\n| a | b |\n|---|---|\n| 1 | 2 |\n")
    gut_ah = w / "anhang/AH-01_recherche.md"
    gut_ah.write_text(AH.format(i="AH-01", t="Anhang 1 – Recherche", d="dient: '3'\n",
                                e="Der Anhang belegt die Leitlinien. Er dient Teil 3."), encoding="utf-8")
    b7 = pf.pruefe_datei(gut_ah, w, [], set(), {})
    erwarte(not b7.fehler, f"korrekter Anhang beanstandet: {b7.fehler}")
    pf.verweise_anhang([b7], [gut_ah])
    erwarte(any("verweist darauf" in t for _, t in b7.pruefen), "fehlender Verweis auf Anhang nicht erkannt")
    haupt = w / "0_einleitung/3_leitlinien/3-01_x.md"
    haupt.write_text("Siehe AH-01.\n", encoding="utf-8")
    b7 = pf.pruefe_datei(gut_ah, w, [], set(), {})
    pf.verweise_anhang([b7], [gut_ah, haupt])
    erwarte(not any("verweist darauf" in t for _, t in b7.pruefen), "Verweis auf Anhang nicht gefunden")
    schlecht_ah = w / "anhang/ah_lose.md"
    schlecht_ah.write_text(AH.format(i="AH-2", t="Recherche", d="", e="Satz eins. Satz zwei. Satz drei. Satz vier."),
                           encoding="utf-8")
    t7 = " | ".join(t for _, t in pf.pruefe_datei(schlecht_ah, w, [], set(), {}).fehler)
    erwarte("erwartet AH-<Kapitel-ID>" in t7 and "Feld dient fehlt" in t7,
            f"Anhang-Fehler nicht erkannt: {t7}")

# DOKUPRAXIS A5/A6 (21.12.2026): Sonderkapitel, Teilseite, Kopfverweis auf genau einen Anhang
SK = ("---\nid: D99-SON\nteil: D\nseitentyp: sonderkapitel\ntitel: Sonder\nrechtsbindung: freiwillig\n"
      "status: Entwurf\nprodukte: {pr}\n{ah}---\n\n## Kernaussage\n\nEin Satz.\n")
with tempfile.TemporaryDirectory() as tmp8:
    w = Path(tmp8)
    (w / "D_einzelanalysen/TH99").mkdir(parents=True)
    (w / "anhang").mkdir()
    (w / "anhang/AH-07_x.md").write_text("---\nid: AH-07\nteil: AH\ntitel: Anhang 7 – X\nstatus: Entwurf\n"
                                         "dient: D99-SON\n---\n", encoding="utf-8")
    gut_sk = w / "D_einzelanalysen/TH99/D99-SON_sonder.md"
    gut_sk.write_text(SK.format(pr="[99991, 99992]", ah="anhang: AH-07\n"), encoding="utf-8")
    teil2 = w / "D_einzelanalysen/TH99/D99-SON_2.md"
    teil2.write_text("---\nid: D99-SON-2\nteil: D\ntitel: Befund\n---\n\nText.\n", encoding="utf-8")
    schlecht_sk = w / "D_einzelanalysen/TH99/D99-ZWEI_x.md"
    schlecht_sk.write_text(SK.format(pr="[123]", ah="anhang: [AH-07, AH-08]\n").replace("D99-SON", "D99-ZWEI"),
                           encoding="utf-8")
    ohne = w / "D_einzelanalysen/TH99/D99-OHNE_x.md"
    ohne.write_text(SK.format(pr="[99991, 99992]", ah="anhang: AH-09\n").replace("D99-SON", "D99-OHNE"),
                    encoding="utf-8")
    korpus = [gut_sk, teil2, schlecht_sk, ohne, w / "anhang/AH-07_x.md"]
    bef = {b.datei.name: b for b in (pf.pruefe_datei(x, w, [], set(), {}) for x in korpus)}
    pf.verweise_anhang(list(bef.values()), korpus)
    g8 = bef["D99-SON_sonder.md"]
    erwarte(not g8.fehler and not g8.pruefen and g8.info.get("art") == "Sonderkapitel",
            f"Sonderkapitel gut beanstandet: {g8.fehler} {g8.pruefen}")
    erwarte(not bef["D99-SON_2.md"].fehler, f"Teilseite beanstandet: {bef['D99-SON_2.md'].fehler}")
    t8 = " | ".join(t for _, t in bef["D99-ZWEI_x.md"].fehler + bef["D99-ZWEI_x.md"].pruefen)
    erwarte("produkte muss eine Liste" in t8 and "nennt 2 Anhänge" in t8, f"Sonderkapitel schlecht: {t8}")
    erwarte(any("AH-09 – Anhang nicht gefunden" in t for _, t in bef["D99-OHNE_x.md"].pruefen), "Anhangziel fehlt")
erwarte(any("kein Anhang" in t for _, t in k.pruefen), f"A6: Kapitelanfang ohne anhang nicht gemeldet: {k.pruefen}")
# Spiegelanhang AH-<Kapitel-ID> und Status „vorläufig abgeschlossen“ (T20, 21.12.)
with tempfile.TemporaryDirectory() as tmp9:
    w = Path(tmp9)
    (w / "D_einzelanalysen/TH98").mkdir(parents=True)
    (w / "anhang").mkdir()
    ka = w / "D_einzelanalysen/TH98/00_kapitelanfang.md"
    ka.write_text("---\nid: D98-00\nteil: D\ntitel: TH 98 – Test\nstatus: vorläufig abgeschlossen\n---\n\n"
                  "## Kernaussage\n\nEin Satz.\n", encoding="utf-8")
    ah = w / "anhang/AH-D98_test.md"
    ah.write_text("---\nid: AH-D98\nteil: AH\ntitel: Anhang D98 – Test\nstatus: vorläufig abgeschlossen\n"
                  "dient: D98-00\n---\n\nText.\n", encoding="utf-8")
    bef = [pf.pruefe_datei(x, w, [], set(), {}) for x in (ka, ah)]
    pf.verweise_anhang(bef, [ka, ah])
    alle = [t for b9 in bef for _, t in b9.fehler + b9.pruefen]
    erwarte(not any(("AH-" in t and "kein Hauptdokument" not in t) or "status" in t or "kein Anhang" in t for t in alle), f"AH-D98/Status beanstandet: {alle}")

# Regel 11: öffentliches Repo
import tempfile  # noqa: E402
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.md"
    f.write_text("Wie Erika Mustermann im Projektchat (cmsg_01Abc) sagte.\nNeutraler Satz.\n", encoding="utf-8")
    funde = pf.pruefe_oeffentlich([f], pf.lade_oeffentlich())
    stufen = [st for _, _, st, _, _ in funde]
    erwarte(stufen.count("FEHLER") == 1 and "PRÜFEN" in stufen, f"Regel 11 nicht erkannt: {funde}")
    erwarte(all(nr == 1 for _, nr, _, _, _ in funde), "Regel 11: neutrale Zeile beanstandet")
    erwarte(not any("Personenname" in h for _, _, _, h, _ in funde), "Name in Steuerungsdatei beanstandet")
    g = Path(tmp) / "0_massstab" / "y.md"
    g.parent.mkdir()
    g.write_text("Geschärft durch Erika Mustermann.\n", encoding="utf-8")
    erwarte([st for _, _, st, _, _ in pf.pruefe_oeffentlich([g], pf.lade_oeffentlich())] == ["FEHLER"],
            "Name in Inhaltsdokument nicht als FEHLER erkannt")

if fehlschlaege:
    print("FEHLGESCHLAGEN:\n- " + "\n- ".join(fehlschlaege))
    sys.exit(1)
print("Alle Prüfungen des Regressionstests bestanden.")
