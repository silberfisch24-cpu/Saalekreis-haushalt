"""Gemeinsame SVG-Bausteine der Gesamtanalyse (T20.V, Auftrag T20 17.12.2026).

Zusammengeführt aus erzeuge_ab.py (T20.AB), erzeuge_c.py (T20.C) und erzeuge_steckbrief_daten.py (Pilot T20.D05).
Alle Generatoren zeichnen damit gleich: gleiche Farben (Atlas, helles Schema), gleiche Schrift, gleiche Achsen.

Regeln (DOKUPRAXIS §2):
  - Farben mit fester Bedeutung: GUT/SCHLECHT nur für Richtung (günstig/ungünstig), IST/PLAN grau für Bezug,
    RECHTSBINDUNG nur als Kennfarbe der Stufe, AMPEL nur in Ampelübersichten (Bewertung).
  - Ist durchgezogen bzw. gefüllt, Plan gestrichelt bzw. hell mit gestricheltem Rand.
  - Lücken: Wert None → kein Balken, Linie wird unterbrochen. Nie als Null zeichnen, nie interpolieren.
  - Titel = Aussage als Bildunterschrift im Dokument, nicht im SVG (T20); Quelle unter jeder Grafik (`Svg.quelle`).

Benutzung:
  import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import grafik as g
  svg = g.Svg("Der Zuschussbedarf steigt bis 2030", "Säulen Ist 2020–2025, Plan 2026–2030")
  y = g.saeulen(svg, [("2024", 1.2, "Ist"), ("2025", None, "Ist"), ("2026", 1.4, "Plan")])
  svg.quelle("Quelle: HH2027_T1 S. 511 (Zeile 25)"); svg.schreibe(pfad)
"""
import json, math
from pathlib import Path

# ------------------------------------------------------------------ Farben und Schrift (Atlas, helles Schema)
TEXT = "#17211f"          # --fg
GEDAEMPFT = "#5b6b67"     # --muted
RASTER = "#d5dedb"        # --line
IST = "#6e7b77"           # --ist (Bezug, Ist-/Plangrau)
GUT = "#0072b2"           # --gut  (günstig, Richtung)
SCHLECHT = "#c84f00"      # --schlecht (ungünstig, Richtung)
GUT_HELL = "#cce3f0"      # Füllung Plan, günstig (20 % von GUT)
SCHLECHT_HELL = "#f6dcc9" # Füllung Plan, ungünstig
GUT_ZUSATZ = "#9cc9e6"    # zusätzlicher Anteil (z. B. Best Case über realistisch)
IST_HELL = "#e7ecea"
WEISS = "#ffffff"
AMPEL = {"rot": "#c0392b", "gelb": "#d9a400", "grün": "#2e8b57"}   # nur für Ampelübersichten (Bewertung)
RECHTSBINDUNG = {"echte Pflicht": "#6e7b77", "Pflicht mit Spielraum": "#0c6466", "freiwillig": "#6b4c9a"}
SCHRIFT = "IBM Plex Sans, Arial, sans-serif"
STRICH_PLAN = "6 4"
LUECKE = "k. A."          # Beschriftung einer fehlenden Säule


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def de(x, nk=1, vz=False):
    """Zahl deutsch formatiert (Tausenderpunkt, Dezimalkomma); None → LUECKE."""
    if x is None:
        return LUECKE
    s = f"{x:+,.{nk}f}" if vz else f"{x:,.{nk}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def leer(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


