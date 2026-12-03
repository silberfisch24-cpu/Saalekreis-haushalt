-- Haushaltsmodell Landkreis Saalekreis – SQLite-Schema (Version 0.2, mehrjahresfähig)
-- Grundsatz: Jede Zahl ist über dokument_id + seite auf die Originalquelle rückführbar.
-- Mehrjahresfähigkeit: Jeder Wert trägt das Haushaltsjahr des Plans (planjahr) und den Planstand
-- (Entwurf / Beschlussvorlage / Beschluss / Nachtrag / Jahresabschluss). So können später die Pläne 2024–2026
-- (und 2020–2023) ohne Schemaänderung ergänzt und Planstände desselben Jahres verglichen werden.

PRAGMA foreign_keys = ON;

-- Quelldokumente (Haushaltspläne, Nachträge, Jahresabschlüsse, Vorlagen und deren Anlagen)
CREATE TABLE IF NOT EXISTS dokument (
    dokument_id     TEXT PRIMARY KEY,          -- z. B. 'HH2027_T1' (Teil I zur BV 062/2026)
    haushaltsjahr   INTEGER NOT NULL,
    stand           TEXT NOT NULL CHECK (stand IN
                      ('Entwurf','Beschlussvorlage','Beschluss','Nachtrag1','Nachtrag2','Jahresabschluss','Vorlage','Sonstiges')),
    dokumentart     TEXT,                      -- 'HH-Plan Teil I', 'HH-Plan Teil II', 'Vorlage', 'Anlage 2' ...
    titel           TEXT NOT NULL,
    vorlage_nr      TEXT,                      -- z. B. 'BV 062/2026'
    sitzung         TEXT,                      -- z. B. 'Kreistag 09.12.2026'
    quelle_url      TEXT,
    datei           TEXT,                      -- Pfad im Repo (raw/pdf/...)
    sha256          TEXT,
    seiten          INTEGER,
    textebene       TEXT CHECK (textebene IN ('pdf','teilweise','scan','text')),
    vollstaendig    INTEGER NOT NULL DEFAULT 1, -- 0 = nur Teilauszug
    geladen         INTEGER NOT NULL DEFAULT 1, -- 0 = nur registriert (Vorjahre: Datenaufnahme noch nicht freigegeben)
    hinweis         TEXT
);

-- Seitentexte (Belegstellen, Volltextsuche). verfahren: 'pdfplumber' oder 'ocr-tesseract' (Hilfsfassung)
CREATE TABLE IF NOT EXISTS seite (
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER NOT NULL,
    verfahren       TEXT NOT NULL DEFAULT 'pdfplumber',
    text            TEXT NOT NULL,
    PRIMARY KEY (dokument_id, seite, verfahren)
);
CREATE VIRTUAL TABLE IF NOT EXISTS seitensuche USING fts5(text, content='seite', content_rowid='rowid');

-- Organisatorische Gliederung, versioniert je Haushaltsjahr
CREATE TABLE IF NOT EXISTS budget (
    budget_kz       TEXT NOT NULL,             -- Teilhaushalt '01'…'10'; Querbudgets wie '06-1', '99-7'
    haushaltsjahr   INTEGER NOT NULL,
    bezeichnung     TEXT NOT NULL,
    art             TEXT NOT NULL DEFAULT 'Fachbudget' CHECK (art IN ('Fachbudget','Berechtigungsbudget','Querbudget')),
    zuordnung_roh   TEXT,                      -- Berechtigungs-/Querbudgets: Zuordnungsangabe wörtlich lt. Druck
    dokument_id     TEXT REFERENCES dokument(dokument_id),
    seite           INTEGER,
    PRIMARY KEY (budget_kz, haushaltsjahr, art)  -- '07' ist Teilhaushalt UND Berechtigungsbudget (Jugendamt)
);

-- Ämter/Stabsstellen = Berechtigungsbudgets (Teil I „Berechtigungsbudgets“) → Produkte.
-- Ein Produkt kann mehreren Ämtern zugeordnet sein (z. B. Schulen: 04-1 Bildung und 04-2 Bildung – Bau);
-- Summen je Amt dürfen daher nicht zu einer Gesamtsumme addiert werden.
CREATE TABLE IF NOT EXISTS budget_produkt (
    budget_kz       TEXT NOT NULL,             -- '02-1', '07', '99-4' …
    haushaltsjahr   INTEGER NOT NULL,
    produkt_nr      TEXT NOT NULL,
    muster          TEXT,                      -- Angabe im Druck: Produkt '11141' oder Produktgruppe '216'
    dokument_id     TEXT REFERENCES dokument(dokument_id),
    seite           INTEGER,
    hinweis         TEXT,
    PRIMARY KEY (budget_kz, haushaltsjahr, produkt_nr)
);

