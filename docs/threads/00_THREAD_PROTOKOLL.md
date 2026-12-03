# Thread-Organisation (Koordinator + ausführende Threads)

> **Leitdokument.** Das Projekt läuft als Claude-Projekt mit einem **Koordinator** und getrennten, ausführenden **Threads**
> (Claude-Code-Sessions in der Cloud), siehe E-006. Jeder Thread hat einen klaren Auftrag und eigene Zuständigkeit.
> Das GitHub-Repo ist die **einzige gemeinsame Wahrheit**: Ergebnisse gelten erst, wenn sie per PR in `main` gemergt sind.

## Rollen
- **Christian** – Auftraggeber, fachliche Abnahme, lädt Quell-PDFs über die GitHub-Website nach `raw/pdf/` hoch (E-008).
- **Koordinator (Master, T0)** – stimmt sich mit Christian ab, startet Threads und vergibt Aufträge, gibt Arbeit frei,
  überwacht, dass die Threads sich abstimmen, **darf PRs freigeben und mergen** (Ausnahme: Konzept-Thread K, siehe Spielregel 3).
  **Programmiert und recherchiert nicht selbst.**
- **Ausführende Threads** – arbeiten je einen Auftrag ab, auf eigenem Branch, und liefern per Pull Request.

## Threads (Zuständigkeiten)

| ID | Thread | Zuständig für | Schreibt in |
|---|---|---|---|
| T0 | **Koordinator** | Leitdokumente, Priorisierung, Integration, Abnahme, Entscheidungslog, Merge | `docs/00–05`, `docs/threads/*_AUFTRAG.md` (Änderungen setzt ein beauftragter Thread um) |
| T1 | **Quellen** | Uploads prüfen, benennen, Quellenverzeichnis, Prüfsummen, Lückenliste | `raw/pdf/`, `raw/text/`, `docs/04_QUELLEN.md` (Tabellenzeilen) |
| T2 | **Parser & Datenbank** | PDF → Text → Tabellen → SQLite, Plausibilitätsprüfungen, Tests | `scripts/`, `db/`, `data/`, `tests/` |
| T3 | **Analyse Jugendhilfe** | Budget 07 / PB 36: Entwicklung, Fallzahlen, Kosten je Fall, Treiber | `analysen/jugendhilfe/` |
| T4 | **Analyse Stellenplan & Personal** | Stellen, Mehrungen, Besetzung, Personalaufwand | `analysen/personal/` |
| T5 | **Freiwillige Leistungen & Einstufung** | Tabelle `aufgabenart`: Pflicht/freiwillig je Position mit Rechtsgrundlage | `analysen/aufgabenart/`, `data/aufgabenart.csv` |
| T6 | **Dashboard & Darstellung** | Interaktive Auswertungen auf DB-Basis | `dashboard/` |
| T7 | **Leuna, Kreisumlage & Finanzausgleich** | Wirkungsmodell Gewerbesteuer Leuna → Gewerbesteuerumlage → Kreisumlage → Kreishaushalt, Rückkopplung über FAG LSA | `analysen/leuna_kreisumlage/`, `docs/threads/T7_STATUS.md` |
| T8 | **Textbericht HH 2027** | Textbericht HH 2027 von oben nach unten, reproduzierbar aus der DB; Fakt / Einstufung / KI-Einschätzung getrennt | `analysen/gesamtbericht/`, `docs/threads/T8_STATUS.md` |
| T9 | **Hauptbefunde Gesamtebene** | Vertiefung der Hauptbefunde aus T8 (Defizit/Haushaltsausgleich, Liquidität, Ansätze vs. Ist); Verweise auf T3/T4/T5/T7 | `analysen/hauptbefunde/`, `docs/threads/T9_STATUS.md` |
| T10 | **Verbindlichkeiten, Rücklagen & Sondervermögen** | Schulden, Verbindlichkeiten, Rücklagen, Sonderrücklage; Bundes-Sondervermögen Infrastruktur und These „Umfinanzierung“ | `analysen/verbindlichkeiten_ruecklagen/`, `docs/threads/T10_STATUS.md` |
| K | **Konzept & Entscheidungen** | Konzeptfragen aufbereiten, Entscheidungsvorlagen für Christian; **Entscheidungen trifft nur Christian** | keine eigenen Pfade |
| P | **Unabhängige Prüfung Datenbasis 2027** | Prüfung der DB-Daten HH 2027 gegen die Original-PDFs, unabhängig von T2 | `docs/pruefung/` |
| R | **Rechtsgrundlagen LSA** | Rechtliches Hintergrundwissen: Haushaltsrecht der Kommunen und Aufgaben der Landkreise in Sachsen-Anhalt | `docs/06_RECHTSGRUNDLAGEN.md`, `docs/threads/R_STATUS.md` |

Alle Threads sind Claude-Code-Sessions in der Cloud.

### Namen und Nummern (Vorgabe Christian, 03.12.2026)
- Jeder Thread-Name lautet `<Kennung> – <Zuständigkeit>` (Thread-Name = Auftragsnummer). Die Namen vergibt der Koordinator.
- Aktuelle Threads (Stand 03.12.2026, Titel wie im Projekt):

