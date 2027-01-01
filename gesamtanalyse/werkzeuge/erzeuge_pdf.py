#!/usr/bin/env python3
"""Steckbrief-Dateien (Markdown mit YAML-Kopf) → HTML → PDF (A4 hoch), Look and Feel nach DOKUPRAXIS §2.

Fünf Seitentypen: Titel/Auf einen Blick, Kapitelanfang, Übersicht (folgt), Steckbrief (1 Seite),
Kurzsteckbrief (½ Seite, zwei je Seite). Gedruckt wird nur der sichtbare Teil; „Weitere Details“ bleiben in der
Quelldatei (Anhang folgt mit dem Gesamtdokument). Die Belege aus den Details erscheinen als Fußzeile.
Fußnoten `[^n]` (auch die Quelle hinter einer Grafik, DOKUPRAXIS §7) stehen als Marke im Text bzw. in der
Bildunterschrift und mit ihrem Text in der Fußzeile; Zeilen „Quelle: …“ unter Grafiken werden nur noch aus Altbeständen gelesen.
DOKUPRAXIS §10: Anmerkungen `[^N]` stehen untereinander, Quellenfußnoten `[^qN]` kurz und fortlaufend in einer Zeile.

Aufruf (Repo-Root):
  python3 -I gesamtanalyse/werkzeuge/erzeuge_pdf.py --muster        Muster-PDF des Piloten (Titel, Kapitel TH 05,
                                                                    zwei volle, eine Seite Kurzsteckbriefe)
  python3 -I gesamtanalyse/werkzeuge/erzeuge_pdf.py --th 05         alle Seiten eines Teilhaushalts
  python3 -I gesamtanalyse/werkzeuge/erzeuge_pdf.py --einleitung    Lese-PDF Einleitung Teil 1–6 und Anhänge am Stück
                                                                    (Titelseite, Inhalt, je Teil Kapitelanfang und
                                                                    Dokumente, danach anhang/; Details weggelassen)
  … --nur-html                                                      ohne PDF (kein Chromium nötig)
Ausgabe: gesamtanalyse/F_gesamtdokument/muster/<name>.html und .pdf
PDF über Chromium/Chrome im Headless-Modus (Umgebungsvariable CHROME oder Suche im Pfad).
"""
import argparse
import datetime
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
GA = REPO / "gesamtanalyse"
WZ = Path(__file__).resolve().parent
AUSGABE = GA / "F_gesamtdokument" / "muster"
STAND = "Datenstand HH 2027 (beschlossen, BV 062/2026)"
LESER = "Entwurf für Landrat, Dezernentinnen und Kreistag"   # Leserkreis jeder Lesefassung (STEUERUNG Abschnitt 8)

# Prüfung interner Begriffe (STEUERUNG Abschnitt 8 Punkt 4, DOKUPRAXIS A3): was der Leser nicht sehen darf, maschinell erkennbar.
FREIGABE_MUSTER = [
    ("Dateipfad oder Dateiname", r"[\w./-]+\.(?:md|py|json|csv|sqlite|svg|html)\b|\b(?:gesamtanalyse|analysen|scripts|docs|raw|data|werkzeuge)/"),
    ("Regelwerk oder Steuerung", r"\b(?:DOKUPRAXIS|STEUERUNG|ARBEITSWEISE|Dokupraxis|Steuerungsseite|Regelwerk)\b|\bRegel [A-D]\d\b"),
    ("Thread, PR, Branch, Commit", r"(?<![\w_])T\d{1,2}(?:\.[A-Z0-9]+)?(?![\w])|\bPR ?#?\d+|#\d{3}\b|\b(?:Thread|Branch|Commit|Koordinator|Prüfthread|Gate)\b"),
    ("Arbeitsvermerk", r"wird noch ausgewertet|noch auszuwerten|folgt später|\bTODO\b|\bFIXME\b|noch in Arbeit|Platzhalter|\?\?\?"),
    ("Name", r"\bChristian\b"),
]


def sichtbarer_text(h):
    h = re.sub(r"(?s)<(style|script)[^>]*>.*?</\1>", " ", h)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))


def freigabe_pruefung(h):
    """Treffer (Art, Fundstelle mit Umfeld) für die Freigabe einer Lesefassung."""
    text = re.sub(r"\s+", " ", sichtbarer_text(h))
    treffer = []
    for art, muster in FREIGABE_MUSTER:
        for m in re.finditer(muster, text):
            treffer.append((art, text[max(0, m.start() - 40):m.end() + 40].strip()))
    return treffer

sys.path.insert(0, str(WZ))
import grafik  # noqa: E402  gemeinsame Farben (Atlas hell, T20.V)

RB_FARBE = grafik.RECHTSBINDUNG
AMPEL = grafik.AMPEL


# ------------------------------------------------------------------ Markdown (nur der in der Vorlage genutzte Teil)
def trenne_kopf(text):
    if text.startswith("---\n"):
        ende = text.find("\n---", 4)
        return yaml.safe_load(text[4:ende]) or {}, text[ende + 4:].lstrip("\n")
    return {}, text


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[(R|E|M|KI)\]", r'<span class="kz">[\1]</span>', t)
    t = re.sub(r"\[\^(\w+)\]", r'<sup class="fn">\1</sup>', t)
    return t


def fussnoten(rumpf):
    """Fußnoten-Definitionen `[^n]: Text` aus dem sichtbaren Teil lösen (DOKUPRAXIS §7: Quellen, auch zu
    Abbildungen, nur in der Fußnote). Gibt (Rumpf ohne Definitionen, [(marke, text), …]) zurück."""
    noten = []

    def nimm(m):
        noten.append((m.group(1), m.group(2).strip()))
        return ""
    # Definitionen außerhalb von <details> einsammeln, auch wenn sie hinter dem Details-Block stehen
    stuecke = re.split(r"(<details\b.*?</details>)", rumpf, flags=re.S)
    stuecke = [s if s.startswith("<details") else re.sub(r"^\[\^(\w+)\]:[ \t]*(.+)$\n?", nimm, s, flags=re.M)
               for s in stuecke]
    return "".join(stuecke), noten


