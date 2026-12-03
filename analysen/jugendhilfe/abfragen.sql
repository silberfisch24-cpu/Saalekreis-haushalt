-- T3 Jugendhilfe – Abfragen auf db/haushalt.sqlite (HH 2027, Planstand „Vorlage“, BV 062/2026)
-- Jede Abfrage liefert dokument_id und seite als Beleg. Aufruf über auswertung.py (liest die Blöcke nach „-- name:“)
-- oder einzeln in einem SQLite-Werkzeug. Jahre: 2025 Ergebnis, 2026 Ansatz, 2027 Ansatz, 2028–2030 Finanzplanung.

-- name: teilhaushalt_07
-- Teilergebnisplan Teilhaushalt 07 Jugend, Kernzeilen (Erträge, Personal, Transfer, Aufwendungen, Ergebnis)
SELECT zeile_nr, position, jahr, art, betrag_eur, dokument_id, seite
FROM wert
WHERE planstand = 'Vorlage' AND plan = 'Ergebnisplan' AND ebene = 'budget' AND schluessel = '07'
  AND zeile_nr IN (2, 5, 9, 10, 12, 13, 17, 25)
ORDER BY zeile_nr, jahr;

-- name: produkte_07
-- Produkte des Teilhaushalts 07 mit Erträgen (Z. 9), Aufwendungen (Z. 17), Personal (Z. 10), Ergebnis (Z. 25)
SELECT w.produkt_nr, p.bezeichnung, w.zeile_nr, w.jahr, w.art, w.betrag_eur, w.dokument_id, w.seite
FROM wert w JOIN produkt p ON p.produkt_nr = w.produkt_nr AND p.haushaltsjahr = w.planjahr
WHERE w.planstand = 'Vorlage' AND w.plan = 'Ergebnisplan' AND w.ebene = 'produkt' AND p.budget_kz = '07'
  AND w.zeile_nr IN (9, 10, 17, 25)
ORDER BY w.produkt_nr, w.zeile_nr, w.jahr;

-- name: produktblatt_07
-- Produktblätter: Rechtsbindungsgrad lt. Plan (Fakt), VbE, Seiten
SELECT produkt_nr, bezeichnung, personaleinsatz_vbe, rechtsbindungsgrad, dokument_id, seite_von, seite_bis
FROM produkt WHERE haushaltsjahr = 2027 AND budget_kz = '07' ORDER BY produkt_nr;

-- name: kennzahlen_07
-- Grund- und Kennzahlen der Produktblätter Budget 07 (Fallzahlen, Aufwand je Hilfeart, Kosten je Fall).
-- spalte 1–6 = Ergebnis 2025, Plan 2026 … Plan 2030 (maßgeblich bei Kopf-Druckfehlern, z. B. S. 649)
SELECT k.produkt_nr, k.tabelle, k.kennzahl, k.spalte, k.jahr, k.art, k.wert, k.einheit, k.roh, k.dokument_id, k.seite
FROM kennzahl k JOIN produkt p ON p.produkt_nr = k.produkt_nr AND p.haushaltsjahr = k.planjahr
WHERE k.planstand = 'Vorlage' AND p.budget_kz = '07'
ORDER BY k.produkt_nr, k.kennzahl, k.spalte;

-- name: konten_hilfen
-- Sachkonten der Hilfeprodukte (HzE, junge Volljährige, Inobhutnahme, Eingliederungshilfe, UMA): Transferaufwand
-- (533xxx soziale Leistungen) und Erstattungen/Kostenbeiträge (42xxxx, 448xxx)
SELECT produkt_nr, sachkonto, position, jahr, art, betrag_eur, dokument_id, seite
FROM wert
WHERE planstand = 'Vorlage' AND plan = 'Ergebnisplan' AND ebene = 'konto'
  AND produkt_nr IN ('36321', '36331', '36332', '36341', '36342', '36343')
  AND (sachkonto LIKE '533%' OR sachkonto LIKE '42%' OR sachkonto LIKE '448%' OR sachkonto LIKE '414%')