CREATE TABLE IF NOT EXISTS produkt (
    produkt_nr      TEXT NOT NULL,             -- 5-stellig, z. B. '36331'
    haushaltsjahr   INTEGER NOT NULL,
    bezeichnung     TEXT NOT NULL,
    budget_kz       TEXT,
    produktgruppe   TEXT GENERATED ALWAYS AS (substr(produkt_nr,1,3)) VIRTUAL,
    produktbereich  TEXT GENERATED ALWAYS AS (substr(produkt_nr,1,2)) VIRTUAL,
    verantwortung   TEXT,                      -- lt. Produktblatt
    personaleinsatz_vbe REAL,                  -- lt. Produktblatt (VbE)
    rechtsbindungsgrad TEXT,                   -- Angabe des Haushaltsplans (Fakt), z. B. '100 % Pflichtaufgabe im eigenen Wirkungskreis'
    dokument_id     TEXT REFERENCES dokument(dokument_id),
    seite_von       INTEGER,
    seite_bis       INTEGER,
    PRIMARY KEY (produkt_nr, haushaltsjahr)
);

-- Sachkonten (Kontenplan je Haushaltsjahr, Bezeichnung wie gedruckt)
CREATE TABLE IF NOT EXISTS konto (
    sachkonto       TEXT NOT NULL,
    haushaltsjahr   INTEGER NOT NULL,
    bezeichnung     TEXT NOT NULL,
    PRIMARY KEY (sachkonto, haushaltsjahr)
);

-- Überleitung bei Umstrukturierungen (Produkt/Budget wechselt Nummer oder wird geteilt) – für Mehrjahresvergleich
CREATE TABLE IF NOT EXISTS ueberleitung (
    ebene           TEXT NOT NULL CHECK (ebene IN ('produkt','budget','konto')),
    alt_kz          TEXT NOT NULL,
    alt_jahr        INTEGER NOT NULL,
    neu_kz          TEXT NOT NULL,
    neu_jahr        INTEGER NOT NULL,
    anteil          REAL NOT NULL DEFAULT 1.0,
    begruendung     TEXT
);

-- Zeilen tabellarischer Anlagen (Zuschüsse, Erhaltung, Investitionsprogramm, VE-Übersicht, Rücklagen …)
CREATE TABLE IF NOT EXISTS anlage_zeile (
    zeile_id        INTEGER PRIMARY KEY,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER NOT NULL,
    anlage          TEXT NOT NULL,             -- 'Anl1_Zuschuesse', 'Anl3_Investitionen', 'VE_Uebersicht' …
    kontext         TEXT,                      -- übergeordnete Zeile (Objekt/Projekt/Teilhaushalt)
    bezeichnung     TEXT,
    bemerkung       TEXT,
    produkt_nr      TEXT,
    sachkonto       TEXT,
    massnahme_nr    TEXT,
    zeilentyp       TEXT NOT NULL DEFAULT 'Detail' CHECK (zeilentyp IN ('Detail','Summe','Nachrichtlich'))
);

