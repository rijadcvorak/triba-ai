# Izjava o upotrebi alata vještačke inteligencije

U projektu sam koristio alat Claude (Anthropic).

## Za šta je korišten

- **Pristup:** Claude je predložio početni pristup: zapis pomoću dozvoljenih duži, prag K, negamax s alfa-beta odsijecanjem i funkciju procjene.
- **Kod:** Claude je napisao `pravila.py`, `igrac.py`, `aplikacija.py`, `eksperimenti.py` i `testovi.py`, prema odlukama opisanim u dnevniku.
- **Odluke:** Claude je za svaku odluku objasnio mogućnosti i izmjerio ih, a ja sam birao. Za redoslijed poteza i početak partije pitao sam ga za prijedlog i prihvatio ga. Kod ostalih mi je pomagao s poređenjem i obrazloženjem.
- **Strategija simetrije:** strategiju za table s neparnom dimenzijom predložio je Claude, nisam je sam otkrio.
- **Tekst:** Claude je napisao README, ovu izjavu i nacrt seminarskog rada i pomogao u pisanju dnevnika.

## Šta sam ja uradio

- Donio sam odluke o zapisu pozicije, funkciji procjene, redoslijedu poteza, granici pretrage, pragu K i početku partije.
- Isprobao sam aplikaciju na svom računaru i pokrenuo konačne eksperimente.

## Šta je promijenjeno ili odbačeno

- **Prag K:** prvo je bio 1000. Povećan je na 2500, jer AI na malim neparnim tablama često nije nalazio dobitni prvi potez.
- **Greška u pretrazi:** prva verzija alfa-beta pretrage imala je pogrešne početne granice. Greška je nađena u rezultatima eksperimenata i ispravljena, a eksperimenti su pokrenuti ponovo.
- **Debljina linija:** na tabli 20x20 izgledalo mi je da se trouglovi dodiruju. Provjera je pokazala da su pravila ispravna, a linija predebela, pa je na gustim tablama stanjena.
- **Druge mogućnosti:** lista nacrtanih i lista legalnih trouglova, procjena po parnosti i druge odbačene mogućnosti opisane su u dnevniku, s razlozima.
