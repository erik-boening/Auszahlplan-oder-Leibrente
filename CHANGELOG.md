# Änderungen

Stand v13.4.3. Power-BI-Projekt auf Basis des in Power BI gespeicherten Stands von v13.4.2 (Ordner Barwerte_v6_2, mit den Änderungen von Hand auf Folie 11). Die Kette: v12 in Power BI gespeichert (Barwerte_v1), v13 (Barwerte_v2), v13.1 (Barwerte_v3), v13.2 (Barwerte_v4), v13.3 (Barwerte_v5), v13.4 (Barwerte_v6), v13.4.1 (Barwerte_v6_1), v13.4.2 (Barwerte_v6_2). Eine verworfene v13.5 (Measure Punktebild gelöscht) ist nicht enthalten.

## Änderungen gegenüber v13.4.2: Beschriftungen der LinkedIn-Folien

- **Folie 11, beide Diagramme:** Gesamtbeschriftungen statt Datenbeschriftungen und „Dynamisch“ (englisch „Responsive“) aus, wie in Power BI von Hand eingestellt. Jetzt im Generator, bleibt also bei jedem Lauf erhalten. Ohne diese Einstellungen verkleinert Power BI im niedrigeren Diagramm die Schrift auf die Standardgröße und blendet Zahlen in kurzen Balken aus.
- **Folie 11:** Überschrift „Wann die Leibrente beim Netto-Barwert vorn liegt“. Balken „Gesamtrente 110 % laut Angebot“ heißt jetzt „Anfangsrente 10 % über Garantierente“ (Szenario 37, Werte unverändert).
- **Folie 10:** Oberzeile „Bei den gezeigten Steuerprofilen bleibt der Auszahlplan vorn“. Die frühere Aussage „nicht die Rangfolge“ gilt nicht allgemein: Bei 1,2 % Planrendite liegt der Plan vor Steuern 384 € vorn, nach Steuern die Rente 142 €. Kachel „Single, Inhaberin und Kind zusammen“ statt „Single, mit Erben“.
- **Folie 9:** Spaltenkopf links „Barwertvorsprung des Auszahlplans zu Lebzeiten“. Schlusszeile „Nach Steuern bleiben rund 71 % des Bruttobarwerts beim Plan und 72 % bei der Leibrente.“ (aus den Daten berechnet, gleich für beide Tafeln).
- **Folie 8:** Kachel „Planvorsprung beim Netto-Barwert zu Lebzeiten“.
- **Fußnoten:** „100.000 € aus einem Riester-Altvertrag“ statt „im Altersvorsorgedepot“; der Begriff Netto-Barwert ist erklärt.

## Änderungen gegenüber v13.4.1: Folientexte und ein neues Szenario

- **Neues Netto-Szenario 38 „Plan und Rente 1 %“:** Planrendite und Rentenverzinsung sinken beide auf 1 %. Der Plan bleibt 7.248 € vorn (Einholen 2055). In Szenario 25 sinkt nur die Planrendite, die Rente erhält weiter 2,5 %; dort liegt die Rente 1.020 € vorn. Jetzt 38 Szenarien.
- **Folie 11:** neuer Balken „Plan und Rente je 1 %“. Diagrammtitel nennt die 2,5 % der Leibrente. Schlusszeilen: „Bei 1 % für den Plan und 2,5 % für die Rente liegt die Leibrente vorn.“ und „Sinken beide auf 1 %, bleibt der Plan 7.248 € vorn. Startet die Rente 10 % über der Garantie, sind es 829 €.“
- **Folie 9:** Schlusszeile „Von beiden Wegen bleiben nach Steuern gut 70 %. Im Verhältnis ändert sich wenig.“ Grundlage: Netto- zu Bruttobarwert 70,9 % (Plan) und 71,9 % (Rente). Vorsprung im Verhältnis: 17 % vor und 15 % nach Steuern mit der Periodentafel, 13 % und 11 % mit der Kohortentafel.
- **Folie 8:** „Das erleben 34 % der 65-jährigen Frauen.“ Überlebenswahrscheinlichkeit für 27 Jahre nach Kohortentafel V2, berechnet aus `pfade.csv`. Der Satz „Vor Steuern dauerte es 28 Jahre“ entfällt, die Überschrift nennt beide Werte.
- Gegenrechnung um die Szenarien 10, 25 und 38 erweitert, Prüfabfrage um Zeile 19. Neuer Test `test_folien_v13_4_2`, jetzt 21 Testgruppen.

