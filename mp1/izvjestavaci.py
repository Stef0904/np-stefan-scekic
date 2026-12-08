"""Načini isporuke izvještaja. Svaka klasa ima samo jednu odgovornost (princip S)."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from mp1.modeli import Izvjestaj


class Izvjestavac(Protocol):
    """Ugovor: bilo šta što ume da isporuči gotov izvještaj."""

    def posalji(self, izvjestaj: Izvjestaj) -> None: ...


class DatotekaIzvjestavac:
    """Snima izvještaj u tekstualnu datoteku (zamjena za sacuvaj_izvjestaj)."""

    def __init__(self, putanja: str | Path = "izvjestaj.txt") -> None:
        self.putanja = Path(putanja)

    def posalji(self, izvjestaj: Izvjestaj) -> None:
        self.putanja.write_text(izvjestaj.kao_tekst(), encoding="utf-8")


class KonzolniIzvjestavac:
    """Ispisuje ukupan iznos na ekran (zamjena za posalji_mail iz originala).

    Pravi e-mail bi bio nova klasa sa istom metodom posalji, bez izmjene servisa.
    """

    def posalji(self, izvjestaj: Izvjestaj) -> None:
        print(f"Poslato: {izvjestaj.ukupno:.2f} EUR")
