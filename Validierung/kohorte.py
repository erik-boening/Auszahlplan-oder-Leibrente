"""Kohortensterbetafeln V1 bis V3 je Geburtsjahrgang aus der Destatis-Tabelle 12621-0003 (v13.2).

Quelle: Statistisches Bundesamt, GENESIS 12621-0003, Durchschnittliche Lebenserwartung (Kohortensterbetafel)
nach Geburtsjahr, Geschlecht, vollendetem Alter und Trendvariante (Stand 16.09.2026), dl-de/by-2-0.
Im Projekt liegt ein Auszug: Daten/12621-0003_Auszug.csv (Jahrgänge 1955 bis 1965, Alter 60 bis 100).

Für jeden Jahrgang 1957 bis 1962 (Beginn 2027 mit 70 bis 65) eine eigene Tafel:
- Alter 65 bis 99: Sterbewahrscheinlichkeit aus der Lebenserwartung zweier aufeinanderfolgender Alter. Mit
  Todesfällen in der Jahresmitte gilt e(x) = (1 + p)/2 + p e(x+1), also

      q(x) = (1 + e(x+1) - e(x)) / (e(x+1) + 1/2)

  Damit reproduziert jede Tafel alle amtlichen Werte e(65) bis e(100) ihres Jahrgangs. Weil Destatis e(x) auf
  zwei Stellen rundet, schwanken einzelne q um etwa 0,0004.
- Ab 100 logistisch fortgeschrieben, Steigung so, dass e(100) amtlich stimmt, q(121) = 1.
Bis v13.1 gab es nur die Tafel des Jahrgangs 1962, frühere Jahrgänge über einen Kohortenabstand genähert.

Aufruf im Projektordner:  python Validierung/kohorte.py              prüft CSV und TMDL gegen den Auszug
                          python Validierung/kohorte.py --schreiben  schreibt Kohortentafel.csv, Kohortenpruefung.csv, TMDL
                          python Validierung/kohorte.py --auszug PFAD/12621-0003_de_flat.csv   erneuert den Auszug
Nach --schreiben: kontrollwerte.py --schreiben, export_netto.py, export_lebenserwartung.py, power_bi.py.
"""
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUSZUG = ROOT / 'Daten/12621-0003_Auszug.csv'
TAFEL = ROOT / 'Daten/Kohortentafel.csv'
PRUEFUNG = ROOT / 'Daten/Kohortenpruefung.csv'
TMDL = ROOT / 'Leibrente.SemanticModel/definition/tables/Sterbetafel.tmdl'
VARIANTEN = {'V1': 'Kohorte V1', 'V2': 'Kohorte V2', 'V3': 'Kohorte V3'}
GESCHLECHT = {'weiblich': 'Frau', 'männlich': 'Mann'}
RENTENBEGINN, AB_ALTER, ENDALTER = 2027, 65, 121
JAHRGAENGE = range(1957, 1963)      # Beginn 2027 mit 70 bis 65, wie 'P Startalter'


