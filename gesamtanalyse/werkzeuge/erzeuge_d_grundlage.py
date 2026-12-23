#!/usr/bin/env python3
"""Datengrundlage für Teil D: eine Zeile je Produkt und Hebel, Tatsachen und Annahmen getrennt.

Liest    db/haushalt*.sqlite (Zeilen und Konten je Produkt), data/zeitreihe/ueberleitung_produkte_2027.csv,
         data/aufgabenart.csv, ECHTE_PFLICHT aus analysen/szenarien/erzeuge_t19.py,
         analysen/kennzahlen/vorjahre/*.csv (Mengen Ist 2023/2024), TH05/daten, TH07/daten/D07-HZE.json,
         D_einzelanalysen/grundlage/eingabe/ (annahmen.json, hebel.csv, befunde.csv, mengen.csv und weitere, siehe README)
Schreibt D_einzelanalysen/grundlage/daten/ (siehe README dort).
Aufruf   python3 -I gesamtanalyse/werkzeuge/erzeuge_d_grundlage.py
"""
import ast
import csv
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TEIL_D = REPO / "gesamtanalyse" / "D_einzelanalysen"
EIN = TEIL_D / "grundlage" / "eingabe"
AUS = TEIL_D / "grundlage" / "daten"

IST_AUS = {2020: "haushalt_2022", 2021: "haushalt_2023", 2022: "haushalt_2024",
           2023: "haushalt_2025", 2024: "haushalt_2026", 2025: "haushalt"}   # Ist 2020 vorläufig (Entwurf HH 2022)
IST = list(IST_AUS)
PLAN = [2026, 2027, 2028, 2029, 2030]
JAHRE = IST + PLAN
KULTUR = {"25211", "25212", "25213", "26311", "26312", "26313", "28121", "53611", "57111", "57511"}
HZE = {"36331", "36341", "36343"}
BEREICHE = ["Soziales", "ÖPNV und Schülerbeförderung", "Schulen", "Kita", "Übrige Jugend", "Verwaltung", "Ordnung",
            "Gesundheit", "Bau, Straßen, Umwelt", "Kultur und freiwillige Leistungen", "Hilfen zur Erziehung"]
GRUPPEN = {"personal": (10, 11), "sach": (12,), "transfer": (13,), "sonstige": (14,), "zinsen": (15,), "afa": (16,)}


# ------------------------------------------------------------------ Einlesen
def con(name):
    c = sqlite3.connect(f"file:{REPO / 'db' / (name + '.sqlite')}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    return c


def lies(pfad, trenner=";"):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=trenner))