def fussnoten_html(noten):
    """DOKUPRAXIS §10: Anmerkungen `[^N]` untereinander, Quellenfußnoten `[^qN]` kurz und fortlaufend
    nebeneinander in einer Zeile darunter."""
    anm = "".join(f'<div class="fnote"><sup>{html.escape(m)}</sup> {inline(t)}</div>'
                  for m, t in noten if not ist_quelle(m))
    q = " · ".join(f'<span class="qnote"><sup>{html.escape(m)}</sup> {inline(t)}</span>'
                   for m, t in noten if ist_quelle(m))
    return anm + (f'<div class="fnote quellen">{q}</div>' if q else "")


def ist_quelle(marke):
    """Quellenfußnote nach DOKUPRAXIS §10: Marke q1, q2, …"""
    return re.fullmatch(r"q\d+", marke) is not None


def bild(src, basis, alt, marke=""):
    """Grafik mit Titel (Aussage) als Bildunterschrift; die Fußnotenmarke der Quelle steht direkt dahinter."""
    pfad = (basis / src).resolve()
    cap = f"<figcaption>{inline(alt)}{inline(marke)}</figcaption>"
    if pfad.suffix == ".svg" and pfad.exists():
        svg = pfad.read_text(encoding="utf-8")
        svg = re.sub(r'\swidth="\d+"\sheight="\d+"', ' width="100%"', svg, count=1)
        return f"<figure>{cap}{svg}</figure>"
    return f'<figure>{cap}<div class="fehlt">Grafik fehlt: {html.escape(src)}</div></figure>'


def zahl(z):
    """Deutsche Zahl aus einer Zelle lesen; None bei Lücke („–“)."""
    z = re.sub(r"\[\^\w+\]|\((ü|v)\)", "", z).strip()
    if z in ("–", "-", ""):
        return None
    return float(z.replace(".", "").replace(",", "."))


def de(x, stellen=1, vorzeichen=False):
    t = f"{x:+.{stellen}f}" if vorzeichen else f"{x:.{stellen}f}"
    return t.replace(".", ",")


def grundrechnung_html(kopfzeile, zeilen):
    """DOKUPRAXIS §12: Kasten „Grundrechnung“, einheitlich in allen Analysen (Muster T25, 20.12.2026).

    Markdown-Form (zwischen `::: grundrechnung <Bereich> [^qN]` und `:::`):
        kosten: 55,31 | 73,76            Ist 2020 | Ist 2025 in Mio. EUR; gedruckt mit einer Nachkommastelle,
                                         gerechnet mit den angegebenen Stellen
        zuschuss: 2,0 (ü) | 2,6          (ü) = übertragene Rechnung; (v) = vorläufiges Ist (Entwurf); – = Lücke
        notiz: (ü) übertragen: …         höchstens ein Satz zu übertragenen Werten oder Lücken
    Steigerung gesamt und pro Jahr rechnet das Werkzeug aus den beiden Ist-Werten (keine Handrechnung)."""
    felder = {}
    for z in zeilen:
        if ":" in z:
            k, v = z.split(":", 1)
            felder[k.strip().lower()] = v.strip()
    zelle = lambda c: inline(c).replace("(ü)", '<span class="ue">(ü)</span>').replace("(v)", '<span class="ue">(v)</span>')
    rumpf = ""
    for schluessel, name in (("kosten", "Gesamtkosten"), ("zuschuss", "Zuschuss")):
        if schluessel not in felder:
            continue
        c = [x.strip() for x in felder[schluessel].split("|")]
        a, b = zahl(c[0]), zahl(c[1])
        if a and b:
            ges, jahr = de((b / a - 1) * 100, 1, True) + " %", de(((b / a) ** (1 / 5) - 1) * 100, 1, True) + " %"
        else:
            ges = jahr = "–"
        wert = lambda roh, x: zelle(roh if x is None else re.sub(r"^[\d.,]+", de(x, 1), roh))
        rumpf += (f'<tr><td>{name}</td><td class="z">{wert(c[0], a)}</td><td class="z">{wert(c[1], b)}</td>'
                  f'<td class="z s">{ges}</td><td class="z s">{jahr}</td></tr>')
    m = re.search(r"\s*(\[\^\w+\])\s*$", kopfzeile)
    bereich, marke = (kopfzeile[:m.start()], inline(m.group(1))) if m else (kopfzeile, "")
    notiz = felder.get("notiz", "")
    return (f'<div class="grundrechnung"><div class="gr-titel">Grundrechnung {inline(bereich.strip())} '
            f'<span class="gr-einheit">· Mio. EUR</span>{marke}</div>'
            '<table><tr><th></th><th class="z">Ist 2020</th><th class="z">Ist 2025</th>'
            f'<th class="z">Steigerung gesamt</th><th class="z">pro Jahr</th></tr>{rumpf}</table>'
            + (f'<div class="gr-notiz">{zelle(notiz)}</div>' if notiz else "") + "</div>")


