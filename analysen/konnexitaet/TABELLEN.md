# Konnexität – Tabellen (erzeugt)

> Erzeugt mit `python3 -I analysen/konnexitaet/konnexitaet.py` aus `db/haushalt.sqlite`. Beträge in TEUR. Quelle HH 2027 (`HH2027_T1`), Seiten je Zeile. 2025 Ergebnis, 2027 Plan, 2030 Finanzplanung. Kennzeichen: [R] Rechnung, [E] Einstufung, [M] Modellrechnung. Durchleitungen herausgerechnet (Abschnitt 4).

## 1 Aufgaben 2027: Kosten, Erstattungen, Lücke

| Nr. | Aufgabe | Wirkungskreis [E] | Aufwand ohne Durchleitung | davon Personal | Bund | Land zweckgebunden | Gemeinden und Dritte | Zuschussbedarf im Produkt [R] | FAG-Zuweisung zugeordnet [E] | Gemeinkosten [M] | Lücke [R][M] | Seiten |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| B1 | SGB II und BKGG: Unterkunft, Heizung, Bildung und Teilhabe | eigener WK, Pflicht | 39.346,9 | 843,2 | 22.147,6 | 0,0 | 554,6 | 16.668,7 | 4.383,7 | 462,1 | **12.747,1** | 562–607 |
| B2 | SGB II Optionskommune: Grundsicherungsgeld und Eingliederung | eigener WK, Pflicht | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | **0,0** | 569–571 |
| B3 | Grundsicherung im Alter und bei Erwerbsminderung (SGB XII, 4. Kapitel) | übertragen | 15.202,0 | 1.131,7 | 13.579,6 | 0,0 | 485,0 | 1.137,4 | 0,0 | 620,3 | **1.757,7** | 557–560 |
| B4 | Sozialhilfe: Lebensunterhalt, Gesundheit, besondere Lebenslagen (SGB XII) | eigener WK, Pflicht | 5.539,7 | 743,9 | 0,0 | 7,0 | 109,5 | 5.423,2 | 0,0 | 407,7 | **5.830,9** | 545–555 |
| B5 | Hilfe zur Pflege (SGB XII, 7. Kapitel) | Landesaufgabe, Kreis herangezogen | 593,3 | 591,7 | 0,0 | 0,0 | 0,0 | 593,3 | 0,0 | 324,3 | **917,6** | 548–549 |
| B6 | Eingliederungshilfe (SGB IX) | Landesaufgabe, Kreis herangezogen | 2.970,9 | 2.958,2 | 0,0 | 81,5 | 0,0 | 2.889,4 | 0,0 | 1.621,3 | **4.510,7** | 595–596 |
| B7 | Asylbewerberleistungen und Aufnahme | übertragen | 20.249,1 | 1.016,7 | 0,0 | 18.911,7 | 237,0 | 1.100,4 | 0,0 | 557,2 | **1.657,6** | 575–593 |
| B8 | Unterhaltsvorschuss | übertragen | 13.140,2 | 1.259,7 | 0,0 | 6.734,0 | 3.150,0 | 3.256,2 | 0,0 | 690,4 | **3.946,6** | 626–627 |
| B9 | Wohngeld, Elterngeld, BAföG, Häftlingshilfe | übertragen | 1.498,7 | 1.482,5 | 0,0 | 13,9 | 0,0 | 1.484,8 | 0,0 | 812,5 | **2.297,3** | 457–676 |
| B10 | Kinder- und Jugendhilfe (ohne Kita und UMA) | eigener WK, Pflicht | 57.466,2 | 8.133,5 | 140,0 | 2.375,4 | 2.445,8 | 52.505,0 | 10.459,6 | 4.457,9 | **46.503,3** | 633–673 |
| B11 | Unbegleitete minderjährige Ausländer (UMA) | eigener WK, Pflicht | 5.060,3 | 138,2 | 0,0 | 4.930,0 | 5,0 | 125,3 | 0,0 | 75,7 | **201,0** | 650–651 |
| B12 | Kindertagesbetreuung | eigener WK, Pflicht | 23.036,2 | 1.393,7 | 0,0 | 5.025,7 | 174,0 | 17.836,5 | 0,0 | 763,9 | **18.600,4** | 629–631 |
| L1 | Schülerbeförderung | eigener WK, Pflicht | 14.180,9 | 248,6 | 0,0 | 0,0 | 0,0 | 14.180,9 | 2.116,6 | 136,3 | **12.200,6** | 454–455 |
| L2 | Schulträgerschaft (Schulen, Schülerwohnheime, Schulsporthallen) | eigener WK, Pflicht | 35.484,0 | 6.000,4 | 55,8 | 50,0 | 3.393,4 | 31.979,3 | 0,0 | 3.288,7 | **35.268,0** | 374–492 |
| L3 | Kreisstraßen | eigener WK, Pflicht | 9.835,6 | 1.066,0 | 3,6 | 0,3 | 2.275,8 | 7.555,9 | 2.626,3 | 584,3 | **5.513,9** | 743–744 |
| L4 | ÖPNV | eigener WK, Pflicht | 25.586,2 | 218,6 | 0,0 | 10.557,0 | 271,8 | 14.757,4 | 0,0 | 119,8 | **14.877,2** | 618–619 |
| L5 | Gesundheitsamt | übertragen | 5.186,2 | 4.033,3 | 0,0 | 315,0 | 421,5 | 4.479,1 | 0,0 | 2.210,6 | **6.689,7** | 691–705 |
| L6 | Veterinär- und Lebensmittelüberwachung | übertragen | 2.930,8 | 2.667,0 | 0,0 | 0,1 | 256,9 | 2.692,3 | 0,0 | 1.461,7 | **4.154,0** | 681–688 |
| L7 | Übrige Aufgaben im übertragenen Wirkungskreis (Ordnung, Verkehr, Ausländerbehörde, Bauaufsicht, Umwelt) | übertragen | 18.753,5 | 15.408,5 | 41,2 | 360,1 | 8.365,7 | 9.986,5 | 0,0 | 8.445,2 | **18.431,7** | 321–759 |
| L8 | Übrige Pflichtaufgaben im eigenen Wirkungskreis (Brandschutz, Betreuungsbehörde, Schuldnerberatung, Wohlfahrtspflege) | eigener WK, Pflicht | 5.124,6 | 2.972,4 | 0,0 | 453,9 | 257,6 | 4.413,1 | 0,0 | 1.629,1 | **6.042,2** | 359–613 |
| | **Summe Aufgaben aus Bundesgesetzen (B)** | | 184.103,5 | 19.693,0 | 35.867,2 | 38.079,2 | 7.160,9 | 103.020,2 | 14.843,3 | 10.793,5 | **98.970,4** | |
| | **Summe Aufgaben aus Landesgesetzen (L)** | | 117.081,8 | 32.614,8 | 100,6 | 11.736,4 | 15.242,7 | 90.044,5 | 4.742,9 | 17.875,7 | **103.177,3** | |
| | **Summe alle** | | 301.185,3 | 52.307,8 | 35.967,8 | 49.815,6 | 22.403,6 | 193.064,7 | 19.586,2 | 28.669,2 | **202.147,7** | |

