"""Testovi za pravila. Pokretanje: python3 testovi.py"""

from pravila import Pozicija

MALI = ((1, 1), (2, 1), (1, 2))
VELIKI = ((0, 0), (5, 0), (0, 5))


def test_prazna_tabla():
    # 16 tacaka daje 560 trojki, a 44 su na istoj pravoj
    assert len(list(Pozicija(4, 4).potezi())) == 560 - 44


def test_ista_prava():
    assert not Pozicija(6, 6).legalan(((0, 0), (1, 1), (2, 2)))


def test_presjek_i_dodir():
    p = Pozicija(4, 4).odigraj(MALI)
    assert p.legalan(((2, 2), (3, 2), (2, 3)))
    assert not p.legalan(((0, 2), (3, 1), (3, 3)))   # stranice se sijeku
    assert not p.legalan(((2, 1), (3, 1), (3, 0)))   # zajednicki vrh
    assert not p.legalan(((0, 0), (3, 0), (0, 3)))   # stranica preko starih vrhova


def test_vrh_na_stranici():
    p = Pozicija(6, 6).odigraj(VELIKI)
    assert not p.legalan(((3, 0), (4, 0), (3, 1)))


def test_trougao_unutar_trougla():
    assert Pozicija(6, 6).odigraj(MALI).legalan(VELIKI)
    assert Pozicija(6, 6).odigraj(VELIKI).legalan(MALI)


def test_potrosene_tacke():
    p = Pozicija(6, 6).odigraj(((1, 1), (3, 1), (1, 3)))
    assert p.potrosene() == {(1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (1, 3)}


def test_izbacena_tacka():
    p = Pozicija(4, 4, izbacene=[(1, 0)])
    assert not p.legalan(((1, 0), (2, 0), (2, 1)))   # ne moze biti vrh
    assert p.legalan(((0, 0), (2, 0), (0, 1)))       # stranica smije preko nje


def test_kraj_i_igrac_na_potezu():
    p = Pozicija(2, 2)
    assert p.na_potezu() == "A" and not p.kraj()
    nova = p.odigraj(((0, 0), (1, 0), (0, 1)))
    assert nova.kraj() and nova.na_potezu() == "B"   # B nema potez i gubi
    assert p.nacrtani == [] and not p.kraj()         # stara pozicija je ista


def test_nedozvoljen_potez():
    p = Pozicija(4, 4).odigraj(MALI)
    try:
        p.odigraj(MALI)
    except ValueError:
        return
    assert False, "potez je morao biti odbijen"


def test_razne_dimenzije():
    for redova, kolona in ((3, 5), (7, 4), (20, 20)):
        p = Pozicija(redova, kolona)
        assert p.legalan(((0, 0), (kolona - 1, 0), (0, redova - 1)))
        assert not p.legalan(((0, 0), (kolona, 0), (0, 1)))   # van table


if __name__ == "__main__":
    testovi = [f for ime, f in list(globals().items()) if ime.startswith("test_")]
    for test in testovi:
        test()
        print("OK ", test.__name__)
    print(f"Proslo je svih {len(testovi)} testova.")
