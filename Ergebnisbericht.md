# Auszahlplan oder Leibrente nach Steuern (v13.4.3)

**Der Referenzfall betrachtet eine Person, die 2027 mit 65 Jahren bereits 100.000 € in einem Riester-Altvertrag angespart hat.** Das Modell unterstellt die Übertragung dieses Guthabens in einen zertifizierten Neuvertrag und vergleicht die anschließenden Auszahlungen.

**Der Auszahlplan liefert im Referenzfall anfangs mehr und hat den höheren erwarteten Netto-Barwert. Die Leibrente holt die kumulierten Zahlungen bei langem Leben auf.** Bei 2,5 % Verzinsung, 2,5 % Diskontzins, 40.000 € übrigem zu versteuerndem Einkommen und Einzelveranlagung liegt der Netto-Barwert zu Lebzeiten beim Auszahlplan um **6.140 €** höher. Nimmt man die Nettozahlung an das erwachsene Kind hinzu, beträgt der Abstand **14.763 €**. Die Rente holt im **Kalenderjahr 2053** dauerhaft auf. Bei einer konstanten Planrendite von **−1 %** oder **−2 %** liegt sie auch beim erwarteten Gesamtbarwert vorn. **Neu in v13:** Die Erwartungswerte beruhen auf der Destatis-Kohortentafel 2026 (Variante 2) statt auf der Periodentafel 2023/2025, und die Gesamtrente laut Angebot ist einstellbar. Beides verkleinert den Vorsprung des Plans, im Referenzfall bleibt die Rangfolge. Ob sich die Leibrente lohnt, hängt vor allem an der Lebenserwartung und an der Überschussbeteiligung des Angebots.

## Bezugsfall und Rechenzeitpunkte