## Änderungen gegenüber v13.4: Folien für den Beitrag nach Steuern

- **Neue Folie 9 „Vergleich mit dem ersten Beitrag“** (1080 × 1350). Vier Kacheln: Vorsprung des Plans zu Lebzeiten vor und nach Steuern, jeweils mit der Periodentafel wie im ersten Beitrag und mit der Kohortentafel. 12.320 € (erster Beitrag), 7.967 € (nur Steuer ergänzt), 9.782 € (nur Sterbetafel geändert), 6.140 € (neuer Stand). Dazu die Wirkung beider Änderungen einzeln. Daten in `Ergebnisse/folie_vergleich.csv`, Tabelle `FolieVergleich`.
- **Folie 8:** Statt eines Alters nennt die Folie jetzt die Jahre Rentenbezug bis zum Aufholen: nach Steuern 27, vor Steuern 28. Der erste Beitrag nannte vor Steuern das Alter 93 (65 + 28). Die frühere Angabe „mit 91“ folgte der Kalenderzählung der Nettorechnung und hätte einen Unterschied von zwei Jahren vorgetäuscht. Die waagerechte Achse zeigt Kalenderjahre statt Alter.
- Die bisherigen Folien 9 und 10 heißen jetzt 10 und 11. Inhalte unverändert.
- Neuer Test `test_vergleich_mit_erstem_beitrag`: Die Nettorechnung ohne Steuer ergibt genau die Bruttowerte, die vier Werte stimmen mit den Kontrollwerten überein. Jetzt 20 Testgruppen.

## Änderungen gegenüber v13.3: Punktebild als PNG

- Das Punktebild auf der Folie **1 Langlebigkeit** ist jetzt ein mit Python erzeugtes PNG (`Validierung/punktebild.py`, nur Standardbibliothek). Es liegt in `Leibrente.Report/StaticResources/RegisteredResources/Punktebild_Frauen20261214.png`, ist in `report.json` registriert und im Bild-Visual wie ein eingefügtes Bild eingebunden. Bisher setzte das Measure `Punktebild` ein SVG als Text zusammen.
- Aussehen wie bisher: 100 Punkte, 65 orange, gleiche Farben, Abstände und Radien, doppelte Auflösung, durchsichtiger Hintergrund. Auf dem Folienhintergrund weicht es höchstens an Kantenpixeln minimal vom früheren SVG ab.
- Titel, Position und alle übrigen Eigenschaften des Visuals sowie alle anderen Seiten sind unverändert. Das Measure `Punktebild` bleibt im Modell, wird aber nicht mehr verwendet.
- Das Bild ist fest. Ändert sich die Sterbetafel, `python Validierung/punktebild.py --schreiben` ausführen. Der Test `test_punktebild` meldet, wenn Bild und Modell auseinanderlaufen.

## Änderungen von v13.2 zu v13.3: drei Folien nach Steuern

Die Seite **Nettovergleich** zeigt die Einkommensteuer auf vollständig geförderte Zahlungen und vergleicht ausgewählte Todesfälle. Die sieben Bruttoseiten und ihre Kontrollwerte sind weiterhin im Projekt enthalten.


- **Neue Seiten im LinkedIn-Format (1080 × 1350)** nach „7 Grundlagen“, im Stil der Seiten 1 bis 7:
  - **8 Nach Steuern:** Nettozahlungen im ersten Jahr, Vorsprung des Plans als heutiger Wert und die Summe der Nettoauszahlungen je Jahr (seit v13.4.1). Die Leibrente holt Ende 2053 auf, nach 27 Jahren Bezug.
  - **9 Varianten nach Steuern:** Vorsprung des Plans je Variante (Einkommen, Ehepaar, Altersentlastungsbetrag, Garantiezeit, Mann), aufgeteilt in „zu Lebzeiten“ und „zusätzlich bei Erben“.
  - **10 Wann die Rente vorn liegt:** Vorsprung bei verschiedenen Planrenditen und einem Kurseinbruch zu Beginn sowie bei Leistungsvarianten der Leibrente.
