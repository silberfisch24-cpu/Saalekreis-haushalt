"""T25 – Personalkostenmodell: Zerlegung des Anstiegs und Wirkung der Stellschrauben.

Modell:  P = Σ_g N_g · E_g · σ_g · (1 + a)  +  B  +  X  −  R
         (N besetzte VZÄ je Entgeltgruppe, E Tabellenentgelt, σ Stufenfaktor, a Arbeitgeberanteile,
          B Beamte und Versorgung, X weiche Stellen und Honorare, R Planabschläge)

Rechnet:
  1. Tarifindex (Jahresmittel des Tabellenniveaus) aus parameter.csv
  2. Sachkonten Personal, Ist 2018/2021/2023/2024/2025, Zeile 10 Ist 2020–2025 und Plan 2026–2030 (DB `wert`)
  3. Gruppenmix Beschäftigte je Jahr (Stellenplan Teil B), bewertet mit festen Tabellenwerten (Stufe 3, 2025)
  4. Zerlegung Sachkonto 501200 2021→2025 (logarithmisch, ohne ungeklärten Rest bis auf die ausgewiesene Restgröße)
  5. Zerlegung des Gesamtanstiegs 2021→2025 nach Sachkonten
  6. Stellschrauben: Wirkung je Jahr bei Stand 2025 (Sensitivität)
Ausgabe: analysen/personalkosten/out/*.csv und out/ERGEBNIS.md
Aufruf (Repo-Root): python3 -I analysen/personalkosten/modell.py
"""
import csv, datetime, math, pathlib, sqlite3

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
OUT = HIER / "out"
GRUPPEN_T251 = HIER / "stellenplan" / "out" / "entgeltgruppen.csv"   # geprüfte Erfassung T25.1 (wenn vorhanden)
GRUPPEN_VORL = HIER / "daten" / "entgeltgruppen_vorlaeufig.csv"
TARIF = HIER / "daten" / "tarif_jahresmittel_2020-2026.csv"
STUFE, STUFE_ALT = "3", "6"   # Referenzstufe für Gewichte; Gegenrechnung mit Stufe 6
KONTEN = {"501200": "Entgelte Beschäftigte", "503200": "Sozialversicherung Beschäftigte", "502200": "ZVK Beschäftigte",
          "501201": "Leistungsentgelt", "501100": "Besoldung Beamte", "502100": "Versorgungskasse Beamte",
          "504101": "Beihilfe Beamte", "501900": "Honorare (Budgetverantwortung)", "501907": "Honorare sonst. Beschäftigte"}
IST_QUELLEN = [("haushalt_2020", 2018), ("haushalt_2023", 2021), ("haushalt_2025", 2023), ("haushalt_2026", 2024), ("haushalt", 2025)]
ZEILE10 = ["haushalt_2022", "haushalt_2023", "haushalt_2024", "haushalt_2025", "haushalt_2026", "haushalt"]


def db(name):
    return sqlite3.connect(f"file:{ROOT / 'db' / (name + '.sqlite')}?mode=ro", uri=True)


def teil_b(zeilen):
    """Nur Beschäftigte (Stellenplan Teil B); die T25.1-Datei hat eine Spalte teil, der Vorläufer nicht."""
    return [z for z in zeilen if z.get("teil", "B") == "B"]


def lies_csv(pfad):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader((z for z in f if not z.startswith("#")), delimiter=";"))


def schreibe(name, zeilen):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=";")
        w.writeheader()
        w.writerows(zeilen)


def param():
    p = lies_csv(HIER / "parameter.csv")
    for z in p:
        z["wert"] = float(z["wert"])
        z["ab"] = datetime.date.fromisoformat(z["gilt_ab"])
    return p


# 1 Tarifindex ---------------------------------------------------------------------------------------------------
def tarifindex(p, jahre):
    stufen = sorted((z["ab"], z["wert"]) for z in p if z["parameter"] == "tarif_tvoed")
    zeilen = []
    for j in jahre:
        summe = 0.0
        for m in range(1, 13):
            stand = 1.0
            for ab, proz in stufen:
                if ab <= datetime.date(j, m, 1):
                    stand *= 1 + proz / 100
            summe += stand
        zeilen.append({"jahr": j, "index_jahresmittel": round(summe / 12, 5)})
    return zeilen


