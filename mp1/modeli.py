"""Podaci sa kojima radi sistem (bez ikakve logike čitanja ili snimanja)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Rezervacija:
    gost: str
    noci: int
    cijena_noci: float


@dataclass(frozen=True)
class Izvjestaj:
    stavke: list[tuple[str, float]]  # (gost, iznos)

    @property
    def ukupno(self) -> float:
        return sum(iznos for _, iznos in self.stavke)

    def kao_tekst(self) -> str:
        redovi = [f"{gost}: {iznos:.2f} EUR" for gost, iznos in self.stavke]
        redovi.append(f"UKUPNO: {self.ukupno:.2f} EUR")
        return "\n".join(redovi)