## 1 Aufgaben 2025: Kosten, Erstattungen, Lücke

| Nr. | Aufgabe | Wirkungskreis [E] | Aufwand ohne Durchleitung | davon Personal | Bund | Land zweckgebunden | Gemeinden und Dritte | Zuschussbedarf im Produkt [R] | FAG-Zuweisung zugeordnet [E] | Gemeinkosten [M] | Lücke [R][M] | Seiten |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| B1 | SGB II und BKGG: Unterkunft, Heizung, Bildung und Teilhabe | eigener WK, Pflicht | 36.855,9 | 957,7 | 21.019,3 | 0,0 | 546,9 | 15.293,0 | 4.884,3 | 382,1 | **10.790,8** | 562–607 |
| B2 | SGB II Optionskommune: Grundsicherungsgeld und Eingliederung | eigener WK, Pflicht | 5,8 | 0,0 | 5,7 | 0,0 | 0,1 | 0,0 | 0,0 | 0,0 | **0,0** | 569–571 |
| B3 | Grundsicherung im Alter und bei Erwerbsminderung (SGB XII, 4. Kapitel) | übertragen | 14.125,9 | 882,2 | 12.719,2 | 0,0 | 488,1 | 918,5 | 0,0 | 352,0 | **1.270,5** | 557–560 |
| B4 | Sozialhilfe: Lebensunterhalt, Gesundheit, besondere Lebenslagen (SGB XII) | eigener WK, Pflicht | 4.494,4 | 684,0 | 0,0 | 0,0 | 149,8 | 4.344,6 | 0,0 | 272,9 | **4.617,4** | 545–555 |
| B5 | Hilfe zur Pflege (SGB XII, 7. Kapitel) | Landesaufgabe, Kreis herangezogen | 610,6 | 608,4 | 0,0 | 0,0 | 0,6 | 610,0 | 0,0 | 242,7 | **852,7** | 548–549 |
| B6 | Eingliederungshilfe (SGB IX) | Landesaufgabe, Kreis herangezogen | 2.497,3 | 2.477,1 | 0,0 | 77,9 | 4,1 | 2.415,3 | 0,0 | 988,3 | **3.403,5** | 595–596 |
| B7 | Asylbewerberleistungen und Aufnahme | übertragen | 17.145,0 | 896,4 | 0,0 | 14.958,6 | 1.098,1 | 1.088,3 | 0,0 | 357,6 | **1.445,9** | 575–593 |
| B8 | Unterhaltsvorschuss | übertragen | 11.985,6 | 1.145,9 | 0,0 | 6.454,7 | 1.982,6 | 3.548,4 | 0,0 | 457,2 | **4.005,5** | 626–627 |
| B9 | Wohngeld, Elterngeld, BAföG, Häftlingshilfe | übertragen | 1.336,6 | 1.263,1 | 0,0 | 10,8 | 6,5 | 1.319,4 | 0,0 | 503,9 | **1.823,3** | 457–676 |
| B10 | Kinder- und Jugendhilfe (ohne Kita und UMA) | eigener WK, Pflicht | 47.808,0 | 7.420,2 | 135,0 | 2.487,5 | 3.609,5 | 41.576,1 | 10.299,6 | 2.960,3 | **34.236,9** | 633–673 |
| B11 | Unbegleitete minderjährige Ausländer (UMA) | eigener WK, Pflicht | 5.160,9 | 118,5 | 0,0 | 4.834,4 | 12,5 | 314,0 | 0,0 | 47,3 | **361,2** | 650–651 |
| B12 | Kindertagesbetreuung | eigener WK, Pflicht | 23.461,9 | 1.145,6 | 0,0 | 6.971,3 | 56,5 | 16.434,1 | 0,0 | 457,1 | **16.891,2** | 629–631 |
| L1 | Schülerbeförderung | eigener WK, Pflicht | 10.633,5 | 243,2 | 0,0 | 0,0 | 6,0 | 10.627,5 | 2.123,7 | 97,0 | **8.600,8** | 454–455 |
| L2 | Schulträgerschaft (Schulen, Schülerwohnheime, Schulsporthallen) | eigener WK, Pflicht | 31.246,6 | 6.916,0 | 9,2 | 75,6 | 3.731,4 | 27.465,1 | 0,0 | 2.759,2 | **30.224,2** | 374–492 |
| L3 | Kreisstraßen | eigener WK, Pflicht | 15.240,8 | 1.129,5 | 3,6 | 0,4 | 2.000,4 | 13.236,5 | 2.614,9 | 450,6 | **11.072,2** | 743–744 |
| L4 | ÖPNV | eigener WK, Pflicht | 26.238,2 | 153,9 | 0,0 | 13.115,6 | 813,6 | 12.309,0 | 0,0 | 61,4 | **12.370,4** | 618–619 |
| L5 | Gesundheitsamt | übertragen | 5.166,7 | 4.079,8 | 0,0 | 1.337,3 | 399,6 | 3.609,3 | 0,0 | 1.627,7 | **5.237,0** | 691–705 |
| L6 | Veterinär- und Lebensmittelüberwachung | übertragen | 2.994,1 | 2.408,8 | 0,0 | 134,0 | 248,2 | 2.624,6 | 0,0 | 961,0 | **3.585,7** | 681–688 |
| L7 | Übrige Aufgaben im übertragenen Wirkungskreis (Ordnung, Verkehr, Ausländerbehörde, Bauaufsicht, Umwelt) | übertragen | 18.337,5 | 14.217,1 | 13,7 | 150,4 | 8.602,8 | 9.570,5 | 0,0 | 5.672,0 | **15.242,5** | 321–759 |
| L8 | Übrige Pflichtaufgaben im eigenen Wirkungskreis (Brandschutz, Betreuungsbehörde, Schuldnerberatung, Wohlfahrtspflege) | eigener WK, Pflicht | 4.667,3 | 2.975,0 | 0,0 | 354,2 | 111,6 | 4.201,5 | 0,0 | 1.186,9 | **5.388,5** | 359–613 |
| | **Summe Aufgaben aus Bundesgesetzen (B)** | | 165.488,0 | 17.599,3 | 33.879,1 | 35.795,3 | 7.955,4 | 87.861,6 | 15.183,9 | 7.021,3 | **79.699,0** | |
| | **Summe Aufgaben aus Landesgesetzen (L)** | | 114.524,7 | 32.123,4 | 26,6 | 15.167,4 | 15.913,4 | 83.644,0 | 4.738,7 | 12.815,8 | **91.721,2** | |
| | **Summe alle** | | 280.012,8 | 49.722,8 | 33.905,7 | 50.962,7 | 23.868,8 | 171.505,6 | 19.922,6 | 19.837,2 | **171.420,2** | |

