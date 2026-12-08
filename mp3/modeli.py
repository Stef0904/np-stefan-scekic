"""Pydantic modeli: opisuju i automatski provjeravaju ulaz i izlaz API-ja."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ZahtjevCijene(BaseModel):
    # extra="forbid": nepoznata polja u JSON-u se odbijaju (greška 422)
    model_config = ConfigDict(extra="forbid")

    noci: int = Field(ge=1, le=30, description="Broj noći, od 1 do 30")
    cijena_noci: float = Field(gt=0, le=10_000, description="Osnovna cijena noćenja u EUR")
    popust: float = Field(default=0.0, ge=0.0, le=1.0, description="0.1 = 10 % popusta")
    tarifa: Literal["standardna", "sezonska"] = "standardna"


class OdgovorCijene(BaseModel):
    iznos: float
    cijena_po_tarifi: float
    tarifa: str


class OdgovorZdravlja(BaseModel):
    status: str
