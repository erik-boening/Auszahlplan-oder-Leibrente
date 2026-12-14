"""Unabhängige Gegenrechnung der erwarteten Netto-Barwerte zu Lebzeiten (v12, ab v13 mit Kohortentafel und Gesamtrente).

Eigene, bewusst einfache Implementierung ohne netto.py, todesfall.py und steuertarif.py:
§ 32a als Formel, Altersentlastungsbetrag 12,4 % / 589 EUR, Splitting und Witwensplitting als
Erwartungswert über den Partnerstatus am 1. Januar. Nur Sterblichkeit und Bruttoströme stammen
aus referenzrechnung.py. Vergleicht mit Ergebnisse/szenarien.csv auf den Cent.

Aufruf im Projektordner:  python Validierung/gegenrechnung_unabhaengig.py
"""
import csv
import math
from pathlib import Path

import referenzrechnung as ref

ROOT = Path(__file__).resolve().parents[1]


def T(x):
    """§ 32a Abs. 1 ab 2026, zvE und Steuer auf volle Euro abgerundet."""
    x = math.floor(x)
    if x <= 12348:
        return 0
    if x <= 17799:
        y = (x - 12348) / 1e4
        return math.floor((914.51 * y + 1400) * y)
    if x <= 69878:
        z = (x - 17799) / 1e4
        return math.floor((173.10 * z + 2397) * z + 1034.87)
    if x <= 277825:
        return math.floor(0.42 * x - 11135.63)
    return math.floor(0.45 * x - 19470.38)


def zusatzsteuer(leistung, zve, splitting, aeb=True):
    if leistung <= 0:
        return 0
    abzug = min(0.124 * leistung, 589) if aeb else 0
    b = round(leistung - abzug, 2)
    if splitting:
        return 2 * T((zve + b) / 2) - 2 * T(zve / 2)
    return T(zve + b) - T(zve)


def erwartete_barwerte(paar=None, aeb=True, basis="Kohorte V2", u=1.0, plan_rendite=0.025, rentenzins=0.025):
    x, n = 65, 20
    monate = 12 * (ref.ENDALTER + 1 - x)
    s = ref.ueberleben(basis, "Frau", x, 0)
    sp = ref.ueberleben(basis, "Mann", 65, 0)
    aem, aef = (ref.rentenbarwert(ref.ueberleben("DAV 1. Ordnung", g, x, 0), 0) for g in ("Mann", "Frau"))
    r = 100000 / (12 * (0.5 * aem + 0.5 * aef) * 1.015)
    rente = [r * u * ((1 + rentenzins) / 1.01) ** (m // 12) for m in range(monate)]   # Überschuss = Verzinsung über 1 %
    raten, depot, _ = ref.auszahlplan(100000, n, ref.renditen(plan_rendite, n, "Konstant"), 1)
    plan = raten + [0.0] * (monate - len(raten))
    w = (1 / 1.025) ** (1 / 12)

    def lebt(t):
        return 1.0 if t <= 0 else (sp[12 * t] if 12 * t < len(sp) else 0.0)

    def steuer(t, leistung):
        if paar is None:
            return zusatzsteuer(leistung, 40000, False, aeb)
        gemeinsam, verwitwet = paar
        jetzt, vorjahr = lebt(t), lebt(t - 1)
        return (jetzt * zusatzsteuer(leistung, gemeinsam, True, aeb)
                + (vorjahr - jetzt) * zusatzsteuer(leistung, verwitwet, True, aeb)
                + (1 - vorjahr) * zusatzsteuer(leistung, verwitwet, False, aeb))

    def erwartung(zahlung, schluss=None):
        summe = 0.0
        for m in range(monate):              # Pfad: Tod nach der Zahlung im Monat m
            p = s[m] - s[m + 1]
            if p <= 0:
                continue
            barwert, jahre = 0.0, {}
            for k in range(m + 1):
                z = zahlung[k] + (schluss if schluss is not None and k == 12 * n else 0)
                barwert += w ** k * z
                jahre[k // 12] = jahre.get(k // 12, 0) + z
            barwert -= sum(w ** (12 * (t + 1)) * steuer(t, b) for t, b in jahre.items())
            summe += p * barwert
        return summe

    return erwartung(plan, depot[-1]), erwartung(rente)


if __name__ == '__main__':
    with (ROOT / 'Ergebnisse/szenarien.csv').open(encoding='utf-8-sig', newline='') as f:
        soll = {z['Szenario']: z for z in csv.DictReader(f)}
    faelle = [('01 Referenz', None, True, {}), ('29 Ohne Altersentlastungsbetrag', None, False, {}),
              ('31 Ehepaar 40.000 + 20.000 EUR', (60000, 40000), True, {}), ('32 Ehepaar 40.000 + 0 EUR', (40000, 40000), True, {}),
              ('34 Bewertung Periodentafel (bis v12)', None, True, dict(basis='Bevölkerung')),
              ('37 Gesamtrente 110 % laut Angebot', None, True, dict(u=1.1)),
              ('25 Planrendite 1 %', None, True, dict(plan_rendite=0.01)),
              ('10 Rente ohne Überschüsse', None, True, dict(rentenzins=0.01)),
              ('38 Plan und Rente 1 %', None, True, dict(plan_rendite=0.01, rentenzins=0.01))]
    for name, paar, aeb, abw in faelle:
        plan, rente = erwartete_barwerte(paar, aeb, **abw)
        p_soll, r_soll = float(soll[name]['Plan_BW_Inhaber']), float(soll[name]['Rente_BW_Inhaber'])
        ok = abs(plan - p_soll) < .005 and abs(rente - r_soll) < .005
        print(f"{name:38s} Plan {plan:12,.2f} / Export {p_soll:12,.2f}   Rente {rente:12,.2f} / Export {r_soll:12,.2f}   "
              f"{'stimmt' if ok else 'ABWEICHUNG'}")
        assert ok, name
    print('Gegenrechnung bestanden.')