## 1 Aufgaben 2030: Kosten, Erstattungen, Lücke

| Nr. | Aufgabe | Wirkungskreis [E] | Aufwand ohne Durchleitung | davon Personal | Bund | Land zweckgebunden | Gemeinden und Dritte | Zuschussbedarf im Produkt [R] | FAG-Zuweisung zugeordnet [E] | Gemeinkosten [M] | Lücke [R][M] | Seiten |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| B1 | SGB II und BKGG: Unterkunft, Heizung, Bildung und Teilhabe | eigener WK, Pflicht | 40.250,3 | 900,4 | 22.837,2 | 0,0 | 583,4 | 16.853,7 | 4.480,0 | 479,2 | **12.852,9** | 562–607 |
| B2 | SGB II Optionskommune: Grundsicherungsgeld und Eingliederung | eigener WK, Pflicht | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | **0,0** | 569–571 |
| B3 | Grundsicherung im Alter und bei Erwerbsminderung (SGB XII, 4. Kapitel) | übertragen | 17.187,6 | 1.208,5 | 15.489,6 | 0,0 | 485,0 | 1.213,0 | 0,0 | 643,2 | **1.856,2** | 557–560 |
| B4 | Sozialhilfe: Lebensunterhalt, Gesundheit, besondere Lebenslagen (SGB XII) | eigener WK, Pflicht | 5.790,1 | 794,4 | 0,0 | 7,0 | 109,5 | 5.673,6 | 0,0 | 422,8 | **6.096,4** | 545–555 |
| B5 | Hilfe zur Pflege (SGB XII, 7. Kapitel) | Landesaufgabe, Kreis herangezogen | 632,6 | 631,9 | 0,0 | 0,0 | 0,0 | 632,6 | 0,0 | 336,3 | **968,9** | 548–549 |
| B6 | Eingliederungshilfe (SGB IX) | Landesaufgabe, Kreis herangezogen | 3.169,2 | 3.159,0 | 0,0 | 81,5 | 0,0 | 3.087,7 | 0,0 | 1.681,3 | **4.769,0** | 595–596 |
| B7 | Asylbewerberleistungen und Aufnahme | übertragen | 20.318,2 | 1.085,8 | 0,0 | 18.911,7 | 237,0 | 1.169,5 | 0,0 | 577,9 | **1.747,4** | 575–593 |
| B8 | Unterhaltsvorschuss | übertragen | 15.945,1 | 1.345,3 | 0,0 | 8.463,0 | 3.650,0 | 3.832,1 | 0,0 | 716,0 | **4.548,1** | 626–627 |
| B9 | Wohngeld, Elterngeld, BAföG, Häftlingshilfe | übertragen | 1.598,5 | 1.583,3 | 0,0 | 13,9 | 0,0 | 1.584,6 | 0,0 | 842,7 | **2.427,3** | 457–676 |
| B10 | Kinder- und Jugendhilfe (ohne Kita und UMA) | eigener WK, Pflicht | 65.484,2 | 8.288,4 | 140,0 | 1.721,1 | 2.327,4 | 61.295,7 | 10.600,0 | 4.411,3 | **55.107,0** | 633–673 |
| B11 | Unbegleitete minderjährige Ausländer (UMA) | eigener WK, Pflicht | 5.069,7 | 147,6 | 0,0 | 4.930,0 | 5,0 | 134,7 | 0,0 | 78,6 | **213,3** | 650–651 |
| B12 | Kindertagesbetreuung | eigener WK, Pflicht | 23.250,0 | 1.474,5 | 0,0 | 3.627,7 | 174,0 | 19.448,3 | 0,0 | 784,8 | **20.233,1** | 629–631 |
| L1 | Schülerbeförderung | eigener WK, Pflicht | 14.227,0 | 296,9 | 0,0 | 0,0 | 0,0 | 14.227,0 | 2.116,6 | 158,0 | **12.268,4** | 454–455 |
| L2 | Schulträgerschaft (Schulen, Schülerwohnheime, Schulsporthallen) | eigener WK, Pflicht | 29.440,8 | 6.409,9 | 55,8 | 50,0 | 3.656,0 | 25.673,5 | 0,0 | 3.411,5 | **29.085,0** | 374–492 |
| L3 | Kreisstraßen | eigener WK, Pflicht | 11.863,3 | 1.138,4 | 3,6 | 0,3 | 2.436,8 | 9.422,6 | 2.626,3 | 605,9 | **7.402,2** | 743–744 |
| L4 | ÖPNV | eigener WK, Pflicht | 27.347,6 | 233,5 | 0,0 | 11.259,0 | 252,7 | 15.835,9 | 0,0 | 124,3 | **15.960,2** | 618–619 |
| L5 | Gesundheitsamt | übertragen | 5.395,5 | 4.299,7 | 0,0 | 315,9 | 320,0 | 4.789,9 | 0,0 | 2.288,4 | **7.078,3** | 691–705 |
| L6 | Veterinär- und Lebensmittelüberwachung | übertragen | 3.104,2 | 2.847,3 | 0,0 | 0,1 | 256,7 | 2.865,9 | 0,0 | 1.515,4 | **4.381,3** | 681–688 |
| L7 | Übrige Aufgaben im übertragenen Wirkungskreis (Ordnung, Verkehr, Ausländerbehörde, Bauaufsicht, Umwelt) | übertragen | 19.802,7 | 16.488,8 | 41,2 | 86,2 | 8.342,3 | 11.333,0 | 0,0 | 8.775,7 | **20.108,7** | 321–759 |
| L8 | Übrige Pflichtaufgaben im eigenen Wirkungskreis (Brandschutz, Betreuungsbehörde, Schuldnerberatung, Wohlfahrtspflege) | eigener WK, Pflicht | 5.368,2 | 3.174,3 | 0,0 | 416,9 | 260,4 | 4.690,9 | 0,0 | 1.689,4 | **6.380,3** | 359–613 |
| | **Summe Aufgaben aus Bundesgesetzen (B)** | | 198.695,5 | 20.619,1 | 38.466,8 | 37.755,9 | 7.571,3 | 114.925,5 | 15.080,0 | 10.973,9 | **110.819,4** | |
| | **Summe Aufgaben aus Landesgesetzen (L)** | | 116.549,3 | 34.888,8 | 100,6 | 12.128,4 | 15.524,9 | 88.838,7 | 4.742,9 | 18.568,6 | **102.664,4** | |
| | **Summe alle** | | 315.244,8 | 55.507,9 | 38.567,4 | 49.884,3 | 23.096,2 | 203.764,2 | 19.822,9 | 29.542,5 | **213.483,8** | |

