"""Demonstracija: tri modela na skupu iris, sa praćenjem i poređenjem.

Pokretanje iz glavnog foldera:  python -m mp2.main
"""

from __future__ import annotations

from mp2.eksperiment import IrisEksperiment, Rezultat
from mp2.fabrika import dostupni_modeli
from mp2.posmatraci import AlarmPosmatrac, IspisPosmatrac

METRIKE = ("tacnost", "f1", "preciznost", "odziv")


def tabela(rezultati: list[Rezultat]) -> str:
    zaglavlje = f"{'model':<10}" + "".join(f"{m:>12}" for m in METRIKE) + f"{'trening [ms]':>14}"
    redovi = [zaglavlje, "-" * len(zaglavlje)]
    for r in rezultati:
        vrijednosti = "".join(f"{r.metrike[m]:>12.3f}" for m in METRIKE)
        redovi.append(f"{r.naziv_modela:<10}{vrijednosti}{r.vremena['treniraj'] * 1000:>14.2f}")
    return "\n".join(redovi)


def main() -> None:
    rezultati = []
    for naziv in dostupni_modeli():
        print(f"\n=== {naziv} ===")
        eksperiment = IrisEksperiment(
            naziv, metrike=METRIKE, posmatraci=[IspisPosmatrac(), AlarmPosmatrac(prag=0.9)]
        )
        rezultati.append(eksperiment.pokreni())
    print("\nPOREĐENJE MODELA")
    print(tabela(rezultati))


if __name__ == "__main__":
    main()
