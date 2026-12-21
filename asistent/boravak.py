"""Kalkulator pravila 90/180 za boravak stranaca bez vize (alat koji agent poziva).

Pravilo po gov.me (Boravak do 90 dana): stranac može boraviti do 90 dana u periodu od
180 dana koji se računa od dana PRVOG ulaska. Kad taj period istekne, sljedeći ulazak
otvara novi period od 180 dana. Dani ulaska i izlaska se računaju kao dani boravka.
Rezultat je informativan; konačnu odluku donosi policija.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

MAX_DANA = 90
DUZINA_PERIODA = 180


@dataclass(frozen=True)
class Boravak:
    ulazak: date
    izlazak: date | None = None  # None znači da je stranac još u Crnoj Gori


@dataclass(frozen=True)
class StanjeBoravka:
    pocetak_perioda: date
    kraj_perioda: date
    iskorisceno_dana: int
    preostalo_dana: int
    prekoracenje_dana: int


def izracunaj(boravci: list[Boravak], datum_provjere: date) -> StanjeBoravka:
    """Vraća stanje za period od 180 dana u kojem je datum_provjere (ili posljednji period)."""
    if not boravci:
        raise ValueError("Potreban je bar jedan boravak")
    sortirani = sorted(boravci, key=lambda b: b.ulazak)
    dani: list[date] = []
    for b in sortirani:
        kraj = b.izlazak or datum_provjere
        if kraj < b.ulazak:
            raise ValueError(f"Izlazak {kraj} je prije ulaska {b.ulazak}")
        if b.ulazak > datum_provjere:
            raise ValueError(f"Ulazak {b.ulazak} je poslije datuma provjere {datum_provjere}")
        dani.extend(b.ulazak + timedelta(days=i) for i in range((kraj - b.ulazak).days + 1))
    dani = sorted(set(dani))  # preklapanja u unosu se ne broje dvaput

    # Dijelimo dane u periode od 180 dana; novi period počinje prvim danom boravka
    # poslije isteka prethodnog perioda.
    pocetak = dani[0]
    broj = 0
    for dan in dani:
        if dan > pocetak + timedelta(days=DUZINA_PERIODA - 1):
            if dan > datum_provjere:
                break
            pocetak, broj = dan, 0
        broj += 1
    kraj_perioda = pocetak + timedelta(days=DUZINA_PERIODA - 1)
    return StanjeBoravka(
        pocetak_perioda=pocetak,
        kraj_perioda=kraj_perioda,
        iskorisceno_dana=broj,
        preostalo_dana=max(0, MAX_DANA - broj),
        prekoracenje_dana=max(0, broj - MAX_DANA),
    )
