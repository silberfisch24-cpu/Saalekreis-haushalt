# Vergleichskreise: Regeln für externe Haushalte

> **Verbindlich für alle, die Haushaltsdaten anderer Kreise erfassen oder verwenden.** Gepflegt von T38; T39–T41 lesen sie nur.
> Änderungswünsche an T38. Das Schema ist die technische Fassung dieser Regeln: `gemeinsam/schema.sql`.

| Kürzel | Kreis | Thread | Datenbank |
|---|---|---|---|
| `blk` | Burgenlandkreis | T38 | `blk/vergleich_blk.sqlite` |
| `msh` | Mansfeld-Südharz | T39 | `msh/vergleich_msh.sqlite` |
| `abi` | Anhalt-Bitterfeld | T40 | `abi/vergleich_abi.sqlite` |
| `hal` | Halle (Saale), kreisfreie Stadt | T41 | `hal/vergleich_hal.sqlite` |

## A Regeln

### 1 Trennung
- Je Kreis eine eigene Datenbank. In `db/haushalt*.sqlite` (Saalekreis) wird nie ein externer Wert geschrieben.
- Der Kreis steht im Dateinamen und in jedem Datensatz (Spalte `kreis`). Die Datenbank nimmt keinen anderen Kreis an.
- Produktnummern sind je Kreis verschieden: Dieselbe Nummer kann anderswo etwas anderes bedeuten. Verbunden wird nur über die Tabelle `zuordnung`, nie über gleiche Nummern.

### 2 Herkunft
- Jeder Wert hat Dokument, PDF-Seite, Haushaltsjahr des Plans, Fassung, Jahr und Wertart (Ist, Ansatz, Finanzplanung).
- Entwurf, Beschluss und Nachtrag sind getrennte Fassungen. Genau eine Fassung gilt (`fassung.geltend`).
- Steht eine Zahl nicht gedruckt im Plan, sondern ist aus alter Ansatz plus Änderung errechnet, trägt sie `herkunft = 'berechnet'`.
- Fehlt etwas, kommt es in die Tabelle `luecke`. Geschätzt wird nichts, und eine Lücke ist nie 0.

### 3 Nur der Haushalt 2026
- Grundlage ist je Kreis immer der eine Haushalt 2026, Standard der genehmigte Hauptplan. Ein Nachtrag 2026 steht als eigene Fassung daneben.
- Verglichen wird der **Ansatz 2026** mit dem **Ansatz 2026 des Saalekreises**, nicht mit dessen Ist 2025 oder Plan 2027.
- Trenddaten aus Vorjahren und Werte aus dem Haushalt 2027 liegen für die anderen Kreise nicht vor. Deshalb gibt es für sie keine Zeitreihen, Wachstumsraten oder Trendaussagen.
- Jahresabschlüsse der anderen Kreise werden nicht beschafft: Das wäre eine zweite, wechselnde Vergleichsbasis.
- Zu jedem Vergleich gehört der Hinweis: **„Verglichen werden Planwerte, eine knappe oder großzügige Planung ist daraus nicht erkennbar.“**
- Die übrigen Spalten desselben Plans (Ergebnis 2024, Ansatz 2025, Finanzplanung 2027–2029) werden mit Jahr und Wertart erfasst, sind aber für Vergleiche gesperrt. Die Vergleichssichten zeigen sie nicht.

### 4 Vergleichsstatus
| Status | Bedeutung |
|---|---|
| `gesperrt` | **Standard.** Nicht vergleichen. Abgrenzung ungeklärt oder nicht passend. |
| `verwendbar` | Gleiche kommunale Ebene (Kreis), gleiche Bezugsgröße mit Stichtag, Abgrenzung geprüft und begründet. |
| `Ausnahme geprüft` | Eine Bedingung fehlt, der Vergleich ist trotzdem vertretbar. Prüft und vermerkt nur P (`ausnahme_pruefung`). |

- Halle ist kreisfrei und erfüllt auch Aufgaben, die im Landkreis die Gemeinden tragen. Trennt der Haushalt beides nicht sauber, gilt `nicht trennbar`, und der Wert bleibt gesperrt.
- Die Datenbank erzwingt: Haushalt 2026, Begründung immer, `verwendbar` nur auf Kreisebene und mit Stichtag, Ausnahme nur mit Prüfvermerk.

### 5 Verwendung
- Auswertungen lesen nur `v_vergleich` und `v_vergleich_kennzahl`. Diese Sichten enthalten keine gesperrten Werte.
- Im Text stehen immer Kreisname, Jahr, Wertart und Quelle.
- Externe Werte dienen nur dem Vergleich. Sie gehen nie als Zahl in Modell, Szenarien oder Abschlussrechnung des Saalekreises ein.
- Die Datenbank enthält Fakten und Zuordnungen, keine Bewertung. Aussagen zum Vergleich machen die Analysen.

