"""Erzeugt Prüfdateien und den Datenausschnitt für die Netto-Berichtsseite."""
import argparse
import csv
import gzip
import io
import json
from collections import defaultdict
from contextlib import contextmanager, ExitStack
from math import fsum
from pathlib import Path

from brutto_pruefung import pruefe
from netto import ansparhistorie, dauerhaft, kalibriere
from todesfall import Todesmodell

ROOT = Path(__file__).resolve().parents[1]
PRODUKTE = ('Auszahlplan', 'Leibrente')
FELDER_DETAIL = ('Empfaenger', 'Jahr', 'Alter', 'Art', 'ZVE', 'Veranlagung', 'Brutto', 'Beitragsbasis',
                 'Zulagenabzug', 'Steuerfoerderungsabzug', 'Steuerpflichtig', 'Altersentlastung', 'Auszahlung_vor_ESt', 'Mehrsteuer',
                 'Netto', 'Barwert_Brutto', 'Barwert', 'Uebertragungswert', 'BW_Uebertragung', 'Schlussauszahlung',
                 'Steuerzeit_Monat')
FELDER_SCHLUESSEL = ('Szenario', 'Produkt', 'Pfad', 'Todesmonat')


@contextmanager
def csv_ausgabe(pfad):
    with ExitStack() as stack:
        if pfad.suffix == '.gz':
            binary = stack.enter_context(pfad.open('wb'))
            packed = stack.enter_context(gzip.GzipFile(filename='', mode='wb', fileobj=binary, mtime=0))
            f = stack.enter_context(io.TextIOWrapper(packed, encoding='utf-8-sig', newline=''))
        else:
            f = stack.enter_context(pfad.open('w', encoding='utf-8-sig', newline=''))
        yield f


def schreiben(pfad, zeilen):
    with csv_ausgabe(pfad) as f:
        writer = None
        for zeile in zeilen:
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=zeile, lineterminator='\n')
                writer.writeheader()
            writer.writerow(zeile)


def rechne_pfad(modell, produkt, monat, detail, schluessel):
    status, empfaenger, zahlungen = modell.nachlass(produkt, monat)
    offen = status.startswith('Ungeklärt')
    inhaber_offen = produkt == 'Auszahlplan' and modell.parameter['plan_todesfall'] == 'ALT_PLAN_UNGEKLAERT'
    inhaber = [] if inhaber_offen else list(modell.jahresrechnung(
        modell.inhaberzahlungen(produkt, modell.horizont if monat is None else monat), 'Inhaber', monat))
    detail.writerows(schluessel | z for z in inhaber)
    if inhaber_offen:
        detail.writerow(schluessel | {'Empfaenger': 'Inhaber', 'Art': 'Ungeklärt: Altplan'})
    if offen:
        pro_jahr = defaultdict(list)
        for zahlung in zahlungen:
            pro_jahr[modell.jahr(zahlung.monat)].append(zahlung)
        detail.writerows(schluessel | {'Empfaenger': empfaenger, 'Jahr': jahr, 'Art': status,
                                       'Brutto': fsum(z.betrag for z in zeilen),
                                       'Barwert_Brutto': fsum(z.betrag * modell.diskont(z.monat + z.monatsende)
                                                             for z in zeilen)}
                         for jahr, zeilen in sorted(pro_jahr.items()))
        nachlass = []
    else:
        nachlass = list(modell.jahresrechnung(zahlungen, empfaenger, monat))
        detail.writerows(schluessel | z for z in nachlass)
    hat_uebertragung = any(z.uebertragung for z in zahlungen)
    lo = None if inhaber_offen else fsum(z['Barwert'] for z in inhaber)
    to = None if offen or hat_uebertragung else fsum(z['Barwert'] for z in nachlass)
    return dict(Status=status, Empfaenger=empfaenger, Brutto_Tod=None if inhaber_offen else fsum(z.betrag for z in zahlungen),
                Beitragsbasis=None if offen else fsum(z['Beitragsbasis'] for z in nachlass),
                Steuerbasis=None if offen else fsum(z['Steuerpflichtig'] for z in nachlass),
                Zulagen=None if offen else fsum(z['Zulagenabzug'] for z in nachlass),
                Steuervorteil=None if offen else fsum(z['Steuerfoerderungsabzug'] for z in nachlass),
                Mehrsteuer=None if offen else fsum(z['Mehrsteuer'] for z in nachlass),
                Netto_Barzahlungen=None if offen else fsum(z['Netto'] for z in nachlass),
                BW_Inhaber=lo, BW_Empfaenger=to, BW_Gesamt=None if lo is None or to is None else lo + to,
                BW_Brutto_Inhaber=None if inhaber_offen else fsum(z['Barwert_Brutto'] for z in inhaber),
                BW_Brutto_Empfaenger=None if inhaber_offen else fsum(z.betrag * modell.diskont(z.monat + z.monatsende) for z in zahlungen),
                Uebertragung=fsum(z.uebertragung for z in zahlungen),
                BW_Uebertragung=fsum(z['BW_Uebertragung'] for z in nachlass))