## 2 Nach Wirkungskreis und Auftragskostenpauschale [R][M]

| Wirkungskreis [E] | Jahr | Zuschussbedarf im Produkt | Gemeinkosten [M] | Lücke vor Pauschale | Auftragskostenpauschale § 4 FAG | Lücke nach Pauschale | dto. mit Gemeinkostensatz Ist 2025 [M] |
|---|---|---:|---:|---:|---:|---:|---:|
| übertragen | 2025 | 22.679,0 | 9.931,4 | 32.610,4 | 32.890,1 | −279,7 | −279,7 |
| übertragen | 2026 | 25.273,1 | 12.905,3 | 38.178,4 | 33.903,5 | 4.274,9 | 2.410,4 |
| übertragen | 2027 | 24.136,7 | 14.798,0 | 38.934,7 | 34.006,3 | 4.928,4 | 902,0 |
| übertragen | 2028 | 24.902,1 | 14.981,7 | 39.883,8 | 34.100,0 | 5.783,8 | 1.802,0 |
| übertragen | 2029 | 26.082,0 | 14.942,9 | 41.024,9 | 34.200,0 | 6.824,9 | 3.171,0 |
| übertragen | 2030 | 26.788,0 | 15.359,2 | 42.147,2 | 34.300,0 | 7.847,2 | 4.001,3 |
| eigener WK, Pflicht | 2025 | 125.878,8 | 8.674,8 | 134.553,6 | – | – | – |
| eigener WK, Pflicht | 2026 | 139.133,7 | 10.743,6 | 149.877,3 | – | – | – |
| eigener WK, Pflicht | 2027 | 145.859,1 | 11.925,5 | 157.784,6 | – | – | – |
| eigener WK, Pflicht | 2028 | 145.121,6 | 12.009,8 | 157.131,4 | – | – | – |
| eigener WK, Pflicht | 2029 | 148.043,3 | 11.838,7 | 159.882,0 | – | – | – |
| eigener WK, Pflicht | 2030 | 153.433,0 | 12.165,7 | 165.598,7 | – | – | – |
| Landesaufgabe, Kreis herangezogen | 2025 | 3.025,3 | 1.231,0 | 4.256,3 | – | – | – |
| Landesaufgabe, Kreis herangezogen | 2026 | 3.453,8 | 1.642,4 | 5.096,2 | – | – | – |
| Landesaufgabe, Kreis herangezogen | 2027 | 3.482,7 | 1.945,7 | 5.428,4 | – | – | – |
| Landesaufgabe, Kreis herangezogen | 2028 | 3.551,8 | 1.967,4 | 5.519,2 | – | – | – |
| Landesaufgabe, Kreis herangezogen | 2029 | 3.647,2 | 1.962,7 | 5.609,9 | – | – | – |
| Landesaufgabe, Kreis herangezogen | 2030 | 3.720,3 | 2.017,6 | 5.737,9 | – | – | – |