Die Zahlen gelten für 100.000 € vollständig gefördertes Kapital am 1. Januar 2027, Alter 65, Auszahlplan bis 85 und Leibrente mit modellierten Zinsüberschüssen ohne Garantiezeit. Bei beiden Alternativen wird eine ordnungsgemäße Übertragung aus einem zertifizierten Riester-Vertrag von 2002 in einen jeweils zertifizierten Neuvertrag zum Auszahlbeginn unterstellt. Der Plan setzt alle drei Jahre 100 % des Depotwerts ins Verhältnis zu den verbleibenden Monaten. Die Tarifkalkulation der Rente verwendet DAV 2004 R 1. Ordnung und die v10-Unisex-Mischung. Die Erwartungswerte nutzen dagegen seit v13 die Sterblichkeit der Frau laut Destatis-Kohortentafel 2026, Variante 2, aus der amtlichen Destatis-Tabelle 12621-0003 für ihren Jahrgang 1962. Ohne Bezugsprofil wären die Erwartungswerte nicht eindeutig. [AltZertG ab 2027](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/05_Normen_und_Vertraege/02_A-B/AltZertG/0001/0001_2027_01_01.html), [BMF zur Übertragung eines Riester-Vertrags](https://www.bundesfinanzministerium.de/Content/DE/FAQ/reform-der-privaten-altersvorsorge.html)

Das Modell übernimmt die Reihenfolge aus v10. Die vorschüssige Rate geht an den Inhaber. Danach wächst das verbleibende Depot für den Monat. Der Tod liegt vor dem nächsten Zahlungstermin. Die Zahlung an das Kind wird am Ende des Todesmonats angesetzt. Wer den Schlusszahlungstermin erreicht, erhält den Depotrest als vertraglich fällige Schlussauszahlung. Die letzte regelmäßige Rate liegt im Modell einen Monat davor. Stirbt der Inhaber vorher, fällt der verbleibende Depotwert dem Todespfad zu. Die statistischen Todesfälle sind innerhalb jedes Altersjahres gleichverteilt. Alle Barwerte beziehen sich auf den jeweiligen Auszahlbeginn, die Steuer wird am Ende des Zuflussjahres angesetzt. Der Steuersaldo selbst enthält daher einen modellierten Zeitpunkt, der von einem tatsächlichen Steuerbescheid abweichen kann.

Für die Auszahlung wird der am 11. Dezember 2026 geltende § 32a EStG ab 2026 mit nominal konstantem Tarif und nominalen Einkommensprofilen fortgeschrieben. Das Einkommensteuerreformgesetz 2027 war nach dem geprüften Stand noch im Gesetzgebungsverfahren. Die Profile setzen ein bereits um einschlägige Abzüge bereinigtes übriges zvE an. Verglichen wird die zusätzliche tarifliche Einkommensteuer. **Neu in v12:** Auf die Leistungen an den Inhaber wird der Altersentlastungsbetrag angerechnet, für den Jahrgang 1962 12,4 % der Leistung, höchstens 589 € im Jahr und lebenslang fest. Die gesetzliche Rente zählt dafür nicht. Deshalb steht der Höchstbetrag im Referenzfall voll für die Riester-Leistung zur Verfügung. Andere begünstigte Einkünfte, etwa aus Vermietung, verbrauchen ihn zuerst und lassen sich im Parameter `aeb_uebrige_einkuenfte` angeben. Für den Erbschaftsteuer-Referenzfall wird ein ausreichend verfügbarer Freibetrag unterstellt. [§ 32a EStG](https://www.gesetze-im-internet.de/estg/__32a.html), [§ 24a EStG](https://www.gesetze-im-internet.de/estg/__24a.html), [Gesetzgebungsverfahren zum Tarif 2027](https://dip.bundestag.de/vorgang/einkommensteuerreformgesetz-2027/338787), [§ 16 ErbStG](https://www.gesetze-im-internet.de/erbstg_1974/__16.html)

## Vergleich mit dem ersten, veröffentlichten Bruttovergleich

Seit dem ersten Beitrag haben sich zwei Dinge geändert: Die Steuer ist hinzugekommen, und die Erwartungswerte beruhen auf der Kohortentafel statt auf der Periodentafel. Beide Wirkungen lassen sich trennen, weil das Modell jede Kombination rechnen kann. Ohne Steuer liefert die Nettorechnung auf den Cent die Bruttowerte. Vorsprung des Auszahlplans beim heutigen Wert der erwarteten Zahlungen zu Lebzeiten (Frau, Beginn mit 65, 100.000 €):

| Sterbetafel | Vor Steuern | Nach Steuern | Wirkung der Steuer |
|---|---:|---:|---:|
| Periodentafel 2023/2025 (erster Beitrag) | 12.320 € | 7.967 € | −4.353 € |
| Kohortentafel Destatis, Variante 2 (neu) | 9.782 € | 6.140 € | −3.642 € |
| Wirkung der Sterbetafel | −2.539 € | −1.828 € | |

Die Steuer verkleinert den Abstand in Euro um gut ein Drittel (35 % bzw. 37 %). Der Hauptgrund: Von beiden Wegen bleiben nach Steuern gut 70 % des Barwerts (Plan 70,9 %, Rente 71,9 %). Im Verhältnis ändert sich wenig, der Plan liegt mit der Periodentafel vor Steuern 17 % und nach Steuern 15 % über der Rente. Die genauere Sterbetafel verkleinert ihn um 2.539 € vor und 1.828 € nach Steuern, weil die Steuer auch diesen Effekt kürzt. In allen vier Fällen liegt der Auszahlplan vorn. Die Leibrente holt die Summe der Planzahlungen nach Steuern nach 27 Jahren Bezug ein, vor Steuern nach 28 Jahren. Das entspricht dem Break-even-Alter 93 aus dem ersten Beitrag.

## Neu in v13: Bewertungsbasis, Gesamtrente und Lebenserwartung

**Sterbetafel.** Bis v12 beruhten die Erwartungswerte auf der Periodentafel 2023/2025 ohne Trend. Diese Tafel friert die heutige Sterblichkeit ein und unterschätzt die Lebenserwartung bei Rentenbeginn 2027. Seit dem 16. September 2026 veröffentlicht Destatis Kohortensterbetafeln in drei Varianten: V1 mit niedriger, V3 mit hoher Lebenserwartung und V2 als Mittelwert der Sterbewahrscheinlichkeiten aus V1 und V3. Die Varianten stammen direkt aus der amtlichen Tabelle 12621-0003, die die Lebenserwartung nach Geburtsjahr, Alter und Variante enthält. Für jeden Jahrgang von 1957 bis 1962, also für einen Beginn 2027 mit 70 bis 65, gibt es eine eigene Tafel. Die Sterbewahrscheinlichkeit je Alter ergibt sich aus der Lebenserwartung zweier aufeinanderfolgender Alter. Damit stimmen für jeden dieser Jahrgänge alle amtlichen Werte von 65 bis 100. Ab 100 wird logistisch fortgeschrieben, sodass die amtliche Lebenserwartung mit 100 erhalten bleibt. Standard ist V2. In v13 waren die Varianten über Zielwerte aus Sekundärquellen genähert, in v13.1 galt die amtliche Tafel nur für den Jahrgang 1962 und frühere Jahrgänge waren über einen Abstand angenähert. [Destatis, Kohortensterbetafeln](https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Sterbefaelle-Lebenserwartung/kohortensterbetafeln.html)

| Variante | Frau, Beginn mit 65 (Jg. 1962) | Frau, Beginn mit 70 (Jg. 1957) | Mann, Beginn mit 65 (Jg. 1962) | Mann, Beginn mit 70 (Jg. 1957) |
|---|---:|---:|---:|---:|
| Periodentafel 2023/2025 (bis v12) | 21,10 | 17,04 | 17,97 | 14,43 |
| Kohorte V1 (niedrig) | 21,82 | 17,61 | 18,50 | 14,83 |
| **Kohorte V2 (Standard)** | 22,41 | 18,04 | 19,06 | 15,23 |
| Kohorte V3 (hoch) | 23,05 | 18,49 | 19,68 | 15,66 |

**Genauigkeit.** Destatis rundet die Lebenserwartung auf zwei Nachkommastellen. Einzelne Sterbewahrscheinlichkeiten schwanken dadurch um etwa 0,0004, Lebenserwartung und Barwerte bleiben praktisch unberührt. Gegenüber der Näherung in v13 ändert sich in Variante 2 der Rentenbarwert um −3 €. Der Barwert der Planzahlungen zu Lebzeiten steigt um 108 €, weil die amtliche Tafel bis 85 etwas weniger Todesfälle erwartet als ein gleichmäßiger Rückgang. Bei einem Beginn nach 65 weichen die Barwerte gegenüber der Näherung aus v13.1 um höchstens rund 30 € ab. Daten: `Daten/12621-0003_Auszug.csv`, `Daten/Kohortentafel.csv`, `Daten/Kohortenpruefung.csv`, Prüfung mit `Validierung/kohorte.py`.

**Gesamtrente laut Angebot.** Versicherer weisen neben der Garantierente eine höhere anfängliche Gesamtrente aus. Sie enthält Zins-, Risiko- und Kostenüberschüsse. Bis v12 begann die Rente im Modell mit der Garantierente und stieg nur durch Zinsüberschüsse. Der neue Parameter `u Gesamtrente` (Python: `gesamtrente`) multipliziert die Anfangsrente, die Dynamik aus der Verzinsung kommt hinzu. Den Wert liefert ein konkretes Angebot: angebotene Gesamtrente geteilt durch die modellierte Garantierente. Standard bleibt 100 %, damit alle bisherigen Kontrollwerte gültig bleiben. Die Überschüsse sind nicht garantiert. Nach § 7 MindZV fließen mindestens 90 % des Risikoergebnisses in die Rückstellung für Beitragsrückerstattung. Wie viel davon bei einem einzelnen Vertrag ankommt, hängt vom Bestand und von der Tafel des Versicherers ab. [§ 7 MindZV](https://www.gesetze-im-internet.de/mindzv_2016/__7.html)

**Ergebnis als Funktion der Lebenserwartung.** Frau, Beginn 2027 mit 65, 100.000 €, vor Steuern, Diskontzins 2,5 %. Differenz = Barwert der Leibrente minus Barwert der Planzahlungen zu Lebzeiten. Der Auszahlplan hinterlässt zusätzlich das Restdepot, sein Gesamtbarwert beträgt in allen Zeilen 100.000 €.

| Sterbetafel | Jahre ab 65 | Leibrente | Leibrente 110 % | Auszahlplan zu Lebzeiten | Differenz | Differenz 110 % |
|---|---:|---:|---:|---:|---:|---:|
| Periodentafel 2023/2025 (bis v12) | 21,10 | 72.701 € | 79.971 € | 85.021 € | −12.320 € | −5.050 € |
| Kohorte V1 (niedrig) | 21,82 | 74.836 € | 82.320 € | 85.535 € | −10.698 € | −3.215 € |
| Kohorte V2 (Standard) | 22,41 | 76.646 € | 84.310 € | 86.428 € | −9.782 € | −2.117 € |
| Kohorte V3 (hoch) | 23,05 | 78.601 € | 86.461 € | 87.337 € | −8.735 € | −875 € |
| DAV 2004 R 2. Ordnung (Versicherte) | 27,39 | 91.680 € | 100.848 € | 93.559 € | −1.879 € | +7.289 € |
| DAV 2004 R 1. Ordnung (Tarif) | 31,47 | 103.160 € | 113.476 € | 95.709 € | +7.450 € | +17.766 € |
| Gleichstand mit Garantierente als Start | 26,73 | 88.935 € | 97.828 € | 88.935 € | 0 € | +8.893 € |
| Gleichstand mit Gesamtrente 110 % | 23,25 | 79.076 € | 86.983 € | 86.983 € | −7.908 € | 0 € |

Mit der Standardtafel erwartet eine 65-jährige Frau **22,4 weitere Jahre**. Der Barwert der Leibrente zu Lebzeiten liegt dann **9.782 €** unter dem der Planzahlungen. Gleichstand tritt erst bei **26,7 Jahren** ein. Mit 110 % Gesamtrente sinkt die Schwelle auf **23,2 Jahre** und liegt damit knapp über Variante 3 (23,1 Jahre). Rentenversicherte nach DAV 2004 R 2. Ordnung erreichen 27,4 Jahre. Bei ihnen liegt die Leibrente mit 110 % Gesamtrente vorn, mit der reinen Garantierente als Start knapp zurück. Das frühere Urteil auf Seite 4 hängt deshalb an der Lebenserwartung, die man für sich selbst ansetzt, und an der Überschussbeteiligung des Angebots. Datengrundlage `lebenserwartung.csv` und `lebenserwartung_tafeln.csv`.

**Netto.** Die neue Basis erhöht im Referenzfall den erwarteten Netto-Barwert der Rente um 2.813 € und den des Plans um 985 €. Der Vorsprung des Plans zu Lebzeiten sinkt von 7.967 € auf 6.140 €. Mit 110 % Gesamtrente schrumpft er auf 829 €, und die Rente holt die kumulierten Nettozahlungen 2051 statt 2053 ein. Zahlungsströme, Steuern und Break-even der übrigen Szenarien hängen nicht von der Bewertungstafel ab und bleiben gleich. Bei Ehepaaren ändert sich die erwartete Steuer etwas, weil sie vom Überleben des Partners abhängt.

| Szenario | Netto-BW Plan | Netto-BW Rente | Vorteil Plan | Vorteil Plan inkl. Kind | Dauerhaftes Einholen netto |
|---|---:|---:|---:|---:|---:|
| 34 Periodentafel (bis v12) | 60.253 € | 52.286 € | +7.967 € | +17.488 € | 2053 |
| 35 Kohorte V1 | 60.612 € | 53.806 € | +6.806 € | +15.998 € | 2053 |
| 01 Kohorte V2 (Referenz) | 61.238 € | 55.098 € | +6.140 € | +14.763 € | 2053 |
| 36 Kohorte V3 | 61.875 € | 56.494 € | +5.381 € | +13.425 € | 2053 |
| 21 DAV 2004 R 2. Ordnung | 66.247 € | 65.820 € | +427 € | +4.525 € | 2053 |
| 37 Kohorte V2, Gesamtrente 110 % | 61.238 € | 60.409 € | +829 € | +9.453 € | 2051 |

Datengrundlage `szenarien.csv`, Szenarien 01, 21 und 34–37.

## Zahlungen an den Vertragsinhaber

| Referenzwert | Auszahlplan | Leibrente | Vorteil Auszahlplan |
|---|---:|---:|---:|
| Bruttorate im ersten Monat | 416,67 € | 324,61 € | 92,06 € |
| Brutto im Kalenderjahr 2027 | 5.000,00 € | 3.895,27 € | 1.104,73 € |
| Altersentlastungsbetrag 2027 | 589,00 € | 483,01 € | |
| Zusätzliche Einkommensteuer 2027 | 1.430 € | 1.100 € | |
| Netto im Kalenderjahr 2027 | **3.570,00 €** | **2.795,27 €** | **774,73 €** |
| Netto kumuliert bis Ende 2047, beide leben | 91.211,22 € | 68.131,42 € | 23.079,80 € |
| Erwarteter Netto-Barwert zu Lebzeiten | **61.238,09 €** | **55.098,47 €** | **6.139,62 €** |

Für 2027 entspricht der Jahresnettozufluss rechnerisch 297,50 € bzw. 232,94 € je Monat. Die Monatsraten selbst werden brutto gezahlt. Die Leibrente holt in der Jahresrechnung Ende 2053 dauerhaft auf. Der Inhaber ist dann 91 Jahre und fast zwölf Monate alt. Das v10-Ergebnis **93** misst den nächsten Geburtstag auf einer anderen Zeitachse. Brutto ergibt bei gleichem Jahresraster **2054**, netto **2053**. Ende 2053 liegt die Rente kumuliert brutto noch 1.564,14 € zurück, netto aber 379,86 € vorn. Zwei Steuereffekte wirken zugunsten der Rente: Die höheren Planraten fallen in eine höhere Progressionsstufe, und nach dem Planende 2047 erhält nur noch die Rente den Altersentlastungsbetrag. Ohne Altersentlastungsbetrag (Szenario 29, Stand v11) liegt die Rente Ende 2053 netto noch 643,14 € zurück und holt wie brutto 2054 auf. Die reine Garantierente holt in der Netto-Jahresrechnung Ende 2059 auf, brutto Ende 2060. Ein Gleichstand bis auf einen halben Cent zählt als Einholen, sofern der Rückstand bis zum Ende des Horizonts 2083 nicht wiederkehrt. Ein exakter monatlicher Netto-Break-even wäre von einer zusätzlichen Verteilung der Jahressteuer abhängig. Datengrundlage `jahresvergleich.csv`, `szenarien.csv` und `erwartungswerte.csv`, Szenarien 01, 10 und 29.

## Leistungen im Todesfall

Die Tabelle setzt den Tod im ersten Monat des gezeigten Alters nach der fälligen Zahlung an. Das eingesetzte erwachsene Kind hat wie der Vertragsinhaber 40.000 € übriges jährliches zvE und bleibt im relevanten Zeitraum unter 60. Einen Altersentlastungsbetrag erhält es deshalb nicht. Im Auszahlplan liegt eine Auszahlung mit Förderrückzahlung vor. Bei der Leibrente im Referenzfall endet die Leistung mit dem Tod. Alle Werte außer der Spalte **Netto bar** sind Barwerte am 1. Januar 2027. Die Barzahlung ist der nominale Zufluss nach Abzügen und Einkommensteuer. Datengrundlage `todesalter.csv`, Szenario 01. [§ 93 EStG ab 2027](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/05_Normen_und_Vertraege/02_C-K/EStG/0093/0093_2027_01_01.html), [§ 22 Nr. 5 EStG ab 2027](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/05_Normen_und_Vertraege/02_C-K/EStG/0022/0022_2027_01_01.html)

| Tod mit | Plan an Kind, netto bar | Plan an Kind, Netto-BW | Plan, Haushalt inkl. Kind | Rente, Haushalt inkl. Kind | Vorteil Plan |
|---:|---:|---:|---:|---:|---:|
| 70 | 53.537 € | 47.611 € | 65.310 € | 13.841 € | 51.469 € |
| 75 | 41.023 € | 32.260 € | 67.362 € | 26.777 € | 40.584 € |
| 80 | 24.283 € | 16.875 € | 69.460 € | 39.077 € | 30.383 € |
| 95 | 0 € | 0 € | 70.765 € | 72.251 € | −1.486 € |
| Erwartet nach Sterbetafel | | 8.623 € | **69.862 €** | **55.098 €** | **14.763 €** |

Beispiel mit 70. Aus **85.371,06 €** Depotrest ergeben sich nach **2.688,98 €** Zulagenrückzahlung und **9.445,69 €** Rückzahlung des festgestellten Steuervorteils **73.236,39 €** Auszahlung vor Einkommensteuer. Für den steuerpflichtigen Unterschiedsbetrag werden vom Depotrest die Zulagen und **32.099,84 €** zugeordnete Eigenbeiträge abgezogen. Die Steuerbasis beträgt **50.582,24 €**, die tarifliche Mehrsteuer **19.699 €**. Angezeigte Zwischenwerte sind gerundet. Die Förderungsschätzung verwendet die in Abschnitt Ansparphase beschriebene Zuordnung. [BMF-Schreiben zur privaten Altersvorsorge, Rn. 229–230](https://www.vbl.de/documents/d/vbl/bmf-schreiben_vom_5102023?download=true#page=79)

**Garantiezeit im Neuvertrag.** Bei Tod mit 70 ergeben 10 bzw. 20 Jahre Garantie für das Kind Netto-Barwerte von **11.921 €** bzw. **33.378 €**. Bei Tod mit 75 ist die zehnjährige Garantie bereits abgelaufen. Bei 20 Jahren verbleiben bei Tod mit 75 bzw. 80 **21.623 €** bzw. **10.449 €**. Die Garantieklausel senkt im Modell die Anfangsrente. Deswegen werden die Beträge mit der jeweiligen garantieveränderten Rente gerechnet. Datengrundlage `todesalter.csv`, Szenarien 11 und 12.

**Ehepartnerübertragung.** Bei Tod mit 70, 75 oder 80 gehen **85.371 €**, **65.183 €** bzw. **37.777 €** in den zertifizierten Zielvertrag, jeweils als Bestand am modellierten Übertragungstag. Der Barzufluss beträgt **0 €**. Bei Deutschlandwohnsitz beider Ehepartner, fehlender dauernder Trennung und begünstigter direkter Übertragung fällt im Modell keine Förderrückzahlung an. Der Zielzahlungsplan fehlt, deshalb bleibt der gemeinsame Netto-Gesamtbarwert des Plans offen. Das gilt auch für Szenario 33, das die Übertragung mit der Zusammenveranlagung zu Lebzeiten verbindet. Der Zusatztest mit Splitting nur im Todesjahr nimmt 40.000 € übriges zvE je Ehepartner und Zulässigkeit der Zusammenveranlagung an. Der erwartete Inhaber-Barwert des Plans steigt dadurch von 61.238,09 € auf 61.241,31 €. Für spätere Ehepartnerzahlungen fehlt auch die Grundlage für deren Veranlagung. Datengrundlage `todesalter.csv` und `erwartungswerte.csv`, Szenarien 13, 14 und 33. [§ 93 Abs. 1 Satz 4 Buchstabe c EStG ab 2027](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/05_Normen_und_Vertraege/02_C-K/EStG/0093/0093_2027_01_01.html), [§ 32a Abs. 5 EStG](https://www.gesetze-im-internet.de/estg/__32a.html)

## Altersentlastungsbetrag und Ehepaare (seit v12)

Für Ehepaare wird die Steuer auf die Leistungen der Inhaberin als Erwartungswert gerechnet. Für jedes Kalenderjahr zählt, ob der Ehepartner am 1. Januar noch lebt, dann gilt der Splittingtarif mit dem gemeinsamen übrigen zvE. Ist er im Vorjahr verstorben, gilt das Witwensplitting nach § 32a Abs. 6 Nr. 1 EStG. Ist er früher verstorben, gilt der Grundtarif. Der Ehepartner ist ein gleichaltriger Mann mit derselben Bewertungstafel (Kohorte V2), unabhängig von der Inhaberin. Nach seinem Tod gilt für die Inhaberin ihr eigenes übriges zvE von 40.000 €. Eine Hinterbliebenenrente ist nicht angesetzt. Mit ihr läge das zvE nach dem Tod des Partners höher und die Netto-Werte etwas niedriger. Der Todesfall des Plans geht wie in der Referenz an das Kind. [§ 26 EStG](https://www.gesetze-im-internet.de/estg/__26.html), [§ 32a EStG](https://www.gesetze-im-internet.de/estg/__32a.html)

| Szenario | Netto 2027 Plan / Rente | Netto-BW Plan | Netto-BW Rente | Vorteil Plan | Vorteil Plan inkl. Kind | Dauerhaftes Einholen netto |
|---|---:|---:|---:|---:|---:|---:|
| 29 Single, ohne Altersentlastungsbetrag (Stand v11) | 3.374 € / 2.636 € | 58.497 € | 52.101 € | 6.396 € | 15.020 € | 2054 |
| 01 Single, Referenz | 3.570 € / 2.795 € | 61.238 € | 55.098 € | 6.140 € | 14.763 € | 2053 |
| 30 Ehepaar 40.000 + 40.000 € | 3.586 € / 2.805 € | 61.673 € | 55.382 € | 6.291 € | 14.914 € | 2053 |
| 31 Ehepaar 40.000 + 20.000 € | 3.740 € / 2.923 € | 63.857 € | 57.061 € | 6.797 € | 15.420 € | 2054 |
| 32 Ehepaar 40.000 + 0 € | 3.892 € / 3.041 € | 66.017 € | 58.710 € | 7.307 € | 15.931 € | 2054 |

- **Der Altersentlastungsbetrag** erhöht den Netto-Barwert zu Lebzeiten um 2.741 € beim Plan und um 2.998 € bei der Rente. Der Vorsprung des Plans sinkt dadurch nur um 256 €. Weil der Plan 2047 endet und die Rente weiterläuft, kommt der Abzug der Rente länger zugute. Das Einholen rückt von 2054 auf 2053.
- **Splitting** senkt die Steuer vor allem bei ungleichen Einkommen. Bei 40.000 + 40.000 € gleicht der Grenzsteuersatz dem der Single-Referenz. Der kleine Vorteil von 435 € im Plan-Barwert entsteht nur, weil sich die zusätzliche Leistung auf zwei Splittinghälften verteilt. Bei 40.000 + 0 € steigt der Netto-Barwert des Plans gegenüber der Single-Referenz um 4.779 €.
- **Die Rangfolge bleibt.** Der Vorsprung des Plans wächst mit sinkender Steuerbelastung, weil die höheren Planraten dann weniger stark progressiv belastet werden. Bei 40.000 + 20.000 € und 40.000 + 0 € holt die Rente wie brutto erst 2054 auf.

Datengrundlage `szenarien.csv`, `jahresvergleich.csv` und `erwartungswerte.csv`, Szenarien 01 und 29–33.

## Wann sich die Rangfolge ändert

Je Zeile ändern sich gegenüber Szenario 01 nur die genannten Annahmen. Die Eurodifferenzen sind Auszahlplan minus Leibrente. Der Gesamtwert umfasst den Vertragsinhaber und das Kind und bezieht sich auf den Auszahlbeginn. `szenarien.csv` und `erwartungswerte.csv` enthalten alle 37 Szenarien.

| Geänderte Annahme | Dauerhaftes Einholen netto | Differenz Netto-BW zu Lebzeiten | Differenz Netto-Gesamt-BW |
|---|---:|---:|---:|
| Referenz | 2053 | +6.140 € | +14.763 € |
| Inhaber 20.000 € bzw. 70.000 € übriges zvE | 2053 in beiden Fällen | +6.868 € / +5.350 € | +15.491 € / +13.973 € |
| Ohne Altersentlastungsbetrag (Stand v11) | 2054 | +6.396 € | +15.020 € |
| Früher Kurseinbruch, gleiche geometrische 2,5 % über die Laufzeit | 2050 | −4.240 € | +2.600 € |
| Später Kurseinbruch, gleiche geometrische 2,5 % über die Laufzeit | 2056 | +13.190 € | +22.884 € |
| Planrendite konstant −2 % | 2042 | −12.226 € | −6.353 € |
| Planrendite konstant −1 % | 2047 | −8.843 € | −2.463 € |
| Planrendite konstant 0 % bzw. 1 % | 2048 / 2050 | −5.111 € / −1.020 € | +1.829 € / +6.541 € |
| Planrendite konstant 2,4 % | 2053 netto, 2054 brutto | +5.621 € | +14.168 € |
| Planrendite und Rentenverzinsung beide 1 % (seit v13.4.2) | 2055 | +7.248 € | +14.808 € |
| Bewertung mit Periodentafel wie bis v12 | 2053 | +7.967 € | +17.488 € |
| Bewertung mit Kohorte V1 bzw. V3 | 2053 in beiden Fällen | +6.806 € / +5.381 € | +15.998 € / +13.425 € |
| Bewertungssterblichkeit DAV 2. Ordnung statt Kohorte V2, Frau | 2053 | +427 € | +4.525 € |
| Gesamtrente laut Angebot 110 % der Garantierente | 2051 | +829 € | +9.453 € |
| Plan bis 100 bei 5,5 %, Rentenverzinsung 1 % | bis Ende 2083 keines | +18.666 € | +57.773 € |

Beim frühen Einbruch entscheidet der Empfängerkreis. Die Leibrente hat den höheren Barwert der eigenen Zahlungen. Mit der geschätzten Zahlung an das Kind liegt der Auszahlplan im erwarteten Gesamtwert vorn. Bei −2 % Planrendite bleibt der Plan auch nach Berücksichtigung des Kindes zurück. Der Vergleich −1 % zu 0 % zeigt einen Vorzeichenwechsel für den Gesamtwert, der Vergleich 1 % zu 2,4 % einen für den Inhaber. Die Stichproben tragen keine exakte Schwelle. Beim gezielt geprüften 2,4 %-Fall liegt die Rente Ende 2053 kumuliert **brutto 160,11 € zurück**, aber **netto 1.306,89 € vorn**. In v11 zeigte dieser Fall als einziger einen früheren Netto- als Brutto-Break-even. Seit v12 holt die Rente netto auch im Referenzfall ein Jahr früher auf als brutto, weil nach 2047 nur sie den Altersentlastungsbetrag erhält. Ohne Altersentlastungsbetrag bleibt der v11-Befund bestehen: 2,4 % Planrendite ergibt netto 2053, 2,5 % netto 2054. Reine Darstellungsrundung erklärt den Unterschied nicht. Datengrundlage `jahresvergleich.csv`, Szenarien 01, 02, 03, 07–09, 21, 23–26, 28, 29 und 34–37.

## Ansparphase, Förderzuordnung und offene Fälle

| Synthetisches Ansparprofil 2002–2026 | Eigenbeiträge | Zulagen | Zusätzlicher § 10a-Steuervorteil |
|---|---:|---:|---:|
| 40.000 € übriges zvE, ohne Kinderzulage | 42.629 € | 3.571 € | 12.544 € |
| 40.000 €, ein Kind mit Kinderzulage ab 2009 | 37.229 € | 8.971 € | 7.144 € |
| 70.000 €, ohne Kinderzulage | 42.629 € | 3.571 € | 15.940 € |

Die historischen Tarife und Förderhöchstbeträge gelten je Beitragsjahr. Das Modell füllt die Beiträge inklusive Zulage jährlich bis zum jeweiligen Förderhöchstbetrag auf. Bei 0,6 % jährlichen Kosten und 3 % konstanter Bruttorendite entstehen **60.022 €**. Die Kalibrierung auf 100.000 € verlangt **7,30 % konstante Bruttorendite**. Der Wert ist eine Modellkalibrierung unter der dokumentierten 8 %-Grenze und keine historische Produktperformance. Der zusätzliche § 10a-Steuervorteil wird außerhalb des Vertrags vereinnahmt. Die Ansparphase ist von den Änderungen in v12 und v13 nicht berührt. Datengrundlage `ansparhistorie.csv`. [BMF-Tarifhistorie](https://www.bundesfinanzministerium.de/Content/DE/Downloads/Broschueren_Bestellservice/datensammlung-zur-steuerpolitik-2026.pdf?__blob=publicationFile&v=4#page=30), [Historische Riester-Förderstufen](https://www.bundestag.de/resource/blob/409724/a54ef7811aadb08995ab5db55bcd0afa/wf-iv-014-06-pdf-data.pdf#page=11)

Bei fehlender Monatsabrechnung reduziert die Referenzzuordnung die verbleibenden Eigenbeiträge, Zulagen und festgestellten Steuervorteile mit jeder Bruttorate proportional zum Depot vor Auszahlung. Die Zeitquote reduziert sie stattdessen proportional zur Zahl der verbleibenden regulären Planmonate. Beim Tod mit 70 sinkt dadurch der geschätzte Nettozufluss des Kindes von **53.537 € auf 53.514 €**, beim Tod mit 75 um **40 €**, beim Tod mit 80 um **39 €**. Die Veränderung des erwarteten Gesamtbarwerts beträgt **−5,92 €**. Bei 70.000 € statt 40.000 € zvE *in der Ansparphase* sinkt der Nettozufluss des Kindes mit 70 dagegen auf **50.980 €**. Ändert sich allein das Einkommen des *Kindes* auf 20.000 € bzw. 70.000 €, beträgt der Nettozufluss zu diesem Zeitpunkt **56.298 €** bzw. **51.992 €**. Im Kinderszenario verschiebt sich in dieser Modellrechnung der Förderabzug von der Steuerermäßigung hin zur Zulage. Eigenbeiträge plus Zulagen und der gesamte Förderabzug sind hier identisch mit dem Referenzfall. Datengrundlage `todesalter.csv`, Szenarien 01, 04, 05 und 15–17.

Die veröffentlichten Zahlen zum Kind gelten nur für den bezeichneten Fonds-Auszahlvertrag. Die steuerlichen Ergebnisse bleiben bei einer Altvertragsgarantie an das erwachsene Kind und einem Altplan ohne belegte Umstellung offen. Eine Anpassung des alten Auszahlplans erfordert eine vertragliche Vereinbarung. Das Auszahlungsjahr 2027 genügt dafür nicht. Für die spätere Anwendung auf einen realen Vertrag benötigt man die Zertifizierung und Übertragungsnachweise, Auszahl- und Garantieklauseln, Begünstigtenregelung, Detailabrechnung für Rest-Eigenbeiträge und Förderbeträge, tatsächliche Zuflüsse und die Steuerprofile der Empfänger. Für eine Ehepartnerbewertung fehlt der Zahlungsplan des Zielvertrags. Gemischte Finanzierung und eine detaillierte Erbschaftsteuer bleiben außerhalb dieser Zahlen. [§ 14 Abs. 7 AltZertG ab 2027](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/05_Normen_und_Vertraege/02_A-B/AltZertG/0014/0014_2027_01_01.html), [§ 52 Abs. 51 und 51a EStG ab 2027](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/05_Normen_und_Vertraege/02_C-K/EStG/0052/0052_2027_01_01.html)

## Prüfstand der Lieferung

Alle 132 Brutto-Sollwerte bestehen, darunter 44 für Kohortentafeln und Gesamtrente. Die ursprünglichen 88 Zeilen sind bis auf die Spalte `Gesamtrente` unverändert. Alle 21 automatisierten Testgruppen bestehen, darunter seit v13.3 die Prüfung der Folien nach Steuern, seit v13.4 die des Punktebilds und seit v13.4.1 der Vergleich mit dem ersten Beitrag und seit v13.4.2 Szenario 38 und die Folientexte. Die Kohortentafeln reproduzieren für jeden Jahrgang von 1957 bis 1962 alle amtlichen Werte e(65) bis e(100) der Tabelle 12621-0003 auf 5 × 10⁻⁵ Jahre. Kontrollfall 12 prüft in Power BI die Tafel des Jahrgangs 1957 (Beginn mit 70). Mit der Periodentafel reproduziert das Modell die v12-Referenz (Szenario 34: 60.252,91 € / 52.285,68 €) und über die Gegenrechnung den v11-Stand. Das unabhängige Gegenprogramm trifft die Szenarien 01, 29, 31, 32, 34 und 37 auf den Cent. Die DAX-Kontrollwerte von v13 wurden in Power BI Desktop bestätigt. **v13.2 wurde nicht in Power BI Desktop geöffnet.** Die Prüfabfrage `Validierung/PowerBI_Pruefquery.dax` enthält die neuen Sollwerte.
