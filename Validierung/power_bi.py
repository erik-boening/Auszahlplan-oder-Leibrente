"""Erzeugt portable TMDL-Importe, die Netto-Seite und die Seite 4 Barwerte (PBIR) aus den Python-Exporten.

Aufruf im Projektordner:
    python Validierung/power_bi.py                 Tabellen im Modell und Seite 4 Barwerte aktualisieren
    python Validierung/power_bi.py --netto-seite   zusätzlich die Seite Nettovergleich neu erzeugen

Von Power BI gespeicherte Tabellen behalten ihre lineageTags: Ersetzt werden nur die eingebetteten Daten,
fehlende Spalten und Measures kommen hinzu. Dateien entstehen im Format von Power BI (CRLF).
"""
import argparse
import base64
import csv
import json
import re
import uuid
import zlib
from itertools import count
from math import fsum
from pathlib import Path
from textwrap import wrap

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'Leibrente.SemanticModel/definition'
PAGES = ROOT / 'Leibrente.Report/definition/pages'
DATA = ROOT / 'Ergebnisse'
PAGE = 'ea0c1a0fb117ea001117'
REFERENCE = '01 Referenz'
TABLES = {
    'NettoSzenario': ('szenarien', {
        'Szenario': 's', 'Break_even': 's', 'Horizont': 'i', 'Startmonat': 'i', 'Diskont': 'p',
        'Bewertungsprofil': 's', 'Sterbetafel': 's', 'Inhaberprofil': 's', 'Empfaengerprofil': 's',
        'Ansparprofil': 's', 'Garantie': 'i', 'Zuordnung': 's', 'Planrendite': 'p', 'Rentenverzinsung': 'p',
        'Renditepfad': 's', 'Planfall': 's', 'Rentenfall': 's', 'Plan_Netto_Start': 'e', 'Rente_Netto_Start': 'e',
        'Plan_BW_Inhaber': 'e', 'Rente_BW_Inhaber': 'e', 'Plan_BW_Gesamt': 'e', 'Rente_BW_Gesamt': 'e'}),
    'NettoJahr': ('jahresvergleich', {
        'Szenario': 's', 'Jahr': 'i', 'Alter': 'i', 'Plan_Brutto': 'e', 'Plan_Mehrsteuer': 'e', 'Plan_Netto': 'e',
        'Plan_Kumuliert': 'e', 'Plan_Schlussauszahlung': 'e', 'Rente_Brutto': 'e', 'Rente_Mehrsteuer': 'e',
        'Rente_Netto': 'e', 'Rente_Kumuliert': 'e', 'Differenz': 'e'}),
    'NettoTod': ('todesalter', {
        'Szenario': 's', 'Produkt': 's', 'Todesalter': 'i', 'Empfaenger': 's', 'Status': 's', 'Brutto_Tod': 'e',
        'Beitragsbasis': 'e', 'Zulagen': 'e', 'Steuervorteil': 'e', 'Steuerbasis': 'e', 'Mehrsteuer': 'e',
        'Netto_Barzahlungen': 'e', 'BW_Inhaber': 'e', 'BW_Empfaenger': 'e', 'BW_Gesamt': 'e', 'Uebertragung': 'e',
        'BW_Uebertragung': 'e'}),
    'Lebenserwartung': ('lebenserwartung', {
        'Trend': 'p', 'Lebenserwartung': 'j', 'Rente_BW': 'g', 'Rente_BW_Angebot': 'g', 'Plan_BW_Lebzeiten': 'g',
        'Plan_BW_Gesamt': 'g'}),
    'LebenserwartungTafel': ('lebenserwartung_tafeln', {
        'Nr': 'i', 'Tafel': 's', 'Lebenserwartung': 'j', 'Rente_BW': 'g', 'Rente_BW_Angebot': 'g',
        'Plan_BW_Lebzeiten': 'g', 'Plan_BW_Gesamt': 'g', 'Differenz': 'g', 'Differenz_Angebot': 'g'}),
}
TABLES |= {
    'FolieReferenz': ('folie_referenz', {'Jahr': 'i', 'Alter': 'i', 'Plan_Netto': 'g', 'Rente_Netto': 'g',
                                         'Plan_Kumuliert': 'g', 'Rente_Kumuliert': 'g'}),
    'FolieVarianten': ('folie_varianten', {'Nr': 'i', 'Variante': 's', 'Szenario': 's', 'Vorsprung_Lebzeiten': 'g',
                                           'Vorsprung_Erben': 'g', 'Vorsprung_Gesamt': 'g'}),
    'FolieHebel': ('folie_hebel', {'Nr': 'i', 'Gruppe': 's', 'Variante': 's', 'Szenario': 's', 'Vorsprung': 'g'}),
    'FolieVergleich': ('folie_vergleich', {'Nr': 'i', 'Tafel': 's', 'Steuer': 's', 'Vorsprung': 'g'}),
}
# Neue Spalten am Ende, damit bestehende Spalten ihre Reihenfolge behalten.
TABLES['NettoSzenario'][1]['Gesamtrente'] = 'p'
FORMATS = {'i': '0', 'e': '#,0.00" €"', 'p': '0.0%', 'j': '0.00', 'g': '#,0" €"'}
TYPES = {'s': ('string', 'type text', str), 'i': ('int64', 'Int64.Type', int),
         'e': ('double', 'type number', float), 'p': ('double', 'type number', float),
         'j': ('double', 'type number', float), 'g': ('double', 'type number', float)}
MEASURES = {
    'NettoSzenario': [('Netto-Break-even', 'SELECTEDVALUE ( NettoSzenario[Break_even] )', 's'),
                      ('Plan BW zu Lebzeiten', 'SELECTEDVALUE ( NettoSzenario[Plan_BW_Inhaber] )', 'e'),
                      ('Rente BW zu Lebzeiten', 'SELECTEDVALUE ( NettoSzenario[Rente_BW_Inhaber] )', 'e'),
                      ('Plan BW gesamt', 'SELECTEDVALUE ( NettoSzenario[Plan_BW_Gesamt] )', 'e'),
                      ('Rente BW gesamt', 'SELECTEDVALUE ( NettoSzenario[Rente_BW_Gesamt] )', 'e')],
    'NettoJahr': [(name, f'SELECTEDVALUE ( NettoJahr[{feld}] )', 'e') for name, feld in
                  (('Plan netto', 'Plan_Netto'), ('Rente netto', 'Rente_Netto'),
                   ('Plan kumuliert', 'Plan_Kumuliert'), ('Rente kumuliert', 'Rente_Kumuliert'))],
    'NettoTod': [(name, f'CALCULATE ( SELECTEDVALUE ( NettoTod[{feld}] ), NettoTod[Produkt] = "{produkt}" )', 'e')
                 for name, feld, produkt in (('Plan Todesfall-BW', 'BW_Empfaenger', 'Auszahlplan'),
                                             ('Rente Todesfall-BW', 'BW_Empfaenger', 'Leibrente'),
                                             ('Vertragsbestand am Todestag', 'Uebertragung', 'Auszahlplan'))],
    'Lebenserwartung': [('LE Leibrente', 'SUM ( Lebenserwartung[Rente_BW] )', 'g'),
                        ('LE Leibrente Angebot', 'SUM ( Lebenserwartung[Rente_BW_Angebot] )', 'g'),
                        ('LE Plan zu Lebzeiten', 'SUM ( Lebenserwartung[Plan_BW_Lebzeiten] )', 'g'),
                        ('LE Plan gesamt', 'SUM ( Lebenserwartung[Plan_BW_Gesamt] )', 'g')],
}
def _hebel(gruppe, vorzeichen):
    return (f'VAR _v = CALCULATE ( SUM ( FolieHebel[Vorsprung] ), FolieHebel[Gruppe] = "{gruppe}" ) '
            f'RETURN IF ( _v {vorzeichen} 0, _v )')