Zuschussbedarf im Produkt hier nach Abzug der zugeordneten FAG-Zuweisungen. Auftragskostenpauschale: Konto 413101, S. 765; 2025 Ergebnis, 2026 Ansatz.

## 3 Gemeinkosten der Querschnittsdienste [M]

Pool = Zuschussbedarf (Aufwand minus Erträge) der Produkte mit Kennzeichen „interne Querschnittsleistung“ (T5). Verteilt nach dem Anteil am Personalaufwand aller Fachprodukte (ohne Querschnitt und Deckungsmittel).

| Produkt | Bezeichnung | S. | 2025 | 2027 | 2030 |
|---|---|---|---:|---:|---:|
| 11111 | Verwaltungssteuerung, Kreistag | 285 | 1.965,1 | 1.877,6 | 1.965,2 |
| 11112 | Beschäftigtenvertretung | 288 | 356,9 | 378,3 | 401,5 |
| 11115 | Controlling | 307 | 189,4 | 132,1 | 140,5 |
| 11121 | Finanzmanagement | 309 | 2.034,2 | 1.598,6 | 1.726,3 |
| 11122 | Rechnungsprüfung | 295 | 1.134,0 | 976,2 | 1.050,8 |
| 11131 | Zentrale Dienste | 712 | 1.007,5 | 1.056,6 | 1.101,1 |
| 11132 | Vergabestelle | 312 | 208,9 | 288,7 | 309,2 |
| 11141 | Personalmanagement | 315 | 3.331,8 | 7.193,1 | 7.457,4 |
| 11142 | Rechtsangelegenheiten | 318 | 577,1 | 738,9 | 725,7 |
| 11161 | Informationsverarbeitung | 324 | 4.852,2 | 9.746,2 | 10.373,4 |
| 11162 | Stabsstelle Organisation | 327 | 758,5 | 1.203,1 | 953,9 |
| 11163 | Datenschutz | 330 | 125,6 | 150,9 | 160,4 |
| 11164 | Stabsstelle für Informationssicherheit und Informationsfreiheit | 332 | 202,0 | 313,5 | 334,1 |
| 11171 | Immobilienmanagement | 715 | 5.452,5 | 7.304,5 | 7.025,8 |
| 11172 | Hochbaumanagement | 719 | 1.322,1 | 1.271,8 | 1.356,6 |
| | **Pool** | | 23.517,8 | 34.230,1 | 35.081,9 |
| | Personalaufwand der Fachprodukte | | 58.948,5 | 62.453,9 | 65.915,9 |
| | **Zuschlag je Euro Personalaufwand** | | 0.399 | 0.548 | 0.532 |

