"""Daten für die Folien nach Steuern im LinkedIn-Format (v13.3, Vergleichsfolie seit v13.4.1).

Quelle sind die fertigen Netto-Exporte (szenarien.csv, jahresvergleich.csv), es wird nichts neu gerechnet.
Vorsprung = Netto-Barwert Auszahlplan minus Netto-Barwert Leibrente, Diskontzins 2,5 %, Kohortentafel V2.
"zu Lebzeiten" zählt nur Zahlungen an die Inhaberin, "an Erben" die zusätzliche Zahlung an das Kind.

Vergleichsfolie: Vorsprung zu Lebzeiten vor und nach Steuern, je mit Periodentafel (wie im ersten,
veröffentlichten Bruttovergleich) und Kohortentafel V2 (aktueller Stand). Vor Steuern aus referenzrechnung.py,
nach Steuern aus szenarien.csv (Szenario 34 und 01). Beide Rechnungen nutzen dieselben Zahlungen, dieselbe
Sterblichkeit und denselben Diskontzins; ohne Steuer ergibt die Nettorechnung genau das Bruttoergebnis.

Aufruf im Projektordner:  python Validierung/export_folien.py   (nach export_netto.py)
Ausgabe: Ergebnisse/folie_referenz.csv, folie_varianten.csv, folie_hebel.csv, folie_vergleich.csv
"""
import csv
from pathlib import Path

import referenzrechnung as ref

ROOT = Path(__file__).resolve().parents[1]
ERG = ROOT / 'Ergebnisse'
REFERENZ = '01 Referenz'
VARIANTEN = [
    ('Single, 40.000 € Einkommen', '01 Referenz'),
    ('Single, 20.000 € Einkommen', '02 Inhaber 20.000 EUR'),
    ('Single, 70.000 € Einkommen', '03 Inhaber 70.000 EUR'),
    ('Ehepaar, 40.000 + 40.000 €', '30 Ehepaar 40.000 + 40.000 EUR'),
    ('Ehepaar, 40.000 + 20.000 €', '31 Ehepaar 40.000 + 20.000 EUR'),
    ('Ehepaar, 40.000 + 0 €', '32 Ehepaar 40.000 + 0 EUR'),
    ('Ohne Altersentlastungsbetrag', '29 Ohne Altersentlastungsbetrag'),
    ('Rente mit 10 Jahren Garantiezeit', '11 Garantie 10 Jahre'),
    ('Rente mit 20 Jahren Garantiezeit', '12 Garantie 20 Jahre'),
    ('Mann statt Frau', '20 Bewertung Mann'),
]
HEBEL = [
    ('Rendite', 'Planrendite −2 %', '09 Planrendite minus 2 %'),
    ('Rendite', 'Planrendite −1 %', '23 Planrendite minus 1 %'),
    ('Rendite', 'Planrendite 0 %', '24 Planrendite 0 %'),
    ('Rendite', 'Planrendite 1 %', '25 Planrendite 1 %'),
    ('Rendite', 'Plan und Rente je 1 %', '38 Plan und Rente 1 %'),     # seit v13.4.2: beide Renditen sinken
    ('Rendite', 'Planrendite 2,4 %', '28 Planrendite 2,4 % / Progression'),
    ('Rendite', 'Planrendite 2,5 % (Referenz)', '01 Referenz'),
    ('Rendite', 'Kurseinbruch zu Beginn, im Schnitt 2,5 %', '07 Früher Einbruch'),
    ('Leibrente', 'Rente ohne Überschüsse', '10 Rente ohne Überschüsse'),
    ('Leibrente', 'Rente mit 2,5 % Verzinsung (Referenz)', '01 Referenz'),
    ('Leibrente', 'Anfangsrente 10 % über Garantierente', '37 Gesamtrente 110 % laut Angebot'),
    ('Leibrente', 'Lebenserwartung wie Rentenversicherte', '21 Bewertungsbasis DAV 2. Ordnung'),
]


