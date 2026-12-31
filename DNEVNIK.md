# Dnevnik odluka

## 30.12.2026. u 22:44 - Zapis pozicije

**Razmatrano:** lista nacrtanih trouglova, dozvoljene duži, lista legalnih trouglova.

**Izabrano:** dozvoljene duži. Za svaki par tačaka pamtim da li se još smije spojiti. Poslije poteza brišem duži koje sijeku ili dodiruju stranice novog trougla. Trougao je legalan ako su mu sve tri duži dozvoljene i tačke nisu na istoj pravoj.

**Zašto:** najbrže je, a pamti malo. Na 4x4 broj duži pada sa 120 na 54, pa na 35.

| Zapis | Partija 6x6 | Partija 10x10 | Na početku, 20x20 |
|---|---|---|---|
| Lista nacrtanih trouglova | 0,129 s | 6,5 s | ništa |
| Dozvoljene duži | 0,008 s | 0,07 s | 79.800 duži |
| Lista legalnih trouglova | 0,084 s | 1,3 s | oko 10 miliona trouglova |

Probno mjerenje, po jedna slučajna partija, isti potezi za sva tri zapisa.

**Zašto ne lista nacrtanih trouglova:** najlakše ju je objasniti, ali u svakoj poziciji sve trojke slobodnih tačaka provjerava ispočetka.

**Zašto ne lista legalnih trouglova:** na početku napravi ogroman broj trouglova, pa na velikim tablama traži mnogo memorije i vremena za brisanje.

**Upotreba AI alata:** Claude je predložio mogućnosti i izmjerio vremena, izbor je moj.

## 31.12.2026. u 01:43 - AI igrač

**Funkcija procjene:** broj preostalih poteza. Razmatrano: parnost, bez procjene. U duelima na 10x10 pobjeđuje parnost 120:80, a igrača bez procjene 114:86.

**Redoslijed poteza:** prvo oni koji onemoguće najviše drugih. Razmatrano: najveći trougao, bez reda. Prosječno pregleda 549 pozicija, naspram 480 i 772. Koristi istu ideju kao procjena.

**Granica pretrage:** 100.000 pozicija. Razmatrano: 20.000 i 400.000. Izabrao sam ravnotežu snage i vremena: s 400.000 potez traje do 2 s, a pobjeda je skoro isto.

**Prag K:** 1000. Razmatrano: 500 i 2000. Jasne razlike u pobjedama nije bilo. AI ranije počinje računati nego s 500, a brži je nego s 2000. Claude je pomogao s obrazloženjem.

**Početak partije:** najveći od 10 slučajnih trouglova. Razmatrano: slučajan potez, najmanje preostalih duži. Pobjede su slične (152, 159 i 156 od 200), ali brže smanjuje tablu. Pitao sam Claude-a za mišljenje i prihvatio prijedlog.

**Nije radilo:** s granicom od 2.000 pozicija pobjeđivao je samo oko 80% partija. Veća granica je pomogla, a i pravilo da u izgubljenoj poziciji protivniku ostavi najviše poteza.

**Upotreba AI alata:** mogućnosti, mjerenja i kod pripremio je Claude.
