# T53 – Status (Belegte Kostendämpfung für Pflichtleistungen)

**Auftrag (23.12.2026):** Maßnahmen finden, deren Wirkung anderswo gemessen und veröffentlicht ist; Rangliste und Übergabe an die Kapitel. Kein Eingriff ins Modell.

**Ergebnis:** `analysen/kostendaempfung/` (BERICHT, ANHANG, `out/UEBERGABE.csv`), Generator `erzeuge_t53.py` in GENERATOREN. Lesefassung `/mnt/project-files/t53/`.

**Kernzahlen 2032 (Mio. EUR):** realistisch keine Wirkung ansetzbar; günstiger Fall 0,68 (Schulreinigung 0,38, Energie Schulen 0,30), beides Kapitel D04-SCHULEN.

**Festlegungen**
- Beleggrade 1 bis 3 nach vorläufiger Regel T20, noch nicht beschlossen.
- Reinigung 10 % ist eine Einzelannahme: nur ein gemessener Fall (39 %), keine Spanne.
- Hilfen zur Erziehung bleiben beim Zielkorridor, Personal beim Querschnitt.

**Offen**
- Zahlenprüfung durch P; Übernahme entscheiden die Kapitel.
- Seitenangaben und Werte aus den Kapiteln Schulen, Übrige Jugendleistungen und Straßen stammen aus noch nicht gemergten Ständen (PR #416, #420, #417). Ändern sie sich, `eingabe/parameter.json` nachziehen.
- Kennung T53 in `01_KENNUNGEN.md` trägt T20 ein.
