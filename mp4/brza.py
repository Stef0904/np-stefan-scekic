"""BRZA VERZIJA: isti obračun, vektorizovan u NumPy-u (bez Python petlje)."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from mp4.podaci import Rezervacije

# Tabela se pravi JEDNOM. Indeks 0 = januar ... 11 = decembar.
KOEFICIJENTI = np.where(np.isin(np.arange(1, 13), (6, 7, 8)), 1.3, 1.0)


def obracunaj(
    noci: NDArray, cijena_noci: NDArray, popust: NDArray, mjesec: NDArray
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Vraća (prihod po mjesecu, ukupno noći po mjesecu) kao nizove od 12 elemenata.

    Radi i nad numpy i nad dask nizovima, jer koristi samo operacije koje oba podržavaju.
    """
    m = mjesec - 1
    iznos = noci * cijena_noci * KOEFICIJENTI[m] * (1 - popust)
    prihod = np.bincount(m, weights=iznos, minlength=12)
    ukupno_noci = np.bincount(m, weights=noci, minlength=12)
    return prihod, ukupno_noci


def prihod_po_mjesecu(rez: Rezervacije) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Isti izlaz kao spora.prihod_po_mjesecu: (prihod, prosjek po noćenju)."""
    prihod, noci = obracunaj(rez.noci, rez.cijena_noci, rez.popust, rez.mjesec)
    prosjek = np.divide(prihod, noci, out=np.zeros(12), where=noci > 0)
    return prihod, prosjek