# 2 Sachkonten und Zeile 10 --------------------------------------------------------------------------------------
def sachkonten():
    zeilen = []
    for name, jahr in IST_QUELLEN:
        c = db(name)
        for k, s, dok, smin, smax in c.execute(
                "SELECT sachkonto, SUM(betrag_eur), dokument_id, MIN(seite), MAX(seite) FROM wert WHERE ebene='konto' "
                f"AND art='Ergebnis' AND jahr=? AND sachkonto IN ({','.join('?' * len(KONTEN))}) GROUP BY sachkonto",
                (jahr, *KONTEN)):
            zeilen.append({"jahr": jahr, "art": "Ist", "sachkonto": k, "bezeichnung": KONTEN[k], "betrag_eur": round(s, 2),
                           "dokument_id": dok, "seiten": f"S. {smin}–{smax} (Teilergebnispläne)"})
    c = db("haushalt")
    for j, art, k, s in c.execute(
            "SELECT jahr, art, sachkonto, SUM(betrag_eur) FROM wert WHERE ebene='konto' AND art IN ('Ansatz','Finanzplanung') "
            f"AND sachkonto IN ({','.join('?' * len(KONTEN))}) GROUP BY jahr, art, sachkonto", tuple(KONTEN)):
        zeilen.append({"jahr": j, "art": art, "sachkonto": k, "bezeichnung": KONTEN[k], "betrag_eur": round(s, 2),
                       "dokument_id": "HH2027_T1", "seiten": "Teilergebnispläne"})
    zeilen.sort(key=lambda z: (z["sachkonto"], z["jahr"]))
    z10 = {}
    for name in ZEILE10:
        for j, art, b, dok, s in db(name).execute(
                "SELECT jahr, art, betrag_eur, dokument_id, seite FROM wert WHERE ebene='gesamt' AND plan='Ergebnisplan' "
                "AND zeile_nr=10"):
            if art == "Ergebnis" or name == "haushalt":
                z10[j] = {"jahr": j, "art": "Ist" if art == "Ergebnis" else art, "betrag_eur": b, "dokument_id": dok, "seite": s}
    return zeilen, [z10[j] for j in sorted(z10)]


def tariftabelle():
    """{(gruppe, stufe): {jahr: Jahresmittel EUR/Monat}}"""
    t = {}
    for z in lies_csv(TARIF):
        t[(z["gruppe"], z["stufe"])] = {int(k[7:]): float(v) for k, v in z.items() if k.startswith("mittel_") and v}
    return t


# 3 Gruppenmix ---------------------------------------------------------------------------------------------------
def gruppenmix(tab, stufe=STUFE, preisjahr=2025):
    quelle = GRUPPEN_T251 if GRUPPEN_T251.exists() else GRUPPEN_VORL
    gew = {g: v[preisjahr] for (g, s), v in tab.items() if s == stufe and preisjahr in v}
    daten = teil_b(lies_csv(quelle))
    mix, fehlend = {}, set()
    for z in daten:
        if z["art"] not in ("soll", "besetzt_30_06"):
            continue
        g, v = z["gruppe"], float(z["vze"])
        if g not in gew:
            fehlend.add(g)
            continue
        m = mix.setdefault((int(z["jahr"]), z["art"]), {"vze": 0.0, "wert": 0.0, "beleg": f'{z["dokument_id"]} {z["seiten"]}'})
        m["vze"] += v
        m["wert"] += v * gew[g]
    zeilen = [{"jahr": j, "art": a, "vze": round(m["vze"], 3), f"mittelwert_stufe{stufe}_{preisjahr}_eur": round(m["wert"] / m["vze"], 2),
               "beleg": m["beleg"], "quelle_datei": quelle.relative_to(ROOT).as_posix()} for (j, a), m in sorted(mix.items())]
    if fehlend:
        raise SystemExit(f"Gruppen ohne Tabellenwert: {sorted(fehlend)}")
    return zeilen, gew


