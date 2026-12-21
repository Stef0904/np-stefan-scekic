"""REST API asistenta (FastAPI).

Pokretanje (iz glavnog foldera repozitorijuma, sa aktiviranim .venv):
    uvicorn asistent.api:app --reload
Stranica za razgovor: http://127.0.0.1:8000/   Dokumentacija: http://127.0.0.1:8000/docs
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from asistent.autentikacija import provjeri_kljuc
from asistent.bezbjednost import OdbijenUpit
from asistent.konfiguracija import Podesavanja
from asistent.servis import AsistentServis

STRANICA = Path(__file__).parent / "static" / "index.html"


class ZahtjevPitanja(BaseModel):
    pitanje: str = Field(min_length=1, max_length=1000, examples=["Kako da produžim boravak?"])


class IzvorOdgovora(BaseModel):
    broj: int
    naslov: str
    url: str


class OdgovorPitanja(BaseModel):
    odgovor: str
    izvori: list[IzvorOdgovora]
    nacin: str
    trajanje_ms: float


class DokumentInfo(BaseModel):
    id: str
    naslov: str
    izvor: str
    provjereno: str


@asynccontextmanager
async def zivotni_ciklus(app: FastAPI) -> AsyncIterator[None]:
    # Servis se pravi jednom, pri pokretanju (indeksiranje traje), a ne za svaki zahtjev.
    if not hasattr(app.state, "servis"):
        app.state.servis = AsistentServis(Podesavanja.iz_okruzenja())
    yield


app = FastAPI(title="RAG asistent za Crnu Goru", version="0.1.0", lifespan=zivotni_ciklus)


def servis(request: Request) -> AsistentServis:
    return request.app.state.servis  # type: ignore[no-any-return]


# Dependency injection: rute dobijaju servis kao parametar (lako se zamjenjuje u testovima).
Servis = Annotated[AsistentServis, Depends(servis)]


@app.get("/", include_in_schema=False)
def pocetna() -> FileResponse:
    return FileResponse(STRANICA)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/pitanje", response_model=OdgovorPitanja)
def pitanje(zahtjev: ZahtjevPitanja, s: Servis) -> OdgovorPitanja:
    try:
        odgovor, trajanje = s.pitaj(zahtjev.pitanje)
    except OdbijenUpit as greska:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(greska)) from greska
    return OdgovorPitanja(
        odgovor=odgovor.tekst,
        izvori=[
            IzvorOdgovora(broj=i, naslov=iz.naslov, url=iz.url)
            for i, iz in enumerate(odgovor.izvori, start=1)
        ],
        nacin=odgovor.nacin,
        trajanje_ms=round(trajanje, 1),
    )


@app.get("/dokumenti", response_model=list[DokumentInfo])
def dokumenti(s: Servis) -> list[DokumentInfo]:
    return [
        DokumentInfo(id=d.id, naslov=d.naslov, izvor=d.izvor, provjereno=d.provjereno)
        for d in s.dokumenti
    ]


@app.post("/admin/ponovo-ucitaj", dependencies=[Depends(provjeri_kljuc)])
def ponovo_ucitaj(s: Servis) -> dict[str, int]:
    """Administrator ponovo učitava korpus nakon dodavanja dokumenata (traži X-API-Key)."""
    return {"isjecaka": s.ponovo_ucitaj()}


@app.get("/metrike")
def metrike(s: Servis) -> dict[str, float]:
    st = s.statistika
    return {"pitanja": st.pitanja, "odbijena": st.odbijena, "prosjek_ms": round(st.prosjek_ms, 1)}
