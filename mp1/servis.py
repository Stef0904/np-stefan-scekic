"""Poslovna logika: računanje iznosa. Ne čita datoteke i ne štampa ništa."""

from __future__ import annotations

from collections.abc import Sequence

from mp1.izvjestavaci import Izvjestavac
from mp1.izvori import IzvorRezervacija
from mp1.modeli import Izvjestaj, Rezervacija


def izracunaj_iznos(rezervacija: Rezervacija) -> float:
    """Iznos jedne rezervacije = broj noći * cijena noćenja."""
    if rezervacija.noci <= 0:
        raise ValueError(f"Broj noći mora biti pozitivan: {rezervacija}")
    if rezervacija.cijena_noci < 0:
        raise ValueError(f"Cijena ne smije biti negativna: {rezervacija}")
    return rezervacija.noci * rezervacija.cijena_noci


class ObracunServis:
    """Spaja izvor i izvještavače. Zavisnosti dobija kroz konstruktor (princip D)."""

    def __init__(self, izvor: IzvorRezervacija, izvjestavaci: Sequence[Izvjestavac]) -> None:
        self.izvor = izvor
        self.izvjestavaci = izvjestavaci

    def napravi_izvjestaj(self) -> Izvjestaj:
        stavke = [(r.gost, izracunaj_iznos(r)) for r in self.izvor.ucitaj()]
        return Izvjestaj(stavke)

    def obradi(self) -> Izvjestaj:
        izvjestaj = self.napravi_izvjestaj()
        for izvjestavac in self.izvjestavaci:
            izvjestavac.posalji(izvjestaj)
        return izvjestaj
