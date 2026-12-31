"""Tri eksperimenta. Pokretanje: python eksperimenti.py 1   (ili 2, ili 3)

Rezultati se upisuju u folder rezultati. Svaka partija ima svoj seed, pa se
ponovnim pokretanjem dobijaju iste partije. Samo se vremena razlikuju."""

import csv
import os
import sys
from multiprocessing import Pool
from time import perf_counter

from igrac import AIIgrac, SlucajniIgrac, nadji_sudare
from pravila import Pozicija


# --- zajednicko ---

def igraj(redova, kolona, igraci):
    """Odigra partiju. Vraca pobjednika (0 je prvi) i podatke o potezima."""
    pozicija = Pozicija(redova, kolona)
    potezi = []
    while not pozicija.kraj():
        igrac = igraci[len(potezi) % 2]
        pocetak = perf_counter()
        trougao = igrac.potez(pozicija)
        vrijeme = perf_counter() - pocetak
        potezi.append({"trougao": trougao, "vrijeme": vrijeme, "prije": pozicija,
                       "vrijednost": getattr(igrac, "vrijednost", None)})
        pozicija = pozicija.odigraj(trougao)
    # pobjednik je onaj ko je zadnji igrao
    return (len(potezi) - 1) % 2, potezi


def sacuvaj(ime, redovi):
    if not redovi:
        return
    os.makedirs("rezultati", exist_ok=True)
    with open(f"rezultati/{ime}.csv", "w", newline="") as datoteka:
        pisac = csv.DictWriter(datoteka, redovi[0].keys())
        pisac.writeheader()
        pisac.writerows(redovi)


def izvrsi(funkcija, zadaci):
    """Rjesava zadatke na svim jezgrima, a rezultate vraca istim redom."""
    rezultati = []
    with Pool() as pool:
        for rezultat in pool.imap(funkcija, zadaci):
            rezultati.append(rezultat)
            print(f"\r  {len(rezultati)}/{len(zadaci)}", end="", flush=True)
    print()
    return rezultati


# --- 1: protiv slucajnog igraca ---

def partija_protiv_slucajnog(zadatak):
    n, seed = zadatak
    ai = seed % 2   # 0: AI igra prvi, 1: AI igra drugi
    igraci = [SlucajniIgrac(seed + 10**6)] * 2
    igraci[ai] = AIIgrac(seed)
    pobjednik, potezi = igraj(n, n, igraci)
    ai_potezi = potezi[ai::2]
    vremena = [p["vrijeme"] for p in ai_potezi]
    red = {"tabla": f"{n}x{n}", "seed": seed, "ai_igra": "drugi" if ai else "prvi",
           "pobjeda": int(pobjednik == ai), "poteza": len(potezi),
           "najduzi_potez_s": round(max(vremena, default=0), 3),
           "prosjecan_potez_s": round(sum(vremena) / max(len(vremena), 1), 3)}
    if pobjednik == ai:
        return red, None
    # koliko je poteza bilo legalno kad je AI prvi put vidio siguran poraz,
    # i jedan svoj potez ranije, dok ishod jos nije znao
    legalnih = [sum(1 for _ in p["prije"].potezi()) for p in ai_potezi]
    vrijednosti = [p["vrijednost"] for p in ai_potezi]
    i = vrijednosti.index(-1) if -1 in vrijednosti else len(ai_potezi)
    poraz = {"tabla": red["tabla"], "seed": seed, "ai_igra": red["ai_igra"],
             "imao_siguran_dobitak": int(1 in vrijednosti),
             "legalnih_kad_vidi_poraz": legalnih[i] if i < len(legalnih) else 0,
             "legalnih_potez_ranije": legalnih[i - 1] if i > 0 else "",
             "partija": " ".join(str(p["trougao"]).replace(" ", "") for p in potezi)}
    return red, poraz


def eksperiment1():
    redovi, porazi = [], []
    for n in (6, 10, 20):
        print(f"Tabla {n}x{n}")
        rezultati = izvrsi(partija_protiv_slucajnog, [(n, s) for s in range(1000)])
        redovi += [r for r, _ in rezultati]
        porazi += [p for _, p in rezultati if p]
        sacuvaj("eksperiment1", redovi)
        sacuvaj("eksperiment1_porazi", porazi)
        for uloga in ("prvi", "drugi"):
            r = [red for red, _ in rezultati if red["ai_igra"] == uloga]
            print(f"  AI {uloga}: {sum(x['pobjeda'] for x in r)}/{len(r)} pobjeda, "
                  f"najduzi potez {max(x['najduzi_potez_s'] for x in r)} s")


# --- 2: table s neparnom dimenzijom ---

def dobija(pozicija):
    """Potpuna pretraga, nezavisna od AI igraca: dobija li igrac na potezu?"""
    potezi = sorted(pozicija.potezi())
    sudari = nadji_sudare(potezi)
    poznate = {0: False}   # bez poteza se gubi

    def rijesi(legalni):
        if legalni not in poznate:
            ostaje = [legalni & ~sudari[i] for i in range(len(potezi)) if legalni >> i & 1]
            ostaje.sort(key=int.bit_count)
            # dobija ako postoji potez poslije kojeg protivnik gubi
            poznate[legalni] = any(not rijesi(o) for o in ostaje)
        return poznate[legalni]

    return rijesi((1 << len(potezi)) - 1)


