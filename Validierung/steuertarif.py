"""Tarifliche Einkommensteuer, BMF Datensammlung 2026, Tab. 2.5.2 und § 32a EStG."""
from decimal import Decimal, ROUND_DOWN
from functools import lru_cache

# Obere Zonenenden, Progressionskoeffizienten, dann lineare Abzugsbeträge.
# 2002/03 haben eigene Bezugsbeträge und eine gesonderte Rundung.
TARIFE = {
    2002: (7235, 9251, 55007, 0, '768.85', 1990, '278.65', 2300, 432, '.485', 9872, 0),
    2004: (7664, 12739, 52151, 0, '793.1', 1600, '265.78', 2405, 1016, '.45', 8845, 0),
    2005: (7664, 12739, 52151, 0, '883.74', 1500, '228.74', 2397, 989, '.42', 7914, 0),
    2007: (7664, 12739, 52151, 250000, '883.74', 1500, '228.74', 2397, 989, '.42', 7914, 15414),
    2009: (7834, 13139, 52551, 250400, '936.68', 1400, '228.74', 2397, 1007, '.42', 8064, 15576),
    2010: (8004, 13469, 52881, 250730, '912.17', 1400, '228.74', 2397, 1038, '.42', 8172, 15694),
    2013: (8130, 13469, 52881, 250730, '933.70', 1400, '228.74', 2397, 1014, '.42', 8196, 15718),
    2014: (8354, 13469, 52881, 250730, '974.58', 1400, '228.74', 2397, 971, '.42', 8239, 15761),
    2015: (8472, 13469, 52881, 250730, '997.6', 1400, '228.74', 2397, '948.68', '.42', '8261.29', '15783.19'),
    2016: (8652, 13669, 53665, 254446, '993.62', 1400, '225.4', 2397, '952.48', '.42', '8394.14', '16027.52'),
    2017: (8820, 13769, 54057, 256303, '1007.27', 1400, '223.76', 2397, '939.57', '.42', '8475.44', '16164.53'),
    2018: (9000, 13996, 54949, 260532, '997.8', 1400, '220.13', 2397, '948.49', '.42', '8621.75', '16437.7'),
    2019: (9168, 14254, 55960, 265326, '980.14', 1400, '216.16', 2397, '965.58', '.42', '8780.9', '16740.68'),
    2020: (9408, 14532, 57051, 270500, '972.87', 1400, '212.02', 2397, '972.79', '.42', '8963.74', '17078.74'),
    2021: (9744, 14753, 57918, 274612, '995.21', 1400, '208.85', 2397, '950.96', '.42', '9136.63', '17374.99'),
    2022: (10347, 14926, 58596, 277825, '1088.67', 1400, '206.43', 2397, '869.32', '.42', '9336.45', '17671.20'),
    2023: (10908, 15999, 62809, 277825, '979.18', 1400, '192.59', 2397, '966.53', '.42', '9972.98', '18307.73'),
    2024: (11784, 17005, 66760, 277825, '954.8', 1400, '181.19', 2397, '991.21', '.42', '10636.31', '18971.06'),
    2025: (12096, 17443, 68480, 277825, '932.3', 1400, '176.64', 2397, '1015.13', '.42', '10911.92', '19246.67'),
    2026: (12348, 17799, 69878, 277825, '914.51', 1400, '173.10', 2397, '1034.87', '.42', '11135.63', '19470.38'),
}
TARIFE = {jahr: tuple(map(Decimal, werte)) for jahr, werte in TARIFE.items()}


@lru_cache(maxsize=16384)
def tarif(zve, jahr):
    """Ab 2027 nominal fortgeschriebener Stand 2026. zvE vor Abrundung in EUR."""
    fassung = max(stufe for stufe in TARIFE if stufe <= jahr)
    grenze0, grenze1, grenze2, grenze3, a, b, c, d, e, satz, offset, hoch = TARIFE[fassung]
    x = int(max(0, zve))
    if x <= grenze0:
        return 0
    historisch = fassung == 2002
    if historisch:
        x = x // 36 * 36 + 18

    def produkt(linker_faktor, rechter_faktor):
        ergebnis = linker_faktor * rechter_faktor
        return ergebnis.quantize(Decimal('.001'), rounding=ROUND_DOWN) if historisch else ergebnis

    if x <= grenze1:
        y = (x - (7200 if historisch else grenze0)) / Decimal(10000)
        betrag = produkt(produkt(a, y) + b, y)
    elif x <= grenze2:
        z = (x - (9216 if historisch else grenze1)) / Decimal(10000)
        betrag = produkt(produkt(c, z) + d, z) + e
    elif not grenze3 or x <= grenze3:
        betrag = produkt(satz, x) - offset
    else:
        betrag = Decimal('.45') * x - hoch
    return int(betrag)


def altersentlastung_satz(kohorte):
    """§ 24a Satz 5: Prozentsatz und Höchstbetrag nach dem auf die Vollendung des 64. Lebensjahres
    folgenden Kalenderjahr. Ab 2023 in der Fassung des Wachstumschancengesetzes (−0,4 Punkte, −19 EUR)."""
    if kohorte <= 2005:
        return Decimal('0.4'), 1900
    if kohorte <= 2020:
        k = kohorte - 2005
        return Decimal('0.4') - Decimal('0.016') * k, 1900 - 76 * k
    if kohorte <= 2022:
        k = kohorte - 2020
        return Decimal('0.16') - Decimal('0.008') * k, 760 - 38 * k
    k = min(kohorte, 2058) - 2023
    return Decimal('0.14') - Decimal('0.004') * k, 665 - 19 * k


def altersentlastung(einkuenfte, kohorte, uebrige_basis=0):
    """Zusätzlicher Altersentlastungsbetrag durch die Leistung. Bemessungsgrundlage ist die positive Summe
    der begünstigten Einkünfte. Begünstigte übrige Einkünfte (uebrige_basis) verbrauchen den Höchstbetrag zuerst.
    Ohne gesonderte Rundung, das zvE wird im Tarif auf volle Euro abgerundet."""
    satz, hoechst = altersentlastung_satz(kohorte)
    basis = Decimal(str(uebrige_basis))
    mit = min(satz * max(Decimal(0), basis + Decimal(str(round(einkuenfte, 2)))), hoechst)
    ohne = min(satz * max(Decimal(0), basis), hoechst)
    return float(max(Decimal(0), mit - ohne))


def mehrsteuer(zve, betrag, jahr, splitting=False):
    faktor = 2 if splitting else 1
    basis = Decimal(str(zve))
    # Monatsbeträge stammen ungerundet aus v10. Centgrenze erst für das Jahresaggregat.
    zusatz = Decimal(str(round(betrag, 2)))
    return faktor * (tarif((basis + zusatz) / faktor, jahr) - tarif(basis / faktor, jahr))