# 4/5 Zerlegungen ------------------------------------------------------------------------------------------------
def de(x, nk=0):
    """Zahl im deutschen Format (Tausenderpunkt, Dezimalkomma)."""
    return f"{x:,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def anteil(f, gesamt):
    return round(100 * math.log(f) / math.log(gesamt), 1)


def besetzung(jahr):
    quelle = GRUPPEN_T251 if GRUPPEN_T251.exists() else GRUPPEN_VORL
    return {z["gruppe"]: float(z["vze"]) for z in teil_b(lies_csv(quelle)) if int(z["jahr"]) == jahr and z["art"] == "besetzt_30_06"}


def preis(n, tab, stufe, jahr):
    """Summe Monatsentgelt der Besetzung n zum Tabellenstand jahr."""
    return sum(v * tab[(g, stufe)][jahr] for g, v in n.items())


def zerlegung_501200(konten, tab, p, von=2021, bis=2025, stufe=STUFE):
    k = {(z["jahr"], z["sachkonto"]): z["betrag_eur"] for z in konten if z["art"] == "Ist"}
    gesamt = k[(bis, "501200")] / k[(von, "501200")]
    n0, n1 = besetzung(von), besetzung(bis)
    # Tarif: Besetzung von (fest) zu Preisen bis/von (Laspeyres); Struktur: Ø-Wert zu Preisen bis (Paasche) – Produkt exakt
    f_tarif = preis(n0, tab, stufe, bis) / preis(n0, tab, stufe, von)
    f_menge = sum(n1.values()) / sum(n0.values())
    f_struktur = (preis(n1, tab, stufe, bis) / sum(n1.values())) / (preis(n0, tab, stufe, bis) / sum(n0.values()))
    f_ost = next(z["wert"] for z in p if z["parameter"] == "ost_angleichung_faktor_2021_2025")
    f_rest = gesamt / (f_tarif * f_menge * f_struktur * f_ost)
    reihen = [("Anstieg Sachkonto 501200 (Ist)", gesamt, "F", f"DB wert; Ist {von} HH2023_HP, Ist {bis} HH2027_T1"),
              (f"Tarif (Tabellen-Jahresmittel, Gruppenmix {von} fest, Stufe {stufe})", f_tarif, "F/R", "daten/tarif_jahresmittel_2020-2026.csv"),
              ("Besetzte Beschäftigtenstellen am 30.06.", f_menge, "F", "Stellenplan Teil B, Spalte besetzt 30.06."),
              (f"Gruppenmix (Einstufung) der Besetzung, Preise {bis}", f_struktur, "R", f"Stellenplan Teil B × Tabelle {bis} Stufe {stufe}"),
              ("Arbeitszeit und Jahressonderzahlung Ost", f_ost, "S", "parameter.csv ost_angleichung_faktor_2021_2025"),
              ("Rest: Stufen netto, weiche Stellen, Musikschule, Höhergruppierung je Person", f_rest, "R", "Restgröße")]
    return [{"stufe": stufe, "baustein": b, "faktor": round(f, 4), "anteil_log_proz": anteil(f, gesamt) if i else 100.0,
             "art": a, "beleg": q} for i, (b, f, a, q) in enumerate(reihen)]


def zerlegung_konten(konten, z10, von=2021, bis=2025):
    k = {(z["jahr"], z["sachkonto"]): z["betrag_eur"] for z in konten if z["art"] == "Ist"}
    z = {r["jahr"]: r["betrag_eur"] for r in z10}
    diff = z[bis] - z[von]
    zeilen, summe = [], 0.0
    for sk, bez in KONTEN.items():
        d = k.get((bis, sk), 0.0) - k.get((von, sk), 0.0)
        summe += d
        zeilen.append({"sachkonto": sk, "bezeichnung": bez, f"ist_{von}": round(k.get((von, sk), 0.0)),
                       f"ist_{bis}": round(k.get((bis, sk), 0.0)), "veraenderung": round(d), "anteil_proz": round(100 * d / diff, 1)})
    zeilen.append({"sachkonto": "übrige", "bezeichnung": "übrige Personalkonten", f"ist_{von}": "", f"ist_{bis}": "",
                   "veraenderung": round(diff - summe), "anteil_proz": round(100 * (diff - summe) / diff, 1)})
    zeilen.append({"sachkonto": "Zeile 10", "bezeichnung": "Personalaufwendungen gesamt", f"ist_{von}": round(z[von]),
                   f"ist_{bis}": round(z[bis]), "veraenderung": round(diff), "anteil_proz": 100.0})
    return zeilen


