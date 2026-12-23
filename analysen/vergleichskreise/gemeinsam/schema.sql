-- Vergleichskreise – gemeinsames Schema, Version 1 (T38, 23.12.2026), eingefroren
-- Eine SQLite-Datei je Kreis (<kuerzel>/vergleich_<kuerzel>.sqlite), überall gleiches Schema, unabhängig von db/haushalt*.sqlite.
-- Gefüllt wird nur über CSV: <kuerzel>/daten/<tabelle>.csv, Spaltennamen wie hier. Gebaut mit baue_db.py.
-- kreis: baue_db.py setzt für {KREIS} das Kürzel ein; die Datenbank nimmt keinen anderen Kreis an. In den CSV fehlt die Spalte.
-- Bezug ist nur der Haushalt 2026 (README Regel 3): haushaltsjahr ist fest 2026, Vergleichssichten zeigen nur den Ansatz 2026.
-- Grundsatz: jeder Wert mit dokument_id und pdf_seite. Eigene Zuordnungen stehen in eigenen Spalten, nie im Originalfeld.

PRAGMA foreign_keys = ON;

CREATE TABLE dokument (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    dokument_id     TEXT PRIMARY KEY,           -- z. B. 'BLK_HH2026_ENTWURF'
    haushaltsjahr   INTEGER NOT NULL,
    fassung         TEXT,                       -- siehe Tabelle fassung; leer bei Dokumenten ohne Planwerte
    art             TEXT NOT NULL,              -- 'Haushaltsplan','Band','Änderungsliste','Satzung','Genehmigung','Pressemitteilung','Statistik' …
    titel           TEXT NOT NULL,
    vorlage_nr      TEXT,
    stand_datum     TEXT,                       -- JJJJ-MM-TT
    datei           TEXT NOT NULL,              -- Repo-Pfad oder Pfad unter /mnt/project-files/
    sha256          TEXT NOT NULL,
    seiten          INTEGER NOT NULL,
    quelle_url      TEXT,
    vorzeichen      TEXT CHECK (vorzeichen IN ('Aufwand positiv','Aufwand negativ')),  -- wie gedruckt; nur bei Planwerten
    ist_stand       TEXT,                       -- Stand der Ist-Werte, z. B. 'vorläufig, 05.08.2025'
    vollstaendig    INTEGER NOT NULL DEFAULT 1 CHECK (vollstaendig IN (0,1)),
    hinweis         TEXT
);

-- Planfassungen. Genau eine hat geltend = 1: der genehmigte Hauptplan, nie ein Nachtrag.
CREATE TABLE fassung (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,              -- 'Entwurf','Beschluss','Neufassung','Nachtrag1' …
    rang            INTEGER NOT NULL,           -- zeitliche Reihenfolge
    geltend         INTEGER NOT NULL CHECK (geltend IN (0,1)),
    textstand       TEXT NOT NULL CHECK (textstand IN ('Entwurf','Entwurf mit eingearbeiteten Änderungen','beschlossen','Nachtrag')),  -- woraus die Werte stammen
    basis_fassung   TEXT,                       -- gesetzt, wenn die Fassung nur als Änderung zu einer anderen vorliegt
    beschluss_datum TEXT,
    aufsicht_status TEXT NOT NULL CHECK (aufsicht_status IN ('genehmigt','genehmigt mit Auflagen','beanstandet','offen','nicht erforderlich','nicht vorgelegt')),
    hinweis         TEXT,
    PRIMARY KEY (haushaltsjahr, fassung),
    CHECK (geltend = 0 OR (fassung NOT LIKE 'Nachtrag%' AND textstand <> 'Nachtrag'))
);

-- Festsetzungen der Haushaltssatzung (Kreisumlagesatz, Kreditermächtigung, VE, Höchstbetrag Liquiditätskredite …)
CREATE TABLE satzung (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,
    merkmal         TEXT NOT NULL,              -- die acht Gesamtbeträge aus § 1 genau wie in SATZUNG (baue_db.py), sonst frei
    wert            REAL,
    einheit         TEXT,                       -- 'EUR','%'
    wert_text       TEXT,                       -- Wortlaut, wenn kein Einzelwert
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL
);

-- Kommunalaufsicht: je Regelung eine Zeile
CREATE TABLE aufsicht (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,
    art             TEXT NOT NULL CHECK (art IN ('Genehmigung','Bedingung','Auflage','Haushaltssperre','Beanstandung','Frist','Feststellung')),
    text            TEXT NOT NULL,
    betrag_eur      REAL,
    frist           TEXT,
    datum           TEXT,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL
);

