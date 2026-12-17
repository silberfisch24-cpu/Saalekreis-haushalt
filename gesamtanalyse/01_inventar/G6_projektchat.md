# G6 – Inventar Projektchat (Christian ↔ Koordinator)

**Quelle:** Projektchat (Top-Ebene), 02.12.2026 21:43 bis 17.12.2026 13:46, vollständig gelesen (15 Seiten à 50 Nachrichten).
**Zeiten:** UTC laut Chatprotokoll (Ortszeit = UTC + 1 h).
**Grenzen:** Nur die Top-Ebene ist erfasst. Was Christian direkt in Threads entschieden hat, ist nur sichtbar, soweit der Koordinator es im Chat wiedergab. Im Top-Chat gibt es eine Lücke vom 09.12. 16:13 bis 16.12. 14:29.
**Status der Zahlen:** Alle Zahlen sind **Chat-Aussagen** (Berichte der Threads an Christian). Sie sind hier nicht gegen die PDFs geprüft. Seitenangaben stehen dabei, wo der Chat sie nennt. Für die Gesamtanalyse gilt die Belegpflicht: Jede Zahl ist vor ihrer Verwendung im Repo bzw. im PDF nachzuweisen.
Abkürzungen: C = Christian, KO = Koordinator, KT = Kreistag, FA = Finanzausschuss, HKK = Haushaltskonsolidierungskonzept, JA = Jahresabschluss, JH = Jugendhilfe, HzE = Hilfen zur Erziehung, EGH = Eingliederungshilfe, EK = Eigenkapital, VE = Verpflichtungsermächtigungen, LVwA = Landesverwaltungsamt.

---

## 1. Chronik: Fragen, Vorgaben, Entscheidungen und Aufträge von Christian

### 02.12.2026 (Start, Quellen)
- 21:44 C will Vorschläge aus früheren Sitzungen. Der KO schlägt Arbeiten in RV_App und API_research vor, C lenkt um: Das Projekt gilt dem **neuen Repo Haushalt Saalekreis** (Link 21:51). Das Repo wird hinzugefügt.
- 21:55 **Rollenmodell:** Der KO ist Master. Er programmiert und recherchiert nicht, er kontrolliert und koordiniert. Er stimmt sich mit C ab und gibt auf dieser Grundlage selbstständig Arbeit frei, legt Threads an, vergibt Aufträge und überwacht die Abstimmung der Threads untereinander. Er darf PRs freigeben und pushen. Die Regel steht in den Projektanweisungen.
- 21:56 PC aus. Die wichtigen Quellen liegen im Google Drive und im Ratsinfo (21:58 Link vo0050 kvonr=5244).
- 22:07–22:35 C lädt Haushaltsunterlagen hoch (HH 2027 Teil I/II, BV 062/2026 Vorlage und Anl. 2, HH 2026 Teil I, BV 973/2026 Nachtrag 2026, Entwurf HH 2025, HH 2024 Kurzfassung, als Kontext HH 2020, Nachtrag 2020 und Entwurf 2021).
- 22:31 Frage: Welche Daten fehlen noch? → Lückenliste (siehe Abschnitt 4).
- 22:36–22:38 C ist frustriert, weil Dateien „umgewandelt“ werden. Befund: Der Chat-Upload macht aus großen PDFs `.pdf.txt`. In den Tabellen kleben die Zahlen zusammen, die Textfassungen reichen für die Zahlenanalyse nicht, es braucht die Original-PDFs.

### 03.12.2026
- 06:15 Auftrag: In raw/pdf prüfen, ob es vollständige, lesbare PDFs sind, und die Lücken nennen. Ergebnis: 15 PDFs ok, vier Wirtschaftspläne mit Bildseiten (OCR nötig).
- 06:26–06:32 Upload-Grenzen geklärt (GitHub-Web 25 MB/Datei). C legt die 2027er Dateien selbst in einen Branch (Upload_2027_1).
- 06:35 **Vorgabe Umfang:** Den aktuellen HH-Entwurf 2027 so vollständig wie möglich erfassen, strukturieren und modellieren. Die Vorjahre nur vorbereiten, **keine Datenaufnahme**, bis von allen relevanten Jahren korrekte, lesbare PDFs vorliegen (→ T2).
- 06:37 Auftrag: Führungsdokumente auf alte Stände aus dem Frühstart prüfen (→ T0, PR 3). C gab den Merge von PR 3 per Karte frei.
- 06:45 **Qualitätsregel:** Parser-Ergebnisse mindestens mit intensiven, unabhängigen Stichproben prüfen. „Die Datenbasis muss sitzen!“ (→ Prüf-Thread P, Summenprüfungen, Seitenbeleg je Wert)
- 06:53 **Konzept-Thread K:** K bespricht die Aufgabenstellung mit C und schlägt Lösungen vor. Die Entscheidungen dort trifft **C, nicht der KO**. Der KO darf weiterleiten und prüft regelmäßig, ob Entscheidungen offen sind. Alle anderen Threads steuert der KO.
- 06:55 Entscheidung in K: Bis zum KT 09.12. soll ein **„Briefing HH 2027 mit Belegen“** vorliegen.
- 07:52/07:53 Merge-Freigaben PR 9, PR 6 und 7 („Ja“). 08:10 „Ja. Merge“ für PR 8, 10 und 11. Per Karte PR 12 und 13.
- 08:46 **Layout:** Die Kurven sollen farblich zeigen, ob Wert und Trend gut oder schlecht für den Kreishaushalt sind.
- 08:56 **Neues Thema Leuna:** Zusammenspiel von Gewerbesteuer Leuna, Zahlungen an Land und Kreis, Rückwirkung auf den Kreishaushalt und Rückkopplung über den kommunalen Finanzausgleich (→ T7).
- 08:58/08:59 **Klarstellung Freigaben:** Der Master darf PRs freigeben. Einzige Ausnahme sind Fragen, Karten und PRs aus dem Konzept-Thread. Die Regel ist in den Führungsdokumenten festzuschreiben (PR 17).
- 09:28 **Auftrag freiwillige Leistungen:** Alle freiwilligen Leistungen und vergleichbaren Zuwendungen (Goethetheater, Linie 5, Museum Petersberg, Burg Querfurt, Objekte, die nicht direkt oder ausschließlich Pflichtaufgaben dienen) jeweils detailliert auswerten. **Generell:** ein KI-basierter Textbericht zu Entwicklung, Ausreißern und Kennzahlen, prägnant, von oben nach unten (→ T5, T8).
- 10:32 Hinweis: Beim Amt für Kultur und Sport fehlte der Text (Browser-Cache, außerdem war der Amtstext zu dünn).
- 10:36 **Auftrag/Regel:** Zu jedem Hauptbefund der Gesamtebene eine detaillierte Analyse, immer **KISS**, korrekt, aussagekräftig, verständlich und prägnant (→ T9).
- 10:49 Per Karte: T9 darf das Thread-Protokoll und docs/05 selbst ergänzen.
- 10:49–10:53 **Stilkritik:** Der Gesamttext ist echte Analyse, der Amtstext eher „Datentext“. Zahlenketten mit „-->“ sind unlesbar. Der Abgleich mit der Begründung der Verwaltung bekommt einen eigenen Abschnitt **„Faktencheck“**.
- 11:00 **Spezialthemen von C:** Stellenplan, Jugendhilfe, freiwillige Leistungen, Amt für Kultur und Sport, „gerechte Verteilung“ nicht pflichtgebundener Leistungen auf die Kommunen (über mehrere HH-Jahre).
- 11:01 Hinweis: Bei der Burg Querfurt und im Amt für Kultur werden Investitionen gern unter anderen „Benennungen“ und „Projekten“ versteckt, also genau hinsehen.
- 11:19/11:20 **Layout:** Aufgeklappte Zusatzinfos über die volle Breite, gut lesbar für Mandatsträger. „Durchgehend anwenden!“
- 12:27 Wunsch: Für jeden Punkt der JH Tabellen und Grafiken zu Fallzahlen und Kosten je Fall, später um die Vorjahre ergänzt.
- 12:29 **Vorgabe:** Freiwillige Leistungen und Zuschüsse an Kommunen über mehrere HH-Jahre darstellen, nicht nur ein Jahr betrachten.
- 12:30 Frage: Sind die Sondereffekte Linie 5 und Goethetheater erfasst?
- 12:35 Layout: Ein ausgewählter Bereich muss sichtbar markiert sein.
- 12:37 Auftrag: Die Strecke Halle–Bad Dürrenberg (Linie 5) recherchieren und anteilig zuweisen. Posten finden, die „versteckt“ einzelnen Kommunen zugutekommen.
- 14:43 Auftrag: **Gesamtreview** auf Richtigkeit, Konsistenz, Vollständigkeit und Umsetzung aller Vorgaben, selbstständig.
- 15:33 Auftrag: Die zwei Rücklagenwerte per Screenshot und im Textzusammenhang nochmals prüfen.
- 15:44/15:51 PC an. „Nutze den Claude-App-Browser, ich bin nicht am Computer“ (scheiterte, weil eine Bestätigung am PC nötig war).
- 15:59 Frage: Wie sähe eine Zusammenfassung zur Sitzungsvorbereitung aus? (Entwurf geliefert, Formatfrage PDF/Word im Top-Chat nie beantwortet)
- 16:22 Frage: Ist Leuna korrekt in der mittelfristigen Planung? 16:25 Auftrag: **Gegencheck mit allen Kommunen**. Per Karte: Download der Gemeindepläne auf den PC.
- 18:24 **Entscheidung:** Mit den Vorjahren beginnen, zuerst 2026 (5-h-Limit). Auf die Frage „Satzung und Nachtrag oder nur Nachtrag?“ wurde umgesetzt: Satzung voll, Nachtrag als Änderungsebene.
- 20:44 Frage: Eigene Vergleichstabelle 2026 oder Detailtabellen nach links verlängern? Empfehlung: nach links verlängern.
- 20:49 **Vorgabe:** Fokussiert bleiben. Zuerst klären, wo Zeitreihen für die relevanten Fragen am meisten bringen, vollständige Reihen erst später, dazu aussagekräftige Grafiken. **Neue Frage:** Stellenplan je Amt und Teilamt, Besetzung über die Zeit, Abbildung in der Kostenplanung (100 % durchfinanziert oder Mischkalkulation, Methodenwechsel über die Jahre?).
- 20:50 **Neue Frage:** „Erfüllungsquote“ bei allen HH-Stellen, vor allem bei Erhaltung und Investitionen, denn geplante Mittel müssen auch abfließen.
- 21:27 **Verbindliche Vorgabe Nachtschicht:** Die Reihenfolge der Zeitreihen ist bestätigt. **Alle** Textauswertungen prüfen, historische Daten selbstständig ergänzen, Texte aktualisieren. Selbstkontrolle über einen eigenen Überwachungs-Thread (→ Ü).
- 21:28 Falls sinnvoll auf weitere Vorjahre ausweiten (Stellenplan, JH, freiwillige und kommunengebundene Leistungen). 21:29 PC aus.
- 21:46 **Regel Normierung:** Wo möglich auf Fälle, Nutzer oder Besucher normieren und die Werte plausibilisieren (Beispiele Burg Querfurt, Museum Schloss Merseburg).

