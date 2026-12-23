# Vergleichskreise: Regeln für externe Haushalte

> **Verbindlich für alle, die Haushaltsdaten anderer Kreise erfassen oder verwenden.** Gepflegt von T38; T39–T44 lesen sie nur.
> **Schema eingefroren am 23.12.2026** nach dem Probelauf der Kreise. Änderungen nur durch T38 und mit Bescheid an alle; Wünsche an T38. Das Schema ist die technische Fassung dieser Regeln: `gemeinsam/schema.sql`.

| Kürzel | Kreis | Thread | Datenbank |
|---|---|---|---|
| `blk` | Burgenlandkreis | T38 | `blk/vergleich_blk.sqlite` |
| `msh` | Mansfeld-Südharz | T39 | `msh/vergleich_msh.sqlite` |
| `abi` | Anhalt-Bitterfeld | T40 | `abi/vergleich_abi.sqlite` |
| `hal` | Halle (Saale), kreisfreie Stadt | T41 | `hal/vergleich_hal.sqlite` |
| `slk` | Salzlandkreis | T42 | `slk/vergleich_slk.sqlite` |
| `hrz` | Harz | T43 | `hrz/vergleich_hrz.sqlite` |
| `wb` | Wittenberg | T44 | `wb/vergleich_wb.sqlite` |

## A Regeln

### 1 Trennung
- Je Kreis eine eigene Datenbank. In `db/haushalt*.sqlite` (Saalekreis) wird nie ein externer Wert geschrieben.
- Der Kreis steht im Dateinamen und in jedem Datensatz (Spalte `kreis`). Die Datenbank nimmt keinen anderen Kreis an.
- Produktnummern sind je Kreis verschieden: Dieselbe Nummer kann anderswo etwas anderes bedeuten. Verbunden wird nur über die Tabelle `zuordnung`, nie über gleiche Nummern.

### 2 Herkunft
- Jeder Wert hat Dokument, PDF-Seite, Haushaltsjahr des Plans, Fassung, Jahr und Wertart (Ist, Ansatz, Finanzplanung).
- Entwurf, Beschluss und Nachtrag sind getrennte Fassungen. Genau eine Fassung gilt (`fassung.geltend`).
- Jede Fassung nennt in `textstand`, woraus ihre Werte stammen: Entwurf, Entwurf mit eingearbeiteten Änderungen, beschlossen oder Nachtrag.
- Werte aus einem Entwurf sind erst verwendbar, wenn die Änderungen eingearbeitet sind und die Gesamtbeträge mit § 1 der beschlossenen Satzung übereinstimmen. Sonst bleiben sie gesperrt, und die Differenz wird genannt. `baue_db.py` erzwingt das.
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

- Stehen einem Produkt mehrere Saalekreis-Produkte gegenüber, ist nur deren Summe vergleichbar.
- Halle ist kreisfrei und erfüllt auch Aufgaben, die im Landkreis die Gemeinden tragen. Trennt der Haushalt beides nicht sauber, gilt `nicht trennbar`, und der Wert bleibt gesperrt.
- Die Datenbank erzwingt: Haushalt 2026, Begründung immer, `verwendbar` nur auf Kreisebene und mit Stichtag, Ausnahme nur mit Prüfvermerk.

### 5 Verwendung
- Auswertungen lesen nur `v_vergleich` und `v_vergleich_kennzahl`. Diese Sichten enthalten keine gesperrten Werte.
- Im Text stehen immer Kreisname, Jahr, Wertart und Quelle.
- Externe Werte dienen nur dem Vergleich. Sie gehen nie als Zahl in Modell, Szenarien oder Abschlussrechnung des Saalekreises ein.
- Die Datenbank enthält Fakten und Zuordnungen, keine Bewertung. Aussagen zum Vergleich machen die Analysen.

