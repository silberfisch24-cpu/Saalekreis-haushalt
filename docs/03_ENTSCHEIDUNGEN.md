# 03 – Entscheidungslog

> **Leitdokument.** Jede grundlegende Entscheidung mit Datum, Begründung und verworfenen Alternativen.
> Neue Einträge oben. Entscheidungen werden nicht gelöscht, sondern ggf. durch neue Einträge abgelöst.

## E-005 · 02.12.2026 · Leitdokumente von Beginn an
**Entscheidung:** Projekt wird über Leitdokumente in `docs/` gesteuert (Auftrag, Phasenplan, Datenmodell, Entscheidungen,
Quellen, offene Punkte); `CLAUDE.md` verweist verbindlich darauf.
**Begründung:** Konsistenz über Sessions und Werkzeuge (claude.ai / Claude Code) hinweg; Ziele sollen im Verlauf nicht
umgedeutet werden.

## E-004 · 02.12.2026 · Stufenweiser Umfang: zuerst 2024–2027
**Entscheidung:** Stufe 1 bildet 2024–2027 vollständig ab; Ältere Jahre erst nach Abnahme von Stufe 1.
**Begründung:** Aktuelle Entwicklung ist die politisch relevante Basis; Parser zuerst an einem Format stabilisieren.
**Verworfen:** Sofort alle Jahre 2020–2027 (höheres Risiko durch Formatwechsel, späteres erstes Ergebnis).

## E-003 · 02.12.2026 · Eigene Einstufung Pflicht / freiwillig als separate Ebene
**Entscheidung:** Tabelle `aufgabenart` mit Kategorien `Pflicht_uebertragen`, `Pflicht_eigen_gebunden`,
`Pflicht_eigen_gestaltbar`, `freiwillig`, `ungeklaert` – je mit Rechtsgrundlage, Begründung, Quelle.
**Begründung:** Schwerpunkt des Auftraggebers; Haushaltsplan enthält diese Unterscheidung nicht. Einstufung ist eine
begründete Annahme und muss von Fakten getrennt und nachvollziehbar sein.

## E-002 · 02.12.2026 · Datenbank: SQLite
**Entscheidung:** Eine SQLite-Datei (`db/haushalt.sqlite`) mit FTS5-Volltextsuche.
**Begründung:** Eine portable Datei im Repo; Volltextsuche für Texte eingebaut; im Browser (sql.js) für Dashboards nutzbar;
kein Server nötig.
**Verworfen:** DuckDB (stark für Analytik, aber keine gleichwertige Volltextsuche, weniger verbreitet im Browser);
PostgreSQL (Serverbetrieb unnötig).

## E-001 · 02.12.2026 · Mischprojekt claude.ai + Claude Code, GitHub-Repo als Drehscheibe
**Entscheidung:** Privates GitHub-Repo `silberfisch24-cpu/saalekreis-haushalt`. Claude Code (lokal) beschafft PDFs aus dem
Ratsinformationssystem und baut die DB; claude.ai analysiert und visualisiert.
**Begründung:** Ratsinfo ist aus der Cloud-Umgebung nicht erreichbar (Proxy 403); Drive-Connector begrenzt auf 10 MB bzw.
Textauszug S. 1–80. GitHub ist von beiden Seiten erreichbar.
**Verworfen:** Nur claude.ai (Datenbasis unvollständig); nur Drive (Größenlimit); Browser-Automatisierung im Ratsinfo
(fragil, Massenabrufe unerwünscht).