### 04.12.2026
- 05:25/05:27 Verweise auf .md-Dateien in GitHub sind unpraktisch. Die Inhalte sind gut, aber „mehr Info“ soll **in der App** angezeigt werden.
- 05:34 Auftrag: Die wichtigsten Fundstellen für **kritische Nachfragen** zusammenfassen (→ Kritische_Nachfragen_HH2027.pdf).
- 06:32 **Grundsatz:** Vor weiteren Daten erst Struktur und Aussagen verbessern. Die App hat zwei Darstellungen: (1) den HH wie in der Satzung als Nachschlagewerk und (2) Auswertungen zu gezielten Fragen. „Du baust noch nichts um!“
- 07:03 **Zielgruppe:** Die App geht an die **gesamte Fraktion**, die meisten sind nur oberflächlich eingearbeitet. Jedes (Spezial-)Thema braucht deshalb eine prägnante Einführung und Zusammenfassung. „Weiter nur Abstimmung. Bauen erst nach meiner expliziten Anweisung.“
- 07:11 **Muster:** Große Zahlenkolonnen sind für Spezialisten. Jeder Teilabschnitt wird prägnant erklärt, mit 1–2 Grafiken, die die Aussage auf den Punkt bringen. „Weniger ist mehr.“ 07:20 Freigabe zur Umsetzung (→ T11).
- 08:13 Die Umgruppierung ist ok. Eine 3. Auswahlliste mit den Ämtern (Kurzbezeichnung) und eine Prüfung aller Hauptpunkte gegen die Vorgaben, ohne Bau.
- 08:21 **Entscheidungen:** „Weitere Details“ statt „für Spezialisten“. Die Kurznamen passen. Ein Reiter Querbudgets, jedes einzeln einklappbar. Aufteilung 2026/27: die Pläne ins Nachschlagewerk, Plan gegen Ist in die Haushaltslage.
- 08:24 Farbkonzept (gut/neutral/schlecht) als Vorschlag. **Konsistenz im Ganzen kontrollieren**, nicht alles neu machen, die Anweisungen konsequent anwenden. 08:26 Die Grafiktypen dürfen je Amt und Auswertung angepasst sein.
- 09:44 (nicht umsetzen) Die Kopfzeile ist zu hoch, gewünscht ist ein 2–3-stufiges Reiterkonzept. **3 Farben:** Ist 2025, Plan 2027, sonstige Jahre. 09:45 Prüfen, wo eine Stufe 3 noch sinnvoll ist. 09:57 Kurznamen ja, „visuell nutzbar“ halten, Umsetzung frei.
- 10:26 **Korrekturen:** einheitliche Schriftarten, Beschriftung links absetzen, die 3. Ebene nicht nur oben anzeigen, **Vorzeichen in allen Auswertungen und Grafiken prüfen** (Beispiel Einnahmen −14,4).
- 10:26 Frage: Wie stellen wir das Tool am besten zur Verfügung? (Empfehlung: Teilen-Link, Alternative Offline-HTML. Eine Entscheidung ist im Chat nicht sichtbar.)
- 10:27 **„Hilfe & Info“** als 3. Hauptbereich, prägnant.
- 10:30–10:35 (nachdenken) In der Seitenansicht soll statt des geparsten Texts das **PDF-Seitenbild** erscheinen, nur dort. Prüfen, wie viele Bilder in und außerhalb der App lägen. Vor/zurück-Blättern wäre seltsam.
- 10:45–11:05 **Regeln Sortierung und Balken:** siehe Abschnitt 3.
- 10:54 Frage: Wird die Gegenfinanzierung (Bund, Land, Förderung) in den Auswertungen eigens behandelt? 11:08 **Entscheidung:** Den Baustein „Wer zahlt mit?“ auf Basis HH 2027 einbauen, „weitere Rückfragen machen wir nicht“.
- 11:17 Bei den Querbudgets fehlen Zusammenfassung und 1–2 Grafiken.
- 11:19/11:20 **Auftrag Schulden:** Tilgung mit Entwicklung, Zinsen mit Entwicklung und Summe 2027–30, ein eigener Bereich für VE aus alten HH und aus HH 2027, mit guten Grafiken und prägnanter Zusammenfassung.
- 11:26/11:30 Den Stellenplan als eigenen Reiter im Hauptreiter HH 2027 ergänzen.
- 11:33 Auftrag: **Jede** Teilauswertung bekommt eine 2-Satz-Aussage, wo es hilft, eine Grafik.
- 12:17 Eine externe Recherche (Nachbarkreise, HzE, ORBIT, StaLA) prüfen und für die JH verwerten, nicht bauen. 12:23 PC an: in den Ratsinfosystemen nach HH 2026/27 suchen, in Halle gezielt nach dem „Orbis/ORBIT“-Gutachten.
- 13:10 **Entscheidung:** Nur die JH wird erweitert, um den Vergleich mit den Nachbarkreisen (Basiszahlen, Fallzahlen falls möglich, Steigerung in % zum Vorjahr, pro Kopf, Zusammenfassung und Grafiken).
- 13:23 Auftrag: Auswertung **Konnexitätsprinzip** nach Land und Bund, direkte Transfers gegen „versteckte“ Kosten (Personal, Gebäude, IT), nach der Rechtsrecherche, mit Hinweis bei abweichender Benennung im HH.
- 14:03/14:09 (nachdenken) Einsparpotential, wenn die fallbasierten Kosten auf das Ist 2025 fixiert werden? Präzisiert: Es geht darum, die **Planungsreserven** zu ermitteln.
- 14:15 Frage: Gibt es Kennzahlen und Kosten je Nutzer für jedes freiwillige Objekt? Was ist mit Mischnutzungsobjekten?
- 14:16 Auftrag: eigener Abschnitt **Musikschulen** (Recherche, Hintergrund, Zuordnung zu Kommunen, Rechtslage der Lehrkräfte). 14:33 Rückfrage zur „Vorlage“ (BV 845/2025).
- 14:17/14:19 Eine Gesamtübersicht aller Objekte reicht **ab 2023**. 14:31 Die Gesamtauswertung Kosten je Nutzer fehlt.
- 14:46 Fragen zur Burg: Sind das reale Besucherzahlen? Ist die Auslagerung der Erhaltungskosten berücksichtigt? Gewünscht ist ein eigener Bereich mit Besucherkurve und Kosten je Besucher je Objekt untereinander.
- 14:49 Auftrag: Eintrittspreise und Veranstaltungseinnahmen recherchieren und die Besucherzahl gegenrechnen, auch für die anderen Kulturobjekte.
- 14:53/14:58 Das Burg-Problem wird zum „Main Finding“, **bleibt aber unter „Auswertungen“**. Diskrepanz und Umschichtung der Erhaltungskosten kommen mit Text und Grafik in die Gesamtauswertung und ins Burg-Detail. C geht davon aus, dass die Burg-Investitionen sauber erfasst sind (das wird geprüft).
- 23:04 Suchtreffer sind nicht als Links nutzbar (behoben).