def gewichteter_wert(pfade, feld):
    relevant = [p for p in pfade if p['Wahrscheinlichkeit'] > 0]
    if any(p[feld] is None for p in relevant):
        return None
    return fsum(p['Wahrscheinlichkeit'] * p[feld] for p in relevant)


def export(config, ausgabe):
    ausgabe.mkdir(parents=True, exist_ok=True)
    schreiben(ausgabe / 'brutto_sollpruefung.csv', pruefe(ROOT))
    anspar = config['anspar']
    kapital = config['standard']['kapital']
    standard_historien = {profil: kalibriere(anspar, profil, kapital) for profil in anspar['profile']}
    for zeilen in standard_historien.values():
        if zeilen[-1]['Rendite'] > anspar['renditegrenze'] and 'synthetische_foerderung' not in config:
            raise ValueError('Kalibriergrenze überschritten. Synthetische Förderbasis muss explizit dokumentiert sein.')
    schreiben(ausgabe / 'ansparhistorie.csv',
              (dict(Rechnung=modus) | z for profil in anspar['profile']
               for modus, zeilen in (('Kalibriert', standard_historien[profil]), ('3 %-Vergleich',
                                       ansparhistorie(anspar, profil, anspar['vergleichsrendite']))) for z in zeilen))
    zusammen, jahre, todesalter, erwartung, alle_pfade = [], [], [], [], []
    with csv_ausgabe(ausgabe / 'zahlungsdetail.csv.gz') as f:
        detail = csv.DictWriter(f, fieldnames=FELDER_SCHLUESSEL + FELDER_DETAIL, lineterminator='\n')
        detail.writeheader()
        for szenario, abweichung in config['szenarien'].items():
            p = config['standard'] | abweichung
            historie = standard_historien[p['ansparprofil']]
            szenario_basis = config.get('synthetische_foerderung', {}).get(p['ansparprofil'])
            if p['kapital'] != kapital and not szenario_basis:
                raise ValueError('Abweichendes Startkapital benötigt eine explizite Förderbasis.')
            felder = ('Eigenbeitrag', 'Zulage', 'Steuerfoerderung')
            foerderung = tuple(szenario_basis[k] if szenario_basis else fsum(z[k] for z in historie) for k in felder)
            paarprofil = config['einkommen_paar'][p['paar']] if p.get('veranlagung', 'einzeln') == 'zusammen' else None
            modell = Todesmodell(p, config['einkommen_auszahlung'][p['inhaber']], config['einkommen_empfaenger'][p['empfaenger']],
                                  foerderung, config.get('anbieterabrechnung', {}).get(szenario), paarprofil)
            jahreszeilen = modell.jahresvergleich()
            jahre.extend(dict(Szenario=szenario) | z for z in jahreszeilen)
            offen = jahreszeilen[0]['Differenz'] is None
            netto_diff = [(z['Jahr'], z['Differenz']) for z in jahreszeilen if z['Differenz'] is not None]
            brutto_kum = 0
            brutto_diff = []
            if not offen:
                for z in jahreszeilen:
                    brutto_kum += z['Rente_Brutto'] - z['Plan_Brutto']
                    brutto_diff.append((z['Jahr'], brutto_kum))
            break_even = dauerhaft(netto_diff)
            status_be = ('Offen' if offen else str(break_even) if break_even is not None
                         else f'Kein Einholen bis {jahreszeilen[-1]["Jahr"]}')
            eintrag = dict(Szenario=szenario, Break_even=status_be, Netto_Break_even_Jahr=break_even,
                           Brutto_Break_even_Jahr=dauerhaft(brutto_diff), Horizont=jahreszeilen[-1]['Jahr'],
                           Startmonat=p['startmonat'], Diskont=p['diskont'], Bewertungsprofil=p['person'],
                           Sterbetafel=p['bewertungstafel'], Inhaberprofil=p['inhaber'], Empfaengerprofil=p['empfaenger'],
                           Ansparprofil=p['ansparprofil'], Garantie=p['garantie'], Zuordnung=p['zuordnung'],
                           Planrendite=p['planrendite'], Rentenverzinsung=p['rentenverzinsung'], Renditepfad=p['renditepfad'],
                           Planfall=p['plan_todesfall'], Rentenfall=p['rentengarantie_fall'],
                           Plan_Netto_Start=jahreszeilen[0]['Plan_Netto'], Rente_Netto_Start=jahreszeilen[0]['Rente_Netto'])
            for produkt in PRODUKTE:
                pfade = []
                for monat, gewicht in modell.todespfade():
                    schluessel = dict(Szenario=szenario, Produkt=produkt, Pfad='S' if monat is None else f'T{monat:03}', Todesmonat=monat)
                    pfad = schluessel | dict(Wahrscheinlichkeit=gewicht,
                                             Todesalter=None if monat is None else p['startalter'] + monat // 12,
                                             Todesjahr=None if monat is None else modell.jahr(monat))
                    pfad |= rechne_pfad(modell, produkt, monat, detail, schluessel)
                    pfade.append(pfad)
                    if monat is not None and monat % 12 == 0:
                        todesalter.append(pfad)
                alle_pfade.extend(pfade)
                assert abs(fsum(pfad['Wahrscheinlichkeit'] for pfad in pfade) - 1) < 1e-12
                ew = {k: gewichteter_wert(pfade, k) for k in ('BW_Inhaber', 'BW_Empfaenger', 'BW_Gesamt',
                                                              'BW_Uebertragung', 'BW_Brutto_Inhaber', 'BW_Brutto_Empfaenger')}
                erwartung.append(dict(Szenario=szenario, Produkt=produkt, Ueberleben_Horizont=modell.s[-1]) | ew)
                k = 'Plan' if produkt == 'Auszahlplan' else 'Rente'
                eintrag[f'{k}_BW_Inhaber'] = ew['BW_Inhaber']
                eintrag[f'{k}_BW_Gesamt'] = ew['BW_Gesamt']
            # Neue Spalten am Ende, damit die bestehende Spaltenfolge für Power BI gleich bleibt.
            eintrag['Veranlagung'] = (f"Zusammen ({p['paar']})" if paarprofil else
                                      'Einzel, Splitting im Todesjahr' if p['veranlagung_todesjahr'] == 'splitting' else 'Einzel')
            eintrag['Altersentlastung'] = 'ja' if p.get('altersentlastung', False) else 'nein'
            eintrag['Gesamtrente'] = p.get('gesamtrente', 1.0)
            zusammen.append(eintrag)
    for name, tab in (('szenarien', zusammen), ('jahresvergleich', jahre), ('todesalter', todesalter),
                      ('erwartungswerte', erwartung), ('pfade', alle_pfade)):
        schreiben(ausgabe / f'{name}.csv', tab)
    return len(zusammen)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--eingabe', type=Path, default=ROOT / 'Daten/Steuerannahmen.json')
    parser.add_argument('--ausgabe', type=Path, default=ROOT / 'Ergebnisse')
    args = parser.parse_args()
    print(f'{export(json.loads(args.eingabe.read_text(encoding="utf-8-sig")), args.ausgabe)} Szenarien exportiert.')