# ------------------------------------------------------------------ Zeichenfläche
class Svg:
    """SVG mit Titel (Aussage), Beschreibung (Barrierefreiheit) und Quellzeile.
    Standard (T20, 17.12.2026): Titel = Aussage steht als Bildunterschrift im Dokument, nicht im SVG;
    im SVG nur als <title> für Barrierefreiheit. titel_sichtbar=True nur für Einzelbilder außerhalb der Dokumente."""

    def __init__(self, titel, beschreibung="", b=760, h=420, titel_sichtbar=False):
        self.b, self.h, self.teile, self.titel = b, h, [], titel
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {b} {h}" width="{b}" height="{h}" '
                 f'font-family="{SCHRIFT}" font-size="12" role="img" aria-labelledby="t d">')
        self.add(f'<title id="t">{esc(titel)}</title>')
        self.add(f'<desc id="d">{esc(beschreibung)}</desc>')
        self.add(f'<rect width="{b}" height="{h}" fill="{WEISS}"/>')
        if titel_sichtbar:
            self.text(20, 28, titel, 17, TEXT, w=600)

    def add(self, s):
        self.teile.append(s)

    def text(self, x, y, t, size=12, fill=TEXT, anchor="start", w=None):
        fw = f' font-weight="{w}"' if w else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{fw}>'
                 f'{esc(t)}</text>')

    def linie(self, x1, y1, x2, y2, farbe=RASTER, breite=1, strich=None):
        d = f' stroke-dasharray="{strich}"' if strich else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{farbe}" '
                 f'stroke-width="{breite}"{d}/>')

    def pfad(self, punkte, farbe, breite=2.5, strich=None):
        if len(punkte) < 2:
            return
        d = f' stroke-dasharray="{strich}"' if strich else ""
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in punkte)
        self.add(f'<polyline points="{pts}" fill="none" stroke="{farbe}" stroke-width="{breite}"{d}/>')

    def punkt(self, x, y, farbe, r=3.5, hohl=False):
        if hohl:
            self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{WEISS}" stroke="{farbe}" stroke-width="2"/>')
        else:
            self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{farbe}"/>')

    def rect(self, x, y, w, h, fill, stroke=None, strich=None, rx=2):
        s = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
        d = f' stroke-dasharray="{strich}"' if strich else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0.5):.1f}" height="{max(h, 0.5):.1f}" rx="{rx}" '
                 f'fill="{fill}"{s}{d}/>')

    def quelle(self, *zeilen):
        y = self.h - 12 - 15 * (len(zeilen) - 1)
        for z in zeilen:
            self.text(20, y, z, 11, GEDAEMPFT)
            y += 15

    def inhalt(self):
        return "\n".join(self.teile + ["</svg>"]) + "\n"

    def schreibe(self, pfad):
        pfad = Path(pfad)
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(self.inhalt(), encoding="utf-8")


class SvgFussnote(Svg):
    """Wie Svg, aber ohne Quellzeile im Bild (DOKUPRAXIS §7, 17.12.2026): Die Quelle steht als Fußnote im Dokument.
    quelle() merkt sich die Zeilen (Attribut quellen) und kürzt das Bild um den Platz, den sie eingenommen hätten."""

    def quelle(self, *zeilen):
        self.quellen = list(zeilen)
        alt_kopf = f'viewBox="0 0 {self.b} {self.h}" width="{self.b}" height="{self.h}"'
        alt_rect = f'<rect width="{self.b}" height="{self.h}" fill="{WEISS}"/>'
        self.h -= 15 * len(zeilen) + 4
        self.teile[0] = self.teile[0].replace(alt_kopf, f'viewBox="0 0 {self.b} {self.h}" width="{self.b}" height="{self.h}"')
        self.teile = [t.replace(alt_rect, f'<rect width="{self.b}" height="{self.h}" fill="{WEISS}"/>') for t in self.teile]


# ------------------------------------------------------------------ Achsen
def schritt_fuer(vmin, vmax, ziel=5):
    """Runder Rasterschritt (1, 2, 2,5, 5 × 10^n) für etwa `ziel` Linien."""
    spanne = max(vmax - vmin, 1e-9)
    roh = spanne / ziel
    p = 10 ** math.floor(math.log10(roh))
    for f in (1, 2, 2.5, 5, 10):
        if roh <= f * p:
            return f * p
    return 10 * p


