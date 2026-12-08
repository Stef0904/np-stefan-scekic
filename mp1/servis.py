"""Servis koji spaja izvor, tarifu i izvještavače.

Sve zavisnosti dobija kroz konstruktor (princip D), pa se u testovima
umjesto prave datoteke ubacuje zamjenski izvor.
"""

from __future__ import annotations

from collections.abc import Sequence

from mp1.izvjestavaci import Izvjestavac
from mp1.izvori import IzvorRezervacija
from mp1.modeli import Izvjestaj
from mp1.obracun import iznos, prosjecna_cijena
from mp1.tarife import Standardna, Tarifa


class ObracunServis:
    def __init__(
        self,
        izvor: IzvorRezervacija,
        izvjestavaci: Sequence[Izvjestavac] = (),
        tarifa: Tarifa | None = None,
        prag_skupo: float = 240.0,
    ) -> None:
        self.izvor = izvor
        self.izvjestavaci = izvjestavaci
        self.tarifa = tarifa or Standardna()
        self.prag_skupo = prag_skupo

    def napravi_izvjestaj(self) -> Izvjestaj:
        rezervacije = self.izvor.ucitaj()
        stavke = [(r.gost, iznos(r, self.tarifa)) for r in rezervacije]
        return Izvjestaj(
            stavke=stavke,
            prosjecna_cijena=prosjecna_cijena(rezervacije),
            skupa_nocenja=[gost for gost, i in stavke if i >= self.prag_skupo],
        )

    def obradi(self) -> Izvjestaj:
        izvjestaj = self.napravi_izvjestaj()
        for izvjestavac in self.izvjestavaci:
            izvjestavac.posalji(izvjestaj)
        return izvjestaj