### 05.12.2026
- 00:13 Frage: Warum unterscheiden sich die Sollstellen beim Wohngeld? (Beamte und Beschäftigte getrennt, behoben)
- 07:40 (nachdenken) Die App-Grundentwicklung ist fertig. (1) Fehlen Dokumente? (2) Die Auswertungen neu gliedern, mit Kategorien und 3 Ebenen (≤ 3 Sätze + 1–2 Grafiken / fokussierte Details / Rohdaten nur wo sinnvoll). (3) Ist eine Abschlussprüfung nötig?
- 07:51 **Antworten:** Die Genehmigungsverfügung HH 2026 wird angehängt. Ein **HKK gibt es nicht.** Den JA 2025 im Ratsinfo suchen. Leuna-Unterlagen und den RPA-Prüfbericht hat C nicht, also im Ratsinfo (FA) suchen. **Annahme Mischnutzung: 80 % Schule / 20 % kommunale Vereine.** „Erst Datengrundlage.“
- 08:51 Frage: Liegt der JA 2025 wirklich nicht vor?
- 09:29 Freigabe: Schritte 1–4 (HKK-Befund, Gliederung, Umbau, Abschlussprüfung) schrittweise.
- 11:52/11:53 Die langfristigen JH-Grafiken (Fallzahl, Kosten je Fall) sollen „weit nach oben“.

### 06.12.2026
- 07:29 **Auftrag:** Ein neuer Thread für die Antwort an die Kreisverwaltung. Getrennt werden (1) Rückfragen, dringend kurzfristig und mittelfristig, und (2) ein persönlicher Antrag auf **Verschiebung des Satzungsbeschlusses** in den nächsten KT oder einen Sonder-KT. Keine Atlas-Änderungen, erst Fragen und Antworten, Dokumente später. „Große Texte liest niemand“, also fokussiert argumentieren.
- 07:42 Frage: Wo sind die Vergleiche und Zuordnungen zu den Kommunen? 08:50 Gewünscht ist eine Zusammenfassung an **einer** Stelle, ohne Dopplungen, dazu Inhaltsverzeichnisse zum Finden. 08:51 Screenshot-Vorschau im iPad-12,9-Format.
- 09:11 Detailfragen: Linie 5, Museum Petersberg (2027 ff.), Goethetheater. 09:12 Sind diese sauber nach Kommune erfasst?
- 09:18 **Korrektur und Zuordnung:** Das Theater fehlt, Petersberg 2028 fehlt. Klinikum → Merseburg. Radverkehr → kreisweit (Umsetzung evtl. kommunal verschieden). Haltestellen → kreisweit.
- 09:21 Frage: Beruhen die Korrekturen auf Planzahlen? 09:22 Frage: Wie stellen wir sicher, dass alle „Sonderkonten“ erfasst sind? → Abstimmung gegen die Summe, „Go“.
- 09:29 Ja zu einer eigenen Zeile „Verteilung nicht im Plan“ und Frage, ob ein Filter für freiwillige Leistungen eingebaut ist.
- 12:55/12:58 Die Burg (1,7 Mio. € laufend) fehlt in der Kommunenübersicht. **Vorgabe:** Alle standortbezogenen Posten aufnehmen. Kreisstraße und Sekundarschule unterscheiden, Auswahl ermöglichen, Summen mit wählbarem Start- und Endjahr.

### 09.12.2026 (Tag der KT-Sitzung)
- 05:15 C lädt die **Antwort der Verwaltung zu den Teil-A-Fragen** hoch.
- 05:20 Auftrag: Die JH-Aussagen der Verwaltung im Detail auf Belastbarkeit gegen HH und JA prüfen.
- 05:42 Die Angaben der KV zu offenen Investmitteln gelten als korrekt. Frage: Warum konnten wir die Rückrechnung nicht selbst machen?
- 11:23/11:24 Frage zur Bilanzentwicklung, Ziel: langfristige Entwicklung von Bilanz und EK und **ab wann eine Überschuldung** eintritt (laut Entwurf). 11:32 Neuer Punkt **1.5** unter Auswertungen/Haushaltslage, mit Grafik.
- 11:47 Auftrag: **Redebeitrag prüfen** (HH 2027.docx). 11:54 Rückfrage zur 15-%-Angabe.
- 15:32/15:33 Frage: Gibt es Fallzahlen und Kosten je Fall für alle JH-Hilfen, als Grafiken in der App? 15:34 „Sehr gut“, in der Zusammenfassung sind aber teils Produkte zusammengefasst.
- 16:12 Frage: Wo stehen die 3.000 € für Sonderausstellungen der Burg Querfurt?

### 16.12.2026
- 14:29 Auftrag: Prüfen, welche Vorjahresdokumente vorliegen und wie sie aufbereitet und eingearbeitet sind.
- 14:30 Auftrag: Die **QA-Threads prüfen**, Analyse zur effektiven Steuerung der Code- und Datenqualität, Ziel sind gute und effiziente Systeme. Später per Karte entschieden: **QA Stufe 1 + 2** und „PR öffnen“ (17.12.).
- 14:35 Auftrag: Ein **Aufräumlauf alle 2 Tage nachts** (Dateien, Threads, Führungsdokumente, Bearbeitungslisten, Branches). Nicht mehr Benötigtes archivieren, Threads abschließen. **Führungsdokumente höchstens 3 KB**, sonst aufteilen und verweisen. Weitere Vorschläge erbeten.
- 14:36/14:39 Fragen: Liegt 2024 vollständig vor? Gibt es die Plandaten 2024 aus dem HH 2025? Welche JA mit welcher Datentiefe?
- 14:44 **Entscheidung:** Branches **nicht löschen**, nur regelmäßig prüfen, dass keine ungemergten liegen bleiben. Die JA-Informationen nachziehen: ja.
- 21:58 Fortfahren: HH 2020–2023 auf Gesamt- und Budgetebene parsen, mit mehreren Threads, fertig in etwa 1 h (Token-Reset). (Das geht über E-007 hinaus und ist damit freigegeben.)
- 22:00/22:04 Ziel: Alle Verwaltungstexte systematisch je Budget und Amt chronologisch in eine Sammeldatei, um langfristige Ausgabenlinien und Argumentationen auszuwerten. Je Jahr ein eigener Thread mit gleicher Systematik.
- 22:14 **Regel:** Metainformationen in Tabellen, Abbildungen und Grafiken des Textteils sorgfältig erfassen.
- 22:23 **Regel:** Qualitätskontrolle beachten, weil große Datenmengen aus PDFs ohne Textschicht kommen.

