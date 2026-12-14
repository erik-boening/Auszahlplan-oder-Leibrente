"""Fallmatrix und Kapitalherkunft für Vertragsleistungen nach einem Todesfall."""
from functools import cached_property
from itertools import accumulate

from netto import Modell, Zahlung


def kapitalzahlung(monat, brutto, beitrag, zulage, steuerfoerderung, halber_unterschied=False):
    """§ 22 Nr. 5 Satz 3 und Satz 2 c. Der Steuervorteil mindert nur den Zahlungsstrom."""
    if min(brutto, beitrag, zulage, steuerfoerderung) < 0 or zulage + steuerfoerderung > brutto + .005:
        raise ValueError('Förderabzug deckt den verfügbaren Betrag nicht. Anbieterabrechnung erforderlich.')
    unterschied = brutto - zulage - beitrag
    return Zahlung(monat, brutto, 'Kapital bei Tod', True, beitrag, zulage, steuerfoerderung,
                   unterschied / (2 if halber_unterschied else 1))


def rueckgewinnung(monat, planmonate, vorherige_quote, methode):
    if methode == 'Zeitquote':
        return max(0, 1 - (monat + 1) / planmonate)
    if methode == 'Depotquote':
        return vorherige_quote
    raise ValueError(f'Unbekannte Zuordnung {methode}')


class Todesmodell(Modell):
    def __init__(self, parameter, inhaberprofil, empfaengerprofil, foerderung, anbieter=None, paarprofil=None):
        super().__init__(parameter, inhaberprofil, empfaengerprofil, paarprofil)
        self.foerderung = foerderung
        self.anbieter = anbieter or {}

    @cached_property
    def restquoten(self):
        strom, depot = self.stroeme
        return list(accumulate((max(0, 1 - rate.betrag / stand) if stand > 0 else 0
                                for rate, stand in zip(strom['Auszahlplan'][:-1], depot)),
                               lambda a, b: a * b))

    def nachlass(self, produkt, monat):
        """Status, Empfänger und Zahlungsstrom. Kein Todesfall im Überlebenspfad."""
        if monat is None:
            return 'Überlebenspfad', 'Keiner', []
        p = self.parameter
        if produkt == 'Leibrente':
            ende = p['garantie'] * 12
            raten = self.stroeme[0][produkt][monat + 1:ende]
            if not raten:
                return 'Kein Anspruch', 'Keiner', []
            zahlungen = [Zahlung(z.monat, z.betrag, 'Garantierate nach Tod') for z in raten]
            if p['rentengarantie_fall'] == 'ALT_GARANTIE':
                return 'Ungeklärt: Altgarantie', 'Kind', zahlungen
            if p['rentengarantie_fall'] != 'NEU_GARANTIE':
                raise ValueError('Für die Rentengarantie fehlt eine definierte Fallregel.')
            return 'Netto berechnet', 'Kind', zahlungen

        fall = p['plan_todesfall']
        if fall == 'ALT_PLAN_UNGEKLAERT':
            return 'Ungeklärt: Altplan', 'Offen', []
        depot = self.stroeme[1]
        if monat >= len(depot) - 1 or depot[monat + 1] <= 0:
            return 'Kein Anspruch', 'Keiner', []
        stand = depot[monat + 1]
        if fall == 'EHE_TRANSFER':
            return 'Übertragungsbestand, Folgenetto offen', 'Ehepartner', [
                Zahlung(monat, 0, 'Übertragung in Zielvertrag', True, steuerpflichtig=0, uebertragung=stand)]
        if fall != 'NEU_KIND':
            raise ValueError(f'Unbekannter Vertragsfall {fall}')
        if p['kind_startalter'] + monat // 12 >= 60:
            return 'Ungeklärt: Alters-/Laufzeitprüfung des Kindes', 'Kind', [Zahlung(monat, stand, 'Kapital bei Tod', True)]
        q = rueckgewinnung(monat, len(depot) - 1, self.restquoten[monat], p['zuordnung'])
        vom_anbieter = self.anbieter.get(str(monat))
        if vom_anbieter:
            basis = tuple(vom_anbieter[k] for k in ('Eigenbeitrag', 'Zulage', 'Steuerfoerderung'))
        else:
            basis = tuple(q * betrag for betrag in self.foerderung)
        if basis[1] + basis[2] > stand + .005:
            return 'Ungeklärt: Depot kleiner als Förderabzug', 'Kind', [Zahlung(monat, stand, 'Kapital bei Tod', True)]
        return ('Netto laut Eingabebasis' if vom_anbieter else 'Netto mit Förderzuordnung geschätzt', 'Kind',
                [kapitalzahlung(monat, stand, *basis)])
