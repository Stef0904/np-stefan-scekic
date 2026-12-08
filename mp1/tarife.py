"""Tarife. Nova tarifa = nova klasa, bez izmjene ostatka koda (princip O)."""

from __future__ import annotations

from typing import Protocol


class Tarifa(Protocol):
    def cijena(self, osnovna: float) -> float: ...


class Standardna:
    def cijena(self, osnovna: float) -> float:
        return float(osnovna)


class Sezonska:
    def __init__(self, koeficijent: float = 1.3) -> None:
        self.koeficijent = koeficijent

    def cijena(self, osnovna: float) -> float:
        return osnovna * self.koeficijent