### 17.12.2026
- 05:20 **Auftrag:** Annahme, dass ein HKK für den HH 2028 nötig ist. Aus Textteilen und echten Zahlen ermitteln: generelle Linien, Abweichungen der Aussagen von den Zahlen, welche Prognosen stimmen und welche nicht, Muster über die Jahre (→ T15).
- 10:38 Webrecherche zu **erfolgreichen Konsolidierungskonzepten** (Kreise und kreisfreie Städte mit 100–400 Tsd. EW): Wer, wann, wie, welche Strategien? (→ T16) 10:39 Dasselbe für Konzepte gegen den **Anstieg der JH-Kosten** (→ T17).
- 11:02 Recherche zu **Landesrechnungshöfen und Ministerien**: Welche Hebel werden regelmäßig genannt, welche Positiv- und Negativbeispiele? Daraus eine **Good-Governance-Praxis** für drei Aufgaben ableiten: Haushaltssicherung („noch haben wir keine Verschuldung!“), Personalkostensteigerung bremsen, JH-Kostensteigerung bremsen (→ T18).
- 11:06/11:12 **Szenario-Modell** (mathematisch-modellierend): Basis ist die Planung HH 2027 und eine korrigierte Planung (Trends Kosten, JH und Personal, Leuna-Effekt 2026–28). Szenarien, auch kombiniert: freiwillige Leistungen, Gebühren und Einnahmen außerhalb der Kreisumlage, Anpassung der Kreisumlage, Regenschirm (−x % auf alles nicht gesetzlich Fixierte), Konzentration auf die TH mit Kreiszuschuss, auf die höchsten Zuschüsse oder auf die stärksten Steigerungen, Personal (Steigerung bremsen, konstant halten, Stand 2022, keine Nachbesetzung), Wirkung von HH-Sperren. Erst Konzept und Fragen (→ T19).
- 11:29 **Antworten zum Szenario-Modell:** Planungshorizont 5 Jahre. Ziel: die Kostensteigerung so dämpfen, dass bei realistischer Einnahmenplanung wieder ein Ausgleich möglich ist. Die Rücklagen gelten 2027 als verbraucht. Der Kern liegt in 2028/29 (2027 ist nur „Reaktion“). Trend 2020–2025. Einnahmen: bekannte Effekte 2027–29, sonst a) Steigerung wie bisher, b) dauerhaft 20 Mio. € weniger Steuer Leuna, c) b) plus 5 % weniger von den übrigen Kommunen. „Echte Pflicht“ ist nur, was 1:1 in € festgeschrieben ist oder durchgereicht wird, für alles andere gilt **Aufgabenkritik**. „Bezuschussung“ heißt: wo der Kreis aus eigenem Budget zahlt (Aufwand > Ertrag). Fluktuation 3–5 % in 3 Varianten.
- 11:31 Die Good-Governance-Leitlinie fließt in die Szenarien ein.
- 12:24 **Zielhorizont 5 Haushalte, 2028–2032.** 2027 kommen nur akute Maßnahmen in Frage (HH-Sperre, Gebührenanpassung ab Ende 2027).
- 13:08 Die Rechercheergebnisse sollen im Chat zusammengefasst werden.
- 13:44 **An den KO:** Mit T19 abstimmen. C hat eine neue „Gesamtaufgabe“ für das Projekt definiert (KONZEPT_Gesamtanalyse_v1.md), der KO organisiert und koordiniert sie (→ Steuerungs-Thread Gesamtanalyse, Freigabekarte offen).

---

## 2. Themen und Befunde zum Haushalt (Chat-Aussagen, thematisch)

### 2.1 Gesamtlage, Defizit, Rücklage, Liquidität, Eigenkapital
- Defizit 2027: **35,0 Mio. €**, ordentliche Rücklage **19,7 Mio. €** (03.12.). Der Ausgleich ist ab 2028 nicht mehr möglich. Ein HKK fehlt in der Vorlage.
- Rücklagen-Widerspruch: S. 92 nennt 19.666,1 TEUR, S. 769 nennt 24.600,0 TEUR (beide ab 36.485,6 TEUR Bilanzwert 2025, Differenz 4,9 Mio. € unerklärt). Am **09.12.** bestätigte die Verwaltung die 19,7 Mio. € und räumte den Fehler auf S. 769 ein.
- Liquidität: Bestand von 109 auf **−85 Mio. €** bis 2030, zu 92 % aus der laufenden Verwaltung. Ab 2028 sind Kassenkredite nötig, für deren Zinsen nichts eingeplant ist.
- Planansätze: 2025 lag das Ergebnis 17,2 Mio. € über dem Plan. 26 Produkte sind zusammen **41,7 Mio. €** über dem Ist 2025 angesetzt. 2023–2025 lag das Ergebnis jedes Jahr 7,6–17,2 Mio. € besser als geplant, 2019–2025 im Mittel 10,9 Mio. €, das Polster schrumpft (17.12.).
- Ergebnis 2026: durch den Nachtrag von −35,5 auf −38,1 Mio. €. Unklare Nachtragszeile „Reduzierung Personalbudget“ (S. 21: vorher/nachher 0, Änderung −1,0 Mio. €). Die Verwaltung erwartet 2026 eine Verbesserung um rund 10 Mio. € (09.12.).
- Lücke 2027 nach der Antwort der Verwaltung: Rücklage + Verbesserung 2026 ≈ 29,7 Mio. € gegen 35,0 Mio. € Defizit, also **≈ 5,3 Mio. € ungedeckt**.
- Konsolidierungspflicht: Die KVG-Änderung vom 17.12.2025 verlangt den Ausgleich im Finanzhaushalt erst ab 2028. Das LVwA (Genehmigung HH 2026) hält ein HKK schon für Pflicht und erwartet es spätestens mit dem Beschluss HH 2027. Die Verwaltung schreibt, 2027 sei „kein Haushaltsausgleich“ darstellbar und die Grenze für Liquiditätskredite werde voraussichtlich 2030 überschritten. Ein HKK will sie erst mit dem HH 2028 vorlegen. Bis 2030 fehlen 133,2 Mio. €.
- Eigenkapital (Punkt 1.5, 09.12.): 2021 130,1, 2023 134,3, 2025 168,5 Mio. €, laut Entwurf **2029 noch 4,5 Mio. €, 2030 −43,5 Mio. €** (geprüfter Atlas-Wert; in der Vorab-Rechnung −37,8). Das wäre eine Überschuldung nach § 98 Abs. 5 KVG LSA, bei zusätzlichen Fehlbeträgen schon 2029. Geplante Fehlbeträge 206,3 Mio. € (S. 120). Der Entwurf sagt nur, das EK werde sich „verringern“ (S. 94). Eckwerte JA 2025 laut Plan: EK 168,5, Rücklagen 36,5, davon 19,6 Mio. € aus Überschüssen (Teil I S. 22).
- Faktencheck gesamt: Von 47 Aussagen der Verwaltung sind 19 voll und 17 teilweise bestätigt, 5 nicht belegt, 4 widersprechen den Zahlen (05.12.).
- Im Plan wurden drei Druckfehler gefunden (03.12.).

