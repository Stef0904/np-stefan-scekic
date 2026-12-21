"""Evaluacija pretrage na fiksnom skupu pitanja (LLMOps: kvalitet se mjeri, ne pretpostavlja).

Mjere: pogodak@1 (tačan dokument je prvi) i pogodak@k (tačan dokument je među prvih k).
Pokretanje: python -m asistent.evaluacija
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from asistent.dokumenti import iseci, ucitaj_korpus
from asistent.konfiguracija import PODRAZUMIJEVANI_KORPUS
from asistent.pretraga import Pretrazivac, TfidfPretrazivac

SKUP_PITANJA = Path(__file__).parent / "evaluacija_pitanja.json"


@dataclass(frozen=True)
class RezultatEvaluacije:
    broj_pitanja: int
    pogodak_1: float
    pogodak_k: float
    promasaji: list[str]


def evaluiraj(
    pretrazivac: Pretrazivac,
    korpus: Path = PODRAZUMIJEVANI_KORPUS,
    skup: Path = SKUP_PITANJA,
    k: int = 4,
) -> RezultatEvaluacije:
    pretrazivac.indeksiraj([i for d in ucitaj_korpus(korpus) for i in iseci(d)])
    pitanja = json.loads(skup.read_text(encoding="utf-8"))
    prvi = u_k = 0
    promasaji = []
    for stavka in pitanja:
        nadjeni = [r.isjecak.dokument_id for r in pretrazivac.pretrazi(stavka["pitanje"], k)]
        if nadjeni[:1] == [stavka["dokument"]]:
            prvi += 1
        if stavka["dokument"] in nadjeni:
            u_k += 1
        else:
            promasaji.append(stavka["pitanje"])
    n = len(pitanja)
    return RezultatEvaluacije(n, prvi / n, u_k / n, promasaji)


if __name__ == "__main__":
    r = evaluiraj(TfidfPretrazivac())
    print(f"Pitanja: {r.broj_pitanja}  pogodak@1: {r.pogodak_1:.0%}  pogodak@4: {r.pogodak_k:.0%}")
    for p in r.promasaji:
        print("  promašaj:", p)
