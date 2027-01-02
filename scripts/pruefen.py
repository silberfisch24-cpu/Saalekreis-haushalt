"""Ein Prüfbefehl für alles (QA M1). Ergebnis: grün (Exit 0) oder rot (Exit 1). Läuft lokal und als GitHub-Action.

Aufruf (Repo-Root):
  python3 -I scripts/pruefen.py                 Umfang nach geänderten Dateien gegenüber origin/main (Prüfklasse)
  python3 -I scripts/pruefen.py --alles         alle Stufen
  python3 -I scripts/pruefen.py --basis <ref>   anderer Vergleichsstand
  python3 -I scripts/pruefen.py --stichprobe    zusätzlich PDF-Stichprobe (tests/stichprobe.py, Seed = Datum); nur Nachtlauf

Stufen (immer): Plausibilität HH 2027 · Plausibilität Vorjahre gegen tests/bekannte_befunde.csv · Kernzahlen
Stufen (nach Änderung): Drift (alle Generatoren unter scripts/sperre.py neu, Ausgabe muss gleich bleiben) · Atlas-Konsistenz
Bekannte Befunde stehen in tests/bekannte_befunde.csv. Neue Befunde → rot. Abgelaufene Einträge (Spalte bis) → rot.
"""
import argparse, csv, datetime, hashlib, http.server, os, pathlib, re, shutil, socketserver, subprocess, sys, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
PY = [sys.executable, "-I"]
BEKANNT = ROOT / "tests" / "bekannte_befunde.csv"
VORJAHRE = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
# Reihenfolge: Grundlagen vor Auswertungen, die deren Ausgaben lesen
GENERATOREN = """
scripts/ueberleitung_produkte_2024.py
scripts/ueberleitung_produkte.py
analysen/aufgabenart/erzeuge_liste.py
analysen/aufgabenart/verteilung/erzeuge_grunddaten.py
analysen/aufgabenart/verteilung/erzeuge_verteilung.py
analysen/aufgabenart/verteilung/erzeuge_transfers.py
analysen/aufgabenart/freiwillig/erzeuge_steckbriefe.py
analysen/aufgabenart/freiwillig/erzeuge_normierung.py
analysen/aufgabenart/freiwillig/erzeuge_je_nutzer.py
analysen/aufgabenart/freiwillig/erzeuge_kultur_detail.py
analysen/aufgabenart/freiwillig/erzeuge_burg_befund.py
analysen/aufgabenart/freiwillig/erzeuge_gegencheck.py
analysen/aufgabenart/freiwillig/erzeuge_musikschulen.py
analysen/aufgabenart/freiwillig/erzeuge_gesamtuebersicht.py
analysen/abgleich_standorte/standorte.py
analysen/abgleich_transfers/abgleich.py
analysen/personal/auswertung_2027.py
analysen/personal/zeitreihe/quellen.py
analysen/personal/zeitreihe/teilstellenplaene.py
analysen/personal/zeitreihe/personalaufwand_2025.py
analysen/personal/zeitreihe/langfrist.py
analysen/personal/zeitreihe/befristete.py
analysen/personal/zeitreihe/ku_vermerke.py
analysen/personal/zeitreihe/auswertung_zeitreihe.py
analysen/personal/zeitreihe/grafiken.py
analysen/personalkosten/stellenplan/erfasse_stellenplan.py
analysen/jugendhilfe/zeitreihen.py
analysen/jugendhilfe/vorjahre.py
analysen/jugendhilfe/normierung.py
analysen/jugendhilfe/nachbarkreise.py
analysen/jugendhilfe/auswertung.py
analysen/leuna_kreisumlage/wirkungsmodell.py
analysen/leuna_kreisumlage/zeitreihe_kreisumlage.py
analysen/leuna_kreisumlage/kreisumlage_je_einwohner.py
analysen/konnexitaet/konnexitaet.py
analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py
analysen/hauptbefunde/erzeuge_hauptbefunde.py
analysen/hauptbefunde/erzeuge_a4_mittelabfluss.py
analysen/hauptbefunde/erzeuge_a5_treffsicherheit.py
analysen/gesamtbericht/erzeuge_bericht.py
analysen/langfristlinien/sammle_ketten.py
analysen/langfristlinien/erzeuge_t15.py
analysen/langfristlinien/pruefe_zitate.py
analysen/investitionen_tragbarkeit/erzeuge_t31c.py
analysen/szenarien/erzeuge_t19.py
analysen/szenarien/erzeuge_t19_saldo.py
analysen/szenarien/erzeuge_t19_leuna_t7.py
analysen/personalkosten/strategie_pfad.py
analysen/investitionen_tragbarkeit/erzeuge_t31.py
analysen/investitionen_tragbarkeit/erzeuge_t31b.py
analysen/personalkosten/modell.py
analysen/personalkosten/erweiterung.py
analysen/personalkosten/stellenentwicklung.py
analysen/personalkosten/bericht.py
analysen/kennzahlen/erzeuge_inventar.py
analysen/kennzahlen/erzeuge_produktrecherche.py
analysen/kennzahlen/erzeuge_bewertung.py
analysen/vergleichskreise/msh/erfassen.py
analysen/vergleichskreise/abi/erfassen.py
analysen/vergleichskreise/hal/erfassen.py
analysen/vergleichskreise/blk/erfassen.py
analysen/vergleichskreise/hrz/erfassen.py
analysen/vergleichskreise/slk/erfassen.py
analysen/vergleichskreise/wb/erfassen.py
analysen/vergleichskreise/baue_db.py
analysen/vergleichskreise/auswertung/auswerten.py
gesamtanalyse/werkzeuge/erzeuge_punkteliste.py
gesamtanalyse/werkzeuge/erzeuge_0-01_1.py
gesamtanalyse/werkzeuge/erzeuge_0-01_2.py
gesamtanalyse/werkzeuge/erzeuge_3-00_1.py
gesamtanalyse/werkzeuge/erzeuge_4-00_1.py
gesamtanalyse/werkzeuge/erzeuge_5-00_1.py
gesamtanalyse/werkzeuge/erzeuge_6.py
gesamtanalyse/werkzeuge/pruefe_ist2025_t19.py
gesamtanalyse/werkzeuge/erzeuge_ab.py
gesamtanalyse/werkzeuge/erzeuge_c.py
gesamtanalyse/werkzeuge/erzeuge_v.py
gesamtanalyse/werkzeuge/erzeuge_k.py
gesamtanalyse/werkzeuge/erzeuge_3-03.py
gesamtanalyse/werkzeuge/erzeuge_einleitung_raster.py
gesamtanalyse/werkzeuge/erzeuge_e_ertr_bet.py
gesamtanalyse/werkzeuge/erzeuge_einleitung_12.py
gesamtanalyse/werkzeuge/erzeuge_1-00_anlass.py
gesamtanalyse/werkzeuge/erzeuge_steckbrief_daten.py
gesamtanalyse/werkzeuge/erzeuge_d06_oepnv.py
gesamtanalyse/werkzeuge/erzeuge_d07_hze.py
gesamtanalyse/werkzeuge/erzeuge_d07_uej.py
gesamtanalyse/werkzeuge/erzeuge_d09_bau.py
gesamtanalyse/werkzeuge/erzeuge_d02_ordg.py
gesamtanalyse/werkzeuge/erzeuge_d07_kita.py
gesamtanalyse/werkzeuge/erzeuge_d_grundlage.py
gesamtanalyse/werkzeuge/erzeuge_d01_verw.py
gesamtanalyse/werkzeuge/erzeuge_d04_schulen.py
gesamtanalyse/werkzeuge/erzeuge_d06_soz.py
analysen/szenarien/erzeuge_t19_kassenkredit.py
analysen/szenarien/erzeuge_t19_abschluss.py
analysen/szenarien/erzeuge_t19_abschluss_d.py
analysen/szenarien/erzeuge_t19_zielpfad.py
analysen/risiken/erzeuge_t30.py
gesamtanalyse/werkzeuge/erzeuge_c_ris.py
analysen/kostendaempfung/erzeuge_t53.py
analysen/aufgabenkritik/erzeuge_t56.py
analysen/kosten_leistungsrechnung/erzeuge_t57.py
analysen/freiwillig_stufen/erzeuge_t54.py
analysen/burg_querfurt/erzeuge_t55.py
analysen/oepnv_schuelerbefoerderung/erzeuge_t35.py
""".split()
# Gesamtanalyse: Generatoren nur in werkzeuge/ (DOKUPRAXIS §5).
GA_WERKZEUGE = "gesamtanalyse/werkzeuge"
# Ausnahmen von P6: erzeugt PDF, nicht deterministisch, keine Drift-Prüfung (P/T20.Q zu #282)
DRUCKWERKZEUGE = {"gesamtanalyse/werkzeuge/erzeuge_pdf.py"}
# Register (T20.V): reine Ausgabe, erzeugt nach jedem Merge die Action „Register“ auf main (.github/workflows/register.yml).
# Keine Drift-Prüfung; das Gate prüft nur Form/Ablage (Stufe Gesamtanalyse, register.py --pruefen).
# register.py liest die committete 01_inventar/punkteliste.csv; deren Aktualität sichert nur die Drift-Prüfung von
# erzeuge_punkteliste.py – der Generator muss deshalb in GENERATOREN bleiben.
REGISTER = "gesamtanalyse/register/"
NUR_AUF_MAIN = {"gesamtanalyse/werkzeuge/register.py"}
# Welche Änderungen welche Stufe auslösen (Prüfklassen A/B: Daten, Parser, Auswertungen → Drift; C: Atlas)
DRIFT_PFADE = ("db/", "data/", "scripts/", "analysen/", "raw/", "tests/", "gesamtanalyse/")
ATLAS_PFADE = ("dashboard/", "db/", "data/", "scripts/export_suche.py", "analysen/", "tests/atlas_konsistenz.js")