-- Einwohnerzahlen, die als Bezugsgröße dienen
CREATE TABLE einwohner (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    jahr            INTEGER NOT NULL,
    stichtag        TEXT NOT NULL,              -- JJJJ-MM-TT
    anzahl          INTEGER NOT NULL,
    altersgruppe    TEXT NOT NULL DEFAULT 'gesamt',
    basis           TEXT NOT NULL,              -- z. B. 'Zensus 2022','Zensus 2011','laut Plan ohne Angabe'
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL,
    PRIMARY KEY (stichtag, altersgruppe, basis)
);

-- Teilhaushalte bzw. Budgets (Anhalt-Bitterfeld) bzw. Fachbereiche (Halle): oberste Gliederung unter dem Gesamtplan
CREATE TABLE teilhaushalt (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    th_nr           TEXT NOT NULL,
    bezeichnung     TEXT NOT NULL,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL,
    PRIMARY KEY (haushaltsjahr, th_nr)
);

CREATE TABLE produkt (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    produkt_nr      TEXT NOT NULL,              -- nur Ziffern, z. B. '36330' oder '36330100'
    produkt_nr_druck TEXT NOT NULL,             -- wie gedruckt, z. B. '3.6.3.30'
    bezeichnung     TEXT NOT NULL,
    th_nr           TEXT NOT NULL,              -- steht ein Produkt in mehreren Budgets: je Budget eine Zeile
    thema           TEXT NOT NULL,              -- gemeinsame Aufgabe, eigene Zuordnung, Code aus gemeinsam/themen.csv
    zustaendig      TEXT,                       -- nur Amt/Bereich, KEINE Personennamen (Repo ist öffentlich)
    rechtsbindung_druck TEXT,                   -- Pflicht/freiwillig wörtlich laut Plan; leer = Plan sagt nichts dazu
    auftragsgrundlage TEXT,                     -- wörtlich
    beschreibung    TEXT,
    zielgruppe      TEXT,
    ziele           TEXT,
    leistungen      TEXT,
    erlaeuterung    TEXT,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL,
    pdf_seite_bis   INTEGER,
    PRIMARY KEY (haushaltsjahr, produkt_nr, th_nr)
);

-- Zentrale Faktentabelle. Eine Zeile = eine gedruckte Zahl (oder herkunft 'berechnet', siehe README „Änderungen“).
CREATE TABLE wert (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,
    plan            TEXT NOT NULL CHECK (plan IN ('Ergebnisplan','Finanzplan','Investition')),
    ebene           TEXT NOT NULL CHECK (ebene IN ('gesamt','teilhaushalt','produkt','leistung','massnahme')),
    schluessel      TEXT NOT NULL,              -- 'gesamt' | th_nr | produkt_nr | Leistungs-Nr. | Maßnahme-Nr.
    th_nr           TEXT NOT NULL DEFAULT '',   -- nur füllen, wenn das Produkt in mehreren Budgets steht
    zeile_nr        INTEGER NOT NULL,           -- Zeile nach Muster (gemeinsam/positionen.csv)
    sachkonto       TEXT NOT NULL DEFAULT '',   -- '' = Musterzeile, sonst Konto unter dieser Zeile
    unterkonto      TEXT NOT NULL DEFAULT '',   -- wenn ein Konto mehrfach gedruckt ist
    bezeichnung     TEXT NOT NULL,              -- wie gedruckt
    jahr            INTEGER NOT NULL,
    wertart         TEXT NOT NULL CHECK (wertart IN ('Ist','Ansatz','Finanzplanung','VE')),
    betrag_eur      REAL NOT NULL,              -- Erträge und Aufwendungen positiv; Salden: Überschuss +, Fehlbetrag/Zuschuss −
    betrag_druck    TEXT NOT NULL,              -- Ziffernfolge samt Vorzeichen wie gedruckt
    vorlaeufig      INTEGER NOT NULL DEFAULT 0 CHECK (vorlaeufig IN (0,1)),  -- Ist ohne festgestellten Jahresabschluss laut Plan
    herkunft        TEXT NOT NULL DEFAULT 'gedruckt' CHECK (herkunft IN ('gedruckt','berechnet')),
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL,
    druck_seite     TEXT,                       -- nur wenn abweichend von pdf_seite
    PRIMARY KEY (haushaltsjahr, fassung, plan, ebene, schluessel, th_nr, zeile_nr, sachkonto, unterkonto, jahr, wertart)
);
CREATE INDEX ix_wert ON wert(plan, ebene, schluessel, zeile_nr, jahr);