MEASURES |= {
    'FolieReferenz': [('Folie Plan kumuliert', 'SUM ( FolieReferenz[Plan_Kumuliert] )', 'g'),
                      ('Folie Rente kumuliert', 'SUM ( FolieReferenz[Rente_Kumuliert] )', 'g'),
                      ('Folie Plan netto erstes Jahr', 'CALCULATE ( SUM ( FolieReferenz[Plan_Netto] ), FolieReferenz[Alter] = 65 )', 'g'),
                      ('Folie Rente netto erstes Jahr', 'CALCULATE ( SUM ( FolieReferenz[Rente_Netto] ), FolieReferenz[Alter] = 65 )', 'g')],
    'FolieVarianten': [('Folie Vorsprung zu Lebzeiten', 'SUM ( FolieVarianten[Vorsprung_Lebzeiten] )', 'g'),
                       ('Folie Vorsprung bei Erben', 'SUM ( FolieVarianten[Vorsprung_Erben] )', 'g'),
                       ('Folie Vorsprung Single', 'CALCULATE ( SUM ( FolieVarianten[Vorsprung_Lebzeiten] ), FolieVarianten[Nr] = 1 )', 'g'),
                       ('Folie Vorsprung Ehepaar ohne Partnereinkommen',
                        'CALCULATE ( SUM ( FolieVarianten[Vorsprung_Lebzeiten] ), FolieVarianten[Nr] = 6 )', 'g'),
                       ('Folie Vorsprung Single mit Erben', 'CALCULATE ( SUM ( FolieVarianten[Vorsprung_Gesamt] ), FolieVarianten[Nr] = 1 )', 'g')],
    'FolieHebel': [('Folie Rendite Plan vorn', _hebel('Rendite', '>'), 'g'),
                   ('Folie Rendite Rente vorn', _hebel('Rendite', '<'), 'g'),
                   ('Folie Leibrente Plan vorn', _hebel('Leibrente', '>'), 'g'),
                   ('Folie Leibrente Rente vorn', _hebel('Leibrente', '<'), 'g')],
    'FolieVergleich': [(f'Folie {tafel} {steuer}', f'CALCULATE ( SUM ( FolieVergleich[Vorsprung] ), FolieVergleich[Nr] = {nr} )', 'g')
                       for nr, (tafel, steuer) in enumerate((('Periodentafel', 'vor Steuern'), ('Periodentafel', 'nach Steuern'),
                                                             ('Kohortentafel', 'vor Steuern'), ('Kohortentafel', 'nach Steuern')), start=1)],
}
SORTIERUNG = {('LebenserwartungTafel', 'Tafel'): 'Nr', ('FolieVarianten', 'Variante'): 'Nr', ('FolieHebel', 'Variante'): 'Nr'}
BESCHREIBUNG = {
    'Lebenserwartung': 'Erwartete Barwerte vor Steuern je fernerer Lebenserwartung mit 65 (Frau, Grundfall). Quelle: Validierung/export_lebenserwartung.py.',
    'LebenserwartungTafel': 'Erwartete Barwerte vor Steuern je Sterbetafel und Gleichstandspunkte (Frau, Grundfall). Quelle: Validierung/export_lebenserwartung.py.',
    'FolieReferenz': 'Folie 8: Nettozahlungen im Referenzfall je Alter, aus jahresvergleich.csv. Quelle: Validierung/export_folien.py.',
    'FolieVarianten': 'Folie 10: Vorsprung des Auszahlplans nach Steuern je Variante, aus szenarien.csv. Quelle: Validierung/export_folien.py.',
    'FolieHebel': 'Folie 11: Vorsprung des Auszahlplans nach Steuern bei Rendite- und Rentenvarianten. Quelle: Validierung/export_folien.py.',
    'FolieVergleich': 'Folie 9: Vorsprung vor und nach Steuern mit Periodentafel (erster Beitrag) und Kohortentafel. Quelle: Validierung/export_folien.py.',
}


