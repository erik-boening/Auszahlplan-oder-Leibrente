# Prüfprotokoll

## v13.4.3: Beschriftungen der LinkedIn-Folien

Gearbeitet wurde auf einer Kopie des in Power BI gespeicherten Stands von v13.4.2. Werte unverändert. Geprüft: 21 Testgruppen bestanden, darunter die neuen Folientexte, die Anteile 71 % und 72 % aus den Daten und die Einstellungen der Diagramme auf Folie 11; statisch 185 Feldbezüge ohne Fehler; Vergleich mit dem gespeicherten Stand: geändert nur Folien 8 bis 11, `folie_hebel.csv`, `FolieHebel.tmdl` und die Skripte. Nachgerechnet zur Oberzeile von Folie 10: Planrendite 1,2 % ergibt vor Steuern +384,00 €, nach Steuern −141,60 €.

**In Power BI Desktop:** geöffnet, aktualisiert und als PDF exportiert. Die Folien 8 bis 11 sind im Export geprüft.

## v13.4.2: Folientexte und Szenario 38

Gearbeitet wurde auf einer Kopie von v13.4.1 (Barwerte_v6_1).

| Kontrollfall | Sollwert | Ergebnis |
|---|---|---|
| Szenario 38 „Plan und Rente 1 %“ | Unabhängige Gegenrechnung: Plan 54.078,87 €, Rente 46.831,19 €, Vorsprung 7.247,68 € | stimmt auf den Cent |
| Szenarien 10 und 25 in der Gegenrechnung | 61.238,09 / 46.831,19 € bzw. 54.078,87 / 55.098,47 € | stimmen auf den Cent |
| Überleben 27 Jahre, Kohorte V2 | `pfade.csv` und Sterbetafel des Modells gleich, 0,3430 | bestanden |
| Folie 9 „gut 70 %“ | Netto- zu Bruttobarwert zwischen 70 % und 75 % für beide Produkte und Tafeln; Bruttobarwerte ergeben die Werte der Folie | bestanden |
| Prüfabfrage | Zeile 02: 38 Szenarien; neue Zeile 19: 7247,68 | in Power BI zu prüfen |
| Bericht, Tests, Wiederholbarkeit | statisch 185 Feldbezüge ohne Fehler, 21 Testgruppen bestanden, frische Kopie identisch | bestanden |

**In Power BI Desktop:** Prüfabfrage ausgeführt, in allen 19 Zeilen Ist gleich Soll.

## v13.4.1: Folien für den Beitrag nach Steuern

Gearbeitet wurde auf einer Kopie von v13.4 (Barwerte_v6).

| Kontrollfall | Sollwert | Ergebnis |
|---|---|---|
| Vergleichbarkeit brutto und netto | Nettorechnung ohne Steuer (unabhängige Gegenrechnung) = Bruttobarwerte: 85.021,33 / 72.701,05 € (Periodentafel) und 86.427,51 / 76.645,79 € (Kohortentafel) | auf den Cent gleich |
| Vier Werte der Folie 9 | 12.320,28 / 7.967,23 / 9.781,71 / 6.139,62 €, brutto gleich den Kontrollwerten 9, 11, 97, 99, netto gleich den Szenarien 34 und 01. Alle positiv | bestanden |
| Zählweise Folie 8 | Aufholen netto Ende 2053 (27 Jahre Bezug), brutto Ende 2054 (28 Jahre) = Break-even-Alter 93 im Bruttomodell | bestanden |
| Bericht | Folie 9 nach Folie 8, Folien 10 und 11 umbenannt, alle Feldbezüge vorhanden (statisch 185 geprüft) | bestanden |
| Wiederholbarkeit | Alle Skripte auf frischer Kopie, `power_bi.py` zweimal: Dateien gleich | bestanden |

**In Power BI Desktop:** geöffnet, Kontrollwerte bestätigt.

## v13.4: Punktebild als PNG

Gearbeitet wurde auf einer Kopie von v13.3 (Barwerte_v5). Geändert sind nur das Bild-Visual auf Seite 1 (Bildquelle) und `report.json` (Registrierung). Neu sind das PNG und das Skript.