def achse_y(svg, vmin, vmax, schritt, oben, unten, links, rechts, einheit="Mio. EUR"):
    """Waagerechte Rasterlinien mit Beschriftung; Nulllinie dunkler. Gibt y(v) zurück."""
    y = lambda v: oben + (vmax - v) / (vmax - vmin) * (unten - oben)
    nk = 0 if float(schritt).is_integer() else (1 if (schritt * 10).is_integer() else 2)
    t = math.floor(vmin / schritt + 1e-9) * schritt
    while t <= vmax + 1e-9:
        if t >= vmin - 1e-9:
            svg.linie(links, y(t), rechts, y(t), GEDAEMPFT if abs(t) < 1e-9 else RASTER, 1)
            svg.text(links - 8, y(t) + 4, de(t, nk), 11, GEDAEMPFT, "end")
        t += schritt
    if links >= 60:
        svg.text(links - 8, oben - 12, einheit, 11, GEDAEMPFT, "end")
    else:                                   # schmaler Rand: Einheit linksbündig, damit nichts abgeschnitten wird
        svg.text(4, oben - 12, einheit, 11, GEDAEMPFT)
    return y


def runde_bereich(vmin, vmax, schritt):
    """Achsengrenzen auf volle Rasterschritte, damit oben und unten eine beschriftete Linie steht."""
    return math.floor(vmin / schritt + 1e-9) * schritt, math.ceil(vmax / schritt - 1e-9) * schritt


def bereich(werte, mit_null=True, rand=0.1):
    vs = [v for v in werte if not leer(v)]
    if not vs:
        return 0.0, 1.0
    lo, hi = min(vs), max(vs)
    if mit_null:
        lo, hi = min(0, lo), max(0, hi)
    d = (hi - lo) * rand or 1
    return (lo - d if lo < 0 else lo), (hi + d if hi > 0 else hi)


# ------------------------------------------------------------------ Diagrammarten
def saeulen(svg, werte, oben=60, unten=330, links=70, rechts=740, vmin=None, vmax=None, schritt=None,
            beschriftung=True, einheit="Mio. EUR", nk=1):
    """Säulen. werte: Liste (label, wert, art) mit art Ist|Plan. Farbe nach Vorzeichen (positiv GUT, negativ SCHLECHT).
    wert None = Lücke: keine Säule, Beschriftung LUECKE."""
    lo, hi = bereich([w for _, w, _ in werte], rand=0.02)
    auto = vmin is None and vmax is None
    vmin = lo if vmin is None else vmin
    vmax = hi if vmax is None else vmax
    schritt = schritt or schritt_fuer(vmin, vmax)
    if auto:
        vmin, vmax = runde_bereich(vmin, vmax, schritt)
    y = achse_y(svg, vmin, vmax, schritt, oben, unten, links, rechts, einheit)
    breite = (rechts - links) / max(len(werte), 1)
    for i, (lab, v, art) in enumerate(werte):
        x, w = links + i * breite + breite * 0.18, breite * 0.64
        svg.text(x + w / 2, unten + 18, lab, 11.5, TEXT, "middle")
        if leer(v):
            svg.text(x + w / 2, y(0) - 5, LUECKE, 11, GEDAEMPFT, "middle")
            continue
        top, h = (y(v), y(0) - y(v)) if v >= 0 else (y(0), y(v) - y(0))
        if art == "Ist":
            svg.rect(x, top, w, h, GUT if v >= 0 else SCHLECHT)
        else:
            svg.rect(x, top, w, h, GUT_HELL if v >= 0 else SCHLECHT_HELL, GUT if v >= 0 else SCHLECHT, "4 3")
        if beschriftung:
            if v >= 0:
                svg.text(x + w / 2, top - 5, de(v, nk), 11, TEXT, "middle")
            elif h > 22:   # in der Säule; auf voller Farbe weiß
                svg.text(x + w / 2, top + 15, de(v, nk), 11, WEISS if art == "Ist" else TEXT, "middle", 600 if art == "Ist" else None)
            else:
                svg.text(x + w / 2, top + h + 14, de(v, nk), 11, TEXT, "middle")
    return y