-- Änderungslisten und Nachträge: alter Ansatz, Änderung, neuer Ansatz
CREATE TABLE aenderung (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,              -- neue Fassung
    plan            TEXT NOT NULL,
    produkt_nr      TEXT NOT NULL,
    th_nr           TEXT NOT NULL DEFAULT '',
    zeile_nr        INTEGER NOT NULL,
    sachkonto       TEXT NOT NULL DEFAULT '',   -- '' = Änderung nur je Zeile gedruckt
    unterkonto      TEXT NOT NULL DEFAULT '',
    bezeichnung     TEXT,
    massnahme_nr    TEXT,
    jahr            INTEGER NOT NULL,
    wertart         TEXT NOT NULL,
    alt_eur         REAL,
    differenz_eur   REAL NOT NULL,
    neu_eur         REAL,
    begruendung     TEXT,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL
);

-- Gedruckte Erläuterungen zu einzelnen Zeilen eines Produkts oder Teilhaushalts (z. B. Abweichung zum Vorjahr)
CREATE TABLE erlaeuterung (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,
    ebene           TEXT NOT NULL,
    schluessel      TEXT NOT NULL,
    zeile_nr        INTEGER,
    jahr            INTEGER,
    betrag_eur      REAL,                       -- TEUR × 1.000
    text            TEXT NOT NULL,              -- wörtlich
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL
);

-- Kennzahlen, Fallzahlen, Mengen, Kostensätze (aus Produktblättern, Vorbericht, Anlagen)
CREATE TABLE kennzahl (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,
    produkt_nr      TEXT,                       -- leer, wenn nicht einem Produkt zugeordnet
    leistung_nr     TEXT,
    ziel_druck      TEXT,                       -- Ziel, zu dem die Kennzahl gehört
    name_druck      TEXT NOT NULL,
    definition_druck TEXT,                      -- Definition oder Fußnote, wörtlich
    einheit         TEXT NOT NULL,
    jahr            INTEGER NOT NULL,
    stichtag        TEXT,
    wertart         TEXT NOT NULL CHECK (wertart IN ('Ist','Plan','Prognose')),
    wert            REAL,                       -- leer, wenn die Angabe keine einzelne Zahl ist ('49-6-45')
    wert_druck      TEXT NOT NULL,
    kennzahl_norm   TEXT,                       -- eigene Zuordnung, Code aus gemeinsam/kennzahl_norm.csv
    fundort         TEXT NOT NULL CHECK (fundort IN ('Produktblatt','Vorbericht','Stellenplan','Anlage','Konsolidierungskonzept','Sonstiges')),
    kommunale_ebene TEXT NOT NULL CHECK (kommunale_ebene IN ('Kreis','Gemeinde','nicht trennbar')),
    bezugsgroesse   TEXT NOT NULL,              -- z. B. 'Einwohner gesamt','Einwohner 0–20', 'keine'
    bezug_stichtag  TEXT,                       -- Stichtag der Bezugsgröße; leer nur bei 'keine' oder wenn Plan nichts nennt
    vergleichsstatus TEXT NOT NULL DEFAULT 'gesperrt' CHECK (vergleichsstatus IN ('verwendbar','gesperrt','Ausnahme geprüft')),
    vergleich_begruendung TEXT NOT NULL,
    ausnahme_pruefung TEXT,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL,
    druck_seite     TEXT,
    CHECK (vergleichsstatus = 'gesperrt' OR jahr = 2026),
    CHECK (vergleichsstatus <> 'verwendbar' OR kommunale_ebene = 'Kreis'),
    CHECK (vergleichsstatus <> 'verwendbar' OR bezugsgroesse = 'keine' OR bezug_stichtag IS NOT NULL),
    CHECK (vergleichsstatus <> 'Ausnahme geprüft' OR ausnahme_pruefung IS NOT NULL)
);

