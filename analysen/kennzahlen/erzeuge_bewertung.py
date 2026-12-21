"""T28 Stufe 4: Bewertung aller Grund- und Kennzahlen und Ziele des HH 2027 nach Raster W6 (WISSENSBASIS.md).

Liest kennzahlen_hh2027.csv und produkte_inventar.csv (erzeuge_inventar.py), vorbilder.csv (erzeuge_produktrecherche.py)
und die Vorjahrestabellen vorjahre/kennzahlen_HH2025_T1.csv, vorjahre/kennzahlen_HH2026_T1.csv. Schreibt:
- bewertung_kennzahlen.csv: je Grund-/Kennzahl Ebene, Prüfmerkmale, Plan-Ist 2024/2025, Stufen Aussage/Vorhersage/Steuerung
- bewertung_ziele.csv: je Produkt Zahl der Zielsätze, messbar, Richtung, Art, mit Kennzahl gemessen
- bewertung_produkte.csv: je Produkt die beste Stufe je Kriterium und eine Gesamtnote
Die Stufen sind regelbasiert (Regeln unten, [E] Einstufung); Grenzfälle sind in BERICHT.md beschrieben.
Aufruf aus dem Repo-Root: python3 -I analysen/kennzahlen/erzeuge_bewertung.py
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysen" / "kennzahlen"
GRENZE_PLAN_IST = 0.10  # Arbeitsannahme W6, Stufe 2 Vorhersage

KONTEXT = r"Einwohner|Bruttogrundfläche|km- ?Länge|Kfz-Bestand|Veranlagte|Fläche"
PROZESS = r"Erfüllungsstand|Bearbeitungs|Dauer|Frist|Prüfungen|Kontrollen|Überwachung"
WIRKUNG = r"Rückholquote|Quote|Integration|Organisationsgrad"
VERHAELTNIS = r"\bje\b|pro |durchschn|Durchschnitt|quote|Quote|grad|Grad|Klassenstärke|%"


def norm(s):
    return re.sub(r"[^a-z0-9äöüß]", "", s.lower())


def zahl(s):
    return float(s) if s not in ("", None) else None


def ebene(name, einheit):
    t = f"{name} {einheit}"
    if re.search(KONTEXT, name):
        return "K"
    if re.search(WIRKUNG, name):
        return "W"
    if re.search(r"Erfüllungsstand|Bearbeitungsdauer|Frist", name):
        return "P"
    if "€" in t or re.search(r"Kosten|Aufwend|Erträge|Fördermittel|Zuwendung|Mittel\b|Projektmittel|Projetkmittel", name):
        return "F" if re.search(VERHAELTNIS, name) else "I"
    return "O"


def vorjahre():
    """(produkt_nr, kennzahl normiert) -> {('plan', 2024): Wert, ('ist', 2024): Wert, ('plan', 2025): Wert}"""
    d = {}
    for dok, nutzen in (("HH2025_T1", {(2024, "Plan"): ("plan", 2024), (2025, "Plan"): ("plan", 2025)}),
                        ("HH2026_T1", {(2024, "Ergebnis"): ("ist", 2024)})):
        with open(OUT / "vorjahre" / f"kennzahlen_{dok}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                k = nutzen.get((int(r["jahr"]), r["art"]))
                if k:
                    d.setdefault((r["produkt_nr"], norm(r["kennzahl"])), {})[k] = float(r["wert"])
    return d


def abweichung(plan, ist):
    if plan is None or ist is None or ist == 0:
        return None
    return (plan - ist) / abs(ist)


def stufen(z, ziele_text):
    """Regeln Raster W6 [E]."""
    eb, verh = z["ebene"], z["verhaeltniszahl"] == "ja"
    werte_da = z["ist_vorhanden"] == "ja"
    # Aussage
    if eb == "K" or not z["einheit"]:
        aussage = 0
    elif verh and eb in ("W", "P", "F"):
        aussage = 2
    elif verh:
        aussage = 2 if eb == "O" else 1
    else:
        aussage = 1
    if aussage == 2 and z["zielpfad"] == "ja" and z["im_ziele_text"] == "ja":
        aussage = 3
    # Vorhersage
    treffer = [abs(a) <= GRENZE_PLAN_IST for a in (z["_a24"], z["_a25"]) if a is not None]
    if not werte_da:
        vorhersage = 0
    elif treffer and all(treffer) and eb in ("O", "I", "F", "K"):
        vorhersage = 2
    else:
        vorhersage = 1
    # Steuerung
    if eb == "K" or not werte_da:
        steuerung = 0
    elif z["zielpfad"] == "ja" and z["im_ziele_text"] == "ja":
        steuerung = 2
    else:
        steuerung = 1
    return aussage, vorhersage, steuerung


def main():
    with open(OUT / "produkte_inventar.csv", encoding="utf-8") as f:
        produkte = {r["produkt_nr"]: r for r in csv.DictReader(f, delimiter=";")}
    with open(OUT / "kennzahlen_hh2027.csv", encoding="utf-8") as f:
        kz = list(csv.DictReader(f, delimiter=";"))
    with open(OUT / "vorbilder.csv", encoding="utf-8") as f:
        vorbild_worte = {norm(w) for v in csv.DictReader(f, delimiter=";") for w in re.findall(r"\w{6,}", v["kennzahl"])}
    vj = vorjahre()

    zeilen = []
    for r in kz:
        nr, name, einheit = r["produkt_nr"], r["kennzahl"], r["einheit"]
        ist25, p26, p27, p30 = (zahl(r[k]) for k in ("ist_2025", "plan_2026", "plan_2027", "plan_2030"))
        v = vj.get((nr, norm(name)), {})
        a24 = abweichung(v.get(("plan", 2024)), v.get(("ist", 2024)))
        a25 = abweichung(v.get(("plan", 2025)), ist25)
        ziele = produkte[nr]["ziele"]
        worte = [w for w in re.findall(r"\w{6,}", name) if not re.match(r"(?i)anzahl|insgesamt|durchschn", w)]
        planwerte = [x for x in (p26, p27, p30) if x is not None]
        z = {
            "produkt_nr": nr, "bezeichnung": r["bezeichnung"], "aufgabenart": r["aufgabenart"], "tabelle": r["tabelle"],
            "kennzahl": name, "einheit": einheit, "ebene": ebene(name, einheit),
            "verhaeltniszahl": "ja" if re.search(VERHAELTNIS, name) else "nein",
            "ist_vorhanden": "ja" if ist25 is not None else "nein",
            "plan_konstant_2027_2030": r["plan_konstant_2027_2030"],
            "zielpfad": "ja" if len(set(planwerte)) > 1 or (ist25 is not None and p27 is not None and p27 != ist25) else "nein",
            "keine_streuung": "ja" if len({x for x in [ist25] + planwerte if x is not None}) == 1 else "nein",
            "im_ziele_text": "ja" if any(w.lower() in ziele.lower() for w in worte) else "nein",
            "exogen": "ja" if re.search(KONTEXT, name) else "nein",
            "vergleichbar_vorbild": "ja" if any(norm(w) in vorbild_worte for w in worte) else "nein",
            "ist_2025": r["ist_2025"], "plan_2025_hh2025": v.get(("plan", 2025), ""),
            "abw_plan_ist_2025": f"{a25:.3f}" if a25 is not None else "",
            "plan_2024_hh2025": v.get(("plan", 2024), ""), "ist_2024_hh2026": v.get(("ist", 2024), ""),
            "abw_plan_ist_2024": f"{a24:.3f}" if a24 is not None else "",
            "_a24": a24, "_a25": a25, "beleg": r["beleg"],
        }
        z["aussage"], z["vorhersage"], z["steuerung"] = stufen(z, ziele)
        zeilen.append(z)

    felder = [k for k in zeilen[0] if not k.startswith("_")]
    with open(OUT / "bewertung_kennzahlen.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(zeilen)

    # Ziele je Produkt
    zz, pz = [], []
    for nr, p in produkte.items():
        saetze = [s.strip(" -–•") for s in re.split(r"\s[-–•]\s|^- |\n", " " + p["ziele"]) if len(s.strip(" -–•")) > 3]
        messbar = [s for s in saetze if re.search(r"\d", s)]
        richtung = [s for s in saetze if re.search(r"(?i)senk|steiger|erhöh|reduz|verringer|verbesser|ausbau|abbau|verkürz|mindest|höchst", s)]
        aufgabe = [s for s in saetze if re.search(r"(?i)sicherstell|gewährleist|durchführ|erfüll|umsetz|bearbeit|wahrnehm|beratung|betreuung|unterstütz", s)]
        eigene = [z for z in zeilen if z["produkt_nr"] == nr]
        gemessen = any(z["im_ziele_text"] == "ja" for z in eigene)
        art = ("Leistungs-/Wirkungsziel" if richtung and messbar else "Ziel mit Richtung, ohne Maß" if richtung
               else "Aufgabe/Maßnahme" if aufgabe or saetze else "kein Ziel")
        zz.append({"produkt_nr": nr, "bezeichnung": p["bezeichnung"], "zielsaetze": len(saetze),
                   "messbar_zahl": len(messbar), "mit_richtung": len(richtung), "aufgabe_massnahme": len(aufgabe),
                   "art": art, "smart": "teilweise" if messbar else "nein" if saetze else "",
                   "mit_kennzahl_gemessen": "ja" if gemessen else "nein", "beleg": p["beleg"]})
        best = {k: max([z[k] for z in eigene], default=0) for k in ("aussage", "vorhersage", "steuerung")}
        pz.append({"produkt_nr": nr, "bezeichnung": p["bezeichnung"], "produktgruppe": p["produktgruppe"],
                   "budget": p["budget"], "aufgabenart": p["aufgabenart"], "zuschuss_plan_2027": p["zuschuss_plan_2027"],
                   "recherchetiefe": p["recherchetiefe"], "grund_kennzahlen": len(eigene),
                   "verhaeltniszahlen": sum(z["verhaeltniszahl"] == "ja" for z in eigene),
                   "ebenen": " ".join(sorted({z["ebene"] for z in eigene})),
                   **{f"beste_{k}": v for k, v in best.items()},
                   "summe_beste": sum(best.values()), "zielart": art,
                   "plan_konstant_anteil": f"{sum(z['plan_konstant_2027_2030'] == 'ja' for z in eigene) / len(eigene):.2f}" if eigene else ""})

    for name, daten in (("bewertung_ziele.csv", zz), ("bewertung_produkte.csv", pz)):
        with open(OUT / name, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(daten[0]), delimiter=";")
            w.writeheader()
            w.writerows(daten)
    mit_pi = sum(1 for z in zeilen if z["_a25"] is not None)
    print(f"{len(zeilen)} Grund-/Kennzahlen bewertet, Plan-Ist 2025 für {mit_pi}; {len(zz)} Produkte mit Zielen")


if __name__ == "__main__":
    main()
