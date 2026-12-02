-- Haushaltsmodell Landkreis Saalekreis – SQLite-Schema (Version 0.1)
-- Grundsatz: Jede Zahl ist über dokument_id + seite auf die Originalquelle rückführbar.

PRAGMA foreign_keys = ON;

-- Quelldokumente (Haushaltspläne, Nachträge, Jahresabschlüsse, Vorlagen)
CREATE TABLE IF NOT EXISTS dokument (
    dokument_id     TEXT PRIMARY KEY,          -- z. B. 'HH2026_T1', 'HH2027_T1_BV062'
    haushaltsjahr   INTEGER NOT NULL,
    stand           TEXT NOT NULL CHECK (stand IN
                      ('Entwurf','Beschluss','Nachtrag1','Nachtrag2','Jahresabschluss','Vorlage','Sonstiges')),
    titel           TEXT NOT NULL,
    vorlage_nr      TEXT,                      -- z. B. 'BV 062/2026'
    quelle_url      TEXT,                      -- Ratsinformationssystem / Drive
    datei           TEXT,                      -- Pfad im Repo (raw/pdf/...)
    sha256          TEXT,
    seiten          INTEGER,
    vollstaendig    INTEGER NOT NULL DEFAULT 1 -- 0 = nur Teilauszug (z. B. Drive-Text S. 1–80)
);

-- Seitentexte (für Volltextsuche und Belegstellen)
CREATE TABLE IF NOT EXISTS seite (
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER NOT NULL,
    text            TEXT NOT NULL,
    PRIMARY KEY (dokument_id, seite)
);

-- Organisatorische Gliederung: Budgets (Ämter) und Querbudgets, versioniert je Haushaltsjahr
CREATE TABLE IF NOT EXISTS budget (
    budget_kz       TEXT NOT NULL,             -- z. B. '07', '06-1', '99-1'
    haushaltsjahr   INTEGER NOT NULL,
    bezeichnung     TEXT NOT NULL,
    art             TEXT NOT NULL DEFAULT 'Fachbudget' CHECK (art IN ('Fachbudget','Querbudget')),
    PRIMARY KEY (budget_kz, haushaltsjahr)
);

-- Produkte nach Produktrahmen LSA, versioniert je Haushaltsjahr
CREATE TABLE IF NOT EXISTS produkt (
    produkt_nr      TEXT NOT NULL,             -- 5-stellig, z. B. '36331'
    haushaltsjahr   INTEGER NOT NULL,
    bezeichnung     TEXT NOT NULL,
    budget_kz       TEXT,
    produktgruppe   TEXT GENERATED ALWAYS AS (substr(produkt_nr,1,3)) VIRTUAL,
    produktbereich  TEXT GENERATED ALWAYS AS (substr(produkt_nr,1,2)) VIRTUAL,
    PRIMARY KEY (produkt_nr, haushaltsjahr)
);

-- Überleitung bei Umstrukturierungen (Produkt/Budget wechselt Nummer oder wird geteilt)
CREATE TABLE IF NOT EXISTS ueberleitung (
    ebene           TEXT NOT NULL CHECK (ebene IN ('produkt','budget')),
    alt_kz          TEXT NOT NULL,
    alt_jahr        INTEGER NOT NULL,
    neu_kz          TEXT NOT NULL,
    neu_jahr        INTEGER NOT NULL,
    anteil          REAL NOT NULL DEFAULT 1.0,
    begruendung     TEXT
);

-- Zentrale Faktentabelle: alle Beträge
CREATE TABLE IF NOT EXISTS wert (
    wert_id         INTEGER PRIMARY KEY,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,                   -- Belegstelle (NULL nur bei Altbeständen ohne Seitenbezug)
    ebene           TEXT NOT NULL CHECK (ebene IN ('gesamt','budget','produkt','konto','massnahme')),
    schluessel      TEXT NOT NULL,             -- z. B. Pos.-Nr., Budget-Kz., Produkt-Nr., Produkt.Sachkonto, Maßnahme-Nr.
    plan            TEXT NOT NULL CHECK (plan IN ('Ergebnisplan','Finanzplan','Investition','VE','Bilanz')),
    position        TEXT,                      -- Zeile des Plans, z. B. 'Transferaufwendungen', 'Erträge', 'Saldo'
    jahr            INTEGER NOT NULL,          -- Jahr, auf das sich der Betrag bezieht
    art             TEXT NOT NULL CHECK (art IN ('Ergebnis','Ansatz','Nachtrag','Finanzplanung','Hochrechnung')),
    betrag_eur      REAL NOT NULL,
    hinweis         TEXT
);
CREATE INDEX IF NOT EXISTS ix_wert_key ON wert(ebene, schluessel, jahr);

