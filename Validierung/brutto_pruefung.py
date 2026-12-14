"""Vergleicht die unveränderte Monatsrechnung mit den gespeicherten DAX-Sollwerten."""
import csv
import re
import runpy
import sys
from functools import lru_cache
from pathlib import Path

KEYS = [('Überleben', 'Frau'), 'ä Unisex', 'Garantierente', 'Letzte Rate',
        'Restkapital', 'Summe Plan', 'Break-even', 'Break-even garantiert',
        ('BW Plan Leistung', 'Frau'), ('BW Plan Nachlass', 'Frau'), ('BW Rente Leistung', 'Frau')]
PARAMETERS = dict(x=int, z=int, K=float, basis=str, s=float, iP=float, pfad=str,
                  iR=float, h=float, g=int, disk=float, u=float)
ZEILEN, FAELLE = 132, 12     # bis v12: 88 Zeilen in acht Fällen, v13: drei Fälle Kohorte/Angebot, v13.2: Beginn mit 70


def pruefe(projekt):
    model = runpy.run_path(str(projekt / 'Validierung' / 'referenzrechnung.py'))
    tmdl = projekt / 'Leibrente.SemanticModel/definition/tables/Kontrollwerte.tmdl'
    rows = list(csv.reader(re.findall(r'^\s*\{(\d+, .*)\},?\s*$', tmdl.read_text(encoding='utf-8-sig'), re.M),
                           skipinitialspace=True))

    @lru_cache
    def rechnen(*werte):
        return model['rechne'](**dict(zip(PARAMETERS, werte)))

    assert len(rows) == ZEILEN
    assert len({row[1] for row in rows}) == FAELLE
    ergebnis = []
    for nummer, fall, kennzahl, beschreibung, *args, soll in rows:
        werte = tuple(typ(wert) for typ, wert in zip(PARAMETERS.values(), args, strict=True))
        ist = rechnen(*werte)[KEYS[int(kennzahl) - 1]] or 0
        delta = ist - float(soll)
        ergebnis.append(dict(Nr=nummer, Fall=fall, Kennzahl=beschreibung, Soll=soll, Ist=ist, Abweichung=delta))
        assert abs(delta) <= .001, ergebnis[-1]
    return ergebnis


if __name__ == '__main__':
    daten = pruefe(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
    print(f'{len(daten)} Brutto-Sollwerte bestanden. Maximale Abweichung '
          f'{max(abs(zeile["Abweichung"]) for zeile in daten):.10g}.')
