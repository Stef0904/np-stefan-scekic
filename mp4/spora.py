"""POLAZNA (SPORA) VERZIJA: obračun prihoda po mjesecima u čistom Python-u.

Ovako bi izgledao „prirodan“ prvi pokušaj: petlja kroz listu rječnika i pomoćna
funkcija koja svaki put iznova pravi tabelu sezonskih koeficijenata.
"""

from __future__ import annotations

from typing import Any

LJETNI_MJESECI = (6, 7, 8)


def sezonski_koeficijent(mjesec: int) -> float:
    # USKO GRLO: tabela od 12 elemenata se pravi pri SVAKOM pozivu (milion puta).
    tabela = {m: (1.3 if m in LJETNI_MJESECI else 1.0) for m in range(1, 13)}
    return tabela[mjesec]


def iznos_rezervacije(r: dict[str, Any]) -> float:
    return r["noci"] * r["cijena_noci"] * sezonski_koeficijent(r["mjesec"]) * (1 - r["popust"])


def prihod_po_mjesecu(rezervacije: list[dict[str, Any]]) -> tuple[list[float], list[float]]:
    """Vraća (prihod po mjesecu, prosječan prihod po noćenju po mjesecu), po 12 vrijednosti."""
    prihod = [0.0] * 12
    noci = [0] * 12
    for r in rezervacije:
        i = r["mjesec"] - 1
        prihod[i] += iznos_rezervacije(r)
        noci[i] += r["noci"]
    prosjek = [p / n if n else 0.0 for p, n in zip(prihod, noci, strict=True)]
    return prihod, prosjek


# ---------------------------------------------------------------------------
# KORAK 1 OPTIMIZACIJE (i dalje čist Python): usko grlo iz profila uklonjeno,
# tabela koeficijenata se pravi jednom, a ne pri svakom pozivu.
# ---------------------------------------------------------------------------
KOEFICIJENTI = {m: (1.3 if m in LJETNI_MJESECI else 1.0) for m in range(1, 13)}


def prihod_po_mjesecu_bez_uskog_grla(
    rezervacije: list[dict[str, Any]],
) -> tuple[list[float], list[float]]:
    prihod = [0.0] * 12
    noci = [0] * 12
    for r in rezervacije:
        i = r["mjesec"] - 1
        prihod[i] += r["noci"] * r["cijena_noci"] * KOEFICIJENTI[r["mjesec"]] * (1 - r["popust"])
        noci[i] += r["noci"]
    prosjek = [p / n if n else 0.0 for p, n in zip(prihod, noci, strict=True)]
    return prihod, prosjek
