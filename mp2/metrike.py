"""STRATEGY: svaka metrika je zamjenjiva funkcija istog potpisa (y_tacno, y_pred) -> float.

Kao na slajdu 6: u Pythonu su funkcije strategije, a rječnik bira jednu.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

Metrika = Callable[[Sequence[int], Sequence[int]], float]


def tacnost(y_tacno: Sequence[int], y_pred: Sequence[int]) -> float:
    return float(accuracy_score(y_tacno, y_pred))


def f1_makro(y_tacno: Sequence[int], y_pred: Sequence[int]) -> float:
    return float(f1_score(y_tacno, y_pred, average="macro"))


def preciznost_makro(y_tacno: Sequence[int], y_pred: Sequence[int]) -> float:
    return float(precision_score(y_tacno, y_pred, average="macro", zero_division=0))


def odziv_makro(y_tacno: Sequence[int], y_pred: Sequence[int]) -> float:
    return float(recall_score(y_tacno, y_pred, average="macro", zero_division=0))


METRIKE: dict[str, Metrika] = {
    "tacnost": tacnost,
    "f1": f1_makro,
    "preciznost": preciznost_makro,
    "odziv": odziv_makro,
}


def dohvati_metriku(naziv: str) -> Metrika:
    try:
        return METRIKE[naziv]
    except KeyError:
        raise ValueError(f"Nepoznata metrika '{naziv}'. Dostupne: {', '.join(METRIKE)}") from None
