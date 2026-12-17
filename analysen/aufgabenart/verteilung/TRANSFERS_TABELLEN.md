# Leistungen und Zahlungen zwischen Landkreis und Gemeinden – mehrere Haushaltsjahre

> Automatisch erzeugt mit `erzeuge_transfers.py` (Pläne: HH 2027 Vorlage, HH 2026 Beschluss). Je Haushaltsjahr gilt der jüngste Plan, der das Jahr enthält (2024 aus HH 2026, ab 2025 aus HH 2027); innerhalb des Plans Ergebnis vor Ansatz vor Finanzplanung. Investitionen nennen die Pläne nur als Ansatz, für 2024 und 2025 deshalb keine Werte. Einzelposten mit Seite in `gemeinde_transfer.csv`. [R] = eigene Rechnung, [Muster] = regelbasierter Hinweis. Keine Bewertung.

- Wertart je Jahr: 2024 Ergebnis; 2025 Ergebnis; 2026 Ansatz; 2027 Ansatz; 2028 Finanzplanung; 2029 Finanzplanung; 2030 Finanzplanung.
- Einwohner für „je Einwohner“: Stand des jüngsten Plans (181.327 gesamt). Die Einwohner der früheren Pläne stehen in `gemeinde_jahr.csv` (HH 2024 bis HH 2027, je Teil I S. 7); sie ändern sich je Gemeinde um wenige Prozent und verschieben die Reihenfolge nicht.
- sondereffekt Linie 5 = Zahlung gesamt an die HAVAG (Konto 54711.531602 abzüglich durchgeleiteter Investitionsmittel 414114). Sie enthält 0,5 Mio. EUR Landesmittel nach § 8 ÖPNVG; der Landkreisanteil 2027 beträgt 2,9 Mio. EUR (S. 71). 2025 weicht der Kontowert (3,1 Mio. EUR) von der Tabelle auf S. 71 (2,8 Mio. EUR) ab; die Differenz ist offen. 2024 lief die Zahlung über Konto 54711.531200 „Zuweisungen an Gemeinden“; der Betrag (2.263.773 EUR) ist identisch mit der Tabelle in HH2026_T1 S. 66 und zählt deshalb nicht als Zuweisung an Gemeinden. Landkreisanteil 2024 laut derselben Tabelle 1.793.105 EUR. Der Plan 2026 nannte für 2026 noch 2,6 Mio. EUR Landkreisanteil (HH2026_T1 S. 66), der Plan 2027 nennt 2,8 Mio. EUR (S. 71).

## 1. Summen je Kategorie und Jahr [R]

| Richtung | Kategorie | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Summe |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| am_standort | freiwillig_kreisweit | 2.484.354 | 2.644.929 | 3.714.500 | 3.709.500 | 3.621.400 | 3.490.900 | 3.522.900 | 23.188.483 |
| am_standort | freiwillig_standort | 6.218.793 | 6.169.199 | 6.180.200 | 6.432.800 | 6.623.500 | 6.618.400 | 8.056.800 | 46.299.692 |
| am_standort | invest_eigenanteil | – | – | 586.100 | 733.500 | 483.200 | 223.400 | 15.500 | 2.041.700 |
| am_standort | mischnutzung | 2.549.570 | 3.098.423 | 3.770.700 | 2.889.900 | 2.826.900 | 2.541.500 | 2.563.300 | 20.240.294 |
| an_gemeinde | erstattung | 8.179.072 | 8.545.164 | 9.266.400 | 9.377.400 | 9.507.400 | 9.672.400 | 9.567.400 | 64.115.235 |
| an_gemeinde | invest_zuweisung | 982.999 | 2.993.618 | 1.817.000 | 1.010.000 | 1.045.000 | 570.000 | 605.000 | 9.023.617 |
| an_gemeinde | lfd_zuweisung | 37.750.750 | 37.902.235 | 40.490.100 | 40.235.900 | 40.723.400 | 41.869.400 | 43.159.600 | 282.131.385 |
| mittelbar | mittelbar_anlage | – | – | 5.879.700 | 8.506.400 | 15.009.200 | 12.114.400 | 4.085.400 | 45.595.100 |
| mittelbar | mittelbar_invest | – | – | 70.400 | 4.400.100 | 10.796.000 | 9.956.000 | 1.100.000 | 26.322.500 |
| mittelbar | mittelbar_linie5 | 1.793.105 | 2.383.065 | 2.844.300 | 2.891.000 | 3.204.000 | 3.335.000 | 2.999.000 | 19.449.470 |
| mittelbar | mittelbar_rw_kanal | – | – | 1.353.000 | 1.426.000 | 4.000 | 4.000 | 4.000 | 2.791.000 |
| mittelbar | mittelbar_standort | 17.081.992 | 18.204.623 | 17.936.100 | 19.908.800 | 15.531.200 | 14.560.700 | 15.005.700 | 118.229.115 |
| von_gemeinde | erstattung_von_gemeinde | 2.648.371 | 2.305.995 | 1.938.900 | 2.023.800 | 2.015.000 | 2.011.200 | 2.011.200 | 14.954.466 |
| von_gemeinde | zuweisung_von_gemeinde | 1.402 | 292 | 300 | 6.300 | 300 | 300 | 300 | 9.194 |

