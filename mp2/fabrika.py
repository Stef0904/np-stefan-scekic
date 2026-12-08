"""FACTORY: pravi model po nazivu, pa ostatak koda ne zna za konkretne klase."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from sklearn.base import ClassifierMixin
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

# Registar: naziv -> funkcija koja pravi model. Novi model = jedan novi red.
_REGISTAR: dict[str, Callable[..., ClassifierMixin]] = {
    "linearni": lambda **p: LogisticRegression(max_iter=1000, **p),
    "stablo": lambda **p: DecisionTreeClassifier(**{"random_state": 42, **p}),
    "knn": lambda **p: KNeighborsClassifier(**p),
}


def dostupni_modeli() -> list[str]:
    return sorted(_REGISTAR)


def napravi_model(naziv: str, **parametri: Any) -> ClassifierMixin:
    """Vraća novi, netrenirani model. Parametri se prosljeđuju scikit-learn klasi."""
    try:
        konstruktor = _REGISTAR[naziv]
    except KeyError:
        raise ValueError(
            f"Nepoznat model '{naziv}'. Dostupni: {', '.join(dostupni_modeli())}"
        ) from None
    return konstruktor(**parametri)