def schreibe(name, kopf, zeilen):
    with open(AUS / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(kopf)
        w.writerows(zeilen)


def schreibe_json(name, daten):
    (AUS / name).write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def echte_pflicht():
    baum = ast.parse((REPO / "analysen/szenarien/erzeuge_t19.py").read_text(encoding="utf-8"))
    for k in baum.body:
        if isinstance(k, ast.Assign) and getattr(k.targets[0], "id", "") == "ECHTE_PFLICHT":
            return set(ast.literal_eval(k.value))
    raise SystemExit("ECHTE_PFLICHT in erzeuge_t19.py nicht gefunden")


def lade_werte(stamm):
    """Zeilen und Konten je Produkt 2027 und Jahr in EUR; Vorgängerprodukte nach Überleitung addiert."""
    nachfolger = {u["produkt"]: u["produkt_2027"] for u in
                  lies(REPO / "data/zeitreihe/ueberleitung_produkte_2027.csv") if u["produkt_2027"]}
    zeilen, konten, belege, namen = defaultdict(float), defaultdict(float), defaultdict(set), {}
    ohne = defaultdict(float)
    for jahr, db in IST_AUS.items():
        with con(db) as c:
            arten = "art='Ergebnis' AND jahr=?" if jahr < 2025 else "jahr>=? AND art IN ('Ergebnis','Ansatz','Finanzplanung')"
            for ebene, ziel in (("produkt", zeilen), ("konto", konten)):
                for w in c.execute(f"""SELECT produkt_nr, sachkonto, zeile_nr, jahr, betrag_eur, dokument_id, seite FROM wert
                                       WHERE plan='Ergebnisplan' AND ebene='{ebene}' AND anlage_zeile_id IS NULL
                                       AND {arten} ORDER BY wert_id""", (jahr,)):
                    p = nachfolger.get(w["produkt_nr"], w["produkt_nr"])
                    if p not in stamm:
                        if ebene == "produkt" and w["zeile_nr"] == 25:
                            ohne[w["produkt_nr"], w["jahr"]] += w["betrag_eur"]
                        continue
                    if ebene == "produkt":
                        ziel[p, w["zeile_nr"], w["jahr"]] += w["betrag_eur"]
                        if w["zeile_nr"] in (17, 25):
                            belege[p, w["jahr"]].add((w["dokument_id"], w["seite"]))
                    else:
                        ziel[p, w["zeile_nr"], w["sachkonto"], w["jahr"]] += w["betrag_eur"]
            for k in c.execute("SELECT sachkonto, bezeichnung FROM konto"):
                namen[k["sachkonto"]] = k["bezeichnung"]
    return zeilen, konten, belege, namen, ohne


def beleg_text(belege, p, jahr):
    return ", ".join(f"{d} S. {s}" for d, s in sorted(belege.get((p, jahr), ())))


def bereich(p, th):
    if p in HZE:
        return "Hilfen zur Erziehung"
    if th == "05":
        return "Kultur und freiwillige Leistungen"
    if p in ("54711", "24111"):
        return "ÖPNV und Schülerbeförderung"
    if p == "36111":
        return "Kita"
    if p.startswith("414"):
        return "Gesundheit"
    if th == "04":
        return "Schulen"
    if th == "07":
        return "Übrige Jugend"
    if th == "06":
        return "Soziales"
    if p.startswith("12"):
        return "Ordnung"
    if p.startswith("5") and p != "57311":
        return "Bau, Straßen, Umwelt"
    return "Verwaltung"


# ------------------------------------------------------------------ Rechnen
class Modell:
    def __init__(self, annahmen, zeilen, konten, bereinigung):
        self.a, self.z, self.k, self.b = annahmen, zeilen, konten, bereinigung
        self.basis, self.von = annahmen["basisjahr"], annahmen["trend_von"]
        self.start, self.ziel = annahmen["startjahr"], annahmen["zieljahr"]
        self.wirkjahre = list(range(self.start, self.ziel + 1))

    def korrektur(self, p, jahr):
        """Bereinigung einzelner Konten: Ist wird durch den Wert des Ersatzjahrs (oder 0) ersetzt."""
        summe = 0.0
        for b in self.b:
            if b["produkt"] == p and int(b["jahr"]) == jahr:
                z = int(b["zeile"])
                ersatz = self.k.get((p, z, b["konto"], int(b["ersatzjahr"])), 0.0) if b["ersatzjahr"] else 0.0
                summe += ersatz - self.k.get((p, z, b["konto"], jahr), 0.0)
        return summe

    def aufwand_ohne_pers_afa(self, p, jahr):
        return sum(self.z.get((p, n, jahr), 0.0) for n in (12, 13, 14)) + self.korrektur(p, jahr)

    def eigenquote(self, p, jahr):
        """Anteil des Aufwands, der nicht durch Zuwendungen, Ersatz und Erstattungen (Zeilen 2, 3, 5) gedeckt ist."""
        kosten = self.z.get((p, 17, jahr), 0.0) + self.korrektur(p, jahr)
        if kosten <= 0:
            return 0.0
        fremd = sum(self.z.get((p, n, jahr), 0.0) for n in (2, 3, 5))
        return min(1.0, max(0.0, 1 - fremd / kosten))

    def block(self, p):
        """Eigenfinanzierter Block ohne Personal und Abschreibungen, Ist im Basisjahr; höchstens der Zuschuss (Zeile 25)."""
        zuschuss = -self.z.get((p, 25, self.basis), 0.0) + self.korrektur(p, self.basis)
        return max(0.0, min(zuschuss, self.aufwand_ohne_pers_afa(p, self.basis) * self.eigenquote(p, self.basis)))

    def zuschuss_oP(self, p, jahr):
        """Zuschuss (Zeile 25) ohne Personal, Versorgung und Abschreibungen."""
        return (-self.z.get((p, 25, jahr), 0.0) - sum(self.z.get((p, n, jahr), 0.0) for n in (10, 11, 16))
                + self.korrektur(p, jahr))

    def prozent(self, wert_basis, satz, voll_ab):
        n = max(1, voll_ab - self.start + 1)
        return {j: wert_basis * (1 + self.a["tarif"]) ** (j - self.basis) * satz * min(1, (j - self.start + 1) / n)
                for j in self.wirkjahre}

    def trend(self, p, th):
        """Trenddämpfung nach dem Muster HzE; gibt Kenngrößen und die Wirkung je Jahr zurück."""
        t, tarif = self.a["trend"], self.a["tarif"]
        w0, w1 = self.zuschuss_oP(p, self.von), self.zuschuss_oP(p, self.basis)
        n = self.basis - self.von
        form = t["form_je_produkt"].get(p) or t["form_je_th"].get(th, t["form_sonst"])
        if w0 <= 0 or w1 <= 0:
            return None
        rate = (w1 / w0) ** (1 / n) - 1
        pfad = {self.basis: w1}
        for j in range(self.basis + 1, self.ziel + 1):
            pfad[j] = pfad[j - 1] * (1 + rate) if form == "prozentual" else w1 + (w1 - w0) / n * (j - self.basis)
        real, best = dict(pfad), dict(pfad)
        for j in self.wirkjahre:
            r = pfad[j] / pfad[j - 1] - 1
            real[j] = real[j - 1] * (1 + min(r, tarif + max(0, r - tarif) * t["real_anteil_drift"]))
            best[j] = best[j - 1] * (1 + min(r, tarif + t["best_ueber_tarif"]))
        return {"form": form, "rate": rate, "w0": w0, "w1": w1, "trend_ziel": pfad[self.ziel], "trend_2027": pfad[2027],
                "real": {j: pfad[j] - real[j] for j in self.wirkjahre},
                "best": {j: pfad[j] - best[j] for j in self.wirkjahre}}


def uebernahme(p):
    """Fertige Pfade in EUR aus den abgenommenen Datendateien (nichts wird neu gerechnet)."""
    if p in KULTUR:
        name = f"TH05/daten/D05-{p}.json"
        h = json.loads((TEIL_D / name).read_text(encoding="utf-8"))["hebel"]
        return name, *({int(j): v * 1e6 for j, v in (h.get(k) or {}).items()} for k in ("pfad_real", "pfad_best"))
    name = "TH07/daten/D07-HZE.json"
    h = json.loads((TEIL_D / name).read_text(encoding="utf-8"))["korridor"]
    return name, *({int(j): v * 1e6 for j, v in h[k].items()} for k in ("wirkung_real", "wirkung_best"))


def kapitelpfade(annahmen):
    """Absolute Jahrespfade der Kapitel (Zuschussbedarf ohne Personal ab Plan 2027, Mio. EUR des Jahres).
    Regel B0: Kapitel liefern nur den Pfad; die Abstände zu Zielpfad und Trend rechnen die Szenarien zentral.
    Fehlt eine Datei oder der Schlüssel, wird sie übersprungen (Kapitel noch nicht auf main)."""
    out = {}
    for name in annahmen.get("kapitelpfade", []):
        f = TEIL_D / name if name.startswith("TH") else REPO / "gesamtanalyse" / name   # Teil D relativ, sonst ab gesamtanalyse/
        if not f.exists():
            continue
        d = json.loads(f.read_text(encoding="utf-8")).get("pfad_zuschussbedarf") or {}
        for prod, v in d.items():
            op = v.get("ohne_personal") if isinstance(v, dict) else None
            if op and "real" in op and "best" in op:
                out[str(prod)] = {"datei": name, "bezug": "Zuschussbedarf ohne Personal, Start Plan 2027",
                                  "real_mio": {str(j): round(float(w), 3) for j, w in op["real"].items()},
                                  "best_mio": {str(j): round(float(w), 3) for j, w in op["best"].items()}}
    return out


def treiber(p, konten, namen):
    """Konten mit dem größten Beitrag zur Änderung Ist 2020 → Ist 2025 (ohne Personal und Abschreibungen)."""
    ks = {(z, k) for (q, z, k, _) in konten if q == p and z in (2, 3, 4, 5, 6, 12, 13, 14)}
    d = []
    for z, k in ks:
        delta = konten.get((p, z, k, 2025), 0.0) - konten.get((p, z, k, 2020), 0.0)
        d.append(((-1 if z < 9 else 1) * delta, z, k))
    d = sorted((x for x in d if abs(x[0]) >= 50000), key=lambda x: (-abs(x[0]), x[2]))[:3]
    return " | ".join(f"{k} {namen.get(k, '')} ({'Ertrag' if z < 9 else 'Aufwand'}, Zuschuss {x / 1e6:+.2f})".replace(".", ",")
                      for x, z, k in d)


# ------------------------------------------------------------------ Mengen
def lade_mengen():
    """Kennzahlen Ist 2023/2024 (T28), Ist 2025 bis Plan 2030 (HH 2027). Nicht unabhängig geprüft."""
    m = {}
    for dok in ("HH2025_T1", "HH2026_T1"):
        for r in lies(REPO / f"analysen/kennzahlen/vorjahre/kennzahlen_{dok}.csv", ","):
            if r["art"].startswith("Ergebnis") and int(r["jahr"]) == int(dok[2:6]) - 2:
                m[r["produkt_nr"], r["kennzahl"], int(r["jahr"])] = (float(r["wert"]), f"{dok} S. {r['seite']}")
    with con("haushalt") as c:
        for r in c.execute("SELECT * FROM kennzahl WHERE planjahr=2027 AND jahr>=2025 ORDER BY rowid"):
            m[r["produkt_nr"], r["kennzahl"], r["jahr"]] = (r["wert"], f"{r['dokument_id']} S. {r['seite']}")
    return m


def zerlegung(regeln, mengen, konten, namen):
    aus = []
    for r in regeln:
        p, ks = r["produkt"], r["konten"].split()
        kosten = {j: sum(v for (q, z, k, jj), v in konten.items() if q == p and jj == j and k in ks) for j in JAHRE}
        werte = {j: mengen.get((p, r.get(f"kennzahl_{j}") or r["kennzahl"], j)) for j in (2023, 2024, 2025, 2026, 2027)}
        for a, b in ((2023, 2025), (2024, 2025), (2025, 2027)):
            if not (werte[a] and werte[b] and werte[a][0] and werte[b][0]):
                continue
            ma, mb = werte[a][0], werte[b][0]
            pa, pb = kosten[a] / ma, kosten[b] / mb
            aus.append([p, r["menge"], f"{a}–{b}", "Ist" if b == 2025 else "Ist/Plan", f"{ma:g}", f"{mb:g}", round(kosten[a]),
                        round(kosten[b]), round(pa, 2), round(pb, 2), round((mb - ma) * (pa + pb) / 2),
                        round((pb - pa) * (ma + mb) / 2), f"{werte[a][1]}; {werte[b][1]}",
                        " ".join(ks), r["hinweis"]])
    return aus


def personal_signale(regel, zeilen, mengen, stamm):
    """Warnzeichen je Produkt (umgegliederte Produkte als Gruppe): Stellen und Personalaufwand neben Fallzahl. Keine Wirkung, keine Wertung."""
    fragen = {r["einheit"]: r for r in lies(EIN / "fallzahlen.csv")}
    gruppen = {"U:" + r["einheit"]: r["produkte"].split() for r in lies(REPO / "analysen/personalkosten/out/stellen_umgliederungen.csv")}
    jahre = (2020, 2021, 2023, 2024, 2025, 2026, 2027)
    soll, name = defaultdict(lambda: [0.0] * len(jahre)), {}
    for r in lies(REPO / "analysen/personalkosten/out/stellen_produkt_2020-2027.csv"):
        e = r["einheit"]
        soll[e] = [a + float(r[f"soll_{j}"] or 0) for a, j in zip(soll[e], jahre)]
        name[e] = e[2:] if e.startswith("U:") else stamm[e]["bezeichnung"] if e in stamm else r["produkt"].rstrip(",;")
    aus, signal = [], {}
    for e, s in sorted(soll.items()):
        ps = gruppen.get(e, [e])
        pers = {j: sum(zeilen.get((p, n, j), 0.0) for p in ps for n in (10, 11)) for j in (2020, 2023, 2024, 2025, 2027)}
        wuchs = [(b - a, f"{ja}–{jb}") for a, b, ja, jb in zip(s, s[1:], jahre, jahre[1:])]
        grund = []
        if s[-1] - s[0] >= regel["stellen_mindestens"] and s[-1] >= s[0] * (1 + regel["stellen_anstieg"]):
            grund.append("Stellen")
        if pers[2025] - pers[2020] >= regel["aufwand_mindestens_eur"] and pers[2025] >= pers[2020] * (1 + regel["aufwand_anstieg"]):
            grund.append("Personalaufwand")
        f = fragen.get(e, {})
        fall = {j: mengen.get((e, f.get(f"kennzahl_{j}") or f.get("kennzahl"), j), (None, ""))[0] for j in (2023, 2024, 2025, 2027)}
        je = [f"{fall[j] / s[jahre.index(j)]:.1f}" if fall[j] and s[jahre.index(j)] else "" for j in fall]
        aus.append([e, name[e], " ".join(ps), "ja" if grund else "", " und ".join(grund)] + [f"{x:.2f}" for x in s]
                   + [max(wuchs)[1] if grund else ""] + [round(pers[j]) for j in pers]
                   + [f.get("fallzahl", "")] + [f"{fall[j]:g}" if fall[j] else "" for j in fall] + je
                   + ["offen" if grund else "", (f.get("frage") or regel["frage_allgemein"]) if grund else ""])
        if grund:
            for p in ps:
                signal[p] = (f"{' und '.join(grund)} stark gestiegen: Stellen {s[0]:.1f} (2020) → {s[-1]:.1f} (2027)"
                             + (f", Gruppe {name[e]}" if e.startswith("U:") else "")).replace(".", ",")
    kopf = ["einheit", "bezeichnung", "produkte", "warnzeichen", "ausloeser"] + [f"stellen_soll_{j}" for j in jahre] + ["groesster_anstieg"] \
        + [f"personalaufwand_{j}{'_v' if j == 2020 else '_plan' if j == 2027 else ''}_eur" for j in (2020, 2023, 2024, 2025, 2027)] \
        + ["fallzahl"] + [f"faelle_{j}" for j in (2023, 2024, 2025, 2027)] + [f"faelle_je_stelle_{j}" for j in (2023, 2024, 2025, 2027)] \
        + ["pflichterfuellung", "klaerende_frage"]
    schreibe("personal_signale.csv", kopf, aus)
    return signal


def rangliste(modell, info, zeilen, annahmen):
    """Zwei Auswahlkriterien je Produkt: Eigenanteil des Kreises und Anstieg des Zuschusses 2020–2025 in EUR. Umgegliederte Produkte als Gruppe."""
    gruppen = lies(EIN / "rangliste_gruppen.csv")
    hinweis = {r["produkt"]: r["grund"] for r in modell.b}
    vorgaenger = defaultdict(list)
    for u in lies(REPO / "data/zeitreihe/ueberleitung_produkte_2027.csv"):
        if u["produkt_2027"] and u["produkt"] != u["produkt_2027"]:
            vorgaenger[u["produkt_2027"]].append(u["produkt"])
    in_gruppe = {p for g in gruppen for p in g["produkte"].split()}
    einheiten = [(g["gruppe"], g["bezeichnung"], [p for p in g["produkte"].split() if p in info], g["hinweis"]) for g in gruppen]
    einheiten += [(p, i["name"], [p], "") for p, i in info.items() if p not in in_gruppe]
    def rate(a, b):
        return f"{((b / a) ** 0.2 - 1) * 100:.1f}" if a > 0 and b > 0 else ""
    tab = []
    for kennung, name, ps, merk in einheiten:
        k = {j: sum(zeilen.get((p, 17, j), 0.0) for p in ps) for j in (2020, 2025, 2027)}
        z = {j: -sum(zeilen.get((p, 25, j), 0.0) for p in ps) for j in (2020, 2025, 2027)}
        korr = sum(modell.korrektur(p, 2025) for p in ps)               # Einmaleffekte Ist 2025, wie im Trend
        kb, zb = k[2025] + korr, z[2025] + korr
        if not any(k.values()) and not any(z.values()):
            continue
        dk, dz = kb - k[2020], zb - z[2020]
        zuschnitt = [merk] if merk else []
        for p in ps:
            if vorgaenger[p]:
                zuschnitt.append(f"enthält Vorgänger {', '.join(sorted(vorgaenger[p]))}")
        if not k[2020] and k[2025]:
            zuschnitt.append("2020 kein Wert unter dieser Nummer, Anstieg nicht vergleichbar")
        if korr:
            zuschnitt.append("Einmaleffekt 2025 bereinigt: " + "; ".join(hinweis[p] for p in ps if p in hinweis))
        bau = {j: sum(modell.k.get((p, 12, "521102", j), 0.0) for p in ps) for j in (2020, 2025)}
        if bau[2025] - bau[2020] > 250000:
            zuschnitt.append(f"2025 einzelne Baumaßnahmen {bau[2025] / 1e6:.2f} Mio. EUR (2020: {bau[2020] / 1e6:.2f}, Konto 521102)".replace(".", ",").replace("Mio,", "Mio."))
        i = info[ps[0]]
        bindung = " / ".join(dict.fromkeys(info[p]["bindung"] for p in ps))
        tab.append({"e": kennung, "ps": ps, "z": z[2025], "zb": zb, "dz": dz, "vergleichbar": bool(k[2020]) or not k[2025],
                    "zeile": [kennung, name, i["th"], i["bereich"], bindung, " ".join(ps), mio(k[2020]), mio(k[2025]), mio(k[2027]),
                              mio(z[2020] + 0.0), mio(z[2025] + 0.0), mio(z[2027] + 0.0), mio(zb + 0.0),
                              f"{z[2025] / k[2025] * 100:.0f}" if k[2025] else "", f"{z[2027] / k[2027] * 100:.0f}" if k[2027] else "",
                              mio(dk), rate(k[2020], kb), mio(dz), rate(z[2020], zb),
                              f"{dz / dk * 100:.0f}" if dk > 50000 else "", " | ".join(zuschnitt)]})
    n = annahmen["rangliste_oben"]
    for feld, ziel in (("zb", "r1"), ("dz", "r2")):
        for r, t in enumerate(sorted((t for t in tab if feld == "zb" or t["vergleichbar"]), key=lambda t: (-t[feld], t["e"])), 1):
            t[ziel] = r
    raus, zu = [], {}
    for t in sorted(tab, key=lambda t: (t.get("r2", 9999), t["r1"])):
        beide = "ja" if t["r1"] <= n and t.get("r2", 9999) <= n else ""
        raus.append([t.get("r2", ""), t["r1"], beide] + t["zeile"])
        for p in t["ps"]:
            zu[p] = [t["r1"], t.get("r2", ""), beide]
    schreibe("rangliste.csv", ["rang_anstieg_zuschuss", "rang_zuschuss_2025", "beide_oben", "produkt_oder_gruppe", "bezeichnung", "th", "bereich",
             "rechtsbindung", "produkte", "kosten_ist_2020_v_mio", "kosten_ist_2025_mio", "kosten_plan_2027_mio", "zuschuss_ist_2020_v_mio",
             "zuschuss_ist_2025_mio", "zuschuss_plan_2027_mio", "zuschuss_2025_bereinigt_mio", "eigenanteil_2025_prozent", "eigenanteil_2027_prozent",
             "anstieg_kosten_2020_2025_mio", "anstieg_kosten_prozent_pro_jahr", "anstieg_zuschuss_2020_2025_mio", "anstieg_zuschuss_prozent_pro_jahr",
             "davon_beim_kreis_prozent", "hinweis_vergleichbarkeit"], raus)
    return zu


def oepnv():
    """Anstieg im ÖPNV zerlegen: Zahlungen nach Geldgeber, Kosten der PNVG nach Posten, eigene Entscheidungen und Bindung."""
    aus, jahre = [], [str(j) for j in range(2021, 2028)]
    zahl = lies(EIN / "oepnv_zahlungen.csv")
    summe = {j: {k: sum(float(r[k]) for r in zahl if r["jahr"] == j) for k in zahl[0] if k.endswith("_teur")} for j in jahre}
    def dazu(teil, posten, von, bis, v, b, bezug, hinweis=""):
        aus.append([teil, posten, von, bis, round(v, 1), round(b, 1), round(b - v, 1), f"{(b - v) / bezug * 100:.1f}" if bezug else "", hinweis])
    for von, bis in (("2021", "2025"), ("2025", "2027")):
        a, b = summe[von], summe[bis]
        dz, dk = b["zahlung_teur"] - a["zahlung_teur"], b["kreisanteil_teur"] - a["kreisanteil_teur"]
        dazu("1 Zahlungen an die drei Unternehmen", "insgesamt", von, bis, a["zahlung_teur"], b["zahlung_teur"], dz)
        dazu("1 Zahlungen an die drei Unternehmen", "davon Landesmittel", von, bis, a["zahlung_teur"] - a["kreisanteil_teur"], b["zahlung_teur"] - b["kreisanteil_teur"], dz)
        dazu("1 Zahlungen an die drei Unternehmen", "davon Kreisanteil", von, bis, a["kreisanteil_teur"], b["kreisanteil_teur"], dz)
        for u in dict.fromkeys(r["unternehmen"] for r in zahl):
            w = {r["jahr"]: float(r["kreisanteil_teur"]) for r in zahl if r["unternehmen"] == u}
            dazu("2 Kreisanteil je Unternehmen", u, von, bis, w[von], w[bis], dk)
    guv = lies(EIN / "pnvg_guv.csv")
    for von, bis in (("ist_2021", "ist_2025"), ("ist_2025", "plan_2027")):
        x = {r["posten"]: (float(r[von]), float(r[bis] or 0)) for r in guv}
        dz = x["Zahlung des Kreises (öDA)"][1] - x["Zahlung des Kreises (öDA)"][0]
        rest = 0.0
        for r in guv:
            if r["art"] == "aufwand":
                dazu("3 PNVG: Was erklärt die höhere Zahlung?", r["posten"], von[-4:], bis[-4:], *x[r["posten"]], dz)
                rest += x[r["posten"]][1] - x[r["posten"]][0]
        e = [x["Erträge insgesamt"][i] - x["Zahlung des Kreises (öDA)"][i] for i in (0, 1)]
        dazu("3 PNVG: Was erklärt die höhere Zahlung?", "Übrige Erträge (Tickets, Ausgleich Bund und Land, NASA)", von[-4:], bis[-4:], -e[0], -e[1], dz, "Mehrertrag senkt die Zahlung")
        dazu("3 PNVG: Was erklärt die höhere Zahlung?", "Besseres Jahresergebnis der PNVG", von[-4:], bis[-4:], *x["Jahresergebnis"], dz)
        dazu("3 PNVG: Was erklärt die höhere Zahlung?", "Zahlung des Kreises", von[-4:], bis[-4:], *x["Zahlung des Kreises (öDA)"], dz, "Summe der Zeilen darüber")
        rest += e[0] - e[1] + x["Jahresergebnis"][1] - x["Jahresergebnis"][0]
        if abs(rest - dz) > 1:
            raise SystemExit(f"PNVG {von}–{bis}: Zerlegung {rest:.1f} ≠ Zahlung {dz:.1f}")
    dk = summe["2025"]["kreisanteil_teur"] - summe["2021"]["kreisanteil_teur"]
    eigen = [r for r in lies(EIN / "oepnv_ursachen.csv") if r["gruppe"].startswith("c") and r["jahr"] == "2025" and r["betrag_teur"]]
    dazu("4 Eigene Entscheidungen mit Betrag", "StadtLand+ und Zubringer S 11", "2021", "2025", 0, sum(float(r["betrag_teur"]) for r in eigen), dk,
         "Untergrenze: Linie 5 (mehr Kilometer) und On-Demand sind im Plan nicht beziffert")
    k25 = summe["2025"]["kreisanteil_teur"]
    for r in lies(EIN / "oepnv_bindung.csv"):
        aus.append(["5 Bindung des Kreisanteils 2025", r["teil"], "", "2025", "", float(r["kreisanteil_2025_teur"]), "",
                    f"{float(r['kreisanteil_2025_teur']) / k25 * 100:.1f}", f"gebunden bis: {r['gebunden_bis']}. {r['einordnung']}"])
    schreibe("oepnv_zerlegung.csv", ["teil", "posten", "von", "bis", "wert_von_teur", "wert_bis_teur", "veraenderung_teur", "anteil_prozent", "hinweis"], aus)


# ------------------------------------------------------------------ Hauptlauf
def mio(x):
    return None if x is None else round(x / 1e6, 3) + 0.0


def main():
    AUS.mkdir(parents=True, exist_ok=True)
    annahmen = json.loads((EIN / "annahmen.json").read_text(encoding="utf-8"))
    with con("haushalt") as c:
        stamm = {r["produkt_nr"]: dict(r) for r in c.execute(
            """SELECT p.*, (SELECT budget_kz FROM wert w WHERE w.produkt_nr=p.produkt_nr AND w.ebene='produkt'
                            AND w.jahr=2027 LIMIT 1) AS th FROM produkt p WHERE haushaltsjahr=2027 ORDER BY produkt_nr""")}
    zeilen, konten, belege, namen, ohne = lade_werte(stamm)
    pflicht = echte_pflicht()
    freiwillig = {r["schluessel"] for r in lies(REPO / "data/aufgabenart.csv", ",")
                  if r["ebene"] == "produkt" and r["kategorie"] == "freiwillig"}
    hebel_ein, bereinigung = lies(EIN / "hebel.csv"), lies(EIN / "bereinigungen.csv")
    befunde, mengenregeln = lies(EIN / "befunde.csv"), lies(EIN / "mengen.csv")
    for name, tab in (("hebel", hebel_ein), ("befunde", befunde), ("bereinigungen", bereinigung), ("mengen", mengenregeln)):
        fremd = {r["produkt"] for r in tab} - set(stamm)
        if fremd:
            raise SystemExit(f"{name}.csv: unbekannte Produkte {sorted(fremd)}")
    modell = Modell(annahmen, zeilen, konten, bereinigung)
    produkte = [p for p in stamm if stamm[p]["th"] != "10"]      # TH 10 sind Deckungsmittel
    info = {}
    for p in produkte:
        s = stamm[p]
        info[p] = {"th": s["th"], "name": s["bezeichnung"], "bereich": bereich(p, s["th"]),
                   "bindung": "echte Pflicht" if p in pflicht else "freiwillig" if p in freiwillig else "Pflicht mit Spielraum"}
    folge = sorted(produkte, key=lambda p: (BEREICHE.index(info[p]["bereich"]), -(-zeilen.get((p, 25, 2025), 0.0)), p))

    # --- 1 Tatsachen: Zeitreihe je Produkt
    kopf = ["produkt", "bezeichnung", "th", "bereich", "rechtsbindung", "groesse"] + [
        f"{'ist' if j < 2026 else 'plan'}_{j}" for j in JAHRE] + ["belege"]
    tab = []
    for p in folge:
        reihen = {"kosten": lambda j: zeilen.get((p, 17, j)), "ertraege": lambda j: zeilen.get((p, 9, j)),
                  "zuschuss": lambda j: None if (p, 25, j) not in zeilen else -zeilen[p, 25, j]}
        for g, zn in GRUPPEN.items():
            reihen[g] = lambda j, zn=zn: sum(zeilen.get((p, n, j), 0.0) for n in zn) if (p, 17, j) in zeilen else None
        reihen["verrechnung_saldo"] = lambda j: (zeilen.get((p, 24, j), 0.0) - zeilen.get((p, 23, j), 0.0)
                                                 if (p, 25, j) in zeilen else None)
        bel = "; ".join(f"{j}: {beleg_text(belege, p, j)}" for j in IST if beleg_text(belege, p, j))
        for g, f in reihen.items():
            werte = [f(j) for j in JAHRE]
            if g in ("kosten", "ertraege", "zuschuss") or any(werte):
                tab.append([p, info[p]["name"], info[p]["th"], info[p]["bereich"], info[p]["bindung"], g]
                           + ["" if w is None else round(w + 0.0, 2) for w in werte] + [bel if g in ("kosten", "zuschuss") else ""])
    schreibe("produkte_zeitreihe.csv", kopf, tab)

    # --- 2 Tatsachen: Konten je Produkt
    schluessel = sorted({(p, z, k) for (p, z, k, _) in konten if p in info})
    schreibe("konten_zeitreihe.csv", ["produkt", "zeile", "konto", "bezeichnung"] + [f"{'ist' if j < 2026 else 'plan'}_{j}" for j in JAHRE],
             [[p, z, k, namen.get(k, "")] + [round(konten[p, z, k, j] + 0.0, 2) if (p, z, k, j) in konten else "" for j in JAHRE]
              for p, z, k in schluessel if any(konten.get((p, z, k, j)) for j in JAHRE)])

    # --- 3 Tatsachen: Mengen und Zerlegung
    mengen = lade_mengen()
    mk = sorted({(p, k) for (p, k, _) in mengen if p in info})
    mj = list(range(2023, 2031))
    schreibe("mengen.csv", ["produkt", "kennzahl"] + [f"{'ist' if j < 2026 else 'plan'}_{j}" for j in mj] + ["belege"],
             [[p, k] + [f"{mengen[p, k, j][0]:.10g}" if (p, k, j) in mengen else "" for j in mj]
              + ["; ".join(dict.fromkeys(mengen[p, k, j][1] for j in mj if (p, k, j) in mengen))] for p, k in mk])
    schreibe("menge_preis.csv", ["produkt", "menge", "zeitraum", "art", "menge_von", "menge_bis", "kosten_von_eur", "kosten_bis_eur",
                                 "kosten_je_einheit_von_eur", "kosten_je_einheit_bis_eur", "effekt_menge_eur", "effekt_preis_eur",
                                 "beleg_menge", "konten", "hinweis"], zerlegung(mengenregeln, mengen, konten, namen))

    signal = personal_signale(annahmen["warnzeichen_personal"], zeilen, mengen, stamm)

    oepnv()
    rang = rangliste(modell, info, zeilen, annahmen)

    # --- 4 Mastertabelle Produkt × Hebel
    je_produkt = defaultdict(list)
    for h in hebel_ein:
        je_produkt[h["produkt"]].append(h)
    bef = defaultdict(list)
    for b in befunde:
        bef[b["produkt"]].append(f"[{b['art']}] {b['befund']} ({b['dokument']} S. {b['seite']})")
    zeilen_h, wirkung = [], []
    pfade = kapitelpfade(annahmen)
    for p in folge:
        i, eintraege = info[p], je_produkt.get(p, [])
        block = modell.block(p)
        if p in pfade:
            regel = "Kapitelpfad"
        elif p in KULTUR or p == "36331":
            regel = "Übernahme"
        elif p in HZE:
            regel = "in 36331 enthalten"
        elif i["bindung"] == "echte Pflicht":
            regel = "kein Hebel"
        elif any(e["hebelart"] == "Trend" for e in eintraege):
            regel = "Trend"
        elif block < annahmen["bagatelle_block_eur"]:
            regel = "Querschnitt Personal"
        else:
            regel = "Freiwillig" if i["bindung"] == "freiwillig" else "Prozent"
        haupt = next((e for e in eintraege if e["hebelart"] in ("Trend", "Regel")), None)
        real = best = {}
        rechnung = {"Querschnitt Personal": "kein nennenswerter eigenfinanzierter Block außerhalb des Personals",
                    "kein Hebel": "echte Pflicht, Wirkung 0", "in 36331 enthalten": "gemeinsamer Trendpfad der drei Produkte",
                    "Kapitelpfad": f"absoluter Pfad aus {pfade[p]['datei']} (Kapitelpfade); Abstand zu Zielpfad und Trend rechnen die Szenarien" if p in pfade else ""}.get(regel, "")
        annahme, basiswert = "", None
        if regel == "Übernahme":
            quelle, real, best = uebernahme(p)
            rechnung, annahme = f"übernommen aus {quelle}", "siehe Datendatei"
        elif regel == "Trend":
            t = modell.trend(p, i["th"])
            annahme = "trend"
            if t:
                real, best, basiswert = t["real"], t["best"], t["w1"]
                rechnung = (f"Zuschuss ohne Personal und Abschreibungen {t['w0'] / 1e6:.2f} (2020) → {t['w1'] / 1e6:.2f} (2025), "
                            f"{t['rate'] * 100:.1f} % pro Jahr; Trend {t['form']} bis 2032: {t['trend_ziel'] / 1e6:.2f} Mio. EUR").replace(".", ",").replace("Mio, EUR", "Mio. EUR")
            else:
                rechnung = "kein durchgehender Trend 2020–2025, Wirkung 0"
        elif regel in ("Prozent", "Freiwillig"):
            basiswert = block
            if regel == "Prozent":
                s = annahmen["prozent"]
                real, best, annahme = (modell.prozent(block, s["real"], s["volle_wirkung_ab"]),
                                       modell.prozent(block, s["best"], s["volle_wirkung_ab"]), "prozent")
            else:
                s = annahmen["freiwillig"]
                real, best, annahme = {}, modell.prozent(block, s["best_kuerzung"], s["volle_wirkung_ab"]), "freiwillig"
            rechnung = (f"eigenfinanzierter Block ohne Personal und Abschreibungen Ist 2025: {block / 1e6:.2f} Mio. EUR"
                        ).replace(".", ",").replace("Mio, EUR", "Mio. EUR")
        real = {j: real.get(j, 0.0) for j in modell.wirkjahre}
        best = {j: best.get(j, 0.0) for j in modell.wirkjahre}
        hid = f"{p}-1"
        titel = haupt["hebel"] if haupt else {"Prozent": "Sach- und Zuschussblock senken", "Freiwillig": "Zuschuss senken",
                                              "Übernahme": "siehe Datendatei"}.get(regel, "–")
        def z(j, n=25, vz=-1):
            return mio(vz * zeilen[p, n, j] + 0.0) if (p, n, j) in zeilen else ""
        gemein = [p, i["name"], i["th"], i["bereich"], i["bindung"], z(2020, 17, 1), z(2025, 17, 1), z(2027, 17, 1),
                  z(2020), z(2025), z(2026), z(2027), z(2030)]
        fakt = [treiber(p, konten, namen), " || ".join(bef[p]), beleg_text(belege, p, 2025), signal.get(p, "")] + rang.get(p, ["", "", ""])
        zeilen_h.append([hid] + gemein + [regel, titel, annahme, mio(basiswert) if basiswert is not None else "",
                        mio(real[modell.ziel]), mio(best[modell.ziel]), rechnung, haupt["offene_frage"] if haupt else ""] + fakt)
        wirkung.append({"id": hid, "produkt": p, "bezeichnung": i["name"], "th": i["th"], "bereich": i["bereich"], "rechtsbindung": i["bindung"],
                        "hebelart": regel, "zahlungswirksam": True, "real_mio": {str(j): mio(v) for j, v in real.items()},
                        "best_mio": {str(j): mio(v) for j, v in best.items()}})
        for n, e in enumerate((e for e in eintraege if e is not haupt), 2):   # Prüfaufträge ohne Betrag
            zeilen_h.append([f"{p}-{n}"] + gemein + [e["hebelart"], e["hebel"], "", "", "", "", "ohne Betrag", e["offene_frage"], "", "", "", "", "", "", ""])
    kopf_h = ["hebel_id", "produkt", "bezeichnung", "th", "bereich", "rechtsbindung", "kosten_ist_2020_v_mio", "kosten_ist_2025_mio", "kosten_plan_2027_mio",
              "zuschuss_ist_2020_v_mio", "zuschuss_ist_2025_mio", "zuschuss_ansatz_2026_mio", "zuschuss_plan_2027_mio", "zuschuss_plan_2030_mio",
              "hebelart", "hebel", "annahme", "basis_2025_mio", "wirkung_2032_real_mio", "wirkung_2032_best_mio", "rechenweg", "offene_frage",
              "treiber_konten_2020_2025", "befunde", "beleg_ist_2025", "warnzeichen_personal",
              "rang_zuschuss_2025", "rang_anstieg_zuschuss", "beide_oben"]
    schreibe("hebeltabelle.csv", kopf_h, zeilen_h)

    # --- 5 Obergrenze je Bereich
    summen = {}
    for b in BEREICHE:
        ps = [p for p in produkte if info[p]["bereich"] == b]
        ws = [w for w in wirkung if w["bereich"] == b]
        summen[b] = {"anzahl": len(ps),
                     "zuschuss_ist_2020_v_mio": mio(-sum(zeilen.get((p, 25, 2020), 0.0) for p in ps)),
                     "zuschuss_ist_2025_mio": mio(-sum(zeilen.get((p, 25, 2025), 0.0) for p in ps)),
                     "zuschuss_plan_2027_mio": mio(-sum(zeilen.get((p, 25, 2027), 0.0) for p in ps)),
                     "davon_personal_2025_mio": mio(sum(zeilen.get((p, n, 2025), 0.0) for p in ps for n in (10, 11))),
                     "davon_echte_pflicht_2025_mio": mio(-sum(zeilen.get((p, 25, 2025), 0.0) for p in ps if info[p]["bindung"] == "echte Pflicht")),
                     "real_mio": {str(j): round(sum(w["real_mio"][str(j)] for w in ws), 3) for j in modell.wirkjahre},
                     "best_mio": {str(j): round(sum(w["best_mio"][str(j)] for w in ws), 3) for j in modell.wirkjahre}}
    gesamt = {k: {str(j): round(sum(s[k][str(j)] for s in summen.values()), 3) for j in modell.wirkjahre} for k in ("real_mio", "best_mio")}
    # Gegenprobe gegen die DB: Summe aller Produkte = gedruckte Teilhaushalte
    with con("haushalt") as c:
        probe = {}
        for j in (2025, 2027):
            soll = -c.execute("""SELECT SUM(betrag_eur) FROM wert WHERE plan='Ergebnisplan' AND ebene='budget' AND zeile_nr=25
                                 AND jahr=? AND budget_kz IN ('01','02','03','04','05','06','07','08','09')""", (j,)).fetchone()[0]
            ist = -sum(zeilen.get((p, 25, j), 0.0) for p in produkte)
            if abs(soll - ist) > 50:
                raise SystemExit(f"Gegenprobe {j}: Teilhaushalte {soll:.2f} ≠ Produkte {ist:.2f}")
            probe[str(j)] = {"teilhaushalte_eur": round(soll, 2), "produkte_eur": round(ist, 2)}
    schreibe_json("wirkung.json", {
        "erzeugt_von": "gesamtanalyse/werkzeuge/erzeuge_d_grundlage.py", "status": "vorläufig, rechnerische Obergrenze nach den vorhandenen Regeln",
        "euro_von": "laufendes Jahr", "ohne_personal": True, "annahmen": {k: v for k, v in annahmen.items() if not k.startswith("_")},
        "gesamt": gesamt, "bereiche": summen, "hebel": [w for w in wirkung if any(w["best_mio"].values())],
        "gegenprobe_zuschuss_th01_09": probe,
        "kapitelpfade": pfade,
        "ohne_nachfolger_2027": [{"produkt": p, "jahr": j, "zuschuss_eur": round(-v, 2)} for (p, j), v in sorted(ohne.items()) if abs(v) > 0.5]})
    schreibe("obergrenze.csv", ["bereich", "produkte", "zuschuss_ist_2025_mio", "davon_personal_mio", "zuschuss_plan_2027_mio", "wirkung_2032_realistisch_mio",
                                "wirkung_2032_best_case_mio", "status"],
             [[b, s["anzahl"], s["zuschuss_ist_2025_mio"], s["davon_personal_2025_mio"], s["zuschuss_plan_2027_mio"], s["real_mio"]["2032"],
               s["best_mio"]["2032"], "vorläufig"] for b, s in summen.items()]
             + [["Summe", len(produkte)] + [round(sum(s[k] for s in summen.values()), 3) for k in ("zuschuss_ist_2025_mio", "davon_personal_2025_mio", "zuschuss_plan_2027_mio")]
                + [gesamt["real_mio"]["2032"], gesamt["best_mio"]["2032"], "vorläufig"]])
    for b, s in summen.items():
        print(f"{b:36s} Zuschuss {s['zuschuss_ist_2025_mio']:7.2f} → 2032 real {s['real_mio']['2032']:6.2f} best {s['best_mio']['2032']:6.2f}")
    print("gesamt", gesamt["real_mio"]["2032"], gesamt["best_mio"]["2032"])


if __name__ == "__main__":
    main()
