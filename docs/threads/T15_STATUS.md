# T15 – Langfristlinien 2020–2027 für Konsolidierung: Status

Auftrag (Christian, 17.12.2026 06:20 Uhr): Für ein Konsolidierungskonzept zum HH 2028 die Textteile 2020–2027 gegen die echten
Zahlen prüfen: generelle Linien, Abweichungen Aussage/Zahl, treffsichere und nicht treffsichere Planungen, Muster über die Jahre.
Nur Bericht, nichts im Atlas (Bauen erst nach Christians Freigabe).

## Erledigt (17.12.2026)
- `data/texte/build_chronologisch.py` neu laufen lassen (Tabellenköpfe 2020 aus #249), `_stand_eingang.md` nachgezogen.
- `analysen/langfristlinien/`: Planketten Gesamt/TH aus den Plan-DBs 2020–2027 (`sammle_ketten.py`), Tabellen L1–L8
  (`erzeuge_t15.py`), 70 Zitate mit Seitenprüfung (`zitate.csv`, `pruefe_zitate.py`: 70/70), Bericht `BERICHT.md`.

## Kernergebnisse
- Ist 2019–2025 jedes Jahr besser als Plan (Mittel +11,7 Mio., Plan mit Nachtrag); Polster schrumpft (Personal 4,5 → 0,9), seit 2024 Transfer über Ansatz.
- Finanzplanung zu flach: Personal Ist +5,9 %/Jahr gegen FP ~2 %; Jugend +7,5 %/Jahr gegen FP 0,9–4,7 %.
- Warnungen Rücklage/Liquidität/Kredite 2020–2025 nie eingetreten; Rücklage 26,1 (Ende 2019 voraussichtlich) → 36,5; Ende 2026 erwartet 19,7.
- Jugendhilfe: Anstieg 2020–2025 aus Kosten je Fall, nicht Fallzahl (T3 V6); Text sagt das Gegenteil.
- Personal: Stellen +115, befristete verdoppelt trotz angekündigtem Abbau; Organisationsuntersuchung auf 2027 verschoben.
- Hebesätze Kreisumlage seit 2020 unverändert; kein beziffertes Konsolidierungsprogramm in den Plänen 2020–2027.
- Nachträge (Abschnitt 8, L7, Wunsch Christian 09:42): 2020, 2022 (nur VE), 2025, 2026. Grenzen seit 2024: Fehlbetrag +5 Mio.,
  Mehraufwand 10 Mio. „nicht erheblich“; Investitionsgrenze 2022 „für Flexibilität“ 0,5 → 1,0 Mio. Jugend in jedem Ergebnis-Nachtrag
  aufgestockt, 2025 trotzdem 0,7 über Ansatz; Gesamt-Ist 14,1 (2020) / 17,2 (2025) besser als Nachtrag. Offene Frage: Klinikum 2025
  laut Plan 2026 4,5 Mio. gewährt, Ist-Konto 2,0 Mio.; Grenze 10 Mio. brutto oder netto (Transfer 2024 +13,8).

- Leuna/Kreisumlage (Abschnitt 6a, L8, Wunsch Christian 10:00): Kreisumlage J beruht auf Steuer-Ist J−2, Planjahr ≤ 0,3 % genau;
  zweites Jahr trotzdem −4,4 bis +15,7 daneben (Pauschalen, Nachhall FAU nicht abgebildet). 2028: Kämmerei −18 Mio. Leuna-Effekt,
  Plan nur −7,7; Szenario Kreisumlage 2028 6–13 Mio. unter Plan, Schlüsselzuweisung gleicht teils aus (FAG offen).

## Offen / Hinweise
- Ist je TH/Produkt aus Folgeplänen (vorläufig); JA 2025 fehlt. ÖPNV-Umsetzung TH 04 → 06 (HH2022_HP S. 45) beachtet.
- Neue Kennung T15 und Pfad `analysen/langfristlinien/` bitte im Thread-Protokoll ergänzen (Koordinator).
