#!/usr/bin/env python3
"""Formprüfung der Gesamtanalyse (T20.Q) gegen DOKUPRAXIS.md Abschnitt 4.

Prüft Steckbriefe (Markdown mit YAML-Kopf) und übrige Dokumente der Teile 0, A–E.
Zahlen prüft P, nicht dieses Skript.

Aufruf aus dem Repo-Root:
  python3 -I gesamtanalyse/qa/pruefe_form.py                      # alle Inhaltsdateien
  python3 -I gesamtanalyse/qa/pruefe_form.py <datei.md> …         # einzelne Dateien
  python3 -I gesamtanalyse/qa/pruefe_form.py --seit origin/main   # im Branch geänderte Dateien
  … --protokoll 261 --kennung D05   schreibt qa/protokolle/PR261_D05.md
  … --stand                          schreibt qa/FORMSTAND.md (alle Dateien + Querschnitt)

Stufen: FEHLER = Regel sicher verletzt (Nachbesserung).
        PRÜFEN = maschineller Verdacht, T20.Q entscheidet von Hand im Protokoll.
Exit-Code 1, wenn mindestens ein FEHLER vorliegt.
"""
import argparse
import csv
import datetime
import html
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
QA = Path(__file__).resolve().parent
INHALT = ["0_einleitung", "0_massstab", "anhang", "A_datenlage", "B_gesamtlage", "C_risiken_szenarien",
          "V_vermoegen", "D_einzelanalysen", "E_querschnitt"]

NICHT_LIEFERUNG = {"qa", "00_steuerung", "register", "werkzeuge"}  # Steuerung T20, Register maschinell
STECKBRIEF_FELDER = {"rechtsbindung"}  # T20 17.12.: Steckbrief = Teil D oder Kopf mit rechtsbindung (DOKUPRAXIS §5)
QUELLENSTAND = {"original", "teilweise", "suchauszug"}  # optionales Kopffeld
# ampel und pruefstand entfallen (DOKUPRAXIS C1, 21.12.2026): nirgends Pflicht, werden ignoriert
PFLICHTFELDER = ["id", "teil", "th", "produkt", "titel", "rechtsbindung",
                 "zuschussbedarf_2027_mio", "hebel_real_mio", "hebel_best_mio", "hebel_ab",
                 "massstab", "status"]
# DOKUPRAXIS A5: Sonderkapitel über mehrere Produkte (Kopf seitentyp: sonderkapitel, produkte: [...]),
# weitere Seiten davon mit id Dxx-<KÜRZEL>-<n> und Mindestkopf
SONDERKAPITEL_FELDER = ["id", "teil", "titel", "rechtsbindung", "status", "produkte"]
SONDERKAPITEL_ID = re.compile(r"D(\d{2})-[A-Z][A-Z0-9]*")
TEILSEITE_ID = re.compile(r"(D(\d{2})-[A-Z][A-Z0-9]*)-\d+")
# Aufbauphase (Christian 18.12.2026, DOKUPRAXIS §9): Formfehler sind bis zur Abnahme nur Hinweise.
# Blockierend bleibt allein Regel 11 (--oeffentlich); Gate/Drift prüft scripts/pruefen.py. Zur Abnahme auf False setzen.
AUFBAUPHASE = True
EINLEITUNG = {"1", "2", "3", "4", "5", "6"}  # Einleitungsteil 1–6 unter 0_einleitung/<n>_…/ (17.12.2026, #292)
TEILE = EINLEITUNG | {"0", "A", "B", "C", "V", "D", "E", "AH"}  # V = Vermögen, Investitionen, Förderung (20.12.2026)  # AH = Anhang (DOKUPRAXIS §8, #308)
RECHTSBINDUNG = {"echte Pflicht", "Pflicht mit Spielraum", "freiwillig"}
STATUS = {"Entwurf", "QA", "P", "vorläufig abgeschlossen", "gemergt", "abgenommen"}
ANHANG_ID = re.compile(r"AH-(\d{2}|[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)?)")  # DOKUPRAXIS D: AH-<Kapitel-ID> (AH-D05, AH-V, AH-G), alt AH-01…03
KENNZEICHEN = {"R", "E", "M", "KI"}  # dazu ◇ = nur Suchauszug (DOKUPRAXIS Abschnitt 3)
# data/aufgabenart.csv (T5, E-010) -> erwartete Rechtsbindung
T5_ZUORDNUNG = {"Pflicht_uebertragen": "echte Pflicht", "Pflicht_eigen_gebunden": "echte Pflicht",
                "Pflicht_eigen_gestaltbar": "Pflicht mit Spielraum", "freiwillig": "freiwillig"}

ABKUERZUNGEN = ["z. B.", "z.B.", "d. h.", "d.h.", "u. a.", "u.a.", "o. Ä.", "i. H. v.", "i. d. R.",
                "ggf.", "bzw.", "ca.", "rd.", "rund.", "vgl.", "Mio.", "Mrd.", "Tsd.", "Abs.", "Nr.",
                "S.", "Dok.", "Anl.", "Kap.", "Ziff.", "lt.", "inkl.", "zzgl.", "max.", "min.",
                "insb.", "einschl.", "Std.", "Pkt.", "Art.", "gem.", "v. a.", "u. ä.", "sog.", "Jh."]

WERTUNG = re.compile(r"\b(zu hoch|zu niedrig|überhöht|unangemessen|unwirtschaftlich|problematisch|"
                     r"kritisch|nicht nachvollziehbar|bedenklich|sollte|müsste|unplausibel|zu teuer)\b", re.I)
ANNAHME = re.compile(r"\b(angenommen|Annahme|unterstellt|geschätzt|Schätzung)\b", re.I)
ZAHL = re.compile(r"(?<![\w.])\d{1,3}(?:\.\d{3})*(?:,\d+)?\s?(?:Mio\.?|Mrd\.?|Tsd\.?|T€|EUR|€|%|Prozent|"
                  r"Stellen|VZÄ|Fälle|Plätze)|(?<![\w.])\d+,\d+(?![\w])")
BELEG = re.compile(r"S\.\s?\d+|Seite\s\d+|\[(?:R|M)\]|\[\^\w+\]|[¹²³⁴⁵⁶⁷⁸⁹]")
PLATZHALTER = re.compile(r"<(?!/?(?:details|summary|br|img|sup|sub|a|b|i|em|strong|span|div|p|table|tr|td|th)\b)"
                         r"[a-zäöüA-ZÄÖÜ0-9–…][^<>\n]{2,}>")
INHALTSTITEL = re.compile(r"^(Entwicklung|Übersicht|Verlauf|Anteil|Vergleich|Darstellung|Zeitreihe|"
                          r"Struktur|Zuschussbedarf \d{4})\b", re.I)


# ---------------------------------------------------------------- Hilfen
def lade_begriffe():
    pfad = QA / "begriffe.csv"
    if not pfad.exists():
        return []
    with pfad.open(encoding="utf-8") as f:
        return [(z["falsch"], z["richtig"], z.get("bereich") or "text")
                for z in csv.DictReader(f) if z["falsch"].strip()]


def lade_massstab(pfad):
    """Maßstab-Kürzel aus MASSSTAB.md: fett gesetzte Listeneinträge „- **GG1 …**“."""
    if not pfad.exists():
        return None
    return set(re.findall(r"^\s*[-*]\s+\*\*([A-Z]{1,3}\d{1,2})\b", pfad.read_text(encoding="utf-8"), flags=re.M))


