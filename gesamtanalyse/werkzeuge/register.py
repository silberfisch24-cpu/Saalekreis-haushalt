"""Register der Gesamtanalyse erzeugen (T20.V).

Aufruf (Repo-Root):
  python3 -I gesamtanalyse/werkzeuge/register.py            schreibt register/punkte.csv, fragen.csv, STAND.md
  python3 -I gesamtanalyse/werkzeuge/register.py --pruefen  schreibt nichts; Exit-Code 1 bei Fehlern (für T20.Q/P)

Quellen:
  - Planliste register/punkte.csv (Erstbefüllung T20.I): Spalten id, teil, th, produkt, titel, stufe, paket, fundstellen.
    Diese Planspalten bleiben erhalten, solange es zum Punkt noch keinen Steckbrief gibt.
  - YAML-Köpfe aller Dokumente (*.md mit Kopf `---` … `---` und Feld `id`) unter gesamtanalyse/ (DOKUPRAXIS §5):
    Steckbrief = Teil D oder Kopffeld `rechtsbindung` → voller Kopf Pflicht;
    Kapiteldokument (Teil 0, A, B, C, E, F) → Mindestkopf id, teil, titel, status.
    Liegt ein Dokument vor, gelten seine Kopfwerte; Abweichungen zur Planliste werden gemeldet.
Kein Wert wird von Hand eingetragen; das Skript ist idempotent (gleiche Eingabe → gleiche Dateien).
"""
import collections, csv, io, pathlib, re, sys

try:
    import yaml
except ImportError:  # Notbehelf: einfache Köpfe "schluessel: wert" ohne PyYAML
    yaml = None

GA = pathlib.Path(__file__).resolve().parent.parent          # gesamtanalyse/
REG = GA / "register"

PLAN_SPALTEN = ["id", "teil", "th", "produkt", "titel", "stufe", "paket", "fundstellen"]
KOPF_SPALTEN = ["rechtsbindung", "zuschussbedarf_2027_mio", "hebel_real_mio", "hebel_best_mio", "hebel_ab",
                "ampel", "massstab", "status", "pruefstand", "quellenstand"]
SPALTEN = PLAN_SPALTEN + KOPF_SPALTEN + ["fragen", "datei"]
PFLICHT_STECKBRIEF = ["id", "teil", "titel", "rechtsbindung", "ampel", "status"]
PFLICHT_KAPITEL = ["id", "teil", "titel", "status"]
BILDER = {".svg", ".png", ".jpg", ".jpeg", ".webp"}

ERLAUBT = {
    "teil": ["0", "A", "B", "C", "D", "E", "F"],
    "rechtsbindung": ["echte Pflicht", "Pflicht mit Spielraum", "freiwillig"],
    "ampel": ["grün", "gelb", "rot"],
    "status": ["Entwurf", "QA", "P", "gemergt", "abgenommen"],
    "stufe": ["voll", "kurz", "Sammelzeile"],
    "quellenstand": ["original", "teilweise", "suchauszug"],
}
STATUS_OFFEN = "geplant"                   # nur im Register: Punkt geplant, Dokument fehlt noch
NICHT_DURCHSUCHEN = {"00_steuerung", "01_inventar", "register", "qa", "werkzeuge"}
TEILE_ORDNER = {"0": "0_massstab", "A": "A_datenlage", "B": "B_gesamtlage", "C": "C_risiken_szenarien",
                "D": "D_einzelanalysen", "E": "E_querschnitt", "F": "F_gesamtdokument"}


