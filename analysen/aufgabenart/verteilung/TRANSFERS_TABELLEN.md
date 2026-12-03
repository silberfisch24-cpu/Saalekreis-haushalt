# Leistungen und Zahlungen zwischen Landkreis und Gemeinden – mehrere Haushaltsjahre

> Automatisch erzeugt mit `erzeuge_transfers.py` (Planstand „Vorlage“, Pläne: HH 2027). Je Haushaltsjahr der Wert aus dem jüngsten Plan, Ergebnis vor Ansatz vor Finanzplanung. Einzelposten mit Seite in `gemeinde_transfer.csv`. [R] = eigene Rechnung, [Muster] = regelbasierter Hinweis. Keine Bewertung.

- Wertart je Jahr: 2025 Ergebnis; 2026 Ansatz; 2027 Ansatz; 2028 Finanzplanung; 2029 Finanzplanung; 2030 Finanzplanung.
- Einwohner für „je Einwohner“: Stand des jüngsten Plans (181.327 gesamt); für Vorjahre werden die Einwohner des jeweiligen Plans genutzt, sobald diese Pläne eingelesen sind.
- sondereffekt Linie 5 = Zahlung gesamt an die HAVAG (Konto 54711.531602 abzüglich durchgeleiteter Investitionsmittel 414114). Sie enthält 0,5 Mio. EUR Landesmittel nach § 8 ÖPNVG; der Landkreisanteil 2027 beträgt 2,9 Mio. EUR (S. 71). 2025 weicht der Kontowert (3,1 Mio. EUR) von der Tabelle auf S. 71 (2,8 Mio. EUR) ab; die Differenz ist offen.

## 1. Summen je Kategorie und Jahr [R]

| Richtung | Kategorie | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Summe |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| am_standort | freiwillig_kreisweit | 2.644.929 | 3.714.500 | 3.709.500 | 3.621.400 | 3.490.900 | 3.522.900 | 20.704.129 |
| am_standort | freiwillig_standort | 6.169.199 | 6.180.200 | 6.432.800 | 6.623.500 | 6.618.400 | 8.056.800 | 40.080.899 |
| am_standort | invest_eigenanteil | – | 586.100 | 733.500 | 483.200 | 223.400 | 15.500 | 2.041.700 |
| am_standort | mischnutzung | 3.098.423 | 3.770.700 | 2.889.900 | 2.826.900 | 2.541.500 | 2.563.300 | 17.690.723 |
| an_gemeinde | erstattung | 8.545.164 | 9.266.400 | 9.377.400 | 9.507.400 | 9.672.400 | 9.567.400 | 55.936.164 |
| an_gemeinde | invest_zuweisung | 2.993.618 | 1.817.000 | 1.010.000 | 1.045.000 | 570.000 | 605.000 | 8.040.618 |
| an_gemeinde | lfd_zuweisung | 37.902.235 | 40.490.100 | 40.235.900 | 40.723.400 | 41.869.400 | 43.159.600 | 244.380.635 |
| mittelbar | mittelbar_anlage | – | 5.879.700 | 8.506.400 | 15.009.200 | 12.114.400 | 4.085.400 | 45.595.100 |
| mittelbar | mittelbar_invest | – | 70.400 | 4.400.100 | 10.796.000 | 9.956.000 | 1.100.000 | 26.322.500 |
| mittelbar | mittelbar_linie5 | 2.383.065 | 2.844.300 | 2.891.000 | 3.204.000 | 3.335.000 | 2.999.000 | 17.656.365 |
| mittelbar | mittelbar_rw_kanal | – | 1.353.000 | 1.426.000 | 4.000 | 4.000 | 4.000 | 2.791.000 |
| mittelbar | mittelbar_standort | 18.204.623 | 17.936.100 | 19.908.800 | 15.531.200 | 14.560.700 | 15.005.700 | 101.147.123 |
| von_gemeinde | erstattung_von_gemeinde | 2.305.995 | 1.938.900 | 2.023.800 | 2.015.000 | 2.011.200 | 2.011.200 | 12.306.095 |
| von_gemeinde | zuweisung_von_gemeinde | 292 | 300 | 6.300 | 300 | 300 | 300 | 7.792 |

