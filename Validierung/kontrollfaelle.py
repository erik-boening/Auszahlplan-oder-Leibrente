"""Unabhängige Tarif-, Zeit- und Leistungsfälle, plus statischer PBIR/TMDL-Abgleich."""
import base64
import csv
import gzip
import json
import re
import zlib
from collections import defaultdict
from itertools import accumulate
from math import fsum, isclose
from unittest import TestCase, main

import export_folien
import export_lebenserwartung
import gegenrechnung_unabhaengig as gegen
import kohorte
import kontrollwerte
import punktebild
import referenzrechnung as brutto
from brutto_pruefung import pruefe
from netto import Modell, Zahlung, ansparhistorie, dauerhaft, kalibriere
from power_bi import BARWERTE, DATA, FOLIEN, GRUNDLAGEN, MODEL, PAGE, PAGES, ROOT, TABLES, TYPES, csv_zeilen, ueberleben_bis
from steuertarif import altersentlastung, altersentlastung_satz, mehrsteuer, tarif
from todesfall import Todesmodell, kapitalzahlung


CONFIG = json.loads((ROOT / 'Daten/Steuerannahmen.json').read_text(encoding='utf-8-sig'))
PROFIL = {'standard': 40000}
STANDARD = CONFIG['standard']
# Reine Tarifkontrollen aus v11 laufen ohne Altersentlastungsbetrag. Die AEB-Fälle stehen gesondert.
OHNE_AEB = STANDARD | {'altersentlastung': False}