| Kontrollfall | Sollwert | Ergebnis |
|---|---|---|
| Anzahl orange Punkte | ROUND ( 100 × Überleben bis 85 ) für Frauen, Kohorte V2 = 65, wie das frühere Measure | bestanden |
| Bildinhalt | Mittelpunkt jedes Punktes in der richtigen Farbe, Hintergrund durchsichtig | bestanden |
| Vergleich mit dem früheren SVG | SVG des Measures mit rsvg-convert gerastert, beide auf den Folienhintergrund #0F4C5C gelegt: höchstens 14 von 255 Abweichung, nur an Kantenpixeln | bestanden |
| Einbindung | Bild in `report.json` als RegisteredResources/Image registriert, Visual nutzt ResourcePackageItem, kein Measure mehr. Titel und Position unverändert | bestanden |
| Wiederholbarkeit | Zweimal erzeugt: gleiche Prüfsumme des PNG | bestanden |

**Nicht durchgeführt:** v13.4 wurde nicht in Power BI Desktop geöffnet.

## v13.3: Folien nach Steuern

Gearbeitet wurde auf einer Kopie von v13.2 (Barwerte_v4). Ergebnisse, Kontrollwerte und bestehende Seiten sind unverändert.

| Kontrollfall | Sollwert | Ergebnis |
|---|---|---|
| Folien-Daten | Jeder Vorsprung gleich Plan minus Rente aus `szenarien.csv` (zu Lebzeiten und gesamt), Jahreswerte gleich `jahresvergleich.csv` | auf den Cent gleich |
| Aussagen der Folien | Plan in allen Varianten vorn, Erbenanteil positiv. Einholen Ende 2053 mit 91, gleich dem Netto-Break-even. Leibrente vorn genau bei Planrendite bis 1 % | bestanden |
| Bericht | Drei Seiten 1080 × 1350 direkt nach „7 Grundlagen“, alle Feldbezüge vorhanden (statisch 182 Feldbezüge geprüft), Klammern aller Measures ausgeglichen | bestanden |
| Wiederholbarkeit | `power_bi.py` zweimal, alle Skripte auf frischer Kopie: Dateien gleich | bestanden |

**Nicht durchgeführt:** v13.3 wurde nicht in Power BI Desktop geöffnet. Die Darstellung der Folien (Umbrüche, Beschriftungen) ist ungeprüft.

## v13.2: Kohortentafel je Geburtsjahrgang

Gearbeitet wurde auf einer Kopie von v13.1 (Barwerte_v3).

| Kontrollfall | Sollwert | Ergebnis |
|---|---|---|
| 36 Tafeln (V1 bis V3, Frau und Mann, Jahrgänge 1957 bis 1962) | Alle amtlichen e(65) bis e(100) des jeweiligen Jahrgangs, nachgerechnet über `referenzrechnung.py` mit eingeschaltetem Trendregler | auf 5 × 10⁻⁵ Jahre gleich |
| Zuordnung des Jahrgangs | Beginn mit x nutzt die Tafel des Jahrgangs 2027 − x. Monatliche Überlebenswahrscheinlichkeit in jedem vollen Jahr gleich dem Produkt der Tafelwerte | bestanden |
| Jahrgang 1962 | q zeichengleich mit v13.1 (342 Werte). Alle Ergebnisse mit Beginn 65, Netto-Szenarien und Seite 4 unverändert | bestanden |
| Kontrollwerte DAX | 132 Sollwerte, neu Fall 12 (Kohorte V2, Beginn mit 70). Zeilen 1 bis 121 unverändert | bestanden |
| Abweichung zur Näherung aus v13.1 | Beginn mit 66, 68, 70: Barwerte ändern sich um höchstens rund 30 € | dokumentiert |
| DAX | `S` und `q` filtern Kohortenzeilen auf Basisjahr = Rentenbeginnjahr − Startalter, je einmal geprüft | bestanden |
| Statische Prüfung, Gegenrechnung, Wiederholbarkeit | wie in v13.1 | bestanden |

**Nicht durchgeführt:** v13.2 wurde nicht in Power BI Desktop geöffnet.

## v13.1: Kohortentafeln aus Destatis 12621-0003