def auszug_erstellen(quelle):
    with open(quelle, encoding='utf-8-sig', newline='') as f:
        leser = csv.reader(f, delimiter=';')
        kopf = next(leser)
        i_jahr, i_alter = kopf.index('time'), kopf.index('4_variable_attribute_label')
        zeilen = [z for z in leser if 1955 <= int(z[i_jahr]) <= 1965 and 60 <= int(z[i_alter].split()[0]) <= 100]
    zeilen.sort(key=lambda z: (z[kopf.index('2_variable_attribute_code')], z[kopf.index('3_variable_attribute_code')],
                               int(z[i_jahr]), int(z[i_alter].split()[0])))
    with AUSZUG.open('w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f, delimiter=';', lineterminator='\n').writerows([kopf] + zeilen)
    return len(zeilen)


def lebenserwartung_amtlich():
    e = {}
    with AUSZUG.open(encoding='utf-8-sig', newline='') as f:
        for z in csv.DictReader(f, delimiter=';'):
            assert z['statistics_code'] == '12621' and z['value_variable_code'] == 'LEB007', z
            v = VARIANTEN[z['2_variable_attribute_label'][:2]]
            e[v, GESCHLECHT[z['3_variable_attribute_label']], int(z['time']),
              int(z['4_variable_attribute_label'].split()[0])] = float(z['value'].replace(',', '.'))
    return e


def lebenserwartung(q, x):
    """Vollständige Lebenserwartung mit Todesfällen in der Jahresmitte, wie im Modell und bei Destatis."""
    lebt, summe = 1.0, 0.0
    for a in range(x, ENDALTER + 1):
        qa = 1.0 if a >= ENDALTER else q[a]
        summe += lebt * (1 - qa / 2)
        lebt *= 1 - qa
    return summe


def tafel(e, v, g, j):
    q = {a: round((1 + e[v, g, j, a + 1] - e[v, g, j, a]) / (e[v, g, j, a + 1] + 0.5), 8) for a in range(AB_ALTER, 100)}
    logit = math.log(q[99] / (1 - q[99]))

    def rest(b):
        return lebenserwartung({a: 1 / (1 + math.exp(-(logit + b * (a - 99)))) for a in range(100, ENDALTER)}, 100)
    lo, hi = -0.5, 2.0                   # e(100) fällt mit wachsender Steigung
    for _ in range(100):
        mitte = (lo + hi) / 2
        lo, hi = (mitte, hi) if rest(mitte) > e[v, g, j, 100] else (lo, mitte)
    b = round((lo + hi) / 2, 6)
    for a in range(100, ENDALTER):
        q[a] = round(1 / (1 + math.exp(-(logit + b * (a - 99)))), 8)
    q[ENDALTER] = 1.0
    return q, b


def berechne():
    e = lebenserwartung_amtlich()
    tafeln, pruefung = {}, []
    for v in VARIANTEN.values():
        for g in GESCHLECHT.values():
            for j in JAHRGAENGE:
                q, b = tafel(e, v, g, j)
                assert 0 < min(q.values()) and max(q[a] for a in range(AB_ALTER, ENDALTER)) < 1
                beginn = RENTENBEGINN - j
                tafeln[v, g, j] = q
                pruefung.append({'Variante': v, 'Geschlecht': g, 'Jahrgang': str(j), 'Beginnalter': str(beginn),
                                 'e_Beginn_amtlich': f'{e[v, g, j, beginn]:.2f}', 'e_Beginn_Modell': f'{lebenserwartung(q, beginn):.4f}',
                                 'Abweichung_e_65_bis_100': f'{max(abs(lebenserwartung(q, x) - e[v, g, j, x]) for x in range(AB_ALTER, 101)):.4f}',
                                 'Steigung_ab_100': f'{b:.6f}'})
    return tafeln, pruefung


def tafel_zeilen(tafeln):
    for (v, g, j), q in tafeln.items():
        for a, wert in q.items():
            herkunft = 'aus e(x) und e(x+1)' if a < 100 else 'Endalter' if a == ENDALTER else 'logistisch, e(100) amtlich'
            yield {'Variante': v, 'Geschlecht': g, 'Jahrgang': str(j), 'Alter': str(a), 'q': f'{wert:.8f}', 'Herkunft': herkunft}


def m_block(tafeln):
    e4 = '\t\t\t\t    '
    zeilen = [f'{e4}// Kohortentafeln Destatis 12621-0003 (16.09.2026) je Geburtsjahrgang 1957 bis 1962: q je Alter aus e(x) und e(x+1), '
              'ab 100 logistisch fortgeschrieben (Validierung/kohorte.py). Basisjahr = Geburtsjahrgang, Trend Tafel = 0.',
              f'{e4}Kohortentafel = [']
    for i, v in enumerate(VARIANTEN.values()):
        zeilen.append(f'{e4}    #"{v}" = [')
        for k, g in enumerate(GESCHLECHT.values()):
            zeilen.append(f'{e4}        {g} = [')
            for n, j in enumerate(JAHRGAENGE):
                werte = ', '.join(f'{q:.8f}' for q in tafeln[v, g, j].values())
                zeilen.append(f'{e4}            #"{j}" = {{{werte}}}' + (',' if n < len(JAHRGAENGE) - 1 else ''))
            zeilen.append(f'{e4}        ]' + (',' if k == 0 else ''))
        zeilen.append(f'{e4}    ]' + (',' if i < len(VARIANTEN) - 1 else ''))
    zeilen.append(f'{e4}],')
    zeilen += [
        f'{e4}Kohorte = List.Combine(',
        f'{e4}    List.Transform(',
        f'{e4}        Record.FieldNames(Kohortentafel),',
        f'{e4}        (v) =>',
        f'{e4}            List.Combine(',
        f'{e4}                List.Transform(',
        f'{e4}                    {{"Frau", "Mann"}},',
        f'{e4}                    (g) =>',
        f'{e4}                        let',
        f'{e4}                            t = Record.Field(Record.Field(Kohortentafel, v), g)',
        f'{e4}                        in',
        f'{e4}                            List.Combine(',
        f'{e4}                                List.Transform(',
        f'{e4}                                    Record.FieldNames(t),',
        f'{e4}                                    (j) => List.Transform({{65..121}}, (a) => {{v, g, a, Record.Field(t, j){{a - 65}}, 0, '
        'Number.FromText(j), "Destatis 12621-0003, Jahrgang " & j & ", " & Text.End(v, 2)})',
        f'{e4}                                )',
        f'{e4}                            )',
        f'{e4}                )',
        f'{e4}            )',
        f'{e4}    )',
        f'{e4}),',
    ]
    return '\n'.join(zeilen) + '\n'


def tmdl_lesen():
    roh = TMDL.read_bytes().decode('utf-8')
    return roh.replace('\r\n', '\n'), '\r\n' in roh


def tmdl_mit_block(text, block):
    start = text.index('\t\t\t\t    // Kohortentafeln')
    ende = text.index('\t\t\t\t    ErsteOrdnung = List.Transform(')
    return text[:start] + block + text[ende:]


def csv_schreiben(pfad, zeilen):
    zeilen = list(zeilen)
    with pfad.open('w', encoding='utf-8-sig', newline='') as f:   # Komma und BOM: Excel öffnet die Datei direkt
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), lineterminator='\r\n')
        w.writeheader()
        w.writerows(zeilen)


