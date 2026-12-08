"""SKALIRANJE SA DASK-OM: podaci se dijele u blokove (chunks) koji se obrađuju paralelno.

Podaci se generišu unutar blokova, pa nikada nijesu svi u memoriji odjednom.
Zato Dask radi i sa skupom koji je veći od RAM-a.
"""

from __future__ import annotations

import dask
import dask.array as da
import numpy as np
from numpy.typing import NDArray

from mp4.podaci import POPUSTI, Rezervacije

KOEFICIJENTI_LISTA = [1.3 if m in (6, 7, 8) else 1.0 for m in range(1, 13)]


def _obracun_dask(
    noci: da.Array, cijena: da.Array, popust: da.Array, mjesec: da.Array
) -> tuple[da.Array, da.Array]:
    m = mjesec - 1
    koef = da.from_array(np.array(KOEFICIJENTI_LISTA))[m]
    iznos = noci * cijena * koef * (1 - popust)
    prihod = da.bincount(m, weights=iznos, minlength=12)
    ukupno_noci = da.bincount(m, weights=noci, minlength=12)
    return prihod, ukupno_noci


def prihod_iz_numpy(
    rez: Rezervacije, velicina_bloka: int = 1_000_000, radnici: int | None = None
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Dask nad postojećim numpy podacima (služi za provjeru da je rezultat isti)."""
    kolone = [
        da.from_array(x, chunks=velicina_bloka)
        for x in (rez.noci, rez.cijena_noci, rez.popust, rez.mjesec)
    ]
    prihod, noci = _obracun_dask(*kolone)
    p, n = dask.compute(prihod, noci, scheduler="threads", num_workers=radnici)
    return p, n


def prihod_generisano(
    n: int, velicina_bloka: int = 2_000_000, radnici: int | None = None, seme: int = 42
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Generiše n rezervacija u blokovima i odmah ih obračunava (generisanje + obračun)."""
    rng = da.random.default_rng(seme)
    noci = rng.integers(1, 15, size=n, chunks=velicina_bloka)
    cijena = rng.uniform(30, 300, size=n, chunks=velicina_bloka).round(2)
    popust = rng.choice(POPUSTI, size=n, chunks=velicina_bloka)
    mjesec = rng.integers(1, 13, size=n, chunks=velicina_bloka)
    prihod, ukupno_noci = _obracun_dask(noci, cijena, popust, mjesec)
    p, u = dask.compute(prihod, ukupno_noci, scheduler="threads", num_workers=radnici)
    return p, u