## 4 Durchleitungen (aus Grafik und Summen „ohne Durchleitung“ herausgerechnet) [E]

| Produkt | Ertragskonto | Aufwandskonto | Inhalt |
|---|---|---|---|
| 31241 | 419200 | 546400 | Grundsicherungsgeld SGB II (Bund) an das Jobcenter, S. 569 |
| 31251 | 419300 | 546500 | Eingliederung SGB II (Bund) an das Jobcenter, S. 571 |
| 31211 | 448000 | 531506 | Kostenerstattung vom Bund an den Eigenbetrieb für Arbeit, S. 562 |
| 36111 | 414107 | 531207 | Kita-Zuweisung des Landes an die Gemeinden, S. 629–630 |
| 36111 | 448104 | 545204 | Geschwisterregelung § 13 KiFöG (Land) an die Gemeinden, S. 629–630 |
| 54711 | 414114 | 531602 | Landesmittel Investitionen ÖPNV an die HAVAG, S. 618 (wie GELDGEBER_KONTEN.md) |
| 54711 | 414110 | 531210 | Landesmittel Investitionen ÖPNV an Gemeinden, S. 618 |

## 5 Ausdrücklich als Personal-, IT- oder Verwaltungskosten bezeichnete Erstattungen 2027

| Produkt | Konto | Bezeichnung | TEUR | S. |
|---|---|---|---:|---|
| 12281 | 448109 | Kostenerstattung vom Land - IT | 15,0 | 542 |
| 12281 | 448112 | Kostenerstattung vom Land - Personal | 197,9 | 542 |
| 36111 | 414105 | Zuweisungen vom Land - Personal | 203,2 | 629 |
| 36311 | 414105 | Zuweisungen vom Land - Personal | 356,2 | 639 |
| 36332 | 448107 | Kostenerstattung vom Land - Verwaltungskostenpauschale | 15,0 | 650 |
| 41431 | 414105 | Zuweisungen vom Land - Personal | 90,7 | 697 |
| | | **Summe** | **878,0** | |