def csv_lesen(pfad):
    with pfad.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def schreiben():
    tafeln, pruefung = berechne()
    csv_schreiben(TAFEL, tafel_zeilen(tafeln))
    csv_schreiben(PRUEFUNG, pruefung)
    text, crlf = tmdl_lesen()
    neu = tmdl_mit_block(text, m_block(tafeln))
    TMDL.write_bytes((neu.replace('\n', '\r\n') if crlf else neu).encode('utf-8'))


def pruefe():
    tafeln, pruefung = berechne()
    assert csv_lesen(TAFEL) == list(tafel_zeilen(tafeln)), 'Kohortentafel.csv passt nicht zum Auszug: kohorte.py --schreiben ausführen'
    assert csv_lesen(PRUEFUNG) == pruefung, 'Kohortenpruefung.csv passt nicht zum Auszug'
    text, _ = tmdl_lesen()
    assert tmdl_mit_block(text, m_block(tafeln)) == text, 'Sterbetafel.tmdl passt nicht zum Auszug'
    return tafeln, pruefung


if __name__ == '__main__':
    if '--auszug' in sys.argv:
        print(f'Auszug mit {auszug_erstellen(sys.argv[sys.argv.index("--auszug") + 1])} Zeilen geschrieben.')
    if '--schreiben' in sys.argv:
        schreiben()
    tafeln, pruefung = pruefe()
    print(f'{"Variante":11s} {"Geschl.":7s} {"Jahrgang":>8s} {"Beginn":>6s} {"e amtl.":>8s} {"e Modell":>9s} {"max Abw. 65-100":>15s}')
    for z in pruefung:
        print(f'{z["Variante"]:11s} {z["Geschlecht"]:7s} {z["Jahrgang"]:>8s} {z["Beginnalter"]:>6s} {z["e_Beginn_amtlich"]:>8s} '
              f'{z["e_Beginn_Modell"]:>9s} {z["Abweichung_e_65_bis_100"]:>15s}')
