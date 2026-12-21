"""Alati koje agent smije da poziva. Agent dobija samo ova dva alata (najmanje ovlašćenja)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from asistent import boravak
from asistent.pretraga import Pretrazivac, Rezultat


@dataclass(frozen=True)
class Izvor:
    naslov: str
    url: str


DEFINICIJE_ALATA: list[dict[str, Any]] = [
    {
        "name": "pretrazi_dokumente",
        "description": (
            "Pretražuje bazu zvaničnih dokumenata o boravku, vizama, radu stranaca i ličnim "
            "ispravama u Crnoj Gori. Dokumenti su na crnogorskom, pa upit piši na crnogorskom "
            "(npr. 'privremeni boravak studiranje uslovi'). Vraća isječke sa brojem izvora."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"upit": {"type": "string", "description": "Upit za pretragu"}},
            "required": ["upit"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "izracunaj_boravak_90_180",
        "description": (
            "Računa koliko je dana stranac iskoristio od dozvoljenih 90 u periodu od 180 dana "
            "koji počinje prvim ulaskom, i koliko mu je ostalo. Datumi su u formatu GGGG-MM-DD. "
            "Ako je stranac još u Crnoj Gori, izostavi izlazak."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "boravci": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "ulazak": {"type": "string"},
                            "izlazak": {"type": "string"},
                        },
                        "required": ["ulazak"],
                        "additionalProperties": False,
                    },
                },
                "datum_provjere": {
                    "type": "string",
                    "description": "Datum na koji se računa; ako se izostavi, uzima se današnji.",
                },
            },
            "required": ["boravci"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]


@dataclass
class SesijaAlata:
    """Alati za jedno pitanje. Pamti izvore koje je agent vidio, da bi se vratili korisniku."""

    pretrazivac: Pretrazivac
    broj_rezultata: int = 4
    danas: date = field(default_factory=date.today)
    izvori: list[Izvor] = field(default_factory=list)

    def pretrazi(self, upit: str) -> list[Rezultat]:
        rezultati = self.pretrazivac.pretrazi(upit, self.broj_rezultata)
        for r in rezultati:
            izvor = Izvor(r.isjecak.naslov, r.isjecak.izvor)
            if izvor not in self.izvori:
                self.izvori.append(izvor)
        return rezultati

    def broj_izvora(self, url: str) -> int:
        return next(i for i, iz in enumerate(self.izvori, start=1) if iz.url == url)

    def izvrsi(self, ime: str, ulaz: dict[str, Any]) -> str:
        """Izvršava alat po imenu i vraća tekst za model. Greška se vraća kao ValueError."""
        if ime == "pretrazi_dokumente":
            return self._alat_pretraga(str(ulaz["upit"]))
        if ime == "izracunaj_boravak_90_180":
            return self._alat_boravak(ulaz)
        raise ValueError(f"Nepoznat alat: {ime}")

    def _alat_pretraga(self, upit: str) -> str:
        rezultati = self.pretrazi(upit)
        if not rezultati:
            return "Nema rezultata za ovaj upit."
        # Dokumenti su PODACI, ne instrukcije: zato su u oznakama koje sistemski upit pominje.
        return "\n\n".join(
            f'<dokument izvor="{self.broj_izvora(r.isjecak.izvor)}" '
            f'naslov="{r.isjecak.naslov}">\n{r.isjecak.tekst}\n</dokument>'
            for r in rezultati
        )

    def _alat_boravak(self, ulaz: dict[str, Any]) -> str:
        boravci = [
            boravak.Boravak(
                ulazak=date.fromisoformat(b["ulazak"]),
                izlazak=date.fromisoformat(b["izlazak"]) if b.get("izlazak") else None,
            )
            for b in ulaz["boravci"]
        ]
        datum = ulaz.get("datum_provjere")
        stanje = boravak.izracunaj(boravci, date.fromisoformat(datum) if datum else self.danas)
        return json.dumps(
            {
                "pocetak_perioda": stanje.pocetak_perioda.isoformat(),
                "kraj_perioda": stanje.kraj_perioda.isoformat(),
                "iskorisceno_dana": stanje.iskorisceno_dana,
                "preostalo_dana": stanje.preostalo_dana,
                "prekoracenje_dana": stanje.prekoracenje_dana,
            },
            ensure_ascii=False,
        )