## 2. Je Gemeinde: Leistungen am Standort und genannte Zuweisungen, je Jahr und kumuliert [R]

Enthalten: freiwillige Leistungen am Standort, Mischnutzung, Investitions-Eigenanteil freiwilliger Einrichtungen, Zuweisungen an die namentlich genannte Gemeinde. Nicht enthalten: kreisweite und nicht aufgeteilte Beträge (Abschnitt 3).

| Gemeinde | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Summe 2024–2030 | je EW kumuliert | je EW und Jahr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Querfurt | 3.320.778 | 3.571.246 | 4.410.000 | 3.862.900 | 3.739.700 | 3.381.700 | 4.553.600 | 26.839.924 | 2720 | 389 |
| Merseburg | 2.411.738 | 2.755.737 | 2.738.300 | 2.720.000 | 2.777.700 | 2.852.300 | 2.896.400 | 19.152.174 | 555 | 79 |
| Wettin-Löbejün | 859.218 | 586.292 | 777.200 | 1.081.100 | 821.600 | 775.600 | 782.900 | 5.683.911 | 602 | 86 |
| Leuna | 368.010 | 485.895 | 545.700 | 534.800 | 581.500 | 489.200 | 495.600 | 3.500.705 | 250 | 36 |
| Bad Lauchstädt | 410.000 | 410.000 | 410.000 | 410.000 | 410.000 | 410.000 | 410.000 | 2.870.000 | 323 | 46 |
| Landsberg | 265.086 | 293.187 | 535.300 | 308.700 | 452.200 | 296.100 | 297.700 | 2.448.273 | 167 | 24 |
| Bad Dürrenberg | 250.142 | 226.297 | 271.300 | 178.400 | 171.500 | 172.900 | 174.000 | 1.444.539 | 126 | 18 |
| Petersberg | 164.000 | 184.000 | 184.000 | 184.000 | 184.000 | 184.000 | 184.000 | 1.268.000 | 138 | 20 |
| Barnstädt | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Braunsbedra | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Farnstädt | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Kabelsketal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Mücheln | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Nemsdorf-Göhrendorf | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Obhausen | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Salzatal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Schkopau | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Schraplau | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Steigra | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Teutschenthal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **alle Gemeinden** | 8.048.972 | 8.512.654 | 9.871.800 | 9.279.900 | 9.138.200 | 8.561.800 | 9.794.200 | 63.207.526 | 349 | 50 |

## 3. Nicht einer Gemeinde zugeordnet [R]