def segmente(jahre, werte):
    """Zerlegt eine Reihe an Lücken: [[(jahr, wert), …], …]. Fehlende oder None-Jahre trennen, nichts wird überbrückt."""
    out, akt = [], []
    for j in jahre:
        v = werte.get(j)
        if leer(v):
            if akt:
                out.append(akt)
            akt = []
        else:
            akt.append((j, v))
    if akt:
        out.append(akt)
    return out


def linien(svg, reihen, jahre, vmin=None, vmax=None, schritt=None, oben=70, unten=330, links=70, rechts=700,
           einheit="Mio. EUR", nk=1):
    """Linien je Reihe. reihen: Liste dict(name, werte={jahr: wert|None}, farbe, strich=None, hohl=False,
    beschriftung=None|'letzter'). Lücken unterbrechen die Linie. Gibt (x, y) zurück."""
    alle = [v for r in reihen for v in r["werte"].values()]
    lo, hi = bereich(alle, mit_null=False, rand=0.02)
    vmin = lo if vmin is None else vmin
    vmax = hi if vmax is None else vmax
    schritt = schritt or schritt_fuer(vmin, vmax)
    vmin, vmax = runde_bereich(vmin, vmax, schritt)
    y = achse_y(svg, vmin, vmax, schritt, oben, unten, links, rechts, einheit)
    x = lambda j: links + (j - jahre[0]) / max(jahre[-1] - jahre[0], 1) * (rechts - links)
    for j in jahre:
        svg.text(x(j), unten + 18, str(j), 11.5, TEXT, "middle")
    belegt = []
    for r in reihen:
        teile = segmente(jahre, r["werte"])
        for seg in teile:
            svg.pfad([(x(j), y(v)) for j, v in seg], r["farbe"], 2.5, r.get("strich"))
            for j, v in seg:
                svg.punkt(x(j), y(v), r["farbe"], 3, r.get("hohl", False))
        if r.get("beschriftung") == "letzter" and teile:
            jl, vl = teile[-1][-1]
            yy = y(vl) + 4
            while any(abs(yy - b) < 13 for b in belegt):
                yy += 13
            belegt.append(yy)
            svg.text(x(jl) + 8, yy, f"{r['name']} {de(vl, nk)}", 11.5, r["farbe"], "start", 600)
    return x, y


def zeitreihe_ist_plan(svg, reihe, jahre, oben=70, unten=330, links=70, rechts=700, einheit="Mio. EUR", nk=2,
                       beschriften=(), vmin=0):
    """Eine Größe über die Jahre: Ist durchgezogen (TEXT), Plan gestrichelt grau, an das letzte Ist angeschlossen.
    reihe: {jahr: (wert|None, 'Ist'|'Plan')}. Lücken unterbrechen. beschriften: Jahre mit Wertlabel."""
    ist = {j: v for j, (v, a) in reihe.items() if a == "Ist"}
    plan = {j: v for j, (v, a) in reihe.items() if a == "Plan"}
    letzte_ist = max((j for j, v in ist.items() if not leer(v)), default=None)
    if letzte_ist is not None and plan and min(plan) == letzte_ist + 1 and not leer(plan[min(plan)]):
        plan = {letzte_ist: ist[letzte_ist], **plan}
    x, y = linien(svg, [dict(name="Ist", werte=ist, farbe=TEXT),
                        dict(name="Plan", werte=plan, farbe=IST, strich=STRICH_PLAN, hohl=True)],
                  jahre, vmin=vmin, oben=oben, unten=unten, links=links, rechts=rechts, einheit=einheit, nk=nk)
    for j in beschriften:
        v = reihe.get(j, (None, ""))[0]
        if not leer(v):
            svg.text(x(j), y(v) - 9, de(v, nk), 12, TEXT, "middle", 600)
    return x, y


