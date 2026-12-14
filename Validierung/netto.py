"""Kalenderjahre, Zahlungswege und bedingte Netto-Barwerte auf dem v10-Monatsmodell."""
from collections import defaultdict
from dataclasses import dataclass
from functools import cached_property
from math import fsum

import referenzrechnung as brutto
from steuertarif import altersentlastung as aeb_betrag, mehrsteuer

TOLERANZ = .005


@dataclass(frozen=True)
class Zahlung:
    monat: int
    betrag: float
    art: str = 'Rate'
    # Todesfall am letzten Tag des Monats. Abzinsung bis zur nächsten Monatsgrenze.
    monatsende: bool = False
    beitrag: float = 0
    zulage: float = 0
    steuerfoerderung: float = 0
    steuerpflichtig: float | None = None
    uebertragung: float = 0

    @property
    def bemessung(self):
        return self.betrag if self.steuerpflichtig is None else self.steuerpflichtig


def profil_einkommen(profil, jahr):
    return profil.get('jahre', {}).get(str(jahr), profil['standard'])


def dauerhaft(jahreswerte):
    """Letzte Unterdeckung + 1. Gleichstand innerhalb eines halben Cents genügt."""
    if not jahreswerte or jahreswerte[-1][1] < -TOLERANZ:
        return None
    start = max((i + 1 for i, (_, diff) in enumerate(jahreswerte) if diff < -TOLERANZ), default=0)
    return jahreswerte[start][0]


