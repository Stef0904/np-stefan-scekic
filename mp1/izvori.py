"""Izvori podataka. Servis poznaje samo Protocol, ne listu ni CSV (princip D)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Protocol

from mp1.modeli import Rezervacija


class IzvorRezervacija(Protocol):
    def ucitaj(self) -> list[Rezervacija]: ...


class MemorijskiIzvor:
    """Rezervacije zadate direktno u kodu (kao lista na početku originalnog skripta)."""

    def __init__(self, rezervacije: list[Rezervacija]) -> None:
        self._rezervacije = list(rezervacije)

    def ucitaj(self) -> list[Rezervacija]:
        return list(self._rezervacije)


class CsvIzvor:
    """Čita CSV sa kolonama gost,noci,cijena_noci (kolona popust je opciona)."""

    def __init__(self, putanja: str | Path) -> None:
        self.putanja = Path(putanja)

    def ucitaj(self) -> list[Rezervacija]:
        rezervacije: list[Rezervacija] = []
        with self.putanja.open(newline="", encoding="utf-8") as f:
            for broj_linije, red in enumerate(csv.DictReader(f), start=2):
                try:
                    rezervacije.append(
                        Rezervacija(
                            gost=red["gost"],
                            noci=int(red["noci"]),
                            cijena_noci=float(red["cijena_noci"]),
                            popust=float(red.get("popust") or 0.0),
                        )
                    )
                except (KeyError, TypeError, ValueError) as greska:
                    raise ValueError(f"Neispravan red na liniji {broj_linije}: {red}") from greska
        return rezervacije
