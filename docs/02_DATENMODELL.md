# 02 – Datenmodell

> **Leitdokument.** Technische Wahrheit ist `db/schema.sql`; dieses Dokument erklärt Zweck und Regeln.
> Schemaänderungen nur mit Eintrag in `03_ENTSCHEIDUNGEN.md`.

## Grundidee
Ein Haushaltsplan enthält je Position mehrere Jahre (Ergebnis Vorvorjahr, Ansatz Vorjahr, Ansatz, Finanzplanung +1…+3).
Jeder Plan ist ein **Planstand**. Werden die Pläne mehrerer Jahre übereinandergelegt, entsteht für jedes Jahr eine Kette von
Planständen bis zum Ist → daraus lässt sich die Planungstreue messen.

## Tabellen
| Tabelle | Zweck |
|---|---|
| `dokument` | Quelle (Jahr, Stand: Entwurf/Beschluss/Nachtrag/Jahresabschluss/Vorlage, URL, Datei, Prüfsumme, `vollstaendig`) |
| `seite` | Seitentexte – Belegstellen und Volltext |
| `budget`, `produkt` | Gliederung je Haushaltsjahr (Budgets = Ämter/Querbudgets; Produkte nach Produktrahmen LSA) |
| `ueberleitung` | Umnummerierungen/Teilungen über die Jahre |
| `wert` | **Zentrale Faktentabelle**: Ebene (gesamt/budget/produkt/konto/massnahme) × Schlüssel × Plan × Position × Jahr × Art × Betrag + Beleg |
| `stelle` | Stellenplan (Übersicht und Detail) |
| `kennzahl` | Nicht-monetäre Kennzahlen (Fallzahlen, Kosten je Fall …) |
| `textabschnitt` (+ `textsuche`, `textabschnitt_bezug`) | Vorbericht-/Erläuterungstexte mit Bezug zu Budget/Produkt, Volltextsuche (FTS5) |
| `aufgabenart` | **Eigene Einstufung** Pflicht/freiwillig mit Rechtsgrundlage, Begründung, Quelle |
| `pruefung` | Plausibilitätsbefunde und offene Fragen |

## Einstufung `aufgabenart.kategorie`
| Kategorie | Bedeutung | Beispiel |
|---|---|---|
| `Pflicht_uebertragen` | übertragener Wirkungskreis / Weisungsaufgabe, Landkreis führt aus | Kfz-Zulassung, Lebensmittelüberwachung |
| `Pflicht_eigen_gebunden` | pflichtige Selbstverwaltungsaufgabe, Leistung rechtlich determiniert (Rechtsanspruch) | Hilfen zur Erziehung § 27 SGB VIII |
| `Pflicht_eigen_gestaltbar` | Ob vorgegeben, Umfang/Standard/Form gestaltbar | Jugendarbeit § 11 SGB VIII, Schulträgeraufgaben (Ausstattung), ÖPNV-Angebot |
| `freiwillig` | keine Rechtspflicht | Zuschüsse an Vereine, Museen, Tourismus, Bürgerbeteiligung |
| `ungeklaert` | Einstufung offen | – |

Die Einstufung ist eine **begründete Annahme**, keine Tatsache aus dem Haushaltsplan, und wird in Auswertungen als solche gekennzeichnet.

## Konventionen
- Beträge in **EUR** (TEUR aus Quellen × 1.000), Aufwand positiv; Saldo/Zuschussbedarf mit Vorzeichen wie in der Quelle.
- `jahr` = Jahr, auf das sich der Betrag bezieht; `dokument_id` = Planstand.
- Produkt-Nr. 5-stellig; Budget-Kennung wie im Plan (`07`, `06-1`, `99-1`).
