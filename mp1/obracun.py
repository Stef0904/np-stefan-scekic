"""Čista poslovna pravila: samo računanje, bez ulaza i izlaza."""

from __future__ import annotations

from mp1.modeli import Rezervacija
from mp1.tarife import Tarifa


def iznos(rezervacija: Rezervacija, tarifa: Tarifa) -> float:
    """Iznos = noći * cijena po tarifi * (1 - popust)."""
    return rezervacija.noci * tarifa.cijena(rezervacija.cijena_noci) * (1 - rezervacija.popust)


def prosjecna_cijena(rezervacije: list[Rezervacija]) -> float:
    """Prosječna osnovna cijena noćenja, ponderisana brojem noći."""
    ukupno_noci = sum(r.noci for r in rezervacije)
    if ukupno_noci == 0:
        raise ValueError("Nema ostvarenih noći")
    return sum(r.noci * r.cijena_noci for r in rezervacije) / ukupno_noci
