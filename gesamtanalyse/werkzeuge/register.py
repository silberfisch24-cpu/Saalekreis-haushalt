"""Register der Gesamtanalyse erzeugen (T20.V).

Aufruf (Repo-Root):
  python3 -I gesamtanalyse/werkzeuge/register.py            schreibt register/punkte.csv, fragen.csv, STAND.md
  python3 -I gesamtanalyse/werkzeuge/register.py --pruefen  schreibt nichts; Exit-Code 1 bei Form-/Ablagefehlern (Gate)
  python3 -I gesamtanalyse/werkzeuge/register.py --streng   wie --pruefen, zusätzlich Exit 1, wenn register/* veraltet ist

Quellen:
  - Planliste 01_inventar/punkteliste.csv (T20.I, erzeuge_punkteliste.py): Spalten id, teil, th, produkt, titel, stufe,
    paket, fundstellen. Fehlt sie, dient register/punkte.csv als Planliste (Rückfall, Selbsttest).
    register/* ist reine Ausgabe: auf main erzeugt es die Action „Register“ (.github/workflows/register.yml) nach jedem
    Merge; Inhalts-PRs committen register/* nicht mit.
  - YAML-Köpfe aller Dokumente (*.md mit Kopf `---` … `---` und Feld `id`) unter gesamtanalyse/ (DOKUPRAXIS §5):
    Steckbrief = Teil D oder Kopffeld `rechtsbindung` → voller Kopf Pflicht;
    Kapiteldokument (Teil 0, A, B, C, V, E, F) → Mindestkopf id, teil, titel, status.
    Kapitelanfang (`00_kapitelanfang.md`, id A-00, B-00, C-00 bzw. Dxx-00 in THxx/) → Mindestkopf, wird nicht
    als Diskussionspunkt gezählt, sondern in STAND.md gesondert geführt (DOKUPRAXIS §6, T20).
    Die Sammelzeile Dxx-REST steht im Kapitelanfang (Daten daten/Dxx-REST.json) und gilt als belegt, sobald beides vorliegt.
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

PLANLISTE = "01_inventar/punkteliste.csv"                     # Planliste (T20.I, erzeuge_punkteliste.py)
PLAN_SPALTEN = ["id", "teil", "th", "produkt", "titel", "stufe", "paket", "fundstellen"]
# ampel und pruefstand entfallen (DOKUPRAXIS C1, 21.12.2026): nirgends Pflicht, werden ignoriert
KOPF_SPALTEN = ["rechtsbindung", "zuschussbedarf_2027_mio", "hebel_real_mio", "hebel_best_mio", "hebel_ab", "hebel_voll",
                "massstab", "status", "quellenstand"]
SPALTEN = PLAN_SPALTEN + KOPF_SPALTEN + ["fragen", "datei"]
PFLICHT_STECKBRIEF = ["id", "teil", "titel", "rechtsbindung", "status"]
PFLICHT_SONDERKAPITEL = PFLICHT_STECKBRIEF + ["produkte"]
PFLICHT_TEILSEITE = ["id", "teil", "titel"]                   # Status und Rechtsbindung führt das Sonderkapitel   # DOKUPRAXIS A5: Bereich über mehrere Produkte
SONDERKAPITEL_ID = re.compile(r"D(\d\d)-([A-Z][A-Z0-9]*)")     # z. B. D07-HZE
ANHANG_ID = re.compile(r"AH-(?:\d\d|[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)?)")   # auch AH-D07-KITA; DOKUPRAXIS D: AH-<Kapitel-ID>, alt AH-01…03
TEILSEITE_ID = re.compile(r"(D\d\d-[A-Z][A-Z0-9]*)-(\d+)")     # weitere Seite eines Sonderkapitels, z. B. D07-HZE-2
PFLICHT_KAPITEL = ["id", "teil", "titel", "status"]
PFLICHT_ANHANG = PFLICHT_KAPITEL + ["dient"]        # DOKUPRAXIS §8
BILDER = {".svg", ".png", ".jpg", ".jpeg", ".webp"}

ERLAUBT = {
    "teil": ["1", "2", "3", "4", "5", "6", "0", "A", "B", "C", "V", "K", "D", "E", "F", "AH"],
    "rechtsbindung": ["echte Pflicht", "Pflicht mit Spielraum", "freiwillig"],
    "status": ["Entwurf", "QA", "P", "vorläufig abgeschlossen", "gemergt", "abgenommen"],
    "stufe": ["voll", "kurz", "Sammelzeile", "Sonderkapitel"],
    "quellenstand": ["original", "teilweise", "suchauszug"],
}
STATUS_OFFEN = "geplant"                   # nur im Register: Punkt geplant, Dokument fehlt noch
NICHT_DURCHSUCHEN = {"00_steuerung", "01_inventar", "register", "qa", "werkzeuge"}
ARCHIV = "archiv"                          # Ordner archiv/ in jedem Teil: Altstand, wird nirgends geprüft oder gezählt (T20 23.12.2026)
KAPITELANFANG = "00_kapitelanfang.md"
UEBERSICHT = ("0_einleitung/00_uebersicht.md", "0-00")   # Wegweiser vor Teil 1 (T20, 18.12.): wie ein Kapitelanfang, kein Punkt
HORIZONT = 2032                            # Zielhorizont der Konsolidierung
EINLEITUNG = {"1": "1_problemstellung", "2": "2_zielsetzung", "3": "3_handlungsrahmen", "4": "4_leitlinien",
              "5": "5_grundprinzipien", "6": "6_grundannahmen"}         # Einleitungsteil 1–6 (Christian 17.12.; 3/4 getauscht 18.12.)
REIHENFOLGE = "1234560ABCVKDEF"                      # V = Vermögen, Investitionen, Förderung (Christian 20.12.2026); K = Klinikum (Christian 22.12.2026)
TEILE_ORDNER = {**{n: f"0_einleitung/{o}" for n, o in EINLEITUNG.items()}, "0": "0_massstab", "AH": "anhang", "A": "A_datenlage", "B": "B_gesamtlage", "C": "C_risiken_szenarien", "V": "V_vermoegen", "K": "K_klinikum",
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
        if rel.parts[0] in NICHT_DURCHSUCHEN or len(rel.parts) < 2 or ARCHIV in rel.parts:
            continue
        yield p, rel


def tote_verweise(ga):
    """Relative Links/Bilder in allen .md unter gesamtanalyse/, deren Ziel fehlt."""
    out = []
    for p in sorted(ga.rglob("*.md")):
        if "01_inventar" in p.relative_to(ga).parts or ARCHIV in p.relative_to(ga).parts:   # Inventar zitiert Pfade nur als Text; Archiv ungeprüft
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
    if rel.as_posix() == UEBERSICHT[0]:
        if als_text(k.get("id")) != UEBERSICHT[1] or teil != "0":
            fehler.append(f"{rel}: Übersicht der Einleitung braucht id `{UEBERSICHT[1]}` und teil `0`")
        return
    soll = TEILE_ORDNER.get(teil)
    if soll and not rel.as_posix().startswith(soll + "/"):
        fehler.append(f"{rel}: teil {teil} gehört nach `{soll}/`")
    if ist_kapitelanfang(rel):
        if teil == "D" and (len(rel.parts) != 3 or not rel.parts[1].startswith("TH")):
            fehler.append(f"{rel}: Kapitelanfang gehört nach `D_einzelanalysen/THxx/`")
        elif teil != "D" and soll and len(rel.parts) != len(soll.split("/")) + 1:
            fehler.append(f"{rel}: Kapitelanfang gehört direkt in den Ordner des Teils")
        elif als_text(k.get("id")) != kapitel_id(rel, teil):
            fehler.append(f"{rel}: id des Kapitelanfangs soll `{kapitel_id(rel, teil)}` sein")
    elif re.fullmatch(r"(?:[0-6A-F]|D\d\d)-00", als_text(k.get("id"))):
        fehler.append(f"{rel}: id {als_text(k.get('id'))} ist ein Kapitelanfang – Datei muss `{KAPITELANFANG}` heißen")
    elif ist_sonderkapitel(k) or ist_teilseite(k):
        m = (SONDERKAPITEL_ID if ist_sonderkapitel(k) else TEILSEITE_ID).fullmatch(als_text(k.get("id")))
        if teil != "D" or not m:
            fehler.append(f"{rel}: Sonderkapitel braucht teil D und id `Dxx-<KÜRZEL>` (Teilseite `Dxx-<KÜRZEL>-<n>`)")
        elif len(rel.parts) != 3 or rel.parts[1] != f"TH{m.group(0)[1:3]}":
            fehler.append(f"{rel}: Sonderkapitel gehört nach `D_einzelanalysen/TH{m.group(0)[1:3]}/`")
        if ist_sonderkapitel(k):
            pr = k.get("produkte")
            pr = pr if isinstance(pr, list) else [pr] if pr else []
            falsch = [str(x) for x in pr if not re.fullmatch(r"\d{5}", str(x).strip())]
            if falsch:
                fehler.append(f"{rel}: produkte – keine fünfstellige Produktnummer: {', '.join(falsch)}")
    elif teil == "D":
        th, prod = als_text(k.get("th")).zfill(2), als_text(k.get("produkt"))
        if len(rel.parts) != 3 or rel.parts[1] != f"TH{th}":
            fehler.append(f"{rel}: Steckbrief TH {th} gehört nach `D_einzelanalysen/TH{th}/`")
        if not re.fullmatch(rf"{re.escape(prod)}_[a-z0-9_\-]+\.md", rel.name):
            fehler.append(f"{rel}: Dateiname soll `{prod}_<kurzname>.md` lauten (Kleinbuchstaben, ohne Umlaute)")


def ist_anhang(k):
    return als_text(k.get("teil")) == "AH"


def ist_kapitelanfang(rel):
    return rel.name == KAPITELANFANG or rel.as_posix() == UEBERSICHT[0]


def kapitel_id(rel, teil):
    return f"D{rel.parts[1][2:]}-00" if teil == "D" and len(rel.parts) == 3 else f"{teil}-00"


def ist_sonderkapitel(k):
    return als_text(k.get("seitentyp")).lower() == "sonderkapitel"


def ist_teilseite(k):
    return not ist_sonderkapitel(k) and bool(TEILSEITE_ID.fullmatch(als_text(k.get("id"))))


def ist_steckbrief(k, rel):
    if ist_kapitelanfang(rel) or ist_sonderkapitel(k) or ist_teilseite(k):
        return False
    return als_text(k.get("teil")) == "D" or "rechtsbindung" in k


def pruefe_hebeljahre(rel, k, fehler):
    ab, voll = als_text(k.get("hebel_ab")), als_text(k.get("hebel_voll"))
    for s, w in (("hebel_ab", ab), ("hebel_voll", voll)):
        if w and not re.fullmatch(r"20\d\d", w):
            fehler.append(f"{rel}: {s} = „{w}“ ist kein Jahr")
    if re.fullmatch(r"20\d\d", voll):
        untergrenze = int(ab) if re.fullmatch(r"20\d\d", ab) else 0
        if not untergrenze <= int(voll) <= HORIZONT:
            fehler.append(f"{rel}: hebel_voll {voll} muss zwischen hebel_ab und {HORIZONT} liegen")


def pruefe_th_ordner(ga):
    """Im Ordner THxx nur .md; Daten nach daten/ (Name beginnt mit Dxx-), Bilder nach grafiken/."""
    out = []
    for th in sorted((ga / "D_einzelanalysen").glob("TH*")):
        dxx = "D" + th.name[2:]
        for p in sorted(th.iterdir()):
            if p.is_file() and p.suffix != ".md" and p.name != ".gitkeep":
                out.append(f"{p.relative_to(ga)}: gehört nach `daten/` (Name `{dxx}-…`) bzw. `werkzeuge/`, nicht lose in {th.name}/")
        if (th / "daten").is_dir():
            for p in sorted((th / "daten").iterdir()):
                if p.is_file() and p.name != ".gitkeep" and not p.name.startswith(dxx + "-"):
                    out.append(f"{p.relative_to(ga)}: Datendatei soll mit `{dxx}-` beginnen")
    return out


def fremde_in_grafiken(ga):
    """Nur Bilddateien in grafiken/; Hilfsskripte gehören nach werkzeuge/ (DOKUPRAXIS §5)."""
    return [f"{p.relative_to(ga)}: keine Bilddatei – Hilfsskripte gehören nach `werkzeuge/`"
            for p in sorted(ga.rglob("*")) if p.is_file() and p.parent.name == "grafiken" and ARCHIV not in p.relative_to(ga).parts
            and p.suffix.lower() not in BILDER and p.name != ".gitkeep"]


def pruefe_anhaenge(p, rel, pid, fehler, basis=None):
    """daten/<id>.json und grafiken/<id>_<n>.svg: Benennung und Existenz der referenzierten Dateien.
    Kapitelanfang Dxx-00 darf zusätzlich daten/Dxx-REST.json, daten/Dxx-kapitel.json, grafiken/Dxx-kapitel_<n>.svg nutzen."""
    text = p.read_text(encoding="utf-8")
    namen = [pid] + ([basis] if basis else [])                 # Teilseite: Dateien des Sonderkapitels
    if ist_kapitelanfang(rel) and pid.endswith("-00"):
        namen += [pid[:-3] + "-REST", pid[:-3] + "-kapitel"]
    muster = "|".join(re.escape(n) for n in namen)
    for voll, z in re.findall(r"((?:\.\./|[\w.\-]+/)*?((?:daten|grafiken)/[^\s)\"'`>]+))", text):
        if "<" in z or "*" in z:
            continue
        if z.startswith("daten/") and not re.fullmatch(rf"daten/(?:{muster})\.json", z):
            fehler.append(f"{rel}: Datendatei `{z}` soll `daten/{pid}.json` heißen")
        if (z.startswith("grafiken/") and pathlib.PurePosixPath(z).suffix.lower() in BILDER
                and not re.fullmatch(rf"grafiken/(?:{muster})_\d+\.svg", z)):
            fehler.append(f"{rel}: Grafik `{z}` soll `grafiken/{pid}_<n>.svg` heißen")
        if not (p.parent / voll).exists():
            fehler.append(f"{rel}: `{voll}` fehlt")


def baue(ga=GA):
    reg = ga / "register"
    fehler, hinweise = [], []

    plan = collections.OrderedDict()
    pc = ga / PLANLISTE
    if not pc.exists():                                        # Rückfall: altes Register als Planliste
        pc = reg / "punkte.csv"
    if pc.exists():
        for r in csv.DictReader(io.StringIO(pc.read_text(encoding="utf-8"))):
            if not (r.get("id") or "").strip():
                continue
            if not r.get("paket") and r.get("thread"):        # alte Spalte aus dem Grundgerüst
                r["paket"] = r["thread"]
            plan[r["id"].strip()] = {s: (r.get(s) or "").strip() for s in PLAN_SPALTEN}

    punkte, kapitel, fragen, gesehen = collections.OrderedDict(), {}, [], {}
    sonder, teilseiten, verweise = {}, [], {}
    for p, rel in finde_steckbriefe(ga):
        text = p.read_text(encoding="utf-8")
        k = lies_kopf(text)
        if not k or "id" not in k:
            if rel.parts[0] == "D_einzelanalysen":
                hinweise.append(f"{rel}: kein Kopf (nicht im Register; Kapitelanfang und Steckbrief brauchen einen)")
            continue
        pid = als_text(k["id"])
        if pid in gesehen:
            fehler.append(f"{rel}: id {pid} doppelt (auch {gesehen[pid]})")
            continue
        gesehen[pid] = rel
        if ist_anhang(k):
            if not ANHANG_ID.fullmatch(pid):
                fehler.append(f"{rel}: id eines Anhangs soll `AH-<Kapitel-ID>` lauten (z. B. AH-D05; bisherige AH-01 bis AH-03)")
            if len(rel.parts) != 2:
                fehler.append(f"{rel}: Anhang gehört direkt nach `anhang/`")
        pflicht = (PFLICHT_ANHANG if ist_anhang(k) else PFLICHT_SONDERKAPITEL if ist_sonderkapitel(k)
                   else PFLICHT_TEILSEITE if ist_teilseite(k)
                   else PFLICHT_STECKBRIEF if ist_steckbrief(k, rel) else PFLICHT_KAPITEL)
        for s in pflicht:
            if not als_text(k.get(s)):
                fehler.append(f"{rel}: Kopffeld `{s}` fehlt")
        for s, werte in ERLAUBT.items():
            w = als_text(k.get(s))
            if w and w not in werte:
                fehler.append(f"{rel}: {s} = „{w}“ nicht erlaubt ({' | '.join(werte)})")
        pruefe_namen(rel, k, fehler)
        pruefe_hebeljahre(rel, k, fehler)
        teilseite = TEILSEITE_ID.fullmatch(pid) if ist_teilseite(k) else None
        # Teilseite nutzt Daten/Grafiken des Sonderkapitels, ein Anhang die des Kapitels, dem er dient
        basis = teilseite.group(1) if teilseite else als_text(k.get("dient")) if ist_anhang(k) else None
        pruefe_anhaenge(p, rel, pid, fehler, basis)
        if als_text(k.get("anhang")):
            verweise[pid] = (rel, k.get("anhang"))

        z = dict(plan.pop(pid, {}) or {s: "" for s in PLAN_SPALTEN})
        for s in ("teil", "th", "produkt", "titel", "stufe"):
            w = als_text(k.get(s))
            if s == "th" and w:
                w = w.zfill(2)
            if w and z.get(s) and z[s] != w and s != "titel":     # Kurztitel im Dokument sind gewollt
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
        if ist_sonderkapitel(k):                              # ein Punkt über mehrere Produkte (DOKUPRAXIS A5)
            m = SONDERKAPITEL_ID.fullmatch(pid)
            z["teil"], z["th"] = "D", (m.group(1) if m else z["th"])
            z["produkt"] = als_text(k.get("produkte"))
            z["stufe"] = z["stufe"] or "Sonderkapitel"
            sonder[pid] = z
        if teilseite:                                          # Seite eines Sonderkapitels: kein eigener Punkt
            teilseiten.append((pid, teilseite.group(1), rel, len(fr)))
            fragen += [{"id": teilseite.group(1), "nr": n, "frage": f, "datei": rel.as_posix()} for n, f in fr]
            continue
        if ist_kapitelanfang(rel) or ist_anhang(k):        # keine Diskussionspunkte (DOKUPRAXIS §6, §8)
            z["dient"] = als_text(k.get("dient"))
            kapitel[pid] = z
        else:
            punkte[pid] = z
        fragen += [{"id": pid, "nr": n, "frage": f, "datei": rel.as_posix()} for n, f in fr]

    for pid, basis, rel, n in teilseiten:
        if basis not in sonder:
            fehler.append(f"{rel}: Teilseite {pid} – Sonderkapitel {basis} (Kopf seitentyp: sonderkapitel) fehlt")
        else:
            sonder[basis]["fragen"] = str(int(sonder[basis]["fragen"]) + n)
    abgedeckt = {(z["th"], pr.strip()): sid for sid, z in sonder.items() for pr in z["produkt"].split(";") if pr.strip()}
    ah_ids = {i for i in kapitel if i.startswith("AH-")}
    for pid, (rel, ziel) in verweise.items():              # DOKUPRAXIS A6: Verweis auf den eigenen Anhang
        for a in (ziel if isinstance(ziel, list) else [ziel]):
            if als_text(a) not in ah_ids:
                hinweise.append(f"{rel}: anhang {als_text(a)} – Anhang nicht gefunden (anhang/{als_text(a)}_….md)")

    for pid, z in plan.items():                                # geplant, noch ohne eigenes Dokument
        z = dict(z, **{s: "" for s in KOPF_SPALTEN}, fragen="0", datei="")
        z["status"] = STATUS_OFFEN
        sid = abgedeckt.get((z["th"].zfill(2) if z["th"] else "", z["produkt"]))
        if sid:                                                # Produkt wird im Sonderkapitel behandelt
            z["status"], z["datei"] = f"im Sonderkapitel {sid}", sonder[sid]["datei"]
        rest = re.fullmatch(r"D(\d\d)-REST", pid)
        if rest:                                               # Sammelzeile im Kapitelanfang (DOKUPRAXIS §6)
            ka = kapitel.get(f"D{rest.group(1)}-00")
            if ka and ka["datei"] and (ga / pathlib.PurePosixPath(ka["datei"]).parent / "daten" / f"{pid}.json").exists():
                z["status"], z["datei"] = ka["status"], ka["datei"] + "#weitere-details"
        punkte[pid] = z

    def sortkey(pid):
        z = punkte[pid]
        return (REIHENFOLGE.find(z["teil"]) if z["teil"] and z["teil"] in REIHENFOLGE else 99, z["th"], z["produkt"], pid)
    zeilen = [punkte[i] for i in sorted(punkte, key=sortkey)]
    kap = [kapitel[i] for i in sorted(kapitel, key=lambda i: (i != UEBERSICHT[1], kapitel[i]["teil"] == "AH",
                                                              REIHENFOLGE.find(kapitel[i]["teil"][:1] or "-"), i))]
    fehler += fremde_in_grafiken(ga) + pruefe_th_ordner(ga) + tote_verweise(ga)
    return zeilen, kap, fragen, fehler, hinweise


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


def stand_md(zeilen, kap, fragen, fehler, hinweise):
    mit = [z for z in zeilen if z["datei"]]
    sb = [z for z in mit if z["teil"] == "D" or z["rechtsbindung"]]      # Steckbriefe (DOKUPRAXIS §5)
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
         f"| Rechtsbindung (Steckbriefe: {len(sb)}) | {zaehle(sb, 'rechtsbindung', ERLAUBT['rechtsbindung'])} |",
         f"| Stufe | {zaehle(zeilen, 'stufe', ERLAUBT['stufe'])} |",
         "",
         "Dateien: `punkte.csv` (alle Punkte) · `fragen.csv` (alle Fragen an die Verwaltung).",
         "",
         f"**Kapitelanfänge** (keine Diskussionspunkte): "
         + (" · ".join(f"{z['id']} {z['status']}" for z in kap if z["teil"] != "AH") or "noch keine"),
         "",
         f"**Anhänge** (keine Diskussionspunkte): "
         + (" · ".join(f"{z['id']} {z['status']} (dient {z['dient']})" for z in kap if z["teil"] == "AH") or "noch keine"),
         ""]
    if fehler:
        L += ["## Fehler (Ablage, Namen, Kopf, Verweise)", ""] + [f"- {f}" for f in fehler] + [""]
    if hinweise:
        L += ["## Hinweise", ""] + [f"- {h}" for h in hinweise] + [""]
    return "\n".join(L)


def main(argv):
    zeilen, kap, fragen, fehler, hinweise = baue()
    ausgaben = {
        REG / "punkte.csv": csv_text(SPALTEN, zeilen),
        REG / "fragen.csv": csv_text(["id", "nr", "frage", "datei"], fragen),
        REG / "STAND.md": stand_md(zeilen, kap, fragen, fehler, hinweise),
    }
    if "--pruefen" in argv or "--streng" in argv:
        alt = [p.name for p, t in ausgaben.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        for f in fehler:
            print("FEHLER", f)
        for h in hinweise:
            print("Hinweis", h)
        streng = "--streng" in argv
        if alt:
            print("Register nicht aktuell:", ", ".join(alt),
                  "→ register.py ohne Option ausführen" if streng else "(Hinweis: wird nach dem Merge auf main neu erzeugt)")
        print(f"{len(zeilen)} Punkte, {len(fragen)} Fragen, {len(fehler)} Fehler")
        return 1 if fehler or (streng and alt) else 0
    REG.mkdir(exist_ok=True)
    for p, t in ausgaben.items():
        p.write_text(t, encoding="utf-8")
    print(f"Register geschrieben: {len(zeilen)} Punkte, {len(fragen)} Fragen, {len(fehler)} Fehler, {len(hinweise)} Hinweise")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
