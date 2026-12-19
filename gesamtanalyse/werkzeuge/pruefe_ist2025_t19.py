"""Plausibilitätslauf Ist 2025 (HH 2027) je Produkt – Beitrag T19 zur Mastertabelle.

Bezug (DOKUPRAXIS §7): Ist 2025 aus HH 2027 („Ergebnis 2025“, vorläufig) ist der einzige Ansatz.
Geprüft wird jedes Produkt gegen
  (1) Ist 2024 (HH 2026, Spalte „Ergebnis 2024“) und
  (2) den eigenen Trend: lineare Ausgleichsgerade über die vorhandenen Produkt-Ist-Werte
      2021 (HH 2023), 2023 (HH 2025) und 2024 (HH 2026), fortgeschrieben auf 2025.
      Ist 2020 und 2022 liegen auf Produktebene nicht vor (HH 2022/2024 nur Gesamtebene).
Kenngrößen: Zuschussbedarf (= −Zeile 25 „Ergebnis“) und ordentliche Aufwendungen (Zeile 17).
Eintrag, wenn die Abweichung gegen Ist 2024 UND gegen den Trend je mindestens 0,25 Mio. EUR
und 20 % beträgt (ohne Trend: nur gegen Ist 2024, Hinweis „kein Trend“).
Schreibt nur die Zeilen mit gemeldet_von=T19 in gesamtanalyse/qa/AUFFAELLIGKEITEN_IST2025.csv;
Zeilen anderer Threads bleiben unverändert.

Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/werkzeuge/pruefe_ist2025_t19.py
"""
import csv
import io
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZIEL = ROOT / "gesamtanalyse" / "qa" / "AUFFAELLIGKEITEN_IST2025.csv"
KOPF = ["produkt_nr", "bezeichnung", "kenngroesse", "ist_2024", "ist_2025", "erwartet_nach_trend",
        "abweichung", "hinweis", "fundstelle", "gemeldet_von", "pruefung_ja2025", "frage_kaemmerei"]
WER = "T19"
SCHWELLE_EUR = 250_000
SCHWELLE_ANTEIL = 0.20

# Jahr -> (Datenbank, dokument_id) für Produkt-Ist („Ergebnis“)
QUELLEN = {
    2021: ("haushalt_2023.sqlite", "HH2023_HP"),
    2023: ("haushalt_2025.sqlite", "HH2025_T1"),
    2024: ("haushalt_2026.sqlite", "HH2026_T1"),
    2025: ("haushalt.sqlite", "HH2027_T1"),
}
KENNGROESSEN = {25: ("Zuschussbedarf", -1), 17: ("Ordentliche Aufwendungen", 1)}


def lade():
    """{(zeile, produkt): {jahr: (wert, seite)}} und Bezeichnungen aus HH 2027."""
    daten = {}
    for jahr, (db, dok) in QUELLEN.items():
        con = sqlite3.connect(f"file:{ROOT / 'db' / db}?mode=ro", uri=True)
        for prod, zeile, betrag, seite in con.execute(
                "SELECT produkt_nr, zeile_nr, betrag_eur, seite FROM wert WHERE dokument_id=? AND ebene='produkt'"
                " AND zeile_nr IN (17, 25) AND jahr=? AND art='Ergebnis'", (dok, jahr)):
            vz = KENNGROESSEN[zeile][1]
            daten.setdefault((zeile, prod), {})[jahr] = ((betrag or 0.0) * vz, seite)
        con.close()
    con = sqlite3.connect(f"file:{ROOT / 'db' / 'haushalt.sqlite'}?mode=ro", uri=True)
    namen = dict(con.execute("SELECT produkt_nr, bezeichnung FROM produkt"))
    con.close()
    return daten, namen


