# 03 – Entscheidungslog

> **Leitdokument.** Jede grundlegende Entscheidung mit Datum, Begründung und verworfenen Alternativen.
> Neue Einträge oben. Entscheidungen werden nicht gelöscht, sondern ggf. durch neue Einträge abgelöst.

## E-022 · 17.12.2026 · Gesamtanalyse Haushaltskonsolidierung (Christian, Threads T19/T20)
- **Ziel:** belegte Gesprächsgrundlage zur Konsolidierung (HH 2028, Ziel 2028–2032); je Punkt Befund, Fragen, Chancen (Best Case). Kein Termin.
- **Aufbau:** Teil 0 Maßstab (Konsolidierung, Good Governance) vorn, Teile A–E, Gesamtdokument + Kurzfassung, am Ende Bereich „Konsolidierung“ im Atlas.
- **Rechtsbindung 3-stufig:** echte Pflicht (= E-010) / Pflicht mit Spielraum / freiwillig; Verständnis je Kapitelanfang.
- **Auswahl:** ≥ 1 Mio. EUR Zuschussbedarf voller Steckbrief, 0,25–1 Mio. kurz, Rest Sammelzeile. Beteiligungen und Klinikum dabei; Abfall nur Vermerk.
- **Dokupraxis und Look and Feel:** KISS, Kernaussage ≤ 3 Sätze, Grafik vor Tabelle, Steckbrief = 1 Druckseite, Zahlen einmal aus der DB erzeugt.
- **Organisation:** eigenes Thread-System T20.x mit Ablage-Thread (T20.V) und dauerhafter QA (T20.Q); Merge weiter nur durch P.
  Hauptordner `gesamtanalyse/`. Konzept: `gesamtanalyse/00_steuerung/KONZEPT.md`.