def md_html(text, basis):
    """Absätze, Listen, Überschriften, Tabellen, Bilder; HTML-Kommentare entfallen."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    aus, liste, tabelle, absatz = [], None, [], []

    def schliesse():
        nonlocal liste, tabelle, absatz
        if absatz:
            aus.append("<p>" + inline(" ".join(absatz)) + "</p>")
            absatz = []
        if liste:
            aus.append(f"</{liste}>")
            liste = None
        if tabelle:
            kopf, *rumpf = [z for z in tabelle if not re.match(r"^\|?\s*:?-{3,}", z)]
            zellen = lambda z: [c.strip() for c in z.strip().strip("|").split("|")]
            aus.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in zellen(kopf)) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in zellen(z)) + "</tr>" for z in rumpf)
                       + "</tbody></table>")
            tabelle = []

    block = None                         # offener Block `::: grundrechnung …` (DOKUPRAXIS §12)
    for zeile in text.splitlines():
        s = zeile.strip()
        if block is not None:
            if s == ":::":
                aus.append(grundrechnung_html(*block))
                block = None
            elif s:
                block[1].append(s)
            continue
        if s.startswith("::: grundrechnung"):
            schliesse()
            block = (s[len("::: grundrechnung"):].strip(), [])
            continue
        m_bild = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)\)(\[\^\w+\])?", s)
        if not s:
            schliesse()
        elif m_bild:
            schliesse()
            aus.append(bild(m_bild.group(2), basis, m_bild.group(1), m_bild.group(3) or ""))
        elif s.startswith("> "):         # grauer Beispielkasten (Redaktion Einleitung, 18.12.2026)
            schliesse()
            aus.append(f'<div class="beispiel">{inline(s[2:])}</div>')
        elif s.startswith("Quelle:"):
            schliesse()
            aus.append(f'<p class="quelle">{inline(s)}</p>')
        elif s.startswith("|"):
            if absatz or liste:
                schliesse()
            tabelle.append(s)
        elif re.match(r"^#{1,4}\s", s):
            schliesse()
            n = len(s.split()[0])
            aus.append(f"<h{n + 1}>{inline(s[n + 1:])}</h{n + 1}>")
        elif re.match(r"^([-*]|\d+\.)\s", s):
            art = "ol" if re.match(r"^\d+\.", s) else "ul"
            if absatz or tabelle:
                schliesse()
            if liste != art:
                if liste:
                    aus.append(f"</{liste}>")
                aus.append(f"<{art}>")
                liste = art
            aus.append("<li>" + inline(re.sub(r"^([-*]|\d+\.)\s", "", s)) + "</li>")
        elif liste and zeile.startswith("  "):
            aus[-1] = aus[-1][:-5] + " " + inline(s) + "</li>"
        else:
            if liste or tabelle:
                schliesse()
            absatz.append(s)
    schliesse()
    return "\n".join(aus)


def teile(rumpf):
    """Sichtbarer Teil in Abschnitte (## …) und Belege aus den Details."""
    details = "\n".join(re.findall(r"<details\b.*?</details>", rumpf, flags=re.S))
    sichtbar = re.sub(r"<details\b.*?</details>", "", rumpf, flags=re.S)
    abschnitte, name, puffer, vorspann = {}, None, [], []
    for z in sichtbar.splitlines():
        m = re.match(r"^##\s+(.*)$", z)
        if m:
            if name:
                abschnitte[name] = "\n".join(puffer)
            name, puffer = m.group(1).strip(), []
        elif name:
            puffer.append(z)
        else:
            vorspann.append(z)
    if name:
        abschnitte[name] = "\n".join(puffer)
    # Verweiszeile „Maßstab: Teil 0 …“ steht im PDF in der Fußzeile
    abschnitte = {n: "\n".join(z for z in v.splitlines() if not z.startswith(("Maßstab:", "Maßstab Teil 0:"))) for n, v in abschnitte.items()}
    belege = re.search(r"###\s+Belege\s*\n(.*?)(?=\n###|\n</details>|$)", details, flags=re.S)
    belege = [re.sub(r"^\s*-\s*", "", z).strip() for z in (belege.group(1).splitlines() if belege else []) if z.strip()]
    return "\n".join(vorspann), abschnitte, belege


def mio(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " Mio. €"


# ------------------------------------------------------------------ Seiten
def kopfleiste(k, kurz=False):
    """DOKUPRAXIS C1: Kopfleiste nur mit Titel und Rechtsbindung (keine Ampel, kein Prüfstand)."""
    rb = k.get("rechtsbindung", "")
    return f"""<div class="kopf" style="--rb:{RB_FARBE.get(rb, '#6e7b77')}">
  <div class="kopf1"><span class="eyebrow">TH {k['th']} · Produkt {k['produkt']}</span><span class="rb">{html.escape(rb)}</span></div>
  <div class="titel">{html.escape(str(k['titel']))}</div>
</div>"""


def massnahmenzeile(k):
    """DOKUPRAXIS C1/B5: Wirkung 2032 (Euro von 2032) · erstes–volles Wirkungsjahr · zahlungswirksam, aus dem Kopf."""
    real, best = k.get("hebel_real_mio") or 0, k.get("hebel_best_mio") or 0
    if not real and not best:
        return '<div class="massnahme"><b>Maßnahme</b> keine mit Betrag</div>'
    zw = {True: "zahlungswirksam", False: "nicht zahlungswirksam"}.get(k.get("zahlungswirksam"), "")
    jahre = f"{k.get('hebel_ab', '')}–{k.get('hebel_voll', '')}".strip("–")
    teile_ = [f"<b>Wirkung 2032</b> {de(real, 2)} Mio. EUR realistisch · {de(best, 2)} Mio. EUR Best Case",
              f"ab {jahre}" if jahre else "", zw]
    return '<div class="massnahme">' + " · ".join(t for t in teile_ if t) + "</div>"


def fusszeile(k, belege=(), noten=()):
    """Fußzeile nur mit Fußnoten (DOKUPRAXIS A7/C1): keine Belegliste, kein Prüfstand, keine Kürzel im Druck."""
    return f'<div class="fuss">{fussnoten_html(noten)}</div>' if noten else ""


def seite_steckbrief(pfad):
    k, rumpf = trenne_kopf(pfad.read_text(encoding="utf-8"))
    rumpf, noten = fussnoten(rumpf)
    _, ab, belege = teile(rumpf)
    kern = md_html(ab.get("Kernaussage", ""), pfad.parent)
    spalten = "".join(f'<div class="spalte"><h3>{t}</h3>{md_html(ab.get(n, ""), pfad.parent)}</div>'
                      for n, t in (("Befund", "Befund"), ("Fragen an die Verwaltung", "Fragen an die Verwaltung"),
                                   ("Chancen (Best Case)", "Chancen (Best Case)")))
    return f"""<section class="seite steckbrief">{kopfleiste(k)}
<div class="kern">{kern}</div>
{massnahmenzeile(k)}
<div class="bfc">{spalten}</div>
{fusszeile(k, belege, noten)}</section>"""


def block_kurz(pfad):
    k, rumpf = trenne_kopf(pfad.read_text(encoding="utf-8"))
    rumpf, noten = fussnoten(rumpf)
    _, ab, belege = teile(rumpf)
    bfc = next((v for n, v in ab.items() if n.startswith("Befund · Fragen")), "")
    zeilen = []
    for z in bfc.splitlines():
        m = re.match(r"^-\s*(Befund|Frage|Chance):\s*(.*)$", z.strip())
        if m:
            zeilen.append(f'<div class="spalte"><h3>{ {"Befund": "Befund", "Frage": "Frage", "Chance": "Chance (Best Case)"}[m.group(1)]}</h3>'
                          f"<p>{inline(m.group(2))}</p></div>")
    return f"""<div class="kurz">{kopfleiste(k, kurz=True)}
<div class="kern">{md_html(ab.get('Kernaussage', ''), pfad.parent)}</div>
{massnahmenzeile(k)}
<div class="bfc">{''.join(zeilen)}</div>
{fusszeile(k, belege, noten)}</div>"""


def seite_kapitel(pfad):
    _, rumpf = trenne_kopf(pfad.read_text(encoding="utf-8"))
    rumpf, noten = fussnoten(rumpf)
    vorspann, ab, _ = teile(rumpf)
    titel = re.sub(r"^#\s*", "", vorspann.strip().splitlines()[0]) if vorspann.strip() else pfad.stem
    th = re.search(r"TH\s?(\d{2})", titel)
    inhalt = ""
    for n, v in ab.items():                # „## Titel {.neue-seite}“ beginnt eine neue Druckseite (Kapitelanfang bis 2 Seiten)
        neu = n.endswith("{.neue-seite}")
        n = n.replace("{.neue-seite}", "").strip()
        klasse = ' class="neue-seite"' if neu else ""
        inhalt += f"<h2{klasse}>{html.escape(n)}</h2>{md_html(v, pfad.parent)}"
    return f"""<section class="seite kapitel"><div class="kapitelband">{'Teil D · Teilhaushalt ' + th.group(1) if th else 'Teil D'}</div>
<h1>{html.escape(titel)}</h1>{inhalt}
{f'<div class="fuss">{fussnoten_html(noten)}</div>' if noten else ''}</section>"""


def seite_titel():
    heute = datetime.date.today().strftime("%d.%m.%Y")
    platz = lambda t: f'<div class="platz">{t}</div>'
    befunde = "".join(f"<li>{platz(f'Befund {i} – folgt aus Teil C–E')}</li>" for i in range(1, 6))
    return f"""<section class="seite titelseite">
<div class="eyebrow">Landkreis Saalekreis · Haushaltskonsolidierung 2028–2032</div>
<h1 class="gross">Gesamtanalyse Haushaltskonsolidierung</h1>
<div class="untertitel">Auf einen Blick · Entwurf {heute} · {STAND}</div>
<h2>Kernaussage</h2>{platz('Drei Sätze: Lücke bis 2032, was sie schließt, was wir vorschlagen (folgt aus Teil C und D).')}
<h2>Lücke bis 2032 und was sie schließt</h2>{platz('Wasserfall-Grafik: Defizit 2032 → Hebel je Teil → verbleibende Lücke (folgt aus Teil C/E).')}
<h2>Die fünf wichtigsten Befunde</h2><ol class="befunde">{befunde}</ol>
<div class="muster-hinweis">MUSTER – Titelseite mit Platzhaltern (Pilot T20.D05)</div>
</section>"""


# ------------------------------------------------------------------ Lese-PDF Einleitung (Teile 1–6) und Anhänge
EINLEITUNG = GA / "0_einleitung"
ANHANG = GA / "anhang"


def anhang_klasse(pfad):
    """Ganze Anhangdatei quer mit Kopf `format: quer`, einzelne Abschnitte mit `## Titel {.quer}` (nur Anhänge; Hauptteil streng Hochformat, R12)."""
    quer = str(trenne_kopf(pfad.read_text(encoding="utf-8"))[0].get("format", "")).strip().lower() == "quer"
    return "seite lesen quer" if quer else "seite lesen"


def abschnitt_html(n, v, ordner):
    """Ein Abschnitt „## Titel“. {.neue-seite} beginnt eine neue Druckseite; {.quer} setzt nur diesen Abschnitt
    auf eigene Seiten im Querformat (breite Tabellen im Anhang, R12), danach geht es hoch weiter."""
    quer = "{.quer}" in n
    titel = inline(n.replace("{.neue-seite}", "").replace("{.quer}", "").strip())
    klasse = ' class="neue-seite"' if "{.neue-seite}" in n and not quer else ""
    h = f"<h2{klasse}>{titel}</h2>{md_html(v, ordner)}"
    return f'<div class="quer-abschnitt">{h}</div>' if quer else h


def fn_hoechste(pfad):
    """Höchste Anmerkungs- und Quellennummer eines Dokuments, z. B. (2, 4) für [^2] und [^q4]."""
    t = pfad.read_text(encoding="utf-8")
    n = [int(x) for x in re.findall(r"\[\^(\d+)\]", t)]
    q = [int(x) for x in re.findall(r"\[\^q(\d+)\]", t)]
    return max(n, default=0), max(q, default=0)


def dokument_lesen(pfad, band=None, wegweiser=None, titel_neu=None, vorsatz="", versatz=(0, 0), fuss_getrennt=False):
    """Ein Kapiteldokument als fortlaufender Lesetext: Titel aus dem Kopf, alle sichtbaren Abschnitte,
    Fußnoten am Ende des Dokuments, „Weitere Details“ weggelassen. titel_neu (Gesamtdruck): Nummer und Titel
    aus gliederung.json statt Kopf, Leitfrage-Zeile entfällt; vorsatz = HTML vor dem Titel."""
    k, rumpf = trenne_kopf(pfad.read_text(encoding="utf-8"))
    if versatz != (0, 0):   # zweites Dokument auf derselben Seite: Fußnoten weiterzählen (gliederung.json „seite: weiter“)
        rumpf = re.sub(r"\[\^(\d+)\]", lambda m: f"[^{int(m.group(1)) + versatz[0]}]", rumpf)
        rumpf = re.sub(r"\[\^q(\d+)\]", lambda m: f"[^q{int(m.group(1)) + versatz[1]}]", rumpf)
    rumpf, noten = fussnoten(rumpf)
    vorspann, ab, _ = teile(rumpf)
    titel = str(k.get("titel") or (re.sub(r"^#\s*", "", vorspann.strip().splitlines()[0]) if vorspann.strip() else pfad.stem))
    rest = "\n".join(z for z in vorspann.strip().splitlines()[1:]) if vorspann.strip().startswith("#") else vorspann
    # Lesefassung (Christian 18.12.2026): Leitfrage des Kapitels in dieselbe Zeile wie der Titel, Dokumente nummeriert
    m_frage = re.search(r"^\*([^*]+\?)\*\s*$", rest, flags=re.M)
    if titel_neu is not None:
        if m_frage:
            rest = rest.replace(m_frage.group(0), "")
        m_frage = None
    if m_frage:
        rest = rest.replace(m_frage.group(0), "")
        titel = f"{titel}: {m_frage.group(1).strip()}"
    m_id = None if titel_neu is not None else re.fullmatch(r"(\d)-(\d\d)", str(k.get("id", "")))
    if titel_neu is not None:
        titel = titel_neu
    if m_id and m_id.group(2) != "00":
        titel = f"{m_id.group(1)}.{int(m_id.group(2))} {titel}"
    inhalt = md_html(rest, pfad.parent) + "".join(  # „## Titel {.neue-seite}“ beginnt wie im Kapitelanfang eine neue Druckseite
        abschnitt_html(n, v, pfad.parent) for n, v in ab.items())
    kopf = f'<div class="kapitelband">{html.escape(band)}</div><h1>{html.escape(titel)}</h1>' if band else \
        f'<h1 class="dok">{html.escape(titel)}</h1>'
    kopf = vorsatz + kopf
    status = ""
    if wegweiser and wegweiser.exists():     # kleiner Wegweiser (Raster, Teil hervorgehoben) am Kopf des Kapitelanfangs
        svg = re.sub(r'\swidth="\d+"\sheight="\d+"', ' width="100%"', wegweiser.read_text(encoding="utf-8"), count=1)
        kopf += f'<div class="wegweiser">{svg}</div>'
    if fuss_getrennt:
        return titel, f"{kopf}{status}{inhalt}", fussnoten_html(noten) if noten else ""
    fuss = f'<div class="fuss lesen">{fussnoten_html(noten)}</div>' if noten else ""
    return titel, f'<div class="lesedok">{kopf}{status}{inhalt}{fuss}</div>'


def teil_dateien(ordner):
    n = ordner.name.split("_")[0]
    erst = [ordner / "00_kapitelanfang.md"] if (ordner / "00_kapitelanfang.md").exists() else []
    return erst + sorted(ordner.glob(f"{n}-*.md"))


def seiten_einleitung():
    """Titelseite, Inhaltsverzeichnis, Übersicht (00_uebersicht.md, falls vorhanden), je Teil eine neue Seite
    (Kapitelband „Einleitung · Teil n“, Wegweiser 00_wegweiser_<n>.svg am Kopf), dann Anhänge."""
    teile_ = sorted((o for o in EINLEITUNG.glob("[1-9]_*") if o.is_dir()), key=lambda o: int(o.name.split("_")[0]))
    inhalt, seiten = [], []
    for ordner in teile_:
        n = ordner.name.split("_")[0]
        name = f"Teil {n} – " + ordner.name.split("_", 1)[1].replace("_", " ").capitalize()
        dateien = teil_dateien(ordner)
        bloecke, titel = [], []
        for i, f in enumerate(dateien):
            t, h = dokument_lesen(f, band=f"Einleitung · Teil {n}" if i == 0 else None,
                                  wegweiser=EINLEITUNG / "grafiken" / f"00_wegweiser_{n}.svg" if i == 0 else None)
            if i == 0 and f.name == "00_kapitelanfang.md":
                name = t
            else:
                titel.append(t)
            bloecke.append(h)
        if not bloecke:
            bloecke = [f'<div class="kapitelband">Einleitung · Teil {n}</div><h1>{html.escape(name)}</h1>'
                       f'<p class="platz">Noch nicht vorgelegt.</p>']
        inhalt.append((name, titel))
        seiten += [f'<section class="seite lesen">{blk}</section>' for blk in bloecke]   # jedes Dokument auf neuer Seite
    uebersicht = EINLEITUNG / "00_uebersicht.md"    # Übersichtsseite mit dem Raster (Text T20.AB) vor Teil 1
    if uebersicht.exists():
        t, h = dokument_lesen(uebersicht, band="Einleitung · Übersicht")
        inhalt.insert(0, (t, []))
        seiten.insert(0, f'<section class="seite lesen">{h}</section>')
    anhaenge = sorted(f for f in ANHANG.glob("AH-*.md") if re.match(r"AH-\d\d_", f.name)) if ANHANG.exists() else []   # Kapitelanhänge AH-Dxx gehören zum Kapitel
    for f in anhaenge:
        t, h = dokument_lesen(f, band="Anhang")
        inhalt.append((t, []))
        seiten.append(f'<section class="{anhang_klasse(f)}">{h}</section>')
    from zoneinfo import ZoneInfo
    stand = datetime.datetime.now(ZoneInfo("Europe/Berlin")).strftime("%d.%m.%Y %H:%M")
    verz = "".join(f"<li><b>{html.escape(n)}</b>" + ("<ul>" + "".join(f"<li>{html.escape(t)}</li>" for t in ts) + "</ul>" if ts else "")
                   + "</li>" for n, ts in inhalt)
    titelseite = f"""<section class="seite titelseite">
<div class="eyebrow">Landkreis Saalekreis · Haushaltskonsolidierung 2028–2032</div>
<h1 class="gross">Gesamtanalyse – Einleitung</h1>
<div class="untertitel">Lesefassung, Entwurf, Stand {stand} Uhr · Teile 1–6 und Anhänge · {STAND}</div>
<h2>Inhalt</h2><ol class="inhalt">{verz}</ol>
<div class="muster-hinweis">{LESER}</div>
</section>"""
    return [titelseite] + seiten


def seiten_teil(buchstabe):
    """Lese-PDF eines Buchstabenteils (A, B, …) im Layout der Einleitung: Titelseite mit Inhalt, Kapitelanfang
    mit Kapitelband, danach jedes Dokument <X>-nn auf neuer Seite (T20.AB, 24.12.2026)."""
    ordner = next((o for o in GA.glob(f"{buchstabe}_*") if o.is_dir()), None)
    if ordner is None:
        raise SystemExit(f"Teil {buchstabe}: kein Ordner gefunden")
    dateien = ([ordner / "00_kapitelanfang.md"] if (ordner / "00_kapitelanfang.md").exists() else []) + \
        sorted(ordner.glob(f"{buchstabe}-*.md")) + sorted(ANHANG.glob(f"AH-{buchstabe}_*.md"))   # Spiegelanhang (A6)
    inhalt, seiten, name = [], [], f"Teil {buchstabe}"
    for i, f in enumerate(dateien):
        t, h = dokument_lesen(f, band=f"Teil {buchstabe}" if i == 0 else None)
        if i == 0 and f.name == "00_kapitelanfang.md":
            name = t
        else:
            inhalt.append(t)
        seiten.append(f'<section class="seite lesen">{h}</section>')
    from zoneinfo import ZoneInfo
    stand = datetime.datetime.now(ZoneInfo("Europe/Berlin")).strftime("%d.%m.%Y %H:%M")
    verz = f"<li><b>{html.escape(name)}</b><ul>" + "".join(f"<li>{html.escape(t)}</li>" for t in inhalt) + "</ul></li>"
    titelseite = f"""<section class="seite titelseite">
<div class="eyebrow">Landkreis Saalekreis · Haushaltskonsolidierung 2028–2032</div>
<h1 class="gross">Gesamtanalyse – {html.escape(name)}</h1>
<div class="untertitel">Lesefassung, Entwurf, Stand {stand} Uhr · {STAND}</div>
<h2>Inhalt</h2><ol class="inhalt">{verz}</ol>
<div class="muster-hinweis">{LESER}</div>
</section>"""
    return [titelseite] + seiten, name


def sonder_dateien(kid):
    """Seiten eines Sonderkapitels (Kopf `id` = kid oder kid-<n>) in D_einzelanalysen/, C_risiken_szenarien/
    oder E_querschnitt/,
    nach id sortiert."""
    treffer = []
    for f in [*(GA / "D_einzelanalysen").glob("TH*/*.md"), *(GA / "C_risiken_szenarien").glob("*.md"),
              *(GA / "E_querschnitt").glob("*.md")]:
        k, _ = trenne_kopf(f.read_text(encoding="utf-8"))
        i = str(k.get("id", ""))
        if i == kid or re.fullmatch(re.escape(kid) + r"-\d+", i):
            treffer.append((0 if i == kid else int(i.rsplit("-", 1)[1]), f, k))
    return [(f, k) for _, f, k in sorted(treffer)]


def seiten_sonder(kid):
    """Sonderkapitel Teil D (DOKUPRAXIS A5/A6): jede Seitendatei auf neuer Seite, erste Seite mit Kapitelband und
    Zeile Rechtsbindung (C1); danach der Spiegel-Anhang anhang/<anhang>_*.md (Kopf `anhang` der ersten Seite)."""
    dateien = sonder_dateien(kid)
    if not dateien:
        raise SystemExit(f"Sonderkapitel {kid}: keine Seiten gefunden")
    seiten = []
    for i, (f, k) in enumerate(dateien):
        _, h = dokument_lesen(f, band=k.get("band") if i == 0 else None)
        if i == 0 and k.get("rechtsbindung"):
            h = h.replace("</h1>", f'</h1><div class="rb-zeile">Rechtsbindung: {inline(str(k["rechtsbindung"]))}</div>', 1)
        seiten.append(f'<section class="seite lesen">{h}</section>')
    ah = dateien[0][1].get("anhang")
    for f in sorted(ANHANG.glob(f"{ah}_*.md")) if ah else []:
        _, h = dokument_lesen(f, band="Anhang")
        seiten.append(f'<section class="{anhang_klasse(f)}">{h}</section>')
    return seiten, dateien[0][1]


# ------------------------------------------------------------------ Gesamtdruck nach gliederung.json (Teile A–D)
GLIEDERUNG = GA / "F_gesamtdokument" / "gliederung.json"


def seiten_gesamt():
    """Gesamtdokument nach der Gliederung A–D (Vorschlag 01.01.2027): Titelseite mit Inhalt, Vorspann mit Leitsatz,
    je Teil eine Eingangsseite (Leitfrage, Abschnitte, Überleitung), Haupt- und Unterabschnitte mit Nummer und Titel aus
    gliederung.json, Teile ohne Dateien nur als Struktur, danach die Anhänge. Dateien und Köpfe bleiben unverändert."""
    import json
    g = json.loads(GLIEDERUNG.read_text(encoding="utf-8"))
    nt = lambda e: (f"{e['nr']} " if e.get("nr") else "") + (e.get("titel") or "")
    seiten, inhalt = [], []
    vorspann = [dokument_lesen(GA / e["datei"], titel_neu=e["titel"])[1] for e in g.get("vorspann", [])]
    offen = [t for t in g["teile"] if not t.get("eintraege")]
    if offen:     # Teile ohne Inhalt nur als Absatz im Vorspann (Gegenlesen Stufe 2)
        vorspann.append('<div class="lesedok"><h2>Was noch folgt</h2>' + "".join(
            f'<p><b>Teil {t["teil"]} – {html.escape(t["titel"])}:</b> {html.escape(t["leitfrage"])} '
            f'Geplant: {html.escape(", ".join(t.get("folgt", [])))}.</p>' for t in offen) + "</div>")
    seiten.append(f'<section class="seite lesen">{"".join(vorspann)}</section>')
    inhalt.append(("So ist die Analyse aufgebaut", []))
    for t in g["teile"]:
        kopf = f"Teil {t['teil']} – {t['titel']}"
        punkte = [nt(e) for e in t.get("eintraege", []) if e.get("nr") and "." not in e["nr"]]
        inhalt.append((kopf, punkte or ["folgt"]))
        if not t.get("eintraege"):
            continue
        vorsatz = ""
        teilseiten = []
        for i, e in enumerate(t["eintraege"]):
            erste = not teilseiten and not vorsatz
            leit = (f'<div class="teilkopf"><span>{html.escape(kopf)}</span> · {html.escape(t["leitfrage"])}</div>'
                    if erste else "")
            band = f"Teil {t['teil']} · {e['nr']}" if e.get("nr") and "." not in e["nr"] else None
            if e.get("datei") is None or not (GA / e["datei"]).exists():   # ohne (vorhandene) Datei: Überschrift vor dem nächsten Eintrag
                vorsatz = (leit + f'<div class="kapitelband">Teil {t["teil"]} · {html.escape(e["nr"])}</div>'
                           f'<h1>{html.escape(nt(e))}</h1>')
                continue
            f = GA / e["datei"]
            weiter = e.get("seite") == "weiter" and teilseiten and not vorsatz   # kurz: auf derselben Seite wie der Vorgänger
            vs = tuple(sum(x) for x in zip(*[fn_hoechste(d) for d in teilseiten[-1][2]])) if weiter else (0, 0)
            _, h, fu = dokument_lesen(f, band=None if (vorsatz or weiter) else band, titel_neu=nt(e),
                                      vorsatz=vorsatz or leit, versatz=vs, fuss_getrennt=True)
            vorsatz = ""
            if weiter:
                alt = teilseiten[-1]
                teilseiten[-1] = (alt[0] + '<div class="gleiche-seite">' + h + "</div>", alt[1] + fu, alt[2] + [f])
            else:
                teilseiten.append((h, fu, [f]))
        if t.get("ueberleitung") and teilseiten:     # Überleitung am Ende des Teils
            h, fu, fs = teilseiten[-1]
            teilseiten[-1] = (h + f'<p class="ueberleitung">{html.escape(t["ueberleitung"])}</p>', fu, fs)
        seiten += [f'<section class="seite lesen"><div class="lesedok">{h}'
                   + (f'<div class="fuss lesen">{fu}</div>' if fu else "") + "</div></section>" for h, fu, _ in teilseiten]
    for e in g.get("anhaenge", []):
        f = GA / e["datei"]
        _, h = dokument_lesen(f, band=e["nr"] or "Anhang", titel_neu=nt(e))
        seiten.append(f'<section class="{anhang_klasse(f)}">{h}</section>')
    inhalt.append(("Anhänge", [nt(e) for e in g.get("anhaenge", [])]))
    from zoneinfo import ZoneInfo
    stand = datetime.datetime.now(ZoneInfo("Europe/Berlin")).strftime("%d.%m.%Y %H:%M")
    verz = "".join(f"<li><b>{html.escape(n)}</b>" + ("<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in ts) + "</ul>" if ts else "")
                   + "</li>" for n, ts in inhalt)
    titelseite = f"""<section class="seite titelseite">
<div class="eyebrow">Landkreis Saalekreis · Haushaltskonsolidierung 2028–2032</div>
<h1 class="gross">Gesamtanalyse Haushaltskonsolidierung</h1>
<div class="untertitel">Lesefassung, Entwurf, Stand {stand} Uhr · Teil A und B, Teil C und D folgen · {STAND}</div>
<h2>Inhalt</h2><ol class="inhalt kompakt">{verz}</ol>
<div class="muster-hinweis">{LESER}</div>
</section>"""
    return [titelseite] + seiten


# ------------------------------------------------------------------ Dokument
def css():
    schriften = WZ / "schriften"
    ff = lambda fam, datei, w, st="normal": (f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};"
                                             f"src:url('{os.path.relpath(schriften / datei, AUSGABE)}') format('woff2')}}")
    return "\n".join([
        ff("IBM Plex Sans", "IBMPlexSans-normal.woff2", "400 600"),
        ff("IBM Plex Sans", "IBMPlexSans-italic.woff2", "400", "italic"),
        ff("IBM Plex Sans Condensed", "IBMPlexSansCondensed-500.woff2", "500"),
        ff("IBM Plex Sans Condensed", "IBMPlexSansCondensed-600.woff2", "600"),
        ff("IBM Plex Mono", "IBMPlexMono-400.woff2", "400"),
        (WZ / "layout.css").read_text(encoding="utf-8")])


def dokument(seiten, titel):
    return (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>{html.escape(titel)}</title>'
            f"<style>{css()}</style></head><body>\n" + "\n".join(seiten) + "\n</body></html>\n")


def kurz_paare(dateien):
    seiten = []
    for i in range(0, len(dateien), 2):
        seiten.append('<section class="seite kurzseite">' + "".join(block_kurz(p) for p in dateien[i:i + 2])
                      + "</section>")
    return seiten


def ist_kurz(p):
    return "## Befund · Fragen · Chancen" in p.read_text(encoding="utf-8")


def chrome():
    for k in [os.environ.get("CHROME"), shutil.which("chromium"), shutil.which("chromium-browser"),
              shutil.which("google-chrome"), "/opt/pw-browsers/chromium/chrome-linux64/chrome"]:
        if k and Path(k).exists():
            return k
    raise SystemExit("Kein Chromium/Chrome gefunden – CHROME=<pfad> setzen oder --nur-html")


def drucke(html_pfad, pdf_pfad):
    subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", f"--print-to-pdf={pdf_pfad}", html_pfad.as_uri()],
                   check=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--muster", action="store_true")
    ap.add_argument("--th")
    ap.add_argument("--einleitung", action="store_true", help="Lese-PDF Einleitung Teil 1–6 und Anhänge")
    ap.add_argument("--nur-html", action="store_true")
    ap.add_argument("--freigabe", action="store_true",
                    help="Lesefassung für die Freigabe: bei Treffern der Freigabeprüfung Abbruch ohne PDF (Exit 1)")
    ap.add_argument("--sonder", help="Sonderkapitel Teil C/D/E nach id der ersten Seite, z. B. D07-HZE oder C-RIS")
    ap.add_argument("--teil", help="Lese-PDF eines Buchstabenteils, z. B. A oder B")
    ap.add_argument("--gesamt", action="store_true", help="Gesamtdokument nach F_gesamtdokument/gliederung.json")
    a = ap.parse_args()
    if a.muster:
        d = GA / "D_einzelanalysen" / "TH05"
        seiten = [seite_titel(), seite_kapitel(d / "00_kapitelanfang.md"),
                  seite_steckbrief(d / "26311_musikschule_merseburg.md"),
                  seite_steckbrief(d / "25212_burg_querfurt.md"),
                  *kurz_paare([d / "26312_musikschule_querfurt.md", d / "28121_kulturfoerderung.md"])]
        name, titel = "MUSTER_Pilot_TH05", "Muster Gesamtanalyse – Pilot Kultur (TH 05)"
    elif a.gesamt:
        seiten = seiten_gesamt()
        name, titel = "GESAMT_A-D_Lesefassung", "Gesamtanalyse Haushaltskonsolidierung"
    elif a.einleitung:
        seiten = seiten_einleitung()
        name, titel = "EINLEITUNG_Teile_1-6_Lesefassung", "Gesamtanalyse – Einleitung Teil 1–6 und Anhänge"
    elif a.teil:
        seiten, tname = seiten_teil(a.teil.upper())
        name, titel = f"TEIL_{a.teil.upper()}_Lesefassung", f"Gesamtanalyse – {tname}"
    elif a.sonder:
        seiten, kopf = seiten_sonder(a.sonder)
        name, titel = f"Sonderkapitel_{a.sonder}", f"Gesamtanalyse – Teil {kopf.get('teil', 'D')}, {kopf.get('titel', a.sonder)}"
    elif a.th:
        d = GA / "D_einzelanalysen" / f"TH{a.th}"
        md = sorted(p for p in d.glob("*.md") if re.match(r"\d{5}_", p.name))
        voll = [p for p in md if not ist_kurz(p)]
        kurz = [p for p in md if ist_kurz(p)]
        voll.sort(key=lambda p: -trenne_kopf(p.read_text(encoding="utf-8"))[0].get("zuschussbedarf_2027_mio", 0))
        kurz.sort(key=lambda p: -trenne_kopf(p.read_text(encoding="utf-8"))[0].get("zuschussbedarf_2027_mio", 0))
        seiten = [seite_kapitel(d / "00_kapitelanfang.md")] + [seite_steckbrief(p) for p in voll] + kurz_paare(kurz)
        for f in sorted(ANHANG.glob(f"AH-D{a.th}_*.md")):     # Anhang des Kapitels (DOKUPRAXIS A6, Spiegelprinzip)
            seiten.append(f'<section class="{anhang_klasse(f)}">{dokument_lesen(f, band=f"Anhang D{a.th}")[1]}</section>')
        name, titel = f"TH{a.th}_Steckbriefe", f"Gesamtanalyse – Teil D, TH {a.th}"
    else:
        ap.error("--muster, --einleitung oder --th angeben")
    AUSGABE.mkdir(parents=True, exist_ok=True)
    h = AUSGABE / f"{name}.html"
    inhalt_html = dokument(seiten, titel)
    h.write_text(inhalt_html, encoding="utf-8")
    print(f"HTML: {h.relative_to(REPO)} ({len(seiten)} Seiten vorgesehen)")
    treffer = freigabe_pruefung(inhalt_html)
    for art, stelle in treffer:
        print(f"FREIGABE {art}: …{stelle}…")
    print(f"Freigabeprüfung: {len(treffer)} Treffer" + (" – nicht freigabefähig" if treffer else " – ohne Befund"))
    if treffer and a.freigabe:
        raise SystemExit(1)
    if not a.nur_html:
        p = AUSGABE / f"{name}.pdf"
        drucke(h, p)
        print(f"PDF:  {p.relative_to(REPO)}")


if __name__ == "__main__":
    main()