class SimetricniIgrac:
    """Prvi igrac na neparnoj tabli: trougao preko sredine, pa preslikavanje."""

    def potez(self, pozicija):
        m, n = pozicija.redova, pozicija.kolona
        po_kolonama = n % 2 == 1
        if not po_kolonama:
            m, n = n, m   # isto, samo sa zamijenjenim redovima i kolonama
        if not pozicija.nacrtani:
            s = n // 2
            trougao = [(s, 0), (s - 1, m - 1), (s + 1, m - 1)]
            return trougao if po_kolonama else [(r, k) for k, r in trougao]
        zadnji = pozicija.nacrtani[-1]
        if po_kolonama:
            return [(n - 1 - k, r) for k, r in zadnji]
        return [(k, n - 1 - r) for k, r in zadnji]


def mala_tabla(zadatak):
    """Za svaki potez AI-ja kao prvog igraca: je li ostavio izgubljenu poziciju?"""
    m, n, seed = zadatak
    _, potezi = igraj(m, n, [AIIgrac(seed), SlucajniIgrac(seed + 10**6)])
    redovi = []
    for i, p in enumerate(potezi[::2]):
        optimalan = not dobija(p["prije"].odigraj(p["trougao"]))
        # prvi igrac na neparnoj tabli uvijek moze pobijediti
        dobitak_postoji = optimalan or i == 0 or dobija(p["prije"])
        redovi.append({"tabla": f"{m}x{n}", "seed": seed, "potez_ai": i + 1,
                       "dobitak_postoji": int(dobitak_postoji),
                       "optimalan": int(optimalan)})
    return redovi


def velika_tabla(zadatak):
    m, n, prvi, protivnik, seed = zadatak
    igraci = [AIIgrac(seed) if prvi == "AI" else SimetricniIgrac(),
              AIIgrac(seed + 10**6) if protivnik == "AI" else SlucajniIgrac(seed + 10**6)]
    pobjednik, potezi = igraj(m, n, igraci)
    return {"tabla": f"{m}x{n}", "prvi": prvi, "protivnik": protivnik, "seed": seed,
            "prvi_pobijedio": int(pobjednik == 0), "poteza": len(potezi)}


def eksperiment2():
    print("Male table, potpuna pretraga")
    male = [(3, 3), (3, 4), (3, 5), (3, 6), (3, 7), (4, 5), (5, 5), (5, 6)]
    redovi = sum(izvrsi(mala_tabla, [(m, n, s) for m, n in male for s in range(50)]), [])
    sacuvaj("eksperiment2_male", redovi)
    for m, n in male:
        r = [x for x in redovi if x["tabla"] == f"{m}x{n}" and x["dobitak_postoji"]]
        prvi = [x for x in r if x["potez_ai"] == 1]
        print(f"  {m}x{n}: prvi potez optimalan {sum(x['optimalan'] for x in prvi)}/{len(prvi)}, "
              f"svi potezi {sum(x['optimalan'] for x in r)}/{len(r)}")

    print("Vece table, prvi igrac protiv razlicitih protivnika")
    velike = [(7, 7), (7, 10), (9, 9), (11, 11), (15, 15)]
    vrste = [(p, q) for p in ("AI", "simetrija") for q in ("slucajni", "AI")]
    redovi = izvrsi(velika_tabla, [(m, n, p, q, s) for m, n in velike
                                   for p, q in vrste for s in range(100)])
    sacuvaj("eksperiment2_velike", redovi)
    for m, n in velike:
        for p, q in vrste:
            r = [x["prvi_pobijedio"] for x in redovi
                 if (x["tabla"], x["prvi"], x["protivnik"]) == (f"{m}x{n}", p, q)]
            print(f"  {m}x{n}: {p} protiv {q}: {sum(r)}/{len(r)}")


# --- 3: alfa-beta odsijecanje ---

def s_odsijecanjem_i_bez(seed):
    """Ista pozicija i ista dubina, sa odsijecanjem i bez njega."""
    igrac = SlucajniIgrac(seed)
    pozicija = Pozicija(8, 8)
    potezi = sorted(pozicija.potezi())
    while len(potezi) > 60:
        pozicija = pozicija.odigraj(igrac.potez(pozicija))
        potezi = sorted(pozicija.potezi())
    if len(potezi) < 20:
        return []   # premala pozicija za poredjenje
    redovi = []
    for dubina in (1, 2, 3, 4):
        red = {"seed": seed, "legalnih": len(potezi), "dubina": dubina}
        vrijednosti = []
        for ime, odsijecanje in (("sa", True), ("bez", False)):
            # bez pamcenja, da se mjeri samo odsijecanje
            ai = AIIgrac(granica=10**9, odsijecanje=odsijecanje, pamcenje=False)
            ai.sudari, ai.rijesene, ai.pregledano = nadji_sudare(potezi), {}, 0
            vrijednost, _ = ai.najbolji_potez((1 << len(potezi)) - 1, dubina)
            vrijednosti.append(vrijednost)
            red[f"pregledano_{ime}"] = ai.pregledano
        red["ista_vrijednost"] = int(vrijednosti[0] == vrijednosti[1])
        redovi.append(red)
    return redovi


def eksperiment3():
    redovi = sum(izvrsi(s_odsijecanjem_i_bez, range(200)), [])
    sacuvaj("eksperiment3", redovi)
    for dubina in (1, 2, 3, 4):
        r = [x for x in redovi if x["dubina"] == dubina]
        sa, bez = (sum(x[k] for x in r) / len(r) for k in ("pregledano_sa", "pregledano_bez"))
        print(f"  dubina {dubina}: {len(r)} pozicija, prosjecno sa {sa:.0f}, bez {bez:.0f}, "
              f"ista vrijednost {sum(x['ista_vrijednost'] for x in r)}/{len(r)}")


if __name__ == "__main__":
    {"1": eksperiment1, "2": eksperiment2, "3": eksperiment3}[sys.argv[1]]()