## 6 Nicht einbezogene Fachprodukte (freiwillig, gebühren- oder entgeltfinanziert, Bürgerservice)

| Produkt | Bezeichnung | Einstufung T5 | Zuschussbedarf 2027 TEUR |
|---|---|---|---:|
| 11114 | Demografiebeauftragter | freiwillig | 146,3 |
| 11182 | Bürgerinformationsdienste | Pflicht_eigen_gestaltbar | 436,5 |
| 11183 | Kommunikation/Öffentlichkeitsarbeit | freiwillig | 531,9 |
| 12711 | Rettungsdienst | Pflicht_eigen_gebunden | −129,9 |
| 25211 | Kulturhistorisches Museum Schloss Merseburg | freiwillig | 883,3 |
| 25212 | Burg Querfurt | freiwillig | 1.618,1 |
| 25213 | Kreisbauernmuseum | freiwillig | 379,5 |
| 26311 | Kreismusikschule "J. J. Quantz" Merseburg | freiwillig | 1.066,3 |
| 26312 | Kreismusikschule "J. J. Quantz" Außenstelle Querfurt | freiwillig | 720,9 |
| 26313 | Kreismusikschule "Carl Loewe" Halle | freiwillig | 713,3 |
| 27111 | Kreisvolkshochschule Saalekreis | freiwillig | 438,4 |
| 28121 | Kulturförderung | freiwillig | 963,7 |
| 35172 | Sonstige soziale Angelegenheiten - Stabstelle Soziale Steuerung | freiwillig | 601,8 |
| 42111 | Förderung des Sports | freiwillig | 100,0 |
| 53611 | Breitband | freiwillig | 370,6 |
| 53710 | Abfallwirtschaft | Pflicht_eigen_gebunden | −425,7 |
| 53711 | BgA duale Systeme | Pflicht_eigen_gebunden | −2,7 |
| 57111 | Wirtschaftsförderung | freiwillig | 484,8 |
| 57311 | Wirtschaftliche Unternehmen | Pflicht_eigen_gestaltbar | 55,6 |
| 57511 | Tourismus | freiwillig | 591,6 |

## 7 Zuordnung der Produkte [E]

