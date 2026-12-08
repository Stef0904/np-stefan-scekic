"""Sintetički podaci o rezervacijama (kolone kao numpy nizovi)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

POPUSTI = np.array([0.0, 0.1, 0.2])


@dataclass
class Rezervacije:
    noci: NDArray[np.int64]  # 1 do 14
    cijena_noci: NDArray[np.float64]  # 30 do 300 EUR
    popust: NDArray[np.float64]  # 0, 0.1 ili 0.2
    mjesec: NDArray[np.int64]  # 1 do 12

    def __len__(self) -> int:
        return len(self.noci)

    def kao_lista(self) -> list[dict[str, Any]]:
        """Isti podaci kao lista rječnika: oblik u kojem radi spora verzija."""
        return [
            {"noci": int(n), "cijena_noci": float(c), "popust": float(p), "mjesec": int(m)}
            for n, c, p, m in zip(
                self.noci, self.cijena_noci, self.popust, self.mjesec, strict=True
            )
        ]


def generisi(n: int, seme: int = 42) -> Rezervacije:
    rng = np.random.default_rng(seme)
    return Rezervacije(
        noci=rng.integers(1, 15, size=n),
        cijena_noci=rng.uniform(30, 300, size=n).round(2),
        popust=rng.choice(POPUSTI, size=n),
        mjesec=rng.integers(1, 13, size=n),
    )