def lies_kopf(text):
    """YAML-Kopf eines Markdown-Dokuments als dict, sonst None."""
    m = re.match(r"---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return None
    roh = m.group(1)
    if yaml:
        k = yaml.safe_load(roh)
        return k if isinstance(k, dict) else None
    k = {}
    for z in roh.splitlines():
        z = re.sub(r"\s+#.*$", "", z).strip()
        if not z or z.startswith("#") or ":" not in z:
            continue
        s, w = (t.strip() for t in z.split(":", 1))
        if w.startswith("[") and w.endswith("]"):
            w = [t.strip().strip("\"'") for t in w[1:-1].split(",") if t.strip()]
        else:
            w = w.strip("\"'")
        k[s] = w
    return k


def als_text(w):
    if w is None:
        return ""
    if isinstance(w, bool):
        return "ja" if w else "nein"
    if isinstance(w, (list, tuple)):
        return "; ".join(als_text(x) for x in w)
    if isinstance(w, float):
        return f"{w:.2f}".rstrip("0").rstrip(".") if w == w else ""
    return str(w).strip()


def lies_fragen(text):
    """Nummerierte Fragen aus '## Fragen an die Verwaltung' bzw. Kurzform '- Frage: 1. …' (ohne Details-Teil)."""
    sichtbar = text.split("<details", 1)[0]
    fragen = []
    m = re.search(r"^##\s*Fragen an die Verwaltung\s*\n(.*?)(?=^##\s|\Z)", sichtbar, re.S | re.M)
    if m:
        for z in m.group(1).splitlines():
            f = re.match(r"\s*(\d+)[.)]\s+(.+)", z)
            if f and not f.group(2).startswith("<"):
                fragen.append((int(f.group(1)), f.group(2).strip()))
    for f in re.finditer(r"^\s*-\s*Frage:\s*(\d+)[.)]\s+(.+)$", sichtbar, re.M):
        if not f.group(2).startswith("<"):
            fragen.append((int(f.group(1)), f.group(2).strip()))
    return fragen


def finde_steckbriefe(ga):
    for p in sorted(ga.rglob("*.md")):
        rel = p.relative_to(ga)
        if rel.parts[0] in NICHT_DURCHSUCHEN or len(rel.parts) < 2:
            continue
        yield p, rel


def tote_verweise(ga):
    """Relative Links/Bilder in allen .md unter gesamtanalyse/, deren Ziel fehlt."""
    out = []
    for p in sorted(ga.rglob("*.md")):
        if "01_inventar" in p.relative_to(ga).parts:   # Inventar zitiert Pfade anderer Ordner nur als Text
            continue
        text = p.read_text(encoding="utf-8")
        ziele = re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text) + re.findall(r"src=\"([^\"]+)\"", text)
        for z in ziele:
            if re.match(r"[a-z]+:", z) or z.startswith("#"):
                continue
            pfad = z.split("#", 1)[0]
            if pfad and not (p.parent / pfad).exists():
                out.append(f"{p.relative_to(ga)}: Verweis `{z}` ins Leere")
    return out


def pruefe_namen(rel, k, fehler):
    """Namensregeln aus AUFTRAEGE.md (T20.V Punkt 3)."""
    teil = als_text(k.get("teil"))
    soll = TEILE_ORDNER.get(teil)
    if soll and rel.parts[0] != soll:
        fehler.append(f"{rel}: teil {teil} gehört nach `{soll}/`")
    if teil == "D":
        th, prod = als_text(k.get("th")).zfill(2), als_text(k.get("produkt"))
        if len(rel.parts) != 3 or rel.parts[1] != f"TH{th}":
            fehler.append(f"{rel}: Steckbrief TH {th} gehört nach `D_einzelanalysen/TH{th}/`")
        if not re.fullmatch(rf"{re.escape(prod)}_[a-z0-9_\-]+\.md", rel.name):
            fehler.append(f"{rel}: Dateiname soll `{prod}_<kurzname>.md` lauten (Kleinbuchstaben, ohne Umlaute)")


def ist_steckbrief(k):
    return als_text(k.get("teil")) == "D" or "rechtsbindung" in k


def fremde_in_grafiken(ga):
    """Nur Bilddateien in grafiken/; Hilfsskripte gehören nach werkzeuge/ (DOKUPRAXIS §5)."""
    return [f"{p.relative_to(ga)}: keine Bilddatei – Hilfsskripte gehören nach `werkzeuge/`"
            for p in sorted(ga.rglob("*")) if p.is_file() and p.parent.name == "grafiken"
            and p.suffix.lower() not in BILDER and p.name != ".gitkeep"]