ergebnis = []  # (stufe, ok, text)


def melde(stufe, ok, text):
    ergebnis.append((stufe, ok, text))
    print(f"{'OK ' if ok else '!! '}[{stufe}] {text}", flush=True)


def bekannte():
    if not BEKANNT.exists():
        return {}
    with open(BEKANNT, encoding="utf-8") as f:
        return {(r["bereich"], r["schluessel"]): r for r in csv.DictReader((z for z in f if not z.startswith("#")), delimiter=";")}


def abgleich_bekannt(bereich, gefunden):
    """gefunden: {schluessel: text}. Neue Befunde und abgelaufene Ausnahmen → rot; erledigte → Hinweis."""
    bk = {k[1]: r for k, r in bekannte().items() if k[0] == bereich}
    heute = datetime.date.today().isoformat()
    neu = [f"{k}: {t}" for k, t in gefunden.items() if k not in bk]
    # Zeilen mit falscher Spaltenzahl oder ungültiger Frist verschieben „bis“ unbemerkt → rot
    kaputt = [k for k, r in bk.items() if None in r or (r.get("bis") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["bis"]))]
    for k in kaputt:
        print(f"   !! Eintrag in {BEKANNT.name} fehlerhaft (Spaltenzahl oder Frist): {k}")
    abgelaufen = [k for k in gefunden if k in bk and bk[k].get("bis") and bk[k]["bis"] < heute]
    erledigt = [k for k in bk if k not in gefunden]
    for t in neu:
        print(f"   !! NEUER Befund: {t[:300]}")
    for k in abgelaufen:
        print(f"   !! bekannter Befund über Frist {bk[k]['bis']}: {k}")
    if erledigt:
        print(f"   Hinweis {bereich}: {len(erledigt)} bekannte Befunde treten nicht mehr auf – aus {BEKANNT.name} streichen: "
              + "; ".join(erledigt[:5]))
    melde(bereich, not neu and not abgelaufen and not kaputt,
          f"{len(gefunden)} Befunde, davon {len(gefunden) - len(neu)} bekannt und dokumentiert, {len(neu)} neu"
          + (f", {len(abgelaufen)} über Frist" if abgelaufen else "")
          + (f", {len(kaputt)} Einträge fehlerhaft" if kaputt else ""))