## E-021 · 16.12.2026 · Vorjahre 2019–2027: Jahresabschlüsse, Haushalte 2020–2023, Verwaltungstexte (Christian, Projektchat)
> Nachgetragen durch Thread P (Auftrag Koordinator, Aufräumlauf A 17.12.); dokumentiert nur. Zeiten Ortszeit.
- **Jahresabschlüsse (15:44):** Informationen der JA 2019–2024 nachziehen (umgesetzt PR #224).
- **Haushalte 2020–2023 (22:58 „Fahre fort“, 23:04):** parsen, je Jahr ein eigener Thread (PR #231 HH 2020/21, #242 HH 2022,
  #237 HH 2023 mit geprüfter Texterkennung der Bildseiten; Lücken offen dokumentiert).
- **Verwaltungstexte 2020–2027 (23:04):** systematische Erfassung aller Textteile je Jahr, eigener Thread je Jahr, gleiche
  Systematik (`data/texte/texte_JAHR.jsonl`, einheitliches Schema). **Tabellen, Abbildungen, Grafiken (23:14)** werden mit erfasst.
  Umgesetzt PR #225–#230, #232, #233, #235, #236, #238–#241, #243–#249.
- **Qualitätskontrolle (23:23):** Werte aus Seiten ohne Textschicht je Zeile gekennzeichnet, Pflicht-Summenprüfung, Stichprobe
  ≥ 10 % der Bildseiten gegen Seitenbild durch P (Protokoll im Projektordner `pruefung/`).
- **Sammeldatei je Amt:** alle Texte chronologisch je Amt (Stand 2027) mit Überleitung Produkt → Amt (PR #234); inhaltliche
  Auswertung der Ausgabenlinien und Argumentation folgt nach Abstimmung mit Christian.

## E-020 · 16.12.2026 · Aufräumlauf und Größe der Führungsdokumente (Christian, Thread A)
- **Entscheidung:** Ein Thread „A – Aufräumlauf“ prüft alle 2 Nächte Dateien, Threads, Führungsdokumente, Bearbeitungslisten und
  Branches auf Ordnung, Konsistenz und Aktualität. Führungsdokumente höchstens 3 KB; längere Historie in `docs/archiv/`.
  Einmalige Grundreinigung vorab (Christian, Entscheidungskarte 16.12.2026 15:38 Uhr).
- **Regeln:** archivieren statt löschen; Änderungen nur per PR; Branches nur nach Freigabe löschen; Threads schließt der
  Koordinator auf Meldung von A; K und Themen mit offener Entscheidung bleiben unberührt. Konzept: `/mnt/project-files/a/KONZEPT_Aufraeumlauf.md`.

## E-019 · 03.12.2026 · Mehrjährige Darstellung, Jugendhilfe-Reihen und Verteilung auf Gemeinden (Vorgaben Christian, Projektchat)
> Nachgetragen durch Thread P (Gesamtreview, Auftrag Koordinator); dokumentiert nur, entscheidet nichts neu.
- **Jugendhilfe (12:27):** je Hilfeart Tabelle und Grafik mit Fallzahlen und Kosten je Fall; Vorjahre werden ergänzt (umgesetzt T3, PR #51/#53).
- **Mehrere Haushaltsjahre (12:29):** Leistungen und Zuschüsse an die Kommunen nicht nur für ein HH-Jahr darstellen, sondern je Jahr
  und kumuliert mit Ausreißern (umgesetzt T5, PR #52; Vorjahre nach Freigabe E-007).
- **Linie 5 und versteckte Begünstigung (12:37):** Linie 5 anteilig auf die Streckengemeinden verteilen; Posten suchen, die einer Kommune
  „versteckt“ zugutekommen. Umsetzung T5 (PR #55): Kategorie „mittelbar zugeordnet“, nie mit direkten Zahlungen summiert; Linie 5 nach
  30 Haltestellen, weil Streckenkilometer je Gemeinde nicht belegbar waren.
- **Ortsangabe „Zachswitzsch“** (K 2127, S. 110) wird auf Weisung Christians als Zaschwitz (Wettin-Löbejün) geführt (T2).

## E-018 · 03.12.2026 · Darstellung im Haushaltsatlas (Vorgaben Christian, Projektchat)
> Nachgetragen durch Thread P; dokumentiert nur.
- **Verlaufskurven (08:46):** farblich erkennbar, ob aktueller Wert und Trend für den Kreishaushalt günstig oder ungünstig sind.
- **Aufgeklappte Zusatzinfos (11:19, „Durchgehend anwenden!“ 11:20):** über die volle Tabellenbreite, gut lesbar für Mandatsträger;
  Beträge in TEUR, Kontonamen ausgeschrieben (Zusage Koordinator 11:20).
- **Aktive Auswahl (12:35):** ein ausgewählter Bereich muss sichtbar sein.
- „Auf einen Blick“ auf jeder Ebene einschließlich der Querbudgets 99-1 bis 99-9; Datenversion unten auf jeder Seite.

## E-017 · 03.12.2026 · Stil und Textmuster aller Analysen (Vorgaben Christian, Projektchat)
> Nachgetragen durch Thread P; dokumentiert nur.
- **KISS (10:36):** korrekt, aussagekräftig, verständlich, prägnant; Kernaussage oben.
- **Analysetext statt „Datentext“ (10:49, 10:52):** je Einheit Kernaussage, Treiber, Gegenbewegung, Auffälligkeit; Zahlen in ganzen Sätzen,
  keine Zahlenketten mit Pfeilen. Mustervorlage: `analysen/gesamtbericht/MUSTERVORLAGE_ANALYSETEXT.md` (T8).
- **Faktencheck (10:53):** eigener Abschnitt; Aussage der Verwaltung mit Seite, Planzahlen, Bewertung bestätigt / teilweise /
  widersprüchlich / nicht belegt.
- **Geltung (11:00):** besonders für Stellenplan, Jugendhilfe, freiwillige Leistungen, Amt für Kultur und Sport und die Verteilung
  nicht pflichtiger Leistungen auf die Kommunen (mehrjährig). **Burg Querfurt / Kultur (11:01):** auch Mittel unter anderen
  Benennungen und Projekten suchen (Bauunterhalt, Immobilienmanagement, Förderung), mit Seitenangabe.

## E-016 · 03.12.2026 · Schema 0.2: mehrjahresfähige Werte (umgesetzt T2, gemergt durch den Koordinator)
> Nachgetragen durch Thread P; `02_DATENMODELL.md` verlangt für Schemaänderungen einen Eintrag hier.
Jeder Wert trägt `planjahr` (HH-Jahr des Plans) und `planstand` (Vorlage/Beschluss/Nachtrag/Jahresabschluss, E-013); die
Vergleichsspalten eines Plans werden mit Bezugsjahr `jahr` und `art` (Ergebnis, Ansatz, Finanzplanung …) gespeichert. Ämter sind
Berechtigungsbudgets mit Produktzuordnung (S. 15); Gemeinde/Ort nach E-010 in `gemeinde`, `ortsteil`, `ort_zuordnung`.
Vorjahre kommen als weitere Planstände ohne Umbau hinzu. Technische Wahrheit: `db/schema.sql`.

## E-015 · 03.12.2026 · Freigabe von Pull Requests (Klarstellung Christian, 08:58)
> Nachgetragen durch Thread P; steht inhaltlich bereits in `docs/threads/00_THREAD_PROTOKOLL.md`.
Der Koordinator (Master) darf PRs freigeben und mergen. Einzige Ausnahme: Fragen, Entscheidungskarten und PRs aus dem
Konzept-Thread K gibt nur Christian frei. Daten und Analysezahlen prüft vor dem Merge der unabhängige Prüf-Thread P.

## E-014 · 03.12.2026 · Rechtliches Hintergrundwissen als Arbeitsgrundlage (Vorgabe Christian, Konzept-Thread K)
**Vorgabe (Christian):** Neben dem Zahlenwerk müssen die rechtlichen Hintergründe bekannt sein, sowohl zur Haushaltsführung der
Kommunen in Sachsen-Anhalt als auch zu den relevanten Aufgaben eines Landkreises in Sachsen-Anhalt. Das ist Hintergrundwissen für
Einstufungen und Analysen und nur dann Teil der Auswertung, wenn es zwingend erforderlich ist.
**Umsetzung (Konzept-Thread):**
- Referenzdokument `docs/06_RECHTSGRUNDLAGEN.md` als Nachschlagewerk für alle Threads, nicht als Auswertung.
- Teil A, Haushaltsrecht LSA: KVG LSA (Haushaltswirtschaft), KomHVO, Haushaltsausgleich und Konsolidierung, vorläufige Haushaltsführung,
  Nachtragshaushalt, Verpflichtungsermächtigungen, Kredite, Stellenplan, Kreisumlage/FAG LSA, Kommunalaufsicht.
- Teil B, Aufgaben des Landkreises: je Aufgabe Rechtsgrundlage, Wirkungskreis (übertragen/eigen), Bindung von Ob und Umfang
  (Grundlage für die Einstufung nach E-010/E-012), Bezug zu Budget/Produkt; Schwerpunkt SGB VIII, Schulträgerschaft, ÖPNV, Soziales,
  Ordnungs- und Gesundheitsaufgaben.
- Belegpflicht gilt auch hier: jede Norm mit Fundstelle und Fassung aus amtlicher Quelle (z. B. Landesrecht Sachsen-Anhalt,
  Gesetze im Internet), nicht aus Erinnerung.
- Erstellung durch einen Recherche-Thread im Auftrag des Koordinators; T5 und die Analysen T3/T4 nutzen das Dokument.

## E-013 · 03.12.2026 · Planstände HH 2027 und Auswertung „Entscheidungsspur“ (Christian, Konzept-Thread K)
**Entscheidung:**
1. **P-07, Dateinamen:** Christian überlässt die Lösung dem Konzept-Thread. Festgelegt: Die Dateien `2027_Beschluss_…` werden in
   `2027_Vorlage_…` umbenannt (Umsetzung T1, `MANIFEST.csv` und `04_QUELLEN.md` nachziehen); Planstand in der DB „Vorlage“.
   Nach dem 09.12.2026 wird der Beschluss als eigener Planstand ergänzt (Änderungen aus der Sitzung).
2. **P-05, Entwurf vs. Vorlage:** Christian überlässt die Lösung dem Konzept-Thread. Festgelegt: Kein eigener Planstand „Entwurf“; die
   Änderungen aus Anl. 2 (Änderungen zum Entwurf) werden als Differenzposten zur Vorlage erfasst (Umsetzung T2).
3. **Auswertung „Entscheidungsspur 2024–2027“** (von Christian bestätigt): je Thema Beschluss (HH 2025, HH 2026, Nachträge),
   Wirkung in Plan und Ist, Umgang im HH 2027 – mit Belegen. Beginn mit Stellenplan und Jugendhilfe, sobald die Vorjahres-PDFs
   freigegeben sind (E-007). Bewertung („Fehlentscheidung“) getrennt gekennzeichnet; Musterprüfungen nach E-011.
4. **Darstellungsform (Christian):** vorerst **keine Druckfassung** des Briefings; Christian will zuerst das gebaute Modell und die
   Auswertungen online sehen.
**Begründung:** BV 062/2026 ist bis 09.12.2026 nicht beschlossen (E-007); ein Entwurf liegt nur als Änderungsliste vor.
**Verworfen:** Stand nur im Manifest kennzeichnen (Dateiname bliebe irreführend); Entwurf als vollständigen Planstand rekonstruieren.

## E-012 · 03.12.2026 · Abgrenzungsfragen der Pflicht/freiwillig-Liste (Entscheidung Christian, Konzept-Thread K; Anfrage T5)
**Entscheidung:** Konkretisiert E-010.
1. **Pflichtaufgaben ohne Spielraum** (z. B. Kfz-Zulassung, Hilfen zur Erziehung) werden in der Liste **aufgeführt**,
   gekennzeichnet als „Pflicht, kein Spielraum“, und **nicht** in die Summe „gestaltbar“ eingerechnet. Die Liste ist damit vollständig.
2. **Interne Querschnittsdienste** (IT, Personal, Gebäude, Steuerung) werden als „gestaltbarer Umfang“ gelistet, aber in einem
   **eigenen Block** getrennt von den Fachaufgaben ausgewiesen.
3. **Schulträgerschaft** (Schulen, Sporthallen, Schülerbeförderung) wird **insgesamt** gelistet, gekennzeichnet als
   „Pflicht im Ob, Umfang gestaltbar“, weil das Gesetz kein bezifferbares Mindestniveau festlegt.
**Verworfen:** Pflichtaufgaben ohne Spielraum weglassen (Vorschlag T5; widerspricht „alles“); Querschnittsdienste nicht listen;
bei der Schulträgerschaft nur Standards über dem Minimum (Minimum nicht bezifferbar).

## E-011 · 03.12.2026 · Relevanzschwelle für Haushaltsänderungen (Entscheidung Christian, Konzept-Thread K)
**Entscheidung:** Eine Änderung einer Haushaltsposition gilt im Briefing als relevant ab **50 TEUR und zugleich 5 %** oder ab
**250 TEUR** unabhängig vom Prozentsatz. Grundeinstellung für Briefing und Auswertungen; im durchsuchbaren Modell frei einstellbar.
**Anlass (Christian):** Änderungen um wenige hundert Euro sind nicht sinnvoll. Schwerpunkte der Entwicklung ab 2024: Stellenplan
und Jugendhilfe; darüber hinaus sollen gerade die „versteckten“ Entwicklungen erkannt werden.
**Musterprüfungen (Entscheidung Christian, 03.12.2026):** alle fünf Muster plus Sonderregeln Stellenplan/Jugendhilfe;
**Schwerpunkt Planungsfehler** (Muster 3).
- Schwelle auch kumuliert 2024–2027 anwenden (schleichende Entwicklung).
- Muster-Prüfungen: Umschichtung bei stabiler Budgetsumme; systematische Planfehler (Plan-Ist, Nachträge); wandernde Finanzplanung
  (dasselbe Jahr in aufeinanderfolgenden Plänen); neue/verschwundene Positionen ohne Erläuterung.
- Stellenplan ohne Euro-Schwelle: jede Stellenänderung relevant; zusätzlich Personalaufwand ohne Stellenmehrung, fortgeschriebene
  befristete/Projektstellen.
- Jugendhilfe: Änderungen ≥ 5 % bei Fallzahl oder Kosten je Fall je Hilfeart; Zerlegung Fallzahl- vs. Kosten-je-Fall-Effekt.
**Verworfen:** 100 TEUR und 10 % / ab 500 TEUR (Empfehlung Konzept-Thread); 250 TEUR und 10 % / ab 1 Mio. EUR (zu grob);
nur Muster 1 und 3; keine Musterprüfung.

## E-010 · 03.12.2026 · Enge Pflichtdefinition für die Einstufung, Sortierung und Geografie (Entscheidung Christian, Konzept-Thread K)
**Auftrag (Christian):** Alles identifizieren, was nach enger Definition keine gesetzliche Pflichtaufgabe des Landkreises ist,
nach geeigneten Haushaltskriterien und, wo möglich, geografisch sortiert.
**Entscheidung – Definition:** Als „Pflicht im engen Sinn“ gilt eine Position nur, wenn das Gesetz die Aufgabe (Ob) **und** deren
Umfang/Standard festlegt. Alles andere wird gelistet: freiwillige Leistungen, Pflichtaufgaben mit gestaltbarem Umfang,
Standards über dem gesetzlichen Minimum. Konkretisiert E-003; die Kategorien in `aufgabenart` bleiben bestehen,
gelistet werden `freiwillig`, `Pflicht_eigen_gestaltbar` sowie Standards oberhalb des Minimums in den übrigen Kategorien.
**Umsetzung (Konzeptvorschlag, Konzept-Thread):**
- Granularität bis Konto/Maßnahme (nicht nur Produkt), damit wirklich alle Positionen erfasst sind.
- Sortierung: Budget/Amt → Produktbereich/Produkt → Kontenart (Personal, Sachaufwand, Transfer/Zuschüsse, Investition);
  zusätzlich Art des Spielraums (freiwillig / Standard über Minimum / gestaltbarer Umfang) und Zuschussbedarf in EUR.
- Geografie: Zuordnung zu Gemeinde/Ort, wo der Plan Ort oder Empfänger nennt (Zuschussempfänger, Investitionsmaßnahmen,
  Schulstandorte, Kreisstraßen, ÖPNV); sonst „kreisweit“. **Schemaänderung:** neues Feld Gemeinde/Ort (Umsetzung T2).
- Einstufung bleibt begründete Annahme mit Rechtsgrundlage, getrennt von Fakten (Projektauftrag, Grundsatz 4).
**Reihenfolge (Christian):** HH 2027 hat Vorrang. Die Entwicklungen ab 2024 (HH 2025, HH 2026 und Nachträge) spielen eine
wichtige Rolle, weil dort getroffene Entscheidungen im HH 2027 aus Christians Sicht nicht angegangen werden.
**Vorschlag (noch nicht entschieden):** eigene Auswertung „Entscheidungsspur 2024–2027“: je Thema Beschluss (HH/Nachtrag), Wirkung
in Plan und Ist, Umgang im HH 2027 – mit Belegen; Bewertung als „Fehlentscheidung“ getrennt gekennzeichnet (Christian).
**Verworfen:** nur Positionen ohne jede Rechtspflicht (gestaltbare Standards fehlten); zusätzlich Ermessensaufgaben einzeln markieren.

## E-009 · 03.12.2026 · Lieferumfang zur Kreistagssitzung 09.12.2026 (Entscheidung Christian, Konzept-Thread K)
**Entscheidung:** Bis zur Kreistagssitzung am 09.12.2026 liegen vor:
1. **Briefing HH 2027 mit Belegen** – kurze Auswertungen zu Jugendhilfe, Stellenplan/Personal, freiwilligen Leistungen und
   Kreisumlage, jede Zahl mit `dokument_id` und Seite.
2. **Funktionierendes, durchsuchbares Modell des HH 2027** – geprüfte DB mit einer Oberfläche, in der Christian gezielt suchen
   und recherchieren kann (Volltext sowie Filter nach Budget/Amt, Produkt, Konto; Beleg je Zahl).
3. **Wesentliche Entwicklungen** der Stellen, der Budgets und der Ämter.
**Abschnitt 1 (bestätigt von Christian, 03.12.2026):** „Entwicklung“ nutzt zunächst die Vergleichsspalten im HH-Plan 2027 selbst
(Ergebnis 2025, Ansatz 2026, Ansatz 2027, Finanzplanung 2028–2030) bzw. den Stellenplan 2027 mit seinen Vorjahresangaben.
Das ist mit E-007 vereinbar, da keine Vorjahres-PDFs ausgewertet werden.
**Abschnitt 2 (Christian, 03.12.2026):** Ab dem Abend des 03.12.2026 sollen die PDFs der Vorjahre vorliegen. Danach werden die
Entwicklungen im Haushalt mit den Originalplänen der Vorjahre genauer abgebildet. Die Datenaufnahme beginnt erst, wenn Christian
die PDFs nach E-007 freigegeben hat.
**Verworfen:** Nur geprüfte DB bis 09.12. (zu wenig für die Sitzungsvorbereitung); volles Dashboard 1.0 bis 09.12. (Risiko für die
Datenprüfung); zusätzlicher Fragenkatalog an die Verwaltung (vorerst nicht gewählt).

## E-008 · 03.12.2026 · Quellenbeschaffung per Upload durch Christian (löst den Ratsinfo-Teil von E-001 ab)
**Entscheidung:** Quell-PDFs lädt Christian selbst über die GitHub-Website nach `raw/pdf/` hoch (max. 25 MB je Datei);
ein Thread prüft, benennt nach Schema, trägt `raw/pdf/MANIFEST.csv` und `04_QUELLEN.md` nach und liefert per PR.
Lückenliste: `docs/threads/T1_STATUS.md`.
**Begründung:** `ratsinfo.saalekreis.de` blockt Zugriffe aus der Cloud (TLS-Abbruch, vermutlich Sperre von
Rechenzentrums-IPs); der Drive-Connector lädt nur bis 10 MB; der Chat-Upload wandelt große PDFs in .txt um
(Spalten zusammengezogen, Seitenzahlen unsicher – nur Hilfsfassung, keine Primärquelle).
**Verworfen:** Download aus Ratsinfo in der Cloud (gesperrt); Chat-Upload als Primärquelle (Textfassung statt PDF).
**Ergänzung (Christian, 03.12.2026):** Fehlende Dateien liefert Christian über die Claude-App auf seinem PC nach, sobald der PC
online ist (voraussichtlich am Abend des 03.12.2026). Der PC ist nicht dauerhaft erreichbar.

## E-007 · 03.12.2026 · HH 2027 zuerst, Vorjahre ruhen (Vorgabe Christian)
**Entscheidung:** HH 2027 wird vollständig erfasst und modelliert. Für die Vorjahre wird nur das Modell vorbereitet
(Schema, Parser-Struktur, Planstände); **keine Datenaufnahme der Vorjahre**, bis Christian bestätigt, dass alle PDFs korrekt
vorliegen. Konkretisiert die Reihenfolge innerhalb von Stufe 1 (E-004), ändert das Gesamtziel nicht.
**Begründung:** HH 2027 liegt seit 03.12.2026 vollständig als PDF vor; für 2024–2026 fehlen noch Primär-PDFs. Zugleich ist 2027
der wichtigste Haushalt, weil er aktuell zu entscheiden ist: Die Arbeit dient der Vorbereitung der Kreistagssitzung am 09.12.2026.
**Planstand:** BV 062/2026 ist die **Beschlussvorlage** (Stand 03.12.2026 nicht beschlossen, Verabschiedung am 09.12.2026
erwartet). Daten werden als Planstand „Vorlage zur Beschlussfassung“ erfasst, nicht als „Beschluss“ (siehe P-07).
**Freigabe Vorjahre (Christian, 03.12.2026, 19:24 Uhr Berlin):** „Wir fangen mit der Einarbeitung der Vorjahre an. Da aktuell
nicht mehr viel Platz im 5h Limit ist, arbeite zunächst 2026 ein.“ → Datenaufnahme der Vorjahre **zunächst nur HH 2026**;
**2024 und 2025 noch nicht**. Vorgehen 2026 (Koordinator, auf Christians Frage Satzung oder Nachtrag): reguläre Haushaltssatzung
und Haushaltsplan 2026 (BV 871/2025) **vollständig** erfassen, 1. Nachtrag 2026 (BV 973/2026) als **Änderungsebene** (eigener Planstand).
**Freigabe 2024 und 2025 (Christian, 03.12.2026, 22:27 Uhr Berlin):** „Ja. Fahre damit fort.“ → Datenaufnahme auch für
**HH 2024 und HH 2025** freigegeben. Verbunden mit dem verbindlichen Auftrag: **alle** Textauswertungen (Haupt- und Unterpunkte)
prüfen, fehlende historische Daten selbstständig ergänzen und die Texte aktualisieren; Abarbeitung und Vollständigkeit durch einen
eigenen Überwachungs-Thread regelmäßig prüfen lassen.

## E-006 · 02.12.2026 · Rollenmodell Koordinator + ausführende Threads (löst die Rollenverteilung aus E-001 ab)
**Entscheidung:** Das Projekt läuft als Claude-Projekt mit einem **Koordinator (Master)** und ausführenden Threads
(Claude-Code-Sessions in der Cloud). Der Koordinator programmiert und recherchiert nicht, sondern vergibt Aufträge,
gibt Arbeit frei, überwacht die Abstimmung der Threads, darf PRs mergen und pushen und stimmt sich mit Christian ab.
Threads liefern über eigene Branches und Pull Requests.
**Begründung:** Der Frühstart lief in einem einzelnen claude.ai-Chat; die Aufteilung in Leitstand (claude.ai) und
Claude Code lokal (E-001, `UEBERGABE_CLAUDE_AI_PROJEKT.md`) ist durch das Projekt mit Threads überholt.

## E-005 · 02.12.2026 · Leitdokumente von Beginn an
**Entscheidung:** Projekt wird über Leitdokumente in `docs/` gesteuert (Auftrag, Phasenplan, Datenmodell, Entscheidungen,
Quellen, offene Punkte); `CLAUDE.md` verweist verbindlich darauf.
**Begründung:** Konsistenz über Sessions und Werkzeuge (claude.ai / Claude Code) hinweg; Ziele sollen im Verlauf nicht
umgedeutet werden.

## E-004 · 02.12.2026 · Stufenweiser Umfang: zuerst 2024–2027
**Entscheidung:** Stufe 1 bildet 2024–2027 vollständig ab; Ältere Jahre erst nach Abnahme von Stufe 1.
**Begründung:** Aktuelle Entwicklung ist die politisch relevante Basis; Parser zuerst an einem Format stabilisieren.
**Verworfen:** Sofort alle Jahre 2020–2027 (höheres Risiko durch Formatwechsel, späteres erstes Ergebnis).

## E-003 · 02.12.2026 · Eigene Einstufung Pflicht / freiwillig als separate Ebene
**Entscheidung:** Tabelle `aufgabenart` mit Kategorien `Pflicht_uebertragen`, `Pflicht_eigen_gebunden`,
`Pflicht_eigen_gestaltbar`, `freiwillig`, `ungeklaert` – je mit Rechtsgrundlage, Begründung, Quelle.
**Begründung:** Schwerpunkt des Auftraggebers; Haushaltsplan enthält diese Unterscheidung nicht. Einstufung ist eine
begründete Annahme und muss von Fakten getrennt und nachvollziehbar sein.

## E-002 · 02.12.2026 · Datenbank: SQLite
**Entscheidung:** Eine SQLite-Datei (`db/haushalt.sqlite`) mit FTS5-Volltextsuche.
**Begründung:** Eine portable Datei im Repo; Volltextsuche für Texte eingebaut; im Browser (sql.js) für Dashboards nutzbar;
kein Server nötig.
**Verworfen:** DuckDB (stark für Analytik, aber keine gleichwertige Volltextsuche, weniger verbreitet im Browser);
PostgreSQL (Serverbetrieb unnötig).

## E-001 · 02.12.2026 · Mischprojekt claude.ai + Claude Code, GitHub-Repo als Drehscheibe
> Teilweise abgelöst: Rollen durch E-006, Quellenbeschaffung durch E-008. Gilt weiter: GitHub-Repo als einzige gemeinsame Wahrheit.

**Entscheidung:** Privates GitHub-Repo `silberfisch24-cpu/saalekreis-haushalt`. Claude Code (lokal) beschafft PDFs aus dem
Ratsinformationssystem und baut die DB; claude.ai analysiert und visualisiert.
**Begründung:** Ratsinfo ist aus der Cloud-Umgebung nicht erreichbar (Proxy 403); Drive-Connector begrenzt auf 10 MB bzw.
Textauszug S. 1–80. GitHub ist von beiden Seiten erreichbar.
**Verworfen:** Nur claude.ai (Datenbasis unvollständig); nur Drive (Größenlimit); Browser-Automatisierung im Ratsinfo
(fragil, Massenabrufe unerwünscht).
