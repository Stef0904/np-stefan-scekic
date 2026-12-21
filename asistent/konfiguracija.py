"""Podešavanja aplikacije. Sve se čita iz varijabli okruženja, ništa tajno nije u kodu."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PODRAZUMIJEVANI_KORPUS = Path(__file__).parent / "korpus"


@dataclass(frozen=True)
class Podesavanja:
    """Sva podešavanja na jednom mjestu (lakše testiranje i Docker)."""

    generator: str = "lokalni"  # "lokalni" (bez LLM-a) ili "claude" (agent sa alatima)
    model: str = "claude-opus-5-5"
    korpus: Path = PODRAZUMIJEVANI_KORPUS
    broj_rezultata: int = 4
    max_iteracija_agenta: int = 5
    max_duzina_pitanja: int = 1000

    @classmethod
    def iz_okruzenja(cls) -> Podesavanja:
        """Pravi podešavanja iz varijabli okruženja NP_*; nedostajuće dobijaju podrazumijevane."""
        return cls(
            generator=os.environ.get("NP_GENERATOR", cls.generator).strip().lower(),
            model=os.environ.get("NP_MODEL", cls.model),
            korpus=Path(os.environ.get("NP_KORPUS", str(PODRAZUMIJEVANI_KORPUS))),
            broj_rezultata=int(os.environ.get("NP_BROJ_REZULTATA", cls.broj_rezultata)),
            max_iteracija_agenta=int(os.environ.get("NP_MAX_ITERACIJA", cls.max_iteracija_agenta)),
        )
