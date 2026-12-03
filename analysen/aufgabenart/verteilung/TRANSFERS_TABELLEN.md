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
| am_standort | sondereffekt | 3.139.240 | 3.344.300 | 3.391.000 | 3.704.000 | 3.835.000 | 3.499.000 | 20.912.540 |
| an_gemeinde | erstattung | 8.545.164 | 9.266.400 | 9.377.400 | 9.507.400 | 9.672.400 | 9.567.400 | 55.936.164 |
| an_gemeinde | invest_zuweisung | 2.993.618 | 1.817.000 | 1.010.000 | 1.045.000 | 570.000 | 605.000 | 8.040.618 |
| an_gemeinde | lfd_zuweisung | 37.902.235 | 40.490.100 | 40.235.900 | 40.723.400 | 41.869.400 | 43.159.600 | 244.380.635 |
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
| am_standort | sondereffekt | Streckengemeinden (Aufteilung offen) | 3.139.240 | 3.344.300 | 3.391.000 | 3.704.000 | 3.835.000 | 3.499.000 |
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

## 5. Ausreißer einzelner Jahre [Muster]

Regel: Ein Jahr weicht um mehr als 50 % und mehr als 100 TEUR vom Median der Reihe ab. Ein Ausreißer ist ein Hinweis, kein Urteil.

| Ebene | Gemeinde | Kategorie | Posten | Jahr | Wertart | Betrag | Median | Abweichung |
|---|---|---|---|---|---|---:|---:|---:|
| Gemeinde und Kategorie | nicht aufgeteilt | invest_zuweisung |  | 2025 | Ergebnis | 2.993.618 | 1.027.500 | 191 % |
| Gemeinde und Kategorie | nicht aufgeteilt | invest_zuweisung |  | 2026 | Ansatz | 1.817.000 | 1.027.500 | 77 % |
| Gemeinde und Kategorie | Querfurt | mischnutzung |  | 2026 | Ansatz | 848.100 | 267.850 | 217 % |
| Gemeinde und Kategorie | Querfurt | invest_eigenanteil |  | 2030 | Finanzplanung | 4.000 | 471.700 | -99 % |
| Gemeinde und Kategorie | Querfurt | mischnutzung |  | 2025 | Ergebnis | 719.271 | 267.850 | 169 % |
| Gemeinde und Kategorie | Querfurt | invest_eigenanteil |  | 2029 | Finanzplanung | 181.900 | 471.700 | -61 % |
| Gemeinde und Kategorie | Landsberg | mischnutzung |  | 2026 | Ansatz | 535.300 | 303.200 | 77 % |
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