Gearbeitet wurde auf einer Kopie von v13 (Barwerte_v2). Die Kontrollwerte von v13 wurden vom Nutzer in Power BI Desktop bestätigt („Alle Kontrollwerte stimmen“). Die hochgeladene Destatis-Datei blieb unverändert, ins Projekt kam ein Auszug.

| Kontrollfall | Sollwert | Ergebnis |
|---|---|---|
| Abgleich der v13-Zielwerte mit der amtlichen Tabelle, Jahrgang 1962, e(64) | V2: 23,25 / 19,80 wie verwendet. V1: amtlich 22,65 / 19,24 statt 22,70 / 19,20. V3 (abgeleitet): amtlich e(65) 23,05 / 19,68 statt 23,07 / 19,80 | Abweichungen bis 0,12 Jahre, daher ersetzt |
| Kohortentafel Jahrgang 1962 | Alle amtlichen e(65) bis e(100) je Variante und Geschlecht, nachgerechnet über `referenzrechnung.py` mit eingeschaltetem Trendregler | auf 5 × 10⁻⁵ Jahre gleich |
| Beginn mit 66 bis 70 | Amtliche Lebenserwartung bei Beginn der Jahrgänge 1961 bis 1957 | höchstens 0,012 Jahre Abweichung |
| Plausibilität | Alle q positiv, Reihenfolge e(65) V1 < V2 < V3, q × Kohortenfaktor < 1 bis Beginn mit 70 | bestanden |
| Kontrollwerte DAX | 121 Sollwerte, Fälle 9 bis 11 neu berechnet. Zeilen 1 bis 88 unverändert | bestanden |
| Regression | Szenario 34 (Periodentafel) weiter 60.252,91 / 52.285,68. Gegenrechnung v11 57.548,57 / 49.426,08 | bestanden |
| Unabhängige Gegenrechnung | 01: 61.238,09 / 55.098,47 · 29: 58.496,94 / 52.100,84 · 31: 63.857,34 / 57.060,66 · 32: 66.017,18 / 58.709,78 · 34: 60.252,91 / 52.285,68 · 37: 61.238,09 / 60.408,85 | auf den Cent gleich |
| Statische Prüfung | 161 Feldbezüge, Klammern in 82 Measures und allen M-Abfragen, Tabellen in `model.tmdl` | bestanden |
| Wiederholbarkeit | Alle Skripte auf frischer Kopie, `power_bi.py` zweimal: Dateien gleich | bestanden |

Behoben: Der Import-Test in `kontrollfaelle.py` übersah ein kurzes letztes Teilstück der eingebetteten Daten (unter 20 Zeichen). Er liest jetzt den ganzen Block.

**Nicht durchgeführt:** v13.1 wurde nicht in Power BI Desktop geöffnet.

## v13: Kohortentafel, Gesamtrente laut Angebot, Seite 4 über der Lebenserwartung

Die Kalibrierung der Kohortenvarianten über Zielwerte aus Sekundärquellen ist seit v13.1 durch die amtliche Tabelle 12621-0003 ersetzt (siehe oben).

Gearbeitet wurde auf einer Kopie der von Power BI gespeicherten Fassung (Barwerte_v1). Die Quelle blieb unverändert, belegt durch SHA-256-Prüfsummen aller Dateien vor und nach der Arbeit.

