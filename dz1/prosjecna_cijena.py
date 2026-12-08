"""Prosječna cijena noćenja ponderisana brojem noćenja.

CSV datoteka ima zaglavlje: gost,noci,cijena_noci
Primjer reda:              Marko,3,80.0

Ponderisani prosjek = (zbir noci * cijena_noci) / (zbir noci)
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path

OCEKIVANE_KOLONE = ("gost", "noci", "cijena_noci")


@dataclass(frozen=True)
class Rezervacija:
    gost: str
    noci: int
    cijena_noci: float


def _parsiraj_red(red: dict[str, str], broj_linije: int) -> Rezervacija:
    """Pretvara jedan red iz CSV-a u Rezervaciju ili baca ValueError."""
    try:
        gost = red["gost"].strip()
        noci = int(red["noci"])
        cijena = float(red["cijena_noci"])
    except (KeyError, TypeError, ValueError) as greska:
        raise ValueError(f"Neispravan red na liniji {broj_linije}: {red}") from greska

    if not gost:
        raise ValueError(f"Prazno ime gosta na liniji {broj_linije}")
    if noci <= 0:
        raise ValueError(f"Broj noći mora biti pozitivan (linija {broj_linije})")
    if cijena < 0:
        raise ValueError(f"Cijena ne smije biti negativna (linija {broj_linije})")
    return Rezervacija(gost, noci, cijena)


def ucitaj_rezervacije(putanja: str | Path) -> list[Rezervacija]:
    """Čita CSV datoteku i vraća listu rezervacija."""
    with open(putanja, encoding="utf-8", newline="") as f:
        citac = csv.DictReader(f)
        if citac.fieldnames is None:
            raise ValueError("Datoteka je prazna")
        nedostaju = [k for k in OCEKIVANE_KOLONE if k not in citac.fieldnames]
        if nedostaju:
            raise ValueError(f"Nedostaju kolone: {', '.join(nedostaju)}")
        # linija 1 je zaglavlje, pa podaci počinju od linije 2
        return [_parsiraj_red(red, i) for i, red in enumerate(citac, start=2)]


def ponderisani_prosjek(rezervacije: list[Rezervacija]) -> float:
    """Računa prosječnu cijenu noćenja ponderisanu brojem noćenja."""
    ukupno_noci = sum(r.noci for r in rezervacije)
    if ukupno_noci == 0:
        raise ValueError("Nema rezervacija za računanje prosjeka")
    ukupan_prihod = sum(r.noci * r.cijena_noci for r in rezervacije)
    return ukupan_prihod / ukupno_noci


def prosjecna_cijena(putanja: str | Path) -> float:
    """Glavna funkcija: učita CSV i vrati ponderisanu prosječnu cijenu noćenja."""
    return ponderisani_prosjek(ucitaj_rezervacije(putanja))


if __name__ == "__main__":
    datoteka = sys.argv[1] if len(sys.argv) > 1 else "data/rezervacije.csv"
    print(f"Prosječna cijena noćenja: {prosjecna_cijena(datoteka):.2f} EUR")