def balken_h(svg, zeilen, oben=40, links=170, rechts=60, zeile=24, einheit="Mio. EUR", nk=2, schritt=None):
    """Waagerechte Balken je Punkt. zeilen: Liste dict(label, wert, farbe=IST, teile=[(wert, farbe), …] von rechts innen).
    wert None = Lücke: kein Balken, Beschriftung LUECKE."""
    werte = [z["wert"] for z in zeilen if not leer(z["wert"])]
    vmax = max(werte, default=1) or 1
    schritt = schritt or schritt_fuer(0, vmax)
    obere = math.ceil(vmax / schritt) * schritt
    x = lambda v: links + (svg.b - links - rechts) * v / obere
    unten = oben + zeile * len(zeilen)
    t = 0.0
    while t <= obere + 1e-9:
        svg.linie(x(t), oben - 4, x(t), unten, RASTER)
        svg.text(x(t), unten + 14, de(t, 1), 11, GEDAEMPFT, "middle")
        t += schritt
    svg.text(links - 22, unten + 14, einheit, 11, GEDAEMPFT, "end")
    for i, z in enumerate(zeilen):
        yy = oben + i * zeile
        svg.text(links - 8, yy + 15, z["label"], 12, TEXT, "end")
        if leer(z["wert"]):
            svg.text(links + 5, yy + 15, LUECKE, 11, GEDAEMPFT)
            continue
        svg.rect(x(0), yy + 4, x(z["wert"]) - x(0), zeile - 8, z.get("farbe", IST), rx=0)
        rechts_x = z["wert"]
        for wert, farbe in z.get("teile", []):
            if not leer(wert) and wert > 0:
                svg.rect(x(rechts_x - wert), yy + 4, x(wert) - x(0), zeile - 8, farbe, rx=0)
                rechts_x -= wert
        svg.text(x(z["wert"]) + 5, yy + 15, de(z["wert"], nk), 12, TEXT, "start", 600)
    return x


# ------------------------------------------------------------------ Legenden
def legende(svg, x, y, eintraege):
    """eintraege: Liste (name, farbe, art) mit art 'linie' | 'linie_plan' | 'flaeche' | 'flaeche_plan'."""
    for name, farbe, art in eintraege:
        if art.startswith("linie"):
            svg.linie(x, y - 4, x + 22, y - 4, farbe, 3, STRICH_PLAN if art == "linie_plan" else None)
            x2 = x + 28
        else:
            plan = art == "flaeche_plan"
            hell = {GUT: GUT_HELL, SCHLECHT: SCHLECHT_HELL}.get(farbe, IST_HELL)
            svg.rect(x, y - 10, 12, 10, hell if plan else farbe, farbe if plan else None, "3 2" if plan else None)
            x2 = x + 18
        svg.text(x2, y, name, 11.5, TEXT)
        x = x2 + 16 + 6.3 * len(name)


def legende_ist_plan(svg, x, y, ist="Ist (Jahresabschluss bzw. vorläufig)", plan="Plan / Finanzplanung"):
    svg.rect(x, y - 10, 10, 10, GUT)
    svg.rect(x + 12, y - 10, 10, 10, SCHLECHT)
    svg.text(x + 28, y, ist, 11.5, TEXT)
    x2 = x + 40 + 6.2 * len(ist)
    svg.rect(x2, y - 10, 10, 10, GUT_HELL, GUT, "3 2")
    svg.rect(x2 + 12, y - 10, 10, 10, SCHLECHT_HELL, SCHLECHT, "3 2")
    svg.text(x2 + 28, y, plan + " · blau = günstig, orange = ungünstig", 11.5, TEXT)


# ------------------------------------------------------------------ Ablage
def speichere(ordner, pid, daten, svg=None, erzeugt_von="", n=1):
    """Schreibt <ordner>/daten/<id>.json und optional <ordner>/grafiken/<id>_<n>.svg (Namensregeln T20.V)."""
    ordner = Path(ordner)
    (ordner / "daten").mkdir(parents=True, exist_ok=True)
    kopf = {"id": pid, "erzeugt_von": erzeugt_von} if erzeugt_von else {"id": pid}
    (ordner / "daten" / f"{pid}.json").write_text(json.dumps({**kopf, **daten}, ensure_ascii=False, indent=1) + "\n",
                                                  encoding="utf-8")
    if svg:
        svg.schreibe(ordner / "grafiken" / f"{pid}_{n}.svg")