| Kontrollfall | Unabhängig hergeleiteter Sollwert | Ergebnis |
|---|---|---|
| Periodentafel reproduziert Destatis | e65 = 21,10 (Frau) und 17,97 (Mann), Tafel 2023/2025 | bestanden |
| Kalibrierung V1 und V2 | Zielwert e65(2027) = (e64 − q64/2) / (1 − q64) − 1 aus e64 des Jahrgangs 1962. Getroffen auf 2 × 10⁻⁴ Jahre: V1 21,87 / 18,46, V2 22,42 / 19,07 | bestanden |
| Definition V3 | Mittel der Sterbewahrscheinlichkeiten aus V1 und V3 ergibt die Lebenserwartung von V2 (Destatis-Definition seit 16.09.2026). V3: 23,07 / 19,80 | bestanden |
| Reihenfolge der Varianten | Rückgang V1 < V2 < V3 für beide Geschlechter | bestanden |
| Kohortenbasis und Trendregler | Mit Kohorte V2 ändert ein Trend von 2 % nichts. Für Frauen ist Kohorte V2 gleich Periodentafel mit 0,899 % Rückgang (Barwert gleich auf 10⁻⁹) | bestanden |
| Gesamtrente 110 % | Garantierente und Break-even der Garantierente unverändert. Barwert der Rente genau × 1,10. Netto-Zahlungsstrom der Rente je Monat × 1,10, Auszahlplan unverändert. Eingaben unter 100 % und unbekannte Varianten werden abgelehnt | bestanden |
| Kontrollwerte DAX | 121 Sollwerte, davon 33 neu (Fälle 9 bis 11). Die Zeilen 1 bis 88 sind bis auf die neue Spalte Gesamtrente = 1,0 zeichengleich. Größte Abweichung Python zu Sollwert 5 × 10⁻⁹ | bestanden |
| Regression v12 und v11 | Szenario 34 (Periodentafel) = v12-Referenz in allen Spalten: 60.252,91 / 52.285,68. Gegenrechnung mit Periodentafel ohne AEB = v11: 57.548,57 / 49.426,08. Break-even und Startwerte aller 33 bisherigen Szenarien unverändert | bestanden |
| Unabhängige Gegenrechnung | `gegenrechnung_unabhaengig.py`: 01: 61.161,91 / 55.098,93 · 29: 58.423,72 / 52.102,47 · 31: 63.770,58 / 57.052,76 · 32: 65.920,20 / 58.694,55 · 34: 60.252,91 / 52.285,68 · 37: 61.161,91 / 60.409,36 | auf den Cent gleich |
| Seite 4 | Rentenbarwert Kohorte V2 = Kontrollwert 99 (76.648,81 €). Gesamtbarwert des Plans in allen Rasterpunkten 100.000 € (Diskontzins = Planrendite). Gleichstandspunkte mit Restdifferenz unter 1 Cent. Raster monoton | bestanden |
| Statische Prüfung Modell und Bericht | Alle 161 Feldbezüge in 10 Seiten auf vorhandene Spalten und Measures geprüft. Klammern aller 82 Measures und aller M-Abfragen ausgeglichen. Measures mit Überschüssen nutzen `Anfangsrente`, nicht mehr `Garantierente`. Alle Tabellen in `model.tmdl` referenziert. Eingebettete Daten = Exporte | bestanden |

`kontrollfaelle.py` führt jetzt 17 Testgruppen aus, alle bestanden. Die Prüfabfrage `Validierung/PowerBI_Pruefquery.dax` enthält sechs neue Zeilen (12 bis 17) und 37 Szenarien.

**Nicht durchgeführt:** v13 wurde nicht in Power BI Desktop geöffnet, weil Power BI Desktop in der Arbeitsumgebung nicht verfügbar ist. Die amtlichen Kohortentafeln (xlsx, GENESIS 12621) waren aus der Arbeitsumgebung nicht abrufbar. Die Zielwerte für V1 und V2 stammen aus Sekundärquellen, V1 vermutlich aus der Vorgängerausgabe 1923–2023. Sie stehen mit Quelle in `Daten/Kohortenziele.csv` und sind vor einer Veröffentlichung gegen Destatis zu prüfen.

## v12: Altersentlastungsbetrag und Zusammenveranlagung

Gearbeitet wurde auf einer Kopie von v11. Die v11-Quelle blieb unverändert, belegt durch identische SHA-256-Prüfsummen aller 191 Dateien vor und nach der Arbeit.