### 2.2 Schulden, Investitionen, Mittelabfluss, Sondervermögen
- Kreditschulden steigen von **42,1 auf 69,3 Mio. €**, die Sonderrücklage sinkt von 24,6 auf 2,2 Mio. €. Neue Kredite 46,0 Mio. € gegen 15,5 Mio. € Tilgung.
- Zinsen 2027–2030 zusammen **7,1 Mio. €** (0,85 → 2,3 Mio. € pro Jahr), ohne Zinsen für Kassenkredite.
- VE **34,1 Mio. €**, davon 25,7 Mio. € 2028 fällig. Die Schule Leuna bekam seit 2025 viermal neue VE (Hinweis auf Verschiebungen).
- Mittelabfluss Investitionen: 2019–2024 im Mittel **44 %**, 2025 nur **14 %** (11,8 von 83,8 Mio. €), 51,3 Mio. € nach 2026 übertragen. **20,8 Mio. €** aus 2025 sind weder ausgezahlt noch übertragen (am 09.12. von der KV beantwortet). Plan 2027 Investitionen 33,4 Mio. € gegen einen Schnitt von 17,1 Mio. € pro Jahr ausgezahlt. Laufende Mittel fließen zu 95–100 % ab, die Bauunterhaltung 2025 zu ≈ 91 %. Die eigenen Investitionen fallen bis 2030 auf 7,4 Mio. €.
- Rückrechnung je Maßnahme ist nicht möglich: Die Übertragungsliste gehört zum JA. Im HH 2027 sind nur 1,1 der 11,8 Mio. € Ist 2025 einzelnen Maßnahmen zugeordnet. Das Sondervermögen (11,1 Mio. €) erscheint als neue Maßnahmen. Breitband −7,5 Mio. € ohne Erläuterung.
- Sondervermögen: Die Umfinanzierung ist rechtlich zulässig, sie entlastet die Kredite (Nachtrag 2026: −9,6 Mio. € Kreditaufnahme), nicht aber das Defizit. Bei Leuna und Wettin trägt der Bund 1.450 TEUR für schon eingeplante Vorhaben. Die These, Sozialausgaben gingen zu Lasten der Investitionen, ist nur mittelbar belegt.
- Luppe-Brücke (Tragarth): 1,26 Mio. € nicht übertragen, also 2025 offenbar nicht begonnen (relevant für den Stichtag des Sondervermögens 01.01.2025).
- Im JA 2023 passt im TH 9 die gedruckte Summe nicht zu den Einzelzeilen (1,69 gegen 8,52 Mio. €). Die übertragenen Ermächtigungen 2024 sind unlesbar.

### 2.3 Kreisumlage, Leuna, Finanzausgleich (T7)
- Wirkungsmodell: Mehr Gewerbesteuer in Leuna kommt erst nach 2 Jahren beim Kreis an. Netto bleibt wenig, weil geringere Schlüsselzuweisungen und Leunas Finanzausgleichsumlage es aufzehren. Leuna ist für den Kreis vor allem ein **Schwankungsrisiko**.
- Gewerbesteuer Leuna 71,6 Mio. € (2024) → 16,6 Mio. € (2026), beim Kreis wirksam ab 2028. Der Hebesatz liegt laut Satzung bei **350** (nicht 470). Ein FAG 2027 gibt es noch nicht.
- Mittelfristplanung: Der Kreis senkt die Kreisumlage 2028 nur um 7,65 Mio. €. Leuna plant selbst −25,8 Mio. € (5,2 statt 31 Mio. €). Die KV bezifferte den Leuna-Effekt am 09.12. mit **−18 Mio. €**, eingeplant sind 7,7 Mio. €, es fehlen also bis zu ≈ 10 Mio. € Deckung. Der Plan beruft sich auf S. 93 auf Leunas Finanzplanung.
- Gegencheck aller 20 Gemeinden (PR 90): 8 Gemeinden mit 71 % der Umlage haben öffentliche Pläne. 2027 passt die Planung (z. B. Merseburg 20,28 gegen 20,06 Mio. €, Landsberg +2,3 Mio. €). 2028 planen diese acht 28,4 Mio. € weniger. Für den Kreisansatz von 116 Mio. € müssten die übrigen 12 Gemeinden **≈ 50 % mehr** zahlen.
- Mindestausstattung § 99 Abs. 3 KVG LSA: Keine Gemeinde liegt unter der Grenze von 3 ausgeglichenen Jahren. Farnstädt und Teutschenthal liegen genau auf der Grenze, Leuna hat 4 von 9. 17 von 20 Gemeinden planen 2027 negativ. Neue Pflicht zur gleichrangigen Abwägung des Gemeindebedarfs bei der Kreisumlage.

### 2.4 Jugendhilfe (T3)
- Zuschussbedarf +4,1 Mio. €. Der Anstieg kommt überwiegend aus **mehr Fällen** (3,2 von 4,0 Mio. €), anders als der Vorbericht sagt (03.12.). Spätere Langfristsicht (17.12.): Über die Jahre stiegen vor allem die **Kosten je Fall**, nicht die Fallzahlen.
- UMA: Die Verwaltung schreibt von sinkenden Fallzahlen, plant aber 66 statt 55. Die Inobhutnahme UMA ist eine eigene Pflichtaufgabe, der Plan führt sie als übertragene (S. 649).
- Heimerziehung § 34: 268 Fälle konstant, Kosten je Fall 78.297 € (Ist 2025) → 91.418 € (Plan 2027) → 120.112 € (2030), **+53 %**. HzE 2027: 766 Fälle, 3.897 € je Fall und Monat. Stationäre HzE 4.755 € (2021) → 6.525 € je Fall und Monat (2025), ≈ +10 % pro Jahr.
- Die HzE liegen 22 % über der Finanzplanung des Vorjahres. Die zehn Fallhilfearten lagen 2025 **15 % über dem Ansatz**, über dem Plan in 3 von 5 Jahren.
- Bewertung der KV-Antwort (09.12.): Der Vorwurf „pauschaler Gesamttrend“ trifft nicht zu. „Ist 2025 durch Nachzahlungen aufgebläht“ ist nicht belastbar. Der Rechenweg 2027 ist nicht nachvollziehbar (stationäre EGH 8.473 statt 10.273 €). Die „Normalisierung“ ab 2028 ist widersprüchlich (stationär +9,5 % pro Jahr, ambulant +0,4 %, S. 645). Eine Maßnahme zur Fallsteuerung steht nicht im Plan.
- Nachbarkreise (JH je EW, Ansatz 2027): Saalekreis 249 €, ABI 252 €, BLK 235 €, MSH 428 €. Der Saalekreis-Ansatz steigt um +25 %, fast doppelt so schnell wie in ABI. Kosten je Fall sind nicht vergleichbar. Nicht auffindbar waren: ORBIT-Gutachten, MSH-Gutachterauflage, StaLA-PM 287/2026.
- Unterhaltsvorschuss: Der Kreis setzt seine Last 684 TEUR unter der gesetzlichen Teilung 30:70 an, ohne Erklärung.
- Lücken im Atlas: § 19 (16 Fälle, 1,2 Mio. €, S. 641) fehlt. UMA, UVG und die Kita-Elternbeitragserstattung gibt es erst ab 2023/24.
- Recherche (T17): Keine vergleichbare Kommune hat die Kosten gesenkt, nur den Anstieg gedämpft. Vorbild ist der LK Stendal (Controlling, Berichtspflicht). Für den Saalekreis passen der Pflegekinderdienst und die Nachverhandlung von Heimentgelten.

### 2.5 Personal und Stellenplan (T4)
- Stellen 2027: 1.015,6 (wie 2026). Verschiebung vom Medienzentrum (−11,9) zur IT (+12,9). Medienzentrum 6 Stellen bei Personalkosten für etwa eine. Nicht erläuterte Bündelung der Versorgungskasse beim Personalamt. 35 Höherbewertungen.
- 2021–2027 +115,5 Stellen auf 1.021,6 (statt des angekündigten Abbaus). Besetzung 30.06.2026: 90,1 %, am schwächsten Wirtschaftsförderung (64 %) und Personalamt (70 %).
- Finanzierung: 2023 voll finanziert, 2024 Abschlag für 47 freie Stellen (Methodenwechsel). Ausdrückliche Abschläge nur im Nachtrag 2026 (−1,0 Mio. €) und 2027 (−0,5 Mio. €). Im Personalansatz steckt ein nicht ausgewiesener Abschlag. Das Personalbudget wurde 2020–2025 nie ausgeschöpft (max. 2023: 2,6 Mio. €).
- Mittelfristplanung: geplant ≈ 2 % (2,1 %) Wachstum pro Jahr, real 5,9 %.
- 37 von 40 befristeten Stellen ohne ausgewiesene Außenfinanzierung. Deckungsquote „Wer zahlt mit?“ 2027: 52 %.

