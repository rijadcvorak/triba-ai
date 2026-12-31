"""Aplikacija za igru Triba. Pokretanje: python3 aplikacija.py"""

import random
import tkinter as tk
from tkinter import ttk

from igrac import AIIgrac
from pravila import Pozicija

VELICINA = 640   # sirina i visina platna u pikselima
RUB = 35
BOJE = {"A": "#1f6fd1", "B": "#e67e22"}
IMENA = {"A": "Plavi", "B": "Narandzasti"}
PAUZA = 400      # milisekunde prije AI poteza, da se partija moze pratiti


class Aplikacija:
    def __init__(self, prozor):
        self.prozor = prozor
        prozor.title("Triba")
        self.platno = tk.Canvas(prozor, width=VELICINA, height=VELICINA,
                                bg="white", highlightthickness=8)
        self.platno.pack(side="left", padx=10, pady=10)
        self.platno.bind("<Button-1>", self.klik)
        self.tajmer = None
        self.napravi_kontrole()
        self.nova_tabla()

    def napravi_kontrole(self):
        panel = ttk.Frame(self.prozor)
        panel.pack(side="left", fill="y", padx=10, pady=10)

        self.redova = tk.IntVar(value=6)
        self.kolona = tk.IntVar(value=6)
        for tekst, broj in (("Redova", self.redova), ("Kolona", self.kolona)):
            ttk.Label(panel, text=tekst).pack(anchor="w")
            ttk.Spinbox(panel, from_=2, to=20, textvariable=broj, width=5).pack(anchor="w")
        ttk.Button(panel, text="Nova tabla", command=self.nova_tabla).pack(fill="x", pady=8)

        self.vrsta = {}
        for igrac, pocetno in (("A", "Covjek"), ("B", "AI")):
            ttk.Label(panel, text=IMENA[igrac] + " igrac").pack(anchor="w")
            self.vrsta[igrac] = tk.StringVar(value=pocetno)
            ttk.Combobox(panel, textvariable=self.vrsta[igrac], width=12,
                         values=("Covjek", "AI"), state="readonly").pack(anchor="w")
        self.dugme_pocni = ttk.Button(panel, text="Pocni partiju", command=self.pocni)
        self.dugme_pocni.pack(fill="x", pady=8)

        self.na_potezu = tk.Label(panel, font=("Helvetica", 16, "bold"),
                                  fg="white", width=22, pady=8)
        self.na_potezu.pack(pady=10)
        self.poruka = ttk.Label(panel, wraplength=240)
        self.poruka.pack(anchor="w")

        ttk.Label(panel, text="Pregled partije").pack(anchor="w", pady=(20, 0))
        red = ttk.Frame(panel)
        red.pack(anchor="w")
        for tekst, pomak in (("|<", -1000), ("<", -1), (">", 1), (">|", 1000)):
            ttk.Button(red, text=tekst, width=3,
                       command=lambda p=pomak: self.pregled(p)).pack(side="left")
        self.broj_poteza = ttk.Label(panel)
        self.broj_poteza.pack(anchor="w")

    # --- tok partije ---

    def nova_tabla(self):
        try:
            redova, kolona = self.redova.get(), self.kolona.get()
        except tk.TclError:
            redova = kolona = 0
        if 2 <= redova <= 20 and 2 <= kolona <= 20:
            self.pripremi(Pozicija(redova, kolona))
        else:
            self.poruka["text"] = "Dimenzije moraju biti cijeli brojevi od 2 do 20."

    def pripremi(self, pozicija):
        """Prazna tabla na kojoj se klikom izbacuju tacke."""
        self.otkazi_tajmer()
        self.pozicije = [pozicija]   # sve pozicije partije, za pregled
        self.prikazana = 0
        self.izabrane = []
        self.priprema = True
        self.u_toku = False
        self.dugme_pocni["state"] = "normal"
        self.poruka["text"] = "Klikni na tacke koje zelis izbaciti, pa pocni partiju."
        self.nacrtaj()

    def pocni(self):
        self.priprema = False
        self.u_toku = True
        self.dugme_pocni["state"] = "disabled"
        self.igraci = {i: AIIgrac(seed=random.randrange(10**6))
                       if self.vrsta[i].get() == "AI" else None for i in "AB"}
        self.sljedeci()

    def sljedeci(self):
        """Poslije svakog poteza: kraj, AI na potezu ili cekanje na klik."""
        self.otkazi_tajmer()
        pozicija = self.pozicije[-1]
        if pozicija.kraj():
            self.u_toku = False
            gubi = pozicija.na_potezu()
            self.poruka["text"] = f"{IMENA[gubi]} nema potez i gubi."
        elif self.igraci[pozicija.na_potezu()]:
            self.poruka["text"] = "AI razmislja..."
            self.tajmer = self.prozor.after(PAUZA, self.potez_ai)
        else:
            self.poruka["text"] = "Klikni na tri tacke."
        self.nacrtaj()

    def potez_ai(self):
        pozicija = self.pozicije[-1]
        self.odigraj(self.igraci[pozicija.na_potezu()].potez(pozicija))

    def odigraj(self, trougao):
        self.pozicije.append(self.pozicije[-1].odigraj(trougao))
        self.prikazana = len(self.pozicije) - 1
        self.sljedeci()

    def otkazi_tajmer(self):
        if self.tajmer:
            self.prozor.after_cancel(self.tajmer)
            self.tajmer = None

    def pregled(self, pomak):
        """Pomjera prikaz. Dok se gleda starija pozicija, partija ceka."""
        zadnja = len(self.pozicije) - 1
        self.prikazana = max(0, min(zadnja, self.prikazana + pomak))
        self.izabrane = []
        if self.u_toku and self.prikazana == zadnja:
            self.sljedeci()
        else:
            self.otkazi_tajmer()
            if self.u_toku:
                self.poruka["text"] = "Partija ceka. Za nastavak klikni >|."
            self.nacrtaj()

    # --- klik na tablu ---

    def klik(self, dogadjaj):
        tacka = self.najbliza_tacka(dogadjaj.x, dogadjaj.y)
        pozicija = self.pozicije[-1]
        if tacka is None:
            return
        if self.priprema:
            # klik izbacuje tacku, a drugi klik je vraca
            self.pripremi(Pozicija(pozicija.redova, pozicija.kolona,
                                   pozicija.izbacene ^ {tacka}))
            return
        if (not self.u_toku or self.prikazana < len(self.pozicije) - 1
                or self.igraci[pozicija.na_potezu()]):
            return   # kraj, gleda se starija pozicija ili je na potezu AI
        if tacka in self.izabrane:
            self.izabrane.remove(tacka)
        else:
            self.izabrane.append(tacka)
        if len(self.izabrane) == 3:
            trougao, self.izabrane = self.izabrane, []
            if pozicija.legalan(trougao):
                self.odigraj(trougao)
                return
            self.poruka["text"] = "Nedozvoljen potez. Izaberi druge tri tacke."
        self.nacrtaj()

    # --- crtanje ---

    def razmak(self):
        p = self.pozicije[0]
        return (VELICINA - 2 * RUB) / (max(p.redova, p.kolona) - 1)

    def piksel(self, tacka):
        """Koordinate tacke na platnu (8 je debljina okvira)."""
        return 8 + RUB + tacka[0] * self.razmak(), 8 + RUB + tacka[1] * self.razmak()

    def najbliza_tacka(self, x, y):
        k = round((x - 8 - RUB) / self.razmak())
        r = round((y - 8 - RUB) / self.razmak())
        p = self.pozicije[0]
        return (k, r) if 0 <= k < p.kolona and 0 <= r < p.redova else None

    def nacrtaj(self):
        pozicija = self.pozicije[self.prikazana]
        self.platno.delete("all")
        # na gustim tablama tanja linija, da bliski trouglovi ne izgledaju spojeno
        debljina = 3 if self.razmak() > 50 else 1
        for i, trougao in enumerate(pozicija.nacrtani):
            self.platno.create_polygon(
                *[self.piksel(t) for t in trougao], fill="", width=debljina,
                outline=BOJE["AB"[i % 2]])
        potrosene = pozicija.potrosene()
        for k in range(pozicija.kolona):
            for r in range(pozicija.redova):
                self.nacrtaj_tacku((k, r), pozicija, potrosene)

        igrac = pozicija.na_potezu()
        self.platno["highlightbackground"] = BOJE[igrac]
        self.na_potezu["bg"] = BOJE[igrac]
        self.na_potezu["text"] = "Na potezu: " + IMENA[igrac]
        if pozicija.kraj() and not self.priprema:
            pobjednik = "B" if igrac == "A" else "A"
            self.platno["highlightbackground"] = BOJE[pobjednik]
            self.na_potezu["bg"] = BOJE[pobjednik]
            self.na_potezu["text"] = "Pobijedio: " + IMENA[pobjednik]
        self.broj_poteza["text"] = f"Potez {self.prikazana} od {len(self.pozicije) - 1}"

    def nacrtaj_tacku(self, tacka, pozicija, potrosene):
        x, y = self.piksel(tacka)
        if tacka in pozicija.izbacene:   # izbacena: sivi krstic
            for dy in (-5, 5):
                self.platno.create_line(x - 5, y - dy, x + 5, y + dy, fill="#aaaaaa", width=2)
            return
        if tacka in self.izabrane:
            r, boja = 9, "#2e9e4f"
        elif tacka in potrosene:
            r, boja = 5, "#222222"
        else:
            r, boja = 5, "#b9c0c8"
        self.platno.create_oval(x - r, y - r, x + r, y + r, fill=boja, outline="")


if __name__ == "__main__":
    prozor = tk.Tk()
    Aplikacija(prozor)
    prozor.mainloop()