# 6 Stellschrauben -----------------------------------------------------------------------------------------------
def stellschrauben(konten, z10, mix, gew, p):
    k = {(z["jahr"], z["sachkonto"]): z["betrag_eur"] for z in konten if z["art"] == "Ist"}
    z = {r["jahr"]: r["betrag_eur"] for r in z10}
    m = {(r["jahr"], r["art"]): r for r in mix}
    monate = next(r["wert"] for r in p if r["parameter"] == "jahresfaktor_monate")
    ag = (k[(2025, "503200")] + k[(2025, "502200")]) / k[(2025, "501200")]
    besetzt_ges = 879.862  # besetzte Stellen 30.06.2025 gesamt, HH2027_T1 S. 38
    je_stelle = z[2025] / besetzt_ges
    basis_tarif = k[(2025, "501200")] + k[(2025, "503200")] + k[(2025, "502200")]
    jahre = sorted(j for (j, a) in m if a == "soll")
    j0, j1 = jahre[0], jahre[-1]
    sp = next(c for c in mix[0] if c.startswith("mittelwert_"))
    drift = (m[(j1, "soll")][sp] / m[(j0, "soll")][sp]) ** (1 / (j1 - j0)) - 1
    hebungen = lies_csv(ROOT / "analysen/personal/ergebnis_2027/ku_kw_vermerke_2027.csv")
    heb_eur, heb_n = 0.0, 0.0
    for h in hebungen:
        von, zu = h["von"].replace("EG ", "E").replace(" ", ""), h["zu"].replace("EG ", "E").replace(" ", "")
        von = "E" + von.lstrip("E").lstrip("0") if von and not von.startswith("S") else von
        zu = "E" + zu.lstrip("E").lstrip("0") if zu and not zu.startswith("S") else zu
        if h["einst_richtung"] == "Hebung" and von in gew and zu in gew:
            heb_n += float(h["anzahl"])
            heb_eur += float(h["anzahl"]) * (gew[zu] - gew[von]) * monate * (1 + ag)
    abgaenge = {2028: 3, 2029: 12, 2030: 26, 2031: 29, 2032: 27}  # HH2027_T1 S. 41
    r = []

    def zeile(nr, schraube, dreh, wirkung, wer, rechnung):
        r.append({"nr": nr, "stellschraube": schraube, "drehung": dreh, "wirkung_eur_jahr": round(wirkung, -3),
                  "wer_entscheidet": wer, "rechenweg": rechnung})

    zeile("S1", "Tarifabschluss", "+1 Prozentpunkt", 0.01 * basis_tarif, "Tarifparteien (extern)",
          f"1 % × (501200+503200+502200 Ist 2025 = {basis_tarif/1e6:.2f} Mio.)")
    zeile("S5", "Stellenzahl", "10 besetzte Stellen weniger", -10 * je_stelle, "Kreistag",
          f"10 × Zeile 10 Ist 2025 / 879,862 besetzte Stellen = {je_stelle/1e3:.1f} TEUR je Stelle")
    zeile("S6", "Wiederbesetzung", "altersbedingte Abgänge 2028–2032 je 3 Monate später besetzen",
          -sum(abgaenge.values()) / 5 * je_stelle * 0.25, "Verwaltung",
          f"Ø {sum(abgaenge.values())/5:.1f} Abgänge/Jahr (HH2027_T1 S. 41) × {je_stelle/1e3:.1f} TEUR × 0,25")
    zeile("S7", "Gruppenmix (Einstufung)", f"Drift einfrieren (Soll {j0}–{j1}: {de(100*drift, 2)} %/Jahr)",
          -drift * basis_tarif, "Verwaltung, Kreistag", f"{100*drift:.2f} % × {basis_tarif/1e6:.2f} Mio.")
    zeile("S8", "Höherbewertungen 2027", f"{heb_n:.0f} Tarifstellen nicht heben", -heb_eur, "Verwaltung, Kreistag",
          f"KU-Vermerke HH2027_T1 S. 126–135: Δ Tabelle 2025 Stufe {STUFE} × {monate} × (1 + {ag:.3f} AG-Anteil)")
    zeile("S12", "Befristete haushaltsfinanziert", "10 von 53 Stellen auslaufen lassen", -10 * je_stelle, "Verwaltung, Kreistag",
          f"10 × {je_stelle/1e3:.1f} TEUR; Bestand 53,0 (HH2027_T1 S. 40)")
    return r, {"ag": ag, "je_stelle": je_stelle, "drift": drift, "basis_tarif": basis_tarif}