### 2.6 Freiwillige Leistungen, Kultur, Burg Querfurt, Musikschulen (T5)
- Einstufung: 15 freiwillige Produkte mit **10,13 Mio. €** (2027), gestaltbar 119,3 Mio. €. Patientenfürsprecher, Psychiatriekoordination und gemeindepsychiatrischer Verbund sind gesetzliche Pflicht, werden aber als freiwillig geführt (Kosten trägt das Land). Arbeitsgelegenheiten: Pflicht im Ob.
- Entwicklung: 15 Produkte 7,4 Mio. € (Ist 2023) → 10,1 (2027) → 11,6 Mio. € (2030), **+56 %**. 30 Objekte 11,8 → 18,2 Mio. €.
- Kultur und Sport: Zuschussbedarf +234 TEUR auf 6,9 Mio. € (2027), bis 2030 +24 % auf 8,5 Mio. €. 273 TEUR Bauunterhalt sind ab 2027 ins Immobilienmanagement verlagert, tatsächlich also ≈ +507 TEUR. Immobilienmanagement 668 → 1.083 TEUR.
- Burg Querfurt: größter Posten, 1,72 Mio. € Zuschussbedarf, 1,55 Mio. € laufender Betrieb. Investitionen 2027 3,9 Mio. € (Eigenanteil 651 TEUR). 2030 +1,2 Mio. € Fürstenhaus, geplant als Unterhalt statt als Investition. Zuwegung/Parkplatz 401 TEUR auf „eventuell 2031“ verschoben. Besucher 24.515 / 44.699 / 47.830 (2023–25), nur **27–54 % zahlend** (Eintritt deckt 13.000–19.500). Von 288 TEUR Zuschusssenkung 2027 sind 199 TEUR nur verlagerter Gebäudeunterhalt. Kosten je Besucher bereinigt 51,40 → 34,46 €. 3.000 € für Sonderausstellungen sind nicht ausgewiesen, möglicherweise Konto 523110 (S. 503).
- Museum Schloss Merseburg 61,37 → 84,64 € je Besucher (plausibel). Kreisbauernmuseum: Einnahmen zu hoch für die gemeldeten Besucher. VHS 50 → 102 € je Teilnehmer. 23 von 30 Objekten ohne Nutzerzahl.
- Musikschulen: netto 2,7 Mio. € (2027), +1/3 gegenüber 2021, +30 % durch Übernahme von Honorarkräften. Herrenberg-Urteil umgesetzt (52 Festanstellungen seit 2024). Die Landesrichtlinien laufen im Mai 2027 aus. 15,5 Stellen dann 45 Monate befristet, Klagerisiko. Schüler 2.098 (HH 2025) gegen 1.874 + 499 (BV 845/2025). 1.491 bzw. 1.864 € je Schüler.
- Weitere: Goethe-Theater 410 TEUR pro Jahr (Bad Lauchstädt, S. 58, 520), Museum Petersberg 184 TEUR pro Jahr. „Dicker Heinrich“ ohne Fördergeld trotz 22 % Eigenanteil. Linie 5: 2025 318 T€ unerklärt. Klinikum 2,5 statt 2,0 Mio. €. 12,6 Mio. € Zuschüsse an verbundene Unternehmen bei KdU ohne Zweckangabe.

### 2.7 Verteilung auf die Gemeinden
- Standort Querfurt: freiwillige Leistungen 2,9 Mio. € = 294 € je EW (Schnitt 31 €). 2025–2030 zusammen 23,5 Mio. € = 397 € je EW und Jahr (Schnitt 51 €). In 15 von 20 Gemeinden gibt es keine freiwillige Kreiseinrichtung (ein Standort sagt nichts über die Nutzung).
- Linie 5: Kreisanteil 1,63 Mio. € (2023) → 2,89 Mio. € (2027), +78 %, an die HAVAG gesamt 3,4 Mio. € (S. 70 f.). Nach 30 Haltestellen verteilt: Merseburg 1,3 Mio., Leuna 771 TEUR, Bad Dürrenberg 482 TEUR, Schkopau 385 TEUR (Schätzung).
- Kreisstraßenbau zahlt für Regenwasserkanäle der Gemeinden (2027 692 TEUR Farnstädt/Alberstedt, 2026 700 TEUR Mücheln).
- Gesamt 2025–2030: absolut Merseburg 49 Mio., Leuna und Landsberg je ≈ 25 Mio. €, je EW Mücheln und Leuna vorn.
- Abgleich der Transferkonten (199 Konten, auf den Euro): 2027 202 Mio. €, davon nur 0,6 Mio. € mit Beleg einer Gemeinde zugeordnet, 135 Mio. € kreisweit, **66 Mio. € ohne Empfänger** (Kita 39,3 an Gemeinden + 17,9 an freie Träger, Linie 5 6,2).
- Entscheidungen von C: Klinikum → Merseburg, Radverkehr und Haltestellen → kreisweit, Mischnutzung 80 % Schule / 20 % Vereine.

### 2.8 Konnexität, Planungsreserven, Gebühren
- Konnexität (A6): Bund/Land-Aufgaben kosten 2027 ≈ 330 Mio. €, davon trägt der Kreis 168,1 Mio. €, darin geschätzt 28,7 Mio. € versteckte Kosten (Personal, Gebäude, IT). Lücke bei der Landespauschale 0,9–4,9 Mio. €. Asyl: 1,36 Mio. € mehr Landeserstattung angesetzt, als die Pauschale hergibt (S. 64).
- Planungsreserven 2027: belastbar ≈ 10 Mio. € dauerhaft + 6,8 Mio. € einmalig (Schulunterhaltung), vor allem IT 4,4, Schülerbeförderung 3,1, Immobilien 1,0 Mio. €. Bei den Fallkosten Jugend und Soziales gibt es netto keine Reserve. Eine Fixierung auf das Ist 2025 brächte max. 18,3 Mio. €, vertretbar 3,5–6,7 Mio. €. Ein niedrigerer Plan ist keine echte Einsparung.
- Gebühren: voll wirksam 1,6 Mio. € pro Jahr, die Abfallwirtschaft schließt mit 0 ab.

### 2.9 Langfristlinien, Recherchen, Szenarien (17.12.)
- Langfristlinien (T15): Die Mittelfristplanung ist systematisch zu flach (Personal 2 % gegen 5,9 %, JH-Zuschuss ≤ 4,7 % gegen 7,5 %). In keinem der 8 Pläne steht eine Konsolidierungsmaßnahme mit Betrag und Jahr. Gewirkt haben nur die HH-Sperren 2021 und 2022. Treffsicher sind die Ansätze im laufenden Jahr und die Leuna-Ausschläge. 14 Aussagen im Faktencheck, 6 Ansatzpunkte für das HKK 2028.
- T16: Erfolg fast nur in Landesprogrammen mit Entschuldung und verbindlichem Abbaupfad (Hessen-Schutzschirm, NRW-Stärkungspakt, MV). Die Kreise konsolidierten über die Kreisumlage. Seit 2023/24 überwiegend wieder Defizite. In LSA kein Erfolgsbeispiel.
- T18 Good Governance: drei Hebel, nämlich Bedarf nachrechnen statt fortschreiben, Ziele in € mit Pfad und Bericht, Preise je Fall prüfen. Leitlinie „früh, beziffert, gemessen, öffentlich“ mit 10 Regeln. Negativbeispiel Halle 2026.
- T19 Szenarien (PR 258): Korrigiert fehlen 2028 ≈ 62 und 2029 ≈ 77 Mio. € (Plan 40,5/44,7), im Worst Case 67/82 Mio. €. Die Ursache liegt vor allem in der Planung. Pfad 2028–2032: nötige Verbesserung 34 Mio. € (2028), 71 (2030), 118 Mio. € (2032). 2027 bringen Sperre und Gebühren max. 2,2 Mio. €. Ein Deckel von 2 % Zuschusswachstum bringt 2032 ≈ 70 Mio. €, der Rest entspräche ≈ 15 Hebesatzpunkten Kreisumlage (Worst Case 22). Nach Einrechnung der Gebühren bleiben im besten Fall 2032 ≈ 16 Mio. € offen (≈ 5 Punkte).

