"""Punktebild der Folie 1 Langlebigkeit als PNG (v13.4), nur mit der Python-Standardbibliothek.

Bis v13.3 setzte das Measure Punktebild ein SVG als Text zusammen. Jetzt erzeugt dieses Skript das Bild als
PNG und bindet es wie ein in Power BI eingefügtes Bild ein:
- Datei: Leibrente.Report/StaticResources/RegisteredResources/<BILD>
- Registrierung: report.json, resourcePackages > RegisteredResources
- Visual: 52a4d1e182ecc976e6fd auf Seite 1, Bildquelle ResourcePackageItem statt Measure.
Titel, Position, Rahmen und alle anderen Eigenschaften des Visuals bleiben unverändert.

Inhalt wie bisher: 100 Punkte im Raster 10 x 10, je eine 65-jährige Frau. Orange (#D95A23) sind so viele,
wie laut Modell 85 erreichen (Kohorte V2, Beginn 2027 mit 65, gerundet auf ganze Prozent), die übrigen
#43808B. Hintergrund durchsichtig, Kreisränder geglättet. Maße wie das frühere SVG (Kantenlänge 856,
Abstand 85, Radius 33), hier in doppelter Auflösung.

Aufruf im Projektordner:  python Validierung/punktebild.py              prüft Bild, Registrierung und Visual
                          python Validierung/punktebild.py --schreiben  erzeugt das Bild und bindet es ein
Das Bild ist fest. Ändert sich die Sterbetafel, Skript mit --schreiben erneut ausführen.
"""
import json
import math
import struct
import sys
import zlib
from pathlib import Path

import referenzrechnung as ref

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'Leibrente.Report'
BILD = 'Punktebild_Frauen20261214.png'
DATEI = REPORT / 'StaticResources/RegisteredResources' / BILD
VISUAL = REPORT / 'definition/pages/1040196e5fe7e10abc06/visuals/52a4d1e182ecc976e6fd/visual.json'
REPORT_JSON = REPORT / 'definition/report.json'
SKALA, KANTE, ABSTAND, RAND, RADIUS = 2, 856, 85, 45, 33
ORANGE, GRAU = (0xD9, 0x5A, 0x23), (0x43, 0x80, 0x8B)


def anteil_orange():
    """Wie das frühere Measure: ROUND ( 100 * [Lebt noch Frauen], 0 ) im Grundfall mit Kohorte V2."""
    s = ref.rechne(basis='Kohorte V2', x=65, z=85)['Überleben', 'Frau']
    return int(math.floor(100 * s + 0.5))


