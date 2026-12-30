# Arbeitsweise der Gesamtanalyse

> Seit 21.12.2026 getrennt vom Regelwerk (`DOKUPRAXIS.md`). Betrifft nur die Threads, nicht das Dokument. Vor Beginn gilt `STEUERUNG.md` (Steuerungsseite, freigegeben 23.12.2026, ergänzt 24.12.2026).

## Neue Regeln
- **Sammeln:** Neue Regeln entstehen aus der Arbeit. Vorschläge kommen in die Liste unten (Anlass, Vorschlag, betroffene Teile) oder gehen an T20; bis zum Beschluss gilt die bisherige Regel.
- **Beschließen:** T20 legt die offenen Vorschläge einmal täglich gebündelt Christian vor. Beschlossenes wird ins Regelwerk eingetragen.
- **Rückwirkung** (Christian, 21.12.2026): Regeln aus B (Rechnen) gelten sofort auch für fertige Teile. Regeln aus C (Werkzeug) wirken automatisch beim nächsten Druck. Regeln aus A (Leser) gelten seit 24.12.2026 für jede neue Version einer Lesefassung an Christian (DOKUPRAXIS A10, Checkliste `STEUERUNG.md` Abschnitt 8, weitgehend aktuell statt perfekt); kleine Änderungen werden gesammelt, der Rest wartet auf die Schlussredaktion. Neue Regeln deshalb möglichst als Werkzeug oder Rechenregel bauen.
- **Fällt Christian etwas auf**, prüft T20, ob es mit dem Regelwerk zusammenhängt, und schlägt dann eine Regel oder eine Korrektur vor.

## Steuerung Teil D
T20 steuert Teil D. Bis zu drei Analysen laufen gleichzeitig (Christian, 23.12.2026). Einzelabnahmen gibt es nicht (21.12.2026): Weitgehend fertige Kapitel werden auf den Regelstand gebracht und „vorläufig abgeschlossen“ markiert; die Abnahme folgt aus dem Gesamtzusammenhang. Alle Analysen folgen dem Muster Sonderkapitel (`D07-HZE`) mit genau einem Anhang.

## Kopie der Steuerungsdateien
Wer eine Steuerungsdatei ändert (Liste in `STEUERUNG.md` Abschnitt 7), erneuert nach dem Merge die Kopie in `/mnt/project-files/steuerung/` samt `00_STAND.md` (Commit, Datum). Der Aufräumlauf A gleicht bei jedem Lauf ab und erneuert bei Abweichung. Maßgeblich ist das Repo.

## Prüfung in der Aufbauphase (leicht, Logik zuerst)
- **Neue Version einer Lesefassung:** ein Durchgang der Checkliste (`STEUERUNG.md` Abschnitt 8), Q liest einmal gegen, keine Schleifen.
- Geprüft werden Logik (Widersprüche, ob die Aussage aus dem Befund folgt), Nachvollziehbarkeit (jede Zahl hat eine Herkunft) und Konsistenz (gleiche Zahl, gleicher Begriff).
- Blockierend sind nur: Gate `scripts/pruefen.py`, keine Chat-Zitate oder Namen in Inhaltsdokumenten und erkennbare Widersprüche.
- Bis zur Endredaktion entfallen: Nachrechnen der DB-Zahlen, PDF-Stichproben und Formschleifen. Formhinweise sammelt T20.Q für die Endredaktion.
- Detail- und Abnahmeprüfung folgen erst in der Endredaktion nach Abnahme von Teil D.

## Sparregeln
1. PRs ohne neue oder geänderte Zahlen merged der Autor-Thread selbst, sobald die Prüfung grün ist. P prüft nur PRs mit Zahlen.
2. Die Formprüfung gibt nur Hinweise.
3. Je Teil ein gesammelter PR pro Runde.
4. Entwürfe vor der Abnahme entstehen als Lesefassung im Projektordner, nicht als Umbau im Repo.
5. Zwischen den Threads eine Meldung je Ergebnis, keine Zwischenstände.

## Regelvorschläge (offen)

| Nr. | Datum | Anlass | Vorschlag | betrifft |
|---|---|---|---|---|
| – | – | – | (keine offenen Vorschläge) | – |

**Beschlossen 30.12.2026:** Maßstab drei Ziele plus Nebenziel statt Zielpfad; erwartetes und gedämpftes Wachstum (2,0 %); Rundung; keine Wiederholung und keine Querverweise, innere Verwaltung vorsichtig (A0, A8a, A8b); Pflicht inklusive Vorhalteleistungen über Aufgaben- und Leistungskritik (B4); zwei Leitfragen für Teil D (Umsetzung erst bei der Detailarbeit an Teil D).

**Beschlossen 24.12.2026:** Checkliste für neue Versionen von Lesefassungen (A10, STEUERUNG 8); Realszenario nach B0-Methode als Basis; Landeszuweisungen nach Trend mit Sprüngen; Titel Teil 4–6; freiwillige Leistungen in Stufen, Burg ohne Kürzung; geprüfter Bilddruck gilt als direkt entnommen; keine Einzeldiskussionen um Kleinbeträge.

**Beschlossen 22./23.12.2026:** Nebenziel Kassenkredite (Z1, C2); B0 Startjahr 2028 und Zielpfad; B4 Kostendämpfung statt pauschaler Sätze; B8 Früh wirken; Abschnitt K Klinikum nach Teil V; bis zu drei Analysen in Teil D parallel.
