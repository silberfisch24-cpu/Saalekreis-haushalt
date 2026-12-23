# Belegte Kostendämpfung für Pflichtleistungen (T53)

Welche Maßnahmen haben anderswo nachweislich Kosten gesenkt, und was davon trägt für den Saalekreis?

- `BERICHT.md` Rangliste und Ergebnis, `ANHANG.md` Belege und Rechenwege
- `out/UEBERGABE.csv` Liste je Maßnahme für die Kapitel (Beleggrad, Wirkung, Jahrespfad, Quelle, Frage)
- `out/wirkung.json` gerechnete Werte; `eingabe/` Parameter mit Quelle und Textvorlagen
- Erzeugen: `python3 -I analysen/kostendaempfung/erzeuge_t53.py` (`--pdf <ordner>` für die Lesefassung)

Texte nur in `eingabe/*.vorlage.md` ändern. Die Werte sind Vorschläge: nichts fließt von hier in Modell oder Kapitel.
Die Originalquellen liegen im Projektordner `t53/quellen/` mit Herkunft in `QUELLEN.md`.
