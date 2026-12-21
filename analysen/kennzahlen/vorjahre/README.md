# Grund- und Kennzahlen HH 2025 und HH 2026 (Teil I)

Die Datenbank enthält Grund- und Kennzahlen nur aus dem HH 2027. Für die Prüfung „Plan gegen Ist“ (T28, Stufe 4)
wurden die Tabellen der Vorjahre mit dem Parser der Datenbank erzeugt:

    python3 -I scripts/extract_produkte.py raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf HH2025_T1 <ordner>
    python3 -I scripts/extract_produkte.py raw/pdf/2026_Beschluss_HH-Plan_Teil-I.pdf HH2026_T1 <ordner>

Hier liegt nur jeweils `kennzahlen.csv` (2.782 bzw. 2.951 Werte; 20 bzw. 14 nicht lesbare Werte hat der Parser
protokolliert und verworfen). Ein Lauf dauert rund 5 Minuten je PDF, deshalb ist er kein Generator im Prüf-Gate.
Befund an T2: Die Vorjahre gehören in die Tabelle `kennzahl` der Datenbank; danach liest T28 von dort.
