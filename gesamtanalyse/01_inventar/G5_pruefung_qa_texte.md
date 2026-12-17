# G5 – Inventar Prüfung, QA, Nachtläufe, Texterfassung

Stand: 17.12.2026. Grundlage: vollständige Lektüre von 14 Threads per read_thread (oldest_first). Uhrzeiten sind die Zeitstempel der Threads (UTC), sofern nichts anderes angegeben ist; Ortszeit = UTC + 1 h. Seitenangaben ohne Dokumentnennung beziehen sich auf HH2027_T1. Alle Zahlen stammen aus den Thread-Meldungen und wurden hier nicht erneut gegen das PDF geprüft.
Kennzeichnung: Abschnitt 5 jedes Threads ist **eigene Einschätzung** des Inventar-Agenten, kein Befund.

Threads: P – Unabhängige Prüfung · P – Gesamtreview · QA-Steuerung · A – Aufräumlauf · Ü – Überwachung Nachtschicht · Verwaltungstexte je Amt chronologisch · Texte 2020 bis 2027 (8 Threads)

---

## 1. P – Unabhängige Prüfung (cmsg_…351TC892)

### 1.1 Auftrag und Vorgaben Christians
- Auftrag am 03.12.: unabhängige Prüfung der DB HH2027 (PR #6 von T2). Danach ist P die einzige Prüf- und Merge-Instanz für alle Threads (Festlegung des Koordinators am 03.12. um 16:23).
- 03.12. 07:53: Christian gibt den Merge von #7 frei. Um 08:11 folgt die Freigabe per Karte für #13, weil die Freigabe andere PR-Nummern genannt hatte.
- 03.12. 08:58, Klarstellung Christians: Der Master-Thread darf PRs freigeben, ausgenommen ist der Konzept-Thread. Freigaben, die über Dritte weitergereicht werden („Koordinator hat freigegeben“), lehnt die Rechteprüfung ab.
- 03.12. 11:01: Burg Querfurt und Kultur im Detail untersuchen; auch Investitionen, die unter anderen Bezeichnungen versteckt sind.
- 03.12. 18:24: Daten der Vorjahre aufnehmen, zunächst nur 2026.
- 03.12. 20:50: „Erfüllungsquote“ bei allen Haushaltsstellen; geplante Mittel für Erhaltung und Investitionen müssen auch abfließen.
- 04.12., zu Atlas-Runde 2: P prüft vor jedem Merge die Zahlen und die Konsistenz-Checkliste (dashboard/KONSISTENZ_CHECKLISTE.md).
- 04.12. 11:05, Regel 4.7: Die Richtung folgt dem Vorzeichen, die Farbe der Wirkung (orange = belastet, blau = entlastet).
- 04.12.: Bereich „Wer zahlt mit?“ (11:08), Querbudgets (11:17), „Auf einen Blick“ (11:33), Nachbarkreisvergleich (13:10). Das Main Finding Kultur soll unter Auswertungen stehen (14:58).
- 05.12. 09:29: Auswertungen in 5 Kategorien gliedern, dazu die 5 wichtigsten Befunde.
- 06.12.: Freigaben für eigene Einrichtungen (#219; die Burg Querfurt fehlte) und Eigenkapital V4 (#220). Christians Entscheidung: kein externes Schulverzeichnis verwenden.
- 16.12., Freigaben 15:44, 22:58, 23:04, 23:14 und 23:23 für den Nachtlauf #224–#249 (protokolliert als E-021).
- 17.12. 06:27: Christian wählt per Karte „PR öffnen“ für das QA-System #252.
- 17.12. 10:40: „Gibt es hier etwas für mich zu tun?“ Danach steht für ihn aus, den Branch-Schutz für main einzuschalten.

### 1.2 Inhaltliche Prüfbefunde (Auswahl, mit Fundstelle)

**DB 2027**
- 50.022 Werte aus EP/FP mit eigenem PyMuPDF-Werkzeug abgeglichen: 0 Abweichungen. 147 Produkte vollständig.
- F1: Doppelzählung bei den Zuschüssen der Anl. 1 (S. 96): 7.276.600 statt 3.590.950.
- F2: Tiefbau Anl. 2/3 (S. 103–105, 110–112): 83 Zeilen mit Maßnahme-Nr. der Nachbarzeile.
- F4: Entwurfswerte entsprachen den Maßnahmebeträgen.
- F5: ÖGD 27.300 doppelt (S. 97).
- Parserfehler Anl. 4: Burg Querfurt, Eigenanteil 2027 651.400 statt 621.500. Behoben mit #47; Summe Anl. 4 6.955.600.
- build_db.py lief seit der JA-Aufnahme unbemerkt nicht mehr (#177).

**Kernzahlen**
- Jahresergebnis 2027: −35.019.900 (= Summe der Produkte). Nach NT1 2026: −38.112.300.
- Aufgabenarten:
  - A 76,45 Mio, A frei 10,24 Mio, B 32,65 Mio, C 117,43 Mio
  - gestaltbar 119,34 Mio
- Rücklage zu Beginn 2027: 19.666,1 TEUR (S. 92). S. 769 nennt 24.600,0 TEUR. Laut Mitteilung des Amts für Finanzwesen vom 07.12.2026 ist S. 769 fehlerhaft.
- Eigenkapital (#220):
  - Ausgangswert 168.496,5 TEUR (JA 2025, beim RPA)
  - Ende 2029: 4,5 Mio
  - Ende 2030: −43,5 Mio, also Überschuldung (KVG § 98 Abs. 5, § 100 Abs. 4)
- Fehlbeträge 2028–2030: 133,2 Mio (S. 120). Das Wort „Konsolidierungskonzept“ kommt in keinem der 9 PDFs zum HH2027 vor (#198).
- LVwA-Genehmigung HH2026 (#195):
  - Fehlbetrag 35.456.100
  - Konsolidierungskonzept spätestens mit dem Beschluss HH2027 erwartet (S. 4)
  - § 100 Abs. 5 gilt bereits für 2026
- Mittelabfluss Investitionen: Ø 44 %, 2025 nur 14 %; Übertrag 51,3 Mio (#97).
- „Wer zahlt mit?“ (#160):
  - Bund 113,92 Mio, Land 113,33 Mio, Dritte 38,98 Mio, Gemeinden 2,11 Mio
  - ohne Geldgeber 9,76 Mio
  - allgemeine Deckungsmittel 202,17 Mio (= TH10 Z. 9, S. 762)
  - Deckungsquote 52,07 %; T11 hatte die nirgends belegte Zahl 51,8 % genannt.
- Verpflichtungsermächtigungen 2027: 34.080,1 TEUR (#162).
- Freiwillige Leistungen (#178): 15 Produkte, 7,43 Mio (2023) → 10,13 Mio → 11,58 Mio (2030).
- Burg Querfurt:
  - je Besucher 54,59 → 35,61 EUR
  - 2025 gemeldete Besucher 47.830, aber nur 13.033–26.065 Zahlende (Erlöse 75.143 EUR)
  - Zuwegung/Parkplatz 401 TEUR von 2027 auf „eventuell 2031“ verschoben (#186, #188)
- Leuna: Kreisumlage 10,1 Mio (2023) bis 85,9 Mio (2025); Basisjahr 17,76 statt 18,1 Mio (#85, #103).

**Quellbefunde im Plan selbst (HH2027_T1)**
- S. 35: 85.098,6 statt 85.128,6
- S. 742: −163.224,96 statt −13.224,96
- S. 399: Klassenstärke 36,34 statt 24,05
- S. 649, UMA: gerechnet 5.704, gedruckt 4.704 EUR; Jahreskopf verschoben
- Kita: S. 628 nennt 1.400, S. 76 nennt 1.350
- Wohngeld 34611: Beschriftung „Insgesamt 10,790“ irreführend
- weitere Quellbefunde: HH2025 Anl. 3 S. 2 (21765937); JA2023 S. 12

**Rechtsfragen**
- KVG-Änderung vom 17.12.2025: § 98 Abs. 3 S. 2 Nr. 2 gilt erst ab 2028. Daraus folgen Korrekturen bei T9, T7 und T10.
- UVG: Das Land erstattet 68,7 % statt 70 %.
- § 31 KJHG-LSA: Eigenanteil 30 % laut Gesetz, 38 % laut Plan.
- AufnG-Pauschale deckt nicht (+1,36 Mio).
- Musikschulen: § 127 SGB IV ab 01.01.2028.

**Atlas**
- Abschlussprüfung am 05.12.: 0 A-, 4 B- und 6 C-Mängel, behoben mit #212–#214.
- Linkparser ordnete Seitenzahlen falsch zu: 3.597 Links nach dem Fix ohne Fehllink (#151/#152).
- Vorzeichenwiderspruch TH10 −14,4 / +14,4 auf 16 Seiten.

**Nachtlauf 16./17.12.**
- Texte-Schema uneinheitlich; P schrieb daraufhin /mnt/project-files/texte/SCHEMA_EINHEITLICH.md.
- OCR HH2023 (#237): Stichprobe an 3 von 22 Bildseiten ohne Abweichung; OCR-Fehler (200.000 statt 900.000, fehlende Minuszeichen) als Lücke ausgesondert.
- #249: In #244 hatte P eine abgeschnittene Ziffer übersehen (633,9 statt 633,93).
- Strukturbefund P-36: In anlage_zeile 2025/2026 steht im Feld kontext die Gattung statt des Objekts (136 bzw. 128 Zeilen). Das betrifft die Gemeindeverteilung. Frist 31.12., zuständig T2.
- #251, T15:
  - 2025 mit Satzungswert statt Plan nach NT gerechnet → Mittelwert 10,9 → 11,7
  - Rücklage 2019 „voraussichtlich“ als Ist ausgewiesen
  - Seitenbelege TH NT1 2025 falsch
- #254/#255: Webquellen gesperrt → als „nicht geprüft“ gekennzeichnet.

### 1.3 Wiederkehrende Fehlerarten (Prüf- und Steuerungsregeln)
- **Doppelzählungen und vermischte Abgrenzungen:**
  - F1; #55 mittelbar/direkt; #219 Erstattungen 9,38 Mio
  - #140/#166: 10 statt 14 Hilfearten; Teilbudget 07 statt TH07
  - #42 Personal 11,2 / 11,1
- **Bewertung als Fakt:** #22 „zwei Drittel Leuna“, #186 „falsches Konto“, #198 Fragenkatalog, #255.
- **Kausalität überzeichnet:** „weil“ (#119).
- **Basisjahr, Methodik, Planstand vermischt:**
  - #85 Leuna, #101 Ergebnisspalte gegen JA-Ist, #251 Satzung gegen Nachtrag
  - #162 Zinsen 608,0 gegen 611,3 (Quellenmix)
- **Belegseiten falsch oder fehlend:** #154 Seitenzahl > 770, #251, #175 GDG-Zitat; Zitat nicht wörtlich.
- **Abgeleitete Artefakte nicht neu erzeugt:**
  - DB nicht neu gebaut, Hash-Drift (#73/#81 → #75–#77)
  - wirkungsmodell.json (#66), build_db.py (#177)
  - #234 vor #249 erzeugt
- **Spaltenverschiebung durch CSV-Trennzeichen „;“** (#49/50, #81, #175), mehrfach wiederholt.
- **Autoren-Selbsttest misst das Falsche:**
  - #214: Handy-Breite ohne scrollWidth geprüft
  - Gate-Zählfehler in #252
  - die erste Ursachenvermutung des QA-Threads war falsch
- **Veröffentlichung vor der Prüfung** (#65, #190); Atlas-Oberfläche zunächst nicht im Repo.
- **Schema-Drift durch nachträgliche Festlegungen:**
  - Kennzahlentabellen erst „Kennzahlen“, dann „Tabelle“
  - Regel „ein Betrag je Zelle“ erst nach Merges → 7 Nacharbeits-PRs
- **Race zwischen Merge und Nachforderung** (#239 → #243).
- **Konflikte durch parallele PRs:** DV-Zeile (Datenversion) im Atlas.
- **Fehlversände von P:** „ignore“ an T14, Nachricht an A.
- **P selbst fehlbar:**
  - #81 Spalten übersehen
  - #98 falsche JSON-Meldung, von T2 korrigiert
  - #244 Ziffer übersehen
  - am 03.12. „§ 1 KomHVO“ ungeprüft behauptet

**Regeln, die sich bewährt haben**
- Eigenes, vom Autor unabhängiges Prüfwerkzeug: 50.022 Werte; #149 mit 153 Balken.
- Abgleich mit dem Seitenbild bei Scans und Bildtabellen.
- Byte-gleiche Reproduktion; Zahlenzählung „jede Zahl auf der Belegseite“.
- Bilanzzeilen müssen sich zum Eigenkapital summieren (Toleranz < 0,1 Mio).
- Toleranz bei Überträgen 50 TEUR.
- Test „sicherheit ∈ {hoch, mittel, niedrig}“ sowie Test „keine Seitenangabe > 770“.

**OCR-Regel des Koordinators (16.12. 22:23)**
- Jede Zeile als „OCR/abgeschrieben“ kennzeichnen.
- Summenprüfung ist Pflicht.
- Stichprobe von mindestens 10 % der Bildseiten.
- Ohne Summenprüfung kein Merge; Lücken offen dokumentieren.
- Protokoll: /mnt/project-files/pruefung/Bildseiten_Pruefprotokoll_2026-12-16.md

**QA-System #252**
- Bestandteile:
  - scripts/pruefen.py, GitHub-Action als Gate
  - tests/kernzahlen.csv, scripts/sperre.py
  - tests/sperre_ausnahmen.csv, tests/bekannte_befunde.csv
  - Regeln P1–P6 (Prüfklasse im Titel, Prüfprotokoll als PR-Kommentar, bekannte Befunde nur mit Frist, P6: Generator im selben PR eintragen)
- Prüfbefund P: 41 bekannte Befunde waren ungeprüft übernommen; jetzt mit Fristen versehen. 8 Sperr-Ausnahmen nachgeprüft.
- Regel: Ein echter Gate-Befund wird nicht als „bekannt“ verbucht.

### 1.4 Offene Punkte
- #252 wartet auf die grüne Action. Den Branch-Schutz für main muss Christian einstellen.
- P-36, kontext in anlage_zeile 2025/2026 (Frist 31.12., T2).
- Bekannte Befunde 2020 [1] (Summe der Budgets ≠ Gesamt) und 2025 [6], Frist 31.12.
- #234 nach #249 neu erzeugen; Tabellenköpfe 2020.
- Wallwitz: Auszahlung 2029 = 0 trotz Laufzeit. Eselstall und Dicker Heinrich: 2025 gebaut?
- Finanzmittelbestand Ende 2023: HH2025 nennt 35,9 Mio, JA 40,8 Mio.
- Gesperrte Quellen (Landesrecht, leuna.de, StaLa, Gemeinden) nur auf innere Stimmigkeit geprüft. Wortlaut-Auszüge R-Q49–56 fehlen.
- JA 2025 ist nicht veröffentlicht; Ist 2025 bisher nur vorläufig aus der Ergebnisspalte.

### 1.5 Folgerungen für das Thread-System (eigene Einschätzung)
- Eine einzelne Prüfinstanz ist der Engpass und selbst fehlbar. Die Gate-Automatik soll Routine abfangen: Reproduktion, Trennzeichen, Seitenbereich, Zählungen. P prüft dann nur noch Klasse A/B, also Kernzahlen, Abgrenzungen und Bewertungen.
- Die Fehlerarten wiederholen sich, deshalb gehört jede in einen automatischen Test (Regression), statt nur gemeldet zu werden:
  - CSV-Schema-Validierung
  - Hash-Abgleich DB ↔ Analysen
  - „Generator neu laufen lassen, diff = 0“
- Schema und Regeln vor dem Start paralleler Threads festlegen. Nachträgliche Festlegungen erzeugen Nacharbeit (16.12.: 7 PRs).
- Merge erst, wenn keine Nachforderung des Koordinators mehr offen ist; Nachforderungen an einer Stelle bündeln.
- Freigabekette eindeutig regeln (wer darf was, keine Weitergabe über Dritte, Selbst-Merge-Sperre). Das spart Karten und Blockaden.
- Vertretung für P festlegen und P stichprobenweise gegenprüfen, etwa durch Christians wöchentliche Lektüre von 5 Kernaussagen.

---

## 2. P – Gesamtreview (cmsg_…3529ks)

### 2.1 Auftrag und Vorgaben
- 03.12. 14:43, Christian: Gesamtreview auf Richtigkeit, Konsistenz und Vollständigkeit; außerdem prüfen, ob seine Vorgaben umgesetzt sind; danach die Vorjahre.
- Koordinator 14:53: Die Rücklagenfrage nicht selbst entscheiden, das tut Christian. Zahlenänderungen vor dem Merge gegen das PDF prüfen.
- 15:33, Christian: Screenshots S. 92/S. 769 – gleicher Stichtag, gleiche Abgrenzung?
- 15:41: Rechtsgrundlagen klären. Neuer Teilbereich Verbindlichkeiten/Rücklagen und „Umschuldung“ ins Bundessondervermögen; die These ist als Bewertung zu kennzeichnen.

### 2.2 Befunde
- GESAMTREVIEW_2026-12-03.md (#56): 200 Zufallswerte DB = PDF, 131 Prüfungen ok, Auswertungen reproduzierbar.
- Kritischer Befund: Rücklage zu Beginn 2027 S. 92 = 19.666,1 gegen S. 769 = 24.600,0 TEUR (Differenz 4.933,9). Ein echter Widerspruch; am 07.12. geklärt, S. 769 ist falsch.
- Phasenplan, Entscheidungen und offene Punkte waren veraltet. Christians Vorgaben: 7 von 11 voll umgesetzt, 4 teilweise (z. B. Atlas in EUR statt TEUR).
- R #58: KVG § 98 Abs. 3 S. 2 Nr. 2 gilt erst ab 01.01.2028; § 99 Abs. 3 n.F. regelt die Kreisumlage. P beauftragte daraufhin T9, T7 und T10 direkt mit Folgekorrekturen.
- #59 T10: Wallwitz 372,0 TEUR fälschlich als „vor 2026 veranschlagt“ (S. 31).
- #64: Keine Gemeinde hat 2019–2027 weniger als 3 ausgeglichene Salden; 17 von 20 Gemeinden sind 2027 negativ.
- #67: Landesfachgesetze führen zu Einstufungsänderungen. Beispiele: ÖPNVG § 9 ergibt 3,44 Mio (stimmt); AufnG +1,36 Mio.
- #66: wirkungsmodell.json nicht neu erzeugt. #73/#81: DB nicht neu gebaut → Hash-Drift → Hash-PRs #75–#77.
- P behauptete selbst die Rechtsgrundlage „§ 1 KomHVO“ ungeprüft und strich sie später.

### 2.3 Regeln
- Bewährt: Zufallsstichprobe DB gegen PDF; Prüfung „Repo = Atlas“ (#65).
- Fehlend: Am 03.12. prüften zwei P-Threads parallel. Der Gesamtreview meldete 4 PRs als „ungeprüft“, die der andere P-Thread geprüft hatte. Ab 16:23 prüft und merged nur noch „P – Unabhängige Prüfung“.

### 2.4 Offen
- Abgeschlossen am 03.12. 16:23. Die Rücklagenfrage ist inzwischen geklärt.

### 2.5 Folgerungen (eigene Einschätzung)
- Ein periodisches Gesamtreview ist wertvoll (es fand den Rücklagenwiderspruch). Es braucht aber eine klar abgegrenzte Rolle: Systemsicht statt PR-Prüfung, und nur lesend.
- Rechtsänderungen wirken über mehrere Threads hinweg. Dafür eine Folgeliste „betroffene Aussagen“ führen.

---

## 3. QA-Steuerung (cmsg_…35UWip)

### 3.1 Auftrag und Vorgaben
- 16.12. 14:30, Christian: QA-Threads prüfen und analysieren, wie Code- und Datenqualität wirksam gesteuert werden; Ziel sind „gute und effiziente Systeme“.
- 17.12. 05:04 (06:04 Ortszeit), Christian:
  - Er kann nicht jede Maßnahme beurteilen; das System soll effizient und sauber sein.
  - Nachtläufe nur nach vorheriger Projektarbeit, gestuft.
- 17.12. 06:27: Karte „PR öffnen“ → #252. Die Entscheidung des Koordinators allein reichte im Auto-Modus nicht.

### 3.2 Befunde (QA_ANALYSE_2026-12-16.md)
- R1: kein Gate. 222 PRs, keiner abgelehnt, Median 1,2 min vom PR zum Merge, 0 GitHub-Reviews.
- R2: veraltete Ausgaben. 4 Generatoren neu laufen lassen → 6 Dateien abweichend. Später zählte das QA-System 37 Generatoren und 13 veraltete Ausgaben.
- R3: Die Sperre gilt nur auf dem Papier; 8 Zugriffe auf gesperrte Tabellen (z. B. erzeuge_transfers.py auf anlage_zeile 2026).
- R4: Die Vorjahres-Suite erzeugt 63–69 Fehlalarme je DB und stürzte für 2025/2026 bisher immer ab. Nach der Reparatur bleiben 8 Abweichungen 2025.
- R5: Kernzahlen mit zwei Quellwerten haben keine Abstimmregel.
- R6: veröffentlicht vor der Prüfung. „Bekannte“ Befunde (t-05, a-06-1) machen Rot zur Gewohnheit.
- R7: Prüftiefe nicht nach Risiko gestaffelt; #222 in 90 s gegen ein Zwischenprodukt statt gegen das PDF.
- R8: keine Prüfspur. Nur 32 von 222 PR-Texten nennen eine P-Prüfung; alle Merges laufen unter Christians Konto.
- R9: DV wird von Hand gepflegt.
- R10: nur eine Prüfinstanz.
- Gate-Erstlauf: Er fand einen echten Befund (Ämterkopfzeile 177 px bei 1280 px Breite statt ≤ 160). Der QA-Thread vermutete zuerst die falsche Ursache, außerdem zählte das Gate falsch.

### 3.3 Regeln (vorgeschlagen bzw. umgesetzt)
- Stufe 1, technisch:
  - Prüfbefehl und Gate
  - tests/kernzahlen.csv mit 14 Kernzahlen, die Rücklage S. 92/S. 769 als Regel
  - echte Sperre (sperre.py), DV automatisch
- Stufe 2, Verfahren:
  - Prüfklassen A–D (etwa 45 PRs Klasse A, 48 Klasse D)
  - Prüfprotokoll am PR
  - Kernzahlen nur mit Christians Ok ändern
- Stufe 3: Christian liest wöchentlich 5 Kernaussagen gegen (etwa 15 min).
- Nachtlauf-Stufen 0/1/2/manuell.

### 3.4 Offen
- #252: Gate grün bekommen, dann mergen; Branch-Schutz für main durch Christian.

### 3.5 Folgerungen (eigene Einschätzung)
- Die Analyse ist treffend. Das Gate wirkt aber erst mit Branch-Schutz; vorher bleibt es eine Empfehlung.
- Fehlalarme sofort beseitigen oder mit Frist versehen, damit Rot ein ernstes Signal bleibt.
- Die Prüfspur gehört als Kommentar an den PR, nicht nur in Thread-Nachrichten.

---

## 4. A – Aufräumlauf (cmsg_…35QT6m)

### 4.1 Auftrag und Vorgaben
- 16.12. 14:35, Christian:
  - Aufräumlauf alle 2 Nächte
  - Dateien, Threads, Führungsdokumente und Branches auf Konsistenz prüfen, archivieren, Threads schließen
  - Führungsdokumente höchstens 3 KB
- 14:38: Karte „Grundreinigung + Nachtlauf“ → #223.
- Branches: nicht löschen, nur ungemergte melden (Koordinator mit Christians Nachricht). A hatte vorher eine Sammellöschung ohne Christians eigene Zustimmung abgelehnt.
- 17.12. 05:04: Lauf nur, wenn es seit dem letzten Bericht neue Commits oder PRs gibt; zusätzlich gilt eine 36-Stunden-Sperre.

### 4.2 Befunde
- Alle Führungsdokumente waren größer als 3 KB (Thread-Protokoll 7,6 KB). Phasenplan und Projektauftrag („keine Vorjahre“) waren veraltet; STECKBRIEFE.md doppelt.
- #223: Dokumente ≤ 2,7 KB, Langfassungen in docs/archiv/. P fand in den Kurzfassungen verlorene Festlegungen:
  - Abnahmekriterien je Phase, z. B. 1.1 = Stichprobe ≥ 50 Werte
  - Schreibpfade, Kennungen, Leitfragen, Sperrvermerke
- Probelauf 17.12.: Phasenplan erneut veraltet (2020–2023 inzwischen in der DB), E-021 fehlte, neue Threads ohne Kennung. Der Atlas online ist 3 Zeilen länger (Plattform-Hülle, inhaltlich gleich).
- A merged #250 (P darf nicht selbst mergen), ohne die Uhrzeiten der Freigaben gegenzuprüfen.
- #256/#259: Kennungen ausgelagert nach docs/threads/01_KENNUNGEN.md.

### 4.3 Regeln
- Bewährt: Archiv byte-gleich; Prüfung der Kurzfassungen durch P.
- Fehlend: Pflichtprüfung, dass beim Kürzen keine Festlegung verloren geht. Der Phasenplan wird nicht automatisch aktualisiert.

### 4.4 Offen
- Phasenplan nachführen; E-021 ins Entscheidungslog übernehmen.

### 4.5 Folgerungen (eigene Einschätzung)
- Der Aufräumlauf soll Abweichungen prüfen und melden, statt Inhalte umzuschreiben. Kürzungen nur mit Liste „verschoben nach“.
- Ein Thread, der fremde PRs merged, muss die Freigabe nachweisen (Datum, Uhrzeit, Quelle).

---

## 5. Ü – Überwachung Nachtschicht 03./04.12. (cmsg_…35GkrP)

### 5.1 Auftrag und Vorgaben
- Start 03.12. 21:27. Checkliste docs/NACHTSCHICHT_CHECKLISTE.md (#100): 15 Textauswertungen mit Lücken, zugeordnet zu 10 historischen Reihen; Aufträge an T2–T10.
- Christian 21:28: Vorjahre vor 2024 nur dort, wo es sinnvoll ist (Stellenplan, Jugendhilfe, freiwillige Leistungen, kommunengebundene Leistungen).
- Christian 21:46, verbindlich: Normierung auf Mengengrößen (je Fall, Besucher, Schüler, Einwohner) und Plausibilisierung. Pilot Burg Querfurt und Museum Merseburg → Checkliste Teil D (#108).
- Regeln an alle Threads:
  - Textmuster festgelegt
  - Ist (JA) und Ergebnisspalte trennen
  - Textfassungen kennzeichnen
  - nur P merged, nur T2 veröffentlicht

### 5.2 Befunde
- Normierung:
  - Burg je Besucher 54,59 → 45,32 → 35,61 EUR; Museum Merseburg 61,37 → 84,64 EUR
  - Musikschule Merseburg je Schüler 1.072 (2023) → 1.491 EUR (Plan 2027)
  - VHS je Kursstunde: Plan 2027 etwa 60 % über Ist 2025
- Stellenansatz deckt das Soll zu 94,8 % / 91,9 % / 89,0 % (2023–2025). Kosten je besetzter Stelle +12,5 %.
- Kreisumlage je Einwohner (übrige 19 Gemeinden): 410 → 573 EUR (2019 → 2026). Leuna liegt beim 1,7- bis 13,7-Fachen des Medians.
- Jugendhilfe: Hilfen je Einwohner 70 (2016) → 206 (Ist 2025) → 261 EUR (Plan 2027).
- Sperren (P, 21:40): 2025 stelle, anlage_zeile, Kennzahlen, Gemeinden ungeprüft. Für 2024 fehlt der Scan zu Budget 10.
- PRs #101–#130; 21 PRs in etwa 40 min gemergt.

### 5.3 Regeln
- Bewährt:
  - Atlas-Runden gebündelt (DV springt nicht ständig)
  - Werte zwischen Threads abgeglichen (T8 gegen T5: 56 Werte identisch)
  - Doppelarbeit verhindert (H8)
- Fehlend: Die Merge-Taktung ließ kaum Prüftiefe zu. T3 konnte keinen eigenen PR anlegen.

### 5.4 Offen
- Wartet auf PC: StaLa-Vergleichswerte, Leuna-JA, Scanseiten 2024/2025, Querbudgets 99-4/5/7 ohne Zeitreihe. Die HH-PDFs 2021–2023 wurden später teilweise beschafft.

### 5.5 Folgerungen (eigene Einschätzung)
- Eine Überwachungsrolle für Nachtläufe hat sich bewährt. Sie braucht aber eine Obergrenze für Merges je Stunde bzw. Prüfklassen.
- Eine feste Liste „wartet auf Christians PC“ führen und diese Quellen gesammelt beschaffen.

---

## 6. Verwaltungstexte je Amt chronologisch (cmsg_…35B7n2)

### 6.1 Auftrag
- Christian 16.12. 22:00 (23:00 Ortszeit): Alle Texte der Verwaltung systematisch erfassen und nach Budgets und Ämtern chronologisch in einer Sammeldatei zusammenführen, um langfristige Ausgabenlinien und Argumentationen auszuwerten.

### 6.2 Befunde
- Eine solche Sammlung gab es bisher nicht.
- #234: analysen/texte_chronologisch/ mit 8.964 Texten, 1.525 Tabellen und 85 Abbildungen.
- Überleitung Produkt/Amt auf den Zuschnitt 2027: 1.164 Zeilen, 0 offen. Als Annahmen markiert: 35181 → 06-3, 41442 → 08-2, Ordnungsamt bis 2023 → 03-1.
- P: Multiset-Vergleich 0 Abweichungen. 871 Budgetabweichungen 2025/2026 sind durch Umgliederungen erklärt.

### 6.3 Regeln
- Formate nicht selbst normalisieren; maßgeblich ist das Schema von P.
- _stand_eingang.md hält je Jahresdatei den Commit fest. Merge erst, nachdem alle Jahres-PRs gemergt sind.

### 6.4 Offen
- Nach #249 neu erzeugen.
- Die inhaltliche Auswertung der Ausgabenlinien steht aus (Abstimmung mit Christian).
- 2022 und 2024 sind lückenhaft.

### 6.5 Folgerungen (eigene Einschätzung)
- Sammeldateien gehören in die Generator-Registrierung (P6). Dann meldet das Gate Stand-Drift automatisch.

---

## 7. Texte 2020 (cmsg_…35HjHA)
- **Umfang:**
  - #225: 1.046 Abschnitte, 133/133 Produkte (Plan 696 S., 1. NT 119 S.)
  - #244: 137 Tabellen, 3 Bildtabellen, 11 Abbildungen; 11.246 bzw. 11.247 Zahlen auf der Belegseite
- **Lücken:**
  - amt immer null (der Plan nennt keine Ämter)
  - nicht erfasst: Erläuterungen zum Stellenplan, Wirtschaftspläne, Beschlussanlagen
  - 5 Zeilen mit th = „99“ statt null
- **Besonderheiten:**
  - 474 Mehrbetragszellen
  - 76 Seiten zunächst nur als Codeblock (der Thread hatte nur 9 gemeldet)
  - #249: abgeschnittene Ziffer S. 7, von P übersehen; generische Tabellenköpfe

## 8. Texte 2021 (cmsg_…35A52V)
- **Umfang:**
  - #226: 1.059 Abschnitte (Vorbericht S. 21–74, 135 Produkte)
  - #236: 254 Tabellen, 6 Grafiken
- **Lücken:**
  - Produkttexte nur aus dem Entwurf, der nur als Textfassung vorliegt (seite = gedruckte Seitenzahl)
  - Grafik S. 37 fehlt
- **Besonderheiten:**
  - Quellfehler der Textfassung (S. 267, 313/316/322, Vorzeichen 2019) im README dokumentiert (#248); Bewirtschaftungskosten 2019 bei Auswertungen ausschließen
  - Skript lag zunächst nicht im Repo

## 9. Texte 2022 (cmsg_…353Fhs)
- **Umfang:**
  - #227: 124 Abschnitte (Vorbericht, Budgeteinleitungen, Budgetierungsrichtlinie)
  - #239/#243: 102 Tabellen, 13 Abbildungen; 5.174 Zahlen
- **Lücken:**
  - Der Plan 2022 hat keine Produktblätter; nur 16 von 135 Produkten sind erläutert
  - Stellenplan, Anlagen und Satzung nicht erfasst
- **Besonderheiten:**
  - Race: Die Nachforderung des Koordinators kam nach dem Merge von #239 → #243
  - S. 101: Zahl und Bemerkung verklebt; S. 34: doppelte PDF-Zeichen

## 10. Texte 2023 (cmsg_…35FYC9)
- **Umfang:**
  - #232: 1.220 Abschnitte, 139 Produkte
  - #240: 205 Tabellen, 13 Grafiken, 1.333 Zeilen; 6.868 von 6.869 Zahlen belegt
- **Lücken:**
  - amt leer (begründet)
  - Satzung, Budgetierungsrichtlinie und Stellenplan fehlen
- **Besonderheiten:**
  - Gesamt- und Budgetpläne nur als Bildseiten → OCR-DB #237 mit Stichprobe 3/22; OCR-Fehler ausgesondert
  - 104 Kennzahlentabellen umbenannt

## 11. Texte 2024 (cmsg_…35TsoD)
- **Umfang:**
  - #233: nur Kurzfassung Teil I, 151 Abschnitte, 266 Einträge (103 Tabellen, 12 Abbildungen, 7 Bildtabellen abgeschrieben)
- **Lücken:**
  - keine Produktseiten; Begründungen nur in den Budget-Erläuterungen (S. 32–80)
  - nur einzelne Tabellen am Seitenbild geprüft
- **Besonderheiten:**
  - 210 Mehrbetragszellen
  - Druck-Steuerzeilen S. 9/10; gespiegelte Spaltenköpfe S. 66
  - Doppelerfassung S. 21
  - Spaltenkorrektur am Seitenbild auf Verlangen des Koordinators

## 12. Texte 2025 (cmsg_…355Pp2)
- **Umfang:**
  - #228: 1.211 Abschnitte (Vorbericht S. 19–85, 16 TH-Einleitungen, 148 von 150 Produkten, NT1-Vorbericht)
  - #235: 90 Tabellen, 7 Abbildungen, 140 Kennzahlentabellen → 1.448 Einträge
  - #246: 127 Mehrbetragszellen behoben; 3.169 Zahlen
- **Lücke (wichtig):**
  - Anlagen 1–4 und die NT-Änderungslisten wurden ausgelassen, „weil sie in der DB stehen“
  - anlage_zeile 2025 ist in der DB aber gesperrt und strukturfehlerhaft (P-36). Diese Inhalte fehlen also in beiden Beständen geprüft.

## 13. Texte 2026 (cmsg_…35WDKT)
- **Umfang:**
  - 1.345 Abschnitte (Vorbericht S. 19–90, 149 Produkte, Satzung, Anl. 2/3, 1. Nachtrag als Änderungsebene)
  - #238: 385 Zeilen (77 Tabellen, 141 Kennzahlentabellen, 148 Personaleinsatz, 10 Grafiken)
  - #245: 82 Mehrbetragszellen behoben → 1.733 Zeilen, 2.694 Zahlen
- **Lücken:**
  - amt in 152 Zeilen leer (begründet); 36363 und 41442 ohne Amt
- **Besonderheiten:**
  - 54 Produktabschnitte mit abgetrennter Spalte Personaleinsatz, nachgeholt
  - 8 Bildtabellen des Jugendamts (S. 70–79) abgeschrieben; Abfallgrafik mit ±250 t abgelesen
  - P hat 1.498 Zahlen geprüft und S. 70/37 am Bild verglichen

## 14. Texte 2027 (cmsg_…35V35P)
- **Umfang:**
  - #229: 1.181 Abschnitte (Vorbericht S. 19–94, Budgetierungsrichtlinie, TH-Einleitungen, 147 Produkte); Abgleich mit dem Inhaltsverzeichnis ohne Lücke; Stichprobe 12/12. Referenz für SCHEMA_EINHEITLICH.
  - #241: 78 Tabellen, 13 Abbildungen (2 abgelesen, S. 61/91), Bildtabelle UMA S. 82, 140 Kennzahlentabellen; 1.433 Zeilen
  - #247: 215 Mehrbetragszellen → 0
- **Lücke:**
  - rahmenlose Kleintabellen (z. B. Kita-Zuweisungen S. 76) nur im Fließtext
- **Besonderheiten:**
  - Schema-Drift: P beschied „Kennzahlen“, dann legte der Koordinator „Tabelle“ fest → 140 Umbenennungen
  - S. 37 und S. 79 vom Seitenbild erfasst (pdfplumber verschiebt die Spalten)
  - P bestätigt Abschreibungen 2027: 17.950,3 TEUR (S. 37 = S. 120)

### Gemeinsame Punkte der Texterfassung (Prüfregeln, Folgerungen)
- **Regeln:**
  - SCHEMA_EINHEITLICH.md
  - Skript unter data/texte/build_texte_JAHR.py, byte-gleiche Reproduktion
  - jede Zahl auf der Belegseite
  - „ein Betrag je Zelle“
  - Kennzeichnungen „[aus Grafik abgelesen]“ und „OCR/abgeschrieben“
  - Bildseiten-Stichprobe ≥ 10 %
- **Fehlerbild:** Das Schema entstand erst während des Laufs; das kostete 7 Nacharbeits-PRs (#243–#247 u. a.). Der Zeitrahmen von 30 min je Folgeauftrag war zu knapp für die Bildprüfung.
- **Eigene Einschätzung:**
  - Bei parallelen Jahres-Threads zuerst ein Referenzjahr fertigstellen und abnehmen, daraus Schema und Prüfskript (Mehrbetragszellen, Leerfelder, Codeblöcke) als Gate-Test ableiten, erst dann die übrigen Jahre starten.
  - Begründungen wie „liegt in der DB“ nur zulassen, wenn die DB-Tabelle freigegeben ist.

---

## Übergreifende Folgerungen für ein Thread-System mit dauerhafter QA (eigene Einschätzung)
1. **Technisches Gate als Pflicht:** pruefen.py als Action mit Branch-Schutz. Merge nur bei Grün oder mit befristeter, begründeter Ausnahme.
2. **Prüfklassen nach Risiko (A–D):** Kernzahlen, Abgrenzungen und Bewertungen tief prüfen, gegen PDF bzw. Seitenbild. Reine Darstellung prüft automatisch.
3. **Kernzahlen-Datei mit Abstimmregel:** Jede Aussage im Atlas oder Bericht gegen tests/kernzahlen.csv; Änderungen nur mit Christians Ok.
4. **Drift-Schutz:** alle Generatoren registriert (P6); Hash DB ↔ Analysen; Neulauf mit diff = 0 im Gate.
5. **Sperre technisch durchsetzen** (sperre.py). Lückenbegründungen dürfen nicht auf gesperrte Tabellen verweisen (Texte 2025).
6. **Schema und Regeln vorab festlegen:** Referenzjahr bzw. Referenz-PR zuerst; Nachforderungen bündeln; Merge erst ohne offene Nachforderung.
7. **Klare Rollen:** eine Prüfinstanz P mit Vertretung; Gesamtreview nur lesend und periodisch; Freigaben nur direkt und nachweisbar; keine Selbst-Merges; Prüfprotokoll am PR.
8. **Zweiter Blick:** Christian liest wöchentlich 5 Kernaussagen gegen (Stufe 3). P wird gelegentlich selbst stichprobenhaft geprüft.
9. **Nachtläufe nur bei Aktivität,** mit Obergrenze für Merges und einer gebündelten Atlas-Veröffentlichung.
10. **Gesperrte Quellen** (Landesrecht, StaLa, Gemeinden, leuna.de) in einer Liste „wartet auf PC“ sammeln, gebündelt über Christians Rechner beschaffen und bis dahin als „nicht geprüft“ kennzeichnen.
11. **Führungsdokumente ≤ 3 KB** nur mit Verlustprüfung; Phasenplan und Entscheidungslog bei jedem Freigabe-Ereignis automatisch nachführen.
12. **Kommunikation:** Fehlversände (P mehrfach, T9 „placeholder“) vermeiden, Empfänger vor dem Senden prüfen.

## Hinweise zu Memory
- Memory wurde für dieses Inventar nicht herangezogen. Alle Angaben stammen aus den Threads und aus /mnt/project-files/qa/QA_ANALYSE_2026-12-16.md.
- Möglicherweise neu und merkenswert:
  - Rücklage Beginn 2027 = 19,7 Mio; S. 769 ist laut Amt für Finanzwesen (07.12.2026) fehlerhaft.
  - Offen für Christian: Branch-Schutz für main.
