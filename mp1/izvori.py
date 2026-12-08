"""Izvori podataka. Servis zna samo za Protocol, ne za CSV (princip D)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Protocol

from mp1.modeli import Rezervacija


class IzvorRezervacija(Protocol):
    """Ugovor: bilo šta što ume da vrati listu rezervacija."""

    def ucitaj(self) -> list[Rezervacija]: ...


class CsvIzvor:
    """Čita rezervacije iz CSV datoteke sa zaglavljem gost,noci,cijena_noci."""

    def __init__(self, putanja: str | Path) -> None:
        self.putanja = Path(putanja)

    def ucitaj(self) -> list[Rezervacija]:
        rezervacije: list[Rezervacija] = []
        with self.putanja.open(encoding="utf-8", newline="") as f:
            for broj, red in enumerate(csv.DictReader(f), start=2):
                try:
                    rezervacije.append(
                        Rezervacija(red["gost"], int(red["noci"]), float(red["cijena_noci"]))
                    )
                except (KeyError, TypeError, ValueError) as greska:
                    raise ValueError(f"Neispravan red na liniji {broj}: {red}") from greska
        return rezervacije