## 2. Je Gemeinde: Leistungen am Standort und genannte Zuweisungen, je Jahr und kumuliert [R]

Enthalten: freiwillige Leistungen am Standort, Mischnutzung, Investitions-Eigenanteil freiwilliger Einrichtungen, Zuweisungen an die namentlich genannte Gemeinde. Nicht enthalten: kreisweite und nicht aufgeteilte Beträge (Abschnitt 3).

| Gemeinde | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Summe 2025–2030 | je EW kumuliert | je EW und Jahr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Querfurt | 3.571.246 | 4.410.000 | 3.862.900 | 3.739.700 | 3.381.700 | 4.553.600 | 23.519.146 | 2383 | 397 |
| Merseburg | 2.755.737 | 2.738.300 | 2.720.000 | 2.777.700 | 2.852.300 | 2.896.400 | 16.740.437 | 485 | 81 |
| Wettin-Löbejün | 586.292 | 777.200 | 1.081.100 | 821.600 | 775.600 | 782.900 | 4.824.692 | 511 | 85 |
| Leuna | 485.895 | 545.700 | 534.800 | 581.500 | 489.200 | 495.600 | 3.132.695 | 224 | 37 |
| Bad Lauchstädt | 410.000 | 410.000 | 410.000 | 410.000 | 410.000 | 410.000 | 2.460.000 | 277 | 46 |
| Landsberg | 293.187 | 535.300 | 308.700 | 452.200 | 296.100 | 297.700 | 2.183.187 | 149 | 25 |
| Bad Dürrenberg | 226.297 | 271.300 | 178.400 | 171.500 | 172.900 | 174.000 | 1.194.397 | 104 | 17 |
| Petersberg | 184.000 | 184.000 | 184.000 | 184.000 | 184.000 | 184.000 | 1.104.000 | 120 | 20 |
| Barnstädt | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Braunsbedra | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Farnstädt | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Kabelsketal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Mücheln | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Nemsdorf-Göhrendorf | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Obhausen | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Salzatal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Schkopau | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Schraplau | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Steigra | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Teutschenthal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **alle Gemeinden** | 8.512.654 | 9.871.800 | 9.279.900 | 9.138.200 | 8.561.800 | 9.794.200 | 55.158.554 | 304 | 51 |

## 3. Nicht einer Gemeinde zugeordnet [R]

| Richtung | Kategorie | Gemeinde | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| am_standort | freiwillig_kreisweit | kreisweit | 2.644.929 | 3.714.500 | 3.709.500 | 3.621.400 | 3.490.900 | 3.522.900 |
| am_standort | freiwillig_standort | außerhalb | 754.968 | 661.200 | 771.300 | 790.400 | 816.500 | 836.400 |
| am_standort | invest_eigenanteil | außerhalb | – | 4.000 | 5.000 | 5.000 | 5.000 | 5.000 |
| an_gemeinde | erstattung | nicht aufgeteilt | 8.545.164 | 9.266.400 | 9.377.400 | 9.507.400 | 9.672.400 | 9.567.400 |
| an_gemeinde | invest_zuweisung | nicht aufgeteilt | 2.993.618 | 1.817.000 | 1.010.000 | 1.045.000 | 570.000 | 605.000 |
| an_gemeinde | lfd_zuweisung | nicht aufgeteilt | 37.902.235 | 40.490.100 | 40.235.900 | 40.723.400 | 41.869.400 | 43.159.600 |
| von_gemeinde | erstattung_von_gemeinde | nicht aufgeteilt | 2.305.995 | 1.938.900 | 2.023.800 | 2.015.000 | 2.011.200 | 2.011.200 |
| von_gemeinde | zuweisung_von_gemeinde | nicht aufgeteilt | 292 | 300 | 6.300 | 300 | 300 | 300 |

