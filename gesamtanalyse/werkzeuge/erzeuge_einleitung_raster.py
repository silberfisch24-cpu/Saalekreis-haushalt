"""Übersichtsgrafik „Raster“ der Einleitung (Teile 1–6) und kleine Wegweiser je Teil.

Aufbau (T20, 18.12.2026):
  Zeile 1 Fundament:   1 Problemstellung → 2 Zielsetzung
  Zeile 2 Maßstab:     3 Handlungsrahmen → 4 Leitlinien und Good Governance   ┐
  Zeile 3 Unser Modell: 5 Grundprinzipien → 6 Grundannahmen                   ┘→ Teil D
  Pfeil von Zeile 2 nach Zeile 3 („daraus abgeleitet“).

Ausgaben:
  gesamtanalyse/0_einleitung/grafiken/00_raster.svg          große Fassung für die Übersichtsseite 00_uebersicht.md
  gesamtanalyse/0_einleitung/grafiken/00_wegweiser_<n>.svg   gleiche Gestalt, Teil n farbig, Rest grau; erzeuge_pdf.py
                                                              setzt sie an den Kopf jedes Kapitelanfangs der Einleitung
Keine Zahlen; nur Farben aus grafik.py. Aufruf aus dem Repo-Root:
  python3 -I gesamtanalyse/werkzeuge/erzeuge_einleitung_raster.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as gr  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
ZIEL = REPO / "gesamtanalyse" / "0_einleitung" / "grafiken"

# Teil: (Titel, Fragezeilen)
TEILE = {
    1: ("Problemstellung", []),
    2: ("Zielsetzung", []),
    3: ("Handlungsrahmen", ["Was dürfen und müssen wir?", "Gesetz, Aufsicht, Kreisumlage"]),
    4: ("Leitlinien und Good Governance", ["Was hat sich bewährt?", "Was tun und wie steuern"]),
    5: ("Grundprinzipien", ["Nach welchen Regeln", "rechnen wir?"]),
    6: ("Grundannahmen", ["Mit welchen Zahlen?"]),
}
ZEILE = {1: "fundament", 2: "fundament", 3: "massstab", 4: "massstab", 5: "modell", 6: "modell"}
FARBE = {"fundament": (gr.IST_HELL, gr.IST), "massstab": (gr.GUT_HELL, gr.GUT), "modell": (gr.SCHLECHT_HELL, gr.SCHLECHT)}


def pfeil(svg, x1, y1, x2, y2, farbe=gr.GEDAEMPFT, breite=3, spitze=10):
    """Gerader Pfeil von (x1, y1) nach (x2, y2), waagerecht oder senkrecht."""
    if y1 == y2:
        svg.linie(x1, y1, x2 - spitze, y2, farbe, breite)
        pts = f"{x2:.1f},{y2:.1f} {x2 - spitze:.1f},{y2 - spitze * .6:.1f} {x2 - spitze:.1f},{y2 + spitze * .6:.1f}"
    else:
        svg.linie(x1, y1, x2, y2 - spitze, farbe, breite)
        pts = f"{x2:.1f},{y2:.1f} {x2 - spitze * .6:.1f},{y2 - spitze:.1f} {x2 + spitze * .6:.1f},{y2 - spitze:.1f}"
    svg.add(f'<polygon points="{pts}" fill="{farbe}"/>')


def raster(ziel, aktiv=None):
    """aktiv=n: Wegweiser in derselben Gestalt wie die Hauptgrafik; Teil n farbig, alles andere grau."""
    b, h = 760, 362
    grau = lambda an: aktiv is not None and not an
    titel = ("Die Einleitung baut in drei Ebenen auf: Fundament, Maßstab und unser Modell führen zu Teil D"
             if aktiv is None else f"Wegweiser: Teil {aktiv} {TEILE[aktiv][0]} im Aufbau der Einleitung")
    svg = gr.Svg(titel,
                 "Raster der Teile 1 bis 6: Fundament (1 Problemstellung, 2 Zielsetzung); Maßstab von außen "
                 "(3 Handlungsrahmen, 4 Leitlinien und Good Governance); daraus abgeleitet unser Modell "
                 "(5 Grundprinzipien, 6 Grundannahmen); Maßstab und Modell führen zu Teil D, Maßnahmen je Aufgabe.",
                 b=b, h=h)
    L, BW, GAP, DX, DW = 20, 228, 38, 560, 180     # linker Rand, Kastenbreite, Abstand, Teil D x und Breite
    # Zeile 1: Fundament
    fan = aktiv in (1, 2)
    svg.rect(L, 12, b - 2 * L, 56, gr.IST_HELL, gr.TEXT if fan else None, rx=4)
    if aktiv is None:
        svg.text(L + 14, 38, "Fundament: 1 Problemstellung → 2 Zielsetzung", 16, gr.TEXT, w=600)
    else:
        f1 = gr.TEXT if aktiv == 1 else gr.GEDAEMPFT
        f2 = gr.TEXT if aktiv == 2 else gr.GEDAEMPFT
        svg.add(f'<text x="{L + 14}" y="38" font-size="16" fill="{gr.GEDAEMPFT}">Fundament: '
                f'<tspan fill="{f1}" font-weight="{600 if aktiv == 1 else 400}">1 Problemstellung</tspan> → '
                f'<tspan fill="{f2}" font-weight="{600 if aktiv == 2 else 400}">2 Zielsetzung</tspan></text>')
    svg.text(L + 14, 57, "Warum wir handeln müssen und woran wir uns messen", 12, gr.GEDAEMPFT)
    zeilen = {"massstab": (104, "Maßstab (von außen)", (3, 4)), "modell": (250, "Unser Modell", (5, 6))}
    kh = 96
    for name, (y, label, (a, c)) in zeilen.items():
        hell, kraeftig = FARBE[name]
        svg.text(L, y - 8, label, 12.5, gr.GEDAEMPFT if grau(aktiv in (a, c)) else kraeftig, w=600)
        for i, n in enumerate((a, c)):
            x = L + i * (BW + GAP)
            an = aktiv == n
            svg.rect(x, y, BW, kh, gr.IST_HELL if grau(an) else hell, gr.TEXT if an else None, rx=4)
            titel, fragen = TEILE[n]
            tf = gr.GEDAEMPFT if grau(an) else gr.TEXT
            svg.text(x + 12, y + 26, f"{n} {titel}", 14 if len(titel) < 24 else 12.5, tf, w=600)
            for j, f in enumerate(fragen):
                svg.text(x + 12, y + 50 + j * 18, f, 12, tf)
        pfeil(svg, L + BW + 4, y + kh / 2, L + BW + GAP - 2, y + kh / 2)
        pfeil(svg, L + 2 * BW + GAP + 4, y + kh / 2, DX - 4, y + kh / 2)
    # daraus abgeleitet: Zeile 2 → Zeile 3
    xm = L + BW + GAP / 2
    pfeil(svg, xm, 104 + kh + 6, xm, 250 - 22, gr.GEDAEMPFT, 2.5, 9)
    svg.text(xm + 10, 104 + kh + 22, "daraus abgeleitet", 11.5, gr.GEDAEMPFT)
    # Teil D
    dg = aktiv is not None
    svg.rect(DX, 104, DW, 250 + kh - 104, gr.IST_HELL if dg else gr.GUT, rx=4)
    svg.text(DX + 14, 104 + 28, "Teil D", 16, gr.GEDAEMPFT if dg else gr.WEISS, w=600)
    svg.text(DX + 14, 104 + 52, "Maßnahmen", 12.5, gr.GEDAEMPFT if dg else gr.WEISS)
    svg.text(DX + 14, 104 + 70, "je Aufgabe", 12.5, gr.GEDAEMPFT if dg else gr.WEISS)
    svg.schreibe(ziel)


def main():
    raster(ZIEL / "00_raster.svg")
    for n in TEILE:
        raster(ZIEL / f"00_wegweiser_{n}.svg", aktiv=n)
    print(f"Raster und {len(TEILE)} Wegweiser nach {ZIEL.relative_to(REPO)}")


if __name__ == "__main__":
    main()
