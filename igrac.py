"""Slucajni igrac i AI igrac za igru Triba."""

import random
from itertools import islice

from pravila import imaju_zajednicku_tacku, stranice


def slucajan_potez(pozicija, rng):
    """Slucajan legalan trougao, svaki s istom vjerovatnocom."""
    tacke = list(pozicija.duzi)
    for _ in range(3000):
        trougao = rng.sample(tacke, 3)
        if pozicija.legalan(trougao):
            return tuple(sorted(trougao))
    # legalnih je malo, pa ih je brze sve nabrojati
    return rng.choice(sorted(pozicija.potezi()))


def dvostruka_povrsina(trougao):
    a, b, c = trougao
    return abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))


class SlucajniIgrac:
    def __init__(self, seed=0):
        self.rng = random.Random(seed)

    def potez(self, pozicija):
        return slucajan_potez(pozicija, self.rng)


# U pretrazi su legalni potezi numerisani 0, 1, 2... Skup poteza je cijeli
# broj: bit i je 1 ako je potez i jos legalan. Npr. 0b101 su potezi 0 i 2.

def nadji_sudare(potezi):
    """Za svaki potez skup poteza koje on onemogucava (i njega samog)."""
    s_duzi = {}   # duz -> skup poteza kojima je ona stranica
    for i, trougao in enumerate(potezi):
        for duz in stranice(trougao):
            s_duzi[duz] = s_duzi.get(duz, 0) | 1 << i
    pogodjeni = {}   # duz -> skup poteza koje ta duz sijece ili dodiruje
    for d in s_duzi:
        pogodjeni[d] = 0
        for e in s_duzi:
            if imaju_zajednicku_tacku(*d, *e):
                pogodjeni[d] |= s_duzi[e]
    sudari = []
    for trougao in potezi:
        d, e, f = stranice(trougao)
        sudari.append(pogodjeni[d] | pogodjeni[e] | pogodjeni[f])
    return sudari


def procjena(broj_poteza):
    """Izmedju -1 i 1. Sto igrac na potezu ima manje poteza, to je losije."""
    return (broj_poteza - 1) / (broj_poteza + 1)


class GranicaDostignuta(Exception):
    """Pregledano je dozvoljenih `granica` pozicija."""


class AIIgrac:
    def __init__(self, seed=0, K=2500, granica=100_000,
                 odsijecanje=True, pamcenje=True, max_dubina=None):
        self.rng = random.Random(seed)
        self.K = K
        self.granica = granica
        self.odsijecanje = odsijecanje
        self.pamcenje = pamcenje
        self.max_dubina = max_dubina

    def potez(self, pozicija):
        self.pregledano = self.dubina = 0
        self.vrijednost = None   # 1 siguran dobitak, -1 siguran poraz
        potezi = list(islice(pozicija.potezi(), self.K + 1))
        if len(potezi) > self.K:
            # previse poteza za pretragu: najveci od 10 slucajnih trouglova
            slucajni = [slucajan_potez(pozicija, self.rng) for _ in range(10)]
            return max(slucajni, key=dvostruka_povrsina)
        potezi.sort()
        return potezi[self.trazi(potezi)]

    def trazi(self, potezi):
        """Iterativno produbljivanje: dubina 1, 2, 3... do granice."""
        self.sudari = nadji_sudare(potezi)
        self.rijesene = {}   # pozicije za koje se zna siguran ishod
        svi = (1 << len(potezi)) - 1
        najbolji = self.poredaj(svi)[0]
        try:
            while self.vrijednost not in (1, -1) and self.dubina != self.max_dubina:
                self.vrijednost, najbolji = self.najbolji_potez(svi, self.dubina + 1)
                self.dubina += 1
        except GranicaDostignuta:
            pass   # vazi rezultat zadnje zavrsene dubine
        if self.vrijednost == -1:
            # siguran poraz: ostavi protivniku najvise poteza, mozda pogrijesi
            najbolji = self.poredaj(svi)[-1]
        return najbolji

    def poredaj(self, legalni):
        """Prvo potezi poslije kojih protivniku ostaje najmanje poteza."""
        potezi = [i for i in range(legalni.bit_length()) if legalni >> i & 1]
        potezi.sort(key=lambda i: (legalni & ~self.sudari[i]).bit_count())
        return potezi

    def najbolji_potez(self, legalni, dubina):
        """Negamax u korijenu: osim vrijednosti vraca i potez."""
        alfa, beta = -1, 1   # vrijednosti su uvijek izmedju -1 i 1
        redoslijed = self.poredaj(legalni)
        najbolji = redoslijed[0]
        for i in redoslijed:
            v = -self.negamax(legalni & ~self.sudari[i], dubina - 1, -beta, -alfa)
            if v > alfa:
                alfa, najbolji = v, i
            if alfa >= beta and self.odsijecanje:
                break   # bolje od sigurnog dobitka ne postoji
        return alfa, najbolji

    def negamax(self, legalni, dubina, alfa, beta):
        """Vrijednost pozicije iz ugla igraca koji je na potezu."""
        self.pregledano += 1
        if self.pregledano > self.granica:
            raise GranicaDostignuta
        if legalni == 0:
            return -1   # nema poteza, gubi
        if legalni in self.rijesene:
            return self.rijesene[legalni]
        if dubina == 0:
            return procjena(legalni.bit_count())
        najbolja = -2
        for i in self.poredaj(legalni):
            v = -self.negamax(legalni & ~self.sudari[i], dubina - 1, -beta, -alfa)
            najbolja = max(najbolja, v)
            alfa = max(alfa, v)
            if alfa >= beta and self.odsijecanje:
                break   # protivnik ovu granu nece dozvoliti
        if najbolja in (1, -1) and self.pamcenje:
            self.rijesene[legalni] = najbolja
        return najbolja
