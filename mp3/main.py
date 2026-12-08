"""Rezervacije API: proširen servis za obračun cijene iz nedjelje 5.

Pokretanje (iz glavnog foldera, sa aktiviranim .venv):
    $env:NP_API_KLJUC = "tajni-kljuc-za-test"      (PowerShell)
    uvicorn mp3.main:app --reload
Dokumentacija: http://127.0.0.1:8000/docs
"""

from __future__ import annotations

from fastapi import Depends, FastAPI

from mp1.modeli import Rezervacija
from mp1.obracun import iznos
from mp1.tarife import Sezonska, Standardna, Tarifa
from mp3.bezbjednost import provjeri_kljuc
from mp3.modeli import OdgovorCijene, OdgovorZdravlja, ZahtjevCijene

app = FastAPI(title="Rezervacije API", version="1.0.0")

TARIFE: dict[str, Tarifa] = {"standardna": Standardna(), "sezonska": Sezonska()}


@app.get("/health", response_model=OdgovorZdravlja)
def health() -> OdgovorZdravlja:
    """Provjera da servis radi. Javno dostupno, ne otkriva nikakve podatke."""
    return OdgovorZdravlja(status="ok")


@app.post("/cijena", response_model=OdgovorCijene, dependencies=[Depends(provjeri_kljuc)])
def izracunaj_cijenu(zahtjev: ZahtjevCijene) -> OdgovorCijene:
    """Računa iznos rezervacije. Traži zaglavlje X-API-Key."""
    tarifa = TARIFE[zahtjev.tarifa]
    rezervacija = Rezervacija(
        gost="api", noci=zahtjev.noci, cijena_noci=zahtjev.cijena_noci, popust=zahtjev.popust
    )
    return OdgovorCijene(
        iznos=round(iznos(rezervacija, tarifa), 2),
        cijena_po_tarifi=round(tarifa.cijena(zahtjev.cijena_noci), 2),
        tarifa=zahtjev.tarifa,
    )