| Kontrollfall | Unabhängig hergeleiteter Sollwert | Python |
|---|---|---|
| Tabelle § 24a | 2005: 40,0 % / 1.900 · 2020: 16,0 % / 760 · 2022: 14,4 % / 684 · 2023: 14,0 % / 665 · 2027: 12,4 % / 589 · 2030: 11,2 % / 532 · 2058: 0 | bestanden |
| Altersentlastungsbetrag auf Leistungen | 5.000 → 620, gekappt auf 589 · 3.895,27 → 483,01 · bei 4.000 begünstigter Vermietung bleiben 589 − 496 = 93 · bei 10.000 bleibt 0 · Kind: 0 | bestanden |
| Referenz 2027 mit Altersentlastungsbetrag | Plan: 5.000 − 589 = 4.411, T(44.411) = 8.639, Mehrsteuer 8.639 − 7.209 = 1.430, Netto 3.570. Rente: 3.895,27 − 483,01 = 3.412,26, T(43.412) = 8.309, Mehrsteuer 1.100, Netto 2.795,27 | bestanden |
| Splitting 2027, gemeinsam 60.000 | Plan: 2 × (T(32.205) − T(30.000)) = 2 × (4.847 − 4.217) = 1.260, Netto 3.740. Rente: 3.412,26 / 2 = 1.706,13, 2 × (T(31.706) − 4.217) = 972, Netto 2.923,27 | bestanden |
| Partnerstatus | 2027: (1, 0, 0). 2028: (S, 1 − S, 0) mit S = Überleben des Partners nach zwölf Monaten. Summe je Jahr 1, Anteil Zusammenveranlagung nicht steigend | bestanden |
| Mischung der drei Zustände im Jahr 2040 | Mehrsteuer = Anteil × Splitting mit 60.000 + Anteil × Witwensplitting mit 40.000 + Anteil × Grundtarif mit 40.000 | bestanden |
| Ungültige Eingaben | Zusammenveranlagung ohne Paarprofil und Zusammenveranlagung plus Splitting im Todesjahr werden abgelehnt | bestanden |
| Regression gegen v11 | Mit abgeschaltetem Altersentlastungsbetrag stimmen alle 28 v11-Szenarien in allen acht Ergebnisdateien überein, größte relative Abweichung 3 × 10⁻¹⁶. Szenario 29: 57.548,57 / 49.426,08 / 67.068,94, Break-even 2054 | bestanden |
| Unabhängige Gegenrechnung | `gegenrechnung_unabhaengig.py` ohne den Netto-Code: 01: 60.252,91 / 52.285,68 · 29: 57.548,57 / 49.426,08 · 31: 62.795,47 / 54.150,62 · 32: 64.881,80 / 55.713,64 | auf den Cent gleich |
| Power-BI-Dateien | `power_bi.py` erzeugt die drei Netto-Tabellen neu. Eingebettete Daten = Exporte, alle Visualfelder vorhanden, Seiten unverändert | bestanden |

`kontrollfaelle.py` führt jetzt 14 Testgruppen aus, alle bestanden. Die v11-Tarifkontrollen laufen dort ausdrücklich ohne Altersentlastungsbetrag, damit ihre Handwerte gültig bleiben.

**Nicht durchgeführt:** v12 wurde nicht in Power BI Desktop geöffnet, weil Power BI Desktop in der Arbeitsumgebung nicht verfügbar ist. Die Sollwerte der Prüfabfrage `Validierung/PowerBI_Pruefquery.dax` sind auf v12 umgestellt: 33 Szenarien, Referenz Plan 2027 3.570,00, Rente 2027 2.795,27, Plan kumuliert bis 2047 91.211,22, Kind mit 70 47.610,85, Zielvertrag mit 70 85.371,06, Break-even bei 2,4 % 2053, Altgarantie leer, Szenario 29 Plan 2027 3.374,00, Szenario 31 Plan 2027 3.740,00. Die Abschnitte unten dokumentieren den Stand v11.

## Brutto-Ausgangsstand (v11)

Die mit Bindestrichen benannte ZIP-Datei wurde separat entpackt und vor dem ersten Eingriff getestet. Alle 88 Sollwerte aus `Kontrollwerte.tmdl` stimmen in acht Szenarien mit der beigefügten Python-Rechnung überein. Die größte Abweichung beträgt **4,904 × 10⁻⁹** gegenüber der ursprünglichen DAX-Toleranz von **0,001**. Dasselbe Ergebnis gilt nach der Auslagerung der gemeinsamen Monatsströme. Theoretisch reguläre Monatsraten und tatsächlich bezahlte Raten unterscheiden sich, wenn das Kapital zur Schlussphase vorzeitig erschöpft ist. Die Nettoauswertung verwendet die tatsächlichen Beträge.

