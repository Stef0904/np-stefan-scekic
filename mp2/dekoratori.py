"""DECORATOR: dodaje mjerenje vremena funkciji bez izmjene njenog koda."""

from __future__ import annotations

import functools
import time
from collections.abc import Callable


def mjeri_vrijeme[**P, R](fn: Callable[P, R]) -> Callable[P, R]:
    """Mjeri trajanje poziva.

    [**P, R] (Python 3.12+) znači: omotana funkcija prima iste argumente (P)
    i vraća isti tip (R) kao original, pa type hints ostaju tačni.

    Ako je funkcija metoda objekta koji ima rječnik `vremena`, trajanje se upisuje
    tamo pod imenom metode. U suprotnom se ispisuje na ekran.
    """

    @functools.wraps(fn)
    def omotac(*args: P.args, **kwargs: P.kwargs) -> R:
        pocetak = time.perf_counter()
        rezultat = fn(*args, **kwargs)
        trajanje = time.perf_counter() - pocetak
        vremena = getattr(args[0], "vremena", None) if args else None
        if isinstance(vremena, dict):
            vremena[fn.__name__] = trajanje
        else:
            print(f"{fn.__name__} je trajala {trajanje:.4f} s")
        return rezultat

    return omotac