-- Stellenplan
CREATE TABLE stelle (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,
    ebene           TEXT NOT NULL CHECK (ebene IN ('gesamt','teilhaushalt','produkt','bereich')),
    schluessel      TEXT NOT NULL,              -- 'gesamt' | th_nr | produkt_nr | Bereich (Amt, ASD …)
    gruppe          TEXT NOT NULL CHECK (gruppe IN ('Beamte','Arbeitnehmer','Nachwuchs','zusammen','Sonstige')),
    funktion        TEXT NOT NULL DEFAULT '',   -- '' = Summe; sonst Funktionsbezeichnung (keine Personennamen)
    bewertung       TEXT NOT NULL DEFAULT '',   -- '' = Summe; sonst Besoldungs-/Entgeltgruppe
    jahr            INTEGER NOT NULL,
    stellenart      TEXT NOT NULL CHECK (stellenart IN ('Soll','Ist besetzt')),
    stichtag        TEXT,
    anzahl          REAL NOT NULL,
    zeilentyp       TEXT NOT NULL CHECK (zeilentyp IN ('Detail','Summe gedruckt')),
    hinweis         TEXT,                       -- kw, ku, Erläuterung
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL
);

-- Texte des Vorberichts, wörtlich
CREATE TABLE textabschnitt (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    abschnitt_id    INTEGER PRIMARY KEY,
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    fassung         TEXT NOT NULL,
    quelle          TEXT NOT NULL,              -- 'Vorbericht','Vorbericht Stellenplan','Konsolidierungskonzept','Genehmigung'
    gliederung      TEXT,                       -- '3.1.3.4'
    titel           TEXT NOT NULL,
    text            TEXT NOT NULL,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    pdf_seite       INTEGER NOT NULL,
    pdf_seite_bis   INTEGER NOT NULL
);
CREATE TABLE textbezug (                        -- eigene Zuordnung Text → Produkt oder Thema
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    abschnitt_id    INTEGER NOT NULL REFERENCES textabschnitt(abschnitt_id),
    produkt_nr      TEXT,
    thema           TEXT                        -- Code aus gemeinsam/themen.csv
);

-- Zuordnung zu den Saalekreis-Produkten und Vergleichsstatus. Jedes Produkt braucht mindestens eine Zeile.
CREATE TABLE zuordnung (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    produkt_nr      TEXT NOT NULL,
    sk_produkt_nr   TEXT NOT NULL DEFAULT '',   -- Produkt aus gemeinsam/sk_produkte.csv; '' = kein Gegenstück
    abgrenzung      TEXT NOT NULL CHECK (abgrenzung IN ('gleich','überwiegend gleich','teilweise','kein Gegenstück','ungeprüft')),
    kommunale_ebene TEXT NOT NULL CHECK (kommunale_ebene IN ('Kreis','Gemeinde','nicht trennbar')),
    bezugsgroesse   TEXT NOT NULL,
    bezug_stichtag  TEXT,
    vergleichsstatus TEXT NOT NULL DEFAULT 'gesperrt' CHECK (vergleichsstatus IN ('verwendbar','gesperrt','Ausnahme geprüft')),
    begruendung     TEXT NOT NULL,
    ausnahme_pruefung TEXT,                     -- Pflicht bei 'Ausnahme geprüft': PR und Datum der Prüfung durch P
    PRIMARY KEY (haushaltsjahr, produkt_nr, sk_produkt_nr),
    CHECK (vergleichsstatus = 'gesperrt' OR abgrenzung NOT IN ('ungeprüft','kein Gegenstück')),
    CHECK (vergleichsstatus <> 'verwendbar' OR kommunale_ebene = 'Kreis'),
    CHECK (vergleichsstatus <> 'verwendbar' OR bezugsgroesse = 'keine' OR bezug_stichtag IS NOT NULL),
    CHECK (vergleichsstatus <> 'Ausnahme geprüft' OR ausnahme_pruefung IS NOT NULL)
);

-- Lücken ausdrücklich: ein fehlender Wert darf nie wie 0 aussehen
CREATE TABLE luecke (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    haushaltsjahr   INTEGER NOT NULL CHECK (haushaltsjahr = 2026),
    bereich         TEXT NOT NULL,              -- Tabelle oder Thema
    bezug           TEXT,
    art             TEXT NOT NULL CHECK (art IN ('nicht im Dokument','nicht lesbar','Dokument fehlt','noch nicht erfasst')),
    text            TEXT NOT NULL,
    dokument_id     TEXT,
    pdf_seite       INTEGER
);

-- Prüfungen: gedruckte Summe gegen berechnete Summe. Wird von baue_db.py gefüllt, zusätzlich eigene Zeilen per CSV möglich.
CREATE TABLE pruefung (
    kreis           TEXT NOT NULL DEFAULT '{KREIS}' CHECK (kreis = '{KREIS}'),
    pruef_art       TEXT NOT NULL,
    bezug           TEXT NOT NULL,
    gedruckt        REAL,
    berechnet       REAL,
    differenz       REAL,
    ergebnis        TEXT NOT NULL CHECK (ergebnis IN ('ok','Rundung','abweichung','erklärt')),
    erklaerung      TEXT,
    dokument_id     TEXT,
    pdf_seite       INTEGER
);

