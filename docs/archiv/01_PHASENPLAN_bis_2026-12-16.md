# 01 – Phasenplan und Status

> **Leitdokument.** Wird am Ende jeder Arbeitssession aktualisiert (Status, nächster Schritt).
> Versionierung nach Nutzbarkeitsgrad: **0.x** = noch nicht durchgängig nutzbar · **x.0** = neue nutzbare Stufe · **x.y** = abgenommene Etappe.
> Reine Fehlerkorrekturen ohne Funktions-/Designänderung erhalten keine neue Versionsnummer.

## Aktueller Stand
- **Version:** 0.1 im Repo (keine Tags). Eine neue Versionsnummer für den nutzbaren Stand HH 2027 vergibt T0 mit Christian
  (Hinweis Gesamtreview P, 03.12.2026: Phasen 2–5 sind für 2027 erfüllt, für die Vorjahre offen).
- **Fokus (E-007):** HH 2027 vollständig erfasst und ausgewertet. Vorjahre: Modell vorbereitet, **keine Datenaufnahme**, bis
  Christian die PDFs freigibt (Lieferung über die PC-App, voraussichtlich Abend 03.12.2026).
- **Zweck:** Vorbereitung der Kreistagssitzung am **09.12.2026** (BV 062/2026, Planstand „Vorlage“, E-013); Lieferumfang E-009.
- **Stand 2027 (03.12.2026, nach PR #56):** Datenbank Schema 0.2 mit 53.014 Werten, 147 Produkten, Stellenplan, Kennzahlen,
  Anlagen (131 Prüfungen grün); Haushaltsatlas (durchsuchbar, Datenversion auf jeder Seite); Einstufung Pflicht/freiwillig (T5);
  Analysen Jugendhilfe (T3), Stellenplan (T4), freiwillige Leistungen, Kultur und Verteilung auf Gemeinden (T5), Leuna/Kreisumlage (T7),
  Textbericht (T8), Hauptbefunde (T9), Rechtsgrundlagen (R); Gesamtreview P mit Befundliste (`docs/pruefung/GESAMTREVIEW_2026-12-03.md`).
- **Nächster Schritt:** Vorjahres-PDFs prüfen (T1) und nach Freigabe einlesen (T2; `build_db.py` dafür auf mehrere Planjahre umstellen);
  offene Punkte P-24 ff. klären; nach dem 09.12.2026 Beschluss als Planstand nachtragen.
- **Einschränkungen:** Ratsinfo und landesrecht.sachsen-anhalt.de aus der Cloud gesperrt; Upload über die GitHub-Website (max. 25 MB).

## Phasen

| Phase | Inhalt | Ergebnis / Abnahmekriterium | Version | Status |
|---|---|---|---|---|
| 0 | Klärung, Quellenlage, Architektur, Leitdokumente, Prototyp-Extraktion | Leitdokumente, Schema, DB 0.1 aus Vorbericht-Teiltexten | 0.1 | ✅ erledigt |
| 1 | Quellenbeschaffung 2024–2027 | Alle Haushaltspläne (Teil I), Nachträge, Jahresabschlüsse 2023–2025, BV 062/2026 inkl. Anlagen als PDF im Repo; Quellenverzeichnis vollständig | 0.2 | 🟡 teilweise: 2027 vollständig, Vorjahre offen (`T1_STATUS.md`) |
| 2 | Parser Volltext 2024–2027 | Gesamtergebnis-/Finanzplan, Teilergebnispläne je Produkt, Stellenplan (Detail), Investitionsprogramm, Zuschussanlage strukturiert in DB; Summenprüfungen grün | 0.3 | ⏳ 2027 erledigt (Schema 0.2, PR #6 ff.); Vorjahre nach Freigabe (E-007) |
| 3 | Textebene & Verknüpfung | Vorbericht + Produkterläuterungen als Abschnitte mit Produkt-/Budgetbezug, Volltextsuche | 0.4 | ✅ 2027 (Seiten-, Produktinfo- und Objektsuche, Atlas); Vorjahre offen |
| 4 | Einstufung Pflicht / freiwillig | Jede Produkt-/Kontoposition 2024–2027 eingestuft mit Rechtsgrundlage + Begründung; Quote „gestaltbar“ in EUR | 0.5 | ✅ 2027 (T5, E-010/E-012); Vorjahre offen |
| 5 | Auswertung & Dashboard (Schwerpunkte) | Dashboard Stellenplan, Jugendhilfe, freiwillige Leistungen, Gesamtentwicklung; Plan-Ist- und Planstands-Vergleich | **1.0** | 🟡 2027 weitgehend (Atlas, T3/T4/T5/T7/T8/T9); Plan-Ist und Planstandsvergleich brauchen Vorjahre |
| 6 | Review / Abnahme Stufe 1 | Stichprobenprüfung gegen Originale (≥ 50 Werte), Befunde geklärt | 1.1 | 🟡 2027: Prüfung P (PRUEFBERICHT, Gesamtreview 03.12.2026); Abnahme Stufe 1 offen |
| 7 | Erweiterung 2020–2023 (Stufe 2) | Parser für ältere Formate, Überleitungstabellen | 2.0 | offen |
| 8 | Laufende Pflege | Jährlich: neuer Haushalt, Nachträge, Jahresabschluss | x.y | – |

## Sessionprotokoll (kurz, neueste oben)
- **03.12.2026 (Nachmittag, Gesamtreview P):** Datenbasis 2027 bestätigt (200/200 Stichprobe, Generatoren reproduzierbar); Befunde und Vorgaben-Abgleich in `docs/pruefung/GESAMTREVIEW_2026-12-03.md`; offene Punkte P-24 bis P-35; Entscheidungen E-015 bis E-019 nachgetragen.
- **03.12.2026 (Vormittag/Mittag, Threads T2–T9, P, R, K):** DB 2027 (Schema 0.2), Atlas, Einstufung, Schwerpunktanalysen, Textbericht, Hauptbefunde; PRs #3 bis #55.
- **03.12.2026 (Koordinator + Threads):** Projekt läuft als Claude-Projekt mit Koordinator und Threads (E-006).
  PR #1 und #2 gemergt: HH 2027 (BV 062/2026) vollständig als PDF. Vorgabe Christian: 2027 zuerst, Vorjahre ruhen (E-007).
  Quellenbeschaffung per GitHub-Upload (E-008). Führungsdokumente an den neuen Stand angepasst.
- **02.12.2026 (claude.ai, Abschluss):** Repo `silberfisch24-cpu/saalekreis-haushalt` angelegt und befüllt; Leitstand wechselt in
  ein claude.ai-Projekt – Einrichtung siehe `docs/UEBERGABE_CLAUDE_AI_PROJEKT.md`.
- **02.12.2026 (claude.ai):** BV 062/2026 (HH 2027) im Ratsinfo gefunden; Drive-Bestand gesichtet; Vorbericht-Teiltexte
  2020/22/23/24/25/26 extrahiert; Schema 0.1 + DB 0.1 gebaut; Leitdokumente angelegt; 3 Prüfpunkte erfasst.
