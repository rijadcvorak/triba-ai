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