def main():
    p = param()
    ti = tarifindex(p, range(2020, 2028))
    konten, z10 = sachkonten()
    tab = tariftabelle()
    mix, gew = gruppenmix(tab)
    z501 = zerlegung_501200(konten, tab, p)
    z501_alt = zerlegung_501200(konten, tab, p, stufe=STUFE_ALT)
    zk = zerlegung_konten(konten, z10)
    hebel, kenn = stellschrauben(konten, z10, mix, gew, p)
    schreibe("tarifindex.csv", ti)
    schreibe("sachkonten.csv", konten)
    schreibe("zeile10.csv", z10)
    schreibe("gruppenmix.csv", mix)
    schreibe("zerlegung_501200.csv", z501 + z501_alt)
    schreibe("zerlegung_konten.csv", zk)
    schreibe("stellschrauben.csv", hebel)
    with open(OUT / "ERGEBNIS.md", "w", encoding="utf-8") as f:
        f.write("# T25 – Modellergebnis (automatisch erzeugt, nicht von Hand ändern)\n\n")
        f.write("## Zerlegung Entgelte Beschäftigte (501200) 2021 → 2025\n\n"
                f"| Baustein | Faktor | Anteil (log.) | Art | Gegenrechnung Stufe {STUFE_ALT}: Anteil |\n|---|---:|---:|---|---:|\n")
        for z, a in zip(z501, z501_alt):
            f.write(f"| {z['baustein']} | {de(z['faktor'], 3)} | {de(z['anteil_log_proz'], 1)} % | {z['art']} | {de(a['anteil_log_proz'], 1)} % |\n")
        f.write("\n## Anstieg Personalaufwand 2021 → 2025 nach Sachkonten\n\n| Konto | Bezeichnung | Veränderung EUR | Anteil |\n|---|---|---:|---:|\n")
        for z in zk:
            f.write(f"| {z['sachkonto']} | {z['bezeichnung']} | {de(z['veraenderung'])} | {de(z['anteil_proz'], 1)} % |\n")
        f.write("\n## Stellschrauben (Wirkung je Jahr, Stand 2025)\n\n| Nr. | Stellschraube | Drehung | EUR/Jahr | wer |\n|---|---|---|---:|---|\n")
        for z in hebel:
            f.write(f"| {z['nr']} | {z['stellschraube']} | {z['drehung']} | {de(z['wirkung_eur_jahr'])} | {z['wer_entscheidet']} |\n")
        f.write(f"\nKennwerte: Aufwand je besetzter Stelle 2025 {de(kenn['je_stelle'])} EUR; AG-Anteil SV+ZVK {de(100*kenn['ag'], 1)} %; "
                f"Gruppendrift Soll {de(100*kenn['drift'], 2)} %/Jahr.\n")
    for z in z501:
        print(f"{z['baustein'][:60]:60s} {z['faktor']:.4f} {z['anteil_log_proz']:6.1f} %")


if __name__ == "__main__":
    main()