@dataclass
class Modell:
    parameter: dict
    inhaberprofil: dict
    empfaengerprofil: dict
    # Nur bei Zusammenveranlagung: übriges zvE des Paares ('gemeinsam') und nach dem Tod des Partners ('verwitwet').
    paarprofil: dict | None = None

    def __post_init__(self):
        p = self.parameter
        if p['startjahr'] != brutto.RENTENBEGINN or not 1 <= p['startmonat'] <= 12:
            raise ValueError('Modell verlangt Beginn 2027 und einen gültigen Kalendermonat.')
        if not (65 <= p['startalter'] <= 70 and 85 <= p['planende'] <= 100 and .8 <= p['entnahmequote'] <= 1):
            raise ValueError('Startalter, Ende oder Entnahmequote außerhalb des v10-Regelbereichs.')
        if p['garantie'] not in (0, 10, 20):
            raise ValueError('Unterstützte Garantiezeiten: 0, 10, 20 Jahre.')
        if not 1 <= p.get('gesamtrente', 1.0) <= 1.5:
            raise ValueError('Gesamtrente laut Angebot muss zwischen 100 % und 150 % der Garantierente liegen.')
        if p['bewertungstafel'].startswith('Kohorte'):
            if p['bewertungstafel'] not in {k[0] for k in brutto.QK}:
                raise ValueError('Unbekannte Kohortenvariante. Erst Validierung/kohorte.py --schreiben ausführen.')
            if not 65 <= p.get('partner_startalter', 65) <= 70:
                raise ValueError('Kohortentafeln gibt es für die Jahrgänge 1957 bis 1962: Partner mit 65 bis 70 Jahren.')
        if p['steueraufschub_monate'] < 0:
            raise ValueError('Der Zeitpunkt der Steuerzahlung darf nicht vor dem Jahresende liegen.')
        if p.get('veranlagung', 'einzeln') not in ('einzeln', 'zusammen'):
            raise ValueError('Veranlagung muss einzeln oder zusammen sein.')
        if self.paar:
            if not self.paarprofil or not {'gemeinsam', 'verwitwet'} <= set(self.paarprofil):
                raise ValueError('Zusammenveranlagung braucht ein Paarprofil mit gemeinsam und verwitwet.')
            if p['veranlagung_todesjahr'] == 'splitting':
                raise ValueError('Im Paarfall ist die Veranlagung im Todesjahr bereits enthalten.')

    @property
    def paar(self):
        return self.parameter.get('veranlagung', 'einzeln') == 'zusammen'

    @cached_property
    def partner_s(self):
        p = self.parameter
        return brutto.ueberleben(p['bewertungstafel'], p['partner_geschlecht'], p['partner_startalter'], p['trend'])

    def partner_lebt_am_jahresanfang(self, jahr):
        p = self.parameter
        monat = (jahr - p['startjahr']) * 12 - (p['startmonat'] - 1)
        if monat <= 0:
            return 1.0
        return self.partner_s[monat] if monat < len(self.partner_s) else 0.0

    def partnerstatus(self, jahr):
        """Wahrscheinlichkeiten für Zusammenveranlagung, Witwensplitting (§ 32a Abs. 6 Nr. 1) und Grundtarif.
        Der Partner lebt bei Modellbeginn. Sein Überleben ist unabhängig von dem des Inhabers."""
        jetzt, vorjahr = self.partner_lebt_am_jahresanfang(jahr), self.partner_lebt_am_jahresanfang(jahr - 1)
        return jetzt, vorjahr - jetzt, 1 - vorjahr

    def paarsteuer(self, betrag, jahr):
        gemeinsam = profil_einkommen(self.paarprofil['gemeinsam'], jahr)
        verwitwet = profil_einkommen(self.paarprofil['verwitwet'], jahr)
        zusammen, witwe, einzel = self.partnerstatus(jahr)
        steuer = fsum((zusammen * mehrsteuer(gemeinsam, betrag, jahr, True),
                       witwe * mehrsteuer(verwitwet, betrag, jahr, True),
                       einzel * mehrsteuer(verwitwet, betrag, jahr)))
        return steuer, gemeinsam

    def altersentlastung(self, einkuenfte, jahr):
        """§ 24a für Leistungen an den Inhaber. Jahrgang aus Startjahr und Startalter, Geburtstag nicht am 1. Januar."""
        p = self.parameter
        if not p.get('altersentlastung', False) or einkuenfte <= 0:
            return 0.0
        kohorte = p['startjahr'] - p['startalter'] + 65
        if jahr < kohorte:
            return 0.0
        return aeb_betrag(einkuenfte, kohorte, p.get('aeb_uebrige_einkuenfte', 0))

    @cached_property
    def stroeme(self):
        p = self.parameter
        args = dict(x=p['startalter'], z=p['planende'], K=p['kapital'], s=p['trend'],
                    iP=p['planrendite'], pfad=p['renditepfad'], iR=p['rentenverzinsung'],
                    h=p['entnahmequote'], g=p['garantie'], disk=p['diskont'], basis=p['bewertungstafel'],
                    u=p.get('gesamtrente', 1.0))
        soll = brutto.rechne(**args)
        rente, raten, depot, _ = brutto.zahlungsstroeme(args, soll['Garantierente'])
        plan = [Zahlung(m, betrag) for m, betrag in enumerate(raten)]
        plan.append(Zahlung(len(raten), depot[-1], 'Schlussauszahlung'))
        return {'Auszahlplan': plan, 'Leibrente': [Zahlung(m, betrag) for m, betrag in enumerate(rente)]}, depot

    @cached_property
    def s(self):
        p = self.parameter
        return brutto.ueberleben(p['bewertungstafel'], p['person'], p['startalter'], p['trend'])

    @property
    def horizont(self):
        return len(self.s) - 1

    def jahr(self, monat):
        return self.parameter['startjahr'] + (self.parameter['startmonat'] - 1 + monat) // 12

    def alter_am_jahresende(self, jahr):
        return self.parameter['startalter'] + jahr - self.parameter['startjahr']

    def steuerzeit(self, jahr):
        p = self.parameter
        return (jahr - p['startjahr'] + 1) * 12 - (p['startmonat'] - 1) + p['steueraufschub_monate']

    def diskont(self, zeit):
        return (1 + self.parameter['diskont']) ** (-zeit / 12)

    def inhaberzahlungen(self, produkt, todmonat):
        # Tod in diesem Monat nach der vorschüssig fälligen Zahlung, vor der nächsten.
        return self.stroeme[0][produkt][:todmonat + 1]

    def jahresrechnung(self, zahlungen, rolle, todmonat=None):
        gruppen = defaultdict(list)
        for zahlung in zahlungen:
            gruppen[self.jahr(zahlung.monat)].append(zahlung)

        empfaenger = rolle != 'Inhaber'
        profil = self.empfaengerprofil if empfaenger else self.inhaberprofil
        for jahr, zeilen in sorted(gruppen.items()):
            brutto = fsum(z.betrag for z in zeilen)
            beitrag = fsum(z.beitrag for z in zeilen)
            zulage = fsum(z.zulage for z in zeilen)
            foerderung = fsum(z.steuerfoerderung for z in zeilen)
            steuerbasis = fsum(z.bemessung for z in zeilen)
            uebertragung = fsum(z.uebertragung for z in zeilen)
            zve = profil_einkommen(profil, jahr)
            aeb = 0.0 if empfaenger else self.altersentlastung(steuerbasis, jahr)
            splitting = (not empfaenger and todmonat is not None and jahr == self.jahr(todmonat)
                         and self.parameter['veranlagung_todesjahr'] == 'splitting')
            if splitting:
                # Der Ehepartner hat in diesem Szenario im Todesjahr allein die Vertragsübertragung.
                zve += profil_einkommen(self.empfaengerprofil, jahr)
            if not empfaenger and self.paar:
                steuer, zve = self.paarsteuer(steuerbasis - aeb, jahr)
                veranlagung = 'Paar (erwartet)'
            else:
                steuer = mehrsteuer(zve, steuerbasis - aeb, jahr, splitting)
                veranlagung = 'Splitting' if splitting else 'Einzel'
            auszahlung = brutto - zulage - foerderung
            pv_brutto = fsum(z.betrag * self.diskont(z.monat + z.monatsende) for z in zeilen)
            pv_netto = fsum((z.betrag - z.zulage - z.steuerfoerderung) * self.diskont(z.monat + z.monatsende)
                            for z in zeilen) - steuer * self.diskont(self.steuerzeit(jahr))
            yield dict(Empfaenger=rolle, Jahr=jahr, Alter=self.alter_am_jahresende(jahr),
                       Art=' + '.join(sorted({z.art for z in zeilen})), ZVE=zve,
                       Veranlagung=veranlagung,
                       Brutto=brutto, Beitragsbasis=beitrag, Zulagenabzug=zulage, Steuerfoerderungsabzug=foerderung,
                       Steuerpflichtig=steuerbasis, Altersentlastung=aeb, Auszahlung_vor_ESt=auszahlung, Mehrsteuer=steuer,
                       Netto=auszahlung - steuer, Barwert_Brutto=pv_brutto, Barwert=pv_netto,
                       Uebertragungswert=uebertragung,
                       BW_Uebertragung=fsum(z.uebertragung * self.diskont(z.monat + z.monatsende) for z in zeilen),
                       Schlussauszahlung=fsum(z.betrag for z in zeilen if z.art == 'Schlussauszahlung'),
                       Steuerzeit_Monat=self.steuerzeit(jahr))

    def jahresvergleich(self):
        stroeme = self.stroeme[0]
        plan_offen = self.parameter['plan_todesfall'] == 'ALT_PLAN_UNGEKLAERT'
        pro_produkt = {
            name: {z['Jahr']: z for z in self.jahresrechnung(zahlungen, 'Inhaber')}
            for name, zahlungen in stroeme.items() if not (plan_offen and name == 'Auszahlplan')
        }
        kumuliert = defaultdict(float)
        ergebnis = []
        for jahr in range(self.jahr(0), self.jahr(self.horizont - 1) + 1):
            werte = dict(Jahr=jahr, Alter=self.alter_am_jahresende(jahr))
            for produkt, label in (('Auszahlplan', 'Plan'), ('Leibrente', 'Rente')):
                zeile = pro_produkt.get(produkt, {}).get(jahr, {})
                offen = produkt not in pro_produkt
                for kennzahl in ('Brutto', 'Mehrsteuer', 'Netto', 'Schlussauszahlung'):
                    werte[f'{label}_{kennzahl}'] = None if offen else zeile.get(kennzahl, 0)
                kumuliert[produkt] += zeile.get('Netto', 0)
                werte[f'{label}_Kumuliert'] = None if offen else kumuliert[produkt]
            werte['Differenz'] = None if plan_offen else werte['Rente_Kumuliert'] - werte['Plan_Kumuliert']
            ergebnis.append(werte)
        return ergebnis

    def todespfade(self):
        yield from ((monat, s_alt - s_neu) for monat, (s_alt, s_neu) in enumerate(zip(self.s, self.s[1:])))
        yield None, self.s[-1]


