"""Ulazna tačka. Jedino mjesto gdje se biraju konkretne klase.

Pokretanje iz foldera projekta:
    python -m mp1.main                          (podaci iz originalnog skripta)
    python -m mp1.main data/rezervacije.csv     (podaci iz CSV-a)
    python -m mp1.main data/rezervacije.csv sezonska
"""

from __future__ import annotations

import sys

from mp1.izvjestavaci import DatotekaIzvjestavac, KonzolniIzvjestavac
from mp1.izvori import CsvIzvor, IzvorRezervacija, MemorijskiIzvor
from mp1.modeli import Rezervacija
from mp1.servis import ObracunServis
from mp1.tarife import Sezonska, Standardna, Tarifa

POCETNE_REZERVACIJE = [
    Rezervacija("Ana", 3, 80),
    Rezervacija("Marko", 5, 65),
    Rezervacija("Ivana", 2, 120),
]


def main(argumenti: list[str]) -> None:
    izvor: IzvorRezervacija = (
        CsvIzvor(argumenti[0]) if argumenti else MemorijskiIzvor(POCETNE_REZERVACIJE)
    )
    tarifa: Tarifa = Sezonska() if "sezonska" in argumenti[1:] else Standardna()
    servis = ObracunServis(
        izvor=izvor,
        izvjestavaci=[KonzolniIzvjestavac(), DatotekaIzvjestavac("izvjestaj.txt")],
        tarifa=tarifa,
    )
    servis.obradi()


if __name__ == "__main__":
    main(sys.argv[1:])