-- Zentrale Faktentabelle: alle Beträge
CREATE TABLE IF NOT EXISTS wert (
    wert_id         INTEGER PRIMARY KEY,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,                   -- Belegstelle (Pflicht bei allen Werten ab v0.2)
    planjahr        INTEGER NOT NULL,          -- Haushaltsjahr des Plans, aus dem der Wert stammt
    planstand       TEXT NOT NULL,             -- 'Entwurf','Beschlussvorlage','Beschluss','Nachtrag1',…,'Jahresabschluss'
    ebene           TEXT NOT NULL CHECK (ebene IN ('gesamt','budget','produkt','konto','massnahme')),
    schluessel      TEXT NOT NULL,             -- 'gesamt' | Budget-Kz | Produkt-Nr | Produkt.Sachkonto | Maßnahme
    budget_kz       TEXT,
    produkt_nr      TEXT,
    sachkonto       TEXT,
    massnahme_nr    TEXT,
    plan            TEXT NOT NULL CHECK (plan IN ('Ergebnisplan','Finanzplan','Investition','VE','Erhaltung','Zuschuss','Bilanz')),
    bereich         TEXT,                      -- Finanzplan: 'lfd' | 'inv' | 'fin' | 'bestand'
    zeile_nr        INTEGER,                   -- Zeilennummer im Plan-Schema (Ergebnisplan 1–25, Finanzplan …)
    position        TEXT,                      -- Zeilenbezeichnung wie gedruckt
    jahr            INTEGER NOT NULL,          -- Jahr, auf das sich der Betrag bezieht
    art             TEXT NOT NULL CHECK (art IN ('Ergebnis','Ansatz','Nachtrag','Finanzplanung','Hochrechnung','Fälligkeit','Bestand')),
    betrag_eur      REAL NOT NULL,
    anlage_zeile_id INTEGER REFERENCES anlage_zeile(zeile_id),
    hinweis         TEXT
);
CREATE INDEX IF NOT EXISTS ix_wert_key ON wert(ebene, schluessel, jahr);
CREATE INDEX IF NOT EXISTS ix_wert_plan ON wert(planjahr, planstand, plan, ebene);
CREATE INDEX IF NOT EXISTS ix_wert_produkt ON wert(produkt_nr, sachkonto);

-- Stellenplan (eine Zeile je gedruckter Stellenplanzeile und Kennzahl: Soll Planjahr, Soll Vorjahr, Ist-Besetzung)
CREATE TABLE IF NOT EXISTS stelle (
    stelle_id       INTEGER PRIMARY KEY,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,
    planjahr        INTEGER,
    planstand       TEXT,
    jahr            INTEGER NOT NULL,
    art             TEXT NOT NULL DEFAULT 'Soll' CHECK (art IN ('Soll','Ist-Besetzung','Übersicht')),
    stichtag        TEXT,                      -- bei Ist-Besetzung, z. B. '30.06.2026'
    bereich         TEXT,                      -- 'Kernverwaltung','Sondervermögen','Teilplan','Nachwuchs','Vorbericht'
    stellenart      TEXT NOT NULL,             -- 'Beamte','Arbeitnehmer','Nachwuchskräfte','Projektstellen','Befristete Stellen',…
    organisation    TEXT,                      -- Produkt-Nr. bei Teilplänen
    organisation_bez TEXT,
    gruppe          TEXT,                      -- Laufbahngruppe / Tarifbereich
    funktion        TEXT,
    besoldung_eg    TEXT,
    anzahl          REAL NOT NULL,
    befristet_bis   TEXT,
    zeilentyp       TEXT NOT NULL DEFAULT 'Detail' CHECK (zeilentyp IN ('Detail','Summe')),
    hinweis         TEXT                       -- Erläuterung (Sp. 6), z. B. 'KU', 'KW'
);

-- Nicht-monetäre und abgeleitete Kennzahlen (Grund-/Kennzahlen der Produktblätter; Zeitreihen des Vorberichts
-- mit produkt_nr NULL und tabelle 'Vorbericht …', z. B. Stellenübersicht 2022–2027)
CREATE TABLE IF NOT EXISTS kennzahl (
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,
    planjahr        INTEGER,
    planstand       TEXT,
    produkt_nr      TEXT,
    tabelle         TEXT,                      -- 'Grundzahlen' | 'Kennzahlen'
    spalte          INTEGER,                   -- Spaltenposition im Druck (bei Kopf-Druckfehlern maßgeblich)
    kennzahl        TEXT NOT NULL,
    jahr            INTEGER NOT NULL,
    art             TEXT NOT NULL,             -- 'Ergebnis','Plan' (mit * = Jahr aus Nachbarspalte abgeleitet)
    wert            REAL NOT NULL,
    einheit         TEXT,
    roh             TEXT
);

-- Daten der kreisangehörigen Gemeinden (Anlage 3 zur BV: Abwägung Kreisumlage)
CREATE TABLE IF NOT EXISTS gemeinde_wert (
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,
    gemeinde        TEXT NOT NULL,
    merkmal         TEXT NOT NULL,
    jahr            INTEGER NOT NULL,
    art             TEXT NOT NULL,             -- 'Ist' | 'Plan'
    wert            REAL NOT NULL,
    einheit         TEXT NOT NULL DEFAULT 'TEUR',
    roh             TEXT,
    hinweis         TEXT
);

