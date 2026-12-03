# T7 – Status

**Stand:** 03.12.2026 (Thread „T7 – Leuna, Kreisumlage & Finanzausgleich“, Auftrag vom Koordinator)

## Auftrag
Wechselspiel verständlich machen: Gewerbesteuer Leuna → Gewerbesteuerumlage (Bund/Land) → Kreisumlage → Kreishaushalt,
inkl. Zeitversatz und Rückkopplungen über den Finanzausgleich LSA. Erklärung, Schema, Rechenbeispiel ±10 Mio. EUR.

## Erledigt
- Bericht `analysen/leuna_kreisumlage/BERICHT_Wirkungsmodell_Leuna_Kreisumlage_FAG.md` (Schema als Mermaid, Normtabelle,
  realer Verlauf 2023 → 2027, Rechenbeispiel ±10 Mio. mit Varianten, Schwellen, Lücken)
- Belegliste `analysen/leuna_kreisumlage/belege.csv` (B01–B42, jede Zahl mit dokument_id + Seite)
- Skript `analysen/leuna_kreisumlage/wirkungsmodell.py` → `wirkungsmodell.json` (Nachrechnung + Rechenbeispiel, für den Atlas)
- Nachrechnung Kreisumlage 2025/2026/2027 aus Umlagegrundlagen (Anl. 3 S. 3) × Hebesätzen: Abweichung ≤ 10 EUR
- Leuna-Schreiben in Anl. 3 Anh. 3 Teil 1 (Scan, PDF-S. 30–37) gefunden und visuell gelesen (Kreisumlage,
  Gewerbesteuerumlage, Finanzkraftumlage 2018–2025)
- Normen: FAG §§ 12, 14, 15, 19 (R-Q02, selbst nachgelesen), § 6 GemFinRefG (gesetze-im-internet.de, XML)

## Befunde (→ T0 / 05_OFFENE_PUNKTE)
- BEF-T7-01 Saldo lfd. VT Leuna 2023: Anh. 2 176.308,1 TEUR vs. Leuna-Schreiben 176.322.141,95 EUR
- BEF-T7-02 Druckfehler Anl. 3: S. 7 „Mio. EUR“ statt TEUR; S. 9 „TEUR“ statt Mio. EUR
- BEF-T7-03 Anl. 3 Anh. 1 S. 5–7 leer; keine Hebesatz-Tabelle je Gemeinde enthalten
- BEF-T7-04 Anl. 3 S. 1: FAG „vom 28.03.2024“ vs. Bek. 20.03.2024

## Offene Punkte / Lücken
- P-T7-01 Hebesatz Gewerbesteuer Leuna 2023–2025 (amtlich) – Christian/PC-Zugang (Hebesatzsatzung Leuna, StaLa)
- P-T7-02 FAU in Umlagekraftmesszahl? Bedarfs-/Umlagekraftmesszahl Saalekreis, Steuerkraft-/Bedarfsmesszahl Leuna (StaLa-Bescheid)
- P-T7-03 FAG 2027 / Übergangs-FAG (= P-R04)
- P-T7-04 Gewerbesteuer-Istaufkommen Leuna je Jahr

## Anfragen an andere Threads
- T2: Ansicht „Leuna & Kreisumlage“ im Haushaltsatlas aus `wirkungsmodell.json` + `belege.csv` (Vorschlag in PR)
- P: Gegenprüfung der visuell gelesenen Scan-Werte B24–B32, B40

## Nächster Schritt
- Nach Klärung P-T7-01/02 Rechenbeispiel auf Leunas echten Hebesatz und Variante A/B festlegen.