| Richtung | Kategorie | Gemeinde | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| am_standort | freiwillig_kreisweit | kreisweit | 2.484.354 | 2.644.929 | 3.714.500 | 3.709.500 | 3.621.400 | 3.490.900 | 3.522.900 |
| am_standort | freiwillig_standort | außerhalb | 719.391 | 754.968 | 661.200 | 771.300 | 790.400 | 816.500 | 836.400 |
| am_standort | invest_eigenanteil | außerhalb | – | – | 4.000 | 5.000 | 5.000 | 5.000 | 5.000 |
| an_gemeinde | erstattung | nicht aufgeteilt | 8.179.072 | 8.545.164 | 9.266.400 | 9.377.400 | 9.507.400 | 9.672.400 | 9.567.400 |
| an_gemeinde | invest_zuweisung | nicht aufgeteilt | 982.999 | 2.993.618 | 1.817.000 | 1.010.000 | 1.045.000 | 570.000 | 605.000 |
| an_gemeinde | lfd_zuweisung | nicht aufgeteilt | 37.750.750 | 37.902.235 | 40.490.100 | 40.235.900 | 40.723.400 | 41.869.400 | 43.159.600 |
| von_gemeinde | erstattung_von_gemeinde | nicht aufgeteilt | 2.648.371 | 2.305.995 | 1.938.900 | 2.023.800 | 2.015.000 | 2.011.200 | 2.011.200 |
| von_gemeinde | zuweisung_von_gemeinde | nicht aufgeteilt | 1.402 | 292 | 300 | 6.300 | 300 | 300 | 300 |

## 4. Gegenrichtung: Kreisumlage je Gemeinde [R]

Quelle: Anlage 3 (Abwägung Kreisumlage), S. 3, der Pläne 2024 bis 2027 (REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage, HH2025_ANL3, HH2026_ANL3, HH2027_ANL3). F = Festsetzung (Ist, im Folgeplan genannt), P = Planung (vorläufige Kreisumlage). Einzelwerte mit Quelle in `kreisumlage_reihe.csv`.

| Gemeinde | 2023 | 2024 | 2025 | 2026 | 2027 | je EW 2027 |
|---|---:|---:|---:|---:|---:|---:|
| Leuna | 10.109.717 F | 28.522.917 F | 85.911.386 F | 13.678.844 F | 30.565.047 P | 2181 |
| Merseburg | 16.705.590 F | 16.565.208 F | 17.922.924 F | 18.659.986 F | 20.057.248 P | 582 |
| Landsberg | 10.386.148 F | 9.789.759 F | 11.913.706 F | 12.816.704 F | 9.944.829 P | 677 |
| Schkopau | 8.977.335 F | 7.935.051 F | 11.219.988 F | 10.050.270 F | 8.624.545 P | 810 |
| Kabelsketal | 5.263.820 F | 6.659.628 F | 5.315.869 F | 6.399.871 F | 6.893.919 P | 775 |
| Teutschenthal | 5.274.474 F | 4.653.189 F | 6.504.517 F | 6.447.836 F | 6.812.165 P | 524 |
| Bad Dürrenberg | 4.531.455 F | 4.376.132 F | 4.948.688 F | 5.471.334 F | 5.127.608 P | 448 |
| Wettin-Löbejün | 4.182.826 F | 3.719.020 F | 4.263.545 F | 4.673.085 F | 5.038.273 P | 533 |
| Salzatal | 4.719.061 F | 4.376.002 F | 4.972.414 F | 5.776.655 F | 4.972.253 P | 445 |
| Petersberg | 4.129.837 F | 3.400.923 F | 4.375.387 F | 3.597.269 F | 4.731.131 P | 513 |
| Querfurt | 4.388.985 F | 3.894.770 F | 4.560.779 F | 4.838.180 F | 4.392.218 P | 445 |
| Bad Lauchstädt | 3.509.598 F | 3.525.398 F | 3.895.187 F | 4.276.270 F | 4.334.001 P | 487 |
| Braunsbedra | 4.149.410 F | 4.345.125 F | 4.147.569 F | 5.131.321 F | 4.236.702 P | 414 |
| Mücheln | 3.314.522 F | 3.278.186 F | 3.807.927 F | 3.823.043 F | 3.394.295 P | 422 |
| Farnstädt | 613.524 F | 603.834 F | 803.100 F | 1.340.990 F | 1.683.031 P | 1187 |
| Obhausen | 846.701 F | 803.870 F | 896.214 F | 1.234.594 F | 1.004.603 P | 476 |
| Steigra | 403.474 F | 482.059 F | 504.575 F | 518.876 F | 579.552 P | 563 |
| Barnstädt | 437.121 F | 332.392 F | 359.372 F | 441.591 F | 506.119 P | 569 |
| Schraplau | 460.412 F | 307.131 F | 433.305 F | 472.271 F | 473.416 P | 473 |
| Nemsdorf-Göhrendorf | 466.746 F | 280.652 F | 313.877 F | 506.339 F | 283.775 P | 354 |
| **Summe** | 92.870.756 | 107.851.246 | 177.070.329 | 110.155.329 | 123.654.730 | 682 |