- Jede Folie hat eine Fußnote mit den Steuerannahmen. Die Seite „7 Grundlagen“ beschreibt weiter die Bruttorechnung.
- Die Zahlen stammen aus den fertigen Netto-Exporten. Neu gerechnet wird nichts: `Validierung/export_folien.py` zieht sie in `Ergebnisse/folie_referenz.csv`, `folie_varianten.csv` und `folie_hebel.csv`, eingebettet als Tabellen `FolieReferenz`, `FolieVarianten`, `FolieHebel`. Texte mit Zahlen auf den Folien erzeugt `power_bi.py` aus diesen Daten.
- Neue Testgruppe für die Folien, jetzt 18. Ergebnisse, Kontrollwerte und alle übrigen Seiten sind unverändert.

## Änderungen von v13.1 zu v13.2: Kohortentafel je Geburtsjahrgang

- **Eigene Tafel für jeden Jahrgang 1957 bis 1962**, also für jeden Beginn 2027 mit 65 bis 70. Jede Tafel ist wie bisher aus der amtlichen Lebenserwartung der Tabelle 12621-0003 hergeleitet und reproduziert alle amtlichen Werte e(65) bis e(100) ihres Jahrgangs. Der Kohortenabstand aus v13.1 entfällt. Gegenüber dieser Näherung ändern sich die Barwerte bei einem Beginn nach 65 um höchstens rund 30 €. Beim Beginn mit 65 bleibt alles gleich.
- In `Sterbetafel` steht bei den Kohortenzeilen im Basisjahr der Geburtsjahrgang (Trend Tafel = 0). Die Measures `S` und `q` filtern die Kohortenzeilen auf den Jahrgang Rentenbeginnjahr minus Startalter. Sonst keine DAX-Änderung. Die Tabelle hat jetzt 2.394 statt 684 Zeilen.
- `Daten/Kohortentafel.csv` hat die Spalte Jahrgang. `Daten/Kohortenpruefung.csv` ersetzt `Kohortentrend.csv` und zeigt je Variante, Geschlecht und Jahrgang die amtliche und die nachgerechnete Lebenserwartung bei Beginn.
- Neuer Kontrollfall 12 (Kohorte V2, Beginn mit 70, Jahrgang 1957): jetzt 132 Kontrollwerte in zwölf Fällen. Prüfabfrage um Zeile 18 ergänzt.

## Änderungen von v13 zu v13.1: amtliche Kohortentafeln

- **Kohortentafeln aus Destatis 12621-0003.** Die Varianten V1 bis V3 stammen jetzt aus der amtlichen Tabelle (Lebenserwartung nach Geburtsjahr, Geschlecht, Alter und Variante, Stand 16.09.2026). Für den Jahrgang 1962 (Beginn 2027 mit 65) ergibt sich q(x) je Alter aus e(x) und e(x+1). Damit stimmen alle amtlichen Werte e(65) bis e(100). Ab 100 logistisch fortgeschrieben, sodass e(100) erhalten bleibt. Für einen Beginn mit 66 bis 70 gilt je Variante und Geschlecht ein Kohortenabstand (amtliche Lebenserwartung bei Beginn auf 0,012 Jahre getroffen). Die Näherung aus v13 (gleichmäßiger Rückgang, Zielwerte aus Sekundärquellen) ist ersetzt, `Daten/Kohortenziele.csv` entfällt.
- Neue Daten: `Daten/12621-0003_Auszug.csv` (amtlicher Auszug, Jahrgänge 1955–1965, Alter 60–100), `Daten/Kohortentafel.csv` (q je Variante, Geschlecht und Alter), `Daten/Kohortentrend.csv` (Kohortenabstand und Prüfwerte). Die beiden letzten sind mit Komma getrennt und öffnen sich direkt in Excel. Bitte nicht aus Excel speichern.
- DAX-Measures unverändert. Geändert sind die Zeilen der Kohortenvarianten in `Sterbetafel`, die Sollwerte der Kontrollfälle 9 bis 11, die Netto-Szenarien und Seite 4. Gegenüber v13 ändert sich der Rentenbarwert in Variante 2 um 3 €, der Barwert der Planzahlungen zu Lebzeiten um 108 €.
- `kontrollfaelle.py` liest eingebettete Daten jetzt vollständig ein, auch ein kurzes letztes Teilstück.
- Die Kontrollwerte von v13 wurden in Power BI Desktop bestätigt.