def trenne_kopf(text):
    if text.startswith("---\n"):
        ende = text.find("\n---", 4)
        if ende > 0:
            return text[4:ende], text[ende + 4:].lstrip("\n")
    return None, text


def ohne_details(text):
    """Sichtbarer Teil: ohne HTML-Kommentare und ohne <details>-Blöcke (verschachtelt erlaubt)."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    aus, tiefe, pos = [], 0, 0
    for m in re.finditer(r"<details\b[^>]*>|</details>", text):
        if tiefe == 0:
            aus.append(text[pos:m.start()])
        tiefe += 1 if m.group().startswith("<details") else -1
        tiefe = max(tiefe, 0)
        pos = m.end()
    if tiefe == 0:
        aus.append(text[pos:])
    return "".join(aus)


def nur_details(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return "\n".join(re.findall(r"<details\b.*?</details>", text, flags=re.S))


def abschnitte(text, ebene=2):
    teile, name, puffer = {}, None, []
    for zeile in text.splitlines():
        m = re.match(r"^(#{%d})\s+(.*?)\s*$" % ebene, zeile)
        if m:
            if name is not None:
                teile[name] = "\n".join(puffer).strip()
            name, puffer = m.group(2), []
        elif name is not None:
            puffer.append(zeile)
    if name is not None:
        teile[name] = "\n".join(puffer).strip()
    return teile


def woerter(text):
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"<[^>]+>", " ", t)
    zeilen = [z for z in t.splitlines() if not re.match(r"^\s*#", z)]
    return len([w for w in " ".join(zeilen).split() if re.search(r"[\wÄÖÜäöüß]", w)])


def saetze(text):
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\*\*|__", "", t)
    for a in ABKUERZUNGEN:
        t = t.replace(a, a.replace(".", "§"))
    t = re.sub(r"(\d)\.(?=\d|\s?(?:Jan|Feb|Mär|Apr|Mai|Jun|Jul|Aug|Sep|Okt|Nov|Dez))", r"\1§", t)
    t = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.", r"\1§\2§", t)
    t = re.sub(r"(?<=\s)(\d{1,2})\.(?=\s[a-zäöü])", r"\1§", t)  # „bis 3. bzw.“
    t = re.sub(r"\b(der|die|das|den|dem|des|zur|zum|im|am|ab|bis|vom|ein|eine|einer|jede|jeder|seit|nach)"
               r"\s(\d{1,2})\.(?=\s)", r"\1 \2§", t, flags=re.I)  # Ordnungszahl „die 2. Stufe“
    teile = [s for s in re.split(r"(?<=[.!?])\s+", t.strip()) if re.search(r"\w", s)]
    return len(teile)


def einheiten(text):
    """Listenpunkte und Absätze als Prüfeinheiten (ohne Überschriften)."""
    aus, puffer = [], []
    for zeile in text.splitlines():
        if re.match(r"^\s*(#|$)", zeile) or re.match(r"^\s*([-*+]|\d+\.)\s", zeile):
            if puffer:
                aus.append(" ".join(puffer))
            puffer = [] if re.match(r"^\s*(#|$)", zeile) else [zeile.strip()]
        else:
            puffer.append(zeile.strip())
    if puffer:
        aus.append(" ".join(puffer))
    return [e for e in aus if e]


def listenpunkte(text):
    return [z.strip() for z in text.splitlines() if re.match(r"^\s*([-*+]|\d+\.)\s", z)]


def offene_tabellen(text):
    zeilen = text.splitlines()
    n = sum(1 for i in range(len(zeilen) - 1)
            if zeilen[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", zeilen[i + 1]))
    return n + len(re.findall(r"<table\b", text))


def grafiken(text):
    aus = [(m.group(1).strip(), m.group(2), m.end()) for m in re.finditer(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)", text)]
    for m in re.finditer(r"<img\b[^>]*>", text):
        src = re.search(r'src="([^"]+)"', m.group())
        alt = re.search(r'alt="([^"]*)"', m.group())
        aus.append((alt.group(1) if alt else "", src.group(1) if src else "", m.end()))
    return aus


def git_geaendert(ref, alle=False):
    erg = subprocess.run(["git", "diff", "--name-only", f"{ref}...HEAD"], cwd=REPO,
                         capture_output=True, text=True, check=True)
    return [REPO / z for z in erg.stdout.split() if alle or z.endswith(".md")]


# ---------------------------------------------------------------- Prüfung einer Datei
class Befund:
    def __init__(self, datei, wurzel):
        self.datei, self.wurzel = datei, wurzel
        self.fehler, self.pruefen, self.info = [], [], {}
        self.kopf = None

    def F(self, regel, text):
        self.fehler.append((regel, text))

    def P(self, regel, text):
        self.pruefen.append((regel, text))

    @property
    def ergebnis(self):
        if self.fehler:
            return "bestanden, Formhinweise für die Endredaktion" if AUFBAUPHASE else "Nachbesserung"
        return "bestanden, Hinweise prüfen" if self.pruefen else "bestanden"

    @property
    def name(self):
        try:
            return str(self.datei.relative_to(REPO))
        except ValueError:
            return str(self.datei)


ARBEITSDATEI = re.compile(r"^(README|.*STATUS|ABGLEICH|VERTIEFUNG|ERFAHRUNGEN|G\d_.*|00_UEBERGABE.*)\.md$", re.I)


def ist_anhang(pfad):
    """Anhang und Arbeitsdateien: Tabellen erlaubt, Kernaussage nur Hinweis."""
    return ("anhang" in pfad.name.lower() or "anhang" in (p.lower() for p in pfad.parts)
            or bool(ARBEITSDATEI.match(pfad.name)))


def pruefe_quellenstand(b, kopf):
    if "quellenstand" in kopf and str(kopf["quellenstand"]).split("#")[0].strip() not in QUELLENSTAND:
        b.F(1, f"Kopf: quellenstand „{kopf['quellenstand']}“ ungültig (original | teilweise | suchauszug)")


def pruefe_anhang_feld(b, kopf):
    """DOKUPRAXIS A6: Jedes Kapitel verweist per Kopf `anhang: AH-nn` auf genau einen Anhang."""
    a = kopf.get("anhang")
    liste = a if isinstance(a, list) else [a] if a not in (None, "") else []
    if not liste:
        b.info["a6_ohne"] = str(kopf["id"])  # erledigt, wenn ein Spiegelanhang AH-<Kapitel-ID> dient (verweise_anhang)
    elif len(liste) > 1:
        b.P("A6", f"Kopf: anhang nennt {len(liste)} Anhänge – genau einer je Kapitel (A6)")
    elif not ANHANG_ID.fullmatch(str(liste[0])):
        b.P("A6", f"Kopf: anhang „{liste[0]}“ – erwartet AH-<Kapitel-ID>")
    else:
        b.info["anhang_ziel"] = str(liste[0])


def pruefe_kopf(b, kopf_roh, text):
    try:
        kopf = yaml.safe_load(kopf_roh) or {}
    except yaml.YAMLError as e:
        b.F(1, f"YAML-Kopf nicht lesbar: {e}".splitlines()[0])
        return None
    if not isinstance(kopf, dict) or "id" not in kopf:
        return None
    teil = str(kopf.get("teil", ""))
    # DOKUPRAXIS §6 (#277): Kapitelanfänge aller Teile einheitlich 00_kapitelanfang.md, id X-00 bzw. Dxx-00
    kapitel_d = teil == "D" and re.fullmatch(r"D\d{2}-00", str(kopf["id"]))
    kapitelanfang = kapitel_d or re.fullmatch(r"[1-6A-CE]-00", str(kopf["id"]))
    if kapitelanfang:
        b.info["kapitelanfang"] = True
        if b.datei.name != "00_kapitelanfang.md":
            b.F(1, f"Kapitelanfang {kopf['id']} muss 00_kapitelanfang.md heißen (§6)")
        titel = str(kopf.get("titel", ""))
        muster = (rf"TH {kopf['id'][1:3]} – \S" if kapitel_d else rf"Teil {teil} – \S")
        if not re.match(muster, titel):
            soll = f"TH {kopf['id'][1:3]} – <Name>" if kapitel_d else f"Teil {teil} – <Name>"
            b.F(1, f"Kapitelanfang: Titel „{titel}“ – erwartet „{soll}“ (§6)")
    elif re.search(r"kapitelanfang", b.datei.name, re.I):
        b.F(1, "Datei heißt Kapitelanfang, Kopf-id ist nicht X-00/Dxx-00 (§6)")
    if teil == "AH":  # DOKUPRAXIS §8: Anhang statt Ausnahme
        b.info["anhang_ah"] = str(kopf["id"])
        if b.datei.parent.name != "anhang":
            b.F(1, "Ablage: Anhang gehört direkt nach anhang/ (§8)")
        m = ANHANG_ID.fullmatch(str(kopf["id"]))
        if not m:
            b.F(1, f"Kopf: id „{kopf['id']}“ – erwartet AH-<Kapitel-ID>, z. B. AH-D05 (alt AH-01) (§8)")
        else:
            nr = str(int(m.group(1))) if m.group(1).isdigit() else m.group(1)
            if not re.match(rf"Anhang (?:{re.escape(nr)}|{re.escape(m.group(1))}) – \S", str(kopf.get("titel", ""))):
                b.F(1, f"Kopf: titel „{kopf.get('titel', '')}“ – erwartet „Anhang {nr} – …“ (§8)")
        b.info["dient_ziel"] = str(kopf.get("dient") or "").strip()
        if not str(kopf.get("dient") or "").strip():
            b.F(1, "Kopf: Feld dient fehlt (Teil oder id, dem der Anhang dient, §8)")
    elif teil in EINLEITUNG:
        rel = b.datei.parent
        if not (rel.parent.name == "0_einleitung" and rel.name.startswith(f"{teil}_")):
            b.F(1, f"Ablage: Teil {teil} gehört direkt nach 0_einleitung/{teil}_<name>/")
        if not re.fullmatch(rf"{teil}-\d{{2}}", str(kopf["id"])):
            b.F(1, f"Kopf: id „{kopf['id']}“ – erwartet {teil}-<nr>, z. B. {teil}-01")
    elif ("0_einleitung" in b.datei.parts and b.datei.name != "README.md"
          and not (b.datei.name == "00_uebersicht.md" and b.datei.parent.name == "0_einleitung" and teil == "0")):
        # Ausnahme: Wegweiser 0_einleitung/00_uebersicht.md (id 0-00, teil 0) vor Teil 1
        b.F(1, f"Ablage: unter 0_einleitung/ nur Teile 1–6 (Kopf teil: „{teil}“)")
    sonder = str(kopf.get("seitentyp", "")).strip().lower() == "sonderkapitel"
    teilseite = not sonder and TEILSEITE_ID.fullmatch(str(kopf["id"]))
    if sonder or teilseite:
        m = (SONDERKAPITEL_ID if sonder else TEILSEITE_ID).fullmatch(str(kopf["id"]))
        b.info["kapitel"] = True
        b.info["sonderkapitel" if sonder else "teilseite"] = str(kopf["id"])
        felder = SONDERKAPITEL_FELDER if sonder else ["id", "teil", "titel"]
        fehlt = [f for f in felder if f not in kopf]
        if fehlt:
            b.F(1, "Kopf: Felder fehlen: " + ", ".join(fehlt))
        if teil != "D" or not m:
            b.F(1, f"Kopf: Sonderkapitel braucht teil D und id Dxx-<KÜRZEL>, z. B. D07-HZE (A5)")
        elif b.datei.parent.name != f"TH{m.group(2) if teilseite else m.group(1)}":
            b.F(1, f"Ablage: Sonderkapitel gehört nach D_einzelanalysen/TH{m.group(2) if teilseite else m.group(1)}/")
        if sonder:
            if kopf.get("rechtsbindung") not in RECHTSBINDUNG:
                b.F(1, f"Kopf: rechtsbindung „{kopf.get('rechtsbindung')}“ ungültig ({' | '.join(sorted(RECHTSBINDUNG))})")
            if kopf.get("status") not in STATUS:
                b.F(1, f"Kopf: status „{kopf.get('status')}“ ungültig ({' | '.join(sorted(STATUS))})")
            pr = kopf.get("produkte")
            if not isinstance(pr, list) or not pr or not all(re.fullmatch(r"\d{5}", str(x)) for x in pr):
                b.F(1, "Kopf: produkte muss eine Liste fünfstelliger Produktnummern sein, z. B. [36331, 36343]")
            elif len(pr) < 2:
                b.P(1, "Sonderkapitel mit nur einem Produkt – Steckbrief genügt (A5: Geld über mehrere Produkte)")
            pruefe_anhang_feld(b, kopf)
        pruefe_quellenstand(b, kopf)
        return None
    if kapitelanfang:
        pruefe_anhang_feld(b, kopf)
    if kapitelanfang or (teil != "D" and not STECKBRIEF_FELDER & set(kopf)):
        # Kapitel- oder Arbeitsdokument (Teil 0, A–C, E ohne Steckbriefkopf): nur Grundfelder
        b.info["kapitel"] = True
        fehlt = [f for f in ["id", "teil", "titel", "status"] if f not in kopf]
        if fehlt:
            b.F(1, "Kopf: Felder fehlen: " + ", ".join(fehlt))
        if teil not in TEILE:
            b.F(1, f"Kopf: teil „{teil}“ ungültig (1–6, 0, A–E, V)")
        if "status" in kopf and kopf["status"] not in STATUS:
            b.P(1, f"Kopf: status „{kopf['status']}“ nicht im Steckbrief-Wertebereich ({' | '.join(sorted(STATUS))})")
        if not str(kopf["id"]).startswith(teil):
            b.P(1, f"Kopf: id „{kopf['id']}“ beginnt nicht mit dem Teil „{teil}“")
        pruefe_quellenstand(b, kopf)
        if "massstab" in kopf:
            b.info["massstab"] = kopf["massstab"]
        return None
    b.kopf = kopf
    pruefe_quellenstand(b, kopf)
    fehlt = [f for f in PFLICHTFELDER if f not in kopf]
    if fehlt:
        b.F(1, "Kopf: Felder fehlen: " + ", ".join(fehlt))
    if teil not in TEILE:
        b.F(1, f"Kopf: teil „{teil}“ ungültig (1–6, 0, A–E, V)")
    if kopf.get("rechtsbindung") not in RECHTSBINDUNG:
        b.F(1, f"Kopf: rechtsbindung „{kopf.get('rechtsbindung')}“ ungültig ({' | '.join(sorted(RECHTSBINDUNG))})")
    if kopf.get("status") not in STATUS:
        b.F(1, f"Kopf: status „{kopf.get('status')}“ ungültig ({' | '.join(sorted(STATUS))})")
    for feld in ["zuschussbedarf_2027_mio", "hebel_real_mio", "hebel_best_mio"]:
        if feld in kopf and not isinstance(kopf[feld], (int, float)):
            b.F(1, f"Kopf: {feld} ist keine Zahl")
    if "hebel_voll" in kopf and not (isinstance(kopf["hebel_voll"], int)
                                     and kopf.get("hebel_ab", 2027) <= kopf["hebel_voll"] <= 2032):
        b.F(1, "Kopf: hebel_voll muss ein Jahr zwischen hebel_ab und 2032 sein")
    if "hebel_ab" in kopf and not (isinstance(kopf["hebel_ab"], int) and 2027 <= kopf["hebel_ab"] <= 2032):
        b.F(1, "Kopf: hebel_ab muss ein Jahr 2027–2032 sein")
    hr, hb = kopf.get("hebel_real_mio"), kopf.get("hebel_best_mio")
    if isinstance(hr, (int, float)) and isinstance(hb, (int, float)) and hr > hb:
        b.F(1, f"Kopf: hebel_real_mio ({hr}) größer als hebel_best_mio ({hb})")
    titel = str(kopf.get("titel", ""))
    if len(titel.split()) > 3:
        b.F(1, f"Kopf: titel „{titel}“ länger als 3 Wörter")
    ms = kopf.get("massstab")
    if not isinstance(ms, list) or not ms:
        b.F(8, "Kopf: massstab leer – Verweis auf Teil 0 fehlt")
    else:
        falsch = [m for m in ms if not re.fullmatch(r"[A-Z]{1,3}\d{1,2}", str(m))]
        if falsch:
            b.F(8, "Kopf: massstab-Kürzel ungültig: " + ", ".join(map(str, falsch)))
    # Teil D: ID, TH, Produkt, Ablageort
    if teil == "D":
        th, prod = str(kopf.get("th", "")), str(kopf.get("produkt", ""))
        if not isinstance(kopf.get("th"), str) or not re.fullmatch(r"\d{2}", th):
            b.F(1, f"Kopf: th „{kopf.get('th')}“ muss zweistellig in Anführungszeichen stehen (\"05\")")
        if not re.fullmatch(r"\d{5}", prod):
            b.F(1, f"Kopf: produkt „{kopf.get('produkt')}“ muss fünfstellig sein")
        if str(kopf["id"]) != f"D{th}-{prod}":
            b.F(1, f"Kopf: id „{kopf['id']}“ passt nicht zu th/produkt (erwartet D{th}-{prod})")
        if b.datei.parent.name != f"TH{th}" or not re.fullmatch(rf"{prod}_[a-z0-9_]+\.md", b.datei.name):
            b.F(1, f"Ablage: erwartet D_einzelanalysen/TH{th}/{prod}_<kurzname>.md (kleingeschrieben)")
    elif not str(kopf["id"]).startswith(teil):
        b.P(1, f"Kopf: id „{kopf['id']}“ beginnt nicht mit dem Teil „{teil}“")
    return kopf


def pruefe_daten(b, kopf):
    """Regel 5: Kopfwerte stammen aus daten/<id>.json (Vorlage) bzw. daten/<produkt>.json (Konzept)."""
    kandidaten = [b.datei.parent / "daten" / f"{kopf['id']}.json"]
    if kopf.get("produkt"):
        kandidaten.append(b.datei.parent / "daten" / f"{kopf['produkt']}.json")
    vorhanden = [k for k in kandidaten if k.exists()]
    if not vorhanden:
        (b.F if kopf.get("teil") == "D" else b.P)(5, f"Datendatei fehlt: {kandidaten[0].relative_to(b.datei.parent)}")
        return
    try:
        daten = json.loads(vorhanden[0].read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        b.F(5, f"Datendatei nicht lesbar: {e}")
        return
    for feld in ["zuschussbedarf_2027_mio", "hebel_real_mio", "hebel_best_mio"]:
        if feld in daten and feld in kopf and isinstance(kopf[feld], (int, float)):
            if abs(float(daten[feld]) - float(kopf[feld])) > 0.005:
                b.F(5, f"Kopf {feld}={kopf[feld]} weicht von Datendatei ({daten[feld]}) ab")
        elif feld in kopf:
            b.P(5, f"{feld} nicht in der Datendatei – Kopfwert nicht maschinell belegt")


_PALETTE = {}


def palette(wurzel):
    """Erlaubte Farben aus werkzeuge/grafik.py (Konstanten bis SCHRIFT); None, wenn das Modul fehlt."""
    if wurzel not in _PALETTE:
        modul = wurzel / "werkzeuge" / "grafik.py"
        farben = None
        if modul.exists():
            kopfteil = modul.read_text(encoding="utf-8").split("\nSCHRIFT", 1)[0]
            farben = {f.lower() for z in kopfteil.splitlines() if re.match(r"[A-Z_]+ *=", z)
                      for f in re.findall(r"#[0-9a-fA-F]{6}\b", z)}
        _PALETTE[wurzel] = farben
    return _PALETTE[wurzel]


def pruefe_svg(b, ziel, alt, wurzel):
    """T20 17.12.: Titel nur als Bildunterschrift/<title>, nicht als sichtbarer Text; Farben nur aus grafik.py."""
    if ziel.suffix != ".svg" or not ziel.exists():
        return
    svg = ziel.read_text(encoding="utf-8")
    titel = re.search(r"<title[^>]*>(.*?)</title>", svg, re.S)
    texte = [re.sub(r"<[^>]+>", "", t).strip() for t in re.findall(r"<text\b[^>]*>(.*?)</text>", svg, re.S)]
    norm = lambda t: re.sub(r"\s+", " ", html.unescape(t)).strip().lower()  # noqa: E731
    kandidaten = {norm(alt)} | ({norm(titel.group(1))} if titel else set())
    if any(norm(t) in kandidaten for t in texte if t):
        b.F(4, f"{ziel.name}: Grafiktitel als sichtbarer Text im SVG – nur Bildunterschrift und <title> (T20)")
    elif re.search(r'<text\b[^>]*font-size="(1[6-9]|[2-9]\d)', svg):
        b.P(4, f"{ziel.name}: großer Text (≥ 16 px) im SVG – sichtbarer Titel?")
    erlaubt = palette(wurzel)
    if erlaubt is not None:
        fremd = sorted({f.lower() for f in re.findall(r"#[0-9a-fA-F]{6}\b", svg)} - erlaubt)
        if fremd:
            b.F(4, f"{ziel.name}: Farben außerhalb der Palette grafik.py: " + ", ".join(fremd[:6]))


def verweise_anhang(befunde, korpus):
    """§8: Der Hauptteil verweist an einer Stelle auf jeden Anhang (id AH-nn im Text eines anderen Dokuments).
    A6: Ein Kopfverweis `anhang: AH-nn` zeigt auf einen vorhandenen Anhang."""
    vorhanden = {m.group(0)[:-1] for p in korpus if p.parent.name == "anhang"
                 for m in [re.match(r"AH-(?:\d{2}|[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)?)_", p.name)] if m}
    dient = {str(b.info.get("dient_ziel")) for b in befunde if b.info.get("dient_ziel")}
    for b in befunde:
        ziel = b.info.get("anhang_ziel")
        if ziel and vorhanden and ziel not in vorhanden:
            b.P("A6", f"Kopf: anhang {ziel} – Anhang nicht gefunden (anhang/{ziel}_….md)")
        ohne = b.info.get("a6_ohne")
        if ohne:
            kap = re.sub(r"-00$", "", ohne)
            spiegel = "AH-" + (kap.split("-")[0] if re.match(r"D\d\d-", kap) else kap)
            if spiegel not in vorhanden and ohne not in dient:
                b.P("A6", f"kein Anhang: Kopf anhang: AH-<Kapitel-ID> oder Spiegelanhang {spiegel} fehlt (A6)")
    for b in befunde:
        ah = b.info.get("anhang_ah")
        if not ah:
            continue
        if not any(ah in p.read_text(encoding="utf-8") for p in korpus
                   if p.resolve() != b.datei.resolve() and "anhang" not in p.parts):
            b.P(8, f"Anhang {ah}: kein Hauptdokument verweist darauf (§8: ein Satz oder eine Fußnote im Hauptteil)")


def pruefe_datei(pfad, wurzel, begriffe, massstab_codes, t5):
    b = Befund(pfad, wurzel)
    text = pfad.read_text(encoding="utf-8")
    kopf_roh, rumpf = trenne_kopf(text)
    kopf = pruefe_kopf(b, kopf_roh, rumpf) if kopf_roh is not None else None
    sichtbar, details = ohne_details(rumpf), nur_details(rumpf)
    teile = abschnitte(sichtbar)
    anhang = ist_anhang(pfad)

    # Art bestimmen
    if kopf is None:
        art = "Anhang" if anhang else "Dokument"
    else:
        zb = kopf.get("zuschussbedarf_2027_mio")
        kurz_bau = any(k.startswith("Befund · Fragen") for k in teile)
        art = "Kurzsteckbrief" if kurz_bau else "Steckbrief"
        if isinstance(zb, (int, float)) and kopf.get("teil") == "D":
            soll = "Steckbrief" if abs(zb) >= 1 else "Kurzsteckbrief"
            if abs(zb) < 0.25:
                b.P(3, f"Zuschussbedarf {zb} Mio. unter 0,25 Mio. – laut Konzept nur Sammelzeile")
            elif soll != art:
                b.F(3, f"{art} bei Zuschussbedarf {zb} Mio. – erwartet {soll}")
    if art == "Dokument" and {"Befund", "Fragen an die Verwaltung"} <= set(teile):
        art = "Punkt"  # Diskussionspunkt der Teile 0, A–C, E mit Befund/Fragen/Chancen, ohne Rechtsbindung
    if b.info.get("sonderkapitel") or b.info.get("teilseite"):
        art = "Sonderkapitel" if b.info.get("sonderkapitel") else "Teilseite"  # A5: bis 4 Seiten, kein Wortbudget
    b.info.update(art=art, woerter=woerter(sichtbar))

    if re.search(r"kapitelanfang", pfad.name, re.I) and kopf_roh is None:
        b.F(1, "Kapitelanfang ohne Kopf – Mindestkopf id: X-00 bzw. Dxx-00, teil, titel, status (§6)")
    if "D_einzelanalysen" in pfad.parts:
        lose = [p.name for p in pfad.parent.iterdir() if p.is_file() and p.suffix != ".md" and p.name != ".gitkeep"]
        if lose:
            b.P(1, "lose Dateien neben den Steckbriefen (nach daten/ mit Präfix Dxx- oder nach werkzeuge/): "
                   + ", ".join(sorted(lose)))

    # Platzhalter aus der Vorlage
    reste = PLATZHALTER.findall(re.sub(r"`[^`\n]*`", "", rumpf))
    if reste:
        b.F(1, "Vorlagen-Platzhalter stehen noch im Text: " + "; ".join(r[:40] for r in reste[:3]))

    # Regel 2: Kernaussage
    kern = teile.get("Kernaussage")
    if b.info.get("anhang_ah") or art == "Teilseite":
        pass  # §8/§9: Anhang schlank; Teilseite eines Sonderkapitels: Kernaussage steht auf dessen erster Seite
    elif kern is None:
        (b.F if art != "Anhang" else b.P)(2, "Abschnitt „## Kernaussage“ fehlt")
    else:
        kern_text = "\n".join(z for z in kern.splitlines() if not z.lstrip().startswith(("![", "Quelle", "|", "[^")))
        n, grenze = saetze(kern_text), (2 if art == "Kurzsteckbrief" else 3)
        b.info["kernsaetze"] = n
        if n == 0:
            b.F(2, "Kernaussage ist leer")
        elif n > grenze:
            b.F(2, f"Kernaussage hat {n} Sätze (höchstens {grenze})")
        if list(teile).index("Kernaussage") != 0:
            b.F(2, "Kernaussage steht nicht als erster Abschnitt oben")

    # Regel 3: Längenbudget
    budget = {"Steckbrief": 300, "Punkt": 300, "Kurzsteckbrief": 120}.get(art)
    if re.search(r"kapitelanfang", pfad.name, re.I):
        budget = 150
    if budget and b.info["woerter"] > budget:
        b.F(3, f"sichtbarer Teil {b.info['woerter']} Wörter (Budget {budget})")
    if art in ("Steckbrief", "Kurzsteckbrief") and "Weitere Details" not in details:
        b.F(3, "Block „<details><summary>Weitere Details</summary>“ fehlt")

    # Regel 4: Grafiken und Tabellen
    gr = grafiken(sichtbar)
    b.info["grafiken"] = len(gr)
    if len(gr) > 2:
        b.F(4, f"{len(gr)} Grafiken sichtbar (höchstens 2)")
    if art == "Steckbrief" and not gr:
        b.F(4, "keine Grafik (Grafik 1 ist Pflicht)")
    for alt, src, ende in gr:
        if not alt:
            b.F(4, f"Grafik {src}: Titel fehlt (Alt-Text = Aussage)")
        elif INHALTSTITEL.search(alt) or len(alt.split()) < 4:
            b.P(4, f"Grafiktitel „{alt}“ – Aussage statt Inhalt?")
        if src and not re.match(r"https?://", src):
            ziel = (pfad.parent / src).resolve()
            if not ziel.exists():
                b.F(4, f"Grafikdatei fehlt: {src}")
            pruefe_svg(b, ziel, alt, wurzel)
            if kopf and not re.fullmatch(rf"grafiken/{re.escape(str(kopf['id']))}_\d+\.svg", src):
                b.P(4, f"Grafikname {src} – Regel: grafiken/{kopf['id']}_<n>.svg")
        # DOKUPRAXIS §7 (#303): Quelle zur Abbildung nur als Fußnote, Marke [^n] direkt hinter dem Bild in derselben Zeile
        rest_zeile = sichtbar[ende:].split("\n", 1)[0]
        naechste = sichtbar[ende:].split("\n", 1)[1].lstrip().splitlines()[:1] if "\n" in sichtbar[ende:] else []
        marke = re.match(r"\s*\[\^([^\]]+)\]", rest_zeile)
        if naechste and re.match(r"Quelle\b", naechste[0]):
            b.P(4, f"Grafik {src}: Zeile „Quelle: …“ unter der Grafik – Quelle als Fußnote [^n] direkt hinter dem Bild (§7)")
        if not marke:
            b.P(4, f"Grafik {src}: keine Fußnotenmarke [^n] direkt hinter dem Bildverweis (§7)")
        elif not re.search(rf"^\[\^{re.escape(marke.group(1))}\]:", rumpf, re.M):
            b.P(4, f"Grafik {src}: Fußnote [^{marke.group(1)}] ohne Definition (§7)")
    tab = offene_tabellen(sichtbar)
    # DOKUPRAXIS §5: eine Definitionstabelle offen zulässig in Teil 0 und an Kapitelanfängen
    definition = art == "Dokument" and (wurzel / "0_massstab" in pfad.parents
                                        or re.search(r"kapitelanfang", pfad.name, re.I))
    if tab and not anhang and not (definition and tab == 1):
        b.F(4, f"{tab} offene Tabelle(n) im sichtbaren Teil – nur eingeklappt, im Anhang oder "
               "1 Definitionstabelle (Teil 0, Kapitelanfang)")

    hilfs = [p.name for p in (pfad.parent / "grafiken").glob("*") if p.suffix not in (".svg", ".png")] \
        if (pfad.parent / "grafiken").exists() else []
    if hilfs:
        b.F(4, "Hilfsskripte gehören nach werkzeuge/, nicht in grafiken/: " + ", ".join(sorted(hilfs)))

    # Regel 5: Daten aus einer Datei
    if kopf is not None:
        pruefe_daten(b, kopf)

    # Regel 5 (Begriffe/Kennzeichen)
    ueberschriften = "\n".join(re.findall(r"^#+\s.*$", rumpf, flags=re.M))
    for falsch, richtig, bereich in begriffe:
        wo = ueberschriften if bereich == "ueberschrift" else rumpf
        if re.search(r"(?<![\w-])" + re.escape(falsch) + r"(?![\w-])", wo, re.I):  # Komposita „Best-Case-Pfad“ zulässig
            b.F(5, f"Begriff „{falsch}“ → „{richtig}“" + (" (Überschrift)" if bereich == "ueberschrift" else ""))
    fremd = sorted({m for m in re.findall(r"\[([A-ZÄÖÜ][A-Za-zÄÖÜäöü]{0,8})\](?![(:])", rumpf)
                    if m not in KENNZEICHEN})
    if fremd:
        b.P(5, "unbekannte Kennzeichen: " + ", ".join(f"[{m}]" for m in fremd) + " (erlaubt [R] [E] [M] [KI])")

    # DOKUPRAXIS §6: keine Dateipfade im sichtbaren Text (nur Hinweis)
    ohne_bilder = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", sichtbar)
    pfade = sorted(set(re.findall(r"[\w./-]+\.(?:md|json|csv|py|svg|png|pdf)\b", ohne_bilder)))
    if pfade and art not in ("Anhang",):
        b.P(5, "Dateipfade im sichtbaren Text (§6: Kürzel statt Pfad, Quellen in die Fußzeile): " + ", ".join(pfade[:4]))

    # Regel 6: Belege. DOKUPRAXIS §7 (#289): Belege in Fußzeile/Details, im sichtbaren Text nur wo zwingend –
    # Hinweis je Zahl daher nur, wenn das Dokument keinen Abschnitt „### Belege“ in den Details hat.
    hat_belege = bool(abschnitte(details, 3).get("Belege", "").strip())
    ohne = [] if hat_belege else [e for e in einheiten(sichtbar) if ZAHL.search(e) and not BELEG.search(e)
                                  and not e.lstrip().startswith(("![", "Quelle"))]
    for e in ohne[:5]:
        b.P(6, f"Zahl ohne Seite/[R]/[M]/Fußnote: „{e[:90]}“")
    if len(ohne) > 5:
        b.P(6, f"… {len(ohne) - 5} weitere Stellen ohne Beleg")
    if re.search(r"\[(R|M)\]", rumpf) and not re.search(r"Rechenweg|### 6", details):
        b.P(6, "[R]/[M] verwendet, aber kein Rechenweg in „Weitere Details“")
    if art in ("Steckbrief", "Kurzsteckbrief", "Punkt"):
        belege = abschnitte(details, 3).get("Belege", "")
        if not belege.strip():
            b.F(6, "Abschnitt „### Belege“ in den Details leer oder fehlt")

    # Regel 7: Fakt / Annahme / Bewertung
    befund = teile.get("Befund", "") if art in ("Steckbrief", "Punkt") else sichtbar
    for e in einheiten(befund):
        if WERTUNG.search(e) and not re.search(r"\[(KI|E)\]", e):
            b.P(7, f"Wertung ohne [KI]/[E]: „{e[:90]}“")
        if ANNAHME.search(e) and not re.search(r"\[M\]", e):
            b.P(7, f"Annahme ohne [M]: „{e[:90]}“")

    # Regel 8: Maßstab
    if kopf is None and b.info.get("massstab") and massstab_codes is not None:
        unbekannt = [m for m in b.info["massstab"] if str(m) not in massstab_codes]
        if unbekannt:
            b.F(8, "massstab-Kürzel nicht in 0_massstab/MASSSTAB.md: " + ", ".join(map(str, unbekannt)))
    if kopf is not None and massstab_codes is not None:
        unbekannt = [m for m in (kopf.get("massstab") or []) if str(m) not in massstab_codes]
        if unbekannt:
            b.F(8, "massstab-Kürzel nicht in 0_massstab/MASSSTAB.md: " + ", ".join(map(str, unbekannt)))
    if kopf is not None and str(kopf.get("teil")) not in EINLEITUNG | {"0"} and not re.search(r"MASSSTAB\.md|Teil 0", rumpf):
        b.P(8, "kein Textverweis auf Teil 0 (MASSSTAB.md) – Kopffeld allein reicht für die Fußzeile?")

    # Regeln Steckbrief-Bausteine und 10 (Fragen nummeriert)
    if art in ("Steckbrief", "Punkt"):
        reihenfolge = ["Kernaussage", "Befund", "Fragen an die Verwaltung", "Chancen (Best Case)"]
        fehlend = [r for r in reihenfolge if r not in teile]
        if fehlend:
            b.F(1, "Bausteine fehlen: " + ", ".join(fehlend))
        elif [k for k in teile if k in reihenfolge] != reihenfolge:
            b.F(1, "Bausteine nicht in der Reihenfolge Kernaussage, Befund, Fragen, Chancen")
        for baustein in ["Befund", "Chancen (Best Case)", "Fragen an die Verwaltung"]:
            n = len(listenpunkte(teile.get(baustein, "")))
            if baustein in teile and not 1 <= n <= 3:
                b.F(4 if baustein != "Fragen an die Verwaltung" else 10, f"{baustein}: {n} Punkte (1–3)")
        fragen = listenpunkte(teile.get("Fragen an die Verwaltung", ""))
        if any(not re.match(r"\d+\.\s", f) for f in fragen):
            b.F(10, "Fragen an die Verwaltung nicht nummeriert (1. 2. 3.)")
        nummern = [int(re.match(r"(\d+)\.", f).group(1)) for f in fragen if re.match(r"\d+\.", f)]
        if nummern and nummern != list(range(1, len(nummern) + 1)):
            b.P(10, f"Fragenummern nicht fortlaufend: {nummern}")
        abschn = abschnitte(details, 3)
        for i in (range(1, 8) if art == "Steckbrief" else []):
            if not any(k.startswith(f"{i} ") and v.strip() for k, v in abschn.items()):
                b.P(1, f"Details Schritt {i} fehlt oder leer")
    elif art == "Kurzsteckbrief":
        bfc = next((v for k, v in teile.items() if k.startswith("Befund · Fragen")), "")
        for marke in ["Befund:", "Frage:", "Chance:"]:
            if marke not in bfc:
                b.F(1, f"Kurzsteckbrief: Zeile „- {marke} …“ fehlt")
        if "Frage:" in bfc and not re.search(r"Frage:\s*\d+\.", bfc):
            b.F(10, "Kurzsteckbrief: Frage nicht nummeriert („Frage: 1. …“)")

    # Querschnitt je Datei: Rechtsbindung gegen T5, Hebelregel echte Pflicht
    if kopf is not None:
        prod = str(kopf.get("produkt") or "")
        rb, erwartet = kopf.get("rechtsbindung"), T5_ZUORDNUNG.get(t5.get(prod, ""))
        if prod and erwartet and rb in RECHTSBINDUNG and rb != erwartet:
            b.P("Q", f"Rechtsbindung „{rb}“, T5-Einstufung (aufgabenart.csv) „{t5[prod]}“ → „{erwartet}“: "
                     "Abweichung in Details 1 begründet? (Rechtsansprüche wie HzE = Pflicht mit Spielraum + Zusatz)")
        hb, hr = kopf.get("hebel_best_mio"), kopf.get("hebel_real_mio")
        if rb == "echte Pflicht" and any(isinstance(x, (int, float)) and x > 0 for x in (hr, hb)):
            b.F("Q", "echte Pflicht: Hebel realistisch und Best Case müssen 0 sein (Hebelregel §6)")
    return b


# ---------------------------------------------------------------- Regel 11: öffentliches Repo
OEFFENTLICH_AUSNAHMEN = {"oeffentlich.csv", "pruefe_form.py", "test_pruefe_form.py"}
TEXTENDUNGEN = {".md", ".csv", ".py", ".svg", ".json", ".txt", ".html", ".yml", ".yaml"}


def lade_oeffentlich():
    pfad = QA / "oeffentlich.csv"
    if not pfad.exists():
        return []
    with pfad.open(encoding="utf-8") as f:
        return [(re.compile(z["muster"]), z["stufe"], z["hinweis"]) for z in csv.DictReader(f)]


def ist_inhalt(p):
    """Inhaltsdokumente (Teil 0, A–F, Steckbriefe) gehen später an die Verwaltung."""
    return any(teil in INHALT + ["F_gesamtdokument"] for teil in p.parts)


def pruefe_oeffentlich(dateien, regeln):
    """Christian 17.12. 14:06 (über T20): keine Chat-Zitate, persönlichen Vermerke, Namen von
    Gesprächspartnern unter gesamtanalyse/ – gilt für alle Textdateien, nicht nur Markdown."""
    aus = []
    for p in dateien:
        if p.name in OEFFENTLICH_AUSNAHMEN or p.suffix.lower() not in TEXTENDUNGEN or "testfaelle" in p.parts:
            continue
        try:
            zeilen = p.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        for nr, zeile in enumerate(zeilen, 1):
            for muster, stufe, hinweis in regeln:
                m = muster.search(zeile)
                if m:
                    if stufe == "INHALT":  # T20 17.12.: Namen nur in Inhaltsdokumenten verboten
                        if not ist_inhalt(p) or ARBEITSDATEI.match(p.name):
                            continue
                        stufe = "FEHLER"
                    aus.append((p, nr, stufe, hinweis, m.group(0)))
    return aus


def bericht_oeffentlich(funde):
    if not funde:
        return "### Regel 11 öffentliches Repo\n- keine Beanstandung\n"
    z = ["### Regel 11 öffentliches Repo"]
    for p, nr, stufe, hinweis, treffer in funde:
        name = str(p.relative_to(REPO)) if REPO in p.parents else str(p)
        z.append(f"- {'FEHLER' if stufe == 'FEHLER' else '[ ] PRÜFEN'} (Regel 11): `{name}:{nr}` „{treffer}“ – {hinweis}")
    return "\n".join(z) + "\n"


# ---------------------------------------------------------------- Querschnitt über alle Dateien
def schindeln(text, n=12):
    w = re.findall(r"[\wÄÖÜäöüß]+", re.sub(r"<[^>]+>|\([^)]*\)", " ", text).lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def querschnitt(befunde, korpus):
    ids, prods = {}, {}
    for b in befunde:
        if b.kopf:
            ids.setdefault(str(b.kopf.get("id")), []).append(b)
            if b.kopf.get("produkt"):
                prods.setdefault(str(b.kopf["produkt"]), []).append(b)
    for gruppe, art in ((ids, "id"), (prods, "produkt")):
        for k, liste in gruppe.items():
            if len(liste) > 1:
                for b in liste:
                    b.F(9, f"{art} {k} kommt mehrfach vor: " + ", ".join(x.datei.name for x in liste))
    # Textdubletten (≥ 12 gleiche Wörter in Folge) gegen alle Inhaltsdateien
    # Dubletten nur im sichtbaren Teil und ohne Vorlagentext (DOKUPRAXIS §6, T20 17.12.)
    vorlage = set()
    for v in (REPO / "gesamtanalyse" / "00_steuerung").glob("VORLAGE_*.md"):
        vorlage |= schindeln(ohne_details(trenne_kopf(v.read_text(encoding="utf-8"))[1]))
    sicht = lambda p: schindeln(ohne_details(trenne_kopf(p.read_text(encoding="utf-8"))[1])) - vorlage
    sch = {p: sicht(p) for p in korpus}
    for b in befunde:
        eigen = sch.get(b.datei) or sicht(b.datei)
        for p, andere in sch.items():
            if p == b.datei:
                continue
            gleich = eigen & andere
            if gleich:
                b.P(9, f"{len(gleich)} gleiche Wortfolgen wie {p.name} – Verweis statt Wiederholung? "
                       f"z. B. „{sorted(gleich)[0]}“")


# ---------------------------------------------------------------- Ausgabe
def bericht_text(b):
    z = [f"### {b.name}", f"Art: {b.info.get('art')} · sichtbar {b.info.get('woerter')} Wörter · "
         f"Grafiken {b.info.get('grafiken')} · Kernaussage {b.info.get('kernsaetze', '–')} Sätze · "
         f"**Ergebnis: {b.ergebnis}**", ""]
    for regel, t in b.fehler:
        z.append(f"- {'HINWEIS Form' if AUFBAUPHASE else 'FEHLER'} (Regel {regel}): {t}")
    for regel, t in b.pruefen:
        z.append(f"- [ ] PRÜFEN (Regel {regel}): {t}")
    if not b.fehler and not b.pruefen:
        z.append("- keine Beanstandung")
    return "\n".join(z) + "\n"


def protokoll(befunde, pr, kennung, ziel, funde=()):
    heute = datetime.date.today().isoformat()
    gesamt = "Nachbesserung" if any(b.fehler for b in befunde) or any(f[2] == "FEHLER" for f in funde) \
        else "bestanden"
    z = [f"# Formprüfung PR #{pr} – {kennung}", "",
         f"> T20.Q, {heute}. Maschinell: `python3 -I gesamtanalyse/qa/pruefe_form.py` gegen DOKUPRAXIS.md Abschnitt 4. "
         "Zahlen prüft P.", "",
         f"**Ergebnis: {gesamt}** · {len(befunde)} Datei(en) · "
         f"{sum(len(b.fehler) for b in befunde)} Fehler · {sum(len(b.pruefen) for b in befunde)} Prüfhinweise", "",
         "## Maschinelle Prüfung", ""]
    z += [bericht_text(b) for b in befunde]
    z += [bericht_oeffentlich(list(funde)), ""]
    z += ["## Handprüfung T20.Q", "",
          "- [ ] Grafiktitel = Aussage, Grafik zeigt genau die Kernaussage (Regel 4)",
          "- [ ] Fakt, Annahme, Bewertung getrennt; Kennzeichen richtig gesetzt (Regel 7)",
          "- [ ] Einstufung stimmig mit anderen Paketen (Querschnitt)",
          "- [ ] Prüfhinweise oben entschieden (abgehakt = in Ordnung, sonst Nachbesserung)", "",
          "**Entscheidung T20.Q:** offen", ""]
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text("\n".join(z), encoding="utf-8")
    return gesamt


def formstand(befunde, ziel):
    heute = datetime.date.today().isoformat()
    sb = [b for b in befunde if b.kopf]
    z = ["# Formstand der Gesamtanalyse", "",
         f"> Automatisch erzeugt von `qa/pruefe_form.py --stand` am {heute}. Nicht von Hand ändern.", "",
         f"**{len(befunde)} Dateien geprüft, davon {len(sb)} Steckbriefe. "
         f"{sum(1 for b in befunde if b.fehler)} mit Nachbesserung, "
         f"{sum(1 for b in befunde if not b.fehler and b.pruefen)} mit offenen Prüfhinweisen.**", ""]
    if befunde:
        z += ["| Datei | Art | Wörter | Fehler | Prüfen | Ergebnis |", "|---|---|---:|---:|---:|---|"]
        z += [f"| `{b.name.replace('gesamtanalyse/', '')}` | {b.info.get('art')} | {b.info.get('woerter')} | "
              f"{len(b.fehler)} | {len(b.pruefen)} | {b.ergebnis} |" for b in befunde]
        z.append("")
    if sb:
        z += ["## Querschnitt Steckbriefe", "", "| Teil/TH | Anzahl | echte Pflicht | mit Spielraum | freiwillig |",
              "|---|---:|---:|---:|---:|"]
        gruppen = {}
        for b in sb:
            k = f"{b.kopf.get('teil')}" + (f" TH {b.kopf.get('th')}" if b.kopf.get("teil") == "D" else "")
            gruppen.setdefault(k, []).append(b.kopf)
        for k in sorted(gruppen):
            g = gruppen[k]
            zaehl = lambda f, w: sum(1 for x in g if x.get(f) == w)
            z.append(f"| {k} | {len(g)} | {zaehl('rechtsbindung', 'echte Pflicht')} | "
                     f"{zaehl('rechtsbindung', 'Pflicht mit Spielraum')} | {zaehl('rechtsbindung', 'freiwillig')} |")
        z.append("")
    wiederkehrend = {}
    for b in befunde:
        for regel, t in b.fehler:
            schluessel = re.sub(r"[„“\"'].*?[“\"']|\d+([.,]\d+)?", "…", t)[:70]
            wiederkehrend[schluessel] = wiederkehrend.get(schluessel, 0) + 1
    haeufig = sorted(((n, k) for k, n in wiederkehrend.items() if n > 1), reverse=True)
    if haeufig:
        z += ["## Wiederkehrende Fehler", ""] + [f"- {n}× {k}" for n, k in haeufig[:10]] + [""]
    if befunde:
        z += ["## Einzelbefunde", ""] + [bericht_text(b) for b in befunde if b.fehler or b.pruefen]
    ziel.write_text("\n".join(z), encoding="utf-8")


# ---------------------------------------------------------------- Hauptprogramm
def inhaltsdateien(wurzel):
    aus = []
    for teil in INHALT:
        d = wurzel / teil
        if d.exists():
            aus += sorted(p for p in d.rglob("*.md") if "qa" not in p.relative_to(wurzel).parts and "archiv" not in p.relative_to(wurzel).parts
                          and not (teil == "0_einleitung" and p.name == "README.md"))  # Platzhalter/Wegweiser
    return aus


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dateien", nargs="*", type=Path)
    ap.add_argument("--wurzel", type=Path, default=REPO / "gesamtanalyse")
    ap.add_argument("--seit", help="nur Dateien, die seit REF geändert wurden (git diff REF...HEAD)")
    ap.add_argument("--protokoll", metavar="PR", help="Protokoll qa/protokolle/PR<nr>_<kennung>.md schreiben")
    ap.add_argument("--kennung", default="lieferung")
    ap.add_argument("--stand", action="store_true", help="qa/FORMSTAND.md schreiben")
    ap.add_argument("--oeffentlich", action="store_true",
                    help="nur Regel 11 (öffentliches Repo) über alle Textdateien unter der Wurzel")
    a = ap.parse_args(argv)

    wurzel = a.wurzel.resolve()
    korpus = inhaltsdateien(wurzel)
    regeln = lade_oeffentlich()
    if a.oeffentlich:
        funde = pruefe_oeffentlich(sorted(p for p in wurzel.rglob("*") if p.is_file()), regeln)
        print(bericht_oeffentlich(funde))
        return 1 if any(f[2] == "FEHLER" for f in funde) else 0
    alle_geaendert = []
    if a.dateien:
        dateien = [p.resolve() for p in a.dateien]
        alle_geaendert = dateien
    elif a.seit:
        alle_geaendert = [p for p in git_geaendert(a.seit, alle=True) if p.exists() and wurzel in p.resolve().parents]
        dateien = [p for p in git_geaendert(a.seit) if p.exists() and wurzel in p.resolve().parents
                   and p.resolve().relative_to(wurzel).parts[0] not in NICHT_LIEFERUNG]
    else:
        dateien = korpus
        alle_geaendert = sorted(p for p in wurzel.rglob("*") if p.is_file())
    funde = pruefe_oeffentlich(alle_geaendert, regeln)

    massstab = wurzel / "0_massstab" / "MASSSTAB.md"
    codes = lade_massstab(massstab)
    # Kürzel aus dem Einleitungsteil (z. B. GP1–GP6 in Teil 5): fett gesetzte Absatz- oder Listenanfänge „**GP1 …**“
    for d in sorted((wurzel / "0_einleitung").glob("*/*.md")) if (wurzel / "0_einleitung").exists() else []:
        neu = set(re.findall(r"^\s*(?:[-*]\s+)?\*\*([A-Z]{1,3}\d{1,2})\b", d.read_text(encoding="utf-8"), flags=re.M))
        if neu:
            codes = (codes or set()) | neu
    t5 = {}
    t5_pfad = REPO / "data" / "aufgabenart.csv"
    if t5_pfad.exists():
        with t5_pfad.open(encoding="utf-8") as f:
            t5 = {z["schluessel"]: z["kategorie"] for z in csv.DictReader(f) if z["ebene"] == "produkt"}

    begriffe = lade_begriffe()
    befunde = [pruefe_datei(p, wurzel, begriffe, codes, t5) for p in dateien]
    querschnitt(befunde, korpus)
    verweise_anhang(befunde, korpus)
    if codes is None and any(b.kopf for b in befunde):
        print("Hinweis: 0_massstab/MASSSTAB.md fehlt – Maßstab-Kürzel nur formal geprüft.\n")

    for b in befunde:
        print(bericht_text(b))
    if not befunde:
        print("Keine Inhaltsdateien gefunden.")
    print(bericht_oeffentlich(funde))
    if a.protokoll:
        ziel = QA / "protokolle" / f"PR{a.protokoll}_{a.kennung}.md"
        print(f"Protokoll: {ziel.relative_to(REPO)} – {protokoll(befunde, a.protokoll, a.kennung, ziel, funde)}")
    if a.stand:
        formstand(befunde, QA / "FORMSTAND.md")
        print("Formstand: gesamtanalyse/qa/FORMSTAND.md")
    return 1 if (any(b.fehler for b in befunde) and not AUFBAUPHASE) or any(f[2] == "FEHLER" for f in funde) else 0


if __name__ == "__main__":
    sys.exit(main())
