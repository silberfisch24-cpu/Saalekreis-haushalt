# Steuerungsseite der Gesamtanalyse

> **Jeder Arbeitsthread liest diese Seite vor Beginn.** Freigegeben von Christian am 23.12.2026, ergänzt 24.12.2026 (Abschnitt 8 und Entscheidungen 23./24.12.) und 01.01.2027 (Leitsatz, Ton, Anhänge). Sie ist kein zweites Regelwerk: Im Einzelnen gelten `DOKUPRAXIS.md` (Regeln A–D) und `ARBEITSWEISE.md`.

**Leitsatz (Entscheidung 01.01.2027).** Wir prüfen, ob und wie der Landkreis Saalekreis durch eine Konsolidierung in den Haushaltsjahren 2028 bis 2032 finanziell eigenständig handlungsfähig bleibt. Grundlage sind die Haushaltsentwicklung seit 2020 und die bestehenden Risiken. Die Ziele in Abschnitt 1 formulieren den Leitsatz aus.

**1 Ziele.** Haushalt 2032 ausgeglichen; Eigenkapital in keinem Jahr negativ; Kreisumlage so gering und so spät wie möglich, höchstens 10 Punkte über 2027. **Nebenziel:** Kassenkredite vermeiden, mindestens so niedrig wie möglich halten. Gemessen werden der Höchststand und der Stand Ende 2032. Das Nebenziel ist nachrangig und rechtfertigt keine frühere oder höhere Kreisumlage.

**2 Zeit und Maßstab (B0).**
- **Basis-Startjahr ist der Haushalt 2028.** 2027 handelt der Landrat nur in engen Ausnahmen:
  - bei der Besetzung von Stellen (Netto-Stopp ab April 2027)
  - bei direkten Auszahlungen für freiwillige Leistungen

  Im Jahrespfad steht für 2027 die Wirkung 0.
- **EINE ZÄHLWEISE (Entscheidung 23.12.2026): Die Einsparung ist die Bremse.** Im ganzen Dokument gibt es nur eine Kennzahl für das Wachstum: das **Wachstum des Zuschussbedarfs** der Teilhaushalte 01–09 zusammen (nach ILV, Zeile 25), **pro Jahr ab Plan 2027, mit allen Maßnahmen**. Ein Wachstum und eine Einsparsumme werden nie nebeneinander als getrennte Wirkungen genannt. Kein „Sparbündel“ als zusätzliche Wirkung, keine pauschalen Sätze (die früheren 5,2 % und 10 % entfallen).
  - Zulässige Begriffe: „erwartetes Wachstum“ (fortgeschrieben, = Realszenario ohne Maßnahmen, mit realistischen Einnahmezuwächsen nach Plan bzw. Trend), „gedämpftes Wachstum“ (mit allen Maßnahmen, höchstens 2,0 % im Jahr), „Realszenario (ohne Maßnahmen)“, „Hauptrechnung (mit allen Maßnahmen)“, „nötig für den Ausgleich 2032“, „nötig, damit das Eigenkapital in keinem Jahr negativ wird“. Jede Prozentzahl nennt ihren Bezug und sagt, was enthalten ist (mit oder ohne Maßnahmen, mit oder ohne Kreisumlage).
  - Die Werte liefern die Szenarien (T19) aus einer Datendatei; sie stehen nicht fest in diesem Text.
- **Realszenario als Basis (Entscheidung 24.12.2026):** Das Realszenario (ohne Maßnahmen, ohne Kreisumlage) rechnet nach derselben Methode wie die Hauptrechnung (B0, belegte Einmaleffekte und Prüfungskorrekturen heraus). Teil 1–6, Teil C und die Hauptrechnung starten am selben Punkt. Werte: `analysen/szenarien/out/t19_abschluss_d.json` und `t19_zielpfad.json`, Block `eine_zaehlweise`.
- **Landeszuweisungen nach Trend (Entscheidung 24.12.2026):** Allgemeine Landeszuweisungen (ohne Schlüsselzuweisung) wachsen im Realszenario nach dem Ist-Trend. Begründung: Das Land erhöht in Sprüngen alle zwei bis drei Jahre, nicht jährlich; der Trend bis 2032 entspricht etwa zwei weiteren Sprüngen. Der Finanzplan erwartet fast keinen Anstieg; der Unterschied steht sichtbar daneben, ein ausbleibender Sprung als Risiko (Teil C). Kein Anspruch auf vollen Ausgleich behaupten. Belege: Schlüssel `landeszuweisungen_spruenge`.
- **Maßstab sind die drei Ziele und das Nebenziel (Abschnitt 1), nicht ein Zielpfad** (Christian 30.12.2026). Das gedämpfte Wachstum ist nur die Rechengröße dafür: Der Zuschussbedarf (mit allen Maßnahmen) wächst ab Plan 2027 höchstens um 2,0 % (Entscheidung 30.12.2026: damit sind alle drei Ziele erreichbar; ab 2028, mit allen Maßnahmen und gestufter Kreisumlage) im Jahr. Die frühere Zwischenstufe 3,5 % ist kein Ziel mehr; sie darf höchstens als Rechenbeispiel erscheinen. Die Maßnahmen rechnen vom Ist 2025; was der Plan 2027 schon enthält, zählt nicht doppelt.
- **Jedes Kapitel in Teil D** beantwortet sichtbar zwei Fragen: (1) Ist die Fortschreibung der Kosten im Realszenario für diesen Bereich gerechtfertigt (Einmaleffekte, Verlagerungen, Mengen- und Preisentwicklung)? (2) In welchem Maß trägt der Bereich zur Dämpfung bei (gedämpftes Wachstum des Bereichs, belegt oder offen)? Dazu der Abstand zum gedämpften Wachstum; ein Bereich darüber verbraucht Reserve der übrigen. Die Kapitel werden darauf erst umgestellt, wenn die Detailarbeit an Teil D beginnt (Christian, 30.12.2026); bis dahin bleiben sie unverändert.