class Kontrolle(TestCase):
    def test_brutto_und_renditeschocks(self):
        self.assertEqual(len(pruefe(ROOT)), 132)
        for pfad, soll in [('Konstant', 93), ('Einbruch zu Beginn', 89), ('Einbruch spät', 95)]:
            self.assertEqual(brutto.rechne(pfad=pfad)['Break-even'], soll)
        self.assertAlmostEqual(brutto.rechne()['Erste Rate'], 100000 / 240)
        self.assertEqual(brutto.rechne()['Break-even garantiert'], 99)

    def test_tarifgrenzen_und_rundung(self):
        # § 32a: Grenzpunkte direkt eingesetzt und jeweils auf volle Euro abgerundet.
        for zve, soll in [(12348.99, 0), (12420, 10), (17799, 1034), (17800, 1035),
                          (69878, 18213), (69879, 18213), (277825, 105550), (277826, 105551)]:
            with self.subTest(zve=zve):
                self.assertEqual(tarif(zve, 2027), soll)
        self.assertEqual(mehrsteuer(40000, 0, 2027), 0)
        self.assertEqual(mehrsteuer(80000, 5000, 2027, True), 2 * (8011 - 7209))

    def test_kalenderjahre_und_schluss(self):
        jan = Modell(OHNE_AEB, PROFIL, PROFIL)
        jan_werte = jan.jahresvergleich()
        self.assertAlmostEqual(jan_werte[0]['Plan_Netto'], 5000 - (8835 - 7209))
        self.assertAlmostEqual(jan_werte[0]['Rente_Netto'], 3895.27246019 - (8468 - 7209), places=5)
        endjahr = next(z for z in jan_werte if z['Jahr'] == 2047)
        self.assertAlmostEqual(endjahr['Plan_Schlussauszahlung'], 425.345178, places=5)
        self.assertAlmostEqual(endjahr['Plan_Netto'], 425.345178 - (7344 - 7209), places=5)
        self.assertEqual(len([r for r in jan_werte if r['Plan_Schlussauszahlung']]), 1)
        jul = Modell(OHNE_AEB | {'startmonat': 7}, PROFIL, PROFIL)
        tod = list(jul.jahresrechnung(jul.inhaberzahlungen('Auszahlplan', 7), 'Inhaber', 7))
        self.assertEqual([(z['Jahr'], z['Mehrsteuer']) for z in tod], [(2027, 802), (2028, 265)])
        self.assertAlmostEqual(tod[0]['Netto'], 2500 - 802)
        self.assertAlmostEqual(tod[1]['Netto'], 5000 / 6 - 265)

    def test_break_even_linearkontrolle_und_rueckkreuzung(self):
        werte = [(2028, -110), (2029, 70), (2030, -5), (2031, 0), (2032, 20)]
        self.assertEqual(dauerhaft(werte), 2031)
        self.assertEqual(dauerhaft([(j, .7 * differenz) for j, differenz in werte]), 2031)
        self.assertIsNone(dauerhaft(werte[:3]))
        m = Modell(OHNE_AEB | {'planrendite': .024}, PROFIL, PROFIL)
        jahre = m.jahresvergleich()
        brutto_diff = accumulate(z['Rente_Brutto'] - z['Plan_Brutto'] for z in jahre)
        self.assertEqual(dauerhaft([(z['Jahr'], b) for z, b in zip(jahre, brutto_diff)]), 2054)
        self.assertEqual(dauerhaft([(z['Jahr'], z['Differenz']) for z in jahre]), 2053)

    def test_bmf_kapitalfall_und_negativer_unterschied(self):
        m = Modell(STANDARD | {'diskont': 0}, PROFIL, PROFIL)
        zahlung = kapitalzahlung(0, 55500, 38000, 3500, 5000)
        r, = m.jahresrechnung([zahlung], 'Kind', 0)
        self.assertEqual([r[k] for k in ('Auszahlung_vor_ESt', 'Steuerpflichtig', 'Mehrsteuer', 'Netto', 'Barwert')],
                         [47000, 14000, 4771, 42229, 42229])
        self.assertEqual(kapitalzahlung(0, 55500, 38000, 3500, 5000, True).bemessung, 7000)
        z, = m.jahresrechnung([kapitalzahlung(0, 2500, 3000, 0, 0)], 'Kind', 0)
        self.assertEqual(z['Steuerpflichtig'], -500)
        self.assertLess(z['Mehrsteuer'], 0)
        # Zwei Zuflüsse an einen Empfänger im gleichen Jahr: Summe vor dem Tarif.
        z, = m.jahresrechnung([Zahlung(0, 1000), Zahlung(3, 4000)], 'Kind', 3)
        self.assertEqual(z['Mehrsteuer'], 1626)

    def test_ehe_gueltig_und_keine_doppelte_rate(self):
        m = Todesmodell(STANDARD | {'plan_todesfall': 'EHE_TRANSFER'}, PROFIL, PROFIL, (40000, 3000, 10000))
        status, empfaenger, zahlungen = m.nachlass('Auszahlplan', 0)
        self.assertIn('Folgenetto offen', status)
        self.assertEqual(empfaenger, 'Ehepartner')
        r, = m.jahresrechnung(zahlungen, empfaenger, 0)
        self.assertEqual((r['Netto'], r['Mehrsteuer'], r['Brutto']), (0, 0, 0))
        selbst, = m.inhaberzahlungen('Auszahlplan', 0)
        self.assertAlmostEqual(r['Uebertragungswert'], (100000 - selbst.betrag) * 1.025 ** (1 / 12))
        self.assertGreater(m.nachlass('Auszahlplan', 239)[2][0].uebertragung, 0)
        self.assertEqual(m.nachlass('Auszahlplan', 240)[2], [])
        self.assertEqual(m.inhaberzahlungen('Auszahlplan', 240)[-1].art, 'Schlussauszahlung')

    def test_garantie_neu_alt_und_zahlungstermin(self):
        neu = Todesmodell(STANDARD | {'garantie': 10, 'diskont': 0}, PROFIL, PROFIL, (40000, 3000, 10000))
        alt = Todesmodell(neu.parameter | {'rentengarantie_fall': 'ALT_GARANTIE'}, PROFIL, PROFIL, neu.foerderung)
        raten = neu.nachlass('Leibrente', 118)[2]
        selbst = neu.inhaberzahlungen('Leibrente', 118)
        self.assertEqual([z.monat for z in raten], [119])
        self.assertEqual(selbst[-1].monat, 118)
        sollrate = brutto.rechne(g=10)['Garantierente'] * (1.025 / 1.01) ** 9
        r, = neu.jahresrechnung(raten, 'Kind', 118)
        self.assertAlmostEqual(r['Brutto'], sollrate)
        self.assertEqual((r['Zulagenabzug'], r['Steuerfoerderungsabzug']), (0, 0))
        self.assertAlmostEqual(r['Barwert'], r['Netto'])
        self.assertEqual(neu.nachlass('Leibrente', 119)[2], [])
        self.assertEqual(neu.inhaberzahlungen('Leibrente', 119)[-1].monat, 119)
        self.assertTrue(alt.nachlass('Leibrente', 118)[0].startswith('Ungeklärt'))
        self.assertEqual(alt.nachlass('Leibrente', 119)[0], 'Kein Anspruch')

    def test_erwartungswerte_progression_und_null_diskont(self):
        m = Modell(OHNE_AEB | {'diskont': 0}, PROFIL, PROFIL)
        self.assertAlmostEqual(fsum(w for _, w in m.todespfade()), 1, places=12)
        self.assertEqual(list(m.todespfade())[-1], (None, 0))
        spaet, = m.jahresrechnung([Zahlung(5, 5000)], 'Inhaber', 6)
        frueh = list(m.jahresrechnung([], 'Inhaber', 1))
        self.assertEqual(frueh, [])
        hand = (0 + (5000 - 1626)) / 2
        self.assertEqual(spaet['Netto'] / 2, hand)
        self.assertEqual(spaet['Barwert'], spaet['Netto'])
        self.assertEqual(hand, 1687)
        self.assertEqual(2500 - mehrsteuer(40000, 2500, 2027), 1698)

    def test_ansparwerte(self):
        anspar = CONFIG['anspar']
        basis = list(ansparhistorie(anspar, 'Referenz', .03))
        self.assertEqual(len(basis), 25)
        self.assertEqual([basis[0][k] for k in ('Eigenbeitrag', 'Zulage', 'Depot_Ende')], [487, 38, 525])
        self.assertEqual(basis[-1]['Steuerfoerderung'], 482)
        self.assertAlmostEqual(basis[-1]['Depot_Ende'], 60021.805988, places=5)
        self.assertAlmostEqual(kalibriere(anspar, 'Referenz', 100000)[-1]['Depot_Ende'], 100000, places=6)


    def test_altersentlastung(self):
        # § 24a Satz 5, Tabelle: Jahrgang = Kalenderjahr nach Vollendung des 64. Lebensjahres.
        for kohorte, soll in [(2005, ('0.4', 1900)), (2020, ('0.16', 760)), (2022, ('0.144', 684)),
                              (2023, ('0.14', 665)), (2027, ('0.124', 589)), (2030, ('0.112', 532)), (2058, ('0', 0))]:
            satz, hoechst = altersentlastung_satz(kohorte)
            self.assertEqual((float(satz), hoechst), (float(soll[0]), soll[1]))
        self.assertEqual(altersentlastung(5000, 2027), 589)                     # 620 gekappt
        self.assertAlmostEqual(altersentlastung(3895.27, 2027), 483.01348)      # 12,4 % unter der Kappung
        self.assertAlmostEqual(altersentlastung(5000, 2027, 4000), 589 - 496)   # Vermietung verbraucht zuerst
        self.assertEqual(altersentlastung(5000, 2027, 10000), 0)
        self.assertEqual(altersentlastung(-500, 2027), 0)
        m = Modell(STANDARD, PROFIL, PROFIL)
        jahre = m.jahresvergleich()
        # Hand: Plan 5.000 - 589 = 4.411, T(44.411) = 8.639. Rente 3.895,27 - 483,01 = 3.412,26, T(43.412) = 8.309.
        self.assertAlmostEqual(jahre[0]['Plan_Netto'], 5000 - (8639 - 7209))
        self.assertAlmostEqual(jahre[0]['Rente_Netto'], 3895.27246019 - (8309 - 7209), places=5)
        ohne = Modell(STANDARD | {'altersentlastung': False}, PROFIL, PROFIL).jahresvergleich()
        self.assertTrue(all(a['Plan_Mehrsteuer'] <= b['Plan_Mehrsteuer'] and a['Rente_Mehrsteuer'] <= b['Rente_Mehrsteuer']
                            for a, b in zip(jahre, ohne)))
        # Empfänger erhalten keinen Abzug: Kind wie bisher 1.626 Mehrsteuer auf 5.000.
        kind, = m.jahresrechnung([Zahlung(0, 5000)], 'Kind', 0)
        self.assertEqual((kind['Altersentlastung'], kind['Mehrsteuer']), (0, 1626))

    def test_paar_splitting_und_witwensplitting(self):
        paar = {'gemeinsam': {'standard': 60000}, 'verwitwet': {'standard': 40000}}
        m = Modell(STANDARD | {'veranlagung': 'zusammen'}, PROFIL, PROFIL, paar)
        self.assertEqual(m.partnerstatus(2027), (1.0, 0.0, 0.0))
        s12 = m.partner_s[12]
        self.assertEqual(m.partnerstatus(2028), (s12, 1 - s12, 0.0))
        vorher = 1.0
        for jahr in range(2027, 2084):
            zusammen, witwe, einzel = m.partnerstatus(jahr)
            self.assertAlmostEqual(zusammen + witwe + einzel, 1, places=12)
            self.assertTrue(min(zusammen, witwe, einzel) >= -1e-15 and zusammen <= vorher + 1e-15)
            vorher = zusammen
        jahre = m.jahresvergleich()
        # Hand 2027, Splitting: Plan 2 x (T(32.205) - T(30.000)) = 2 x (4.847 - 4.217) = 1.260.
        # Rente: 3.412,26 / 2 = 1.706,13 -> 2 x (T(31.706) - 4.217) = 2 x 486 = 972.
        self.assertAlmostEqual(jahre[0]['Plan_Netto'], 5000 - 1260)
        self.assertAlmostEqual(jahre[0]['Rente_Netto'], 3895.27246019 - 972, places=5)
        # Gleiche Einkommen: 2 x 40.000 gemeinsam, Zusatzleistung halbiert je Splittinghälfte.
        gleich = Modell(STANDARD | {'veranlagung': 'zusammen'}, PROFIL, PROFIL,
                        {'gemeinsam': {'standard': 80000}, 'verwitwet': {'standard': 40000}}).jahresvergleich()
        self.assertAlmostEqual(gleich[0]['Plan_Mehrsteuer'], 2 * (tarif(42205.5, 2027) - tarif(40000, 2027)))
        # Ein Jahr mit allen drei Zuständen gegen die Mischung der drei Tarife.
        jahr = 2040
        zusammen, witwe, einzel = m.partnerstatus(jahr)
        b = next(z for z in jahre if z['Jahr'] == jahr)['Rente_Brutto']
        bem = b - altersentlastung(b, 2027)
        soll = (zusammen * mehrsteuer(60000, bem, jahr, True) + witwe * mehrsteuer(40000, bem, jahr, True)
                + einzel * mehrsteuer(40000, bem, jahr))
        self.assertAlmostEqual(next(z for z in jahre if z['Jahr'] == jahr)['Rente_Mehrsteuer'], soll, places=9)
        with self.assertRaises(ValueError):
            Modell(STANDARD | {'veranlagung': 'zusammen'}, PROFIL, PROFIL)
        with self.assertRaises(ValueError):
            Modell(STANDARD | {'veranlagung': 'zusammen', 'veranlagung_todesjahr': 'splitting'}, PROFIL, PROFIL, paar)

    def test_regression_v11_v12_ohne_neuerungen(self):
        # Mit der Periodentafel (Basis bis v12) müssen die früheren Referenzwerte unverändert herauskommen.
        with (DATA / 'szenarien.csv').open(encoding='utf-8-sig', newline='') as f:
            werte = {z['Szenario']: z for z in csv.DictReader(f)}
        v12 = werte['34 Bewertung Periodentafel (bis v12)']
        self.assertAlmostEqual(float(v12['Plan_BW_Inhaber']), 60252.91, places=2)     # Ergebnisbericht v12
        self.assertAlmostEqual(float(v12['Rente_BW_Inhaber']), 52285.68, places=2)
        plan, rente = gegen.erwartete_barwerte(None, False, basis='Bevölkerung')        # v11: ohne AEB
        self.assertAlmostEqual(plan, 57548.57, places=2)
        self.assertAlmostEqual(rente, 49426.08, places=2)
        self.assertEqual(werte['29 Ohne Altersentlastungsbetrag']['Break_even'], '2054')
        self.assertEqual(werte['01 Referenz']['Altersentlastung'], 'ja')
        self.assertEqual(werte['01 Referenz']['Sterbetafel'], 'Kohorte V2')
        self.assertEqual(werte['31 Ehepaar 40.000 + 20.000 EUR']['Veranlagung'], 'Zusammen (40k+20k)')
        # Zahlungsströme und Break-even hängen nicht von der Bewertungstafel ab.
        for feld in ('Break_even', 'Plan_Netto_Start', 'Rente_Netto_Start'):
            self.assertEqual(werte['01 Referenz'][feld], v12[feld])

    def test_kohorte_und_gesamtrente(self):
        tafeln, pruefung = kohorte.pruefe()         # CSV und Sterbetafel-TMDL passen zum amtlichen Auszug 12621-0003
        amtlich = kohorte.lebenserwartung_amtlich()
        self.assertEqual(len(tafeln), 36)            # 3 Varianten x 2 Geschlechter x Jahrgänge 1957 bis 1962
        for (v, g, jahrgang) in tafeln:
            # Jede Tafel reproduziert über referenzrechnung.py alle amtlichen e(65) bis e(100) ihres Jahrgangs,
            # der Trendregler bleibt unbeachtet.
            for x in range(65, 101):
                lebt, e = 1.0, 0.0
                for a in range(x, 122):
                    qa = brutto.sterbewkt(v, g, a, jahrgang + a, 0.02)
                    e += lebt * (1 - qa / 2)
                    lebt *= 1 - qa
                self.assertAlmostEqual(e, amtlich[v, g, jahrgang, x], delta=5e-5, msg=(v, g, jahrgang, x))
        # Beginn mit x: Python nimmt die Tafel des Jahrgangs 2027 - x.
        for x in range(65, 71):
            q = tafeln['Kohorte V2', 'Frau', 2027 - x]
            s_monat = brutto.ueberleben('Kohorte V2', 'Frau', x, 0)
            produkt = 1.0
            for k in range(25):
                self.assertAlmostEqual(s_monat[12 * k], produkt, places=12, msg=(x, k))
                produkt *= 1 - q[x + k]
            self.assertAlmostEqual(kohorte.lebenserwartung(q, x), amtlich['Kohorte V2', 'Frau', 2027 - x, x], delta=5e-5)
        self.assertEqual(brutto.sterbewkt('Kohorte V2', 'Frau', 80, 2037, 0), tafeln['Kohorte V2', 'Frau', 1957][80])
        for g in ('Frau', 'Mann'):
            e65 = [amtlich[f'Kohorte V{i}', g, 1962, 65] for i in (1, 2, 3)]
            self.assertEqual(e65, sorted(e65))
        with self.assertRaises(ValueError):
            Modell(STANDARD | {'partner_startalter': 72}, PROFIL, PROFIL)
        # Kohortenbasis ignoriert den Trendregler.
        a, b = brutto.rechne(basis='Kohorte V2'), brutto.rechne(basis='Kohorte V2', s=0.02)
        self.assertEqual(a['BW Rente Leistung', 'Frau'], b['BW Rente Leistung', 'Frau'])
        # Gesamtrente: Garantie unverändert, Überschussstrom und Barwert exakt proportional.
        u = brutto.rechne(basis='Kohorte V2', u=1.1)
        self.assertEqual(u['Garantierente'], a['Garantierente'])
        self.assertEqual(u['Break-even garantiert'], a['Break-even garantiert'])
        self.assertAlmostEqual(u['BW Rente Leistung', 'Frau'], 1.1 * a['BW Rente Leistung', 'Frau'], places=7)
        self.assertAlmostEqual(u['BW Garantie Leistung', 'Frau'], a['BW Garantie Leistung', 'Frau'], places=9)
        self.assertLessEqual(u['Break-even'], a['Break-even'])
        m1 = Modell(STANDARD, PROFIL, PROFIL)
        m2 = Modell(STANDARD | {'gesamtrente': 1.1}, PROFIL, PROFIL)
        r1, r2 = m1.stroeme[0]['Leibrente'], m2.stroeme[0]['Leibrente']
        self.assertTrue(all(isclose(y.betrag, 1.1 * x.betrag, rel_tol=1e-12) for x, y in zip(r1, r2)))
        self.assertEqual(m1.stroeme[0]['Auszahlplan'], m2.stroeme[0]['Auszahlplan'])
        with self.assertRaises(ValueError):
            Modell(STANDARD | {'gesamtrente': 0.9}, PROFIL, PROFIL)
        with self.assertRaises(ValueError):
            Modell(STANDARD | {'bewertungstafel': 'Kohorte V9'}, PROFIL, PROFIL)

    def test_lebenserwartung_und_seite_4(self):
        raster, tafeln = export_lebenserwartung.main()
        self.assertEqual(csv_zeilen('lebenserwartung', TABLES['Lebenserwartung'][1]),
                         [[round(z[k], 6) if isinstance(z[k], float) else z[k] for k in TABLES['Lebenserwartung'][1]] for z in raster])
        werte = {z['Tafel']: z for z in tafeln}
        v2 = werte['Kohorte V2 (Standard)']
        # Gleicher Wert wie Kontrollwert 99 (DAX-Sollwert) und wie Periodentafel bis v12.
        text, _ = kontrollwerte.lesen()
        soll99 = float(re.search(r'\{99, .*, ([-0-9.e]+)\}', text).group(1))
        self.assertAlmostEqual(v2['Rente_BW'], soll99, places=6)
        self.assertAlmostEqual(werte['Periodentafel 2023/2025 (bis v12)']['Rente_BW'], 72701.04843771, places=5)
        self.assertTrue(all(abs(z['Plan_BW_Gesamt'] - 100000) < 1e-6 for z in raster))  # Diskontzins = Planrendite
        for name in ('Gleichstand mit Garantierente als Start', 'Gleichstand mit Gesamtrente 110 %'):
            spalte = 'Differenz' if 'Garantierente' in name else 'Differenz_Angebot'
            self.assertLess(abs(werte[name][spalte]), 0.01)
        e = [z['Lebenserwartung'] for z in raster]
        self.assertEqual(e, sorted(e))
        self.assertTrue(all(b['Rente_BW'] > a['Rente_BW'] for a, b in zip(raster, raster[1:])))

    def test_netto_folien(self):
        referenz, varianten, hebel, vergleich = export_folien.main()   # Exporte wiederholbar und gleich den Tabellen
        for name, zeilen in (('FolieReferenz', referenz), ('FolieVarianten', varianten), ('FolieHebel', hebel),
                             ('FolieVergleich', vergleich)):
            datei, schema = TABLES[name]
            erwartet = [[TYPES[typ][2](z[feld]) for feld, typ in schema.items()] for z in zeilen]
            self.assertEqual(csv_zeilen(datei, schema), erwartet)
        with (DATA / 'szenarien.csv').open(encoding='utf-8-sig', newline='') as f:
            szen = {z['Szenario']: z for z in csv.DictReader(f)}
        for z in varianten + hebel:
            s = szen[z['Szenario']]
            leb = float(s['Plan_BW_Inhaber']) - float(s['Rente_BW_Inhaber'])
            self.assertAlmostEqual(float(z.get('Vorsprung_Lebzeiten', z.get('Vorsprung'))), leb, places=2)
        for z in varianten:
            s = szen[z['Szenario']]
            self.assertAlmostEqual(float(z['Vorsprung_Gesamt']), float(s['Plan_BW_Gesamt']) - float(s['Rente_BW_Gesamt']), places=2)
            self.assertGreater(float(z['Vorsprung_Lebzeiten']), 0)              # Aussage der Folie 9
            self.assertGreater(float(z['Vorsprung_Erben']), 0)                  # gestapelte Balken ohne negative Teile
        plan = float(referenz[-1]['Plan_Kumuliert'])
        einholen = next(z for z in referenz if float(z['Rente_Kumuliert']) >= plan)
        self.assertEqual((einholen['Jahr'], einholen['Alter']), (2053, 91))
        self.assertEqual(szen['01 Referenz']['Netto_Break_even_Jahr'], '2053')
        rendite = [float(z['Vorsprung']) for z in hebel if z['Gruppe'] == 'Rendite' and z['Variante'].startswith('Planrendite')]
        self.assertEqual([v < 0 for v in rendite], [True, True, True, True, False, False])
        # Seiten: Format, Reihenfolge nach den Grundlagen, Felder vorhanden.
        def lesen(pfad):
            return pfad.read_bytes().decode('utf-8-sig').replace('\r\n', '\n')
        reihenfolge = json.loads(lesen(PAGES / 'pages.json'))['pageOrder']
        i = reihenfolge.index(GRUNDLAGEN)
        self.assertEqual(reihenfolge[i + 1:i + 5], list(FOLIEN))
        felder = {}
        for name in ('FolieReferenz', 'FolieVarianten', 'FolieHebel', 'FolieVergleich'):
            inhalt = lesen(MODEL / 'tables' / f'{name}.tmdl')
            felder[name] = set(TABLES[name][1]) | set(re.findall(r"\tmeasure '([^']+)'", inhalt))
        for seite in FOLIEN:
            page = json.loads(lesen(PAGES / seite / 'page.json'))
            self.assertEqual((page['width'], page['height']), (1080, 1350))
            for pfad in (PAGES / seite / 'visuals').glob('*/visual.json'):
                visual = json.loads(lesen(pfad))['visual']
                for role in visual.get('query', {}).get('queryState', {}).values():
                    for projection in role['projections']:
                        feld, = projection['field'].values()
                        self.assertIn(feld['Property'], felder[feld['Expression']['SourceRef']['Entity']])

    def test_vergleich_mit_erstem_beitrag(self):
        # Vier Felder: vor/nach Steuern mit Periodentafel (erster Beitrag) und Kohortentafel.
        werte = {(z['Tafel'], z['Steuer']): float(z['Vorsprung']) for z in export_folien.main()[3]}
        self.assertAlmostEqual(werte['Periodentafel', 'vor Steuern'], 85021.33317649 - 72701.04843809, places=2)   # Kontrollwerte 9, 11
        self.assertAlmostEqual(werte['Kohortentafel', 'vor Steuern'], 86427.5062271 - 76645.79200496, places=2)    # Kontrollwerte 97, 99
        self.assertTrue(all(v > 0 for v in werte.values()))                      # Rangfolge in allen vier Fällen gleich
        # Vergleichbarkeit: Die Nettorechnung ohne Steuer ergibt genau die Bruttowerte.
        original = gegen.zusatzsteuer
        try:
            gegen.zusatzsteuer = lambda *args, **kwargs: 0
            for tafel, basis in (('Periodentafel', 'Bevölkerung'), ('Kohortentafel', 'Kohorte V2')):
                plan, rente = gegen.erwartete_barwerte(None, True, basis=basis)
                self.assertAlmostEqual(plan - rente, werte[tafel, 'vor Steuern'], places=2)
        finally:
            gegen.zusatzsteuer = original
        # Zählweise der Folie 8: Jahre Rentenbezug bis zum Aufholen, netto 27, brutto 28 (= Break-even-Alter 93).
        with (DATA / 'szenarien.csv').open(encoding='utf-8-sig', newline='') as f:
            z = next(z for z in csv.DictReader(f) if z['Szenario'] == '01 Referenz')
        self.assertEqual((int(z['Netto_Break_even_Jahr']) - 2026, int(z['Brutto_Break_even_Jahr']) - 2026), (27, 28))
        self.assertEqual(65 + 28, brutto.rechne(basis='Kohorte V2')['Break-even'])

    def test_folien_v13_4_2(self):
        # Neues Szenario 38: Sinken Plan- und Rentenrendite gemeinsam auf 1 %, bleibt der Plan vorn.
        hebel = {z['Variante']: float(z['Vorsprung']) for z in export_folien.main()[2]}
        plan, rente = gegen.erwartete_barwerte(None, True, plan_rendite=0.01, rentenzins=0.01)   # unabhängige Gegenrechnung
        self.assertAlmostEqual(hebel['Plan und Rente je 1 %'], plan - rente, places=2)
        self.assertGreater(hebel['Plan und Rente je 1 %'], 0)
        self.assertLess(hebel['Planrendite 1 %'], 0)
        # Überleben bis zum Aufholen nach 27 Jahren, aus pfade.csv und direkt aus der Sterbetafel des Modells.
        konfig = json.loads((ROOT / 'Daten/Steuerannahmen.json').read_text(encoding='utf-8-sig'))
        p = konfig['standard']
        historie = kalibriere(konfig['anspar'], p['ansparprofil'], p['kapital'])
        foerderung = tuple(fsum(z[k] for z in historie) for k in ('Eigenbeitrag', 'Zulage', 'Steuerfoerderung'))
        modell = Todesmodell(p, konfig['einkommen_auszahlung'][p['inhaber']], konfig['einkommen_empfaenger'][p['empfaenger']],
                             foerderung, None, None)
        self.assertAlmostEqual(ueberleben_bis('01 Referenz', 12 * 27), modell.s[12 * 27], places=10)
        self.assertEqual(round(100 * modell.s[12 * 27]), 34)
        # Folientexte
        texte = {}
        for seite in FOLIEN:
            texte[seite] = ' '.join((PAGES / seite / 'visuals' / v.name / 'visual.json').read_text(encoding='utf-8-sig')
                                    for v in (PAGES / seite / 'visuals').iterdir())
        n8, n9, _, n11 = FOLIEN
        self.assertIn('Das erleben 34 % der 65-jährigen Frauen.', texte[n8])
        self.assertIn('Nach Steuern bleiben rund 71 % des Bruttobarwerts beim Plan und 72 % bei der Leibrente.', texte[n9])
        self.assertIn('Barwertvorsprung des Auszahlplans zu Lebzeiten', texte[n9])
        self.assertIn('Riester-Altvertrag', texte[n8])
        self.assertNotIn('im Altersvorsorgedepot', ' '.join(texte.values()))
        self.assertIn('Anfangsrente 10 % über Garantierente', hebel)
        # Folie 11: Gesamtbeschriftungen statt Datenbeschriftungen, „Dynamisch“ aus (wie in Power BI eingestellt)
        for vname in ('5f0a1c2d3e4f60001004', '5f0a1c2d3e4f60001006'):
            objekte = json.loads((PAGES / n11 / 'visuals' / vname / 'visual.json').read_text(encoding='utf-8-sig'))['visual']['objects']
            self.assertEqual(objekte['labels'][0]['properties']['show']['expr']['Literal']['Value'], 'false')
            self.assertEqual(objekte['totals'][0]['properties']['show']['expr']['Literal']['Value'], 'true')
            self.assertEqual(objekte['general'][0]['properties']['responsive']['expr']['Literal']['Value'], 'false')
        self.assertIn('Sinken beide auf 1 %, bleibt der Plan 7.248 € vorn.', texte[n11])
        self.assertIn('Leibrente sonst mit 2,5 %', texte[n11])

    def test_punktebild(self):
        # PNG statt SVG-Measure: 65 orange Punkte wie das Modell, durchsichtig, registriert, Visual verweist darauf.
        self.assertEqual(punktebild.pruefe(), 65)
        s = brutto.rechne(basis='Kohorte V2')['Überleben', 'Frau']
        self.assertEqual(punktebild.anteil_orange(), round(100 * s))

    def test_modell_und_bericht_v13(self):
        def lesen(pfad):
            return pfad.read_bytes().decode('utf-8-sig').replace('\r\n', '\n')
        k = lesen(MODEL / 'tables/_Kennzahlen.tmdl')
        self.assertIn("SELECTEDVALUE ( 'P Sterblichkeit'[Sterblichkeit], \"Kohorte V2\" )", k)
        self.assertIn("measure 'u Gesamtrente' = SELECTEDVALUE ( 'P Gesamtrente'[Gesamtrente], 1 )", k)
        self.assertIn("'P Verzinsung Rente'[Verzinsung Rente] = 0.01, 'P Gesamtrente'[Gesamtrente] = 1 )", k)
        self.assertIn("'P Gesamtrente'[Gesamtrente] = _u,", k)
        for name in ("'Rente mit Überschüssen'", "'Summe Rente'", 'Break-even-Alter', "'Break-even erstmals'",
                     "'BW Rente zu Lebzeiten'", "'BW Rente Nachlass'"):
            start = k.index(f'\tmeasure {name} =')
            block = k[start:k.index('\n\t/// ', start)]
            self.assertIn('[Anfangsrente]', block, name)
            self.assertNotIn('[Garantierente]', block, name)
        self.assertEqual(len(re.findall(r'^\tmeasure ', k, re.M)), 82)
        self.assertEqual(k.count('&& ( NOT _kohorte || Sterbetafel[Basisjahr] = _j - _x )'), 2)   # S und q
        st = lesen(MODEL / 'tables/Sterbetafel.tmdl')
        self.assertIn('List.Combine({Amtlich, Fortschreibung, Kohorte, ErsteOrdnung, ZweiteOrdnung})', st)
        ps = lesen(MODEL / 'tables/P Sterblichkeit.tmdl')
        self.assertTrue(all(f'{{"{v}"}}' in ps for v in ('Kohorte V1', 'Kohorte V2', 'Kohorte V3', 'Bevölkerung')))
        pg = lesen(MODEL / 'tables/P Gesamtrente.tmdl')
        werte = [float(w) for w in re.findall(r'\{(\d\.\d\d)\}', pg)]
        self.assertEqual(werte, [round(1 + i / 100, 2) for i in range(41)])
        modell = lesen(MODEL / 'model.tmdl')
        for t in ("'P Gesamtrente'", 'Lebenserwartung', 'LebenserwartungTafel'):
            self.assertIn(f'ref table {t}\n', modell)
        text, _ = kontrollwerte.lesen()
        self.assertEqual(kontrollwerte.aktualisiere(text), text)
        # Seite 4: Felder vorhanden, altes Balkendiagramm entfernt, keine Bevölkerungs-Titel mehr.
        spalten = {}
        for name in ('Lebenserwartung', 'LebenserwartungTafel'):
            inhalt = lesen(MODEL / 'tables' / f'{name}.tmdl')
            spalten[name] = set(TABLES[name][1]) | set(re.findall(r"\tmeasure '([^']+)'", inhalt))
        spalten['_Kennzahlen'] = set(re.findall(r"\tmeasure '?([^'=]+?)'? =", k))
        visuals = list((PAGES / BARWERTE / 'visuals').glob('*/visual.json'))
        self.assertFalse((PAGES / BARWERTE / 'visuals/66df40bced860fe1c0f3').exists())
        for pfad in visuals:
            roh = lesen(pfad)
            self.assertNotIn('Bevölkerung', roh)
            visual = json.loads(roh)['visual']
            for role in visual.get('query', {}).get('queryState', {}).values():
                for projection in role['projections']:
                    feld, = projection['field'].values()
                    self.assertIn(feld['Property'], spalten[feld['Expression']['SourceRef']['Entity']])
        # Rechenmodell: Basis Kohorte V2, Regler für die Gesamtrente.
        r = PAGES / '46a66f228788a346d3e4/visuals'
        self.assertIn("'Kohorte V2'", lesen(r / '0a83f1b7626bd2afdeaa/visual.json'))
        self.assertIn('"P Gesamtrente"', lesen(r / '4e0a1b2c3d4e5f600003/visual.json'))

    def test_bi_importe_und_visualfelder(self):
        spalten = {}
        for name, (datei, schema) in TABLES.items():
            inhalt = (MODEL / 'tables' / f'{name}.tmdl').read_text(encoding='utf8')
            # Alle Teile des Text.Combine-Blocks, auch ein kurzes letztes Stück (bis v13: nur Teile ab 20 Zeichen).
            block = re.search(r'Text\.Combine\(\{(.*?)\}\)', inhalt, re.S).group(1)
            chunks = re.findall(r'"([A-Za-z0-9+/=]+)"', block)
            payload = json.loads(zlib.decompress(base64.b64decode(''.join(chunks)), -15))
            self.assertEqual(payload, csv_zeilen(datei, schema))
            spalten[name] = set(schema) | set(re.findall(r"\tmeasure '([^']+)'", inhalt))
        meta = json.loads((PAGES / 'pages.json').read_text(encoding='utf8'))
        self.assertEqual(meta['pageOrder'].count(PAGE), 1)
        for pfad in (PAGES / PAGE / 'visuals').glob('*/visual.json'):
            visual = json.loads(pfad.read_text(encoding='utf8'))['visual']
            for role in visual.get('query', {}).get('queryState', {}).values():
                for projection in role['projections']:
                    feld, = projection['field'].values()
                    self.assertIn(feld['Property'], spalten[feld['Expression']['SourceRef']['Entity']])
        szenarien, jahre, todesalter = [csv_zeilen(*TABLES[t]) for t in ('NettoSzenario', 'NettoJahr', 'NettoTod')]
        self.assertEqual(len({z[0] for z in szenarien}), len(szenarien))
        self.assertEqual({z[0] for z in szenarien}, {z[0] for z in jahre} | {z[0] for z in todesalter})
        self.assertEqual(len({tuple(z[:2]) for z in jahre}), len(jahre))
        self.assertEqual(len({tuple(z[:3]) for z in todesalter}), len(todesalter))
        self.assertAlmostEqual(next(z[6] for z in jahre if z[:2] == ['01 Referenz', 2027]), 3570)
        self.assertAlmostEqual(next(z[6] for z in jahre if z[:2] == ['29 Ohne Altersentlastungsbetrag', 2027]), 3374)

    def test_veroeffentlichte_pfade_und_detail(self):
        with (DATA / 'pfade.csv').open(encoding='utf-8-sig', newline='') as f:
            pfade = list(csv.DictReader(f))
        gruppen = defaultdict(list)
        for p in pfade:
            gruppen[p['Szenario'], p['Produkt']].append(p)
        with (DATA / 'erwartungswerte.csv').open(encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                pfadgruppe = gruppen[r['Szenario'], r['Produkt']]
                self.assertAlmostEqual(fsum(float(p['Wahrscheinlichkeit']) for p in pfadgruppe), 1, places=12)
                for feld in ('BW_Inhaber', 'BW_Empfaenger', 'BW_Gesamt', 'BW_Uebertragung'):
                    if r[feld]:
                        self.assertAlmostEqual(float(r[feld]), fsum(float(p['Wahrscheinlichkeit']) * float(p[feld])
                                                                   for p in pfadgruppe if p[feld]), places=7)
        with gzip.open(DATA / 'zahlungsdetail.csv.gz', 'rt', encoding='utf-8-sig', newline='') as f:
            gruppe, schluessel = None, set()
            for z in csv.DictReader(f):
                pfad = (z['Szenario'], z['Produkt'], z['Pfad'])
                if pfad != gruppe:
                    gruppe, schluessel = pfad, set()
                key = (z['Empfaenger'], z['Jahr'])
                self.assertNotIn(key, schluessel)
                schluessel.add(key)
                if z['Netto']:
                    abzug = sum(float(z[k]) for k in ('Zulagenabzug', 'Steuerfoerderungsabzug', 'Mehrsteuer'))
                    self.assertTrue(isclose(float(z['Brutto']) - abzug, float(z['Netto']), abs_tol=1e-8))


if __name__ == '__main__':
    main(verbosity=2)