---

## 3. Arbeits- und Stilregeln von Christian

### Organisation und Freigaben
- Der KO koordiniert nur, er programmiert und recherchiert nicht. Er vergibt Aufträge, legt Threads an, überwacht und **gibt PRs selbst frei** (02.12., Klarstellung 03.12.).
- Fragen, Karten und PRs aus dem **Konzept-Thread K** gibt nur C frei.
- Regeln werden in den Führungsdokumenten festgeschrieben (03.12.).
- Phasen mit „**nur Abstimmung, bauen erst nach expliziter Anweisung**“ (04.12. ab 06:32, mehrfach „nicht bauen“, „nur nachdenken“).
- Vor großen Aufgaben zuerst Bearbeitungskonzept und Rückfragen (17.12.).
- Parallelisieren mit mehreren Threads, wenn es zeitkritisch ist (16.12.).
- Branches nicht löschen, nur auf ungemergte Branches prüfen (16.12.).
- Aufräumlauf alle 2 Nächte, nur nach Projektarbeit (17.12.). **Führungsdokumente höchstens 3 KB**, Längeres auslagern.
- QA: Stufe 1 + 2 umsetzen, schlank, „nur so viel Prüfung, wie die Korrektheit braucht“ (17.12.).

### Daten und Prüfung
- „Die Datenbasis muss sitzen“: unabhängige, intensive Stichproben vor dem Merge, Summenprüfungen, Seitenbeleg je Wert.
- Nur korrekte, lesbare Original-PDFs. Die Datenaufnahme der Vorjahre erst nach Freigabe (zunächst 2027, dann 2026, dann 2024/25, am 16.12. auch 2020–2023).
- Vollständigkeit durch **Abstimmung gegen Summen**, nicht durch Namenssuche (06.12.).
- Bei Bildseiten und OCR: kennzeichnen, Quer- und Summenprüfung, ≥ 10 % Stichprobe gegen das Seitenbild, nicht raten, Lücken ausweisen (16.12.).
- Tabellen, Abbildungen und Grafiken im Textteil sorgfältig mit erfassen (16.12.).
- Normieren auf Fälle, Nutzer oder Besucher und **plausibilisieren** (Gegencheck z. B. über Einnahmen und Eintrittspreise).
- Investitionen und Kosten können unter anderen Benennungen „versteckt“ sein, also im ganzen Plan suchen.
- Mehrjährig betrachten, nicht nur ein HH-Jahr.
- Annahmen ausdrücklich: KV-Angaben zu Investmitteln gelten als korrekt. Mischnutzung 80/20. „Echte Pflicht“ = 1:1 in € festgeschrieben, sonst Aufgabenkritik.
- Keine weiteren Rückfragen für die Gegenfinanzierung, nur Daten aus HH 2027 (04.12.).

### Text und Darstellung
- **KISS**, korrekt, aussagekräftig, verständlich, prägnant. „Weniger ist mehr.“ „Große Texte liest niemand.“
- Zielgruppe ist die ganze Fraktion, oft wenig eingearbeitet. Jedes Thema beginnt mit einer Einführung und einer Zusammenfassung.
- **Drei Ebenen:** (1) Kernaussage in höchstens 3 Sätzen + 1–2 Grafiken, (2) „Weitere Details“ fokussiert, (3) Rohdaten und Rohanalysen nur, wo sinnvoll. Jede Teilauswertung bekommt eine 2-Satz-Aussage.
- Textmuster: Kernaussage, Treiber, Gegenbewegung, Auffälligkeit. Zahlen in ganzen Sätzen, keine Pfeilketten. Eigener Abschnitt **„Faktencheck“** (Aussage der Verwaltung mit Seite gegen unsere Zahlen: bestätigt, teilweise, widersprüchlich, nicht belegt).
- Fakt, Einstufung und Bewertung trennen (z. B. „fehlendes Steuerungskonzept“ ist eine Bewertung).
- Aufgeklappte Inhalte über die volle Breite, TEUR, ausgeschriebene Kontonamen.
- Farben: Kurven zeigen gut oder schlecht für den Kreishaushalt (blau günstig, orange ungünstig). In Balken sind **Ist 2025 / Plan 2027 / sonstige Jahre** unterscheidbar.
- **Vorzeichen** überall konsistent und geprüft.
- **Balkenlogik:** Die Richtung zeigt steigt (rechts) oder sinkt (links), die Farbe zeigt die Wirkung (Belastung orange, Entlastung blau). Bei Einnahmen gilt: Steigen nach rechts in blau, Sinken nach links in orange. Sortierung von oben nach unten: „schlecht“ oben, „gut“ unten. Das gilt auch für Listen in den Auswertungen.
- Navigation: 2–3-stufige Reiter, aktive Auswahl sichtbar, Kurznamen, „visuell nutzbar“. Inhaltsverzeichnisse und Register zum Finden, keine Dopplungen (eine Zusammenfassungsstelle mit Sprüngen).
- Inhalte in der App anzeigen statt GitHub-Links. In der Seitenansicht das PDF-Seitenbild statt des geparsten Texts.
- Wertungsfreies Nachschlagewerk (HH 2027) und Auswertungen getrennt halten. Befunde gehören unter „Auswertungen“.

---

## 4. Offene Punkte, unbeantwortete Fragen, nicht umgesetzte Wünsche (Stand Chat 17.12. 13:46)

**Entscheidungen, die bei C liegen**
1. Freigabekarte **Konzept Gesamtanalyse v1** (Thread-System, Ordnerstruktur; Startliste T20.V Ablage, T20.Q Qualität, T20.0 Inventar, danach Pilot Kultur). Offen.
2. T19 (Szenarien): die Einstufung „echte Pflicht“ (Tabelle S12) und die Annahmen in S13 (z. B. 4 % Personalabgänge pro Jahr) prüfen. Soll die Burg Querfurt wie die Museen mit 15 % Kostendeckung gerechnet werden? Welche Ziele gelten für die eigenen Amtsgebühren (Vorschlag: Tarife der Verwaltungskostensatzung und deren Ertrag bei der Kämmerei erfragen)?
3. JH-Grafikpaket (09.12.): § 19 aufnehmen, kurze Reihen aus 2020–2023 verlängern, Links „Einzelne Hilfearten ansehen“. Eine Antwort im Top-Chat ist nicht sichtbar.
4. PDF-Seitenbilder in der App (2027 vollständig + zitierte Vorjahresseiten, ≈ 1.881 Seiten, ≈ 195 MB): Umsetzungsfrage vom 04.12. bleibt im Chat unbeantwortet.
5. Bereitstellung des Atlas für die Fraktion (Teilen-Link oder Offline-HTML, Startseite „So nutzt du den Atlas“): Eine Entscheidung ist nicht sichtbar.
6. Vertagungsantrag/Anlage 2 anpassen (09.12.)? Eine Antwort im Top-Chat ist nicht sichtbar. Die Rede vom 09.12. enthielt nur Enthaltung und „Auftrag für März“.
7. Sitzungszusammenfassung als PDF oder Word (03.12.): nie beantwortet, vermutlich durch die Anlagen 1/2 und die kritischen Nachfragen überholt.
8. Langzeit-JH-Ansicht der Spezialthemen und die Frage „Lücken bei Nutzerzahlen über andere Quellen oder die Verwaltung schließen?“ (04.12.) bleiben unbeantwortet.
9. Die Abstimmung zur Form der Auswertung „Ausgabenlinien und Argumentationen“ (16.12. 23:31) ist faktisch durch den T15-Auftrag ersetzt.