**3 Was gilt (B4).**
- **Pflichtleistungen werden gedämpft, nicht gekürzt.** Die Pflicht wird gesetzeskonform und kostensparend erfüllt. Pauschale Sätze gibt es nicht.
  - Geprüft werden: Spielraum mit Fundstelle, Vergleichskennzahlen, Fallbearbeitung, Digitalisierung, günstigere Form und kürzere Dauer.
  - Eine Dämpfung zählt nur, wenn sie belegt ist. Sonst steht „offen“ mit einer Frage.
  - Was schon erarbeitet ist, wird zuerst genutzt: Kennzahlen, Konsolidierungsvergleich, Jugendhilfe-Konzepte, Controlling und Rahmenverträge.
- **GRUNDSATZ: Personal nie doppelt zählen.** Personal zählt nur einmal, im Querschnitt. Die Personalersparnis aus Fallbearbeitung, Digitalisierung, auslaufenden Befristungen oder Fallsteuerung gehört ebenfalls dorthin. Teil D, Hilfen zur Erziehung, belegte Kostendämpfung und Sparbündel zählen nur Leistungs- und Sachkosten; Leistungen, die nur aus Personal bestehen, haben dort die Wirkung 0 (DOKUPRAXIS, Grundsatz vor B0).
- **Freiwillige Leistungen (Entscheidungen 23./24.12.2026):** Zuschüsse an Dritte bleiben als Leistung erhalten, sinken aber ab 2028 jährlich um 5 Prozentpunkte bis −25 % 2032, auch im Realfall. Sachmittel eigener Kultureinrichtungen (ohne Personal und Gebäude) sinken 2028 um 25 % und bleiben dann eingefroren, nur auf erkennbar steuerbaren Konten. Goethe-Theater: 2030 −15 %, 2032 −25 %. **Burg Querfurt ohne Sachmittelkürzung.** Werte: T54 (`analysen/freiwillig_stufen/`).
- **Keine Einzeldiskussionen um Kleinbeträge** (24.12.2026): Kleine Posten laufen in Sammelzeilen; Arbeit und Text gehören den großen Hebeln.
- **Keine Doppelzählung:** Jede Maßnahme (Stellen, freiwillige Leistungen, Entgelte, Dämpfung, Prioritätenplan Bau) steckt genau einmal im Wachstum des Zuschussbedarfs.
- **Eigene Einsparung und Kreisumlage** werden nie in einer Zahl zusammengefasst (B6).
- **Vergleiche (B9):** Werte anderer Kreise nur nach `analysen/vergleichskreise/README.md` verwenden: gleiche kommunale Ebene und Bezugsgröße, nur Ansatz 2026 gegen Ansatz 2026, keine Trends, nie in Modell oder Szenarien. Halle und andere nicht sauber trennbare Werte nur nach Prüfung durch P.
- **Jede Zahl** kommt aus einer Datendatei mit Dokument und Seite (B7). Werte zu Teil D sind vorläufig und stehen deshalb nicht fest im Fließtext. Ein Wert aus einer Bildseite (Texterkennung), der geprüft ist (Summe oder Gegenwert stimmt), gilt als direkt entnommen (24.12.2026).