def pruefe_anhaenge(p, rel, pid, fehler):
    """daten/<id>.json und grafiken/<id>_<n>.svg: Benennung und Existenz der referenzierten Dateien."""
    text = p.read_text(encoding="utf-8")
    for z in re.findall(r"(?:daten|grafiken)/[^\s)\"'`>]+", text):
        if "<" in z:
            continue
        if z.startswith("daten/") and z != f"daten/{pid}.json":
            fehler.append(f"{rel}: Datendatei `{z}` soll `daten/{pid}.json` heißen")
        if (z.startswith("grafiken/") and pathlib.PurePosixPath(z).suffix.lower() in BILDER
                and not re.fullmatch(rf"grafiken/{re.escape(pid)}_\d+\.svg", z)):
            fehler.append(f"{rel}: Grafik `{z}` soll `grafiken/{pid}_<n>.svg` heißen")
        if not (p.parent / z).exists():
            fehler.append(f"{rel}: `{z}` fehlt")


def baue(ga=GA):
    reg = ga / "register"
    fehler, hinweise = [], []

    plan = collections.OrderedDict()
    pc = reg / "punkte.csv"
    if pc.exists():
        for r in csv.DictReader(io.StringIO(pc.read_text(encoding="utf-8"))):
            if not (r.get("id") or "").strip():
                continue
            if not r.get("paket") and r.get("thread"):        # alte Spalte aus dem Grundgerüst
                r["paket"] = r["thread"]
            plan[r["id"].strip()] = {s: (r.get(s) or "").strip() for s in PLAN_SPALTEN}

    punkte, fragen, gesehen = collections.OrderedDict(), [], {}
    for p, rel in finde_steckbriefe(ga):
        text = p.read_text(encoding="utf-8")
        k = lies_kopf(text)
        if not k or "id" not in k:
            if rel.parts[0] == "D_einzelanalysen":
                hinweise.append(f"{rel}: kein Steckbrief-Kopf (nicht im Register)")
            continue
        pid = als_text(k["id"])
        if pid in gesehen:
            fehler.append(f"{rel}: id {pid} doppelt (auch {gesehen[pid]})")
            continue
        gesehen[pid] = rel
        for s in (PFLICHT_STECKBRIEF if ist_steckbrief(k) else PFLICHT_KAPITEL):
            if not als_text(k.get(s)):
                fehler.append(f"{rel}: Kopffeld `{s}` fehlt")
        for s, werte in ERLAUBT.items():
            w = als_text(k.get(s))
            if w and w not in werte:
                fehler.append(f"{rel}: {s} = „{w}“ nicht erlaubt ({' | '.join(werte)})")
        pruefe_namen(rel, k, fehler)
        pruefe_anhaenge(p, rel, pid, fehler)

        z = dict(plan.pop(pid, {}) or {s: "" for s in PLAN_SPALTEN})
        for s in ("teil", "th", "produkt", "titel", "stufe"):
            w = als_text(k.get(s))
            if s == "th" and w:
                w = w.zfill(2)
            if w and z.get(s) and z[s] != w:
                hinweise.append(f"{pid}: {s} Planliste „{z[s]}“ ≠ Steckbrief „{w}“ (Steckbrief gilt)")
            if w:
                z[s] = w
        z["id"] = pid
        for s in KOPF_SPALTEN:
            z[s] = als_text(k.get(s))
        fr = lies_fragen(text)
        nrn = [n for n, _ in fr]
        if nrn and nrn != list(range(1, len(nrn) + 1)):
            fehler.append(f"{rel}: Fragen nicht fortlaufend nummeriert ({nrn})")
        z["fragen"], z["datei"] = str(len(fr)), rel.as_posix()
        punkte[pid] = z
        fragen += [{"id": pid, "nr": n, "frage": f, "datei": rel.as_posix()} for n, f in fr]

    for pid, z in plan.items():                                # geplant, noch ohne Steckbrief
        z = dict(z, **{s: "" for s in KOPF_SPALTEN}, fragen="0", datei="")
        z["status"] = STATUS_OFFEN
        punkte[pid] = z

    def sortkey(pid):
        z = punkte[pid]
        return ("0ABCDEF".find(z["teil"]) if z["teil"] in "0ABCDEF" and z["teil"] else 9, z["th"], z["produkt"], pid)
    zeilen = [punkte[i] for i in sorted(punkte, key=sortkey)]
    fehler += fremde_in_grafiken(ga) + tote_verweise(ga)
    return zeilen, fragen, fehler, hinweise


