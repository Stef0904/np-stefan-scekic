"""Načini isporuke izvještaja. Svaka klasa radi samo jednu stvar (princip S)."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from mp1.modeli import Izvjestaj


class Izvjestavac(Protocol):
    def posalji(self, izvjestaj: Izvjestaj) -> None: ...


class KonzolniIzvjestavac:
    """Ispisuje izvještaj na ekran (zamjena za print-ove iz skripta)."""

    def posalji(self, izvjestaj: Izvjestaj) -> None:
        print(izvjestaj.kao_tekst())


class DatotekaIzvjestavac:
    """Snima izvještaj u tekstualnu datoteku."""

    def __init__(self, putanja: str | Path = "izvjestaj.txt") -> None:
        self.putanja = Path(putanja)

    def posalji(self, izvjestaj: Izvjestaj) -> None:
        self.putanja.write_text(izvjestaj.kao_tekst(), encoding="utf-8")
