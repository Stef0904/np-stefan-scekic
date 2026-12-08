"""TEMPLATE METHOD: `pokreni` određuje fiksan redoslijed koraka, podklase mijenjaju korake."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from sklearn.base import ClassifierMixin
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

from mp2.dekoratori import mjeri_vrijeme
from mp2.fabrika import napravi_model
from mp2.metrike import dohvati_metriku
from mp2.posmatraci import Posmatrac


@dataclass
class Podaci:
    X_trening: Any
    X_test: Any
    y_trening: Any
    y_test: Any


@dataclass
class Rezultat:
    naziv_modela: str
    metrike: dict[str, float]
    vremena: dict[str, float] = field(default_factory=dict)


class Eksperiment(ABC):
    """Osnovna klasa. Redoslijed koraka je uvijek isti, mijenjaju se samo koraci."""

    def __init__(
        self,
        naziv_modela: str,
        metrike: Sequence[str] = ("tacnost", "f1"),
        posmatraci: Sequence[Posmatrac] = (),
        **parametri_modela: Any,
    ) -> None:
        self.naziv_modela = naziv_modela
        self.metrike = {naziv: dohvati_metriku(naziv) for naziv in metrike}  # Strategy
        self.posmatraci = list(posmatraci)  # Observer
        self.parametri_modela = parametri_modela
        self.vremena: dict[str, float] = {}  # popunjava dekorator @mjeri_vrijeme

    def pretplati(self, posmatrac: Posmatrac) -> None:
        self.posmatraci.append(posmatrac)

    def _objavi(self, dogadjaj: str, **podaci: Any) -> None:
        for posmatrac in self.posmatraci:
            posmatrac.obavijesti(dogadjaj, podaci)

    # ---- TEMPLATE METHOD: ovaj redoslijed se ne mijenja u podklasama ----
    def pokreni(self) -> Rezultat:
        self._objavi("pocetak", model=self.naziv_modela)
        podaci = self.pripremi(self.ucitaj())
        self._objavi("podaci_spremni", trening=len(podaci.y_trening), test=len(podaci.y_test))
        model = self.treniraj(podaci)
        self._objavi("trening_zavrsen", model=self.naziv_modela)
        rezultati = self.evaluiraj(model, podaci)
        for naziv, vrijednost in rezultati.items():
            self._objavi("metrika", naziv=naziv, vrijednost=vrijednost)
        rezultat = Rezultat(self.naziv_modela, rezultati, dict(self.vremena))
        self._objavi("kraj", model=self.naziv_modela)
        return rezultat

    # ---- koraci ----
    @abstractmethod
    def ucitaj(self) -> Podaci: ...

    def pripremi(self, podaci: Podaci) -> Podaci:
        """Podrazumijevano ne radi ništa. Podklasa može dodati skaliranje i slično."""
        return podaci

    @mjeri_vrijeme
    def treniraj(self, podaci: Podaci) -> ClassifierMixin:
        model = napravi_model(self.naziv_modela, **self.parametri_modela)  # Factory
        model.fit(podaci.X_trening, podaci.y_trening)
        return model

    @mjeri_vrijeme
    def evaluiraj(self, model: ClassifierMixin, podaci: Podaci) -> dict[str, float]:
        predvidjanja = model.predict(podaci.X_test)
        return {naziv: fn(podaci.y_test, predvidjanja) for naziv, fn in self.metrike.items()}


class IrisEksperiment(Eksperiment):
    """Konkretan eksperiment na skupu iris (150 cvjetova, 3 vrste)."""

    def __init__(
        self,
        naziv_modela: str,
        metrike: Sequence[str] = ("tacnost", "f1"),
        posmatraci: Sequence[Posmatrac] = (),
        test_udio: float = 0.3,
        seme: int = 42,
        **parametri_modela: Any,
    ) -> None:
        super().__init__(naziv_modela, metrike, posmatraci, **parametri_modela)
        self.test_udio = test_udio
        self.seme = seme

    @mjeri_vrijeme
    def ucitaj(self) -> Podaci:
        X, y = load_iris(return_X_y=True)
        X_tr, X_te, y_tr, y_te = train_test_split(
            X, y, test_size=self.test_udio, random_state=self.seme, stratify=y
        )
        return Podaci(X_tr, X_te, y_tr, y_te)