**Planung gegen Festsetzung desselben Jahres** (Abweichung = Festsetzung − Planung)

| Gemeinde | 2024 Planung | 2024 Festsetzung | Abw. | 2025 Planung | 2025 Festsetzung | Abw. | 2026 Planung | 2026 Festsetzung | Abw. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bad Dürrenberg | 4.376.576 | 4.376.132 | -444 | 4.948.683 | 4.948.688 | 5 | 5.472.398 | 5.471.334 | -1.064 |
| Bad Lauchstädt | 3.532.729 | 3.525.398 | -7.331 | 3.898.519 | 3.895.187 | -3.332 | 4.277.297 | 4.276.270 | -1.027 |
| Barnstädt | 332.393 | 332.392 | -1 | 359.372 | 359.372 | 0 | 441.591 | 441.591 | 0 |
| Braunsbedra | 4.345.291 | 4.345.125 | -166 | 4.147.545 | 4.147.569 | 24 | 5.131.316 | 5.131.321 | 5 |
| Farnstädt | 603.835 | 603.834 | -1 | 803.100 | 803.100 | -0 | 1.340.991 | 1.340.990 | -1 |
| Kabelsketal | 6.659.628 | 6.659.628 | -0 | 5.315.870 | 5.315.869 | -1 | 6.400.047 | 6.399.871 | -176 |
| Landsberg | 9.789.760 | 9.789.759 | -1 | 11.913.689 | 11.913.706 | 17 | 12.546.358 | 12.816.704 | 270.346 |
| Leuna | 28.522.811 | 28.522.917 | 106 | 85.911.387 | 85.911.386 | -1 | 13.678.844 | 13.678.844 | 0 |
| Merseburg | 16.565.208 | 16.565.208 | -0 | 17.917.665 | 17.922.924 | 5.259 | 18.659.943 | 18.659.986 | 43 |
| Mücheln | 3.277.131 | 3.278.186 | 1.055 | 3.793.842 | 3.807.927 | 14.085 | 3.823.205 | 3.823.043 | -162 |
| Nemsdorf-Göhrendorf | 280.652 | 280.652 | -0 | 313.877 | 313.877 | -0 | 506.340 | 506.339 | -1 |
| Obhausen | 803.870 | 803.870 | -0 | 896.214 | 896.214 | 0 | 1.234.594 | 1.234.594 | 0 |
| Petersberg | 3.390.360 | 3.400.923 | 10.563 | 4.375.361 | 4.375.387 | 26 | 3.597.259 | 3.597.269 | 10 |
| Querfurt | 3.894.781 | 3.894.770 | -11 | 4.560.779 | 4.560.779 | 0 | 4.838.336 | 4.838.180 | -156 |
| Salzatal | 4.376.003 | 4.376.002 | -1 | 4.972.414 | 4.972.414 | -0 | 5.776.652 | 5.776.655 | 3 |
| Schkopau | 7.935.052 | 7.935.051 | -1 | 11.219.989 | 11.219.988 | -1 | 10.050.271 | 10.050.270 | -1 |
| Schraplau | 307.131 | 307.131 | -0 | 433.305 | 433.305 | -0 | 472.271 | 472.271 | 0 |
| Steigra | 482.060 | 482.059 | -1 | 504.576 | 504.575 | -1 | 518.877 | 518.876 | -1 |
| Teutschenthal | 4.653.728 | 4.653.189 | -539 | 6.503.104 | 6.504.517 | 1.413 | 6.447.836 | 6.447.836 | 0 |
| Wettin-Löbejün | 3.716.110 | 3.719.020 | 2.910 | 4.263.519 | 4.263.545 | 26 | 4.673.059 | 4.673.085 | 26 |

