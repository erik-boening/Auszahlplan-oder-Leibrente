"""Erwartete Barwerte in Abhängigkeit von der Lebenserwartung (v13, Seite 4 im Bericht).

Grundfall vor Steuern: Frau, Beginn 2027 mit 65, 100.000 EUR, Auszahlplan bis 85 mit 2,5 %,
Leibrente mit 2,5 % Gesamtverzinsung, keine Garantiezeit, Diskontzins 2,5 %.

Raster: Periodentafel 2023/2025 mit einheitlichem Rückgang s von 0 bis 4 % (Schritt 0,25 %). Die
amtlichen Kohortentafeln und die DAV-Tafeln haben eine eigene Altersstruktur und stehen deshalb in der
Tafelübersicht. Sie liegen nahe an der Kurve, weil der Barwert vor allem von der Lebenserwartung abhängt.

Aufruf im Projektordner:  python Validierung/export_lebenserwartung.py
Ausgabe: Ergebnisse/lebenserwartung.csv, Ergebnisse/lebenserwartung_tafeln.csv
"""
import csv
from pathlib import Path

import referenzrechnung as ref

ROOT = Path(__file__).resolve().parents[1]
GESCHLECHT = 'Frau'
ANGEBOT = 1.10          # Gesamtrente laut Angebot für die Vergleichslinie
TAFELN = [('Periodentafel 2023/2025 (bis v12)', 'Bevölkerung'), ('Kohorte V1 (niedrig)', 'Kohorte V1'),
          ('Kohorte V2 (Standard)', 'Kohorte V2'), ('Kohorte V3 (hoch)', 'Kohorte V3'),
          ('DAV 2004 R 2. Ordnung (Versicherte)', 'DAV 2. Ordnung'), ('DAV 2004 R 1. Ordnung (Tarif)', 'DAV 1. Ordnung')]


def lebenserwartung(basis, s=0.0, x=65, g=GESCHLECHT):
    lebt, summe = 1.0, 0.0
    for a in range(x, ref.ENDALTER + 1):
        q = ref.sterbewkt(basis, g, a, ref.RENTENBEGINN + a - x, s)
        summe += lebt * (1 - q / 2)
        lebt *= 1 - q
    return summe


def werte(basis, s=0.0):
    o, o_u = ref.rechne(basis=basis, s=s), ref.rechne(basis=basis, s=s, u=ANGEBOT)
    g = GESCHLECHT
    return dict(Lebenserwartung=lebenserwartung(basis, s), Rente_BW=o['BW Rente Leistung', g],
                Rente_BW_Angebot=o_u['BW Rente Leistung', g], Plan_BW_Lebzeiten=o['BW Plan Leistung', g],
                Plan_BW_Gesamt=o['BW Plan Leistung', g] + o['BW Plan Nachlass', g])


def gleichstand(spalte):
    """Trend der Periodentafel, bei dem der Rentenbarwert den Planbarwert zu Lebzeiten erreicht."""
    lo, hi = 0.0, 0.08
    for _ in range(60):
        mitte = (lo + hi) / 2
        w = werte('Bevölkerung', mitte)
        lo, hi = (mitte, hi) if w[spalte] < w['Plan_BW_Lebzeiten'] else (lo, mitte)
    return (lo + hi) / 2


def runden(zeile):
    return {k: (f'{v:.6f}' if isinstance(v, float) else v) for k, v in zeile.items()}


def main():
    trends = [round(i * 0.0025, 6) for i in range(17)]
    raster = [dict(Trend=s, **werte('Bevölkerung', s)) for s in trends]
    tafeln = []
    for nr, (name, basis) in enumerate(TAFELN, start=1):
        tafeln.append(dict(Nr=nr, Tafel=name, **werte(basis)))
    for nr, (name, spalte) in enumerate((('Gleichstand mit Garantierente als Start', 'Rente_BW'),
                                         (f'Gleichstand mit Gesamtrente {ANGEBOT:.0%}'.replace('%', ' %'), 'Rente_BW_Angebot')),
                                        start=len(TAFELN) + 1):
        tafeln.append(dict(Nr=nr, Tafel=name, **werte('Bevölkerung', gleichstand(spalte))))
    for z in tafeln:
        z['Differenz'] = z['Rente_BW'] - z['Plan_BW_Lebzeiten']
        z['Differenz_Angebot'] = z['Rente_BW_Angebot'] - z['Plan_BW_Lebzeiten']
    for datei, zeilen in (('lebenserwartung.csv', raster), ('lebenserwartung_tafeln.csv', tafeln)):
        with (ROOT / 'Ergebnisse' / datei).open('w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(zeilen[0]))
            w.writeheader()
            w.writerows(runden(z) for z in zeilen)
    return raster, tafeln


if __name__ == '__main__':
    raster, tafeln = main()
    print(f'{"Tafel":42s} {"e65":>6s} {"Rente":>9s} {"R 110%":>9s} {"Plan LZ":>9s} {"Diff":>8s} {"Diff110":>8s}')
    for z in tafeln:
        print(f'{z["Tafel"]:42s} {z["Lebenserwartung"]:6.2f} {z["Rente_BW"]:9.0f} {z["Rente_BW_Angebot"]:9.0f} '
              f'{z["Plan_BW_Lebzeiten"]:9.0f} {z["Differenz"]:8.0f} {z["Differenz_Angebot"]:8.0f}')
    print(f'Raster: {len(raster)} Punkte, e65 {raster[0]["Lebenserwartung"]:.2f} bis {raster[-1]["Lebenserwartung"]:.2f}')
