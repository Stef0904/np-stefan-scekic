"""Ulazna tačka: jedino mjesto gdje se biraju konkretne klase.

Pokretanje iz foldera projekta:  python -m mp1.main data/rezervacije.csv
"""

from __future__ import annotations

import sys

from mp1.izvjestavaci import DatotekaIzvjestavac, KonzolniIzvjestavac
from mp1.izvori import CsvIzvor
from mp1.servis import ObracunServis


def main() -> None:
    putanja = sys.argv[1] if len(sys.argv) > 1 else "data/rezervacije.csv"
    servis = ObracunServis(
        izvor=CsvIzvor(putanja),
        izvjestavaci=[DatotekaIzvjestavac("izvjestaj.txt"), KonzolniIzvjestavac()],
    )
    print(servis.obradi().kao_tekst())


if __name__ == "__main__":
    main()