| Thread-Name | Auftrag | Zuständigkeit |
|---|---|---|
| `T0 – Führungsdokumente aktualisieren` | Pflege der Führungsdokumente im Auftrag des Koordinators | T0 |
| `T1 – Quellen` | `T1_AUFTRAG.md`, Status `T1_STATUS.md` | T1 |
| `T2 – Parser & Datenbank (HH 2027)` | `T2_AUFTRAG.md` (zunächst nur HH 2027), Status `T2_STATUS.md` | T2 |
| `T3 – Analyse Jugendhilfe` | `T3_T6_AUFTRAEGE.md`, Status `T3_STATUS.md` | T3 |
| `T4 – Stellenplan & Personal` | `T3_T6_AUFTRAEGE.md`, Status `T4_STATUS.md` | T4 |
| `T5 – Einstufung Pflicht/freiwillig` | `T3_T6_AUFTRAEGE.md` (inkl. Detailauswertung freiwillige Leistungen), Status `T5_STATUS.md` | T5 |
| `T7 – Leuna, Kreisumlage & Finanzausgleich` | Auftrag laut `T7_STATUS.md`, Status `T7_STATUS.md` | T7 |
| `T8 – Textbericht HH 2027` | Auftrag laut `T8_STATUS.md`, Status `T8_STATUS.md` | T8 |
| `T9 – Hauptbefunde Gesamtebene vertiefen` | Auftrag laut `T9_STATUS.md`, Status `T9_STATUS.md` | T9 |
| `T10 – Verbindlichkeiten, Rücklagen & Sondervermögen` | Auftrag laut `T10_STATUS.md`, Status `T10_STATUS.md` | T10 |
| `K – Konzept & Entscheidungen` | Entscheidungsvorlagen für Christian, Ergebnisse in `docs/03_ENTSCHEIDUNGEN.md` | K |
| `P – Unabhängige Prüfung Datenbasis 2027` | Prüfbericht `docs/pruefung/` | P |
| `R – Rechtsgrundlagen LSA` | `docs/06_RECHTSGRUNDLAGEN.md`, Status `R_STATUS.md` | R |

- Je Nummer ist höchstens **ein Thread aktiv**; Folgeaufträge laufen im selben Thread oder unter derselben Nummer.
- T6 erhält seinen Namen nach demselben Muster, wenn der Koordinator ihn startet. Neue Kennungen nur durch den Koordinator,
  mit Eintrag in beiden Tabellen.

## Spielregeln für jeden Thread
1. **Start:** `CLAUDE.md`, `docs/00_PROJEKTAUFTRAG.md`, `docs/01_PHASENPLAN.md`, dieses Dokument und den eigenen Auftrag lesen.
2. **Zuständigkeit:** Nur in den eigenen Pfaden schreiben. Bedarf an anderen Bereichen → an den Koordinator bzw. Eintrag in `docs/threads/Tx_STATUS.md` unter „Anfragen an andere Threads“.
3. **Lieferung und Freigabe (Klarstellung Christian, 03.12.2026):** eigener Branch, Pull Request. Der **Koordinator darf PRs
   freigeben** und mergen. **Ausnahme Konzept-Thread K:** Fragen, Entscheidungskarten und PRs aus K gibt **nur Christian** frei.
4. **Ende jeder Session:** `docs/threads/Tx_STATUS.md` aktualisieren (Erledigt · Ergebnisse · Befunde · Nächster Schritt · Anfragen) und committen.
5. **Befunde** (Widersprüche, Auffälligkeiten) gehen zusätzlich an den Koordinator → `docs/05_OFFENE_PUNKTE.md`.
6. **Zahlen** nur aus `db/haushalt.sqlite` bzw. Originaldokumenten, nie aus anderen Analysen oder Erinnerung.
7. **Grundsatzänderungen** (Ziel, Umfang, Schema) nur über den Koordinator nach Abstimmung mit Christian und `docs/03_ENTSCHEIDUNGEN.md`.
8. **Umfang aktuell (E-007):** Datenaufnahme HH 2024–2027 freigegeben (2026: Satzung voll, 1. Nachtrag als Änderungsebene;
   2024/2025 seit 03.12.2026 22:27 Uhr). Alle Textauswertungen um historische Daten ergänzen.

## Ablauf
Christian ↔ Koordinator klären Ziel und Prioritäten → Koordinator startet Thread mit Auftrag → Thread arbeitet auf eigenem
Branch, aktualisiert STATUS, öffnet PR → Koordinator prüft und gibt frei (PRs aus K: Freigabe durch Christian) → Merge →
Koordinator aktualisiert Phasenplan, erteilt nächsten Auftrag.

## Quellen ins Repo bringen
Ratsinfo blockt Cloud-Zugriffe, der Drive-Connector lädt max. 10 MB, der Chat-Upload wandelt große PDFs in .txt um.
Funktionierender Weg: Christian lädt PDFs über die GitHub-Website nach `raw/pdf/` hoch (max. 25 MB je Datei); ein Thread prüft,
benennt nach Schema `<HHJahr>_<Stand>_<Kurzname>.pdf` und pflegt `raw/pdf/MANIFEST.csv` und `docs/04_QUELLEN.md`.