## 5. Mittelbar zugeordnet: Leistungen des Landkreises, die einer Gemeinde zugutekommen [R]

Getrennt von den direkten Zahlungen (Abschnitte 1–3). Es sind überwiegend Pflichtaufgaben des Landkreises (Schulen, Kreisstraßen, ÖPNV), die am Ort wirken; die Zuordnung sagt nichts darüber, wer sie nutzt. Sicherheit: hoch = Ort im Plan genannt; mittel = Ortsteil genannt oder Aufteilung nach Produktname; niedrig = auf mehrere Gemeinden gleich verteilt oder über einen Schlüssel geschätzt. Investitionssalden können negativ sein, wenn Fördermittel in einem Jahr höher sind als die Auszahlungen desselben Jahres.

| Kategorie | Inhalt |
|---|---|
| mittelbar_standort | Zuschussbedarf von Einrichtungen am Standort (Schulen, Wohnheime) |
| mittelbar_invest | Investitionen dieser Einrichtungen, Auszahlungen minus Einzahlungen |
| mittelbar_anlage | Erhaltung und Investitionen mit Ortsangabe (z. B. Kreisstraßen) |
| mittelbar_rw_kanal | Kostenanteile an Regenwasserkanälen von Gemeinden und Abwasserverbänden beim Kreisstraßenbau |
| mittelbar_linie5 | Straßenbahn Linie 5, Landkreisanteil nach Haltestellen (Schätzung) |

| Gemeinde | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Summe 2024–2030 | je EW und Jahr | davon Sicherheit niedrig |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Merseburg | 5.175.543 | 5.913.270 | 6.988.280 | 8.209.267 | 13.479.900 | 8.688.017 | 5.703.117 | 54.157.393 | 224 | 8.550.354 |
| Leuna | 3.806.503 | 4.173.244 | 3.643.630 | 5.067.683 | 4.576.450 | 4.238.083 | 4.178.783 | 29.684.378 | 303 | 5.200.275 |
| Landsberg | 2.195.142 | 1.996.319 | 2.972.800 | 4.797.400 | 6.586.100 | 6.070.800 | 2.966.000 | 27.584.561 | 268 | 3.573.000 |
| Mücheln | 1.108.601 | 1.110.817 | 2.751.350 | 3.568.350 | 4.164.600 | 4.028.750 | 1.681.450 | 18.413.917 | 327 | 750.000 |
| Wettin-Löbejün | 1.283.500 | 2.202.087 | 556.000 | 3.600.000 | 2.092.400 | 2.321.900 | 2.336.300 | 14.392.188 | 218 | 92.500 |
| Querfurt | 1.135.667 | 1.287.548 | 2.627.100 | 1.747.500 | 1.559.400 | 1.674.200 | 1.600.500 | 11.631.915 | 168 | 0 |
| Petersberg | 503.358 | 505.512 | 1.951.000 | 590.300 | 2.381.100 | 1.506.800 | 1.083.700 | 8.521.769 | 132 | 1.648.500 |
| Braunsbedra | 1.105.178 | 1.006.658 | 2.457.250 | 1.587.700 | 699.150 | 703.350 | 704.250 | 8.263.536 | 115 | 136.000 |
| Teutschenthal | 336.313 | 420.748 | 1.529.800 | 427.800 | 3.905.200 | 568.000 | 271.600 | 7.459.462 | 82 | 0 |
| Schkopau | 537.017 | 580.752 | 781.540 | 2.595.467 | 957.600 | 1.099.067 | 704.767 | 7.256.209 | 97 | 3.193.263 |
| Kabelsketal | 427.609 | 442.957 | 596.200 | 1.402.800 | 1.651.100 | 2.154.900 | 541.900 | 7.217.466 | 116 | 2.524.500 |
| Salzatal | 491.840 | 0 | 32.000 | 184.500 | 1.127.000 | 4.752.000 | 152.000 | 6.739.340 | 86 | 92.500 |
| Bad Lauchstädt | 469.975 | 550.598 | 547.500 | 654.700 | 795.400 | 971.900 | 758.400 | 4.748.473 | 76 | 0 |
| Bad Dürrenberg | 298.851 | 397.177 | 474.050 | 751.833 | 534.000 | 555.833 | 499.833 | 3.511.578 | 44 | 3.241.578 |
| Farnstädt | 0 | 0 | 100.000 | 1.022.000 | 10.000 | 11.500 | 11.500 | 1.155.000 | 116 | 0 |
| Nemsdorf-Göhrendorf | 0 | 0 | 0 | 900.000 | 0 | 0 | 0 | 900.000 | 161 | 0 |
| Steigra | 0 | 0 | 75.000 | 25.000 | 25.000 | 625.000 | 0 | 750.000 | 104 | 750.000 |

