"""Erzeugt die Kontrollwerte der Kohorten- und Angebotsfälle (Nr. 89 ff., ab v13.2 bis Nr. 132) aus referenzrechnung.py.

Die Zeilen 1 bis 88 (acht Szenarien bis v12) bleiben unverändert. Ab v13 hat jede Zeile die Spalte
Gesamtrente (u). Aufruf im Projektordner:

    python Validierung/kontrollwerte.py              prüft, ob die gespeicherten Sollwerte stimmen
    python Validierung/kontrollwerte.py --schreiben  schreibt die Zeilen ab Nr. 89 neu (nach kohorte.py)
"""
import re
import sys
from pathlib import Path

import referenzrechnung as ref
from brutto_pruefung import KEYS

ROOT = Path(__file__).resolve().parents[1]
TMDL = ROOT / 'Leibrente.SemanticModel/definition/tables/Kontrollwerte.tmdl'
KENNZAHLEN = ['Überleben bis Planende, Frau', 'Rentenbarwertfaktor unisex', 'Garantierente',
              'Letzte Rate', 'Restkapital', 'Summe Auszahlplan',
              'Break-even-Alter (0 = keiner)', 'Break-even nur Garantie (0 = keiner)',
              'Barwert Plan zu Lebzeiten, Frau', 'Barwert Plan Nachlass, Frau', 'Barwert Rente zu Lebzeiten, Frau']
GRUND = dict(x=65, z=85, K=100000, basis='Kohorte V2', s=0.0, iP=0.025, pfad='Konstant', iR=0.025,
             h=1.0, g=0, disk=0.025, u=1.0)
FAELLE = [
    ('Kohortentafel V2', {}),
    ('Kohorte V1, Einbruch zu Beginn', dict(basis='Kohorte V1', pfad='Einbruch zu Beginn')),
    ('Kohorte V3, Angebot 110 %, Garantiezeit', dict(basis='Kohorte V3', u=1.1, g=10, iR=0.02)),
    ('Kohorte V2, Beginn mit 70 (Jahrgang 1957)', dict(x=70, z=90)),          # ab v13.2: Tafel je Jahrgang
]
ERSTE_NEUE = 89


def zahl(wert):
    return repr(float(round(wert, 8)))


def neue_zeilen():
    zeilen, nr = [], ERSTE_NEUE
    for fall, abw in FAELLE:
        a = GRUND | abw
        o = ref.rechne(**a)
        for k, (key, text) in enumerate(zip(KEYS, KENNZAHLEN), start=1):
            soll = o[key] or 0
            felder = [str(nr), f'"{fall}"', str(k), f'"{text}"', str(a['x']), str(a['z']), str(a['K']),
                      f'"{a["basis"]}"', zahl(a['s']), zahl(a['iP']), f'"{a["pfad"]}"', zahl(a['iR']),
                      zahl(a['h']), str(a['g']), zahl(a['disk']), zahl(a['u']), zahl(soll)]
            zeilen.append('{' + ', '.join(felder) + '}')
            nr += 1
    return zeilen


def aktualisiere(text):
    """Spalte Gesamtrente einführen (einmalig) und die Zeilen ab Nr. 89 ersetzen."""
    if 'column Gesamtrente' not in text:
        spalte = ('\tcolumn Gesamtrente\n\t\tdataType: double\n\t\tlineageTag: 0b6f1d7e-3c1f-4a43-9a31-6d1c2b8e5f40\n'
                  '\t\tsummarizeBy: none\n\t\tsourceColumn: Gesamtrente\n\n\t\tannotation SummarizationSetBy = User\n\n')
        text = text.replace('\tcolumn Sollwert\n', spalte + '\tcolumn Sollwert\n', 1)
        text = text.replace('#"Diskontzins" = number, #"Sollwert" = number]',
                            '#"Diskontzins" = number, #"Gesamtrente" = number, #"Sollwert" = number]', 1)
        text = re.sub(r'^(\s*\{\d+, .*), ([-0-9.eE]+)\}(,?)\s*$', r'\1, 1.0, \2}\3', text, flags=re.M)
    text = re.sub(r'(acht|elf|zwölf) Szenarien\.( Ab Nr\. 89: Kohortentafeln und Gesamtrente laut Angebot\.)?',
                  'zwölf Szenarien. Ab Nr. 89: Kohortentafeln und Gesamtrente laut Angebot.', text, count=1)
    m = re.search(r'^((?:[ \t]*\{\d+, .*\},?\n)+)', text, re.M)
    zeilen = m.group(1).splitlines()
    einzug = re.match(r'[ \t]*', zeilen[0]).group(0)
    alt = [z.rstrip(',') for z in zeilen if int(re.search(r'\{(\d+)', z).group(1)) < ERSTE_NEUE]
    gesamt = alt + [einzug + z for z in neue_zeilen()]
    return text[:m.start(1)] + ',\n'.join(gesamt) + '\n' + text[m.end(1):]


def lesen():
    roh = TMDL.read_bytes().decode('utf-8')
    return roh.replace('\r\n', '\n'), '\r\n' in roh


if __name__ == '__main__':
    text, crlf = lesen()
    neu = aktualisiere(text)
    if '--schreiben' in sys.argv:
        TMDL.write_bytes((neu.replace('\n', '\r\n') if crlf else neu).encode('utf-8'))
        print(f'Kontrollwerte geschrieben: {len(re.findall(r"^\s*\{\d+, ", neu, re.M))} Zeilen.')
    else:
        assert neu == text, 'Kontrollwerte.tmdl ist nicht aktuell: kontrollwerte.py --schreiben ausführen'
        print('Kontrollwerte ab Nr. 89 stimmen mit referenzrechnung.py überein.')