### 6 Was die Daten hergeben
- **Geeignet:** Zuschuss, Aufwand und Ertrag je Aufgabe, je Einwohner oder je Fall, soweit freigegeben; Begründungen der Kreise aus dem Vorbericht.
- **Nicht geeignet:** Aussagen, dass ein Kreis eine Pflicht über- oder untererfüllt. Dafür fehlen Fallstruktur und Qualität.
- **Vorsicht:** Die Kreise verrechnen interne Leistungen und Personal unterschiedlich. Vor einem Vergleich nach interner Leistungsverrechnung (Zeile 25) prüfen, ob beide sie buchen; sonst Zeile 22 ohne Personalaufwand (Zeile 10) verwenden.

| | Beispiel (Zahlen durch Platzhalter ersetzt) |
|---|---|
| richtig | „Der Burgenlandkreis plant 2026 für Hilfen zur Erziehung x EUR je Einwohner (Ansatz, Haushaltsplan 2026, S. y; Einwohner am 31.12.2024).“ |
| falsch | „Andere Kreise geben x EUR aus.“ Kreis, Jahr, Wertart und Quelle fehlen. |
| falsch | „Halle braucht für Kitas x EUR mehr als der Saalekreis.“ Halle trägt dort auch Gemeindeaufgaben, der Wert ist gesperrt. |
| falsch | „Die Jugendhilfe steigt im Burgenlandkreis um x % im Jahr.“ Ein einzelner Haushalt trägt keine Trendaussage. |
| falsch | „Mit den Kosten des Burgenlandkreises spart der Saalekreis x EUR.“ Externe Werte gehören nicht in die Rechnung. |

## B Daten erfassen

### Ablage
```
gemeinsam/            Schema und gemeinsame Listen (nur T38)
baue_db.py            baut und prüft alle Kreise (nur T38)
<kürzel>/erfassen.py  liest die PDFs und schreibt daten/*.csv
<kürzel>/daten/       je Tabelle eine CSV, dazu erklaerungen.csv
<kürzel>/vergleich_<kürzel>.sqlite, PRUEFBERICHT.md    erzeugt, nie von Hand ändern
```
Original-PDFs liegen in `/mnt/project-files/vergleichskreise/<kürzel>/`, bereits vorhandene in `raw/pdf/vergleich/` (Prüfsummen in deren MANIFEST.csv). Neue PDFs kommen nicht ins Repo; ihr Manifest ist `daten/dokument.csv` mit SHA-256.

### Ablauf
1. CSV schreiben: UTF-8, Trennzeichen `;`, Dezimalpunkt, Kopfzeile mit den Spaltennamen des Schemas. Die Spalte `kreis` weglassen, leere Felder leer lassen.
2. `python3 -I analysen/vergleichskreise/baue_db.py <kürzel>` baut die Datenbank und prüft Form und Summen.
3. Offene Abweichung: Fehler beheben. Ist der Plan selbst falsch gedruckt, eine Zeile in `daten/erklaerungen.csv` (`pruef_art;bezug;erklaerung`) mit Seitenangabe.
4. `erfassen.py` im selben PR in `GENERATOREN` (`scripts/pruefen.py`) **vor** `baue_db.py` eintragen. Fehlen die PDFs, endet das Skript ohne Änderung mit Exit 0; sind PDF und Skript unverändert, ebenso.
5. PR mit Klasse `[A]` an P.

### Festlegungen
- **Vorzeichen:** Erträge und Aufwendungen positiv, auch wenn der Plan Aufwand negativ druckt. Salden: Überschuss +, Zuschuss −. Der Druck steht in `betrag_druck`, die Regel des Plans in `dokument.vorzeichen`.
- **Zeilen:** nach dem landeseinheitlichen Muster, `gemeinsam/positionen.csv`. Zeile 25 ist das Ergebnis nach interner Leistungsverrechnung. Weicht ein Plan ab, auf diese Nummern übertragen.
- **Konten:** `sachkonto` leer = Musterzeile. Unterkonten in `unterkonto`. Druckt der Plan keine Konten, entfallen sie.
- **Budgets:** `teilhaushalt` nimmt die oberste Gliederung auf, auch Budgets und Fachbereiche. `wert.th_nr` nur füllen, wenn ein Produkt in mehreren Budgets steht.
- **Leistungen** unter dem Produkt: `ebene = 'leistung'`, Zuschuss in Zeile 25.
- **Änderungslisten und Nachträge:** in `aenderung` eintragen und bei der Fassung `basis_fassung` setzen. `baue_db.py` rechnet neue Ansätze und Summen selbst. Gedruckte neue Werte zusätzlich in `wert` erfassen, sie gehen vor und dienen der Gegenprobe.
- **Kennzahlen:** `name_druck` und `definition_druck` wörtlich; die Zuordnung zu einer gemeinsamen Kennzahl nur in `kennzahl_norm`. Neue Codes bei T38 anfordern.
- **Keine Personennamen**, auch nicht aus Produktblättern oder Stellenplan: Das Repo ist öffentlich.
- **Reihenfolge:** zuerst die Themen mit Vorrang 1 aus `gemeinsam/themen.csv`, dann Personal, dann der Rest.

### Abfragen
```sql
ATTACH 'analysen/vergleichskreise/blk/vergleich_blk.sqlite' AS blk;
SELECT kreis, thema, bezeichnung, jahr, wertart, ergebnis_vor_ilv FROM blk.v_vergleich WHERE thema = 'HZE';
```