**Nach Kategorie, alle Gemeinden**

| Kategorie | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|---:|
| mittelbar_standort | 17.081.992 | 18.204.623 | 17.936.100 | 19.908.800 | 15.531.200 | 14.560.700 | 15.005.700 |
| mittelbar_invest | – | – | 70.400 | 4.400.100 | 10.796.000 | 9.956.000 | 1.100.000 |
| mittelbar_anlage | – | – | 5.879.700 | 8.506.400 | 15.009.200 | 12.114.400 | 4.085.400 |
| mittelbar_rw_kanal | – | – | 1.353.000 | 1.426.000 | 4.000 | 4.000 | 4.000 |
| mittelbar_linie5 | 1.793.105 | 2.383.065 | 2.844.300 | 2.891.000 | 3.204.000 | 3.335.000 | 2.999.000 |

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
| Gemeinde und Kategorie | nicht aufgeteilt | invest_zuweisung |  | 2025 | Ergebnis | 2.993.618 | 1.010.000 | 196 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_standort |  | 2027 | Ansatz | 3.115.850 | 1.142.600 | 173 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2027 | Ansatz | 1.905.500 | 225.500 | 745 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_invest |  | 2028 | Finanzplanung | 2.000.000 | 400.000 | 400 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_invest |  | 2028 | Finanzplanung | 4.010.000 | 2.612.000 | 54 % |
| Gemeinde und Kategorie | Wettin-Löbejün | mittelbar_invest |  | 2027 | Ansatz | 1.409.600 | 50.500 | 2691 % |
| Gemeinde und Kategorie | Braunsbedra | mittelbar_standort |  | 2026 | Ansatz | 1.744.000 | 768.200 | 127 % |
| Gemeinde und Kategorie | Wettin-Löbejün | mittelbar_invest |  | 2026 | Ansatz | -913.900 | 50.500 | -1910 % |
| Gemeinde und Kategorie | Salzatal | mittelbar_anlage |  | 2028 | Finanzplanung | 1.125.000 | 182.500 | 516 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_anlage |  | 2028 | Finanzplanung | 1.865.200 | 960.800 | 94 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_anlage |  | 2028 | Finanzplanung | 1.022.000 | 133.200 | 667 % |
| Gemeinde und Kategorie | Teutschenthal | mittelbar_anlage |  | 2029 | Finanzplanung | 250.000 | 1.118.300 | -78 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_standort |  | 2024 | Ergebnis | 2.195.142 | 1.354.400 | 62 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_standort |  | 2026 | Ansatz | 2.165.800 | 1.354.400 | 60 % |
| Gemeinde und Kategorie | nicht aufgeteilt | invest_zuweisung |  | 2026 | Ansatz | 1.817.000 | 1.010.000 | 80 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_anlage |  | 2026 | Ansatz | 307.000 | 1.055.500 | -71 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_standort |  | 2026 | Ansatz | 1.848.950 | 1.142.600 | 62 % |
| Gemeinde und Kategorie | Merseburg | mittelbar_anlage |  | 2030 | Finanzplanung | 15.200 | 694.950 | -98 % |
| Gemeinde und Kategorie | Kabelsketal | mittelbar_anlage |  | 2030 | Finanzplanung | 110.000 | 781.000 | -86 % |
| Gemeinde und Kategorie | Leuna | mittelbar_invest |  | 2027 | Ansatz | -335.000 | 307.500 | -209 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2030 | Finanzplanung | 883.450 | 254.450 | 247 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2027 | Ansatz | 881.450 | 254.450 | 246 % |
| Gemeinde und Kategorie | Leuna | mittelbar_invest |  | 2028 | Finanzplanung | 915.500 | 307.500 | 198 % |
| Gemeinde und Kategorie | Kabelsketal | mittelbar_anlage |  | 2026 | Ansatz | 185.500 | 781.000 | -76 % |
| Gemeinde und Kategorie | Querfurt | mischnutzung |  | 2026 | Ansatz | 848.100 | 267.100 | 218 % |
| Gemeinde und Kategorie | Braunsbedra | mittelbar_anlage |  | 2026 | Ansatz | 593.250 | 13.250 | 4377 % |
| Gemeinde und Kategorie | Steigra | mittelbar_anlage |  | 2029 | Finanzplanung | 625.000 | 50.000 | 1150 % |
| Gemeinde und Kategorie | Landsberg | mittelbar_anlage |  | 2030 | Finanzplanung | 1.619.000 | 1.055.500 | 53 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_invest |  | 2027 | Ansatz | -532.000 | 20.000 | -2760 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_anlage |  | 2027 | Ansatz | 410.000 | 960.800 | -57 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_anlage |  | 2029 | Finanzplanung | 632.500 | 133.200 | 375 % |
| Gemeinde und Kategorie | Kabelsketal | mittelbar_anlage |  | 2028 | Finanzplanung | 1.261.000 | 781.000 | 61 % |
| Gemeinde und Kategorie | Querfurt | invest_eigenanteil |  | 2030 | Finanzplanung | 4.000 | 471.700 | -99 % |
| Gemeinde und Kategorie | Querfurt | mischnutzung |  | 2025 | Ergebnis | 719.271 | 267.100 | 169 % |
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
| Gemeinde und Kategorie | Landsberg | mischnutzung |  | 2026 | Ansatz | 535.300 | 297.700 | 80 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2030 | Finanzplanung | 500 | 225.500 | -100 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2028 | Finanzplanung | 34.450 | 254.450 | -86 % |
| Gemeinde und Kategorie | Petersberg | mittelbar_invest |  | 2026 | Ansatz | 220.000 | 20.000 | 1000 % |
| Gemeinde und Kategorie | Leuna | mittelbar_anlage |  | 2029 | Finanzplanung | 64.450 | 254.450 | -75 % |
| Gemeinde und Kategorie | Landsberg | mischnutzung |  | 2028 | Finanzplanung | 452.200 | 297.700 | 52 % |
| Gemeinde und Kategorie | Salzatal | mittelbar_anlage |  | 2026 | Ansatz | 30.000 | 182.500 | -84 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2026 | Ansatz | 75.500 | 225.500 | -67 % |
| Gemeinde und Kategorie | Schkopau | mittelbar_anlage |  | 2029 | Finanzplanung | 350.500 | 225.500 | 55 % |
| Gemeinde und Kategorie | Mücheln | mittelbar_anlage |  | 2030 | Finanzplanung | 8.500 | 133.200 | -94 % |
| Einzelposten | nicht aufgeteilt | invest_zuweisung | 36111 531204 Förderung von Kindern in Tageseinrichtungen/Tagespflege § | 2025 | Ergebnis | 2.769.789 | 510.000 | 443 % |
| Einzelposten | Querfurt | freiwillig_standort | 25212 Burg Querfurt | 2030 | Finanzplanung | 2.905.600 | 1.795.700 | 62 % |
| Einzelposten | nicht aufgeteilt | invest_zuweisung | 36111 531204 Förderung von Kindern in Tageseinrichtungen/Tagespflege § | 2026 | Ansatz | 1.417.000 | 510.000 | 178 % |
| Einzelposten | nicht aufgeteilt | erstattung_von_gemeinde | 36331 448204 Hilfen zur Erziehung: Erstattung von Gemeinden/Gemeindeve | 2024 | Ergebnis | 830.068 | 228.000 | 264 % |
| Einzelposten | Querfurt | mischnutzung | 42412 Mehrzweckhalle Querfurt | 2026 | Ansatz | 848.100 | 267.100 | 218 % |
| Einzelposten | nicht aufgeteilt | erstattung | 12711 545200 Rettungsdienst: Erstattungen an Gemeinden/ Gemeindeverbän | 2026 | Ansatz | 100.000 | 600.000 | -83 % |
| Einzelposten | nicht aufgeteilt | erstattung | 12711 545200 Rettungsdienst: Erstattungen an Gemeinden/ Gemeindeverbän | 2025 | Ergebnis | 124.704 | 600.000 | -79 % |
| Einzelposten | Querfurt | mischnutzung | 42412 Mehrzweckhalle Querfurt | 2025 | Ergebnis | 719.271 | 267.100 | 169 % |
| Einzelposten | kreisweit | freiwillig_kreisweit | 57511 Tourismus | 2025 | Ergebnis | 244.750 | 580.500 | -58 % |
| Einzelposten | kreisweit | freiwillig_kreisweit | 57511 Tourismus | 2024 | Ergebnis | 254.923 | 580.500 | -56 % |
| Einzelposten | nicht aufgeteilt | erstattung_von_gemeinde | 36331 448204 Hilfen zur Erziehung: Erstattung von Gemeinden/Gemeindeve | 2025 | Ergebnis | 548.496 | 228.000 | 141 % |
| Einzelposten | Querfurt | invest_eigenanteil | 25212 Burg Querfurt: Investitionen, Auszahlungen minus Einzahlungen | 2029 | Finanzplanung | 177.900 | 497.100 | -64 % |
| Einzelposten | nicht aufgeteilt | invest_zuweisung | 54711 531210 ÖPNV: Zuweisungen an Gemeinden für Investitionen im ÖPNV | 2025 | Ergebnis | 223.829 | 535.000 | -58 % |
| Einzelposten | nicht aufgeteilt | erstattung | 12121 545200 Wahlen: Erstattungen an Gemeinden/ Gemeindeverbände | 2026 | Ansatz | 405.000 | 137.769 | 194 % |
| Einzelposten | Wettin-Löbejün | mischnutzung | 42414 Sporthalle Wettin | 2027 | Ansatz | 622.600 | 356.100 | 75 % |
| Einzelposten | Merseburg | mischnutzung | 42411 Merseburger Rischmühlen-Halle | 2025 | Ergebnis | 648.545 | 383.500 | 69 % |
| Einzelposten | Landsberg | mischnutzung | 42415 Sporthalle Landsberg | 2026 | Ansatz | 535.300 | 297.700 | 80 % |
| Einzelposten | nicht aufgeteilt | lfd_zuweisung | 54711 531207 ÖPNV: Zuweisungen für laufende Zwecke an Gemeinden und Ge | 2024 | Ergebnis | 544.313 | 309.000 | 76 % |
| Einzelposten | kreisweit | freiwillig_kreisweit | 53611 Breitband | 2024 | Ergebnis | 164.585 | 370.600 | -56 % |
| Einzelposten | Landsberg | mischnutzung | 42415 Sporthalle Landsberg | 2028 | Finanzplanung | 452.200 | 297.700 | 52 % |
| Einzelposten | nicht aufgeteilt | erstattung_von_gemeinde | 36111 448203 Förderung von Kindern in Tageseinrichtungen/Tagespflege § | 2025 | Ergebnis | 36.085 | 150.000 | -76 % |
| Einzelposten | Merseburg | mischnutzung | 42413 Turnhalle Dürerstraße Merseburg | 2026 | Ansatz | 267.600 | 159.800 | 67 % |
| Einzelposten | nicht aufgeteilt | erstattung_von_gemeinde | 36343 448204 Eingliederungshilfe für seelisch behinderte Kinder und: E | 2024 | Ergebnis | 117.158 | 10.000 | 1072 % |