| Nr. | Produkte | Rechtsquelle der Aufgabe | Wirkungskreis-Beleg |
|---|---|---|---|
| B1 | 31211, 31221, 31231, 31261, 34511 | Bund (SGB II, BKGG), Zuweisung durch Land (Grundsicherungsgesetz LSA) | § 1 Abs. 1 Grundsicherungsgesetz LSA (R-Q25) |
| B2 | 31241, 31251 | Bund (§§ 6a, 6b SGB II) | § 1 Abs. 1 Grundsicherungsgesetz LSA (R-Q25), § 6b Abs. 2 SGB II (R-Q04) |
| B3 | 31161 | Bund (SGB XII), Zuweisung durch Land (AG SGB XII) | § 1 AG SGB XII (R-Q23), § 46a SGB XII (R-Q05) |
| B4 | 31111, 31141, 31151 | Bund (SGB XII), Zuweisung durch Land (AG SGB XII) | § 1 AG SGB XII (R-Q23) |
| B5 | 31121 | Bund (SGB XII), Träger ist das Land (AG SGB XII) | §§ 2–4 AG SGB XII (R-Q23) |
| B6 | 31411 | Bund (SGB IX), Träger ist das Land (AG SGB IX) | §§ 1, 2 AG SGB IX (R-Q24) |
| B7 | 31311, 31321, 31322, 31331, 31341, 31342, 31351 | Bund (AsylbLG), Zuweisung durch Land (AufnG) | § 1 Abs. 1, § 2 AufnG (R-Q26) |
| B8 | 34111 | Bund (UVG), Zuständigkeit und Kostenteilung durch Land (FamBeFöG) | §§ 23, 24 FamBeFöG LSA (R-Q36), Wirkungskreis laut HH |
| B9 | 34611, 36371, 24211, 34411 | Bund (WoGG, BEEG, BAföG, StrRehaG), Zuständigkeit durch Land | § 3 Abs. 3 AllgZustVO-Kom (R-Q37), sonst Wirkungskreis laut HH |
| B10 | 36231, 36251, 36311, 36321, 36331, 36341, 36342, 36343, 36351, 36352, 36353, 36354, 36363 | Bund (SGB VIII), Zuweisung durch Land (KJHG-LSA) | § 1 Abs. 3 KJHG-LSA (R-Q21) |
| B11 | 36332 | Bund (SGB VIII), Zuweisung durch Land (KJHG-LSA) | § 1 Abs. 3 KJHG-LSA (R-Q21) |
| B12 | 36111 | Bund (SGB VIII) und Land (KiFöG) | § 1 Abs. 3 KJHG-LSA (R-Q21), §§ 10–12b KiFöG (R-Q20) |
| L1 | 24111 | Land (SchulG LSA) | § 71 SchulG LSA (R-Q19), § 10 FAG (R-Q02) |
| L2 | 21611, 21612, 21613, 21615, 21616, 21619, 21620, 21621, 21622, 21624, 21625, 21711, 21712, 21713, 21714, 21715, 21911, 21912, 21913, 21914, 22111, 22116, 22117, 22118, 23111, 24321, 24322, 36711, 36712, 42411, 42412, 42413, 42414, 42415, 42416 | Land (SchulG LSA) | §§ 64, 70 SchulG LSA (R-Q19) |
| L3 | 54211 | Land (StrG LSA) | StrG LSA (R-Q31), § 11 FAG (R-Q02) |
| L4 | 54711 | Land (ÖPNVG LSA) | § 1 Abs. 2, § 8 ÖPNVG LSA (R-Q22) |
| L5 | 41411, 41431, 41441, 41442 | Land (GDG LSA, PsychKG LSA) und Bund (IfSG) | § 19 Abs. 2 GDG LSA (R-Q30), § 4 PsychKG LSA (R-Q33) |
| L6 | 12231, 12232, 12241 | Bund und EU (Fachrecht), Zuständigkeit durch Land | Wirkungskreis laut HH (R: nicht einzeln geprüft) |
| L7 | 11151, 12121, 12211, 12212, 12251, 12261, 12271, 12272, 12281, 12622, 12811, 51111, 51151, 52111, 52211, 52311, 55211, 55411, 55511, 56141, 56151 | Land und Bund (Fachrecht) | § 6 KVG LSA (R-Q01), einzeln Abschnitt B.5 in 06_RECHTSGRUNDLAGEN |
| L8 | 12621, 34311, 35171, 33111 | Land und Bund (Fachrecht) | § 3 BrSchG (R-Q27), § 5 SGB XII, § 11 SGB XII (R-Q05) |
