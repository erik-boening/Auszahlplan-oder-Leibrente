# Auszahlplan oder Leibrente

Power-BI-Projekt (PBIP) mit Prüfrechnung in Python. Es vergleicht für die geförderte private Altersvorsorge ab 2027 einen Auszahlplan bis 85 mit einer lebenslangen Leibrente, vor und nach Einkommensteuer.

Auf der Power-BI-Seite **Nettovergleich** stehen **38 vorberechnete Netto-Szenarien** zur Auswahl. Die Regler auf den Bruttoseiten ändern nur die Bruttorechnung.

**Eigene Nettofälle müssen mit Python neu berechnet werden.** Für ein anderes übriges zu versteuerndes Einkommen oder andere Nettoannahmen zuerst [Daten/Steuerannahmen.json](Daten/Steuerannahmen.json) anpassen. Dann die Schritte unter [Neu berechnen](#neu-berechnen) ausführen und das Projekt in Power BI aktualisieren.

**Referenzfall:** Eine Frau beginnt 2027 mit 65 Jahren und 100.000 € aus einem Riester-Altvertrag. Das Modell unterstellt die Übertragung in einen zertifizierten Neuvertrag und vergleicht die anschließenden Auszahlungen. Nach Steuern: Alleinstehende mit 40.000 € übrigem zu versteuerndem Einkommen, Einkommensteuertarif 2026.

**Modellrechnung, keine Anlage-, Steuer- oder Rechtsberatung.**

## Vorschau

<p align="center">
<a href="Vorschau.pdf"><img src="Bilder/vorschau.gif" width="420" alt="Die elf Seiten der Analyse nacheinander"></a>
<br>
<sub>Die elf Seiten nacheinander: 1 bis 7 vor Steuern, 8 bis 11 nach Steuern. Ein Klick öffnet das PDF.</sub>
</p>

<details>
<summary><b>Alle Seiten einzeln ansehen</b></summary>
<br>
<p align="center">
<a href="Bilder/seite-1.png"><img src="Bilder/seite-1.png" width="260" alt="Seite 1: Langlebigkeit als Risiko der Auszahlungsphase"></a>
<a href="Bilder/seite-2.png"><img src="Bilder/seite-2.png" width="260" alt="Seite 2: Zeitlicher Verlauf der monatlichen Leistungen"></a>
<a href="Bilder/seite-3.png"><img src="Bilder/seite-3.png" width="260" alt="Seite 3: Vergleich der kumulierten Auszahlungen"></a>
<a href="Bilder/seite-4.png"><img src="Bilder/seite-4.png" width="260" alt="Seite 4: Erwartete Barwerte je nach Lebenserwartung"></a>
<a href="Bilder/seite-5.png"><img src="Bilder/seite-5.png" width="260" alt="Seite 5: Sensitivität gegenüber den Renditeannahmen"></a>
<a href="Bilder/seite-6.png"><img src="Bilder/seite-6.png" width="260" alt="Seite 6: Zielkonflikte der Auszahlungsformen"></a>
<a href="Bilder/seite-7.png"><img src="Bilder/seite-7.png" width="260" alt="Seite 7: Datengrundlage, Modellierung und Validierung"></a>
<a href="Bilder/seite-8.png"><img src="Bilder/seite-8.png" width="260" alt="Seite 8: Auszahlplan oder Leibrente nach Steuern"></a>
<a href="Bilder/seite-9.png"><img src="Bilder/seite-9.png" width="260" alt="Seite 9: Vergleich mit dem ersten Beitrag"></a>
<a href="Bilder/seite-10.png"><img src="Bilder/seite-10.png" width="260" alt="Seite 10: Vorsprung des Auszahlplans nach Steuern"></a>
<a href="Bilder/seite-11.png"><img src="Bilder/seite-11.png" width="260" alt="Seite 11: Wann die Leibrente beim Netto-Barwert vorn liegt"></a>
</p>
</details>

## Was sich einstellen lässt

| Bereich | Möglichkeiten |
|---|---|
| **Vor Steuern** (Seiten 1 bis 7, Rechenmodell) | Regler in Power BI: Kapital, Startalter 65 bis 70, Geschlecht, Sterbetafel (Destatis-Kohortentafel V1 bis V3, Periodentafel mit Trend, DAV 2004 R 1. und 2. Ordnung), Rendite und Renditepfad des Auszahlplans, Planende, Entnahmequote, Verzinsung und Garantiezeit der Leibrente, Gesamtrente laut Angebot, Diskontzins, Inflation. |
| **Nach Steuern** (Seite Nettovergleich, Seiten 8 bis 11) | Auswahl unter den 38 vorberechneten Szenarien, zum Beispiel andere Einkommen, Ehepaare mit Splitting, Garantiezeiten, Renditen und Sterbetafeln. Power BI rechnet die Steuer nicht selbst. |
| **Todesfall** | Für Erben zeigt das Projekt den Netto-Barwert je Todesalter, mit Rückzahlung der Förderung und Steuer beim Kind. Bei Übertragung auf den Ehepartner zeigt es den übertragenen Bestand am Todestag. Der spätere Netto-Barwert im Zielvertrag bleibt offen, weil dessen Zahlungsplan fehlt. |

Ergebnisse und Herleitungen stehen im [Ergebnisbericht](Ergebnisbericht.md), die Prüfungen im [Prüfprotokoll](Pruefprotokoll.md), die Versionsgeschichte im [CHANGELOG](CHANGELOG.md).

## Start

1. Das Projekt vollständig entpacken und `Leibrente.pbip` in einer aktuellen Version von Power BI Desktop öffnen.
2. Beim ersten Öffnen **Aktualisieren** anklicken. Die mitgelieferten Sterbedaten und Netto-Szenarien liegen eingebettet im Projekt. `Quelldatei` bleibt leer. Für eine andere Destatis-Datei kann der Parameter gesetzt werden.
3. **Nettovergleich** öffnen und das gewünschte Szenario wählen. Die Netto-Seite filtert vorberechnete Szenarien und arbeitet unabhängig von den Parametern der Bruttoseiten. Die ausgeblendete Seite **Kontrolle** prüft die Brutto-Measures.

## Prüfen

- **In Power BI:** Die ausgeblendete Seite **Kontrolle** vergleicht die Brutto-Measures mit 132 Kontrollwerten. In der **DAX-Abfrageansicht** liegt der Reiter „Abfrage 1“ mit 19 Kontrollzeilen, darunter die Netto-Szenarien; in jeder Zeile muss **Ist** gleich **Soll** sein. Dieselbe Abfrage steht in [Validierung/PowerBI_Pruefquery.dax](Validierung/PowerBI_Pruefquery.dax). Fehlt der Reiter: Datei mit einem Texteditor öffnen, den ganzen Inhalt kopieren, in der DAX-Abfrageansicht einfügen und **Ausführen** wählen.
- **In Python:** `python Validierung/kontrollfaelle.py` führt 21 Testgruppen aus. `python Validierung/gegenrechnung_unabhaengig.py` rechnet ausgewählte Netto-Szenarien unabhängig vom Hauptmodell nach.

## Neu berechnen

Im entpackten Projektordner mit Python 3.10 oder höher ausführen. Die Skripte benötigen nur die Standardbibliothek. Power BI beim Erzeugen der TMDL- und PBIR-Dateien schließen, danach erneut öffnen und aktualisieren.

```powershell
python Validierung/kohorte.py
python Validierung/brutto_pruefung.py
python Validierung/export_netto.py
python Validierung/export_folien.py
python Validierung/export_lebenserwartung.py
python Validierung/power_bi.py
python Validierung/punktebild.py --schreiben
python Validierung/kontrollfaelle.py
python Validierung/gegenrechnung_unabhaengig.py
```

`power_bi.py` aktualisiert die eingebetteten Tabellen und die Seite 4. Von Power BI gespeicherte Tabellen behalten ihre lineageTags. Die Seite **Nettovergleich** wird nur mit `--netto-seite` neu erzeugt.

**Neue Destatis-Ausgabe einspielen:** Tabelle 12621-0003 in GENESIS als CSV (flat) herunterladen. Danach `python Validierung/kohorte.py --auszug PFAD/12621-0003_de_flat.csv --schreiben` (Auszug, Kohortentafel, Kohortenprüfung und `Sterbetafel.tmdl`), `python Validierung/kontrollwerte.py --schreiben` (Sollwerte ab Nr. 89) und die Befehle oben ab `brutto_pruefung.py`. Sollwerte in `kontrollfaelle.py` und `PowerBI_Pruefquery.dax`, die von den Tafeln abhängen, sind dann anzupassen.

Die Eingaben stehen in `Daten/Steuerannahmen.json`, die rechtlichen Fälle in `Daten/Fallmatrix.csv`. Die Bewertungstafel steuert `bewertungstafel` (Standard `Kohorte V2`), die Gesamtrente laut Angebot `gesamtrente` (Standard 1,0). Der Altersentlastungsbetrag wird über `altersentlastung` und `aeb_uebrige_einkuenfte` gesteuert, die Zusammenveranlagung über `veranlagung`, `paar`, `partner_geschlecht` und `partner_startalter`. Die Paarprofile stehen unter `einkommen_paar` mit `gemeinsam` und `verwitwet`. Definierte Jahresabweichungen in `jahre` ersetzen jeweils den Standard des angegebenen Einkommensprofils. Anbieterwerte können je Szenarioname und relativem Todesmonat unter `anbieterabrechnung` mit den Feldern `Eigenbeitrag`, `Zulage` und `Steuerfoerderung` hinterlegt werden. Eine Jahresänderung der Auszahlungslogik über 2027 hinaus erfordert eine neue Tarif- und Vertragsprüfung.

**Beispiel: eigenes Einkommen.** In `Daten/Steuerannahmen.json` unter `einkommen_auszahlung` ein Profil ergänzen, etwa `"30k": {"standard": 30000}`, und unter `szenarien` einen Eintrag mit neuer Nummer, etwa `"39 Inhaber 30.000 EUR": {"inhaber": "30k"}`. Jeder Szenarioeintrag ändert nur die genannten Werte gegenüber `standard`. Danach die Befehle oben ausführen und Power BI aktualisieren. Das neue Szenario erscheint auf der Seite **Nettovergleich**. Die Prüfabfrage erwartet in Zeile 02 dann 39 statt 38 Szenarien.

| Datei in `Ergebnisse/` | Ebene und Verwendung |
|---|---|
| `szenarien.csv` | Ein Datensatz je Szenario, mit Netto- und Brutto-Break-even am Kalenderjahresende, Sterbetafel, Veranlagung, Altersentlastung und Gesamtrente |
| `jahresvergleich.csv` | Ein Datensatz je Szenario und Kalenderjahr bei Weiterleben bis zum Horizont |
| `todesalter.csv` | Ein Datensatz je Szenario, Produkt und Todesalter. Tod im ersten Monat des Altersjahres |
| `pfade.csv` | Ein Datensatz je Szenario, Produkt und Todesmonat sowie ein Überlebenspfad. Wahrscheinlichkeiten hier gewichten, getrennt je Produkt und Szenario |
| `zahlungsdetail.csv.gz` | Szenario, Produkt, Pfad, Person und Kalenderjahr. Beträge sind bedingt auf den Pfad und enthalten keine Wahrscheinlichkeitsgewichte. Ausnahme Paarfall: Die Mehrsteuer ist dort ein Erwartungswert über den Status des Partners. Gzip einmal entpacken. CSV in UTF-8 mit Komma als Feldtrenner und Punkt als Dezimalzeichen importieren |
| `erwartungswerte.csv` | Erwartete Werte nach intern monatlicher Gewichtung zum Modellbeginn |
| `ansparhistorie.csv` | Historische Beiträge, Zulagen, tariflicher Vorteil und weitere Steuerermäßigung. Kosten, Erträge und Depotentwicklung für 3 %-Variante und Kalibrierung |
| `brutto_sollpruefung.csv` | Je Prüffall gespeicherter Brutto-Sollwert, Python-Ergebnis und Abweichung |
| `lebenserwartung.csv` | Brutto-Barwerte (Frau, Grundfall) je fernerer Lebenserwartung mit 65: Periodentafel mit Rückgang 0 bis 4 % plus Kohortenvarianten. Grundlage der Linie auf Seite 4 |
| `folie_referenz.csv`, `folie_varianten.csv`, `folie_hebel.csv`, `folie_vergleich.csv` | Auszüge aus den Netto-Exporten für die Seiten 8 bis 11 |
| `lebenserwartung_tafeln.csv` | Dieselben Barwerte je Sterbetafel sowie die beiden Gleichstandspunkte (Garantierente als Start, Gesamtrente 110 %) |

Leere Beträge kennzeichnen ungeklärte Steuerwerte, eine Folgenetto-Bewertung ohne Zielzahlungsplan oder einen nicht erreichten Break-even. Null bezeichnet einen berechneten Betrag von null. Offene Jahres-Kennzahlen des Altplans bleiben leer, auch wenn zur reinen Leibrenten-Alternative ein Wert vorliegt. Ergebnisbericht und Prüfprotokoll stehen im Projektordner.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `Leibrente.Report` | Seite Nettovergleich, elf Seiten im LinkedIn-Format (1 bis 7 vor Steuern, 8 bis 11 nach Steuern), dazu ausgeblendet Rechenmodell und Kontrolle |
| `Leibrente.SemanticModel` | Power-Query-Abfragen, Tabellen und Measures |
| `Daten` | Sterbetafel 2023/2025 (Destatis), Auszug der Kohortensterbetafel 12621-0003, daraus Kohortentafel je Jahrgang und Prüfwerte, DAV 2004 R |
| `Validierung` | Monatsgenaue Vergleichsrechnung in Python |
| `Formeln` | TeX-Quellen der Formelbilder |
| `Bilder`, `Vorschau.pdf` | Die elf Seiten als Bilder und als PDF |

## Modell

- **Sterblichkeit:** Standard Destatis-Kohortentafel 2026, Variante 2 (Tabelle 12621-0003, Tafel des Geburtsjahrgangs 1957 bis 1962 je nach Startalter). Wählbar: Kohorte V1 oder V3, Bevölkerung (Periodentafel, ab 101 logistisch fortgeschrieben, optional mit jährlichem Rückgang), DAV 2004 R 1. Ordnung (Tarif) oder 2. Ordnung (Versicherte).
- **Leibrente:** monatlich vorschüssig, unisex 50:50, Rechnungszins 1,0 %, Rentenkosten 1,5 %. Die Anfangsrente ist die Garantierente mal Gesamtrente laut Angebot (Standard 100 %). Zinsüberschüsse erhöhen die Rente jährlich.
- **Auszahlplan:** Rate alle drei Jahre neu festgelegt, konstante Rendite oder Einbruch von 30 % zu Beginn oder spät bei gleicher Durchschnittsrendite.
- **Break-even-Alter:** Alter, ab dem die Rentensumme dauerhaft mindestens so hoch ist wie die Plansumme. Nominal, ohne Zinseffekt und ohne vererbbares Depot.
- **Erwartete Barwerte:** Leistungen zu Lebzeiten und Nachlass, gewichtet mit Überleben und Diskontzins. Seite 4 zeigt sie über der Lebenserwartung.

## Grenzen

Die Bruttoseiten verwenden die v10-Annahmen mit der Kohortentafel als Bewertungsbasis. Risiko- und Kostenüberschüsse gehen nur pauschal über die Gesamtrente laut Angebot ein, nicht aus einzelnen Ergebnisquellen. Die Kohortentafeln liegen für die Jahrgänge 1957 bis 1962 vor, passend zu den Startaltern 65 bis 70. Die Sterbewahrscheinlichkeiten je Alter sind aus Lebenserwartungen mit zwei Nachkommastellen hergeleitet und schwanken deshalb um etwa 0,0004. Zufällige Renditeverläufe und die Mischform aus 80 % Leibrente und 20 % weiterer Anlage fehlen. Der Übergang vom Start- zum Zieltrend der DAV 2004 R 2. Ordnung ist mit 10 und 15 Jahren angesetzt. Einkommensteuer im Nettovergleich nutzt synthetische Profile. Bei Ehepaaren ist keine Hinterbliebenenrente angesetzt, und bei Übertragung an den Ehepartner fehlt weiterhin der Zahlungsplan des Zielvertrags. Der Einkommensteuertarif 2026 wird nominal unverändert fortgeschrieben, Solidaritätszuschlag und Kirchensteuer sind nicht enthalten. Gemischte Beitragsfinanzierung, Kranken- und Pflegeversicherung freiwillig Versicherter, Kirchensteuer und ausführliche Erbschaftsteuer bleiben eigene Ausbaustufen.

## Quellen und Lizenzen

Der eigene Projektcode steht unter der [MIT-Lizenz](LICENSE). Für die Destatis-Daten gilt die [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0). Die Werte der DAV-Sterbetafel 2004 R fallen nicht unter die MIT-Lizenz (siehe unten).

**Destatis-Daten.** Quelle: Statistisches Bundesamt (Destatis), GENESIS-Online. [Hinweise zum Quellenvermerk](https://www.destatis.de/DE/Service/Impressum/copyright-genesis-online.html).

- [Tabelle 12621-0001](https://genesis.destatis.de/datenbank/online/statistic/12621/table/12621-0001), Sterbetafeln, Periodentafel 2023/2025. Liegt unverändert als `Daten/12621-0001_de_flat.csv` bei. Bearbeitet: Im Modell (Tabelle `Sterbetafel`) ab Alter 101 logistisch fortgeschrieben, optional mit jährlichem Rückgang der Sterblichkeit.
- [Tabelle 12621-0003](https://genesis.destatis.de/datenbank/online/statistic/12621/table/12621-0003), Kohortensterbetafeln 1926–2026, drei Varianten, Stand 16.09.2026. Bearbeitet: `Daten/12621-0003_Auszug.csv` ist ein Auszug (Geburtsjahrgänge 1955 bis 1965, Alter 60 bis 100). `Daten/Kohortentafel.csv` und die Kohortenzeilen der Tabelle `Sterbetafel` enthalten daraus berechnete Sterbewahrscheinlichkeiten, hergeleitet aus den Lebenserwartungen und ab Alter 100 logistisch fortgeschrieben. `Daten/Kohortenpruefung.csv` vergleicht sie mit den amtlichen Lebenserwartungen.

**DAV-Sterbetafel 2004 R.** Quelle: Deutsche Aktuarvereinigung e. V. (DAV), Sterbetafel DAV 2004 R, Aggregattafel, 1. und 2. Ordnung. Die Tafelwerte liegen in `Daten/dav_2004_r.csv` und in der Tabelle `Sterbetafel` des Modells. Sie werden hier nicht gewerblich verwendet. Die Rechte liegen bei der DAV; für eine andere, insbesondere gewerbliche Nutzung gelten deren Bedingungen.

**Weitere Quellen**

- AltZertG § 1 Abs. 1 in der Fassung ab 2027 (BGBl. 2026 I Nr. 156)
- Stiftung Warentest Finanzen 12/2026, Sofortrenten
- § 24a EStG (Altersentlastungsbetrag), § 26 EStG und § 32a Abs. 5 und 6 EStG (Splitting, Witwensplitting)
- § 7 MindZV (Mindestzuführung aus dem Risikoergebnis)