ORDER BY produkt_nr, sachkonto, jahr;

-- name: konten_kita
-- Produkt 36111 Kindertagesbetreuung: Konten ab 100 TEUR in mindestens einem Jahr
SELECT produkt_nr, sachkonto, position, jahr, art, betrag_eur, dokument_id, seite
FROM wert
WHERE planstand = 'Vorlage' AND plan = 'Ergebnisplan' AND ebene = 'konto' AND produkt_nr = '36111'
  AND sachkonto IN (SELECT sachkonto FROM wert WHERE planstand = 'Vorlage' AND plan = 'Ergebnisplan' AND ebene = 'konto'
                    AND produkt_nr = '36111' GROUP BY sachkonto HAVING MAX(ABS(betrag_eur)) >= 100000)
ORDER BY sachkonto, jahr;

-- name: kreisumlage
-- Kreisumlage (61111.418200) als Größenvergleich zum Zuschussbedarf Jugend und Bedarfszuweisung Hilfe zur Erziehung
-- § 9 FAG (61111.411104) als zweckbezogene Landesleistung
SELECT produkt_nr, sachkonto, position, jahr, art, betrag_eur, dokument_id, seite
FROM wert
WHERE planstand = 'Vorlage' AND plan = 'Ergebnisplan' AND ebene = 'konto' AND produkt_nr = '61111'
  AND sachkonto IN ('418200', '411104')
ORDER BY sachkonto, jahr;

-- name: stellen_07
-- Teilstellenpläne der Produkte des Teilhaushalts 07: Soll 2027, Soll 2026, Ist-Besetzung 30.06.2026
SELECT s.organisation AS produkt_nr, s.stellenart, s.jahr, s.art, ROUND(SUM(s.anzahl), 3) AS stellen,
       s.dokument_id, MIN(s.seite) AS seite_von, MAX(s.seite) AS seite_bis
FROM stelle s JOIN produkt p ON p.produkt_nr = s.organisation AND p.haushaltsjahr = s.planjahr
WHERE s.bereich = 'Teilplan' AND s.zeilentyp = 'Detail' AND p.budget_kz = '07'
GROUP BY s.organisation, s.stellenart, s.jahr, s.art, s.dokument_id
ORDER BY s.organisation, s.stellenart, s.jahr, s.art;

-- name: amt_07
-- Berechtigungsbudget 07 Jugendamt: zugeordnete Produkte lt. S. 15 (36363 ist Teil des Teilhaushalts 07, aber keinem
-- Berechtigungsbudget zugeordnet)
SELECT b.budget_kz, b.bezeichnung, b.art, b.zuordnung_roh, b.dokument_id, b.seite
FROM budget b WHERE b.budget_kz = '07' AND b.haushaltsjahr = 2027;

-- name: einstufung_07
-- Einstufung T5 (Annahme, nicht Teil des Haushaltsplans), E-010/E-012
SELECT a.ebene, a.schluessel, a.kategorie, a.spielraum, a.block, a.kennzeichnung, a.in_summe_gestaltbar, a.sicherheit,
       a.rechtsgrundlage
FROM aufgabenart a
WHERE (a.ebene = 'produkt' AND a.schluessel IN (SELECT produkt_nr FROM produkt WHERE haushaltsjahr = 2027 AND budget_kz = '07'))
   OR (a.ebene = 'massnahme' AND substr(a.schluessel, 1, 5) IN (SELECT produkt_nr FROM produkt WHERE haushaltsjahr = 2027 AND budget_kz = '07'))
ORDER BY a.schluessel;

-- name: vorbericht_seiten
-- Seitentexte des Vorberichts zum Teilbudget 07 (S. 74–85) und Hinweis zur Abgrenzung der Teilbudgets (S. 44)
SELECT dokument_id, seite, text FROM seite
WHERE dokument_id = 'HH2027_T1' AND verfahren = 'pdfplumber' AND (seite BETWEEN 74 AND 85 OR seite IN (30, 44))
ORDER BY seite;
