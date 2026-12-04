# T14 – Musikschulen im Landkreis · Status

**Auftrag (Christian, 04.12.2026):** Eigener Abschnitt in den freiwilligen Leistungen: Musikschulen des Landkreises
(Träger, Standorte, Schüler, Finanzierung), Zuordnung zu den Kommunen, Rechtslage Musikschullehrkräfte mit Kostenrisiko.
Erst Recherche und Entwurf an Christian; Atlas erst nach Freigabe; danach PR an P, Veröffentlichung über T2.

## Erledigt (04.12.2026)
- Entwurf `analysen/aufgabenart/freiwillig/MUSIKSCHULEN.md` (Kernaussage, Standorte, Gemeinden, Kosten 2021–2030,
  Faktencheck BV 845/2025, Rechtslage, Kostenrisiko, Fragen an die Verwaltung).
- Quellen: HH 2027 S. 509–518, 279; HH 2023 S. 449–458; HH 2025/2026 (DB); Ratsinfo BV 845/2025 (kvonr 5011);
  Websites der drei Standorte; Landesverband (MSG, VO, Richtlinien); gesetze-im-internet (§ 7, § 127 SGB IV).

## Befunde an T0
- Schülerzahlen widersprechen sich: Haushalt 2025 zusammen 2.098, BV 845/2025 (Stand 30.06.2025) 1.874 + 499 Kooperation;
  Merseburg 751 gegen 578. Betrifft die Kennzahl „Zuschuss je Schüler“ in T5 (1.491 EUR) – bei 578 Schülern 2.000 EUR.
- Beide Landesförderrichtlinien laufen 2027 aus (31.05. / 30.06.2027); 15,5 Stellen befristet bis 31.12.2027.

## Anfragen an andere Threads
- R: Normenabgleich erledigt (PR #176, R-Q49–R-Q56), eingearbeitet 04.12.2026.

- Freigabe Christian 04.12.2026, 23:14 Uhr: Einbau mit Zeitreihe Schüler und Kosten je Schüler (Ist, wo vorhanden,
  sonst Plan). Erledigt: `erzeuge_musikschulen.py` → `musikschulen_reihe.csv` (2021–2030, je Schule und Summe),
  Export `freiwillig_zusatz.musikschulen` in `scripts/export_suche.py`, Kapitel `fwMusikschulen()` in
  `dashboard/index.html` (#musikschulen, Sprungleiste, Verweise aus Gruppe 2 und „Je Nutzer“). Prüfskript ohne neue Befunde.

## Nächster Schritt
- Prüfung durch P (PR), danach Meldung an T2 zum Veröffentlichen (DV erhöhen).
- Offen bei Christian: Kasten „Was heißt das für den Kreistag?“ (angeboten, keine Antwort).