def ansparhistorie(eingabe, name, rendite):
    profil = eingabe['profile'][name]
    depot = 0
    for jahr in range(eingabe['beginn'], eingabe['ende'] + 1):
        stufe = min(3, (jahr - 2002) // 2)
        maximum = (525, 1050, 1575, 2100)[stufe]
        grundzulage = (38, 76, 114, 154)[stufe] if jahr < 2018 else 175
        kinderzulage = sum(300 if kind['geburt'] >= 2008 else (46, 92, 138, 185)[stufe]
                          for kind in profil['kinder'] if kind['von'] <= jahr <= kind['bis'])
        zulage = grundzulage + kinderzulage
        beitrag = maximum - zulage
        if beitrag < 60:
            raise ValueError('Ansparprofil liegt außerhalb der modellierten Höchstbeiträge.')
        zve = profil_einkommen(profil['zve'], jahr)
        steuerdifferenz = -mehrsteuer(zve, -maximum, jahr)
        steuer_10a = max(0, steuerdifferenz - zulage)
        ertrag = depot * rendite
        kosten = (depot + ertrag) * eingabe['kosten']
        stand = depot + ertrag - kosten + beitrag + zulage
        yield dict(Profil=name, Jahr=jahr, ZVE=zve, Depot_Anfang=depot, Rendite=rendite, Ertrag=ertrag,
                   Kosten=kosten, Eigenbeitrag=beitrag, Grundzulage=grundzulage, Kinderzulage=kinderzulage,
                   Zulage=zulage, Tarifvorteil=steuerdifferenz, Steuerfoerderung=steuer_10a, Depot_Ende=stand)
        depot = stand


def kalibriere(anspar, profil, kapital):
    unten, oben = -0.5, 0.3
    for _ in range(52):
        mitte = (unten + oben) / 2
        zeilen = list(ansparhistorie(anspar, profil, mitte))
        if zeilen[-1]['Depot_Ende'] < kapital:
            unten = mitte
        else:
            oben = mitte
    zeilen = list(ansparhistorie(anspar, profil, (unten + oben) / 2))
    if abs(zeilen[-1]['Depot_Ende'] - kapital) > .01:
        raise ValueError('Zielkapital außerhalb des Kalibrierungsbereichs.')
    return zeilen
