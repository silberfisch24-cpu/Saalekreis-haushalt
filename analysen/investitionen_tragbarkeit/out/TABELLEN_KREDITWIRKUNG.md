# T31 – Wirkung auf Kredite, Ergebnis und Kasse (erzeugt, nicht von Hand ändern)

Beträge in Mio. EUR. [F] Fakt, [E] Einstufung, [A] Annahme, [M] Modell. Quelle der Werte für `analysen/szenarien/erzeuge_t19.py`.

## K1 Kredite je Jahr der Aufnahme

| | 2027 | 2028 | 2029 | 2030 | Summe |
|---|---:|---:|---:|---:|---:|
| geplante Kredite, HH2027_T1 S. 35, 123–124 [F] | 11,7 | 16,8 | 16,8 | 0,6 | 46,0 |
| davon ersetzt durch freie Bundesmittel [A] | 6,1 | 8,7 | 8,7 | 0,3 | 23,9 |
| bleibt im Realszenario [M] | 5,6 | 8,1 | 8,1 | 0,3 | 22,1 |
| noch nicht begonnene Bauten ohne Förderung [E] | 0,7 | 3,0 | 10,0 | 2,0 | 15,8 |
| realistisch: davon zusätzlich vermiedene Kredite [M] | 0,7 | 3,0 | 8,1 | 0,3 | 12,1 |
| bleibt in der Variante realistisch [M] | 5,0 | 5,0 | 0,0 | 0,0 | 10,0 |

## K2 Ergebnis je Jahr: Zins und Abschreibung [M]

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| alle geplanten neuen Kredite (Belastung) | 0,59 | 1,41 | 2,22 | 2,20 | 2,14 |
| freie Bundesmittel (Entlastung) | 0,31 | 0,73 | 1,15 | 1,14 | 1,11 |
| realistisch: noch nicht begonnene Bauten nur mit weiterer Förderung (zusätzliche Entlastung) | 0,03 | 0,18 | 0,58 | 0,58 | 0,57 |
| Best Case: keine neuen Kredite (zusätzliche Entlastung) | 0,28 | 0,68 | 1,07 | 1,06 | 1,03 |

## K3 Kasse je Jahr: Zins und Tilgung [M]

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| alle geplanten neuen Kredite (Belastung) | 0,82 | 1,98 | 3,12 | 3,11 | 3,06 |
| freie Bundesmittel (Entlastung) | 0,43 | 1,03 | 1,62 | 1,62 | 1,59 |
| realistisch: noch nicht begonnene Bauten nur mit weiterer Förderung (zusätzliche Entlastung) | 0,05 | 0,26 | 0,82 | 0,83 | 0,81 |
| Best Case: keine neuen Kredite (zusätzliche Entlastung) | 0,40 | 0,95 | 1,50 | 1,50 | 1,47 |

## K4 Kassenkredit zum Jahresende, ohne laufenden Überschuss [M]

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| alle geplanten neuen Kredite (Belastung) | 0,83 | 2,87 | 6,13 | 9,47 | 12,86 |
| freie Bundesmittel (Entlastung) | 0,43 | 1,49 | 3,18 | 4,92 | 6,68 |
| realistisch: noch nicht begonnene Bauten nur mit weiterer Förderung (zusätzliche Entlastung) | 0,05 | 0,31 | 1,15 | 2,02 | 2,91 |
| Best Case: keine neuen Kredite (zusätzliche Entlastung) | 0,40 | 1,38 | 2,95 | 4,55 | 6,18 |

## Abgrenzung: keine doppelte Zählung der Bundesmittel

- Das Realszenario ersetzt 23,9 der geplanten Kredite durch die freien Bundesmittel. Im Haushalt ist ihre Verwendung noch offen; der Einsatz ist eine Annahme [A], keine Planung des Kreises.
- „Realistisch“ meint nicht dieselben 23,9. Die Variante setzt auf den Krediten auf, die danach noch übrig sind (22,1), und vermeidet davon 12,1: Noch nicht begonnene Bauten warten auf eine weitere Förderung oder entfallen.
- Das geht nur auf, wenn die Bundesmittel in andere Vorhaben fließen. Außerhalb der noch nicht begonnenen Bauten sind 33,5 förderfähig [E], also genug. Fließen sie dagegen in die noch nicht begonnenen Bauten (förderfähig 14,6), schrumpft die zusätzliche Entlastung entsprechend: Es blieben nur 1,2 dieser Bauten ohne Förderung. Die Werte „realistisch“ sind deshalb die Obergrenze.
- „Best Case“ und „realistisch“ sind Alternativen und werden nie addiert.

Annahmen [A]: 3 % Zins, 25 Jahre Tilgung, 50 Jahre Nutzung, Beginn im Jahr nach der Kreditaufnahme; Bundesmittel verteilt wie die geplanten Kredite.