def mittelpunkt(i):
    return (RAND + (i % 10) * ABSTAND) * SKALA, (RAND + (i // 10) * ABSTAND) * SKALA


def zeichnen(n):
    groesse, r = KANTE * SKALA, RADIUS * SKALA
    pixel = bytearray(groesse * groesse * 4)            # RGBA, durchsichtig
    for i in range(100):
        cx, cy = mittelpunkt(i)
        farbe = ORANGE if i < n else GRAU
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            dy = y + 0.5 - cy
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                deckung = r + 0.5 - math.hypot(x + 0.5 - cx, dy)      # geglätteter Rand über eine Pixelbreite
                if deckung > 0:
                    o = (y * groesse + x) * 4
                    pixel[o:o + 4] = bytes((*farbe, round(255 * min(1.0, deckung))))
    return groesse, pixel


def png(breite, pixel):
    zeilen = b''.join(b'\x00' + bytes(pixel[y * breite * 4:(y + 1) * breite * 4]) for y in range(breite))

    def block(typ, daten):
        return struct.pack('>I', len(daten)) + typ + daten + struct.pack('>I', zlib.crc32(typ + daten) & 0xFFFFFFFF)
    return (b'\x89PNG\r\n\x1a\n' + block(b'IHDR', struct.pack('>IIBBBBB', breite, breite, 8, 6, 0, 0, 0))
            + block(b'IDAT', zlib.compress(zeilen, 9)) + block(b'IEND', b''))


def png_lesen(pfad):
    """Gegenstück zu png(): liefert Breite und RGBA-Bytes (nur Filter 0, wie hier geschrieben)."""
    daten, pos, idat = pfad.read_bytes(), 8, b''
    while pos < len(daten):
        laenge, typ = struct.unpack('>I4s', daten[pos:pos + 8])
        inhalt = daten[pos + 8:pos + 8 + laenge]
        if typ == b'IHDR':
            breite = struct.unpack('>I', inhalt[:4])[0]
        elif typ == b'IDAT':
            idat += inhalt
        pos += 12 + laenge
    roh = zlib.decompress(idat)
    zeile = 1 + breite * 4
    assert all(roh[y * zeile] == 0 for y in range(breite))
    return breite, b''.join(roh[y * zeile + 1:(y + 1) * zeile] for y in range(breite))


def json_lesen(pfad):
    return json.loads(pfad.read_bytes().decode('utf-8-sig'))


def json_schreiben(pfad, daten):
    pfad.write_bytes(json.dumps(daten, ensure_ascii=False, indent=2).replace('\n', '\r\n').encode('utf-8'))


def bildquelle():
    return {'expr': {'ResourcePackageItem': {'PackageName': 'RegisteredResources', 'PackageType': 1, 'ItemName': BILD}}}


def einbinden(report, visual):
    """report.json und visual.json mit Bild; alles andere bleibt wie es ist."""
    pakete = report.setdefault('resourcePackages', [])
    paket = next((p for p in pakete if p['name'] == 'RegisteredResources'), None)
    if paket is None:
        paket = {'name': 'RegisteredResources', 'type': 'RegisteredResources', 'items': []}
        pakete.append(paket)
    if not any(i['name'] == BILD for i in paket['items']):
        paket['items'].append({'name': BILD, 'path': BILD, 'type': 'Image'})
    objekte = visual['visual']['objects']
    objekte.pop('image', None)                          # bisher: sourceType imageUrl, sourceUrl = Measure Punktebild
    neu = {'general': [{'properties': {'imageUrl': bildquelle()}}]}
    neu.update(objekte)                                 # imageScaling 'Fit' bleibt
    visual['visual']['objects'] = neu
    return report, visual


def schreiben():
    breite, pixel = zeichnen(anteil_orange())
    DATEI.parent.mkdir(parents=True, exist_ok=True)
    DATEI.write_bytes(png(breite, pixel))
    report, visual = einbinden(json_lesen(REPORT_JSON), json_lesen(VISUAL))
    json_schreiben(REPORT_JSON, report)
    json_schreiben(VISUAL, visual)


def pruefe():
    n = anteil_orange()
    breite, pixel = png_lesen(DATEI)
    assert breite == KANTE * SKALA
    farben = []
    for i in range(100):
        x, y = mittelpunkt(i)
        o = (y * breite + x) * 4
        farben.append(tuple(pixel[o:o + 4]))
    assert farben == [(*ORANGE, 255)] * n + [(*GRAU, 255)] * (100 - n), 'Punktebild passt nicht zum Modell'
    assert pixel[3] == 0 and pixel[-1] == 0, 'Hintergrund muss durchsichtig sein'
    report, visual = json_lesen(REPORT_JSON), json_lesen(VISUAL)
    assert einbinden(json_lesen(REPORT_JSON), json_lesen(VISUAL)) == (report, visual), 'Bild nicht eingebunden'
    assert '"Measure"' not in json.dumps(visual['visual']['objects']), 'Visual nutzt noch das Measure Punktebild'
    return n


if __name__ == '__main__':
    if '--schreiben' in sys.argv:
        schreiben()
    n = pruefe()
    print(f'Punktebild: {n} von 100 Punkten orange, {DATEI.relative_to(ROOT)} ({DATEI.stat().st_size} Bytes), eingebunden.')