def csv_text(spalten, zeilen):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=spalten, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(zeilen)
    return b.getvalue()


def zaehle(zeilen, feld, reihenfolge=None):
    c = collections.Counter(z[feld] or "–" for z in zeilen)
    keys = [k for k in (reihenfolge or []) if k in c] + sorted(k for k in c if k not in (reihenfolge or []))
    return " · ".join(f"{k}: {c[k]}" for k in keys) or "–"


def stand_md(zeilen, fragen, fehler, hinweise):
    mit = [z for z in zeilen if z["datei"]]
    th = [z for z in zeilen if z["teil"] == "D"]
    L = ["# Register Gesamtanalyse – Stand",
         "",
         "> Automatisch erzeugt mit `python3 -I gesamtanalyse/werkzeuge/register.py`. Nicht von Hand ändern.",
         "",
         f"**Kernaussage:** {len(zeilen)} Punkte im Register, davon {len(mit)} mit Dokument und "
         f"{len(zeilen) - len(mit)} noch ohne Dokument. {len(fragen)} Fragen an die Verwaltung gesammelt. "
         + (f"**{len(fehler)} Fehler** sind zu beheben (unten)." if fehler else "Keine Form- oder Ablagefehler."),
         "",
         "| Zählung | Verteilung |",
         "|---|---|",
         f"| Teil | {zaehle(zeilen, 'teil', ERLAUBT['teil'])} |",
         f"| Teilhaushalt (Teil D) | {zaehle(th, 'th')} |",
         f"| Status | {zaehle(zeilen, 'status', [STATUS_OFFEN] + ERLAUBT['status'])} |",
         f"| Ampel (mit Steckbrief) | {zaehle(mit, 'ampel', ERLAUBT['ampel'])} |",
         f"| Rechtsbindung (mit Steckbrief) | {zaehle(mit, 'rechtsbindung', ERLAUBT['rechtsbindung'])} |",
         f"| Stufe | {zaehle(zeilen, 'stufe', ERLAUBT['stufe'])} |",
         "",
         "Dateien: `punkte.csv` (alle Punkte) · `fragen.csv` (alle Fragen an die Verwaltung).",
         ""]
    if fehler:
        L += ["## Fehler (Ablage, Namen, Kopf, Verweise)", ""] + [f"- {f}" for f in fehler] + [""]
    if hinweise:
        L += ["## Hinweise", ""] + [f"- {h}" for h in hinweise] + [""]
    return "\n".join(L)


def main(argv):
    zeilen, fragen, fehler, hinweise = baue()
    ausgaben = {
        REG / "punkte.csv": csv_text(SPALTEN, zeilen),
        REG / "fragen.csv": csv_text(["id", "nr", "frage", "datei"], fragen),
        REG / "STAND.md": stand_md(zeilen, fragen, fehler, hinweise),
    }
    if "--pruefen" in argv:
        alt = [p.name for p, t in ausgaben.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        for f in fehler:
            print("FEHLER", f)
        for h in hinweise:
            print("Hinweis", h)
        if alt:
            print("Register nicht aktuell:", ", ".join(alt), "→ register.py ohne --pruefen ausführen")
        print(f"{len(zeilen)} Punkte, {len(fragen)} Fragen, {len(fehler)} Fehler")
        return 1 if fehler or alt else 0
    REG.mkdir(exist_ok=True)
    for p, t in ausgaben.items():
        p.write_text(t, encoding="utf-8")
    print(f"Register geschrieben: {len(zeilen)} Punkte, {len(fragen)} Fragen, {len(fehler)} Fehler, {len(hinweise)} Hinweise")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