Der Brutto-Grundfall liefert 416,6667 € als erste Auszahlrate, 324,6060 € als Garantierente und das dauerhafte Einholen mit 93 bzw. 99 bei reiner Garantierente. Bei frühem und spätem Einbruch beträgt das Brutto-Alter für die Rente mit Überschüssen 89 bzw. 95. Die 88 Einzelzeilen stehen in `Ergebnisse/brutto_sollpruefung.csv`.

## Unabhängige Kontrollrechnungen (v11)

Die Tarifwerte ergeben sich durch direktes Einsetzen in § 32a EStG und Abrunden auf volle Euro. Für die verwendeten Zahlungen zu Lebzeiten gibt es keinen Förderabzug. Fälle mit 0 € Zahlungen ergeben 0 € Mehrsteuer. Geldwerte sind in Euro angegeben. [§ 32a EStG](https://www.gesetze-im-internet.de/estg/__32a.html), [BMF zur schädlichen Verwendung, Beispiel mit Kind](https://www.vbl.de/documents/d/vbl/bmf-schreiben_vom_5102023?download=true#page=79)

| Kontrollfall | Unabhängig hergeleiteter Sollwert | Python |
|---|---|---|
| Grundtarif an Zonengrenzen | 12.348,99 → 0 · 12.420 → 10 · 17.799 → 1.034 · 17.800 → 1.035 · 69.878 → 18.213 · 69.879 → 18.213 · 277.825 → 105.550 · 277.826 → 105.551 | bestanden |
| Referenz 2027, Auszahlplan | 12 × 100.000 / 240 = 5.000 Brutto und steuerpflichtig. 8.835 − 7.209 = 1.626 Mehrsteuer. Netto 3.374 | bestanden |
| Referenz 2027, Leibrente | 12 × 324,60603835 = 3.895,27 Brutto und steuerpflichtig. 8.468 − 7.209 = 1.259 Mehrsteuer. Netto 2.636,27 | bestanden |
| Beginn Juli, Tod nach der Februarrate | 2027 sechs Raten = 2.500,00. Mehrsteuer 8.011 − 7.209 = 802. Netto 1.698. 2028 zwei Raten = 833,33. Mehrsteuer 265. Netto 568,33 | bestanden |
| Schlussauszahlung an Inhaber | 425,345178 Brutto im Januar 2047, einmalig. 7.344 − 7.209 = 135 Mehrsteuer. Netto 290,35 | bestanden |
| Nettofaktor und spätere Rückkreuzung | Die Differenzen −110, +70, −5, 0, +20 und dieselben Differenzen × 0,7 ergeben den gleichen dauerhaften Übergang beim ersten Nullwert. Der frühere positive Wert ist temporär | bestanden |
| BMF-Kapitalfall ohne Halbierung | 55.500 Brutto − 3.500 Zulagen − 5.000 Steuervorteil = 47.000 Kassenbetrag. Steuerbasis = 55.500 − 3.500 − 38.000 Beiträge = 14.000. Bei 40.000 übrigen zvE entstehen 11.980 − 7.209 = 4.771 Mehrsteuer. Netto 42.229 | bestanden |
| Halbierung und negativer Ertrag | Arithmetischer Halbierungstest 14.000 / 2 = 7.000. Verlusttest 2.500 − 3.000 = −500 steuerpflichtiger Unterschiedsbetrag. Der Referenzfall mit Kind erfüllt die persönliche Altersbedingung für die Halbierung nicht | bestanden |
| Getrennte Auszahlungstermine im selben Steuerjahr | 1.000 + 4.000 desselben Empfängers ergeben zusammen 5.000 Steuerbasis und 1.626 Mehrsteuer bei 40.000 übrigen zvE | bestanden |
| Begünstigte Ehepartnerübertragung nach erster Rate | Zielbestand = (100.000 − 100.000 / 240) × 1,025^(1/12). Barzufluss, Förderabzug und laufende Mehrsteuer jeweils 0. Vor dem Endtermin fällt der Rest dem Zielvertrag zu. Nach Endtermin hat ihn der Inhaber bereits erhalten | bestanden |
| Garantie an der letzten Fälligkeit | Garantie 10 Jahre, letzte Rate fällig bei m = 119. Tod kurz davor, im Monat 118: genau diese Rate geht ans Kind. Tod am Termin nach der Zahlung: Rate ist dem Inhaber zugeordnet. Ab dann hat das Kind keinen Anspruch. Förderabzug im begünstigten Neuvertrag 0. Bei Altgarantie mit offenem Vertragsfall ist die Nettokennzahl bis zum Garantieende leer | bestanden |
| Zwei gleich wahrscheinliche Todespfade | Pfad A 0 und Pfad B 5.000 Brutto, beide bei 40.000 übrigen zvE. Erwartete Mehrsteuer = (0 + 1.626) / 2 = 813. Erwartetes Netto = 1.687. Auf die erwartete Bruttozahlung von 2.500 angewendete Mehrsteuer wäre 802. Bei Diskont 0 entspricht der Netto-Barwert der nominalen Summe | bestanden |
| Splitting für eine gegebene Steuerbasis | Gemeinsames übriges zvE 80.000 und 5.000 zusätzliche steuerpflichtige Leistung. 2 × (T(42.500) − T(40.000)) = 1.604 | bestanden |
| Ansparphase | 2002 im Grundprofil: Höchstbetrag 525 − Grundzulage 38 = 487 Eigenbeitrag. 2026: 2.100 inkl. Zulage und tariflicher Vorteil 657 − Zulage 175 = 482 weitere Steuerermäßigung. Endkapital bei Kalibrierung 100.000 | bestanden |

`kontrollfaelle.py` führt elf Testgruppen aus. Zusätzlich zu obigen Fällen prüft es die Wahrscheinlichkeitssummen (Toleranz 10⁻¹²), die Gewichtung der publizierten Barwerte (10⁻⁷ €), den eindeutigen Detail-Schlüssel je Zahlungsjahr und Empfänger sowie die Netto-Identität aller bezifferten Detailzeilen. Die Destatis-Tafel setzt am Ende des Altersjahres 121 die verbleibende Überlebensmasse auf 0, der separate Überlebenspfad wird dennoch geführt. Die synthetischen Haushalts- und Vertragsprofile erhalten keine Eintrittsgewichte.

## Power-BI-Prüfung (v11)

Die drei Netto-Importtabellen wurden vollständig aus den eingebetteten TMDL-Daten zurückgelesen und exakt mit den Python-Exporten verglichen. Alle Feldzuordnungen der neuen PBIR-Seite wurden auf vorhandene Spalten und Measures geprüft. Die Jahres- und Todesaltertabellen sind je Szenario und dargestelltem Schlüssel eindeutig. Die Projektdatei ließ sich in Power BI Desktop öffnen. **Aktualisieren** lud die Tabellen und berechnete die Diagramme und Tabellen. Die reproduzierbare DAX-Abfrage steht unter `Validierung/PowerBI_Pruefquery.dax`.

| In Power BI Desktop ausgeführte Abfrage | Beobachteter Istwert |
|---|---:|
| Vorhandene DAX-Kontrolle aller 88 Bruttowerte | Alle Kontrollwerte stimmen |
| Anzahl importierter Szenarien | 28 |
| Referenz, Plan netto 2027 | 3.374,00 € |
| Referenz, Rente netto 2027 | 2.636,27 € |
| Referenz, Plan kumuliert netto bis zum Ende von 2047 | 87.212,22 € |
| Referenz, Netto-Barwert des Kindes bei Tod mit 70 | 47.610,85 € |
| Ehepartner, Bestand im Zielvertrag bei Tod mit 70 | 85.371,06 € |
| Dauerhafter Netto-Break-even bei 2,4 % Planrendite | 2053 |
| Altvertragsgarantie bei Tod mit 70 | leer |

Die Geldbeträge stimmen centgenau mit den Python-Exporten überein. Das DAX-Abfragefenster stellte Dezimalpunkte in der Istspalte und Dezimalkommas in der Sollspalte dar. Beim Wechsel von **01 Referenz** auf **02 Inhaber 20.000 EUR** aktualisierten sich die beiden Netto-Zahlungsdiagramme und die Jahrestabelle. Die zusätzliche Plansteuer 2027 sank sichtbar von 1.626 € auf 1.280 €, das Jahresnetto stieg von 3.374 € auf 3.720 €. Die native DAX-Ausführung deckt diese Stichproben ab. Alle 28 Szenarien und Detailwerte wurden auf Exportebene automatisiert verglichen.