### 6 Was die Daten hergeben
- **Landeszuweisungen prüfen:** Besondere Ergänzungszuweisungen nach §§ 9–11 FAG (Jugendhilfe, Schülerbeförderung, Kreisstraßen) buchen Saalekreis und Burgenlandkreis zentral bei den allgemeinen Zuweisungen (Produktgruppe 611), Anhalt-Bitterfeld im jeweiligen Produkt. Steht Konto 411* außerhalb von 611, bleibt der Zuschuss gesperrt. Dasselbe gilt für die Landesmittel zum SGB II (Konten 405200 und 405300): Anhalt-Bitterfeld bucht sie im Produkt 312101, Saalekreis und Burgenlandkreis in 611.
- **Geeignet:** Zuschuss, Aufwand und Ertrag je Aufgabe, je Einwohner oder je Fall, soweit freigegeben; Begründungen der Kreise aus dem Vorbericht.
- **Nicht geeignet:** Aussagen, dass ein Kreis eine Pflicht über- oder untererfüllt. Dafür fehlen Fallstruktur und Qualität.
- **Zuschuss nur vor gegen vor Verrechnung:** Verglichen wird Zeile 22 (`ergebnis_vor_ilv`) mit Zeile 22 des Saalekreises, nie Zeile 25. Ob ein Kreis sie hat und wie viel er verrechnet, steht in `gemeinsam/verrechnung.csv`.
- **Leistungsaufwand als Ersatz:** Fehlt der Zuschuss vor Verrechnung, gilt der Leistungsaufwand: Aufwand ohne Personal (Zeile 17 − Zeile 10), beim Salzlandkreis der im Vorbericht gedruckte Leistungsaufwand. Er wird nur mit derselben Größe des Saalekreises verglichen, nie mit einem Zuschuss.
- **Personal:** Steht es bei einem Kreis zentral statt im Produkt, bei beiden ohne Zeile 10 vergleichen.
- **Gebäudekosten:** Auch vor Verrechnung kann ein Kostenblock fehlen, wenn ein Kreis Gebäude zentral bucht (Anhalt-Bitterfeld). Dann bleibt der Wert gesperrt.
- **ÖPNV und Schülerbeförderung:** nur als Summe vergleichen (24111 und 54711). Schülererlöse stützen den ÖPNV, und jeder Kreis trennt beides anders.
- **Nicht einfach summieren:** Hat ein Produkt mehrere Gegenstücke, liefert `v_vergleich` es je Gegenstück einmal. Vor jeder Summe jedes Produkt nur einmal zählen.
- **Unterkunft und Heizung:** Der Leistungsaufwand nach § 22 SGB II hängt nicht von der Organisation des Jobcenters ab und darf verglichen werden, Konten gegen Konten: Saalekreis 546100 + 546110, Burgenlandkreis 546100 + 546110 + 546120, Mansfeld-Südharz 546100, Salzlandkreis Vorbericht S. 49. Der Produktwert bleibt gesperrt, den Zuschuss nur zwischen Optionskommunen vergleichen. Anhalt-Bitterfeld bleibt gesperrt.
- **Hilfen zur Erziehung:** nur als Gesamtsumme gegen 36331 + 36332 + 36341 + 36342 + 36343, Zeile 22 ohne Zeile 10. Die Kreise teilen die Hilfen verschieden auf. Genehmigte Ausnahmen sind Teilsummen: Wittenberg 363300 gegen 36331 + 36341 + 36343 (Zeile 22 mit Personal, weil es dort nicht getrennt gedruckt ist), Halle nach seiner Tabelle `zuordnung`. Sie nur einzeln gegen dieselbe Teilsumme des Saalekreises stellen, nie neben die Gesamtsummen der anderen Kreise.
- **Schulen:** gesperrt, solange offen ist, welche Schulkosten im Gebäudemanagement stehen.
- **Wohngeld:** Städte ab 20.000 Einwohnern bearbeiten es selbst (§ 3 Abs. 3 AllgZustVO-Kom). Bezugsgröße sind deshalb die Einwohner außerhalb dieser Städte, `gemeinsam/wohngeld_zustaendigkeit.csv`. Gesperrt, bis die Zuständigkeit der Städte amtlich belegt ist.
- **Überblick:** Welche Größen bei mindestens drei Kreisen passen, steht in `VERGLEICHBARKEIT.md`, die Ergebnisse in `auswertung/`.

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
4. Satzung im Plan gegen die beschlossene und veröffentlichte Satzung prüfen. Im Ratsinfo liegt als „Haushalt“ oft nur der Entwurf. Dann ist er die Basisfassung und der Beschluss die geltende.
5. `erfassen.py` im selben PR in `GENERATOREN` (`scripts/pruefen.py`) **vor** `baue_db.py` eintragen. Fehlen die PDFs, endet das Skript ohne Änderung mit Exit 0; sind PDF und Skript unverändert, ebenso.
6. PR mit Klasse `[A]` an P.