-- Änderungsliste zwischen zwei Planständen (z. B. Anlage 2 zur BV: Entwurf → Beschlussvorlage)
CREATE TABLE IF NOT EXISTS planaenderung (
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite           INTEGER,
    planjahr        INTEGER NOT NULL,
    stand_alt       TEXT NOT NULL,
    stand_neu       TEXT NOT NULL,
    abschnitt       TEXT,                      -- 'Ergebnisplan','Investitionsplan','Finanzierungstätigkeit'
    teil            TEXT,                      -- 'Erträge','Aufwendungen','Einzahlungen','Auszahlungen','VE'
    budget_kz       TEXT,
    produkt_nr      TEXT,
    sachkonto       TEXT,
    massnahme_nr    TEXT,
    erlaeuterung    TEXT,
    betrag_alt      REAL,
    betrag_neu      REAL,
    differenz       REAL,
    zeilentyp       TEXT NOT NULL DEFAULT 'Detail'
);

-- Textebene: Produktinformationen, Vorbericht-Abschnitte, Erläuterungen
CREATE TABLE IF NOT EXISTS textabschnitt (
    abschnitt_id    INTEGER PRIMARY KEY,
    dokument_id     TEXT NOT NULL REFERENCES dokument(dokument_id),
    seite_von       INTEGER,
    seite_bis       INTEGER,
    art             TEXT,                      -- 'Produktinfo' | 'Vorbericht' | …
    titel           TEXT,
    text            TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS textabschnitt_bezug (
    abschnitt_id    INTEGER NOT NULL REFERENCES textabschnitt(abschnitt_id),
    ebene           TEXT NOT NULL,
    schluessel      TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS textsuche USING fts5(titel, text, content='textabschnitt', content_rowid='abschnitt_id');

-- Aufgabencharakter: Pflicht vs. freiwillig (eigene, begründete Einstufung – nicht Teil des Haushaltsplans!)
CREATE TABLE IF NOT EXISTS aufgabenart (
    ebene           TEXT NOT NULL CHECK (ebene IN ('produkt','konto','massnahme')),
    schluessel      TEXT NOT NULL,
    gueltig_ab      INTEGER NOT NULL DEFAULT 2000,
    kategorie       TEXT NOT NULL CHECK (kategorie IN (
                      'Pflicht_uebertragen','Pflicht_eigen_gebunden','Pflicht_eigen_gestaltbar','freiwillig','ungeklaert')),
    rechtsgrundlage TEXT,
    begruendung     TEXT,
    quelle          TEXT,
    PRIMARY KEY (ebene, schluessel, gueltig_ab)
);

-- Prüfprotokoll: automatische Plausibilitätsprüfungen und offene Befunde
CREATE TABLE IF NOT EXISTS pruefung (
    pruefung_id     INTEGER PRIMARY KEY,
    pruef_art       TEXT NOT NULL DEFAULT 'Befund',  -- 'Summenprüfung' | 'Abgleich' | 'Befund' | 'Druckfehler'
    bezug           TEXT NOT NULL,
    dokument_id     TEXT,
    seite           INTEGER,
    befund          TEXT NOT NULL,
    ergebnis        TEXT,                      -- 'ok' | 'abweichung'
    status          TEXT NOT NULL DEFAULT 'offen' CHECK (status IN ('offen','geklaert','verworfen')),
    erstellt        TEXT NOT NULL DEFAULT (date('now'))
);

-- Komfortsichten
CREATE VIEW IF NOT EXISTS v_ergebnisplan_gesamt AS
    SELECT planjahr, planstand, zeile_nr, position, jahr, art, betrag_eur, dokument_id, seite
    FROM wert WHERE plan = 'Ergebnisplan' AND ebene = 'gesamt';
CREATE VIEW IF NOT EXISTS v_produkt_ergebnis AS
    SELECT w.planjahr, w.planstand, w.budget_kz, w.produkt_nr, p.bezeichnung, w.jahr, w.art,
           SUM(CASE WHEN w.zeile_nr = 9 THEN w.betrag_eur END)  AS ordentliche_ertraege,
           SUM(CASE WHEN w.zeile_nr = 17 THEN w.betrag_eur END) AS ordentliche_aufwendungen,
           SUM(CASE WHEN w.zeile_nr = 25 THEN w.betrag_eur END) AS ergebnis_nach_ilv
    FROM wert w LEFT JOIN produkt p ON p.produkt_nr = w.produkt_nr AND p.haushaltsjahr = w.planjahr
    WHERE w.plan = 'Ergebnisplan' AND w.ebene = 'produkt'
    GROUP BY w.planjahr, w.planstand, w.budget_kz, w.produkt_nr, w.jahr, w.art;
CREATE VIEW IF NOT EXISTS v_stellen_produkt AS
    SELECT planjahr, organisation AS produkt_nr, organisation_bez, stellenart, jahr, art, SUM(anzahl) AS stellen
    FROM stelle WHERE bereich = 'Teilplan' AND zeilentyp = 'Detail'
    GROUP BY planjahr, organisation, stellenart, jahr, art;

-- Amt (Berechtigungsbudget) × Produkt: Ergebnisplan-Kernzeilen über alle Vergleichsspalten
CREATE VIEW IF NOT EXISTS v_amt_produkt_ergebnis AS
    SELECT b.budget_kz AS amt_kz, b.bezeichnung AS amt, v.*
    FROM budget b JOIN budget_produkt bp ON bp.budget_kz = b.budget_kz AND bp.haushaltsjahr = b.haushaltsjahr
    JOIN v_produkt_ergebnis v ON v.produkt_nr = bp.produkt_nr AND v.planjahr = b.haushaltsjahr
    WHERE b.art = 'Berechtigungsbudget';
-- Amt: Summe der zugeordneten Produkte je Jahr/Spalte (Mehrfachzuordnungen → nicht über Ämter addieren!)
CREATE VIEW IF NOT EXISTS v_amt_ergebnis AS
    SELECT planjahr, planstand, amt_kz, amt, jahr, art, COUNT(*) AS produkte,
           SUM(ordentliche_ertraege) AS ordentliche_ertraege, SUM(ordentliche_aufwendungen) AS ordentliche_aufwendungen,
           SUM(ergebnis_nach_ilv) AS ergebnis_nach_ilv
    FROM v_amt_produkt_ergebnis GROUP BY planjahr, planstand, amt_kz, amt, jahr, art;
-- Amt: Stellen lt. Teilstellenplänen der zugeordneten Produkte
CREATE VIEW IF NOT EXISTS v_amt_stellen AS
    SELECT b.haushaltsjahr AS planjahr, b.budget_kz AS amt_kz, b.bezeichnung AS amt, s.stellenart, s.jahr, s.art,
           ROUND(SUM(s.stellen), 3) AS stellen
    FROM budget b JOIN budget_produkt bp ON bp.budget_kz = b.budget_kz AND bp.haushaltsjahr = b.haushaltsjahr
    JOIN v_stellen_produkt s ON s.produkt_nr = bp.produkt_nr AND s.planjahr = b.haushaltsjahr
    WHERE b.art = 'Berechtigungsbudget'
    GROUP BY b.haushaltsjahr, b.budget_kz, b.bezeichnung, s.stellenart, s.jahr, s.art;

-- Objektsuche: Produkte, Sachkonten, Ämter/Budgets, Maßnahmen und Anlagenzeilen über einen Suchindex
-- (typ, schluessel, bezeichnung, text); Seitentexte: seitensuche, Produktinformationen: textsuche
CREATE TABLE IF NOT EXISTS suchobjekt (
    objekt_id       INTEGER PRIMARY KEY,
    haushaltsjahr   INTEGER NOT NULL,
    typ             TEXT NOT NULL,             -- 'Produkt' | 'Sachkonto' | 'Amt' | 'Teilhaushalt' | 'Querbudget' | 'Maßnahme' | 'Anlagenzeile'
    schluessel      TEXT NOT NULL,
    bezeichnung     TEXT,
    text            TEXT,
    dokument_id     TEXT,
    seite           INTEGER
);
CREATE VIRTUAL TABLE IF NOT EXISTS objektsuche USING fts5(typ, schluessel, bezeichnung, text,
    content='suchobjekt', content_rowid='objekt_id', tokenize="unicode61 remove_diacritics 2");