def plausi_2027():
    r = subprocess.run(PY + ["tests/test_plausibilitaet.py"], cwd=ROOT, capture_output=True, text=True)
    zeile = (r.stdout.strip().splitlines() or ["(keine Ausgabe)"])[-1]
    for z in r.stdout.splitlines():
        if z.startswith("!!"):
            print("   " + z[:300])
    melde("Plausibilität 2027", r.returncode == 0, zeile)


def plausi_vorjahre():
    import plausi_vorjahre as V
    gefunden = {}
    for j in VORJAHRE:
        if not (ROOT / "db" / f"haushalt_{j}.sqlite").exists():
            continue
        V.ergebnisse.clear()
        with open(os.devnull, "w") as nul:
            alt, sys.stdout = sys.stdout, nul
            try:
                V.main(j, str(ROOT / "data" / "ja" / "ja_eckwerte.csv"))
            finally:
                sys.stdout = alt
        for nr, mark, bezug, befund in V.ergebnisse:
            if mark.startswith("!!"):
                gefunden[f"{j} [{nr}] {bezug}"] = befund
    abgleich_bekannt("Plausibilität Vorjahre", gefunden)


def kernzahlen():
    import test_kernzahlen as K
    ok, fehler = K.pruefen()
    for f in fehler:
        print("   " + f[:300])
    melde("Kernzahlen", not fehler, f"{ok} Kernzahlen stimmen, {len(fehler)} Abweichungen")