## Änderungen von v12 zu v13: versicherungsmathematische Korrekturen

- **Bewertungstafel Kohorte statt Periode.** Standard für Überleben und Barwerte ist die Destatis-Kohortentafel 2026, Variante 2 (Mittel). Die Varianten V1 (niedrig), V2 und V3 (hoch) stehen als neue Werte in `P Sterblichkeit` zur Auswahl. In v13 waren sie als gleichmäßiger Rückgang der Periodentafel genähert, seit v13.1 kommen sie aus der amtlichen Tabelle 12621-0003. Die Periodentafel bleibt als `Bevölkerung` wählbar, der Trendregler wirkt nur auf sie. Die Tarifierung rechnet weiter mit DAV 2004 R 1. Ordnung.
- **Gesamtrente laut Angebot.** Neuer Parameter `P Gesamtrente` (100 % bis 140 %, Standard 100 %) mit den Measures `u Gesamtrente` und `Anfangsrente`. Er hebt die Anfangsrente auf die Gesamtrente eines Angebots, einschließlich Risiko- und Kostenüberschüssen. Die Dynamik aus `i Rente` kommt hinzu. Alle Werte mit Überschüssen (Renten, Summen, Break-even, Barwerte) verwenden ihn. `Break-even nur Garantie` setzt ihn auf 100 %. Im Rechenmodell gibt es dafür einen neuen Regler.
- **Seite 4 Barwerte neu.** Statt eines festen Urteils zeigt die Seite die erwarteten Barwerte über der Lebenserwartung mit 65, dazu eine Tafelübersicht mit Periodentafel, Kohortenvarianten, DAV-Tafeln und den Gleichstandspunkten. Daten aus `Validierung/export_lebenserwartung.py`, eingebettet in die neuen Tabellen `Lebenserwartung` und `LebenserwartungTafel`.
- **Kontrollwerte** um drei Fälle mit 33 Zeilen erweitert (Kohorte V1, V2, V3, Gesamtrente 110 %), neue Spalte `Gesamtrente`. Die 88 bisherigen Zeilen sind unverändert. Netto-Szenarien 34–37 (Periodentafel wie bis v12, Kohorte V1, Kohorte V3, Gesamtrente 110 %).
- Texte auf den Seiten 1, 4, 7, Rechenmodell und Kontrolle an die neue Basis angepasst. Die Seite **Nettovergleich** ist unverändert, ihre Tabellen enthalten die neuen Szenarien.

## Änderungen von v11 zu v12

- **Altersentlastungsbetrag (§ 24a EStG)** auf die Leistungen an den Inhaber, Jahrgang 1962: 12,4 %, höchstens 589 € im Jahr. Standard ist eingeschaltet. Szenario 29 schaltet ihn ab und entspricht der v11-Referenz.
- **Zusammenveranlagung von Ehepaaren** mit Splittingtarif, Witwensplitting im Jahr nach dem Tod des Partners und danach Grundtarif, gerechnet als Erwartungswert über das Überleben des Partners. Neue Szenarien 30–33.
- Neue Kontrollfälle in `kontrollfaelle.py`, neue unabhängige Gegenrechnung `gegenrechnung_unabhaengig.py`, neue Spalten `Veranlagung` und `Altersentlastung` in `szenarien.csv` sowie `Altersentlastung` in `zahlungsdetail.csv.gz`.
- Bruttoseiten, Brutto-Measures und Berichtslayout sind unverändert. Geändert sind nur die eingebetteten Netto-Tabellen.
