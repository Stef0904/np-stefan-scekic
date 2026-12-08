"""Podaci sa kojima sistem radi. Ovdje nema čitanja datoteka ni ispisa."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Rezervacija:
    gost: str
    noci: int
    cijena_noci: float
    popust: float = 0.0  # 0.0 = bez popusta, 0.1 = 10 %

    def __post_init__(self) -> None:
        if not self.gost.strip():
            raise ValueError("Ime gosta ne smije biti prazno")
        if self.noci <= 0:
            raise ValueError(f"Broj noći mora biti pozitivan: {self.noci}")
        if self.cijena_noci < 0:
            raise ValueError(f"Cijena ne smije biti negativna: {self.cijena_noci}")
        if not 0.0 <= self.popust <= 1.0:
            raise ValueError("Popust mora biti u intervalu [0, 1]")


@dataclass(frozen=True)
class Izvjestaj:
    stavke: list[tuple[str, float]]  # (gost, iznos)
    prosjecna_cijena: float
    skupa_nocenja: list[str] = field(default_factory=list)

    @property
    def ukupno(self) -> float:
        return sum(iznos for _, iznos in self.stavke)

    def kao_tekst(self) -> str:
        redovi = [f"{gost}: {iznos:.2f} EUR" for gost, iznos in self.stavke]
        redovi.append(f"UKUPNO: {self.ukupno:.2f} EUR")
        redovi.append(f"Prosječna cijena noćenja: {self.prosjecna_cijena:.2f} EUR")
        redovi.append(f"Skupa noćenja: {', '.join(self.skupa_nocenja) or 'nema'}")
        return "\n".join(redovi)