def fingerabdruck():
    out = {}
    for d in ("analysen", "data", "gesamtanalyse"):
        for p in (ROOT / d).rglob("*"):
            rel = p.relative_to(ROOT).as_posix()
            if p.is_file() and "__pycache__" not in p.parts and not rel.startswith(REGISTER):
                out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def drift():
    vorher = fingerabdruck()
    fehler = []
    kandidaten = list((ROOT / "analysen").rglob("*.py")) + [p for p in (ROOT / GA_WERKZEUGE).glob("*.py")
                                                            if not p.name.startswith("test_")
                                                            and p.relative_to(ROOT).as_posix() not in DRUCKWERKZEUGE | NUR_AUF_MAIN]
    fremd = sorted(p.relative_to(ROOT).as_posix() for p in kandidaten
                   if "__main__" in p.read_text(encoding="utf-8") and p.relative_to(ROOT).as_posix() not in GENERATOREN)
    if fremd:
        melde("Generatoren", False, "nicht in scripts/pruefen.py (GENERATOREN) eingetragen: " + ", ".join(fremd))
    for g in GENERATOREN:
        t = datetime.datetime.now()
        r = subprocess.run(PY + ["scripts/sperre.py", g], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            fehler.append(g)
            print(f"   !! {g} bricht ab: " + " | ".join((r.stderr or r.stdout).strip().splitlines()[-3:])[:400])
        else:
            print(f"   ok {g} ({(datetime.datetime.now() - t).seconds} s)", flush=True)
    nachher = fingerabdruck()
    geaendert = sorted(k for k in set(vorher) | set(nachher) if vorher.get(k) != nachher.get(k))
    for k in geaendert[:40]:
        print("   geändert: " + k)
    melde("Generatoren", not fehler, f"{len(GENERATOREN)} Generatoren, {len(fehler)} mit Abbruch (u. a. Sperre ungeprüfter Tabellen)")
    melde("Drift", not geaendert, f"{len(geaendert)} Ausgabedateien weichen vom eingecheckten Stand ab"
          + (" – Generatoren laufen lassen und Ausgaben mitcommitten" if geaendert else ""))


def gesamtanalyse():
    """Gesamtanalyse (T20.Q): Selbsttests, Register Form/Ablage (nicht Aktualität), Regel 11 öffentliches Repo. Formprüfung nur als Hinweis."""
    schritte = [("Selbsttest Register", [GA_WERKZEUGE + "/test_register.py"]),
                ("Selbsttest Grafik", [GA_WERKZEUGE + "/test_grafik.py"]),
                ("Selbsttest Formprüfung", ["gesamtanalyse/qa/test_pruefe_form.py"]),
                ("Register Form/Ablage", [GA_WERKZEUGE + "/register.py", "--pruefen"]),
                ("Regel 11 öffentlich", ["gesamtanalyse/qa/pruefe_form.py", "--oeffentlich"])]
    for name, cmd in schritte:
        if not (ROOT / cmd[0]).exists():
            continue
        r = subprocess.run(PY + cmd, cwd=ROOT, capture_output=True, text=True)
        zeilen = (r.stdout + r.stderr).splitlines()
        # Meldung: FEHLER-/„nicht“-Zeilen, sonst die letzten Zeilen (z. B. Traceback bei fehlendem Modul)
        text = " | ".join(l for l in zeilen if "FEHLER" in l or "nicht" in l) or " | ".join(zeilen[-3:])
        melde("Gesamtanalyse", r.returncode == 0, f"{name}: " + ("ok" if r.returncode == 0 else text[:400]))
    if (ROOT / "gesamtanalyse/qa/pruefe_form.py").exists():
        r = subprocess.run(PY + ["gesamtanalyse/qa/pruefe_form.py"], cwd=ROOT, capture_output=True, text=True)
        print(f"   Formprüfung (nur Hinweis, Entscheidung T20.Q): {r.stdout.count('FEHLER')} Fehler, "
              f"{r.stdout.count('PRÜFEN')} Prüfhinweise")


def atlas():
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(PY + ["scripts/sperre.py", "scripts/export_suche.py", tmp], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            melde("Atlas", False, "Export bricht ab: " + r.stderr.strip()[-300:])
            return
        handler = lambda *a, **kw: http.server.SimpleHTTPRequestHandler(*a, directory=tmp, **kw)
        http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
        with socketserver.TCPServer(("127.0.0.1", 0), handler) as srv:
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            env = dict(os.environ, ATLAS_URL=f"http://127.0.0.1:{srv.server_address[1]}/index.html")
            if not env.get("NODE_PATH"):
                env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
            r = subprocess.run(["node", str(ROOT / "tests" / "atlas_konsistenz.js")], cwd=tmp, env=env, capture_output=True, text=True)
            srv.shutdown()
    if r.returncode or "Befunde:" not in r.stdout:
        melde("Atlas", False, "Konsistenztest bricht ab: " + (r.stderr or r.stdout).strip()[-400:])
        return
    for z in r.stdout.splitlines():
        if z.startswith("Diagnose"):
            print("   " + z[:600])
    teil = r.stdout.split("Befunde:", 1)[1].splitlines()[1:]
    gefunden = {re.sub(r"\d+", "#", z.strip()): z.strip() for z in teil if z.strip()}
    abgleich_bekannt("Atlas", gefunden)


def stichprobe():
    seed = datetime.date.today().strftime("%Y%m%d")
    r = subprocess.run(PY + ["tests/stichprobe.py", "100", seed], cwd=ROOT, capture_output=True, text=True)
    zeilen = (r.stdout or r.stderr).strip().splitlines()
    for z in zeilen[-6:]:
        print("   " + z)
    melde("PDF-Stichprobe", r.returncode == 0, f"Seed {seed}: " + (zeilen[-1] if zeilen else "keine Ausgabe"))


def geaendert(basis):
    r = subprocess.run(["git", "diff", "--name-only", basis], cwd=ROOT, capture_output=True, text=True)
    u = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(f"   Vergleichsstand {basis} nicht gefunden – alle Stufen")
        return None
    return [z for z in (r.stdout + u.stdout).splitlines() if z]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alles", action="store_true")
    ap.add_argument("--basis", default="origin/main")
    ap.add_argument("--stichprobe", action="store_true")
    a = ap.parse_args()
    dateien = None if a.alles else geaendert(a.basis)
    trifft = lambda pfade: dateien is None or any(d.startswith(pfade) for d in dateien)
    if dateien is not None:
        print(f"{len(dateien)} geänderte Dateien gegenüber {a.basis}")
    plausi_2027()
    plausi_vorjahre()
    kernzahlen()
    if trifft(DRIFT_PFADE):
        drift()
    else:
        print("-- Drift übersprungen (keine Änderung an Daten, Skripten oder Auswertungen)")
    if trifft(("gesamtanalyse/",)):
        gesamtanalyse()
    else:
        print("-- Gesamtanalyse übersprungen (keine Änderung unter gesamtanalyse/)")
    if trifft(ATLAS_PFADE):
        if shutil.which("node"):
            atlas()
        else:
            melde("Atlas", False, "node fehlt – Konsistenztest nicht ausgeführt")
    else:
        print("-- Atlas übersprungen (keine Änderung an Atlas oder Daten)")
    if a.stichprobe:
        stichprobe()
    rot = [e for e in ergebnis if not e[1]]
    print(f"\n{'GRÜN' if not rot else 'ROT'}: {len(ergebnis) - len(rot)} Stufen ok, {len(rot)} rot")
    sys.exit(1 if rot else 0)


if __name__ == "__main__":
    main()
