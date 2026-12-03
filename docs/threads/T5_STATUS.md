# T5 – Status

**Stand:** 03.12.2026 (Thread „T5 – Einstufung Pflicht/freiwillig“)

## Erledigt
- Methodik nach E-010 (enge Pflichtdefinition) und E-011 (Relevanzschwelle): `analysen/aufgabenart/METHODIK.md`
- Rechtsgrundlagen-Katalog für alle 147 Produkte HH 2027: `analysen/aufgabenart/katalog_produkte.csv`
- Listengenerator bis Konto-/Maßnahmenebene: `analysen/aufgabenart/erzeuge_liste.py` (mit Summenprüfungen)
- Vorab-Lauf gegen die DB aus PR #6 (Branch `claude/project-thread-y98hhy`): alle Prüfungen grün

## Ergebnisse (Dateien) – VORLÄUFIG bis Merge PR #6 und Freigabe durch Thread P
- `data/aufgabenart.csv` (Import durch T2)
- `analysen/aufgabenart/ergebnis_2027/` – `konten_2027.csv`, `teilpositionen_2027.csv`, `investitionen_2027.csv`,
  `produkte_2027.csv`, `UEBERSICHT.md`

## Befunde (→ T0)
- Selbsteinstufung der Verwaltung ist uneinheitlich: IT, Organisation, Datenschutz „freiwillig“, Medienzentrum „Pflicht“
  ohne genannte Rechtsgrundlage (S. 323–329, 462).
- KdU (31211) enthält Konto 531506 „Zuschüsse an verbundene Unternehmen“ 12,6 Mio. EUR – Zweck klären.
- Anl. 3 (Investitionsprogramm): Ortsangaben stehen teils in der Nachbarzeile (Druckbild); Abgleich Anl. 3 ↔ Finanzplan offen.

## Nächster Schritt
- Nach Merge PR #6: Skript auf `db/haushalt.sqlite` neu laufen lassen, Zahlen übernehmen, BERICHT.md für das Briefing.
- Fundstellen (Paragraphen) am geltenden Landesrecht feinprüfen; Antworten aus K einarbeiten.

## Konzeptfragen (an K über Koordinator)
1. Vollzugsaufwand in Pflichtaufgaben ohne Spielraum (Personal/Sach) nicht listen? (Vorschlag: nicht listen, Minimum nicht ableitbar)
2. Interne Querschnittsdienste als „gestaltbarer Umfang“ listen, getrennt ausgewiesen? (Vorschlag: ja)
3. Schulträgerschaft insgesamt als „gestaltbarer Umfang“ listen? (Vorschlag: ja, mit Hinweis)

## Anfragen an andere Threads
- **T2:** Tabelle `aufgabenart` um `spielraum`, `querschnitt`, `sicherheit` erweitern und `data/aufgabenart.csv` importieren;
  Feld Gemeinde/Ort (E-010) – T5 nutzt es, sobald vorhanden (Übergang: `analysen/aufgabenart/orte_produkte.csv`).