## 4. Gegenrichtung: Kreisumlage je Gemeinde (Planjahr) [R]

| Gemeinde | Jahr | Kreisumlage | je EW | S. |
|---|---|---:|---:|---|
| Leuna | 2027 | 30.565.047 | 2181 | HH2027_ANL3 S. 3 |
| Merseburg | 2027 | 20.057.248 | 582 | HH2027_ANL3 S. 3 |
| Landsberg | 2027 | 9.944.829 | 677 | HH2027_ANL3 S. 3 |
| Schkopau | 2027 | 8.624.545 | 810 | HH2027_ANL3 S. 3 |
| Kabelsketal | 2027 | 6.893.919 | 775 | HH2027_ANL3 S. 3 |
| Teutschenthal | 2027 | 6.812.165 | 524 | HH2027_ANL3 S. 3 |
| Bad Dürrenberg | 2027 | 5.127.608 | 448 | HH2027_ANL3 S. 3 |
| Wettin-Löbejün | 2027 | 5.038.273 | 533 | HH2027_ANL3 S. 3 |
| Salzatal | 2027 | 4.972.253 | 445 | HH2027_ANL3 S. 3 |
| Petersberg | 2027 | 4.731.131 | 513 | HH2027_ANL3 S. 3 |
| Querfurt | 2027 | 4.392.218 | 445 | HH2027_ANL3 S. 3 |
| Bad Lauchstädt | 2027 | 4.334.001 | 487 | HH2027_ANL3 S. 3 |
| Braunsbedra | 2027 | 4.236.702 | 414 | HH2027_ANL3 S. 3 |
| Mücheln | 2027 | 3.394.295 | 422 | HH2027_ANL3 S. 3 |
| Farnstädt | 2027 | 1.683.031 | 1187 | HH2027_ANL3 S. 3 |
| Obhausen | 2027 | 1.004.603 | 476 | HH2027_ANL3 S. 3 |
| Steigra | 2027 | 579.552 | 563 | HH2027_ANL3 S. 3 |
| Barnstädt | 2027 | 506.119 | 569 | HH2027_ANL3 S. 3 |
| Schraplau | 2027 | 473.416 | 473 | HH2027_ANL3 S. 3 |
| Nemsdorf-Göhrendorf | 2027 | 283.775 | 354 | HH2027_ANL3 S. 3 |

## 5. Mittelbar zugeordnet: Leistungen des Landkreises, die einer Gemeinde zugutekommen [R]

Getrennt von den direkten Zahlungen (Abschnitte 1–3). Es sind überwiegend Pflichtaufgaben des Landkreises (Schulen, Kreisstraßen, ÖPNV), die am Ort wirken; die Zuordnung sagt nichts darüber, wer sie nutzt. Sicherheit: hoch = Ort im Plan genannt; mittel = Ortsteil genannt oder Aufteilung nach Produktname; niedrig = auf mehrere Gemeinden gleich verteilt oder über einen Schlüssel geschätzt. Investitionssalden können negativ sein, wenn Fördermittel in einem Jahr höher sind als die Auszahlungen desselben Jahres.

| Kategorie | Inhalt |
|---|---|
| mittelbar_standort | Zuschussbedarf von Einrichtungen am Standort (Schulen, Wohnheime) |
| mittelbar_invest | Investitionen dieser Einrichtungen, Auszahlungen minus Einzahlungen |
| mittelbar_anlage | Erhaltung und Investitionen mit Ortsangabe (z. B. Kreisstraßen) |
| mittelbar_rw_kanal | Kostenanteile an Regenwasserkanälen von Gemeinden und Abwasserverbänden beim Kreisstraßenbau |
| mittelbar_linie5 | Straßenbahn Linie 5, Landkreisanteil nach Haltestellen (Schätzung) |