def lesen(datei):
    with (ERG / datei).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def schreiben(datei, zeilen):
    with (ERG / datei).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]))
        w.writeheader()
        w.writerows(zeilen)


def main():
    szen = {z['Szenario']: z for z in lesen('szenarien.csv')}

    def vorsprung(name, feld):
        z = szen[name]
        return float(z[f'Plan_BW_{feld}']) - float(z[f'Rente_BW_{feld}'])

    jahre = [z for z in lesen('jahresvergleich.csv') if z['Szenario'] == REFERENZ and int(z['Alter']) <= 100]
    referenz = [{'Jahr': int(z['Jahr']), 'Alter': int(z['Alter']),
                 **{k: f'{float(z[k]):.2f}' for k in ('Plan_Netto', 'Rente_Netto', 'Plan_Kumuliert', 'Rente_Kumuliert')}}
                for z in jahre]
    varianten = []
    for nr, (name, sz) in enumerate(VARIANTEN, start=1):
        leb, ges = vorsprung(sz, 'Inhaber'), vorsprung(sz, 'Gesamt')
        varianten.append({'Nr': nr, 'Variante': name, 'Szenario': sz, 'Vorsprung_Lebzeiten': f'{leb:.2f}',
                          'Vorsprung_Erben': f'{ges - leb:.2f}', 'Vorsprung_Gesamt': f'{ges:.2f}'})
    hebel = [{'Nr': nr, 'Gruppe': gruppe, 'Variante': name, 'Szenario': sz, 'Vorsprung': f'{vorsprung(sz, "Inhaber"):.2f}'}
             for nr, (gruppe, name, sz) in enumerate(HEBEL, start=1)]
    vergleich = []
    for nr, (tafel, basis, szenario) in enumerate((('Periodentafel', 'Bevölkerung', '34 Bewertung Periodentafel (bis v12)'),
                                                   ('Kohortentafel', 'Kohorte V2', REFERENZ))):
        o = ref.rechne(basis=basis)
        brutto = o['BW Plan Leistung', 'Frau'] - o['BW Rente Leistung', 'Frau']
        vergleich.append({'Nr': 2 * nr + 1, 'Tafel': tafel, 'Steuer': 'vor Steuern', 'Vorsprung': f'{brutto:.2f}'})
        vergleich.append({'Nr': 2 * nr + 2, 'Tafel': tafel, 'Steuer': 'nach Steuern', 'Vorsprung': f'{vorsprung(szenario, "Inhaber"):.2f}'})
    schreiben('folie_vergleich.csv', vergleich)
    schreiben('folie_referenz.csv', referenz)
    schreiben('folie_varianten.csv', varianten)
    schreiben('folie_hebel.csv', hebel)
    return referenz, varianten, hebel, vergleich


if __name__ == '__main__':
    referenz, varianten, hebel, vergleich = main()
    einholen = next(z for z in referenz if float(z['Rente_Kumuliert']) >= float(referenz[-1]['Plan_Kumuliert']))
    print(f'Referenz: Plan netto im ersten Jahr {referenz[0]["Plan_Netto"]} €, Rente {referenz[0]["Rente_Netto"]} €, '
          f'Plan gesamt {referenz[-1]["Plan_Kumuliert"]} €, Rente holt {einholen["Jahr"]} mit {einholen["Alter"]} auf')
    for z in varianten:
        print(f'{z["Variante"]:36s} zu Lebzeiten {float(z["Vorsprung_Lebzeiten"]):9.0f}  an Erben {float(z["Vorsprung_Erben"]):8.0f}')
    for z in hebel:
        print(f'{z["Gruppe"]:9s} {z["Variante"]:40s} {float(z["Vorsprung"]):9.0f}')
    for z in vergleich:
        print(f'{z["Tafel"]:14s} {z["Steuer"]:13s} {float(z["Vorsprung"]):9.2f}')
