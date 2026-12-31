# Triba AI

AI igrač i aplikacija za igru Triba. Semestralni projekat iz predmeta Uvod u vještačku inteligenciju (KN210), PMF Sarajevo.

Dva igrača naizmjenično crtaju trouglove na mreži tačaka. Trouglovi se ne smiju sjeći ni dodirivati. Gubi igrač koji ostane bez poteza.

## Pokretanje

Potreban je Python 3.10 ili noviji (rađeno u verziji 3.14) s bibliotekom Tkinter. Druge biblioteke nisu potrebne.

```
python3.14 -m venv .venv
source .venv/bin/activate
python aplikacija.py
```

Ako Python javi `No module named '_tkinter'`, a instaliran je preko Homebrewa: `brew install python-tk@3.14`.

## Aplikacija

1. Izaberi broj redova i kolona (od 2 do 20) i klikni **Nova tabla**.
2. Za posebnu ploču klikni na tačke koje želiš izbaciti. Drugi klik vraća tačku.
3. Za svakog igrača izaberi **Covjek** ili **AI**, pa klikni **Pocni partiju**.
4. Potez se igra klikom na tri tačke. Nedozvoljen potez se odbija.
5. Dugmad `|<`, `<`, `>` i `>|` služe za pregled partije. Dok se gleda starija pozicija, partija čeka.

Sive tačke su slobodne, crne su potrošene, a krstić je izbačena tačka. Okvir table ima boju igrača na potezu.

## Testovi i eksperimenti

```
python testovi.py
python eksperimenti.py 1
python eksperimenti.py 2
python eksperimenti.py 3
```

1. AI protiv slučajnog igrača, po 1000 partija na 6x6, 10x10 i 20x20.
2. Table s neparnom dimenzijom: provjera potpunom pretragom i strategija simetrije.
3. Broj pregledanih pozicija s alfa-beta odsijecanjem i bez njega.

Rezultati se upisuju u folder `rezultati`. Svaka partija ima svoj seed, pa ponovno pokretanje daje iste partije. Razlikuju se samo izmjerena vremena.

## Datoteke

| Datoteka | Sadržaj |
|---|---|
| `pravila.py` | pravila igre i zapis pozicije |
| `igrac.py` | slučajni igrač i AI igrač |
| `aplikacija.py` | grafička aplikacija |
| `eksperimenti.py` | tri eksperimenta |
| `testovi.py` | testovi pravila |
| `rezultati/` | rezultati eksperimenata u CSV datotekama |
| `Seminarski_rad.docx` | seminarski rad |
| `DNEVNIK.md` | dnevnik odluka |
| `IZJAVA_AI.md` | izjava o upotrebi AI alata |