def trend_2025(reihe):
    """Lineare Ausgleichsgerade über die Ist-Jahre vor 2025 (mind. 2 Punkte), Wert für 2025."""
    pkt = [(j, reihe[j][0]) for j in (2021, 2023, 2024) if j in reihe]
    if len(pkt) < 2:
        return None
    mx = sum(j for j, _ in pkt) / len(pkt)
    my = sum(w for _, w in pkt) / len(pkt)
    sxx = sum((j - mx) ** 2 for j, _ in pkt)
    b = sum((j - mx) * (w - my) for j, w in pkt) / sxx
    return my + b * (2025 - mx)


def deutlich(ist, bezug):
    d = ist - bezug
    return abs(d) >= SCHWELLE_EUR and abs(d) >= SCHWELLE_ANTEIL * max(abs(bezug), 1.0)


def mio(x):
    return "" if x is None else f"{x / 1e6:.2f}".replace(".", ",")


def pruefe():
    daten, namen = lade()
    zeilen = []
    for (zeile, prod), reihe in sorted(daten.items(), key=lambda kv: (kv[0][1], -kv[0][0])):
        if 2025 not in reihe:
            continue
        name, _ = KENNGROESSEN[zeile]
        ist25, s25 = reihe[2025]
        ist24, s24 = reihe.get(2024, (None, None))
        trend = trend_2025(reihe)
        fund = f"HH2027_T1 S. {s25}" + (f"; HH2026_T1 S. {s24}" if s24 else "")
        if ist24 is None:
            if abs(ist25) >= SCHWELLE_EUR:
                hinweis = "Produkt ohne Ist 2024 (neu oder umgegliedert)"
                zeilen.append([prod, namen.get(prod, ""), name, "", mio(ist25), "", "", hinweis, fund])
            continue
        if not deutlich(ist25, ist24):
            continue
        if trend is not None and not deutlich(ist25, trend):
            continue
        d24 = ist25 - ist24
        richtung = "höher" if d24 > 0 else "niedriger"
        anteil = abs(d24) / max(abs(ist24), 1.0)
        proz = "über 500 %" if anteil > 5 else f"{anteil:.0%}".replace("%", " %")
        if trend is None:
            hinweis = f"{mio(abs(d24))} Mio. ({proz}) {richtung} als Ist 2024; kein Trend (nur Ist 2024)"
            abw = d24
        else:
            jahre = "/".join(str(j) for j in (2021, 2023, 2024) if j in reihe)
            hinweis = (f"{mio(abs(d24))} Mio. ({proz}) {richtung} als Ist 2024; "
                       f"Trend aus Ist {jahre}")
            abw = ist25 - trend
        if ist24 * ist25 < 0:
            hinweis += "; Vorzeichenwechsel"
        if prod.startswith("537"):
            hinweis += "; Abfallwirtschaft gebührenfinanziert (im Modell haushaltsneutral)"
        zeilen.append([prod, namen.get(prod, ""), name, mio(ist24), mio(ist25), mio(trend),
                       mio(abw), hinweis, fund])
    return [z + [WER, "", ""] for z in zeilen]


def schreibe(neu):
    alt = []
    if ZIEL.exists():
        with ZIEL.open(encoding="utf-8", newline="") as f:
            alt = [r for r in csv.reader(f, delimiter=";")][1:]
    fremd = [r for r in alt if len(r) >= 10 and r[9] != WER]
    # bereits eingetragene Prüfergebnisse (JA 2025, Kämmerei-Frage) je Schlüssel übernehmen
    erhalten = {(r[0], r[2]): r[10:12] for r in alt if len(r) >= 12 and r[9] == WER}
    for r in neu:
        if (r[0], r[2]) in erhalten:
            r[10:12] = erhalten[(r[0], r[2])]
    puffer = io.StringIO()
    w = csv.writer(puffer, delimiter=";", lineterminator="\n")
    w.writerow(KOPF)
    w.writerows(fremd + neu)
    ZIEL.parent.mkdir(parents=True, exist_ok=True)
    ZIEL.write_text(puffer.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    ergebnis = pruefe()
    schreibe(ergebnis)
    print(f"T19-Plausibilitätslauf Ist 2025: {len(ergebnis)} Auffälligkeiten -> {ZIEL.relative_to(ROOT)}")