### Festlegungen
- **Vorzeichen:** Erträge und Aufwendungen positiv, auch wenn der Plan Aufwand negativ druckt. Salden: Überschuss +, Zuschuss −. Der Druck steht in `betrag_druck`, die Regel des Plans in `dokument.vorzeichen`.
- **Zeilen:** nach dem landeseinheitlichen Muster, `gemeinsam/positionen.csv`. Zeile 25 ist das Ergebnis nach interner Leistungsverrechnung. Weicht ein Plan ab, auf diese Nummern übertragen.
- **Konten:** `sachkonto` leer = Musterzeile. Druckt der Plan Konto und Unterkonten, beide erfassen: `unterkonto` leer = Konto, gefüllt = Unterkonto; gerechnet wird mit dem Konto. Ist dasselbe Konto mehrfach gedruckt, alle Zeilen mit `1`, `2` … nummerieren. Druckt der Plan keine Konten, entfallen sie.
- **Budgets:** `teilhaushalt` nimmt die oberste Gliederung auf, auch Budgets und Fachbereiche. `wert.th_nr` nur füllen, wenn ein Produkt in mehreren Budgets steht.
- **Nur Eckwerte je Produkt:** Druckt der Plan je Produkt nur Ertrag, Aufwand, Personal und Ergebnis, die Zeilen 9, 17, 10 und 25 füllen. Enthalten Ertrag und Aufwand schon interne Leistungen, bleiben 9 und 17 leer. Zeile 22 bleibt leer, die fehlenden Zeilen kommen in `luecke`. Gegen den Teilhaushalt geprüft werden die Zeilen, die alle seine Produkte haben.
- **Leistungen** unter dem Produkt: `ebene = 'leistung'`, Zuschuss in Zeile 25.
- **Änderungslisten und Nachträge:** in `aenderung` eintragen und bei der Fassung `basis_fassung` setzen. `baue_db.py` rechnet neue Ansätze und Summen selbst. Gedruckte neue Werte zusätzlich in `wert` erfassen, sie gehen vor und dienen der Gegenprobe.
- **Einwohner:** für alle Kreise Stand 31.12.2024 aus dem Statistischen Bericht A I, A II, A III „Bevölkerung der Gemeinden“, 2. Halbjahr 2024 (Fortschreibung auf Basis Zensus 2022), PDF-S. 9. Datei: `/mnt/project-files/vergleichskreise/gemeinsam/6A102_06_2024_A.pdf`. Der Stichtag ist der letzte Jahresstand vor dem Haushaltsjahr, der bei der Planung vorliegen konnte.
- **Kennzahlen:** `name_druck` und `definition_druck` wörtlich; die Zuordnung zu einer gemeinsamen Kennzahl nur in `kennzahl_norm`. Neue Codes bei T38 anfordern.
- **Keine Personennamen**, auch nicht aus Produktblättern oder Stellenplan: Das Repo ist öffentlich.
- **Reihenfolge:** zuerst die Themen mit Vorrang 1 aus `gemeinsam/themen.csv`, dann Personal, dann der Rest.

### Abfragen
```sql
ATTACH 'analysen/vergleichskreise/blk/vergleich_blk.sqlite' AS blk;
SELECT kreis, thema, bezeichnung, jahr, wertart, ergebnis_vor_ilv FROM blk.v_vergleich WHERE thema = 'HZE';
```