def schreiben(pfad, inhalt):
    """Schreibt im Format von Power BI Desktop: CRLF, JSON mit zwei Leerzeichen ohne Zeilenumbruch am Ende."""
    pfad.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(inhalt, dict):
        inhalt = json.dumps(inhalt, ensure_ascii=False, indent=2)
    pfad.write_bytes(inhalt.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8'))


def lesen(pfad):
    return pfad.read_bytes().decode('utf-8-sig').replace('\r\n', '\n')


def tag(*teile):
    """Stabiler lineageTag für neu erzeugte Objekte, damit wiederholte Läufe nichts verändern."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'leibrente/' + '/'.join(teile)))


def csv_zeilen(name, schema):
    with (DATA / f'{name}.csv').open(encoding='utf-8-sig', newline='') as f:
        return [[TYPES[typ][2](zeile[k]) if zeile[k] != '' else None for k, typ in schema.items()]
                for zeile in csv.DictReader(f)]


def m_binary(daten):
    packer = zlib.compressobj(9, zlib.DEFLATED, -15)
    gepackt = base64.b64encode(packer.compress(daten) + packer.flush()).decode('ascii')
    chunks = ',\n\t\t\t\t    '.join(f'"{s}"' for s in wrap(gepackt, 3000))
    return ('Binary.Decompress(Binary.FromText(Text.Combine({\n\t\t\t\t    ' + chunks
            + '\n\t\t\t\t}), BinaryEncoding.Base64), Compression.Deflate)')


def measure(tabelle, name, formel, typ='e'):
    formatstring = f'\n\t\tformatString: {FORMATS[typ]}' if typ in FORMATS else ''
    return f'\tmeasure \'{name}\' = {formel}{formatstring}\n\t\tlineageTag: {tag(tabelle, "measure", name)}\n\n'


def spalte(tabelle, feld, typ):
    tmdl = f'\tcolumn {feld}\n\t\tdataType: {TYPES[typ][0]}\n'
    if typ in FORMATS:
        tmdl += f'\t\tformatString: {FORMATS[typ]}\n'
    tmdl += f'\t\tlineageTag: {tag(tabelle, feld)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {feld}\n'
    if (tabelle, feld) in SORTIERUNG:
        tmdl += f'\t\tsortByColumn: {SORTIERUNG[tabelle, feld]}\n'
    return tmdl + '\n'


def partition(tabelle, datei, schema):
    roh = json.dumps(csv_zeilen(datei, schema), ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    spalten = ', '.join(f'"{feld}"' for feld in schema)
    typkonvert = ', '.join(f'{{"{feld}", {TYPES[typ][1]}}}' for feld, typ in schema.items())
    return (f'\tpartition {tabelle} = m\n\t\tmode: import\n\t\tsource =\n'
            f'\t\t\t\tlet\n\t\t\t\t    Daten = Json.Document({m_binary(roh)}),\n'
            f'\t\t\t\t    Tabelle = Table.FromRows(Daten, {{{spalten}}}),\n'
            f'\t\t\t\t    Typen = Table.TransformColumnTypes(Tabelle, {{{typkonvert}}}, "en-US")\n'
            f'\t\t\t\tin\n\t\t\t\t    Typen\n\n')


def tabelle_tmdl(tabelle, datei, schema):
    """Neue Tabelle erzeugen oder eine von Power BI gespeicherte Tabelle behutsam aktualisieren."""
    pfad = MODEL / 'tables' / f'{tabelle}.tmdl'
    neu_partition = partition(tabelle, datei, schema)
    if pfad.exists() and 'lineageTag' in lesen(pfad):
        tmdl = lesen(pfad)
        start = tmdl.index(f'\tpartition {tabelle} = m\n')
        ende = tmdl.index('\tannotation PBI_ResultType', start)
        tmdl = tmdl[:start] + neu_partition + tmdl[ende:]
        for feld, typ in schema.items():
            if f'\tcolumn {feld}\n' not in tmdl:
                start = tmdl.index(f'\tpartition {tabelle} = m\n')
                tmdl = tmdl[:start] + spalte(tabelle, feld, typ) + tmdl[start:]
        for name, formel, typ in MEASURES.get(tabelle, []):
            if not re.search(rf"\tmeasure '?{re.escape(name)}'? =", tmdl):
                start = tmdl.index('\tcolumn ')
                tmdl = tmdl[:start] + measure(tabelle, name, formel, typ) + tmdl[start:]
        return tmdl
    kopf = f'/// {BESCHREIBUNG[tabelle]}\n' if tabelle in BESCHREIBUNG else ''
    tmdl = f'{kopf}table {tabelle}\n\tlineageTag: {tag(tabelle)}\n\n'
    tmdl += ''.join(measure(tabelle, *m) for m in MEASURES.get(tabelle, []))
    tmdl += ''.join(spalte(tabelle, feld, typ) for feld, typ in schema.items())
    return tmdl + neu_partition + '\tannotation PBI_ResultType = Table\n\n'


def semantisches_modell():
    for tabelle, (datei, schema) in TABLES.items():
        schreiben(MODEL / 'tables' / f'{tabelle}.tmdl', tabelle_tmdl(tabelle, datei, schema))
    pfad = MODEL / 'model.tmdl'
    modell = lesen(pfad)
    for name in TABLES:
        if f'ref table {name}\n' not in modell:
            modell = re.sub(r'\n\nref cultureInfo de-DE', f'\nref table {name}\n\nref cultureInfo de-DE', modell, count=1)
        if f'"{name}"' not in modell:
            modell = re.sub(r'(annotation PBI_QueryOrder = \[.*?)\]', lambda m: m.group(1) + f',"{name}"]', modell, count=1)
    schreiben(pfad, modell)
    pfad = MODEL / 'relationships.tmdl'
    beziehungen = lesen(pfad) if pfad.exists() else ''
    for nr, (von, nach) in (('9ba70fac-3a4e-4e8d-a410-0e47d1ecdfa1', ('NettoJahr.Szenario', 'NettoSzenario.Szenario')),
                            ('68658167-5ce5-47bc-94bc-698eb37179e8', ('NettoTod.Szenario', 'NettoSzenario.Szenario'))):
        if nr not in beziehungen:
            beziehungen += f'relationship {nr}\n\tfromColumn: {von}\n\ttoColumn: {nach}\n\n'
    schreiben(pfad, beziehungen)
    pfad = MODEL / 'expressions.tmdl'
    basis = lesen(pfad)
    if 'expression DestatisBeigefuegt' not in basis:
        basis = re.sub(r'expression (?:\'Quelldatei\'|Quelldatei) = ".+?" meta',
                       'expression Quelldatei = "" meta', basis, count=1)
        basis = basis.replace('Csv.Document(File.Contents(Quelldatei),',
                              'Csv.Document(if Quelldatei = "" then DestatisBeigefuegt else File.Contents(Quelldatei),')
        quelle = m_binary((ROOT / 'Daten/12621-0001_de_flat.csv').read_bytes())
        basis += f'\nexpression DestatisBeigefuegt =\n\t\t{quelle}\n\n\tannotation PBI_ResultType = Binary\n'
    schreiben(pfad, basis)


def literal(wert):
    return {'expr': {'Literal': {'Value': wert}}}


def group(**props):
    return [{'properties': props}]


def projection(entity, prop, label=None, measure=False):
    item = {'field': {'Measure' if measure else 'Column': {'Expression': {'SourceRef': {'Entity': entity}}, 'Property': prop}},
            'queryRef': f'{entity}.{prop}', 'nativeQueryRef': prop}
    if label:
        item['displayName'] = label
    return item


REFERENZFALL = (
    'Der Referenzfall betrachtet eine Person, die 2027 mit 65 Jahren bereits 100.000 € '
    'in einem Riester-Altvertrag angespart hat.',
    'Das Modell unterstellt die Übertragung dieses Guthabens in einen zertifizierten Neuvertrag '
    'und vergleicht die anschließenden Auszahlungen.',
)


def report():
    base = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
    page = {'$schema': base + 'page/2.1.0/schema.json', 'name': PAGE, 'displayName': 'Nettovergleich',
            'displayOption': 'FitToWidth', 'width': 1440, 'height': 1194,
            'objects': {'background': group(color={'solid': {'color': literal("'#EDF3F5'")}}, transparency=literal('0D'))}}
    schreiben(PAGES / PAGE / 'page.json', page)
    index = count(1)
    erzeugte_visuals = set()

    def visual(typ, rect, title=None, query=None, objects=None, extra=None):
        nr = next(index)
        name = f'{nr:020x}'
        erzeugte_visuals.add(name)
        x, y, w, h = rect
        content = {'visualType': typ, 'drillFilterOtherVisuals': False}
        if title:
            content['visualContainerObjects'] = {'title': group(show=literal('true'), text=literal(f"'{title}'"))}
        if query:
            content['query'] = {'queryState': {role: {'projections': props} for role, props in query.items()}}
        if objects:
            content['objects'] = objects
        if extra:
            content.update(extra)
        schreiben(PAGES / PAGE / 'visuals' / name / 'visual.json',
                  {'$schema': base + 'visualContainer/2.4.0/schema.json', 'name': name,
                   'position': dict(x=x, y=y, z=nr * 1000, height=h, width=w, tabOrder=nr * 1000), 'visual': content})

    def textbox(rect, lines):
        paragraphs = [{'textRuns': [{'value': value, 'textStyle': {'fontSize': f'{size}pt', 'color': '#12263A',
                                                                   'fontWeight': weight}}],
                       'horizontalTextAlignment': 'left'} for value, size, weight in lines]
        visual('textbox', rect, objects={'general': group(paragraphs=paragraphs)})

    def slicer(entity, feld, wert, rect, title, text=True):
        exp = {'Column': {'Expression': {'SourceRef': {'Source': 's'}}, 'Property': feld}}
        filtr = {'Version': 2, 'From': [{'Name': 's', 'Entity': entity, 'Type': 0}],
                 'Where': [{'Condition': {'In': {'Expressions': [exp], 'Values': [[{'Literal': {
                     'Value': f"'{wert}'" if text else f'{wert}L'}}]]}}}]}
        visual('slicer', rect, query={'Values': [projection(entity, feld) | {'active': True}]},
               objects={'data': group(mode=literal("'Dropdown'")), 'selection': group(strictSingleSelect=literal('true')),
                        'header': group(show=literal('true'), text=literal(f"'{title}'")),
                        'general': group(filter={'filter': filtr})}, extra={'drillFilterOtherVisuals': True})

    def line(entity, x, measures, rect, title):
        visual('lineChart', rect, title, query={'Category': [projection(entity, x) | {'active': True}],
                                                'Y': [projection(entity, n, label, True) for n, label in measures]})

    def table(entity, fields, rect, title):
        visual('tableEx', rect, title, query={'Values': [projection(entity, p, label) for p, label in fields]},
               objects={'total': group(totals=literal('false'))})

    textbox((20, 12, 1398, 136), [
        ('Auszahlplan oder Leibrente nach Steuern', 30, 'bold'),
        (REFERENZFALL[0], 14, 'bold'),
        (REFERENZFALL[1], 14, 'normal'),
        ('Modellwerte für vollständig gefördertes Kapital · Euro nominal · Stichtag der Barwerte ist der Auszahlbeginn', 12, 'normal'),
    ])
    slicer('NettoSzenario', 'Szenario', REFERENCE, (20, 161, 390, 68), 'Szenario')
    table('NettoSzenario', [('Break_even', 'Dauerhafter Netto-Break-even'), ('Plan_BW_Inhaber', 'Plan · BW Inhaber'),
                            ('Rente_BW_Inhaber', 'Rente · BW Inhaber'), ('Plan_BW_Gesamt', 'Plan · BW gesamt'),
                            ('Rente_BW_Gesamt', 'Rente · BW gesamt')],
          (424, 156, 992, 92), None)
    line('NettoJahr', 'Jahr', [('Plan netto', 'Auszahlplan'), ('Rente netto', 'Leibrente')],
         (20, 254, 691, 298), 'Nettozahlungen je Kalenderjahr (€)')
    line('NettoJahr', 'Jahr', [('Plan kumuliert', 'Auszahlplan'), ('Rente kumuliert', 'Leibrente')],
         (725, 254, 691, 298), 'Kumuliert bis Jahresende (€)')
    table('NettoJahr', [('Jahr', 'Jahr'), ('Plan_Brutto', 'Plan brutto'), ('Plan_Mehrsteuer', 'Plan ESt'),
                        ('Plan_Schlussauszahlung', 'Davon Schluss (brutto)'), ('Plan_Netto', 'Plan netto'),
                        ('Rente_Brutto', 'Rente brutto'), ('Rente_Mehrsteuer', 'Rente ESt'), ('Rente_Netto', 'Rente netto'),
                        ('Differenz', 'Kum. Rente minus Plan')], (20, 566, 1396, 166), 'Jahresrechnung und kumulierte Differenz (€)')
    line('NettoTod', 'Todesalter', [('Plan Todesfall-BW', 'Auszahlplan'), ('Rente Todesfall-BW', 'Leibrente')],
         (20, 746, 690, 242), 'Netto-Barwert für Empfänger je Todesalter · zum Auszahlbeginn (€)')
    line('NettoTod', 'Todesalter', [('Vertragsbestand am Todestag', 'Bestand im Zielvertrag')],
         (724, 746, 692, 242), 'Ehepartnerübertragung je Todesalter · Betrag am Todestag (€)')
    table('NettoTod', [('Todesalter', 'Tod mit'), ('Produkt', 'Produkt'), ('Empfaenger', 'Empfänger'),
                       ('Brutto_Tod', 'Brutto'), ('Beitragsbasis', 'Eigenbeiträge'), ('Zulagen', 'Zulagenabzug'),
                       ('Steuervorteil', 'Fördervorteil'), ('Steuerbasis', 'Steuerbasis'), ('Mehrsteuer', 'Mehr-ESt'),
                       ('Netto_Barzahlungen', 'Netto bar (Summe)'), ('BW_Empfaenger', 'Netto-BW Beginn'),
                       ('Uebertragung', 'Übertragung am Todestag'), ('Status', 'Status')],
          (20, 1002, 1396, 144), 'Todesfall im ersten Monat des gezeigten Alters · Abzüge und Werte (€)')
    textbox((20, 1154, 1396, 31), [('Die Auswahl steuert vorberechnete Szenarien. Werte mit offenem Vertrags- oder Übertragungsfall bleiben leer.', 11, 'normal')])
    for datei in (PAGES / PAGE / 'visuals').glob('*/visual.json'):
        if datei.parent.name not in erzeugte_visuals and re.fullmatch(r'[0-9a-f]{20}', datei.parent.name):
            datei.unlink()
            if not any(datei.parent.iterdir()):
                datei.parent.rmdir()
    metadata = json.loads((PAGES / 'pages.json').read_text(encoding='utf-8-sig'))
    if PAGE not in metadata['pageOrder']:
        metadata['pageOrder'].insert(0, PAGE)
    metadata['activePageName'] = PAGE
    schreiben(PAGES / 'pages.json', metadata)


BARWERTE = '0903a62df0f4b3cf9a44'
SCHEMA_VISUAL = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json'
ALTES_BALKENDIAGRAMM = '66df40bced860fe1c0f3'
LINIE, TAFEL = '4e0a1b2c3d4e5f600001', '4e0a1b2c3d4e5f600002'
FARBEN = {'LE Leibrente': ('#197278', 'solid', 5), 'LE Leibrente Angebot': ('#6FA9AE', 'dashed', 5),
          'LE Plan zu Lebzeiten': ('#D95A23', 'solid', 5), 'LE Plan gesamt': ('#12263A', 'dotted', 3)}


def zahl_de(wert, stellen=0):
    text = f'{wert:,.{stellen}f}'
    return text.replace(',', ' ').replace('.', ',').replace(' ', '.')


def farbe(wert):
    return {'solid': {'color': literal(f"'{wert}'")}}


def titel(text, groesse=16):
    return {'title': group(show=literal('true'), text=literal(f"'{text}'"), titleWrap=literal('true'),
                           fontSize=literal(f'{groesse}D'), fontColor=farbe('#43566A'), alignment=literal("'left'")),
            'general': group(altText=literal(f"'{text}'"))}


def ohne_rahmen():
    return {k: group(show=literal('false')) for k in ('background', 'border', 'dropShadow', 'visualHeader')}


def barwertseite():
    """Seite 4: Ergebnis als Funktion der Lebenserwartung statt als festes Urteil (v13)."""
    seite = PAGES / BARWERTE / 'visuals'
    tafeln = {z[1]: z for z in csv_zeilen('lebenserwartung_tafeln', TABLES['LebenserwartungTafel'][1])}
    e = {name.split(' (')[0]: z[2] for name, z in tafeln.items()}
    v2 = tafeln['Kohorte V2 (Standard)']
    gleich = [z[2] for name, z in tafeln.items() if name.startswith('Gleichstand')]

    # Überschrift und Kartentitel
    pfad = seite / '02b10fee27966eb1dc63' / 'visual.json'
    v = json.loads(lesen(pfad))
    absaetze = v['visual']['objects']['general'][0]['properties']['paragraphs']
    for absatz, text in zip(absaetze, ('Ob sich die Leibrente lohnt, hängt an der Lebenserwartung',
                                       'Erwartete Barwerte je nach Lebenserwartung',
                                       'Erwarteter Barwert der Leibrente zu Lebzeiten in % des Startkapitals')):
        absatz['textRuns'][0]['value'] = text
    schreiben(pfad, v)
    for name, text, alt in (('aa0fdbeff61c83399a1a', 'Frauen (Kohorte V2)', 'für Frauen (Destatis-Kohortentafel, Variante 2)'),
                            ('6fc54b99bec3cdb665d2', 'Männer (Kohorte V2)', 'für Männer (Destatis-Kohortentafel, Variante 2)'),
                            ('7cd9d78b78272c78a172', 'Rentenversicherte (DAV)', 'für Rentenversicherte (DAV 2004 R 2. Ordnung)')):
        pfad = seite / name / 'visual.json'
        v = json.loads(lesen(pfad))
        objekte = v['visual']['visualContainerObjects']
        objekte['title'][0]['properties']['text'] = literal(f"'{text}'")
        objekte['general'][0]['properties']['altText'] = literal(
            f"'Erwarteter Barwert der Leibrente zu Lebzeiten in % des Startkapitals {alt}'")
        schreiben(pfad, v)

    # Altes Balkendiagramm durch Linie und Tafelübersicht ersetzen
    alt = seite / ALTES_BALKENDIAGRAMM / 'visual.json'
    linie = seite / LINIE / 'visual.json'
    z = json.loads(lesen(alt if alt.exists() else linie))['position']['z'] if alt.exists() or linie.exists() else 26000
    if alt.exists():
        alt.unlink()
        alt.parent.rmdir()
    linien_titel = (f'Frau, Beginn 2027 mit 65, je 100.000 €, vor Steuern, Diskontzins 2,5 %. Waagerecht: fernere '
                    f'Lebenserwartung mit 65 in Jahren. Die Leibrente holt den Auszahlplan zu Lebzeiten erst bei '
                    f'{zahl_de(gleich[0], 1)} Jahren ein, mit 110 % Gesamtrente laut Angebot bei {zahl_de(gleich[1], 1)} Jahren.')
    y = [projection('Lebenserwartung', name, label, True) for name, label in
         (('LE Leibrente', 'Leibrente'), ('LE Leibrente Angebot', 'Leibrente, Gesamtrente 110 %'),
          ('LE Plan zu Lebzeiten', 'Auszahlplan zu Lebzeiten'), ('LE Plan gesamt', 'Auszahlplan mit Nachlass'))]
    objekte = {
        'categoryAxis': group(axisType=literal("'Scalar'"), start=literal('21D'), end=literal('30D'), fontSize=literal('16D'),
                              labelColor=farbe('#43566A'), showAxisTitle=literal('false')),
        'valueAxis': group(start=literal('70000D'), end=literal('110000D'), labelDisplayUnits=literal('1D'),
                           gridlineColor=farbe('#E3E8EC'), fontSize=literal('16D'), labelColor=farbe('#43566A'),
                           showAxisTitle=literal('false')),
        'legend': group(show=literal('true'), position=literal("'Top'"), fontSize=literal('16D'), labelColor=farbe('#12263A'),
                        legendMarkerRendering=literal("'lineOnly'"), showTitle=literal('false')),
        'dataPoint': [{'properties': {'fill': farbe(f)}, 'selector': {'metadata': f'Lebenserwartung.{n}'}}
                      for n, (f, _, _) in FARBEN.items()],
        'lineStyles': [{'properties': {'strokeColor': farbe(f), 'lineStyle': literal(f"'{s}'"), 'strokeWidth': literal(f'{w}D')},
                        'selector': {'metadata': f'Lebenserwartung.{n}'}} for n, (f, s, w) in FARBEN.items()],
    }
    schreiben(seite / LINIE / 'visual.json', {
        '$schema': SCHEMA_VISUAL, 'name': LINIE,
        'position': dict(x=72, y=454, z=z, height=404, width=936, tabOrder=z),
        'visual': {'visualType': 'lineChart',
                   'query': {'queryState': {'Category': {'projections': [projection('Lebenserwartung', 'Lebenserwartung') | {'active': True}]},
                                            'Y': {'projections': y}}},
                   'objects': objekte, 'visualContainerObjects': ohne_rahmen() | titel(linien_titel),
                   'drillFilterOtherVisuals': True}})
    tafel_titel = (f'Standard ist die Destatis-Kohortentafel, Variante 2: {zahl_de(e["Kohorte V2"], 1)} Jahre. '
                   f'Bis v12: Periodentafel mit {zahl_de(e["Periodentafel 2023/2025"], 1)} Jahren. Differenz = Leibrente '
                   f'minus Auszahlplan zu Lebzeiten, in Euro. Der Auszahlplan hinterlässt zusätzlich ein Depot.')
    spalten = [('Tafel', 'Sterbetafel'), ('Lebenserwartung', 'Jahre ab 65'), ('Rente_BW', 'Leibrente'),
               ('Rente_BW_Angebot', 'Leibrente 110 %'), ('Plan_BW_Lebzeiten', 'Auszahlplan'), ('Differenz', 'Differenz'),
               ('Differenz_Angebot', 'Differenz 110 %')]
    schreiben(seite / TAFEL / 'visual.json', {
        '$schema': SCHEMA_VISUAL, 'name': TAFEL,
        'position': dict(x=72, y=868, z=z + 500, height=250, width=936, tabOrder=z + 500),
        'visual': {'visualType': 'tableEx',
                   'query': {'queryState': {'Values': {'projections': [projection('LebenserwartungTafel', f, label) for f, label in spalten]}},
                             'sortDefinition': {'sort': [{'field': {'Column': {'Expression': {'SourceRef': {'Entity': 'LebenserwartungTafel'}},
                                                                               'Property': 'Tafel'}}, 'direction': 'Ascending'}]}},
                   'objects': {'total': group(totals=literal('false')),
                               'columnHeaders': group(fontSize=literal('12D'), fontColor=farbe('#12263A'), bold=literal('true')),
                               'values': group(fontSize=literal('12D'), fontColor=farbe('#12263A'))},
                   'visualContainerObjects': ohne_rahmen() | titel(tafel_titel, 14),
                   'drillFilterOtherVisuals': True}})
    return dict(v2=v2, gleichstand=gleich, lebenserwartung=e)


SCHEMA_SEITE = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json'
GRUNDLAGEN = '64f715471b056b2ccf8f'
FOLIEN = {'5f0a1c2d3e4f60000801': '8 Nach Steuern', '5f0a1c2d3e4f60000851': '9 Vergleich mit dem ersten Beitrag',
          '5f0a1c2d3e4f60000901': '10 Varianten nach Steuern', '5f0a1c2d3e4f60001001': '11 Wann die Rente vorn liegt'}
FUSSNOTE_VERGLEICH = ('Vorsprung: heutiger Wert der erwarteten Auszahlungen zu Lebzeiten, Auszahlplan minus Leibrente, Diskontzins 2,5 %. '
                      'Frau, Beginn 2027 mit 65, 100.000 € aus einem Riester-Altvertrag. Nach Steuern: 40.000 € übriges zu versteuerndes Einkommen, '
                      'Einkommensteuer nach § 32a EStG (Stand 2026) mit Altersentlastungsbetrag, ohne Soli, Kirchensteuer und Sozialabgaben.')
FUSSNOTE = ('Frau, Beginn 2027 mit 65, 100.000 € aus einem Riester-Altvertrag, 40.000 € übriges zu versteuerndes Einkommen. '
            'Einkommensteuer nach § 32a EStG (Stand 2026) mit Altersentlastungsbetrag, ohne Soli, Kirchensteuer und '
            'Sozialabgaben. Netto-Barwert: heutiger Wert der erwarteten Nettozahlungen zu Lebzeiten, '
            'Diskontzins 2,5 %, Destatis-Kohortentafel V2.')
ORANGE, TEAL, NAVY, GRAU, DUNKEL = '#D95A23', '#197278', '#12263A', '#43566A', '#0F4C5C'


def rahmen(hintergrund=None):
    """Container wie auf den bestehenden LinkedIn-Seiten: ohne Kopfzeile, optional weiße oder farbige Fläche."""
    objekte = ohne_rahmen() | {'title': group(show=literal('false'))}
    if hintergrund:
        objekte['background'] = group(show=literal('true'), color=farbe(hintergrund), transparency=literal('0D'))
        objekte['border'] = group(show=literal('true'), color=farbe(hintergrund), radius=literal('24D'))
    return objekte


def textfeld(name, pos, absaetze, hintergrund=None):
    """absaetze: Liste von (Text, Schriftgröße, Farbe, fett, Ausrichtung)."""
    runs = [{'textRuns': [{'value': text, 'textStyle': {'fontSize': f'{groesse}pt', 'color': f, **({'fontWeight': 'bold'} if fett else {})}}],
             'horizontalTextAlignment': ausrichtung} for text, groesse, f, fett, ausrichtung in absaetze]
    return name, {'visualType': 'textbox', 'objects': {'general': [{'properties': {'paragraphs': runs}}]},
                  'visualContainerObjects': rahmen(hintergrund), 'drillFilterOtherVisuals': True}, pos


def flaeche(name, pos, hintergrund='#FFFFFF'):
    return textfeld(name, pos, [(' ', 8, NAVY, False, 'left')], hintergrund)


def karte(name, pos, tabelle, measure, titeltext):
    objekte = {'categoryLabels': group(show=literal('false')),
               'labels': group(fontSize=literal('40D'), color=farbe(NAVY), bold=literal('true'),
                               labelDisplayUnits=literal('1D'), labelPrecision=literal('0L')),
               'wordWrap': group(show=literal('true'))}
    container = ohne_rahmen() | {
        'background': group(show=literal('true'), color=farbe('#FFFFFF'), transparency=literal('0D')),
        'border': group(show=literal('true'), color=farbe('#FFFFFF'), radius=literal('24D')),
        'title': group(show=literal('true'), text=literal(f"'{titeltext}'"), titleWrap=literal('true'), fontSize=literal('18D'),
                       fontColor=farbe(GRAU), alignment=literal("'center'")),
        'general': group(altText=literal(f"'{titeltext}'"))}
    return name, {'visualType': 'card', 'query': {'queryState': {'Values': {'projections': [projection(tabelle, measure, None, True)]}}},
                  'objects': objekte, 'visualContainerObjects': container, 'drillFilterOtherVisuals': True}, pos


def reihen_stil(tabelle, reihen):
    """reihen: Liste von (Measure, Farbe, Linienstil, Breite) für dataPoint und lineStyles."""
    return {'dataPoint': [{'properties': {'fill': farbe(f)}, 'selector': {'metadata': f'{tabelle}.{m}'}} for m, f, _, _ in reihen],
            'lineStyles': [{'properties': {'strokeColor': farbe(f), 'lineStyle': literal(f"'{s}'"), 'strokeWidth': literal(f'{w}D')},
                            'selector': {'metadata': f'{tabelle}.{m}'}} for m, f, s, w in reihen]}


def balken(name, pos, tabelle, reihen, titeltext, beschriftung_innen=True):
    """Gestapeltes Balkendiagramm wie das frühere Barwertdiagramm, Kategorie Variante, Reihenfolge über Nr."""
    y = [projection(tabelle, m, label, True) for m, label, _ in reihen]
    objekte = {
        'categoryAxis': group(maxMarginFactor=literal('45L'), fontSize=literal('15D'), labelColor=farbe(NAVY), showAxisTitle=literal('false')),
        'valueAxis': group(show=literal('false'), gridlineShow=literal('false')),
        'legend': group(show=literal('true'), position=literal("'Top'"), fontSize=literal('16D'), labelColor=farbe(NAVY), showTitle=literal('false')),
        'labels': [{'properties': {'show': literal('true'), 'fontSize': literal('14D'), 'labelDisplayUnits': literal('1D'),
                                   'color': farbe('#FFFFFF' if beschriftung_innen else NAVY),
                                   'labelPosition': literal("'InsideCenter'" if beschriftung_innen else "'OutsideEnd'"),
                                   'labelOverflow': literal('true')}}],
        'dataPoint': [{'properties': {'fill': farbe(f)}, 'selector': {'metadata': f'{tabelle}.{m}'}} for m, _, f in reihen],
    }
    if not beschriftung_innen:
        # Gestapelte Balken erlauben keine Datenbeschriftung außen. Stattdessen Gesamtbeschriftungen (je Zeile nur eine
        # Reihe gefüllt, die Summe ist der Wert) und ohne „Dynamisch“, sonst verkleinert Power BI die Schrift.
        objekte['labels'][0]['properties']['show'] = literal('false')
        objekte['totals'] = [{'properties': {'show': literal('true')}}]
        objekte['general'] = [{'properties': {'responsive': literal('false')}}]
    sortierung = {'sort': [{'field': {'Column': {'Expression': {'SourceRef': {'Entity': tabelle}}, 'Property': 'Variante'}},
                            'direction': 'Ascending'}]}
    return name, {'visualType': 'barChart',
                  'query': {'queryState': {'Category': {'projections': [projection(tabelle, 'Variante', None) | {'active': True}]},
                                           'Y': {'projections': y}}, 'sortDefinition': sortierung},
                  'objects': objekte, 'visualContainerObjects': ohne_rahmen() | titel(titeltext), 'drillFilterOtherVisuals': True}, pos


def kopf(name, oben, titelzeile):
    return textfeld(name, dict(x=44, y=28, width=992, height=184),
                    [(oben, 18, TEAL, True, 'left'), (titelzeile, 36, NAVY, True, 'left')])


def schluss(name_flaeche, name_text, name_fuss, zeilen, fussnote=FUSSNOTE):
    return [flaeche(name_flaeche, dict(x=50, y=1108, width=980, height=150), DUNKEL),
            textfeld(name_text, dict(x=60, y=1118, width=960, height=130),
                     [(z, 22 if i == 0 else 20, '#FFFFFF', i == 0, 'center') for i, z in enumerate(zeilen)]),
            textfeld(name_fuss, dict(x=50, y=1266, width=980, height=76), [(fussnote, 12, GRAU, False, 'left')])]


def seite_schreiben(name, anzeigename, visuals):
    ordner = PAGES / name
    if ordner.exists():
        for alt in ordner.glob('visuals/*/visual.json'):
            alt.unlink()
            alt.parent.rmdir()
    schreiben(ordner / 'page.json', {
        '$schema': SCHEMA_SEITE, 'name': name, 'displayName': anzeigename, 'displayOption': 'FitToPage',
        'height': 1350, 'width': 1080,
        'objects': {'background': [{'properties': {'color': farbe('#DDF3EC'), 'transparency': literal('0D')}}]}})
    for z, (vname, visual, pos) in enumerate(visuals, start=1):
        schreiben(ordner / 'visuals' / vname / 'visual.json', {
            '$schema': SCHEMA_VISUAL, 'name': vname,
            'position': dict(x=pos['x'], y=pos['y'], z=1000 * z, height=pos['height'], width=pos['width'], tabOrder=1000 * z),
            'visual': visual})


def ueberleben_bis(szenario, monate):
    """Anteil der Pfade ohne Tod vor dem Monat `monate` (Bewertungstafel des Szenarios), aus pfade.csv."""
    with (DATA / 'pfade.csv').open(encoding='utf-8-sig', newline='') as f:
        tot = fsum(float(z['Wahrscheinlichkeit']) for z in csv.DictReader(f)
                   if z['Szenario'] == szenario and z['Produkt'] == 'Leibrente' and z['Todesmonat'] != ''
                   and int(z['Todesmonat']) < monate)
    return 1 - tot


def netto_anteile():
    """Netto- zu Brutto-Barwert zu Lebzeiten je Produkt, mit Kohorten- und Periodentafel."""
    with (DATA / 'erwartungswerte.csv').open(encoding='utf-8-sig', newline='') as f:
        return {(z['Szenario'], z['Produkt']): (float(z['BW_Inhaber']), float(z['BW_Brutto_Inhaber']))
                for z in csv.DictReader(f) if z['Szenario'] in ('01 Referenz', '34 Bewertung Periodentafel (bis v12)')}


def netto_folien():
    """Folien 8 bis 11 im LinkedIn-Format (1080 x 1350): Ergebnisse nach Steuern aus den Netto-Exporten."""
    ref = csv_zeilen('folie_referenz', TABLES['FolieReferenz'][1])
    var = csv_zeilen('folie_varianten', TABLES['FolieVarianten'][1])
    heb = csv_zeilen('folie_hebel', TABLES['FolieHebel'][1])
    vgl = {(z[1], z[2]): z[3] for z in csv_zeilen('folie_vergleich', TABLES['FolieVergleich'][1])}
    with (DATA / 'szenarien.csv').open(encoding='utf-8-sig', newline='') as f:
        referenzfall = next(z for z in csv.DictReader(f) if z['Szenario'] == '01 Referenz')
    beginn = ref[0][0]
    jahre_netto = int(referenzfall['Netto_Break_even_Jahr']) - beginn + 1
    jahre_brutto = int(referenzfall['Brutto_Break_even_Jahr']) - beginn + 1
    plan_gesamt = ref[-1][4]
    einholen = next(z for z in ref if z[5] >= plan_gesamt)
    assert einholen[0] == int(referenzfall['Netto_Break_even_Jahr'])
    unter_null = [z[2] for z in heb if z[1] == 'Rendite' and z[4] < 0 and z[2].startswith('Planrendite')]
    angebot = next(z[4] for z in heb if z[2].startswith('Anfangsrente'))
    beide = next(z[4] for z in heb if z[2] == 'Plan und Rente je 1 %')
    assert unter_null[-1] == 'Planrendite 1 %' and beide > 0       # einseitig niedrige Planrendite: Rente vorn, beide niedrig: Plan vorn
    quote = ueberleben_bis('01 Referenz', 12 * jahre_netto)       # Überleben bis zum Aufholen, Kohorte V2
    assert 0.3 < quote < 0.4
    karten_pos = [dict(x=50 + 333 * i, y=216, width=314, height=166) for i in range(3)]

    n1, n_vgl, n2, n3 = FOLIEN
    seite_schreiben(n1, FOLIEN[n1], [
        kopf('5f0a1c2d3e4f60000802', f'Nach Steuern holt die Leibrente nach {jahre_netto} Jahren auf, vor Steuern nach {jahre_brutto}',
             'Auszahlplan oder Leibrente nach Steuern'),
        karte('5f0a1c2d3e4f60000803', karten_pos[0], 'FolieReferenz', 'Folie Plan netto erstes Jahr', 'Auszahlplan: netto im ersten Jahr'),
        karte('5f0a1c2d3e4f60000804', karten_pos[1], 'FolieReferenz', 'Folie Rente netto erstes Jahr', 'Leibrente: netto im ersten Jahr'),
        karte('5f0a1c2d3e4f60000805', karten_pos[2], 'FolieVarianten', 'Folie Vorsprung Single', 'Planvorsprung beim Netto-Barwert zu Lebzeiten'),
        flaeche('5f0a1c2d3e4f60000806', dict(x=50, y=400, width=980, height=690)),
        ('5f0a1c2d3e4f60000807', {
            'visualType': 'lineChart',
            'query': {'queryState': {'Category': {'projections': [projection('FolieReferenz', 'Jahr') | {'active': True}]},
                                     'Y': {'projections': [projection('FolieReferenz', 'Folie Plan kumuliert', 'Auszahlplan', True),
                                                           projection('FolieReferenz', 'Folie Rente kumuliert', 'Leibrente', True)]}}},
            'objects': {'categoryAxis': group(axisType=literal("'Scalar'"), start=literal(f'{beginn}D'), end=literal(f'{ref[-1][0]}D'), fontSize=literal('18D'),
                                              labelColor=farbe(GRAU), showAxisTitle=literal('false')),
                        'valueAxis': group(start=literal('0D'), labelDisplayUnits=literal('1000D'), gridlineColor=farbe('#E3E8EC'),
                                           fontSize=literal('18D'), labelColor=farbe(GRAU), showAxisTitle=literal('false')),
                        'legend': group(show=literal('true'), position=literal("'Top'"), fontSize=literal('18D'), labelColor=farbe(NAVY),
                                        legendMarkerRendering=literal("'lineOnly'"), showTitle=literal('false'))}
                       | reihen_stil('FolieReferenz', [('Folie Plan kumuliert', ORANGE, 'solid', 6), ('Folie Rente kumuliert', TEAL, 'solid', 6)]),
            'visualContainerObjects': ohne_rahmen() | titel('Summe der Nettoauszahlungen bis zum Ende des jeweiligen Jahres, in Euro', 18),
            'drillFilterOtherVisuals': True}, dict(x=72, y=414, width=936, height=662)),
        *schluss('5f0a1c2d3e4f60000808', '5f0a1c2d3e4f60000809', '5f0a1c2d3e4f60000810',
                 [f'Bis 85 zahlt der Plan {zahl_de(plan_gesamt)} € netto aus.',
                  f'Die Leibrente erreicht diese Summe Ende {einholen[0]}, nach {jahre_netto} Jahren Bezug. '
                  f'Das erleben {round(100 * quote)} % der 65-jährigen Frauen.']),
    ])
    spalten_x, zeilen_y = (383, 716), (280, 496)
    kopfzeile = [textfeld(name, dict(x=x, y=216, width=314, height=54), [(text, 22, NAVY, True, 'center')])
                 for name, x, text in (('5f0a1c2d3e4f60000853', 383, 'Vor Steuern'), ('5f0a1c2d3e4f60000854', 716, 'Nach Steuern'))]
    zeilen = []
    for i, (tafel, zeile1, zeile2, titel_vor, titel_nach) in enumerate((
            ('Periodentafel', 'Periodentafel 2023/2025', 'wie im ersten Beitrag', 'Erster Beitrag', 'Nur Steuer ergänzt'),
            ('Kohortentafel', 'Kohortentafel Destatis', 'neu, Variante 2', 'Nur Sterbetafel geändert', 'Neuer Stand'))):
        y, basis = zeilen_y[i], 855 + 10 * i
        zeilen += [flaeche(f'5f0a1c2d3e4f6000{basis:04d}', dict(x=50, y=y, width=980, height=200), '#FFFFFF'),
                   textfeld(f'5f0a1c2d3e4f6000{basis + 1:04d}', dict(x=62, y=y + 54, width=300, height=100),
                            [(zeile1, 20, NAVY, True, 'left'), (zeile2, 16, GRAU, False, 'left')]),
                   karte(f'5f0a1c2d3e4f6000{basis + 2:04d}', dict(x=spalten_x[0], y=y + 10, width=314, height=180),
                         'FolieVergleich', f'Folie {tafel} vor Steuern', titel_vor),
                   karte(f'5f0a1c2d3e4f6000{basis + 3:04d}', dict(x=spalten_x[1], y=y + 10, width=314, height=180),
                         'FolieVergleich', f'Folie {tafel} nach Steuern', titel_nach)]
    steuer_p, steuer_k = vgl['Periodentafel', 'vor Steuern'] - vgl['Periodentafel', 'nach Steuern'], vgl['Kohortentafel', 'vor Steuern'] - vgl['Kohortentafel', 'nach Steuern']
    tafel_b, tafel_n = vgl['Periodentafel', 'vor Steuern'] - vgl['Kohortentafel', 'vor Steuern'], vgl['Periodentafel', 'nach Steuern'] - vgl['Kohortentafel', 'nach Steuern']
    anteil = [steuer_p / vgl['Periodentafel', 'vor Steuern'], steuer_k / vgl['Kohortentafel', 'vor Steuern']]
    assert all(v > 0 for v in vgl.values()) and all(0.3 < a < 0.4 for a in anteil)
    bw = netto_anteile()
    assert all(0.70 < netto / brutto < 0.75 for netto, brutto in bw.values())          # von beiden Wegen bleiben gut 70 %
    for szenario, tafel in (('34 Bewertung Periodentafel (bis v12)', 'Periodentafel'), ('01 Referenz', 'Kohortentafel')):
        (pn, pb), (rn, rb) = bw[szenario, 'Auszahlplan'], bw[szenario, 'Leibrente']
        assert abs(pb - rb - vgl[tafel, 'vor Steuern']) < 0.01 and abs(pn - rn - vgl[tafel, 'nach Steuern']) < 0.01
        assert 0 < (pb / rb) - (pn / rn) < 0.03                                         # im Verhältnis ändert sich wenig
    anteil_plan = {round(100 * n / b) for (s, prod), (n, b) in bw.items() if prod == 'Auszahlplan'}
    anteil_rente = {round(100 * n / b) for (s, prod), (n, b) in bw.items() if prod == 'Leibrente'}
    assert len(anteil_plan) == 1 and len(anteil_rente) == 1                              # gleich für beide Tafeln
    anteil_plan, anteil_rente = anteil_plan.pop(), anteil_rente.pop()
    seite_schreiben(n_vgl, FOLIEN[n_vgl], [
        kopf('5f0a1c2d3e4f60000852', 'Steuer und Sterbetafel lassen sich getrennt betrachten', 'Vergleich mit dem ersten Beitrag'),
        textfeld('5f0a1c2d3e4f60000859', dict(x=62, y=212, width=300, height=66),
                 [('Barwertvorsprung des Auszahlplans zu Lebzeiten', 15, NAVY, True, 'left')]),
        *kopfzeile, *zeilen,
        flaeche('5f0a1c2d3e4f60000880', dict(x=50, y=712, width=980, height=380), '#FFFFFF'),
        textfeld('5f0a1c2d3e4f60000881', dict(x=72, y=726, width=936, height=352), [
            ('Was die Steuer bewirkt', 20, TEAL, True, 'left'),
            (f'Der Vorsprung des Plans sinkt um {zahl_de(steuer_p)} € mit der Periodentafel und um {zahl_de(steuer_k)} € mit der Kohortentafel.', 18, NAVY, False, 'left'),
            (' ', 8, NAVY, False, 'left'),
            ('Was die genauere Sterbetafel bewirkt', 20, TEAL, True, 'left'),
            (f'Er sinkt um {zahl_de(tafel_b)} € vor Steuern und um {zahl_de(tafel_n)} € nach Steuern. Die Steuer kürzt also auch diesen Effekt.', 18, NAVY, False, 'left'),
            (' ', 8, NAVY, False, 'left'),
            ('Gleich geblieben', 20, TEAL, True, 'left'),
            ('Frau, Beginn mit 65, 100.000 €, Auszahlplan bis 85 mit 2,5 %, Leibrente mit 2,5 % Gesamtverzinsung, Diskontzins 2,5 %.', 18, NAVY, False, 'left')]),
        *schluss('5f0a1c2d3e4f60000882', '5f0a1c2d3e4f60000883', '5f0a1c2d3e4f60000884',
                 ['In allen vier Fällen liegt der Auszahlplan vorn.',
                  f'Nach Steuern bleiben rund {anteil_plan} % des Bruttobarwerts beim Plan und {anteil_rente} % bei der Leibrente.'],
                 FUSSNOTE_VERGLEICH),
    ])
    seite_schreiben(n2, FOLIEN[n2], [
        kopf('5f0a1c2d3e4f60000902', 'Bei den gezeigten Steuerprofilen bleibt der Auszahlplan vorn', 'Vorsprung des Auszahlplans nach Steuern'),
        karte('5f0a1c2d3e4f60000903', karten_pos[0], 'FolieVarianten', 'Folie Vorsprung Single', 'Single, 40.000 € Einkommen'),
        karte('5f0a1c2d3e4f60000904', karten_pos[1], 'FolieVarianten', 'Folie Vorsprung Ehepaar ohne Partnereinkommen', 'Ehepaar, Partner ohne Einkommen'),
        karte('5f0a1c2d3e4f60000905', karten_pos[2], 'FolieVarianten', 'Folie Vorsprung Single mit Erben', 'Single, Inhaberin und Kind zusammen'),
        flaeche('5f0a1c2d3e4f60000906', dict(x=50, y=400, width=980, height=690)),
        balken('5f0a1c2d3e4f60000907', dict(x=72, y=414, width=936, height=662), 'FolieVarianten',
               [('Folie Vorsprung zu Lebzeiten', 'zu Lebzeiten', '#34526F'), ('Folie Vorsprung bei Erben', 'zusätzlich bei Erben', '#A9BCCB')],
               'Heutiger Wert der erwarteten Nettozahlungen, Auszahlplan minus Leibrente, in Euro. Einkommen: übriges zu versteuerndes Einkommen im Ruhestand. Erbe: ein Kind.'),
        *schluss('5f0a1c2d3e4f60000908', '5f0a1c2d3e4f60000909', '5f0a1c2d3e4f60000910',
                 ['Der Auszahlplan liegt in allen Varianten vorn.',
                  'Mehr Einkommen verkleinert den Abstand, Splitting und Erben vergrößern ihn.']),
    ])
    seite_schreiben(n3, FOLIEN[n3], [
        kopf('5f0a1c2d3e4f60001002', 'Die Rendite entscheidet mehr als die Steuer', 'Wann die Leibrente beim Netto-Barwert vorn liegt'),
        flaeche('5f0a1c2d3e4f60001003', dict(x=50, y=216, width=980, height=500)),
        balken('5f0a1c2d3e4f60001004', dict(x=72, y=230, width=936, height=472), 'FolieHebel',
               [('Folie Rendite Plan vorn', 'Auszahlplan vorn', ORANGE), ('Folie Rendite Rente vorn', 'Leibrente vorn', TEAL)],
               'Rendite: Vorsprung des Plans nach Steuern, in Euro, Leibrente sonst mit 2,5 %', beschriftung_innen=False),
        flaeche('5f0a1c2d3e4f60001005', dict(x=50, y=732, width=980, height=360)),
        balken('5f0a1c2d3e4f60001006', dict(x=72, y=746, width=936, height=332), 'FolieHebel',
               [('Folie Leibrente Plan vorn', 'Auszahlplan vorn', ORANGE), ('Folie Leibrente Rente vorn', 'Leibrente vorn', TEAL)],
               'Leistung der Leibrente und Lebenserwartung: Vorsprung des Plans nach Steuern, in Euro', beschriftung_innen=False),
        *schluss('5f0a1c2d3e4f60001007', '5f0a1c2d3e4f60001008', '5f0a1c2d3e4f60001009',
                 [f'Bei {unter_null[-1].split()[1]} % für den Plan und 2,5 % für die Rente liegt die Leibrente vorn.',
                  f'Sinken beide auf 1 %, bleibt der Plan {zahl_de(beide)} € vorn. '
                  f'Startet die Rente 10 % über der Garantie, sind es {zahl_de(angebot)} €.']),
    ])
    pfad = PAGES / 'pages.json'
    seiten = json.loads(lesen(pfad))
    reihenfolge = [s for s in seiten['pageOrder'] if s not in FOLIEN]
    pos = reihenfolge.index(GRUNDLAGEN) + 1
    seiten['pageOrder'] = reihenfolge[:pos] + list(FOLIEN) + reihenfolge[pos:]
    schreiben(pfad, seiten)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--netto-seite', action='store_true', help='Seite Nettovergleich neu erzeugen')
    argumente = parser.parse_args()
    semantisches_modell()
    barwertseite()
    netto_folien()
    if argumente.netto_seite:
        report()
