# T5 – Methodik der Einstufung Pflicht / freiwillig (HH 2027)

> Stand 03.12.2026 · Grundlage: E-003, E-010 (enge Pflichtdefinition), E-011 (Relevanzschwelle), Datenmodell `aufgabenart`.
> **Final** auf der geprüften DB (main; Planstand „Vorlage“ nach E-013), erzeugt am 03.12.2026.

## 1. Drei Ebenen streng getrennt
| Ebene | Was | Wo |
|---|---|---|
| **Fakt** | Beträge, Rechtsbindungsgrad und Auftragsgrundlage **laut Verwaltung** (Produktblatt), Anl. 1 „Zuschüsse für freiwillige Aufgaben“ | DB, je Zeile `dokument_id` + Seite |
| **Einstufung** (begründete Annahme T5) | `kategorie`, `spielraum`, Rechtsgrundlage, Begründung, Sicherheit | `katalog_produkte.csv` → `data/aufgabenart.csv` |
| **Bewertung** | z. B. „verzichtbar“, „Fehlentscheidung“ | **nicht** in diesen Dateien – bleibt Christian vorbehalten |

Die Selbsteinstufung der Verwaltung („100 % Pflichtaufgabe …“) wird nur als Fakt mitgeführt, nicht übernommen.
Beispiel: IT, Organisation und Datenschutz nennt die Verwaltung „freiwillig“; nach T5 sind sie Pflicht mit gestaltbarem Umfang.

## 2. Enge Pflichtdefinition (E-010)
Pflicht im engen Sinn = das Gesetz legt **das Ob und den Umfang/Standard** fest. Daraus folgt der `spielraum`:

| spielraum | Bedeutung | in Summe „gestaltbar“? | typische kategorie |
|---|---|---|---|
| `freiwillig` | keine Rechtspflicht | **ja** | `freiwillig` |
| `gestaltbarer_Umfang` | Ob vorgegeben, Umfang/Standard/Form vom Landkreis bestimmt | **ja** | `Pflicht_eigen_gestaltbar` |
| `Standard_ueber_Minimum` | Teil einer Pflichtaufgabe, der belegbar über dem gesetzlichen Minimum liegt | **ja** | jede |
| `kein` | Ob und Umfang gesetzlich bestimmt (Rechtsanspruch, Weisungsaufgabe) | nein | `Pflicht_uebertragen`, `Pflicht_eigen_gebunden` |
| `Deckungsmittel` | keine Aufgabe (Kreisumlage, Zuweisungen, Zinsen) | nein | – |

**Darstellung nach E-012 (Entscheidung Christian, 03.12.2026):** Alle Positionen werden aufgeführt. Spalten `block` und
`kennzeichnung`:

| block | kennzeichnung | in Summe „gestaltbar“ |
|---|---|---|
| A Fachaufgaben | „freiwillig“ bzw. „Pflicht im Ob, Umfang gestaltbar“ (u. a. gesamte Schulträgerschaft) | ja |
| B Interne Querschnittsdienste | „Pflicht im Ob, Umfang gestaltbar (interner Dienst)“ – eigener Block | ja, getrennt ausgewiesen |
| C Pflicht ohne Spielraum | „Pflicht, kein Spielraum“ | **nein** |
| D Deckungsmittel | „Deckungsmittel (keine Aufgabe)“ | nein |

Zusatzmerkmale: `querschnitt` = 1 für interne Dienste (Steuerung, Personal, IT, Gebäude …), damit sie getrennt summiert
werden können; `sicherheit` (hoch/mittel/niedrig) für die Belastbarkeit der Einstufung.

## 3. Granularität und Zählweise
1. **Produkt** (147): jede Position erbt die Einstufung ihres Produkts (Katalog).
2. **Sachkonto** (4.038 Zeilen, Ergebnisplan, alle Vergleichsspalten 2025–2030): `konten_2027.csv`.
   Prüfung: Summe Kontenaufwand/-ertrag = Summe Produktaufwand/-ertrag (im Skript, bricht sonst ab).
3. **Maßnahme/Empfänger** aus Anl. 1 (Zuschüsse für freiwillige Aufgaben): `teilpositionen_2027.csv`.
   - In Produkten mit Spielraum sind diese Beträge bereits in den Konten enthalten (`in_kontensumme_gelistet = ja`).
   - In Produkten **ohne** Spielraum werden sie **zusätzlich** gelistet (z. B. Abschussprämie, Zuschüsse Katastrophenschutz,
     Denkmalpflege) – so entsteht keine Doppelzählung.
   - Folgezeilen ohne Produktnummer gehören zum Produkt der Vorzeile (`produkt_herkunft`); „darunter“-Obersummen
     werden entfernt. Prüfung: Summe = Gesamtzeile der Anl. 1 (3.590.950 EUR).
