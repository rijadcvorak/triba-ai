"""Pravila igre Triba. Tacka je par (kolona, red), a trougao trojka tacaka."""

from copy import copy


def orijentacija(a, b, c):
    """1 ili -1 kaze s koje strane prave ab je c, a 0 da su na istoj pravoj."""
    v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return (v > 0) - (v < 0)


def na_duzi(a, b, c):
    """Da li tacka c lezi na duzi ab?"""
    return (orijentacija(a, b, c) == 0
            and min(a[0], b[0]) <= c[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= c[1] <= max(a[1], b[1]))


def imaju_zajednicku_tacku(a, b, c, d):
    """Da li se duzi ab i cd sijeku ili dodiruju?"""
    # c i d su s razlicitih strana prave ab, i a i b s razlicitih strana prave cd
    if (orijentacija(a, b, c) != orijentacija(a, b, d)
            and orijentacija(c, d, a) != orijentacija(c, d, b)):
        return True
    # inace se mogu samo dodirivati: kraj jedne duzi lezi na drugoj
    return (na_duzi(a, b, c) or na_duzi(a, b, d)
            or na_duzi(c, d, a) or na_duzi(c, d, b))


def stranice(trougao):
    a, b, c = trougao
    return (a, b), (a, c), (b, c)


class Pozicija:
    """Nacrtani trouglovi i duzi koje su jos dozvoljene."""

    def __init__(self, redova, kolona, izbacene=()):
        if not (1 <= redova <= 20 and 1 <= kolona <= 20):
            raise ValueError("Dimenzije table moraju biti od 1 do 20.")
        self.redova = redova
        self.kolona = kolona
        self.izbacene = set(izbacene)
        self.nacrtani = []
        tacke = [(k, r) for k in range(kolona) for r in range(redova)
                 if (k, r) not in self.izbacene]
        # duzi[p] su tacke q > p s kojima se p smije spojiti,
        # pa je svaka duz zapisana samo jednom
        self.duzi = {p: {q for q in tacke if q > p} for p in tacke}

    def na_potezu(self):
        return "A" if len(self.nacrtani) % 2 == 0 else "B"

    def legalan(self, trougao):
        """Tri dozvoljene stranice i tacke koje nisu na istoj pravoj."""
        a, b, c = sorted(trougao)
        return (all(q in self.duzi.get(p, ()) for p, q in stranice((a, b, c)))
                and orijentacija(a, b, c) != 0)

    def potezi(self):
        """Redom daje sve legalne trouglove."""
        for a in self.duzi:
            for b in self.duzi[a]:
                # c mora biti spojivo i sa a i sa b
                for c in self.duzi[a] & self.duzi[b]:
                    if orijentacija(a, b, c) != 0:
                        yield a, b, c

    def kraj(self):
        """Partija je gotova kad nema nijednog poteza. Gubi igrac na potezu."""
        return next(self.potezi(), None) is None

    def odigraj(self, trougao):
        """Vraca novu poziciju, a stara ostaje ista."""
        if not self.legalan(trougao):
            raise ValueError("Nedozvoljen potez.")
        nove = stranice(trougao)
        nova = copy(self)
        nova.nacrtani = self.nacrtani + [tuple(sorted(trougao))]
        nova.duzi = {p: {q for q in self.duzi[p]
                         if not any(imaju_zajednicku_tacku(p, q, c, d)
                                    for c, d in nove)}
                     for p in self.duzi}
        return nova

    def potrosene(self):
        """Tacke koje leze na stranicama nacrtanih trouglova."""
        return {(k, r) for k in range(self.kolona) for r in range(self.redova)
                if any(na_duzi(a, b, (k, r))
                       for t in self.nacrtani for a, b in stranice(t))}
