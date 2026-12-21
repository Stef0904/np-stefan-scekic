"""Pretraga isječaka (R u RAG-u). Šablon Strategy: pretraživači su zamjenjivi."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from asistent.dokumenti import Isjecak


@dataclass(frozen=True)
class Rezultat:
    isjecak: Isjecak
    slicnost: float


class Pretrazivac(Protocol):
    """Zajednički interfejs svih pretraživača (Strategy)."""

    def indeksiraj(self, isjecci: list[Isjecak]) -> None: ...

    def pretrazi(self, upit: str, k: int) -> list[Rezultat]: ...


class TfidfPretrazivac:
    """TF-IDF nad n-gramima slova i kosinusna sličnost.

    N-grami slova (npr. 'bora', 'orav') dobro rade za crnogorski jezik, gdje ista riječ
    ima mnogo oblika (boravak, boravka, boravku). Ne treba GPU ni plaćeni API.
    """

    def __init__(self, min_slicnost: float = 0.05) -> None:
        self.min_slicnost = min_slicnost
        self._vektorizator = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            strip_accents="unicode",
            lowercase=True,
            sublinear_tf=True,
        )
        self._isjecci: list[Isjecak] = []
        self._matrica: Any = None  # rijetka (sparse) matrica iz scikit-learn-a

    def indeksiraj(self, isjecci: list[Isjecak]) -> None:
        if not isjecci:
            raise ValueError("Nema isječaka za indeksiranje")
        self._isjecci = list(isjecci)
        self._matrica = self._vektorizator.fit_transform([i.tekst for i in isjecci])

    def pretrazi(self, upit: str, k: int) -> list[Rezultat]:
        if self._matrica is None:
            raise RuntimeError("Pozvati indeksiraj() prije pretrage")
        upit_vektor = self._vektorizator.transform([upit])
        # Vektori su već normalizovani (L2), pa je proizvod jednak kosinusnoj sličnosti.
        slicnosti = (self._matrica @ upit_vektor.T).toarray().ravel()
        najbolji = np.argsort(-slicnosti)[:k]
        return [
            Rezultat(self._isjecci[i], float(slicnosti[i]))
            for i in najbolji
            if slicnosti[i] >= self.min_slicnost
        ]