| Gemeinde | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Summe 2025–2030 | je EW und Jahr | davon Sicherheit niedrig |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Merseburg | 5.913.270 | 6.988.280 | 8.209.267 | 13.479.900 | 8.688.017 | 5.703.117 | 48.981.850 | 237 | 7.773.341 |
| Leuna | 4.173.244 | 3.643.630 | 5.067.683 | 4.576.450 | 4.238.083 | 4.178.783 | 25.877.874 | 308 | 4.722.114 |
| Landsberg | 1.996.319 | 2.972.800 | 4.797.400 | 6.586.100 | 6.070.800 | 2.966.000 | 25.389.419 | 288 | 3.573.000 |
| Mücheln | 1.110.817 | 2.751.350 | 3.568.350 | 4.164.600 | 4.028.750 | 1.681.450 | 17.305.317 | 359 | 750.000 |
| Wettin-Löbejün | 2.202.087 | 556.000 | 3.600.000 | 2.092.400 | 2.321.900 | 2.336.300 | 13.108.687 | 231 | 92.500 |
| Querfurt | 1.287.548 | 2.627.100 | 1.747.500 | 1.559.400 | 1.674.200 | 1.600.500 | 10.496.248 | 177 | 0 |
| Petersberg | 505.512 | 1.951.000 | 590.300 | 2.381.100 | 1.506.800 | 1.083.700 | 8.018.412 | 145 | 1.648.500 |
| Braunsbedra | 1.006.658 | 2.457.250 | 1.587.700 | 699.150 | 703.350 | 704.250 | 7.158.358 | 117 | 136.000 |
| Teutschenthal | 420.748 | 1.529.800 | 427.800 | 3.905.200 | 568.000 | 271.600 | 7.123.148 | 91 | 0 |
| Kabelsketal | 442.957 | 596.200 | 1.402.800 | 1.651.100 | 2.154.900 | 541.900 | 6.789.857 | 127 | 2.524.500 |
| Schkopau | 580.752 | 781.540 | 2.595.467 | 957.600 | 1.099.067 | 704.767 | 6.719.193 | 105 | 2.954.182 |
| Salzatal | 0 | 32.000 | 184.500 | 1.127.000 | 4.752.000 | 152.000 | 6.247.500 | 93 | 92.500 |
| Bad Lauchstädt | 550.598 | 547.500 | 654.700 | 795.400 | 971.900 | 758.400 | 4.278.498 | 80 | 0 |
| Bad Dürrenberg | 397.177 | 474.050 | 751.833 | 534.000 | 555.833 | 499.833 | 3.212.727 | 47 | 2.942.727 |
| Farnstädt | 0 | 100.000 | 1.022.000 | 10.000 | 11.500 | 11.500 | 1.155.000 | 136 | 0 |
| Nemsdorf-Göhrendorf | 0 | 0 | 900.000 | 0 | 0 | 0 | 900.000 | 187 | 0 |
| Steigra | 0 | 75.000 | 25.000 | 25.000 | 625.000 | 0 | 750.000 | 121 | 750.000 |

**Nach Kategorie, alle Gemeinden**

| Kategorie | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|
| mittelbar_standort | 18.204.623 | 17.936.100 | 19.908.800 | 15.531.200 | 14.560.700 | 15.005.700 |
| mittelbar_invest | – | 70.400 | 4.400.100 | 10.796.000 | 9.956.000 | 1.100.000 |
| mittelbar_anlage | – | 5.879.700 | 8.506.400 | 15.009.200 | 12.114.400 | 4.085.400 |
| mittelbar_rw_kanal | – | 1.353.000 | 1.426.000 | 4.000 | 4.000 | 4.000 |
| mittelbar_linie5 | 2.383.065 | 2.844.300 | 2.891.000 | 3.204.000 | 3.335.000 | 2.999.000 |

**Linie 5: Schlüssel und Ergebnis 2027 (Schätzung)**

Methode: Der Landkreisanteil (2027 2,9 Mio. EUR, HH2027_T1 S. 71) wird nach der Zahl der Haltestellen im Kreisgebiet verteilt. Streckenkilometer je Gemeinde ließen sich aus dieser Umgebung nicht belegen (Kartendienste gesperrt); die Haltestellen stammen aus dem Streckenband der Wikipedia. Halle (Saale) ist kreisfrei und bleibt außen vor. Für 2028–2030 nennt der Plan keinen Landkreisanteil; dort gilt die Annahme Zahlung gesamt minus 500 TEUR Landesmittel wie 2026 und 2027.