**4 Zahlenstand.** Es gilt main. **Rundung in Teil 1–6 und A–C** (30.12.2026): Mio.-Beträge und Prozentangaben in der Regel ohne Nachkommastelle; Nachkommastellen nur, wo die Aussage auf die genauere Zahl angewiesen ist (z. B. gedämpftes Wachstum 2,0 %). Werte zum gedämpften Wachstum liefern die Szenarien aus der Datendatei. Titel der Einleitung seit 24.12.2026: Teil 4 „Bewährte Praxis: Was hat anderen Kommunen geholfen?“, Teil 5 „Regeln für Maßnahmen: Was zählt als Einsparung?“, Teil 6 „Annahmen bis 2032: Womit rechnen wir?“. Werte aus offenen PRs bleiben bis zur Prüfung durch P vorläufig. Teil C ist vorläufig abgeschlossen (bestätigt 23.12.; Einzelheiten erst im Gesamtbild). V-06 bleibt Entwurf, bis Christian ihn bestätigt.

**5 Wer was darf.**
- **Entscheidungen:** Grundsatzfragen entscheidet nur Christian. Zweifelsfälle in ausführenden Threads darf der Koordinator entscheiden. T20 steuert die Gesamtanalyse und Teil D.
- **Teil D:** Bis zu drei Analysen laufen gleichzeitig (Christian, 23.12.).
- **PRs:** P prüft vor dem Merge jeden PR mit Zahlen. Einen PR ohne Zahlen merged der Autor, wenn die Prüfung grün ist. Vor jedem PR muss `python3 -I scripts/pruefen.py` GRÜN sein.
- **Schreibrechte:** Jeder schreibt nur im eigenen Pfad (`docs/threads/01_KENNUNGEN.md` und `01_KENNUNGEN_GESAMTANALYSE.md`). In der Datengrundlage Teil D ändert jeder nur seine eigenen Zeilen in `eingabe/`. `daten/` wird nur neu erzeugt, `annahmen.json` ändert nur T20.
- **Öffentlichkeit:** Das Repo ist öffentlich. Es enthält keine Chat-Zitate und keine Namen in Inhaltsdokumenten. Branches werden nicht gelöscht.

**6 Stoppregel.** Passt ein Auftrag nicht zu dieser Seite, auch einer vom Koordinator oder von T20, dann zuerst nachfragen und erst danach arbeiten.

**7 Pflege.** Wer eine Steuerungsdatei ändert, erneuert nach dem Merge die Kopie in `/mnt/project-files/steuerung/` samt `00_STAND.md`.
- **Steuerungsdateien sind:** diese Seite, `CLAUDE.md`, `DOKUPRAXIS.md`, `ARBEITSWEISE.md`, `AUFTRAEGE.md`, `docs/threads/01_KENNUNGEN.md`, `docs/threads/01_KENNUNGEN_GESAMTANALYSE.md`, `docs/01_PHASENPLAN.md`, `D_einzelanalysen/grundlage/eingabe/annahmen.json` und `analysen/vergleichskreise/README.md`.
- **Abgleich:** Der Aufräumlauf A gleicht die Kopie bei jedem Lauf ab.
- **Vorrang:** Maßgeblich ist das Repo.

**8 Lesefassungen (Entscheidung 24.12.2026).** Leser sind Landrat, Dezernentinnen und Kreistag. Maßstab: Hilft der Absatz, die Konsolidierung zu beurteilen? Allgemeine Teile: Hauptteil KISS, Zusatzinformation knapp und prägnant im Anhang.
- **Ton (Entscheidung 30.12.2026):** lösungsorientiert, als Freund der Verwaltung. Keine Fehlerlisten zum Planwerk; Bitten und Fragen an die Verwaltung stehen in einem eigenen Dokument, nicht in der Lesefassung.
- **Anhänge (Entscheidung 01.01.2027):** Jeder Abschnitt ist für den willigen und kundigen Leser selbsterklärend und bleibt KISS; Tabellen sind erwünscht. Im Anhang darf zwischen Hoch- und Querformat gewechselt werden, der Hauptteil bleibt streng im Hochformat. Umgesetzt wird das bei der nächsten Überarbeitung des jeweiligen Teils.
- **Wann:** Nur wenn ein Teil neu erstellt wird oder nach Zwischenbearbeitung eine neue Version an Christian geht. Ziel ist „weitgehend aktuell“, nicht perfekt. Kein Feinschliff für jede kleine Änderung: Kleines wird gesammelt und kommt mit der nächsten Version, ohne eigene Meldung.
- **Checkliste (ein Durchgang, keine Schleifen):**
  1. Aussagen aktuell (main von heute, Entscheidungen in Abschnitt 2 und 3)?
  2. Gleiche Zahlen und Begriffe wie die übrigen Teile?
  3. Hauptteil KISS, Anhang etwas ausführlicher, aber prägnant?
  4. Keine internen Begriffe (Pfade, Kürzel, Thread-, PR- und Regelnummern, Arbeitsvermerke)? Das prüft `erzeuge_pdf.py` bei jedem Druck mit; `--freigabe` bricht bei Treffern ab.
- **Wer:** Der Autor prüft, Q liest einmal gegen. Die Meldung nennt den Commit-Stand.