4. **Investitionen** aus Anl. 3 je Maßnahme: `investitionen_2027.csv` (Auszahlungen, Einzahlungen, Eigenanteil).
   Offener Punkt: Anl. 3 (Produktbezug) ist noch nicht mit dem Finanzplan (Zeilen 17–23) abgestimmt.
5. **Prüfhinweise:** Zuschuss-Konten (531…) in Produkten ohne Spielraum werden markiert, aber nicht summiert –
   dort ist zu prüfen, ob die Förderung selbst gesetzlich geschuldet ist (z. B. KiFöG-Zuweisungen an Gemeinden).

**Vollständigkeit:** `konten_2027.csv` und `produkte_2027.csv` enthalten **alle** Positionen, auch Pflicht ohne
Spielraum und Deckungsmittel – erkennbar an `in_summe_gestaltbar = nein`. Filtert man nicht nach `in_summe_gestaltbar`, ist der ganze
Haushalt mit Kennzeichnung sichtbar (E-012).

**`data/aufgabenart.csv` (für den Haushaltsatlas, T2):** je Produkt `block`, `kennzeichnung`, `in_summe_gestaltbar` (ja/nein);
dazu 23 Zeilen `ebene = massnahme` für die freiwilligen Einzelzuschüsse aus Anl. 1 in Pflichtprodukten, mit
`anlage_zeile_id` für den Betrag und `in_summe_gestaltbar = zusaetzlich` (werden neben der Summe „gestaltbar“ ausgewiesen,
weil ihr Betrag schon im Pflichtprodukt steckt). Schlüssel: `<produkt>.<maßnahme>` oder `<produkt>.Anl1#<zeile_id>`.

## 4. Sortier- und Filterkriterien (je Zeile)
Teilhaushalt · Amt (Berechtigungsbudget, Mehrfachzuordnung möglich) · Produktbereich · Produkt · Kontenart
(Personal, Sachaufwand, Transfer/Zuschüsse mit Unterart, Abschreibungen, Zinsen, Interne Leistungen, Ertrag) ·
Block · Kennzeichnung · Spielraum · Zuschussbedarf (Produkt: −Ergebnis Zeile 25) · Gemeinde.

## 5. Relevanzschwelle (E-011)
Spalten `aenderung_2026_2027`, `aenderung_proz`, `relevant_E011`: relevant ab **50 TEUR und zugleich 5 %** oder ab
**250 TEUR**. Nur Hervorhebung/Filter, **nichts wird weggelassen**. Schwellen per Aufruf änderbar
(`--schwelle-abs`, `--schwelle-proz`, `--schwelle-allein`).

## 6. Geografie
Bis T2 das Feld Gemeinde/Ort liefert: Zuordnung nur, wo der Plan den Ort nennt (`orte_produkte.csv`, je Zeile mit
Beleg: Produktbezeichnung oder Anl. 3). Alles andere: `kreisweit/offen`.

## 7. Rechtsgrundlagen
Pro Produkt im Katalog. Wo das Produktblatt eine Auftragsgrundlage nennt, steht sie als Fakt mit Seite in
`produkte_2027.csv`. Paragraphen sind nur angegeben, wo sie gesichert sind; sonst Gesetz und Regelungsgegenstand
(Feinprüfung der Fundstellen am geltenden Landesrecht ist ein offener Arbeitsschritt).

## 7a. Abgleich mit `docs/06_RECHTSGRUNDLAGEN.md` (PR #14)
Normen mit geprüftem Wortlaut stehen dort mit ✔. Der Katalog übernimmt diese Fundstellen; wo nur Landesrecht ohne geprüften
Wortlaut trägt, steht „(nicht geprüft)“ und die Sicherheit ist höchstens „mittel“. Offene Wirkungskreise (AG SGB XII/IX LSA,
AufnG LSA, UMA) sind im Begründungstext als „offen“ gekennzeichnet; sie berühren den Spielraum nicht.

## 8. Grenzen
- Vollzugsaufwand (Personal/Sachmittel) in Pflichtaufgaben ohne Spielraum ist organisatorisch immer etwas gestaltbar,
  ein gesetzliches Minimum lässt sich aus dem Plan aber nicht ableiten → aufgeführt als „Pflicht, kein Spielraum“, nicht
  in der Summe „gestaltbar“ (E-012).
- Mischprodukte (z. B. Sporthallen Schul-/Vereinssport, Verkehrserziehung 5 %) sind im Plan nicht kontenscharf
  getrennt → ganzes Produkt nach überwiegendem Charakter, Anteil im Begründungstext.

## 9. Reproduzieren
```
python3 -I analysen/aufgabenart/erzeuge_liste.py            # nutzt db/haushalt.sqlite
python3 -I analysen/aufgabenart/erzeuge_liste.py --db <pfad>  # z. B. DB aus dem PR-#6-Branch
```