-- Stellenplan
CREATE TABLE IF NOT EXISTS stelle (
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,
    jahr            INTEGER NOT NULL,
    stellenart      TEXT NOT NULL,             -- 'Beamte', 'Beschäftigte', 'befristet haushaltsfinanziert', 'Projektstelle', ...
    organisation    TEXT,                      -- Amt/Budget, falls aufgeschlüsselt
    besoldung_eg    TEXT,                      -- Besoldungs-/Entgeltgruppe, falls aufgeschlüsselt
    anzahl          REAL NOT NULL,
    hinweis         TEXT
);

-- Nicht-monetäre Kennzahlen (Fallzahlen, Kosten je Fall, Schüler, Bedarfsgemeinschaften ...)
CREATE TABLE IF NOT EXISTS kennzahl (
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,
    produkt_nr      TEXT,
    kennzahl        TEXT NOT NULL,             -- z. B. 'Fallbestand ø stationäre Hilfe'
    jahr            INTEGER NOT NULL,
    art             TEXT NOT NULL,             -- 'Ist', 'Plan', 'Stichtag'
    wert            REAL NOT NULL,
    einheit         TEXT
);

-- Textebene: Vorbericht-Abschnitte und Erläuterungen
CREATE TABLE IF NOT EXISTS textabschnitt (
    abschnitt_id    INTEGER PRIMARY KEY,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite_von       INTEGER,
    titel           TEXT,
    text            TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS textabschnitt_bezug (
    abschnitt_id    INTEGER NOT NULL REFERENCES textabschnitt(abschnitt_id),
    ebene           TEXT NOT NULL,             -- 'budget' | 'produkt' | 'konto'
    schluessel      TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS textsuche USING fts5(titel, text, content='textabschnitt', content_rowid='abschnitt_id');

-- Aufgabencharakter: Pflicht vs. freiwillig (eigene, begründete Einstufung – nicht Teil des Haushaltsplans!)
CREATE TABLE IF NOT EXISTS aufgabenart (
    ebene           TEXT NOT NULL CHECK (ebene IN ('produkt','konto','massnahme')),
    schluessel      TEXT NOT NULL,             -- Produkt-Nr. oder Produkt.Sachkonto
    gueltig_ab      INTEGER NOT NULL DEFAULT 2000,
    kategorie       TEXT NOT NULL CHECK (kategorie IN (
                      'Pflicht_uebertragen',      -- übertragener Wirkungskreis / Weisungsaufgabe
                      'Pflicht_eigen_gebunden',   -- pflichtige Selbstverwaltung, Leistung rechtlich determiniert
                      'Pflicht_eigen_gestaltbar', -- Ob vorgegeben, Wie/Standard gestaltbar
                      'freiwillig',
                      'ungeklaert')),
    rechtsgrundlage TEXT,                      -- z. B. '§ 27 SGB VIII', '§ 11 SGB VIII i. V. m. § 79'
    begruendung     TEXT,
    quelle          TEXT,                      -- Fundstelle der Einstufung (Vorbericht-Zitat, Gesetz, Kommentar)
    PRIMARY KEY (ebene, schluessel, gueltig_ab)
);

-- Prüfprotokoll: Plausibilitätsprüfungen und offene Fragen
CREATE TABLE IF NOT EXISTS pruefung (
    pruefung_id     INTEGER PRIMARY KEY,
    bezug           TEXT NOT NULL,
    befund          TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'offen' CHECK (status IN ('offen','geklaert','verworfen')),
    erstellt        TEXT NOT NULL DEFAULT (date('now'))
);