**Fragen an die Verwaltung bzw. Kämmerei (noch offen oder nur ausweichend beantwortet)**
- Zeitplan und Inhalt des **HKK** (laut KV erst mit HH 2028, das LVwA erwartete es mit HH 2027).
- **Kreisumlage 2028 je Gemeinde** und Deckung der Leuna-Lücke (−18 gegen −7,7 Mio. €).
- JH: Kalkulation je Kostenstelle, Höhe der Nachzahlungen 2021–2025 je Jahr, Maßnahmen der Fallsteuerung mit Betrag, Begründung für +9,5 % gegen +0,4 %. UMA 66 gegen 55 Fälle.
- Übertragungsliste 2025 → 2026 je Maßnahme (für Teil B). Breitband −7,5 Mio. €. Luppe-Brücke (Baubeginn und Sondervermögen).
- Festsetzungsbescheid Schlüsselzuweisung/FAG 2027.
- 10,2 Mio. € Einzahlungen 2029 ohne Erklärung. Zinsen für Kassenkredite nicht geplant.
- Burg: Zählweise der Besucher (2024 +82 % Besucher bei +20 % Eintritt), Konto der 3.000 € für Sonderausstellungen. Kreisbauernmuseum: Einnahmen gegen Besucher. Nutzerzahlen für 23 von 30 Objekten.
- Musikschulen: Schülerzahl 2.098 gegen 1.874 (+499).
- Empfänger der 66 Mio. € Transfers ohne Gemeindezuordnung (u. a. Kita, Linie 5). Linie 5 2028–2030 und Eigenanteil Investitionen ab 2026. Linie 5 2025: 318 T€.
- Unterhaltsvorschuss (684 TEUR unter der gesetzlichen Teilung). Asyl-Mehrerstattung 1,36 Mio. €. 12,6 Mio. € KdU-Zuschüsse an verbundene Unternehmen. Klinikum 2,5 gegen 2,0 Mio. €. Nachtragszeile „Reduzierung Personalbudget“ (S. 21). Förderung je befristeter Stelle (von C am 04.12. ausdrücklich nicht weiter verfolgt).
- Vollständiger HH 2024 (nur als Kurzfassung veröffentlicht).

**Daten und Quellen**
- JA 2025 unveröffentlicht (beim RPA, Gremien ≈ Q1 2027).
- Genehmigungsverfügungen 2020–2025 fehlen (Beschaffung über den PC vorgeschlagen).
- HH 2023: Finanzpläne der Teilhaushalte und 27 unlesbare Zellen sind Lücken. Übertragene Ermächtigungen 2024 unlesbar. Wirtschaftspläne mit Scanseiten (OCR).
- Quellfehler im Entwurf 2021 (Bewirtschaftungskosten 2019 einiger Schulen) bei Auswertungen ausschließen.
- Recherchen T16/T17/T18 beruhen nur auf Suchauszügen. Die Originale sollen nachgelesen werden, sobald der PC an ist.
- Amtliche JH-Statistik (StaLA) für den Fallkostenvergleich mit den Nachbarkreisen. BLK-Entwurf 2027 lag noch nicht vor.
- Stellen-Soll 2024 ungeprüft.

---

## 5. Im Chat genannte Threads

| Kennung | Titel/Zweck | Start |
|---|---|---|
| (ohne) | Erste Repo-Sichtung nach Link (Phasenplan: Quell-PDFs als nächster Schritt) | 02.12. 21:51 |
| T1 | Quellen: restliche Quell-PDFs aus Ratsinfo/Drive laden, Uploads einordnen (PR 1, 2, 88) | 02.12. 22:03 |
| T2 | Parser & Datenbank HH 2027, Haushaltsatlas (Artifact), später 2026 und Atlas-Pflege | 03.12. 06:35 |
| T0 | Führungsdokumente aktualisieren, Thread-Protokoll (PR 3, 17) | 03.12. 06:37 |
| K | Konzept & Entscheidungen. **C entscheidet** (E-009 bis E-013) | 03.12. 06:53 |
| P | Unabhängige Prüfung der Datenbasis (Prüf-Thread für alle Merges) | 03.12. 07:16 |
| T5 | Einstufung Pflicht/freiwillig, später freiwillige Leistungen im Detail, Burg, Verteilung | 03.12. 07:23 |
| R | Rechtsgrundlagen LSA (Nachschlagewerk, Landesrecht, KVG) | 03.12. 08:03 |
| T3 | Analyse Jugendhilfe (inkl. Nachbarkreise) | 03.12. 08:43 |
| T4 | Stellenplan & Personal | 03.12. 08:43 |
| T7 | Leuna, Kreisumlage & Finanzausgleich (Wirkungsmodell, Gegencheck der Gemeinden, § 99 KVG) | 03.12. 08:56 |
| T8 | Textbericht HH 2027 von oben nach unten, Mustervorlage, Faktencheck | 03.12. 09:28 |
| T9 | Hauptbefunde Gesamtebene vertiefen (A1–A5, Zeitreihen, Mittelabfluss) | 03.12. 10:36 |
| (P-Review) | Gesamtreview Projektstand (PR 56, 57) | 03.12. 14:43 |
| T10 | Verbindlichkeiten, Rücklagen & Sondervermögen, später Tilgung, Zinsen, VE, Eigenkapital 1.5 | 03.12. 15:41 |
| Ü | Überwachung Nachtschicht Textauswertungen | 03.12. 21:27 |
| (ohne) | Kritische Nachfragen HH 2027 (PDF, 8 S.) | 04.12. 05:34 |
| T11 | Atlas-Umbau: Struktur, Navigation, Farben, Vorzeichen, Neugliederung in 5 Kategorien, Gemeindeansicht, Register | 04.12. 07:20 |
| (ohne) | Konnexität (A6) | 04.12. 13:23 |
| (ohne; im Chat evtl. „T13“) | Planungsreserven / Einsparpotential durch Plananpassung | 04.12. 14:03 |
| (ohne) | Musikschulen (Recherche, Rechtslage, Kapitel) | 04.12. 14:16 |
| (ohne) | Antwort an die Kreisverwaltung: Rückfragen (Anlage 1) + Vertagungsantrag (Anlage 2), Auswertung der KV-Antwort, Redeprüfung | 06.12. 07:29 |
| (ohne) | Detailfragen Linie 5 / Museum Petersberg / Goethetheater, Abgleich der Transferkonten | 06.12. 09:11 |
| (ohne) | Bestand Vorjahre 2020–2027, Nachziehen der JA 2019–2024 (PR 224) | 16.12. 14:29 |
| (ohne) | QA-Analyse und QA-System (Stufe 1 + 2) | 16.12. 14:30 |
| (ohne) | Aufräumlauf alle 2 Nächte (PR 223) | 16.12. 14:35 |
| (ohne) | Haushalte 2020 und 2021 erfassen / Haushalte 2022 und 2023 erfassen | 16.12. 21:58 |
| (ohne) | Verwaltungstexte 2020 … 2027 erfassen (8 Threads, je Jahr) | 16.12. 22:05 |
| (ohne) | Verwaltungstexte je Amt chronologisch bündeln (Sammeldatei, PR 234) | 16.12. 22:11 |
| T15 | Langfristlinien 2020–2027 für Konsolidierung (PR 251) | 17.12. 05:20 |
| T16 | Erfolgreiche Konsolidierungskonzepte recherchieren | 17.12. 10:38 |
| T17 | Konzepte gegen Jugendhilfekosten recherchieren (PR 254) | 17.12. 10:39 |
| T18 | Rechnungshöfe/Länder, Good-Governance-Leitlinie (PR 257) | 17.12. 11:02 |
| T19 | Szenario-Modell 2028–2032 (PR 258), Gebühren/Kostendeckung, Konzeptidee Gesamtanalyse v0 | 17.12. 11:12 |
| T20 (Steuerung) | Gesamtanalyse: Steuerungs-Thread des KO. Geplante Unter-Threads T20.V Ablage, T20.Q Qualität, T20.0 Inventar, Pilot Kultur | 17.12. 13:44 |

Hinweis zu den Kennungen: T6 und T12–T14 kommen im Top-Chat nicht ausdrücklich vor (T6 = Dashboard laut CLAUDE.md-Struktur). Threads ohne Kennung tragen im Chat nur einen Titel. Die Entscheidungen E-006/E-007 (Rollen, Umfang) stehen in CLAUDE.md, E-009 bis E-013 sind im Chat nur als PR-/Merge-Gegenstand genannt.