| Gemeinde | Haltestellen | Anteil | Landkreisanteil 2027 |
|---|---:|---:|---:|
| Schkopau | 4 | 13 % | 385.467 |
| Merseburg | 13 | 43 % | 1.252.767 |
| Leuna | 8 | 27 % | 770.933 |
| Bad Dürrenberg | 5 | 17 % | 481.833 |

## 6. Ausreißer einzelner Jahre [Muster]

Regel: Ein Jahr weicht um mehr als 50 % und mehr als 100 TEUR vom Median der Reihe ab. Ein Ausreißer ist ein Hinweis, kein Urteil.

| Ebene | Gemeinde | Kategorie | Posten | Jahr | Wertart | Betrag | Median | Abweichung |
|---|---|---|---|---|---|---:|---:|---:|
| Gemeinde und Kategorie | Salzatal | mittelbar_anlage |  | 2029 | Finanzplanung | 4.750.000 | 182.500 | 2503 % |
| Gemeinde und Kategorie | Merseburg | mittelbar_anlage |  | 2028 | Finanzplanung | 4.365.200 | 694.950 | 528 % |
| Gemeinde und Kategorie | Merseburg | mittelbar_invest |  | 2028 | Finanzplanung | 3.800.000 | 400.000 | 850 % |
| Gemeinde und Kategorie | Teutschenthal | mittelbar_anlage |  | 2028 | Finanzplanung | 3.585.100 | 1.118.300 | 221 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_invest |  | 2030 | Finanzplanung | 300.000 | 2.612.000 | -89 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_invest |  | 2026 | Ansatz | 500.000 | 2.612.000 | -81 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_invest |  | 2029 | Finanzplanung | 2.400.000 | 400.000 | 500 % |
| Gemeinde und Kategorie | Merseburg | mittelbar_invest |  | 2029 | Finanzplanung | 2.400.000 | 400.000 | 500 % |
| Gemeinde und Kategorie | nicht aufgeteilt | invest_zuweisung |  | 2025 | Ergebnis | 2.993.618 | 1.027.500 | 191 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_standort |  | 2027 | Ansatz | 3.115.850 | 1.207.775 | 158 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2027 | Ansatz | 1.905.500 | 225.500 | 745 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_invest |  | 2028 | Finanzplanung | 2.000.000 | 400.000 | 400 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_invest |  | 2028 | Finanzplanung | 4.010.000 | 2.612.000 | 54 % |
| Gemeinde und Kategorie | Wettin-Löbejün | mittelbar_invest |  | 2027 | Ansatz | 1.409.600 | 50.500 | 2691 % |
| Gemeinde und Kategorie | Braunsbedra | mittelbar_standort |  | 2026 | Ansatz | 1.744.000 | 729.600 | 139 % |
| Gemeinde und Kategorie | Wettin-Löbejün | mittelbar_invest |  | 2026 | Ansatz | -913.900 | 50.500 | -1910 % |
| Gemeinde und Kategorie | Salzatal | mittelbar_anlage |  | 2028 | Finanzplanung | 1.125.000 | 182.500 | 516 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_anlage |  | 2028 | Finanzplanung | 1.865.200 | 960.800 | 94 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_anlage |  | 2028 | Finanzplanung | 1.022.000 | 133.200 | 667 % |
| Gemeinde und Kategorie | Teutschenthal | mittelbar_anlage |  | 2029 | Finanzplanung | 250.000 | 1.118.300 | -78 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_standort |  | 2026 | Ansatz | 2.165.800 | 1.301.500 | 66 % |
| Gemeinde und Kategorie | nicht aufgeteilt | invest_zuweisung |  | 2026 | Ansatz | 1.817.000 | 1.027.500 | 77 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_anlage |  | 2026 | Ansatz | 307.000 | 1.055.500 | -71 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_standort |  | 2025 | Ergebnis | 1.996.319 | 1.301.500 | 53 % |
| Gemeinde und Kategorie | Merseburg | mittelbar_anlage |  | 2030 | Finanzplanung | 15.200 | 694.950 | -98 % |
| Gemeinde und Kategorie | Kabelsketal | mittelbar_anlage |  | 2030 | Finanzplanung | 110.000 | 781.000 | -86 % |
| Gemeinde und Kategorie | Leuna | mittelbar_invest |  | 2027 | Ansatz | -335.000 | 307.500 | -209 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_standort |  | 2026 | Ansatz | 1.848.950 | 1.207.775 | 53 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2030 | Finanzplanung | 883.450 | 254.450 | 247 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2027 | Ansatz | 881.450 | 254.450 | 246 % |
| Gemeinde und Kategorie | Leuna | mittelbar_invest |  | 2028 | Finanzplanung | 915.500 | 307.500 | 198 % |
| Gemeinde und Kategorie | Kabelsketal | mittelbar_anlage |  | 2026 | Ansatz | 185.500 | 781.000 | -76 % |
| Gemeinde und Kategorie | Querfurt | mischnutzung |  | 2026 | Ansatz | 848.100 | 267.850 | 217 % |
| Gemeinde und Kategorie | Braunsbedra | mittelbar_anlage |  | 2026 | Ansatz | 593.250 | 13.250 | 4377 % |
| Gemeinde und Kategorie | Steigra | mittelbar_anlage |  | 2029 | Finanzplanung | 625.000 | 50.000 | 1150 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_anlage |  | 2030 | Finanzplanung | 1.619.000 | 1.055.500 | 53 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_invest |  | 2027 | Ansatz | -532.000 | 20.000 | -2760 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_anlage |  | 2027 | Ansatz | 410.000 | 960.800 | -57 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_anlage |  | 2029 | Finanzplanung | 632.500 | 133.200 | 375 % |
| Gemeinde und Kategorie | Kabelsketal | mittelbar_anlage |  | 2028 | Finanzplanung | 1.261.000 | 781.000 | 61 % |
| Gemeinde und Kategorie | Querfurt | invest_eigenanteil |  | 2030 | Finanzplanung | 4.000 | 471.700 | -99 % |
| Gemeinde und Kategorie | Querfurt | mischnutzung |  | 2025 | Ergebnis | 719.271 | 267.850 | 169 % |
| Gemeinde und Kategorie | Querfurt | mittelbar_rw_kanal |  | 2026 | Ansatz | 451.000 | 2.000 | 22450 % |
| Gemeinde und Kategorie | Leuna | mittelbar_invest |  | 2026 | Ansatz | -141.000 | 307.500 | -146 % |
| Gemeinde und Kategorie | Leuna | mittelbar_invest |  | 2029 | Finanzplanung | 756.000 | 307.500 | 146 % |
| Gemeinde und Kategorie | Braunsbedra | mittelbar_anlage |  | 2027 | Ansatz | 445.500 | 13.250 | 3262 % |
| Gemeinde und Kategorie | Querfurt | mittelbar_anlage |  | 2026 | Ansatz | 1.008.000 | 577.000 | 75 % |
| Gemeinde und Kategorie | Querfurt | mittelbar_anlage |  | 2028 | Finanzplanung | 150.000 | 577.000 | -74 % |
| Gemeinde und Kategorie | Wettin-Löbejün | mittelbar_anlage |  | 2027 | Ansatz | 167.500 | 567.000 | -70 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_invest |  | 2026 | Ansatz | 69.200 | 400.000 | -83 % |
| Gemeinde und Kategorie | Farnstädt | mittelbar_anlage |  | 2027 | Ansatz | 330.000 | 11.500 | 2770 % |
| Gemeinde und Kategorie | Querfurt | invest_eigenanteil |  | 2029 | Finanzplanung | 181.900 | 471.700 | -61 % |
| Gemeinde und Kategorie | Merseburg | mittelbar_invest |  | 2026 | Ansatz | 151.400 | 400.000 | -62 % |
| Gemeinde und Kategorie | Landsberg | mischnutzung |  | 2026 | Ansatz | 535.300 | 303.200 | 77 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2030 | Finanzplanung | 500 | 225.500 | -100 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2028 | Finanzplanung | 34.450 | 254.450 | -86 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_invest |  | 2026 | Ansatz | 220.000 | 20.000 | 1000 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2029 | Finanzplanung | 64.450 | 254.450 | -75 % |
| Gemeinde und Kategorie | Salzatal | mittelbar_anlage |  | 2026 | Ansatz | 30.000 | 182.500 | -84 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2026 | Ansatz | 75.500 | 225.500 | -67 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2029 | Finanzplanung | 350.500 | 225.500 | 55 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_anlage |  | 2030 | Finanzplanung | 8.500 | 133.200 | -94 % |
| Einzelposten | nicht aufgeteilt | invest_zuweisung | 36111 531204 Förderung von Kindern in Tageseinrichtungen/Tagespflege § | 2025 | Ergebnis | 2.769.789 | 963.500 | 187 % |
| Einzelposten | Querfurt | freiwillig_standort | 25212 Burg Querfurt | 2030 | Finanzplanung | 2.905.600 | 1.759.400 | 65 % |
| Einzelposten | Querfurt | mischnutzung | 42412 Mehrzweckhalle Querfurt | 2026 | Ansatz | 848.100 | 267.850 | 217 % |
| Einzelposten | nicht aufgeteilt | erstattung | 12711 545200 Rettungsdienst: Erstattungen an Gemeinden/ Gemeindeverbän | 2026 | Ansatz | 100.000 | 600.000 | -83 % |
| Einzelposten | nicht aufgeteilt | erstattung | 12711 545200 Rettungsdienst: Erstattungen an Gemeinden/ Gemeindeverbän | 2025 | Ergebnis | 124.704 | 600.000 | -79 % |
| Einzelposten | Querfurt | mischnutzung | 42412 Mehrzweckhalle Querfurt | 2025 | Ergebnis | 719.271 | 267.850 | 169 % |
| Einzelposten | kreisweit | freiwillig_kreisweit | 57511 Tourismus | 2025 | Ergebnis | 244.750 | 582.550 | -58 % |
| Einzelposten | nicht aufgeteilt | erstattung_von_gemeinde | 36331 448204 Hilfen zur Erziehung: Erstattung von Gemeinden/Gemeindeve | 2025 | Ergebnis | 548.496 | 228.000 | 141 % |
| Einzelposten | Querfurt | invest_eigenanteil | 25212 Burg Querfurt: Investitionen, Auszahlungen minus Einzahlungen | 2029 | Finanzplanung | 177.900 | 497.100 | -64 % |
| Einzelposten | nicht aufgeteilt | invest_zuweisung | 54711 531210 ÖPNV: Zuweisungen an Gemeinden für Investitionen im ÖPNV | 2025 | Ergebnis | 223.829 | 517.500 | -57 % |
| Einzelposten | Wettin-Löbejün | mischnutzung | 42414 Sporthalle Wettin | 2027 | Ansatz | 622.600 | 329.150 | 89 % |
| Einzelposten | Merseburg | mischnutzung | 42411 Merseburger Rischmühlen-Halle | 2025 | Ergebnis | 648.545 | 382.150 | 70 % |
| Einzelposten | Landsberg | mischnutzung | 42415 Sporthalle Landsberg | 2026 | Ansatz | 535.300 | 303.200 | 77 % |
| Einzelposten | nicht aufgeteilt | erstattung_von_gemeinde | 36111 448203 Förderung von Kindern in Tageseinrichtungen/Tagespflege § | 2025 | Ergebnis | 36.085 | 150.000 | -76 % |
| Einzelposten | Merseburg | mischnutzung | 42413 Turnhalle Dürerstraße Merseburg | 2026 | Ansatz | 267.600 | 159.100 | 68 % |