-- Zeilen der geltenden Fassung (füllt baue_db.py): Wert der geltenden Fassung, sonst unveränderter Wert der Basisfassung(en)
CREATE TABLE geltend (wert_rowid INTEGER PRIMARY KEY);
CREATE VIEW v_wert AS SELECT w.* FROM geltend g JOIN wert w ON w.rowid = g.wert_rowid;

-- Produktergebnis der geltenden Fassung in Kernzeilen, mit Vergleichsstatus (über alle Budgets eines Produkts)
-- Nicht gedruckte Zeilen sind 0, wenn der Plan je Produkt Einzelzeilen druckt, sonst NULL (Plan mit Eckwerten)
CREATE VIEW v_produkt AS
SELECT w.kreis, w.haushaltsjahr, w.schluessel AS produkt_nr,
       (SELECT MIN(p.bezeichnung) FROM produkt p WHERE p.haushaltsjahr = w.haushaltsjahr AND p.produkt_nr = w.schluessel) AS bezeichnung,
       (SELECT MIN(p.thema) FROM produkt p WHERE p.haushaltsjahr = w.haushaltsjahr AND p.produkt_nr = w.schluessel) AS thema,
       w.jahr, w.wertart, MAX(w.vorlaeufig) AS vorlaeufig,
       COALESCE(SUM(CASE WHEN w.zeile_nr = 9 THEN w.betrag_eur END), (SELECT 0 FROM wert e WHERE e.plan = 'Ergebnisplan' AND e.ebene = 'produkt' AND e.zeile_nr IN (1,2,3,4,5,6,7,8,11,12,13,14,15,16) LIMIT 1)) AS ertraege,
       COALESCE(SUM(CASE WHEN w.zeile_nr = 17 THEN w.betrag_eur END), (SELECT 0 FROM wert e WHERE e.plan = 'Ergebnisplan' AND e.ebene = 'produkt' AND e.zeile_nr IN (1,2,3,4,5,6,7,8,11,12,13,14,15,16) LIMIT 1)) AS aufwendungen,
       COALESCE(SUM(CASE WHEN w.zeile_nr = 10 THEN w.betrag_eur END), (SELECT 0 FROM wert e WHERE e.plan = 'Ergebnisplan' AND e.ebene = 'produkt' AND e.zeile_nr IN (1,2,3,4,5,6,7,8,11,12,13,14,15,16) LIMIT 1)) AS personalaufwand,
       SUM(CASE WHEN w.zeile_nr = 22 THEN w.betrag_eur END) AS ergebnis_vor_ilv,
       SUM(CASE WHEN w.zeile_nr = 25 THEN w.betrag_eur END) AS ergebnis_nach_ilv,
       CASE WHEN EXISTS (SELECT 1 FROM zuordnung z WHERE z.haushaltsjahr = w.haushaltsjahr AND z.produkt_nr = w.schluessel
                         AND z.vergleichsstatus = 'gesperrt') THEN 'gesperrt'
            ELSE (SELECT MIN(z.vergleichsstatus) FROM zuordnung z WHERE z.haushaltsjahr = w.haushaltsjahr AND z.produkt_nr = w.schluessel)
       END AS vergleichsstatus
FROM v_wert w
WHERE w.plan = 'Ergebnisplan' AND w.ebene = 'produkt' AND w.sachkonto = ''
GROUP BY w.haushaltsjahr, w.schluessel, w.jahr, w.wertart;

-- Nur für Vergleiche freigegebene Produkte (Ansatz 2026) und Kennzahlen 2026. Auswertungen lesen diese Sichten, nicht v_wert.
CREATE VIEW v_vergleich AS
SELECT v.*, z.sk_produkt_nr, z.abgrenzung, z.kommunale_ebene, z.bezugsgroesse, z.bezug_stichtag, z.begruendung
FROM v_produkt v JOIN zuordnung z ON z.haushaltsjahr = v.haushaltsjahr AND z.produkt_nr = v.produkt_nr
WHERE v.vergleichsstatus <> 'gesperrt' AND z.sk_produkt_nr <> '' AND v.jahr = 2026 AND v.wertart = 'Ansatz';
CREATE VIEW v_vergleich_kennzahl AS SELECT * FROM kennzahl WHERE vergleichsstatus <> 'gesperrt';
